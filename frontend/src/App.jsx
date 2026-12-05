import { useCallback, useEffect, useState } from 'react'
import Sidebar from './components/layout/Sidebar'
import Header from './components/layout/Header'
import ChatWindow from './components/chat/ChatWindow'
import ChatInput from './components/chat/ChatInput'
import ConfirmDialog from './components/ui/ConfirmDialog'
import useChat from './hooks/useChat'
import useTheme from './hooks/useTheme'

export default function App() {
  const chat = useChat()
  const [theme, setTheme] = useTheme()
  const [sidebarOpen, setSidebarOpen] = useState(() => window.innerWidth >= 768)
  const [mobile, setMobile] = useState(() => window.innerWidth < 768)
  const [action, setAction] = useState(null)
  const [drafts, setDrafts] = useState({})
  const [suggestion, setSuggestion] = useState(0)
  const closeSidebar = useCallback(() => setSidebarOpen(false), [])

  useEffect(() => {
    const media = window.matchMedia('(max-width: 767px)')
    const change = () => { setMobile(media.matches); setSidebarOpen(!media.matches) }
    media.addEventListener('change', change)
    return () => media.removeEventListener('change', change)
  }, [])

  function newConversation() {
    chat.newConversation()
    if (mobile) closeSidebar()
  }

  function selectConversation(id) {
    chat.selectConversation(id)
    if (mobile) closeSidebar()
  }

  const waiting = chat.chat.status === 'waiting'
  const disabled = waiting || Boolean(chat.chat.revealId) || ['loading', 'missing', 'history-error'].includes(chat.chat.status)

  return (
    <div className={`app-shell ${sidebarOpen ? 'sidebar-expanded' : ''}`}>
      <a className="skip-link" href="#message-input">Skip to message composer</a>
      <Sidebar sessions={chat.sessions} activeId={chat.activeId} open={sidebarOpen} onClose={closeSidebar}
        onSelect={selectConversation} onNew={newConversation} onAction={setAction} theme={theme} onThemeChange={setTheme} />
      <main className="main-panel" inert={mobile && sidebarOpen}>
        <Header sidebarOpen={sidebarOpen} onOpenSidebar={() => setSidebarOpen(true)} onNew={newConversation} />
        {chat.storageWarning && <p className="storage-warning" role="status">Browser storage is unavailable. Conversation links may be lost when you leave this page.</p>}
        <ChatWindow key={`window-${chat.activeId}`} chat={chat.chat} isDraft={chat.activeId.startsWith('draft-')}
          onSuggestion={(text) => {
            setDrafts((previous) => ({ ...previous, [chat.activeId]: text }))
            setSuggestion((previous) => previous + 1)
          }} onRevealComplete={chat.finishReveal} onReload={chat.reloadHistory} onNew={newConversation} />
        <ChatInput key={`input-${chat.activeId}`} disabled={disabled} waiting={waiting} revealing={Boolean(chat.chat.revealId)}
          onSend={chat.sendMessage} value={drafts[chat.activeId] || ''} suggestion={suggestion}
          onChange={(value) => setDrafts((previous) => ({ ...previous, [chat.activeId]: value }))} />
      </main>
      {action && <ConfirmDialog key={`${action.type}-${action.session.id}`} action={action} onClose={() => setAction(null)}
        onConfirm={(title) => action.type === 'rename'
          ? chat.renameConversation(action.session.id, title)
          : chat.deleteConversation(action.session.id)} />}
    </div>
  )
}
