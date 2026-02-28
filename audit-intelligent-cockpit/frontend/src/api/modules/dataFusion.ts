import { apiFetchJson } from '../../utils/apiClient'
import type { DataSourceListResponse, DataSourceOverview } from '../contracts'

export const fetchDataSourceOverview = (): Promise<DataSourceOverview> =>
  apiFetchJson('/api/data-sources/overview')

export const fetchDataSourceList = (): Promise<DataSourceListResponse> =>
  apiFetchJson('/api/data-sources/list')
