import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../lib/auth/AuthContext'

/** Redirects to /login when no user is authenticated. */
export function RequireAuth() {
  const { isAuthenticated } = useAuth()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <Outlet />
}
