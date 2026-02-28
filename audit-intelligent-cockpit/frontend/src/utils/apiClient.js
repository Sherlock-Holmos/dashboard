const API_BASE = import.meta.env.VITE_API_BASE_URL ?? ''
const MOCK_ENABLED = import.meta.env.VITE_USE_MOCK === 'true'

const getMockScenario = () => localStorage.getItem('mockScenario') || 'baseline'

const buildHeaders = (options = {}) => {
  const headers = new Headers(options.headers ?? {})
  if (!headers.has('Authorization')) {
    const token = localStorage.getItem('accessToken')
    if (token) {
      headers.set('Authorization', `Bearer ${token}`)
    }
  }
  if (MOCK_ENABLED) {
    headers.set('X-Mock-Scenario', getMockScenario())
    const account = localStorage.getItem('mockAccount')
    if (account) {
      headers.set('X-Mock-Account', account)
    }
  }
  return headers
}

const parseJson = async (response) => {
  const text = await response.text()
  if (!text) return null
  return JSON.parse(text)
}

export const apiFetch = async (path, options = {}) => {
  const headers = buildHeaders(options)
  return fetch(`${API_BASE}${path}`, { ...options, headers })
}

export const apiFetchJson = async (path, options = {}) => {
  const response = await apiFetch(path, options)
  const payload = await parseJson(response)
  if (!response.ok) {
    const message = payload?.message || `Request failed: ${response.status}`
    throw new Error(message)
  }
  if (payload && typeof payload === 'object' && 'success' in payload) {
    if (!payload.success) {
      throw new Error(payload.message || 'Request failed')
    }
    return payload.data
  }
  return payload
}

export const ensureMockScenario = () => {
  if (!localStorage.getItem('mockScenario')) {
    localStorage.setItem('mockScenario', 'baseline')
  }
}
