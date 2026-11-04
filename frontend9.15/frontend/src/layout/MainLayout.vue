<!--
  ============================================================
  文件职责：系统主布局组件
  功能说明：
    1. 左侧可折叠侧边栏（深色）+ Logo + 按角色权限渲染的菜单
    2. 顶部栏：折叠按钮 + 面包屑 + 用户信息下拉（修改密码/退出登录）
    3. 主内容区：<router-view /> 渲染业务页面
    4. 修改密码对话框
    5. 菜单根据 auth.menus（用户角色可访问菜单 key 列表）过滤显示
  ============================================================
-->

<template>
  <el-container class="layout">
    <!-- 左侧侧边栏 -->
    <el-aside :width="collapsed ? '64px' : '220px'" class="aside">
      <!-- Logo 区 -->
      <div class="logo">
        <span class="logo-icon">💊</span>
        <span v-if="!collapsed" class="logo-text">HIS 药品管理</span>
      </div>

      <!-- 菜单：按角色权限过滤显示 -->
      <el-menu
        :default-active="$route.path"
        router
        :collapse="collapsed"
        background-color="transparent"
        text-color="#9db8b2"
        active-text-color="#ffffff"
        class="menu"
      >
        <template v-for="item in visibleMenus" :key="item.index">
          <!-- 有子菜单：el-sub-menu -->
          <el-sub-menu v-if="item.children" :index="item.index">
            <template #title>
              <el-icon><component :is="item.icon" /></el-icon>
              <span>{{ item.title }}</span>
            </template>
            <el-menu-item
              v-for="c in item.children"
              :key="c.index"
              :index="c.index"
            >
              {{ c.title }}
            </el-menu-item>
          </el-sub-menu>

          <!-- 无子菜单：el-menu-item -->
          <el-menu-item v-else :index="item.index">
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.title }}</span>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <!-- 右侧主体：顶栏 + 内容区 -->
    <el-container>
      <!-- 顶部栏 -->
      <el-header class="header">
        <div class="header-left">
          <!-- 折叠/展开按钮 -->
          <el-icon class="collapse-btn" @click="collapsed = !collapsed">
            <Fold v-if="!collapsed" />
            <Expand v-else />
          </el-icon>
          <!-- 面包屑 -->
          <el-breadcrumb separator="/">
            <el-breadcrumb-item>HIS 药品管理系统</el-breadcrumb-item>
            <el-breadcrumb-item>{{ $route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <!-- 用户信息下拉 -->
        <el-dropdown @command="onCommand">
          <span class="user-chip">
            <el-avatar :size="28" style="background: var(--his-primary)">
              {{ avatarChar }}
            </el-avatar>
            <span class="user-name">{{ auth.user?.real_name }}</span>
            <el-tag size="small" effect="plain" type="success">
              {{ auth.user?.role_name }}
            </el-tag>
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="pwd">修改密码</el-dropdown-item>
              <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>

      <!-- 主内容区 -->
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>

    <!-- 修改密码对话框 -->
    <el-dialog v-model="pwdVisible" title="修改密码" width="420">
      <el-form :model="pwdForm" label-width="90px">
        <el-form-item label="原密码">
          <el-input v-model="pwdForm.old_password" type="password" show-password />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="pwdForm.new_password" type="password" show-password />
          <div class="pwd-tip">至少8位，须含字母、数字、特殊字符</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pwdVisible = false">取消</el-button>
        <el-button type="primary" @click="changePwd">确定</el-button>
      </template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Odometer,
  FirstAidKit,
  ShoppingCart,
  OfficeBuilding,
  Box,
  Setting,
  Fold,
  Expand,
  ArrowDown,
} from '@element-plus/icons-vue'
import request from '../utils/request'
import { useAuthStore } from '../stores/auth'

// 路由实例
const router = useRouter()
// 认证 store
const auth = useAuthStore()
// 侧边栏折叠状态
const collapsed = ref(false)

/* ---------- 全量菜单定义（按 menu key 与后端返回的 menus 对应） ---------- */
const ALL_MENUS = [
  { index: '/', title: '工作台', icon: Odometer, menu: 'dashboard' },
  {
    index: 'drug',
    title: '药品管理',
    icon: FirstAidKit,
    menu: 'drug',
    children: [
      { index: '/drugs', title: '药品字典' },
      { index: '/categories', title: '药品分类' },
    ],
  },
  {
    index: 'purchase',
    title: '采购管理',
    icon: ShoppingCart,
    menu: 'purchase',
    children: [
      { index: '/suppliers', title: '供应商列表' },
      { index: '/purchase/plan', title: '采购计划' },
      { index: '/purchase/orders', title: '采购订单' },
      { index: '/purchase/inbound', title: '验收入库' },
      { index: '/purchase/returns', title: '采购退货' },
    ],
  },
  // 注：el-menu 开启 router 模式，无子菜单的顶层项 index 必须是完整路由地址
  { index: '/warehouses', title: '库房档案', icon: OfficeBuilding, menu: 'warehouse' },
  {
    index: 'inventory',
    title: '库存管理',
    icon: Box,
    menu: 'inventory',
    children: [
      { index: '/inventory/batches', title: '批次库存' },
      { index: '/inventory/transactions', title: '库存流水' },
      { index: '/inventory/alerts', title: '库存预警' },
      { index: '/inventory/applies', title: '请领调拨' },
      { index: '/inventory/stocktakes', title: '库存盘点' },
    ],
  },
  {
    index: 'system',
    title: '系统管理',
    icon: Setting,
    menu: 'system',
    children: [{ index: '/users', title: '用户管理' }],
  },
]

/* ---------- 计算属性 ---------- */
// 根据用户角色菜单过滤后显示的菜单
const visibleMenus = computed(() =>
  ALL_MENUS.filter((m) => auth.menus.includes(m.menu)),
)
// 头像显示首字（用户真实姓名第一个字）
const avatarChar = computed(() => (auth.user?.real_name || '?')[0])

/* ---------- 修改密码 ---------- */
const pwdVisible = ref(false)
const pwdForm = reactive({ old_password: '', new_password: '' })

/**
 * 提交修改密码
 * 前端校验通过后再发请求，成功后清除登录态并跳转登录页
 */
async function changePwd() {
  // 前端校验：两个密码均不能为空
  if (!pwdForm.old_password || !pwdForm.new_password) {
    ElMessage.warning('请填写原密码和新密码')
    return
  }
  // 新密码复杂度校验：≥8位、含字母、含数字、含特殊字符
  const pwdRegex = /^(?=.*[A-Za-z])(?=.*\d)(?=.*[^\w\s]).{8,}$/
  if (!pwdRegex.test(pwdForm.new_password)) {
    ElMessage.warning('新密码至少8位，须包含字母、数字和特殊字符')
    return
  }
  const res = await request.post('/v1/auth/change-password', pwdForm)
  if (res.code === 200) {
    ElMessage.success('密码修改成功，请重新登录')
    pwdVisible.value = false
    await auth.logout()
    router.push('/login')
  }
}

/* ---------- 用户下拉菜单命令处理 ---------- */
/**
 * 处理下拉菜单命令
 * @param {string} cmd - 命令标识：pwd 修改密码 / logout 退出登录
 */
async function onCommand(cmd) {
  if (cmd === 'pwd') {
    pwdVisible.value = true
    return
  }
  // 退出登录：二次确认
  await ElMessageBox.confirm('确定退出登录吗？', '提示', { type: 'warning' })
  await auth.logout()
  router.push('/login')
}
</script>

<style scoped>
/* 整体布局高度填满 */
.layout {
  height: 100%;
}

/* 侧边栏样式 */
.aside {
  background: var(--his-sidebar);
  transition: width 0.25s;
  display: flex;
  flex-direction: column;
}

/* Logo 区 */
.logo {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #fff;
  font-weight: 600;
  font-size: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

/* 菜单 */
.menu {
  border-right: none;
  flex: 1;
}
.menu :deep(.el-menu-item.is-active) {
  background: var(--his-sidebar-active);
}

/* 顶栏 */
.header {
  height: 56px;
  background: #fff;
  border-bottom: 1px solid var(--his-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}
.collapse-btn {
  font-size: 18px;
  cursor: pointer;
  color: var(--his-text-sub);
}

/* 用户信息 */
.user-chip {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}
.user-name {
  font-size: 14px;
  color: var(--his-text);
}

/* 主内容区 */
.main {
  background: var(--his-bg);
  padding: 20px;
}

/* 密码提示文字 */
.pwd-tip {
  font-size: 12px;
  color: var(--his-text-sub);
  line-height: 1.6;
}
</style>
