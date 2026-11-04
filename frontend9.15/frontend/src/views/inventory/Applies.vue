<!--
  ============================================================
  文件职责：药房请领与库房调拨页面（SRS 3.5.3）
  功能说明：
    1. 请领单列表：单号/申请药房→供货药库/状态/出库时间/操作
    2. 状态操作：提交(草稿/已驳回)、审核(药库管理员，可改实发量)、
       确认接收(已出库，药房)
    3. 新建对话框：申请药房+供货药库下拉 + 明细（药品远程搜索+申请量）
    4. 审核对话框：明细实发数量可改（≤申请量）
    5. 详情抽屉：明细+出库批次明细（在途批次）
  ============================================================
-->
<template>
  <div class="his-card">
    <div class="his-page-header"><h3>请领调拨</h3></div>

    <!-- 工具栏 -->
    <div class="his-toolbar">
      <el-select v-model="query.status" placeholder="全部状态" clearable style="width: 130px" @change="load">
        <el-option v-for="s in statuses" :key="s" :label="s" :value="s" />
      </el-select>
      <el-button type="primary" @click="openCreate">+ 新建请领单</el-button>
    </div>

    <!-- 请领单表格 -->
    <el-table :data="items" v-loading="loading" stripe>
      <el-table-column prop="apply_no" label="请领单号" width="110" align="center" />
      <el-table-column label="药房 → 药库" min-width="180">
        <template #default="{ row }">
          {{ row.apply_warehouse_name }} → {{ row.target_warehouse_name }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="statusTag[row.status] || 'info'" size="small">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="outbound_at" label="出库时间" width="170" align="center">
        <template #default="{ row }">{{ row.outbound_at || '-' }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="170" align="center" />
      <el-table-column label="操作" width="200" align="center">
        <template #default="{ row }">
          <el-button v-if="['草稿', '已驳回'].includes(row.status)" link type="primary"
                     @click="doSubmit(row)">提交</el-button>
          <el-button v-if="row.status === '待审核'" link type="success"
                     @click="openAudit(row)">审核</el-button>
          <el-button v-if="row.status === '已出库'" link type="warning"
                     @click="doReceive(row)">确认接收</el-button>
          <el-button link type="primary" @click="openDetail(row)">详情</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination class="his-pager" v-model:current-page="query.page" v-model:page-size="query.page_size"
      :total="total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next" background
      @size-change="load" @current-change="load" />

    <!-- 新建请领单对话框 -->
    <el-dialog v-model="dlgVisible" title="新建请领单" width="640">
      <el-form :model="form" label-width="90px">
        <div style="display: flex; gap: 12px">
          <el-form-item label="申请药房" required style="flex: 1">
            <el-select v-model="form.apply_warehouse_id" style="width: 100%">
              <el-option v-for="w in pharmacies" :key="w.warehouse_id"
                :label="w.warehouse_name" :value="w.warehouse_id" />
            </el-select>
          </el-form-item>
          <el-form-item label="供货药库" required style="flex: 1">
            <el-select v-model="form.target_warehouse_id" style="width: 100%">
              <el-option v-for="w in stores" :key="w.warehouse_id"
                :label="w.warehouse_name" :value="w.warehouse_id" />
            </el-select>
          </el-form-item>
        </div>
        <el-form-item label="备注">
          <el-input v-model="form.remark" maxlength="500" />
        </el-form-item>
        <el-table :data="form.details" size="small">
          <el-table-column label="药品" min-width="200">
            <template #default="{ row }">
              <el-select v-model="row.drug_id" filterable remote :remote-method="searchDrugs"
                :loading="drugLoading" placeholder="搜索药品" style="width: 100%">
                <el-option v-for="d in drugOptions" :key="d.drug_id"
                  :label="`${d.generic_name}（${d.spec}）`" :value="d.drug_id" />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column label="申请数量" width="150">
            <template #default="{ row }">
              <el-input-number v-model="row.apply_num" :min="1" style="width: 100%" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="70" align="center">
            <template #default="{ $index }">
              <el-button link type="danger" @click="form.details.splice($index, 1)">删</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-button style="width: 100%; margin-top: 8px"
                   @click="form.details.push({ drug_id: undefined, apply_num: 10 })">
          + 添加明细行
        </el-button>
      </el-form>
      <template #footer>
        <el-button @click="dlgVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="save">保存草稿</el-button>
      </template>
    </el-dialog>

    <!-- 审核对话框（实发数量可改） -->
    <el-dialog v-model="auditVisible" title="审核请领单（可调整实发数量）" width="640">
      <el-table :data="auditDetails" size="small" border>
        <el-table-column prop="drug_name" label="药品" min-width="150" />
        <el-table-column prop="apply_num" label="申请数量" width="90" align="right" />
        <el-table-column label="实发数量" width="150">
          <template #default="{ row }">
            <el-input-number v-model="row.real_send_num" :min="1" :max="row.apply_num" style="width: 100%" />
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="auditVisible = false">取消</el-button>
        <el-button type="danger" @click="doAudit('reject')">驳回</el-button>
        <el-button type="success" :loading="submitting" @click="doAudit('approve')">通过并出库</el-button>
      </template>
    </el-dialog>

    <!-- 详情抽屉 -->
    <el-drawer v-model="detailVisible" title="请领单详情" size="600px">
      <template v-if="detail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="请领单号">{{ detail.apply_no }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ detail.status }}</el-descriptions-item>
          <el-descriptions-item label="申请药房">{{ detail.apply_warehouse_name }}</el-descriptions-item>
          <el-descriptions-item label="供货药库">{{ detail.target_warehouse_name }}</el-descriptions-item>
          <el-descriptions-item label="出库时间">{{ detail.outbound_at || '-' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ detail.created_at }}</el-descriptions-item>
        </el-descriptions>
        <h4 style="margin: 12px 0 8px">请领明细</h4>
        <el-table :data="detail.details" size="small" border>
          <el-table-column prop="drug_name" label="药品" min-width="120" />
          <el-table-column prop="apply_num" label="申请" width="70" align="right" />
          <el-table-column prop="real_send_num" label="实发" width="70" align="right">
            <template #default="{ row }">{{ row.real_send_num ?? '-' }}</template>
          </el-table-column>
        </el-table>
        <template v-if="detail.outbound_batches?.length">
          <h4 style="margin: 12px 0 8px">出库批次明细（在途）</h4>
          <el-table :data="detail.outbound_batches" size="small" border>
            <el-table-column prop="batch_no" label="批号" width="100" align="center" />
            <el-table-column prop="valid_date" label="有效期" width="110" align="center" />
            <el-table-column prop="num" label="数量" width="70" align="right" />
          </el-table>
        </template>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../utils/request'

/* ---------- 常量 ---------- */
const statuses = ['草稿', '待审核', '已驳回', '已出库', '已完成', '已作废']
const statusTag = {
  草稿: 'info', 待审核: 'warning', 已驳回: 'danger', 已出库: 'primary',
  已完成: 'success', 已作废: 'info',
}

/* ---------- 响应式数据 ---------- */
const items = ref([])
const total = ref(0)
const loading = ref(false)
const submitting = ref(false)
const warehouses = ref([])
const drugOptions = ref([])
const drugLoading = ref(false)
const query = reactive({ status: '', page: 1, page_size: 20 })
const dlgVisible = ref(false)
const auditVisible = ref(false)
const detailVisible = ref(false)
const detail = ref(null)
const form = reactive({ apply_warehouse_id: undefined, target_warehouse_id: undefined, remark: '', details: [] })
const auditRow = ref(null)
const auditDetails = ref([])

/* ---------- 计算属性 ---------- */
// 库房分类：药房类型 / 药库
const pharmacies = computed(() => warehouses.value.filter(
  (w) => ['门诊药房', '住院药房', '急诊药房'].includes(w.warehouse_type)))
const stores = computed(() => warehouses.value.filter((w) => w.warehouse_type === '药库'))

/* ---------- 方法 ---------- */
// 加载请领单列表
async function load() {
  loading.value = true
  try {
    const params = { page: query.page, page_size: query.page_size }
    if (query.status) params.status = query.status
    const res = await request.get('/v1/applies', { params })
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

// 药品远程搜索
async function searchDrugs(q) {
  if (!q) return
  drugLoading.value = true
  try {
    const res = await request.get('/v1/drugs', { params: { keyword: q, page: 1, page_size: 20 } })
    drugOptions.value = res.data.items
  } finally {
    drugLoading.value = false
  }
}

// 打开新建对话框
function openCreate() {
  Object.assign(form, {
    apply_warehouse_id: pharmacies.value[0]?.warehouse_id,
    target_warehouse_id: stores.value[0]?.warehouse_id,
    remark: '', details: [],
  })
  dlgVisible.value = true
}

// 保存请领单草稿
async function save() {
  if (!form.apply_warehouse_id || !form.target_warehouse_id || !form.details.length ||
      form.details.some((d) => !d.drug_id || !d.apply_num)) {
    ElMessage.warning('请选择药房/药库并填写完整明细')
    return
  }
  submitting.value = true
  try {
    const res = await request.post('/v1/applies', form)
    if (res.code === 200) {
      ElMessage.success('请领单已创建')
      dlgVisible.value = false
      load()
    }
  } finally {
    submitting.value = false
  }
}

// 提交审核
async function doSubmit(row) {
  const res = await request.post(`/v1/applies/${row.apply_id}/submit`)
  if (res.code === 200) { ElMessage.success(res.message); load() }
}

// 打开审核对话框（实发默认=申请量）
function openAudit(row) {
  auditRow.value = row
  auditDetails.value = row.details.map((d) => ({ ...d, real_send_num: d.apply_num }))
  auditVisible.value = true
}

// 审核（通过并出库 / 驳回）
async function doAudit(action) {
  if (action === 'reject') {
    await ElMessageBox.confirm('确认驳回该请领单？', '驳回', { type: 'warning' })
  }
  const res = await request.post(`/v1/applies/${auditRow.value.apply_id}/audit`, {
    action,
    details: action === 'approve'
      ? auditDetails.value.map((d) => ({ detail_id: d.detail_id, real_send_num: d.real_send_num }))
      : [],
  })
  if (res.code === 200) {
    ElMessage.success(res.message)
    auditVisible.value = false
    load()
  }
}

// 药房确认接收
async function doReceive(row) {
  await ElMessageBox.confirm(
    `确认接收请领单 ${row.apply_no}？接收后按出库批次入库药房库存。`, '确认接收', { type: 'warning' })
  const res = await request.post(`/v1/applies/${row.apply_id}/receive`)
  if (res.code === 200) { ElMessage.success(res.message); load() }
}

// 详情抽屉
async function openDetail(row) {
  const res = await request.get(`/v1/applies/${row.apply_id}`)
  detail.value = res.data
  detailVisible.value = true
}

/* ---------- 生命周期 ---------- */
onMounted(async () => {
  await loadWarehouses()
  load()
})
</script>
