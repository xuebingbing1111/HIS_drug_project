<!--
  ============================================================
  文件职责：药品编辑 / 录入页面
  功能说明：
    1. 分组表单：基本信息 / 医保与集采 / 库存与预警 / 分类多选
    2. 剂型 / 医保类别 / 存储条件：前端硬编码下拉常量
    3. 分类多选：el-tree-select multiple，数据源 /v1/categories/tree
    4. 集采选中时：集采批次号、集采价格为必填项
    5. edit 模式：通过 route.params.id 获取药品 ID，GET 详情回填
    6. 409 重复通用名处理：catch 中 ElMessageBox.confirm 确认后
       带 X-Confirm: 1 头重提请求
    7. 提交成功后跳转回药品列表页
  ============================================================
-->

<template>
  <div class="drug-edit">
    <div class="his-card">
      <!-- 页面标题：新增 / 编辑模式 -->
      <div class="his-page-header">
        <h3>{{ isEdit ? '药品编辑' : '药品录入' }}</h3>
        <el-button @click="goBack">返回列表</el-button>
      </div>

      <!-- 药品表单 -->
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="110px"
        v-loading="loading"
      >
        <!-- ===== 第一组：基本信息 ===== -->
        <el-divider content-position="left">基本信息</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="通用名" prop="generic_name">
              <el-input v-model="form.generic_name" placeholder="药品通用名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品名" prop="trade_name">
              <el-input v-model="form.trade_name" placeholder="商品名（可选）" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="剂型" prop="dosage_form">
              <el-select v-model="form.dosage_form" placeholder="请选择剂型" style="width: 100%">
                <el-option
                  v-for="item in dosageForms"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="规格" prop="spec">
              <el-input v-model="form.spec" placeholder="如：0.5g*24片" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="生产厂家" prop="manufacturer">
              <el-input v-model="form.manufacturer" placeholder="生产厂家名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="批准文号" prop="approval_no">
              <el-input v-model="form.approval_no" placeholder="国药准字" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="最小单位" prop="min_unit">
              <el-input v-model="form.min_unit" placeholder="如：片、支" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="包装单位" prop="package_unit">
              <el-input v-model="form.package_unit" placeholder="如：盒、瓶" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="包装转换系数">
              <el-input-number v-model="form.conversion_factor" :min="1" :step="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="零售价" prop="retail_price">
              <el-input-number
                v-model="form.retail_price"
                :min="0"
                :precision="2"
                :step="1"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="存储条件" prop="storage_condition">
              <el-select
                v-model="form.storage_condition"
                placeholder="请选择存储条件"
                style="width: 100%"
              >
                <el-option
                  v-for="item in storageConditions"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="高警示药品">
              <el-switch v-model="form.high_alert" />
              <span style="margin-left: 8px; color: var(--his-text-sub); font-size: 12px">
                开启后列表会显示红色警告标识
              </span>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="冷藏药品">
              <el-switch v-model="form.cold_storage" />
              <span style="margin-left: 8px; color: var(--his-text-sub); font-size: 12px">
                需要冷链运输和冷藏存储
              </span>
            </el-form-item>
          </el-col>
        </el-row>

        <!-- ===== 第二组：医保与集采 ===== -->
        <el-divider content-position="left">医保与集采</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="医保编码" prop="insurance_code">
              <el-input v-model="form.insurance_code" placeholder="医保编码" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="医保类别" prop="insurance_type">
              <el-select
                v-model="form.insurance_type"
                placeholder="请选择医保类别"
                clearable
                style="width: 100%"
              >
                <el-option
                  v-for="item in insuranceTypes"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="国家药品编码">
              <el-input v-model="form.national_code" placeholder="国家药品编码（可选）" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="国家基本药物">
              <el-switch v-model="form.is_basic" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="集中采购">
              <el-switch v-model="form.is_central_purchase" />
            </el-form-item>
          </el-col>
        </el-row>
        <!-- 集采相关字段：开启集采时才显示且必填 -->
        <el-row :gutter="20" v-if="form.is_central_purchase">
          <el-col :span="12">
            <el-form-item label="集采批次号" prop="cp_batch">
              <el-input v-model="form.cp_batch" placeholder="集采批次编号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="集采价格" prop="cp_price">
              <el-input-number
                v-model="form.cp_price"
                :min="0"
                :precision="2"
                :step="1"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- ===== 第三组：库存与预警 ===== -->
        <el-divider content-position="left">库存与预警</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="库存预警上限">
              <el-input-number
                v-model="form.stock_upper"
                :min="0"
                :step="10"
                style="width: 100%"
                placeholder="超过预警"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="库存预警下限">
              <el-input-number
                v-model="form.threshold"
                :min="0"
                :step="1"
                style="width: 100%"
                placeholder="低于预警"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="效期预警天数">
              <el-input-number
                v-model="form.expiry_alert_days"
                :min="0"
                :step="30"
                style="width: 100%"
                placeholder="提前预警天数"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="特殊管理标志">
              <el-input v-model="form.special_type" placeholder="如：麻,精一,精二（逗号分隔）" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="状态">
              <el-radio-group v-model="form.status">
                <el-radio value="启用">启用</el-radio>
                <el-radio value="停用">停用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>

        <!-- ===== 第四组：药品分类 ===== -->
        <el-divider content-position="left">药品分类</el-divider>
        <el-row :gutter="20">
          <el-col :span="16">
            <el-form-item label="所属分类" prop="category_ids">
              <el-tree-select
                v-model="form.category_ids"
                :data="categoryTree"
                :props="{ label: 'name', children: 'children' }"
                node-key="category_id"
                multiple
                check-strictly
                show-checkbox
                placeholder="选择药品所属分类（可多选）"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 提交按钮 -->
        <div class="form-actions">
          <el-button @click="goBack">取消</el-button>
          <el-button type="primary" :loading="submitting" @click="onSubmit">
            保存
          </el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, reactive, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../utils/request'

/* ---------- 常量：前端硬编码下拉选项 ---------- */
// 剂型列表
const dosageForms = ['片剂', '胶囊', '注射剂', '颗粒剂', '口服液', '软膏', '贴剂']
// 医保类别列表
const insuranceTypes = ['甲类', '乙类', '丙类']
// 存储条件列表
const storageConditions = ['常温', '阴凉', '冷藏', '避光']

/* ---------- 响应式数据 ---------- */
const route = useRoute()
const router = useRouter()
// 表单 ref（用于校验）
const formRef = ref(null)
// 分类树数据
const categoryTree = ref([])
// 详情加载状态
const loading = ref(false)
// 提交中状态
const submitting = ref(false)

// 是否为编辑模式（路由参数有 id 即为编辑）
const isEdit = computed(() => !!route.params.id)

// 表单数据
const form = reactive({
  drug_id: null,
  generic_name: '',
  trade_name: '',
  dosage_form: '',
  spec: '',
  conversion_factor: 1,
  min_unit: '片',
  package_unit: '盒',
  manufacturer: '',
  approval_no: '',
  national_code: '',
  insurance_code: '',
  retail_price: 0,
  storage_condition: '常温',
  high_alert: false,
  cold_storage: false,
  insurance_type: '',
  is_basic: false,
  is_central_purchase: false,
  cp_batch: '',
  cp_price: 0,
  special_type: '',
  threshold: 10,
  stock_upper: null,
  expiry_alert_days: 180,
  status: '启用',
  category_ids: [],
})

// 表单校验规则
const rules = {
  generic_name: [{ required: true, message: '请输入通用名', trigger: 'blur' }],
  dosage_form: [{ required: true, message: '请选择剂型', trigger: 'change' }],
  spec: [{ required: true, message: '请输入规格', trigger: 'blur' }],
  min_unit: [{ required: true, message: '请输入最小单位', trigger: 'blur' }],
  package_unit: [{ required: true, message: '请输入包装单位', trigger: 'blur' }],
  manufacturer: [{ required: true, message: '请输入生产厂家', trigger: 'blur' }],
  approval_no: [{ required: true, message: '请输入批准文号', trigger: 'blur' }],
  insurance_code: [{ required: true, message: '请输入医保编码', trigger: 'blur' }],
  insurance_type: [{ required: true, message: '请选择医保类别', trigger: 'change' }],
  category_ids: [
    { type: 'array', required: true, message: '请至少选择一个分类', trigger: 'change' },
  ],
}

/* ---------- 方法 ---------- */
/**
 * 加载分类树数据（供分类多选使用）
 */
async function loadCategoryTree() {
  categoryTree.value = (await request.get('/v1/categories/tree')).data
}

/**
 * 加载药品详情（编辑模式）
 * 通过 route.params.id 获取药品 ID，调用详情接口后回填表单
 */
async function loadDetail() {
  if (!isEdit.value) return
  loading.value = true
  try {
    const res = await request.get(`/v1/drugs/${route.params.id}`)
    const data = res.data
    // 回填表单数据
    Object.assign(form, {
      drug_id: data.drug_id,
      generic_name: data.generic_name,
      trade_name: data.trade_name || '',
      dosage_form: data.dosage_form,
      spec: data.spec,
      conversion_factor: data.conversion_factor || 1,
      min_unit: data.min_unit || '',
      package_unit: data.package_unit || '',
      manufacturer: data.manufacturer,
      approval_no: data.approval_no || '',
      national_code: data.national_code || '',
      insurance_code: data.insurance_code || '',
      retail_price: data.retail_price || 0,
      storage_condition: data.storage_condition || '常温',
      high_alert: !!data.high_alert,
      cold_storage: !!data.cold_storage,
      insurance_type: data.insurance_type || '',
      is_basic: !!data.is_basic,
      is_central_purchase: !!data.is_central_purchase,
      cp_batch: data.cp_batch || '',
      cp_price: data.cp_price || 0,
      special_type: data.special_type || '',
      threshold: data.threshold ?? 10,
      stock_upper: data.stock_upper ?? null,
      expiry_alert_days: data.expiry_alert_days ?? 180,
      status: data.status,
      category_ids: data.category_ids || [],
    })
  } finally {
    loading.value = false
  }
}

/**
 * 提交表单
 * 1. 先做前端校验
 * 2. 校验通过后发送请求（编辑走 PATCH，新增走 POST）
 * 3. 新增时若返回 409（通用名重复），弹出确认框让用户确认后
 *    带 X-Confirm: 1 头重新提交
 */
async function onSubmit() {
  if (!formRef.value) return
  // 前端表单校验
  await formRef.value.validate()

  // 集采校验：若开启集采，则批次号和价格必填
  if (form.is_central_purchase) {
    if (!form.cp_batch) {
      ElMessage.warning('请输入集采批次号')
      return
    }
    if (!form.cp_price || form.cp_price <= 0) {
      ElMessage.warning('请输入有效的集采价格')
      return
    }
  }

  submitting.value = true
  try {
    // 构建提交数据：移除 drug_id，stock_upper 为 null 时传 null
    const { drug_id, ...formData } = form
    if (isEdit.value) {
      // 编辑模式：PATCH 更新
      const res = await request.patch(`/v1/drugs/${drug_id}`, formData)
      if (res.code === 200) {
        ElMessage.success('保存成功')
        goBack()
      }
    } else {
      // 新增模式：POST 创建
      try {
        const res = await request.post('/v1/drugs', formData)
        if (res.code === 200) {
          ElMessage.success('保存成功')
          goBack()
        }
      } catch (e) {
        // 判断是否为 409 通用名重复
        const status = e.response?.status
        const msg = e.response?.data?.message || e.message
        if (status === 409) {
          // 弹出确认框，用户确认后带 X-Confirm 头重提
          await ElMessageBox.confirm(
            msg + '，是否仍然继续创建？',
            '通用名重复',
            { type: 'warning' }
          )
          const res = await request.post('/v1/drugs', formData, {
            headers: { 'X-Confirm': '1' },
          })
          if (res.code === 200) {
            ElMessage.success('保存成功')
            goBack()
          }
        } else {
          // 其他错误直接抛出
          throw e
        }
      }
    }
  } finally {
    submitting.value = false
  }
}

/**
 * 返回药品列表页
 */
function goBack() {
  router.push('/drugs')
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时：
 * 1. 加载分类树
 * 2. 编辑模式下加载药品详情
 */
onMounted(async () => {
  await loadCategoryTree()
  await loadDetail()
})
</script>

<style scoped>
/* 页面容器 */
.drug-edit {
  max-width: 1100px;
}
/* 表单操作按钮区 */
.form-actions {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--his-border);
  text-align: center;
}
</style>