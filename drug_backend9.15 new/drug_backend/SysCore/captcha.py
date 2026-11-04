"""图形验证码：PIL 生成，内存存储（商用可换 Redis）"""
import base64
import io
import random
import string
import time
import threading

_store: dict[str, tuple[str, float]] = {}  # key -> (code, expire_ts)
_lock = threading.Lock()
_TTL = 300  # 5 分钟有效


def generate() -> tuple[str, str]:
    code = "".join(random.choices(string.digits, k=4))
    key = "".join(random.choices(string.ascii_lowercase + string.digits, k=32))
    with _lock:
        _store[key] = (code, time.time() + _TTL)
        # 清理过期
        now = time.time()
        for k in [k for k, (_, e) in _store.items() if e < now]:
            _store.pop(k, None)
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (120, 40), (240, 248, 245))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    for i, ch in enumerate(code):
        draw.text((18 + i * 26, 6), ch, fill=(14, 126, 106), font=font)
    for _ in range(4):  # 干扰线
        x1, y1, x2, y2 = random.randint(0, 120), random.randint(0, 40), random.randint(0, 120), random.randint(0, 40)
        draw.line((x1, y1, x2, y2), fill=(180, 190, 188), width=1)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return key, f"data:image/png;base64,{b64}"


def verify(key: str, code: str) -> bool:
    with _lock:
        item = _store.get(key)
        if not item:
            return False
        stored, expire = item
        _store.pop(key, None)  # 一次性使用
    return time.time() <= expire and stored == code
