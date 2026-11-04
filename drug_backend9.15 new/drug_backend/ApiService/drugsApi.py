"""药品字典维护（SRS 3.1.1 全字段 + 组合查询 + 分页）"""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from config.database import get_db

import utils
from deps import get_current_user, require_role
from models.models_drug import Category, DrugBatch, DrugInfo, User
from businessLogicModel.businessModel import DrugCreate, DrugOut, DrugUpdate
from utils import BizError, ok

router = APIRouter(prefix="/api/v1/drugs", tags=["药品字典"])

@router.get("")
def list_drugs(keyword: str = "", insurance_type: str = "", is_basic: bool | None = None,
               is_cp: bool | None = None, status: str = "",
               page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
               db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    q = select(DrugInfo).where(DrugInfo.is_deleted == False)
    if keyword:
        q = q.where(or_(DrugInfo.generic_name.contains(keyword),
                        DrugInfo.trade_name.contains(keyword),
                        DrugInfo.approval_no.contains(keyword),
                        DrugInfo.manufacturer.contains(keyword)))
    if insurance_type:
        q = q.where(DrugInfo.insurance_type == insurance_type)
    if is_basic is not None:
        q = q.where(DrugInfo.is_basic == is_basic)
    if is_cp is not None:
        q = q.where(DrugInfo.is_central_purchase == is_cp)
    if status:
        q = q.where(DrugInfo.status == status)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.order_by(DrugInfo.drug_id.desc())
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(d) for d in items], "total": total})


@router.get("/{drug_id}")
def get_drug(drug_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    d = db.get(DrugInfo, drug_id)
    if not d or d.is_deleted:
        raise BizError("药品不存在")
    return ok(_out(d))


@router.post("")
def create_drug(payload: DrugCreate, request: Request, db: Session = Depends(get_db),
                _: User = Depends(require_role("admin", "warehouse_admin"))):
    # 一品多规：同名通用名提示（前端确认后带 confirm=True 重提）
    dup = db.scalar(select(DrugInfo).where(
        DrugInfo.generic_name == payload.generic_name, DrugInfo.is_deleted == False))
    if dup and not _confirm_flag(request):
        raise BizError(f"已存在相同通用名药品【{dup.generic_name}/{dup.spec}】，确认继续请重试并确认", 409)
    data = payload.model_dump()
    cat_ids = data.pop("category_ids", [])
    d = DrugInfo(**data)
    _set_categories(d, cat_ids, db)
    db.add(d)
    db.flush()
    utils.write_log(db, request, "新增", "药品字典", f"新增药品 {d.generic_name}/{d.spec}")
    db.commit()
    return ok(_out(d), "新增成功")


@router.patch("/{drug_id}")
def update_drug(drug_id: int, payload: DrugUpdate, request: Request,
                db: Session = Depends(get_db), _: User = Depends(require_role("admin", "warehouse_admin"))):
    d = db.get(DrugInfo, drug_id)
    if not d or d.is_deleted:
        raise BizError("药品不存在")
    data = payload.model_dump(exclude_unset=True)
    cat_ids = data.pop("category_ids", None)
    # 停用校验（SRS 3.1.1）：存在 >0 批次库存禁止停用，需先消耗或报损
    if data.get("status") == "停用":
        stock = db.scalar(select(func.coalesce(func.sum(DrugBatch.stock_num), 0))
                          .where(DrugBatch.drug_id == drug_id))
        if stock and stock > 0:
            raise BizError(f"该药品存在有效库存 {stock}，不可停用，请先消耗或报损")
    for k, v in data.items():
        setattr(d, k, v)
    if cat_ids is not None:
        _set_categories(d, cat_ids, db)
    utils.write_log(db, request, "修改", "药品字典", f"修改药品 {d.generic_name}/{d.spec}")
    db.commit()
    return ok(_out(d), "修改成功")


@router.delete("/{drug_id}")
def delete_drug(drug_id: int, request: Request, db: Session = Depends(get_db),
                _: User = Depends(require_role("admin", "warehouse_admin"))):
    d = db.get(DrugInfo, drug_id)
    if not d or d.is_deleted:
        raise BizError("药品不存在")
    name = d.generic_name  # 软删除后属性仍可用，但先留存保持一致模式
    d.is_deleted = True  # 软删除
    utils.write_log(db, request, "删除", "药品字典", f"软删除药品 {name}")
    db.commit()
    return ok(message="已删除")


def _confirm_flag(request: Request) -> bool:
    return request.headers.get("X-Confirm") == "1"


def _set_categories(drug: DrugInfo, ids: list[int], db: Session):
    if ids:
        cats = db.scalars(select(Category).where(Category.category_id.in_(ids))).all()
        if len(cats) != len(set(ids)):
            raise BizError("包含无效分类")
        drug.categories = list(cats)
    else:
        drug.categories = []


def _out(d: DrugInfo) -> dict:
    o = DrugOut.model_validate(d).model_dump()
    o["category_ids"] = [c.category_id for c in d.categories]
    o["category_names"] = [c.name for c in d.categories]
    return o
