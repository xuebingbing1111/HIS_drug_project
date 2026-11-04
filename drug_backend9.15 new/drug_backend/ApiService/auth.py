"""认证路由：验证码 / 登录 / 登出 / 当前用户 / 修改密码"""
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from SysCore import captcha
from config.database import get_db
from deps import get_current_user
from models.models_drug import ROLES, User
from businessLogicModel.businessModel import ChangePwdRequest, LoginRequest, UserOut
from security_biz import check_password_complexity, create_token, hash_password, verify_password
from utils import BizError, ok, write_log

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])


@router.get("/captcha")
def get_captcha():
    key, img = captcha.generate()
    return ok({"key": key, "image": img})


@router.post("/login")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    # 验证码校验（SRS 4.2：用户名+密码+验证码登录）：一次性使用，错误/过期均拒绝
    if not captcha.verify(payload.captcha_key, payload.captcha_code):
        raise BizError("验证码错误或已过期")
    user = db.scalar(select(User).where(User.username == payload.username, User.is_deleted == False))
    if not user or not verify_password(payload.password, user.password_hash):
        raise BizError("用户名或密码错误", code=401)
    if user.status != "启用":
        raise BizError("账号已停用，请联系管理员")
    request.state.user = user
    write_log(db, request, "登录", "认证", f"用户 {user.username} 登录成功")
    db.commit()
    token = create_token(user.user_id, user.username, user.role)
    return ok({"token": token, "user": _user_dict(user)}, "登录成功")


@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    write_log(db, request, "登出", "认证", f"用户 {user.username} 登出")
    db.commit()
    return ok(message="已退出登录")


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return ok(_user_dict(user))


@router.post("/change-password")
def change_password(payload: ChangePwdRequest, request: Request,
                    db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not verify_password(payload.old_password, user.password_hash):
        raise BizError("原密码错误")
    okc, msg = check_password_complexity(payload.new_password)
    if not okc:
        raise BizError(msg)
    user.password_hash = hash_password(payload.new_password)
    write_log(db, request, "修改密码", "认证", f"用户 {user.username} 修改了密码")
    db.commit()
    return ok(message="密码修改成功")


@router.get("/roles")
def list_roles(_: User = Depends(get_current_user)):
    return ok([{"value": k, "label": v} for k, v in ROLES.items()])


def _user_dict(user: User) -> dict:
    d = UserOut.model_validate(user).model_dump()
    d["role_name"] = ROLES.get(user.role, user.role)
    d["menus"] = _role_menus(user.role)
    return d


def _role_menus(role: str) -> list[str]:
    """角色 → 可见菜单 key 列表（前端按此渲染）"""
    common = ["dashboard"]
    role_map = {
        "admin": ["dashboard", "system"],
        "warehouse_admin": ["dashboard", "drug", "purchase", "warehouse", "inventory"],
        "outpatient_pharmacist": ["dashboard", "drug", "inventory"],
        "inpatient_pharmacist": ["dashboard", "drug", "inventory"],
        "director": ["dashboard", "drug", "purchase", "warehouse", "report", "inventory"],
        "doctor": ["dashboard", "drug"],
    }
    menus = list(dict.fromkeys(common + role_map.get(role, [])))
    # doctor 只读药品
    return menus
