/* ============================================================
 * 文件职责：Axios 请求统一封装
 * 功能说明：
 *   1. 创建 axios 实例，配置 baseURL（走 Vite 代理 /api → 后端 8000）和超时
 *   2. 请求拦截器：自动从 localStorage 读取 token 并注入 Authorization 头
 *   3. 响应拦截器：
 *      - 统一处理后端 { code, data, message } 响应格式
 *      - code === 200 直接返回完整响应对象
 *      - code === 401 清除本地登录态并跳转到登录页
 *      - 其他错误码用 ElMessage 提示并 reject
 *      - 网络错误统一提示
 * 注意：401 分支使用 window.location.href = '/login' 跳转，
 *       而不是 import router，避免与 router/index.js 形成循环依赖
 *       （router 引用 store/auth，store/auth 动态 import request）
 * ============================================================ */

import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建 axios 实例：baseURL 走 Vite 代理 /api → 后端 8000 端口
const request = axios.create({ baseURL: '/api', timeout: 10000 })

/* ---------- 请求拦截器：自动注入 token ---------- */
request.interceptors.request.use((config) => {
  // 从 localStorage 读取 token
  const token = localStorage.getItem('token')
  // 有 token 则加入 Authorization 请求头（Bearer 格式）
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

/* ---------- 响应拦截器：统一处理返回格式和错误 ---------- */
request.interceptors.response.use(
  // 成功响应（HTTP 状态码 2xx）
  (response) => {
    const res = response.data
    // 判断是否是后端统一响应格式 { code, data, message }
    if (res && typeof res === 'object' && 'code' in res) {
      // code 200 表示业务成功，直接返回
      if (res.code === 200) return res
      // code 401 表示未登录或 token 失效，清除本地登录态并跳登录页
      if (res.code === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        // 用 window.location 跳转，避免 import router 造成循环依赖
        window.location.href = '/login'
        // 直接 reject，不再走下面的 ElMessage.error，
        // 避免跳转前弹出多余的错误提示
        return Promise.reject(new Error('登录已过期'))
      }
      // 其他业务错误，用消息提示并 reject
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message))
    }
    // 非统一格式的响应（如二进制文件等），直接返回原始数据
    return res
  },
  // 网络/HTTP 错误（状态码非 2xx）
  (error) => {
    // 优先取后端返回的错误信息，否则取 axios 默认错误信息
    const msg = error.response?.data?.message || error.message || '网络错误'
    ElMessage.error(typeof msg === 'string' ? msg : '请求失败')
    return Promise.reject(error)
  },
)

export default request
