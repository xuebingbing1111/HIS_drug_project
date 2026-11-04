<!--
  ============================================================
  文件职责：系统登录页
  功能说明：
    1. 渐变医疗蓝绿背景，居中白色卡片
    2. 用户名 + 密码 + 图形验证码 三段式登录表单
    3. 验证码图片点击可刷新
    4. 登录成功后将 token/user 存入 Pinia + localStorage，跳转首页
    5. 登录失败自动刷新验证码并清空验证码输入框
  ============================================================
-->

<template>
  <!-- 登录页背景：渐变 + 居中卡片 -->
  <div class="login-bg">
    <div class="login-card">
      <!-- 品牌标识区 -->
      <div class="login-brand">
        <div class="logo">💊</div>
        <h1>HIS 药品管理系统</h1>
        <p>医院药事管理专业平台</p>
      </div>

      <!-- 登录表单：回车可提交 -->
      <el-form :model="form" size="large" @keyup.enter="handleLogin">
        <!-- 用户名 -->
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" clearable>
            <template #prefix><el-icon><User /></el-icon></template>
          </el-input>
        </el-form-item>

        <!-- 密码 -->
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" show-password>
            <template #prefix><el-icon><Lock /></el-icon></template>
          </el-input>
        </el-form-item>

        <!-- 验证码 + 验证码图片（点击刷新） -->
        <el-form-item>
          <div class="captcha-row">
            <el-input v-model="form.captcha_code" placeholder="验证码" maxlength="4" style="flex:1">
              <template #prefix><el-icon><Key /></el-icon></template>
            </el-input>
            <img :src="captchaImg" class="captcha-img" title="点击刷新" @click="loadCaptcha" />
          </div>
        </el-form-item>

        <!-- 登录按钮 -->
        <el-button type="primary" class="login-btn" :loading="loading" @click="handleLogin">登 录</el-button>
      </el-form>

      <!-- 初始账号提示 -->
<!--      <p class="login-tip">初始账号 admin / Admin@123</p>-->
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Key } from '@element-plus/icons-vue'
import request from '../utils/request'
import { useAuthStore } from '../stores/auth'

// 路由实例
const router = useRouter()
// 认证 store
const auth = useAuthStore()

// 登录表单数据
const form = reactive({ username: '', password: '', captcha_code: '' })
// 验证码 key（后端下发，登录时需回传）
const captchaKey = ref('')
// 验证码图片 base64
const captchaImg = ref('')
// 登录按钮 loading 状态
const loading = ref(false)

/**
 * 加载验证码
 * 调用后端 /v1/auth/captcha 接口，获取验证码 key 和图片 base64
 */
async function loadCaptcha() {
  const res = await request.get('/v1/auth/captcha')
  captchaKey.value = res.data.key
  captchaImg.value = res.data.image
}

/**
 * 处理登录
 * 1. 校验必填项
 * 2. 调用登录接口
 * 3. 成功：保存登录态 + 跳转首页
 * 4. 失败：刷新验证码 + 清空验证码输入
 */
async function handleLogin() {
  // 前端简单校验
  if (!form.username || !form.password || !form.captcha_code) {
    ElMessage.warning('请填写完整登录信息')
    return
  }
  loading.value = true
  try {
    // 调用登录接口：传用户名、密码、验证码 key、验证码值
    const res = await request.post('/v1/auth/login', {
      username: form.username,
      password: form.password,
      captcha_key: captchaKey.value,
      captcha_code: form.captcha_code,
    })
    // 保存登录态（Pinia + localStorage）
    auth.setLogin(res.data.token, res.data.user)
    ElMessage.success('登录成功')
    // 跳转到首页
    router.push('/')
  } catch {
    // 登录失败：刷新验证码 + 清空验证码输入框
    loadCaptcha()
    form.captcha_code = ''
  } finally {
    loading.value = false
  }
}

// 组件挂载时加载验证码
onMounted(loadCaptcha)
</script>

<style scoped>
/* 登录页背景：渐变蓝绿 */
.login-bg {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0b2f2a 0%, #0e7e6a 55%, #13a086 100%);
}

/* 登录卡片 */
.login-card {
  width: 400px;
  padding: 40px 36px 28px;
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 12px 40px rgba(0, 40, 30, 0.35);
}

/* 品牌区 */
.login-brand {
  text-align: center;
  margin-bottom: 26px;
}
.login-brand .logo {
  font-size: 40px;
}
.login-brand h1 {
  font-size: 20px;
  margin: 8px 0 4px;
  color: var(--his-text);
}
.login-brand p {
  color: var(--his-text-sub);
  font-size: 13px;
  margin: 0;
}

/* 验证码行 */
.captcha-row {
  display: flex;
  gap: 10px;
  width: 100%;
}
.captcha-img {
  height: 40px;
  width: 120px;
  border-radius: 6px;
  cursor: pointer;
  border: 1px solid var(--his-border);
}

/* 登录按钮 */
.login-btn {
  width: 100%;
  margin-top: 4px;
}

/* 底部提示 */
.login-tip {
  text-align: center;
  color: var(--his-text-sub);
  font-size: 12px;
  margin-top: 14px;
}
</style>
