import { apiFetchJson } from '../../utils/apiClient'
import type { SystemConfig, SystemRolesResponse, SystemUsersResponse } from '../contracts'

export const fetchSystemConfig = (): Promise<SystemConfig> =>
	apiFetchJson('/api/system/config')

export const updateSystemConfig = (payload: SystemConfig): Promise<SystemConfig> =>
	apiFetchJson('/api/system/config', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload)
	})

export const fetchSystemUsers = (): Promise<SystemUsersResponse> =>
	apiFetchJson('/api/system/users')

export const updateSystemUser = (payload: { id: string; role: string; status: string }): Promise<unknown> =>
	apiFetchJson('/api/system/users/update', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload)
	})

export const fetchSystemRoles = (): Promise<SystemRolesResponse> =>
	apiFetchJson('/api/system/roles')
