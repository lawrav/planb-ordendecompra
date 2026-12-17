import { useEffect, useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { AppBar } from '../../app/AppBar'
import {
  AlertIcon,
  CheckCircleIcon,
  CloseIcon,
  EyeIcon,
  InfoIcon,
  LinkIcon,
  PdfIcon,
  PlusIcon,
  SaveIcon,
} from '../../app/icons'
import { Button } from '../../components/Button'
import { Section } from '../../components/Section'
import { Select } from '../../components/Select'
import { SummaryList, type SummaryItem } from '../../components/SummaryList'
import { TextArea } from '../../components/TextArea'
import { TextField } from '../../components/TextField'
import {
  createPurchaseOrder,
  downloadPurchaseOrderPdf,
  listAdvisors,
  listAssetTypes,
  listBillingEntities,
  listCfdiUsages,
  listCompanyExecutives,
  listPaymentMethods,
  listPaymentTerms,
  listSuppliers,
  updatePurchaseOrder,
} from '../../lib/api/purchaseOrders'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { useAuth } from '../../lib/auth/AuthContext'
import { formatAmount } from '../../lib/format/currency'
import { formatAddress } from '../../lib/format/address'
import { formatDate, todayAsInputValue } from '../../lib/format/date'
import type {
  PersonType,
  PurchaseOrder,
  PurchaseOrderInput,
  PurchaseOrderStatus,
} from '../../types/purchaseOrders'
import { CatalogSelect, type CatalogOption } from './CatalogSelect'
import { EquipmentImagePreview } from './EquipmentImagePreview'
import { PdfPreviewModal } from './PdfPreviewModal'
import styles from './PurchaseOrderFormPage.module.css'
import {
  BRAND_MAX_LENGTH,
  COLOR_MAX_LENGTH,
  CONTRACT_HINT,
  CONTRACT_NUMBER_MAX_LENGTH,
  DISCOUNT_HINT,
  END_USER_NAME_HINT,
  END_USER_NAME_MAX_LENGTH,
  END_USER_TAX_ID_HINT,
  END_USER_TAX_ID_MAX_LENGTH,
  EQUIPMENT_MAX_LENGTH,
  IMAGE_URL_HINT,
  IMAGE_URL_MAX_LENGTH,
  MODEL_MAX_LENGTH,
  MODEL_YEAR_HINT,
  ORDER_NUMBER_HINT,
  SERIAL_NUMBER_MAX_LENGTH,
  UNIT_PRICE_HINT,
  VERSION_MAX_LENGTH,
  maximumModelYear,
  minimumModelYear,
} from './validation'

const FORM_ID = 'purchase-order-form'

const STATUS_OPTIONS: { value: PurchaseOrderStatus; label: string }[] = [
  { value: 'draft', label: 'Borrador' },
  { value: 'sent', label: 'Enviada' },
  { value: 'authorized', label: 'Autorizada' },
  { value: 'cancelled', label: 'Cancelada' },
]

const PERSON_TYPE_OPTIONS: { value: PersonType; label: string }[] = [
  { value: 'PM', label: 'PM — Persona moral' },
  { value: 'PF', label: 'PF — Persona física' },
]

interface PurchaseOrderFormPageProps {
  /** Order being edited; when it is absent the form captures a new order. */
  order?: PurchaseOrder
}

export function PurchaseOrderFormPage({ order }: PurchaseOrderFormPageProps) {
  const { user } = useAuth()
  const isAdmin = user?.roles.includes('admin') ?? false
  const isEdition = order !== undefined
  const orderId = order?.id ?? null
  const editedItem = order?.items[0]

  const [orderNumber, setOrderNumber] = useState(() => order?.orderNumber ?? '')
  const [contractNumber, setContractNumber] = useState(
    () => order?.contractNumber ?? '',
  )
  const [issuedOn, setIssuedOn] = useState(() => order?.issuedOn ?? todayAsInputValue())
  const [scheduledPaymentDate, setScheduledPaymentDate] = useState(
    () => order?.scheduledPaymentDate ?? '',
  )
  const [status, setStatus] = useState<PurchaseOrderStatus>(
    () => order?.status ?? 'draft',
  )
  const [endUserName, setEndUserName] = useState(() => order?.endUser.fullName ?? '')
  const [endUserTaxId, setEndUserTaxId] = useState(() => order?.endUser.taxId ?? '')
  const [endUserPersonType, setEndUserPersonType] = useState<PersonType>(
    () => order?.endUser.personType ?? 'PF',
  )
  const [supplierId, setSupplierId] = useState<number | null>(
    () => order?.supplier.id ?? null,
  )
  const [billingEntityId, setBillingEntityId] = useState<number | null>(
    () => order?.billingEntity.id ?? null,
  )
  const [advisorId, setAdvisorId] = useState<number | null>(
    () => order?.supplier.advisor?.id ?? null,
  )
  const [executiveId, setExecutiveId] = useState<number | null>(
    () => order?.supplier.executive?.id ?? null,
  )
  const [assetTypeId, setAssetTypeId] = useState<number | null>(
    () => order?.assetType.id ?? null,
  )
  const [paymentMethodId, setPaymentMethodId] = useState<number | null>(
    () => order?.paymentMethod.id ?? null,
  )
  const [paymentTermId, setPaymentTermId] = useState<number | null>(
    () => order?.paymentTerm.id ?? null,
  )
  const [cfdiUsageId, setCfdiUsageId] = useState<number | null>(
    () => order?.cfdiUsage.id ?? null,
  )
  const [brand, setBrand] = useState(() => editedItem?.brand ?? '')
  const [model, setModel] = useState(() => editedItem?.model ?? '')
  const [version, setVersion] = useState(() => editedItem?.version ?? '')
  const [modelYear, setModelYear] = useState(() =>
    editedItem ? String(editedItem.modelYear) : '',
  )
  const [color, setColor] = useState(() => editedItem?.color ?? '')
  const [serialNumber, setSerialNumber] = useState(() => editedItem?.serialNumber ?? '')
  const [equipment, setEquipment] = useState(() => editedItem?.equipment ?? '')
  const [imageUrl, setImageUrl] = useState(() => editedItem?.imageUrl ?? '')
  const [quantity, setQuantity] = useState(() =>
    editedItem ? String(editedItem.quantity) : '1',
  )
  const [unitPrice, setUnitPrice] = useState(() => editedItem?.unitPrice ?? '')
  const [discount, setDiscount] = useState(() => order?.discount ?? '0.00')

  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [savedOrder, setSavedOrder] = useState<PurchaseOrder | null>(null)
  const [showBanner, setShowBanner] = useState(false)
  const [isPreviewOpen, setIsPreviewOpen] = useState(false)
  const [pdfUrl, setPdfUrl] = useState<string | null>(null)
  const [pdfError, setPdfError] = useState<string | null>(null)
  const previewUrlRef = useRef<string | null>(null)

  const { data: suppliersData, isLoading: loadingSuppliers } = useApiQuery(listSuppliers, [])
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
  const billingEntities = billingEntitiesData?.items ?? []
  const advisors = advisorsData?.items ?? []
  const executives = executivesData?.items ?? []
  const assetTypes = assetTypesData?.items ?? []
  const paymentMethods = paymentMethodsData?.items ?? []
  const paymentTerms = paymentTermsData?.items ?? []
  const cfdiUsages = cfdiUsagesData?.items ?? []

  const selectedSupplier = suppliers.find((supplier) => supplier.id === supplierId) ?? null
  const selectedBillingEntity =
    billingEntities.find((entity) => entity.id === billingEntityId) ?? null
  const selectedAdvisor = advisors.find((advisor) => advisor.id === advisorId) ?? null
  const selectedExecutive = executives.find((executive) => executive.id === executiveId) ?? null

  const supplierOptions: CatalogOption[] = suppliers.map((supplier) => ({
    id: supplier.id,
    label: supplier.legalName,
    description: `RFC ${supplier.taxId}`,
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
    const total = subtotal - discountValue
    return { subtotal, discount: discountValue, total }
  }, [quantity, unitPrice, discount])

  // The order that is being edited fills the form when it arrives.
  useEffect(() => {
    return () => {
      if (previewUrlRef.current) URL.revokeObjectURL(previewUrlRef.current)
    }
  }, [])

  function buildPayload(): PurchaseOrderInput | null {
    const missing = [
      !endUserName.trim() && 'el nombre del usuario final',
      !endUserTaxId.trim() && 'el RFC del usuario final',
      supplierId === null && 'el proveedor',
      billingEntityId === null && 'la empresa que factura',
      assetTypeId === null && 'el tipo de activo',
      paymentMethodId === null && 'el método de pago',
      paymentTermId === null && 'la forma de pago',
      cfdiUsageId === null && 'el uso de CFDI',
    ].filter(Boolean)

    if (missing.length > 0) {
      setError(`Faltan datos obligatorios: ${missing.join(', ')}.`)
      return null
    }

    return {
      issuedOn,
      scheduledPaymentDate,
      contractNumber: contractNumber.trim() || null,
      endUserName: endUserName.trim(),
      endUserTaxId: endUserTaxId.trim().toUpperCase(),
      endUserPersonType,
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
  }

  async function saveOrder(): Promise<PurchaseOrder | null> {
    setError(null)
    const payload = buildPayload()
    if (!payload) return null

    setIsSubmitting(true)
    try {
      const order = isEdition
        ? await updatePurchaseOrder(orderId as number, { ...payload, status })
        : await createPurchaseOrder(payload)
      setSavedOrder(order)
      setOrderNumber(order.orderNumber)
      setShowBanner(true)
      return order
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo guardar la orden.')
      return null
    } finally {
      setIsSubmitting(false)
    }
  }

  async function openPdfPreview(order: PurchaseOrder) {
    setIsPreviewOpen(true)
    setPdfUrl(null)
    setPdfError(null)
    try {
      const blob = await downloadPurchaseOrderPdf(order.id)
      const url = URL.createObjectURL(blob)
      if (previewUrlRef.current) URL.revokeObjectURL(previewUrlRef.current)
      previewUrlRef.current = url
      setPdfUrl(url)
    } catch (err) {
      setPdfError(
        err instanceof Error
          ? err.message
          : 'No se pudo generar el PDF. El logo y la imagen del equipo se descargan de sus links web.',
      )
    }
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    await saveOrder()
  }

  async function handleEmitPdf() {
    const order = savedOrder ?? (await saveOrder())
    if (order) await openPdfPreview(order)
  }

  function handleReset() {
    setOrderNumber('')
    setContractNumber('')
    setIssuedOn(todayAsInputValue())
    setScheduledPaymentDate('')
    setEndUserName('')
    setEndUserTaxId('')
    setEndUserPersonType('PF')
    setSupplierId(null)
    setBillingEntityId(null)
    setAdvisorId(null)
    setExecutiveId(null)
    setAssetTypeId(null)
    setPaymentMethodId(null)
    setPaymentTermId(null)
    setCfdiUsageId(null)
    setBrand('')
    setModel('')
    setVersion('')
    setModelYear('')
    setColor('')
    setSerialNumber('')
    setEquipment('')
    setImageUrl('')
    setQuantity('1')
    setUnitPrice('')
    setDiscount('0.00')
    setStatus('draft')
    setSavedOrder(null)
    setShowBanner(false)
    setError(null)
  }

  const supplierSummary: SummaryItem[] = selectedSupplier
    ? [
        { label: 'RFC', value: selectedSupplier.taxId, mono: true },
        {
          label: 'Domicilio',
          value: formatAddress(selectedSupplier.address),
        },
      ]
    : []

  const billingSummary: SummaryItem[] = selectedBillingEntity
    ? [
        { label: 'RFC', value: selectedBillingEntity.taxId, mono: true },
        {
          label: 'Régimen fiscal',
          value: `${selectedBillingEntity.taxRegime.code} — ${selectedBillingEntity.taxRegime.name}`,
        },
        {
          label: 'Domicilio fiscal',
          value: formatAddress(selectedBillingEntity.address),
        },
        { label: 'Correo', value: selectedBillingEntity.email ?? '—' },
      ]
    : []

  return (    <>
      <AppBar
        title={isEdition ? `Editar la orden ${orderNumber}` : 'Captura de orden de compra'}
        subtitle="Plantilla activa: Plan b) Arrendadora"
        actions={
          isEdition ? (
            <>
              <Button variant="secondary" type="submit" form={FORM_ID} disabled={isSubmitting}>
                <SaveIcon size={16} />
                <span>{isSubmitting ? 'Guardando…' : 'Guardar cambios'}</span>
              </Button>
              <Button variant="accent" onClick={handleEmitPdf} disabled={isSubmitting}>
                <PdfIcon size={16} />
                <span>Emitir PDF oficial</span>
              </Button>
            </>
          ) : savedOrder ? (
            <>
              <Button variant="secondary" onClick={handleReset}>
                <PlusIcon size={16} />
                <span>Nueva orden</span>
              </Button>
              <Button variant="accent" onClick={() => openPdfPreview(savedOrder)}>
                <PdfIcon size={16} />
                <span>Emitir PDF oficial</span>
              </Button>
            </>
          ) : (
            <>
              <Button variant="secondary" type="submit" form={FORM_ID} disabled={isSubmitting}>
                <SaveIcon size={16} />
                <span>{isSubmitting ? 'Guardando…' : 'Guardar orden'}</span>
              </Button>
              <Button variant="accent" onClick={handleEmitPdf} disabled={isSubmitting}>
                <PdfIcon size={16} />
                <span>Emitir PDF oficial</span>
              </Button>
            </>
          )
        }
      />

      <main className={styles.main}>
        {showBanner && savedOrder && (
          <div className={styles.banner} role="status">
            <div className={styles.bannerMessage}>
              <CheckCircleIcon size={16} />
              <span>
                Orden {savedOrder.orderNumber} guardada con fecha {formatDate(savedOrder.issuedOn)}.
                El PDF oficial está listo para descarga.
              </span>
            </div>
            <div className={styles.bannerActions}>
              <Link className={styles.bannerLink} to={`/purchase-orders/${savedOrder.id}`}>
                Ver la orden
              </Link>
              <button
                type="button"
                className={styles.bannerClose}
                aria-label="Cerrar aviso"
                onClick={() => setShowBanner(false)}
              >
                <CloseIcon size={16} />
              </button>
            </div>
          </div>
        )}

        {error && (
          <div className={styles.alert} role="alert">
            <AlertIcon size={16} />
            <span>{error}</span>
          </div>
        )}

        <form id={FORM_ID} className={styles.form} onSubmit={handleSubmit}>
          <div className={styles.columns}>
            <fieldset className={styles.column} disabled={!isEdition && Boolean(savedOrder)}>
              <Section
                title="Datos generales de la orden"
                description="El número lo asigna la aplicación; el contrato lo captura el administrador."
                actions={
                  isEdition ? (
                    <div className={styles.assetType}>
                      <span className={styles.assetTypeLabel}>Estatus</span>
                      <select
                        className={styles.assetTypeSelect}
                        value={status}
                        onChange={(event) => setStatus(event.target.value as PurchaseOrderStatus)}
                        aria-label="Estatus de la orden"
                      >
                        {STATUS_OPTIONS.map((option) => (
                          <option key={option.value} value={option.value}>
                            {option.label}
                          </option>
                        ))}
                      </select>
                    </div>
                  ) : undefined
                }
              >
                <div className={styles.grid}>
                  <TextField
                    label="Número de orden"
                    hint={ORDER_NUMBER_HINT}
                    mono
                    value={orderNumber}
                    readOnly
                    placeholder="Se asigna al guardar"
                  />
                  <TextField
                    label="Contrato"
                    hint={CONTRACT_HINT}
                    mono
                    value={contractNumber}
                    onChange={(event) => setContractNumber(event.target.value)}
                    maxLength={CONTRACT_NUMBER_MAX_LENGTH}
                    readOnly={!isAdmin}
                  />
                  <TextField
                    label="Fecha de orden"
                    type="date"
                    mono
                    value={issuedOn}
                    onChange={(event) => setIssuedOn(event.target.value)}
                    required
                  />
                  <TextField
                    label="Fecha programada de pago"
                    type="date"
                    mono
                    value={scheduledPaymentDate}
                    onChange={(event) => setScheduledPaymentDate(event.target.value)}
                    required
                  />
                </div>
              </Section>

              <Section
                title="Proveedor"
                description="Busca al proveedor y elige al asesor que lo atiende."
              >
                <div className={styles.stack}>
                  <CatalogSelect
                    label="Proveedor"
                    options={supplierOptions}
                    value={supplierId}
                    onChange={setSupplierId}
                    loading={loadingSuppliers}
                    required
                    placeholder="Buscar proveedor por razón social o RFC…"
                  />
                  {selectedSupplier && <SummaryList items={supplierSummary} columns={2} />}

                  <div className={styles.grid}>
                    <CatalogSelect
                      label="Asesor"
                      options={advisorOptions}
                      value={advisorId}
                      onChange={setAdvisorId}
                      placeholder="Asesor del proveedor…"
                    />
                  </div>
                  {selectedAdvisor && (
                    <p className={styles.footnote}>
                      Asesor: {selectedAdvisor.name}
                      {selectedAdvisor.email ? ` · ${selectedAdvisor.email}` : ''}
                    </p>
                  )}
                </div>
              </Section>

              <Section
                title="Usuario final"
                description="Quien va a usar el activo: se registra con su nombre, su RFC y su tipo de persona."
              >
                <div className={styles.grid}>
                  <TextField
                    label="Nombre"
                    hint={END_USER_NAME_HINT}
                    value={endUserName}
                    onChange={(event) => setEndUserName(event.target.value)}
                    maxLength={END_USER_NAME_MAX_LENGTH}
                    required
                  />
                  <TextField
                    label="RFC"
                    hint={END_USER_TAX_ID_HINT}
                    mono
                    value={endUserTaxId}
                    onChange={(event) => setEndUserTaxId(event.target.value)}
                    maxLength={END_USER_TAX_ID_MAX_LENGTH}
                    required
                  />
                  <fieldset className={`${styles.personType} ${styles.fullRow}`}>
                    <legend className={styles.personTypeLegend}>Tipo de persona</legend>
                    {PERSON_TYPE_OPTIONS.map((option) => (
                      <label key={option.value} className={styles.checkOption}>
                        <input
                          type="checkbox"
                          checked={endUserPersonType === option.value}
                          onChange={() => setEndUserPersonType(option.value)}
                        />
                        <span>{option.label}</span>
                      </label>
                    ))}
                  </fieldset>
                </div>
              </Section>

              <Section
                title="Datos fiscales"
                description="La empresa a la que se factura y las claves fiscales del SAT."
              >
                <div className={styles.stack}>
                  <div className={styles.block}>
                    <CatalogSelect
                      label="Facturar a (empresa)"
                      options={billingEntityOptions}
                      value={billingEntityId}
                      onChange={setBillingEntityId}
                      loading={loadingBillingEntities}
                      required
                      placeholder="Buscar razón social o RFC…"
                    />
                    {selectedBillingEntity && (
                      <SummaryList items={billingSummary} columns={2} />
                    )}
                  </div>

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
                    <CatalogSelect
                      label="Ejecutivo"
                      options={executiveOptions}
                      value={executiveId}
                      onChange={setExecutiveId}
                      placeholder="Ejecutivo de la empresa…"
                    />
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

                  {selectedExecutive && (
                    <p className={styles.footnote}>
                      Ejecutivo: {selectedExecutive.name}
                      {selectedExecutive.email ? ` · ${selectedExecutive.email}` : ''}
                    </p>
                  )}
                </div>
              </Section>

              <Section
                title="Ficha del equipo"
                description="Los 7 campos del activo y la imagen son obligatorios para emitir el PDF."
                actions={
                  <div className={styles.assetType}>
                    <span className={styles.assetTypeLabel}>Tipo de activo</span>
                    <select
                      className={styles.assetTypeSelect}
                      value={assetTypeId ?? ''}
                      onChange={(event) => setAssetTypeId(Number(event.target.value))}
                      required
                      aria-label="Tipo de activo"
                    >
                      <option value="">Selecciona</option>
                      {assetTypes.map((assetType) => (
                        <option key={assetType.id} value={assetType.id}>
                          {assetType.name}
                        </option>
                      ))}
                    </select>
                  </div>
                }
              >
                <div className={styles.equipment}>
                  <div className={styles.grid}>
                    <TextField
                      label="Marca"
                      value={brand}
                      onChange={(event) => setBrand(event.target.value)}
                      maxLength={BRAND_MAX_LENGTH}
                      required
                    />
                    <TextField
                      label="Modelo"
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
                      mono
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
                      label="Número de serie (VIN)"
                      mono
                      value={serialNumber}
                      onChange={(event) => setSerialNumber(event.target.value)}
                      maxLength={SERIAL_NUMBER_MAX_LENGTH}
                      required
                    />
                    <TextArea
                      className={styles.fullRow}
                      label="Equipo incluido"
                      rows={2}
                      value={equipment}
                      onChange={(event) => setEquipment(event.target.value)}
                      maxLength={EQUIPMENT_MAX_LENGTH}
                      required
                    />
                  </div>

                  <div className={styles.imageColumn}>
                    <TextField
                      label="Link web de imagen"
                      type="url"
                      mono={false}
                      leadingIcon={<LinkIcon size={16} />}
                      hint={IMAGE_URL_HINT}
                      value={imageUrl}
                      onChange={(event) => setImageUrl(event.target.value)}
                      maxLength={IMAGE_URL_MAX_LENGTH}
                      required
                    />
                    <EquipmentImagePreview url={imageUrl} />
                  </div>
                </div>
              </Section>
            </fieldset>

            <aside className={styles.aside}>
              <Section
                title="Importes y cálculo"
                description="El total es el subtotal menos el descuento; los vehículos ya traen el IVA."
              >
                <div className={styles.stack}>
                  <fieldset
                    className={styles.amountsFieldset}
                    disabled={!isEdition && Boolean(savedOrder)}
                  >
                    <div className={styles.amounts}>
                      <TextField
                        className={styles.quantity}
                        label="Cantidad"
                        type="number"
                        min={1}
                        step={1}
                        mono
                        value={quantity}
                        onChange={(event) => setQuantity(event.target.value)}
                        required
                      />
                      <TextField
                        label="Precio unitario (MXN)"
                        hint={UNIT_PRICE_HINT}
                        mono
                        inputMode="decimal"
                        value={unitPrice}
                        onChange={(event) => setUnitPrice(event.target.value)}
                        required
                      />
                    </div>

                    <TextField
                      label="Descuento (MXN)"
                      hint={DISCOUNT_HINT}
                      mono
                      inputMode="decimal"
                      value={discount}
                      onChange={(event) => setDiscount(event.target.value)}
                    />
                  </fieldset>

                  <dl className={styles.breakdown}>
                    <div>
                      <dt>Subtotal</dt>
                      <dd className={styles.mono}>{formatAmount(totals.subtotal)}</dd>
                    </div>
                    <div>
                      <dt>Descuento</dt>
                      <dd className={`${styles.mono} ${styles.secondary}`}>
                        {totals.discount > 0 ? `-${formatAmount(totals.discount)}` : formatAmount(0)}
                      </dd>
                    </div>
                    <div className={styles.totalRow}>
                      <dt>Total</dt>
                      <dd className={styles.total}>{formatAmount(totals.total)} MXN</dd>
                    </div>
                  </dl>

                  <Button variant="secondary" onClick={handleEmitPdf} disabled={isSubmitting}>
                    <EyeIcon size={16} />
                    Vista previa del PDF
                  </Button>
                </div>
              </Section>

              <div className={styles.note}>
                <InfoIcon size={16} />
                <p>
                  Al emitir el PDF oficial, descarga el documento para enviarlo al proveedor, al
                  agente vendedor y al cliente final.
                </p>
              </div>
            </aside>
          </div>
        </form>
      </main>

      <PdfPreviewModal
        open={isPreviewOpen}
        orderNumber={savedOrder?.orderNumber ?? orderNumber}
        pdfUrl={pdfUrl}
        error={pdfError}
        onClose={() => setIsPreviewOpen(false)}
      />
    </>
  )
}
