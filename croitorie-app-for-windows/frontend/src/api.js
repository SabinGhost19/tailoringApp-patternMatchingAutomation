// Thin fetch wrapper. Always uses the relative /api base, so the exact same code
// works in dev (Vite proxy) and in production (single Flask origin).
import { setBackendOnline, OFFLINE_MESSAGE } from './connection.js'

const BASE = '/api'

async function request(path, options = {}) {
  const opts = { ...options }
  if (opts.body && !(opts.body instanceof FormData)) {
    opts.headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) }
  }

  let res
  try {
    res = await fetch(BASE + path, opts)
  } catch (networkError) {
    // fetch throws (TypeError "NetworkError"/"Failed to fetch") when the server
    // is not running / unreachable -- surface a clear, actionable message.
    setBackendOnline(false)
    throw Object.assign(new Error(OFFLINE_MESSAGE), { isNetwork: true })
  }
  setBackendOnline(true)

  const contentType = res.headers.get('content-type') || ''
  const data = contentType.includes('application/json') ? await res.json() : await res.text()
  if (!res.ok) {
    const message = (data && data.error) || `Eroare ${res.status}`
    throw Object.assign(new Error(message), { status: res.status, data })
  }
  return data
}

export const api = {
  listPersons: (q) => request('/persons' + (q ? `?q=${encodeURIComponent(q)}` : '')),
  getPerson: (id) => request(`/persons/${id}`),
  createPerson: (payload) => request('/persons', { method: 'POST', body: JSON.stringify(payload) }),
  updatePerson: (id, payload) => request(`/persons/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deletePerson: (id) => request(`/persons/${id}`, { method: 'DELETE' }),
  match: (measurements) => request('/match', { method: 'POST', body: JSON.stringify({ measurements }) }),
  importFile: (file) => {
    const form = new FormData()
    form.append('file', file)
    return request('/persons/import', { method: 'POST', body: form })
  },
  uploadGemx: (garment, personId, file) => {
    const form = new FormData()
    form.append('file', file)
    return request(`/files/upload/${garment}/${personId}`, { method: 'POST', body: form })
  },
  templateUrl: () => `${BASE}/persons/template`,
  fileUrl: (garment, personId) => `${BASE}/files/${garment}/${personId}`,
}
