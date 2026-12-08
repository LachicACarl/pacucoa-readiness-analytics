let accessToken: string | null = null

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''

export interface UserResponse {
  id: string
  email: string
  full_name: string
  is_active: boolean
  is_superuser: boolean
}

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_at: string
  user: UserResponse
}

export interface MessageResponse {
  message: string
}

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

export function setAccessToken(token: string | null): void {
  accessToken = token
}

export async function apiRequest<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  const headers = new Headers(init?.headers)
  headers.set('Content-Type', 'application/json')

  if (accessToken) {
    headers.set('Authorization', `Bearer ${accessToken}`)
  }

  let response: Response

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers,
    })
  } catch {
    throw new ApiError(
      0,
      'The service could not be reached. Check that the API is running.',
    )
  }

  if (!response.ok) {
    let message = 'The request failed. Please try again.'

    try {
      const payload: unknown = await response.json()

      if (
        typeof payload === 'object' &&
        payload !== null &&
        'detail' in payload &&
        typeof payload.detail === 'string'
      ) {
        message = payload.detail
      }
    } catch {
      // Keep the safe fallback message.
    }

    throw new ApiError(response.status, message)
  }

  return response.json() as Promise<T>
}
