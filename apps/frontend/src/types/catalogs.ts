import type { Address, Advisor, CodedCatalogEntry, CompanyExecutive } from './purchaseOrders'

/** Proveedor del catálogo, con los datos que captura el administrador. */
export interface CatalogSupplier {
  id: number
  legalName: string
  taxId: string
  address: Address
  phone: string | null
  email: string | null
  contractNumber: string | null
  advisor: Advisor | null
  executive: CompanyExecutive | null
}

/** Empresa que factura, con los datos fiscales que captura el administrador. */
export interface CatalogBillingEntity {
  id: number
  legalName: string
  taxId: string
  taxRegime: CodedCatalogEntry
  address: Address
  email: string | null
}

/** Domicilio capturado por el administrador, con sus partes. */
export interface AddressInput {
  street: string
  streetNumber: string
  interior?: string
  neighborhood: string
  postalCode: string
  city: string
  state: string
  country?: string
}

export interface SupplierInput {
  legalName: string
  taxId: string
  address: AddressInput
  phone?: string
  email?: string
  advisorName: string
}

export interface BillingEntityInput {
  legalName: string
  taxId: string
  taxRegimeId: number
  address: AddressInput
  email: string
}

export interface CatalogList<T> {
  items: T[]
}
