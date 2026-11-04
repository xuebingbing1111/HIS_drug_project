"""采购退货（SRS 3.4.4）—— 出库单模式：创建(待复核)→复核→扣库存写流水

流程：选择药库内批次 + 退货数量 + 原因 → 保存出库单（供应商退货出库类型）
      → 复核通过 → services.inventory.outbound_batch 精确扣批次库存。
"""
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from SysCore import inventory
from config.database import get_db
from deps import require_role
from models.models_drug import (DrugBatch, DrugInfo, OutboundDetail, OutboundOrder,
                    SupplierInfo, User, Warehouse)
from businessLogicModel.PurchaseModel import PurchaseReturnCreate, ReviewRequest
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/purchase-returns", tags=["采购退货"])
@router.post("")
def create_return(payload: PurchaseReturnCreate, request: Request,
                  db: Session = Depends(get_db),
                  _: User = Depends(require_role("warehouse_admin"))):
    """创建退货单（待复核）：批次属于该库房、库存充足、未过期"""
    wh = db.get(Warehouse, payload.warehouse_id)
    if not wh or wh.status != "启用":
        raise BizError("库房不存在或已停用")
    if payload.supplier_id:
        s = db.get(SupplierInfo, payload.supplier_id)
        if not s or s.is_deleted:
            raise BizError("供应商不存在")
    inventory.sync_expired_flags(db)
    for row in payload.details:
        b = db.get(DrugBatch, row.batch_id)
        if not b or b.warehouse_id != payload.warehouse_id:
            raise BizError(f"批次 {row.batch_id} 不存在或不属于该库房")
        if b.is_expired:
            raise BizError("过期药品禁止退货出库，仅可报损处理")
        if b.stock_num < row.num:
            raise BizError(f"批次库存不足：可用 {b.stock_num}，需退 {row.num}")
    # outbound_no 非空约束：先占位插入，flush 后改为正式单号
    o = OutboundOrder(outbound_no=f"TMP{uuid4().hex[:16]}",
                      warehouse_id=payload.warehouse_id,
                      outbound_type="供应商退货出库", reason=payload.reason,
                      supplier_id=payload.supplier_id,
                      creator_id=request.state.user.user_id)
    db.add(o)
    db.flush()
    o.outbound_no = f"RT{o.outbound_id:06d}"  # 退货单号 = RT + 6位ID
    for row in payload.details:
        b = db.get(DrugBatch, row.batch_id)
        db.add(OutboundDetail(outbound_id=o.outbound_id, batch_id=row.batch_id,
                              drug_id=b.drug_id, outbound_num=row.num))
    write_log(db, request, "新增", "采购退货", f"创建退货单 {o.outbound_no}")
    db.commit()
    return ok(_out(db, o), "退货单已保存（待复核）")


@router.get("")
def list_returns(status: str = "", page: int = Query(1, ge=1),
                 page_size: int = Query(20, ge=1, le=100),
                 db: Session = Depends(get_db),
                 _: User = Depends(require_role("warehouse_admin", "director"))):
    """退货单列表：状态过滤 + 分页（仅采购退货类型）"""
    q = select(OutboundOrder).where(OutboundOrder.is_deleted == False,  # noqa: E712
                                     OutboundOrder.outbound_type == "供应商退货出库")
    if status:
        q = q.where(OutboundOrder.status == status)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.order_by(OutboundOrder.outbound_id.desc())
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(db, o) for o in items], "total": total})


@router.get("/{rid}")
def get_return(rid: int, db: Session = Depends(get_db),
               _: User = Depends(require_role("warehouse_admin", "director"))):
    """退货单详情"""
    o = _get(db, rid)
    return ok(_out(db, o))


@router.post("/{rid}/review")
def review_return(rid: int, payload: ReviewRequest, request: Request,
                  db: Session = Depends(get_db),
                  _: User = Depends(require_role("warehouse_admin", "director"))):
    """复核退货单：approve 逐明细扣库存写流水；reject 驳回"""
    o = _get(db, rid)
    if o.status != "待复核":
        raise BizError(f"退货单状态为 {o.status}，不能复核")
    if payload.action == "reject":
        o.status = "已驳回"
        o.reviewer_id = request.state.user.user_id
        write_log(db, request, "驳回", "采购退货", f"驳回退货单 {o.outbound_no}")
        db.commit()
        return ok(_out(db, o), "已驳回")
    o.status = "已复核"
    o.reviewer_id = request.state.user.user_id
    for det in db.scalars(select(OutboundDetail)
                          .where(OutboundDetail.outbound_id == o.outbound_id)).all():
        inventory.outbound_batch(db, batch_id=det.batch_id, num=det.outbound_num,
                                 biz_type="供应商退货出库", biz_doc_no=o.outbound_no,
                                 user=request.state.user)
    write_log(db, request, "复核", "采购退货", f"退货单 {o.outbound_no} 复核通过")
    db.commit()
    return ok(_out(db, o), "复核通过，库存已扣减")


def _get(db: Session, rid: int) -> OutboundOrder:
    """取退货单（含软删除与类型过滤）"""
    o = db.get(OutboundOrder, rid)
    if not o or o.is_deleted or o.outbound_type != "供应商退货出库":
        raise BizError("退货单不存在")
    return o


def _out(db: Session, o: OutboundOrder) -> dict:
    """退货单输出：明细（批号/药品名）+ 库房/供应商名"""
    w = db.get(Warehouse, o.warehouse_id)
    s = db.get(SupplierInfo, o.supplier_id) if o.supplier_id else None
    details = db.scalars(select(OutboundDetail)
                         .where(OutboundDetail.outbound_id == o.outbound_id)).all()
    return {
        "outbound_id": o.outbound_id, "outbound_no": o.outbound_no,
        "warehouse_id": o.warehouse_id, "warehouse_name": w.warehouse_name if w else "",
        "outbound_type": o.outbound_type, "status": o.status, "reason": o.reason,
        "supplier_id": o.supplier_id, "supplier_name": s.name if s else "",
        "creator_id": o.creator_id, "reviewer_id": o.reviewer_id,
        "created_at": o.created_at,
        "details": [{
            "detail_id": d.detail_id, "batch_id": d.batch_id,
            "drug_id": d.drug_id,
            "drug_name": db.get(DrugInfo, d.drug_id).generic_name
                         if db.get(DrugInfo, d.drug_id) else "",
            "batch_no": db.get(DrugBatch, d.batch_id).batch_no
                        if db.get(DrugBatch, d.batch_id) else "",
            "outbound_num": d.outbound_num,
        } for d in details],
    }
