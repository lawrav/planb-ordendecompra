import { useParams } from 'react-router-dom'
import { LinkButton } from '../../app/LinkButton'
import { getPurchaseOrder } from '../../lib/api/purchaseOrders'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { PurchaseOrderFormPage } from './PurchaseOrderFormPage'
import styles from './PurchaseOrderDetailPage.module.css'

/**
 * Carga la orden que se va a editar y se la entrega al formulario. La orden
 * llega como dato inicial: el formulario no tiene que rellenar sus campos.
 */
export function PurchaseOrderEditPage() {
  const { purchaseOrderId } = useParams()
  const id = Number(purchaseOrderId)

  const { data: order, error, isLoading } = useApiQuery(
    () => getPurchaseOrder(id),
    [id],
  )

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

  return <PurchaseOrderFormPage order={order} />
}
