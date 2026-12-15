import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../lib/auth/AuthContext'

/**
 * Protege una rama del router por permiso: si el usuario no lo tiene, vuelve
 * al inicio. El backend sigue siendo la autoridad; esto solo evita mostrar
 * pantallas a las que el usuario no puede llegar.
 */
export function RequirePermission({ permission }: { permission: string }) {
  const { user } = useAuth()

  if (!user) {
    return <Navigate to="/login" replace />
  }

  const allowed =
    user.permissions.includes('*') || user.permissions.includes(permission)

  if (!allowed) {
    return <Navigate to="/" replace />
  }

  return <Outlet />
}
