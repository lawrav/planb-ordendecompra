import { getToken } from '../auth/tokenStorage'

// API base URL. Defaults to relative (/api): the same origin serves the SPA and
// the API. VITE_API_BASE_URL (e.g. https://my-backend.up.railway.app/api) is used
// when the frontend is deployed separately; it is set at build time, not in .env.local.
const API_BASE_URL: string = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/+$/, '')

export class ApiError extends Error {
  status: number
  title: string
  detail?: string

  constructor(status: number, title: string, detail?: string) {
    super(detail ?? title)
    this.status = status
    this.title = title
    this.detail = detail
  }
}

async function toApiError(response: Response): Promise<ApiError> {
  const problem = await response.json().catch(() => null)
  return new ApiError(
    response.status,
    problem?.title ?? response.statusText,
    problem?.detail,
  )
}

function requestHeaders(init?: RequestInit): HeadersInit {
  const token = getToken()
  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...init?.headers,
  }
}

/**
 * Minimal wrapper over fetch: resolves the /api base, serializes JSON, attaches the
 * bearer token when present, and maps RFC 7807 responses (application/problem+json)
 * to ApiError.
 */
export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: requestHeaders(init),
  })

  if (!response.ok) {
    throw await toApiError(response)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

/**
 * Variant of apiFetch for binary responses (the official PDF): the bearer token
 * is attached and RFC 7807 errors are mapped to ApiError as usual.
 */
export async function apiFetchBlob(path: string, init?: RequestInit): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: requestHeaders(init),
  })

  if (!response.ok) {
    throw await toApiError(response)
  }

  return response.blob()
}
