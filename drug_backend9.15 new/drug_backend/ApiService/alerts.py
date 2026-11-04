"""库存预警接口（—— 预警由后端统一计算，本路由仅输出"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from SysCore import alerts

from config.database import get_db
from deps import get_current_user
from models.models_drug import User

from utils import ok

router = APIRouter(prefix="/api/v1/alerts", tags=["库存预警"])


@router.get("")
def list_alerts(alert_type: str = "", level: str = "",
                db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """预警列表：支持按类型（stock_low/stock_out/...）与级别（红/橙/黄/蓝）过滤"""
    items = alerts.compute_alerts(db)
    db.commit()  # compute_alerts 内同步过期标志，此处持久化
    if alert_type:
        items = [i for i in items if i["alert_type"] == alert_type]
    if level:
        items = [i for i in items if i["level"] == level]
    return ok(items)


@router.get("/summary")
def alert_summary_api(db: Session = Depends(get_db),
                      _: User = Depends(get_current_user)):
    """预警汇总统计：首页仪表盘/预警页顶部卡片用"""
    summary = alerts.alert_summary(db)
    db.commit()
    return ok(summary)