import { createRouter, createWebHistory } from 'vue-router'
import { apiFetchJson, ensureMockScenario } from '../utils/apiClient'
import DashboardView from '../views/DashboardView.vue'
import LoginView from '../views/login/Login.vue'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView
  },
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: DashboardView,
    meta: { requiresAuth: true, permission: 'dashboard:view' }
  },
  {
    path: '/dashboards',
    name: 'dashboard-manage',
    component: () => import('../views/dashboard/Manage.vue'),
    meta: { requiresAuth: true, permission: 'dashboard:manage' }
  },
  {
    path: '/analysis',
    name: 'analysis',
    component: () => import('../views/ai-analysis/Prediction.vue'),
    meta: { requiresAuth: true, permission: 'data:manage' }
  },
  {
    path: '/data-fusion',
    name: 'data-fusion',
    component: () => import('../views/data-fusion/Overview.vue'),
    meta: { requiresAuth: true, permission: 'data:fusion' }
  },
  {
    path: '/data-models',
    name: 'data-models',
    component: () => import('../views/data-fusion/Model.vue'),
    meta: { requiresAuth: true, permission: 'data:model' }
  },
  {
    path: '/rectification',
    name: 'rectification',
    component: () => import('../views/rectification/Tasks.vue'),
    meta: { requiresAuth: true, permission: 'rectification:manage' }
  },
  {
    path: '/reports',
    name: 'reports',
    component: () => import('../views/reports/AutoReports.vue'),
    meta: { requiresAuth: true, permission: 'report:manage' }
  },
  {
    path: '/integration',
    name: 'integration',
    component: () => import('../views/integration/Index.vue'),
    meta: { requiresAuth: true, permission: 'integration:manage' }
  },
  {
    path: '/warning',
    name: 'warning',
    component: () => import('../views/warning/index.vue'),
    meta: { requiresAuth: true, permission: 'warning:manage' }
  },
  {
    path: '/system/parameters',
    name: 'system-parameters',
    component: () => import('../views/system/Parameters.vue'),
    meta: { requiresAuth: true, permission: 'system:parameters' }
  },
  {
    path: '/system/access',
    name: 'system-access',
    component: () => import('../views/system/AccessControl.vue'),
    meta: { requiresAuth: true, permission: 'system:access' }
  },
  {
    path: '/system/users',
    name: 'system-users',
    component: () => import('../views/system/Users.vue'),
    meta: { requiresAuth: true, permission: 'system:users' }
  },
  {
    path: '/system/roles',
    name: 'system-roles',
    component: () => import('../views/system/Roles.vue'),
    meta: { requiresAuth: true, permission: 'system:roles' }
  },
  {
    path: '/system/permissions',
    name: 'system-permissions',
    component: () => import('../views/system/Permissions.vue'),
    meta: { requiresAuth: true, permission: 'system:permissions' }
  },
  {
    path: '/system/login-logs',
    name: 'system-login-logs',
    component: () => import('../views/system/LoginLogs.vue'),
    meta: { requiresAuth: true, permission: 'system:logs' }
  },
  {
    path: '/system/operation-logs',
    name: 'system-operation-logs',
    component: () => import('../views/system/OperationLogs.vue'),
    meta: { requiresAuth: true, permission: 'system:logs' }
  },
  {
    path: '/system/updates',
    name: 'system-updates',
    component: () => import('../views/system/Updates.vue'),
    meta: { requiresAuth: true, permission: 'system:updates' }
  },
  {
    path: '/system/announcements',
    name: 'system-announcements',
    component: () => import('../views/system/Announcements.vue'),
    meta: { requiresAuth: true, permission: 'system:announcements' }
  },
  {
    path: '/system',
    name: 'system',
    component: () => import('../views/system/Config.vue'),
    meta: { requiresAuth: true, permission: 'system:manage' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to) => {
  const token = localStorage.getItem('accessToken')
  if (to.path === '/login') {
    return token ? '/dashboard' : true
  }
  if (to.meta?.requiresAuth && !token) {
    return '/login'
  }
  let userInfo = localStorage.getItem('userInfo')
  if (token && !userInfo) {
    try {
      ensureMockScenario()
      const payload = await apiFetchJson('/api/auth/me', {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (payload) {
        localStorage.setItem('userInfo', JSON.stringify(payload))
        userInfo = JSON.stringify(payload)
      }
    } catch (error) {
      localStorage.removeItem('accessToken')
      return '/login'
    }
  }
  if (to.meta?.permission && userInfo) {
    const permissions = JSON.parse(userInfo).permissions ?? []
    if (!permissions.includes(to.meta.permission)) {
      return '/dashboard'
    }
  }
  return true
})

export default router
