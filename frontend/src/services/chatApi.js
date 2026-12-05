const base = '/api/chat/sessions'

export class ApiError extends Error {
  constructor(status) {
    super('The request could not be completed.')
    this.status = status
  }
}

async function request(path, { method = 'GET', body, signal, timeout = 20_000 } = {}) {
  let response
  try {
    response = await fetch(path, {
      method,
      signal: signal ? AbortSignal.any([signal, AbortSignal.timeout(timeout)]) : AbortSignal.timeout(timeout),
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new ApiError(0)
  }
  if (!response.ok) throw new ApiError(response.status)
  try {
    return await response.json()
  } catch {
    throw new ApiError(502)
  }
}

const sessionPath = (id) => `${base}/${encodeURIComponent(id)}`

export const chatApi = {
  create: () => request(base, { method: 'POST' }),
  history: (id, signal) => request(`${sessionPath(id)}/messages`, { signal }),
  remove: (id) => request(sessionPath(id), { method: 'DELETE' }),
  send: (id, question) => request(`${sessionPath(id)}/chat`, {
    method: 'POST', body: { question }, timeout: 330_000,
  }),
}
