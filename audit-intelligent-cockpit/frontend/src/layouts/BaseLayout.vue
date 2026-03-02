<script setup>

import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { onMounted, onUnmounted } from 'vue'

const route = useRoute()
const router = useRouter()

const isMobile = ref(false)
const sidebarOpen = ref(false)
const sidebarCollapsed = ref(false)

const checkMobile = () => {
  isMobile.value = window.innerWidth <= 768
}

const toggleSidebar = () => {
  sidebarOpen.value = !sidebarOpen.value
}

const toggleCollapse = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

onMounted(() => {
  parseUserInfo()
  const storedCollapsed = localStorage.getItem('sidebarCollapsed')
  if (storedCollapsed !== null) {
    sidebarCollapsed.value = storedCollapsed === 'true'
  }
  checkMobile()
  window.addEventListener('resize', checkMobile)
})
onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})

watch(
  () => sidebarCollapsed.value,
  (value) => {
    localStorage.setItem('sidebarCollapsed', String(value))
  }
)

const parsedUserInfo = ref(null)

const parseUserInfo = () => {
  const raw = localStorage.getItem('userInfo')
  parsedUserInfo.value = raw ? JSON.parse(raw) : null
}

const permissions = computed(() => {
  return parsedUserInfo.value?.permissions ?? []
})

const canAccess = (permission) => permissions.value.includes(permission)
const canAccessAny = (items) => items.some((item) => permissions.value.includes(item))

const userProfile = computed(() => parsedUserInfo.value)

const mockEnabled = import.meta.env.VITE_USE_MOCK === 'true'
const scenarios = [
  { value: 'baseline', label: '常规运营' },
  { value: 'overdue', label: '高压超期' },
  { value: 'recovery', label: '修复回暖' }
]
const currentScenario = ref(localStorage.getItem('mockScenario') || 'baseline')

const roleLabel = computed(() => {
  const role = userProfile.value?.role
  const mapping = {
    admin: '管理员',
    analyst: '分析师',
    operator: '预警专员',
    viewer: '访客'
  }
  return mapping[role] || '用户'
})

const handleSelect = (path) => {
  router.push(path)
}

const handleScenarioChange = (value) => {
  localStorage.setItem('mockScenario', value)
  window.location.reload()
}

const logout = () => {
  localStorage.removeItem('accessToken')
  localStorage.removeItem('userInfo')
  localStorage.removeItem('mockAccount')
  router.replace('/login')
}

</script>

<template>
  <el-container class="page">
    <el-drawer v-if="isMobile" v-model="sidebarOpen" direction="ltr" size="70vw" :with-header="false" class="mobile-drawer">
      <div class="brand">
        <div class="brand-logo">AI</div>
        <div class="brand-text">
          <div class="brand-title">审计整改</div>
          <div class="brand-subtitle">智能驾驶舱</div>
        </div>
      </div>
      <div class="sidebar-content">
        <el-menu class="menu" :default-active="route.path" @select="(p) => { handleSelect(p); sidebarOpen.value = false }">
          <el-menu-item index="/dashboard" :disabled="!canAccess('dashboard:view')">
            <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4.5 4 11h2.5v8H11v-5h2v5h4.5v-8H20z" /></svg></el-icon>
            <span>总览</span>
          </el-menu-item>
          <el-sub-menu index="permission-group" :disabled="!canAccessAny(['system:access','system:permissions'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 4 6v6c0 5 3.5 8.5 8 9 4.5-.5 8-4 8-9V6z" /></svg></el-icon>
              <span>权限维护</span>
            </template>
            <el-menu-item index="/system/access" :disabled="!canAccess('system:access')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统权限管理</span>
            </el-menu-item>
            <el-menu-item index="/system/permissions" :disabled="!canAccess('system:permissions')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>权限配置</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="settings-group" :disabled="!canAccess('system:parameters')">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 3h4l1 3 3 1v4l-3 1-1 3h-4l-1-3-3-1V7l3-1z" /></svg></el-icon>
              <span>参数设置</span>
            </template>
            <el-menu-item index="/system/parameters" :disabled="!canAccess('system:parameters')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统参数</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="system-group" :disabled="!canAccessAny(['system:users','system:roles','system:logs','system:updates','system:announcements'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h7v7H4zm9 0h7v7h-7zM4 13h7v7H4zm9 0h7v7h-7z" /></svg></el-icon>
              <span>系统管理</span>
            </template>
            <el-menu-item index="/system/users" :disabled="!canAccess('system:users')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>用户管理</span>
            </el-menu-item>
            <el-menu-item index="/system/roles" :disabled="!canAccess('system:roles')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>角色管理</span>
            </el-menu-item>
            <el-menu-item index="/system/login-logs" :disabled="!canAccess('system:logs')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>登录日志</span>
            </el-menu-item>
            <el-menu-item index="/system/operation-logs" :disabled="!canAccess('system:logs')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>操作日志</span>
            </el-menu-item>
            <el-menu-item index="/system/updates" :disabled="!canAccess('system:updates')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统更新</span>
            </el-menu-item>
            <el-menu-item index="/system/announcements" :disabled="!canAccess('system:announcements')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>公告管理</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="analysis-group" :disabled="!canAccessAny(['data:fusion','data:model','data:manage','dashboard:manage'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 18h3V9H4zm6 0h3V6h-3zm6 0h3V12h-3z" /></svg></el-icon>
              <span>可视化分析</span>
            </template>
            <el-menu-item index="/data-fusion" :disabled="!canAccess('data:fusion')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>数据融合</span>
            </el-menu-item>
            <el-menu-item index="/data-models" :disabled="!canAccess('data:model')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>数据集</span>
            </el-menu-item>
            <el-menu-item index="/dashboards" :disabled="!canAccess('dashboard:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>仪表板管理</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="chart-group" :disabled="!canAccessAny(['data:manage','warning:manage','rectification:manage','report:manage','integration:manage'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19h14v2H5zM6 10h3v7H6zm5-4h3v11h-3zm5 6h3v5h-3z" /></svg></el-icon>
              <span>图表总览</span>
            </template>
            <el-menu-item index="/analysis" :disabled="!canAccess('data:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>智能分析</span>
            </el-menu-item>
            <el-menu-item index="/warning" :disabled="!canAccess('warning:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>预警中心</span>
            </el-menu-item>
            <el-menu-item index="/rectification" :disabled="!canAccess('rectification:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>整改管理</span>
            </el-menu-item>
            <el-menu-item index="/reports" :disabled="!canAccess('report:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>自动报告</span>
            </el-menu-item>
            <el-menu-item index="/integration" :disabled="!canAccess('integration:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统集成</span>
            </el-menu-item>
          </el-sub-menu>
        </el-menu>
        <div class="sidebar-footer">
          <el-dropdown>
            <span class="user-chip sidebar-user">
              {{ userProfile?.name || '未登录' }} · {{ roleLabel }}
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-drawer>
    <el-aside v-if="!isMobile" :width="sidebarCollapsed ? '78px' : '220px'" class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="brand">
        <div class="brand-logo">AI</div>
        <div class="brand-text">
          <div class="brand-title">审计整改</div>
          <div class="brand-subtitle">智能驾驶舱</div>
        </div>
      </div>
      <button
        type="button"
        class="sidebar-collapse-btn"
        @click="toggleCollapse"
        :aria-label="sidebarCollapsed ? '展开侧边栏' : '折叠侧边栏'"
      >
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6 9 12l6 6" /></svg>
      </button>
      <div class="sidebar-content">
        <el-menu class="menu" :default-active="route.path" :collapse="sidebarCollapsed" :collapse-transition="false" @select="handleSelect">
          <el-menu-item index="/dashboard" :disabled="!canAccess('dashboard:view')">
            <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4.5 4 11h2.5v8H11v-5h2v5h4.5v-8H20z" /></svg></el-icon>
            <span>总览</span>
          </el-menu-item>
          <el-sub-menu index="permission-group" :disabled="!canAccessAny(['system:access','system:permissions'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 4 6v6c0 5 3.5 8.5 8 9 4.5-.5 8-4 8-9V6z" /></svg></el-icon>
              <span>权限维护</span>
            </template>
            <el-menu-item index="/system/access" :disabled="!canAccess('system:access')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统权限管理</span>
            </el-menu-item>
            <el-menu-item index="/system/permissions" :disabled="!canAccess('system:permissions')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>权限配置</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="settings-group" :disabled="!canAccess('system:parameters')">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 3h4l1 3 3 1v4l-3 1-1 3h-4l-1-3-3-1V7l3-1z" /></svg></el-icon>
              <span>参数设置</span>
            </template>
            <el-menu-item index="/system/parameters" :disabled="!canAccess('system:parameters')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统参数</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="system-group" :disabled="!canAccessAny(['system:users','system:roles','system:logs','system:updates','system:announcements'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h7v7H4zm9 0h7v7h-7zM4 13h7v7H4zm9 0h7v7h-7z" /></svg></el-icon>
              <span>系统管理</span>
            </template>
            <el-menu-item index="/system/users" :disabled="!canAccess('system:users')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>用户管理</span>
            </el-menu-item>
            <el-menu-item index="/system/roles" :disabled="!canAccess('system:roles')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>角色管理</span>
            </el-menu-item>
            <el-menu-item index="/system/login-logs" :disabled="!canAccess('system:logs')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>登录日志</span>
            </el-menu-item>
            <el-menu-item index="/system/operation-logs" :disabled="!canAccess('system:logs')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>操作日志</span>
            </el-menu-item>
            <el-menu-item index="/system/updates" :disabled="!canAccess('system:updates')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统更新</span>
            </el-menu-item>
            <el-menu-item index="/system/announcements" :disabled="!canAccess('system:announcements')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>公告管理</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="analysis-group" :disabled="!canAccessAny(['data:fusion','data:model','data:manage','dashboard:manage'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 18h3V9H4zm6 0h3V6h-3zm6 0h3V12h-3z" /></svg></el-icon>
              <span>可视化分析</span>
            </template>
            <el-menu-item index="/data-fusion" :disabled="!canAccess('data:fusion')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>数据融合</span>
            </el-menu-item>
            <el-menu-item index="/data-models" :disabled="!canAccess('data:model')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>数据集</span>
            </el-menu-item>
            <el-menu-item index="/dashboards" :disabled="!canAccess('dashboard:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>仪表板管理</span>
            </el-menu-item>
          </el-sub-menu>
          <el-sub-menu index="chart-group" :disabled="!canAccessAny(['data:manage','warning:manage','rectification:manage','report:manage','integration:manage'])">
            <template #title>
              <el-icon class="menu-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19h14v2H5zM6 10h3v7H6zm5-4h3v11h-3zm5 6h3v5h-3z" /></svg></el-icon>
              <span>图表总览</span>
            </template>
            <el-menu-item index="/analysis" :disabled="!canAccess('data:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>智能分析</span>
            </el-menu-item>
            <el-menu-item index="/warning" :disabled="!canAccess('warning:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>预警中心</span>
            </el-menu-item>
            <el-menu-item index="/rectification" :disabled="!canAccess('rectification:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>整改管理</span>
            </el-menu-item>
            <el-menu-item index="/reports" :disabled="!canAccess('report:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>自动报告</span>
            </el-menu-item>
            <el-menu-item index="/integration" :disabled="!canAccess('integration:manage')">
              <el-icon class="menu-icon menu-sub-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12h10" /></svg></el-icon>
              <span>系统集成</span>
            </el-menu-item>
          </el-sub-menu>
        </el-menu>
        <div class="sidebar-footer">
          <el-dropdown>
            <span class="user-chip sidebar-user">
              {{ userProfile?.name || '未登录' }} · {{ roleLabel }}
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-inner">
          <div class="header-main">
            <div class="header-slot">
              <el-button 
                v-if="isMobile" 
                class="sidebar-toggle" 
                circle 
                size="large" 
                @click="toggleSidebar" 
                style="margin-right:12px; background: rgba(59, 130, 246, 0.15); border-color: rgba(59, 130, 246, 0.3); color: #f1f5f9;"
              >
                <el-icon><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h16"/></svg></el-icon>
              </el-button>
              <slot name="header" />
            </div>
          </div>
          <div class="header-tools">
            <el-tag v-if="mockEnabled" type="warning" class="mock-tag" effect="dark">
              <span style="display: inline-flex; align-items: center; gap: 4px;">
                <svg viewBox="0 0 24 24" style="width: 14px; height: 14px;" fill="currentColor">
                  <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/>
                </svg>
                Mock 模式
              </span>
            </el-tag>
            <el-select
              v-if="mockEnabled"
              v-model="currentScenario"
              size="default"
              class="scenario-select"
              @change="handleScenarioChange"
            >
              <el-option v-for="item in scenarios" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
          </div>
        </div>
      </el-header>
      <el-main class="content">
        <slot />
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.sidebar-toggle {
  transition: all 0.3s ease;
}

.sidebar-toggle:hover {
  transform: scale(1.1);
  background: rgba(59, 130, 246, 0.25) !important;
}

.header-slot {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  flex: 1;
}
</style>
