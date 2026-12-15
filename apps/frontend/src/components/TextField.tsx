import { useId, type InputHTMLAttributes, type ReactNode } from 'react'
import styles from './TextField.module.css'

interface TextFieldProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'id'> {
  label: string
  hint?: string
  error?: string
  required?: boolean
  /** Marks required fields with the institutional red. */
  requiredMark?: boolean
  /** Renders the value in the monospaced face (folios, RFC, montos). */
  mono?: boolean
  /** Decorative icon placed at the start of the control. */
  leadingIcon?: ReactNode
  children?: ReactNode
}

/**
 * Campo de texto del sistema de diseño: etiqueta, control, ayuda y error.
 * El asterisco rojo marca la obligatoriedad (tercer nivel de énfasis).
 */
export function TextField({
  label,
  hint,
  error,
  required = false,
  requiredMark = true,
  mono = false,
  leadingIcon,
  className,
  ...rest
}: TextFieldProps) {
  const id = useId()
  const hintId = `${id}-hint`
  const errorId = `${id}-error`

  return (
    <div className={[styles.field, className].filter(Boolean).join(' ')}>
      <label htmlFor={id} className={styles.label}>
        {label}
        {required && requiredMark && (
          <span className={styles.required} aria-hidden="true">
            *
          </span>
        )}
      </label>
      <div className={[styles.control, leadingIcon ? styles.withIcon : ''].filter(Boolean).join(' ')}>
        {leadingIcon && <span className={styles.icon}>{leadingIcon}</span>}
        <input
          {...rest}
          id={id}
          required={required}
          className={[styles.input, mono ? styles.mono : ''].filter(Boolean).join(' ')}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? errorId : hint ? hintId : undefined}
        />
      </div>
      {error ? (
        <p id={errorId} className={styles.error} role="alert">
          {error}
        </p>
      ) : hint ? (
        <p id={hintId} className={styles.hint}>
          {hint}
        </p>
      ) : null}
    </div>
  )
}
