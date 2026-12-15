import { useId, useState } from 'react'
import type { Role } from '../../types/users'
import styles from './UsersPage.module.css'

interface RolePickerProps {
  availableRoles: Role[]
  defaultSelected?: string[]
}

/** Los roles seleccionados se muestran como píldoras; el desplegable agrega los demás. */
export function RolePicker({ availableRoles, defaultSelected = [] }: RolePickerProps) {
  const selectId = useId()
  const [selected, setSelected] = useState<string[]>(defaultSelected)
  const remainingRoles = availableRoles.filter((role) => !selected.includes(role.name))

  return (
    <div className={styles.field}>
      <label htmlFor={selectId} className={styles.roleLabel}>
        Roles
      </label>

      <ul className={styles.roleSelected} aria-label="Roles seleccionados">
        {selected.length === 0 && <li className={`${styles.roleEmpty} ${styles.muted}`}>Sin roles asignados</li>}
        {selected.map((name) => (
          <li key={name} className={styles.rolePill}>
            <input type="hidden" name="roles" value={name} />
            {name}
            <button
              type="button"
              aria-label={`Quitar el role ${name}`}
              onClick={() => setSelected((current) => current.filter((role) => role !== name))}
            >
              ×
            </button>
          </li>
        ))}
      </ul>

      <select
        id={selectId}
        value=""
        disabled={remainingRoles.length === 0}
        onChange={(event) => {
          const name = event.target.value
          if (name) setSelected((current) => [...current, name])
        }}
      >
        <option value="">{remainingRoles.length === 0 ? 'Todos los roles asignados' : 'Agregar un role…'}</option>
        {remainingRoles.map((role) => (
          <option key={role.name} value={role.name}>
            {role.name}
          </option>
        ))}
      </select>
    </div>
  )
}
