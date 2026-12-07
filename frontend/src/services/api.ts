const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export class ApiError extends Error {
  constructor(public readonly status: number, message: string) { super(message); this.name = 'ApiError' }
}

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { ...init, headers: { 'Content-Type': 'application/json', ...init?.headers } })
  } catch {
    throw new ApiError(0, 'The service could not be reached. Check that the API is running.')
  }
  if (!response.ok) {
    let message = 'The request failed. Please try again.'
    try { const payload: unknown = await response.json(); if (typeof payload === 'object' && payload !== null && 'detail' in payload && typeof payload.detail === 'string') message = payload.detail } catch { /* retain safe fallback */ }
    throw new ApiError(response.status, message)
  }
  return response.json() as Promise<T>
}
