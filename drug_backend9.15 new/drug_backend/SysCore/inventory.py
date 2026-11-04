"""库存核心服务—— 全系统库存变更唯一入口
设计要点：
- 所有库存变更必经本模块：先更新 drug_batch，再追加 inventory_transaction 流水
- 本模块不 commit，由调用方（router / 阶段3-4 单据审核）控制事务边界，
  保证「批次更新 + 流水写入 + 审计日志」在同一个事务内提交
- 出库策略 FEFO 近效期优先（config.OUTBOUND_STRATEGY 可切换 FIFO）
- 过期批次禁止出库，在批次筛选时直接排除并给出明确提示
"""
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from config.globalConfig import OUTBOUND_STRATEGY
from models.models_drug import DrugBatch, InventoryTransaction, User
from utils import BizError


def sync_expired_flags(db: Session) -> int:
    """同步过期标志（SRS 3.5.7）：valid_date < 今天 → is_expired=True

    无后台定时任务，在批次查询/预警计算/出库前调用。
    同时处理效期被延展的批次（阶段4效期修改场景）恢复标志。
    返回本次变更的批次数（调用方负责 commit）。
    """
    today = date.today()
    changed = 0
    # 标记新过期批次
    for b in db.scalars(select(DrugBatch).where(
            DrugBatch.valid_date < today, DrugBatch.is_expired == False)):
        b.is_expired = True
        changed += 1
    # 恢复被延展效期的批次
    for b in db.scalars(select(DrugBatch).where(
            DrugBatch.valid_date >= today, DrugBatch.is_expired == True)):
        b.is_expired = False
        changed += 1
    if changed:
        db.flush()
    return changed


def available_stock(db: Session, drug_id: int, warehouse_id: int) -> int:
    """可用库存 = 该药品该库房全部未过期批次库存之和（过期批次不可用）"""
    batches = db.scalars(select(DrugBatch).where(
        DrugBatch.drug_id == drug_id,
        DrugBatch.warehouse_id == warehouse_id,
        DrugBatch.is_expired == False,
    )).all()
    return sum(b.stock_num for b in batches)


def check_warehouse_unlocked(db: Session, warehouse_id: int) -> None:
    """盘点锁定校验（SRS 3.5.4）：锁定中的盘点单存在时，该库房禁止出入库

    盘点审批通过时先解锁（is_locked=False + flush）再生成盘盈/盘亏，避免自锁。
    """
    from models.models_drug import Stocktake
    locked = db.scalar(select(Stocktake.stocktake_id).where(
        Stocktake.warehouse_id == warehouse_id,
        Stocktake.is_locked == True,  # noqa: E712
        Stocktake.status.in_(("盘点中", "待审批")),
    ).limit(1))
    if locked:
        raise BizError("该库房盘点锁定中，禁止出入库操作")


def inbound(db: Session, *, drug_id: int, warehouse_id: int, batch_no: str,
            valid_date: date, num: int, biz_type: str, biz_doc_no: str = "",
            user: User | None = None, storage_location: str = "") -> dict:
    """入库：找到或创建批次 → 加库存 → 追加流水

    返回 {"batch": DrugBatch, "transaction": InventoryTransaction}。
    注意：本函数不校验药品/库房状态与效期合法性（由调用方按业务规则校验）。
    """
    if num <= 0:
        raise BizError("入库数量必须大于0")
    check_warehouse_unlocked(db, warehouse_id)  # 盘点锁定校验（SRS 3.5.4）
    # 联合唯一键定位批次：不存在则创建
    batch = db.scalar(select(DrugBatch).where(
        DrugBatch.drug_id == drug_id,
        DrugBatch.warehouse_id == warehouse_id,
        DrugBatch.batch_no == batch_no,
        DrugBatch.valid_date == valid_date,
    ))
    if batch is None:
        batch = DrugBatch(drug_id=drug_id, warehouse_id=warehouse_id,
                          batch_no=batch_no, valid_date=valid_date,
                          storage_location=storage_location)
        db.add(batch)
        db.flush()  # 取自增 batch_id
    before = batch.stock_num
    batch.stock_num = before + num
    txn = _write_txn(db, batch, "入库", biz_type, num, before, biz_doc_no, user)
    return {"batch": batch, "transaction": txn}


def outbound(db: Session, *, drug_id: int, warehouse_id: int, num: int,
             biz_type: str, biz_doc_no: str = "", user: User | None = None) -> list[dict]:
    """出库：按 FEFO/FIFO 策略跨批次扣减，每批写一条流水

    返回 [{"batch": DrugBatch, "transaction": InventoryTransaction}, ...]（按扣减顺序）。
    过期批次在 _pick_batches 中被排除（SRS：过期禁止出库，仅可报损）。
    """
    if num <= 0:
        raise BizError("出库数量必须大于0")
    check_warehouse_unlocked(db, warehouse_id)  # 盘点锁定校验（SRS 3.5.4）
    # 先同步过期标志，确保拦截基于最新状态
    sync_expired_flags(db)
    batches = _pick_batches(db, drug_id, warehouse_id)
    total = sum(b.stock_num for b in batches)
    if total < num:
        # 区分「纯库存不足」与「有库存但已过期被拦截」两种场景，提示更友好
        expired_stock = db.scalar(select(DrugBatch.stock_num).where(
            DrugBatch.drug_id == drug_id,
            DrugBatch.warehouse_id == warehouse_id,
            DrugBatch.is_expired == True,
            DrugBatch.stock_num > 0,
        ).limit(1))
        if expired_stock:
            raise BizError("存在过期批次库存，过期药品禁止出库，仅可报损处理")
        raise BizError(f"库存不足：可用 {total}，需出库 {num}")
    results, remaining = [], num
    for b in batches:
        if remaining <= 0:
            break
        take = min(b.stock_num, remaining)  # 本批次扣减数量
        before = b.stock_num
        b.stock_num = before - take
        txn = _write_txn(db, b, "出库", biz_type, -take, before, biz_doc_no, user)
        results.append({"batch": b, "transaction": txn})
        remaining -= take
    return results


def outbound_batch(db: Session, *, batch_id: int, num: int, biz_type: str,
                   biz_doc_no: str = "", user: User | None = None) -> dict:
    """指定批次出库（采购退货/报损等需精确定位批次的业务；区别于 FEFO 的 outbound）

    返回 {"batch": DrugBatch, "transaction": InventoryTransaction}。
    过期批次拦截（SRS：过期药品禁止出库，仅可报损）。
    """
    if num <= 0:
        raise BizError("出库数量必须大于0")
    batch = db.get(DrugBatch, batch_id)
    if not batch:
        raise BizError("批次不存在")
    check_warehouse_unlocked(db, batch.warehouse_id)  # 盘点锁定校验（SRS 3.5.4）
    sync_expired_flags(db)
    if batch.is_expired:
        raise BizError("该批次已过期，过期药品禁止出库，仅可报损处理")
    if batch.stock_num < num:
        raise BizError(f"批次库存不足：可用 {batch.stock_num}，需出库 {num}")
    before = batch.stock_num
    batch.stock_num = before - num
    txn = _write_txn(db, batch, "出库", biz_type, -num, before, biz_doc_no, user)
    return {"batch": batch, "transaction": txn}


def _pick_batches(db: Session, drug_id: int, warehouse_id: int) -> list[DrugBatch]:
    """按出库策略返回可用批次：库存>0 且未过期

    FEFO 近效期优先（valid_date 升序，默认）；FIFO 先进先出（batch_id 升序）
    """
    q = select(DrugBatch).where(
        DrugBatch.drug_id == drug_id,
        DrugBatch.warehouse_id == warehouse_id,
        DrugBatch.stock_num > 0,
        DrugBatch.is_expired == False,
    )
    order = DrugBatch.valid_date if OUTBOUND_STRATEGY == "FEFO" else DrugBatch.batch_id
    return list(db.scalars(q.order_by(order)).all())


def _write_txn(db: Session, batch: DrugBatch, trans_type: str, biz_type: str,
               change_num: int, before_num: int, biz_doc_no: str,
               user: User | None) -> InventoryTransaction:
    """追加一条库存流水（只插入，禁止修改删除）"""
    txn = InventoryTransaction(
        batch_id=batch.batch_id,
        trans_type=trans_type,
        biz_type=biz_type,
        change_num=change_num,          # 正数入库 / 负数出库
        before_num=before_num,          # 变更前批次库存
        after_num=batch.stock_num,      # 变更后批次库存
        biz_doc_no=biz_doc_no,
        operator_id=user.user_id if user else 0,
        operator_name=user.real_name if user else "系统",
    )
    db.add(txn)
    db.flush()  # 取 trans_id 供调用方返回
    return txn