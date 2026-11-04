<!--
  ============================================================
  文件职责：验收入库页面（SRS 3.4.3）
  功能说明：
    1. 入库单列表：单号/关联订单/供应商/库房/状态/时间/操作(审核)
    2. 新建验收入库对话框：
       a. 选择已批准/采购中/部分收货的订单（下拉）
       b. 订单明细带出为可编辑行：可拆多批号（每行填批号/有效期/实收/追溯码）
       c. 提交生成待审核入库单
    3. 审核操作：通过/驳回（approve 后库存才变化）
  ============================================================
-->
<template>
  <div class="his-card">
    <div class="his-page-header"><h3>验收入库</h3></div>

    <!-- 工具栏 -->
    <div class="his-toolbar">
      <el-select v-model="query.status" placeholder="全部状态" clearable style="width: 130px" @change="load">
        <el-option v-for="s in ['待审核', '已审核', '已驳回']" :key="s" :label="s" :value="s" />
      </el-select>
      <el-button type="primary" @click="openCreate">+ 新建入库单</el-button>
    </div>

    <!-- 入库单表格 -->
    <el-table :data="items" v-loading="loading" stripe>
      <el-table-column prop="inbound_no" label="入库单号" width="110" align="center" />
      <el-table-column prop="order_no" label="关联订单" width="110" align="center">
        <template #default="{ row }">{{ row.order_no || '-' }}</template>
      </el-table-column>
      <el-table-column prop="supplier_name" label="供应商" min-width="130" />
      <el-table-column prop="warehouse_name" label="入库库房" width="110" align="center" />
      <el-table-column prop="status" label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === '已审核' ? 'success' : row.status === '已驳回' ? 'danger' : 'warning'"
                  size="small">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="170" align="center" />
      <el-table-column label="操作" width="150" align="center">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDetail(row)">详情</el-button>
          <template v-if="row.status === '待审核'">
            <el-button link type="success" @click="doAudit(row, 'approve')">通过</el-button>
            <el-button link type="danger" @click="doAudit(row, 'reject')">驳回</el-button>
          </template>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination class="his-pager" v-model:current-page="query.page" v-model:page-size="query.page_size"
      :total="total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next" background
      @size-change="load" @current-change="load" />

    <!-- 新建入库单对话框 -->
    <el-dialog v-model="dlgVisible" title="新建验收入库" width="860">
      <el-form :model="form" label-width="80px">
        <div style="display: flex; gap: 12px">
          <el-form-item label="采购订单" required style="flex: 1">
            <el-select v-model="form.order_id" style="width: 100%" placeholder="选择订单（已批准/采购中/部分收货）"
                       @change="onOrderChange">
              <el-option v-for="o in receivableOrders" :key="o.order_id"
                :label="`${o.order_no}（${o.supplier_name}）`" :value="o.order_id" />
            </el-select>
          </el-form-item>
          <el-form-item label="入库库房" required style="flex: 1">
            <el-select v-model="form.warehouse_id" style="width: 100%">
              <el-option v-for="w in warehouses" :key="w.warehouse_id"
                :label="w.warehouse_name" :value="w.warehouse_id" />
            </el-select>
          </el-form-item>
        </div>
        <!-- 验收明细：一行=一个批号；可对同一订单行添加多批 -->
        <el-table :data="form.details" size="small" border>
          <el-table-column label="订单药品" min-width="150">
            <template #default="{ row }">
              {{ orderDetailMap[row.order_detail_id]?.drug_name || '-' }}
            </template>
          </el-table-column>
          <el-table-column label="剩余量" width="80" align="center">
            <template #default="{ row }">{{ orderDetailMap[row.order_detail_id]?.remaining ?? '-' }}</template>
          </el-table-column>
          <el-table-column label="批号" width="130">
            <template #default="{ row }">
              <el-input v-model="row.batch_no" placeholder="批号" maxlength="50" />
            </template>
          </el-table-column>
          <el-table-column label="有效期" width="170">
            <template #default="{ row }">
              <el-date-picker v-model="row.valid_date" type="date" value-format="YYYY-MM-DD"
                :disabled-date="(d) => d.getTime() <= Date.now() - 86400000" style="width: 100%" />
            </template>
          </el-table-column>
          <el-table-column label="实收" width="110">
            <template #default="{ row }">
              <el-input-number v-model="row.inbound_num" :min="1" :controls="false" style="width: 100%" />
            </template>
          </el-table-column>
          <el-table-column label="追溯码(逗号分隔)" min-width="200">
            <template #default="{ row }">
              <el-input v-model="row.trace_codes" placeholder="20位码,多个逗号分隔,可空" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="60" align="center">
            <template #default="{ $index }">
              <el-button link type="danger" @click="form.details.splice($index, 1)">删</el-button>
            </template>
          </el-table-column>
        </el-table>
        <!-- 按订单行快速添加批号行 -->
        <el-select placeholder="选择订单行添加批号" size="small" style="margin-top: 8px; width: 260px"
                   @change="addLine">
          <el-option v-for="od in orderLines" :key="od.detail_id" :disabled="od.remaining <= 0"
            :label="`${od.drug_name}（剩${od.remaining}）`" :value="od.detail_id" />
        </el-select>
      </el-form>
      <template #footer>
        <el-button @click="dlgVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="save">保存（待审核）</el-button>
      </template>
    </el-dialog>

    <!-- 详情抽屉 -->
    <el-drawer v-model="detailVisible" title="入库单详情" size="600px">
      <template v-if="detail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="入库单号">{{ detail.inbound_no }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ detail.status }}</el-descriptions-item>
          <el-descriptions-item label="关联订单">{{ detail.order_no || '-' }}</el-descriptions-item>
          <el-descriptions-item label="入库库房">{{ detail.warehouse_name }}</el-descriptions-item>
        </el-descriptions>
        <h4 style="margin: 12px 0 8px">验收明细</h4>
        <el-table :data="detail.details" size="small" border>
          <el-table-column prop="drug_name" label="药品" min-width="120" />
          <el-table-column prop="batch_no" label="批号" width="90" align="center" />
          <el-table-column prop="valid_date" label="有效期" width="110" align="center" />
          <el-table-column prop="inbound_num" label="实收" width="70" align="right" />
          <el-table-column prop="trace_codes" label="追溯码" min-width="160" show-overflow-tooltip />
        </el-table>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../utils/request'

/* ---------- 响应式数据 ---------- */
const items = ref([])
const total = ref(0)
const loading = ref(false)
const submitting = ref(false)
const warehouses = ref([])
const receivableOrders = ref([])
const detailVisible = ref(false)
const detail = ref(null)
const query = reactive({ status: '', page: 1, page_size: 20 })
const dlgVisible = ref(false)
const form = reactive({ order_id: undefined, warehouse_id: undefined, remark: '', details: [] })

// 当前选中订单的明细行（含药品名与剩余量，来自订单详情接口）
const orderLines = ref([])
// detail_id → 行 的快速索引
const orderDetailMap = computed(() =>
  Object.fromEntries(orderLines.value.map((od) => [od.detail_id, od])))

/* ---------- 方法 ---------- */
// 加载入库单列表
async function load() {
  loading.value = true
  try {
    const params = { page: query.page, page_size: query.page_size }
    if (query.status) params.status = query.status
    const res = await request.get('/v1/inbound', { params })
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

// 加载库房与可验收订单
async function loadBase() {
  const [wr, or_] = await Promise.all([
    request.get('/v1/warehouses'),
    request.get('/v1/purchase', { params: { page: 1, page_size: 100 } }),
  ])
  warehouses.value = wr.data || []
  // 可验收订单：已批准/采购中/部分收货
  receivableOrders.value = (or_.data.items || []).filter(
    (o) => ['已批准', '采购中', '部分收货'].includes(o.status))
}

// 选择订单后拉取订单详情（明细行带 remaining）
async function onOrderChange(oid) {
  form.details = []
  if (!oid) { orderLines.value = []; return }
  const res = await request.get(`/v1/purchase/${oid}`)
  orderLines.value = res.data.details
}

// 按订单行添加一条批号行（默认数量=1）
function addLine(detailId) {
  const od = orderDetailMap.value[detailId]
  if (!od) return
  form.details.push({
    order_detail_id: detailId, drug_id: od.drug_id, batch_no: '',
    valid_date: '', inbound_num: Math.min(od.remaining, 1), price: od.price, trace_codes: '',
  })
}

// 打开新建对话框
async function openCreate() {
  Object.assign(form, { order_id: undefined, warehouse_id: warehouses.value[0]?.warehouse_id,
                        remark: '', details: [] })
  orderLines.value = []
  dlgVisible.value = true
}

// 保存入库单
async function save() {
  if (!form.order_id || !form.warehouse_id || !form.details.length ||
      form.details.some((d) => !d.batch_no || !d.valid_date || !d.inbound_num)) {
    ElMessage.warning('请选择订单/库房并填写完整的批号与有效期')
    return
  }
  submitting.value = true
  try {
    const res = await request.post('/v1/inbound', form)
    if (res.code === 200) {
      ElMessage.success('入库单已保存，待审核')
      dlgVisible.value = false
      load()
    }
  } finally {
    submitting.value = false
  }
}

// 详情抽屉
async function openDetail(row) {
  const res = await request.get(`/v1/inbound/${row.inbound_id}`)
  detail.value = res.data
  detailVisible.value = true
}

// 审核（通过/驳回）
async function doAudit(row, action) {
  if (action === 'approve') {
    await ElMessageBox.confirm(
      `确认审核通过入库单 ${row.inbound_no}？审核后将增加批次库存并更新订单到货状态。`,
      '审核确认', { type: 'warning' })
  }
  const res = await request.post(`/v1/inbound/${row.inbound_id}/audit`, { action })
  if (res.code === 200) {
    ElMessage.success(res.message)
    load()
  }
}

/* ---------- 生命周期 ---------- */
onMounted(async () => {
  await loadBase()
  load()
})
</script>
