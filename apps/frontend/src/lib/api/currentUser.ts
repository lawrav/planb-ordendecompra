import { apiFetch } from './client'
import type { User } from '../../types/users'

export function getCurrentUser(): Promise<User> {
  return apiFetch<User>('/users/me')
}
