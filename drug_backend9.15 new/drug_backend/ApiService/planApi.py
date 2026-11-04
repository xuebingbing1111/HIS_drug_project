'''
采购计划建议的接口------ 数据是在 后端统一计算 syscore.purchase_plan
'''
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from SysCore import purchase_plan
from config.database import get_db
from deps import get_current_user
from models.models_drug import User
from utils import ok

router=APIRouter(prefix='/api/v1/purchase-plan',tags=['采购计划'])
@router.get("/suggestions")
def get_suggestions(db:Session=Depends(get_db), _: User = Depends(get_current_user)):
    '''
    采购建议列表，按照建议量降序
    :param db:
    :return:
    '''
    return ok(purchase_plan.compute_suggestions(db))