import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Badge } from '../../components/Badge'
import { Button } from '../../components/Button'
import { Card } from '../../components/Card'
import { Select } from '../../components/Select'
import { TextField } from '../../components/TextField'
import {
  createPurchaseOrder,
  listAdvisors,
  listAssetTypes,
  listBillingEntities,
  listCfdiUsages,
  listCompanyExecutives,
  listEndUsers,
  listPaymentMethods,
  listPaymentTerms,
  listSuppliers,
} from '../../lib/api/purchaseOrders'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { formatAmount } from '../../lib/format/currency'
import { todayAsInputValue } from '../../lib/format/date'
import type { PurchaseOrderInput, PurchaseOrderStatus } from '../../types/purchaseOrders'
import { CatalogSelect, type CatalogOption } from './CatalogSelect'
import styles from './PurchaseOrderFormPage.module.css'
import {
  BRAND_MAX_LENGTH,
  COLOR_MAX_LENGTH,
  DISCOUNT_HINT,
  EQUIPMENT_MAX_LENGTH,
  IMAGE_URL_HINT,
  IMAGE_URL_MAX_LENGTH,
  IVA_RATE,
  MODEL_MAX_LENGTH,
  MODEL_YEAR_HINT,
  ORDER_NUMBER_HINT,
  ORDER_NUMBER_MAX_LENGTH,
  SERIAL_NUMBER_MAX_LENGTH,
  UNIT_PRICE_HINT,
  VERSION_MAX_LENGTH,
  maximumModelYear,
  minimumModelYear,
} from './validation'

const STATUS_OPTIONS: { value: PurchaseOrderStatus; label: string }[] = [
  { value: 'draft', label: 'Borrador' },
  { value: 'sent', label: 'Enviada' },
  { value: 'authorized', label: 'Autorizada' },
  { value: 'cancelled', label: 'Cancelada' },
]

const STATUS_TONE: Record<PurchaseOrderStatus, 'neutral' | 'success' | 'accent' | 'danger'> = {
  draft: 'neutral',
  sent: 'accent',
  authorized: 'success',
  cancelled: 'danger',
}

export function PurchaseOrderFormPage() {
  const navigate = useNavigate()

  const [orderNumber, setOrderNumber] = useState('')
  const [issuedOn, setIssuedOn] = useState(todayAsInputValue())
  const [scheduledPaymentDate, setScheduledPaymentDate] = useState('')
  const [status, setStatus] = useState<PurchaseOrderStatus>('draft')
  const [endUserId, setEndUserId] = useState<number | null>(null)
  const [supplierId, setSupplierId] = useState<number | null>(null)
  const [billingEntityId, setBillingEntityId] = useState<number | null>(null)
  const [advisorId, setAdvisorId] = useState<number | null>(null)
  const [executiveId, setExecutiveId] = useState<number | null>(null)
  const [assetTypeId, setAssetTypeId] = useState<number | null>(null)
  const [paymentMethodId, setPaymentMethodId] = useState<number | null>(null)
  const [paymentTermId, setPaymentTermId] = useState<number | null>(null)
  const [cfdiUsageId, setCfdiUsageId] = useState<number | null>(null)
  const [brand, setBrand] = useState('')
  const [model, setModel] = useState('')
  const [version, setVersion] = useState('')
  const [modelYear, setModelYear] = useState('')
  const [color, setColor] = useState('')
  const [serialNumber, setSerialNumber] = useState('')
  const [equipment, setEquipment] = useState('')
  const [imageUrl, setImageUrl] = useState('')
  const [quantity, setQuantity] = useState('1')
  const [unitPrice, setUnitPrice] = useState('')
  const [discount, setDiscount] = useState('0.00')

  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const { data: suppliersData, isLoading: loadingSuppliers } = useApiQuery(listSuppliers, [])
  const { data: endUsersData, isLoading: loadingEndUsers } = useApiQuery(listEndUsers, [])
  const { data: billingEntitiesData, isLoading: loadingBillingEntities } = useApiQuery(
    listBillingEntities,
    [],
  )
  const { data: advisorsData } = useApiQuery(listAdvisors, [])
  const { data: executivesData } = useApiQuery(listCompanyExecutives, [])
  const { data: assetTypesData } = useApiQuery(listAssetTypes, [])
  const { data: paymentMethodsData } = useApiQuery(listPaymentMethods, [])
  const { data: paymentTermsData } = useApiQuery(listPaymentTerms, [])
  const { data: cfdiUsagesData } = useApiQuery(listCfdiUsages, [])

  const suppliers = suppliersData?.items ?? []
  const endUsers = endUsersData?.items ?? []
  const billingEntities = billingEntitiesData?.items ?? []
  const advisors = advisorsData?.items ?? []
  const executives = executivesData?.items ?? []
  const assetTypes = assetTypesData?.items ?? []
  const paymentMethods = paymentMethodsData?.items ?? []
  const paymentTerms = paymentTermsData?.items ?? []
  const cfdiUsages = cfdiUsagesData?.items ?? []

  const selectedSupplier = suppliers.find((supplier) => supplier.id === supplierId) ?? null
  const selectedEndUser = endUsers.find((endUser) => endUser.id === endUserId) ?? null
  const selectedBillingEntity =
    billingEntities.find((entity) => entity.id === billingEntityId) ?? null

  const supplierOptions: CatalogOption[] = suppliers.map((supplier) => ({
    id: supplier.id,
    label: supplier.legalName,
    description: `RFC ${supplier.taxId}${supplier.contractNumber ? ` · Contrato ${supplier.contractNumber}` : ''}`,
  }))

  const endUserOptions: CatalogOption[] = endUsers.map((endUser) => ({
    id: endUser.id,
    label: `(${endUser.personType}) ${endUser.fullName}`,
    description: `RFC ${endUser.taxId}${endUser.contractNumber ? ` · Contrato ${endUser.contractNumber}` : ''}`,
  }))

  const billingEntityOptions: CatalogOption[] = billingEntities.map((entity) => ({
    id: entity.id,
    label: entity.legalName,
    description: `RFC ${entity.taxId}`,
  }))

  const advisorOptions: CatalogOption[] = advisors.map((advisor) => ({
    id: advisor.id,
    label: advisor.name,
    description: advisor.email ?? undefined,
  }))

  const executiveOptions: CatalogOption[] = executives.map((executive) => ({
    id: executive.id,
    label: executive.name,
    description: executive.email ?? undefined,
  }))

  const totals = useMemo(() => {
    const lineTotal = (Number(quantity) || 0) * (Number(unitPrice) || 0)
    const subtotal = lineTotal
    const discountValue = Number(discount) || 0
    const taxable = subtotal - discountValue
    const tax = taxable * IVA_RATE
    return { lineTotal, subtotal, discount: discountValue, taxable, tax, total: taxable + tax }
  }, [quantity, unitPrice, discount])

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)

    const missing = [
      endUserId === null && 'el cliente final',
      supplierId === null && 'el proveedor',
      billingEntityId === null && 'la empresa que factura',
      assetTypeId === null && 'el tipo de activo',
      paymentMethodId === null && 'el método de pago',
      paymentTermId === null && 'la forma de pago',
      cfdiUsageId === null && 'el uso de CFDI',
    ].filter(Boolean)

    if (missing.length > 0) {
      setError(`Faltan datos obligatorios: ${missing.join(', ')}.`)
      return
    }

    const payload: PurchaseOrderInput = {
      orderNumber,
      issuedOn,
      scheduledPaymentDate,
      status,
      endUserId: endUserId as number,
      supplierId: supplierId as number,
      billingEntityId: billingEntityId as number,
      advisorId,
      executiveId,
      assetTypeId: assetTypeId as number,
      paymentMethodId: paymentMethodId as number,
      paymentTermId: paymentTermId as number,
      cfdiUsageId: cfdiUsageId as number,
      discount,
      item: {
        brand,
        model,
        version,
        modelYear: Number(modelYear),
        color,
        serialNumber,
        equipment,
        imageUrl,
        quantity: Number(quantity),
        unitPrice,
      },
    }

    setIsSubmitting(true)
    createPurchaseOrder(payload)
      .then((order) => navigate(`/purchase-orders/${order.id}`))
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'No se pudo guardar la orden.')
        setIsSubmitting(false)
      })
  }

  return (
    <section className={styles.container}>
      <header className={styles.header}>
        <div>
          <h1>Nueva orden de compra</h1>
          <p className={styles.lead}>
            Captura la orden y emite el PDF oficial listo para firma.
          </p>
        </div>
      </header>

      {error && (
        <p className={styles.error} role="alert">
          {error}
        </p>
      )}

      <form className={styles.form} onSubmit={handleSubmit}>
        <Card className={styles.section}>
          <h2 className={styles.sectionTitle}>Datos de la orden</h2>
          <div className={styles.grid}>
            <TextField
              label="Número de orden"
              hint={ORDER_NUMBER_HINT}
              value={orderNumber}
              onChange={(event) => setOrderNumber(event.target.value)}
              maxLength={ORDER_NUMBER_MAX_LENGTH}
              required
            />
            <TextField
              label="Fecha de emisión"
              type="date"
              value={issuedOn}
              onChange={(event) => setIssuedOn(event.target.value)}
              required
            />
            <TextField
              label="Fecha programada de pago"
              type="date"
              value={scheduledPaymentDate}
              onChange={(event) => setScheduledPaymentDate(event.target.value)}
              required
            />
            <Select
              label="Tipo de activo"
              value={assetTypeId ?? ''}
              onChange={(event) => setAssetTypeId(Number(event.target.value))}
              required
            >
              <option value="">Selecciona un tipo de activo</option>
              {assetTypes.map((assetType) => (
                <option key={assetType.id} value={assetType.id}>
                  {assetType.name}
                </option>
              ))}
            </Select>
            <Select
              label="Estatus"
              value={status}
              onChange={(event) => setStatus(event.target.value as PurchaseOrderStatus)}
            >
              {STATUS_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </Select>
            <div className={styles.statusPreview}>
              <span className={styles.fieldLabel}>Estatus de la orden</span>
              <Badge tone={STATUS_TONE[status]}>
                {STATUS_OPTIONS.find((option) => option.value === status)?.label}
              </Badge>
            </div>
          </div>
        </Card>

        <Card className={styles.section}>
          <h2 className={styles.sectionTitle}>Cliente final</h2>
          <div className={styles.grid}>
            <CatalogSelect
              label="Usuario final"
              options={endUserOptions}
              value={endUserId}
              onChange={setEndUserId}
              loading={loadingEndUsers}
              required
              placeholder="Buscar por nombre o RFC…"
            />
            {selectedEndUser && (
              <dl className={styles.summary}>
                <div>
                  <dt>RFC</dt>
                  <dd className="mono">{selectedEndUser.taxId}</dd>
                </div>
                <div>
                  <dt>Número de contrato</dt>
                  <dd className="mono">{selectedEndUser.contractNumber ?? '—'}</dd>
                </div>
                <div>
                  <dt>Tipo de persona</dt>
                  <dd>{selectedEndUser.personType}</dd>
                </div>
              </dl>
            )}
          </div>
        </Card>

        <Card className={styles.section}>
          <h2 className={styles.sectionTitle}>Proveedor</h2>
          <div className={styles.grid}>
            <CatalogSelect
              label="Proveedor"
              options={supplierOptions}
              value={supplierId}
              onChange={setSupplierId}
              loading={loadingSuppliers}
              required
              placeholder="Buscar por razón social, RFC o contrato…"
            />
            <CatalogSelect
              label="Asesor"
              options={advisorOptions}
              value={advisorId}
              onChange={setAdvisorId}
              placeholder="Asesor del proveedor…"
            />
            <CatalogSelect
              label="Ejecutivo"
              options={executiveOptions}
              value={executiveId}
              onChange={setExecutiveId}
              placeholder="Ejecutivo de la empresa…"
            />
            {selectedSupplier && (
              <dl className={styles.summary}>
                <div>
                  <dt>RFC</dt>
                  <dd className="mono">{selectedSupplier.taxId}</dd>
                </div>
                <div>
                  <dt>Contrato</dt>
                  <dd className="mono">{selectedSupplier.contractNumber ?? '—'}</dd>
                </div>
                <div>
                  <dt>Teléfono</dt>
                  <dd className="mono">{selectedSupplier.phone ?? '—'}</dd>
                </div>
              </dl>
            )}
          </div>
        </Card>

        <Card className={styles.section}>
          <h2 className={styles.sectionTitle}>Facturar a</h2>
          <div className={styles.grid}>
            <CatalogSelect
              label="Empresa que factura"
              options={billingEntityOptions}
              value={billingEntityId}
              onChange={setBillingEntityId}
              loading={loadingBillingEntities}
              required
              placeholder="Buscar por razón social o RFC…"
            />
            <Select label="Régimen fiscal" value="" disabled>
              <option value="">
                {selectedBillingEntity
                  ? `${selectedBillingEntity.taxRegime.code} ${selectedBillingEntity.taxRegime.name}`
                  : 'Se completa al elegir la empresa'}
              </option>
            </Select>
            {selectedBillingEntity && (
              <dl className={styles.summary}>
                <div>
                  <dt>RFC</dt>
                  <dd className="mono">{selectedBillingEntity.taxId}</dd>
                </div>
                <div>
                  <dt>Correo</dt>
                  <dd>{selectedBillingEntity.email ?? '—'}</dd>
                </div>
                <div>
                  <dt>Domicilio fiscal</dt>
                  <dd>{selectedBillingEntity.address?.split('|').join(', ') ?? '—'}</dd>
                </div>
              </dl>
            )}
          </div>
        </Card>

        <Card className={styles.section}>
          <h2 className={styles.sectionTitle}>Pago y CFDI</h2>
          <div className={styles.grid}>
            <Select
              label="Método de pago"
              value={paymentMethodId ?? ''}
              onChange={(event) => setPaymentMethodId(Number(event.target.value))}
              required
            >
              <option value="">Selecciona un método de pago</option>
              {paymentMethods.map((method) => (
                <option key={method.id} value={method.id}>
                  {method.code} {method.name}
                </option>
              ))}
            </Select>
            <Select
              label="Forma de pago"
              value={paymentTermId ?? ''}
              onChange={(event) => setPaymentTermId(Number(event.target.value))}
              required
            >
              <option value="">Selecciona una forma de pago</option>
              {paymentTerms.map((term) => (
                <option key={term.id} value={term.id}>
                  {term.code} {term.name}
                </option>
              ))}
            </Select>
            <Select
              label="Uso de CFDI"
              value={cfdiUsageId ?? ''}
              onChange={(event) => setCfdiUsageId(Number(event.target.value))}
              required
            >
              <option value="">Selecciona un uso de CFDI</option>
              {cfdiUsages.map((usage) => (
                <option key={usage.id} value={usage.id}>
                  {usage.code} {usage.name}
                </option>
              ))}
            </Select>
          </div>
        </Card>

        <Card className={styles.section}>
          <h2 className={styles.sectionTitle}>Ficha del equipo</h2>
          <div className={styles.grid}>
            <TextField
              label="Marca"
              value={brand}
              onChange={(event) => setBrand(event.target.value)}
              maxLength={BRAND_MAX_LENGTH}
              required
            />
            <TextField
              label="Unidad"
              value={model}
              onChange={(event) => setModel(event.target.value)}
              maxLength={MODEL_MAX_LENGTH}
              required
            />
            <TextField
              label="Versión"
              value={version}
              onChange={(event) => setVersion(event.target.value)}
              maxLength={VERSION_MAX_LENGTH}
              required
            />
            <TextField
              label="Año modelo"
              type="number"
              hint={MODEL_YEAR_HINT}
              min={minimumModelYear()}
              max={maximumModelYear()}
              value={modelYear}
              onChange={(event) => setModelYear(event.target.value)}
              required
            />
            <TextField
              label="Color"
              value={color}
              onChange={(event) => setColor(event.target.value)}
              maxLength={COLOR_MAX_LENGTH}
              required
            />
            <TextField
              label="No. de serie"
              value={serialNumber}
              onChange={(event) => setSerialNumber(event.target.value)}
              maxLength={SERIAL_NUMBER_MAX_LENGTH}
              required
            />
            <TextField
              label="Equipo"
              value={equipment}
              onChange={(event) => setEquipment(event.target.value)}
              maxLength={EQUIPMENT_MAX_LENGTH}
              required
            />
            <TextField
              label="Link web de la imagen del equipo"
              hint={IMAGE_URL_HINT}
              type="url"
              value={imageUrl}
              onChange={(event) => setImageUrl(event.target.value)}
              maxLength={IMAGE_URL_MAX_LENGTH}
              required
            />
          </div>
        </Card>

        <Card className={styles.section}>
          <h2 className={styles.sectionTitle}>Importes</h2>
          <div className={styles.grid}>
            <TextField
              label="Cantidad"
              type="number"
              min={1}
              step={1}
              value={quantity}
              onChange={(event) => setQuantity(event.target.value)}
              required
            />
            <TextField
              label="Precio unitario"
              hint={UNIT_PRICE_HINT}
              inputMode="decimal"
              value={unitPrice}
              onChange={(event) => setUnitPrice(event.target.value)}
              required
            />
            <TextField
              label="Descuento"
              hint={DISCOUNT_HINT}
              inputMode="decimal"
              value={discount}
              onChange={(event) => setDiscount(event.target.value)}
            />
          </div>

          <dl className={styles.totals}>
            <div>
              <dt>Subtotal</dt>
              <dd className="mono">{formatAmount(totals.subtotal)}</dd>
            </div>
            <div>
              <dt>Descuento</dt>
              <dd className="mono">{formatAmount(totals.discount)}</dd>
            </div>
            <div>
              <dt>Base imponible</dt>
              <dd className="mono">{formatAmount(totals.taxable)}</dd>
            </div>
            <div>
              <dt>IVA (16 %)</dt>
              <dd className="mono">{formatAmount(totals.tax)}</dd>
            </div>
            <div className={styles.totalRow}>
              <dt>Total</dt>
              <dd className="mono">{formatAmount(totals.total)}</dd>
            </div>
          </dl>
        </Card>

        <div className={styles.actions}>
          <Button variant="ghost" onClick={() => navigate('/purchase-orders')}>
            Cancelar
          </Button>
          <Button variant="primary" type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Guardando…' : 'Guardar orden'}
          </Button>
        </div>
      </form>
    </section>
  )
}
