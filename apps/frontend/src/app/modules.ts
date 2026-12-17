import type { ComponentType } from 'react'
import type { AuthUser } from '../lib/auth/AuthContext'
import { UsersIcon } from './icons'
import { CatalogsIcon, NewOrderIcon, OrdersHistoryIcon } from './module-icons'

export interface AppModule {
  path: string
  title: string
  description: string
  icon: ComponentType<{ size?: number }>
  requiredRole?: string
  requiredPermission?: string
  /** Keeps the entry active on the paths below the module path. */
  matchSubpaths?: boolean
}

// Register new modules here: the sidebar and the home page both read this list.
export const appModules: AppModule[] = [
  {
    path: '/purchase-orders/nueva',
    title: 'Nueva orden de compra',
    description: 'Captura una orden de compra y emite el PDF oficial.',
    icon: NewOrderIcon,
    requiredPermission: 'purchase_orders:create',
  },
  {
    path: '/purchase-orders',
    title: 'Órdenes de compra',
    description: 'Consulta el historial de órdenes y vuelve a descargar sus PDF.',
    icon: OrdersHistoryIcon,
    requiredPermission: 'purchase_orders:list',
  },
  {
    path: '/catalogs/suppliers',
    title: 'Catálogos',
    description: 'Da de alta y edita proveedores y empresas que facturan.',
    icon: CatalogsIcon,
    requiredPermission: 'catalogs:manage',
    matchSubpaths: true,
  },
  {
    path: '/users',
    title: 'Usuarios',
    description: 'Crea, edita y elimina las cuentas de usuario.',
    icon: UsersIcon,
    requiredRole: 'admin',
  },
]

function hasAccess(user: AuthUser, module: AppModule): boolean {
  if (module.requiredRole && !user.roles.includes(module.requiredRole)) return false
  if (module.requiredPermission) {
    const allowed =
      user.permissions.includes('*') || user.permissions.includes(module.requiredPermission)
    if (!allowed) return false
  }
  return true
}

export function getAccessibleModules(user: AuthUser | null): AppModule[] {
  if (!user) return []
  return appModules.filter((module) => hasAccess(user, module))
}
