"""库房档案管理（SRS 3.2）—— 单事务审计：业务变更 → write_log → 一次 commit"""
from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from config.database import get_db
from deps import require_role
from models.models_drug import DrugBatch, User, Warehouse
from businessLogicModel.businessModel import WAREHOUSE_TYPES, WarehouseCreate, WarehouseOut, WarehouseUpdate
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/warehouses", tags=["库房档案"])
@router.get("")
def list_warehouses(db: Session = Depends(get_db),
                    _: User = Depends(require_role("admin", "warehouse_admin", "director",
                                                   "outpatient_pharmacist", "inpatient_pharmacist"))):
    # 读权限放开给药师（库存页面库房下拉用）；doctor 仍 403（只读药品字典，不涉及库存）
    items = db.scalars(select(Warehouse).order_by(Warehouse.warehouse_id)).all()
    return ok([WarehouseOut.model_validate(w).model_dump() for w in items])


@router.post("")
def create_warehouse(payload: WarehouseCreate, request: Request,
                     db: Session = Depends(get_db), _: User = Depends(require_role("admin",'warehouse_admin'))):
    if payload.warehouse_type not in WAREHOUSE_TYPES:
        raise BizError("无效库房类型")
    if db.scalar(select(Warehouse).where(Warehouse.warehouse_name == payload.warehouse_name)):
        raise BizError("库房名称已存在")
    w = Warehouse(**payload.model_dump())
    db.add(w)
    db.flush()  # 取自增 warehouse_id
    write_log(db, request, "新增", "库房档案", f"创建库房 {w.warehouse_name}")
    db.commit()
    return ok(WarehouseOut.model_validate(w).model_dump(), "创建成功")


@router.patch("/{wid}")
def update_warehouse(wid: int, payload: WarehouseUpdate, request: Request,
                     db: Session = Depends(get_db), _: User = Depends(require_role("admin",'warehouse_admin'))):
    w = db.get(Warehouse, wid)
    if not w:
        raise BizError("库房不存在")
    data = payload.model_dump(exclude_unset=True)
    # 状态只能走 toggle 接口，显式忽略
    data.pop("status", None)
    # 校验库房类型
    if "warehouse_type" in data and data["warehouse_type"] not in WAREHOUSE_TYPES:
        raise BizError("无效库房类型")
    # 校验名称唯一（排除自身）
    if "warehouse_name" in data:
        existing = db.scalar(select(Warehouse).where(
            Warehouse.warehouse_name == data["warehouse_name"],
            Warehouse.warehouse_id != wid
        ))
        if existing:
            raise BizError("库房名称已存在")
    for k, v in data.items():
        setattr(w, k, v)
    write_log(db, request, "修改", "库房档案", f"修改库房 {w.warehouse_name}")
    db.commit()
    return ok(WarehouseOut.model_validate(w).model_dump(), "修改成功")


@router.delete("/{wid}")
def delete_warehouse(wid: int, request: Request, db: Session = Depends(get_db),
                     _: User = Depends(require_role("admin"))):
    w = db.get(Warehouse, wid)
    if not w:
        raise BizError("库房不存在")
    if w.status == "启用":
        raise BizError("库房为启用状态，请先停用再删除")
    name = w.warehouse_name  # 删除后属性过期，先留存用于审计
    # 阶段2挂钩：存在库存批次（stock_num > 0）的库房禁止删除，仅可停用（SRS 3.2）
    stock_batches = db.scalar(select(func.count()).select_from(DrugBatch)
                              .where(DrugBatch.warehouse_id == wid,
                                     DrugBatch.stock_num > 0))
    if stock_batches:
        raise BizError("该库房存在库存批次，禁止删除，仅可停用")
    db.delete(w)
    write_log(db, request, "删除", "库房档案", f"删除库房 {name}")
    db.commit()
    return ok(message="已删除")


@router.post("/{wid}/toggle")
def toggle_status(wid: int, request: Request, db: Session = Depends(get_db),
                  _: User = Depends(require_role("admin"))):
    w = db.get(Warehouse, wid)
    if not w:
        raise BizError("库房不存在")
    w.status = "停用" if w.status == "启用" else "启用"
    write_log(db, request, "修改", "库房档案", f"库房 {w.warehouse_name} 状态改为 {w.status}")
    db.commit()
    return ok(WarehouseOut.model_validate(w).model_dump())