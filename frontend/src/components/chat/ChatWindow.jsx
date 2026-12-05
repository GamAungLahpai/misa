import { useEffect, useRef, useState } from 'react'
import { ArrowDown, RotateCcw } from 'lucide-react'
import ChatMessage from './ChatMessage'
import ThinkingIndicator from './ThinkingIndicator'
import WelcomeScreen from './WelcomeScreen'

export default function ChatWindow({ chat, isDraft, onSuggestion, onRevealComplete, onReload, onNew }) {
  const viewport = useRef(null)
  const content = useRef(null)
  const follow = useRef(true)
  const [showBottom, setShowBottom] = useState(false)
  const welcome = chat.messages.length === 0 && chat.status === 'ready' && !chat.error

  useEffect(() => {
    const element = viewport.current
    const observer = new ResizeObserver(() => {
      if (follow.current) element.scrollTop = element.scrollHeight
      setShowBottom(element.scrollHeight - element.scrollTop - element.clientHeight > 100)
    })
    observer.observe(content.current)
    observer.observe(element)
    return () => observer.disconnect()
  }, [])

  function scroll() {
    const element = viewport.current
    const nearBottom = element.scrollHeight - element.scrollTop - element.clientHeight < 100
    follow.current = nearBottom
    setShowBottom(!nearBottom)
  }

  return (
    <div className="chat-window">
      <div ref={viewport} className="chat-scroll" onScroll={scroll} role="region" aria-label="Conversation" tabIndex={0}>
        <div ref={content} className={`chat-content ${welcome ? 'welcome-content' : ''}`}>
          {welcome ? <WelcomeScreen onSuggestion={onSuggestion} /> : <div className="messages">
            {chat.messages.map((message) => <ChatMessage key={message.id} message={message} revealing={chat.revealId === message.id} onRevealComplete={onRevealComplete} />)}
            {chat.status === 'loading' && <p className="loading-history" role="status">Loading conversation…</p>}
            {chat.status === 'waiting' && <ThinkingIndicator />}
            {chat.error && <div className="error-banner" role="alert">
              <p>{chat.error}</p>
              <div className="flex gap-4">
                {!isDraft && chat.status !== 'missing' && <button className="text-button" onClick={onReload}><RotateCcw size={14} />Load saved history</button>}
                <button className="text-button" onClick={onNew}>Start a new conversation</button>
              </div>
            </div>}
          </div>}
        </div>
      </div>
      {showBottom && <button className="scroll-bottom icon-button" aria-label="Scroll to latest message" onClick={() => {
        follow.current = true
        viewport.current.scrollTop = viewport.current.scrollHeight
        setShowBottom(false)
      }}><ArrowDown size={18} /></button>}
    </div>
  )
}
