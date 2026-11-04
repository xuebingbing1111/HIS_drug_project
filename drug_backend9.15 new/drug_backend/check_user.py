from config.database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

print("=== his_drug 库所有表及行数 ===")
tables = list(db.execute(text("SHOW TABLES FROM his_drug")))
for t in tables:
    tname = t[0]
    try:
        cnt = db.execute(text(f"SELECT COUNT(*) FROM his_drug.{tname}")).scalar()
        print(f"  {tname}: {cnt} 行")
    except Exception as e:
        print(f"  {tname}: 查询失败 {e}")