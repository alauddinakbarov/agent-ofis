import { useEffect, useRef, useState } from 'react'
import { Play, Pause, Volume2, VolumeX, Download } from 'lucide-react'

export default function MassingPlayer({ src, poster, meta, t }) {
  const v = useRef(null)
  const [time, setTime] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [muted, setMuted] = useState(true)
  const dur = meta.duration
  const ch = meta.chapters
  const cur = ch.reduce((a, c, i) => (time >= c.t ? i : a), 0)

  useEffect(() => {
    const el = v.current
    const on = () => setTime(el.currentTime)
    el.addEventListener('timeupdate', on)
    el.addEventListener('play', () => setPlaying(true))
    el.addEventListener('pause', () => setPlaying(false))
    return () => el.removeEventListener('timeupdate', on)
  }, [])
  const toggle = () => (v.current.paused ? v.current.play() : v.current.pause())
  const seek = (s) => { v.current.currentTime = s; setTime(s) }

  return (
    <section className="rounded-3xl bg-white border border-ink/5 p-4 md:p-5 grid md:grid-cols-[minmax(0,300px)_1fr] gap-5 items-start" data-testid="massing">
      <div className="relative rounded-2xl overflow-hidden bg-paper aspect-[9/16] w-full max-w-[300px] mx-auto">
        <video ref={v} src={src} poster={poster} muted={muted} playsInline preload="metadata" className="w-full h-full object-cover" onClick={toggle} />
      </div>
      <div className="min-w-0">
        <h2 className="font-serif text-2xl">{t.anim}</h2>
        <p className="text-sm text-ink/65 mt-1">{t.animNote}</p>
        <div className="flex items-center gap-2 mt-4">
          <button onClick={toggle} className="rounded-full bg-olive text-paper px-4 py-2 text-sm flex items-center gap-1.5" aria-label={playing ? t.pause : t.play}>
            {playing ? <Pause size={15} /> : <Play size={15} />} {playing ? t.pause : t.play}
          </button>
          <button onClick={() => setMuted((m) => !m)} className="rounded-full border border-ink/15 px-3 py-2 text-sm flex items-center gap-1.5" aria-label={muted ? t.soundOff : t.soundOn}>
            {muted ? <VolumeX size={15} /> : <Volume2 size={15} />} <span className="hidden sm:inline">{muted ? t.soundOff : t.soundOn}</span>
          </button>
          <span className="ml-auto text-xs tabular-nums text-olive">{time.toFixed(1)} / {dur.toFixed(1)} s</span>
        </div>
        <input type="range" min="0" max={dur} step="0.05" value={time} onChange={(e) => seek(+e.target.value)}
          className="w-full mt-4 accent-[#5A5A40]" aria-label="scrub" />
        <ol className="mt-3 grid grid-cols-3 gap-2">
          {ch.map((c, i) => (
            <li key={c.n}>
              <button onClick={() => seek(c.t + 0.01)} className={`w-full text-left rounded-xl px-3 py-2 text-xs transition border ${i === cur ? 'bg-olive text-paper border-olive' : 'border-ink/10 hover:border-olive/50'}`}>
                <span className="tabular-nums opacity-70">{String(c.n).padStart(2, '0')}</span> {t.stages[i]}
              </button>
            </li>
          ))}
        </ol>
        <div className="mt-3 text-xs text-olive">{ch[cur].metric}</div>
        <a href={src} download className="mt-3 inline-flex items-center gap-1 text-xs text-olive"><Download size={13} /> {t.mp4} · 1080×1920</a>
      </div>
    </section>
  )
}
