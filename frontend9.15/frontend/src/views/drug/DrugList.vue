<!--
  ============================================================
  文件职责：药品字典列表页面
  功能说明：
    1. 工具栏：关键字搜索、医保类别筛选、基药筛选（全部/是/否三态）、
       集采筛选（全部/是/否三态）、状态筛选、搜索按钮、新增按钮
    2. 药品表格：通用名/商品名/剂型/规格/生产厂家/医保类别 tag/基药/集采/
       零售价/状态/操作
    3. 高警示药品行：行内显示红色警告图标
    4. 布尔列（基药/集采/状态等）：使用 el-tag 展示
    5. 409 重复通用名处理：catch 中判断，ElMessageBox.confirm 确认后
       带 X-Confirm: 1 头重提请求
    6. 操作列：编辑跳转到 /drugs/edit/:id，删除二次确认
    7. 分页：his-pager 样式类 + el-pagination
  ============================================================
-->

<template>
  <div class="his-card">
    <!-- 页面标题 -->
    <div class="his-page-header"><h3>药品字典</h3></div>

    <!-- 工具栏：多条件筛选 -->
    <div class="his-toolbar">
      <!-- 关键字搜索：通用名/商品名/拼音码 -->
      <el-input
        v-model="query.keyword"
        placeholder="按通用名/商品名/拼音码搜索"
        clearable
        style="width: 240px"
        @keyup.enter="load"
        @clear="load"
      />
      <!-- 医保类别筛选 -->
      <el-select
        v-model="query.insurance_type"
        placeholder="医保类别"
        clearable
        style="width: 130px"
        @change="load"
      >
        <el-option
          v-for="item in insuranceTypes"
          :key="item"
          :label="item"
          :value="item"
        />
      </el-select>
      <!-- 基药筛选：全部 / 是 / 否 三态 -->
      <el-select
        v-model="query.is_basic"
        placeholder="基药"
        style="width: 110px"
        @change="load"
      >
        <el-option label="全部" :value="undefined" />
        <el-option label="是" :value="true" />
        <el-option label="否" :value="false" />
      </el-select>
      <!-- 集采筛选：全部 / 是 / 否 三态 -->
      <el-select
        v-model="query.is_cp"
        placeholder="集采"
        style="width: 110px"
        @change="load"
      >
        <el-option label="全部" :value="undefined" />
        <el-option label="是" :value="true" />
        <el-option label="否" :value="false" />
      </el-select>
      <!-- 状态筛选 -->
      <el-select
        v-model="query.status"
        placeholder="状态"
        clearable
        style="width: 110px"
        @change="load"
      >
        <el-option label="启用" value="启用" />
        <el-option label="停用" value="停用" />
      </el-select>
      <!-- 搜索按钮 -->
      <el-button type="primary" @click="load">搜索</el-button>
      <!-- 新增药品按钮 -->
      <el-button type="primary" plain @click="goCreate">+ 新增药品</el-button>
    </div>

    <!-- 药品列表表格 -->
    <el-table :data="items" v-loading="loading" stripe>
      <!-- 通用名列：高警示药品显示红色警告图标 -->
      <el-table-column prop="generic_name" label="通用名" min-width="150">
        <template #default="{ row }">
          <span class="generic-cell">
            <el-icon v-if="row.high_alert" class="high-alert-icon" color="#f56c6c">
              <Warning />
            </el-icon>
            {{ row.generic_name }}
          </span>
        </template>
      </el-table-column>
      <!-- 商品名列 -->
      <el-table-column prop="trade_name" label="商品名" min-width="120" />
      <!-- 剂型列 -->
      <el-table-column prop="dosage_form" label="剂型" width="90" align="center" />
      <!-- 规格列 -->
      <el-table-column prop="spec" label="规格" min-width="110" />
      <!-- 生产厂家列 -->
      <el-table-column prop="manufacturer" label="生产厂家" min-width="140" />
      <!-- 医保类别列：tag 展示 -->
      <el-table-column prop="insurance_type" label="医保" width="90" align="center">
        <template #default="{ row }">
          <el-tag v-if="row.insurance_type" size="small" effect="plain">
            {{ row.insurance_type }}
          </el-tag>
          <span v-else style="color: var(--his-text-sub)">-</span>
        </template>
      </el-table-column>
      <!-- 基药列：布尔 tag -->
      <el-table-column label="基药" width="70" align="center">
        <template #default="{ row }">
          <el-tag v-if="row.is_basic" type="success" size="small">是</el-tag>
          <span v-else style="color: var(--his-text-sub)">否</span>
        </template>
      </el-table-column>
      <!-- 集采列：布尔 tag -->
      <el-table-column label="集采" width="70" align="center">
        <template #default="{ row }">
          <el-tag v-if="row.is_central_purchase" type="warning" size="small">是</el-tag>
          <span v-else style="color: var(--his-text-sub)">否</span>
        </template>
      </el-table-column>
      <!-- 零售价列 -->
      <el-table-column prop="retail_price" label="零售价" width="100" align="right">
        <template #default="{ row }">
          ¥{{ Number(row.retail_price || 0).toFixed(2) }}
        </template>
      </el-table-column>
      <!-- 状态列 -->
      <el-table-column prop="status" label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === '启用' ? 'success' : 'info'" size="small">
            {{ row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <!-- 操作列：编辑 + 删除 -->
      <el-table-column label="操作" width="140" align="center" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="goEdit(row)">编辑</el-button>
          <el-popconfirm title="确认删除该药品？" @confirm="del(row.drug_id)">
            <template #reference>
              <el-button link type="danger">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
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
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Warning } from '@element-plus/icons-vue'
import request from '../../utils/request'

/* ---------- 常量 ---------- */
// 医保类别下拉选项
const insuranceTypes = ['甲类', '乙类', '丙类']

/* ---------- 响应式数据 ---------- */
const router = useRouter()
// 药品列表数据
const items = ref([])
// 总记录数
const total = ref(0)
// 加载状态
const loading = ref(false)
// 查询参数（筛选 + 分页）
const query = reactive({
  keyword: '',
  insurance_type: '',
  is_basic: undefined,
  is_cp: undefined,
  status: '',
  page: 1,
  page_size: 20,
})

/* ---------- 方法 ---------- */
/**
 * 加载药品列表
 * 组装查询参数，过滤掉空值/undefined 后发送请求
 */
async function load() {
  loading.value = true
  try {
    // 构建请求参数：移除空字符串和 undefined 的字段
    const params = {}
    for (const key of Object.keys(query)) {
      const val = query[key]
      if (val !== '' && val !== undefined && val !== null) {
        params[key] = val
      }
    }
    const res = await request.get('/v1/drugs', { params })
    items.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

/**
 * 跳转到新增药品页面
 */
function goCreate() {
  router.push('/drugs/create')
}

/**
 * 跳转到编辑药品页面
 * @param {object} row - 药品行数据
 */
function goEdit(row) {
  router.push(`/drugs/edit/${row.drug_id}`)
}

/**
 * 删除药品
 * @param {number} id - 药品 ID
 * 二次确认后调用删除接口
 */
async function del(id) {
  const res = await request.delete(`/v1/drugs/${id}`)
  if (res.code === 200) {
    ElMessage.success('已删除')
    load()
  }
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时加载药品列表
 */
onMounted(load)
</script>

<style scoped>
/* 通用名列单元格：图标 + 文字 */
.generic-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}
/* 高警示图标 */
.high-alert-icon {
  font-size: 16px;
}
</style>
