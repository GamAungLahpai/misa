import { useEffect, useRef, useState } from 'react'
import { X } from 'lucide-react'

export default function ConfirmDialog({ action, onClose, onConfirm }) {
  const dialog = useRef(null)
  const [value, setValue] = useState(action.session.title)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const rename = action.type === 'rename'

  useEffect(() => {
    const element = dialog.current
    const previousFocus = document.activeElement
    element.showModal()
    element.querySelector('[data-initial-focus]')?.focus()
    return () => { element.close(); previousFocus?.focus() }
  }, [])

  async function submit(event) {
    event.preventDefault()
    if (busy || (rename && !value.trim())) return
    setBusy(true)
    setError('')
    try {
      await onConfirm(value)
      onClose()
    } catch (failure) {
      setError(failure.message)
      setBusy(false)
    }
  }

  return (
    <dialog ref={dialog} className="confirm-dialog" aria-labelledby="dialog-title" aria-describedby="dialog-description"
      onCancel={(event) => { event.preventDefault(); if (!busy) onClose() }}
      onClick={(event) => { if (event.target === event.currentTarget && !busy) onClose() }}>
      <form onSubmit={submit}>
        <div className="flex items-center justify-between gap-4">
          <h2 id="dialog-title">{rename ? 'Rename conversation' : 'Delete conversation?'}</h2>
          <button type="button" className="icon-button" aria-label="Close dialog" onClick={onClose} disabled={busy}><X size={18} /></button>
        </div>
        <p id="dialog-description">{rename ? 'Choose a name that is easy to find later.' : `“${action.session.title}” and its messages will be deleted. This cannot be undone.`}</p>
        {rename && <label className="dialog-label">Conversation name
          <input data-initial-focus value={value} onChange={(event) => setValue(event.target.value)} maxLength={100} disabled={busy} />
        </label>}
        {error && <p className="error-text" role="alert">{error}</p>}
        <div className="dialog-actions">
          <button type="button" className="secondary-button" data-initial-focus={!rename ? true : undefined} onClick={onClose} disabled={busy}>Cancel</button>
          <button type="submit" className={rename ? 'primary-button' : 'danger-button'} disabled={busy || (rename && !value.trim())}>
            {busy ? 'Please wait…' : rename ? 'Save name' : 'Delete'}
          </button>
        </div>
      </form>
    </dialog>
  )
}
