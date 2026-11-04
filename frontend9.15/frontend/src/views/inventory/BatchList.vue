<!--
  ============================================================
  文件职责：批次库存查询与手工入出库页面（阶段2）
  功能说明：
    1. 工具栏：药品关键字搜索、库房筛选、效期状态筛选
       （全部/正常/已过期）、搜索按钮、期初入库按钮、领用出库按钮
    2. 批次表格：药品通用名/规格/库房/批号/有效期（剩余天数彩色标签）/
       库存数量/货位/效期状态/创建时间
    3. 期初入库对话框：药品（远程搜索下拉）+ 库房 + 批号 +
       有效期 + 数量 + 货位，提交 POST /v1/batches/inbound
    4. 领用出库对话框：药品 + 库房 + 出库数量，提交 POST /v1/batches/outbound；
       成功后展示 FEFO 扣减明细（扣了哪些批次各多少）
    5. 支持从预警页跳转：读取 $route.query.drug_id 预设药品筛选
  ============================================================
-->

<template>
  <div class="his-card">
    <!-- 页面标题 -->
    <div class="his-page-header"><h3>批次库存</h3></div>

    <!-- 工具栏：筛选 + 操作 -->
    <div class="his-toolbar">
      <!-- 药品关键字搜索 -->
      <el-input
        v-model="query.keyword"
        placeholder="按药品名称搜索"
        clearable
        style="width: 220px"
        @keyup.enter="load"
        @clear="load"
      />
      <!-- 库房筛选 -->
      <el-select
        v-model="query.warehouse_id"
        placeholder="全部库房"
        clearable
        style="width: 150px"
        @change="load"
      >
        <el-option
          v-for="w in warehouses"
          :key="w.warehouse_id"
          :label="w.warehouse_name"
          :value="w.warehouse_id"
        />
      </el-select>
      <!-- 效期状态筛选：is_expired 布尔过滤 -->
      <el-select
        v-model="query.is_expired"
        placeholder="效期状态"
        style="width: 130px"
        @change="load"
      >
        <el-option label="全部" :value="undefined" />
        <el-option label="正常/临期" :value="false" />
        <el-option label="已过期" :value="true" />
      </el-select>
      <!-- 搜索按钮 -->
      <el-button type="primary" @click="load">搜索</el-button>
      <!-- 右侧操作区：手工入出库（仅药库管理员显示，按角色判断） -->
      <div class="toolbar-right" v-if="canOperate">
        <el-button type="primary" plain @click="openInbound">+ 期初入库</el-button>
        <el-button type="warning" plain @click="openOutbound">- 领用出库</el-button>
      </div>
    </div>

    <!-- 批次列表表格 -->
    <el-table :data="items" v-loading="loading" stripe>
      <!-- 药品通用名列 -->
      <el-table-column prop="drug_name" label="药品通用名" min-width="150" />
      <!-- 规格列 -->
      <el-table-column prop="spec" label="规格" min-width="110" />
      <!-- 库房列 -->
      <el-table-column prop="warehouse_name" label="库房" width="110" align="center" />
      <!-- 批号列 -->
      <el-table-column prop="batch_no" label="批号" width="110" align="center" />
      <!-- 有效期列：剩余天数彩色标签（后端计算的 expiry_status） -->
      <el-table-column label="有效期" width="180" align="center">
        <template #default="{ row }">
          <div class="valid-cell">
            <span>{{ row.valid_date }}</span>
            <el-tag :type="expiryTagType(row)" size="small" effect="plain">
              {{ expiryTagText(row) }}
            </el-tag>
          </div>
        </template>
      </el-table-column>
      <!-- 库存数量列 -->
      <el-table-column prop="stock_num" label="库存数量" width="100" align="right" />
      <!-- 货位列 -->
      <el-table-column prop="storage_location" label="货位" width="90" align="center">
        <template #default="{ row }">
          <span v-if="row.storage_location">{{ row.storage_location }}</span>
          <span v-else style="color: var(--his-text-sub)">-</span>
        </template>
      </el-table-column>
      <!-- 效期状态列 -->
      <el-table-column prop="expiry_status" label="效期状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="expiryTagType(row)" size="small">{{ row.expiry_status }}</el-tag>
        </template>
      </el-table-column>
      <!-- 创建时间列 -->
      <el-table-column prop="created_at" label="建批时间" width="170" align="center" />
    </el-table>

    <!-- 分页 -->
    <el-pagination
      class="his-pager"
      v-model:current-page="query.page"
      v-model:page-size="query.page_size"
      :total="total"
      :page-sizes="[10, 20, 50, 100]"
      layout="total, sizes, prev, pager, next, jumper"
      background
      @size-change="load"
      @current-change="load"
    />

    <!-- ===== 期初入库对话框 ===== -->
    <el-dialog v-model="inboundVisible" title="期初入库" width="480">
      <el-form :model="inboundForm" label-width="90px">
        <!-- 药品：远程搜索下拉（按关键字查药品字典） -->
        <el-form-item label="药品" required>
          <el-select
            v-model="inboundForm.drug_id"
            filterable
            remote
            :remote-method="searchDrugs"
            :loading="drugLoading"
            placeholder="输入通用名/商品名搜索"
            style="width: 100%"
          >
            <el-option
              v-for="d in drugOptions"
              :key="d.drug_id"
              :label="`${d.generic_name}（${d.spec}）`"
              :value="d.drug_id"
            />
          </el-select>
        </el-form-item>
        <!-- 库房下拉 -->
        <el-form-item label="库房" required>
          <el-select v-model="inboundForm.warehouse_id" style="width: 100%">
            <el-option
              v-for="w in warehouses"
              :key="w.warehouse_id"
              :label="w.warehouse_name"
              :value="w.warehouse_id"
            />
          </el-select>
        </el-form-item>
        <!-- 生产批号 -->
        <el-form-item label="生产批号" required>
          <el-input v-model="inboundForm.batch_no" placeholder="如 B20260101" maxlength="50" />
        </el-form-item>
        <!-- 有效期：日期选择器（必须晚于今天） -->
        <el-form-item label="有效期至" required>
          <el-date-picker
            v-model="inboundForm.valid_date"
            type="date"
            value-format="YYYY-MM-DD"
            :disabled-date="(d) => d.getTime() <= Date.now() - 86400000"
            placeholder="选择有效期"
            style="width: 100%"
          />
        </el-form-item>
        <!-- 入库数量：数字输入框 -->
        <el-form-item label="入库数量" required>
          <el-input-number v-model="inboundForm.num" :min="1" style="width: 100%" />
        </el-form-item>
        <!-- 货位号（选填） -->
        <el-form-item label="货位号">
          <el-input v-model="inboundForm.storage_location" placeholder="如 A-01-03" maxlength="50" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="inboundVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitInbound">确认入库</el-button>
      </template>
    </el-dialog>

    <!-- ===== 领用出库对话框 ===== -->
    <el-dialog v-model="outboundVisible" title="科室领用出库" width="480">
      <el-form :model="outboundForm" label-width="90px">
        <!-- 药品：远程搜索下拉 -->
        <el-form-item label="药品" required>
          <el-select
            v-model="outboundForm.drug_id"
            filterable
            remote
            :remote-method="searchDrugs"
            :loading="drugLoading"
            placeholder="输入通用名/商品名搜索"
            style="width: 100%"
          >
            <el-option
              v-for="d in drugOptions"
              :key="d.drug_id"
              :label="`${d.generic_name}（${d.spec}）`"
              :value="d.drug_id"
            />
          </el-select>
        </el-form-item>
        <!-- 库房下拉 -->
        <el-form-item label="库房" required>
          <el-select v-model="outboundForm.warehouse_id" style="width: 100%">
            <el-option
              v-for="w in warehouses"
              :key="w.warehouse_id"
              :label="w.warehouse_name"
              :value="w.warehouse_id"
            />
          </el-select>
        </el-form-item>
        <!-- 出库数量 -->
        <el-form-item label="出库数量" required>
          <el-input-number v-model="outboundForm.num" :min="1" style="width: 100%" />
        </el-form-item>
      </el-form>
      <!-- 出库说明：FEFO 策略提示 -->
      <el-alert
        title="出库按近效期优先（FEFO）自动分配批次，过期批次自动拦截"
        type="info"
        :closable="false"
        show-icon
      />
      <template #footer>
        <el-button @click="outboundVisible = false">取消</el-button>
        <el-button type="warning" :loading="submitting" @click="submitOutbound">确认出库</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../utils/request'
import { useAuthStore } from '../../stores/auth'

/* ---------- 响应式数据 ---------- */
const route = useRoute()
const auth = useAuthStore()
// 批次列表数据
const items = ref([])
// 总记录数
const total = ref(0)
// 加载状态
const loading = ref(false)
// 提交中状态（入库/出库按钮）
const submitting = ref(false)
// 库房下拉选项
const warehouses = ref([])
// 药品远程搜索选项
const drugOptions = ref([])
// 药品搜索加载状态
const drugLoading = ref(false)
// 查询参数（筛选 + 分页）；drug_id 支持预警页跳转预设
const query = reactive({
  keyword: '',
  drug_id: undefined,
  warehouse_id: undefined,
  is_expired: undefined,
  page: 1,
  page_size: 20,
})
// 期初入库对话框
const inboundVisible = ref(false)
const inboundForm = reactive({
  drug_id: undefined, warehouse_id: undefined, batch_no: '',
  valid_date: '', num: 1, storage_location: '',
})
// 领用出库对话框
const outboundVisible = ref(false)
const outboundForm = reactive({
  drug_id: undefined, warehouse_id: undefined, num: 1,
})

/* ---------- 计算属性 ---------- */
/**
 * 是否显示入出库按钮：仅药库管理员可手工操作库存
 * （阶段3-4 单据流程上线后，普通药师通过单据操作库存）
 */
const canOperate = computed(() => auth.role === 'warehouse_admin')

/* ---------- 方法 ---------- */
/**
 * 加载批次列表
 * 过滤空值参数后请求 /v1/batches
 */
async function load() {
  loading.value = true
  try {
    const params = {}
    for (const key of Object.keys(query)) {
      const val = query[key]
      if (val !== '' && val !== undefined && val !== null) {
        params[key] = val
      }
    }
    const res = await request.get('/v1/batches', { params })
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

/**
 * 加载库房下拉选项（/v1/warehouses）
 */
async function loadWarehouses() {
  const res = await request.get('/v1/warehouses')
  warehouses.value = res.data || []
}

/**
 * 药品远程搜索（入库/出库对话框共用）
 * @param {string} q - 搜索关键字
 */
async function searchDrugs(q) {
  if (!q) return
  drugLoading.value = true
  try {
    const res = await request.get('/v1/drugs', {
      params: { keyword: q, page: 1, page_size: 20 },
    })
    drugOptions.value = res.data.items
  } finally {
    drugLoading.value = false
  }
}

/**
 * 打开期初入库对话框：重置表单并预选第一个库房
 */
function openInbound() {
  Object.assign(inboundForm, {
    drug_id: undefined, warehouse_id: warehouses.value[0]?.warehouse_id,
    batch_no: '', valid_date: '', num: 1, storage_location: '',
  })
  inboundVisible.value = true
}

/**
 * 提交期初入库
 * 前端校验必填项后 POST /v1/batches/inbound
 */
async function submitInbound() {
  // 前端即时校验：必填项
  if (!inboundForm.drug_id || !inboundForm.warehouse_id ||
      !inboundForm.batch_no || !inboundForm.valid_date) {
    ElMessage.warning('请填写完整的入库信息')
    return
  }
  submitting.value = true
  try {
    const res = await request.post('/v1/batches/inbound', inboundForm)
    if (res.code === 200) {
      ElMessage.success(`入库成功：${res.data.drug_name} 批号 ${res.data.batch_no} × ${res.data.stock_num}`)
      inboundVisible.value = false
      load()
    }
  } finally {
    submitting.value = false
  }
}

/**
 * 打开领用出库对话框：重置表单并预选第一个库房
 */
function openOutbound() {
  Object.assign(outboundForm, {
    drug_id: undefined, warehouse_id: warehouses.value[0]?.warehouse_id, num: 1,
  })
  outboundVisible.value = true
}

/**
 * 提交领用出库
 * 成功后展示 FEFO 扣减明细
 */
async function submitOutbound() {
  if (!outboundForm.drug_id || !outboundForm.warehouse_id) {
    ElMessage.warning('请选择药品和库房')
    return
  }
  submitting.value = true
  try {
    const res = await request.post('/v1/batches/outbound', {
      ...outboundForm,
      biz_type: '科室领用出库', // 阶段2手工出库固定为科室领用出库
    })
    if (res.code === 200) {
      // 拼接 FEFO 扣减明细：批号 B001 × 30、批号 B002 × 10
      const detail = res.data.transactions
        .map((t) => `批号 ${t.batch_no} × ${Math.abs(t.change_num)}`)
        .join('、')
      ElMessageBox.alert(
        `出库成功（${res.data.strategy} 策略）：${detail}`,
        '出库明细',
        { type: 'success' },
      )
      outboundVisible.value = false
      load()
    }
  } finally {
    submitting.value = false
  }
}

/**
 * 效期状态 → el-tag 类型映射
 * @param {object} row - 批次行数据
 * @returns {string} el-tag type
 */
function expiryTagType(row) {
  const map = { 已过期: 'danger', 临期: 'danger', 近效期: 'warning', 正常: 'success' }
  return map[row.expiry_status] || 'info'
}

/**
 * 效期状态 → 标签文字（剩余天数）
 * @param {object} row - 批次行数据
 * @returns {string} 标签文字
 */
function expiryTagText(row) {
  if (row.remain_days < 0) return `过期${Math.abs(row.remain_days)}天`
  return `剩${row.remain_days}天`
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载：加载库房下拉与批次列表；
 * 支持预警页跳转预设药品筛选（/inventory/batches?drug_id=x）
 */
onMounted(async () => {
  await loadWarehouses()
  // 从预警页跳转：预设药品筛选条件
  if (route.query.drug_id) {
    query.drug_id = Number(route.query.drug_id)
  }
  load()
})
</script>

<style scoped>
/* 工具栏右侧操作区：推到最右 */
.toolbar-right {
  margin-left: auto;
  display: flex;
  gap: 10px;
}
/* 有效期单元格：日期 + 剩余天数标签 */
.valid-cell {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}
</style>
