import { Outlet } from 'react-router-dom'
import styles from './Layout.module.css'

/**
 * Shell of the application. Every screen renders its own top bar and its own
 * content, so the shell only takes care of the vertical rhythm of the page.
 */
export function Layout() {
  return (
    <div className={styles.app}>
      <Outlet />
    </div>
  )
}
