export const getInitialDashboardData = () => ({
  kpi: {
    total: 1280,
    rectified: 1034,
    overdue: 36,
    onTimeRate: 0.84
  },
  departments: [
    { name: '财务部', rate: 0.92, overdue: 6, total: 180 },
    { name: '审计部', rate: 0.88, overdue: 4, total: 160 },
    { name: '工程部', rate: 0.81, overdue: 12, total: 210 },
    { name: '信息部', rate: 0.86, overdue: 7, total: 170 },
    { name: '采购部', rate: 0.79, overdue: 15, total: 230 },
    { name: '行政部', rate: 0.9, overdue: 2, total: 120 }
  ],
  trend: {
    months: ['9月', '10月', '11月', '12月', '1月', '2月'],
    actual: [72, 75, 78, 81, 84, 86]
  },
  issueTypes: ['资金管理', '制度执行', '资产管理', '采购管理', '工程管理', '信息安全']
})
