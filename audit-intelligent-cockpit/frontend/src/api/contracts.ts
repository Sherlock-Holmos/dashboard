export type DashboardKpi = {
  total: number
  rectified: number
  overdue: number
  onTimeRate: number
}

export type DashboardDepartment = {
  name: string
  rate: number
  overdue: number
  total: number
}

export type DashboardTrend = {
  months: string[]
  actual: number[]
  forecast?: number[]
}

export type DashboardOverview = {
  now?: string
  lastSync?: string
  kpi: DashboardKpi
  departments: DashboardDepartment[]
  trend: DashboardTrend
  issueTypes: string[]
  predictionError?: number
  reportText?: string
}

export type DashboardDetailItem = {
  label: string
  value: number
  ratio?: number
}

export type DashboardDetailResponse = {
  items: DashboardDetailItem[]
}

export type DashboardReport = {
  reportText: string
  predictionError?: number
  now?: string
}

export type WarningSummary = {
  total: number
  critical: number
  pending: number
  resolved: number
}

export type WarningItem = {
  id: string
  dept: string
  title: string
  level: number
  status: 'pending' | 'ack' | 'resolved'
  owner: string
  overdueDays: number
  createdAt?: string
  dueDate?: string
}

export type WarningListResponse = {
  items: WarningItem[]
}

export type RectificationSummary = {
  total: number
  inProgress: number
  overdue: number
  closed: number
}

export type RectificationTask = {
  id: string
  title: string
  dept: string
  owner: string
  dueDate: string
  status: 'in_progress' | 'overdue' | 'closed'
  measure: string
}

export type RectificationListResponse = {
  items: RectificationTask[]
}

export type ReportItem = {
  id: string
  name: string
  period: string
  owner: string
  updatedAt: string
  status: 'ready' | 'pending' | 'processing'
  generatedToday?: boolean
}

export type ReportListResponse = {
  items: ReportItem[]
}

export type SystemConfig = {
  threshold: number
  syncInterval: number
  reportWindow: number
  alertChannels: string[]
}

export type SystemUser = {
  id: string
  name: string
  dept: string
  role: string
  status: 'active' | 'inactive'
}

export type SystemRole = {
  id: string
  name: string
  permissions: string[]
}

export type SystemUsersResponse = {
  items: SystemUser[]
}

export type SystemRolesResponse = {
  items: SystemRole[]
}

export type DataSourceOverview = {
  totalSources: number
  healthySources: number
  warningSources: number
  lastSync: string
}

export type DataSourceItem = {
  id?: string
  name: string
  type: string
  owner: string
  status: string
  quality: number
  rows: number
  lastSync: string
}

export type DataSourceListResponse = {
  items: DataSourceItem[]
}

export type EtlStatus = {
  status: string
  lastRun: string
  nextRun: string
  processed: number
  errors: number
}

export type EtlJob = {
  id: string
  name: string
  status: string
  lastRun: string
  durationMs: number
}

export type EtlJobListResponse = {
  items: EtlJob[]
}
