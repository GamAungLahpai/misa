import { useEffect, useRef, useState } from 'react'
import { chatApi } from '../services/chatApi'
import { makeTitle, readSessions, saveSessions } from '../services/sessionStorage'

const draftId = () => `draft-${crypto.randomUUID()}`
const emptyChat = { messages: [], status: 'ready', error: null, revealId: null }

export default function useChat() {
  const [sessions, setSessions] = useState(readSessions)
  const [activeId, setActiveId] = useState(draftId)
  const [chats, setChats] = useState({})
  const [storageWarning, setStorageWarning] = useState(false)
  const active = useRef(activeId)
  const pending = useRef(new Set())
  const reads = useRef(new Map())
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    const controllers = reads.current
    return () => {
      mounted.current = false
      controllers.forEach((controller) => controller.abort())
    }
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => setStorageWarning(!saveSessions(sessions)), 0)
    return () => clearTimeout(timer)
  }, [sessions])

  function updateChat(id, update) {
    if (!mounted.current) return
    setChats((previous) => ({
      ...previous,
      [id]: { ...(previous[id] || emptyChat), ...update },
    }))
  }

  function activate(id) {
    updateChat(active.current, { revealId: null })
    active.current = id
    setActiveId(id)
  }

  async function loadHistory(id) {
    if (pending.current.has(id)) return
    reads.current.get(id)?.abort()
    const controller = new AbortController()
    reads.current.set(id, controller)
    updateChat(id, { status: 'loading', error: null, revealId: null })
    try {
      const messages = await chatApi.history(id, controller.signal)
      if (!Array.isArray(messages)) throw new Error('Invalid history')
      if (reads.current.get(id) !== controller) return
      updateChat(id, { messages, status: 'ready', error: null })
    } catch (error) {
      if (error.name === 'AbortError' || reads.current.get(id) !== controller) return
      updateChat(id, {
        status: error.status === 404 ? 'missing' : 'history-error',
        error: error.status === 404
          ? 'This conversation is no longer available. You can remove it from your history and start a new one.'
          : 'Could not load this conversation. Check that the backend is running, then try loading it again.',
      })
    } finally {
      if (reads.current.get(id) === controller) reads.current.delete(id)
    }
  }

  function selectConversation(id) {
    if (id === active.current) return
    activate(id)
    loadHistory(id)
  }

  function newConversation() {
    activate(draftId())
  }

  async function sendMessage(value) {
    const question = value.trim()
    const originalId = active.current
    const currentChat = chats[originalId] || emptyChat
    if (!question || Array.from(question).length > 4000 || pending.current.has(originalId)
      || ['loading', 'missing', 'history-error'].includes(currentChat.status) || currentChat.revealId) return false

    pending.current.add(originalId)
    const userMessage = { id: crypto.randomUUID(), role: 'user', content: question }
    const messages = [...currentChat.messages, userMessage]
    updateChat(originalId, { messages, status: 'waiting', error: null })
    let id = originalId
    let created = false

    try {
      if (originalId.startsWith('draft-')) {
        const session = await chatApi.create()
        if (typeof session.id !== 'string') throw new Error('Invalid session')
        id = session.id
        created = true
        pending.current.add(id)
        const now = new Date().toISOString()
        setSessions((previous) => [{ id, title: makeTitle(question), createdAt: now, updatedAt: now }, ...previous])
        updateChat(id, { messages, status: 'waiting', error: null })
        if (active.current === originalId) activate(id)
      }

      const result = await chatApi.send(id, question)
      if (result.session_id !== id || typeof result.answer !== 'string') throw new Error('Invalid response')
      const assistant = { id: crypto.randomUUID(), role: 'assistant', content: result.answer }
      updateChat(id, {
        messages: [...messages, assistant], status: 'ready', error: null,
        revealId: active.current === id ? assistant.id : null,
      })
      setSessions((previous) => previous.map((session) => session.id === id
        ? { ...session, updatedAt: new Date().toISOString() } : session))
    } catch (error) {
      const creationFailed = originalId.startsWith('draft-') && !created
      updateChat(id, {
        status: error.status === 404 ? 'missing' : 'ready',
        error: creationFailed
          ? 'Could not create a conversation. Check that the backend is running. Your message has not been sent.'
          : error.status === 404
            ? 'This conversation is no longer available. Start a new conversation to continue.'
            : 'No response was received. Your question may already be saved. Load the saved history before deciding whether to send it again.',
        messages: creationFailed ? messages.map((message) => message.id === userMessage.id
          ? { ...message, unsent: true } : message) : messages,
      })
    } finally {
      pending.current.delete(originalId)
      pending.current.delete(id)
    }
    return true
  }

  function renameConversation(id, title) {
    const trimmed = title.trim().slice(0, 100)
    if (!trimmed) return
    setSessions((previous) => previous.map((session) => session.id === id ? { ...session, title: trimmed } : session))
  }

  async function deleteConversation(id) {
    if (pending.current.has(id)) throw new Error('Wait for this response to finish before deleting the conversation.')
    try {
      await chatApi.remove(id)
    } catch (error) {
      if (error.status !== 404) throw new Error('Could not delete the conversation. Check your connection and try again.', { cause: error })
    }
    reads.current.get(id)?.abort()
    reads.current.delete(id)
    setSessions((previous) => previous.filter((session) => session.id !== id))
    setChats((previous) => {
      const next = { ...previous }
      delete next[id]
      return next
    })
    if (active.current === id) newConversation()
  }

  return {
    sessions, activeId, chat: chats[activeId] || emptyChat, storageWarning,
    selectConversation, newConversation, sendMessage, renameConversation, deleteConversation,
    reloadHistory: () => loadHistory(activeId),
    finishReveal: () => updateChat(activeId, { revealId: null }),
  }
}
