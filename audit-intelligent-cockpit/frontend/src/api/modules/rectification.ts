import { apiFetchJson } from '../../utils/apiClient'
import type { RectificationListResponse, RectificationSummary } from '../contracts'

export const fetchRectificationSummary = (): Promise<RectificationSummary> =>
  apiFetchJson('/api/rectification/summary')

export const fetchRectificationTasks = (params: { status?: string; dept?: string } = {}): Promise<RectificationListResponse> => {
  const query = new URLSearchParams()
  if (params.status) query.set('status', params.status)
  if (params.dept) query.set('dept', params.dept)
  const suffix = query.toString()
  return apiFetchJson(`/api/rectification/tasks${suffix ? `?${suffix}` : ''}`)
}

export const assignRectificationTask = (id: string, owner: string): Promise<{ id: string; owner: string }> =>
  apiFetchJson('/api/rectification/assign', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, owner })
  })

export const closeRectificationTask = (id: string): Promise<{ id: string; status: string }> =>
  apiFetchJson('/api/rectification/close', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id })
  })
