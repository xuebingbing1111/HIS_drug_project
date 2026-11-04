<!--
  ============================================================
  文件职责：工作台首页（Dashboard）
  功能说明：
    1. 欢迎卡片：展示当前用户、角色、当前日期、欢迎语
    2. 快捷入口卡片：按用户菜单权限显示（药品字典/供应商/库房/用户管理）
    3. 资质预警列表：调用 /v1/suppliers/warning 接口
       - 已过期：红色 alert
       - 临期（60 天内）：橙色 alert
    4. 无权限的模块不显示对应快捷入口
  ============================================================
-->

<template>
  <div class="dashboard">
    <!-- ===== 欢迎卡片 ===== -->
    <div class="his-card welcome-card">
      <div class="welcome-left">
        <div class="welcome-avatar">
          <el-avatar :size="60" style="background: var(--his-primary)">
            {{ avatarChar }}
          </el-avatar>
        </div>
        <div class="welcome-text">
          <h2>{{ greeting }}，{{ auth.user?.real_name || '用户' }} 👋</h2>
          <p class="welcome-sub">
            <el-tag size="small" effect="plain" type="success" style="margin-right: 8px">
              {{ auth.user?.role_name }}
            </el-tag>
            今天是 {{ todayStr }}，祝您工作顺利！
          </p>
        </div>
      </div>
      <div class="welcome-right">
        <div class="date-big">{{ dateDay }}</div>
        <div class="date-sub">{{ dateMonthStr }}</div>
      </div>
    </div>

    <!-- ===== 快捷入口卡片 ===== -->
    <div class="his-card quick-card">
      <div class="his-page-header"><h3>快捷入口</h3></div>
      <div class="quick-grid">
        <!-- 药品字典：有 drug 菜单权限时显示 -->
        <div
          v-if="auth.menus.includes('drug')"
          class="quick-item"
          @click="$router.push('/drugs')"
        >
          <div class="quick-icon drug-icon">💊</div>
          <div class="quick-text">
            <div class="quick-title">药品字典</div>
            <div class="quick-desc">管理药品基本信息</div>
          </div>
          <el-icon class="quick-arrow"><ArrowRight /></el-icon>
        </div>

        <!-- 供应商管理：有 purchase 菜单权限时显示 -->
        <div
          v-if="auth.menus.includes('purchase')"
          class="quick-item"
          @click="$router.push('/suppliers')"
        >
          <div class="quick-icon supplier-icon">🏪</div>
          <div class="quick-text">
            <div class="quick-title">供应商管理</div>
            <div class="quick-desc">维护供应商与资质</div>
          </div>
          <el-icon class="quick-arrow"><ArrowRight /></el-icon>
        </div>

        <!-- 库房档案：有 warehouse 菜单权限时显示 -->
        <div
          v-if="auth.menus.includes('warehouse')"
          class="quick-item"
          @click="$router.push('/warehouses')"
        >
          <div class="quick-icon warehouse-icon">🏬</div>
          <div class="quick-text">
            <div class="quick-title">库房档案</div>
            <div class="quick-desc">管理库房与仓位</div>
          </div>
          <el-icon class="quick-arrow"><ArrowRight /></el-icon>
        </div>

        <!-- 用户管理：有 system 菜单权限时显示 -->
        <div
          v-if="auth.menus.includes('system')"
          class="quick-item"
          @click="$router.push('/users')"
        >
          <div class="quick-icon user-icon">👥</div>
          <div class="quick-text">
            <div class="quick-title">用户管理</div>
            <div class="quick-desc">系统用户与角色</div>
          </div>
          <el-icon class="quick-arrow"><ArrowRight /></el-icon>
        </div>

        <!-- 库存预警：有 inventory 菜单权限时显示 -->
        <div
          v-if="auth.menus.includes('inventory')"
          class="quick-item"
          @click="$router.push('/inventory/alerts')"
        >
          <div class="quick-icon alert-icon">🚨</div>
          <div class="quick-text">
            <div class="quick-title">库存预警</div>
            <div class="quick-desc">六类库存预警仪表盘</div>
          </div>
          <el-icon class="quick-arrow"><ArrowRight /></el-icon>
        </div>
      </div>
    </div>

    <!-- ===== 资质预警列表 ===== -->
    <div class="his-card warning-card">
      <div class="his-page-header">
        <h3>
          资质预警
          <el-tag v-if="warningList.length > 0" type="danger" size="small" effect="dark" style="margin-left: 8px">
            {{ warningList.length }} 条
          </el-tag>
        </h3>
      </div>

      <!-- 加载状态 -->
      <div v-loading="warningLoading">
        <!-- 预警列表：循环展示 alert -->
        <template v-if="warningList.length > 0">
          <el-alert
            v-for="item in warningList"
            :key="`${item.supplier_id}-${item.qual_type}-${item.qual_no}`"
            :title="alertTitle(item)"
            :type="item.expired ? 'error' : 'warning'"
            :description="alertDesc(item)"
            show-icon
            :closable="false"
            style="margin-bottom: 10px"
          />
        </template>
        <!-- 无预警 -->
        <el-empty v-else description="暂无资质预警，所有供应商资质均在有效期内" />
      </div>
    </div>
  </div>
</template>

<script setup>
/* ---------- 依赖导入 ---------- */
import { computed, onMounted, ref } from 'vue'
import { ArrowRight } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'
import request from '../utils/request'

/* ---------- 响应式数据 ---------- */
const auth = useAuthStore()
// 资质预警列表
const warningList = ref([])
// 预警加载状态
const warningLoading = ref(false)

/* ---------- 计算属性 ---------- */
/**
 * 头像显示字符（用户真实姓名第一个字）
 */
const avatarChar = computed(() => (auth.user?.real_name || '?')[0])

/**
 * 欢迎语：根据当前小时返回不同问候
 */
const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '凌晨好'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  if (hour < 22) return '晚上好'
  return '夜深了'
})

/**
 * 今日完整日期字符串（如：2024年1月15日 星期一）
 */
const todayStr = computed(() => {
  const now = new Date()
  const weekdays = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 ${weekdays[now.getDay()]}`
})

/**
 * 日期中的"日"部分（大字号展示）
 */
const dateDay = computed(() => new Date().getDate())

/**
 * 年月字符串（如：2024 年 1 月）
 */
const dateMonthStr = computed(() => {
  const now = new Date()
  return `${now.getFullYear()}年${now.getMonth() + 1}月`
})

/* ---------- 方法 ---------- */
/**
 * 加载资质预警数据
 * 调用 /v1/suppliers/warning 接口获取所有预警资质
 */
async function loadWarnings() {
  warningLoading.value = true
  try {
    const res = await request.get('/v1/suppliers/warning')
    warningList.value = res.data || []
  } catch (e) {
    // 预警接口失败不影响页面其他部分
    console.warn('加载资质预警失败', e)
    warningList.value = []
  } finally {
    warningLoading.value = false
  }
}

/**
 * 生成预警 alert 标题
 * @param {object} item - 预警项数据
 * @returns {string} alert 标题文字
 */
function alertTitle(item) {
  const status = item.expired ? '已过期' : '临期预警'
  return `${item.supplier_name} - ${item.qual_type} ${status}`
}

/**
 * 生成预警 alert 描述
 * @param {object} item - 预警项数据
 * @returns {string} alert 描述文字
 */
function alertDesc(item) {
  const remain = calcRemainDays(item.valid_until)
  const daysText = remain < 0
    ? `已过期 ${Math.abs(remain)} 天`
    : `剩余 ${remain} 天`
  return `证书编号：${item.qual_no} | 有效期至：${item.valid_until} | ${daysText}`
}

/**
 * 计算距离到期日的天数
 * @param {string} validUntil - 有效期至日期
 * @returns {number} 剩余天数（负数表示已过期）
 */
function calcRemainDays(validUntil) {
  if (!validUntil) return 99999
  const now = new Date()
  now.setHours(0, 0, 0, 0)
  const end = new Date(validUntil)
  end.setHours(0, 0, 0, 0)
  return Math.floor((end.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
}

/* ---------- 生命周期 ---------- */
/**
 * 组件挂载时加载资质预警
 */
onMounted(() => {
  loadWarnings()
})
</script>

<style scoped>
/* 工作台整体布局 */
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ---------- 欢迎卡片 ---------- */
.welcome-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #e6f4f1 0%, #ffffff 100%);
}
.welcome-left {
  display: flex;
  align-items: center;
  gap: 18px;
}
.welcome-text h2 {
  margin: 0 0 8px;
  font-size: 22px;
  color: var(--his-text);
}
.welcome-sub {
  margin: 0;
  color: var(--his-text-sub);
  font-size: 14px;
}
.welcome-right {
  text-align: right;
  color: var(--his-text-sub);
}
.date-big {
  font-size: 42px;
  font-weight: 600;
  color: var(--his-primary);
  line-height: 1;
}
.date-sub {
  font-size: 13px;
  margin-top: 4px;
}

/* ---------- 快捷入口卡片 ---------- */
.quick-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 12px;
}
.quick-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  border: 1px solid var(--his-border);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  background: #fff;
}
.quick-item:hover {
  border-color: var(--his-primary);
  box-shadow: 0 2px 12px rgba(14, 126, 106, 0.12);
  transform: translateY(-2px);
}
.quick-icon {
  width: 46px;
  height: 46px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}
.drug-icon { background: #e6f4f1; }
.supplier-icon { background: #fff4e6; }
.warehouse-icon { background: #ecf5ff; }
.user-icon { background: #f0f9eb; }
.alert-icon { background: #fef0f0; }

.quick-text { flex: 1; }
.quick-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--his-text);
  margin-bottom: 2px;
}
.quick-desc {
  font-size: 12px;
  color: var(--his-text-sub);
}
.quick-arrow {
  color: var(--his-text-sub);
  font-size: 16px;
  transition: transform 0.2s;
}
.quick-item:hover .quick-arrow {
  color: var(--his-primary);
  transform: translateX(3px);
}

/* ---------- 预警卡片 ---------- */
.warning-card {
  min-height: 200px;
}
</style>
