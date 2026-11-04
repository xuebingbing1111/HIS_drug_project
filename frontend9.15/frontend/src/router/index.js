/* ============================================================
 * 文件职责：Vue Router 路由配置与全局守卫
 * 功能说明：
 *   1. 定义路由表：登录页（无布局）+ 业务页（嵌套 MainLayout）
 *   2. 路由 meta 字段：
 *      - title：页面标题（显示在浏览器标签和面包屑）
 *      - menu：所属菜单模块 key（用于菜单级权限校验）
 *   3. 全局前置守卫 beforeEach：
 *      - 设置浏览器标题
 *      - 未登录用户访问非登录页 → 跳登录页
 *      - 已登录用户访问登录页 → 跳首页
 *      - 菜单级权限校验：不在用户菜单内的路由直接拦截到首页
 * ============================================================ */

import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

/* ---------- 路由表 ---------- */
const routes = [
  // 登录页：独立页面，不使用主布局
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录' },
  },
  // 业务页面：嵌套在 MainLayout 中（侧边栏 + 顶栏 + 内容区）
  {
    path: '/',
    component: () => import('../layout/MainLayout.vue'),
    children: [
      // 工作台
      {
        path: '',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '工作台', menu: 'dashboard' },
      },
      // 药品管理 - 药品字典
      {
        path: 'drugs',
        name: 'DrugList',
        component: () => import('../views/drug/DrugList.vue'),
        meta: { title: '药品字典', menu: 'drug' },
      },
      // 药品管理 - 药品录入
      {
        path: 'drugs/create',
        name: 'DrugCreate',
        component: () => import('../views/drug/DrugEdit.vue'),
        meta: { title: '药品录入', menu: 'drug' },
      },
      // 药品管理 - 药品编辑
      {
        path: 'drugs/edit/:id',
        name: 'DrugEdit',
        component: () => import('../views/drug/DrugEdit.vue'),
        meta: { title: '药品编辑', menu: 'drug' },
      },
      // 药品管理 - 药品分类
      {
        path: 'categories',
        name: 'Categories',
        component: () => import('../views/drug/Categories.vue'),
        meta: { title: '药品分类', menu: 'drug' },
      },
      // 供应商管理 - 供应商列表
      {
        path: 'suppliers',
        name: 'SupplierList',
        component: () => import('../views/purchase/SupplierList.vue'),
        meta: { title: '供应商管理', menu: 'purchase' },
      },
      // 供应商管理 - 供应商录入
      {
        path: 'suppliers/create',
        name: 'SupplierCreate',
        component: () => import('../views/purchase/SupplierEdit.vue'),
        meta: { title: '供应商录入', menu: 'purchase' },
      },
      // 供应商管理 - 供应商编辑
      {
        path: 'suppliers/edit/:id',
        name: 'SupplierEdit',
        component: () => import('../views/purchase/SupplierEdit.vue'),
        meta: { title: '供应商编辑', menu: 'purchase' },
      },
      // 采购管理 - 采购计划
      {
        path: 'purchase/plan',
        name: 'PurchasePlan',
        component: () => import('../views/purchase/PurchasePlan.vue'),
        meta: { title: '采购计划', menu: 'purchase' },
      },
      // 采购管理 - 采购订单
      {
        path: 'purchase/orders',
        name: 'PurchaseOrders',
        component: () => import('../views/purchase/Orders.vue'),
        meta: { title: '采购订单', menu: 'purchase' },
      },
      // 采购管理 - 验收入库
      {
        path: 'purchase/inbound',
        name: 'PurchaseInbound',
        component: () => import('../views/purchase/InboundList.vue'),
        meta: { title: '验收入库', menu: 'purchase' },
      },
      // 采购管理 - 采购退货
      {
        path: 'purchase/returns',
        name: 'PurchaseReturns',
        component: () => import('../views/purchase/Returns.vue'),
        meta: { title: '采购退货', menu: 'purchase' },
      },
      // 库房档案
      {
        path: 'warehouses',
        name: 'Warehouses',
        component: () => import('../views/base/Warehouses.vue'),
        meta: { title: '库房档案', menu: 'warehouse' },
      },
      // 库存管理 - 批次库存
      {
        path: 'inventory/batches',
        name: 'BatchList',
        component: () => import('../views/inventory/BatchList.vue'),
        meta: { title: '批次库存', menu: 'inventory' },
      },
      // 库存管理 - 库存流水
      {
        path: 'inventory/transactions',
        name: 'Transactions',
        component: () => import('../views/inventory/Transactions.vue'),
        meta: { title: '库存流水', menu: 'inventory' },
      },
      // 库存管理 - 库存预警
      {
        path: 'inventory/alerts',
        name: 'Alerts',
        component: () => import('../views/inventory/Alerts.vue'),
        meta: { title: '库存预警', menu: 'inventory' },
      },
      // 库存管理 - 请领调拨
      {
        path: 'inventory/applies',
        name: 'Applies',
        component: () => import('../views/inventory/Applies.vue'),
        meta: { title: '请领调拨', menu: 'inventory' },
      },
      // 库存管理 - 库存盘点
      // {
      //   path: 'inventory/stocktakes',
      //   name: 'Stocktakes',
      //   component: () => import('../views/inventory/Stocktakes.vue'),
      //   meta: { title: '库存盘点', menu: 'inventory' },
      // },
      // 系统管理 - 用户管理
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/system/Users.vue'),
        meta: { title: '用户管理', menu: 'system' },
      },
    ],
  },
]

// 创建路由实例
const router = createRouter({ history: createWebHistory(), routes })

/* ---------- 全局前置守卫 ---------- */
router.beforeEach((to) => {
  // 设置浏览器标签页标题
  document.title = `${to.meta.title || ''} - HIS药品管理系统`

  // 获取认证 store
  const auth = useAuthStore()

  // 未登录 + 访问非登录页 → 跳登录页
  if (to.path !== '/login' && !auth.isLoggedIn) return '/login'

  // 已登录 + 访问登录页 → 跳首页
  if (to.path === '/login' && auth.isLoggedIn) return '/'

  // 菜单级权限校验：已登录用户访问带 menu 的路由，若其菜单列表不包含该 menu → 拦到首页
  // 注：menus 为空数组也视为无权限（auth.menus.includes 对空数组返回 false），
  //     故用 auth.isLoggedIn 替代 auth.menus.length，避免空菜单时误放行
  if (to.meta.menu && auth.isLoggedIn && !auth.menus.includes(to.meta.menu)) {
    return '/'
  }

  // 放行
  return true
})

export default router
