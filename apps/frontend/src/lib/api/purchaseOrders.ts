import { apiFetch, apiFetchBlob } from './client'
import type {
  Advisor,
  BillingEntity,
  CodedCatalogEntry,
  CompanyExecutive,
  EndUser,
  PurchaseOrder,
  PurchaseOrderInput,
  PurchaseOrderPage,
  PurchaseOrderStatus,
  PurchaseOrderUpdateInput,
  Supplier,
} from '../../types/purchaseOrders'

interface CatalogList<T> {
  items: T[]
}

function withQuery(path: string, query?: string): string {
  if (!query) return path
  return `${path}?${new URLSearchParams({ q: query }).toString()}`
}

export function listSuppliers(query?: string): Promise<CatalogList<Supplier>> {
  return apiFetch<CatalogList<Supplier>>(withQuery('/suppliers', query))
}

export function listEndUsers(query?: string): Promise<CatalogList<EndUser>> {
  return apiFetch<CatalogList<EndUser>>(withQuery('/end-users', query))
}

export function listBillingEntities(query?: string): Promise<CatalogList<BillingEntity>> {
  return apiFetch<CatalogList<BillingEntity>>(withQuery('/billing-entities', query))
}

export function listAdvisors(query?: string): Promise<CatalogList<Advisor>> {
  return apiFetch<CatalogList<Advisor>>(withQuery('/advisors', query))
}

export function listCompanyExecutives(query?: string): Promise<CatalogList<CompanyExecutive>> {
  return apiFetch<CatalogList<CompanyExecutive>>(withQuery('/company-executives', query))
}

export function listPaymentMethods(): Promise<CatalogList<CodedCatalogEntry>> {
  return apiFetch<CatalogList<CodedCatalogEntry>>('/payment-methods')
}

export function listPaymentTerms(): Promise<CatalogList<CodedCatalogEntry>> {
  return apiFetch<CatalogList<CodedCatalogEntry>>('/payment-terms')
}

export function listCfdiUsages(): Promise<CatalogList<CodedCatalogEntry>> {
  return apiFetch<CatalogList<CodedCatalogEntry>>('/cfdi-usages')
}

export function listTaxRegimes(): Promise<CatalogList<CodedCatalogEntry>> {
  return apiFetch<CatalogList<CodedCatalogEntry>>('/tax-regimes')
}

export function listAssetTypes(): Promise<CatalogList<CodedCatalogEntry>> {
  return apiFetch<CatalogList<CodedCatalogEntry>>('/asset-types')
}

export interface ListPurchaseOrdersParams {
  q?: string
  status?: PurchaseOrderStatus
  page?: number
  size?: number
}

export function listPurchaseOrders(
  params: ListPurchaseOrdersParams = {},
): Promise<PurchaseOrderPage> {
  const query = new URLSearchParams({
    page: String(params.page ?? 1),
    size: String(params.size ?? 20),
  })
  if (params.q) query.set('q', params.q)
  if (params.status) query.set('status', params.status)

  return apiFetch<PurchaseOrderPage>(`/purchase-orders?${query.toString()}`)
}

export function getPurchaseOrder(purchaseOrderId: number): Promise<PurchaseOrder> {
  return apiFetch<PurchaseOrder>(`/purchase-orders/${purchaseOrderId}`)
}

export function createPurchaseOrder(input: PurchaseOrderInput): Promise<PurchaseOrder> {
  return apiFetch<PurchaseOrder>('/purchase-orders', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updatePurchaseOrder(
  purchaseOrderId: number,
  input: PurchaseOrderUpdateInput,
): Promise<PurchaseOrder> {
  return apiFetch<PurchaseOrder>(`/purchase-orders/${purchaseOrderId}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function deletePurchaseOrder(purchaseOrderId: number): Promise<void> {
  return apiFetch<void>(`/purchase-orders/${purchaseOrderId}`, { method: 'DELETE' })
}

/** Downloads the official PDF of the order; returns the whole document. */
export async function downloadPurchaseOrderPdf(purchaseOrderId: number): Promise<Blob> {
  return apiFetchBlob(`/purchase-orders/${purchaseOrderId}/pdf`)
}
