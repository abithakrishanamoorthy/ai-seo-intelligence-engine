import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api, reportUrl } from './api.js'

export const short = (url) => (url || '').replace(/^https?:\/\/[^/]+/, '') || '/'
const pct = (v) => `${Math.round(v * 100)}%`

function Table({ head, children }) {
  return (
    <div className="card overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead><tr className="border-b text-slate-500">{head.map((h) => <th key={h} className="py-2 pr-3 font-medium">{h}</th>)}</tr></thead>
        <tbody className="divide-y divide-slate-100 align-top">{children}</tbody>
      </table>
    </div>
  )
}

const Cells = ({ values }) => values.map((v, i) => <td key={i} className="py-2 pr-3">{v}</td>)

function Chart({ title, data }) {
  return (
    <div className="card">
      <h2 className="mb-2 font-semibold">{title}</h2>
      <ResponsiveContainer width="100%" height={Math.max(240, data.length * 24 + 40)}>
        <BarChart data={data} layout="vertical" margin={{ left: 40 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis type="number" allowDecimals={false} />
          <YAxis type="category" dataKey="name" width={130} fontSize={12} interval={0} />
          <Tooltip />
          <Bar dataKey="count" fill="#4f46e5" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

const tally = (items, key) => Object.entries(items.reduce((acc, item) => ({ ...acc, [item[key]]: (acc[item[key]] || 0) + 1 }), {}))
  .map(([name, count]) => ({ name, count })).sort((a, b) => b.count - a.count)

export function Overview({ analysis, onWeights }) {
  const open = analysis.issues.filter((i) => i.status === 'open')
  const stats = [['Health score', `${analysis.health}/100`], ['Pages crawled', analysis.pages.length],
    ['Open issues', open.length], ['Recommended pages', analysis.recommendations.length]]
  const top = [
    ...open.map((i) => ({ priority: i.priority, what: `Fix ${i.type.replaceAll('_', ' ')} on ${short(i.url)}`, why: i.why })),
    ...analysis.recommendations.map((r) => ({ priority: r.priority, what: `${r.action === 'new_page' ? 'Create' : 'Expand'} ${short(r.url)}: ${r.title}`, why: r.why })),
  ].sort((a, b) => b.priority - a.priority).slice(0, 8)

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {stats.map(([label, value]) => (
          <div key={label} className="card"><p className="text-sm text-slate-500">{label}</p><p className="text-2xl font-bold">{value}</p></div>
        ))}
      </div>
      <h2 className="font-semibold">Do these first</h2>
      <Table head={['Priority', 'Action', 'Why it matters']}>
        {top.map((t, i) => <tr key={i}><Cells values={[t.priority, t.what, t.why]} /></tr>)}
      </Table>
      <div className="grid gap-4 md:grid-cols-2">
        <Chart title="Open issues by type" data={tally(open, 'type')} />
        <Chart title="Keywords by search intent" data={tally(analysis.keywords, 'intent')} />
      </div>
      <Weights key={analysis.id} analysis={analysis} onSave={onWeights} />
      <a className="btn inline-block" href={reportUrl(analysis.id)} target="_blank" rel="noreferrer" download="seo-audit-report.md">Download report</a>
    </div>
  )
}

/** Business value of each intent and, optionally, of individual pages. */
function Weights({ analysis, onSave }) {
  const [intents, setIntents] = useState(analysis.intentValues)
  const [pages, setPages] = useState(analysis.pageValues)
  const valueOf = (url) => pages.find((p) => p.url === url)?.value ?? ''
  const setPage = (url, value) => setPages([...pages.filter((p) => p.url !== url), ...(value === '' ? [] : [{ url, value: Number(value) }])])

  return (
    <details className="card">
      <summary className="cursor-pointer font-semibold">Business value weights (0 to 1)</summary>
      <div className="mt-3 flex flex-wrap gap-3">
        {Object.entries(intents).map(([name, value]) => (
          <label key={name} className="text-sm">{name}{' '}
            <input type="number" step="0.1" min="0" max="1" className="input w-20" value={value}
              onChange={(e) => setIntents({ ...intents, [name]: Number(e.target.value) })} />
          </label>
        ))}
      </div>
      <p className="mt-3 text-sm text-slate-500">Page value (blank = worked out from links and depth)</p>
      {analysis.pages.filter((p) => p.status === 200).map((p) => (
        <label key={p.url} className="mt-1 flex items-center gap-2 text-sm">
          <input type="number" step="0.1" min="0" max="1" className="input w-20" value={valueOf(p.url)}
            onChange={(e) => setPage(p.url, e.target.value)} />
          {short(p.url)}
        </label>
      ))}
      <button className="btn mt-3" onClick={() => onSave({ intentValues: intents, pageValues: pages })}>Recalculate priorities</button>
    </details>
  )
}

export function Issues({ analysis, onStatus }) {
  const [filter, setFilter] = useState('open')
  const rows = analysis.issues.filter((i) => filter === 'all' || i.status === filter)
  return (
    <div className="space-y-3">
      <select className="input" value={filter} onChange={(e) => setFilter(e.target.value)}>
        {['open', 'fixed', 'ignored', 'all'].map((s) => <option key={s}>{s}</option>)}
      </select>
      <Table head={['Priority', 'Issue', 'Page', 'Detail', 'Status']}>
        {rows.map((i) => (
          <tr key={i.key}>
            <td className="py-2 pr-3 font-semibold" title={i.factors?.basis}>{i.priority}</td>
            <td className="py-2 pr-3"><span className="badge">{i.type.replaceAll('_', ' ')}</span></td>
            <td className="py-2 pr-3">{short(i.url)}</td>
            <td className="py-2 pr-3">{i.detail}<p className="text-xs text-slate-500">{i.why} ({i.factors?.basis})</p></td>
            <td className="py-2">
              <select className="input" value={i.status} onChange={(e) => onStatus(i.key, e.target.value)}>
                {['open', 'fixed', 'ignored'].map((s) => <option key={s}>{s}</option>)}
              </select>
            </td>
          </tr>
        ))}
      </Table>
    </div>
  )
}

export function Keywords({ analysis }) {
  return (
    <div className="space-y-3">
      {analysis.clusters.map((c) => (
        <div key={c.id} className="card">
          <h2 className="mb-2 font-semibold capitalize">{c.label}</h2>
          <div className="flex flex-wrap gap-2">
            {analysis.keywords.filter((k) => k.cluster === c.id).map((k) => (
              <span key={k.keyword} className="badge" title={`coverage: you ${pct(k.targetCoverage)}, competitor ${pct(k.competitorCoverage)}`}>
                {k.keyword} · {k.intent}{k.volume ? ` · ${k.volume}/mo` : ''}
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}

export function Gap({ analysis }) {
  if (!analysis.competitorUrl) return <p className="text-slate-500">Add a competitor website and run the analysis again.</p>
  const gaps = analysis.keywords.filter((k) => k.status !== 'covered')
  return (
    <div className="space-y-4">
      <h2 className="font-semibold">Recommended pages</h2>
      {analysis.recommendations.map((r, i) => (
        <div key={i} className="card">
          <p className="font-semibold">
            <span className="badge mr-2">priority {r.priority}</span><span className="badge mr-2">{r.intent}</span>
            {r.action === 'new_page' ? 'Create' : 'Expand'} {short(r.url)}: {r.title}
          </p>
          <p className="mt-1 text-sm">{r.why}</p>
          <p className="mt-1 text-sm text-slate-600">Keywords: {r.keywords.join(', ')}</p>
          <p className="text-xs text-slate-500">Evidence: {r.competitorUrl} · {r.factors?.basis}</p>
        </div>
      ))}
      <h2 className="font-semibold">Keywords with weaker coverage, by intent</h2>
      {['transactional', 'commercial', 'informational', 'navigational'].map((intent) => {
        const rows = gaps.filter((k) => k.intent === intent)
        return rows.length > 0 && (
          <div key={intent}>
            <h3 className="mb-1 text-sm font-medium capitalize">{intent}</h3>
            <Table head={['Keyword', 'Status', 'You', 'Competitor', 'Competitor page']}>
              {rows.map((k) => <tr key={k.keyword}><Cells values={[k.keyword, k.status, pct(k.targetCoverage), pct(k.competitorCoverage), short(k.competitorUrl)]} /></tr>)}
            </Table>
          </div>
        )
      })}
    </div>
  )
}

export function Links({ analysis }) {
  return (
    <Table head={['Priority', 'From', 'To', 'Anchor text', 'Why']}>
      {analysis.links.map((l, i) => <tr key={i}><Cells values={[l.priority, short(l.from), short(l.to), l.anchor, l.why]} /></tr>)}
    </Table>
  )
}

export function History({ onOpen }) {
  const [runs, setRuns] = useState([])
  const [error, setError] = useState('')
  useEffect(() => { api.history().then(setRuns).catch((e) => setError(e.message)) }, [])
  if (error) return <p className="text-red-700">{error}</p>

  const latest = runs[0]?.targetUrl
  const trend = runs.filter((r) => r.targetUrl === latest && r.status === 'done').reverse()
    .map((r) => ({ name: new Date(r.createdAt).toLocaleString(), health: r.health }))

  return (
    <div className="space-y-4">
      {trend.length > 1 && (
        <div className="card">
          <h2 className="mb-2 font-semibold">Health score of {latest}</h2>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={trend}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" fontSize={11} /><YAxis domain={[0, 100]} /><Tooltip /><Line dataKey="health" stroke="#4f46e5" /></LineChart>
          </ResponsiveContainer>
        </div>
      )}
      <Table head={['Date', 'Site', 'Health', 'Issues', 'Resolved', 'New', '']}>
        {runs.map((r) => (
          <tr key={r.id}>
            <Cells values={[new Date(r.createdAt).toLocaleString(), r.targetUrl, r.health, r.issues, r.resolved ?? '-', r.introduced ?? '-']} />
            <td className="py-2"><button className="btn" onClick={() => onOpen(r.id)}>Open</button></td>
          </tr>
        ))}
      </Table>
    </div>
  )
}
