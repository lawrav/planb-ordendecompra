import { apiFetch } from './client'
import type {
  BillingEntityInput,
  CatalogBillingEntity,
  CatalogList,
  CatalogSupplier,
  SupplierInput,
} from '../../types/catalogs'
import type { CodedCatalogEntry } from '../../types/purchaseOrders'

export function listSuppliers(query?: string): Promise<CatalogList<CatalogSupplier>> {
  const search = query ? `?q=${encodeURIComponent(query)}` : ''
  return apiFetch<CatalogList<CatalogSupplier>>(`/suppliers${search}`)
}

export function createSupplier(input: SupplierInput): Promise<CatalogSupplier> {
  return apiFetch<CatalogSupplier>('/suppliers', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateSupplier(
  supplierId: number,
  input: SupplierInput,
): Promise<CatalogSupplier> {
  return apiFetch<CatalogSupplier>(`/suppliers/${supplierId}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function listBillingEntities(
  query?: string,
): Promise<CatalogList<CatalogBillingEntity>> {
  const search = query ? `?q=${encodeURIComponent(query)}` : ''
  return apiFetch<CatalogList<CatalogBillingEntity>>(`/billing-entities${search}`)
}

export function createBillingEntity(
  input: BillingEntityInput,
): Promise<CatalogBillingEntity> {
  return apiFetch<CatalogBillingEntity>('/billing-entities', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateBillingEntity(
  billingEntityId: number,
  input: BillingEntityInput,
): Promise<CatalogBillingEntity> {
  return apiFetch<CatalogBillingEntity>(`/billing-entities/${billingEntityId}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function listTaxRegimes(): Promise<CatalogList<CodedCatalogEntry>> {
  return apiFetch<CatalogList<CodedCatalogEntry>>('/tax-regimes')
}
