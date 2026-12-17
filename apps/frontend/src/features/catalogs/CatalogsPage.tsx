import { NavLink } from 'react-router-dom'
import { AppBar } from '../../app/AppBar'
import { BillingEntitiesSection } from './BillingEntitiesSection'
import { SuppliersSection } from './SuppliersSection'
import styles from './CatalogsPage.module.css'

interface CatalogsPageProps {
  /** Section of the module that is open. */
  section: 'suppliers' | 'billing-entities'
}

/**
 * Módulo «Catálogos»: los proveedores y las empresas que facturan los captura
 * el administrador desde la aplicación.
 */
export function CatalogsPage({ section }: CatalogsPageProps) {
  return (
    <>
      <AppBar
        title="Catálogos"
        subtitle="Proveedores y empresas que facturan"
      />

      <main className={styles.main}>
        <nav className={styles.tabs} aria-label="Secciones de catálogos">
          <NavLink
            to="/catalogs/suppliers"
            className={({ isActive }) =>
              [styles.tab, isActive ? styles.tabActive : ''].filter(Boolean).join(' ')
            }
          >
            Proveedores
          </NavLink>
          <NavLink
            to="/catalogs/billing-entities"
            className={({ isActive }) =>
              [styles.tab, isActive ? styles.tabActive : ''].filter(Boolean).join(' ')
            }
          >
            Empresas
          </NavLink>
        </nav>

        {section === 'suppliers' ? <SuppliersSection /> : <BillingEntitiesSection />}
      </main>
    </>
  )
}
