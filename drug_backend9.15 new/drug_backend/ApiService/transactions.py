"""库存流水查询（SRS 3.5.8）—— 流水只插入禁止修改删除，本路由仅提供查询

查询维度：药品、库房、批号、时间范围、业务单据号（SRS 要求的全部维度）
"""
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import get_db
from deps import get_current_user
from models.models_drug import DrugBatch, DrugInfo, InventoryTransaction, User, Warehouse
from utils import ok

router = APIRouter(prefix="/api/v1/transactions", tags=["库存流水"])


@router.get("")
def list_transactions(drug_id: int | None = None, warehouse_id: int | None = None,
                      batch_no: str = "", biz_doc_no: str = "", trans_type: str = "",
                      date_from: date | None = None, date_to: date | None = None,
                      page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                      db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """流水多维度查询：联批次表补充药品/库房/批号信息，按流水号倒序（最新在前）"""
    # 三表关联：流水 → 批次 → 药品/库房
    q = (select(InventoryTransaction)
         .join(DrugBatch, DrugBatch.batch_id == InventoryTransaction.batch_id)
         .join(DrugInfo, DrugInfo.drug_id == DrugBatch.drug_id)
         .join(Warehouse, Warehouse.warehouse_id == DrugBatch.warehouse_id))
    if drug_id:
        q = q.where(DrugBatch.drug_id == drug_id)
    if warehouse_id:
        q = q.where(DrugBatch.warehouse_id == warehouse_id)
    if batch_no:
        q = q.where(DrugBatch.batch_no.contains(batch_no))
    if biz_doc_no:
        q = q.where(InventoryTransaction.biz_doc_no.contains(biz_doc_no))
    if trans_type:
        q = q.where(InventoryTransaction.trans_type == trans_type)  # 入库/出库
    if date_from:
        q = q.where(InventoryTransaction.created_at >= f"{date_from} 00:00:00")
    if date_to:
        q = q.where(InventoryTransaction.created_at <= f"{date_to} 23:59:59")
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    rows = db.scalars(q.order_by(InventoryTransaction.trans_id.desc())
                      .offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"items": [_out(r, db) for r in rows], "total": total})


def _out(t: InventoryTransaction, db: Session) -> dict:
    """流水输出：联表补充药品/库房/批号信息（前端展示用）"""
    batch = db.get(DrugBatch, t.batch_id)
    drug = db.get(DrugInfo, batch.drug_id) if batch else None
    warehouse = db.get(Warehouse, batch.warehouse_id) if batch else None
    return {
        "trans_id": t.trans_id,
        "batch_id": t.batch_id,
        "drug_id": batch.drug_id if batch else 0,
        "drug_name": drug.generic_name if drug else "",
        "warehouse_id": batch.warehouse_id if batch else 0,
        "warehouse_name": warehouse.warehouse_name if warehouse else "",
        "batch_no": batch.batch_no if batch else "",
        "valid_date": batch.valid_date if batch else None,
        "trans_type": t.trans_type,          # 入库 / 出库
        "biz_type": t.biz_type,              # 期初入库/科室领用出库...
        "change_num": t.change_num,          # 正数入库 / 负数出库
        "before_num": t.before_num,
        "after_num": t.after_num,
        "biz_doc_no": t.biz_doc_no,
        "operator_name": t.operator_name,
        "created_at": t.created_at,
    }
