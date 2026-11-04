"""六类预警引擎（SRS 3.5.6）—— 后端统一计算，前端仅做展示

预警类型与规则：
  stock_low    库存下限预警  可用库存 < 阈值（且 > 0）   黄色（注意）  建议生成采购计划
  stock_out    库存缺货预警  可用库存 = 0               红色（紧急）  立即采购或调拨
  stock_high   库存上限预警  库存 > 上限阈值             蓝色（提示）  暂停采购，优先消耗
  near_expiry  近效期预警    有效期 <= 今天+预警天数     橙色（警告）  制定退换货方案
  expiring     临期预警      有效期 <= 今天+30 天        红色（紧急）  立即处理
  expired      过期预警      有效期 < 今天               红色（严重）  立即报损处理

计算口径：
- 下限/缺货/上限按「药品 × 库房」汇总未过期批次库存，仅统计已建过批次的组合
  （从未建过批次的药品-库房组合不产生噪音预警）
- 效期三类按「批次」逐条计算，仅统计 stock_num > 0 的批次
- sort 为严重度排序权重，数字越小越紧急（用于前端展示顺序）
"""
from datetime import date

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from SysCore import inventory
from models.models_drug import DrugBatch, DrugInfo, Warehouse


# 六类预警元数据（SRS 3.5.6 预警类型与规则表）
ALERT_META = {
    "expired":     {"name": "过期预警",   "level": "红色", "suggestion": "立即报损处理",   "sort": 0},
    "expiring":    {"name": "临期预警",   "level": "红色", "suggestion": "立即处理",       "sort": 1},
    "stock_out":   {"name": "库存缺货预警", "level": "红色", "suggestion": "立即采购或调拨", "sort": 2},
    "near_expiry": {"name": "近效期预警", "level": "橙色", "suggestion": "制定退换货方案", "sort": 3},
    "stock_low":   {"name": "库存下限预警", "level": "黄色", "suggestion": "建议生成采购计划", "sort": 4},
    "stock_high":  {"name": "库存上限预警", "level": "蓝色", "suggestion": "暂停采购，优先消耗", "sort": 5},
}


def compute_alerts(db: Session) -> list[dict]:
    """计算全部预警（先同步过期标志），返回按严重度排序的预警项列表"""
    inventory.sync_expired_flags(db)
    today = date.today()
    alerts: list[dict] = []

    # ── 维度一：药品 × 库房 汇总库存（下限/缺货/上限） ──
    # 注意：分组不能过滤过期批次，否则"某组合全部批次过期"时该组合从结果中消失，
    # 缺货预警（可用库存=0）会被漏报；可用库存改用条件求和（仅累计未过期批次）。
    rows = db.execute(
        select(DrugBatch.drug_id, DrugBatch.warehouse_id,
               func.coalesce(func.sum(case((DrugBatch.is_expired == False,
                                           DrugBatch.stock_num), else_=0)), 0))
        .group_by(DrugBatch.drug_id, DrugBatch.warehouse_id)
    ).all()
    for drug_id, warehouse_id, stock in rows:
        drug = db.get(DrugInfo, drug_id)
        warehouse = db.get(Warehouse, warehouse_id)
        if not drug or not warehouse:
            continue
        stock = stock or 0
        base = _base(drug, warehouse)
        if stock == 0:
            # 缺货：可用库存为 0
            alerts.append(_item("stock_out", base, stock_num=0,
                                message=f"{drug.generic_name} 在 {warehouse.warehouse_name} 已缺货（可用库存为 0）"))
        elif stock < drug.threshold:
            # 下限：0 < 可用库存 < 阈值
            alerts.append(_item("stock_low", base, stock_num=stock,
                                message=f"{drug.generic_name} 在 {warehouse.warehouse_name} 可用库存 {stock}，低于预警阈值 {drug.threshold}"))
        if drug.stock_upper is not None and stock > drug.stock_upper:
            # 上限：库存 > 上限阈值（未设上限则不预警）
            alerts.append(_item("stock_high", base, stock_num=stock,
                                message=f"{drug.generic_name} 在 {warehouse.warehouse_name} 库存 {stock}，超过上限 {drug.stock_upper}"))

    # ── 维度二：批次效期（近效期/临期/过期），仅统计有库存的批次 ──
    for b in db.scalars(select(DrugBatch).where(DrugBatch.stock_num > 0)).all():
        drug = db.get(DrugInfo, b.drug_id)
        warehouse = db.get(Warehouse, b.warehouse_id)
        if not drug or not warehouse:
            continue
        remain = (b.valid_date - today).days  # 剩余天数（负数=已过期）
        base = _base(drug, warehouse)
        batch_info = {"batch_id": b.batch_id, "batch_no": b.batch_no,
                      "valid_date": b.valid_date, "remain_days": remain,
                      "stock_num": b.stock_num}
        if remain < 0:
            # 过期：有效期早于今天
            alerts.append(_item("expired", {**base, **batch_info},
                                message=f"{drug.generic_name} 批号 {b.batch_no}（{warehouse.warehouse_name}）已过期 {-remain} 天"))
        elif remain <= 30:
            # 临期：30 天内到期
            alerts.append(_item("expiring", {**base, **batch_info},
                                message=f"{drug.generic_name} 批号 {b.batch_no}（{warehouse.warehouse_name}）剩余 {remain} 天，即将到期"))
        elif remain <= drug.expiry_alert_days:
            # 近效期：预警天数内到期（默认 180 天）
            alerts.append(_item("near_expiry", {**base, **batch_info},
                                message=f"{drug.generic_name} 批号 {b.batch_no}（{warehouse.warehouse_name}）剩余 {remain} 天"))

    # 按严重度排序（同级别按药品/批号稳定排序）
    alerts.sort(key=lambda a: (ALERT_META[a["alert_type"]]["sort"], a["drug_name"], a.get("batch_no", "")))
    return alerts


def alert_summary(db: Session) -> dict:
    """预警汇总：按级别计数（首页仪表盘用）"""
    items = compute_alerts(db)
    summary = {"total": len(items), "红色": 0, "橙色": 0, "黄色": 0, "蓝色": 0}
    for i in items:
        summary[i["level"]] += 1
    return summary


def _base(drug: DrugInfo, warehouse: Warehouse) -> dict:
    """预警项公共字段：药品与库房基础信息"""
    return {
        "drug_id": drug.drug_id, "drug_name": drug.generic_name,
        "spec": drug.spec, "min_unit": drug.min_unit,
        "warehouse_id": warehouse.warehouse_id,
        "warehouse_name": warehouse.warehouse_name,
    }


def _item(alert_type: str, extra: dict, message: str, stock_num: int | None = None) -> dict:
    """组装单个预警项：元数据 + 业务字段 + 消息"""
    meta = ALERT_META[alert_type]
    item = {
        "alert_type": alert_type,
        "alert_name": meta["name"],
        "level": meta["level"],          # 红色/橙色/黄色/蓝色
        "suggestion": meta["suggestion"],
        "message": message,              # 人性化描述（前端可直接展示）
    }
    item.update(extra)
    if stock_num is not None:
        item.setdefault("stock_num", stock_num)
    return item
