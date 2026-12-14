// localStorage-backed access token storage, shared by apiFetch (lib/api/client.ts)
// and AuthContext so both can read/write the same token without a circular import.
const TOKEN_KEY = 'auth_token'

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY)
}
