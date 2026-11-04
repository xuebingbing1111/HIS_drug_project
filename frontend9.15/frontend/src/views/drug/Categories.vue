<!--
  ============================================================
  文件职责：药品分类管理页面
  功能说明：
    1. 左侧分类树：展示分类层级结构，节点显示名称 + 药品数 badge
    2. 右侧表单：新增 / 编辑分类信息（名称、上级分类）
    3. 顶级分类新增：在树顶部直接添加顶级分类
    4. 删除分类：无关联药品时直接删除；有关联药品时弹出 ElMessageBox.prompt
       询问转移目标分类 ID，带 transfer_to 参数重新请求删除
    5. 分类树数据来源于 /v1/categories/tree 接口
  ============================================================
-->

<template>
  <div class="cat-layout">
    <!-- 左侧：分类树卡片 -->
    <div class="his-card cat-tree-card">
      <div class="his-page-header">
        <h3>药品分类</h3>
        <!-- 新增顶级分类按钮 -->
        <el-button size="small" type="primary" plain @click="openDlg(null)">
          + 顶级分类
        </el-button>
      </div>
      <!-- 分类树：默认展开全部、高亮当前节点、点击触发 onNodeClick -->
      <el-tree
        :data="tree"
        :props="{ label: 'name', children: 'children' }"
        node-key="category_id"
        default-expand-all
        highlight-current
        @node-click="onNodeClick"
      >
        <!-- 自定义节点内容：名称 + 药品数 tag -->
        <template #default="{ data }">
          <span class="tree-node">
            {{ data.name }}
            <el-tag size="small" type="info" effect="plain">
              {{ data.drug_count }} 种
            </el-tag>
          </span>
        </template>
      </el-tree>
    </div>

    <!-- 右侧：分类表单卡片 -->
    <div class="his-card cat-form-card">
      <div class="his-page-header">
        <h3>{{ sel ? '编辑分类' : '新增分类' }}</h3>
      </div>
      <!-- 表单区：有选中节点或新增模式时显示 -->
      <el-form :model="form" label-width="80px" v-if="formVisible">
        <!-- 分类名称 -->
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="分类名称" />
        </el-form-item>
        <!-- 上级分类：树选择器，可选清空表示顶级分类 -->
        <el-form-item label="上级">
          <el-tree-select
            v-model="form.parent_id"
            :data="tree"
            :props="{ label: 'name', value: 'category_id' }"
            check-strictly
            clearable
            placeholder="无（顶级分类）"
            style="width: 100%"
          />
        </el-form-item>
        <!-- 保存按钮：编辑或新增状态下文案不同 -->
        <el-button type="primary" @click="save">
          {{ sel ? '保存修改' : '新增' }}
        </el-button>
        <!-- 新增同级分类按钮：仅编辑状态下显示 -->
        <el-button v-if="sel" type="warning" plain @click="openDlg(null)">
          新增同级
        </el-button>
        <!-- 删除分类按钮：仅编辑状态下显示 -->
        <el-button v-if="sel" type="danger" plain @click="delSel">
          删除
        </el-button>
      </el-form>
      <!-- 空状态：未选中任何节点且未处于新增模式时显示 -->
      <el-empty v-else description="点击左侧分类进行编辑，或新增分类" />
    </div>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../utils/request'

/* ---------- 响应式数据 ---------- */
// 分类树数据（从 /v1/categories/tree 获取）
const tree = ref([])
// 当前选中的节点数据（编辑模式）
const sel = ref(null)
// 表单是否可见（始终为 true，保留扩展空间）
const formVisible = ref(true)
// 表单数据：名称、上级分类 ID
const form = reactive({
  name: '',
  parent_id: null,
})

/* ---------- 方法 ---------- */
/**
 * 加载分类树数据
 * 调用 /v1/categories/tree 获取分类层级结构
 */
async function load() {
  tree.value = (await request.get('/v1/categories/tree')).data
}

/**
 * 树节点点击事件
 * @param {object} data - 被点击节点的数据
 * 切换到编辑模式，将节点数据回填到表单
 */
function onNodeClick(data) {
  sel.value = data
  form.name = data.name
  form.parent_id = data.parent_id
}

/**
 * 打开新增分类对话框（实为切换到新增模式）
 * @param {object} parent - 父节点对象；传 null 表示新增顶级分类
 * 清空选中状态，重置表单，设置 parent_id
 */
function openDlg(parent) {
  sel.value = null
  form.name = ''
  form.parent_id = parent ? parent.category_id : null
}

/**
 * 保存分类（新增或编辑）
 * 有选中节点则走 PATCH 更新，否则走 POST 新增
 * 成功后刷新分类树
 */
async function save() {
  // 前端校验：分类名称不能为空
  if (!form.name) {
    ElMessage.warning('请输入分类名称')
    return
  }
  const res = sel.value
    ? await request.patch(`/v1/categories/${sel.value.category_id}`, form)
    : await request.post('/v1/categories', form)
  if (res.code === 200) {
    ElMessage.success('保存成功')
    load()
  }
}

/**
 * 删除当前选中的分类
 * - 直接删除：成功则刷新树并清空选中
 * - 删除失败（有关联药品）：弹出 prompt 询问转移目标分类 ID，
 *   带 transfer_to 参数重新发起删除请求
 */
async function delSel() {
  if (!sel.value) return
  try {
    // 尝试直接删除
    await request.delete(`/v1/categories/${sel.value.category_id}`)
    ElMessage.success('已删除')
    sel.value = null
    load()
  } catch (e) {
    // 有关联药品，需转移到目标分类
    // 弹出输入框让用户输入要转移到的分类 ID
    const { value } = await ElMessageBox.prompt(
      e.message + '。请输入要转移到的分类ID：',
      '需要转移',
      { inputPattern: /^\d+$/ }
    )
    // 带 transfer_to 参数重新删除
    await request.delete(`/v1/categories/${sel.value.category_id}`, {
      params: { transfer_to: value },
    })
    ElMessage.success('已删除并转移关联药品')
    sel.value = null
    load()
  }
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时加载分类树
 */
onMounted(load)
</script>

<style scoped>
/* 分类页面整体布局：左右两栏 */
.cat-layout {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}
/* 左侧树卡片宽度固定 */
.cat-tree-card {
  width: 380px;
}
/* 右侧表单卡片自适应剩余宽度 */
.cat-form-card {
  flex: 1;
  min-height: 300px;
}
/* 树节点内部布局：名称 + tag 水平排列 */
.tree-node {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
