<!--
  ============================================================
  文件职责：供应商列表管理页面
  功能说明：
    1. 工具栏：关键字搜索、状态筛选、搜索按钮、新增按钮
    2. 供应商表格：名称/信用代码/联系人/电话/信誉度进度条/
       资质预警 tag/状态/操作
    3. 资质管理抽屉：点击操作列"资质"打开，显示该供应商的资质列表
    4. 资质列表：类型/编号/发证机关/有效期至/剩余天数 tag/删除
    5. 新增资质：抽屉内弹表单对话框
    6. 资质预警：60 天内临期标橙、已过期标红
    7. 信誉度列：el-progress 进度条展示
    8. 分页：his-pager + el-pagination
  ============================================================
-->

<template>
  <div class="his-card">
    <!-- 页面标题 -->
    <div class="his-page-header"><h3>供应商管理</h3></div>

    <!-- 工具栏 -->
    <div class="his-toolbar">
      <!-- 关键字搜索 -->
      <el-input
        v-model="query.keyword"
        placeholder="按供应商名称/信用代码搜索"
        clearable
        style="width: 260px"
        @keyup.enter="load"
        @clear="load"
      />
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
      <!-- 新增供应商按钮 -->
      <el-button type="primary" plain @click="goCreate">+ 新增供应商</el-button>
    </div>

    <!-- 供应商列表表格 -->
    <el-table :data="items" v-loading="loading" stripe>
      <!-- 供应商名称 -->
      <el-table-column prop="supplier_name" label="供应商名称" min-width="180" />
      <!-- 统一社会信用代码 -->
      <el-table-column prop="credit_code" label="信用代码" width="200" />
      <!-- 联系人 -->
      <el-table-column prop="contact_person" label="联系人" width="100" align="center" />
      <!-- 联系电话 -->
      <el-table-column prop="contact_phone" label="联系电话" width="140" align="center" />
      <!-- 信誉度：进度条 -->
      <el-table-column label="信誉度" width="160" align="center">
        <template #default="{ row }">
          <el-progress
            :percentage="row.reputation || 0"
            :stroke-width="12"
            :color="progressColor(row.reputation)"
          />
        </template>
      </el-table-column>
      <!-- 资质预警：汇总显示过期和临期数量 -->
      <el-table-column label="资质预警" width="140" align="center">
        <template #default="{ row }">
          <template v-if="warningMap[row.supplier_id]">
            <el-tag
              v-if="warningMap[row.supplier_id].expired > 0"
              type="danger"
              size="small"
              effect="dark"
              style="margin-right: 4px"
            >
              过期 {{ warningMap[row.supplier_id].expired }}
            </el-tag>
            <el-tag
              v-if="warningMap[row.supplier_id].soon > 0"
              type="warning"
              size="small"
              effect="light"
            >
              临期 {{ warningMap[row.supplier_id].soon }}
            </el-tag>
            <span v-if="!warningMap[row.supplier_id].expired && !warningMap[row.supplier_id].soon" style="color: var(--his-text-sub)">
              正常
            </span>
          </template>
          <span v-else style="color: var(--his-text-sub)">-</span>
        </template>
      </el-table-column>
      <!-- 状态 -->
      <el-table-column prop="status" label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === '启用' ? 'success' : 'info'" size="small">
            {{ row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <!-- 操作列：资质 + 编辑 + 删除 -->
      <el-table-column label="操作" width="200" align="center" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openQualDrawer(row)">资质</el-button>
          <el-button link type="primary" @click="goEdit(row)">编辑</el-button>
          <el-popconfirm title="确认删除该供应商？" @confirm="del(row.supplier_id)">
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

    <!-- ========== 资质管理抽屉 ========== -->
    <el-drawer
      v-model="qualDrawerVisible"
      :title="`资质管理 - ${currentSupplier?.supplier_name || ''}`"
      size="720px"
    >
      <!-- 抽屉顶部：新增资质按钮 -->
      <div class="qual-toolbar">
        <el-button type="primary" @click="openQualDlg()">+ 新增资质</el-button>
      </div>

      <!-- 资质列表表格 -->
      <el-table :data="qualList" v-loading="qualLoading" stripe>
        <!-- 资质类型 -->
        <el-table-column prop="qual_type" label="资质类型" width="160" />
        <!-- 资质编号 -->
        <el-table-column prop="qual_no" label="资质编号" min-width="160" />
        <!-- 发证机关 -->
        <el-table-column prop="issue_org" label="发证机关" min-width="140" />
        <!-- 有效期至 -->
        <el-table-column prop="valid_until" label="有效期至" width="130" align="center" />
        <!-- 剩余天数：tag 展示颜色 -->
        <el-table-column label="剩余天数" width="110" align="center">
          <template #default="{ row }">
            <el-tag
              :type="remainDaysType(row.valid_until)"
              size="small"
            >
              {{ remainDaysText(row.valid_until) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 操作：删除 -->
        <el-table-column label="操作" width="80" align="center">
          <template #default="{ row }">
            <el-popconfirm title="确认删除该资质？" @confirm="delQual(row.qualification_id)">
              <template #reference>
                <el-button link type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <!-- 资质为空提示 -->
      <el-empty v-if="!qualLoading && qualList.length === 0" description="暂无资质信息" />
    </el-drawer>

    <!-- ========== 新增资质对话框 ========== -->
    <el-dialog v-model="qualDlgVisible" title="新增资质" width="500">
      <el-form :model="qualForm" label-width="100px">
        <!-- 资质类型 -->
        <el-form-item label="资质类型">
          <el-select v-model="qualForm.qual_type" placeholder="请选择资质类型" style="width: 100%">
            <el-option
              v-for="t in QUAL_TYPES"
              :key="t"
              :label="t"
              :value="t"
            />
          </el-select>
        </el-form-item>
        <!-- 资质编号 -->
        <el-form-item label="资质编号">
          <el-input v-model="qualForm.qual_no" placeholder="资质证书编号" />
        </el-form-item>
        <!-- 发证机关 -->
        <el-form-item label="发证机关">
          <el-input v-model="qualForm.issue_org" placeholder="发证机关名称" />
        </el-form-item>
        <!-- 有效期起始 -->
        <el-form-item label="有效期起">
          <el-date-picker
            v-model="qualForm.valid_from"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择起始日期"
            style="width: 100%"
          />
        </el-form-item>
        <!-- 有效期至 -->
        <el-form-item label="有效期至">
          <el-date-picker
            v-model="qualForm.valid_until"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择到期日期"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="qualDlgVisible = false">取消</el-button>
        <el-button type="primary" @click="saveQual">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../../utils/request'

/* ---------- 常量 ---------- */
// 资质类型枚举（与后端 QUAL_TYPES 对应）
const QUAL_TYPES = [
  '营业执照',
  '药品经营许可证',
  'GSP认证证书',
  '药品生产许可证',
  '法人授权委托书',
]

/* ---------- 响应式数据 ---------- */
const router = useRouter()
// 供应商列表
const items = ref([])
// 总记录数
const total = ref(0)
// 加载状态
const loading = ref(false)
// 资质预警映射：{ supplier_id: { expired: n, soon: m } }
const warningMap = ref({})

// 查询参数
const query = reactive({
  keyword: '',
  status: '',
  page: 1,
  page_size: 20,
})

/* ---------- 资质抽屉相关 ---------- */
const qualDrawerVisible = ref(false)
const qualList = ref([])
const qualLoading = ref(false)
const currentSupplier = ref(null)

// 新增资质对话框
const qualDlgVisible = ref(false)
const qualForm = reactive({
  qual_type: '',
  qual_no: '',
  issue_org: '',
  valid_from: '',
  valid_until: '',
})

/* ---------- 方法 ---------- */
/**
 * 加载供应商列表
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
    const res = await request.get('/v1/suppliers', { params })
    items.value = res.data.items
    total.value = res.data.total
    // 加载资质预警信息
    loadWarnings()
  } finally {
    loading.value = false
  }
}

/**
 * 加载资质预警数据（用于列表预警 tag 汇总）
 * 接口返回所有有预警的供应商资质，按 supplier_id 分组统计
 */
async function loadWarnings() {
  try {
    const res = await request.get('/v1/suppliers/warning')
    const list = res.data || []
    const map = {}
    // 按供应商分组：过期和临期分别计数
    for (const item of list) {
      const sid = item.supplier_id
      if (!map[sid]) map[sid] = { expired: 0, soon: 0 }
      if (item.expired) {
        map[sid].expired++
      } else {
        map[sid].soon++
      }
    }
    warningMap.value = map
  } catch (e) {
    // 预警接口失败不影响主列表
    console.warn('加载资质预警失败', e)
  }
}

/**
 * 跳转到新增供应商页
 */
function goCreate() {
  router.push('/suppliers/create')
}

/**
 * 跳转到编辑供应商页
 * @param {object} row - 供应商行数据
 */
function goEdit(row) {
  router.push(`/suppliers/edit/${row.supplier_id}`)
}

/**
 * 删除供应商
 * @param {number} id - 供应商 ID
 */
async function del(id) {
  const res = await request.delete(`/v1/suppliers/${id}`)
  if (res.code === 200) {
    ElMessage.success('已删除')
    load()
  }
}

/**
 * 根据信誉度值返回进度条颜色
 * @param {number} val - 信誉度值 0-100
 * @returns {string} 颜色值
 */
function progressColor(val) {
  if (val >= 90) return '#67c23a'  // 优秀 - 绿色
  if (val >= 70) return '#409eff'  // 良好 - 蓝色
  if (val >= 50) return '#e6a23c'  // 一般 - 橙色
  return '#f56c6c' // 较差 - 红色
}

/* ---------- 资质抽屉方法 ---------- */
/**
 * 打开资质管理抽屉
 * @param {object} row - 供应商行数据
 * 加载该供应商的所有资质信息
 */
async function openQualDrawer(row) {
  currentSupplier.value = row
  qualDrawerVisible.value = true
  qualList.value = []
  qualLoading.value = true
  try {
    const res = await request.get(`/v1/suppliers/${row.supplier_id}/qualifications`)
    qualList.value = res.data || []
  } finally {
    qualLoading.value = false
  }
}

/**
 * 打开新增资质对话框
 * 重置表单后显示
 */
function openQualDlg() {
  Object.assign(qualForm, {
    qual_type: '',
    qual_no: '',
    issue_org: '',
    valid_from: '',
    valid_until: '',
  })
  qualDlgVisible.value = true
}

/**
 * 保存新增资质
 * 提交后刷新资质列表和预警数据
 */
async function saveQual() {
  // 前端校验
  if (!qualForm.qual_type) {
    ElMessage.warning('请选择资质类型')
    return
  }
  if (!qualForm.qual_no) {
    ElMessage.warning('请输入资质编号')
    return
  }
  if (!qualForm.valid_until) {
    ElMessage.warning('请选择有效期至')
    return
  }

  const res = await request.post(
    `/v1/suppliers/${currentSupplier.value.supplier_id}/qualifications`,
    qualForm
  )
  if (res.code === 200) {
    ElMessage.success('新增成功')
    qualDlgVisible.value = false
    // 刷新资质列表和预警
    openQualDrawer(currentSupplier.value)
    loadWarnings()
  }
}

/**
 * 删除资质
 * @param {number} qid - 资质 ID
 */
async function delQual(qid) {
  const res = await request.delete(`/v1/suppliers/qualifications/${qid}`)
  if (res.code === 200) {
    ElMessage.success('已删除')
    // 刷新资质列表和预警
    openQualDrawer(currentSupplier.value)
    loadWarnings()
  }
}

/**
 * 计算剩余天数的 tag 类型
 * @param {string} validUntil - 有效期至日期字符串
 * @returns {string} Element Plus tag type
 */
function remainDaysType(validUntil) {
  const days = calcRemainDays(validUntil)
  if (days < 0) return 'danger'       // 已过期 - 红色
  if (days <= 60) return 'warning'    // 60 天内临期 - 橙色
  return 'success'                     // 正常 - 绿色
}

/**
 * 剩余天数显示文本
 * @param {string} validUntil - 有效期至日期字符串
 * @returns {string} 剩余天数字符串
 */
function remainDaysText(validUntil) {
  const days = calcRemainDays(validUntil)
  if (days < 0) return `已过期 ${Math.abs(days)} 天`
  return `${days} 天`
}

/**
 * 计算距离到期日的天数
 * @param {string} validUntil - 有效期至日期字符串（YYYY-MM-DD）
 * @returns {number} 剩余天数（负数表示已过期）
 */
function calcRemainDays(validUntil) {
  if (!validUntil) return 99999
  const now = new Date()
  now.setHours(0, 0, 0, 0)
  const end = new Date(validUntil)
  end.setHours(0, 0, 0, 0)
  const diff = end.getTime() - now.getTime()
  return Math.floor(diff / (1000 * 60 * 60 * 24))
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时加载供应商列表
 */
onMounted(load)
</script>

<style scoped>
/* 资质抽屉工具栏 */
.qual-toolbar {
  margin-bottom: 14px;
}
</style>
