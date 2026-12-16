import type { ReactNode } from 'react'
import { useAuth } from '../lib/auth/AuthContext'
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
 * Barra superior de la aplicación: título del módulo y acciones de la
 * pantalla. La navegación vive en el panel lateral fijo.
 */
export function AppBar({ title, subtitle, actions }: AppBarProps) {
  const { isAuthenticated } = useAuth()

  if (!isAuthenticated) return null

  return (
    <header className={styles.bar}>
      <div className={styles.inner}>
        <div className={styles.titleBlock}>
          <h1 className={styles.title}>{title}</h1>
          {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
        </div>

        <div className={styles.right}>
          {actions && <div className={styles.actions}>{actions}</div>}
        </div>
      </div>
    </header>
  )
}
