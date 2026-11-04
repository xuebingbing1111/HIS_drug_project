'''
批次库存管理（旧版，已被 batches.py 替代，保留仅作参考）
如需启用，请在 main.py 中 import inventory_batchesApi 并 include_router
'''
from datetime import timedelta, date, datetime

from fastapi import Query, Depends, APIRouter, Request, Response
from sqlalchemy.orm import Session
from sqlalchemy import select, func

import utils
from SysCore import inventory
from businessLogicModel.businessModel import BatchInboundRequest, BatchOutboundRequest, OUTBOUND_TYPES
from config.database import get_db
from deps import get_current_user, require_role
from models.models_drug import User, DrugBatch, DrugInfo, Warehouse
from utils import ok, BizError

router = APIRouter(prefix='/api/v1/inventory-batches', tags=['inventory-batches(legacy)'])


@router.get("")
def list_batches(keyword: str = "",
                 drug_id: int | None = None,
                 warehouse_id: int | None = None,
                 is_expired: bool | None = None,
                 page: int = Query(1, ge=1),
                 page_size: int = Query(20, ge=1, le=100),
                 db: Session = Depends(get_db),
                 _: User = Depends(get_current_user)
                 ):
    inventory.sync_expired_flags(db)
    db.commit()
    q = select(DrugBatch).join(DrugInfo, DrugInfo.drug_id == DrugBatch.drug_id)
    if keyword:
        q = q.where(DrugInfo.generic_name.contains(keyword) | DrugInfo.trade_name.contains(keyword))
    if drug_id:
        q = q.where(DrugBatch.drug_id == drug_id)
    if warehouse_id:
        q = q.where(DrugBatch.warehouse_id == warehouse_id)
    if is_expired is not None:
        q = q.where(DrugBatch.is_expired == is_expired)

    total = db.scalar(select(func.count()).select_from(q.subquery()))
    batches = db.scalars(q.order_by(DrugBatch.batch_id.desc()).offset((page - 1) * page_size).limit(
        page_size)).all()
    return ok({"items": [_out(b, db) for b in batches], "total": total})


def _out(item: DrugBatch, db: Session) -> dict:
    drug = db.get(DrugInfo, item.drug_id)
    warehouse = db.get(Warehouse, item.warehouse_id)
    remain = (item.valid_date - date.today()).days
    if remain < 0:
        expiry_status = '已过期'
    elif remain <= 30:
        expiry_status = '临期'
    elif remain <= (drug.expiry_alert_days if drug else 150):
        expiry_status = '近效期'
    else:
        expiry_status = '正常'
    return {
        'batch_id': item.batch_id,
        'drug_id': item.drug_id,
        'generic_name': drug.generic_name if drug else "",
        'spec': drug.spec if drug else "",
        'warehouse_id': item.warehouse_id,
        'warehouse_name': warehouse.warehouse_name if warehouse else "",
        'batch_no': item.batch_no,
        'valid_date': item.valid_date,
        'stock_num': item.stock_num,
        'is_expired': item.is_expired,
        'remain_days': remain,
        'expiry_status': expiry_status,
        'storage_location': item.storage_location,
        'created_at': item.created_at
    }


@router.post('/inbound')
def manual_inbound(payload: BatchInboundRequest,
                   request: Request,
                   db: Session = Depends(get_db),
                   _: User = Depends(require_role('warehouse_admin'))):
    drug = db.get(DrugInfo, payload.drug_id)
    if not drug or drug.is_deleted:
        raise BizError('药品不存在')
    if drug.status != "启用":
        raise BizError('药品已停用，不能入库')

    warehouse = db.get(Warehouse, payload.warehouse_id)
    if not warehouse or warehouse.status != '启用':
        raise BizError('库房不存在或已停用')
    if payload.valid_date <= date.today():
        raise BizError('该批次已过期或当天到期，不允许入库')

    result = inventory.inbound(db, drug_id=payload.drug_id,
                               warehouse_id=payload.warehouse_id,
                               batch_no=payload.batch_no,
                               valid_date=payload.valid_date,
                               num=payload.num, biz_type='期初入库', user=request.state.user,
                               storage_location=payload.storage_location
                               )
    utils.write_log(db, request, "入库", "批次库存",
                    f'期初入库 {drug.generic_name} 批号 {payload.batch_no} × {payload.num}')
    db.commit()
    return ok(_out(result['batch'], db), "入库成功")


@router.post('/outbound')
def manual_outbound(payload: BatchOutboundRequest,
                    request: Request,
                    db: Session = Depends(get_db),
                    _: User = Depends(require_role('warehouse_admin'))):
    if payload.biz_type not in OUTBOUND_TYPES:
        raise BizError("无效的出库类型")
    drug = db.get(DrugInfo, payload.drug_id)
    if not drug or drug.is_deleted:
        raise BizError('药品不存在')
    if drug.status != "启用":
        raise BizError('药品已停用，不能出库')
    warehouse = db.get(Warehouse, payload.warehouse_id)
    if not warehouse or warehouse.status != '启用':
        raise BizError('库房不存在或已停用')
    biz_doc_no = f"MANUAL{datetime.now():%Y%m%d%H%M%S}"
    results = inventory.outbound(db, drug_id=payload.drug_id,
                                warehouse_id=payload.warehouse_id,
                                biz_doc_no=biz_doc_no,
                                num=payload.num, biz_type=payload.biz_type, user=request.state.user
                                )
    utils.write_log(db, request, "出库", "批次库存",
                    f'{payload.biz_type} {drug.generic_name} × {payload.num}（单据号 {biz_doc_no}）')
    db.commit()
    data = {
        "biz_doc_no": biz_doc_no,
        "transactions": [
            {
                'batch_id': row['batch'].batch_id,
                'batch_no': row['batch'].batch_no,
                'valid_date': row['batch'].valid_date,
                'change_num': row['transaction'].change_num,
                'after_num': row['transaction'].after_num,
            } for row in results
        ]
    }
    return ok(data, "出库成功")