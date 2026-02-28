import { apiFetchJson } from '../../utils/apiClient'
import type { ReportListResponse } from '../contracts'

export const fetchReportList = (): Promise<ReportListResponse> =>
	apiFetchJson('/api/reports/list')

export const generateReport = (): Promise<{ status: string }> =>
	apiFetchJson('/api/reports/generate', { method: 'POST' })
