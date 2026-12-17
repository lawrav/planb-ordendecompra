import { useEffect, useId, useRef, type ReactNode } from 'react'
import styles from './Modal.module.css'

interface ModalProps {
  /** Whether the modal is open. */
  open: boolean
  /** Called when the user dismisses the modal. */
  onClose: () => void
  /** Heading of the modal. */
  title: string
  /** Secondary line under the heading. */
  description?: string
  children: ReactNode
}

/**
 * Modal dialog of the design system, built on the native `<dialog>` element:
 * it gives the top layer, the focus containment, the inert page and the Esc
 * dismissal without rebuilding them by hand.
 */
export function Modal({ open, onClose, title, description, children }: ModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  const titleId = useId()

  useEffect(() => {
    const dialog = dialogRef.current
    if (!dialog) return
    if (open && !dialog.open) dialog.showModal()
    if (!open && dialog.open) dialog.close()
  }, [open])

  return (
    <dialog
      ref={dialogRef}
      className={styles.dialog}
      aria-labelledby={titleId}
      onCancel={(event) => {
        // Esc is handled here so the parent stays the only owner of the state.
        event.preventDefault()
        onClose()
      }}
    >
      <h2 id={titleId} className={styles.title}>
        {title}
      </h2>
      {description && <p className={styles.description}>{description}</p>}
      <div className={styles.body}>{children}</div>
    </dialog>
  )
}
