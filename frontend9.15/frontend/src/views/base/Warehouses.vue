<!--
  ============================================================
  文件职责：库房档案管理页面
  功能说明：
    1. 顶部工具栏：新增库房按钮
    2. 库房列表表格：展示 ID / 库房名称 / 类型 tag / 存放地址 / 状态 / 操作
    3. 新增 / 编辑对话框：库房名称、类型下拉、存放地址
    4. 启停切换：调用 toggle 接口切换库房启用状态
    5. 删除库房：二次确认后调用删除接口，被拒时显示后端 message
  ============================================================
-->

<template>
  <div class="his-card">
    <!-- 页面标题 -->
    <div class="his-page-header"><h3>库房档案</h3></div>

    <!-- 工具栏：新增按钮 -->
    <div class="his-toolbar">
      <el-button type="primary" @click="openDlg()">+ 新增库房</el-button>
    </div>

    <!-- 库房列表表格：斑马纹、加载中状态 -->
    <el-table :data="items" v-loading="loading" stripe>
      <!-- 库房 ID 列 -->
      <el-table-column prop="warehouse_id" label="ID" width="70" align="center" />
      <!-- 库房名称列 -->
      <el-table-column prop="warehouse_name" label="库房名称" min-width="140" />
      <!-- 类型列：不同类型不同颜色 tag -->
      <el-table-column prop="warehouse_type" label="类型" width="120" align="center">
        <template #default="{ row }">
          <el-tag
            :type="warehouseTypeMap[row.warehouse_type] || 'info'"
            effect="plain"
          >
            {{ row.warehouse_type }}
          </el-tag>
        </template>
      </el-table-column>
      <!-- 存放地址列 -->
      <el-table-column prop="address" label="存放地址" min-width="180" />
      <!-- 状态列：启用 success 绿色、停用 info 灰色 -->
      <el-table-column prop="status" label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === '启用' ? 'success' : 'info'">
            {{ row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <!-- 操作列：启停切换 + 编辑 + 删除 -->
      <el-table-column label="操作" width="200" align="center">
        <template #default="{ row }">
          <!-- 启停切换按钮：启用状态显示停用（warning），停用状态显示启用（success） -->
          <el-button
            link
            :type="row.status === '启用' ? 'warning' : 'success'"
            @click="toggle(row)"
          >
            {{ row.status === '启用' ? '停用' : '启用' }}
          </el-button>
          <!-- 编辑按钮 -->
          <el-button link type="primary" @click="openDlg(row)">编辑</el-button>
          <!-- 删除按钮：使用 popconfirm 二次确认 -->
          <el-popconfirm title="确认删除该库房？" @confirm="del(row.warehouse_id)">
            <template #reference>
              <el-button link type="danger">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增 / 编辑库房对话框 -->
    <el-dialog
      v-model="dlgVisible"
      :title="form.warehouse_id ? '编辑库房' : '新增库房'"
      width="440"
    >
      <el-form :model="form" label-width="80px">
        <!-- 库房名称 -->
        <el-form-item label="库房名称">
          <el-input v-model="form.warehouse_name" />
        </el-form-item>
        <!-- 库房类型下拉 -->
        <el-form-item label="类型">
          <el-select v-model="form.warehouse_type" style="width: 100%">
            <el-option
              v-for="t in warehouseTypes"
              :key="t"
              :label="t"
              :value="t"
            />
          </el-select>
        </el-form-item>
        <!-- 存放地址 -->
        <el-form-item label="存放地址">
          <el-input v-model="form.address" />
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

/* ---------- 常量 ---------- */
// 库房类型列表（下拉选项）
const warehouseTypes = ['药库', '门诊药房', '住院药房', '急诊药房']
// 库房类型对应的 Element Plus tag 颜色类型
const warehouseTypeMap = {
  药库: 'primary',
  门诊药房: 'success',
  住院药房: 'warning',
  急诊药房: 'danger',
}

/* ---------- 响应式数据 ---------- */
// 库房列表数据
const items = ref([])
// 表格加载状态
const loading = ref(false)
// 对话框显示状态
const dlgVisible = ref(false)
// 表单数据（新增 / 编辑共用）
const form = reactive({
  warehouse_id: null,
  warehouse_name: '',
  warehouse_type: '药库',
  address: '',
})

/* ---------- 方法 ---------- */
/**
 * 加载库房列表
 * 请求 /v1/warehouses 获取全量库房数据
 */
async function load() {
  loading.value = true
  try {
    items.value = (await request.get('/v1/warehouses')).data
  } finally {
    loading.value = false
  }
}

/**
 * 打开新增 / 编辑对话框
 * @param {object} row - 编辑时传入库房行数据；新增时不传
 */
function openDlg(row) {
  Object.assign(
    form,
    row || {
      warehouse_id: null,
      warehouse_name: '',
      warehouse_type: '药库',
      address: '',
    }
  )
  dlgVisible.value = true
}

/**
 * 保存库房（新增或编辑）
 * 有 warehouse_id 则走 PATCH 更新，否则走 POST 新增
 */
async function save() {
  const res = form.warehouse_id
    ? await request.patch(`/v1/warehouses/${form.warehouse_id}`, form)
    : await request.post('/v1/warehouses', form)
  if (res.code === 200) {
    ElMessage.success('保存成功')
    dlgVisible.value = false
    load()
  }
}

/**
 * 切换库房启用 / 停用状态
 * @param {object} row - 库房行数据
 */
async function toggle(row) {
  await request.post(`/v1/warehouses/${row.warehouse_id}/toggle`)
  load()
}

/**
 * 删除库房
 * @param {number} id - 库房 ID
 * 删除成功后刷新列表；失败时 request.js 已统一弹出错误提示
 */
async function del(id) {
  const res = await request.delete(`/v1/warehouses/${id}`)
  if (res.code === 200) {
    ElMessage.success('已删除')
    load()
  }
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时加载库房列表
 */
onMounted(load)
</script>
