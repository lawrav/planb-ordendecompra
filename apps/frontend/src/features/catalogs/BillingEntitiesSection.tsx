import { useEffect, useState } from 'react'
import { PlusIcon, SearchIcon } from '../../app/icons'
import { listBillingEntities, listTaxRegimes } from '../../lib/api/catalogs'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { formatAddress } from '../../lib/format/address'
import type { CatalogBillingEntity } from '../../types/catalogs'
import { BillingEntityDialog } from './BillingEntityDialog'
import styles from './CatalogsPage.module.css'

/** Listado de empresas que facturan con su buscador y el alta y la edición. */
export function BillingEntitiesSection() {
  const [queryInput, setQueryInput] = useState('')
  const [query, setQuery] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editing, setEditing] = useState<CatalogBillingEntity | null>(null)

  // Debounce the filter input so each keystroke doesn't trigger a request.
  useEffect(() => {
    const timeout = setTimeout(() => setQuery(queryInput.trim()), 300)
    return () => clearTimeout(timeout)
  }, [queryInput])

  const { data, error, isLoading } = useApiQuery(
    () => listBillingEntities(query || undefined),
    [query, refreshKey],
  )
  const { data: taxRegimesData } = useApiQuery(listTaxRegimes, [])
  const taxRegimes = taxRegimesData?.items ?? []

  function openCreateDialog() {
    setEditing(null)
    setDialogOpen(true)
  }

  function openEditDialog(entity: CatalogBillingEntity) {
    setEditing(entity)
    setDialogOpen(true)
  }

  return (
    <>
      <div className={styles.toolbar}>
        <div className={styles.search}>
          <span className={styles.searchIcon} aria-hidden="true">
            <SearchIcon size={16} />
          </span>
          <input
            className={styles.filter}
            type="search"
            placeholder="Filtrar por razón social o RFC…"
            aria-label="Filtrar empresas por razón social o RFC"
            value={queryInput}
            onChange={(event) => setQueryInput(event.target.value)}
          />
        </div>
        <button type="button" data-variant="primary" onClick={openCreateDialog}>
          <PlusIcon size={16} />
          <span>Nueva empresa</span>
        </button>
      </div>

      {isLoading && <p className={styles.muted}>Cargando…</p>}
      {error && <p className={styles.error}>{error.message}</p>}

      {data && (
        <div
          className={styles.tableWrapper}
          tabIndex={0}
          role="region"
          aria-label="Empresas que facturan"
        >
          <table className={`${styles.table} ${styles.labelsEntities}`}>
            <thead>
              <tr>
                <th>Razón social</th>
                <th>RFC</th>
                <th>Régimen fiscal</th>
                <th>Correo</th>
                <th>
                  <span className={styles.srOnly}>Acciones</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((entity) => (
                <tr key={entity.id}>
                  <td className={styles.nameCell}>
                    {entity.legalName}
                    <span className={styles.subtle}>{formatAddress(entity.address)}</span>
                  </td>
                  <td className={styles.mono}>{entity.taxId}</td>
                  <td>
                    {entity.taxRegime.code} — {entity.taxRegime.name}
                  </td>
                  <td>{entity.email ?? '—'}</td>
                  <td className={styles.actions}>
                    <button
                      type="button"
                      data-size="sm"
                      onClick={() => openEditDialog(entity)}
                    >
                      Editar
                    </button>
                  </td>
                </tr>
              ))}
              {data.items.length === 0 && (
                <tr>
                  <td colSpan={5} className={styles.muted}>
                    No hay empresas que coincidan con la búsqueda.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      <BillingEntityDialog
        open={dialogOpen}
        entity={editing}
        taxRegimes={taxRegimes}
        onClose={() => setDialogOpen(false)}
        onSaved={() => setRefreshKey((key) => key + 1)}
      />
    </>
  )
}
