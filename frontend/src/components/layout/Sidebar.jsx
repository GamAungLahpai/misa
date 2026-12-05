import { useEffect, useRef, useState } from 'react'
import { PanelLeftClose, Pencil, Search, SquarePen, Trash2, X } from 'lucide-react'
import ThemeToggle from '../ui/ThemeToggle'

function dateGroup(date) {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const value = new Date(date)
  if (value >= today) return 'Today'
  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)
  if (value >= yesterday) return 'Yesterday'
  const week = new Date(today)
  week.setDate(week.getDate() - 7)
  if (value >= week) return 'Previous 7 days'
  return 'Earlier'
}

export default function Sidebar({ sessions, activeId, open, onClose, onSelect, onNew, onAction, theme, onThemeChange }) {
  const [search, setSearch] = useState('')
  const panel = useRef(null)
  const groups = new Map()
  const filtered = [...sessions].sort((a, b) => Date.parse(b.updatedAt) - Date.parse(a.updatedAt))
    .filter((session) => session.title.toLowerCase().includes(search.toLowerCase().trim()))
  filtered.forEach((session) => {
    const group = dateGroup(session.updatedAt)
    groups.set(group, [...(groups.get(group) || []), session])
  })

  useEffect(() => {
    if (!open || !window.matchMedia('(max-width: 767px)').matches) return
    const previousFocus = document.activeElement
    const element = panel.current
    const focusable = () => [...element.querySelectorAll('button:not(:disabled), input')]
    focusable()[0]?.focus()
    const trap = (event) => {
      if (event.key === 'Escape') { onClose(); return }
      if (event.key !== 'Tab') return
      const items = focusable()
      if (event.shiftKey && document.activeElement === items[0]) { event.preventDefault(); items.at(-1)?.focus() }
      if (!event.shiftKey && document.activeElement === items.at(-1)) { event.preventDefault(); items[0]?.focus() }
    }
    element.addEventListener('keydown', trap)
    return () => { element.removeEventListener('keydown', trap); (previousFocus?.isConnected ? previousFocus : document.querySelector('[aria-controls="conversation-sidebar"]'))?.focus() }
  }, [open, onClose])

  return (
    <>
      {open && <button className="sidebar-backdrop" aria-label="Close conversation sidebar" tabIndex={-1} onClick={onClose} />}
      <aside ref={panel} id="conversation-sidebar" aria-label="Conversations" className={`sidebar ${open ? 'is-open' : ''}`} inert={!open}>
        <div className="sidebar-brand">
          <button className="wordmark" onClick={onNew} aria-label="MISA, start a new conversation">MISA<span className="brand-dot" /></button>
          <button className="icon-button" onClick={onClose} aria-label="Close sidebar" title="Close sidebar"><PanelLeftClose size={19} /></button>
        </div>
        <button className="new-chat-button" onClick={onNew}><SquarePen size={17} />New conversation</button>
        <div className="search-box">
          <Search size={16} aria-hidden="true" />
          <input aria-label="Search conversations" placeholder="Search conversations" value={search} onChange={(event) => setSearch(event.target.value)} />
          {search && <button className="icon-button" onClick={() => setSearch('')} aria-label="Clear search"><X size={14} /></button>}
        </div>
        <nav className="history-list" aria-label="Conversation history">
          {groups.size === 0 && <p className="history-empty">{search ? 'No matching conversations.' : 'Your conversations will appear here.'}</p>}
          {[...groups].map(([group, items]) => (
            <section key={group}>
              <h2>{group}</h2>
              <ul>{items.map((session) => (
                <li key={session.id} className={`history-row ${activeId === session.id ? 'active' : ''}`}>
                  <button className="history-link" aria-current={activeId === session.id ? 'page' : undefined} title={session.title} onClick={() => onSelect(session.id)}>{session.title}</button>
                  <div className="history-actions">
                    <button className="icon-button" aria-label={`Rename ${session.title}`} title="Rename conversation" onClick={() => onAction({ type: 'rename', session })}><Pencil size={14} /></button>
                    <button className="icon-button" aria-label={`Delete ${session.title}`} title="Delete conversation" onClick={() => onAction({ type: 'delete', session })}><Trash2 size={14} /></button>
                  </div>
                </li>
              ))}</ul>
            </section>
          ))}
        </nav>
        <div className="sidebar-footer">
          <ThemeToggle theme={theme} onChange={onThemeChange} />
          <p>Metropolia Intelligent Senior Assistant</p>
          <span>Independent academic guidance</span>
        </div>
      </aside>
    </>
  )
}
