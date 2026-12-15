import { useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../lib/auth/AuthContext'
import { HomeIcon, MenuIcon, SignOutIcon, UserIcon } from './icons'
import { getAccessibleModules } from './modules'
import styles from './Layout.module.css'

const APP_TITLE = 'Plan b) Arrendadora'
const SIDEBAR_ID = 'app-sidebar'
const COLLAPSED_STORAGE_KEY = 'sidebar_collapsed'

export function Layout() {
  const { isAuthenticated, user, logout } = useAuth()
  const modules = getAccessibleModules(user)
  const [isCollapsed, setIsCollapsed] = useState(
    () => localStorage.getItem(COLLAPSED_STORAGE_KEY) === 'true',
  )

  function toggleSidebar() {
    setIsCollapsed((collapsed) => {
      localStorage.setItem(COLLAPSED_STORAGE_KEY, String(!collapsed))
      return !collapsed
    })
  }

  const linkClassName = ({ isActive }: { isActive: boolean }) => (isActive ? styles.active : '')

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        {isAuthenticated && (
          <button
            type="button"
            className={styles.iconButton}
            onClick={toggleSidebar}
            aria-controls={SIDEBAR_ID}
            aria-expanded={!isCollapsed}
            aria-label="Mostrar u ocultar el menú"
          >
            <MenuIcon />
          </button>
        )}
        <NavLink to="/" className={styles.title}>
          {APP_TITLE}
        </NavLink>
      </header>

      <div className={styles.body}>
        {isAuthenticated && (
          <aside
            id={SIDEBAR_ID}
            className={`${styles.sidebar} ${isCollapsed ? styles.collapsed : ''}`}
          >
            <nav className={styles.nav} aria-label="Módulos">
              <NavLink to="/" end className={linkClassName} title="Inicio">
                <HomeIcon />
                <span className={styles.label}>Inicio</span>
              </NavLink>
              {modules.map(({ path, title, icon: ModuleIcon }) => (
                <NavLink key={path} to={path} className={linkClassName} title={title}>
                  <ModuleIcon />
                  <span className={styles.label}>{title}</span>
                </NavLink>
              ))}
            </nav>

            <div className={styles.footer}>
              <p className={styles.user} title={user?.username}>
                <UserIcon />
                <span className={styles.label}>{user?.username}</span>
              </p>
              <button type="button" className={styles.signOut} onClick={logout} title="Cerrar sesión">
                <SignOutIcon />
                <span className={styles.label}>Cerrar sesión</span>
              </button>
            </div>
          </aside>
        )}
        <main className={styles.content}>
          <Outlet />
        </main>
      </div>
    </div>
  )
}
