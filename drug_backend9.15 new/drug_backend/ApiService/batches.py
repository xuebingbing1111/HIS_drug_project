"""批次库存管理（SRS 3.5.1/3.5.2）—— 阶段2：查询 + 手工入出库建账

阶段说明：
- 期初入库 / 科室领用出库 是阶段2的手工端点，用于系统建账与 FEFO 验证
- 阶段3-4 的采购入库/调拨/盘点/报损等单据流程，审核后统一调用 services.inventory
- 所有库存变更必经 services.inventory（更新 drug_batch + 追加流水），保证账实一致
"""
from datetime import date, datetime

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from SysCore import inventory
from config.globalConfig import OUTBOUND_STRATEGY
from config.database import get_db
from deps import get_current_user, require_role
from models.models_drug import DrugBatch, DrugInfo, User, Warehouse
from businessLogicModel.businessModel import (BatchInboundRequest, BatchOutboundRequest, INBOUND_TYPES,
                     OUTBOUND_TYPES)
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/batches", tags=["批次库存"])


@router.get("")
def list_batches(keyword: str = "", drug_id: int | None = None,
                 warehouse_id: int | None = None, is_expired: bool | None = None,
                 page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                 db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """批次库存查询（SRS 3.5.7）：先同步过期标志再查询，保证状态准确"""
    inventory.sync_expired_flags(db)
    db.commit()  # 持久化过期标志变更（无变更时为空提交）
    # 联表药品字典支持按通用名/商品名搜索
    q = select(DrugBatch).join(DrugInfo, DrugInfo.drug_id == DrugBatch.drug_id)
    if keyword:
        q = q.where(DrugInfo.generic_name.contains(keyword)
                    | DrugInfo.trade_name.contains(keyword))
    if drug_id:
        q = q.where(DrugBatch.drug_id == drug_id)
    if warehouse_id:
        q = q.where(DrugBatch.warehouse_id == warehouse_id)
    if is_expired is not None:
        q = q.where(DrugBatch.is_expired == is_expired)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    batches = db.scalars(q.order_by(DrugBatch.batch_id.desc())
                         .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(b, db) for b in batches], "total": total})


@router.post("/inbound")
def manual_inbound(payload: BatchInboundRequest, request: Request,
                   db: Session = Depends(get_db),
                   _: User = Depends(require_role("warehouse_admin"))):
    """期初入库（阶段2手工建账）：新增/累加批次库存并写流水"""
    drug = db.get(DrugInfo, payload.drug_id)
    if not drug or drug.is_deleted:
        raise BizError("药品不存在")
    if drug.status != "启用":
        raise BizError("药品已停用，不能入库")
    warehouse = db.get(Warehouse, payload.warehouse_id)
    if not warehouse or warehouse.status != "启用":
        raise BizError("库房不存在或已停用")
    # 过期或当天到期的批次没有入库意义（SRS：过期只允许报损出库）
    if payload.valid_date <= date.today():
        raise BizError("该批次已过期或当天到期，不允许入库")
    result = inventory.inbound(
        db, drug_id=payload.drug_id, warehouse_id=payload.warehouse_id,
        batch_no=payload.batch_no, valid_date=payload.valid_date, num=payload.num,
        biz_type="期初入库", user=request.state.user,
        storage_location=payload.storage_location,
    )
    write_log(db, request, "入库", "批次库存",
                    f"期初入库 {drug.generic_name} 批号{payload.batch_no} × {payload.num}")
    db.commit()
    return ok(_out(result["batch"], db), "入库成功")


@router.post("/outbound")
def manual_outbound(payload: BatchOutboundRequest, request: Request,
                    db: Session = Depends(get_db),
                    _: User = Depends(require_role("warehouse_admin"))):
    """科室领用出库（阶段2手工端点）：FEFO 扣减，过期批次自动拦截"""
    if payload.biz_type not in OUTBOUND_TYPES:
        raise BizError("无效出库类型")
    drug = db.get(DrugInfo, payload.drug_id)
    if not drug or drug.is_deleted:
        raise BizError("药品不存在")
    warehouse = db.get(Warehouse, payload.warehouse_id)
    if not warehouse or warehouse.status != "启用":
        raise BizError("库房不存在或已停用")
    # 阶段2手工出库无正式单据号，按时间戳生成临时单据号便于流水追溯
    biz_doc_no = f"MANUAL{datetime.now():%Y%m%d%H%M%S}"
    results = inventory.outbound(
        db, drug_id=payload.drug_id, warehouse_id=payload.warehouse_id,
        num=payload.num, biz_type=payload.biz_type, biz_doc_no=biz_doc_no,
        user=request.state.user,
    )
    write_log(db, request, "出库", "批次库存",
                    f"{payload.biz_type} {drug.generic_name} × {payload.num}（单据号 {biz_doc_no}）")
    db.commit()
    # 返回扣减明细：前端展示 FEFO 扣了哪些批次
    data = {
        "biz_doc_no": biz_doc_no,
        "strategy": OUTBOUND_STRATEGY,
        "transactions": [{
            "batch_id": r["batch"].batch_id,
            "batch_no": r["batch"].batch_no,
            "valid_date": r["batch"].valid_date,
            "change_num": r["transaction"].change_num,
            "after_num": r["transaction"].after_num,
        } for r in results],
    }
    return ok(data, "出库成功")


def _out(b: DrugBatch, db: Session) -> dict:
    """批次输出：补充药品/库房名称、剩余天数、效期状态（后端统一计算，前端仅展示）"""
    drug = db.get(DrugInfo, b.drug_id)
    warehouse = db.get(Warehouse, b.warehouse_id)
    today = date.today()
    remain = (b.valid_date - today).days  # 剩余天数（负数=已过期）
    # 效期状态分级：已过期 < 临期(30天) < 近效期(药品预警天数) < 正常
    if remain < 0:
        expiry_status = "已过期"
    elif remain <= 30:
        expiry_status = "临期"
    elif remain <= (drug.expiry_alert_days if drug else 180):
        expiry_status = "近效期"
    else:
        expiry_status = "正常"
    return {
        "batch_id": b.batch_id,
        "drug_id": b.drug_id,
        "drug_name": drug.generic_name if drug else "",
        "spec": drug.spec if drug else "",
        "warehouse_id": b.warehouse_id,
        "warehouse_name": warehouse.warehouse_name if warehouse else "",
        "batch_no": b.batch_no,
        "valid_date": b.valid_date,
        "stock_num": b.stock_num,
        "is_expired": b.is_expired,
        "remain_days": remain,
        "expiry_status": expiry_status,
        "storage_location": b.storage_location,
        "created_at": b.created_at,
    }
