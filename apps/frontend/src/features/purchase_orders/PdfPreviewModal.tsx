import { useEffect, useId, useRef } from 'react'
import { Button } from '../../components/Button'
import { CloseIcon, DownloadIcon } from '../../app/icons'
import styles from './PdfPreviewModal.module.css'

interface PdfPreviewModalProps {
  open: boolean
  /** Number of the order, shown in the download file name. */
  orderNumber: string
  /** Object URL of the generated PDF. */
  pdfUrl: string | null
  error: string | null
  onClose: () => void
}

/**
 * Vista previa del PDF oficial: muestra el documento generado por el servidor
 * y permite descargarlo.
 */
export function PdfPreviewModal({
  open,
  orderNumber,
  pdfUrl,
  error,
  onClose,
}: PdfPreviewModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  const titleId = useId()

  useEffect(() => {
    const dialog = dialogRef.current
    if (!dialog) return
    if (open && !dialog.open) {
      dialog.showModal()
    }
    if (!open && dialog.open) {
      dialog.close()
    }
  }, [open])

  function handleDownload() {
    if (!pdfUrl) return
    const link = document.createElement('a')
    link.href = pdfUrl
    link.download = `orden-compra-${orderNumber}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
  }

  return (
    <dialog
      ref={dialogRef}
      className={styles.dialog}
      aria-labelledby={titleId}
      onClose={onClose}
    >
      <div className={styles.panel}>
        <header className={styles.header}>
          <h2 id={titleId} className={styles.title}>
            Vista previa — Orden de compra oficial
          </h2>
          <button
            type="button"
            className={styles.close}
            aria-label="Cerrar vista previa"
            autoFocus
            onClick={() => dialogRef.current?.close()}
          >
            <CloseIcon size={18} />
          </button>
        </header>

        <div className={styles.body}>
          {error && <p className={styles.error}>{error}</p>}
          {!error && !pdfUrl && <p className={styles.muted}>Generando el PDF…</p>}
          {pdfUrl && (
            <object data={pdfUrl} type="application/pdf" className={styles.frame}>
              <p>
                Tu navegador no puede mostrar el PDF.{' '}
                <a href={pdfUrl} download={`orden-compra-${orderNumber}.pdf`}>
                  Descárgalo aquí
                </a>
                .
              </p>
            </object>
          )}
        </div>

        <footer className={styles.footer}>
          <Button variant="accent" onClick={handleDownload} disabled={!pdfUrl}>
            <DownloadIcon size={16} />
            Descargar PDF oficial
          </Button>
        </footer>
      </div>
    </dialog>
  )
}
