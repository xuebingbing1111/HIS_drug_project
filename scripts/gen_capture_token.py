"""
文件职责：为截图脚本生成登录态（JWT token + 用户信息），写入本地 JSON 供 Node 截图脚本读取。

为什么需要它：
    后端登录接口强制要求图形验证码（4 位数字存在服务端内存），headless 截图无法可靠识别验证码。
    本脚本直接在 Python 侧复用后端的 create_token 函数签发合法 JWT，
    并按后端 _user_dict 的结构构造 user 对象（含角色菜单），让前端路由守卫与侧边栏正常渲染。
    这样截图拿到的是**真实后端数据**（API 请求带合法 token），只是登录态由脚本签发而非手工输入验证码。

用法（在 drug_backend 目录执行）：
    PYTHONPATH=<项目根>/.pylibs:<backend目录> python ../../scripts/gen_capture_token.py

输出：
    scripts/.capture_sessions.json（临时文件，含 admin 与 wh_admin 两个角色，禁止提交）
"""

import json
import sys
from datetime import datetime
from pathlib import Path

# 将后端目录加入导入路径，以便复用 create_token / _role_menus / 配置常量
BACKEND_DIR = Path(__file__).resolve().parent.parent / "drug_backend9.15 new" / "drug_backend"
sys.path.insert(0, str(BACKEND_DIR))

from security_biz import create_token  # noqa: E402  后端 JWT 签发函数
from ApiService.auth import _role_menus, ROLES  # noqa: E402  角色菜单映射
from config.globalConfig import ALGORITHM  # noqa: E402


def build_session(user_id: int, username: str, real_name: str, role: str, status: str) -> dict:
    """
    构造一个角色的登录态：token + 完整 user 对象。
    参数：user_id/username/real_name/role/status 均来自数据库 user 表。
    返回：dict，键为 token 与 user，直接可注入 localStorage。
    """
    token = create_token(user_id, username, role)
    user = {
        "user_id": user_id,
        "username": username,
        "real_name": real_name,
        "role": role,
        "role_name": ROLES.get(role, role),
        "status": status,
        # created_at 用当前时间占位即可，前端不依赖该字段的精确值
        "created_at": datetime.now().isoformat(),
        "menus": _role_menus(role),
    }
    return {"token": token, "user": user}


def main() -> None:
    """生成 admin（系统管理）与 wh_admin（药库管理员，菜单最全）两个登录态并写入 JSON。"""
    sessions = {
        # admin：用于截系统管理页（用户管理）
        "admin": build_session(1, "admin", "系统管理员", "admin", "启用"),
        # wh_admin：菜单覆盖药品/采购/库房/库存，用于截全部业务页
        "wh_admin": build_session(11, "wh_admin", "药库管理员", "warehouse_admin", "启用"),
    }
    out = Path(__file__).resolve().parent / ".capture_sessions.json"
    out.write_text(json.dumps(sessions, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"written {out}")


if __name__ == "__main__":
    main()
