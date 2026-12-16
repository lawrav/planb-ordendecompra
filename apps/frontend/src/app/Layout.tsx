import { Outlet } from 'react-router-dom'
import { useAuth } from '../lib/auth/AuthContext'
import { Sidebar } from './Sidebar'
import styles from './Layout.module.css'

/**
 * Shell of the application. With an active session it renders the fixed
 * navigation panel on the left and the screen on the right; every screen
 * renders its own top bar and its own content.
 */
export function Layout() {
  const { isAuthenticated } = useAuth()

  if (!isAuthenticated) {
    return (
      <div className={styles.app}>
        <Outlet />
      </div>
    )
  }

  return (
    <div className={styles.shell}>
      <Sidebar />
      <div className={styles.content}>
        <Outlet />
      </div>
    </div>
  )
}
