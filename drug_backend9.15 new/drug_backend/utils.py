from fastapi import HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from models.models_drug import AuditLog


#  公共文件
class ApiResponse(BaseModel):
    '''
    API 响应模型  统一的响应格式
    '''
    code: int = 200
    message: str = "success"
    data: object = None


def ok(data: object = None, message: str = "success") -> dict:
    '''
    统一的响应格式
    200 成功
    400 请求参数错误
    :param data:
    :param message:
    :return:
    '''
    return {"code": 200, "message": message, "data": data}


def fail(code: int, message: str = "fail") -> dict:
    '''
    统一的响应格式   请求失败
    400 请求参数错误
    :param code:
    :param message:
    :param data:
    :return:
    '''
    return {"code": code, "message": message}


class BizError(HTTPException):
    """业务异常：返回 200 状态码 + code != 200 的统一响应体，便于前端统一处理"""

    def __init__(self, message: str, code: int = 400):
        super().__init__(status_code=200, detail=message)
        self.biz_code = code
        self.biz_message = message


#  写日志公共函数
def write_log(db: Session, request: Request | None, action: str, module: str, content: str = ""):
    '''
    写日志公共函数
    :param db:
    :param request:
    :param action:
    :param module:
    :param content:
    :return:
    '''
    user = getattr(request.state, "user", None) if request else None
    clientip = request.client.host if request and request.client else " "
    db.add(AuditLog(
        user_id=user.user_id if user else None,
        username=user.username if user else None,
        action=action,
        module=module,
        content=content,
        ip=clientip
    ))