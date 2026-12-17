export type PersonType = 'PM' | 'PF'

export type PurchaseOrderStatus = 'draft' | 'sent' | 'authorized' | 'cancelled'

export interface Advisor {
  id: number
  name: string
  email: string | null
}

export interface CompanyExecutive {
  id: number
  name: string
  email: string | null
}

export interface CodedCatalogEntry {
  id: number
  code: string
  name: string
}

/** Domicilio fiscal, guardado por partes como en la base de datos. */
export interface Address {
  street: string | null
  streetNumber: string | null
  interior: string | null
  neighborhood: string | null
  postalCode: string | null
  city: string | null
  state: string | null
  country: string | null
}

export interface Supplier {
  id: number
  legalName: string
  taxId: string
  address: Address
  phone: string | null
  email: string | null
  advisor: Advisor | null
  executive: CompanyExecutive | null
}

export interface EndUser {
  id: number
  taxId: string
  fullName: string
  contractNumber: string | null
  personType: PersonType
}

export interface BillingEntity {
  id: number
  legalName: string
  taxId: string
  taxRegime: CodedCatalogEntry
  address: Address
  email: string | null
}

export interface PurchaseOrderItem {
  brand: string
  model: string
  version: string
  modelYear: number
  color: string
  serialNumber: string
  equipment: string
  imageUrl: string
  quantity: number
  unitPrice: string
  lineTotal: string
}

export interface PurchaseOrder {
  id: number
  orderNumber: string
  contractNumber: string | null
  issuedOn: string
  scheduledPaymentDate: string
  status: PurchaseOrderStatus
  endUser: EndUser
  supplier: Supplier
  billingEntity: BillingEntity
  assetType: CodedCatalogEntry
  paymentMethod: CodedCatalogEntry
  paymentTerm: CodedCatalogEntry
  cfdiUsage: CodedCatalogEntry
  items: PurchaseOrderItem[]
  subtotal: string
  discount: string
  total: string
  requestedBy: string
  createdAt: string
}

export interface PurchaseOrderSummary {
  id: number
  orderNumber: string
  issuedOn: string
  endUserName: string
  equipment: string
  total: string
  status: PurchaseOrderStatus
}

export interface PurchaseOrderPage {
  items: PurchaseOrderSummary[]
  totalItems: number
  page: number
  size: number
}

export interface PurchaseOrderItemInput {
  brand: string
  model: string
  version: string
  modelYear: number
  color: string
  serialNumber: string
  equipment: string
  imageUrl: string
  quantity: number
  unitPrice: string
}

export interface PurchaseOrderInput {
  issuedOn?: string
  scheduledPaymentDate: string
  contractNumber?: string | null
  endUserName: string
  endUserTaxId: string
  endUserPersonType: PersonType
  supplierId: number
  billingEntityId: number
  advisorId?: number | null
  executiveId?: number | null
  assetTypeId: number
  paymentMethodId: number
  paymentTermId: number
  cfdiUsageId: number
  discount?: string
  item: PurchaseOrderItemInput
}

export interface PurchaseOrderUpdateInput extends PurchaseOrderInput {
  status: PurchaseOrderStatus
}
