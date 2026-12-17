import type { Address } from '../../types/purchaseOrders'

/**
 * Domicilio en una sola línea, como se muestra en los listados y en el detalle
 * de la orden de compra.
 */
export function formatAddress(address: Address | null | undefined): string {
  if (!address) return '—'

  const street = [address.street, address.streetNumber].filter(Boolean).join(' ')
  const locality = [address.postalCode, address.city].filter(Boolean).join(' ')

  const parts = [
    street,
    address.interior,
    address.neighborhood,
    locality,
    address.state,
    address.country,
  ].filter((part): part is string => Boolean(part))

  return parts.length > 0 ? parts.join(', ') : '—'
}
