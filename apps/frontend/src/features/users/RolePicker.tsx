import { useId, useState } from 'react'
import type { Role } from '../../types/users'
import styles from './UsersPage.module.css'

interface RolePickerProps {
  availableRoles: Role[]
  defaultSelected?: string[]
}

/**
 * Elige el rol de la cuenta. La aplicación tiene dos roles: `admin` (todos los
 * permisos) y `ventas` (capturar órdenes y consultar el historial).
 */
export function RolePicker({ availableRoles, defaultSelected = [] }: RolePickerProps) {
  const selectId = useId()
  const [selected, setSelected] = useState(defaultSelected[0] ?? '')

  return (
    <div className={styles.field}>
      <label htmlFor={selectId} className={styles.roleLabel}>
        Rol
      </label>

      <select
        id={selectId}
        name="roles"
        value={selected}
        onChange={(event) => setSelected(event.target.value)}
        required
      >
        <option value="">Selecciona un rol…</option>
        {availableRoles.map((role) => (
          <option key={role.name} value={role.name}>
            {role.name}
          </option>
        ))}
      </select>

      <p className={styles.hint}>
        El rol admin tiene todos los permisos; el rol ventas solo captura órdenes y consulta el
        historial.
      </p>
    </div>
  )
}
