import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'motion/react'
import { Check, AlertTriangle, Circle, ShieldCheck, FileText, X, Ruler, Box, ChevronDown, Download } from 'lucide-react'
import Viewer from './Viewer.jsx'
import MassingPlayer from './MassingPlayer.jsx'
import { DICT } from './i18n.js'

const P = './project/'
const statusIcon = {
  done: <Check size={14} className="text-paper" />,
  warn: <AlertTriangle size={14} className="text-paper" />,
  todo: <Circle size={10} className="text-ink/30" />,
}
const statusBg = { done: 'bg-olive', warn: 'bg-[#B4553A]', todo: 'bg-white border border-ink/15' }

function Card({ children, className = '' }) {
  return <section className={`rounded-3xl bg-white/70 border border-ink/5 p-5 ${className}`}>{children}</section>
}

export default function App() {
  const [m, setM] = useState(null)
  const [lock, setLock] = useState(null)
  const [areas, setAreas] = useState([])
  const [b, setB] = useState(null)
  const [open, setOpen] = useState(null)
  const [showAll, setShowAll] = useState(false)
  const [mv, setMv] = useState(null)
  const [lang, setLang] = useState(() => localStorage.getItem('av-lang') || 'uz')
  const t = DICT[lang]
  useEffect(() => { localStorage.setItem('av-lang', lang); document.documentElement.lang = lang }, [lang])

  useEffect(() => {
    Promise.all(['manifest', 'geometry_lock', 'areas', 'building'].map((f) => fetch(P + f + '.json').then((r) => r.json())))
      .then(([a, c, d, e]) => { setM(a); setLock(c); setAreas(d); setB(e) })
    fetch(P + 'massing.json').then((r) => (r.ok ? r.json() : null)).then(setMv).catch(() => {})
  }, [])
  if (!m) return <div className="p-10 text-olive">{t.loading}</div>

  const checks = lock.checks.filter((c) => c.kind === 'check')
  const fails = checks.filter((c) => !c.ok)
  const sample = /SAMPLE|NAMUNA/i.test(m.source + m.project)

  return (
    <div className="min-h-screen font-sans">
      <header className="flex flex-wrap items-end justify-between gap-3 px-5 md:px-8 pt-6 pb-4">
        <div>
          <div className="text-xs uppercase tracking-[0.2em] text-olive">{t.tagline}</div>
          <h1 className="font-serif text-3xl md:text-4xl mt-1">{m.project}</h1>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-xs">
          {sample && <span className="rounded-full bg-[#B4553A] text-paper px-3 py-1 whitespace-nowrap">{t.sample}</span>}
          <div className="flex rounded-full border border-ink/15 overflow-hidden">{['uz', 'ru'].map((l) => <button key={l} onClick={() => setLang(l)} className={`px-3 py-1 uppercase ${lang === l ? 'bg-ink text-paper' : ''}`}>{l}</button>)}</div>
          <span className="rounded-full bg-olive text-paper px-3 py-1 whitespace-nowrap flex items-center gap-1"><ShieldCheck size={13} /> Geometry Lock {lock.summary.passed}/{lock.summary.total}</span>
        </div>
      </header>

      <div className="grid lg:grid-cols-[380px_1fr] gap-5 px-5 md:px-8 pb-10">
        {/* left pane */}
        <aside className="order-2 lg:order-1 space-y-4 lg:sticky lg:top-4 lg:self-start lg:max-h-[calc(100vh-2rem)] lg:overflow-y-auto pr-1">
          <Card>
            <div className="flex items-center gap-2 text-sm font-semibold"><FileText size={16} className="text-olive" /> {t.source}</div>
            <p className="text-sm mt-2 text-ink/75">{m.source}</p>
          </Card>

          <Card>
            <div className="text-sm font-semibold mb-3">{t.pipeline}</div>
            <ol className="space-y-2">
              {m.pipeline.map((s) => (
                <li key={s.n} className="flex items-start gap-3">
                  <span className={`mt-0.5 grid place-items-center size-5 shrink-0 rounded-full ${statusBg[s.status]}`}>{statusIcon[s.status]}</span>
                  <div className="text-sm leading-tight">
                    <div className={s.status === 'todo' ? 'text-ink/45' : ''}>{s.n}. {t.steps[s.n - 1] || s.title}</div>
                    <div className="text-xs text-olive">{s.note}</div>
                  </div>
                </li>
              ))}
            </ol>
          </Card>

          <Card>
            <div className="flex items-center gap-2 text-sm font-semibold"><ShieldCheck size={16} className="text-olive" /> Geometry Lock</div>
            <p className="text-xs text-ink/60 mt-1">{t.lockNote}</p>
            {fails.length > 0 && <div className="mt-2 text-sm text-[#B4553A]">{fails.length} {t.mismatch}</div>}
            <ul className="mt-3 space-y-1.5">
              {(showAll ? checks : checks.slice(0, 6)).map((c, i) => (
                <li key={i} className="text-xs flex gap-2">
                  {c.ok ? <Check size={13} className="text-olive shrink-0 mt-0.5" /> : <X size={13} className="text-[#B4553A] shrink-0 mt-0.5" />}
                  <span><span className="font-medium">{c.name}</span> <span className="text-ink/55">— {c.detail}</span></span>
                </li>
              ))}
            </ul>
            <button onClick={() => setShowAll((v) => !v)} className="mt-2 text-xs text-olive flex items-center gap-1">
              {showAll ? t.less : `${t.all} (${checks.length})`} <ChevronDown size={12} className={showAll ? 'rotate-180' : ''} />
            </button>
            {lock.summary.assumptions.length > 0 && (
              <div className="mt-4 rounded-2xl bg-[#F3EDE1] p-3">
                <div className="text-xs font-semibold flex items-center gap-1"><AlertTriangle size={13} className="text-[#B4553A]" /> {t.assumptions}</div>
                <ul className="mt-1 list-disc pl-4 text-xs text-ink/70 space-y-0.5">{lock.summary.assumptions.map((a, i) => <li key={i}>{a}</li>)}</ul>
              </div>
            )}
          </Card>

          <Card>
            <div className="flex items-center gap-2 text-sm font-semibold"><Ruler size={16} className="text-olive" /> {t.areas}</div>
            {areas.map((lv) => (
              <div key={lv.level} className="mt-3">
                <div className="flex justify-between text-xs font-medium"><span>{lv.level}</span><span>{lv.gross.toFixed(1)} {t.gross}</span></div>
                <table className="w-full text-xs mt-1 text-ink/70"><tbody>
                  {lv.rooms.map((r) => <tr key={r.name} className="border-t border-ink/5"><td className="py-0.5">{r.name}</td><td className="text-right">{r.area.toFixed(1)} m²</td></tr>)}
                  {lv.terrace > 0 && <tr className="border-t border-ink/5"><td className="py-0.5">{t.terrace}</td><td className="text-right">{lv.terrace.toFixed(1)} m²</td></tr>}
                </tbody></table>
              </div>
            ))}
          </Card>
        </aside>

        {/* right pane */}
        <main className="order-1 lg:order-2 space-y-5 min-w-0">
          <div className="h-[52vh] min-h-[360px]">
            <Viewer src={P + 'model.glb'} levels={b.levels.length} t={t} />
          </div>
          {mv && <MassingPlayer src={P + 'massing.mp4'} poster={P + 'massing_poster.jpg'} meta={mv} t={t} />}
          <div className="flex items-center justify-between">
            <h2 className="font-serif text-2xl">{t.results}</h2>
            <a href={P + 'model.glb'} download className="text-xs text-olive flex items-center gap-1"><Box size={13} /> {t.glb}</a>
          </div>
          <div className="masonry columns-1 sm:columns-2 xl:columns-3">
            {m.results.map((r, i) => (
              <motion.button key={r.id} layoutId={r.id} onClick={() => setOpen(r)}
                initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}
                className="block w-full text-left rounded-3xl overflow-hidden bg-white border border-ink/5 hover:shadow-lg transition-shadow">
                <img src={P + (r.render || r.file)} alt={t.res[r.id] || r.title} loading="lazy" className="w-full bg-paper" />
                <div className="px-4 py-3 flex items-center justify-between">
                  <div><div className="text-sm font-semibold">{t.res[r.id] || r.title}</div><div className="text-xs text-olive">{r.kind}</div></div>
                  {!r.render && r.id === 'birdseye' && <span className="text-[10px] rounded-full border border-olive/40 px-2 py-0.5 text-olive">{t.diagram}</span>}
                  {r.render && <span className="text-[10px] rounded-full border border-olive/40 px-2 py-0.5 text-olive">{t.viz}</span>}
                </div>
              </motion.button>
            ))}
          </div>
        </main>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div className="fixed inset-0 z-50 bg-ink/60 backdrop-blur-sm p-4 md:p-10 overflow-y-auto" onClick={() => setOpen(null)}
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <motion.div layoutId={open.id} onClick={(e) => e.stopPropagation()} className="mx-auto max-w-5xl rounded-3xl bg-paper overflow-hidden">
              <div className="flex items-center justify-between px-5 py-3">
                <div><div className="font-semibold">{t.res[open.id] || open.title}</div><div className="text-xs text-olive">{open.kind}</div></div>
                <div className="flex items-center gap-1">
                  <a href={P + open.file} download className="p-2 rounded-full hover:bg-ink/5" title={t.download}><Download size={16} /></a>
                  <button onClick={() => setOpen(null)} className="p-2 rounded-full hover:bg-ink/5" aria-label={t.close}><X size={18} /></button>
                </div>
              </div>
              {(open.extra || [open.render || open.file]).map((f) => <img key={f} src={P + f} alt={open.title} className="w-full" />)}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
