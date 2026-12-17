import historyIcon from '../assets/icon-history.png'
import newOrderIcon from '../assets/icon-neworder.png'
import catalogsIcon from '../assets/icon-catalogs.svg'
import styles from './module-icons.module.css'

interface ModuleIconProps {
  /** Side of the square box, in pixels. */
  size?: number
}

/** Icono propio de un módulo, dibujado como archivo PNG. */
function PngIcon({ src, size = 20 }: ModuleIconProps & { src: string }) {
  return <img src={src} alt="" width={size} height={size} className={styles.icon} />
}

/** «Nueva orden de compra». */
export function NewOrderIcon(props: ModuleIconProps) {
  return <PngIcon src={newOrderIcon} {...props} />
}

/** «Órdenes de compra». */
export function OrdersHistoryIcon(props: ModuleIconProps) {
  return <PngIcon src={historyIcon} {...props} />
}

/** «Catálogos». */
export function CatalogsIcon(props: ModuleIconProps) {
  return <PngIcon src={catalogsIcon} {...props} />
}
