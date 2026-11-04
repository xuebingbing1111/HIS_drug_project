"""药房请领与库房调拨（SRS 3.5.3）—— 审核=出库、接收=入库、超期作废回滚

状态机：草稿→待审核→（approve：FEFO 扣药库库存+落出库单批次明细）→已出库
       →（receive：按出库单批次同批入药房）→已完成
       已出库超3天未接收 → 已作废（查询时自动判定并回滚药库库存）
在途库存（已出库未接收）不计入药房可用库存。
"""
from datetime import datetime, timedelta
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from SysCore import inventory
from config.database import get_db
from deps import require_role
from models.models_drug import (DrugApply, DrugApplyDetail, DrugBatch, DrugInfo,
                    OutboundDetail, OutboundOrder, User, Warehouse)
from businessLogicModel.PurchaseModel import ApplyAuditRequest, ApplyCreate
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/applies", tags=["请领调拨"])

# 药房类型（申请方合法类型）；供货方必须为药库
PHARMACY_TYPES = ("门诊药房", "住院药房", "急诊药房")
# 在途有效期（天）：超期未接收自动作废（SRS 3.5.3：调拨单有效期3天）
TRANSFER_TTL_DAYS = 3


@router.post("")
def create_apply(payload: ApplyCreate, request: Request,
                 db: Session = Depends(get_db),
                 _: User = Depends(require_role("outpatient_pharmacist",
                                                "inpatient_pharmacist",
                                                "warehouse_admin"))):
    """创建请领单（草稿）：申请方须为药房类型、供货方须为药库类型；药品启用"""
    pha = db.get(Warehouse, payload.apply_warehouse_id)
    store = db.get(Warehouse, payload.target_warehouse_id)
    if not pha or pha.status != "启用":
        raise BizError("申请药房不存在或已停用")
    if pha.warehouse_type not in PHARMACY_TYPES:
        raise BizError("申请方必须为药房类型库房")
    if not store or store.status != "启用" or store.warehouse_type != "药库":
        raise BizError("供货方必须为药库类型库房")
    for row in payload.details:
        drug = db.get(DrugInfo, row.drug_id)
        if not drug or drug.is_deleted or drug.status != "启用":
            raise BizError(f"药品 {row.drug_id} 不存在或已停用")
    a = DrugApply(apply_no=f"TMP{uuid4().hex[:16]}",
                  apply_warehouse_id=payload.apply_warehouse_id,
                  target_warehouse_id=payload.target_warehouse_id,
                  apply_user_id=request.state.user.user_id, remark=payload.remark)
    db.add(a)
    db.flush()
    a.apply_no = f"AP{a.apply_id:06d}"  # 请领单号 = AP + 6位ID
    for row in payload.details:
        db.add(DrugApplyDetail(apply_id=a.apply_id, drug_id=row.drug_id,
                               apply_num=row.apply_num))
    write_log(db, request, "新增", "请领调拨", f"创建请领单 {a.apply_no}")
    db.commit()
    return ok(_out(db, a), "请领单已创建（草稿）")


@router.get("")
def list_applies(status: str = "", page: int = Query(1, ge=1),
                 page_size: int = Query(20, ge=1, le=100),
                 db: Session = Depends(get_db),
                 _: User = Depends(require_role("outpatient_pharmacist",
                                                "inpatient_pharmacist",
                                                "warehouse_admin", "director"))):
    """请领单列表：查询前先自动作废超期在途单（SRS 3.5.3）"""
    void_expired(db)
    q = select(DrugApply).where(DrugApply.is_deleted == False)  # noqa: E712
    if status:
        q = q.where(DrugApply.status == status)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.order_by(DrugApply.apply_id.desc())
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(db, a) for a in items], "total": total})


@router.get("/{aid}")
def get_apply(aid: int, db: Session = Depends(get_db),
              _: User = Depends(require_role("outpatient_pharmacist",
                                             "inpatient_pharmacist",
                                             "warehouse_admin", "director"))):
    """请领单详情（含出库批次明细，接收页展示用）"""
    void_expired(db)
    a = _get(db, aid)
    return ok(_out(db, a))


@router.post("/{aid}/submit")
def submit_apply(aid: int, request: Request, db: Session = Depends(get_db),
                 _: User = Depends(require_role("outpatient_pharmacist",
                                                "inpatient_pharmacist",
                                                "warehouse_admin"))):
    """提交审核：草稿/已驳回 → 待审核"""
    a = _get(db, aid)
    if a.status not in ("草稿", "已驳回"):
        raise BizError(f"请领单状态为 {a.status}，不能提交")
    a.status = "待审核"
    write_log(db, request, "状态变更", "请领调拨", f"请领单 {a.apply_no} 提交审核")
    db.commit()
    return ok(_out(db, a), "已提交审核")


@router.post("/{aid}/audit")
def audit_apply(aid: int, payload: ApplyAuditRequest, request: Request,
                db: Session = Depends(get_db),
                _: User = Depends(require_role("warehouse_admin"))):
    """药库审核：approve 按实发量 FEFO 扣药库库存并落出库单（状态→已出库）；reject 驳回"""
    a = _get(db, aid)
    if a.status != "待审核":
        raise BizError(f"请领单状态为 {a.status}，不能审核")
    if payload.action == "reject":
        a.status = "已驳回"
        a.audit_user_id = request.state.user.user_id
        write_log(db, request, "驳回", "请领调拨", f"驳回请领单 {a.apply_no}")
        db.commit()
        return ok(_out(db, a), "已驳回")
    # ── 审核通过：逐明细 FEFO 出库（缺省按申请量；可改小）并落出库单批次明细 ──
    override = {r.detail_id: r.real_send_num for r in payload.details}
    outbound_order = OutboundOrder(
        outbound_no=f"TMP{uuid4().hex[:16]}", warehouse_id=a.target_warehouse_id,
        outbound_type="药房调拨出库", creator_id=request.state.user.user_id,
        reviewer_id=request.state.user.user_id, apply_id=a.apply_id)
    db.add(outbound_order)
    db.flush()
    outbound_order.outbound_no = f"RT{outbound_order.outbound_id:06d}"
    for d in a.details:
        real = override.get(d.detail_id, d.apply_num)
        if real > d.apply_num:
            raise BizError(f"实发数量 {real} 不能超过申请数量 {d.apply_num}")
        results = inventory.outbound(db, drug_id=d.drug_id,
                                     warehouse_id=a.target_warehouse_id, num=real,
                                     biz_type="药房调拨出库",
                                     biz_doc_no=a.apply_no, user=request.state.user)
        d.real_send_num = real
        for r in results:  # 批次明细落入出库单（接收时同批入库）
            db.add(OutboundDetail(outbound_id=outbound_order.outbound_id,
                                  batch_id=r["batch"].batch_id, drug_id=d.drug_id,
                                  outbound_num=abs(r["transaction"].change_num)))
    a.status = "已出库"
    a.audit_user_id = request.state.user.user_id
    a.outbound_at = datetime.now()  # 在途3天计时起点
    write_log(db, request, "审核", "请领调拨",
                    f"请领单 {a.apply_no} 审核出库（出库单 {outbound_order.outbound_no}）")
    db.commit()
    return ok(_out(db, a), "审核通过，已出库（在途）")


@router.post("/{aid}/receive")
def receive_apply(aid: int, request: Request, db: Session = Depends(get_db),
                  _: User = Depends(require_role("outpatient_pharmacist",
                                                 "inpatient_pharmacist",
                                                 "warehouse_admin"))):
    """药房确认接收：按出库单批次同批号同效期入药房库存（状态→已完成）"""
    a = _get(db, aid)
    if a.status != "已出库":
        raise BizError(f"请领单状态为 {a.status}，不能接收")
    outbound_order = db.scalar(select(OutboundOrder).where(
        OutboundOrder.apply_id == a.apply_id))
    for det in outbound_order.details:
        b = db.get(DrugBatch, det.batch_id)
        inventory.inbound(db, drug_id=det.drug_id,
                          warehouse_id=a.apply_warehouse_id,
                          batch_no=b.batch_no, valid_date=b.valid_date,
                          num=det.outbound_num, biz_type="调拨入库",
                          biz_doc_no=a.apply_no, user=request.state.user)
    a.status = "已完成"
    write_log(db, request, "接收", "请领调拨",
                    f"请领单 {a.apply_no} 药房确认接收，库存已入账")
    db.commit()
    return ok(_out(db, a), "接收完成，库存已入账")


def void_expired(db: Session) -> int:
    """超期在途请领单自动作废（查询时调用）：回滚药库库存（同批号效期）"""
    deadline = datetime.now() - timedelta(days=TRANSFER_TTL_DAYS)
    expired = db.scalars(select(DrugApply).where(
        DrugApply.status == "已出库",
        DrugApply.outbound_at <= deadline)).all()
    for a in expired:
        outbound_order = db.scalar(select(OutboundOrder).where(
            OutboundOrder.apply_id == a.apply_id))
        for det in outbound_order.details:
            b = db.get(DrugBatch, det.batch_id)
            inventory.inbound(db, drug_id=det.drug_id,
                              warehouse_id=a.target_warehouse_id,
                              batch_no=b.batch_no, valid_date=b.valid_date,
                              num=det.outbound_num, biz_type="调拨入库",
                              biz_doc_no=f"{a.apply_no}VOID")
        a.status = "已作废"
        db.commit()
    return len(expired)


def _get(db: Session, aid: int) -> DrugApply:
    """取请领单（含软删除过滤）"""
    a = db.get(DrugApply, aid)
    if not a or a.is_deleted:
        raise BizError("请领单不存在")
    return a


def _out(db: Session, a: DrugApply) -> dict:
    """请领单输出：明细（药品名/申请/实发）+ 双方库名 + 出库批次明细（在途批次）"""
    pha = db.get(Warehouse, a.apply_warehouse_id)
    store = db.get(Warehouse, a.target_warehouse_id)
    outbound_order = db.scalar(select(OutboundOrder).where(
        OutboundOrder.apply_id == a.apply_id))
    outbound_batches = []
    if outbound_order:
        for det in outbound_order.details:
            b = db.get(DrugBatch, det.batch_id)
            if b:
                outbound_batches.append({"batch_no": b.batch_no,
                                         "valid_date": b.valid_date,
                                         "num": det.outbound_num})
    return {
        "apply_id": a.apply_id, "apply_no": a.apply_no,
        "apply_warehouse_id": a.apply_warehouse_id,
        "apply_warehouse_name": pha.warehouse_name if pha else "",
        "target_warehouse_id": a.target_warehouse_id,
        "target_warehouse_name": store.warehouse_name if store else "",
        "status": a.status, "remark": a.remark,
        "apply_user_id": a.apply_user_id, "audit_user_id": a.audit_user_id,
        "outbound_at": a.outbound_at, "created_at": a.created_at,
        "details": [{
            "detail_id": d.detail_id, "drug_id": d.drug_id,
            "drug_name": db.get(DrugInfo, d.drug_id).generic_name
                         if db.get(DrugInfo, d.drug_id) else "",
            "apply_num": d.apply_num, "real_send_num": d.real_send_num,
        } for d in a.details],
        "outbound_batches": outbound_batches,
    }
