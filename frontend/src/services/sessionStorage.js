const indexKey = 'misa.sessions.v1'

export function readSessions() {
  try {
    const data = JSON.parse(localStorage.getItem(indexKey) || '[]')
    if (!Array.isArray(data)) return []
    const seen = new Set()
    return data.filter((item) => {
      if (!item || typeof item.id !== 'string' || typeof item.title !== 'string'
        || !Number.isFinite(Date.parse(item.updatedAt)) || seen.has(item.id)) return false
      seen.add(item.id)
      return true
    }).map(({ id, title, createdAt, updatedAt }) => ({ id, title, createdAt, updatedAt }))
  } catch {
    return []
  }
}

export function saveSessions(sessions) {
  try {
    localStorage.setItem(indexKey, JSON.stringify(sessions))
    return true
  } catch {
    return false
  }
}

export function makeTitle(question) {
  const title = question.replace(/\s+/g, ' ').trim()
  return title.length > 48 ? `${title.slice(0, 48).trimEnd()}…` : title
}
