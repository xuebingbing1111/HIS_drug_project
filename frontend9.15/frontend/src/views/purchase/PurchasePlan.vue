<!--
  ============================================================
  文件职责：采购计划建议页面（SRS 3.4.1）
  功能说明：
    1. 建议表格：药品/阈值/可用库存/在途/月均消耗/建议量/调整量/单价
    2. 调整量默认=建议量，可手工修改（SRS 3.4.1 手工调整）
    3. 勾选行 + 选择供应商 → 生成采购订单草稿（跳订单列表）
  ============================================================
-->
<template>
  <div class="his-card">
    <div class="his-page-header"><h3>采购计划</h3></div>

    <!-- 工具栏：公式说明 + 刷新 -->
    <div class="his-toolbar">
      <el-alert title="建议采购量 = 安全库存 + 月均消耗×采购周期 - 可用库存 - 在途采购量；结果≤0不显示"
                type="info" :closable="false" style="flex: 1; margin-right: 12px" />
      <el-button @click="load">刷新建议</el-button>
    </div>

    <!-- 建议表格 -->
    <el-table :data="items" v-loading="loading" stripe @selection-change="(s) => (selected = s)">
      <el-table-column type="selection" width="45" />
      <el-table-column prop="generic_name" label="药品通用名" min-width="150" />
      <el-table-column prop="spec" label="规格" min-width="100" />
      <el-table-column prop="threshold" label="安全库存" width="90" align="right" />
      <el-table-column prop="available" label="可用库存" width="90" align="right" />
      <el-table-column prop="in_transit" label="在途" width="80" align="right" />
      <el-table-column prop="monthly_consumption" label="月均消耗" width="90" align="right" />
      <el-table-column prop="suggested_num" label="建议量" width="80" align="right">
        <template #default="{ row }">
          <el-tag type="warning" size="small">{{ row.suggested_num }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="调整量" width="130">
        <template #default="{ row }">
          <el-input-number v-model="row.adjusted" :min="1" size="small" :controls="false" style="width: 100%" />
        </template>
      </el-table-column>
      <el-table-column label="单价" width="120">
        <template #default="{ row }">
          <el-input-number v-model="row.price" :min="0.01" :precision="2" size="small"
                          :controls="false" style="width: 100%" />
        </template>
      </el-table-column>
    </el-table>

    <!-- 生成订单：选供应商 -->
    <div class="his-toolbar" style="margin-top: 12px">
      <el-select v-model="supplierId" placeholder="选择供应商" style="width: 260px">
        <el-option v-for="s in suppliers" :key="s.supplier_id" :label="s.name" :value="s.supplier_id" />
      </el-select>
      <el-button type="primary" :disabled="!selected.length || !supplierId" :loading="submitting"
                 @click="createOrder">
        用勾选 {{ selected.length }} 项生成订单草稿
      </el-button>
    </div>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import request from '../../utils/request'

/* ---------- 响应式数据 ---------- */
const router = useRouter()
const items = ref([])
const selected = ref([])
const suppliers = ref([])
const supplierId = ref(undefined)
const loading = ref(false)
const submitting = ref(false)

/* ---------- 方法 ---------- */
// 加载建议（adjusted 默认取 suggested_num；price 留空由用户填写）
async function load() {
  loading.value = true
  try {
    const res = await request.get('/v1/purchase-plan/suggestions')
    items.value = (res.data || []).map((i) => ({
      ...i, adjusted: i.suggested_num, price: undefined,
    }))
  } finally {
    loading.value = false
  }
}

// 加载供应商下拉
async function loadSuppliers() {
  const res = await request.get('/v1/suppliers')
  suppliers.value = res.data.items || res.data || []
}

// 勾选行生成订单草稿
async function createOrder() {
  if (selected.value.some((s) => !s.price)) {
    ElMessage.warning('请为勾选药品填写采购单价')
    return
  }
  submitting.value = true
  try {
    const res = await request.post('/v1/purchase', {
      supplier_id: supplierId.value,
      remark: '采购计划生成',
      details: selected.value.map((s) => ({
        drug_id: s.drug_id, price: s.price, order_num: s.adjusted,
      })),
    })
    if (res.code === 200) {
      ElMessage.success('订单草稿已生成，请前往采购订单提交审批')
      router.push('/purchase/orders')
    }
  } finally {
    submitting.value = false
  }
}

/* ---------- 生命周期 ---------- */
onMounted(async () => {
  await loadSuppliers()
  load()
})
</script>
