import { useState } from 'react'
import { Modal } from '../../components/Modal'
import { createBillingEntity, updateBillingEntity } from '../../lib/api/catalogs'
import type { BillingEntityInput, CatalogBillingEntity } from '../../types/catalogs'
import type { CodedCatalogEntry } from '../../types/purchaseOrders'
import { AddressFields, RequiredMark } from './AddressFields'
import styles from './CatalogsPage.module.css'

interface BillingEntityDialogProps {
  /** Whether the dialog is open. */
  open: boolean
  /** Company being edited; null when a new one is captured. */
  entity: CatalogBillingEntity | null
  /** Tax regimes of the SAT, chosen from the catalog. */
  taxRegimes: CodedCatalogEntry[]
  /** Called when the user dismisses the dialog. */
  onClose: () => void
  /** Called after the company is saved. */
  onSaved: () => void
}

/** Alta y edición de una empresa que factura. */
export function BillingEntityDialog({
  open,
  entity,
  taxRegimes,
  onClose,
  onSaved,
}: BillingEntityDialogProps) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      title={entity ? `Editar ${entity.legalName}` : 'Nueva empresa'}
      description="Son los datos fiscales que se imprimen en el bloque «Facturar a» de la orden."
    >
      <BillingEntityForm
        key={`${open}-${entity?.id ?? 'new'}`}
        entity={entity}
        taxRegimes={taxRegimes}
        onClose={onClose}
        onSaved={onSaved}
      />
    </Modal>
  )
}

interface BillingEntityFormProps {
  entity: CatalogBillingEntity | null
  taxRegimes: CodedCatalogEntry[]
  onClose: () => void
  onSaved: () => void
}

/** Formulario de la empresa; se monta de nuevo en cada apertura. */
function BillingEntityForm({
  entity,
  taxRegimes,
  onClose,
  onSaved,
}: BillingEntityFormProps) {
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const input: BillingEntityInput = {
      legalName: String(form.get('legalName') ?? '').trim(),
      taxId: String(form.get('taxId') ?? '').trim(),
      taxRegimeId: Number(form.get('taxRegimeId') ?? 0),
      email: String(form.get('email') ?? '').trim(),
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
      if (entity) {
        await updateBillingEntity(entity.id, input)
      } else {
        await createBillingEntity(input)
      }
      onSaved()
      onClose()
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'No se pudo guardar la empresa',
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
          <label htmlFor="entity-legal-name" className={styles.label}>
            Razón social <RequiredMark />
          </label>
          <input
            id="entity-legal-name"
            name="legalName"
            type="text"
            maxLength={255}
            defaultValue={entity?.legalName ?? ''}
            required
          />
        </div>
        <div className={styles.field}>
          <label htmlFor="entity-tax-id" className={styles.label}>
            RFC <RequiredMark />
          </label>
          <input
            id="entity-tax-id"
            name="taxId"
            type="text"
            maxLength={13}
            minLength={12}
            pattern="[A-Za-zÑ&0-9]{12,13}"
            title="El RFC tiene 12 o 13 caracteres."
            autoComplete="off"
            autoCapitalize="characters"
            spellCheck={false}
            defaultValue={entity?.taxId ?? ''}
            required
          />
        </div>
      </div>

      <div className={styles.fieldRow}>
        <div className={styles.field}>
          <label htmlFor="entity-tax-regime" className={styles.label}>
            Régimen fiscal <RequiredMark />
          </label>
          <select
            id="entity-tax-regime"
            name="taxRegimeId"
            defaultValue={entity?.taxRegime.id ?? ''}
            required
          >
            <option value="">Selecciona un régimen…</option>
            {taxRegimes.map((regime) => (
              <option key={regime.id} value={regime.id}>
                {regime.code} — {regime.name}
              </option>
            ))}
          </select>
        </div>
        <div className={styles.field}>
          <label htmlFor="entity-email" className={styles.label}>
            Correo <RequiredMark />
          </label>
          <input
            id="entity-email"
            name="email"
            type="email"
            autoComplete="email"
            maxLength={255}
            defaultValue={entity?.email ?? ''}
            required
          />
        </div>
      </div>

      <AddressFields defaultAddress={entity?.address} />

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
