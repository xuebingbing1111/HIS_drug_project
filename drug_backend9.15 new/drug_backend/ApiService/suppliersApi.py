"""供应商档案 + 资质管理（SRS 3.3）"""
from datetime import date, timedelta
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

import utils
from config.database import get_db
from deps import get_current_user, require_role
from models.models_drug import SupplierInfo, SupplierQualification, User
from businessLogicModel.businessModel import QUAL_TYPES, QualificationCreate, QualificationOut, SupplierCreate, SupplierOut, SupplierUpdate
from models.models_drug import User

from utils import BizError, ok

router = APIRouter(prefix="/api/v1/suppliers", tags=["供应商管理"])

@router.get("")
def list_suppliers(keyword: str = "", status: str = "",
                   page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                   db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    q = select(SupplierInfo).where(SupplierInfo.is_deleted == False)
    if keyword:
        q = q.where(or_(SupplierInfo.name.contains(keyword),
                        SupplierInfo.credit_code.contains(keyword)))
    if status:
        q = q.where(SupplierInfo.status == status)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.order_by(SupplierInfo.supplier_id)
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [SupplierOut.model_validate(s).model_dump() for s in items], "total": total})


@router.get("/warning")
def qualification_warning(db: Session = Depends(get_db),
                          _: User = Depends(get_current_user)):
    """资质到期前60天预警（SRS 3.3.2）"""
    deadline = date.today() + timedelta(days=60)
    rows = db.execute(
        select(SupplierInfo, SupplierQualification)
        .join(SupplierQualification, SupplierQualification.supplier_id == SupplierInfo.supplier_id)
        .where(SupplierInfo.is_deleted == False)
        .where(SupplierQualification.valid_until <= deadline)
    ).all()
    data = [{
        "supplier_id": s.supplier_id, "supplier_name": s.name,
        "qual_type": q.qual_type, "qual_no": q.qual_no, "valid_until": q.valid_until,
        "expired": q.valid_until < date.today(),
    } for s, q in rows]
    return ok(data)


@router.post("")
def create_supplier(payload: SupplierCreate, request: Request,
                    db: Session = Depends(get_db), _: User = Depends(require_role("admin", "warehouse_admin"))):
    if db.scalar(select(SupplierInfo).where(SupplierInfo.name == payload.name, SupplierInfo.is_deleted == False)):
        raise BizError("供应商名称已存在")
    if db.scalar(select(SupplierInfo).where(SupplierInfo.credit_code == payload.credit_code,
                                            SupplierInfo.is_deleted == False)):
        raise BizError("统一社会信用代码已存在")
    s = SupplierInfo(**payload.model_dump())
    db.add(s)
    db.flush()
    utils.write_log(db, request, "新增", "供应商管理", f"新增供应商 {s.name}")
    db.commit()
    return ok(SupplierOut.model_validate(s).model_dump(), "新增成功")


@router.patch("/{sid}")
def update_supplier(sid: int, payload: SupplierUpdate, request: Request,
                    db: Session = Depends(get_db), _: User = Depends(require_role("admin", "warehouse_admin"))):
    s = db.get(SupplierInfo, sid)
    if not s or s.is_deleted:
        raise BizError("供应商不存在")
    data = payload.model_dump(exclude_unset=True)
    # 唯一性校验排除自身
    if "name" in data:
        if db.scalar(select(SupplierInfo).where(
                SupplierInfo.name == data["name"],
                SupplierInfo.is_deleted == False,
                SupplierInfo.supplier_id != sid,
        )):
            raise BizError("供应商名称已存在")
    if "credit_code" in data:
        if db.scalar(select(SupplierInfo).where(
                SupplierInfo.credit_code == data["credit_code"],
                SupplierInfo.is_deleted == False,
                SupplierInfo.supplier_id != sid,
        )):
            raise BizError("统一社会信用代码已存在")
    for k, v in data.items():
        setattr(s, k, v)
    utils.write_log(db, request, "修改", "供应商管理", f"修改供应商 {s.name}")
    db.commit()
    return ok(SupplierOut.model_validate(s).model_dump(), "修改成功")


@router.delete("/{sid}")
def delete_supplier(sid: int, request: Request, db: Session = Depends(get_db),
                    _: User = Depends(require_role("admin", "warehouse_admin"))):
    s = db.get(SupplierInfo, sid)
    if not s or s.is_deleted:
        raise BizError("供应商不存在")
    name = s.name  # 软删除后属性仍可用，但先留存保持一致模式
    s.is_deleted = True
    utils.write_log(db, request, "删除", "供应商管理", f"软删除供应商 {name}")
    db.commit()
    return ok(message="已删除")


@router.get("/{sid}/qualifications")
def list_quals(sid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    if not db.get(SupplierInfo, sid):
        raise BizError("供应商不存在")
    quals = db.scalars(select(SupplierQualification)
                       .where(SupplierQualification.supplier_id == sid)
                       .order_by(SupplierQualification.valid_until)).all()
    return ok([QualificationOut.model_validate(q).model_dump() for q in quals])


@router.post("/{sid}/qualifications")
def add_qual(sid: int, payload: QualificationCreate, request: Request,
             db: Session = Depends(get_db), _: User = Depends(require_role("admin", "warehouse_admin"))):
    if not db.get(SupplierInfo, sid):
        raise BizError("供应商不存在")
    if payload.qual_type not in QUAL_TYPES:
        raise BizError("无效资质类型")
    if payload.valid_until <= payload.valid_from:
        raise BizError("有效期截止必须晚于起始")
    q = SupplierQualification(supplier_id=sid, **payload.model_dump())
    db.add(q)
    db.flush()
    utils.write_log(db, request, "新增", "供应商资质", f"为供应商#{sid}添加资质 {q.qual_type}")
    db.commit()
    return ok(QualificationOut.model_validate(q).model_dump(), "添加成功")


@router.delete("/qualifications/{qid}")
def delete_qual(qid: int, request: Request, db: Session = Depends(get_db),
                _: User = Depends(require_role("admin", "warehouse_admin"))):
    q = db.get(SupplierQualification, qid)
    if not q:
        raise BizError("资质不存在")
    qual_type = q.qual_type
    qual_no = q.qual_no
    db.delete(q)
    utils.write_log(db, request, "删除", "供应商资质", f"删除资质 {qual_type}（{qual_no}）")
    db.commit()
    return ok(message="已删除")
