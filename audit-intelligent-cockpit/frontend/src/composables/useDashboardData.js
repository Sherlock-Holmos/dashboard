import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import {
  fetchDashboardDetail,
  fetchDashboardOverview,
  fetchDashboardReport,
  refreshDashboardOverview
} from '../api'
import { ensureMockScenario } from '../utils/apiClient'

export const useDashboardData = () => {
  const now = ref(new Date())
  const lastSync = ref(new Date())

  const kpi = reactive({ total: 0, rectified: 0, overdue: 0, onTimeRate: 0 })
  const threshold = ref(30)
  const alertEnabled = ref(true)

  const departments = ref([])
  const trend = reactive({ months: [], actual: [], forecast: [] })
  const issueTypes = ref([])

  const predictionError = ref(6.2)
  const detailVisible = ref(false)
  const detailTitle = ref('')
  const detailItems = ref([])
  const reportText = ref('')

  let syncTimer

  const rectifiedRate = computed(() =>
    kpi.total ? ((kpi.rectified / kpi.total) * 100).toFixed(1) : '0.0'
  )
  const overdueRate = computed(() =>
    kpi.total ? ((kpi.overdue / kpi.total) * 100).toFixed(1) : '0.0'
  )
  const weakestDept = computed(() => {
    return [...departments.value].sort((a, b) => a.rate - b.rate)[0]
  })

  const rankingData = computed(() => {
    return [...departments.value].sort((a, b) => b.rate - a.rate)
  })

  const predictedCompletion = computed(() => {
    const last = trend.forecast[trend.forecast.length - 1] ?? trend.actual[trend.actual.length - 1]
    if (typeof last !== 'number') {
      return '0.0'
    }
    return Math.min(99, Math.max(70, last)).toFixed(1)
  })

  const toDate = (value) => (value ? new Date(value) : new Date())

  const applyPayload = (payload) => {
    if (!payload) return
    now.value = toDate(payload.now)
    lastSync.value = toDate(payload.lastSync ?? payload.now)

    Object.assign(kpi, payload.kpi ?? {})
    departments.value = Array.isArray(payload.departments) ? payload.departments : []

    const nextTrend = payload.trend ?? {}
    trend.months = Array.isArray(nextTrend.months) ? nextTrend.months : []
    trend.actual = Array.isArray(nextTrend.actual) ? nextTrend.actual : []
    trend.forecast = Array.isArray(nextTrend.forecast) ? nextTrend.forecast : []

    issueTypes.value = Array.isArray(payload.issueTypes) ? payload.issueTypes : []

    if (typeof payload.predictionError === 'number') {
      predictionError.value = payload.predictionError
    }
    if (typeof payload.reportText === 'string') {
      reportText.value = payload.reportText
    }
  }

  const loadOverview = async () => {
    try {
      const payload = await fetchDashboardOverview()
      applyPayload(payload)
    } catch (error) {
      console.error('Failed to load overview', error)
    }
  }

  const openDetail = async (title) => {
    detailTitle.value = title
    try {
      const payload = await fetchDashboardDetail(title)
      detailItems.value = payload.items ?? []
      detailVisible.value = true
    } catch (error) {
      console.error('Failed to load detail', error)
    }
  }

  const refreshData = async () => {
    try {
      const payload = await refreshDashboardOverview()
      applyPayload(payload)
    } catch (error) {
      console.error('Failed to refresh data', error)
    }
  }

  const generateReport = async () => {
    try {
      const payload = await fetchDashboardReport()
      reportText.value = payload.reportText ?? reportText.value
      if (payload.now) {
        now.value = toDate(payload.now)
      }
      if (typeof payload.predictionError === 'number') {
        predictionError.value = payload.predictionError
      }
    } catch (error) {
      console.error('Failed to generate report', error)
    }
  }

  const startPolling = () => {
    stopPolling()
    syncTimer = window.setInterval(() => {
      refreshData()
    }, 30000)
  }

  const stopPolling = () => {
    if (syncTimer) {
      clearInterval(syncTimer)
      syncTimer = null
    }
  }

  const handleVisibilityChange = () => {
    if (document.hidden) {
      stopPolling()
    } else {
      refreshData()
      startPolling()
    }
  }

  onMounted(async () => {
    ensureMockScenario()
    await Promise.all([loadOverview(), generateReport()])
    startPolling()
    document.addEventListener('visibilitychange', handleVisibilityChange)
  })

  onBeforeUnmount(() => {
    stopPolling()
    document.removeEventListener('visibilitychange', handleVisibilityChange)
  })

  return {
    now,
    lastSync,
    kpi,
    threshold,
    alertEnabled,
    departments,
    trend,
    issueTypes,
    predictionError,
    detailVisible,
    detailTitle,
    detailItems,
    reportText,
    rectifiedRate,
    overdueRate,
    weakestDept,
    rankingData,
    predictedCompletion,
    refreshData,
    generateReport,
    openDetail
  }
}
