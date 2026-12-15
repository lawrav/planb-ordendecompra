import { useId, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../../lib/auth/AuthContext'
import styles from './LoginPage.module.css'

export function LoginPage() {
  const usernameId = useId()
  const passwordId = useId()
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault()
    setError(null)
    setIsSubmitting(true)
    try {
      await login(username, password)
      const from = (location.state as { from?: Location })?.from
      navigate(from ? `${from.pathname}${from.search}` : '/', { replace: true })
    } catch {
      setError('Usuario o contraseña inválidos')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section className={styles.container}>
      <h1>Iniciar sesión</h1>

      <form className={styles.form} onSubmit={handleSubmit}>
        <div className={styles.field}>
          <label htmlFor={usernameId}>Usuario</label>
          <input
            id={usernameId}
            name="username"
            type="text"
            autoComplete="username"
            autoCorrect="off"
            autoCapitalize="off"
            spellCheck={false}
            required
            value={username}
            onChange={(e) => setUsername(e.target.value)}
          />
        </div>

        <div className={styles.field}>
          <label htmlFor={passwordId}>Contraseña</label>
          <input
            id={passwordId}
            name="password"
            type="password"
            autoComplete="current-password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </div>

        {error && (
          <p className={styles.error} role="alert">
            {error}
          </p>
        )}

        <button type="submit" data-variant="primary" disabled={isSubmitting}>
          {isSubmitting ? 'Entrando…' : 'Iniciar sesión'}
        </button>
      </form>
    </section>
  )
}
