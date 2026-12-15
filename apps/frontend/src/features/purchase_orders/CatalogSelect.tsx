import { useEffect, useId, useMemo, useRef, useState } from 'react'
import { ChevronUpDownIcon, SearchIcon } from '../../app/icons'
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
  className?: string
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
  className,
}: CatalogSelectProps) {
  const id = useId()
  const listboxId = `${id}-listbox`
  const errorId = `${id}-error`
  const containerRef = useRef<HTMLDivElement>(null)

  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [activeIndex, setActiveIndex] = useState(0)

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
    setActiveIndex(0)
    setOpen(true)
  }

  function selectOption(option: CatalogOption) {
    onChange(option.id)
    setOpen(false)
  }

  function handleKeyDown(event: React.KeyboardEvent<HTMLInputElement>) {
    if (event.key === 'Escape') {
      setOpen(false)
      return
    }

    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault()
      if (!open) {
        openPanel()
        return
      }
      const step = event.key === 'ArrowDown' ? 1 : -1
      setActiveIndex((index) => {
        const next = index + step
        if (next < 0) return filtered.length - 1
        if (next > filtered.length - 1) return 0
        return next
      })
      return
    }

    if (event.key === 'Enter') {
      if (!open) return
      const option = filtered[activeIndex]
      if (!option) return
      event.preventDefault()
      selectOption(option)
    }
  }

  const displayValue = open ? query : (selected?.label ?? '')
  const activeOption = open ? filtered[activeIndex] : undefined

  return (
    <div className={[styles.field, className].filter(Boolean).join(' ')} ref={containerRef}>
      <label htmlFor={id} className={styles.label}>
        {label}
        {required && (
          <span className={styles.required} aria-hidden="true">
            *
          </span>
        )}
      </label>

      <div className={styles.control}>
        <span className={styles.leading} aria-hidden="true">
          <SearchIcon size={16} />
        </span>
        <input
          id={id}
          type="text"
          role="combobox"
          autoComplete="off"
          spellCheck={false}
          aria-expanded={open}
          aria-controls={listboxId}
          aria-autocomplete="list"
          aria-activedescendant={
            activeOption ? `${id}-option-${activeOption.id}` : undefined
          }
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? errorId : undefined}
          className={[styles.input, error ? styles.invalid : ''].filter(Boolean).join(' ')}
          placeholder={placeholder}
          value={displayValue}
          onFocus={openPanel}
          onClick={openPanel}
          onChange={(event) => {
            setQuery(event.target.value)
            setActiveIndex(0)
            setOpen(true)
          }}
          onKeyDown={handleKeyDown}
        />
        <span className={styles.trailing} aria-hidden="true">
          <ChevronUpDownIcon size={16} />
        </span>
      </div>

      {open && (
        <ul id={listboxId} role="listbox" aria-label={label} className={styles.listbox}>
          {loading && <li className={styles.empty}>Cargando…</li>}
          {!loading && filtered.length === 0 && (
            <li className={styles.empty}>{emptyText}</li>
          )}
          {!loading &&
            filtered.map((option, index) => (
              <li
                key={option.id}
                id={`${id}-option-${option.id}`}
                role="option"
                aria-selected={option.id === value}
                className={[
                  styles.option,
                  index === activeIndex ? styles.optionActive : '',
                  option.id === value ? styles.optionSelected : '',
                ]
                  .filter(Boolean)
                  .join(' ')}
                onMouseEnter={() => setActiveIndex(index)}
                onMouseDown={(event) => {
                  event.preventDefault()
                  selectOption(option)
                }}
              >
                <span className={styles.optionLabel}>{option.label}</span>
                {option.description && (
                  <span className={styles.optionDescription}>{option.description}</span>
                )}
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
