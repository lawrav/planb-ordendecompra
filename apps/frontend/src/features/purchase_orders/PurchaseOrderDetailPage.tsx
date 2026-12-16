import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { AppBar } from '../../app/AppBar'
import { ArrowLeftIcon, DownloadIcon, PencilIcon, TrashIcon } from '../../app/icons'
import { LinkButton } from '../../app/LinkButton'
import { Badge } from '../../components/Badge'
import { Button } from '../../components/Button'
import { Section } from '../../components/Section'
import { SummaryList, type SummaryItem } from '../../components/SummaryList'
import {
  deletePurchaseOrder,
  downloadPurchaseOrderPdf,
  getPurchaseOrder,
} from '../../lib/api/purchaseOrders'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { useAuth } from '../../lib/auth/AuthContext'
import { formatAmount } from '../../lib/format/currency'
import { formatDate } from '../../lib/format/date'
import type { PurchaseOrderStatus } from '../../types/purchaseOrders'
import styles from './PurchaseOrderDetailPage.module.css'

const STATUS_TONE: Record<PurchaseOrderStatus, 'neutral' | 'success' | 'warning' | 'accent' | 'danger'> = {
  draft: 'neutral',
  sent: 'warning',
  authorized: 'success',
  cancelled: 'danger',
}

const STATUS_LABEL: Record<PurchaseOrderStatus, string> = {
  draft: 'Borrador',
  sent: 'Enviada',
  authorized: 'Autorizada',
  cancelled: 'Cancelada',
}

export function PurchaseOrderDetailPage() {
  const { purchaseOrderId } = useParams()
  const id = Number(purchaseOrderId)
  const navigate = useNavigate()
  const { user } = useAuth()
  const isAdmin = user?.roles.includes('admin') ?? false

  const { data: order, error, isLoading } = useApiQuery(
    () => getPurchaseOrder(id),
    [id],
  )

  const [pdfUrl, setPdfUrl] = useState<string | null>(null)
  const [pdfError, setPdfError] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)
  const [isDeleting, setIsDeleting] = useState(false)
  const confirmDialogRef = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    if (!Number.isFinite(id)) return
    let objectUrl: string | null = null
    let cancelled = false

    downloadPurchaseOrderPdf(id)
      .then((blob) => {
        if (cancelled) return
        objectUrl = URL.createObjectURL(blob)
        setPdfUrl(objectUrl)
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setPdfError(err instanceof Error ? err.message : 'No se pudo generar el PDF.')
        }
      })

    return () => {
      cancelled = true
      if (objectUrl) URL.revokeObjectURL(objectUrl)
    }
  }, [id])

  function handleDownload() {
    if (!pdfUrl || !order) return
    const link = document.createElement('a')
    link.href = pdfUrl
    link.download = `orden-compra-${order.orderNumber}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
  }

  async function handleConfirmDelete() {
    setIsDeleting(true)
    setActionError(null)
    try {
      await deletePurchaseOrder(id)
      confirmDialogRef.current?.close()
      navigate('/purchase-orders')
    } catch (err) {
      setActionError(
        err instanceof Error ? err.message : 'No se pudo eliminar la orden de compra.',
      )
      setIsDeleting(false)
    }
  }

  if (isLoading) {
    return (
      <main className={styles.state}>
        <p className={styles.muted}>Cargando…</p>
      </main>
    )
  }

  if (error || !order) {
    return (
      <main className={styles.state}>
        <p className={styles.error}>{error?.message ?? 'No se encontró la orden.'}</p>
        <LinkButton variant="secondary" to="/purchase-orders">
          Volver al historial
        </LinkButton>
      </main>
    )
  }

  const item = order.items[0]

  const generalItems: SummaryItem[] = [
    { label: 'Número de orden', value: order.orderNumber, mono: true },
    { label: 'Contrato', value: order.contractNumber ?? '—', mono: true },
    { label: 'Fecha de orden', value: formatDate(order.issuedOn), mono: true },
    {
      label: 'Fecha programada de pago',
      value: formatDate(order.scheduledPaymentDate),
      mono: true,
    },
    { label: 'Solicitó', value: order.requestedBy },
  ]

  const endUserItems: SummaryItem[] = [
    { label: 'Nombre', value: order.endUser.fullName },
    { label: 'RFC', value: order.endUser.taxId, mono: true },
    {
      label: 'Tipo de persona',
      value:
        order.endUser.personType === 'PM'
          ? 'PM — Persona moral'
          : 'PFAE — Persona física con actividades empresariales',
    },
  ]

  const supplierItems: SummaryItem[] = [
    { label: 'Razón social', value: order.supplier.legalName },
    { label: 'RFC', value: order.supplier.taxId, mono: true },
    {
      label: 'Domicilio',
      value: order.supplier.address?.split('|').join(', ') ?? '—',
    },
    {
      label: 'Asesor',
      value: order.supplier.advisor
        ? `${order.supplier.advisor.name}${order.supplier.advisor.email ? ` · ${order.supplier.advisor.email}` : ''}`
        : '—',
    },
    { label: 'Ejecutivo', value: order.supplier.executive?.name ?? '—' },
  ]

  const billingItems: SummaryItem[] = [
    { label: 'Razón social', value: order.billingEntity.legalName },
    { label: 'RFC', value: order.billingEntity.taxId, mono: true },
    {
      label: 'Régimen fiscal',
      value: `${order.billingEntity.taxRegime.code} — ${order.billingEntity.taxRegime.name}`,
    },
    { label: 'Domicilio fiscal', value: order.billingEntity.address?.split('|').join(', ') ?? '—' },
    { label: 'Correo', value: order.billingEntity.email ?? '—' },
  ]

  const paymentItems: SummaryItem[] = [
    { label: 'Método de pago', value: `${order.paymentMethod.code} ${order.paymentMethod.name}` },
    { label: 'Forma de pago', value: `${order.paymentTerm.code} ${order.paymentTerm.name}` },
    { label: 'Uso de CFDI', value: `${order.cfdiUsage.code} ${order.cfdiUsage.name}` },
  ]

  const equipmentItems: SummaryItem[] = [
    { label: 'Marca', value: item?.brand ?? '—' },
    { label: 'Modelo', value: item?.model ?? '—' },
    { label: 'Versión', value: item?.version ?? '—' },
    { label: 'Año modelo', value: item?.modelYear ?? '—', mono: true },
    { label: 'Color', value: item?.color ?? '—' },
    { label: 'No. de serie', value: item?.serialNumber ?? '—', mono: true },
    { label: 'Equipo', value: item?.equipment ?? '—' },
    {
      label: 'Link de la imagen',
      value: item?.imageUrl ? (
        <a href={item.imageUrl} target="_blank" rel="noreferrer">
          Ver imagen
        </a>
      ) : (
        '—'
      ),
    },
  ]

  return (
    <>
      <AppBar
        title={`Orden de compra ${order.orderNumber}`}
        subtitle={`Emitida el ${formatDate(order.issuedOn)} por ${order.requestedBy}`}
        actions={
          <>
            {isAdmin && (
              <LinkButton variant="secondary" to={`/purchase-orders/${order.id}/editar`}>
                <PencilIcon size={16} />
                <span>Editar</span>
              </LinkButton>
            )}
            {isAdmin && (
              <Button
                variant="secondary"
                onClick={() => {
                  setActionError(null)
                  confirmDialogRef.current?.showModal()
                }}
              >
                <TrashIcon size={16} />
                <span>Eliminar</span>
              </Button>
            )}
            <Button variant="accent" onClick={handleDownload} disabled={!pdfUrl}>
              <DownloadIcon size={16} />
              <span>Descargar PDF</span>
            </Button>
          </>
        }
      />

      <main className={styles.main}>
        <Link className={styles.back} to="/purchase-orders">
          <ArrowLeftIcon size={14} />
          Historial de órdenes
        </Link>

        {actionError && (
          <p className={styles.error} role="alert">
            {actionError}
          </p>
        )}

        <div className={styles.headline}>
          <h2 className={styles.orderTitle}>Orden {order.orderNumber}</h2>
          <Badge tone={STATUS_TONE[order.status]}>{STATUS_LABEL[order.status]}</Badge>
        </div>

        <div className={styles.layout}>
          <div className={styles.details}>
            <Section title="Datos generales">
              <SummaryList items={generalItems} columns={2} />
            </Section>

            <Section title="Usuario final">
              <SummaryList items={endUserItems} />
            </Section>

            <Section title="Proveedor">
              <SummaryList items={supplierItems} columns={2} />
            </Section>

            <Section title="Facturar a">
              <SummaryList items={billingItems} columns={2} />
            </Section>

            <Section title="Pago y CFDI">
              <SummaryList items={paymentItems} columns={2} />
            </Section>

            <Section title="Ficha del equipo">
              <SummaryList items={equipmentItems} columns={2} />
            </Section>

            <Section title="Importes">
              <table className={styles.amounts}>
                <thead>
                  <tr>
                    <th>Cantidad</th>
                    <th>Precio/Uni.</th>
                    <th>Total</th>
                  </tr>
                </thead>
                <tbody>
                  {order.items.map((line, index) => (
                    <tr key={index}>
                      <td className={styles.mono}>{line.quantity}</td>
                      <td className={`${styles.mono} ${styles.amount}`}>
                        {formatAmount(line.unitPrice)}
                      </td>
                      <td className={`${styles.mono} ${styles.amount}`}>
                        {formatAmount(line.lineTotal)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              <dl className={styles.totals}>
                <div>
                  <dt>Subtotal</dt>
                  <dd className={styles.mono}>{formatAmount(order.subtotal)}</dd>
                </div>
                <div>
                  <dt>Descuento</dt>
                  <dd className={styles.mono}>{formatAmount(order.discount)}</dd>
                </div>
                <div className={styles.totalRow}>
                  <dt>Total</dt>
                  <dd className={styles.total}>{formatAmount(order.total)} MXN</dd>
                </div>
              </dl>
            </Section>
          </div>

          <aside className={styles.preview}>
            <Section title="Vista previa del PDF">
              {pdfError && (
                <p className={styles.error}>
                  {pdfError} El PDF se arma en el servidor con el logo y la imagen del equipo
                  descargados de sus links web.
                </p>
              )}
              {!pdfUrl && !pdfError && <p className={styles.muted}>Generando el PDF…</p>}
              {pdfUrl && (
                <object data={pdfUrl} type="application/pdf" className={styles.pdfFrame}>
                  <p>
                    Tu navegador no puede mostrar el PDF.{' '}
                    <a href={pdfUrl} download={`orden-compra-${order.orderNumber}.pdf`}>
                      Descárgalo aquí
                    </a>
                    .
                  </p>
                </object>
              )}
            </Section>
          </aside>
        </div>
      </main>

      <dialog
        ref={confirmDialogRef}
        className={styles.dialog}
        aria-labelledby="delete-order-title"
      >
        <h2 id="delete-order-title" className={styles.dialogTitle}>
          ¿Eliminar la orden {order.orderNumber}?
        </h2>
        <p className={styles.dialogText}>
          La orden se borra de la base de datos y su PDF deja de estar disponible. Esta acción no
          se puede deshacer.
        </p>
        <div className={styles.dialogActions}>
          <button
            type="button"
            data-variant="ghost"
            autoFocus
            onClick={() => confirmDialogRef.current?.close()}
          >
            Cancelar
          </button>
          <button
            type="button"
            data-variant="danger"
            disabled={isDeleting}
            onClick={handleConfirmDelete}
          >
            {isDeleting ? 'Eliminando…' : 'Eliminar'}
          </button>
        </div>
      </dialog>
    </>
  )
}
