import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { LinkButton } from '../../app/LinkButton'
import { Badge } from '../../components/Badge'
import { Button } from '../../components/Button'
import { Card } from '../../components/Card'
import { downloadPurchaseOrderPdf, getPurchaseOrder } from '../../lib/api/purchaseOrders'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { formatAmount } from '../../lib/format/currency'
import { formatDate } from '../../lib/format/date'
import type { PurchaseOrderStatus } from '../../types/purchaseOrders'
import styles from './PurchaseOrderDetailPage.module.css'

const STATUS_TONE: Record<PurchaseOrderStatus, 'neutral' | 'success' | 'accent' | 'danger'> = {
  draft: 'neutral',
  sent: 'accent',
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

  const { data: order, error, isLoading } = useApiQuery(
    () => getPurchaseOrder(id),
    [id],
  )

  const [pdfUrl, setPdfUrl] = useState<string | null>(null)
  const [pdfError, setPdfError] = useState<string | null>(null)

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

  if (isLoading) {
    return (
      <section className={styles.container}>
        <p className={styles.muted}>Cargando…</p>
      </section>
    )
  }

  if (error || !order) {
    return (
      <section className={styles.container}>
        <p className={styles.error}>{error?.message ?? 'No se encontró la orden.'}</p>
        <LinkButton variant="ghost" to="/purchase-orders">
          Volver al historial
        </LinkButton>
      </section>
    )
  }

  const item = order.items[0]

  return (
    <section className={styles.container}>
      <header className={styles.header}>
        <div>
          <Link className={styles.back} to="/purchase-orders">
            ← Historial de órdenes
          </Link>
          <h1>Orden de compra {order.orderNumber}</h1>
          <p className={styles.lead}>
            Emitida el {formatDate(order.issuedOn)} por {order.requestedBy}.
          </p>
        </div>
        <div className={styles.headerActions}>
          <Badge tone={STATUS_TONE[order.status]}>{STATUS_LABEL[order.status]}</Badge>
          <Button variant="primary" onClick={handleDownload} disabled={!pdfUrl}>
            Descargar PDF
          </Button>
        </div>
      </header>

      <div className={styles.layout}>
        <div className={styles.details}>
          <Card className={styles.section}>
            <h2 className={styles.sectionTitle}>Cliente final</h2>
            <dl className={styles.data}>
              <div>
                <dt>Nombre</dt>
                <dd>
                  ({order.endUser.personType}) {order.endUser.fullName}
                </dd>
              </div>
              <div>
                <dt>RFC</dt>
                <dd className="mono">{order.endUser.taxId}</dd>
              </div>
              <div>
                <dt>Número de contrato</dt>
                <dd className="mono">{order.endUser.contractNumber ?? '—'}</dd>
              </div>
            </dl>
          </Card>

          <Card className={styles.section}>
            <h2 className={styles.sectionTitle}>Proveedor</h2>
            <dl className={styles.data}>
              <div>
                <dt>Razón social</dt>
                <dd>{order.supplier.legalName}</dd>
              </div>
              <div>
                <dt>RFC</dt>
                <dd className="mono">{order.supplier.taxId}</dd>
              </div>
              <div>
                <dt>Contrato</dt>
                <dd className="mono">{order.supplier.contractNumber ?? '—'}</dd>
              </div>
              <div>
                <dt>Teléfono</dt>
                <dd className="mono">{order.supplier.phone ?? '—'}</dd>
              </div>
              <div>
                <dt>Asesor</dt>
                <dd>
                  {order.supplier.advisor?.name ?? '—'}
                  {order.supplier.advisor?.email && (
                    <span className={styles.secondary}> · {order.supplier.advisor.email}</span>
                  )}
                </dd>
              </div>
              <div>
                <dt>Ejecutivo</dt>
                <dd>{order.supplier.executive?.name ?? '—'}</dd>
              </div>
            </dl>
          </Card>

          <Card className={styles.section}>
            <h2 className={styles.sectionTitle}>Facturar a</h2>
            <dl className={styles.data}>
              <div>
                <dt>Razón social</dt>
                <dd>{order.billingEntity.legalName}</dd>
              </div>
              <div>
                <dt>RFC</dt>
                <dd className="mono">{order.billingEntity.taxId}</dd>
              </div>
              <div>
                <dt>Régimen fiscal</dt>
                <dd>
                  {order.billingEntity.taxRegime.code} {order.billingEntity.taxRegime.name}
                </dd>
              </div>
              <div>
                <dt>Domicilio fiscal</dt>
                <dd>{order.billingEntity.address?.split('|').join(', ') ?? '—'}</dd>
              </div>
              <div>
                <dt>Correo</dt>
                <dd>{order.billingEntity.email ?? '—'}</dd>
              </div>
            </dl>
          </Card>

          <Card className={styles.section}>
            <h2 className={styles.sectionTitle}>Pago y CFDI</h2>
            <dl className={styles.data}>
              <div>
                <dt>Método de pago</dt>
                <dd>
                  {order.paymentMethod.code} {order.paymentMethod.name}
                </dd>
              </div>
              <div>
                <dt>Forma de pago</dt>
                <dd>
                  {order.paymentTerm.code} {order.paymentTerm.name}
                </dd>
              </div>
              <div>
                <dt>Uso de CFDI</dt>
                <dd>
                  {order.cfdiUsage.code} {order.cfdiUsage.name}
                </dd>
              </div>
              <div>
                <dt>Fecha programada de pago</dt>
                <dd className="mono">{formatDate(order.scheduledPaymentDate)}</dd>
              </div>
            </dl>
          </Card>

          <Card className={styles.section}>
            <h2 className={styles.sectionTitle}>Ficha del equipo</h2>
            <dl className={styles.data}>
              <div>
                <dt>Marca</dt>
                <dd>{item?.brand}</dd>
              </div>
              <div>
                <dt>Unidad</dt>
                <dd>{item?.model}</dd>
              </div>
              <div>
                <dt>Versión</dt>
                <dd>{item?.version}</dd>
              </div>
              <div>
                <dt>Año modelo</dt>
                <dd className="mono">{item?.modelYear}</dd>
              </div>
              <div>
                <dt>Color</dt>
                <dd>{item?.color}</dd>
              </div>
              <div>
                <dt>No. de serie</dt>
                <dd className="mono">{item?.serialNumber}</dd>
              </div>
              <div>
                <dt>Equipo</dt>
                <dd>{item?.equipment}</dd>
              </div>
              <div>
                <dt>Link de la imagen</dt>
                <dd>
                  <a href={item?.imageUrl} target="_blank" rel="noreferrer">
                    Ver imagen
                  </a>
                </dd>
              </div>
            </dl>
          </Card>

          <Card className={styles.section}>
            <h2 className={styles.sectionTitle}>Importes</h2>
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
                    <td className="mono">{line.quantity}</td>
                    <td className={`mono ${styles.amount}`}>{formatAmount(line.unitPrice)}</td>
                    <td className={`mono ${styles.amount}`}>{formatAmount(line.lineTotal)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <dl className={styles.totals}>
              <div>
                <dt>Subtotal</dt>
                <dd className="mono">{formatAmount(order.subtotal)}</dd>
              </div>
              <div>
                <dt>Descuento</dt>
                <dd className="mono">{formatAmount(order.discount)}</dd>
              </div>
              <div>
                <dt>Base imponible</dt>
                <dd className="mono">{formatAmount(order.taxableAmount)}</dd>
              </div>
              <div>
                <dt>IVA (16 %)</dt>
                <dd className="mono">{formatAmount(order.taxAmount)}</dd>
              </div>
              <div className={styles.totalRow}>
                <dt>Total</dt>
                <dd className="mono">{formatAmount(order.total)}</dd>
              </div>
            </dl>
          </Card>
        </div>

        <Card className={styles.preview}>
          <h2 className={styles.sectionTitle}>Vista previa del PDF</h2>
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
        </Card>
      </div>
    </section>
  )
}
