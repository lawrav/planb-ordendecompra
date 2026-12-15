import { Link, type LinkProps } from 'react-router-dom'
import type { ButtonSize, ButtonVariant } from '../components/Button'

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
      className={className}
    />
  )
}
