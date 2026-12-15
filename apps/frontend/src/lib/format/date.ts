const DATE = new Intl.DateTimeFormat('es-MX', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
})

const DATE_TIME = new Intl.DateTimeFormat('es-MX', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

/**
 * Formatea una fecha ISO como `DD/MM/YYYY`.
 * Las fechas sin hora (las de la orden) se interpretan en la zona local: si el
 * navegador las convirtiera a UTC, se mostrarían un día antes.
 */
export function formatDate(value: string): string {
  const dateOnly = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value)
  if (dateOnly) {
    const [, year, month, day] = dateOnly
    return `${day}/${month}/${year}`
  }
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '—'
  return DATE.format(date)
}

/** Formats an ISO date with time as `DD/MM/YYYY HH:MM`. */
export function formatDateTime(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '—'
  return DATE_TIME.format(date)
}

/** Today as `YYYY-MM-DD`, for date input fields. */
export function todayAsInputValue(): string {
  const now = new Date()
  const offset = now.getTimezoneOffset() * 60_000
  return new Date(now.getTime() - offset).toISOString().slice(0, 10)
}
