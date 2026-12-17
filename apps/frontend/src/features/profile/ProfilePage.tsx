import { useState } from 'react'
import { AppBar } from '../../app/AppBar'
import { getCurrentUser } from '../../lib/api/currentUser'
import { updateUser } from '../../lib/api/users'
import { useApiQuery } from '../../lib/api/useApiQuery'
import {
  EMAIL_MAX_LENGTH,
  FULL_NAME_HINT,
  FULL_NAME_MAX_LENGTH,
  PASSWORD_HINT,
  PASSWORD_MAX_LENGTH,
  PASSWORD_MIN_LENGTH,
  PASSWORD_PATTERN,
} from '../users/validation'
import styles from './ProfilePage.module.css'

type Message = { kind: 'success' | 'error'; text: string }

/** Pantalla de perfil: el usuario consulta y actualiza sus propios datos. */
export function ProfilePage() {
  const [refreshKey, setRefreshKey] = useState(0)
  const { data: profile, error, isLoading } = useApiQuery(getCurrentUser, [refreshKey])

  return (
    <>
      <AppBar title="Mi perfil" subtitle="Tus datos y tu contraseña" />

      <main className={styles.main}>
        {isLoading && <p className={styles.muted}>Cargando…</p>}
        {error && <p className={styles.error}>{error.message}</p>}

        {profile && (
          <>
            <ProfileForm
              key={`${profile.id}-${refreshKey}`}
              userId={profile.id}
              fullName={profile.fullName ?? ''}
              email={profile.email ?? ''}
              username={profile.username}
              roles={profile.roles}
              onSaved={() => setRefreshKey((key) => key + 1)}
            />
            <PasswordForm userId={profile.id} />
          </>
        )}
      </main>
    </>
  )
}

interface ProfileFormProps {
  userId: number
  fullName: string
  email: string
  username: string
  roles: string[]
  onSaved: () => void
}

/** Nombre y correo del usuario. */
function ProfileForm({
  userId,
  fullName,
  email,
  username,
  roles,
  onSaved,
}: ProfileFormProps) {
  const [message, setMessage] = useState<Message | null>(null)
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setSaving(true)
    setMessage(null)
    try {
      await updateUser(userId, {
        fullName: String(form.get('fullName') ?? '').trim(),
        email: String(form.get('email') ?? '').trim() || undefined,
      })
      setMessage({ kind: 'success', text: 'Tus datos se actualizaron.' })
      onSaved()
    } catch (err) {
      setMessage({
        kind: 'error',
        text: err instanceof Error ? err.message : 'No se pudieron guardar tus datos',
      })
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className={styles.card}>
      <header className={styles.cardHeader}>
        <h2 className={styles.cardTitle}>Datos de la cuenta</h2>
        <p className={styles.cardDescription}>
          Tu nombre y tu correo; el usuario de acceso y los roles los define el
          administrador.
        </p>
      </header>

      <form className={styles.form} onSubmit={handleSubmit}>
        {message && (
          <p
            className={message.kind === 'success' ? styles.success : styles.error}
            role={message.kind === 'error' ? 'alert' : 'status'}
          >
            {message.text}
          </p>
        )}

        <div className={styles.field}>
          <label htmlFor="profile-full-name" className={styles.label}>
            Nombre completo
          </label>
          <input
            id="profile-full-name"
            name="fullName"
            type="text"
            autoComplete="name"
            maxLength={FULL_NAME_MAX_LENGTH}
            defaultValue={fullName}
            aria-describedby="profile-full-name-hint"
          />
          <p id="profile-full-name-hint" className={styles.hint}>
            {FULL_NAME_HINT}
          </p>
        </div>

        <div className={styles.field}>
          <label htmlFor="profile-email" className={styles.label}>
            Correo
          </label>
          <input
            id="profile-email"
            name="email"
            type="email"
            autoComplete="email"
            maxLength={EMAIL_MAX_LENGTH}
            defaultValue={email}
          />
        </div>

        <div className={styles.fieldRow}>
          <div className={styles.field}>
            <span className={styles.label}>Usuario de acceso</span>
            <p className={styles.readOnly}>{username}</p>
          </div>
          <div className={styles.field}>
            <span className={styles.label}>Roles</span>
            <ul className={styles.pills}>
              {roles.map((role) => (
                <li key={role} className={styles.pill}>
                  {role}
                </li>
              ))}
              {roles.length === 0 && <li className={styles.muted}>—</li>}
            </ul>
          </div>
        </div>

        <div className={styles.actions}>
          <button type="submit" data-variant="primary" disabled={saving}>
            {saving ? 'Guardando…' : 'Guardar cambios'}
          </button>
        </div>
      </form>
    </section>
  )
}

interface PasswordFormProps {
  userId: number
}

/** Cambio de contraseña del usuario. */
function PasswordForm({ userId }: PasswordFormProps) {
  const [message, setMessage] = useState<Message | null>(null)
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const currentPassword = String(form.get('currentPassword') ?? '')
    const newPassword = String(form.get('newPassword') ?? '')
    const repeatedPassword = String(form.get('repeatedPassword') ?? '')

    setMessage(null)
    if (newPassword !== repeatedPassword) {
      setMessage({
        kind: 'error',
        text: 'La contraseña nueva y su repetición no coinciden.',
      })
      return
    }

    setSaving(true)
    try {
      await updateUser(userId, { password: newPassword, currentPassword })
      event.currentTarget.reset()
      setMessage({ kind: 'success', text: 'Tu contraseña se actualizó.' })
    } catch (err) {
      setMessage({
        kind: 'error',
        text: err instanceof Error ? err.message : 'No se pudo cambiar la contraseña',
      })
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className={styles.card}>
      <header className={styles.cardHeader}>
        <h2 className={styles.cardTitle}>Cambiar la contraseña</h2>
        <p className={styles.cardDescription}>
          Necesitas confirmar tu contraseña actual. La sesión abierta sigue siendo válida.
        </p>
      </header>

      <form className={styles.form} onSubmit={handleSubmit}>
        {message && (
          <p
            className={message.kind === 'success' ? styles.success : styles.error}
            role={message.kind === 'error' ? 'alert' : 'status'}
          >
            {message.text}
          </p>
        )}

        <div className={styles.field}>
          <label htmlFor="profile-current-password" className={styles.label}>
            Contraseña actual
          </label>
          <input
            id="profile-current-password"
            name="currentPassword"
            type="password"
            autoComplete="current-password"
            required
          />
        </div>

        <div className={styles.fieldRow}>
          <div className={styles.field}>
            <label htmlFor="profile-new-password" className={styles.label}>
              Contraseña nueva
            </label>
            <input
              id="profile-new-password"
              name="newPassword"
              type="password"
              autoComplete="new-password"
              minLength={PASSWORD_MIN_LENGTH}
              maxLength={PASSWORD_MAX_LENGTH}
              pattern={PASSWORD_PATTERN}
              title={PASSWORD_HINT}
              required
            />
            <p className={styles.hint}>{PASSWORD_HINT}</p>
          </div>
          <div className={styles.field}>
            <label htmlFor="profile-repeated-password" className={styles.label}>
              Repite la contraseña nueva
            </label>
            <input
              id="profile-repeated-password"
              name="repeatedPassword"
              type="password"
              autoComplete="new-password"
              minLength={PASSWORD_MIN_LENGTH}
              maxLength={PASSWORD_MAX_LENGTH}
              required
            />
          </div>
        </div>

        <div className={styles.actions}>
          <button type="submit" data-variant="primary" disabled={saving}>
            {saving ? 'Guardando…' : 'Cambiar la contraseña'}
          </button>
        </div>
      </form>
    </section>
  )
}
