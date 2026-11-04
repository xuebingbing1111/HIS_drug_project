"""采购验收入库（SRS 3.4.3）—— 保存≠入库；审核通过才动库存

审核通过时逐明细执行（单事务，任一步失败全部回滚）：
  1. services.inventory.inbound 增加批次库存 + 写流水（biz_type=采购入库）
  2. 追溯码逐码写入 trace_code_record（20位校验）
  3. 订单明细 arrived_num 累计；订单状态联动（全部到货→已完成，否则部分收货）
"""
from datetime import date
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from SysCore import inventory
from config.database import get_db
from deps import require_role
from models.models_drug import (DrugInfo, InboundDetail, InboundOrder,
                    PurchaseOrder, PurchaseOrderDetail, SupplierInfo,
                    TraceCodeRecord, User, Warehouse)
from businessLogicModel.PurchaseModel import AuditRequest, InboundCreate
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/inbound", tags=["验收入库"])

# 可验收的订单状态（SRS：已批准/采购中/部分收货；草稿/待审批/驳回/取消不可）
RECEIVABLE = ("已批准", "采购中", "部分收货")


@router.post("")
def create_inbound(payload: InboundCreate, request: Request,
                   db: Session = Depends(get_db),
                   _: User = Depends(require_role("warehouse_admin"))):
    """创建入库单（待审核）：带出订单明细校验（药品一致、实收≤剩余、效期>今天）"""
    order = db.get(PurchaseOrder, payload.order_id)
    if not order or order.is_deleted:
        raise BizError("采购订单不存在")
    if order.status not in RECEIVABLE:
        raise BizError(f"订单状态为 {order.status}，不能验收入库")
    wh = db.get(Warehouse, payload.warehouse_id)
    if not wh or wh.status != "启用":
        raise BizError("库房不存在或已停用")
    # 明细校验：订单行存在、剩余量足够、效期合法（药品从订单明细推导，无需前端传）
    order_details = {d.detail_id: d for d in db.scalars(
        select(PurchaseOrderDetail)
        .where(PurchaseOrderDetail.order_id == order.order_id)).all()}
    for row in payload.details:
        od = order_details.get(row.order_detail_id)
        if not od:
            raise BizError(f"订单明细 {row.order_detail_id} 不属于该订单")
        remaining = od.order_num - od.arrived_num
        if row.inbound_num > remaining:
            raise BizError(f"实收数量 {row.inbound_num} 超过订单剩余量 {remaining}")
        if row.valid_date <= date.today():
            raise BizError(f"批号 {row.batch_no} 已过期或当天到期，不允许入库")
    # inbound_no 非空约束：先用临时唯一占位符插入，flush 后改为正式单号
    ib = InboundOrder(inbound_no=f"TMP{uuid4().hex[:16]}",
                      order_id=order.order_id, supplier_id=order.supplier_id,
                      warehouse_id=payload.warehouse_id, inbound_type="采购入库",
                      remark=payload.remark, creator_id=request.state.user.user_id)
    db.add(ib)
    db.flush()
    ib.inbound_no = f"IN{ib.inbound_id:06d}"  # 入库单号 = IN + 6位ID
    for row in payload.details:
        od = order_details[row.order_detail_id]
        db.add(InboundDetail(inbound_id=ib.inbound_id, order_detail_id=row.order_detail_id,
                             drug_id=od.drug_id, batch_no=row.batch_no,
                             valid_date=row.valid_date, inbound_num=row.inbound_num,
                             price=row.price, trace_codes=row.trace_codes))
    write_log(db, request, "新增", "验收入库", f"创建入库单 {ib.inbound_no}")
    db.commit()
    return ok(_out(db, ib), "入库单已保存（待审核）")


@router.get("")
def list_inbound(status: str = "", page: int = Query(1, ge=1),
                 page_size: int = Query(20, ge=1, le=100),
                 db: Session = Depends(get_db),
                 _: User = Depends(require_role("warehouse_admin", "director"))):
    """入库单列表：状态过滤 + 分页（含关联订单号，便于前端直接显示）"""
    q = select(InboundOrder).where(InboundOrder.is_deleted == False)  # noqa: E712
    if status:
        q = q.where(InboundOrder.status == status)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.order_by(InboundOrder.inbound_id.desc())
                      .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(db, i) for i in items], "total": total})


@router.get("/{iid}")
def get_inbound(iid: int, db: Session = Depends(get_db),
                _: User = Depends(require_role("warehouse_admin", "director"))):
    """入库单详情（含明细与关联订单号）"""
    ib = _get(db, iid)
    return ok(_out(db, ib))


@router.post("/{iid}/audit")
def audit_inbound(iid: int, payload: AuditRequest, request: Request,
                  db: Session = Depends(get_db),
                  _: User = Depends(require_role("warehouse_admin"))):
    """审核入库单：approve 动库存+追溯码+订单联动；reject 仅改状态"""
    ib = _get(db, iid)
    if ib.status != "待审核":
        raise BizError(f"入库单状态为 {ib.status}，不能审核")
    if payload.action == "reject":
        ib.status = "已驳回"
        ib.auditor_id = request.state.user.user_id
        write_log(db, request, "驳回", "验收入库", f"驳回入库单 {ib.inbound_no}")
        db.commit()
        return ok(_out(db, ib), "已驳回")
    # ── 审核通过：逐明细入库（单事务：任一步失败全部回滚） ──
    ib.status = "已审核"
    ib.auditor_id = request.state.user.user_id
    arrived_by_detail: dict[int, int] = {}  # 订单明细ID → 本次到货累计
    for det in db.scalars(select(InboundDetail)
                          .where(InboundDetail.inbound_id == ib.inbound_id)).all():
        result = inventory.inbound(db, drug_id=det.drug_id,
                                   warehouse_id=ib.warehouse_id,
                                   batch_no=det.batch_no, valid_date=det.valid_date,
                                   num=det.inbound_num, biz_type="采购入库",
                                   biz_doc_no=ib.inbound_no, user=request.state.user)
        # 追溯码逐码写入（20位校验），绑定刚生成/累加的批次
        if det.trace_codes:
            for code in (c.strip() for c in det.trace_codes.split(",") if c.strip()):
                if len(code) != 20:
                    raise BizError(f"追溯码 {code} 必须为20位")
                db.add(TraceCodeRecord(
                    batch_id=result["batch"].batch_id,
                    trace_code=code, inbound_no=ib.inbound_no))
        arrived_by_detail[det.order_detail_id] = \
            arrived_by_detail.get(det.order_detail_id, 0) + det.inbound_num
    # 订单明细到货累计 + 状态联动（全部到货→已完成，否则部分收货）
    order = db.get(PurchaseOrder, ib.order_id)
    for odid, num in arrived_by_detail.items():
        od = db.get(PurchaseOrderDetail, odid)
        od.arrived_num += num
    all_arrived = all(d.arrived_num >= d.order_num for d in order.details)
    order.status = "已完成" if all_arrived else "部分收货"
    write_log(db, request, "审核", "验收入库",
                    f"入库单 {ib.inbound_no} 审核通过，订单 {order.order_no} → {order.status}")
    db.commit()
    return ok(_out(db, ib), "审核通过，库存已更新")


def _get(db: Session, iid: int) -> InboundOrder:
    """取入库单（含软删除过滤）"""
    ib = db.get(InboundOrder, iid)
    if not ib or ib.is_deleted:
        raise BizError("入库单不存在")
    return ib


def _out(db: Session, i: InboundOrder) -> dict:
    """入库单输出：明细 + 供应商/库房名 + 关联订单号"""
    s = db.get(SupplierInfo, i.supplier_id) if i.supplier_id else None
    w = db.get(Warehouse, i.warehouse_id)
    order = db.get(PurchaseOrder, i.order_id) if i.order_id else None
    details = db.scalars(select(InboundDetail)
                         .where(InboundDetail.inbound_id == i.inbound_id)).all()
    return {
        "inbound_id": i.inbound_id, "inbound_no": i.inbound_no,
        "order_id": i.order_id, "order_no": order.order_no if order else "",
        "supplier_id": i.supplier_id,
        "supplier_name": s.name if s else "",
        "warehouse_id": i.warehouse_id, "warehouse_name": w.warehouse_name if w else "",
        "inbound_type": i.inbound_type, "status": i.status, "remark": i.remark,
        "creator_id": i.creator_id, "auditor_id": i.auditor_id, "created_at": i.created_at,
        "details": [{
            "detail_id": d.detail_id, "order_detail_id": d.order_detail_id,
            "drug_id": d.drug_id,
            "drug_name": db.get(DrugInfo, d.drug_id).generic_name
                         if db.get(DrugInfo, d.drug_id) else "",
            "batch_no": d.batch_no, "valid_date": d.valid_date,
            "inbound_num": d.inbound_num, "price": d.price,
            "trace_codes": d.trace_codes,
        } for d in details],
    }