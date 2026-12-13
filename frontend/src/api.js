async function call(path, method = 'GET', body) {
  const response = await fetch('/api' + path, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.message || `Request failed (${response.status})`)
  }
  return response.json()
}

export const api = {
  start: (body) => call('/analyses', 'POST', body),
  history: () => call('/analyses'),
  get: (id) => call(`/analyses/${id}`),
  setStatus: (id, key, status) => call(`/analyses/${id}/issues`, 'PUT', { key, status }),
  setWeights: (id, body) => call(`/analyses/${id}/weights`, 'PUT', body),
  brief: (id, index) => call(`/analyses/${id}/recommendations/${index}/brief`, 'POST'),
  evaluate: (body) => call('/evaluate', 'POST', body),
}
