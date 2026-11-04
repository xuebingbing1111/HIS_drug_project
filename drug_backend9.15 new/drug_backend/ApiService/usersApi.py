"""用户管理（仅系统管理员）—— SRS 2.2 最小权限原则"""
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.database import get_db
from deps import require_role
from models.models_drug import ROLES, User
from businessLogicModel.businessModel import UserCreate, UserOut, UserUpdate
from security_biz import check_password_complexity, hash_password

from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/users", tags=["用户管理"])


@router.get("")
def list_users(keyword: str = "", db: Session = Depends(get_db),
               _: User = Depends(require_role("admin"))):
    q = select(User).where(User.is_deleted == False).order_by(User.user_id)
    if keyword:
        q = q.where(User.username.contains(keyword) | User.real_name.contains(keyword))
    users = db.scalars(q).all()
    return ok([_dict(u) for u in users])


@router.post("")
def create_user(payload: UserCreate, request: Request, db: Session = Depends(get_db),
                _: User = Depends(require_role("admin"))):
    if payload.role not in ROLES:
        raise BizError("无效角色")
    okc, msg = check_password_complexity(payload.password)
    if not okc:
        raise BizError(msg)
    if db.scalar(select(User).where(User.username == payload.username, User.is_deleted == False)):
        raise BizError("用户名已存在")
    user = User(username=payload.username, password_hash=hash_password(payload.password),
                real_name=payload.real_name, role=payload.role)
    db.add(user)
    db.flush()
    write_log(db, request, "新增", "用户管理", f"创建用户 {user.username}（{ROLES[payload.role]}）")
    db.commit()
    return ok(_dict(user), "创建成功")


@router.patch("/{user_id}")
def update_user(user_id: int, payload: UserUpdate, request: Request,
                db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    user = db.get(User, user_id)
    if not user or user.is_deleted:
        raise BizError("用户不存在")
    if payload.role and payload.role not in ROLES:
        raise BizError("无效角色")
    if payload.status is not None and payload.status not in ("启用", "停用"):
        raise BizError("状态只能为 启用/停用")
    for f in ("real_name", "role", "status"):
        v = getattr(payload, f)
        if v is not None:
            setattr(user, f, v)
    write_log(db, request, "修改", "用户管理", f"修改用户 {user.username}")
    db.commit()
    return ok(_dict(user), "修改成功")


@router.delete("/{user_id}")
def delete_user(user_id: int, request: Request, db: Session = Depends(get_db),
                _: User = Depends(require_role("admin"))):
    user = db.get(User, user_id)
    if not user or user.is_deleted:
        raise BizError("用户不存在")
    if user.user_id == getattr(request.state, "user").user_id:
        raise BizError("不能删除自己")
    user.is_deleted = True
    write_log(db, request, "删除", "用户管理", f"软删除用户 {user.username}")
    db.commit()
    return ok(message="已删除")


@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db),
             _: User = Depends(require_role("admin"))):
    user = db.get(User, user_id)
    if not user or user.is_deleted:
        raise BizError("用户不存在")
    return ok(_dict(user))


def _dict(u: User) -> dict:
    d = UserOut.model_validate(u).model_dump()
    d["role_name"] = ROLES.get(u.role, u.role)
    return d
