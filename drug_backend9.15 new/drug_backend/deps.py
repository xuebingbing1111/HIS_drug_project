'''
依赖注入：登录校验+角色控制
'''
from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from config.database import get_db
from models.models_drug import User
from security_biz import decode_token
from utils import BizError


def get_current_user(
        request: Request,
        authorization: str = Header(default=""),
        db: Session = Depends(get_db)
):
    '''
    依赖注入：登录校验+角色控制
    1. 获取请求头中的 Authorization 字段
    2. 验证 JWT token 的有效性
    3. 从数据库中获取当前登录的用户对象
    4. 返回当前登录的用户对象
    5. 如果验证失败，抛出 HTTPException 异常，返回 401 状态码和错误信息
    6. 如果用户不存在，抛出 HTTPException 异常，返回 401 状态码和错误信息
    7. 如果用户存在，返回用户对象
    :param request:
    :param authorization:
    :param db:
    :return:
    '''
    if not authorization.startswith("Bearer "):
        raise BizError('未登录或缺少令牌', 401)
    payload = decode_token(authorization[7:])  # 解析jwt密钥
    if payload is None:
        raise BizError('无效的令牌或者已过期', 401)
    user_id = payload.get('user_id')
    if user_id is None:
        raise BizError('无效的令牌或者已过期', 401)
    user = db.get(User, user_id)  # 从数据库中获取用户
    if not user or user.is_deleted or user.status != '启用':
        raise BizError('用户不存在或已被禁用', 401)
    request.state.user = user
    return user
    pass


def require_role(*roles: str):
    '''
    依赖注入：角色权限控制
    1. 获取当前登录的用户对象
    2. 检查用户的角色是否在允许的角色列表中
    3. 如果用户的角色不在允许的角色列表中，抛出 BizError 异常，返回 403 状态码和错误信息
    4. 如果用户的角色在允许的角色列表中，返回用户对象
    5. 可以在路由函数中使用 Depends(require_roles("admin", "manager")) 来限制访问权限
    :param roles:
    :return:
    '''

    def checker(user: User = Depends(get_current_user)):
        if user.role not in roles:
            raise BizError('权限不足', 403)
        return user

    return checker


require_login = get_current_user