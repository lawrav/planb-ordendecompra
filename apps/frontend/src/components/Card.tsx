import type { HTMLAttributes, ReactNode } from 'react'
import styles from './Card.module.css'

export type CardVariant = 'elevated' | 'outlined' | 'action' | 'interactive' | 'plain'

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: CardVariant
  children: ReactNode
}

/**
 * Tarjeta del sistema de diseño. La profundidad es plana: capas tonales y
 * contornos de 1px de bajo contraste, sin sombras pesadas.
 */
export function Card({ variant = 'elevated', className, children, ...rest }: CardProps) {
  const variantClass = {
    elevated: styles.elevated,
    outlined: styles.outlined,
    action: styles.action,
    interactive: styles.interactive,
    plain: styles.plain,
  }[variant]

  return (
    <div {...rest} className={[styles.card, variantClass, className].filter(Boolean).join(' ')}>
      {children}
    </div>
  )
}
