import { useId } from 'react'
import type { Address } from '../../types/purchaseOrders'
import styles from './CatalogsPage.module.css'

interface AddressFieldsProps {
  /** Address shown when the form opens; empty on a new record. */
  defaultAddress?: Address | null
  /** Country used when the record has no address yet. */
  defaultCountry?: string
}

/**
 * Domicilio fiscal por partes: es como lo guarda la base de datos y como lo
 * imprime el PDF oficial.
 */
export function AddressFields({ defaultAddress, defaultCountry = 'México' }: AddressFieldsProps) {
  const streetId = useId()
  const streetNumberId = useId()
  const interiorId = useId()
  const neighborhoodId = useId()
  const postalCodeId = useId()
  const cityId = useId()
  const stateId = useId()
  const countryId = useId()

  return (
    <>
      <div className={styles.fieldRow}>
        <div className={styles.field}>
          <label htmlFor={streetId} className={styles.label}>
            Calle <RequiredMark />
          </label>
          <input
            id={streetId}
            name="street"
            type="text"
            maxLength={255}
            defaultValue={defaultAddress?.street ?? ''}
            required
          />
        </div>
        <div className={styles.field}>
          <label htmlFor={streetNumberId} className={styles.label}>
            Número <RequiredMark />
          </label>
          <input
            id={streetNumberId}
            name="streetNumber"
            type="text"
            maxLength={50}
            defaultValue={defaultAddress?.streetNumber ?? ''}
            required
          />
        </div>
      </div>

      <div className={styles.fieldRow}>
        <div className={styles.field}>
          <label htmlFor={interiorId} className={styles.label}>
            Interior
          </label>
          <input
            id={interiorId}
            name="interior"
            type="text"
            maxLength={100}
            defaultValue={defaultAddress?.interior ?? ''}
          />
        </div>
        <div className={styles.field}>
          <label htmlFor={neighborhoodId} className={styles.label}>
            Colonia <RequiredMark />
          </label>
          <input
            id={neighborhoodId}
            name="neighborhood"
            type="text"
            maxLength={255}
            defaultValue={defaultAddress?.neighborhood ?? ''}
            required
          />
        </div>
      </div>

      <div className={styles.fieldRow}>
        <div className={styles.field}>
          <label htmlFor={postalCodeId} className={styles.label}>
            Código postal <RequiredMark />
          </label>
          <input
            id={postalCodeId}
            name="postalCode"
            type="text"
            inputMode="numeric"
            maxLength={20}
            defaultValue={defaultAddress?.postalCode ?? ''}
            required
          />
        </div>
        <div className={styles.field}>
          <label htmlFor={cityId} className={styles.label}>
            Ciudad <RequiredMark />
          </label>
          <input
            id={cityId}
            name="city"
            type="text"
            maxLength={120}
            defaultValue={defaultAddress?.city ?? ''}
            required
          />
        </div>
      </div>

      <div className={styles.fieldRow}>
        <div className={styles.field}>
          <label htmlFor={stateId} className={styles.label}>
            Estado <RequiredMark />
          </label>
          <input
            id={stateId}
            name="state"
            type="text"
            maxLength={120}
            defaultValue={defaultAddress?.state ?? ''}
            required
          />
        </div>
        <div className={styles.field}>
          <label htmlFor={countryId} className={styles.label}>
            País <RequiredMark />
          </label>
          <input
            id={countryId}
            name="country"
            type="text"
            maxLength={120}
            defaultValue={defaultAddress?.country ?? defaultCountry}
            required
          />
        </div>
      </div>
    </>
  )
}

/** Marca de campo obligatorio. */
export function RequiredMark() {
  return (
    <span className={styles.required} aria-hidden="true">
      *
    </span>
  )
}
