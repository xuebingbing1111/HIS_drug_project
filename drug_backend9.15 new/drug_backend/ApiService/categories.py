"""药品分类管理（SRS 3.1.2）：树形、同级唯一、防循环、有关联阻止删除"""
from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import get_db
from deps import get_current_user, require_role
from models.models_drug import Category, User, drug_category
from businessLogicModel.businessModel import CategoryCreate

from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/categories", tags=["药品分类"])


@router.get("/tree")
def category_tree(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    cats = db.scalars(select(Category).order_by(Category.category_id)).all()
    counts = dict(db.execute(
        select(drug_category.c.category_id, func.count(drug_category.c.drug_id))
        .group_by(drug_category.c.category_id)
    ).all())
    nodes = {c.category_id: {
        "category_id": c.category_id, "name": c.name, "parent_id": c.parent_id,
        "drug_count": counts.get(c.category_id, 0), "children": [],
    } for c in cats}
    roots = []
    for c in cats:
        node = nodes[c.category_id]
        if c.parent_id and c.parent_id in nodes:
            nodes[c.parent_id]["children"].append(node)
        else:
            roots.append(node)
    return ok(roots)


@router.post("")
def create_category(payload: CategoryCreate, request: Request,
                    db: Session = Depends(get_db), _: User = Depends(require_role("admin", "warehouse_admin"))):
    if payload.parent_id and not db.get(Category, payload.parent_id):
        raise BizError("上级分类不存在")
    dup = db.scalar(select(Category).where(
        Category.name == payload.name,
        Category.parent_id == payload.parent_id))
    if dup:
        raise BizError("同级已存在同名分类")
    c = Category(name=payload.name, parent_id=payload.parent_id)
    db.add(c)
    db.flush()
    write_log(db, request, "新增", "药品分类", f"创建分类 {c.name}")
    db.commit()
    return ok({"category_id": c.category_id, "name": c.name, "parent_id": c.parent_id})


@router.patch("/{cid}")
def update_category(cid: int, payload: CategoryCreate, request: Request,
                    db: Session = Depends(get_db), _: User = Depends(require_role("admin", "warehouse_admin"))):
    c = db.get(Category, cid)
    if not c:
        raise BizError("分类不存在")
    if payload.parent_id:
        if payload.parent_id == cid:
            raise BizError("上级分类不能是自身")
        parent = db.get(Category, payload.parent_id)
        if not parent:
            raise BizError("上级分类不存在")
        # 沿父链上溯防循环
        p = parent
        while p:
            if p.category_id == cid:
                raise BizError("不能将分类移动到自己的子分类下")
            p = p.parent
    # 同级同名校验（排除自身）
    dup = db.scalar(select(Category).where(
        Category.name == payload.name,
        Category.parent_id == payload.parent_id,
        Category.category_id != cid))
    if dup:
        raise BizError("同级已存在同名分类")
    c.name = payload.name
    c.parent_id = payload.parent_id
    write_log(db, request, "修改", "药品分类", f"修改分类 {c.name}")
    db.commit()
    return ok(message="修改成功")


@router.delete("/{cid}")
def delete_category(cid: int, request: Request, transfer_to: int | None = None,
                    db: Session = Depends(get_db), _: User = Depends(require_role("admin", "warehouse_admin"))):
    c = db.get(Category, cid)
    if not c:
        raise BizError("分类不存在")
    child = db.scalar(select(Category).where(Category.parent_id == cid))
    if child:
        raise BizError("存在子分类，请先处理子分类")
    n_linked = db.scalar(select(func.count()).select_from(drug_category)
                         .where(drug_category.c.category_id == cid))
    if n_linked:
        if not transfer_to:
            raise BizError(f"分类下有 {n_linked} 个关联药品，请传 transfer_to 指定转移目标分类")
        if transfer_to == cid:
            raise BizError("转移目标分类不能是自身")
        if not db.get(Category, transfer_to):
            raise BizError("转移目标分类不存在")
        # 先把目标分类中已有的关联去重（这些药品 UPDATE 后会冲突联合主键）
        dup_drug_ids = select(drug_category.c.drug_id).where(
            drug_category.c.category_id == transfer_to
        ).intersect(
            select(drug_category.c.drug_id).where(drug_category.c.category_id == cid)
        )
        db.execute(drug_category.delete().where(
            drug_category.c.category_id == cid,
            drug_category.c.drug_id.in_(dup_drug_ids),
        ))
        # 再转移剩余关联
        db.execute(drug_category.update()
                   .where(drug_category.c.category_id == cid)
                   .values(category_id=transfer_to))
    name = c.name  # 删除后属性过期，先留存
    target_name = ""
    if transfer_to:
        target = db.get(Category, transfer_to)
        target_name = target.name if target else ""
    db.delete(c)
    write_log(db, request, "删除", "药品分类",
                    f"删除分类 {name}" + (f"（关联药品转移至 {target_name}）" if transfer_to else ""))
    db.commit()
    return ok(message="已删除")