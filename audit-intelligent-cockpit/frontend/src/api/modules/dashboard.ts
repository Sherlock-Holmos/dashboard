import { apiFetchJson } from '../../utils/apiClient'
import type { DashboardDetailResponse, DashboardOverview, DashboardReport } from '../contracts'

export const fetchDashboardOverview = (): Promise<DashboardOverview> =>
	apiFetchJson('/api/dashboard/overview')

export const refreshDashboardOverview = (): Promise<DashboardOverview> =>
	apiFetchJson('/api/dashboard/refresh')

export const fetchDashboardDetail = (topic: string): Promise<DashboardDetailResponse> =>
	apiFetchJson(`/api/dashboard/detail?topic=${encodeURIComponent(topic)}`)

export const fetchDashboardReport = (): Promise<DashboardReport> =>
	apiFetchJson('/api/dashboard/report')
