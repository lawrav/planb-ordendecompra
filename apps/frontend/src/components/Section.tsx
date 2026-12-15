import type { ReactNode } from 'react'
import styles from './Section.module.css'

interface SectionProps {
  /** Heading of the block. */
  title: string
  /** Secondary line under the heading. */
  description?: string
  /** Controls shown at the right of the header (badges, selects, buttons). */
  actions?: ReactNode
  children: ReactNode
  className?: string
}

/**
 * Bloque de contenido del sistema de diseño: encabezado con título, descripción
 * y acciones, y cuerpo. Es la tarjeta base de los formularios de dos columnas.
 */
export function Section({ title, description, actions, children, className }: SectionProps) {
  return (
    <section className={[styles.section, className].filter(Boolean).join(' ')}>
      <header className={styles.header}>
        <div className={styles.heading}>
          <h2 className={styles.title}>{title}</h2>
          {description && <p className={styles.description}>{description}</p>}
        </div>
        {actions && <div className={styles.actions}>{actions}</div>}
      </header>
      <div className={styles.body}>{children}</div>
    </section>
  )
}
