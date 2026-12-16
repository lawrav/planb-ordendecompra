import { useEffect, useId, useRef, useState } from 'react'
import { AppBar } from '../../app/AppBar'
import { PlusIcon, SearchIcon, TrashIcon } from '../../app/icons'
import { createUser, deleteUser, listRoles, listUsers, updateUser } from '../../lib/api/users'
import { useApiQuery } from '../../lib/api/useApiQuery'
import { useAuth } from '../../lib/auth/AuthContext'
import { formatDateTime } from '../../lib/format/date'
import type { Role, User } from '../../types/users'
import { RolePicker } from './RolePicker'
import styles from './UsersPage.module.css'
import {
  EMAIL_MAX_LENGTH,
  FULL_NAME_HINT,
  FULL_NAME_MAX_LENGTH,
  PASSWORD_HINT,
  PASSWORD_MAX_LENGTH,
  PASSWORD_MIN_LENGTH,
  PASSWORD_PATTERN,
  USERNAME_HINT,
  USERNAME_MAX_LENGTH,
  USERNAME_MIN_LENGTH,
  USERNAME_PATTERN,
} from './validation'

const PAGE_SIZE = 10

export function UsersPage() {
  const { user: currentUser } = useAuth()
  const isAdmin = currentUser?.roles.includes('admin') ?? false

  const [nameInput, setNameInput] = useState('')
  const [name, setName] = useState('')
  const [page, setPage] = useState(1)
  const [refreshKey, setRefreshKey] = useState(0)
  const [createFormKey, setCreateFormKey] = useState(0)
  const [actionError, setActionError] = useState<string | null>(null)

  // Debounce the filter input so each keystroke doesn't trigger a request.
  useEffect(() => {
    const timeout = setTimeout(() => {
      setPage(1)
      setName(nameInput.trim())
    }, 300)
    return () => clearTimeout(timeout)
  }, [nameInput])

  const { data, error, isLoading } = useApiQuery(
    () => listUsers({ name: name || undefined, page, size: PAGE_SIZE }),
    [name, page, refreshKey],
  )

  // Only admins can assign roles, so only they need the list of available roles.
  const { data: rolesData } = useApiQuery(
    () => (isAdmin ? listRoles() : Promise.resolve({ items: [] as Role[] })),
    [isAdmin],
  )
  const availableRoles = rolesData?.items ?? []

  const createDialogRef = useRef<HTMLDialogElement>(null)
  const editDialogRef = useRef<HTMLDialogElement>(null)
  const confirmDialogRef = useRef<HTMLDialogElement>(null)
  const [editingUser, setEditingUser] = useState<User | null>(null)
  const [deletingUser, setDeletingUser] = useState<User | null>(null)

  function refresh() {
    setRefreshKey((key) => key + 1)
  }

  function openCreateDialog() {
    setActionError(null)
    createDialogRef.current?.showModal()
  }

  function openEditDialog(user: User) {
    setActionError(null)
    setEditingUser(user)
    editDialogRef.current?.showModal()
  }

  function openDeleteDialog(user: User) {
    setActionError(null)
    setDeletingUser(user)
    confirmDialogRef.current?.showModal()
  }

  async function handleCreateSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    try {
      await createUser({
        username: String(form.get('username') ?? ''),
        fullName: String(form.get('fullName') ?? '').trim() || undefined,
        email: String(form.get('email') ?? '') || undefined,
        password: String(form.get('password') ?? ''),
        roles: form.getAll('roles').map(String),
      })
      createDialogRef.current?.close()
      setCreateFormKey((key) => key + 1)
      refresh()
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'No se pudo crear el usuario')
    }
  }

  async function handleEditSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!editingUser) return
    const form = new FormData(event.currentTarget)
    const email = String(form.get('email') ?? '')
    const password = String(form.get('password') ?? '')
    try {
      await updateUser(editingUser.id, {
        fullName: String(form.get('fullName') ?? '').trim(),
        email: email || undefined,
        password: password || undefined,
        roles: isAdmin ? form.getAll('roles').map(String) : undefined,
      })
      editDialogRef.current?.close()
      setEditingUser(null)
      refresh()
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'No se pudo actualizar el usuario')
    }
  }

  async function handleConfirmDelete() {
    if (!deletingUser) return
    try {
      await deleteUser(deletingUser.id)
      confirmDialogRef.current?.close()
      setDeletingUser(null)
      refresh()
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'No se pudo eliminar el usuario')
    }
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.totalItems / data.size)) : 1

  return (
    <>
      <AppBar
        title="Usuarios"
        subtitle="Cuentas, roles y permisos del equipo"
        actions={
          isAdmin ? (
            <button type="button" data-variant="primary" onClick={openCreateDialog}>
              <PlusIcon size={16} />
              <span>Nuevo usuario</span>
            </button>
          ) : undefined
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
              placeholder="Filtrar por usuario…"
              aria-label="Filtrar por usuario"
              value={nameInput}
              onChange={(e) => setNameInput(e.target.value)}
            />
          </div>
        </div>

        {actionError && (
          <p className={styles.error} role="alert">
            {actionError}
          </p>
        )}

        {isLoading && <p className={styles.muted}>Cargando…</p>}
        {error && <p className={styles.error}>{error.message}</p>}

        {data && (
          <>
            <div
              className={styles.tableWrapper}
              tabIndex={0}
              role="region"
              aria-label="Usuarios"
            >
              <table className={styles.table}>
                <thead>
                  <tr>
                    <th>Usuario</th>
                    <th>Correo</th>
                    <th>Rol</th>
                    <th>Alta</th>
                    <th>
                      <span className={styles.srOnly}>Acciones</span>
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((user) => (
                    <tr key={user.id}>
                      <td className={styles.username}>
                        {user.username}
                        {user.fullName && (
                          <span className={styles.fullName}>{user.fullName}</span>
                        )}
                      </td>
                      <td className={user.email ? undefined : styles.muted}>{user.email ?? '—'}</td>
                      <td>
                        {user.roles.length === 0 ? (
                          <span className={styles.muted}>—</span>
                        ) : (
                          <ul className={styles.pills}>
                            {user.roles.map((role) => (
                              <li key={role} className={styles.pill}>
                                {role}
                              </li>
                            ))}
                          </ul>
                        )}
                      </td>
                      <td className={styles.muted}>{formatDateTime(user.createdAt)}</td>
                      <td className={styles.actions}>
                        {(isAdmin || currentUser?.userId === user.id) && (
                          <button
                            type="button"
                            data-size="sm"
                            onClick={() => openEditDialog(user)}
                          >
                            Editar
                          </button>
                        )}
                        {isAdmin && currentUser?.userId !== user.id && (
                          <button
                            type="button"
                            data-size="sm"
                            data-variant="ghost"
                            className={styles.iconButton}
                            aria-label={`Eliminar a ${user.username}`}
                            title={`Eliminar a ${user.username}`}
                            onClick={() => openDeleteDialog(user)}
                          >
                            <TrashIcon size={15} />
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                  {data.items.length === 0 && (
                    <tr>
                      <td colSpan={5} className={styles.muted}>
                        No hay usuarios que coincidan con la búsqueda.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            <div className={styles.pagination}>
              <button
                type="button"
                data-size="sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => p - 1)}
              >
                Anterior
              </button>
              <span>
                Página {data.page} de {totalPages}
              </span>
              <button
                type="button"
                data-size="sm"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => p + 1)}
              >
                Siguiente
              </button>
            </div>
          </>
        )}
      </main>

      <dialog ref={createDialogRef} className={styles.dialog} aria-labelledby="create-user-title">
        <h2 id="create-user-title" className={styles.dialogTitle}>
          Nuevo usuario
        </h2>
        <p className={styles.requiredNote}>
          <RequiredMark /> Required fields
        </p>
        <form key={createFormKey} className={styles.form} onSubmit={handleCreateSubmit}>
          <UserFormFields showRoles showUsername showPassword availableRoles={availableRoles} />
          <div className={styles.dialogActions}>
            <button
              type="button"
              data-variant="ghost"
              autoFocus
              onClick={() => createDialogRef.current?.close()}
            >
              Cancelar
            </button>
            <button type="submit" data-variant="primary">
              Crear
            </button>
          </div>
        </form>
      </dialog>

      <dialog ref={editDialogRef} className={styles.dialog} aria-labelledby="edit-user-title">
        <h2 id="edit-user-title" className={styles.dialogTitle}>
          Editar {editingUser?.username}
        </h2>
        <form
          className={styles.form}
          onSubmit={handleEditSubmit}
          key={editingUser?.id ?? 'none'}
        >
          <UserFormFields
            showRoles={isAdmin}
            showUsername={false}
            showPassword
            passwordRequired={false}
            defaultEmail={editingUser?.email ?? ''}
            defaultFullName={editingUser?.fullName ?? ''}
            availableRoles={availableRoles}
            selectedRoles={editingUser?.roles ?? []}
          />
          <div className={styles.dialogActions}>
            <button
              type="button"
              data-variant="ghost"
              autoFocus
              onClick={() => {
                editDialogRef.current?.close()
                setEditingUser(null)
              }}
            >
              Cancelar
            </button>
            <button type="submit" data-variant="primary">
              Guardar
            </button>
          </div>
        </form>
      </dialog>

      <dialog
        ref={confirmDialogRef}
        className={styles.dialog}
        aria-labelledby="delete-user-title"
      >
        <h2 id="delete-user-title" className={styles.dialogTitle}>
          ¿Eliminar a {deletingUser?.username}?
        </h2>
        <p className={styles.dialogText}>
          El usuario se borra de la base de datos y ya no podrá iniciar sesión. Las órdenes que
          haya capturado se conservan con su nombre. Esta acción no se puede deshacer.
        </p>
        <div className={styles.dialogActions}>
          <button
            type="button"
            data-variant="ghost"
            autoFocus
            onClick={() => {
              confirmDialogRef.current?.close()
              setDeletingUser(null)
            }}
          >
            Cancelar
          </button>
          <button type="button" data-variant="danger" onClick={handleConfirmDelete}>
            Eliminar
          </button>
        </div>
      </dialog>
    </>
  )
}

interface UserFormFieldsProps {
  showUsername?: boolean
  showPassword?: boolean
  showRoles?: boolean
  passwordRequired?: boolean
  defaultEmail?: string
  defaultFullName?: string
  availableRoles?: Role[]
  selectedRoles?: string[]
}

function UserFormFields({
  showUsername = false,
  showPassword = false,
  showRoles = false,
  passwordRequired = true,
  defaultEmail = '',
  defaultFullName = '',
  availableRoles = [],
  selectedRoles = [],
}: UserFormFieldsProps) {
  const usernameId = useId()
  const fullNameId = useId()
  const emailId = useId()
  const passwordId = useId()
  const usernameHintId = useId()
  const fullNameHintId = useId()
  const emailHintId = useId()
  const passwordHintId = useId()

  return (
    <>
      {showUsername && (
        <div className={styles.field}>
          <label htmlFor={usernameId} className={styles.label}>
            Usuario <RequiredMark />
          </label>
          <input
            id={usernameId}
            name="username"
            type="text"
            autoComplete="username"
            autoCorrect="off"
            autoCapitalize="off"
            spellCheck={false}
            minLength={USERNAME_MIN_LENGTH}
            maxLength={USERNAME_MAX_LENGTH}
            pattern={USERNAME_PATTERN}
            title={USERNAME_HINT}
            aria-describedby={usernameHintId}
            required
          />
          <p id={usernameHintId} className={styles.hint}>
            {USERNAME_HINT}
          </p>
        </div>
      )}
      <div className={styles.field}>
        <label htmlFor={fullNameId} className={styles.label}>
          Nombre completo
        </label>
        <input
          id={fullNameId}
          name="fullName"
          type="text"
          autoComplete="name"
          maxLength={FULL_NAME_MAX_LENGTH}
          defaultValue={defaultFullName}
          aria-describedby={fullNameHintId}
        />
        <p id={fullNameHintId} className={styles.hint}>
          {FULL_NAME_HINT}
        </p>
      </div>
      <div className={styles.field}>
        <label htmlFor={emailId} className={styles.label}>
          Correo
        </label>
        <input
          id={emailId}
          name="email"
          type="email"
          autoComplete="email"
          maxLength={EMAIL_MAX_LENGTH}
          defaultValue={defaultEmail}
          aria-describedby={emailHintId}
        />
        <p id={emailHintId} className={styles.hint}>
          Debe ser un correo electrónico válido, por ejemplo nombre@ejemplo.com.
        </p>
      </div>
      {showPassword && (
        <div className={styles.field}>
          <label htmlFor={passwordId} className={styles.label}>
            Contraseña{passwordRequired ? ' ' : ' (déjala vacía para conservarla) '}
            {passwordRequired && <RequiredMark />}
          </label>
          <input
            id={passwordId}
            name="password"
            type="password"
            autoComplete="new-password"
            minLength={PASSWORD_MIN_LENGTH}
            maxLength={PASSWORD_MAX_LENGTH}
            pattern={PASSWORD_PATTERN}
            title={PASSWORD_HINT}
            aria-describedby={passwordHintId}
            required={passwordRequired}
          />
          <p id={passwordHintId} className={styles.hint}>
            {PASSWORD_HINT}
          </p>
        </div>
      )}
      {showRoles && <RolePicker availableRoles={availableRoles} defaultSelected={selectedRoles} />}
    </>
  )
}

function RequiredMark() {
  return (
    <span className={styles.required} aria-hidden="true">
      *
    </span>
  )
}
