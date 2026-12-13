import { useEffect, useState } from 'react'
import { api, DEMO } from './api.js'
import { short } from './views.jsx'

function Guardrails({ report }) {
  return (
    <ul className="mt-2 text-sm">
      {Object.entries(report.checks).map(([name, problems]) => (
        <li key={name} className={problems.length ? 'text-red-700' : 'text-green-700'}>
          {problems.length ? '✗' : '✓'} {name}{problems.length > 0 && `: ${problems.join(' ')}`}
        </li>
      ))}
    </ul>
  )
}

function Brief({ result }) {
  const { brief, guardrails, status, attempts } = result
  return (
    <div className="mt-3 border-t pt-3 text-sm">
      <span className="badge">{status} after {attempts} attempt(s)</span>
      <p className="mt-2"><b>Title:</b> {brief.title}</p>
      <p><b>Meta description:</b> {brief.metaDescription}</p>
      <h3 className="mt-2 text-base font-semibold">{brief.h1}</h3>
      <p>{brief.introduction}</p>
      {brief.outline.map((s, i) => <div key={i} className="mt-2"><p className="font-medium">{s.heading}</p><p>{s.summary}</p></div>)}
      <p className="mt-2"><b>Questions to answer:</b> {brief.questions.join(' · ')}</p>
      <p><b>Link to:</b> {brief.internalLinks.map(short).join(', ') || 'none suggested'}</p>
      <Guardrails report={guardrails} />
    </div>
  )
}

export default function Studio({ analysis, onBrief }) {
  const [busy, setBusy] = useState(null)
  const [error, setError] = useState('')
  const [draft, setDraft] = useState({ title: '', keywords: '', intent: 'informational', text: '' })
  const [result, setResult] = useState(null)

  useEffect(() => { if (DEMO) api.sampleDraft().then(setDraft) }, [])

  const guard = async (key, action) => {
    setBusy(key)
    setError('')
    try { await action() } catch (e) { setError(e.message) }
    setBusy(null)
  }
  const field = (key) => ({ value: draft[key], onChange: (e) => setDraft({ ...draft, [key]: e.target.value }) })
  const check = (event) => {
    event.preventDefault()
    const keywords = draft.keywords.split(',').map((k) => k.trim()).filter(Boolean)
    guard('draft', async () => setResult(await api.evaluate({ ...draft, keywords })))
  }

  return (
    <div className="space-y-4">
      {error && <p className="card border-red-300 text-red-700">{error}</p>}
      <h2 className="font-semibold">AI content briefs</h2>
      {!analysis?.recommendations.length && <p className="text-slate-500">Analyse your site against a competitor to get pages to brief.</p>}
      {analysis?.recommendations.map((r, i) => (
        <div key={`${analysis.id}-${i}`} className="card">
          <div className="flex items-center justify-between gap-2">
            <p className="font-medium">{r.title} <span className="badge">{r.intent}</span></p>
            {!DEMO && <button className="btn" disabled={busy !== null} onClick={() => guard(i, async () => onBrief(await api.brief(analysis.id, i)))}>
              {busy === i ? 'Writing…' : r.brief ? 'Regenerate' : 'Generate brief'}
            </button>}
          </div>
          {r.brief && <Brief result={r.brief} />}
        </div>
      ))}

      <h2 className="font-semibold">Check a draft</h2>
      <form onSubmit={check} className="card space-y-2">
        <input className="input w-full" placeholder="Page title" required {...field('title')} />
        <input className="input w-full" placeholder="Target keywords, comma separated" required {...field('keywords')} />
        <select className="input" {...field('intent')}>
          {['informational', 'navigational', 'commercial', 'transactional'].map((s) => <option key={s}>{s}</option>)}
        </select>
        <textarea className="input h-48 w-full" placeholder="Paste the content. Start heading lines with #" required {...field('text')} />
        <button className="btn" disabled={busy !== null}>{busy === 'draft' ? 'Checking…' : 'Check quality'}</button>
        {result && (
          <div className="text-sm">
            <p className="font-semibold">Overall {result.quality.overall}/100</p>
            {Object.entries(result.quality.reasons).map(([name, reason]) => (
              <p key={name}><b className="capitalize">{name} {result.quality[name]}:</b> {reason}</p>
            ))}
            <Guardrails report={result.guardrails} />
          </div>
        )}
      </form>
    </div>
  )
}
