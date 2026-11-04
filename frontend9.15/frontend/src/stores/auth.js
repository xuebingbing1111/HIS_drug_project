/* ============================================================
 * 文件职责：Pinia 认证状态管理模块
 * 功能说明：
 *   1. 管理用户登录态（token、用户信息）
 *   2. 状态持久化到 localStorage（刷新不丢失登录）
 *   3. 提供登录态设置、登出等 action
 *   4. 提供 isLoggedIn / menus / role 等 getter 供组件和路由守卫使用
 * ============================================================ */

import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', {
  // ---------- 状态 ----------
  state: () => ({
    // 访问令牌，从 localStorage 读取（刷新页面后保持登录）
    token: localStorage.getItem('token') || '',
    // 用户信息对象，从 localStorage 读取并解析
    user: JSON.parse(localStorage.getItem('user') || 'null'),
  }),

  // ---------- 计算属性 ----------
  getters: {
    // 是否已登录（token 非空即视为登录）
    isLoggedIn: (s) => !!s.token,
    // 用户可访问的菜单 key 列表，用于侧边栏渲染和路由守卫鉴权
    menus: (s) => s.user?.menus || [],
    // 用户角色标识
    role: (s) => s.user?.role || '',
  },

  // ---------- 方法 ----------
  actions: {
    /**
     * 设置登录状态
     * @param {string} token - 访问令牌
     * @param {object} user - 用户信息对象
     * 同时更新内存状态和 localStorage 持久化
     */
    setLogin(token, user) {
      this.token = token
      this.user = user
      localStorage.setItem('token', token)
      localStorage.setItem('user', JSON.stringify(user))
    },

    /**
     * 登出
     * 1. 尝试调用后端登出接口（失败也不影响本地清除）
     * 2. 清除内存中的 token 和 user
     * 3. 清除 localStorage 中的持久化数据
     * 使用动态 import 避免循环依赖（request.js 不引用 store，但 store 引用 request）
     */
    async logout() {
      try {
        // 动态导入 request，避免循环依赖
        await import('../utils/request').then((m) => m.default.post('/v1/auth/logout'))
      } catch {
        // 登出接口失败忽略，本地仍然清除
      }
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
  },
})
