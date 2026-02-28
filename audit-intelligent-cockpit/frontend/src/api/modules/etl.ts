import { apiFetchJson } from '../../utils/apiClient'
import type { EtlJobListResponse, EtlStatus } from '../contracts'

export const fetchEtlStatus = (): Promise<EtlStatus> =>
  apiFetchJson('/api/etl/status')

export const fetchEtlJobs = (): Promise<EtlJobListResponse> =>
  apiFetchJson('/api/etl/jobs')

export const runEtlJob = (jobId?: string): Promise<{ status: string; jobId: string }> => {
  if (jobId) {
    return apiFetchJson(`/api/etl/jobs/${encodeURIComponent(jobId)}/run`, { method: 'POST' })
  }
  return apiFetchJson('/api/etl/run', { method: 'POST' })
}
