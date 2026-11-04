"""阶段1数据模型：用户/库房/分类/药品字典/供应商/资质/审计日志

- drug_batch 批次库存主表在阶段2加入；本阶段不建库存表
- 分类为树形（parent_id 自引用），药品↔分类多对多
- 审计日志只插入；业务单据软删除（is_deleted 标记）
"""
from datetime import date, datetime

from sqlalchemy import (
    BigInteger, Boolean, Date, DateTime, Float, ForeignKey, Integer, String,
    Text, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Table, Column

from config.database import Base

# 系统角色（SRS 2.2；麻精管理员已按决策去除）
ROLES = {
    "warehouse_admin": "药库管理员",
    "outpatient_pharmacist": "门诊药房药师",
    "inpatient_pharmacist": "住院药房药师",
    "director": "药学部主任",
    "doctor": "临床医生",
    "admin": "系统管理员",
}


class User(Base):
    __tablename__ = "user"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    real_name: Mapped[str] = mapped_column(String(50), nullable=False)
    role: Mapped[str] = mapped_column(String(30), nullable=False)  # ROLES key
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="启用")
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)


class Warehouse(Base):
    """库房档案（SRS 5.1.1）—— 每库房独立批次库存（阶段2）"""
    __tablename__ = "warehouse"

    warehouse_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    warehouse_name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    warehouse_type: Mapped[str] = mapped_column(String(20), nullable=False)  # 药库/门诊药房/住院药房/急诊药房
    address: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="启用")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)


class Category(Base):
    """树形分类（SRS 3.1.2）：parent_id 自引用，同级名称唯一（业务层校验）"""
    __tablename__ = "category"

    category_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("category.category_id"), nullable=True
    )

    parent: Mapped["Category | None"] = relationship(
        "Category", remote_side=[category_id], back_populates="children"
    )
    # 注：删除校验在业务层（阻止删除有子分类的节点），此处不加 cascade
    children: Mapped[list["Category"]] = relationship(
        "Category", back_populates="parent"
    )


# 药品↔分类 多对多关联表
drug_category = Table(
    "drug_category",
    Base.metadata,
    Column("drug_id", ForeignKey("drug_info.drug_id"), primary_key=True),
    Column("category_id", ForeignKey("category.category_id"), primary_key=True),
)


class DrugInfo(Base):
    """药品字典（SRS 3.1.1 全字段）"""
    __tablename__ = "drug_info"

    drug_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    generic_name: Mapped[str] = mapped_column(String(100), nullable=False)      # 通用名
    trade_name: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    dosage_form: Mapped[str] = mapped_column(String(20), nullable=False)        # 剂型
    spec: Mapped[str] = mapped_column(String(50), nullable=False)               # 规格
    conversion_factor: Mapped[int] = mapped_column(Integer, nullable=False, default=1)  # 转换系数
    min_unit: Mapped[str] = mapped_column(String(10), nullable=False)           # 最小单位
    package_unit: Mapped[str] = mapped_column(String(10), nullable=False)       # 包装单位
    manufacturer: Mapped[str] = mapped_column(String(200), nullable=False)      # 生产企业
    approval_no: Mapped[str] = mapped_column(String(50), nullable=False)        # 批准文号
    national_code: Mapped[str] = mapped_column(String(20), nullable=False, default="")   # 国家药品编码
    insurance_code: Mapped[str] = mapped_column(String(20), nullable=False)     # 医保编码
    insurance_type: Mapped[str] = mapped_column(String(10), nullable=False)     # 甲类/乙类/丙类
    is_basic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)       # 基药
    is_central_purchase: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # 集采
    cp_batch: Mapped[str] = mapped_column(String(20), nullable=False, default="")        # 集采批次
    cp_price: Mapped[float | None] = mapped_column(Float, nullable=True)                 # 集采中选价
    retail_price: Mapped[float] = mapped_column(Float, nullable=False)                   # 最高零售价
    high_alert: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)     # 高警示
    cold_storage: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)   # 冷藏
    # 特殊管理标志（SRS 3.1.1 多选）：麻/精一/精二/毒性/放射性，逗号分隔存串；空串=普通药品
    # 高警示单列 high_alert 字段（历史已存在），此处只存麻精毒放四类
    special_type: Mapped[str] = mapped_column(String(50), nullable=False, default="")
    threshold: Mapped[int] = mapped_column(Integer, nullable=False, default=10)          # 库存预警阈值
    stock_upper: Mapped[int | None] = mapped_column(Integer, nullable=True)             # 库存上限阈值（None=不设上限，SRS 3.5.6 上限预警用）
    expiry_alert_days: Mapped[int] = mapped_column(Integer, nullable=False, default=180) # 效期预警天数
    storage_condition: Mapped[str] = mapped_column(String(10), nullable=False, default="常温")  # 存储条件
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="启用")
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    categories: Mapped[list[Category]] = relationship(secondary=drug_category)


class SupplierInfo(Base):
    """供应商档案（SRS 3.3.1 全字段，软删除）"""
    __tablename__ = "supplier_info"

    supplier_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    credit_code: Mapped[str] = mapped_column(String(18), nullable=False, unique=True)  # 统一社会信用代码
    legal_person: Mapped[str] = mapped_column(String(50), nullable=False)
    contact_person: Mapped[str] = mapped_column(String(50), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(20), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    business_scope: Mapped[str] = mapped_column(String(500), nullable=False)
    bank_name: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    bank_account: Mapped[str] = mapped_column(String(30), nullable=False, default="")
    capacity_eval: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    reputation: Mapped[int] = mapped_column(Integer, nullable=False, default=80)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="启用")
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    qualifications: Mapped[list["SupplierQualification"]] = relationship(back_populates="supplier")


class SupplierQualification(Base):
    """供应商资质（SRS 3.3.2）"""
    __tablename__ = "supplier_qualification"

    qual_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("supplier_info.supplier_id"), nullable=False)
    qual_type: Mapped[str] = mapped_column(String(50), nullable=False)   # 营业执照/药品经营许可证/GSP证书...
    qual_no: Mapped[str] = mapped_column(String(50), nullable=False)
    issue_org: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    valid_from: Mapped[date] = mapped_column(Date, nullable=False)
    valid_until: Mapped[date] = mapped_column(Date, nullable=False)
    attachment: Mapped[str] = mapped_column(String(500), nullable=False, default="")  # 附件路径（可空）
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    supplier: Mapped["SupplierInfo"] = relationship(back_populates="qualifications")


class AuditLog(Base):
    """审计日志（SRS 4.2）：只插入，禁止更新删除"""
    __tablename__ = "audit_log"

    log_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    username: Mapped[str] = mapped_column(String(50), nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)      # 登录/新增/修改/删除/审批...
    module: Mapped[str] = mapped_column(String(50), nullable=False)      # 用户管理/药品字典/...
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    ip: Mapped[str] = mapped_column(String(50), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)


class DrugBatch(Base):
    """批次库存主表（SRS 5.1.2 核心）—— 药品+库房+批号+有效期为最小库存单元

    设计要点：
    - stock_num 当前可用库存；>=0 校验在业务层实现（MySQL 无表级 CHECK）
    - is_expired 过期标志：由 services.inventory.sync_expired_flags() 查询/预警时同步
    - 联合唯一 (drug_id, warehouse_id, batch_no, valid_date)：同药同库同批号同效期只有一行
    - 本表是系统唯一当前库存来源；单据与流水仅作历史凭证（SRS 5.2 核心逻辑）
    """
    __tablename__ = "drug_batch"
    __table_args__ = (
        UniqueConstraint("drug_id", "warehouse_id", "batch_no", "valid_date",
                         name="uq_drug_batch"),
    )

    batch_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    drug_id: Mapped[int] = mapped_column(ForeignKey("drug_info.drug_id"), nullable=False)   # 药品ID
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouse.warehouse_id"), nullable=False)  # 所属库房ID
    batch_no: Mapped[str] = mapped_column(String(50), nullable=False)                       # 生产批号
    valid_date: Mapped[date] = mapped_column(Date, nullable=False)                          # 有效期
    stock_num: Mapped[int] = mapped_column(Integer, nullable=False, default=0)              # 当前可用库存
    is_expired: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)        # 是否过期（同步计算）
    storage_location: Mapped[str] = mapped_column(String(50), nullable=False, default="")   # 货位号
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)  # 生成时间

    # 关联（仅查询用，不做级联操作）
    drug: Mapped["DrugInfo"] = relationship()
    warehouse: Mapped["Warehouse"] = relationship()


class InventoryTransaction(Base):
    """库存流水（SRS 3.5.8）—— 只允许 insert，禁止 update/delete，保存>=5年

    记录每次库存变更历史；不保存当前结存（当前库存唯一来源是 drug_batch）。
    防篡改约束在业务层实现：任何路由不提供流水修改/删除接口。
    """
    __tablename__ = "inventory_transaction"

    trans_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("drug_batch.batch_id"), nullable=False)  # 批次ID
    trans_type: Mapped[str] = mapped_column(String(10), nullable=False)    # 入库 / 出库
    biz_type: Mapped[str] = mapped_column(String(20), nullable=False)      # 业务类型：期初入库/采购入库/报损出库...
    change_num: Mapped[int] = mapped_column(Integer, nullable=False)       # 变更数量（正数入库/负数出库）
    before_num: Mapped[int] = mapped_column(Integer, nullable=False)       # 变更前批次库存
    after_num: Mapped[int] = mapped_column(Integer, nullable=False)        # 变更后批次库存
    biz_doc_no: Mapped[str] = mapped_column(String(30), nullable=False, default="")  # 关联业务单据号
    operator_id: Mapped[int] = mapped_column(Integer, nullable=False)      # 操作人ID
    operator_name: Mapped[str] = mapped_column(String(50), nullable=False) # 操作人姓名
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)  # 操作时间


# ============================================================
# 阶段3a：采购域模型（SRS 3.4）
# 状态机与数值校验全部在业务层（routers）实现；
# 订单本身不动库存，仅产生"在途数量"（明细 arrived_num 汇总，SRS 3.4.2）
# ============================================================


class PurchaseOrder(Base):
    """采购订单主表（SRS 3.4.2）

    状态机：草稿→待审批→已批准→采购中→部分收货→已完成
           待审批→已驳回（可修改后重新提交）；已批准/采购中→已取消
    订单金额超 AUDIT_APPROVE_THRESHOLD 审批人必须是主任（业务层校验）。
    """
    __tablename__ = "purchase_order"

    order_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_no: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)  # 订单号 PO000001
    supplier_id: Mapped[int] = mapped_column(ForeignKey("supplier_info.supplier_id"), nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="草稿")
    total_amount: Mapped[float] = mapped_column(Float, nullable=False, default=0)  # 业务层计算
    remark: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    creator_id: Mapped[int] = mapped_column(Integer, nullable=False)               # 制单人
    auditor_id: Mapped[int | None] = mapped_column(Integer, nullable=True)         # 审批人
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    details: Mapped[list["PurchaseOrderDetail"]] = relationship(back_populates="order")


class PurchaseOrderDetail(Base):
    """采购订单明细：药品 + 单价 + 订购数量 + 已到货累计（部分到货依据）"""
    __tablename__ = "purchase_order_detail"

    detail_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("purchase_order.order_id"), nullable=False)
    drug_id: Mapped[int] = mapped_column(ForeignKey("drug_info.drug_id"), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)          # 采购单价
    order_num: Mapped[int] = mapped_column(Integer, nullable=False)      # 订购数量
    arrived_num: Mapped[int] = mapped_column(Integer, nullable=False, default=0)  # 已到货累计

    order: Mapped["PurchaseOrder"] = relationship(back_populates="details")


class InboundOrder(Base):
    """入库单主表（SRS 3.4.3 / 3.5.1）

    验收保存≠入库；status 审核通过才经 services.inventory 增加批次库存、
    写流水、扣在途、累计订单到货数量。类型固定"采购入库"（阶段3a）。
    """
    __tablename__ = "inbound_order"

    inbound_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inbound_no: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)  # IN000001
    order_id: Mapped[int | None] = mapped_column(ForeignKey("purchase_order.order_id"), nullable=True)  # 关联采购订单
    supplier_id: Mapped[int | None] = mapped_column(ForeignKey("supplier_info.supplier_id"), nullable=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouse.warehouse_id"), nullable=False)
    inbound_type: Mapped[str] = mapped_column(String(10), nullable=False, default="采购入库")
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="待审核")  # 待审核/已审核/已驳回
    remark: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    creator_id: Mapped[int] = mapped_column(Integer, nullable=False)
    auditor_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    details: Mapped[list["InboundDetail"]] = relationship(back_populates="inbound")


class InboundDetail(Base):
    """入库明细：一行 = 药品+批号+效期 组合；同一订单明细多批号到货拆多行（SRS 3.4.3）"""
    __tablename__ = "inbound_detail"

    detail_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inbound_id: Mapped[int] = mapped_column(ForeignKey("inbound_order.inbound_id"), nullable=False)
    order_detail_id: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 关联订单明细（累计到货用）
    drug_id: Mapped[int] = mapped_column(ForeignKey("drug_info.drug_id"), nullable=False)
    batch_no: Mapped[str] = mapped_column(String(50), nullable=False)
    valid_date: Mapped[date] = mapped_column(Date, nullable=False)
    inbound_num: Mapped[int] = mapped_column(Integer, nullable=False)     # 实收数量
    price: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    trace_codes: Mapped[str] = mapped_column(Text, nullable=False, default="")  # 追溯码，逗号分隔

    inbound: Mapped["InboundOrder"] = relationship(back_populates="details")


class TraceCodeRecord(Base):
    """追溯码记录（SRS 3.4.3）：20位唯一码绑定批次；入库审核时写入"""
    __tablename__ = "trace_code_record"

    trace_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("drug_batch.batch_id"), nullable=False)
    trace_code: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    inbound_no: Mapped[str] = mapped_column(String(30), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)


class OutboundOrder(Base):
    """出库单主表（SRS 3.5.2）—— 阶段3a 用于采购退货；阶段3b 调拨复用

    状态：待复核 → 已复核（复核通过才扣库存写流水）/ 已驳回
    """
    __tablename__ = "outbound_order"

    outbound_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    outbound_no: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)  # RT000001
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouse.warehouse_id"), nullable=False)
    outbound_type: Mapped[str] = mapped_column(String(20), nullable=False)  # 供应商退货出库/药房调拨出库...
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="待复核")
    reason: Mapped[str] = mapped_column(String(500), nullable=False, default="")  # 退货原因
    supplier_id: Mapped[int | None] = mapped_column(ForeignKey("supplier_info.supplier_id"), nullable=True)  # 退货供应商
    creator_id: Mapped[int] = mapped_column(Integer, nullable=False)
    reviewer_id: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 复核人（SRS：出库需复核）
    apply_id: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 关联请领单（调拨出库时填，接收/作废回滚用）
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    details: Mapped[list["OutboundDetail"]] = relationship(back_populates="outbound")


class OutboundDetail(Base):
    """出库明细：定位到批次（采购退货/调拨等需精确批次的业务）"""
    __tablename__ = "outbound_detail"

    detail_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    outbound_id: Mapped[int] = mapped_column(ForeignKey("outbound_order.outbound_id"), nullable=False)
    batch_id: Mapped[int] = mapped_column(ForeignKey("drug_batch.batch_id"), nullable=False)
    drug_id: Mapped[int] = mapped_column(ForeignKey("drug_info.drug_id"), nullable=False)
    outbound_num: Mapped[int] = mapped_column(Integer, nullable=False)

    outbound: Mapped["OutboundOrder"] = relationship(back_populates="details")


# ============================================================
# 阶段3b：请领调拨 / 库存盘点模型（SRS 3.5.3 / 3.5.4）
# ============================================================


class DrugApply(Base):
    """药房请领单主表（SRS 3.5.3 / 5.1.3）

    状态机：草稿→待审核→已出库（=在途）→已完成（药房确认接收）
           待审核→已驳回（可修改重提）；已出库超3天未接收→已作废（回滚药库库存）
    已出库未接收 = 在途库存，不计入药房可用库存（SRS 术语表）。
    """
    __tablename__ = "drug_apply"

    apply_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    apply_no: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)  # AP000001
    apply_warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouse.warehouse_id"), nullable=False)  # 申请药房
    target_warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouse.warehouse_id"), nullable=False)  # 供货药库
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="草稿")
    apply_user_id: Mapped[int] = mapped_column(Integer, nullable=False)             # 申请人
    audit_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)      # 审核人
    outbound_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)  # 药库出库时间（在途3天计时起点）
    remark: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    details: Mapped[list["DrugApplyDetail"]] = relationship(back_populates="apply")


class DrugApplyDetail(Base):
    """请领明细（SRS 5.1.3）：apply_num 申请数量；real_send_num 实发数量（审核时填）"""
    __tablename__ = "drug_apply_detail"

    detail_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    apply_id: Mapped[int] = mapped_column(ForeignKey("drug_apply.apply_id"), nullable=False)
    drug_id: Mapped[int] = mapped_column(ForeignKey("drug_info.drug_id"), nullable=False)
    apply_num: Mapped[int] = mapped_column(Integer, nullable=False)
    real_send_num: Mapped[int | None] = mapped_column(Integer, nullable=True)

    apply: Mapped["DrugApply"] = relationship(back_populates="details")


class Stocktake(Base):
    """库存盘点单（SRS 3.5.4）

    流程：创建（生成快照锁定账面）→ 盘点锁定 → 录实盘 → 差异提交审批
          → 审批通过逐批盘盈入库/盘亏出库；驳回可改实盘重提。
    """
    __tablename__ = "stocktake"

    stocktake_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stocktake_no: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)  # ST000001
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouse.warehouse_id"), nullable=False)
    take_type: Mapped[str] = mapped_column(String(10), nullable=False)     # 全盘/抽盘
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="盘点中")  # 盘点中/待审批/已完成/已驳回
    is_locked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)    # 盘点锁定：锁定后禁止该库房出入库
    diff_amount: Mapped[float] = mapped_column(Float, nullable=False, default=0)       # 盈亏金额（超阈值需主任审批）
    reason: Mapped[str] = mapped_column(String(500), nullable=False, default="")       # 差异原因
    creator_id: Mapped[int] = mapped_column(Integer, nullable=False)
    auditor_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    snapshots: Mapped[list["InventorySnapshot"]] = relationship(back_populates="stocktake")


class InventorySnapshot(Base):
    """盘点快照明细（SRS 3.5.4）：创建盘点单时锁定账面 book_num；实盘填 actual_num"""
    __tablename__ = "inventory_snapshot"

    snapshot_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stocktake_id: Mapped[int] = mapped_column(ForeignKey("stocktake.stocktake_id"), nullable=False)
    batch_id: Mapped[int] = mapped_column(ForeignKey("drug_batch.batch_id"), nullable=False)
    drug_id: Mapped[int] = mapped_column(ForeignKey("drug_info.drug_id"), nullable=False)
    batch_no: Mapped[str] = mapped_column(String(50), nullable=False)
    valid_date: Mapped[date] = mapped_column(Date, nullable=False)
    book_num: Mapped[int] = mapped_column(Integer, nullable=False)               # 账面数量（快照时刻）
    actual_num: Mapped[int | None] = mapped_column(Integer, nullable=True)       # 实盘数量（空=未盘）

    stocktake: Mapped["Stocktake"] = relationship(back_populates="snapshots")
