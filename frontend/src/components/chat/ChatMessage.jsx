import { useEffect, useRef, useState } from 'react'
import { Check, Copy, SkipForward } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import useTypewriter from '../../hooks/useTypewriter'

const markdownComponents = {
  a: ({ children, href }) => <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>,
  table: ({ children }) => <div className="table-scroll" tabIndex={0} role="region" aria-label="Response table"><table>{children}</table></div>,
}

function Markdown({ text }) {
  return <ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>{text}</ReactMarkdown>
}

function RevealingResponse({ text, onComplete }) {
  const { visibleText, skip } = useTypewriter(text, onComplete)
  // Hold unfinished link destinations so partial URLs do not flash on screen.
  const readableText = visibleText.replace(/\[([^\]\n]*)\]\([^)\n]*$/, '$1')
  return (
    <>
      <div className="markdown" aria-hidden="true" inert><Markdown text={readableText} /><span className="typing-cursor" /></div>
      <p className="sr-only" role="status">Response received. Revealing text.</p>
      <p className="sr-only">{text}</p>
      <button className="text-button reveal-skip" onClick={skip}><SkipForward size={14} />Show full response</button>
    </>
  )
}

export default function ChatMessage({ message, revealing, onRevealComplete }) {
  const [copied, setCopied] = useState(false)
  const [copyError, setCopyError] = useState(false)
  const timer = useRef(null)
  useEffect(() => () => clearTimeout(timer.current), [])

  async function copy() {
    try {
      await navigator.clipboard.writeText(message.content)
      setCopied(true)
      setCopyError(false)
      clearTimeout(timer.current)
      timer.current = setTimeout(() => setCopied(false), 2000)
    } catch { setCopyError(true) }
  }

  if (message.role === 'user') {
    return <article className="user-message" aria-label="Your message"><div>{message.content}</div>{message.unsent && <small>Not sent</small>}</article>
  }

  return (
    <article className="assistant-message" aria-label="MISA response">
      <div className="assistant-label">MISA</div>
      {revealing ? <RevealingResponse text={message.content} onComplete={onRevealComplete} /> : <>
        <div className="markdown"><Markdown text={message.content} /></div>
        <div className="message-actions">
          <button className="icon-button" onClick={copy} aria-label={copied ? 'Response copied' : 'Copy response'} title={copied ? 'Copied' : 'Copy response'}>{copied ? <Check size={16} /> : <Copy size={16} />}</button>
          <span role="status">{copied ? 'Copied' : copyError ? 'Copy unavailable. Select the text to copy it.' : ''}</span>
        </div>
      </>}
    </article>
  )
}
