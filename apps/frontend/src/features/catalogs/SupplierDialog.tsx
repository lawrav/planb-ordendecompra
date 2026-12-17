import { useState } from 'react'
import { Modal } from '../../components/Modal'
import { createSupplier, updateSupplier } from '../../lib/api/catalogs'
import type { CatalogSupplier, SupplierInput } from '../../types/catalogs'
import { AddressFields, RequiredMark } from './AddressFields'
import styles from './CatalogsPage.module.css'

interface SupplierDialogProps {
  /** Whether the dialog is open. */
  open: boolean
  /** Supplier being edited; null when a new one is captured. */
  supplier: CatalogSupplier | null
  /** Called when the user dismisses the dialog. */
  onClose: () => void
  /** Called after the supplier is saved. */
  onSaved: () => void
}

/** Alta y edición de un proveedor del catálogo. */
export function SupplierDialog({ open, supplier, onClose, onSaved }: SupplierDialogProps) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      title={supplier ? `Editar ${supplier.legalName}` : 'Nuevo proveedor'}
      description="El proveedor queda disponible de inmediato en la captura de la orden de compra. Si el asesor no existe en el catálogo, se registra con ese nombre."
    >
      <SupplierForm
        key={`${open}-${supplier?.id ?? 'new'}`}
        supplier={supplier}
        onClose={onClose}
        onSaved={onSaved}
      />
    </Modal>
  )
}

interface SupplierFormProps {
  supplier: CatalogSupplier | null
  onClose: () => void
  onSaved: () => void
}

/** Formulario del proveedor; se monta de nuevo en cada apertura. */
function SupplierForm({ supplier, onClose, onSaved }: SupplierFormProps) {
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const input: SupplierInput = {
      legalName: String(form.get('legalName') ?? '').trim(),
      taxId: String(form.get('taxId') ?? '').trim(),
      advisorName: String(form.get('advisorName') ?? '').trim(),
      phone: String(form.get('phone') ?? '').trim() || undefined,
      email: String(form.get('email') ?? '').trim() || undefined,
      address: {
        street: String(form.get('street') ?? '').trim(),
        streetNumber: String(form.get('streetNumber') ?? '').trim(),
        interior: String(form.get('interior') ?? '').trim() || undefined,
        neighborhood: String(form.get('neighborhood') ?? '').trim(),
        postalCode: String(form.get('postalCode') ?? '').trim(),
        city: String(form.get('city') ?? '').trim(),
        state: String(form.get('state') ?? '').trim(),
        country: String(form.get('country') ?? '').trim(),
      },
    }

    setSaving(true)
    setError(null)
    try {
      if (supplier) {
        await updateSupplier(supplier.id, input)
      } else {
        await createSupplier(input)
      }
      onSaved()
      onClose()
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'No se pudo guardar el proveedor',
      )
    } finally {
      setSaving(false)
    }
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      {error && (
        <p className={styles.error} role="alert">
          {error}
        </p>
      )}

      <div className={styles.fieldRow}>
        <div className={styles.field}>
          <label htmlFor="supplier-legal-name" className={styles.label}>
            Razón social <RequiredMark />
          </label>
          <input
            id="supplier-legal-name"
            name="legalName"
            type="text"
            maxLength={255}
            defaultValue={supplier?.legalName ?? ''}
            required
          />
        </div>
        <div className={styles.field}>
          <label htmlFor="supplier-tax-id" className={styles.label}>
            RFC <RequiredMark />
          </label>
          <input
            id="supplier-tax-id"
            name="taxId"
            type="text"
            maxLength={13}
            minLength={12}
            pattern="[A-Za-zÑ&0-9]{12,13}"
            title="El RFC tiene 12 o 13 caracteres."
            autoComplete="off"
            autoCapitalize="characters"
            spellCheck={false}
            defaultValue={supplier?.taxId ?? ''}
            required
          />
        </div>
      </div>

      <div className={`${styles.fieldRow} ${styles.contactRow}`}>
        <div className={styles.field}>
          <label htmlFor="supplier-advisor" className={styles.label}>
            Asesor <RequiredMark />
          </label>
          <input
            id="supplier-advisor"
            name="advisorName"
            type="text"
            maxLength={150}
            defaultValue={supplier?.advisor?.name ?? ''}
            required
          />
        </div>
        <div className={styles.field}>
          <label htmlFor="supplier-phone" className={styles.label}>
            Teléfono
          </label>
          <input
            id="supplier-phone"
            name="phone"
            type="tel"
            autoComplete="tel"
            maxLength={50}
            defaultValue={supplier?.phone ?? ''}
          />
        </div>
        <div className={styles.field}>
          <label htmlFor="supplier-email" className={styles.label}>
            Correo
          </label>
          <input
            id="supplier-email"
            name="email"
            type="email"
            autoComplete="email"
            maxLength={255}
            defaultValue={supplier?.email ?? ''}
          />
        </div>
      </div>

      <AddressFields defaultAddress={supplier?.address} />

      <div className={styles.dialogActions}>
        <button type="button" data-variant="ghost" autoFocus onClick={onClose}>
          Cancelar
        </button>
        <button type="submit" data-variant="primary" disabled={saving}>
          {saving ? 'Guardando…' : 'Guardar'}
        </button>
      </div>
    </form>
  )
}
