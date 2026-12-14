import { useId, useState } from 'react'
import type { Role } from '../../types/users'
import styles from './UsersPage.module.css'

interface RolePickerProps {
  availableRoles: Role[]
  defaultSelected?: string[]
}

/** Selected roles are shown as removable pills; a native select adds the remaining ones. */
export function RolePicker({ availableRoles, defaultSelected = [] }: RolePickerProps) {
  const selectId = useId()
  const [selected, setSelected] = useState<string[]>(defaultSelected)
  const remainingRoles = availableRoles.filter((role) => !selected.includes(role.name))

  return (
    <div className={styles.field}>
      <label htmlFor={selectId} className={styles.roleLabel}>
        Roles
      </label>

      <ul className={styles.roleSelected} aria-label="Selected roles">
        {selected.length === 0 && <li className={`${styles.roleEmpty} ${styles.muted}`}>No roles assigned</li>}
        {selected.map((name) => (
          <li key={name} className={styles.rolePill}>
            <input type="hidden" name="roles" value={name} />
            {name}
            <button
              type="button"
              aria-label={`Remove role ${name}`}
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
        <option value="">{remainingRoles.length === 0 ? 'All roles assigned' : 'Add a role…'}</option>
        {remainingRoles.map((role) => (
          <option key={role.name} value={role.name}>
            {role.name}
          </option>
        ))}
      </select>
    </div>
  )
}
