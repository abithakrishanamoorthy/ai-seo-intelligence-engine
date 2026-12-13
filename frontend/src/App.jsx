import { useEffect, useState } from 'react'
import { api, DEMO } from './api.js'
import { Overview, Issues, Keywords, Gap, Links, History } from './views.jsx'
import Studio from './Studio.jsx'

const TABS = ['Overview', 'Issues', 'Keywords', 'Competitor Gap', 'Content Studio', 'Links', 'History']

function parseVolumes(csv) {
  const volumes = {}
  csv.split('\n').forEach((line) => {
    const cut = line.lastIndexOf(',')
    const value = Number(line.slice(cut + 1))
    if (cut > 0 && Number.isFinite(value) && value > 0) volumes[line.slice(0, cut).trim()] = Math.round(value)
  })
  return volumes
}

export default function App() {
  const [tab, setTab] = useState('Overview')
  const [analysis, setAnalysis] = useState(null)
  const [runningId, setRunningId] = useState(null)
  const [error, setError] = useState('')
  const [form, setForm] = useState({ targetUrl: '', competitorUrl: '' })
  const [volumes, setVolumes] = useState({})

  // poll until the background job finishes
  useEffect(() => {
    if (!runningId) return
    let stopped = false
    let timer
    const poll = async () => {
      try {
        const result = await api.get(runningId)
        if (stopped) return
        setAnalysis(result)
        if (result.status === 'running') timer = setTimeout(poll, 1500)
        else setRunningId(null)
      } catch (e) {
        setError(e.message)
        setRunningId(null)
      }
    }
    poll()
    return () => { stopped = true; clearTimeout(timer) }
  }, [runningId])

  useEffect(() => { if (DEMO) api.get().then(setAnalysis) }, [])

  const run = async (event) => {
    event.preventDefault()
    setError('')
    try {
      const { id } = await api.start({ ...form, volumes })
      setTab('Overview')
      setRunningId(id)
    } catch (e) {
      setError(e.message)
    }
  }

  const open = async (id) => {
    try {
      setAnalysis(await api.get(id))
      setTab('Overview')
    } catch (e) {
      setError(e.message)
    }
  }

  const apply = (promise) => promise.then(setAnalysis).catch((e) => setError(e.message))
  const field = (key) => ({ value: form[key], onChange: (e) => setForm({ ...form, [key]: e.target.value }) })
  const ready = analysis && analysis.status === 'done'

  return (
    <div className="mx-auto max-w-6xl p-4">
      <header className="mb-4">
        <h1 className="text-2xl font-bold">SEO Intelligence</h1>
        <p className="text-sm text-slate-600">Audit a site, find what a competitor covers better, and fix what matters most.</p>
      </header>

      {DEMO ? (
        <p className="card mb-4 border-indigo-300 text-sm">
          <b>For demonstration only.</b> A free, read-only recording: real output of this application for two fictional tea shops (your site: BrewLeaf,
          competitor: Steepwell), served on a laptop, hence the localhost addresses. AI briefs are drafts whose
          facts are not verified.{' '}
          <a className="text-indigo-700 underline" href="https://github.com/abithakrishanamoorthy/ai-seo-intelligence-engine">Source code</a>
        </p>
      ) : (
      <form onSubmit={run} className="card mb-4 flex flex-wrap items-center gap-2">
        <input className="input min-w-64 flex-1" placeholder="Your website, e.g. https://example.com" required {...field('targetUrl')} />
        <input className="input min-w-64 flex-1" placeholder="Competitor website (optional)" {...field('competitorUrl')} />
        <label className="text-sm text-slate-600">
          Volume CSV (keyword,volume){' '}
          <input type="file" accept=".csv,.txt" onChange={(e) => e.target.files[0]?.text().then((t) => setVolumes(parseVolumes(t)))} />
        </label>
        <button className="btn" disabled={!!runningId}>{runningId ? 'Analysing…' : 'Analyse'}</button>
      </form>
      )}

      {error && <p className="card mb-4 border-red-300 text-red-700">{error}</p>}
      {analysis?.status === 'running' && <p className="card mb-4">Working: {analysis.stage}…</p>}
      {analysis?.error && <p className="card mb-4 border-amber-300 text-amber-800">{analysis.error}</p>}

      <nav className="mb-4 flex flex-wrap gap-1 border-b border-slate-200">
        {TABS.map((name) => (
          <button key={name} onClick={() => setTab(name)}
            className={`px-3 py-2 text-sm ${tab === name ? 'border-b-2 border-indigo-600 font-semibold' : 'text-slate-600'}`}>
            {name}
          </button>
        ))}
      </nav>

      {tab === 'History' && <History onOpen={open} />}
      {tab === 'Content Studio' && <Studio analysis={ready ? analysis : null} onBrief={(a) => setAnalysis(a)} />}
      {!ready && !['History', 'Content Studio'].includes(tab) && <p className="text-slate-500">Run an analysis to see results.</p>}
      {ready && tab === 'Overview' && <Overview analysis={analysis} onWeights={(w) => apply(api.setWeights(analysis.id, w))} />}
      {ready && tab === 'Issues' && <Issues analysis={analysis} onStatus={(key, status) => apply(api.setStatus(analysis.id, key, status))} />}
      {ready && tab === 'Keywords' && <Keywords analysis={analysis} />}
      {ready && tab === 'Competitor Gap' && <Gap analysis={analysis} />}
      {ready && tab === 'Links' && <Links analysis={analysis} />}
    </div>
  )
}
