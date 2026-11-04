<!--
  ============================================================
  文件职责：库存流水查询页面（SRS 3.5.8）
  功能说明：
    1. 工具栏：库房筛选、批号搜索、单据号搜索、类型筛选
       （全部/入库/出库）、时间范围选择、搜索按钮
    2. 流水表格：操作时间/药品/库房/批号/类型 tag/业务类型/
       变更数量（入库绿色+/出库红色-）/变更前/变更后/单据号/操作人
    3. 流水只读：无任何编辑删除操作（数据库层禁止 update/delete）
    4. 查询维度覆盖 SRS 要求：药品、库房、批号、时间、业务单据号
  ============================================================
-->

<template>
  <div class="his-card">
    <!-- 页面标题 -->
    <div class="his-page-header"><h3>库存流水</h3></div>

    <!-- 工具栏：多维度筛选 -->
    <div class="his-toolbar">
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
      <!-- 批号搜索 -->
      <el-input
        v-model="query.batch_no"
        placeholder="按批号搜索"
        clearable
        style="width: 150px"
        @keyup.enter="load"
        @clear="load"
      />
      <!-- 单据号搜索 -->
      <el-input
        v-model="query.biz_doc_no"
        placeholder="按单据号搜索"
        clearable
        style="width: 170px"
        @keyup.enter="load"
        @clear="load"
      />
      <!-- 类型筛选：入库/出库 -->
      <el-select
        v-model="query.trans_type"
        placeholder="全部类型"
        clearable
        style="width: 120px"
        @change="load"
      >
        <el-option label="入库" value="入库" />
        <el-option label="出库" value="出库" />
      </el-select>
      <!-- 时间范围选择 -->
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        value-format="YYYY-MM-DD"
        style="width: 260px"
        @change="onDateChange"
      />
      <!-- 搜索按钮 -->
      <el-button type="primary" @click="load">搜索</el-button>
    </div>

    <!-- 流水表格（只读） -->
    <el-table :data="items" v-loading="loading" stripe>
      <!-- 操作时间列 -->
      <el-table-column prop="created_at" label="操作时间" width="170" align="center" />
      <!-- 药品列：通用名 -->
      <el-table-column label="药品" min-width="160">
        <template #default="{ row }">
          {{ row.drug_name }}
          <span class="spec-sub">{{ row.spec }}</span>
        </template>
      </el-table-column>
      <!-- 库房列 -->
      <el-table-column prop="warehouse_name" label="库房" width="110" align="center" />
      <!-- 批号列 -->
      <el-table-column prop="batch_no" label="批号" width="110" align="center" />
      <!-- 类型列：入库绿 / 出库红 -->
      <el-table-column prop="trans_type" label="类型" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.trans_type === '入库' ? 'success' : 'danger'" size="small">
            {{ row.trans_type }}
          </el-tag>
        </template>
      </el-table-column>
      <!-- 业务类型列 -->
      <el-table-column prop="biz_type" label="业务类型" width="110" align="center" />
      <!-- 变更数量列：正数绿 + / 负数红 - -->
      <el-table-column label="变更数量" width="100" align="right">
        <template #default="{ row }">
          <span :class="row.change_num > 0 ? 'num-in' : 'num-out'">
            {{ row.change_num > 0 ? '+' + row.change_num : row.change_num }}
          </span>
        </template>
      </el-table-column>
      <!-- 变更前数量列 -->
      <el-table-column prop="before_num" label="变更前" width="90" align="right" />
      <!-- 变更后数量列 -->
      <el-table-column prop="after_num" label="变更后" width="90" align="right" />
      <!-- 单据号列 -->
      <el-table-column prop="biz_doc_no" label="单据号" width="160" align="center">
        <template #default="{ row }">
          <span v-if="row.biz_doc_no">{{ row.biz_doc_no }}</span>
          <span v-else style="color: var(--his-text-sub)">-</span>
        </template>
      </el-table-column>
      <!-- 操作人列 -->
      <el-table-column prop="operator_name" label="操作人" width="100" align="center" />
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
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, reactive, ref } from 'vue'
import request from '../../utils/request'

/* ---------- 响应式数据 ---------- */
// 流水列表数据
const items = ref([])
// 总记录数
const total = ref(0)
// 加载状态
const loading = ref(false)
// 库房下拉选项
const warehouses = ref([])
// 时间范围（date-picker 绑定 [start, end]）
const dateRange = ref(null)
// 查询参数（筛选 + 分页）
const query = reactive({
  warehouse_id: undefined,
  batch_no: '',
  biz_doc_no: '',
  trans_type: '',
  date_from: undefined,
  date_to: undefined,
  page: 1,
  page_size: 20,
})

/* ---------- 方法 ---------- */
/**
 * 加载流水列表
 * 过滤空值参数后请求 /v1/transactions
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
    const res = await request.get('/v1/transactions', { params })
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

/**
 * 时间范围变更：拆分为 date_from / date_to 查询参数
 */
function onDateChange(val) {
  if (val && val.length === 2) {
    query.date_from = val[0]
    query.date_to = val[1]
  } else {
    query.date_from = undefined
    query.date_to = undefined
  }
  load()
}

/**
 * 加载库房下拉选项
 */
async function loadWarehouses() {
  const res = await request.get('/v1/warehouses')
  warehouses.value = res.data || []
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载：加载库房下拉与流水列表
 */
onMounted(async () => {
  await loadWarehouses()
  load()
})
</script>

<style scoped>
/* 入库数量：绿色 */
.num-in {
  color: var(--el-color-success);
  font-weight: 600;
}
/* 出库数量：红色 */
.num-out {
  color: var(--el-color-danger);
  font-weight: 600;
}
/* 药品规格副文字 */
.spec-sub {
  color: var(--his-text-sub);
  font-size: 12px;
}
</style>
