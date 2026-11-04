"""采购计划建议计算（SRS 3.4.1）

公式：建议采购量 = 安全库存(threshold) + 月均消耗 × 采购周期(月) - 当前可用库存 - 在途采购量
口径：
- 月均消耗 = 近90天全部出库流水总量 / 3（最小单位，跨库房汇总）
- 可用库存 = 全部库房未过期批次库存合计
- 在途采购量 = 已批准/采购中/部分收货订单的 (order_num - arrived_num) 合计
- 结果 ≤ 0 不生成建议
"""
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.globalConfig import PURCHASE_CYCLE_DAYS
from models.models_drug import (DrugBatch, DrugInfo, InventoryTransaction,
                    PurchaseOrder, PurchaseOrderDetail)

# 计入在途的订单状态（草稿/待审批/已驳回/已取消不计入）
IN_TRANSIT_STATUSES = ("已批准", "采购中", "部分收货")


def compute_suggestions(db: Session) -> list[dict]:
    """计算全部启用药品的采购建议，按建议量降序返回"""
    today = date.today()
    since = today - timedelta(days=90)

    # 月均消耗：近90天出库流水按药品汇总（联批次表映射到药品，跨库房跨批次）
    consumption_by_drug = dict(db.execute(
        select(DrugBatch.drug_id, func.sum(-InventoryTransaction.change_num))
        .join(InventoryTransaction, InventoryTransaction.batch_id == DrugBatch.batch_id)
        .where(InventoryTransaction.trans_type == "出库",
               InventoryTransaction.created_at >= since)
        .group_by(DrugBatch.drug_id)
    ).all())
    monthly = {d: round(n / 3, 1) for d, n in consumption_by_drug.items()}

    # 在途：订单明细剩余未到货数量（状态过滤）
    in_transit = dict(db.execute(
        select(PurchaseOrderDetail.drug_id,
               func.sum(PurchaseOrderDetail.order_num - PurchaseOrderDetail.arrived_num))
        .join(PurchaseOrder, PurchaseOrder.order_id == PurchaseOrderDetail.order_id)
        .where(PurchaseOrder.status.in_(IN_TRANSIT_STATUSES))
        .group_by(PurchaseOrderDetail.drug_id)
    ).all())

    # 可用库存：未过期批次按药品汇总
    available = dict(db.execute(
        select(DrugBatch.drug_id, func.coalesce(func.sum(DrugBatch.stock_num), 0))
        .where(DrugBatch.is_expired == False)  # noqa: E712  SQLAlchemy 需要显式 == False
        .group_by(DrugBatch.drug_id)
    ).all())

    items = []
    for drug in db.scalars(select(DrugInfo).where(DrugInfo.status == "启用",
                                                  DrugInfo.is_deleted == False)).all():  # noqa: E712
        need = (float(drug.threshold or 0)
                + float(monthly.get(drug.drug_id, 0)) * PURCHASE_CYCLE_DAYS / 30
                - float(available.get(drug.drug_id, 0))
                - float(in_transit.get(drug.drug_id, 0)))
        if need <= 0:
            continue
        # 向上取整为整数建议量
        suggested = int(need) + (0 if need == int(need) else 1)
        items.append({
            "drug_id": drug.drug_id,
            "generic_name": drug.generic_name,
            "spec": drug.spec,
            "min_unit": drug.min_unit,
            "manufacturer": drug.manufacturer,
            "threshold": drug.threshold,
            "available": available.get(drug.drug_id, 0),
            "in_transit": in_transit.get(drug.drug_id, 0),
            "monthly_consumption": monthly.get(drug.drug_id, 0),
            "suggested_num": suggested,
        })
    items.sort(key=lambda i: -i["suggested_num"])
    return items
