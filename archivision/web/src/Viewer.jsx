import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { Layers, RotateCcw } from 'lucide-react'

const groupOf = (name) => (name.match(/^(ground|L\d+|roof)/) || [])[1]

export default function Viewer({ src, levels, t }) {
  const host = useRef(null)
  const api = useRef({})
  const [explode, setExplode] = useState(0)
  const [hidden, setHidden] = useState({})
  const [ready, setReady] = useState(false)

  useEffect(() => {
    const el = host.current
    const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.shadowMap.enabled = true
    renderer.toneMapping = THREE.ACESFilmicToneMapping
    el.appendChild(renderer.domElement)
    const scene = new THREE.Scene()
    scene.background = new THREE.Color('#ECEBE4')
    scene.fog = new THREE.Fog('#ECEBE4', 60, 140)
    const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 500)
    camera.position.set(-22, 18, 26)
    const controls = new OrbitControls(camera, renderer.domElement)
    controls.enableDamping = true
    controls.maxPolarAngle = Math.PI * 0.49
    scene.add(new THREE.HemisphereLight('#ffffff', '#b9b8a8', 1.6))
    const sun = new THREE.DirectionalLight('#fff4e0', 2.2)
    sun.position.set(-20, 30, 15)
    sun.castShadow = true
    sun.shadow.mapSize.set(2048, 2048)
    Object.assign(sun.shadow.camera, { left: -25, right: 25, top: 25, bottom: -25 })
    scene.add(sun)
    const root = new THREE.Group()
    scene.add(root)

    let frame = 0
    const render = () => { frame = 0; controls.update(); renderer.render(scene, camera) }
    const request = () => { if (!frame) frame = requestAnimationFrame(render) }
    controls.addEventListener('change', request)
    const resize = () => {
      const w = el.clientWidth, h = el.clientHeight
      renderer.setSize(w, h); camera.aspect = w / h; camera.fov = w / h < 1 ? 62 : 35; camera.updateProjectionMatrix(); request()
    }
    const ro = new ResizeObserver(resize); ro.observe(el)

    const groups = {}
    new GLTFLoader().load(src, (g) => {
      g.scene.traverse((o) => {
        if (!o.isMesh) return
        o.castShadow = o.receiveShadow = true
        const k = groupOf(o.name) || 'other'
        ;(groups[k] ||= []).push(o)
        if (o.material.transparent) o.material.depthWrite = false
      })
      root.add(g.scene)
      const box = new THREE.Box3().setFromObject(g.scene)
      const c = box.getCenter(new THREE.Vector3())
      controls.target.set(c.x, 3, c.z)
      camera.position.set(c.x - 22, 16, c.z + 24)
      setReady(true); request()
    })
    api.current = {
      setExplode: (v) => {
        Object.entries(groups).forEach(([k, ms]) => {
          const i = k === 'roof' ? (levels + 1) : k.startsWith('L') ? +k.slice(1) + 1 : 0
          ms.forEach((m) => { m.position.y = k === 'ground' ? 0 : i * v })
        }); request()
      },
      setHidden: (h) => { Object.entries(groups).forEach(([k, ms]) => ms.forEach((m) => { m.visible = !h[k] })); request() },
      reset: () => { camera.position.set(controls.target.x - 22, 16, controls.target.z + 24); request() },
    }
    return () => { ro.disconnect(); controls.dispose(); renderer.dispose(); el.innerHTML = '' }
  }, [src, levels])

  useEffect(() => { api.current.setExplode?.(explode) }, [explode, ready])
  useEffect(() => { api.current.setHidden?.(hidden) }, [hidden, ready])

  const keys = ['ground', ...Array.from({ length: levels }, (_, i) => `L${i}`), 'roof']
  const label = (k) => (k === 'ground' ? t.layers.ground : k === 'roof' ? t.layers.roof : `${+k.slice(1) + 1}${t.layers.level}`)
  return (
    <div className="relative h-full min-h-[360px] rounded-3xl overflow-hidden bg-[#ECEBE4]">
      <div ref={host} className="absolute inset-0" data-testid="viewer" />
      {!ready && <div className="absolute inset-0 grid place-items-center text-sm text-olive">{t.loading3d}</div>}
      <div className="absolute left-3 right-3 bottom-3 flex flex-wrap items-center gap-2 rounded-2xl bg-white/85 backdrop-blur px-3 py-2 text-xs">
        <Layers size={14} className="text-olive" />
        {keys.map((k) => (
          <button key={k} onClick={() => setHidden((h) => ({ ...h, [k]: !h[k] }))}
            className={`rounded-full px-2.5 py-1 border transition ${hidden[k] ? 'border-ink/20 text-ink/40' : 'border-olive bg-olive text-paper'}`}>
            {label(k)}
          </button>
        ))}
        <label className="ml-auto flex items-center gap-2">
          {t.explode}
          <input type="range" min="0" max="6" step="0.1" value={explode} onChange={(e) => setExplode(+e.target.value)} className="accent-[#5A5A40] w-24" />
        </label>
        <button onClick={() => api.current.reset?.()} title={t.resetCam} className="rounded-full p-1.5 hover:bg-ink/5"><RotateCcw size={14} /></button>
      </div>
    </div>
  )
}
