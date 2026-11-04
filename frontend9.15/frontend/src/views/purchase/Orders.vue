<!--
  ============================================================
  文件职责：采购订单列表与状态机操作页面（SRS 3.4.2）
  功能说明：
    1. 工具栏：状态筛选、新建订单按钮
    2. 订单表格：订单号/供应商/金额/状态tag/时间/操作
    3. 状态操作按 actions 渲染：提交/审批(通过/驳回)/取消
       （审批按角色：director 或金额未超阈值的 warehouse_admin）
    4. 新建/编辑对话框：供应商下拉 + 明细表格（药品远程搜索、单价、数量）
    5. 详情抽屉：明细列表含到货进度（arrived/order_num）
  ============================================================
-->
<template>
  <div class="his-card">
    <div class="his-page-header"><h3>采购订单</h3></div>

    <!-- 工具栏 -->
    <div class="his-toolbar">
      <el-select v-model="query.status" placeholder="全部状态" clearable style="width: 130px" @change="load">
        <el-option v-for="s in statuses" :key="s" :label="s" :value="s" />
      </el-select>
      <el-button type="primary" @click="openCreate">+ 新建订单</el-button>
    </div>

    <!-- 订单表格 -->
    <el-table :data="items" v-loading="loading" stripe>
      <el-table-column prop="order_no" label="订单号" width="110" align="center" />
      <el-table-column prop="supplier_name" label="供应商" min-width="150" />
      <el-table-column prop="total_amount" label="金额(元)" width="110" align="right" />
      <el-table-column prop="status" label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="statusTag[row.status] || 'info'" size="small">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="170" align="center" />
      <el-table-column label="操作" width="240" align="center">
        <template #default="{ row }">
          <!-- 详情按钮始终可见 -->
          <el-button link type="primary" @click="openDetail(row)">详情</el-button>
          <!-- 状态操作按钮按 row.actions 渲染（后端状态机输出） -->
          <el-button v-if="row.actions?.includes('submit')" link type="primary"
                     @click="doAction(row, 'submit')">提交</el-button>
          <el-button v-if="row.actions?.includes('audit')" link type="success"
                     @click="doAudit(row, 'approve')">通过</el-button>
          <el-button v-if="row.actions?.includes('audit')" link type="danger"
                     @click="doAudit(row, 'reject')">驳回</el-button>
          <el-button v-if="row.actions?.includes('cancel')" link type="warning"
                     @click="doAction(row, 'cancel')">取消</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination class="his-pager" v-model:current-page="query.page" v-model:page-size="query.page_size"
      :total="total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next" background
      @size-change="load" @current-change="load" />

    <!-- 新建/编辑订单对话框 -->
    <el-dialog v-model="dlgVisible" :title="form.order_id ? '修改订单' : '新建订单'" width="720">
      <el-form :model="form" label-width="80px">
        <el-form-item label="供应商" required>
          <el-select v-model="form.supplier_id" style="width: 100%" placeholder="选择供应商">
            <el-option v-for="s in suppliers" :key="s.supplier_id" :label="s.name" :value="s.supplier_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" maxlength="500" />
        </el-form-item>
        <!-- 明细编辑表格 -->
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
          <el-table-column label="单价" width="140">
            <template #default="{ row }">
              <el-input-number v-model="row.price" :min="0.01" :precision="2" :controls="false" style="width: 100%" />
            </template>
          </el-table-column>
          <el-table-column label="数量" width="140">
            <template #default="{ row }">
              <el-input-number v-model="row.order_num" :min="1" style="width: 100%" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="70" align="center">
            <template #default="{ $index }">
              <el-button link type="danger" @click="form.details.splice($index, 1)">删</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-button style="width: 100%; margin-top: 8px"
                   @click="form.details.push({ drug_id: undefined, price: 9.9, order_num: 100 })">
          + 添加明细行
        </el-button>
      </el-form>
      <template #footer>
        <el-button @click="dlgVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="save">保存草稿</el-button>
      </template>
    </el-dialog>

    <!-- 详情抽屉 -->
    <el-drawer v-model="detailVisible" title="订单详情" size="600px">
      <template v-if="detail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="订单号">{{ detail.order_no }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ detail.status }}</el-descriptions-item>
          <el-descriptions-item label="供应商" :span="2">{{ detail.supplier_name }}</el-descriptions-item>
          <el-descriptions-item label="金额">{{ detail.total_amount }} 元</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ detail.created_at }}</el-descriptions-item>
          <el-descriptions-item label="备注" :span="2">{{ detail.remark || '-' }}</el-descriptions-item>
        </el-descriptions>
        <h4 style="margin: 12px 0 8px">订单明细</h4>
        <el-table :data="detail.details" size="small" border>
          <el-table-column prop="drug_name" label="药品" min-width="140" />
          <el-table-column prop="price" label="单价" width="80" align="right" />
          <el-table-column label="订购/到货" width="140" align="center">
            <template #default="{ row }">
              {{ row.arrived_num }} / {{ row.order_num }}
              <el-tag v-if="row.arrived_num >= row.order_num" type="success" size="small">齐</el-tag>
            </template>
          </el-table-column>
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

/* ---------- 常量 ---------- */
// 订单状态全集（筛选下拉）
const statuses = ['草稿', '待审批', '已批准', '已驳回', '采购中', '部分收货', '已完成', '已取消']
// 状态 → tag 颜色
const statusTag = {
  草稿: 'info', 待审批: 'warning', 已批准: 'primary', 已驳回: 'danger',
  采购中: 'primary', 部分收货: 'warning', 已完成: 'success', 已取消: 'info',
}

/* ---------- 响应式数据 ---------- */
const items = ref([])
const total = ref(0)
const loading = ref(false)
const submitting = ref(false)
const suppliers = ref([])
const drugOptions = ref([])
const drugLoading = ref(false)
const query = reactive({ status: '', page: 1, page_size: 20 })
const dlgVisible = ref(false)
const detailVisible = ref(false)
const detail = ref(null)
const form = reactive({ order_id: null, supplier_id: undefined, remark: '', details: [] })

/* ---------- 方法 ---------- */
// 加载订单列表（后端列表已含 actions 字段，前端据此渲染状态操作按钮）
async function load() {
  loading.value = true
  try {
    const params = { page: query.page, page_size: query.page_size }
    if (query.status) params.status = query.status
    const res = await request.get('/v1/purchase', { params })
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

// 加载供应商下拉
async function loadSuppliers() {
  const res = await request.get('/v1/suppliers')
  suppliers.value = res.data.items || res.data || []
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
  Object.assign(form, { order_id: null, supplier_id: undefined, remark: '', details: [] })
  dlgVisible.value = true
}

// 保存订单草稿（新建 POST / 修改 PATCH）
async function save() {
  if (!form.supplier_id || !form.details.length ||
      form.details.some((d) => !d.drug_id || !d.price || !d.order_num)) {
    ElMessage.warning('请填写供应商与完整的明细行')
    return
  }
  submitting.value = true
  try {
    const payload = { supplier_id: form.supplier_id, remark: form.remark, details: form.details }
    const res = form.order_id
      ? await request.patch(`/v1/purchase/${form.order_id}`, payload)
      : await request.post('/v1/purchase', payload)
    if (res.code === 200) {
      ElMessage.success('已保存')
      dlgVisible.value = false
      load()
    }
  } finally {
    submitting.value = false
  }
}

// 详情抽屉
async function openDetail(row) {
  const res = await request.get(`/v1/purchase/${row.order_id}`)
  detail.value = res.data
  detailVisible.value = true
}

// 状态机动作（提交/取消）
async function doAction(row, action) {
  if (action === 'cancel') {
    await ElMessageBox.confirm(`确认取消订单 ${row.order_no}？`, '取消订单', { type: 'warning' })
  }
  const res = await request.post(`/v1/purchase/${row.order_id}/${action}`)
  if (res.code === 200) {
    ElMessage.success(res.message)
    load()
  }
}

// 审批动作（通过/驳回）
async function doAudit(row, action) {
  if (action === 'reject') {
    await ElMessageBox.confirm(`确认驳回订单 ${row.order_no}？`, '驳回', { type: 'warning' })
  }
  const res = await request.post(`/v1/purchase/${row.order_id}/audit`, { action })
  if (res.code === 200) {
    ElMessage.success(res.message)
    load()
  }
}

/* ---------- 生命周期 ---------- */
onMounted(async () => {
  await loadSuppliers()
  load()
})
</script>
