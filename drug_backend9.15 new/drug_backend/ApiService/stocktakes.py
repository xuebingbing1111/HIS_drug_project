"""库存盘点（SRS 3.5.4）—— 快照锁账、实盘差异、审批联动盘盈盘亏

流程：创建（立即快照当前批次账面）→ 可选盘点锁定 → 录实盘 → 提交差异
      → 审批通过（解锁后逐快照盘盈入库/盘亏出库）→ 已完成。
盈亏金额超 AUDIT_APPROVE_THRESHOLD 必须 director 审批。
"""
from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from SysCore import inventory
from config.globalConfig import AUDIT_APPROVE_THRESHOLD
from config.database import get_db
from deps import require_role
from models.models_drug import (DrugBatch, DrugInfo, InventorySnapshot, Stocktake, User,
                    Warehouse)
from businessLogicModel.PurchaseModel import (StocktakeActualRequest, StocktakeAuditRequest,
                     StocktakeCreate, StocktakeLockRequest)
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/stocktakes", tags=["库存盘点"])


@router.post("")
def create_stocktake(payload: StocktakeCreate, request: Request,
                     db: Session = Depends(get_db),
                     _: User = Depends(require_role("warehouse_admin"))):
    """创建盘点单：全盘（全部批次）或抽盘（指定药品的批次）；立即生成快照"""
    w = db.get(Warehouse, payload.warehouse_id)
    if not w or w.status != "启用":
        raise BizError("库房不存在或已停用")
    q = select(DrugBatch).where(DrugBatch.warehouse_id == payload.warehouse_id)
    if payload.take_type == "抽盘":
        if not payload.drug_ids:
            raise BizError("抽盘必须指定药品列表")
        q = q.where(DrugBatch.drug_id.in_(payload.drug_ids))
    batches = db.scalars(q).all()
    if not batches:
        raise BizError("没有可盘点的批次")
    s = Stocktake(stocktake_no=f"TMP{uuid4().hex[:16]}",
                  warehouse_id=payload.warehouse_id, take_type=payload.take_type,
                  reason=payload.reason, creator_id=request.state.user.user_id)
    db.add(s)
    db.flush()
    s.stocktake_no = f"ST{s.stocktake_id:06d}"  # 盘点单号 = ST + 6位ID
    for b in batches:
        db.add(InventorySnapshot(stocktake_id=s.stocktake_id, batch_id=b.batch_id,
                                 drug_id=b.drug_id, batch_no=b.batch_no,
                                 valid_date=b.valid_date, book_num=b.stock_num))
    write_log(db, request, "新增", "库存盘点",
                    f"创建盘点单 {s.stocktake_no}（{payload.take_type}，{len(batches)}个批次）")
    db.commit()
    return ok(_out(db, s), "盘点单已创建（盘点中）")


@router.get("")
def list_stocktakes(status: str = "", page: int = Query(1, ge=1),
                    page_size: int = Query(20, ge=1, le=100),
                    db: Session = Depends(get_db),
                    _: User = Depends(require_role("warehouse_admin", "director"))):
    """盘点单列表：状态过滤 + 分页"""
    q = select(Stocktake)
    if status:
        q = q.where(Stocktake.status == status)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.order_by(Stocktake.stocktake_id.desc())
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(db, s) for s in items], "total": total})


@router.get("/{sid}")
def get_stocktake(sid: int, db: Session = Depends(get_db),
                  _: User = Depends(require_role("warehouse_admin", "director"))):
    """盘点单详情：快照 + 实盘 + 差异（实时计算）"""
    s = _get(db, sid)
    return ok(_out(db, s))


@router.post("/{sid}/lock")
def toggle_lock(sid: int, payload: StocktakeLockRequest, request: Request,
                db: Session = Depends(get_db),
                _: User = Depends(require_role("warehouse_admin"))):
    """盘点锁定开关：锁定后该库房禁止出入库（SRS 3.5.4）"""
    s = _get(db, sid)
    if s.status not in ("盘点中", "待审批"):
        raise BizError(f"盘点单状态为 {s.status}，不能切换锁定")
    s.is_locked = payload.locked
    write_log(db, request, "修改", "库存盘点",
                    f"盘点单 {s.stocktake_no} 锁定={payload.locked}")
    db.commit()
    return ok(_out(db, s))


@router.put("/{sid}/actual")
def record_actual(sid: int, payload: StocktakeActualRequest, request: Request,
                  db: Session = Depends(get_db),
                  _: User = Depends(require_role("warehouse_admin"))):
    """录入实盘数量（盘点中/已驳回可录；差异原因同时保存）"""
    s = _get(db, sid)
    if s.status not in ("盘点中", "已驳回"):
        raise BizError(f"盘点单状态为 {s.status}，不能录入实盘")
    snap_map = {sn.snapshot_id: sn for sn in s.snapshots}
    for row in payload.items:
        sn = snap_map.get(row.snapshot_id)
        if not sn:
            raise BizError(f"快照 {row.snapshot_id} 不属于该盘点单")
        sn.actual_num = row.actual_num
    if payload.reason:
        s.reason = payload.reason
    db.commit()
    return ok(_out(db, s), "实盘已保存")


@router.post("/{sid}/submit")
def submit_stocktake(sid: int, request: Request, db: Session = Depends(get_db),
                     _: User = Depends(require_role("warehouse_admin"))):
    """提交差异审批：校验全部已盘并计算盈亏金额（按零售价）"""
    s = _get(db, sid)
    if s.status not in ("盘点中", "已驳回"):
        raise BizError(f"盘点单状态为 {s.status}，不能提交")
    if any(sn.actual_num is None for sn in s.snapshots):
        raise BizError("存在未录入实盘的批次，请先完成实盘录入")
    s.diff_amount = round(sum(
        abs(sn.actual_num - sn.book_num)
        * (db.get(DrugInfo, sn.drug_id).retail_price
           if db.get(DrugInfo, sn.drug_id) else 0)
        for sn in s.snapshots), 2)
    s.status = "待审批"
    write_log(db, request, "提交", "库存盘点",
                    f"盘点单 {s.stocktake_no} 提交审批（盈亏金额 {s.diff_amount}）")
    db.commit()
    return ok(_out(db, s), "已提交审批")


@router.post("/{sid}/audit")
def audit_stocktake(sid: int, payload: StocktakeAuditRequest, request: Request,
                    db: Session = Depends(get_db),
                    user: User = Depends(require_role("warehouse_admin", "director"))):
    """差异审批：approve 解锁→逐快照盘盈入库/盘亏出库；reject 驳回可重录"""
    s = _get(db, sid)
    if s.status != "待审批":
        raise BizError(f"盘点单状态为 {s.status}，不能审批")
    if payload.action == "approve" and s.diff_amount > AUDIT_APPROVE_THRESHOLD \
            and user.role != "director":
        raise BizError(f"盈亏金额 {s.diff_amount} 超过审批阈值 "
                       f"{AUDIT_APPROVE_THRESHOLD}，须由药学部主任审批", 403)
    if payload.action == "reject":
        s.status = "已驳回"
        s.auditor_id = user.user_id
        write_log(db, request, "驳回", "库存盘点", f"驳回盘点单 {s.stocktake_no}")
        db.commit()
        return ok(_out(db, s), "已驳回（可修改实盘后重新提交）")
    # ── 审批通过：先解锁（避免自锁），再逐快照盘盈入/盘亏出 ──
    s.is_locked = False
    db.flush()  # 解锁立即可见（inventory 校验读库）
    s.status = "已完成"
    s.auditor_id = user.user_id
    s.finished_at = datetime.now()
    for sn in s.snapshots:
        diff = (sn.actual_num or 0) - sn.book_num
        if diff > 0:
            # 盘盈：同批号效期入库
            inventory.inbound(db, drug_id=sn.drug_id, warehouse_id=s.warehouse_id,
                              batch_no=sn.batch_no, valid_date=sn.valid_date,
                              num=diff, biz_type="盘盈入库",
                              biz_doc_no=s.stocktake_no, user=user)
        elif diff < 0:
            # 盘亏：指定批次出库（过期批次会被拦截，需先走报损流程）
            inventory.outbound_batch(db, batch_id=sn.batch_id, num=-diff,
                                     biz_type="盘亏出库",
                                     biz_doc_no=s.stocktake_no, user=user)
    write_log(db, request, "审批", "库存盘点",
                    f"盘点单 {s.stocktake_no} 审批通过，账实已调整")
    db.commit()
    return ok(_out(db, s), "审批通过，账实已调整")


def _get(db: Session, sid: int) -> Stocktake:
    """取盘点单"""
    s = db.get(Stocktake, sid)
    if not s:
        raise BizError("盘点单不存在")
    return s


def _out(db: Session, s: Stocktake) -> dict:
    """盘点单输出：快照明细（账面/实盘/差异实时计算）"""
    w = db.get(Warehouse, s.warehouse_id)
    return {
        "stocktake_id": s.stocktake_id, "stocktake_no": s.stocktake_no,
        "warehouse_id": s.warehouse_id, "warehouse_name": w.warehouse_name if w else "",
        "take_type": s.take_type, "status": s.status, "is_locked": s.is_locked,
        "diff_amount": s.diff_amount, "reason": s.reason,
        "creator_id": s.creator_id, "auditor_id": s.auditor_id,
        "created_at": s.created_at, "finished_at": s.finished_at,
        "snapshots": [{
            "snapshot_id": sn.snapshot_id, "batch_id": sn.batch_id,
            "drug_id": sn.drug_id,
            "drug_name": db.get(DrugInfo, sn.drug_id).generic_name
                         if db.get(DrugInfo, sn.drug_id) else "",
            "batch_no": sn.batch_no, "valid_date": sn.valid_date,
            "book_num": sn.book_num, "actual_num": sn.actual_num,
            "diff": (sn.actual_num - sn.book_num) if sn.actual_num is not None else None,
        } for sn in s.snapshots],
    }
