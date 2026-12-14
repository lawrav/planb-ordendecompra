import { apiFetch } from './client'
import type {
  RoleList,
  TokenResponse,
  User,
  UserCreateInput,
  UserPage,
  UserUpdateInput,
} from '../../types/users'

export function listRoles(): Promise<RoleList> {
  return apiFetch<RoleList>('/roles')
}

export function login(username: string, password: string): Promise<TokenResponse> {
  const body = new URLSearchParams({ grant_type: 'password', username, password })
  return apiFetch<TokenResponse>('/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body,
  })
}

export interface ListUsersParams {
  name?: string
  page?: number
  size?: number
}

export function listUsers(params: ListUsersParams = {}): Promise<UserPage> {
  const query = new URLSearchParams({
    page: String(params.page ?? 1),
    size: String(params.size ?? 20),
  })
  if (params.name) query.set('name', params.name)

  return apiFetch<UserPage>(`/users?${query.toString()}`)
}

export function createUser(input: UserCreateInput): Promise<User> {
  return apiFetch<User>('/users', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateUser(userId: number, input: UserUpdateInput): Promise<User> {
  return apiFetch<User>(`/users/${userId}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function disableUser(userId: number): Promise<void> {
  return apiFetch<void>(`/users/${userId}`, { method: 'DELETE' })
}
