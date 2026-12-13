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

const live = {
  start: (body) => call('/analyses', 'POST', body),
  history: () => call('/analyses'),
  get: (id) => call(`/analyses/${id}`),
  setStatus: (id, key, status) => call(`/analyses/${id}/issues`, 'PUT', { key, status }),
  setWeights: (id, body) => call(`/analyses/${id}/weights`, 'PUT', body),
  brief: (id, index) => call(`/analyses/${id}/recommendations/${index}/brief`, 'POST'),
  evaluate: (body) => call('/evaluate', 'POST', body),
}

// The public demo has no server: it replays results recorded from a real run.
export const DEMO = !!import.meta.env.VITE_DEMO

const recorded = () => import('./demo/data.json').then((m) => m.default)
const readOnly = () => Promise.reject(new Error('This is a recorded demo. Run the project locally to do this.'))

const replay = {
  start: readOnly,
  history: () => recorded().then((d) => d.history),
  get: () => recorded().then((d) => d.analysis),
  setStatus: readOnly,
  setWeights: readOnly,
  brief: readOnly,
  evaluate: (body) => recorded().then((d) =>
    body.text === d.draft.text && body.title === d.draft.title ? d.evaluation : readOnly()),
  sampleDraft: () => recorded().then((d) => d.draft),
}

export const api = DEMO ? replay : live
export const reportUrl = (id) => DEMO
  ? 'https://github.com/abithakrishanamoorthy/ai-seo-intelligence-engine/blob/main/reports/sample_audit_report.md'
  : `/api/analyses/${id}/report`
