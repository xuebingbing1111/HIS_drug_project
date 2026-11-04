<!--
  ============================================================
  文件职责：库存预警仪表盘（SRS 3.5.6）
  功能说明：
    1. 顶部统计卡片：红/橙/黄/蓝 四级预警数量 + 总数，
       点击卡片按级别过滤列表（卡片有选中态）
    2. 筛选栏：预警类型下拉（六类）
    3. 预警表格：级别 tag/预警类型/药品/规格/库房/批号/有效期/
       剩余天数/库存数量/预警消息/建议处理方式
    4. 行点击「去处理」跳转批次库存页并预设药品筛选
    5. 预警数据由后端统一计算（/v1/alerts），前端仅展示
  ============================================================
-->

<template>
  <div class="alerts-page">
    <!-- ===== 顶部统计卡片行 ===== -->
    <div class="stat-row">
      <!-- 总数卡片 -->
      <div class="stat-card his-card" :class="{ active: !filter.level }" @click="setLevel('')">
        <div class="stat-num">{{ summary.total }}</div>
        <div class="stat-label">全部预警</div>
      </div>
      <!-- 红色卡片：过期/临期/缺货（最紧急） -->
      <div
        class="stat-card his-card red"
        :class="{ active: filter.level === '红色' }"
        @click="setLevel('红色')"
      >
        <div class="stat-num">{{ summary['红色'] }}</div>
        <div class="stat-label">红色（紧急）</div>
      </div>
      <!-- 橙色卡片：近效期 -->
      <div
        class="stat-card his-card orange"
        :class="{ active: filter.level === '橙色' }"
        @click="setLevel('橙色')"
      >
        <div class="stat-num">{{ summary['橙色'] }}</div>
        <div class="stat-label">橙色（警告）</div>
      </div>
      <!-- 黄色卡片：库存下限 -->
      <div
        class="stat-card his-card yellow"
        :class="{ active: filter.level === '黄色' }"
        @click="setLevel('黄色')"
      >
        <div class="stat-num">{{ summary['黄色'] }}</div>
        <div class="stat-label">黄色（注意）</div>
      </div>
      <!-- 蓝色卡片：库存上限 -->
      <div
        class="stat-card his-card blue"
        :class="{ active: filter.level === '蓝色' }"
        @click="setLevel('蓝色')"
      >
        <div class="stat-num">{{ summary['蓝色'] }}</div>
        <div class="stat-label">蓝色（提示）</div>
      </div>
    </div>

    <!-- ===== 预警列表卡片 ===== -->
    <div class="his-card">
      <div class="his-page-header"><h3>预警明细</h3></div>

      <!-- 筛选栏：预警类型下拉 -->
      <div class="his-toolbar">
        <el-select
          v-model="filter.alert_type"
          placeholder="全部类型"
          clearable
          style="width: 170px"
          @change="load"
        >
          <el-option
            v-for="t in alertTypes"
            :key="t.value"
            :label="t.label"
            :value="t.value"
          />
        </el-select>
        <!-- 手动刷新按钮 -->
        <el-button @click="loadAll">刷新</el-button>
      </div>

      <!-- 预警表格 -->
      <el-table :data="items" v-loading="loading" stripe>
        <!-- 级别列：彩色 tag -->
        <el-table-column prop="level" label="级别" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="levelTagType(row.level)" size="small" effect="dark">
              {{ row.level }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 预警类型列 -->
        <el-table-column prop="alert_name" label="预警类型" width="120" align="center" />
        <!-- 药品列 -->
        <el-table-column label="药品" min-width="150">
          <template #default="{ row }">
            {{ row.drug_name }}
            <span class="spec-sub">{{ row.spec }}</span>
          </template>
        </el-table-column>
        <!-- 库房列 -->
        <el-table-column prop="warehouse_name" label="库房" width="110" align="center" />
        <!-- 批号列：库存类预警无批次信息显示 - -->
        <el-table-column label="批号" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.batch_no">{{ row.batch_no }}</span>
            <span v-else style="color: var(--his-text-sub)">-</span>
          </template>
        </el-table-column>
        <!-- 有效期列 -->
        <el-table-column label="有效期" width="110" align="center">
          <template #default="{ row }">
            <span v-if="row.valid_date">{{ row.valid_date }}</span>
            <span v-else style="color: var(--his-text-sub)">-</span>
          </template>
        </el-table-column>
        <!-- 剩余天数列 -->
        <el-table-column label="剩余天数" width="90" align="center">
          <template #default="{ row }">
            <span v-if="row.remain_days !== undefined && row.remain_days !== null">
              {{ row.remain_days }}
            </span>
            <span v-else style="color: var(--his-text-sub)">-</span>
          </template>
        </el-table-column>
        <!-- 库存数量列 -->
        <el-table-column prop="stock_num" label="库存" width="80" align="right" />
        <!-- 预警消息列 -->
        <el-table-column prop="message" label="预警消息" min-width="220" />
        <!-- 建议处理方式列 -->
        <el-table-column prop="suggestion" label="建议处理" width="130" align="center">
          <template #default="{ row }">
            <el-tag type="info" size="small" effect="plain">{{ row.suggestion }}</el-tag>
          </template>
        </el-table-column>
        <!-- 操作列：跳转批次库存处理 -->
        <el-table-column label="操作" width="90" align="center" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="goHandle(row)">去处理</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 无预警空状态 -->
      <el-empty v-if="!loading && items.length === 0" description="暂无预警，库存状态良好" />
    </div>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import request from '../../utils/request'

/* ---------- 常量 ---------- */
// 六类预警类型下拉选项（与后端 ALERT_META 对应）
const alertTypes = [
  { value: 'expired', label: '过期预警' },
  { value: 'expiring', label: '临期预警' },
  { value: 'stock_out', label: '库存缺货预警' },
  { value: 'near_expiry', label: '近效期预警' },
  { value: 'stock_low', label: '库存下限预警' },
  { value: 'stock_high', label: '库存上限预警' },
]

/* ---------- 响应式数据 ---------- */
const router = useRouter()
// 预警明细列表
const items = ref([])
// 汇总统计（各级别数量）
const summary = ref({ total: 0, 红色: 0, 橙色: 0, 黄色: 0, 蓝色: 0 })
// 加载状态
const loading = ref(false)
// 筛选条件（类型 + 级别）
const filter = reactive({ alert_type: '', level: '' })

/* ---------- 方法 ---------- */
/**
 * 加载预警明细列表
 * 级别筛选直接传后端，列表按严重度排序展示
 */
async function load() {
  loading.value = true
  try {
    const params = {}
    if (filter.alert_type) params.alert_type = filter.alert_type
    if (filter.level) params.level = filter.level
    const res = await request.get('/v1/alerts', { params })
    items.value = res.data || []
  } finally {
    loading.value = false
  }
}

/**
 * 加载汇总统计（顶部卡片数字）
 */
async function loadSummary() {
  const res = await request.get('/v1/alerts/summary')
  summary.value = res.data || { total: 0, 红色: 0, 橙色: 0, 黄色: 0, 蓝色: 0 }
}

/**
 * 刷新明细 + 汇总
 */
function loadAll() {
  load()
  loadSummary()
}

/**
 * 点击统计卡片：按级别过滤（再点一次取消）
 * @param {string} level - 级别（红色/橙色/黄色/蓝色，空串=全部）
 */
function setLevel(level) {
  filter.level = filter.level === level ? '' : level
  load()
}

/**
 * 级别 → el-tag 类型映射
 * @param {string} level - 级别文字
 * @returns {string} el-tag type
 */
function levelTagType(level) {
  const map = { 红色: 'danger', 橙色: 'warning', 黄色: 'warning', 蓝色: 'primary' }
  return map[level] || 'info'
}

/**
 * 跳转批次库存页处理预警：预设药品筛选
 * @param {object} row - 预警行数据
 */
function goHandle(row) {
  router.push({ path: '/inventory/batches', query: { drug_id: row.drug_id } })
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载：加载明细与汇总
 */
onMounted(loadAll)
</script>

<style scoped>
/* 页面布局：统计卡片行 + 列表卡片 */
.alerts-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
/* 统计卡片行：五张卡片等宽 */
.stat-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
}
/* 单张统计卡片：数字 + 标签 */
.stat-card {
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  border-left: 4px solid transparent;
}
/* 卡片 hover 效果 */
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(15, 60, 50, 0.12);
}
/* 选中态：主色边框 */
.stat-card.active {
  border-color: var(--his-primary);
  background: var(--his-primary-light);
}
/* 各级别卡片左侧色条 */
.stat-card.red { border-left-color: var(--el-color-danger); }
.stat-card.orange { border-left-color: var(--el-color-warning); }
.stat-card.yellow { border-left-color: #e6a23c; }
.stat-card.blue { border-left-color: var(--el-color-primary); }
/* 卡片数字 */
.stat-num {
  font-size: 30px;
  font-weight: 600;
  line-height: 1.2;
  color: var(--his-text);
}
/* 卡片标签 */
.stat-label {
  font-size: 13px;
  color: var(--his-text-sub);
  margin-top: 4px;
}
/* 药品规格副文字 */
.spec-sub {
  color: var(--his-text-sub);
  font-size: 12px;
  margin-left: 4px;
}
</style>
