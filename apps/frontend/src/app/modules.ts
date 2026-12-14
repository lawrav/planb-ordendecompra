import type { ComponentType } from 'react'
import type { AuthUser } from '../lib/auth/AuthContext'
import { UsersIcon } from './icons'

export interface AppModule {
  path: string
  title: string
  description: string
  icon: ComponentType
  requiredRole?: string
}

// Register new modules here: the sidebar and the home page both read this list.
export const appModules: AppModule[] = [
  {
    path: '/users',
    title: 'Users',
    description: 'Create, edit and disable user accounts.',
    icon: UsersIcon,
    requiredRole: 'admin',
  },
]

export function getAccessibleModules(user: AuthUser | null): AppModule[] {
  if (!user) return []
  return appModules.filter((module) => !module.requiredRole || user.roles.includes(module.requiredRole))
}
