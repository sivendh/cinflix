export const TOKEN_KEY = 'cinflix_token'

function buildUrl(path, params) {
  const base = path.startsWith('/api') ? path : `/api${path.startsWith('/') ? path : `/${path}`}`
  if (!params) return base

  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.append(key, String(value))
    }
  })
  const qs = search.toString()
  return qs ? `${base}?${qs}` : base
}

async function request(method, path, { body, params, headers = {} } = {}) {
  const token = localStorage.getItem(TOKEN_KEY)
  const reqHeaders = {
    Accept: 'application/json',
    ...headers,
  }

  if (token) {
    reqHeaders.Authorization = `Bearer ${token}`
  }

  const options = {
    method,
    headers: reqHeaders,
  }

  if (body !== undefined) {
    reqHeaders['Content-Type'] = 'application/json'
    options.body = JSON.stringify(body)
  }

  const response = await fetch(buildUrl(path, params), options)
  const contentType = response.headers.get('content-type') || ''
  const isJson = contentType.includes('application/json')
  const data = isJson ? await response.json().catch(() => null) : await response.text().catch(() => null)

  if (!response.ok) {
    const message =
      (data && (data.error || data.message || data.msg)) ||
      (typeof data === 'string' && data) ||
      `Request failed (${response.status})`
    const err = new Error(message)
    err.status = response.status
    err.data = data
    throw err
  }

  return data
}

export const api = {
  get: (path, params) => request('GET', path, { params }),
  post: (path, body, params) => request('POST', path, { body, params }),
  put: (path, body, params) => request('PUT', path, { body, params }),
  patch: (path, body, params) => request('PATCH', path, { body, params }),
  delete: (path, params) => request('DELETE', path, { params }),
}

export default api
