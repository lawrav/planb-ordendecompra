import { Link, type LinkProps } from 'react-router-dom'
import type { ButtonSize, ButtonVariant } from '../components/Button'
import styles from '../components/Button.module.css'

const variantClass: Record<ButtonVariant, string> = {
  primary: styles.primary,
  secondary: styles.secondary,
  accent: styles.accent,
  ghost: styles.ghost,
  danger: styles.danger,
}

/** Navigation link that looks like a design-system button. */
export function LinkButton({
  variant = 'secondary',
  size = 'md',
  className,
  ...rest
}: LinkProps & { variant?: ButtonVariant; size?: ButtonSize }) {
  return (
    <Link
      {...rest}
      data-variant={variant}
      data-size={size}
      className={[styles.button, variantClass[variant], className].filter(Boolean).join(' ')}
    />
  )
}
