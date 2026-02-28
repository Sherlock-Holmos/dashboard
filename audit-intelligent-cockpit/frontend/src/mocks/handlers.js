import { http, HttpResponse } from 'msw'
import { getInitialDashboardData } from '../services/mockDashboardService'

const mockToken = 'mock-token-frontend'
const usersByAccount = {
  admin: {
    id: 'u-001',
    name: '管理员',
    role: 'admin',
    permissions: [
      'dashboard:view',
      'dashboard:manage',
      'data:manage',
      'data:fusion',
      'data:model',
      'rectification:manage',
      'report:manage',
      'integration:manage',
      'warning:manage',
      'system:manage',
      'system:access',
      'system:parameters',
      'system:users',
      'system:roles',
      'system:permissions',
      'system:logs',
      'system:updates',
      'system:announcements'
    ]
  },
  analyst: {
    id: 'u-002',
    name: '数据分析师',
    role: 'analyst',
    permissions: ['dashboard:view', 'dashboard:manage', 'data:manage', 'data:fusion', 'data:model', 'report:manage']
  },
  operator: {
    id: 'u-003',
    name: '预警专员',
    role: 'operator',
    permissions: ['dashboard:view', 'warning:manage', 'rectification:manage', 'system:logs']
  },
  viewer: {
    id: 'u-004',
    name: '访客',
    role: 'viewer',
    permissions: ['dashboard:view']
  }
}

const scenarios = {
  baseline: {
    label: '常规运营',
    kpi: { total: 1280, rectified: 1034, overdue: 36, onTimeRate: 0.84 },
    predictionError: 6.2,
    reportText: '本周期整改完成率保持稳定，工程与采购部门仍需关注超期问题。',
    warningsLevelBoost: 0
  },
  overdue: {
    label: '高压超期',
    kpi: { total: 1360, rectified: 980, overdue: 86, onTimeRate: 0.78 },
    predictionError: 8.4,
    reportText: '超期数量明显上升，建议立即启动跨部门专项治理。',
    warningsLevelBoost: 1
  },
  recovery: {
    label: '修复回暖',
    kpi: { total: 1205, rectified: 1058, overdue: 18, onTimeRate: 0.9 },
    predictionError: 4.9,
    reportText: '整改效率明显提升，风险下降趋势持续向好。',
    warningsLevelBoost: -1
  }
}

const getScenarioId = (request) => request.headers.get('x-mock-scenario') || 'baseline'
const getScenario = (request) => scenarios[getScenarioId(request)] || scenarios.baseline

const buildOverview = (scenario) => {
  const base = getInitialDashboardData()
  const actual = Array.isArray(base.trend?.actual) ? base.trend.actual : []
  const forecast = actual.map((value) => Math.min(99, value + 2))
  return {
    ...base,
    trend: {
      ...base.trend,
      forecast
    },
    now: new Date().toISOString(),
    lastSync: new Date().toISOString(),
    kpi: scenario.kpi,
    predictionError: scenario.predictionError,
    reportText: scenario.reportText
  }
}

const buildDetailItems = (topic) => {
  const titles = ['审计问题', '制度执行', '资产管理', '采购管理', '工程管理', '信息安全']
  const target = topic || titles[0]
  return Array.from({ length: 6 }, (_, index) => ({
    id: `${target}-${index + 1}`,
    dept: ['财务部', '审计部', '工程部', '信息部'][index % 4],
    issue: `${target}整改事项-${index + 1}`,
    status: index % 2 === 0 ? '整改中' : '已完成',
    overdueDays: index % 2 === 0 ? 3 + index : 0,
    owner: ['张伟', '李娜', '王敏', '赵强'][index % 4],
    dueDate: '2026-03-15'
  }))
}

const buildPredictionList = (scenarioId) => {
  const items = [
    { id: 'p-01', dept: '财务部', riskScore: 18, predictedRate: 92, trend: 'up', owner: '李娜' },
    { id: 'p-02', dept: '审计部', riskScore: 22, predictedRate: 89, trend: 'flat', owner: '王敏' },
    { id: 'p-03', dept: '工程部', riskScore: 38, predictedRate: 81, trend: 'down', owner: '赵强' },
    { id: 'p-04', dept: '信息部', riskScore: 28, predictedRate: 86, trend: 'up', owner: '张伟' },
    { id: 'p-05', dept: '采购部', riskScore: 42, predictedRate: 79, trend: 'down', owner: '陈浩' },
    { id: 'p-06', dept: '行政部', riskScore: 16, predictedRate: 93, trend: 'up', owner: '周玲' }
  ]
  if (scenarioId === 'overdue') {
    return items.map((item) => ({
      ...item,
      riskScore: Math.min(95, item.riskScore + 18),
      predictedRate: Math.max(60, item.predictedRate - 8),
      trend: 'down'
    }))
  }
  if (scenarioId === 'recovery') {
    return items.map((item) => ({
      ...item,
      riskScore: Math.max(8, item.riskScore - 10),
      predictedRate: Math.min(98, item.predictedRate + 6),
      trend: 'up'
    }))
  }
  return items
}

const buildWarnings = (scenario) => {
  const base = [
    { id: 'w-001', dept: '工程部', title: '超期整改未闭环', level: 3, status: 'pending', owner: '赵强', overdueDays: 12 },
    { id: 'w-002', dept: '采购部', title: '重复整改项未复核', level: 2, status: 'pending', owner: '陈浩', overdueDays: 6 },
    { id: 'w-003', dept: '财务部', title: '预算执行偏差', level: 2, status: 'ack', owner: '李娜', overdueDays: 2 },
    { id: 'w-004', dept: '信息部', title: '权限清理滞后', level: 1, status: 'resolved', owner: '张伟', overdueDays: 0 }
  ]
  const boost = scenario.warningsLevelBoost
  return base.map((item, index) => ({
    ...item,
    level: Math.min(3, Math.max(1, item.level + boost)),
    overdueDays: Math.max(0, item.overdueDays + boost * 4),
    createdAt: `2026-02-${10 - index} 09:3${index}`,
    dueDate: `2026-02-${16 - index}`
  }))
}

const buildSystemConfig = (scenarioId) => ({
  threshold: scenarioId === 'overdue' ? 25 : scenarioId === 'recovery' ? 45 : 35,
  syncInterval: scenarioId === 'overdue' ? 3 : 5,
  reportWindow: 30,
  alertChannels: ['短信', '企业微信', '邮件']
})

const buildDataSources = (scenarioId) => {
  const base = [
    { id: 'ds-01', name: 'ERP 采购系统', type: '数据库', owner: '李娜', status: 'healthy', quality: 96, rows: 3200 },
    { id: 'ds-02', name: '审计台账', type: '业务系统', owner: '张伟', status: 'healthy', quality: 92, rows: 1800 },
    { id: 'ds-03', name: '工程管理日志', type: '日志', owner: '赵强', status: 'warning', quality: 85, rows: 2600 },
    { id: 'ds-04', name: '外部监管接口', type: 'API', owner: '王敏', status: 'healthy', quality: 94, rows: 1400 },
    { id: 'ds-05', name: '整改文件库', type: '文件', owner: '陈浩', status: 'warning', quality: 81, rows: 980 }
  ]
  if (scenarioId === 'overdue') {
    return base.map((item) => ({
      ...item,
      status: item.status === 'healthy' ? 'warning' : item.status,
      quality: Math.max(72, item.quality - 8)
    }))
  }
  if (scenarioId === 'recovery') {
    return base.map((item) => ({
      ...item,
      status: 'healthy',
      quality: Math.min(98, item.quality + 4)
    }))
  }
  return base
}

const buildDataModels = () => [
  { id: 'dm-01', name: '整改任务事实表', domain: '整改管理', owner: '李娜', updatedAt: '2026-02-09', status: 'ready' },
  { id: 'dm-02', name: '风险预警指标', domain: '预警中心', owner: '赵强', updatedAt: '2026-02-08', status: 'ready' },
  { id: 'dm-03', name: '审计问题维度', domain: '审计分析', owner: '王敏', updatedAt: '2026-02-06', status: 'draft' },
  { id: 'dm-04', name: '部门画像模型', domain: '数据融合', owner: '张伟', updatedAt: '2026-02-05', status: 'draft' }
]

const buildDashboards = () => [
  {
    id: 'db-01',
    name: '整改进度总览',
    category: '整改管理',
    owner: '李娜',
    status: 'published',
    shared: true,
    updatedAt: '2026-02-10 09:10'
  },
  {
    id: 'db-02',
    name: '风险预警驾驶舱',
    category: '风险预警',
    owner: '赵强',
    status: 'published',
    shared: true,
    updatedAt: '2026-02-09 17:40'
  },
  {
    id: 'db-03',
    name: '审计重点指标',
    category: '审计分析',
    owner: '王敏',
    status: 'draft',
    shared: false,
    updatedAt: '2026-02-09 15:20'
  },
  {
    id: 'db-04',
    name: '专项治理进展',
    category: '专项治理',
    owner: '张伟',
    status: 'draft',
    shared: false,
    updatedAt: '2026-02-08 19:05'
  },
  {
    id: 'db-05',
    name: '风险排查跟踪',
    category: '风险预警',
    owner: '赵强',
    status: 'published',
    shared: false,
    updatedAt: '2026-02-08 10:18'
  }
]

const buildRectificationTasks = (scenarioId) => {
  const base = [
    {
      id: 'rt-01',
      title: '采购合同审核不一致',
      dept: '采购部',
      owner: '陈浩',
      dueDate: '2026-02-18',
      status: 'in_progress',
      measure: '补齐审批流程并复核'
    },
    {
      id: 'rt-02',
      title: '工程预算执行偏差',
      dept: '工程部',
      owner: '赵强',
      dueDate: '2026-02-14',
      status: 'overdue',
      measure: '优化预算校验与跟踪'
    },
    {
      id: 'rt-03',
      title: '权限清理未及时更新',
      dept: '信息部',
      owner: '张伟',
      dueDate: '2026-02-20',
      status: 'in_progress',
      measure: '补充权限巡检机制'
    },
    {
      id: 'rt-04',
      title: '费用报销凭证不完整',
      dept: '财务部',
      owner: '李娜',
      dueDate: '2026-02-10',
      status: 'closed',
      measure: '完善凭证校验规则'
    }
  ]
  if (scenarioId === 'overdue') {
    return base.map((item) => ({
      ...item,
      status: item.status === 'closed' ? 'in_progress' : item.status
    }))
  }
  if (scenarioId === 'recovery') {
    return base.map((item) => ({
      ...item,
      status: item.status === 'overdue' ? 'in_progress' : item.status
    }))
  }
  return base
}

const buildRectificationSummary = (items) => {
  const total = items.length
  const inProgress = items.filter((item) => item.status === 'in_progress').length
  const overdue = items.filter((item) => item.status === 'overdue').length
  const closed = items.filter((item) => item.status === 'closed').length
  return { total, inProgress, overdue, closed }
}

const buildReportList = (scenarioId) => {
  const base = [
    {
      id: 'rp-01',
      name: '审计整改周报',
      period: '2026-W06',
      owner: '李娜',
      updatedAt: '2026-02-10 09:20',
      status: 'ready',
      generatedToday: true
    },
    {
      id: 'rp-02',
      name: '高风险事项清单',
      period: '2026-02',
      owner: '赵强',
      updatedAt: '2026-02-09 18:10',
      status: 'ready',
      generatedToday: false
    },
    {
      id: 'rp-03',
      name: '整改绩效月报',
      period: '2026-01',
      owner: '王敏',
      updatedAt: '2026-02-08 10:00',
      status: scenarioId === 'overdue' ? 'pending' : 'processing',
      generatedToday: false
    }
  ]
  return base
}

const buildIntegrationStatus = (scenarioId) => {
  if (scenarioId === 'overdue') {
    return { systems: 6, successRate: 92, latency: 420, lastSync: '2026-02-10 09:12' }
  }
  if (scenarioId === 'recovery') {
    return { systems: 6, successRate: 98, latency: 180, lastSync: '2026-02-10 09:20' }
  }
  return { systems: 6, successRate: 95, latency: 260, lastSync: '2026-02-10 09:16' }
}

const buildIntegrations = (scenarioId) => {
  const base = [
    { id: 'it-01', name: 'ERP 采购系统', type: '数据库', owner: '李娜', status: 'online', lastSync: '2026-02-10 09:10' },
    { id: 'it-02', name: '预算管理系统', type: 'API', owner: '王敏', status: 'online', lastSync: '2026-02-10 09:05' },
    { id: 'it-03', name: '工程管理日志', type: '日志', owner: '赵强', status: 'warning', lastSync: '2026-02-10 08:40' },
    { id: 'it-04', name: '企业微信', type: '消息', owner: '张伟', status: 'online', lastSync: '2026-02-10 09:08' }
  ]
  if (scenarioId === 'overdue') {
    return base.map((item) => ({
      ...item,
      status: item.status === 'online' ? 'warning' : item.status
    }))
  }
  if (scenarioId === 'recovery') {
    return base.map((item) => ({
      ...item,
      status: 'online'
    }))
  }
  return base
}

const buildHooks = () => [
  { id: 'hk-01', channel: '企业微信', endpoint: 'https://qywx.example.com/webhook/xx', status: 'enabled', lastPush: '2026-02-10 09:12' },
  { id: 'hk-02', channel: '短信网关', endpoint: 'https://sms.example.com/hooks/yy', status: 'enabled', lastPush: '2026-02-10 08:55' },
  { id: 'hk-03', channel: '邮件', endpoint: 'smtp://mail.example.com', status: 'disabled', lastPush: '2026-02-09 17:10' }
]

const buildUsers = () => [
  { id: 'u-001', name: '管理员', dept: '审计部', role: 'admin', status: 'active' },
  { id: 'u-002', name: '数据分析师', dept: '数据中心', role: 'analyst', status: 'active' },
  { id: 'u-003', name: '预警专员', dept: '整改办', role: 'operator', status: 'active' },
  { id: 'u-004', name: '访客', dept: '综合部', role: 'viewer', status: 'inactive' }
]

const buildPermissions = () => [
  { module: '仪表盘', code: 'dashboard:view', desc: '查看总览与图表' },
  { module: '仪表板管理', code: 'dashboard:manage', desc: '维护仪表板模板与发布' },
  { module: '权限维护', code: 'system:access', desc: '系统权限管理' },
  { module: '数据融合', code: 'data:fusion', desc: '查看多源数据融合状态' },
  { module: '数据模型', code: 'data:model', desc: '查看数据模型口径' },
  { module: '智能分析', code: 'data:manage', desc: '访问预测与分析功能' },
  { module: '整改管理', code: 'rectification:manage', desc: '管理整改任务与闭环' },
  { module: '自动报告', code: 'report:manage', desc: '生成与导出报告' },
  { module: '系统集成', code: 'integration:manage', desc: '查看系统对接状态' },
  { module: '系统参数', code: 'system:parameters', desc: '维护系统参数' },
  { module: '用户管理', code: 'system:users', desc: '维护账号与角色' },
  { module: '角色管理', code: 'system:roles', desc: '维护角色权限' },
  { module: '权限配置', code: 'system:permissions', desc: '配置权限项' },
  { module: '系统日志', code: 'system:logs', desc: '查看登录与操作日志' },
  { module: '系统更新', code: 'system:updates', desc: '查看更新记录' },
  { module: '公告管理', code: 'system:announcements', desc: '发布公告' }
]

const buildLoginLogs = () => [
  { id: 'll-01', user: '管理员', role: '管理员', ip: '10.2.1.8', time: '2026-02-10 09:01', status: 'success' },
  { id: 'll-02', user: '数据分析师', role: '分析师', ip: '10.2.1.12', time: '2026-02-10 08:52', status: 'success' },
  { id: 'll-03', user: '访客', role: '访客', ip: '10.2.1.20', time: '2026-02-10 08:40', status: 'failed' }
]

const buildOperationLogs = () => [
  { id: 'ol-01', user: '管理员', action: '修改系统参数阈值', resource: '系统参数', time: '2026-02-10 09:12' },
  { id: 'ol-02', user: '预警专员', action: '闭环整改任务 rt-02', resource: '整改管理', time: '2026-02-10 08:56' },
  { id: 'ol-03', user: '分析师', action: '生成报告 rp-01', resource: '自动报告', time: '2026-02-10 08:30' }
]

const buildUpdates = () => [
  { id: 'up-01', version: 'v0.2.0', title: '新增多源数据融合模块', date: '2026-02-10', status: 'done' },
  { id: 'up-02', version: 'v0.2.1', title: '新增整改管理与系统集成', date: '2026-02-12', status: 'planned' }
]

const buildAnnouncements = () => [
  { id: 'an-01', title: '本周审计整改会议通知', publisher: '管理员', time: '2026-02-10 08:40' },
  { id: 'an-02', title: '预警阈值调整说明', publisher: '管理员', time: '2026-02-09 17:20' }
]

const buildRoles = () => [
  {
    id: 'r-admin',
    name: '管理员',
    permissions: [
      'dashboard:view',
      'dashboard:manage',
      'data:manage',
      'data:fusion',
      'data:model',
      'rectification:manage',
      'report:manage',
      'integration:manage',
      'warning:manage',
      'system:manage',
      'system:access',
      'system:parameters',
      'system:users',
      'system:roles',
      'system:permissions',
      'system:logs',
      'system:updates',
      'system:announcements'
    ]
  },
  {
    id: 'r-analyst',
    name: '分析师',
    permissions: ['dashboard:view', 'dashboard:manage', 'data:manage', 'data:fusion', 'data:model', 'report:manage']
  },
  {
    id: 'r-operator',
    name: '预警专员',
    permissions: ['dashboard:view', 'warning:manage', 'rectification:manage', 'system:logs']
  },
  { id: 'r-viewer', name: '访客', permissions: ['dashboard:view'] }
]

export const handlers = [
  http.post('/api/auth/login', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.username) {
      return HttpResponse.json({ success: false, message: '账号不能为空' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { token: mockToken, account: body.username } })
  }),
  http.post('/api/auth/register', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.username || !body?.password || !body?.email) {
      return HttpResponse.json({ success: false, message: '注册信息不完整' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { status: 'ok' } })
  }),
  http.get('/api/auth/me', ({ request }) => {
    const scenarioId = getScenarioId(request)
    const accountHeader = request.headers.get('x-mock-account') || 'admin'
    const user = usersByAccount[accountHeader] || usersByAccount.admin
    return HttpResponse.json({ success: true, data: { ...user, scenario: scenarioId } })
  }),
  http.get('/api/dashboard/overview', ({ request }) => {
    const scenario = getScenario(request)
    return HttpResponse.json({ success: true, data: buildOverview(scenario) })
  }),
  http.get('/api/dashboard/refresh', ({ request }) => {
    const scenario = getScenario(request)
    return HttpResponse.json({ success: true, data: buildOverview(scenario) })
  }),
  http.get('/api/dashboard/detail', ({ request }) => {
    const url = new URL(request.url)
    const topic = url.searchParams.get('topic')
    return HttpResponse.json({ success: true, data: { items: buildDetailItems(topic) } })
  }),
  http.get('/api/dashboard/report', ({ request }) => {
    const scenario = getScenario(request)
    return HttpResponse.json({
      success: true,
      data: {
        reportText: scenario.reportText,
        predictionError: scenario.predictionError,
        now: new Date().toISOString()
      }
    })
  }),
  http.get('/api/dashboards', ({ request }) => {
    const url = new URL(request.url)
    const keyword = url.searchParams.get('keyword')?.trim()
    const status = url.searchParams.get('status')
    const owner = url.searchParams.get('owner')?.trim()
    const category = url.searchParams.get('category')
    let items = buildDashboards()
    if (keyword) {
      items = items.filter((item) => item.name.includes(keyword))
    }
    if (status) {
      items = items.filter((item) => item.status === status)
    }
    if (owner) {
      items = items.filter((item) => item.owner.includes(owner))
    }
    if (category) {
      items = items.filter((item) => item.category === category)
    }
    return HttpResponse.json({ success: true, data: { items } })
  }),
  http.post('/api/dashboards', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.name) {
      return HttpResponse.json({ success: false, message: '名称不能为空' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { id: `db-${Date.now()}` } })
  }),
  http.post('/api/dashboards/share', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.id) {
      return HttpResponse.json({ success: false, message: '缺少仪表板ID' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { shared: true } })
  }),
  http.post('/api/dashboards/publish', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.id || !body?.status) {
      return HttpResponse.json({ success: false, message: '缺少发布信息' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { status: body.status } })
  }),
  http.post('/api/dashboards/copy', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.id) {
      return HttpResponse.json({ success: false, message: '缺少仪表板ID' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { id: `db-copy-${Date.now()}` } })
  }),
  http.post('/api/dashboards/move', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.id || !body?.category) {
      return HttpResponse.json({ success: false, message: '缺少移动信息' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { category: body.category } })
  }),
  http.post('/api/dashboards/rename', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.id || !body?.name) {
      return HttpResponse.json({ success: false, message: '缺少重命名信息' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { name: body.name } })
  }),
  http.post('/api/dashboards/delete', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    if (!body?.id) {
      return HttpResponse.json({ success: false, message: '缺少仪表板ID' }, { status: 400 })
    }
    return HttpResponse.json({ success: true, data: { removed: true } })
  }),
  http.get('/api/ai/summary', ({ request }) => {
    const scenarioId = getScenarioId(request)
    const summary = {
      baseline: { models: 4, accuracy: 89.6, driftIndex: 0.22, lastTrained: '2026-02-08 23:10' },
      overdue: { models: 4, accuracy: 84.2, driftIndex: 0.41, lastTrained: '2026-02-07 21:40' },
      recovery: { models: 4, accuracy: 92.8, driftIndex: 0.15, lastTrained: '2026-02-09 09:20' }
    }
    return HttpResponse.json({ success: true, data: summary[scenarioId] || summary.baseline })
  }),
  http.get('/api/ai/predictions', ({ request }) => {
    const scenarioId = getScenarioId(request)
    const url = new URL(request.url)
    const dept = url.searchParams.get('dept')
    const list = buildPredictionList(scenarioId).filter((item) => (dept ? item.dept === dept : true))
    return HttpResponse.json({ success: true, data: { items: list } })
  }),
  http.post('/api/ai/train', () => {
    return HttpResponse.json({ success: true, data: { status: 'queued' } })
  }),
  http.get('/api/warning/summary', ({ request }) => {
    const scenario = getScenario(request)
    const list = buildWarnings(scenario)
    const critical = list.filter((item) => item.level === 3).length
    const pending = list.filter((item) => item.status === 'pending').length
    return HttpResponse.json({
      success: true,
      data: {
        total: list.length,
        critical,
        pending,
        resolved: list.filter((item) => item.status === 'resolved').length
      }
    })
  }),
  http.get('/api/warning/list', ({ request }) => {
    const scenario = getScenario(request)
    return HttpResponse.json({ success: true, data: { items: buildWarnings(scenario) } })
  }),
  http.post('/api/warning/ack', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    return HttpResponse.json({ success: true, data: { id: body.id, status: 'ack' } })
  }),
  http.post('/api/warning/resolve', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    return HttpResponse.json({ success: true, data: { id: body.id, status: 'resolved' } })
  }),
  http.get('/api/system/config', ({ request }) => {
    const scenarioId = getScenarioId(request)
    return HttpResponse.json({ success: true, data: buildSystemConfig(scenarioId) })
  }),
  http.post('/api/system/config', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    return HttpResponse.json({ success: true, data: body })
  }),
  http.get('/api/system/users', () => {
    return HttpResponse.json({ success: true, data: { items: buildUsers() } })
  }),
  http.get('/api/system/roles', () => {
    return HttpResponse.json({ success: true, data: { items: buildRoles() } })
  }),
  http.post('/api/system/users/update', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    return HttpResponse.json({ success: true, data: body })
  }),
  http.get('/api/system/permissions', () => {
    return HttpResponse.json({ success: true, data: { items: buildPermissions() } })
  }),
  http.get('/api/system/logins', () => {
    return HttpResponse.json({ success: true, data: { items: buildLoginLogs() } })
  }),
  http.get('/api/system/operations', () => {
    return HttpResponse.json({ success: true, data: { items: buildOperationLogs() } })
  }),
  http.get('/api/system/updates', () => {
    return HttpResponse.json({ success: true, data: { items: buildUpdates() } })
  }),
  http.get('/api/system/announcements', () => {
    return HttpResponse.json({ success: true, data: { items: buildAnnouncements() } })
  }),
  http.post('/api/system/announcements', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    return HttpResponse.json({ success: true, data: body })
  }),
  http.get('/api/data-sources/overview', ({ request }) => {
    const scenarioId = getScenarioId(request)
    const sources = buildDataSources(scenarioId)
    const healthySources = sources.filter((item) => item.status === 'healthy').length
    const warningSources = sources.filter((item) => item.status !== 'healthy').length
    return HttpResponse.json({
      success: true,
      data: {
        totalSources: sources.length,
        healthySources,
        warningSources,
        lastSync: '2026-02-10 09:20'
      }
    })
  }),
  http.get('/api/data-sources/list', ({ request }) => {
    const scenarioId = getScenarioId(request)
    const sources = buildDataSources(scenarioId).map((item) => ({
      ...item,
      lastSync: '2026-02-10 09:10'
    }))
    return HttpResponse.json({ success: true, data: { items: sources } })
  }),
  http.get('/api/data-models/list', () => {
    return HttpResponse.json({ success: true, data: { items: buildDataModels() } })
  }),
  http.get('/api/rectification/summary', ({ request }) => {
    const scenarioId = getScenarioId(request)
    const items = buildRectificationTasks(scenarioId)
    return HttpResponse.json({ success: true, data: buildRectificationSummary(items) })
  }),
  http.get('/api/rectification/tasks', ({ request }) => {
    const scenarioId = getScenarioId(request)
    const url = new URL(request.url)
    const status = url.searchParams.get('status')
    const dept = url.searchParams.get('dept')
    let items = buildRectificationTasks(scenarioId)
    if (status) items = items.filter((item) => item.status === status)
    if (dept) items = items.filter((item) => item.dept.includes(dept))
    return HttpResponse.json({ success: true, data: { items } })
  }),
  http.post('/api/rectification/assign', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    return HttpResponse.json({ success: true, data: { id: body.id, owner: body.owner } })
  }),
  http.post('/api/rectification/close', async ({ request }) => {
    const body = await request.json().catch(() => ({}))
    return HttpResponse.json({ success: true, data: { id: body.id, status: 'closed' } })
  }),
  http.get('/api/reports/list', ({ request }) => {
    const scenarioId = getScenarioId(request)
    return HttpResponse.json({ success: true, data: { items: buildReportList(scenarioId) } })
  }),
  http.post('/api/reports/generate', () => {
    return HttpResponse.json({ success: true, data: { status: 'queued' } })
  }),
  http.get('/api/integration/status', ({ request }) => {
    const scenarioId = getScenarioId(request)
    return HttpResponse.json({ success: true, data: buildIntegrationStatus(scenarioId) })
  }),
  http.get('/api/integration/list', ({ request }) => {
    const scenarioId = getScenarioId(request)
    return HttpResponse.json({ success: true, data: { items: buildIntegrations(scenarioId) } })
  }),
  http.get('/api/integration/hooks', () => {
    return HttpResponse.json({ success: true, data: { items: buildHooks() } })
  }),
  http.get('/api/:path*', () => {
    return HttpResponse.json({ success: true, data: {} })
  })
]
