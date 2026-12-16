import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { AlertIcon } from '../../app/icons'
import { Button } from '../../components/Button'
import { TextField } from '../../components/TextField'
import logo from '../../assets/planb-logo.png'
import { useAuth } from '../../lib/auth/AuthContext'
import styles from './LoginPage.module.css'

export function LoginPage() {
  const { login, isAuthenticated } = useAuth()
  const navigate = useNavigate()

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
      navigate('/', { replace: true })
    } catch {
      setError('Usuario o contraseña inválidos')
    } finally {
      setIsSubmitting(false)
    }
  }

  /* Con la sesión activa la primera pantalla siempre es el inicio. */
  if (isAuthenticated) return <Navigate to="/" replace />

  return (
    <main className={styles.page}>
      <div className={styles.card}>
        <img src={logo} alt="Plan b) Arrendadora" className={styles.logo} height={40} />

        <div className={styles.heading}>
          <h1 className={styles.title}>Iniciar sesión</h1>
          <p className={styles.lead}>Accede con tu cuenta de Plan b) Arrendadora.</p>
        </div>

        <form className={styles.form} onSubmit={handleSubmit}>
          <TextField
            label="Usuario"
            name="username"
            type="text"
            autoComplete="username"
            autoCorrect="off"
            autoCapitalize="off"
            spellCheck={false}
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            required
          />

          <TextField
            label="Contraseña"
            name="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />

          {error && (
            <p className={styles.error} role="alert">
              <AlertIcon size={16} />
              {error}
            </p>
          )}

          <Button type="submit" variant="primary" disabled={isSubmitting}>
            {isSubmitting ? 'Entrando…' : 'Iniciar sesión'}
          </Button>
        </form>
      </div>
    </main>
  )
}
