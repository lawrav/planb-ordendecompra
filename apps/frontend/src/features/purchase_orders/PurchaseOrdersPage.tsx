import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { AppBar } from '../../app/AppBar'
import { ArrowRightIcon, PencilIcon, PlusIcon, SearchIcon } from '../../app/icons'
import { LinkButton } from '../../app/LinkButton'
import { Badge } from '../../components/Badge'
import { Button } from '../../components/Button'
import { listPurchaseOrders } from '../../lib/api/purchaseOrders'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { useAuth } from '../../lib/auth/AuthContext'
import { formatAmount } from '../../lib/format/currency'
import { formatDate } from '../../lib/format/date'
import type { PurchaseOrderStatus } from '../../types/purchaseOrders'
import styles from './PurchaseOrdersPage.module.css'

const PAGE_SIZE = 20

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

export function PurchaseOrdersPage() {
  const { user } = useAuth()
  const isAdmin = user?.roles.includes('admin') ?? false
  const [queryInput, setQueryInput] = useState('')
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState<PurchaseOrderStatus | ''>('')
  const [page, setPage] = useState(1)

  useEffect(() => {
    const timeout = setTimeout(() => {
      setPage(1)
      setQuery(queryInput.trim())
    }, 300)
    return () => clearTimeout(timeout)
  }, [queryInput])

  const { data, error, isLoading } = useApiQuery(
    () =>
      listPurchaseOrders({
        q: query || undefined,
        status: status === '' ? undefined : status,
        page,
        size: PAGE_SIZE,
      }),
    [query, status, page],
  )

  const totalPages = data ? Math.max(1, Math.ceil(data.totalItems / data.size)) : 1

  return (
    <>
      <AppBar
        title="Órdenes de compra"
        subtitle="Historial de órdenes capturadas"
        actions={
          <LinkButton variant="primary" to="/purchase-orders/nueva">
            <PlusIcon size={16} />
            <span>Nueva orden</span>
          </LinkButton>
        }
      />

      <main className={styles.main}>
        <div className={styles.toolbar}>
          <div className={styles.search}>
            <span className={styles.searchIcon} aria-hidden="true">
              <SearchIcon size={16} />
            </span>
            <input
              className={styles.filter}
              type="search"
              placeholder="Buscar por número de orden, contrato o cliente final…"
              aria-label="Buscar órdenes de compra"
              value={queryInput}
              onChange={(event) => setQueryInput(event.target.value)}
            />
          </div>
          <select
            className={styles.statusFilter}
            aria-label="Filtrar por estatus"
            value={status}
            onChange={(event) => {
              setPage(1)
              setStatus(event.target.value as PurchaseOrderStatus | '')
            }}
          >
            <option value="">Todos los estatus</option>
            {Object.entries(STATUS_LABEL).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </div>

        {error && (
          <p className={styles.error} role="alert">
            {error.message}
          </p>
        )}
        {isLoading && <p className={styles.muted}>Cargando…</p>}

        {data && (
          <>
            <div
              className={styles.tableWrapper}
              tabIndex={0}
              role="region"
              aria-label="Órdenes de compra"
            >
              <table className={styles.table}>
                <thead>
                  <tr>
                    <th>Número</th>
                    <th>Fecha</th>
                    <th>Cliente final</th>
                    <th>Equipo</th>
                    <th className={styles.amount}>Total</th>
                    <th>Estatus</th>
                    <th>
                      <span className={styles.srOnly}>Acciones</span>
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((order) => (
                    <tr key={order.id}>
                      <td className={styles.mono}>{order.orderNumber}</td>
                      <td className={styles.mono}>{formatDate(order.issuedOn)}</td>
                      <td>{order.endUserName}</td>
                      <td>{order.equipment || '—'}</td>
                      <td className={`${styles.mono} ${styles.amount}`}>
                        {formatAmount(order.total)}
                      </td>
                      <td>
                        <Badge tone={STATUS_TONE[order.status]}>{STATUS_LABEL[order.status]}</Badge>
                      </td>
                      <td className={styles.actions}>
                        {isAdmin && (
                          <Link
                            className={styles.actionLink}
                            to={`/purchase-orders/${order.id}/editar`}
                            aria-label={`Editar la orden ${order.orderNumber}`}
                            title={`Editar la orden ${order.orderNumber}`}
                          >
                            <PencilIcon size={14} />
                          </Link>
                        )}
                        <Link className={styles.actionLink} to={`/purchase-orders/${order.id}`}>
                          Ver orden
                          <ArrowRightIcon size={14} />
                        </Link>
                      </td>
                    </tr>
                  ))}
                  {data.items.length === 0 && (
                    <tr>
                      <td colSpan={7} className={styles.muted}>
                        No hay órdenes que coincidan con la búsqueda.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            <div className={styles.pagination}>
              <Button size="sm" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
                Anterior
              </Button>
              <span>
                Página {data.page} de {totalPages}
              </span>
              <Button size="sm" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>
                Siguiente
              </Button>
            </div>
          </>
        )}
      </main>
    </>
  )
}
