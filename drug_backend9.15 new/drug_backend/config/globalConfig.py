'''
全局配置 ----- 生产环境环境常用
'''

DATABASE_URL = 'mysql+mysqldb://root:123456@localhost:3306/his_drug'
ACCESS_TOKEN_EXPIRE_Hour = 2  # 过期时间2小时 有效期
ALGORITHM = "HS256"  # 加密算法
SECRET_KEY = "1234@#！%@#！%#@￥%#@￥……@567890"  # 密钥
# 出库策略
OUTBOUND_TYPE = 'FEFO'  # 近有效期优先的原则
# 大额订单审批阈值（元） 需要药学部主任审批
AUDIT_APPROVE_THRESHOLD = 10000.0
OUTBOUND_STRATEGY = "FEFO"
# 采购周期（天）：采购计划建议量公式用（SRS 3.4.1），环境变量可覆盖
PURCHASE_CYCLE_DAYS = 30
