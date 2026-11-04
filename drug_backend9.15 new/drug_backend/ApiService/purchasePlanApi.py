"""采购订单管理（SRS 3.4.2）—— 状态机 + 审批阈值 + 来源合规校验

状态机（业务层强制，非法跳转一律 400）：
  草稿 --submit--> 待审批 --approve--> 已批准 --cancel--> 已取消
                      --reject--> 已驳回 --submit--> 待审批（可修改后重提）
  已批准/采购中 --cancel--> 已取消
  采购中/部分收货/已完成 由验收入库联动（routers/inbound.py），本路由不改这些状态
"""
from datetime import date

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.globalConfig import AUDIT_APPROVE_THRESHOLD
from config.database import get_db
from deps import require_role
from models.models_drug import (DrugInfo, PurchaseOrder, PurchaseOrderDetail,
                    SupplierInfo, SupplierQualification, User)
from businessLogicModel.PurchaseModel import OrderAuditRequest, PurchaseOrderCreate, PurchaseOrderUpdate
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/purchase", tags=["采购订单"])

# 状态机转移表：{当前状态: {动作: 目标状态}}
ORDER_TRANSITIONS = {
    "草稿": {"submit": "待审批", "cancel": "已取消"},
    "已驳回": {"submit": "待审批", "cancel": "已取消"},
    "待审批": {"approve": "已批准", "reject": "已驳回"},
    "已批准": {"cancel": "已取消"},
    "采购中": {"cancel": "已取消"},
}
# 各状态可执行动作（列表/详情接口返回，前端按钮渲染依据）
ORDER_ACTIONS = {
    "草稿": ["submit", "cancel"], "已驳回": ["submit", "cancel"],
    "待审批": ["audit"], "已批准": ["cancel"], "采购中": ["cancel"],
}


def check_supplier_ok(db: Session, supplier_id: int) -> SupplierInfo:
    """新建订单校验：供应商存在、启用、无过期资质（在途订单不受阻断，SRS 3.3.2）"""
    s = db.get(SupplierInfo, supplier_id)
    if not s or s.is_deleted:
        raise BizError("供应商不存在")
    if s.status != "启用":
        raise BizError("供应商已停用，不能新建采购订单")
    expired = db.scalar(select(func.count()).select_from(SupplierQualification)
                        .where(SupplierQualification.supplier_id == supplier_id,
                               SupplierQualification.valid_until < date.today()))
    if expired:
        raise BizError("供应商存在过期资质，禁止新建采购订单，请先更新资质")
    return s


def _save_details(db: Session, order: PurchaseOrder, details: list) -> None:
    """整体替换订单明细并重算总金额（修改仅草稿/已驳回可用）"""
    for d in db.scalars(select(PurchaseOrderDetail)
                        .where(PurchaseOrderDetail.order_id == order.order_id)).all():
        db.delete(d)
    total = 0.0
    for row in details:
        drug = db.get(DrugInfo, row.drug_id)
        if not drug or drug.is_deleted or drug.status != "启用":
            raise BizError(f"药品 {row.drug_id} 不存在或已停用，不能采购")
        db.add(PurchaseOrderDetail(order_id=order.order_id, drug_id=row.drug_id,
                                   price=row.price, order_num=row.order_num))
        total += row.price * row.order_num
    order.total_amount = round(total, 2)


@router.post("")
def create_order(payload: PurchaseOrderCreate, request: Request,
                 db: Session = Depends(get_db),
                 _: User = Depends(require_role("warehouse_admin"))):
    """创建订单草稿：供应商合规校验 + 明细药品启用校验（验收 7.1.7）"""
    check_supplier_ok(db, payload.supplier_id)
    # order_no 非空约束：先用临时唯一占位符插入，flush 取到自增 ID 后再改为正式单号
    from uuid import uuid4
    order = PurchaseOrder(order_no=f"TMP{uuid4().hex[:16]}",
                          supplier_id=payload.supplier_id, remark=payload.remark,
                          creator_id=request.state.user.user_id)
    db.add(order)
    db.flush()  # 取自增 order_id
    order.order_no = f"PO{order.order_id:06d}"  # 订单号 = PO + 6位ID
    _save_details(db, order, payload.details)
    write_log(db, request, "新增", "采购订单", f"创建订单 {order.order_no}")
    db.commit()
    return ok(_out(db, order), "订单已创建（草稿）")


@router.get("")
def list_orders(status: str = "", supplier_id: int | None = None,
                page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                db: Session = Depends(get_db),
                _: User = Depends(require_role("warehouse_admin", "director"))):
    """订单列表：状态/供应商过滤 + 分页（含 actions 供前端渲染状态操作按钮）"""
    q = select(PurchaseOrder).where(PurchaseOrder.is_deleted == False)  # noqa: E712
    if status:
        q = q.where(PurchaseOrder.status == status)
    if supplier_id:
        q = q.where(PurchaseOrder.supplier_id == supplier_id)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    orders = db.scalars(q.order_by(PurchaseOrder.order_id.desc())
                        .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(db, o) for o in orders], "total": total})


@router.get("/{oid}")
def get_order(oid: int, db: Session = Depends(get_db),
              _: User = Depends(require_role("warehouse_admin", "director"))):
    """订单详情：明细 + 供应商名 + 当前状态可执行动作"""
    order = _get(db, oid)
    return ok(_out(db, order))


@router.patch("/{oid}")
def update_order(oid: int, payload: PurchaseOrderUpdate, request: Request,
                 db: Session = Depends(get_db),
                 _: User = Depends(require_role("warehouse_admin"))):
    """修改订单（仅草稿/已驳回；明细传了整体替换）"""
    order = _get(db, oid)
    if order.status not in ("草稿", "已驳回"):
        raise BizError("仅草稿或已驳回状态的订单可以修改")
    data = payload.model_dump(exclude_unset=True)
    if "supplier_id" in data and data["supplier_id"]:
        check_supplier_ok(db, data["supplier_id"])
        order.supplier_id = data["supplier_id"]
    if "remark" in data and data["remark"] is not None:
        order.remark = data["remark"]
    if data.get("details"):
        _save_details(db, order, payload.details)
    write_log(db, request, "修改", "采购订单", f"修改订单 {order.order_no}")
    db.commit()
    return ok(_out(db, order), "修改成功")


@router.post("/{oid}/submit")
def submit_order(oid: int, request: Request, db: Session = Depends(get_db),
                 _: User = Depends(require_role("warehouse_admin"))):
    """提交审批：草稿/已驳回 → 待审批"""
    return ok(_transition(db, request, oid, "submit"), "已提交审批")


@router.post("/{oid}/audit")
def audit_order(oid: int, payload: OrderAuditRequest, request: Request,
                db: Session = Depends(get_db),
                user: User = Depends(require_role("warehouse_admin", "director"))):
    """审批：待审批 → 已批准/已驳回；金额超阈值必须主任（SRS 3.4.2）"""
    order = _get(db, oid)
    if payload.action == "approve" and order.total_amount > AUDIT_APPROVE_THRESHOLD \
            and user.role != "director":
        raise BizError(f"订单金额 {order.total_amount} 超过审批阈值 "
                       f"{AUDIT_APPROVE_THRESHOLD}，须由药学部主任审批", 403)
    if payload.action == "approve":
        order.auditor_id = user.user_id  # 记录审批人（先赋值再转移，一并提交）
    result = _transition(db, request, oid, payload.action)
    return ok(result, "已批准" if payload.action == "approve" else "已驳回")


@router.post("/{oid}/cancel")
def cancel_order(oid: int, request: Request, db: Session = Depends(get_db),
                 _: User = Depends(require_role("warehouse_admin", "director"))):
    """取消订单（已完成/已取消/部分收货不可取消）"""
    order = _get(db, oid)
    if order.status in ("已完成", "已取消", "部分收货"):
        raise BizError(f"订单状态为 {order.status}，不能取消")
    return ok(_transition(db, request, oid, "cancel"), "已取消")


def _get(db: Session, oid: int) -> PurchaseOrder:
    """取订单（含软删除过滤）"""
    order = db.get(PurchaseOrder, oid)
    if not order or order.is_deleted:
        raise BizError("订单不存在")
    return order


def _transition(db: Session, request: Request, oid: int, action: str) -> dict:
    """状态机统一转移：非法跳转直接 400；返回转移后的订单输出"""
    order = _get(db, oid)
    target = ORDER_TRANSITIONS.get(order.status, {}).get(action)
    if not target:
        raise BizError(f"订单当前状态为 {order.status}，不能执行 {action} 操作")
    order.status = target
    write_log(db, request, "状态变更", "采购订单",
                    f"订单 {order.order_no} {action} → {target}")
    db.commit()
    return _out(db, order)


def _out(db: Session, o: PurchaseOrder) -> dict:
    """订单输出：主表字段 + 供应商名 + 明细（含药品名与到货进度）+ 可执行动作"""
    s = db.get(SupplierInfo, o.supplier_id)
    details = db.scalars(select(PurchaseOrderDetail)
                         .where(PurchaseOrderDetail.order_id == o.order_id)).all()
    return {
        "order_id": o.order_id, "order_no": o.order_no,
        "supplier_id": o.supplier_id, "supplier_name": s.name if s else "",
        "status": o.status, "total_amount": o.total_amount, "remark": o.remark,
        "creator_id": o.creator_id, "auditor_id": o.auditor_id,
        "created_at": o.created_at,
        "actions": ORDER_ACTIONS.get(o.status, []),  # 前端状态操作按钮渲染依据
        "details": [{
            "detail_id": d.detail_id, "drug_id": d.drug_id,
            "drug_name": (db.get(DrugInfo, d.drug_id).generic_name
                          if db.get(DrugInfo, d.drug_id) else ""),
            "price": d.price, "order_num": d.order_num,
            "arrived_num": d.arrived_num,
            "remaining": d.order_num - d.arrived_num,
        } for d in details],
    }