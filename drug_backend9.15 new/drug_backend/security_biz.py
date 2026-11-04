'''
jwt 令牌操作
密码哈希
jwt结构  header.payload.signature
payload：存放自定义的用户信息，通常包含 sub（主题，用户名）、exp（过期时间）、iat（签发时间）等字段
signature: 由服务端的密钥签名，客户端无法伪造
'''
import hashlib
import os
from datetime import datetime, timedelta
import time

import jwt

from config.globalConfig import ACCESS_TOKEN_EXPIRE_Hour, ALGORITHM, SECRET_KEY
from utils import BizError

# ---------------------jwt 签发/校验--------------------------
def create_token(user_id: int, username: str, role: str) -> str:
    """
    生成jwt签名
    :param user_id:
    :param username:
    :param role:
    :return:
    """
    payload = {
        "sub": username,
        "user_id": user_id,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_Hour),
        "iat": int(time.time())
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict | None:
    """
    解析jwt 签名错误 已过期都会抛出异常
    :param token:
    :return:
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        # raise BizError(400,"Token has expired")
        return None
    except jwt.InvalidTokenError:
        # raise BizError("Invalid token")
        return None


def check_password_complexity(password: str) -> tuple[bool, str]:
    """
    检查密码复杂度
    :param password:
    :return:
    """
    if len(password) < 8:
        return False, '密码长度不得小于8位'
    if not any(char.isdigit() for char in password):
        return False, '密码必须包含至少一个数字'
    if not any(char.isalpha() for char in password):
        return False, '密码必须包含至少一个字母'
    if not any(char in "!@#$%^&*()-_=+[]{}|;:'\",.<>?/`~" for char in password):
        return False, '密码必须包含至少一个特殊字符'
    return True, ''


# ---------------------密码哈希--------------------------
def hash_password(password: str) -> str:
    """
    哈希密码
    :param password:
    :return:
    """
    salt = os.urandom(16)  # 每次哈希生成独立的随机盐
    hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)  # 慢哈希  抗暴力破解
    return f'{salt.hex()}${hashed.hex()}'


def verify_password(password: str, hashed_password: str) -> bool:
    """
    验证密码
    :param password:
    :param hashed_password:
    :return:
    """
    try:
        salt_hex, hashed_hex = hashed_password.split('$')
        salt = bytes.fromhex(salt_hex)
        hashed = bytes.fromhex(hashed_hex)
        new_hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return new_hashed == hashed
    except ValueError as e:
        return False


if __name__ == '__main__':
    # 测试密码哈希和验证
    password = "P@ssw0rd!"
    hashed = hash_password(password)
    print(f"原始密码: {password}")
    print(f"哈希后的密码: {hashed}")
    print(f"验证正确密码: {verify_password(password, hashed)}")  # 应该返回 True
    print(f"验证错误密码: {verify_password('wrongpassword', hashed)}")  # 应该返回 False