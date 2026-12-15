import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../lib/auth/AuthContext'
import { getAccessibleModules } from './modules'
import {
  ChevronUpDownIcon,
  HomeIcon,
  SignOutIcon,
  UserIcon,
} from './icons'
import logo from '../assets/planb-logo.png'
import styles from './AppBar.module.css'

interface AppBarProps {
  /** Title of the current screen. */
  title: string
  /** Secondary line under the title. */
  subtitle?: string
  /** Controls of the screen (save, emit PDF…). */
  actions?: ReactNode
}

type OpenMenu = 'modules' | 'account' | null

/**
 * Barra superior de la aplicación: marca, título del módulo, menú de módulos,
 * sesión del usuario y acciones de la pantalla.
 */
export function AppBar({ title, subtitle, actions }: AppBarProps) {
  const { user, isAuthenticated, logout } = useAuth()
  const modules = getAccessibleModules(user)
  const [openMenu, setOpenMenu] = useState<OpenMenu>(null)
  const barRef = useRef<HTMLElement>(null)

  // Any click outside the bar closes the open menu.
  useEffect(() => {
    if (!openMenu) return
    function handlePointerDown(event: PointerEvent) {
      if (!barRef.current?.contains(event.target as Node)) setOpenMenu(null)
    }
    document.addEventListener('pointerdown', handlePointerDown)
    return () => document.removeEventListener('pointerdown', handlePointerDown)
  }, [openMenu])

  useEffect(() => {
    if (!openMenu) return
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') setOpenMenu(null)
    }
    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [openMenu])

  if (!isAuthenticated) return null

  return (
    <header className={styles.bar} ref={barRef}>
      <div className={styles.inner}>
        <div className={styles.left}>
          <Link to="/" className={styles.brand} aria-label="Plan b) Arrendadora, ir al inicio">
            <img src={logo} alt="Plan b) Arrendadora" className={styles.logo} height={32} />
          </Link>
          <span className={styles.divider} aria-hidden="true" />

          <div className={styles.titleBlock}>
            <h1 className={styles.title}>{title}</h1>
            {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
            <button
              type="button"
              className={styles.switchButton}
              aria-label="Cambiar de módulo"
              aria-haspopup="menu"
              aria-expanded={openMenu === 'modules'}
              onClick={() => setOpenMenu(openMenu === 'modules' ? null : 'modules')}
            >
              <ChevronUpDownIcon size={16} />
            </button>

            {openMenu === 'modules' && (
              <ul className={styles.menu} aria-label="Módulos">
                <li>
                  <NavLink
                    to="/"
                    end
                    className={({ isActive }) =>
                      [styles.menuItem, isActive ? styles.menuItemActive : '']
                        .filter(Boolean)
                        .join(' ')
                    }
                    onClick={() => setOpenMenu(null)}
                  >
                    <HomeIcon size={16} />
                    Inicio
                  </NavLink>
                </li>
                {modules.map(({ path, title: moduleTitle, icon: ModuleIcon }) => (
                  <li key={path}>
                    <NavLink
                      to={path}
                      end
                      className={({ isActive }) =>
                        [styles.menuItem, isActive ? styles.menuItemActive : '']
                          .filter(Boolean)
                          .join(' ')
                      }
                      onClick={() => setOpenMenu(null)}
                    >
                      <ModuleIcon size={16} />
                      {moduleTitle}
                    </NavLink>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        <div className={styles.right}>
          <div className={styles.account}>
            <button
              type="button"
              className={styles.chip}
              aria-haspopup="menu"
              aria-expanded={openMenu === 'account'}
              onClick={() => setOpenMenu(openMenu === 'account' ? null : 'account')}
            >
              <UserIcon size={16} />
              <span className={styles.chipLabel}>Solicitante: {user?.username}</span>
              <span className={styles.chipChevron} aria-hidden="true">
                <ChevronUpDownIcon size={14} />
              </span>
            </button>

            {openMenu === 'account' && (
              <div className={`${styles.menu} ${styles.menuAccount}`}>
                <p className={styles.menuCaption}>Sesión de {user?.username}</p>
                <button
                  type="button"
                  className={styles.menuItem}
                  onClick={() => {
                    setOpenMenu(null)
                    logout()
                  }}
                >
                  <SignOutIcon size={16} />
                  Cerrar sesión
                </button>
              </div>
            )}
          </div>

          {actions && <div className={styles.actions}>{actions}</div>}
        </div>
      </div>
    </header>
  )
}
