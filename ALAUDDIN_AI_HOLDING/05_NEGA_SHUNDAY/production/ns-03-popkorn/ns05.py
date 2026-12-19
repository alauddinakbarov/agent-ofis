"""Nega shunday? 03 «Nega popkorn yoriladi?» — 33 kadr, hammasi 3D (Blender), real don/popkorn/tova materiallari. Montaj After Effects'da.

Ishga tushirish: blender -b -P ns05.py -- SHOT OUT_DIR MODE   (yoki bpy: sys.argv = ['x', SHOT, OUT, MODE])
MODE: full (Eevee, 1080x1920) | preview/still (Cycles, 540x960) | stillfull | anchors | draft
Kadr uzunligi shots.json dan (diktor so'z vaqtlari bo'yicha, make_shots.py).
Faktlar: Virot & Ponomarenko 2015 (J. R. Soc. Interface 12:20141247) — script.md.
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Quaternion, noise
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
SHOT = argv[0] if len(argv) > 0 else "S1"
OUT = argv[1] if len(argv) > 1 else "/tmp/ns4"
MODE = argv[2] if len(argv) > 2 else "full"
os.makedirs(OUT, exist_ok=True)
HERE = os.environ.get("NS_HERE") or (os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd())
SH = {s["shot"]: s for s in json.load(open(os.path.join(HERE, "shots.json")))["shots"]}
FR = SH[SHOT]["frames"]
FPS = 30
W, H = (540, 960) if MODE in ("preview", "still", "draft") else (1080, 1920)
if MODE == "stillfull": MODE = "still"; W, H = 1080, 1920
if MODE == "draft" and os.environ.get("NS_RES"): W, H = map(int, os.environ["NS_RES"].split("x"))
U = 30.0  # 1 metr = 30 birlik
G = 9.81
RHO_W, RHO_I = 999.8, 916.8  # kg/m3, 0 C (Lumen/OpenStax)

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
PAPER, GRAPH, GREY, GRID, RED = "FAF8F3", "2B2B2B", "5A5A5A", "D9D6CE", "C8102E"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
CYC = MODE in ("preview", "still", "draft") or bool(os.environ.get("NS_CYCLES"))
if CYC:
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("NS_SAMPLES", 24)); sc.cycles.use_denoising = True
    if os.environ.get("NS_GPU"):  # Mac: Cycles Metal GPU
        try:
            cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "METAL"; cp.get_devices()
            for d in cp.devices: d.use = True
            sc.cycles.device = "GPU"
        except Exception as ex: print("GPU yo'q", ex)
    sc.cycles.max_bounces = 12; sc.cycles.transmission_bounces = 12; sc.cycles.caustics_refractive = True
else:
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = eng; break
        except Exception: pass
    ee = sc.eevee
    for k, v in (("taa_render_samples", 64), ("use_raytracing", True), ("use_shadows", True), ("use_volumetric_shadows", True),
                 ("volumetric_tile_size", "4"), ("use_gtao", True), ("use_bloom", False)):
        try: setattr(ee, k, v)
        except Exception: pass
    try:
        ee.ray_tracing_method = "SCREEN"; ee.ray_tracing_options.resolution_scale = "1"; ee.ray_tracing_options.screen_trace_quality = 1.0
    except Exception: pass
    try: ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = False
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FR
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.use_freestyle = True; sc.render.line_thickness_mode = "ABSOLUTE"
LT = 2.4 if W >= 1000 else 1.3

def T(sec):  # soniya -> kadr
    return 1 + sec * FPS
DUR = FR / FPS

world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*srgb(PAPER), 1); bg.inputs[1].default_value = float(os.environ.get("NS_WORLD", 0.32))

COLS = {}
def col(name):
    if name not in COLS:
        c = bpy.data.collections.new(name); sc.collection.children.link(c); COLS[name] = c
    return COLS[name]

def light(kind, loc, rot, energy, size=1.0, color=(1, 1, 1)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "SUN": ld.angle = math.radians(4)
    if kind == "AREA": ld.size = size
    o = bpy.data.objects.new(kind, ld); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot); return o

def studio(key_az=-35, sun=3.2):
    k = float(os.environ.get("NS_LIGHT", 0.45))
    light("SUN", (0, 0, 10), (42, 8, key_az), sun * k * 1.25)
    light("AREA", (-6, -6, 7), (50, 0, -45), 300 * k * 0.4, size=6)          # yumshoq to'ldiruvchi
    light("AREA", (4, 3, 6), (-35, 0, 150), 260 * k * 0.25, size=3, color=(0.9, 0.96, 1.0))  # orqa kontur (rim)

# ---------- materiallar ----------
def P(m):
    return m.node_tree.nodes["Principled BSDF"]

def setp(p, name, val):
    try: p.inputs[name].default_value = val
    except Exception: pass

def mat(name, hexc, rough=0.7, emis=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = P(m)
    setp(p, "Base Color", (*srgb(hexc), 1)); setp(p, "Roughness", rough); setp(p, "Metallic", metal)
    if emis: setp(p, "Emission Color", (*srgb(hexc), 1)); setp(p, "Emission Strength", emis)
    return m

def eevee_refr(m, slab=False):
    for k, v in (("use_raytrace_refraction", True), ("use_screen_refraction", True), ("blend_method", "HASHED"),
                 ("surface_render_method", "DITHERED"), ("thickness_mode", "SLAB" if slab else "SPHERE")):
        try: setattr(m, k, v)
        except Exception: pass

def add_bump(m, scale, strength, detail=6.0):
    nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    try: nz.inputs["Detail"].default_value = detail
    except Exception: pass
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], P(m).inputs["Normal"])

def ice_mat(name="ice", frost=0.25):
    """Real muz: deyarli shaffof, och zangori-oq, IOR 1,31, sirt mayda notekis (erish izlari)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; p = P(m)
    setp(p, "Base Color", (0.90, 0.965, 1.0, 1)); setp(p, "Roughness", 0.06); setp(p, "IOR", 1.31)
    setp(p, "Transmission Weight", 1.0); setp(p, "Transmission", 1.0)
    setp(p, "Specular IOR Level", 0.5)
    add_bump(m, 9.0, frost); eevee_refr(m)
    return m

def ice_core_mat():  # muz kubining o'rtasidagi oq bulutli yadro (havo pufakchalari to'plami)
    m = bpy.data.materials.new("icecore"); m.use_nodes = True; p = P(m)
    setp(p, "Base Color", (0.95, 0.97, 1.0, 1)); setp(p, "Roughness", 0.5)
    setp(p, "Transmission Weight", 0.55); setp(p, "Transmission", 0.55); setp(p, "IOR", 1.05); setp(p, "Alpha", 0.55)
    add_bump(m, 4.0, 0.6); eevee_refr(m)
    return m

def bubble_mat():
    m = bpy.data.materials.new("bubble"); m.use_nodes = True; p = P(m)
    setp(p, "Base Color", (1, 1, 1, 1)); setp(p, "Roughness", 0.02); setp(p, "IOR", 1.0 / 1.31 if CYC else 1.0)
    setp(p, "Transmission Weight", 1.0); setp(p, "Transmission", 1.0); setp(p, "Specular IOR Level", 1.0)
    eevee_refr(m); return m

def water_mat(name="water", depth_tint=0.0):
    """Suv: IOR 1,333, juda och moviy; depth_tint>0 bo'lsa hajm bo'yicha moviy-yashil yutilish (okean)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = P(m)
    setp(p, "Base Color", (0.94, 0.98, 1.0, 1)); setp(p, "Roughness", 0.01); setp(p, "IOR", 1.333)
    setp(p, "Transmission Weight", 1.0); setp(p, "Transmission", 1.0)
    if depth_tint:
        va = nt.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (0.35, 0.72, 0.78, 1)
        va.inputs["Density"].default_value = depth_tint
        nt.links.new(va.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    eevee_refr(m, slab=False); return m

def glass_mat():
    m = bpy.data.materials.new("glass"); m.use_nodes = True; p = P(m)
    setp(p, "Base Color", (0.97, 0.99, 1.0, 1)); setp(p, "Roughness", 0.0); setp(p, "IOR", 1.5)
    setp(p, "Transmission Weight", 1.0); setp(p, "Transmission", 1.0)
    eevee_refr(m, slab=True); return m

def stone_mat():
    m = bpy.data.materials.new("stone"); m.use_nodes = True; nt = m.node_tree; p = P(m)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*srgb("4A4642"), 1); ramp.color_ramp.elements[1].color = (*srgb("8C857C"), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    setp(p, "Roughness", 0.85); add_bump(m, 22.0, 0.5); return m

def snow_mat():
    m = mat("snow", "F7F9FB", 0.9)
    setp(P(m), "Subsurface Weight", 0.3); setp(P(m), "Subsurface Radius", (0.4, 0.6, 0.9))
    add_bump(m, 3.0, 0.35); return m

def glacier_mat(zsplit=0.0):
    """Aysberg: suv ustida qor-oq, suv ostida firuza muz (zichlashgan muz ko'k/firuza ko'rinadi)."""
    m = bpy.data.materials.new("glacier"); m.use_nodes = True; nt = m.node_tree; p = P(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = zsplit - 0.15; mr.inputs["From Max"].default_value = zsplit + 0.05
    nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs[2], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.45, 0.78, 0.82, 1); mix.inputs[7].default_value = (0.95, 0.97, 0.99, 1)
    nt.links.new(mr.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeMath"); tr.operation = "SUBTRACT"; tr.inputs[0].default_value = 1.0
    nt.links.new(mr.outputs[0], tr.inputs[1]); sc_ = nt.nodes.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = 0.6
    nt.links.new(tr.outputs[0], sc_.inputs[0])
    for nm in ("Transmission Weight", "Transmission"):
        if nm in p.inputs: nt.links.new(sc_.outputs[0], p.inputs[nm])
    setp(p, "Roughness", 0.35); setp(p, "IOR", 1.31); setp(p, "Subsurface Weight", 0.15)
    add_bump(m, 2.5, 0.4); eevee_refr(m); return m

# ---------- geometriya ----------
def new_obj(name, bm, m, cname="obj", smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col(cname).objects.link(o)
    if m: me.materials.append(m)
    if smooth:
        for pg in me.polygons: pg.use_smooth = True
    return o

def empty(name, loc=(0, 0, 0), parent=None, cname="obj", rot=0):
    e = bpy.data.objects.new(name, None); col(cname).objects.link(e); e.location = loc
    if rot: e.rotation_euler = (math.radians(90), 0, 0)
    if parent: e.parent = parent
    return e

def sphere(loc, r, m, cname="obj", seg=16, parent=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg * 2 // 3), radius=r)
    o = new_obj("sph", bm, m, cname, smooth=True); o.location = loc
    if parent: o.parent = parent
    return o

def cyl(p1, p2, r, m, cname="obj", v=10, parent=None, r2=None):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r if r2 is None else r2, depth=max(d.length, 1e-4))
    o = new_obj("cyl", bm, m, cname, smooth=True)
    o.location = (p1 + p2) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    if parent: o.parent = parent
    return o

def box(size, loc, m, cname="obj", bevel=0.0, seg=3, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect="EDGES")
    o = new_obj("box", bm, m, cname, smooth=bool(bevel)); o.location = loc
    if parent: o.parent = parent
    return o

def arrow(p0, p1, r, m, parent=None, cname="obj"):
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0); hl = min(d.length * 0.3, r * 5)
    a = cyl(p0, p1 - d.normalized() * hl, r, m, cname, v=16, parent=parent)
    b = cyl(p1 - d.normalized() * hl, p1, r * 2.4, m, cname, v=16, parent=parent, r2=0.0001)
    return a, b

def key(o, path, f, val):
    setattr(o, path, val); o.keyframe_insert(path, frame=f)

def keyvis(o, f_on, f_off=None):  # paydo bo'lish/yo'qolish masshtab orqali
    s0 = o.scale.copy()
    if f_off is not None and f_off <= 1:
        o.hide_render = True; o.hide_viewport = True; return
    key(o, "scale", 1, (0, 0, 0)) if f_on > 1 else None
    if f_on > 1: key(o, "scale", max(1, f_on - 1), (0, 0, 0))
    key(o, "scale", f_on, s0)
    if f_off: key(o, "scale", f_off - 1, s0); key(o, "scale", f_off, (0, 0, 0))

def fcurves_of(ob):
    ad = getattr(ob, "animation_data", None)
    if not ad or not ad.action: return []
    act = ad.action; fcs = list(getattr(act, "fcurves", []) or [])
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: fcs += list(cb.fcurves)
    except Exception: pass
    return fcs

def finalize_interp():
    for ob in list(bpy.data.objects) + list(bpy.data.cameras) + list(bpy.data.materials):
        for fc in fcurves_of(ob):
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER" if ob.get("ease") else "LINEAR"

PIV = None
def camera(target, dist, elev, az0, az1, lens=50, ortho=None, dof=None, dist1=None, roll=0):
    """Qoida: obyektdan bir xil masofada linear aylanish; dist1 = sekin dolly-in (egasi ruxsati 15-dek)."""
    global PIV
    cd = bpy.data.cameras.new("Cam"); cd.lens = lens; cd.clip_start = 0.02; cd.clip_end = 3000
    cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24 * 16 / 9 if False else 36
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    piv = bpy.data.objects.new("pivot", None); sc.collection.objects.link(piv); piv.location = target
    cam.parent = piv; e = math.radians(elev)
    cam.location = (0, -dist * math.cos(e), dist * math.sin(e)); cam.rotation_euler = (math.radians(90) - e, math.radians(roll), 0)
    if dist1:
        cam.keyframe_insert("location", frame=1); cam.location = (0, -dist1 * math.cos(e), dist1 * math.sin(e)); cam.keyframe_insert("location", frame=FR)
    key(piv, "rotation_euler", 1, (0, 0, math.radians(az0))); key(piv, "rotation_euler", FR, (0, 0, math.radians(az1)))
    if dof:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = dof[0]
        for f, d in dof[1]:
            cd.dof.focus_distance = d; cd.dof.keyframe_insert("focus_distance", frame=f)
    PIV = piv
    pp = bpy.data.objects.get("paper")
    if pp is not None:  # qog'oz siklorama kamera bilan birga buriladi: devor doim obyekt ortida (aylanma stol effekti)
        key(pp, "rotation_euler", 1, (0, 0, math.radians(az0))); key(pp, "rotation_euler", FR, (0, 0, math.radians(az1)))
    return cam

ANCH = {}

# ---------- qog'oz siklorama (setka bilan) ----------
def paper_set(size=40.0, wall=True, cell=0.5, z0=0.0, y_bend=4.0, R=4.0):
    """Stol/devor bir butun qog'oz: kvadrat setka sirt bo'ylab teng. Muz va suv uni sindiradi."""
    bm = bmesh.new(); n = 160
    uvl = bm.loops.layers.uv.new("UV")
    verts = {}
    for i in range(n + 1):
        for j in range(n + 1):
            u = -size / 2 + size * i / n; s = -size / 2 + size * j / n
            if wall and s > y_bend:
                arc = s - y_bend
                if arc < R * math.pi / 2:
                    a = arc / R; y = y_bend + R * math.sin(a); z = R * (1 - math.cos(a))
                else:
                    y = y_bend + R; z = R + (arc - R * math.pi / 2)
            else:
                y, z = s, 0.0
            verts[(i, j)] = (bm.verts.new((u, y, z + z0)), (u, s))
    for i in range(n):
        for j in range(n):
            vs = [verts[(i, j)], verts[(i + 1, j)], verts[(i + 1, j + 1)], verts[(i, j + 1)]]
            f = bm.faces.new([v[0] for v in vs])
            for lp, v in zip(f.loops, vs): lp[uvl].uv = v[1]
    m = bpy.data.materials.new("paper"); m.use_nodes = True; nt = m.node_tree; p = P(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / cell, 1 / cell, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0; br.squash = 1.0
    br.inputs["Color1"].default_value = (*srgb(PAPER), 1); br.inputs["Color2"].default_value = (*srgb(PAPER), 1)
    br.inputs["Mortar"].default_value = (*srgb(GRID), 1); br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
    br.inputs["Bias"].default_value = 0.0
    nt.links.new(mp.outputs[0], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.06
    nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(nz.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], p.inputs["Base Color"]); setp(p, "Roughness", 0.95)
    nt.links.new(mx.outputs[2], p.inputs["Emission Color"]); setp(p, "Emission Strength", float(os.environ.get("NS_PEMIS", 0.12)))
    add_bump(m, 140.0, 0.08, detail=2.0)
    o = new_obj("paper", bm, m, "bg", smooth=True)
    return o


# =====================================================================================
#  03 «Nega popkorn yoriladi?» — popkorn obyektlari va kadrlar
#  Masshtab: don radiusi R = 1 birlik = 3,1 mm (Virot & Ponomarenko 2015, Table 1: R 3,1 mm, popkorn R 6,5 mm,
#  qobiq qalinligi 160 µm -> 0,052 R). Vaqt: maqoladagi ms belgilari (6,9 / 13,8 / 20,7 ms) AE'da yoziladi.
# =====================================================================================
KR = 1.0                 # don radiusi
FLR = 6.5 / 3.1          # popkorn radiusi (2,1 R)
HULL_T = 0.16 / 3.1      # qobiq qalinligi (R birligida)

def smooth01(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def ease_io(x):
    x = min(max(x, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * x)

# ---------- materiallar ----------
def kernel_mat(name="kernel", glow=None, offset=None):
    """Popkorn doni: yaltiroq qattiq qobiq, tepasi och sariq, uchi to'q sariq-jigarrang, yarim shaffof (SSS)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = P(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); co = tc.outputs["Object"]
    if offset is not None:  # mesh siljitilgan bo'lsa (gulbarglar), rang butun don koordinatasida qolsin
        va = nt.nodes.new("ShaderNodeVectorMath"); va.operation = "ADD"; va.inputs[1].default_value = tuple(offset)
        nt.links.new(co, va.inputs[0]); co = va.outputs[0]
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(co, sp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
    nt.links.new(co, nz.inputs["Vector"])
    add_ = nt.nodes.new("ShaderNodeMath"); add_.operation = "MULTIPLY_ADD"; add_.inputs[1].default_value = 0.25
    nt.links.new(nz.outputs["Fac"], add_.inputs[0]); nt.links.new(sp.outputs[2], add_.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (*srgb("5C2A08"), 1)   # uchi (tip cap) — to'q jigarrang
    cr.elements[1].position = 0.55; cr.elements[1].color = (*srgb("E07C00"), 1)  # to'yingan to'q sariq
    e = cr.elements.new(0.14); e.color = (*srgb("B85407"), 1)
    e = cr.elements.new(0.9); e.color = (*srgb("F5A800"), 1)                     # toj — oltin sariq
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.25; mr.inputs["From Max"].default_value = 1.25
    nt.links.new(add_.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], ramp.inputs[0])
    # murtak maskasi: −y yuzadagi oval -> och krem-sariq
    gx = nt.nodes.new("ShaderNodeMath"); gx.operation = "MULTIPLY"; gx.inputs[1].default_value = 1 / 0.42
    nt.links.new(sp.outputs[0], gx.inputs[0])
    gz0 = nt.nodes.new("ShaderNodeMath"); gz0.operation = "ADD"; gz0.inputs[1].default_value = 0.12
    nt.links.new(sp.outputs[2], gz0.inputs[0])
    gz = nt.nodes.new("ShaderNodeMath"); gz.operation = "MULTIPLY"; gz.inputs[1].default_value = 1 / 0.6
    nt.links.new(gz0.outputs[0], gz.inputs[0])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(gx.outputs[0], cmb.inputs[0]); nt.links.new(gz.outputs[0], cmb.inputs[1])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(cmb.outputs[0], ln.inputs[0])
    gm = nt.nodes.new("ShaderNodeMapRange"); gm.inputs["From Min"].default_value = 1.05; gm.inputs["From Max"].default_value = 0.35
    nt.links.new(ln.outputs["Value"], gm.inputs["Value"])
    side = nt.nodes.new("ShaderNodeMath"); side.operation = "LESS_THAN"; side.inputs[1].default_value = -0.05
    nt.links.new(sp.outputs[1], side.inputs[0])
    gmask = nt.nodes.new("ShaderNodeMath"); gmask.operation = "MULTIPLY"
    nt.links.new(gm.outputs[0], gmask.inputs[0]); nt.links.new(side.outputs[0], gmask.inputs[1])
    gmix = nt.nodes.new("ShaderNodeMix"); gmix.data_type = "RGBA"
    nt.links.new(gmask.outputs[0], gmix.inputs[0]); nt.links.new(ramp.outputs[0], gmix.inputs[6])
    gmix.inputs[7].default_value = (*srgb("F2C25A"), 1)
    nt.links.new(gmix.outputs[2], p.inputs["Base Color"])
    setp(p, "Roughness", 0.2); setp(p, "Coat Weight", 0.6); setp(p, "Coat Roughness", 0.06)
    setp(p, "Subsurface Weight", 0.12); setp(p, "Subsurface Radius", (1.0, 0.45, 0.1)); setp(p, "Subsurface Scale", 0.08)
    if glow:  # qizil urg'u (qobiq ta'kidlanadi)
        setp(p, "Emission Color", (*srgb(RED), 1)); setp(p, "Emission Strength", 0.0)
    add_bump(m, 18.0, 0.05, detail=3.0)
    return m

def endo_mat(name="endo", hexc="E7B865", sss=0.5, rough=0.45):
    m = mat(name, hexc, rough); p = P(m)
    setp(p, "Subsurface Weight", sss); setp(p, "Subsurface Radius", (1.0, 0.6, 0.3)); setp(p, "Subsurface Scale", 0.1)
    add_bump(m, 40.0, 0.08, detail=4.0); return m

def flake_mat(name="flake"):
    """Popkorn ko'pigi: ochiq joylari oppoq, botiqlari krem-sariq (AO), mayda hujayrali (voronoi), SSS."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = P(m)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.35
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[2].default_value = -0.1
    nt.links.new(ao.outputs["AO"], mx.inputs[0]); mx.inputs[1].default_value = 1.0
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(nz.outputs["Fac"], ad.inputs[1])
    sc_ = nt.nodes.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = 0.7
    nt.links.new(ad.outputs[0], sc_.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.25; cr.elements[0].color = (*srgb("E3B85A"), 1)   # botiq — krem-sariq
    cr.elements[1].position = 0.7; cr.elements[1].color = (*srgb("FFFCF4"), 1)    # bo'rtiq — oppoq
    e = cr.elements.new(0.5); e.color = (*srgb("F6EBCB"), 1)
    nt.links.new(sc_.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    setp(p, "Roughness", 0.75); setp(p, "Subsurface Weight", 0.5); setp(p, "Subsurface Radius", (1.0, 0.9, 0.7)); setp(p, "Subsurface Scale", 0.15)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 22.0
    try: vo.feature = "DISTANCE_TO_EDGE"
    except Exception: pass
    vo2 = nt.nodes.new("ShaderNodeTexNoise"); vo2.inputs["Scale"].default_value = 60.0; vo2.inputs["Detail"].default_value = 6.0
    hm = nt.nodes.new("ShaderNodeMath"); hm.operation = "MULTIPLY_ADD"; hm.inputs[1].default_value = 0.25
    nt.links.new(vo2.outputs["Fac"], hm.inputs[0]); nt.links.new(vo.outputs["Distance"], hm.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.invert = True
    nt.links.new(hm.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def foam_cut_mat():
    """Popkorn kesimi: yupqa devorli bo'sh hujayralar (ko'pik)."""
    m = bpy.data.materials.new("foamcut"); m.use_nodes = True; nt = m.node_tree; p = P(m)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 9.0
    try: vo.feature = "DISTANCE_TO_EDGE"
    except Exception: pass
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.03; cr.elements[0].color = (*srgb("E2D4AE"), 1)
    cr.elements[1].position = 0.09; cr.elements[1].color = (*srgb("F8F1E0"), 1)
    nt.links.new(vo.outputs["Distance"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    setp(p, "Roughness", 0.85); return m

def steel_mat():
    m = mat("steel", "C4C7CA", 0.5, metal=0.7); add_bump(m, 90.0, 0.03, detail=2.0)
    nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 25.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.34; mr.inputs["To Max"].default_value = 0.55
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], P(m).inputs["Roughness"])
    return m

def droplet_mat():
    m = mat("droplet", "8FC3DA", 0.05); p = P(m); setp(p, "Coat Weight", 1.0); setp(p, "Specular IOR Level", 0.8)
    setp(p, "Transmission Weight", 0.3); eevee_refr(m); return m

def steam_mat():
    """Bug': hajmli (volume) oq tuman, chetlari yumshoq (sfera markazidan zichlik kamayadi)."""
    m = bpy.data.materials.new("steam"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    out = nt.nodes["Material Output"]; pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (1, 1, 1, 1)
    try: pv.inputs["Absorption Color"].default_value = (1, 1, 1, 1)
    except Exception: pass
    try: pv.inputs["Emission Strength"].default_value = 0.25; pv.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    except Exception: pass
    tc = nt.nodes.new("ShaderNodeTexCoord"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.2; mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 1.2; mr.inputs["To Max"].default_value = 0.0
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
    nt.links.new(mr.outputs[0], mu.inputs[0]); nt.links.new(nz.outputs["Fac"], mu.inputs[1])
    nt.links.new(mu.outputs[0], pv.inputs["Density"]); nt.links.new(pv.outputs[0], out.inputs["Volume"])
    return m

# ---------- geometriya ----------
def kernel_bm(seed=1, r=KR):
    """Don shakli: tepasi keng va yumaloq, pastga ingichkalashib uchli (tip cap), yon tomoni yassi."""
    random.seed(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    off = Vector((seed * 1.7, seed * 0.3, 2.0))
    for v in bm.verts:
        x, y, z = v.co
        t = (z + 1) / 2                                   # 0 pastda .. 1 tepada
        taper = 0.5 + 0.5 * smooth01(t * 1.45)            # pastda ingichka, tepasi keng (tish shakli)
        pinch = 1.0 - 0.6 * smooth01((0.22 - t) / 0.22)  # uchi (tip cap) o'tkir
        zs = 1.05 - 0.22 * smooth01((t - 0.72) / 0.28)    # tepasi (toj) yassiroq
        nn = 1 + 0.03 * noise.noise(v.co * 3.0 + off)
        # murtak (germ): bir yuzida (−y) cho'ziq oval botiq — haqiqiy donda och sariq dog'
        g = ((x / 0.42) ** 2 + ((z + 0.12) / 0.62) ** 2) if y < 0 else 9.0
        dent = 1.0 - 0.12 * smooth01((1.0 - g) * 1.5) if y < 0 else 1.0
        v.co = Vector((x * 1.0 * taper * pinch, y * 0.56 * taper * pinch * dent, z * zs)) * r * nn
    return bm

def kernel(loc=(0, 0, 0), seed=1, m=None, cname="obj", rot=(0, 0, 0), name="kernel"):
    o = new_obj(name, kernel_bm(seed), m or kernel_mat(), cname, smooth=True)
    o.location = loc; o.rotation_euler = rot; return o

def half_bm(bm, keep_neg_x=True, fill=True):
    """x=0 tekisligi bo'yicha kesish (kamera +x tomonda, kesik yuza +x ga qaraydi)."""
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=keep_neg_x, clear_inner=not keep_neg_x)
    cap = None
    if fill:
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            f = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
            cap = f["faces"]
            for fc in cap: fc.material_index = 1
            bmesh.ops.triangulate(bm, faces=cap)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def cutaway_kernel(seed=1, cname="obj", glow_hull=False, droplets=34, dseed=5):
    """Don kesimi: qobiq (0,052 R), shishasimon endosperm (sariq-qahrabo), unsimon yadro (oq), murtak, suv tomchilari."""
    root = empty("cutaway", cname=cname)
    hm = kernel_mat("hull", glow=glow_hull)
    bm = half_bm(kernel_bm(seed), fill=False)
    hull = new_obj("hull", bm, hm, cname, smooth=True); hull.parent = root
    sd = hull.modifiers.new("solid", "SOLIDIFY"); sd.thickness = HULL_T; sd.offset = -1; sd.use_rim = True
    ins = 1 - HULL_T
    def inner(scale, shift, mats, xo, nm, sseed):
        bm = kernel_bm(sseed)
        for v in bm.verts: v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + Vector(shift)
        bm = half_bm(bm)
        o = new_obj(nm, bm, mats[0], "fx", smooth=True); o.data.materials.append(mats[1]); o.parent = root; o.location.x = xo
        return o
    horn = endo_mat("horny", "E3A847", 0.6, 0.35)
    inner((ins, ins, ins), (0, 0, 0), (horn, horn), 0.0015, "endo", seed)
    flour = endo_mat("floury", "F5EEDC", 0.25, 0.7)
    inner((0.55, 0.62, 0.55), (0, 0, 0.18), (flour, flour), 0.003, "core", seed)
    germ = endo_mat("germ", "F0DCA0", 0.3, 0.55)
    g = inner((0.2, 0.17, 0.32), (0, -0.18, -0.42), (germ, germ), 0.0045, "germ", seed)
    # suv: mayda tomchilar (endosperm bo'ylab), kesik yuzada yarim botgan
    random.seed(dseed); dm = droplet_mat(); drops = []
    kb = kernel_bm(seed); sec = [v.co.copy() for v in kb.verts if abs(v.co.x) < 0.08]; kb.free()
    def halfw(z): 
        c = [abs(q.y) for q in sec if abs(q.z - z) < 0.06]; return max(c) if c else 0.0
    zs = [q.z for q in sec]; zlo, zhi = min(zs), max(zs)
    tries = 0
    while len(drops) < droplets and tries < 3000:
        tries += 1
        z = random.uniform(zlo + 0.25, zhi - 0.15); hw = halfw(z) * 0.78
        if hw < 0.12: continue
        y = random.uniform(-hw, hw)
        if any((Vector((0, y, z)) - d).length < 0.14 for d in drops): continue
        drops.append(Vector((0, y, z)))
    dobjs = []
    for p in drops:
        s = sphere((0.01, p.y, p.z), random.uniform(0.03, 0.05), dm, "fx", seg=14, parent=root)
        s.scale = (0.6, 1, 1); dobjs.append(s)
    return root, hull, dobjs, hm

def metaball_flake(seed=3, r=FLR, cname="obj", name="flake", center=(0, 0, 0)):
    """Popkorn 'kapalak' shakli: markaz + 9-13 ta bo'rtiq + 20-30 mayda 'gulkaram' pufak (metaball)."""
    random.seed(seed)
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.05; mb.render_resolution = 0.035; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); col(cname).objects.link(o); o.location = center
    k = r / 2.1
    els = [((0, 0, 0), 0.85), ((0.22, 0.1, 0.12), 0.7), ((-0.2, -0.12, -0.1), 0.7)]
    for i in range(random.randint(9, 13)):
        th = random.uniform(0, 2 * math.pi); ph = math.acos(random.uniform(-0.75, 0.9)); d = random.uniform(0.6, 1.0)
        c = Vector((d * math.sin(ph) * math.cos(th), d * math.sin(ph) * math.sin(th), d * math.cos(ph)))
        rr = random.uniform(0.38, 0.62); els.append((tuple(c), rr))
        for j in range(random.randint(2, 3)):  # lob ustidagi mayda pufaklar (g'adir-budur sirt)
            dd = c + Vector([random.uniform(-1, 1) for _ in range(3)]).normalized() * rr * random.uniform(0.6, 0.95)
            els.append((tuple(dd), random.uniform(0.16, 0.28)))
    for (p, rr) in els:
        e = mb.elements.new(); e.co = Vector(p) * k; e.radius = rr * k; e.stiffness = 2.0
    mb.materials.append(flake_mat())
    return o

FLAKE_CACHE = {}
def flake_mesh(seed=3, cname="obj", loc=(0, 0, 0), name="flakem", cut=False, grow=None, shrink=0.42):
    """Metaball -> mesh + mayda burishma (displace). grow=(f0,f1): shakl kaliti — ko'pik don ichidan tashqariga o'sadi.
    Qaytaradi obyekt; obj["zmin"] = eng past nuqta (joylashtirish uchun)."""
    if seed not in FLAKE_CACHE:
        mo = metaball_flake(seed, cname="tmp", name="mb%d" % seed)
        bpy.context.view_layer.update()
        tmp = mesh_from(mo, "tmp%d" % seed); col("tmp").objects.link(tmp); bpy.data.objects.remove(mo)
        tx = bpy.data.textures.new("crinkle%d" % seed, "VORONOI"); tx.noise_scale = 0.22; tx.distance_metric = "DISTANCE"
        d1 = tmp.modifiers.new("d1", "DISPLACE"); d1.texture = tx; d1.strength = -0.09; d1.mid_level = 0.5
        tx2 = bpy.data.textures.new("lump%d" % seed, "CLOUDS"); tx2.noise_scale = 0.45
        d2 = tmp.modifiers.new("d2", "DISPLACE"); d2.texture = tx2; d2.strength = 0.16
        tx3 = bpy.data.textures.new("fine%d" % seed, "VORONOI"); tx3.noise_scale = 0.07; tx3.distance_metric = "DISTANCE"
        d3 = tmp.modifiers.new("d3", "DISPLACE"); d3.texture = tx3; d3.strength = -0.05; d3.mid_level = 0.5
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp)
        me.materials.clear(); me.materials.append(flake_mat())
        for pg in me.polygons: pg.use_smooth = True
        FLAKE_CACHE[seed] = me
    me = FLAKE_CACHE[seed].copy() if (cut or grow) else FLAKE_CACHE[seed]
    o = bpy.data.objects.new(name, me); col(cname).objects.link(o); o.location = loc
    o["zmin"] = min(v.co.z for v in me.vertices)
    if cut:
        bm = bmesh.new(); bm.from_mesh(me); half_bm(bm); bm.to_mesh(me); bm.free()
        me.materials.append(foam_cut_mat())
    if grow:  # basis = don ichiga siqilgan; "grow" = to'liq popkorn
        f0, f1 = grow
        full = [v.co.copy() for v in me.vertices]
        o.shape_key_add(name="Basis")
        sk = o.shape_key_add(name="grow")
        for i, v in enumerate(me.vertices):
            sk.data[i].co = full[i]
            d = full[i].length
            v.co = full[i] * (shrink / max(d, 1e-3)) * (0.7 + 0.3 * min(d / 2.0, 1.0))
        for i, kb in enumerate(me.shape_keys.key_blocks[0].data): kb.co = me.vertices[i].co
        kb = me.shape_keys.key_blocks["grow"]
        kb.value = 0.0; kb.keyframe_insert("value", frame=1); kb.keyframe_insert("value", frame=max(1, int(f0)))
        kb.value = 1.0; kb.keyframe_insert("value", frame=int(f1))
    return o

def flake_hull_bits(parent, seed=3, n=3, cname="obj"):
    """Popkorn tagida qolgan qobiq bo'laklari (to'q sariq, yupqa, egilgan)."""
    random.seed(seed + 50); m = kernel_mat("bits"); out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.55)
        a0 = random.uniform(0, 6.28)
        for f in list(bm.faces):
            c = f.calc_center_median()
            if c.z > -0.2 or abs(math.atan2(c.y, c.x) - a0) % 6.28 > 0.9: bm.faces.remove(f)
        for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
        o = new_obj("bit", bm, m, cname, smooth=True); o.parent = parent
        sd = o.modifiers.new("s", "SOLIDIFY"); sd.thickness = 0.03
        o.location = (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), -FLR * 0.55)
        o.rotation_euler = (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), a0); out.append(o)
    return out

def _unused_mesh_from(obj, name):  # (eski)
    return None

def mesh_from(obj, name):
    dg = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
    o = bpy.data.objects.new(name, me); return o

def pan(r=7.0, cname="obj"):
    """Po'lat tova: tub + egilgan devor (lathe)."""
    prof = [(0, 0), (r - 0.6, 0), (r, 0.25), (r + 0.5, 1.3), (r + 0.62, 1.32), (r + 0.18, 0.28), (r - 0.6, 0.08), (0, 0.08)]
    bm = bmesh.new(); vs = [bm.verts.new((a, 0, z - 0.08)) for a, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=160, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = new_obj("pan", bm, steel_mat(), cname, smooth=True)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=128, radius=r - 0.55)
    fl = new_obj("panfloor", bm, steel_mat(), "fx"); fl.location.z = 0.002
    return o

def thermometer(loc, h=4.0, t_keys=((1, 20), (30, 100)), tmax=200.0, cname="obj"):
    """Termometr: shisha naycha, qizil suyuqlik (harorat bo'yicha ko'tariladi), shkala chiziqlari (har 20 °C)."""
    root = empty("thermo", loc, cname=cname)
    g = glass_mat() if CYC else mat("tglass", "EEF3F5", 0.05)
    if not CYC: setp(P(g), "Alpha", 0.35); eevee_refr(g)
    cyl((0, 0, 0.35), (0, 0, h), 0.16, g, cname, v=24, parent=root); sphere((0, 0, 0.3), 0.3, g, cname, seg=24, parent=root)
    red = mat("tred", RED, 0.25); sphere((0, 0, 0.3), 0.22, red, "fx", seg=20, parent=root)
    col_ = cyl((0, 0, 0.3), (0, 0, 1.3), 0.075, red, "fx", v=12, parent=root)
    z0, z1 = 0.6, h - 0.3
    def zt(T_): return z0 + (z1 - z0) * T_ / tmax
    dk = mat("tick", GRAPH, 0.5)
    for i in range(0, int(tmax) + 1, 20):
        L = 0.22 if i % 100 == 0 else 0.13
        cyl((0.17, 0, zt(i)), (0.17 + L, 0, zt(i)), 0.012, dk, cname, v=6, parent=root)
    col_.rotation_mode = "QUATERNION"
    for f, T_ in t_keys:  # suyuqlik ustuni: pastki uchi qoladi, uzunlik o'zgaradi
        z = zt(T_); key(col_, "location", f, (0, 0, (0.3 + z) / 2)); key(col_, "scale", f, (1, 1, (z - 0.3) / 1.0))
    ANCH["ttop"] = ("thermo", Vector((0.4, 0, zt(t_keys[-1][1]))))
    return root, zt

def gauge(loc, keys=((1, 0), (40, 10)), vmax=10, r=1.3, cname="obj", name="gauge"):
    """Bosim o'lchagich (manometr): 0..10 bar, qizil strelka. -135° .. +135°."""
    root = empty(name, loc, cname=cname); root.rotation_euler = (math.radians(90), 0, 0)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=r, radius2=r, depth=0.35)
    new_obj("gbody", bm, steel_mat(), cname, smooth=True).parent = root
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=r * 0.88)
    face = new_obj("gface", bm, mat("gface", PAPER, 0.8), "fx"); face.parent = root; face.location = (0, 0, 0.18)
    dk = mat("gtick", GRAPH, 0.5); red = mat("gred", RED, 0.35)
    def ang(v): return math.radians(135 - 270 * v / vmax)
    for i in range(0, vmax + 1):
        a = ang(i); L = 0.22 if i % 5 == 0 else 0.13
        p0 = Vector((math.cos(a) * r * 0.82, math.sin(a) * r * 0.82, 0.19)); p1 = Vector((math.cos(a) * (r * 0.82 - L), math.sin(a) * (r * 0.82 - L), 0.19))
        cyl(p0, p1, 0.02 if i % 5 == 0 else 0.013, red if i == vmax else dk, "fx", v=6, parent=root)
    hub = sphere((0, 0, 0.22), 0.1, red, cname, seg=16, parent=root)
    nd = empty(name + "_nd", (0, 0, 0.21), parent=root); nd["ease"] = 1
    cyl((0, -0.18, 0), (0, r * 0.75, 0), 0.03, red, "fx", v=8, parent=nd, r2=0.012)
    for f, v in keys: key(nd, "rotation_euler", f, (0, 0, ang(v) - math.pi / 2))
    ANCH[name] = (name, Vector((0, -r * 0.45, 0.3)))
    return root

def steam_puffs(origin, direction, f0, f1, n=26, seed=9, spread=0.5, speed=3.0, size=(0.12, 0.35), cname="fx"):
    """Bug' bulutchasi: yoriqdan chiqadi, kengayadi, ko'tariladi, so'nadi (masshtab orqali)."""
    random.seed(seed); m = steam_mat(); d0 = Vector(direction).normalized()
    for i in range(n):
        fs = int(f0 + (f1 - f0) * random.uniform(0, 0.7)); life = random.randint(14, 30)
        dv = (d0 + Vector([random.uniform(-spread, spread) for _ in range(3)])).normalized() * speed * random.uniform(0.6, 1.2)
        s = sphere(origin, random.uniform(*size) * 1.6, m, cname, seg=12)
        key(s, "scale", 1, (0, 0, 0)); key(s, "scale", max(1, fs - 1), (0, 0, 0))
        for j in range(0, life + 1, 2):
            f = fs + j; t = j / FPS
            if f > FR + 2: break
            p = Vector(origin) + dv * t + Vector((0, 0, 0.8 * t * t))
            g = 1 + 3.0 * j / life; fade = 1 - smooth01((j - life * 0.6) / (life * 0.4))
            key(s, "location", f, p); key(s, "scale", f, (g * fade, g * fade, g * fade))

def crack_line(obj_bm_seed, f0, f1, seed=2, cname="obj", width=0.012, lift=1.003):
    """Qobiqdagi yoriq: don sirti bo'ylab tasodifiy yo'l (geodezik shoxlar), bevel bilan chiziladi."""
    random.seed(seed)
    bm = kernel_bm(obj_bm_seed); bm.verts.ensure_lookup_table()
    tree_pts = [v.co.copy() for v in bm.verts]
    def surf(p):  # eng yaqin sirt nuqtasi (taxminiy)
        best = min(tree_pts, key=lambda q: (q - p).length_squared); return best * lift
    pts = []; p = Vector((0.9, -0.1, 0.55)); d = Vector((0.0, 0.2, -1.0)).normalized()
    for i in range(40):
        pts.append(surf(p)); d = (d + Vector([random.uniform(-0.35, 0.35) for _ in range(3)]) * 0.6).normalized(); p = surf(p + d * 0.06) / lift
    cu = bpy.data.curves.new("crack", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = width; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts): sp.points[i].co = (q.x, q.y, q.z, 1)
    o = bpy.data.objects.new("crack", cu); col(cname).objects.link(o)
    o.data.materials.append(mat("crackm", "3A1E08", 0.6))
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=1); cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=f1)
    return o

def petals(seed, f0, f1, cname="obj", m=None, hinge_z=-0.45, n=4, open_deg=150):
    """Qobiq yorilib ochiladi: tepa qismi n ta 'gulbarg'ga bo'linadi, har biri tagidagi o'q atrofida tashqariga qayriladi."""
    m = m or kernel_mat("petal"); objs = []
    random.seed(seed + 3); a_off = random.uniform(0, 6.28)
    base = kernel_bm(seed)
    for f in list(base.faces):
        if f.calc_center_median().z > hinge_z: base.faces.remove(f)
    for v in [v for v in base.verts if not v.link_faces]: base.verts.remove(v)
    b = new_obj("hullbase", base, m, cname, smooth=True); b.modifiers.new("s", "SOLIDIFY").thickness = HULL_T
    objs.append(b)
    for k in range(n):
        bm = kernel_bm(seed); lo = a_off + k * 2 * math.pi / n; hi = lo + 2 * math.pi / n
        for f in list(bm.faces):
            c = f.calc_center_median(); a = (math.atan2(c.y, c.x) - lo) % (2 * math.pi)
            if c.z <= hinge_z or a > (hi - lo): bm.faces.remove(f)
        for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
        mid = (lo + hi) / 2; hp = Vector((0.55 * math.cos(mid), 0.55 * 0.74 * math.sin(mid), hinge_z * 1.12))
        piv = empty("petpiv", hp, cname=cname); piv["ease"] = 1
        for v in bm.verts: v.co -= hp
        o = new_obj("petal", bm, kernel_mat("petal%d" % k, offset=hp) if m is None or m.name.startswith("petal") else m, cname, smooth=True); o.parent = piv; o.modifiers.new("s", "SOLIDIFY").thickness = HULL_T
        axis = Vector((-math.sin(mid), math.cos(mid), 0))
        q1 = Quaternion(axis, math.radians(open_deg * random.uniform(0.85, 1.1)))
        piv.rotation_mode = "QUATERNION"
        key(piv, "rotation_quaternion", 1, (1, 0, 0, 0)); key(piv, "rotation_quaternion", f0, (1, 0, 0, 0)); key(piv, "rotation_quaternion", f1, q1)
        key(piv, "scale", 1, (1, 1, 1)); key(piv, "scale", f0, (1, 1, 1)); key(piv, "scale", f1, (0.62, 0.62, 0.62))
        objs.append(piv)
    return objs

def burst(f_crack, f_full, seed=1, fseed=3, center=(0, 0, 0)):
    """To'liq yorilish: yoriq -> gulbarglar ochiladi -> ko'pik markazdan o'sadi."""
    root = empty("burst", center); root["ease"] = 1
    root.rotation_euler = (math.radians(90), 0, 0)
    zl = 0.72; zf = FLR * 0.82
    key(root, "location", 1, (center[0], center[1], zl)); key(root, "location", max(1, f_crack), (center[0], center[1], zl))
    key(root, "location", max(2, f_full), (center[0], center[1], zf))
    k = kernel(seed=seed); k.parent = root
    k.hide_render = True; k.hide_viewport = True  # gulbarglar + taglik butun donni yopadi; ustma-ust bo'lsa z-fighting (dog'li jigarrang)
    crack_line(seed, max(1, f_crack - 10), f_crack + 1).parent = root
    for o in petals(seed, f_crack + 1, f_full): o.parent = root
    fl = flake_mesh(fseed, loc=(0, 0, 0.1), grow=(f_crack + 1, f_full), name="burstfl"); fl.parent = root; fl["ease"] = 1
    steam_puffs(Vector(center) + Vector((0, 0, 0.9)), (0.2, -0.3, 1), f_crack, min(FR, f_crack + 12), n=14, seed=seed + 20, speed=2.0, size=(0.08, 0.2))
    return root, fl

def pan_scene(n_k=26, seed=11, pops=None, flakes_static=0, r_spread=5.2):
    """Tova ichida donlar; pops=[(kadr, indeks)]: shu donlar yorilib popkornga aylanadi va sakraydi."""
    pan(); random.seed(seed); pts = []
    while len(pts) < n_k + flakes_static:
        a = random.uniform(0, 6.28); rr = r_spread * math.sqrt(random.uniform(0, 1))
        p = Vector((rr * math.cos(a), rr * math.sin(a), 0))
        if all((p - q).length > 1.55 for q in pts): pts.append(p)
    km = kernel_mat(); ks = []
    variants = [flake_mesh(s, "tmp", name="fv%d" % s) for s in (3, 5, 8)]
    for i, p in enumerate(pts[:n_k]):
        o = kernel((p.x, p.y, 0.72), seed=i % 7 + 1, m=km, rot=(math.radians(random.uniform(70, 110)), 0, random.uniform(0, 6.28)))
        ks.append(o)
    for i, p in enumerate(pts[n_k:]):
        v = variants[i % 3]; o = bpy.data.objects.new("fl", v.data); col("obj").objects.link(o)
        o.location = (p.x, p.y, FLR * 0.8); o.rotation_euler = [random.uniform(0, 6.28) for _ in range(3)]
    for f, i in (pops or []):
        if f > FR: continue
        o = ks[i]; keyvis(o, 1, f)
        v = variants[i % 3]; fo = bpy.data.objects.new("pop", v.data); col("obj").objects.link(fo); fo["ease"] = 0
        p0 = o.location.copy(); vz = random.uniform(5.0, 7.0); vx = Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)) * 1.2
        rot0 = Vector([random.uniform(0, 6.28) for _ in range(3)]); w = Vector([random.uniform(-9, 9) for _ in range(3)])
        key(fo, "scale", 1, (0, 0, 0)); key(fo, "scale", f - 1, (0, 0, 0)); key(fo, "scale", f + 2, (1, 1, 1))
        for ff in range(f, FR + 1):
            t = (ff - f) / FPS; z = p0.z + vz * t - 0.5 * 9.81 * 3.2 * t * t
            zf = FLR * 0.8
            if z < zf and t > 0.05: z = zf; vx *= 0.0; w *= 0.0
            key(fo, "location", ff, (p0.x + vx.x * t, p0.y + vx.y * t, z)); key(fo, "rotation_euler", ff, rot0 + w * t)
            if z == zf: break
    for v in variants: bpy.data.objects.remove(v)
    return ks

# ---------- kadrlar ----------
# Kadr ichidagi sekinlashtirish: real vaqt ~ yuzdan bir soniyalar, ekranda 1-2 s (AE'da "≈ N× sekin" yozuvi).

def S1():  # HOOK: yorilish makro, sekin harakat (ilk kadrdanoq harakat)
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    root, fl = burst(4, 34, seed=1, fseed=3, center=(0, 0, 1.15))
    ANCH["k"] = Vector((0, 0, 1.6))
    camera(Vector((0, 0, 1.4)), 7.0, 12, -16, -4, lens=56, dist1=6.2, dof=(2.8, [(1, 6.6)]))

def S2():  # popkorn havoda aylanadi, qobiq bo'laklari ajraladi (boshqa burchak)
    paper_set(cell=0.5); studio(key_az=60, sun=3.0)
    fl = flake_mesh(3, loc=(0, 0, 2.6)); fl["ease"] = 0
    bits = flake_hull_bits(fl, 3, 3)
    for b in bits:
        p0 = b.location.copy(); dv = Vector((random.uniform(-1, 1), random.uniform(-1, 1), -0.6)) * 1.8
        key(b, "location", 1, p0); key(b, "location", FR, p0 + dv)
    key(fl, "rotation_euler", 1, (0.2, -0.3, 0.0)); key(fl, "rotation_euler", FR, (1.4, 0.6, 1.1))
    key(fl, "location", 1, (0, 0, 2.2)); key(fl, "location", FR, (0.3, 0, 3.1))
    steam_puffs(Vector((0, 0, 1.8)), (0, 0, 1), 1, 20, n=12, seed=4, speed=1.5, size=(0.08, 0.2))
    ANCH["fl"] = ("flakem", Vector((0, 0, 0.3)))
    camera(Vector((0, 0, 2.6)), 9.5, 6, 40, 58, lens=48, dof=(3.2, [(1, 9.5)]))

def S3():  # tovada ko'p don, sekin aylanish
    paper_set(cell=0.5); studio(key_az=-30, sun=3.0)
    pan_scene(26, seed=11, pops=[(FR - 12, 4)])
    ANCH["k"] = Vector((0, 0, 0.8))
    camera(Vector((0, 0, 0.3)), 19.0, 42, -20, -5, lens=45)

def S4():  # bitta don makro, yaltiroq qobiq, rack focus
    paper_set(cell=0.5); studio(key_az=-50, sun=3.2)
    k = kernel((0, 0, 0.62), seed=1, rot=(math.radians(-90), 0, 0.4))  # murtak (och dog') tepaga qaragan, uchi yon tomonda
    bpy.context.view_layer.update(); k.location.z -= min((k.matrix_world @ v.co).z for v in k.data.vertices) - 0.004
    ANCH["k"] = Vector((0, 0, 1.3))
    camera(Vector((0, 0, 0.7)), 6.0, 30, 20, 40, lens=58, dof=(2.0, [(1, 9.0), (18, 6.0)]))

def S5():  # kesim: ichida suv tomchilari
    paper_set(cell=0.5); studio(key_az=-20, sun=3.2)
    root, hull, drops, hm = cutaway_kernel(1)
    root.location = (0, 0, 1.12); root.rotation_euler = (0, 0, 0)
    for i, d in enumerate(drops):
        s0 = d.scale.copy(); key(d, "scale", 1, (0, 0, 0)); key(d, "scale", 6 + i, (0, 0, 0)); key(d, "scale", 12 + i, s0)
    ANCH["water"] = ("cutaway", Vector((0.03, 0.15, 0.45)))
    if SHOT == "S5b":  # yaqinroq: tomchilar (suv ~20 mg)
        camera(Vector((0, 0.1, 1.5)), 4.2, 14, 84, 94, lens=58, dist1=3.8)
    else:
        camera(Vector((0, 0, 1.25)), 6.2, 10, 72, 86, lens=54, dist1=5.6)

def S6():  # qobiq ta'kidlanadi (qizil), qalinligi 0,16 mm
    paper_set(cell=0.5); studio(key_az=-20, sun=3.2)
    root, hull, drops, hm = cutaway_kernel(1, glow_hull=True)
    root.location = (0, 0, 1.12)
    p = P(hm); es = p.inputs["Emission Strength"]
    es.default_value = 0.0; es.keyframe_insert("default_value", frame=1); es.keyframe_insert("default_value", frame=8)
    es.default_value = 0.7; es.keyframe_insert("default_value", frame=18)
    ANCH["hull"] = ("cutaway", Vector((0.03, 0.62, 0.5)))
    camera(Vector((0.0, 0.35, 1.6)), 3.4, 18, 96, 104, lens=54)

def S7():  # don tovada qiziydi: termometr 20 -> 100 °C
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0); pan(r=3.6); kernel((0, 0, 0.72), seed=1, rot=(math.radians(90), 0, 0.3))
    thermometer((1.9, 1.3, 0), h=4.2, t_keys=((1, 20), (FR, 100)))
    ANCH["k"] = Vector((0, 0, 0.8))
    camera(Vector((0.9, 0.5, 1.5)), 9.5, 20, -14, -6, lens=55)

def boil_cutaway(arrows=False, vapor=False, bub=True):
    root, hull, drops, hm = cutaway_kernel(1)
    root.location = (0, 0, 1.12)
    random.seed(21); wm = mat("bub", "FFFFFF", 0.1); setp(P(wm), "Alpha", 0.75); eevee_refr(wm)
    for i, d in enumerate(drops):
        if bub:  # qaynash: tomchida pufakchalar paydo bo'lib, kattalashadi va titraydi
            for j in range(2):
                b = sphere((0.04, d.location.y + random.uniform(-0.02, 0.02), d.location.z + random.uniform(-0.02, 0.02)), 0.02, wm, "fx", seg=8, parent=root)
                fon = random.randint(3, 20); key(b, "scale", 1, (0, 0, 0)); key(b, "scale", fon, (0, 0, 0))
                for f in range(fon, FR + 1, 3): key(b, "scale", f, [1 + 0.6 * smooth01((f - fon) / 20) + 0.15 * math.sin(f * 1.7 + i)] * 3)
        if vapor:  # tomchilar bug'ga aylanadi: oq, kattaroq
            s0 = d.scale.copy(); key(d, "scale", 1, s0); key(d, "scale", FR, s0 * 1.5)
    if arrows:  # bug' bosimi: markazdan qobiqqa qarab qizil strelkalar, pulsatsiya
        red = mat("ared", RED, 0.4)
        for i in range(10):
            a = i / 10 * 2 * math.pi
            d = Vector((0, 0.7 * math.cos(a) * 0.74, 0.95 * math.sin(a) * (1 if math.sin(a) > 0 else 0.8)))
            p0 = Vector((0.06, 0, 0.1)) + d * 0.35; p1 = Vector((0.06, 0, 0.1)) + d * 0.85
            e = empty("arw", (0, 0, 0), parent=root)
            arrow(p0, p1, 0.03, red, parent=e)
            f_on = 2 + i; key(e, "scale", 1, (0, 0, 0)); key(e, "scale", f_on, (0, 0, 0)); key(e, "scale", f_on + 6, (1, 1, 1))
            for f in range(f_on + 6, FR + 1, 6): key(e, "scale", f, [1.0 + 0.08 * ((f // 6) % 2)] * 3)
    return root

def S8a():  # 100 °C dan oshganda suv qaynaydi (kesimda)
    paper_set(cell=0.5); studio(key_az=-20, sun=3.2)
    boil_cutaway(bub=True)
    ANCH["water"] = ("cutaway", Vector((0.03, 0.15, 0.45)))
    camera(Vector((0, 0, 1.25)), 5.4, 10, 80, 90, lens=54)

def S8b():  # ichida bosim ko'tariladi
    paper_set(cell=0.5); studio(key_az=-20, sun=3.2)
    boil_cutaway(arrows=True, vapor=True, bub=True)
    ANCH["p"] = ("cutaway", Vector((0.06, 0.0, 0.1)))
    camera(Vector((0, 0, 1.25)), 5.2, 8, 95, 88, lens=54)

def S9a():  # ~180 °C
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0); pan(r=3.6); kernel((0, 0, 0.72), seed=1, rot=(math.radians(90), 0, 0.3))
    thermometer((1.9, 1.3, 0), h=4.2, t_keys=((1, 100), (int(FR * 0.8), 180), (FR, 180)))
    camera(Vector((1.4, 1.0, 2.4)), 7.5, 12, -6, 2, lens=48)

def S9b():  # bosim 10 bar
    paper_set(cell=0.5); studio(key_az=-30, sun=3.2)
    gauge((0, 0, 1.8), keys=((1, 1), (int(FR * 0.75), 10), (FR, 10)))
    camera(Vector((0, 0, 1.8)), 6.5, 6, -8, 4, lens=60)

def S10():  # havo bosimi 1 bar vs 10 bar
    paper_set(cell=0.5); studio(key_az=-30, sun=3.2)
    gauge((-1.7, 0, 1.6), keys=((1, 1), (FR, 1)), name="g1", r=1.15)
    gauge((1.7, 0, 1.6), keys=((1, 1), (14, 1), (40, 10), (FR, 10)), name="g10", r=1.15)
    camera(Vector((0, 0, 1.6)), 14.0, 6, -4, 4, lens=55)

def S11():  # qobiq yoriladi (makro)
    paper_set(cell=0.5); studio(key_az=-50, sun=3.2)
    root = empty("k11", (0, 0, 0.72), rot=1); k = kernel(seed=1); k.parent = root
    crack_line(1, 6, FR - 6, width=0.011).parent = root
    ANCH["c"] = ("k11", Vector((0.9, -0.1, 0.4)))
    camera(Vector((0.3, 0, 0.9)), 5.6, 14, 70, 82, lens=62, dof=(2.4, [(1, 5.6)]))

def S12a():  # kraxmal ko'pikka aylanib bo'rtadi (sekin)
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    burst(2, FR + 30, seed=1, fseed=3, center=(0, 0, 1.15))
    camera(Vector((0, 0, 1.6)), 7.0, 10, -30, -22, lens=54)

def S12b():  # bir zumda shishadi
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    root, fl = burst(-26, FR - 6, seed=1, fseed=3, center=(0, 0, 1.15))
    camera(Vector((0, 0, 1.9)), 8.2, 12, -22, -14, lens=50)

def S13():  # don va popkorn yonma-yon: 2 marta katta
    paper_set(cell=0.5); studio(key_az=-35, sun=3.2)
    kernel((-2.6, 0, 1.12), seed=1, rot=(0, 0, 0.3))
    fl = flake_mesh(3, loc=(1.6, 0, 0)); fl.location.z = -fl["zmin"]
    dk = mat("ruler", GRAPH, 0.5); red = mat("rr", RED, 0.4)
    for x0, rr, m_ in ((-2.6, 1.0, dk), (1.6, FLR, red)):  # o'lchov chizig'i (diametr) — qog'oz ustida
        cyl((x0 - rr, -2.6, 0.02), (x0 + rr, -2.6, 0.02), 0.025, m_, v=8)
        for s in (-1, 1): cyl((x0 + s * rr, -2.6, 0.02), (x0 + s * rr, -2.6, 0.35), 0.02, m_, v=8)
    ANCH["k"] = Vector((-2.6, -2.6, 0.3)); ANCH["fl"] = Vector((1.6, -2.6, 0.3))
    camera(Vector((-0.5, -0.8, 1.3)), 14.5, 22, -6, 6, lens=50)

def S14a():  # kesimlar: don zich, popkorn ichi ko'pik (zichlik 8 marta kam)
    paper_set(cell=0.5); studio(key_az=-20, sun=3.2)
    root, *_ = cutaway_kernel(1, droplets=0); root.location = (1.6, -1.2, 1.12)
    fl = flake_mesh(3, loc=(-0.8, 1.0, 0), name="flcut", cut=True); fl.location.z = -fl["zmin"]
    ANCH["k"] = Vector((1.6, -1.2, 2.4)); ANCH["fl"] = Vector((-0.8, 1.0, 4.0))
    camera(Vector((0.4, 0.0, 1.7)), 12.0, 12, 86, 94, lens=50)

def S14b():  # tarozi: massa deyarli bir xil (172 vs 165 mg) — muvozanatda
    paper_set(cell=0.5); studio(key_az=-35, sun=3.2)
    metal = steel_mat(); dark = mat("dark", GRAPH, 0.5); red = mat("red", RED, 0.4)
    box((3.2, 2.0, 0.3), (0, 0, 0.15), mat("wood", "B9A68A", 0.6), bevel=0.04)
    cyl((0, 0, 0.3), (0, 0, 5.6), 0.12, metal); sphere((0, 0, 5.7), 0.22, red)
    beam = empty("beam", (0, 0, 5.7)); beam["ease"] = 1; L = 2.6
    cyl((-L, 0, 0), (L, 0, 0), 0.09, dark, parent=beam)
    hps = []
    for sx in (-1, 1):
        hp = empty("hp", (sx * L, 0, 0), parent=beam); hp["ease"] = 1; hps.append(hp)
        for a in (0, 2.094, 4.189): cyl((0, 0, 0), (0.85 * math.cos(a), 0.85 * math.sin(a), -3.0), 0.02, metal, parent=hp)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1.0, radius2=0.85, depth=0.12)
        pn = new_obj("pn", bm, metal, smooth=True); pn.parent = hp; pn.location = (0, 0, -3.05)
    k = kernel((0, 0, -3.05 + 1.12), seed=1); k.parent = hps[0]
    f = flake_mesh(3, loc=(0, 0, 0)); f.location.z = -3.0 - f["zmin"]; f.parent = hps[1]
    # 172 mg vs 165 mg: qiyalik juda kichik (hisob: ~0,5° ga ham yetmaydi) -> deyarli to'g'ri, ozgina tebranib to'xtaydi
    for fr, a in ((1, 4.0), (10, -2.0), (20, 1.0), (32, -0.4), (46, 0.2), (FR, 0.15)):
        key(beam, "rotation_euler", fr, (0, math.radians(a), 0))
        for hp in hps: key(hp, "rotation_euler", fr, (0, -math.radians(a), 0))
    ANCH["k"] = ("hp", Vector((0, 0, -1.2))); ANCH["fl"] = ("hp.001", Vector((0, 0, -0.2)))
    camera(Vector((0, 0, 3.4)), 15.5, 6, -6, 4, lens=50)

def jump_sim(f0, v0=6.5, w=19 * 2 * math.pi * 0.25, g=9.81 * 3.2, slow=1.0):
    """Sakrash: ballistik; maqola: h ~ 1 sm (= 3,2 R), aylanish 19 Hz (ekranda sekinlashtirilgan)."""
    out = []
    for f in range(f0, FR + 1):
        t = (f - f0) / FPS / slow; z = v0 * t - 0.5 * g * t * t
        out.append((f, max(z, 0.0), w * t))
    return out

def leg_flake(seed=3, leg_keys=(), z_keys=(), center=(0, 0, 0)):
    """Popkorn + kraxmal 'oyog'i' (pastga cho'zilgan ko'pik ellipsoid), tovaga bosiladi. leg_keys: (kadr, uzunlik)."""
    fl = flake_mesh(seed, loc=center, name="legfl"); fl["ease"] = 1
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
    for v in bm.verts: v.co.z = (v.co.z - 1.0) * 0.9; v.co.x *= 0.3; v.co.y *= 0.3   # yuqori nuqtasi 0 da, pastga cho'ziladi
    leg = new_obj("leg", bm, flake_mat("legm"), smooth=True); leg.parent = fl; leg["ease"] = 1
    leg.location = (0.15, 0, fl["zmin"] * 0.55)
    for f, ln in leg_keys: key(leg, "scale", f, (1, 1, ln))
    for f, z in z_keys: key(fl, "location", f, (center[0], center[1], z))
    return fl, leg

def S15():  # popkorn tovada sakraydi (savol)
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    fl = flake_mesh(3, loc=(0, 0, 0)); fl["ease"] = 0; z0 = -fl["zmin"]
    js_ = jump_sim(8, v0=9.0, slow=2.0)
    for f, z, a in js_:
        key(fl, "location", f, (0.6 * (f - 8) / FPS, 0, z0 + z)); key(fl, "rotation_euler", f, (a * 0.5, a * 0.2, 0))
    key(fl, "location", 1, (0, 0, z0))
    ANCH["fl"] = ("flakem", Vector((0, 0, 0.3)))
    camera(Vector((0, 0, 3.0)), 14.0, 8, -10, -2, lens=55)

def S16():  # bug' chiqadi, lekin popkorn qimirlamaydi (raketa effekti yo'q)
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    fl = flake_mesh(3, loc=(0, 0, 0)); fl.location.z = -fl["zmin"]
    steam_puffs(Vector((0.9, -0.6, FLR * 0.9)), (1, -0.5, 0.3), 2, FR, n=40, seed=7, speed=3.0, size=(0.12, 0.32))
    ANCH["fl"] = ("flakem", Vector((0, 0, 0.5)))
    camera(Vector((0, 0, 2.2)), 11.5, 8, -24, -16, lens=60)

def S17():  # 6,9 ms: kraxmal "oyog'i" paydo bo'ladi
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    z0 = 2.05
    leg_flake(3, leg_keys=((1, 0.05), (FR, 0.95)), z_keys=((1, z0), (FR, z0 + 0.25)), center=(0, 0, z0))
    ANCH["leg"] = Vector((0.2, 0, 0.3))
    camera(Vector((0, 0, 1.8)), 9.0, 4, -60, -52, lens=65)

def S18():  # 13,8 ms: oyoq tovaga bosiladi (siqiladi), keyin prujinadek qaytadi
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    z0 = 2.3
    leg_flake(3, leg_keys=((1, 0.95), (int(FR * 0.55), 0.55), (FR, 1.05)),
              z_keys=((1, z0), (int(FR * 0.55), z0 - 0.4), (FR, z0 + 0.1)), center=(0, 0, z0))
    ANCH["leg"] = Vector((0.2, 0, 0.3))
    camera(Vector((0, 0, 1.6)), 8.0, 3, -52, -46, lens=48)

def S19():  # 20,7 ms: popkorn otilib ketadi (~1 sm), aylanadi; traektoriya izi
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    fl, e = leg_flake(3, leg_keys=((1, 1.05), (8, 0.1)), z_keys=(), center=(0, 0, 2.4))
    fl["ease"] = 0
    for f, z, a in jump_sim(2, v0=11.0, slow=2.5):
        key(fl, "location", f, (0.9 * (f - 2) / FPS, 0, 2.4 + z)); key(fl, "rotation_euler", f, (0, a * 0.35, 0))
    dk = mat("trail", RED, 0.5)
    for f, z, a in jump_sim(2, v0=11.0, slow=2.5)[::3]:  # traektoriya nuqtalari
        s = sphere((0.9 * (f - 2) / FPS, -0.2, 2.4 + z), 0.05, dk, "fx", seg=8); keyvis(s, f)
    ANCH["top"] = Vector((0.6, 0, 2.4 + 3.2))
    camera(Vector((0.6, 0, 3.4)), 13.0, 3, -40, -34, lens=55)

def S20():  # yoriq — ovoz yo'q (to'lqin grafigi AE'da tekis)
    paper_set(cell=0.5); studio(key_az=-50, sun=3.2)
    root = empty("k20", (0, 0, 0.72), rot=1); k = kernel(seed=2); k.parent = root
    crack_line(2, 4, FR - 10, seed=5, width=0.011).parent = root
    ANCH["c"] = ("k20", Vector((0.9, -0.1, 0.3)))
    camera(Vector((0.2, 0, 0.9)), 5.8, 10, 64, 74, lens=62, dof=(2.6, [(1, 5.8)]))

def S21a():  # olimlar fikricha: bug' otilib chiqadi
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    root = empty("k21", (0, 0, 0.72), rot=1); k = kernel(seed=2); k.parent = root
    crack_line(2, 1, 2, seed=5, width=0.011).parent = root
    steam_puffs(Vector((0.9, -0.1, 1.5)), (1, -0.2, 0.6), 4, FR, n=30, seed=12, speed=3.5, size=(0.08, 0.22))
    camera(Vector((0.5, 0, 1.3)), 7.6, 8, 60, 70, lens=54)

def S21b():  # bug' bulut + popkorn ochila boshlaydi
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    burst(-4, FR + 20, seed=2, fseed=5, center=(0, 0, 1.15))
    steam_puffs(Vector((0.9, -0.1, 1.6)), (1, -0.2, 0.6), 1, FR, n=34, seed=13, speed=3.5, size=(0.1, 0.25))
    camera(Vector((0.4, 0, 1.7)), 7.5, 8, 22, 30, lens=50)

def S22():  # 6 ms: yoriq -> bug' (vaqt chizig'i AE'da)
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    root = empty("k22", (0, 0, 0.72), rot=1); k = kernel(seed=2); k.parent = root
    crack_line(2, 2, 22, seed=5, width=0.012).parent = root
    steam_puffs(Vector((0.9, -0.1, 1.5)), (1, -0.2, 0.6), 34, FR, n=26, seed=14, speed=3.5, size=(0.08, 0.22))
    ANCH["c"] = ("k22", Vector((0.9, -0.1, 0.3)))
    camera(Vector((0.4, 0, 1.2)), 7.2, 8, 70, 62, lens=56)

def S23():  # demak: tovada popkorn ketma-ket yoriladi
    paper_set(cell=0.5); studio(key_az=-30, sun=3.0)
    random.seed(31); pops = sorted([(random.randint(3, FR - 4), i) for i in random.sample(range(26), 12)])
    pan_scene(26, seed=11, pops=pops, flakes_static=5)
    camera(Vector((0, 0, 0.6)), 18.0, 34, -4, 8, lens=45)

def S24a():  # takror: suv -> bug' -> bosim
    paper_set(cell=0.5); studio(key_az=-20, sun=3.2)
    boil_cutaway(arrows=True, vapor=True, bub=True)
    camera(Vector((0, 0, 1.25)), 5.4, 8, 84, 92, lens=54)

def S24b():  # bosim qobiqni yorib yuboradi (to'liq yorilish)
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0)
    burst(6, 40, seed=1, fseed=8, center=(0, 0, 1.15))
    camera(Vector((0, 0, 1.7)), 7.8, 12, 10, 22, lens=50, dist1=7.0)

def S25a():  # savol: tova to'la popkorn
    paper_set(cell=0.5); studio(key_az=-30, sun=3.0)
    pan_scene(1, seed=17, flakes_static=22, r_spread=5.4)
    camera(Vector((0, 0, 0.8)), 17.0, 46, 10, 18, lens=45)

def S25b():  # yorilmagan don (qizil yorliq AE'da)
    paper_set(cell=0.5); studio(key_az=-30, sun=3.0)
    ks = pan_scene(1, seed=17, flakes_static=22, r_spread=5.4)
    k = ks[0]; ANCH["k"] = (k.name, Vector((0, 0, 0)))
    camera(k.location.copy(), 7.5, 30, 20, 28, lens=60, dist1=6.5, dof=(3.0, [(1, 7.5)]))

def SDROP():  # kirish: don qizigan tovaga tushadi va sakraydi (hisoblangan: erkin tushish + urilish, tiklanish koeff. 0,35)
    paper_set(cell=0.5); studio(key_az=-40, sun=3.0); pan(r=3.6)
    k = kernel((0, 0, 4.5), seed=1, rot=(math.radians(-90), 0, 0.4)); k["ease"] = 0
    g = 9.81 * U / FPS / FPS * 0.35   # sekinlashtirilgan (1/1,7 tezlik), birlik/kadr^2
    bpy.context.view_layer.update(); zmin = min((k.matrix_world @ v.co).z for v in k.data.vertices)
    z, v, zr, e = 4.5, 0.0, 4.5 - zmin + 0.004, 0.35   # zr: don tovaga tegib turadigan balandlik (mesh pastki nuqtasidan)
    for f in range(1, FR + 1):
        key(k, "location", f, (0.08 * (f / FR), 0, z)); key(k, "rotation_euler", f, (math.radians(-90) + 0.004 * min(f, 30), 0, 0.4 + 0.006 * f))
        v -= g; z += v
        if z < zr: z = zr; v = -v * e
        if abs(v) < g * 1.5 and z <= zr + 0.01: v = 0.0; z = zr
    ANCH["k"] = ("kernel", Vector((0, 0, 0)))
    camera(Vector((0, 0, 1.0)), 9.0, 14, -24, -14, lens=55)

def SLAW():  # Klapeyron–Klauzius: harorat 100->180 °C, to'yingan bug' bosimi hisoblangan (L = 40,65 kJ/mol)
    paper_set(cell=0.5); studio(key_az=-30, sun=3.2)
    def p_bar(Tc): return 1.01325 * math.exp(40650.0 / 8.314 * (1 / 373.15 - 1 / (Tc + 273.15)))
    f_end = int(FR * 0.85); tk, pk = [], []
    for f in range(1, FR + 1, 3):
        x = min(1.0, (f - 1) / max(1, f_end - 1)); Tc = 100 + 80 * x
        tk.append((f, Tc)); pk.append((f, p_bar(Tc)))
    thermometer((-1.15, 0, 0.0), h=4.0, t_keys=tuple(tk))
    gauge((0.95, 0, 2.1), keys=tuple(pk), vmax=12, r=0.95, name="gl")
    if SHOT == "SLAW2":
        camera(Vector((-0.1, 0, 3.6)), 10.5, 8, 4, 10, lens=50)  # obyektlar pastda, tepada p–T grafigi (AE)
    else:
        camera(Vector((-0.1, 0, 2.0)), 12.5, 6, -6, 2, lens=50)

def S26():  # logo: shesterna + qizil nuqta
    paper_set(cell=0.5); studio()
    teeth = 12; r0, r1 = 0.9, 1.15
    bm = bmesh.new(); vs = []
    for i in range(teeth * 4):
        ang = i / (teeth * 4) * 2 * math.pi; r = r1 if (i % 4) in (1, 2) else r0
        vs.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), 0)))
    f = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z += 0.3
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    gear = new_obj("gear", bm, mat("g", GRAPH, 0.4, metal=0.3)); gear["ease"] = 1; gear.location = (0, 0, 2.0)
    key(gear, "rotation_euler", 1, (math.radians(90), math.radians(-140), 0)); key(gear, "scale", 1, (0.01, 0.01, 0.01))
    key(gear, "scale", 12, (1, 1, 1)); key(gear, "rotation_euler", 16, (math.radians(90), 0, 0)); key(gear, "rotation_euler", FR, (math.radians(90), math.radians(8), 0))
    dot = sphere((0, -0.35, 5.0), 0.42, mat("dot", RED, 0.35), seg=32); dot["ease"] = 1
    for f, z in ((1, 5.2), (10, 5.2), (17, 2.0), (21, 2.25), (25, 2.0)): key(dot, "location", f, (0, -0.35, z))
    ANCH["logo"] = Vector((0, 0, 2.0))
    camera(Vector((0, 0, 2.0)), 9.0, 4, -6, 6, lens=50)

ALIAS = {"S5b": "S5", "S1b": "S1", "SLAW2": "SLAW"}
globals()[ALIAS.get(SHOT, SHOT)]()
finalize_interp()

# ---------- Freestyle: faqat "obj" kolleksiyasi (qog'oz fonda chiziq yo'q) ----------
vl = sc.view_layers[0]; vl.use_freestyle = True
fs = vl.freestyle_settings; fs.crease_angle = math.radians(130)
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("L")
ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
ls.select_by_collection = True; ls.collection = col("obj"); ls.collection_negation = "INCLUSIVE"
if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("LS")
ls.linestyle.color = srgb(GRAPH); ls.linestyle.thickness = LT; ls.linestyle.alpha = 0.85
try:  # qalam titrashi: chiziq qalinligi biroz o'zgaradi
    mod = ls.linestyle.thickness_modifiers.new("noise", "NOISE"); mod.amplitude = LT * 0.4; mod.period = 30
except Exception: pass

def anchors():
    res = {}
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        for k, v in ANCH.items():
            p = (bpy.data.objects[v[0]].matrix_world @ v[1]) if isinstance(v, tuple) else v
            c = world_to_camera_view(sc, sc.camera, p)
            res.setdefault(k, []).append([round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)])
    json.dump(res, open(os.path.join(OUT, SHOT + "_anchors.json"), "w"))
    print("ANCHORS", {k: v[0] for k, v in res.items()})

anchors()
if MODE != "anchors":
    if MODE in ("full", "draft"):
        d = os.path.join(OUT, SHOT); os.makedirs(d, exist_ok=True)
        sc.render.use_overwrite = bool(os.environ.get("NS_FORCE")); sc.render.use_placeholder = False  # navbat vaqti tugasa, keyingi ish qolgan kadrdan davom etadi
        sc.render.filepath = os.path.join(d, "f_"); bpy.ops.render.render(animation=True)
    else:
        frames = [FR // 2] if MODE == "still" else [1, FR // 2, FR]
        for f in frames:
            sc.frame_set(f); sc.render.filepath = os.path.join(OUT, "%s_%04d.png" % (SHOT, f))
            bpy.ops.render.render(write_still=True)
    print("DONE", SHOT, FR)
