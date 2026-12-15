import type { ReactNode } from 'react'
import styles from './SummaryList.module.css'

export interface SummaryItem {
  label: string
  value: ReactNode
  /** Renders the value in the monospaced face (RFC, folios, montos). */
  mono?: boolean
}

interface SummaryListProps {
  items: SummaryItem[]
  /** Number of columns of the grid. */
  columns?: 2 | 3
  className?: string
}

/**
 * Ficha resumen: los datos que el sistema completa solos al elegir un registro
 * de catálogo (RFC, contrato, régimen fiscal, teléfono).
 */
export function SummaryList({ items, columns = 3, className }: SummaryListProps) {
  return (
    <dl
      className={[styles.list, className].filter(Boolean).join(' ')}
      style={{ '--columns': columns } as React.CSSProperties}
    >
      {items.map((item) => (
        <div key={item.label} className={styles.item}>
          <dt className={styles.label}>{item.label}</dt>
          <dd className={[styles.value, item.mono ? styles.mono : ''].filter(Boolean).join(' ')}>
            {item.value}
          </dd>
        </div>
      ))}
    </dl>
  )
}
