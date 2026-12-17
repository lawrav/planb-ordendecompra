import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../lib/auth/AuthContext'
import { getAccessibleModules } from './modules'
import { HomeIcon, SignOutIcon } from './icons'
import logo from '../assets/planb-logo.png'
import styles from './Sidebar.module.css'

/**
 * Panel lateral fijo con la navegación de la aplicación. Vive en el layout
 * para que permanezca visible en todas las pantallas; al pie se encuentra la
 * opción «Cerrar sesión».
 */
export function Sidebar() {
  const { user, logout } = useAuth()
  const modules = getAccessibleModules(user)

  return (
    <aside className={styles.sidebar}>
      <div className={styles.header}>
        <Link to="/" className={styles.brand} aria-label="Plan b) Arrendadora, ir al inicio">
          <img src={logo} alt="Plan b) Arrendadora" className={styles.logo} height={32} />
        </Link>
      </div>

      <nav className={styles.nav} aria-label="Menú principal">
        <ul className={styles.list}>
          <li>
            <NavLink
              to="/"
              end
              className={({ isActive }) =>
                [styles.item, isActive ? styles.itemActive : ''].filter(Boolean).join(' ')
              }
            >
              <span className={`${styles.icon} ${styles.iconMuted}`}>
                <HomeIcon size={20} />
              </span>
              Inicio
            </NavLink>
          </li>
          {modules.map(({ path, title, icon: ModuleIcon, matchSubpaths }) => (
            <li key={path}>
              <NavLink
                to={path}
                end={!matchSubpaths}
                className={({ isActive }) =>
                  [styles.item, isActive ? styles.itemActive : ''].filter(Boolean).join(' ')
                }
              >
                <span className={styles.icon}>
                  <ModuleIcon size={20} />
                </span>
                {title}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      <div className={styles.footer}>
        <NavLink
          to="/perfil"
          className={({ isActive }) =>
            [styles.user, isActive ? styles.userActive : ''].filter(Boolean).join(' ')
          }
        >
          Sesión de {user?.username}
        </NavLink>
        <button type="button" className={styles.item} onClick={logout}>
          <span className={`${styles.icon} ${styles.iconMuted}`}>
            <SignOutIcon size={20} />
          </span>
          Cerrar sesión
        </button>
      </div>
    </aside>
  )
}
