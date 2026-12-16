export interface User {
  id: number
  username: string
  fullName: string | null
  email: string | null
  roles: string[]
  isActive: boolean
  createdAt: string
}

export interface UserPage {
  items: User[]
  totalItems: number
  page: number
  size: number
}

export interface UserCreateInput {
  username: string
  fullName?: string
  email?: string
  password: string
  roles: string[]
}

export interface UserUpdateInput {
  fullName?: string
  email?: string
  password?: string
  currentPassword?: string
  roles?: string[]
}

export interface Role {
  name: string
  permissions: string[]
}

export interface RoleList {
  items: Role[]
}

export interface TokenResponse {
  accessToken: string
  tokenType: string
}
