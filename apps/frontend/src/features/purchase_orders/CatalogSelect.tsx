import { useEffect, useId, useMemo, useRef, useState } from 'react'
import styles from './CatalogSelect.module.css'

export interface CatalogOption {
  id: number
  label: string
  description?: string
}

interface CatalogSelectProps {
  label: string
  options: CatalogOption[]
  value: number | null
  onChange: (id: number) => void
  required?: boolean
  error?: string
  loading?: boolean
  placeholder?: string
  emptyText?: string
}

/**
 * Selector de catálogo con búsqueda por texto. Los catálogos de la versión 1 se
 * administran en la base de datos, así que el usuario escribe para encontrar la
 * entrada que necesita.
 */
export function CatalogSelect({
  label,
  options,
  value,
  onChange,
  required = false,
  error,
  loading = false,
  placeholder = 'Buscar…',
  emptyText = 'Sin resultados',
}: CatalogSelectProps) {
  const id = useId()
  const listboxId = `${id}-listbox`
  const errorId = `${id}-error`
  const containerRef = useRef<HTMLDivElement>(null)

  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')

  const selected = useMemo(
    () => options.find((option) => option.id === value) ?? null,
    [options, value],
  )

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase()
    if (!needle) return options
    return options.filter(
      (option) =>
        option.label.toLowerCase().includes(needle) ||
        (option.description?.toLowerCase().includes(needle) ?? false),
    )
  }, [options, query])

  // Closes the panel when the user clicks outside the selector.
  useEffect(() => {
    if (!open) return
    function handlePointerDown(event: PointerEvent) {
      if (!containerRef.current?.contains(event.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('pointerdown', handlePointerDown)
    return () => document.removeEventListener('pointerdown', handlePointerDown)
  }, [open])

  function openPanel() {
    setQuery('')
    setOpen(true)
  }

  function selectOption(option: CatalogOption) {
    onChange(option.id)
    setOpen(false)
  }

  const displayValue = open ? query : (selected?.label ?? '')

  return (
    <div className={styles.field} ref={containerRef}>
      <label htmlFor={id} className={styles.label}>
        {label}
        {required && (
          <span className={styles.required} aria-hidden="true">
            *
          </span>
        )}
      </label>

      <input
        id={id}
        type="text"
        role="combobox"
        autoComplete="off"
        aria-expanded={open}
        aria-controls={listboxId}
        aria-autocomplete="list"
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? errorId : undefined}
        className={[styles.input, error ? styles.invalid : ''].filter(Boolean).join(' ')}
        placeholder={placeholder}
        value={displayValue}
        onFocus={openPanel}
        onClick={openPanel}
        onChange={(event) => {
          setQuery(event.target.value)
          setOpen(true)
        }}
        onKeyDown={(event) => {
          if (event.key === 'Escape') setOpen(false)
        }}
      />

      {open && (
        <ul
          id={listboxId}
          role="listbox"
          aria-label={label}
          className={styles.listbox}
        >
          {loading && <li className={styles.empty}>Cargando…</li>}
          {!loading && filtered.length === 0 && (
            <li className={styles.empty}>{emptyText}</li>
          )}
          {!loading &&
            filtered.map((option) => (
              <li key={option.id} role="option" aria-selected={option.id === value}>
                <button
                  type="button"
                  className={[
                    styles.option,
                    option.id === value ? styles.optionSelected : '',
                  ]
                    .filter(Boolean)
                    .join(' ')}
                  onClick={() => selectOption(option)}
                >
                  <span className={styles.optionLabel}>{option.label}</span>
                  {option.description && (
                    <span className={styles.optionDescription}>{option.description}</span>
                  )}
                </button>
              </li>
            ))}
        </ul>
      )}

      {error && (
        <p id={errorId} className={styles.error} role="alert">
          {error}
        </p>
      )}
    </div>
  )
}
