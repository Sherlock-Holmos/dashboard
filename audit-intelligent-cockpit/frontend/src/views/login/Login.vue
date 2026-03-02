<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiFetchJson, ensureMockScenario } from '../../utils/apiClient'

const router = useRouter()
const activeTab = ref('login')
const loginLoading = ref(false)
const registerLoading = ref(false)
const loginError = ref('')
const registerError = ref('')
const registerSuccess = ref('')
const rememberAccount = ref(true)

const loginForm = reactive({
  username: 'admin',
  password: 'admin123'
})

const registerForm = reactive({
  username: '',
  email: '',
  dept: '',
  password: '',
  confirmPassword: '',
  agree: false
})

const validateRegister = () => {
  if (!registerForm.username.trim()) return '请输入账号'
  if (!registerForm.email.trim()) return '请输入邮箱'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(registerForm.email)) return '邮箱格式不正确'
  if (registerForm.password.length < 6) return '密码至少 6 位'
  if (registerForm.password !== registerForm.confirmPassword) return '两次密码不一致'
  if (!registerForm.agree) return '请勾选并同意服务条款'
  return ''
}

const submitLogin = async () => {
  loginError.value = ''
  loginLoading.value = true
  try {
    ensureMockScenario()
    const payload = await apiFetchJson('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(loginForm)
    })
    localStorage.setItem('accessToken', payload.token)
    if (payload.account) {
      localStorage.setItem('mockAccount', payload.account)
    } else {
      localStorage.setItem('mockAccount', loginForm.username)
    }
    if (rememberAccount.value) {
      localStorage.setItem('rememberedAccount', loginForm.username)
    } else {
      localStorage.removeItem('rememberedAccount')
    }
    const profile = await apiFetchJson('/api/auth/me', {
      headers: { Authorization: `Bearer ${payload.token}` }
    })
    if (profile) {
      localStorage.setItem('userInfo', JSON.stringify(profile))
    }
    router.replace('/dashboard')
  } catch (error) {
    loginError.value = error.message || '登录失败'
  } finally {
    loginLoading.value = false
  }
}

const submitRegister = async () => {
  registerError.value = ''
  registerSuccess.value = ''
  const validation = validateRegister()
  if (validation) {
    registerError.value = validation
    return
  }
  registerLoading.value = true
  try {
    ensureMockScenario()
    await apiFetchJson('/api/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: registerForm.username,
        email: registerForm.email,
        dept: registerForm.dept,
        password: registerForm.password
      })
    })
    registerSuccess.value = '注册成功，请使用新账号登录。'
    loginForm.username = registerForm.username
    activeTab.value = 'login'
  } catch (error) {
    registerError.value = error.message || '注册失败'
  } finally {
    registerLoading.value = false
  }
}

onMounted(() => {
  const remembered = localStorage.getItem('rememberedAccount')
  if (remembered) {
    loginForm.username = remembered
  }
})
</script>

<template>
  <div class="auth-page">
    <div class="auth-shell">
      <section class="auth-brand">
        <div class="brand-card">
          <div class="brand-logo">AI</div>
          <div class="brand-text">
            <h1>审计整改智能驾驶舱</h1>
            <p>面向组织级整改治理的智能洞察中枢</p>
          </div>
        </div>
        <div class="brand-metrics">
          <div class="metric">
            <span class="metric-label">整改可视化</span>
            <span class="metric-value">98% 覆盖率</span>
          </div>
          <div class="metric">
            <span class="metric-label">风险预警</span>
            <span class="metric-value">分钟级触达</span>
          </div>
          <div class="metric">
            <span class="metric-label">AI 预测</span>
            <span class="metric-value">准确率 90%+</span>
          </div>
        </div>
        <ul class="brand-list">
          <li>多角色权限与整改闭环追踪</li>
          <li>趋势、热力、排行多维分析</li>
          <li>支持 Mock 独立演示与真实接入</li>
        </ul>
      </section>

      <section class="auth-panel">
        <div class="panel-header">
          <div>
            <h2>欢迎使用</h2>
            <p>请登录或创建企业账号继续</p>
          </div>
          <el-tag type="warning" effect="light" class="panel-tag">企业级</el-tag>
        </div>

        <el-tabs v-model="activeTab" class="auth-tabs">
          <el-tab-pane label="登录" name="login">
            <el-form :model="loginForm" @submit.prevent="submitLogin" class="auth-form">
              <el-form-item label="账号">
                <el-input v-model="loginForm.username" placeholder="请输入账号" size="large" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input v-model="loginForm.password" placeholder="请输入密码" show-password size="large" />
              </el-form-item>
              <div class="form-row">
                <el-checkbox v-model="rememberAccount">记住账号</el-checkbox>
                <el-link type="primary" :underline="false">忘记密码？</el-link>
              </div>
              <el-alert v-if="loginError" type="error" :closable="false" :title="loginError" />
              <el-button type="primary" :loading="loginLoading" class="primary-button" @click="submitLogin">
                进入驾驶舱
              </el-button>
            </el-form>
          </el-tab-pane>

          <el-tab-pane label="注册" name="register">
            <el-form :model="registerForm" @submit.prevent="submitRegister" class="auth-form">
              <el-form-item label="账号">
                <el-input v-model="registerForm.username" placeholder="输入企业账号" size="large" />
              </el-form-item>
              <el-form-item label="邮箱">
                <el-input v-model="registerForm.email" placeholder="name@company.com" size="large" />
              </el-form-item>
              <el-form-item label="部门">
                <el-input v-model="registerForm.dept" placeholder="如：审计部" size="large" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input v-model="registerForm.password" placeholder="设置登录密码" show-password size="large" />
              </el-form-item>
              <el-form-item label="确认密码">
                <el-input v-model="registerForm.confirmPassword" placeholder="再次输入密码" show-password size="large" />
              </el-form-item>
              <div class="form-row">
                <el-checkbox v-model="registerForm.agree">我已阅读并同意服务条款</el-checkbox>
              </div>
              <el-alert v-if="registerError" type="error" :closable="false" :title="registerError" />
              <el-alert v-if="registerSuccess" type="success" :closable="false" :title="registerSuccess" />
              <el-button type="primary" :loading="registerLoading" class="primary-button" @click="submitRegister">
                创建企业账号
              </el-button>
            </el-form>
          </el-tab-pane>
        </el-tabs>

        <div class="panel-footer">
          登录即代表你同意数据安全与隐私政策。
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0f1318 0%, #1a1d29 50%, #0a0e13 100%);
  background-attachment: fixed;
  padding: 40px 20px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif;
  position: relative;
  overflow: hidden;
}

.auth-page::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(ellipse at top left, rgba(37, 99, 235, 0.15) 0%, transparent 50%),
    radial-gradient(ellipse at bottom right, rgba(99, 102, 241, 0.15) 0%, transparent 50%);
  pointer-events: none;
}

.auth-shell {
  width: min(1100px, 100%);
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 32px;
  background: linear-gradient(145deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(148, 163, 184, 0.1);
  border-radius: 24px;
  padding: 40px;
  box-shadow: 0 24px 72px rgba(0, 0, 0, 0.4),
              inset 0 1px 0 rgba(255, 255, 255, 0.05);
  position: relative;
  z-index: 1;
  overflow: hidden;
}

.auth-shell::after {
  content: '';
  position: absolute;
  top: -150px;
  right: -150px;
  width: 320px;
  height: 320px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(59, 130, 246, 0.15) 0%, transparent 70%);
  pointer-events: none;
}

.auth-brand {
  display: flex;
  flex-direction: column;
  gap: 28px;
  padding: 16px;
  position: relative;
  z-index: 2;
}

.brand-card {
  display: flex;
  align-items: center;
  gap: 18px;
}

.brand-logo {
  width: 64px;
  height: 64px;
  border-radius: 18px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
  box-shadow: 0 12px 28px rgba(59, 130, 246, 0.35),
              inset 0 1px 0 rgba(255, 255, 255, 0.2);
  color: #fff;
  font-size: 24px;
  font-weight: 800;
  letter-spacing: -0.5px;
  position: relative;
  overflow: hidden;
}

.brand-logo::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: linear-gradient(45deg, transparent, rgba(255, 255, 255, 0.15), transparent);
  transform: rotate(45deg);
  animation: shimmer 3s infinite;
}

@keyframes shimmer {
  0%, 100% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
  50% { transform: translateX(100%) translateY(100%) rotate(45deg); }
}

.brand-text h1 {
  margin: 0;
  font-size: 28px;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: 0.5px;
  background: linear-gradient(135deg, #ffffff, #cbd5e1);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.brand-text p {
  margin: 6px 0 0;
  color: #94a3b8;
  font-size: 14px;
  font-weight: 500;
  letter-spacing: 0.3px;
}

.brand-metrics {
  display: grid;
  gap: 14px;
}

.metric {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-radius: 14px;
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.6), rgba(15, 23, 42, 0.8));
  border: 1px solid rgba(148, 163, 184, 0.1);
  color: #f1f5f9;
  font-size: 14px;
  transition: all 0.3s ease;
}

.metric:hover {
  transform: translateX(4px);
  border-color: rgba(59, 130, 246, 0.3);
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
}

.metric-label {
  color: #94a3b8;
  font-weight: 500;
}

.metric-value {
  font-weight: 700;
  color: #60a5fa;
  font-size: 15px;
}

.brand-list {
  margin: 8px 0 0;
  padding-left: 20px;
  color: #cbd5e1;
  line-height: 1.9;
  font-size: 14px;
  font-weight: 500;
}

.brand-list li {
  margin-bottom: 8px;
  position: relative;
}

.brand-list li::marker {
  color: #60a5fa;
}

.auth-panel {
  background: linear-gradient(145deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.9));
  backdrop-filter: blur(10px);
  border: 1px solid rgba(148, 163, 184, 0.15);
  border-radius: 20px;
  padding: 32px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
  position: relative;
  z-index: 2;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.panel-header h2 {
  margin: 0;
  font-size: 24px;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: 0.3px;
}

.panel-header p {
  margin: 6px 0 0;
  color: #94a3b8;
  font-size: 14px;
  font-weight: 500;
}

.panel-tag {
  border-radius: 20px;
  font-weight: 700;
  padding: 6px 14px;
}

.auth-tabs {
  margin-top: 8px;
}

.auth-tabs :deep(.el-tabs__nav-wrap::after) {
  background: rgba(148, 163, 184, 0.2);
}

.auth-tabs :deep(.el-tabs__item) {
  color: #94a3b8;
  font-weight: 600;
  font-size: 15px;
}

.auth-tabs :deep(.el-tabs__item.is-active) {
  color: #ffffff;
}

.auth-tabs :deep(.el-tabs__active-bar) {
  background: linear-gradient(90deg, #3b82f6, #8b5cf6);
  height: 3px;
}

.auth-form {
  margin-top: 16px;
  display: grid;
  gap: 16px;
}

.auth-form :deep(.el-form-item__label) {
  color: #cbd5e1;
  font-weight: 600;
  margin-bottom: 8px;
}

.auth-form :deep(.el-input__wrapper) {
  background: rgba(15, 23, 42, 0.7);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 12px;
  box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.auth-form :deep(.el-input__wrapper:hover) {
  border-color: rgba(59, 130, 246, 0.4);
}

.auth-form :deep(.el-input__wrapper.is-focus) {
  border-color: rgba(59, 130, 246, 0.6);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15), inset 0 2px 6px rgba(0, 0, 0, 0.15);
}

.auth-form :deep(.el-input__inner) {
  color: #f1f5f9;
  font-size: 14px;
}

.auth-form :deep(.el-input__inner::placeholder) {
  color: #64748b;
}

.form-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  font-size: 13px;
}

.form-row :deep(.el-checkbox__label) {
  color: #cbd5e1;
  font-weight: 500;
}

.form-row :deep(.el-link) {
  font-weight: 600;
}

.primary-button {
  width: 100%;
  height: 48px;
  border-radius: 12px;
  font-weight: 700;
  font-size: 15px;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-color: rgba(59, 130, 246, 0.5);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.35);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.primary-button:hover {
  background: linear-gradient(135deg, #2563eb, #1d4ed8);
  transform: translateY(-2px);
  box-shadow: 0 8px 28px rgba(59, 130, 246, 0.45);
}

.primary-button:active {
  transform: translateY(0);
}

.panel-footer {
  color: #94a3b8;
  font-size: 12px;
  text-align: center;
  font-weight: 500;
  letter-spacing: 0.3px;
}

.auth-form :deep(.el-alert) {
  margin-top: 8px;
  border-radius: 10px;
  background: rgba(15, 23, 42, 0.6);
  border-width: 1px;
}

@media (max-width: 900px) {
  .auth-shell {
    grid-template-columns: 1fr;
    padding: 32px 24px;
    gap: 28px;
  }

  .auth-brand {
    order: 2;
  }

  .auth-panel {
    order: 1;
  }
}

@media (max-width: 600px) {
  .auth-page {
    padding: 20px 12px;
  }

  .auth-shell {
    padding: 24px 20px;
  }

  .auth-panel {
    padding: 24px 20px;
  }

  .brand-text h1 {
    font-size: 22px;
  }
  
  .brand-logo {
    width: 56px;
    height: 56px;
    font-size: 20px;
  }
}
</style>
