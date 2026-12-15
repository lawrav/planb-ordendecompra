import { Link } from 'react-router-dom'
import { getAccessibleModules } from '../../app/modules'
import { useAuth } from '../../lib/auth/AuthContext'
import styles from './HomePage.module.css'

export function HomePage() {
  const { user, isAuthenticated } = useAuth()
  const modules = getAccessibleModules(user)

  return (
    <section className={styles.container}>
      <h1>Hola{user ? `, ${user.username}` : ''}</h1>

      {!isAuthenticated && (
        <>
          <p className={styles.lead}>Inicia sesión para entrar a los módulos de la aplicación.</p>
          <Link className={styles.cta} to="/login">
            Iniciar sesión
          </Link>
        </>
      )}

      {isAuthenticated && modules.length === 0 && (
        <p className={styles.lead}>Tu cuenta todavía no tiene módulos disponibles.</p>
      )}

      {modules.length > 0 && (
        <>
          <p className={styles.lead}>Elige un módulo para empezar.</p>
          <ul className={styles.grid}>
            {modules.map((module) => (
              <li key={module.path}>
                <Link to={module.path} className={styles.cardLink}>
                  <article className={styles.card}>
                    <h2>{module.title}</h2>
                    <p>{module.description}</p>
                  </article>
                </Link>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  )
}
