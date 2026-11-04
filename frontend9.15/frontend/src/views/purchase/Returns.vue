<!--
  ============================================================
  文件职责：采购退货页面（SRS 3.4.4）
  功能说明：
    1. 退货单列表：单号/库房/原因/状态/操作(复核)
    2. 新建退货：选库房 → 从该库房批次库存中勾选批次与数量 → 原因 → 保存
    3. 复核：通过后扣库存（供应商退货出库）
  ============================================================
-->
<template>
  <div class="his-card">
    <div class="his-page-header"><h3>采购退货</h3></div>

    <!-- 工具栏 -->
    <div class="his-toolbar">
      <el-select v-model="query.status" placeholder="全部状态" clearable style="width: 130px" @change="load">
        <el-option v-for="s in ['待复核', '已复核', '已驳回']" :key="s" :label="s" :value="s" />
      </el-select>
      <el-button type="primary" @click="openCreate">+ 新建退货单</el-button>
    </div>

    <!-- 退货单表格 -->
    <el-table :data="items" v-loading="loading" stripe>
      <el-table-column prop="outbound_no" label="退货单号" width="110" align="center" />
      <el-table-column prop="warehouse_name" label="库房" width="110" align="center" />
      <el-table-column prop="reason" label="退货原因" min-width="150" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === '已复核' ? 'success' : row.status === '已驳回' ? 'danger' : 'warning'"
                  size="small">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="170" align="center" />
      <el-table-column label="操作" width="140" align="center">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDetail(row)">详情</el-button>
          <template v-if="row.status === '待复核'">
            <el-button link type="success" @click="doReview(row, 'approve')">复核</el-button>
            <el-button link type="danger" @click="doReview(row, 'reject')">驳回</el-button>
          </template>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination class="his-pager" v-model:current-page="query.page" v-model:page-size="query.page_size"
      :total="total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next" background
      @size-change="load" @current-change="load" />

    <!-- 新建退货单对话框 -->
    <el-dialog v-model="dlgVisible" title="新建采购退货" width="720">
      <el-form :model="form" label-width="80px">
        <el-form-item label="退货库房" required>
          <el-select v-model="form.warehouse_id" style="width: 100%" @change="loadBatches">
            <el-option v-for="w in warehouses" :key="w.warehouse_id" :label="w.warehouse_name" :value="w.warehouse_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="退货原因" required>
          <el-input v-model="form.reason" maxlength="500" />
        </el-form-item>
        <!-- 批次勾选表格 -->
        <el-table :data="batches" size="small" border max-height="320"
                  @selection-change="(s) => (selected = s)">
          <el-table-column type="selection" width="45" :selectable="(b) => b.stock_num > 0 && !b.is_expired" />
          <el-table-column prop="drug_name" label="药品" min-width="130" />
          <el-table-column prop="batch_no" label="批号" width="100" align="center" />
          <el-table-column prop="valid_date" label="有效期" width="110" align="center" />
          <el-table-column prop="stock_num" label="库存" width="80" align="right" />
          <el-table-column label="退货数量" width="130">
            <template #default="{ row }">
              <el-input-number v-model="row.returnNum" :min="1" :max="row.stock_num" size="small"
                               :controls="false" style="width: 100%" />
            </template>
          </el-table-column>
        </el-table>
      </el-form>
      <template #footer>
        <el-button @click="dlgVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="save">保存（待复核）</el-button>
      </template>
    </el-dialog>

    <!-- 详情抽屉 -->
    <el-drawer v-model="detailVisible" title="退货单详情" size="560px">
      <template v-if="detail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="退货单号">{{ detail.outbound_no }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ detail.status }}</el-descriptions-item>
          <el-descriptions-item label="库房">{{ detail.warehouse_name }}</el-descriptions-item>
          <el-descriptions-item label="原因">{{ detail.reason }}</el-descriptions-item>
        </el-descriptions>
        <h4 style="margin: 12px 0 8px">退货明细</h4>
        <el-table :data="detail.details" size="small" border>
          <el-table-column prop="drug_name" label="药品" min-width="120" />
          <el-table-column prop="batch_no" label="批号" width="90" align="center" />
          <el-table-column prop="outbound_num" label="数量" width="70" align="right" />
        </el-table>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../utils/request'

/* ---------- 响应式数据 ---------- */
const items = ref([])
const total = ref(0)
const loading = ref(false)
const submitting = ref(false)
const warehouses = ref([])
const batches = ref([])
const selected = ref([])
const detailVisible = ref(false)
const detail = ref(null)
const query = reactive({ status: '', page: 1, page_size: 20 })
const dlgVisible = ref(false)
const form = reactive({ warehouse_id: undefined, reason: '' })

/* ---------- 方法 ---------- */
// 加载退货单列表
async function load() {
  loading.value = true
  try {
    const params = { page: query.page, page_size: query.page_size }
    if (query.status) params.status = query.status
    const res = await request.get('/v1/purchase-returns', { params })
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

// 加载库房下拉
async function loadWarehouses() {
  const res = await request.get('/v1/warehouses')
  warehouses.value = res.data || []
}

// 加载库房批次（供勾选退货）
async function loadBatches(wid) {
  const res = await request.get('/v1/batches', {
    params: { warehouse_id: wid, page: 1, page_size: 100 },
  })
  batches.value = (res.data.items || []).map((b) => ({ ...b, returnNum: 1 }))
}

// 打开新建对话框
async function openCreate() {
  Object.assign(form, { warehouse_id: warehouses.value[0]?.warehouse_id, reason: '' })
  batches.value = []
  if (form.warehouse_id) await loadBatches(form.warehouse_id)
  dlgVisible.value = true
}

// 保存退货单
async function save() {
  if (!form.warehouse_id || !form.reason || !selected.value.length) {
    ElMessage.warning('请选择库房、填写原因并勾选退货批次')
    return
  }
  submitting.value = true
  try {
    const res = await request.post('/v1/purchase-returns', {
      warehouse_id: form.warehouse_id, reason: form.reason,
      details: selected.value.map((b) => ({ batch_id: b.batch_id, num: b.returnNum })),
    })
    if (res.code === 200) {
      ElMessage.success('退货单已保存，待复核')
      dlgVisible.value = false
      load()
    }
  } finally {
    submitting.value = false
  }
}

// 详情抽屉
async function openDetail(row) {
  const res = await request.get(`/v1/purchase-returns/${row.outbound_id}`)
  detail.value = res.data
  detailVisible.value = true
}

// 复核（通过/驳回）
async function doReview(row, action) {
  if (action === 'approve') {
    await ElMessageBox.confirm(
      `确认复核通过退货单 ${row.outbound_no}？复核后将扣减批次库存。`, '复核确认', { type: 'warning' })
  }
  const res = await request.post(`/v1/purchase-returns/${row.outbound_id}/review`, { action })
  if (res.code === 200) {
    ElMessage.success(res.message)
    load()
  }
}

/* ---------- 生命周期 ---------- */
onMounted(async () => {
  await loadWarehouses()
  load()
})
</script>
