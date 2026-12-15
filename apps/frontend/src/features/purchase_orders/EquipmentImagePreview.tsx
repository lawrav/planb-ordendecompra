import { useState } from 'react'
import { ImageIcon } from '../../app/icons'
import styles from './EquipmentImagePreview.module.css'

interface EquipmentImagePreviewProps {
  /** Link web de la imagen del equipo. */
  url: string
}

/**
 * Vista previa de la imagen del equipo: muestra la foto que se incrustará en
 * la ficha del PDF oficial y avisa cuando el link no se puede consultar.
 */
export function EquipmentImagePreview({ url }: EquipmentImagePreviewProps) {
  const [loadedUrl, setLoadedUrl] = useState<string | null>(null)
  const [failedUrl, setFailedUrl] = useState<string | null>(null)

  const status = !url
    ? 'idle'
    : failedUrl === url
      ? 'error'
      : loadedUrl === url
        ? 'ready'
        : 'loading'

  return (
    <div className={styles.wrapper}>
      <div className={styles.frame}>
        {url && status !== 'error' && (
          <img
            key={url}
            src={url}
            alt="Vista previa del equipo"
            className={styles.image}
            onLoad={() => setLoadedUrl(url)}
            onError={() => setFailedUrl(url)}
          />
        )}

        {status === 'idle' && (
          <div className={styles.placeholder}>
            <ImageIcon size={24} />
            <p>Pega el link web de la imagen para ver la vista previa.</p>
          </div>
        )}

        {status === 'loading' && (
          <div className={styles.placeholder}>
            <span className={styles.spinner} aria-hidden="true" />
            <p>Cargando la vista previa…</p>
          </div>
        )}

        {status === 'error' && (
          <div className={styles.placeholder}>
            <ImageIcon size={24} />
            <p>No se pudo cargar la imagen. Verifica que el link sea público.</p>
          </div>
        )}
      </div>
      <p className={styles.caption}>
        Esta imagen se incrustará en la ficha del equipo del PDF oficial.
      </p>
    </div>
  )
}
