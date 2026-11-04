<!--
  ============================================================
  文件职责：用户管理页面
  功能说明：
    1. 顶部工具栏：关键字搜索框、搜索按钮、新增用户按钮
    2. 用户列表表格：展示 ID / 用户名 / 姓名 / 角色 tag / 状态 / 创建时间 / 操作
    3. 新增 / 编辑对话框：用户名、密码（仅新增）、姓名、角色下拉、状态（仅编辑）
    4. 删除用户：二次确认后调用删除接口
    5. 角色下拉数据来源于 /v1/auth/roles 接口
  ============================================================
-->

<template>
  <div class="his-card">
    <!-- 页面标题 -->
    <div class="his-page-header"><h3>用户管理</h3></div>

    <!-- 工具栏：搜索框 + 搜索按钮 + 新增按钮 -->
    <div class="his-toolbar">
      <!-- 关键字搜索：支持按用户名 / 姓名模糊搜索，回车触发 -->
      <el-input
        v-model="keyword"
        placeholder="按用户名/姓名搜索"
        clearable
        style="width: 240px"
        @keyup.enter="load"
        @clear="load"
      />
      <!-- 搜索按钮 -->
      <el-button type="primary" @click="load">搜索</el-button>
      <!-- 新增用户按钮 -->
      <el-button type="primary" plain @click="openDlg()">+ 新增用户</el-button>
    </div>

    <!-- 用户列表表格：斑马纹、加载中状态 -->
    <el-table :data="items" v-loading="loading" stripe>
      <!-- 用户 ID 列 -->
      <el-table-column prop="user_id" label="ID" width="70" align="center" />
      <!-- 用户名列 -->
      <el-table-column prop="username" label="用户名" min-width="110" />
      <!-- 姓名列 -->
      <el-table-column prop="real_name" label="姓名" min-width="100" />
      <!-- 角色列：用 tag 展示 -->
      <el-table-column prop="role_name" label="角色" width="130" align="center">
        <template #default="{ row }">
          <el-tag effect="plain">{{ row.role_name }}</el-tag>
        </template>
      </el-table-column>
      <!-- 状态列：启用 success 绿色、停用 info 灰色 -->
      <el-table-column prop="status" label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === '启用' ? 'success' : 'info'">
            {{ row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <!-- 创建时间列 -->
      <el-table-column prop="created_at" label="创建时间" width="170" align="center" />
      <!-- 操作列：编辑 + 删除（删除需二次确认） -->
      <el-table-column label="操作" width="160" align="center">
        <template #default="{ row }">
          <!-- 编辑按钮 -->
          <el-button link type="primary" @click="openDlg(row)">编辑</el-button>
          <!-- 删除按钮：使用 popconfirm 二次确认 -->
          <el-popconfirm title="确认删除该用户？" @confirm="del(row.user_id)">
            <template #reference>
              <el-button link type="danger">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增 / 编辑用户对话框 -->
    <el-dialog
      v-model="dlgVisible"
      :title="form.user_id ? '编辑用户' : '新增用户'"
      width="440"
    >
      <el-form :model="form" label-width="80px">
        <!-- 用户名：编辑时禁用 -->
        <el-form-item label="用户名">
          <el-input v-model="form.username" :disabled="!!form.user_id" />
        </el-form-item>
        <!-- 密码：仅新增时显示 -->
        <el-form-item v-if="!form.user_id" label="密码">
          <el-input v-model="form.password" type="password" show-password />
          <div style="font-size: 12px; color: var(--his-text-sub)">
            至少8位，含字母、数字、特殊字符
          </div>
        </el-form-item>
        <!-- 姓名 -->
        <el-form-item label="姓名">
          <el-input v-model="form.real_name" />
        </el-form-item>
        <!-- 角色下拉：数据来源于 /v1/auth/roles -->
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width: 100%">
            <el-option
              v-for="r in roles"
              :key="r.value"
              :label="r.label"
              :value="r.value"
            />
          </el-select>
        </el-form-item>
        <!-- 状态：仅编辑时显示 -->
        <el-form-item v-if="form.user_id" label="状态">
          <el-radio-group v-model="form.status">
            <el-radio value="启用">启用</el-radio>
            <el-radio value="停用">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <!-- 对话框底部按钮 -->
      <template #footer>
        <el-button @click="dlgVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import request from '../../utils/request'

/* ---------- 响应式数据 ---------- */
// 用户列表数据
const items = ref([])
// 角色下拉选项
const roles = ref([])
// 搜索关键字
const keyword = ref('')
// 表格加载状态
const loading = ref(false)
// 对话框显示状态
const dlgVisible = ref(false)
// 表单数据（新增 / 编辑共用）
const form = reactive({
  user_id: null,
  username: '',
  password: '',
  real_name: '',
  role: '',
  status: '启用',
})

/* ---------- 方法 ---------- */
/**
 * 加载用户列表
 * 若有关键字则携带 keyword 参数，否则请求全量列表
 */
async function load() {
  loading.value = true
  try {
    const res = await request.get('/v1/users', {
      params: keyword.value ? { keyword: keyword.value } : {},
    })
    items.value = res.data
  } finally {
    loading.value = false
  }
}

/**
 * 打开新增 / 编辑对话框
 * @param {object} row - 编辑时传入用户行数据；新增时不传
 * 使用 Object.assign 将行数据合并到 form 响应式对象
 */
function openDlg(row) {
  Object.assign(
    form,
    row || {
      user_id: null,
      username: '',
      password: '',
      real_name: '',
      role: '',
      status: '启用',
    }
  )
  dlgVisible.value = true
}

/**
 * 保存用户（新增或编辑）
 * 有 user_id 则走 PATCH 更新，否则走 POST 新增
 * 成功后关闭对话框并刷新列表
 */
async function save() {
  const res = form.user_id
    ? await request.patch(`/v1/users/${form.user_id}`, form)
    : await request.post('/v1/users', form)
  if (res.code === 200) {
    ElMessage.success('保存成功')
    dlgVisible.value = false
    load()
  }
}

/**
 * 删除用户
 * @param {number} id - 用户 ID
 * 删除成功后刷新列表
 */
async function del(id) {
  const res = await request.delete(`/v1/users/${id}`)
  if (res.code === 200) {
    ElMessage.success('已删除')
    load()
  }
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时：
 * 1. 加载用户列表
 * 2. 加载角色下拉选项
 */
onMounted(async () => {
  load()
  roles.value = (await request.get('/v1/auth/roles')).data
})
</script>
