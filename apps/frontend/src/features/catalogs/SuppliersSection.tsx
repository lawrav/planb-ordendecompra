import { useEffect, useState } from 'react'
import { PlusIcon, SearchIcon } from '../../app/icons'
import { listSuppliers } from '../../lib/api/catalogs'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { formatAddress } from '../../lib/format/address'
import type { CatalogSupplier } from '../../types/catalogs'
import { SupplierDialog } from './SupplierDialog'
import styles from './CatalogsPage.module.css'

/** Listado de proveedores con su buscador y el alta y la edición. */
export function SuppliersSection() {
  const [queryInput, setQueryInput] = useState('')
  const [query, setQuery] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editing, setEditing] = useState<CatalogSupplier | null>(null)

  // Debounce the filter input so each keystroke doesn't trigger a request.
  useEffect(() => {
    const timeout = setTimeout(() => setQuery(queryInput.trim()), 300)
    return () => clearTimeout(timeout)
  }, [queryInput])

  const { data, error, isLoading } = useApiQuery(
    () => listSuppliers(query || undefined),
    [query, refreshKey],
  )

  function openCreateDialog() {
    setEditing(null)
    setDialogOpen(true)
  }

  function openEditDialog(supplier: CatalogSupplier) {
    setEditing(supplier)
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
            aria-label="Filtrar proveedores por razón social o RFC"
            value={queryInput}
            onChange={(event) => setQueryInput(event.target.value)}
          />
        </div>
        <button type="button" data-variant="primary" onClick={openCreateDialog}>
          <PlusIcon size={16} />
          <span>Nuevo proveedor</span>
        </button>
      </div>

      {isLoading && <p className={styles.muted}>Cargando…</p>}
      {error && <p className={styles.error}>{error.message}</p>}

      {data && (
        <div
          className={styles.tableWrapper}
          tabIndex={0}
          role="region"
          aria-label="Proveedores"
        >
          <table className={`${styles.table} ${styles.labelsSuppliers}`}>
            <thead>
              <tr>
                <th>Razón social</th>
                <th>RFC</th>
                <th>Asesor</th>
                <th>Contacto</th>
                <th>
                  <span className={styles.srOnly}>Acciones</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((supplier) => (
                <tr key={supplier.id}>
                  <td className={styles.nameCell}>
                    {supplier.legalName}
                    <span className={styles.subtle}>{formatAddress(supplier.address)}</span>
                  </td>
                  <td className={styles.mono}>{supplier.taxId}</td>
                  <td>{supplier.advisor?.name ?? '—'}</td>
                  <td className={styles.contact}>
                    <span className={styles.mono}>{supplier.phone ?? '—'}</span>
                    <span className={styles.subtle}>{supplier.email ?? '—'}</span>
                  </td>
                  <td className={styles.actions}>
                    <button
                      type="button"
                      data-size="sm"
                      onClick={() => openEditDialog(supplier)}
                    >
                      Editar
                    </button>
                  </td>
                </tr>
              ))}
              {data.items.length === 0 && (
                <tr>
                  <td colSpan={5} className={styles.muted}>
                    No hay proveedores que coincidan con la búsqueda.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      <SupplierDialog
        open={dialogOpen}
        supplier={editing}
        onClose={() => setDialogOpen(false)}
        onSaved={() => setRefreshKey((key) => key + 1)}
      />
    </>
  )
}
