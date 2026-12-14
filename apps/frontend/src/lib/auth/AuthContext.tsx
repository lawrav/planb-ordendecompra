import { createContext, useContext, useMemo, useState, type ReactNode } from 'react'
import { login as apiLogin } from '../api/users'
import { decodeJwt, isExpired, type JwtClaims } from './jwt'
import { clearToken, getToken, setToken } from './tokenStorage'

export interface AuthUser {
  userId: number
  username: string
  roles: string[]
  permissions: string[]
}

interface AuthContextValue {
  user: AuthUser | null
  isAuthenticated: boolean
  login: (username: string, password: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

function toAuthUser(claims: JwtClaims): AuthUser {
  return {
    userId: Number(claims.sub),
    username: claims.username,
    roles: claims.roles,
    permissions: claims.permissions,
  }
}

function readStoredUser(): AuthUser | null {
  const token = getToken()
  if (!token) return null
  const claims = decodeJwt(token)
  if (!claims || isExpired(claims)) {
    clearToken()
    return null
  }
  return toAuthUser(claims)
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(() => readStoredUser())

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isAuthenticated: user !== null,
      login: async (username: string, password: string) => {
        const { accessToken } = await apiLogin(username, password)
        setToken(accessToken)
        const claims = decodeJwt(accessToken)
        setUser(claims ? toAuthUser(claims) : null)
      },
      logout: () => {
        clearToken()
        setUser(null)
      },
    }),
    [user],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used within an AuthProvider')
  return context
}
