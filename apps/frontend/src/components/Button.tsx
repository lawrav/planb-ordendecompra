import type { ButtonHTMLAttributes } from 'react'
import styles from './Button.module.css'

export type ButtonVariant = 'primary' | 'secondary' | 'accent' | 'ghost' | 'danger'
export type ButtonSize = 'sm' | 'md'

const variantClass: Record<ButtonVariant, string> = {
  primary: styles.primary,
  secondary: styles.secondary,
  accent: styles.accent,
  ghost: styles.ghost,
  danger: styles.danger,
}

/**
 * Botón del sistema de diseño. El rojo institucional (`accent`) es el tercer
 * nivel de énfasis: se reserva para acciones críticas, no para el botón
 * principal de cada pantalla.
 */
export function Button({
  variant = 'secondary',
  size = 'md',
  className,
  children,
  ...rest
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant
  size?: ButtonSize
}) {
  return (
    <button
      type="button"
      {...rest}
      data-variant={variant}
      data-size={size}
      className={[styles.button, variantClass[variant], className].filter(Boolean).join(' ')}
    >
      {children}
    </button>
  )
}
