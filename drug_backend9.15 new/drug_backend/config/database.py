'''
数据库连接与会话管理模块
'''
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,DeclarativeBase
engine=create_engine('mysql+mysqldb://root:123456@localhost:3306/his_drug',echo=True)
SessionLocal=sessionmaker(bind=engine,autocommit=False,autoflush=False)

class Base(DeclarativeBase):
    '''
    orm 基类
    '''
    pass

def get_db():
    '''
    获取数据库会话
    :return:
    '''
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()