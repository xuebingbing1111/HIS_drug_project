"""
阶段1 Pydantic 模型
HIS药品管理系统 - 请求/响应数据校验模型
使用 Pydantic v2，配合SQLAlchemy ORM，from_attributes=True 支持ORM对象直接转schema
"""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

# ===================== 常量枚举定义 =====================
# 药品剂型
DOSAGE_FORMS = ["片剂", "胶囊", "注射剂", "颗粒剂", "口服液", "软膏", "贴剂"]
# 医保类型
INSURANCE_TYPES = ["甲类", "乙类", "丙类"]
# 储存条件
STORAGE_CONDITIONS = ["常温", "阴凉", "冷藏", "避光"]
# 库房类型
WAREHOUSE_TYPES = ["药库", "门诊药房", "住院药房", "急诊药房"]
# 供应商资质类型
QUAL_TYPES = ["营业执照", "药品经营许可证", "GSP认证证书", "药品生产许可证", "法人授权委托书"]
# 入库业务类型（SRS 3.5.1）；期初入库为阶段2建账用途追加的类型
INBOUND_TYPES = ["期初入库", "采购入库", "药房退库入库", "盘盈入库", "赠送入库", "调拨入库"]
# 出库业务类型（SRS 3.5.2）
OUTBOUND_TYPES = ["药房调拨出库", "处方发药", "医嘱发药", "报损出库",
                  "供应商退货出库", "盘亏出库", "科室领用出库"]


# ===================== 认证模块模型 =====================
class LoginRequest(BaseModel):
    """登录请求体：账号密码+验证码"""
    username: str = Field(..., min_length=1, max_length=50, description="用户名")
    password: str = Field(..., min_length=1, max_length=100, description="密码")
    captcha_key: str = Field(..., min_length=1, description="验证码唯一标识key")
    captcha_code: str = Field(..., min_length=1, description="用户输入的验证码")


class CaptchaOut(BaseModel):
    """验证码返回模型：返回验证码key和base64图片"""
    key: str
    image_base64: str


class ChangePwdRequest(BaseModel):
    """修改密码请求体"""
    old_password: str
    new_password: str


# ===================== 用户模块模型 =====================
class UserCreate(BaseModel):
    """新增用户请求模型"""
    username: str = Field(..., min_length=2, max_length=50, description="登录账号")
    password: str = Field(..., description="登录密码")
    real_name: str = Field(..., min_length=1, max_length=50, description="用户真实姓名")
    role: str = Field(..., description="角色编码")


class UserUpdate(BaseModel):
    """更新用户信息（PATCH，所有字段可选）"""
    real_name: Optional[str] = Field(None, min_length=1, max_length=50, description="真实姓名")
    role: Optional[str] = Field(None, description="角色编码")
    status: Optional[str] = Field(None, description="账号状态：启用/禁用")


class UserOut(BaseModel):
    """用户信息输出模型，ORM自动映射"""
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    username: str
    real_name: str
    role: str
    role_name: str = ""  # 角色中文名称
    status: str
    created_at: datetime


# ===================== 库房模块模型 =====================
class WarehouseCreate(BaseModel):
    """新增库房请求模型"""
    warehouse_name: str = Field(..., min_length=1, max_length=100, description="库房名称")
    warehouse_type: str = Field(..., description="库房类型，取值参考 WAREHOUSE_TYPES")
    address: str = Field("", max_length=200, description="库房地址")


class WarehouseUpdate(BaseModel):
    """更新库房（PATCH，所有字段可选）"""
    warehouse_name: Optional[str] = Field(None, min_length=1, max_length=100, description="库房名称")
    warehouse_type: Optional[str] = Field(None, description="库房类型")
    address: Optional[str] = Field(None, description="库房地址")
    status: Optional[str] = Field(None, description="库房状态")


class WarehouseOut(BaseModel):
    """库房信息输出模型，ORM自动映射"""
    model_config = ConfigDict(from_attributes=True)
    warehouse_id: int
    warehouse_name: str
    warehouse_type: str
    address: str
    status: str
    created_at: datetime


# ===================== 药品分类模块模型 =====================
class CategoryCreate(BaseModel):
    """新增药品分类"""
    name: str = Field(..., min_length=1, max_length=100, description="分类名称")
    parent_id: Optional[int] = Field(None, description="父分类ID，一级分类传null")


class CategoryTreeOut(BaseModel):
    """药品分类树形结构输出模型，递归子节点"""
    category_id: int
    name: str
    parent_id: Optional[int]
    drug_count: int = 0  # 当前分类下药品数量
    children: list["CategoryTreeOut"] = []  # 子分类列表


# ===================== 药品基础信息模块模型 =====================
class DrugCreate(BaseModel):
    """新增药品基础信息请求模型"""
    generic_name: str = Field(..., min_length=1, max_length=100, description="通用名")
    trade_name: str = Field("", max_length=100, description="商品名")
    dosage_form: str = Field(..., description="剂型，参考DOSAGE_FORMS")
    spec: str = Field(..., min_length=1, max_length=50, description="规格")
    conversion_factor: int = Field(1, gt=0, description="包装转换系数：1包装=多少最小单位")
    min_unit: str = Field("片", min_length=1, max_length=10, description="最小单位，如：片、支")
    package_unit: str = Field("盒", min_length=1, max_length=10, description="包装单位，如：盒、瓶")
    manufacturer: str = Field(..., min_length=1, max_length=200, description="生产厂家")
    approval_no: str = Field(..., min_length=1, max_length=50, description="国药准字批准文号")
    national_code: str = Field("", max_length=20, description="国家药品编码")
    insurance_code: str = Field("", min_length=0, max_length=20, description="医保编码")
    insurance_type: str = Field(..., description="医保类型，参考INSURANCE_TYPES")
    is_basic: bool = False  # 是否基药
    is_central_purchase: bool = False  # 是否集采药品
    cp_batch: str = Field("", max_length=20, description="集采批次")
    cp_price: Optional[float] = Field(None, ge=0, description="集采中标价")
    retail_price: float = Field(..., gt=0, description="零售价格")
    high_alert: bool = False  # 是否高危药品
    cold_storage: bool = False  # 是否需要冷藏
    special_type: str = Field("", max_length=50, description="特殊管理标志：麻/精一/精二/毒性/放射性，逗号分隔")
    threshold: int = Field(10, ge=0, description="库存预警下限")
    stock_upper: Optional[int] = Field(None, description="库存上限阈值，None=不设上限")
    expiry_alert_days: int = Field(180, ge=0, description="效期预警提前天数")
    storage_condition: str = Field("常温", description="储存条件，参考STORAGE_CONDITIONS")
    category_ids: list[int] = Field([], description="所属分类ID列表（多对多）")


class DrugUpdate(BaseModel):
    """
    更新药品信息 PATCH 请求模型
    全部字段可选；category_ids 传值则整体替换药品分类关系
    """
    generic_name: Optional[str] = Field(None, min_length=1, max_length=100, description="通用名")
    trade_name: Optional[str] = Field(None, description="商品名")
    dosage_form: Optional[str] = Field(None, description="剂型")
    spec: Optional[str] = Field(None, description="规格")
    conversion_factor: Optional[int] = Field(None, gt=0, description="包装转换系数")
    min_unit: Optional[str] = Field(None, description="最小单位")
    package_unit: Optional[str] = Field(None, description="包装单位")
    manufacturer: Optional[str] = Field(None, description="生产厂家")
    approval_no: Optional[str] = Field(None, description="批准文号")
    national_code: Optional[str] = Field(None, description="国家药品编码")
    insurance_code: Optional[str] = Field(None, description="医保编码")
    insurance_type: Optional[str] = Field(None, description="医保类型")
    is_basic: Optional[bool] = Field(None, description="是否基药")
    is_central_purchase: Optional[bool] = Field(None, description="是否集采")
    cp_batch: Optional[str] = Field(None, description="集采批次")
    cp_price: Optional[float] = Field(None, ge=0, description="集采价")
    retail_price: Optional[float] = Field(None, gt=0, description="零售价")
    high_alert: Optional[bool] = Field(None, description="高危药品标记")
    cold_storage: Optional[bool] = Field(None, description="冷藏标记")
    special_type: Optional[str] = Field(None, max_length=50, description="特殊管理标志")
    threshold: Optional[int] = Field(None, ge=0, description="库存预警下限")
    stock_upper: Optional[int] = Field(None, description="库存上限阈值")
    expiry_alert_days: Optional[int] = Field(None, ge=0, description="效期预警天数")
    storage_condition: Optional[str] = Field(None, description="储存条件")
    status: Optional[str] = Field(None, description="药品启用/停用状态")
    category_ids: Optional[list[int]] = Field(None, description="分类ID列表，传参覆盖原有关联")


class DrugOut(BaseModel):
    """药品信息输出模型，ORM自动映射"""
    model_config = ConfigDict(from_attributes=True)
    drug_id: int
    generic_name: str
    trade_name: str
    dosage_form: str
    spec: str
    conversion_factor: int
    min_unit: str
    package_unit: str
    manufacturer: str
    approval_no: str
    national_code: str
    insurance_code: str
    insurance_type: str
    is_basic: bool
    is_central_purchase: bool
    cp_batch: str
    cp_price: Optional[float]
    retail_price: float
    high_alert: bool
    cold_storage: bool
    special_type: str
    threshold: int
    stock_upper: Optional[int]
    expiry_alert_days: int
    storage_condition: str
    status: str
    created_at: datetime
    category_ids: list[int] = []      # 关联分类ID数组
    category_names: list[str] = []    # 关联分类名称数组，前端展示使用


# ===================== 供应商模块模型 =====================
class SupplierCreate(BaseModel):
    """新增供应商请求模型"""
    name: str = Field(..., min_length=1, max_length=200, description="供应商全称")
    credit_code: str = Field(..., min_length=18, max_length=18, description="统一社会信用代码")
    legal_person: str = Field(..., min_length=1, max_length=50, description="法人姓名")
    contact_person: str = Field(..., min_length=1, max_length=50, description="联系人")
    contact_phone: str = Field(..., min_length=1, max_length=20, description="联系电话")
    email: str = Field("", max_length=100, description="邮箱")
    address: str = Field(..., min_length=1, max_length=200, description="注册地址")
    business_scope: str = Field(..., min_length=1, max_length=500, description="经营范围")
    bank_name: str = Field("", max_length=100, description="开户银行")
    bank_account: str = Field("", max_length=30, description="银行账号")
    capacity_eval: str = Field("", max_length=500, description="供货能力评估")
    reputation: int = Field(80, ge=0, le=100, description="信誉评分，0~100")


class SupplierUpdate(BaseModel):
    """更新供应商信息（PATCH，所有字段可选）"""
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="供应商全称")
    credit_code: Optional[str] = Field(None, min_length=18, max_length=18, description="统一社会信用代码")
    legal_person: Optional[str] = Field(None, description="法人")
    contact_person: Optional[str] = Field(None, description="联系人")
    contact_phone: Optional[str] = Field(None, description="联系电话")
    email: Optional[str] = Field(None, description="邮箱")
    address: Optional[str] = Field(None, description="地址")
    business_scope: Optional[str] = Field(None, description="经营范围")
    bank_name: Optional[str] = Field(None, description="开户行")
    bank_account: Optional[str] = Field(None, description="银行账号")
    capacity_eval: Optional[str] = Field(None, description="供货能力评估")
    reputation: Optional[int] = Field(None, ge=0, le=100, description="信誉评分")
    status: Optional[str] = Field(None, description="供应商状态")


class SupplierOut(BaseModel):
    """供应商信息输出模型，ORM自动映射"""
    model_config = ConfigDict(from_attributes=True)
    supplier_id: int
    name: str
    credit_code: str
    legal_person: str
    contact_person: str
    contact_phone: str
    email: str
    address: str
    business_scope: str
    bank_name: str
    bank_account: str
    capacity_eval: str
    reputation: int
    status: str
    created_at: datetime


# ===================== 供应商资质模块模型 =====================
class QualificationCreate(BaseModel):
    """新增供应商资质文件请求模型"""
    qual_type: str = Field(..., description="资质类型，参考QUAL_TYPES")
    qual_no: str = Field(..., min_length=1, max_length=50, description="资质证书编号")
    issue_org: str = Field(..., min_length=1, max_length=100, description="发证机关")
    valid_from: date = Field(..., description="证书生效日期")
    valid_until: date = Field(..., description="证书到期日期")
    attachment: str = Field("", max_length=500, description="附件文件路径/url")


class QualificationOut(BaseModel):
    """资质信息输出模型，ORM自动映射"""
    model_config = ConfigDict(from_attributes=True)
    qual_id: int
    supplier_id: int
    qual_type: str
    qual_no: str
    issue_org: str
    valid_from: date
    valid_until: date
    attachment: str = ""
    created_at: datetime


# ===================== 审计日志模块模型 =====================
class utilsLogOut(BaseModel):
    """系统操作审计日志输出模型"""
    model_config = ConfigDict(from_attributes=True)
    log_id: int
    user_id: int
    username: str
    action: str = Field(..., description="操作动作，如新增/修改/删除")
    module: str = Field(..., description="所属模块，药品/库房/供应商等")
    content: str = Field(..., description="操作详情描述")
    ip: str = Field(..., description="操作客户端IP")
    created_at: datetime


# ===================== 通用分页查询模型 =====================
class PageQuery(BaseModel):
    """通用分页查询入参，所有列表查询接口复用"""
    page: int = Field(1, ge=1, description="页码，从1开始")
    page_size: int = Field(20, ge=1, le=100, description="每页条数，最大100")


# ===================== 阶段2：批次库存模型 =====================
class BatchInboundRequest(BaseModel):
    """期初入库请求（阶段2手工建账端点使用）"""
    drug_id: int = Field(..., description="药品ID")
    warehouse_id: int = Field(..., description="库房ID")
    batch_no: str = Field(..., min_length=1, max_length=50, description="生产批号")
    valid_date: date = Field(..., description="有效期截止日期")
    num: int = Field(..., gt=0, description="入库数量（最小单位）")
    storage_location: str = Field("", max_length=50, description="货位号")


class BatchOutboundRequest(BaseModel):
    """手工出库请求（阶段2：科室领用出库）"""
    drug_id: int = Field(..., description="药品ID")
    warehouse_id: int = Field(..., description="库房ID")
    num: int = Field(..., gt=0, description="出库数量（最小单位）")
    biz_type: str = Field("科室领用出库", description="出库业务类型，取值属于OUTBOUND_TYPES")


class BatchOut(BaseModel):
    """
    批次库存输出模型
    补充药品/库房名称与效期状态（后端统一计算，前端仅展示）
    """
    batch_id: int
    drug_id: int
    drug_name: str = ""
    spec: str = ""
    warehouse_id: int
    warehouse_name: str = ""
    batch_no: str
    valid_date: date
    stock_num: int = Field(..., description="当前库存数量（最小单位）")
    is_expired: bool = Field(..., description="是否过期")
    remain_days: int = 0  # 距有效期剩余天数（负数=已过期）
    expiry_status: str = "正常"  # 正常/近效期/临期/已过期
    storage_location: str = ""
    created_at: datetime


# ===================== 阶段2：库存流水模型 =====================
class TransactionOut(BaseModel):
    """库存流水输出模型：联表补充药品/库房/批号信息"""
    trans_id: int
    batch_id: int
    drug_id: int
    drug_name: str = ""
    warehouse_id: int
    warehouse_name: str = ""
    batch_no: str = ""
    valid_date: date | None = None
    trans_type: str = Field(..., description="事务类型：入库 / 出库")
    biz_type: str = Field(..., description="业务类型：采购入库/报损出库等")
    change_num: int = Field(..., description="变动数量，正数入库，负数出库")
    before_num: int = Field(..., description="变动前库存")
    after_num: int = Field(..., description="变动后库存")
    biz_doc_no: str = Field("", description="业务单据编号")
    operator_name: str = Field("", description="操作人姓名")
    created_at: datetime