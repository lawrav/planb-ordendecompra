import { Link } from 'react-router-dom'
import { AppBar } from '../../app/AppBar'
import { ArrowRightIcon } from '../../app/icons'
import { getAccessibleModules } from '../../app/modules'
import logo from '../../assets/planb-logo.png'
import { useAuth } from '../../lib/auth/AuthContext'
import styles from './HomePage.module.css'

export function HomePage() {
  const { user, isAuthenticated } = useAuth()
  const modules = getAccessibleModules(user)

  if (!isAuthenticated) {
    return (
      <main className={styles.page}>
        <div className={styles.authCard}>
          <img src={logo} alt="Plan b) Arrendadora" className={styles.authLogo} height={44} />
          <h1 className={styles.authTitle}>Plan b) Arrendadora</h1>
          <p className={styles.lead}>
            Captura y emite órdenes de compra de activos para la arrendadora.
          </p>
          <Link className={styles.cta} to="/login">
            Iniciar sesión
          </Link>
        </div>
      </main>
    )
  }

  return (
    <>
      <AppBar title="Inicio" subtitle="Plan b) Arrendadora" />

      <main className={styles.main}>
        <div className={styles.hero}>
          <h2 className={styles.greeting}>Hola, {user?.username}</h2>
          <p className={styles.lead}>
            {modules.length > 0
              ? 'Elige un módulo para empezar.'
              : 'Tu cuenta todavía no tiene módulos disponibles.'}
          </p>
        </div>

        {modules.length > 0 && (
          <ul className={styles.grid}>
            {modules.map((module) => {
              const ModuleIcon = module.icon
              return (
                <li key={module.path}>
                  <Link to={module.path} className={styles.card}>
                    <span className={styles.cardIcon}>
                      <ModuleIcon size={20} />
                    </span>
                    <h3 className={styles.cardTitle}>{module.title}</h3>
                    <p className={styles.cardText}>{module.description}</p>
                    <span className={styles.cardCta}>
                      Abrir módulo
                      <ArrowRightIcon size={14} />
                    </span>
                  </Link>
                </li>
              )
            })}
          </ul>
        )}
      </main>
    </>
  )
}
