import type { ReactNode } from 'react'
import styles from './Badge.module.css'

export type BadgeTone = 'neutral' | 'success' | 'warning' | 'danger' | 'accent'

interface BadgeProps {
  tone?: BadgeTone
  /** Shows a colored dot instead of the text (badge-dot). */
  dot?: boolean
  children?: ReactNode
}

const toneClass: Record<BadgeTone, string> = {
  neutral: styles.neutral,
  success: styles.success,
  warning: styles.warning,
  danger: styles.danger,
  accent: styles.accent,
}

/** Status pill of the design system. */
export function Badge({ tone = 'neutral', dot = false, children }: BadgeProps) {
  if (dot) {
    return <span className={[styles.badge, styles.dot, toneClass[tone]].join(' ')} />
  }
  return (
    <span className={[styles.badge, toneClass[tone]].join(' ')}>{children}</span>
  )
}
