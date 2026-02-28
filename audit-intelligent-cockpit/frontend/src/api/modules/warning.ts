import { apiFetchJson } from '../../utils/apiClient'
import type { WarningListResponse, WarningSummary } from '../contracts'

export const fetchWarningSummary = (): Promise<WarningSummary> =>
	apiFetchJson('/api/warning/summary')

export const fetchWarningList = (): Promise<WarningListResponse> =>
	apiFetchJson('/api/warning/list')

export const ackWarning = (id: string): Promise<{ id: string; status: string }> =>
	apiFetchJson('/api/warning/ack', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ id })
	})

export const resolveWarning = (id: string): Promise<{ id: string; status: string }> =>
	apiFetchJson('/api/warning/resolve', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ id })
	})
