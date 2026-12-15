export type PersonType = 'PF' | 'PM'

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

export interface Supplier {
  id: number
  legalName: string
  taxId: string
  address: string | null
  phone: string | null
  contractNumber: string | null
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
  address: string | null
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
  taxableAmount: string
  taxAmount: string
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
  orderNumber: string
  issuedOn?: string
  scheduledPaymentDate: string
  status: PurchaseOrderStatus
  endUserId: number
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
