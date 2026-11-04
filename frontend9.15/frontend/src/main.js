/* ============================================================
 * 文件职责：Vue 应用入口
 * 功能说明：
 *   1. 创建 Vue 应用实例
 *   2. 注册 Pinia 状态管理（登录态等全局状态）
 *   3. 注册 Element Plus UI 组件库（中文语言包）
 *   4. 注册 Vue Router 路由
 *   5. 引入全局主题样式
 *   6. 挂载应用到 #app
 * ============================================================ */

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import 'element-plus/dist/index.css'
import './styles/theme.css'
import App from './App.vue'
import router from './router'

// 创建 Vue 应用实例
const app = createApp(App)

// 注册 Pinia 状态管理
app.use(createPinia())

// 注册 Element Plus（中文语言包）
app.use(ElementPlus, { locale: zhCn })

// 注册路由
app.use(router)

// 挂载到 DOM
app.mount('#app')
