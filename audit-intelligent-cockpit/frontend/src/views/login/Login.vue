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
  background: radial-gradient(circle at 15% 20%, #e1f0ff 0%, #f7f6fb 45%, #eff2f9 100%);
  padding: 40px 20px;
  font-family: 'Source Han Sans SC', 'Microsoft YaHei', sans-serif;
}

.auth-shell {
  width: min(1080px, 100%);
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 24px;
  background: #ffffff;
  border-radius: 24px;
  padding: 32px;
  box-shadow: 0 24px 60px rgba(15, 23, 42, 0.14);
  position: relative;
  overflow: hidden;
}

.auth-shell::before {
  content: '';
  position: absolute;
  top: -120px;
  right: -120px;
  width: 260px;
  height: 260px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.25), rgba(14, 116, 144, 0.05));
}

.auth-brand {
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding: 12px;
}

.brand-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.brand-logo {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #2563eb, #38bdf8);
  color: #fff;
  font-size: 20px;
  font-weight: 700;
}

.brand-text h1 {
  margin: 0;
  font-size: 26px;
  color: #0f172a;
}

.brand-text p {
  margin: 6px 0 0;
  color: #64748b;
  font-size: 14px;
}

.brand-metrics {
  display: grid;
  gap: 12px;
}

.metric {
  display: flex;
  justify-content: space-between;
  padding: 12px 16px;
  border-radius: 14px;
  background: #f8fafc;
  color: #0f172a;
  font-size: 14px;
}

.metric-label {
  color: #64748b;
}

.metric-value {
  font-weight: 600;
}

.brand-list {
  margin: 0;
  padding-left: 18px;
  color: #475569;
  line-height: 1.8;
  font-size: 14px;
}

.auth-panel {
  background: #f8fafc;
  border-radius: 18px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.panel-header h2 {
  margin: 0;
  font-size: 22px;
  color: #0f172a;
}

.panel-header p {
  margin: 6px 0 0;
  color: #64748b;
  font-size: 13px;
}

.panel-tag {
  border-radius: 999px;
}

.auth-tabs {
  margin-top: 4px;
}

.auth-form {
  margin-top: 12px;
  display: grid;
  gap: 12px;
}

.form-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  color: #64748b;
}

.primary-button {
  width: 100%;
  height: 44px;
  border-radius: 12px;
  font-weight: 600;
}

.panel-footer {
  color: #94a3b8;
  font-size: 12px;
  text-align: center;
}

@media (max-width: 900px) {
  .auth-shell {
    grid-template-columns: 1fr;
    padding: 24px;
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

  .auth-panel {
    padding: 20px;
  }

  .brand-text h1 {
    font-size: 22px;
  }
}
</style>
