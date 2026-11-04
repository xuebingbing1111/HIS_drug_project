<!--
  ============================================================
  文件职责：供应商编辑 / 录入页面
  功能说明：
    1. 全字段表单：基本信息、联系信息、资质信息、财务信息
    2. 信用代码：18 位长度校验（统一社会信用代码规则）
    3. 信誉度：0-100 范围校验
    4. edit 模式：GET 详情回填表单
    5. 提交成功后返回列表页
  ============================================================
-->

<template>
  <div class="supplier-edit">
    <div class="his-card">
      <!-- 页面标题：新增 / 编辑模式 -->
      <div class="his-page-header">
        <h3>{{ isEdit ? '供应商编辑' : '供应商录入' }}</h3>
        <el-button @click="goBack">返回列表</el-button>
      </div>

      <!-- 供应商表单 -->
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
        v-loading="loading"
      >
        <!-- ===== 第一组：基本信息 ===== -->
        <el-divider content-position="left">基本信息</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="供应商名称" prop="supplier_name">
              <el-input v-model="form.supplier_name" placeholder="供应商全称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="统一社会信用代码" prop="credit_code">
              <el-input
                v-model="form.credit_code"
                placeholder="18位统一社会信用代码"
                maxlength="18"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="24">
            <el-form-item label="注册地址" prop="address">
              <el-input v-model="form.address" placeholder="营业执照注册地址" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- ===== 第二组：联系信息 ===== -->
        <el-divider content-position="left">联系信息</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="联系人" prop="contact_person">
              <el-input v-model="form.contact_person" placeholder="业务联系人姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="联系电话" prop="contact_phone">
              <el-input v-model="form.contact_phone" placeholder="手机或固定电话" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="电子邮箱">
              <el-input v-model="form.email" placeholder="业务邮箱（可选）" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="24">
            <el-form-item label="办公地址">
              <el-input v-model="form.office_address" placeholder="实际办公地址（可选）" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- ===== 第三组：资质与信誉 ===== -->
        <el-divider content-position="left">资质与信誉</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="法人代表">
              <el-input v-model="form.legal_person" placeholder="法人姓名（可选）" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="信誉度" prop="reputation">
              <el-input-number
                v-model="form.reputation"
                :min="0"
                :max="100"
                :step="5"
                style="width: 100%"
              />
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

        <!-- ===== 第四组：银行与财务 ===== -->
        <el-divider content-position="left">银行与财务</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="开户银行">
              <el-input v-model="form.bank_name" placeholder="开户银行名称（可选）" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="银行账号">
              <el-input v-model="form.bank_account" placeholder="银行账号（可选）" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="24">
            <el-form-item label="税号">
              <el-input v-model="form.tax_no" placeholder="税务登记号（可选）" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- ===== 备注 ===== -->
        <el-divider content-position="left">备注</el-divider>
        <el-form-item label="备注">
          <el-input
            v-model="form.remark"
            type="textarea"
            :rows="3"
            placeholder="其他备注信息（可选）"
          />
        </el-form-item>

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
import { ElMessage } from 'element-plus'
import request from '../../utils/request'

/* ---------- 响应式数据 ---------- */
const route = useRoute()
const router = useRouter()
// 表单 ref
const formRef = ref(null)
// 详情加载状态
const loading = ref(false)
// 提交中状态
const submitting = ref(false)

// 是否为编辑模式
const isEdit = computed(() => !!route.params.id)

// 表单数据
const form = reactive({
  supplier_id: null,
  supplier_name: '',
  credit_code: '',
  address: '',
  contact_person: '',
  contact_phone: '',
  email: '',
  office_address: '',
  legal_person: '',
  reputation: 80,
  status: '启用',
  bank_name: '',
  bank_account: '',
  tax_no: '',
  remark: '',
})

// 表单校验规则
const rules = {
  supplier_name: [
    { required: true, message: '请输入供应商名称', trigger: 'blur' },
  ],
  credit_code: [
    { required: true, message: '请输入统一社会信用代码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        // 统一社会信用代码为 18 位
        if (value && value.length !== 18) {
          callback(new Error('统一社会信用代码必须为 18 位'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
  address: [{ required: true, message: '请输入注册地址', trigger: 'blur' }],
  contact_person: [
    { required: true, message: '请输入联系人姓名', trigger: 'blur' },
  ],
  contact_phone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
  ],
  reputation: [
    {
      validator: (rule, value, callback) => {
        if (value < 0 || value > 100) {
          callback(new Error('信誉度必须在 0-100 之间'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
}

/* ---------- 方法 ---------- */
/**
 * 加载供应商详情（编辑模式）
 */
async function loadDetail() {
  if (!isEdit.value) return
  loading.value = true
  try {
    const res = await request.get(`/v1/suppliers/${route.params.id}`)
    const data = res.data
    Object.assign(form, {
      supplier_id: data.supplier_id,
      supplier_name: data.supplier_name,
      credit_code: data.credit_code || '',
      address: data.address || '',
      contact_person: data.contact_person || '',
      contact_phone: data.contact_phone || '',
      email: data.email || '',
      office_address: data.office_address || '',
      legal_person: data.legal_person || '',
      reputation: data.reputation ?? 80,
      status: data.status || '启用',
      bank_name: data.bank_name || '',
      bank_account: data.bank_account || '',
      tax_no: data.tax_no || '',
      remark: data.remark || '',
    })
  } finally {
    loading.value = false
  }
}

/**
 * 提交表单
 * 校验通过后发送请求（编辑 PATCH / 新增 POST）
 */
async function onSubmit() {
  if (!formRef.value) return
  await formRef.value.validate()

  submitting.value = true
  try {
    if (isEdit.value) {
      // 编辑模式
      const res = await request.patch(`/v1/suppliers/${form.supplier_id}`, form)
      if (res.code === 200) {
        ElMessage.success('保存成功')
        goBack()
      }
    } else {
      // 新增模式
      const res = await request.post('/v1/suppliers', form)
      if (res.code === 200) {
        ElMessage.success('保存成功')
        goBack()
      }
    }
  } finally {
    submitting.value = false
  }
}

/**
 * 返回供应商列表页
 */
function goBack() {
  router.push('/suppliers')
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时：编辑模式加载详情
 */
onMounted(loadDetail)
</script>

<style scoped>
/* 页面容器 */
.supplier-edit {
  max-width: 1000px;
}
/* 表单操作按钮区 */
.form-actions {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--his-border);
  text-align: center;
}
</style>
