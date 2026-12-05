import { useLayoutEffect, useRef } from 'react'
import { ArrowUp } from 'lucide-react'

export default function ChatInput({ disabled, waiting, revealing, onSend, value, onChange, suggestion }) {
  const textarea = useRef(null)
  const composing = useRef(false)
  const sending = useRef(false)
  const count = Array.from(value.trim()).length
  const tooLong = count > 4000

  useLayoutEffect(() => {
    const element = textarea.current
    element.style.height = 'auto'
    element.style.height = `${Math.min(element.scrollHeight, 180)}px`
  }, [value])

  // Suggestions are editable prompts, not automatically submitted messages.
  useLayoutEffect(() => {
    if (!suggestion) return
    const element = textarea.current
    element.focus()
  }, [suggestion])

  async function submit(event) {
    event?.preventDefault()
    if (disabled || sending.current || !value.trim() || tooLong || composing.current) return
    sending.current = true
    const question = value
    onChange('')
    textarea.current?.focus()
    const result = await onSend(question)
    if (!result) onChange(question)
    sending.current = false
  }

  return (
    <div className="composer-area">
      <form className={`composer ${tooLong ? 'has-error' : ''}`} onSubmit={submit}>
        <label className="sr-only" htmlFor="message-input">Message MISA</label>
        <textarea id="message-input" ref={textarea} rows={1} placeholder="Ask about your courses, studies, or next steps…"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          aria-describedby="composer-help" aria-invalid={tooLong}
          onCompositionStart={() => { composing.current = true }} onCompositionEnd={() => { composing.current = false }}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing && event.keyCode !== 229 && !composing.current) {
              event.preventDefault()
              submit()
            }
          }} />
        <div className="composer-toolbar">
          <span id="composer-help" className={tooLong ? 'error-text' : ''}>
            {tooLong ? `${count.toLocaleString()} / 4,000 — shorten your message` : waiting ? 'Waiting for MISA…' : revealing ? 'Revealing response…' : 'Enter to send · Shift + Enter for a new line'}
          </span>
          <button className="send-button" type="submit" aria-label="Send message" disabled={disabled || !value.trim() || tooLong}><ArrowUp size={20} /></button>
        </div>
      </form>
      <p className="prototype-notice">Independent prototype. Uses simulated student feedback.</p>
    </div>
  )
}
