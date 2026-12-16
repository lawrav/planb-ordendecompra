import { useEffect, useState, type ReactNode } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../lib/auth/AuthContext'
import { getAccessibleModules } from './modules'
import { CloseIcon, HomeIcon, MenuIcon, SignOutIcon } from './icons'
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

/**
 * Barra superior de la aplicación: marca, título del módulo y acciones de la
 * pantalla. La navegación vive en el panel lateral que abre el botón de
 * hamburguesa.
 */
export function AppBar({ title, subtitle, actions }: AppBarProps) {
  const { user, isAuthenticated, logout } = useAuth()
  const modules = getAccessibleModules(user)
  const [isMenuOpen, setIsMenuOpen] = useState(false)

  useEffect(() => {
    if (!isMenuOpen) return
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') setIsMenuOpen(false)
    }
    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [isMenuOpen])

  if (!isAuthenticated) return null

  return (
    <>
      <header className={styles.bar}>
        <div className={styles.inner}>
          <div className={styles.left}>
            <button
              type="button"
              className={styles.menuButton}
              aria-label="Abrir el menú"
              aria-haspopup="dialog"
              aria-expanded={isMenuOpen}
              aria-controls="app-menu"
              onClick={() => setIsMenuOpen(true)}
            >
              <MenuIcon size={20} />
            </button>

            <Link to="/" className={styles.brand} aria-label="Plan b) Arrendadora, ir al inicio">
              <img src={logo} alt="Plan b) Arrendadora" className={styles.logo} height={32} />
            </Link>
            <span className={styles.divider} aria-hidden="true" />

            <div className={styles.titleBlock}>
              <h1 className={styles.title}>{title}</h1>
              {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
            </div>
          </div>

          <div className={styles.right}>
            {actions && <div className={styles.actions}>{actions}</div>}
          </div>
        </div>
      </header>

      {isMenuOpen && (
        <div
          className={styles.overlay}
          role="presentation"
          onClick={(event) => {
            if (event.target === event.currentTarget) setIsMenuOpen(false)
          }}
        >
          <nav
            id="app-menu"
            className={styles.drawer}
            role="dialog"
            aria-modal="true"
            aria-label="Menú principal"
          >
            <div className={styles.drawerHeader}>
              <img src={logo} alt="" className={styles.drawerLogo} height={28} />
              <button
                type="button"
                className={styles.drawerClose}
                aria-label="Cerrar el menú"
                onClick={() => setIsMenuOpen(false)}
              >
                <CloseIcon size={18} />
              </button>
            </div>

            <ul className={styles.drawerList}>
              <li>
                <NavLink
                  to="/"
                  end
                  className={({ isActive }) =>
                    [styles.drawerItem, isActive ? styles.drawerItemActive : '']
                      .filter(Boolean)
                      .join(' ')
                  }
                  onClick={() => setIsMenuOpen(false)}
                >
                  <HomeIcon size={18} />
                  Inicio
                </NavLink>
              </li>
              {modules.map(({ path, title: moduleTitle, icon: ModuleIcon }) => (
                <li key={path}>
                  <NavLink
                    to={path}
                    end
                    className={({ isActive }) =>
                      [styles.drawerItem, isActive ? styles.drawerItemActive : '']
                        .filter(Boolean)
                        .join(' ')
                    }
                    onClick={() => setIsMenuOpen(false)}
                  >
                    <ModuleIcon size={18} />
                    {moduleTitle}
                  </NavLink>
                </li>
              ))}
            </ul>

            <div className={styles.drawerFooter}>
              <p className={styles.drawerUser}>Sesión de {user?.username}</p>
              <button
                type="button"
                className={styles.drawerItem}
                onClick={() => {
                  setIsMenuOpen(false)
                  logout()
                }}
              >
                <SignOutIcon size={18} />
                Cerrar sesión
              </button>
            </div>
          </nav>
        </div>
      )}
    </>
  )
}
