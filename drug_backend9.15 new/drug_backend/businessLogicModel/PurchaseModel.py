# ── 库存流水（阶段2） ──
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field




# ── 采购域

class OrderDetailIn(BaseModel):
    """订单明细输入行"""
    drug_id: int
    price: float = Field(..., gt=0)          # 采购单价
    order_num: int = Field(..., gt=0)         # 订购数量（最小单位）


class PurchaseOrderCreate(BaseModel):
    """创建采购订单（草稿）"""
    supplier_id: int
    remark: str = Field("", max_length=500)
    details: list[OrderDetailIn] = Field(..., min_length=1)


class PurchaseOrderUpdate(BaseModel):
    """修改订单（仅草稿/已驳回可改）"""
    supplier_id: Optional[int] = None
    remark: Optional[str] = Field(None, max_length=500)
    details: Optional[list[OrderDetailIn]] = None   # 传了则整体替换


class OrderAuditRequest(BaseModel):
    """订单审批动作"""
    action: str = Field(..., pattern="^(approve|reject)$")


class InboundDetailIn(BaseModel):
    """验收入库明细行：一行=一个批号；同一订单行多批号拆多行"""
    order_detail_id: int                       # 关联订单明细（累计到货）
    batch_no: str = Field(..., min_length=1, max_length=50)
    valid_date: date                            # 有效期（必须晚于今天）
    inbound_num: int = Field(..., gt=0)        # 本批实收数量
    price: float = Field(0, ge=0)              # 入库单价（默认取订单价）
    trace_codes: str = Field("", max_length=2000)  # 追溯码，英文逗号分隔（可空）


class InboundCreate(BaseModel):
    """创建验收入库单（待审核）"""
    order_id: int
    warehouse_id: int
    remark: str = Field("", max_length=500)
    details: list[InboundDetailIn] = Field(..., min_length=1)


class AuditRequest(BaseModel):
    """入库单审核动作"""
    action: str = Field(..., pattern="^(approve|reject)$")


class ReturnDetailIn(BaseModel):
    """采购退货明细行：定位批次"""
    batch_id: int
    num: int = Field(..., gt=0)


class PurchaseReturnCreate(BaseModel):
    """创建采购退货单（待复核）"""
    warehouse_id: int
    supplier_id: Optional[int] = None
    reason: str = Field(..., min_length=1, max_length=500)
    details: list[ReturnDetailIn] = Field(..., min_length=1)


class ReviewRequest(BaseModel):
    """退货单复核动作"""
    action: str = Field(..., pattern="^(approve|reject)$")


# ── 请领/盘点域（阶段3b，SRS 3.5.3 / 3.5.4） ──


class ApplyDetailIn(BaseModel):
    """请领明细输入行"""
    drug_id: int
    apply_num: int = Field(..., gt=0)         # 申请数量（最小单位）


class ApplyCreate(BaseModel):
    """创建请领单（草稿）"""
    apply_warehouse_id: int                   # 申请药房（药房类型库房）
    target_warehouse_id: int                  # 供货药库（药库类型库房）
    remark: str = Field("", max_length=500)
    details: list[ApplyDetailIn] = Field(..., min_length=1)


class ApplyAuditDetailIn(BaseModel):
    """审核时可调整实发数量的明细行"""
    detail_id: int
    real_send_num: int = Field(..., gt=0)


class ApplyAuditRequest(BaseModel):
    """请领单审核动作：approve 需带实发明细（缺省=按申请量发）"""
    action: str = Field(..., pattern="^(approve|reject)$")
    details: list[ApplyAuditDetailIn] = []    # 仅 approve 时使用；未列出的明细按申请量发


class StocktakeCreate(BaseModel):
    """创建盘点单：抽盘时 drug_ids 指定药品子集，全盘忽略"""
    warehouse_id: int
    take_type: str = Field(..., pattern="^(全盘|抽盘)$")
    drug_ids: list[int] = []                  # 抽盘的药品ID列表
    reason: str = Field("", max_length=500)


class StocktakeLockRequest(BaseModel):
    """盘点锁定开关"""
    locked: bool


class StocktakeActualIn(BaseModel):
    """实盘录入行"""
    snapshot_id: int
    actual_num: int = Field(..., ge=0)        # 实盘数量（0=盘亏到零）


class StocktakeActualRequest(BaseModel):
    """实盘批量录入"""
    items: list[StocktakeActualIn] = Field(..., min_length=1)
    reason: str = Field("", max_length=500)   # 差异原因（提交用，录入时可不填）


class StocktakeAuditRequest(BaseModel):
    """盘点差异审批动作"""
    action: str = Field(..., pattern="^(approve|reject)$")