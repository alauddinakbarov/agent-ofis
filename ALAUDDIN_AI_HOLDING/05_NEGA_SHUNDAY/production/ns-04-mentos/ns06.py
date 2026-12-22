"""Nega shunday? 04 «Nega Mentos colani otib chiqaradi?» — hammasi 3D (Blender), real PET shisha, cola, Mentos, ko'pik.
Montaj After Effects'da (build_ae.py). Faktlar: Coffey, Am. J. Phys. 76, 551 (2008) — script.md.
Ishga tushirish: blender -b -P ns06.py -- SHOT OUT_DIR MODE   (MODE: full | still | stillfull | preview | anchors | draft)
Masshtab: 1 birlik = 1 sm. 2 l PET shisha ~31 sm (vizual o'lcham, maqolada yo'q — raqam sifatida aytilmaydi).
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Quaternion, noise
from bpy_extras.object_utils import world_to_camera_view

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
U = 1.0  # 1 birlik = 1 sm
G = 981.0  # sm/s2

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

# =====================================================================================
#  04 «Nega Mentos colani otib chiqaradi?» — obyektlar
# =====================================================================================
def studio_s(s=1.0, key_az=-35, sun=3.2):
    """studio() ning masshtabli varianti: chiroqlar sahna o'lchamiga mos uzoqlikda, quvvat s^2 bilan."""
    k = float(os.environ.get("NS_LIGHT", 0.45))
    light("SUN", (0, 0, 10 * s), (42, 8, key_az), sun * k * 1.25)
    light("AREA", (-6 * s, -6 * s, 7 * s), (50, 0, -45), 300 * k * 0.4 * s * s, size=6 * s)
    light("AREA", (4 * s, 3 * s, 6 * s), (-35, 0, 150), 260 * k * 0.25 * s * s, size=3 * s, color=(0.9, 0.96, 1.0))

def scene_set(s=1.0, cell=None):
    paper_set(size=40.0 * s, cell=cell or 0.5 * s, y_bend=4.0 * s, R=4.0 * s); studio_s(s)

def smooth01(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------- materiallar ----------
def pet_mat(name="pet"):
    """PET plastik: shaffof, IOR 1,57, juda yengil zangori."""
    m = bpy.data.materials.new(name); m.use_nodes = True; p = P(m)
    setp(p, "Base Color", (0.95, 0.98, 1.0, 1)); setp(p, "Roughness", 0.03); setp(p, "IOR", 1.57)
    setp(p, "Transmission Weight", 1.0); setp(p, "Transmission", 1.0); eevee_refr(m, slab=True); return m

def cola_mat(name="cola", light_=False):
    """Cola: to'q qizg'ish-jigarrang shaffof suyuqlik (IOR 1,34). light_=True — sxema kesimi uchun ochroq (ichi ko'rinsin)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = P(m)
    setp(p, "Base Color", (*srgb("C8782E" if light_ else "5E1E08"), 1)); setp(p, "Roughness", 0.02); setp(p, "IOR", 1.34)
    setp(p, "Transmission Weight", 1.0); setp(p, "Transmission", 1.0)
    if light_:
        va = nt.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (*srgb("B5651D"), 1)
        va.inputs["Density"].default_value = 0.08
        nt.links.new(va.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    eevee_refr(m); return m

def mentos_mat(name="mentos"):
    """Mentos: oq qand qobig'i, yarim-mat, mayda notekislik (makroda g'adir-budurlik ko'rinadi)."""
    m = mat(name, "F3F0E8", 0.42); p = P(m)
    setp(p, "Coat Weight", 0.25); setp(p, "Coat Roughness", 0.3); setp(p, "Subsurface Weight", 0.25)
    setp(p, "Subsurface Radius", (0.3, 0.25, 0.2)); setp(p, "Subsurface Scale", 0.1)
    add_bump(m, 55.0, 0.18, detail=8.0); return m

def foam_mat(name="foam"):
    """Cola ko'pigi: karamel-jigarrang va krem dog'lar (pufakchali ko'pik), chuqurlar to'qroq (AO), mayda pufakcha relyefi."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = P(m)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 6.0
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.38; rp.color_ramp.elements[1].position = 0.62
    rp.color_ramp.elements[0].color = (*srgb("B06A2C"), 1); rp.color_ramp.elements[1].color = (*srgb("F1DDB8"), 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs[0])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 3.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.55
    nt.links.new(rp.outputs[0], mx.inputs[6]); nt.links.new(ao.outputs["AO"], mx.inputs[7])
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    setp(p, "Roughness", 0.45); setp(p, "Subsurface Weight", 0.35); setp(p, "Subsurface Radius", (1.0, 0.6, 0.3)); setp(p, "Subsurface Scale", 0.6)
    setp(p, "Coat Weight", 0.3); setp(p, "Coat Roughness", 0.15)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 6.0
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def cbubble_mat():
    """Cola ichidagi CO2 pufakchasi: yaltiroq, chetlari oq (to'liq ichki qaytish)."""
    m = bpy.data.materials.new("cbub"); m.use_nodes = True; p = P(m)
    setp(p, "Base Color", (1, 1, 1, 1)); setp(p, "Roughness", 0.02); setp(p, "IOR", 1.0 / 1.34)
    setp(p, "Transmission Weight", 0.85); setp(p, "Transmission", 0.85); setp(p, "Coat Weight", 0.5)
    eevee_refr(m); return m

M = {}
def mats():
    if not M:
        M.update(pet=pet_mat(), cola=cola_mat(), colaL=cola_mat("colaL", True), mentos=mentos_mat(), foam=foam_mat(),
                 bub=cbubble_mat(), cap=mat("cap", RED, 0.35), label=mat("label", GRAPH, 0.6), labred=mat("labred", RED, 0.5),
                 C=mat("carb", GRAPH, 0.35), O=mat("oxy", RED, 0.3), steel=mat("steel", "C4C7CA", 0.45, metal=0.7))
    return M

# ---------- PET shisha (2 l) ----------
def bottle_profile():
    """(r, z) sm — tashqi profil pastdan yuqoriga. Tub yumaloq, tana, yelka, bo'yin."""
    pts = [(0.0, 0.25), (2.5, 0.0), (4.6, 0.6), (5.2, 2.0), (5.25, 18.0), (5.0, 21.5), (3.6, 25.0), (2.0, 27.6),
           (1.45, 28.6), (1.45, 31.0)]
    return pts

def lathe_solid(poly, angle=2 * math.pi, steps=96, name="lathe", m=None, cname="obj"):
    """Yopiq profil ko'pburchagi (r, z) ni Z o'qi atrofida aylantirib YOPIQ jism yasaydi (shaffof material uchun shart)."""
    bm = bmesh.new(); vs = [bm.verts.new((max(r, 0.0) * math.cos(-angle / 2), max(r, 0.0) * math.sin(-angle / 2), z)) for r, z in poly]
    f = bm.faces.new(vs)
    res = bmesh.ops.spin(bm, geom=[f] + vs + list(f.edges), cent=(0, 0, 0), axis=(0, 0, 1), angle=angle, steps=steps, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, m, cname, smooth=True)

def bottle(loc=(0, 0, 0), fill=24.0, half=False, light_=False, cap=True, level_keys=None, cname="obj"):
    """Shisha (devor 0,05 sm), ichida cola (fill — suyuqlik balandligi sm), qopqoq, yorliq. half=True — kesim (old yarmi olingan)."""
    mm = mats(); root = empty("bottle", loc, cname=cname)
    ang = math.pi if half else 2 * math.pi
    out = bottle_profile(); t = 0.06
    inner = [(max(r - t, 0.0), z + (t if i == 0 else 0)) for i, (r, z) in enumerate(out)]
    poly = out + list(reversed(inner))[:-1]
    sh = lathe_solid(poly, ang, 128 if not half else 64, "pet", mm["pet"], cname); sh.parent = root
    if half: sh.rotation_euler = (0, 0, math.radians(180)); 
    # suyuqlik: ichki profildan fill balandligigacha
    liq = []
    for r, z in inner:
        if z <= fill: liq.append((r - 0.02, z + 0.01))
    # fill sathidagi radius (chiziqli interpolatsiya)
    for i in range(len(inner) - 1):
        (r0, z0), (r1, z1) = inner[i], inner[i + 1]
        if z0 <= fill < z1: liq.append((r0 + (r1 - r0) * (fill - z0) / (z1 - z0) - 0.02, fill)); break
    lpoly = [(0.0, liq[0][1])] + liq + [(0.0, fill)]
    lq = lathe_solid(lpoly, ang, 128 if not half else 64, "liquid", mm["colaL" if light_ else "cola"], "fx"); lq.parent = root
    if half: lq.rotation_euler = (0, 0, math.radians(180))
    if level_keys:  # suyuqlik sathi tushadi (otilib chiqqan massa)
        for f, frac in level_keys: key(lq, "scale", f, (1, 1, frac))
    if not half:  # yorliq: grafit tasma + qizil chiziq (brend nomi yo'q)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=128, radius1=5.27, radius2=5.27, depth=6.0)
        lb = new_obj("label", bm, mm["label"], cname, smooth=True); lb.parent = root; lb.location = (0, 0, 11.0)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=128, radius1=5.29, radius2=5.29, depth=0.5)
        lr = new_obj("labred", bm, mm["labred"], "fx", smooth=True); lr.parent = root; lr.location = (0, 0, 12.6)
    cp = None
    if cap:
        cp = empty("capr", (0, 0, 31.0), parent=root)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1.65, radius2=1.65, depth=1.9)
        for v in bm.verts:  # qirralar (grip)
            a = math.atan2(v.co.y, v.co.x); rr = 1.65 + 0.05 * (1 if int(a / (2 * math.pi) * 48) % 2 else 0)
            if abs(math.hypot(v.co.x, v.co.y) - 1.65) < 1e-3: v.co.x, v.co.y = rr * math.cos(a), rr * math.sin(a)
        c = new_obj("cap", bm, mm["cap"], cname, smooth=False); c.parent = cp; c.location = (0, 0, 0.75)
    ANCH["mouth"] = ("bottle", Vector((0, 0, 31.5)))
    ANCH["body"] = ("bottle", Vector((5.4, 0, 14.0)))
    ANCH["liq"] = ("bottle", Vector((2.5, -1.0, 8.0)))
    return root, lq, cp

# ---------- Mentos ----------
def mentos(loc=(0, 0, 0), r=0.95, name="mentos", cname="obj", rot=(0, 0, 0)):
    """Mentos: yassi linza (diametr ~1,9 sm, qalinlik ~0,8 sm) — vizual o'lcham."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=r)
    for v in bm.verts:
        z = v.co.z / r; v.co.z = r * 0.42 * math.copysign(abs(z) ** 0.85, z)
    o = new_obj(name, bm, mats()["mentos"], cname, smooth=True); o.location = loc; o.rotation_euler = rot
    return o

# ---------- CO2 molekulasi ----------
def co2(loc, s=0.22, parent=None, cname="fx", rot=None):
    """O=C=O: markazda grafit uglerod, ikki yonida qizil kislorod (to'g'ri chiziqli molekula)."""
    mm = mats(); e = empty("co2", loc, parent=parent, cname=cname)
    e.rotation_euler = rot or (random.uniform(0, 3.14), random.uniform(0, 3.14), 0)
    sphere((0, 0, 0), s, mm["C"], cname, seg=14, parent=e)
    sphere((1.15 * s, 0, 0), s * 0.85, mm["O"], cname, seg=12, parent=e); sphere((-1.15 * s, 0, 0), s * 0.85, mm["O"], cname, seg=12, parent=e)
    return e

def jiggle(o, f0, f1, amp=0.15, drift=(0, 0, 0), seed=1, step=3):
    """Issiqlik harakati: kichik tasodifiy siljish (Perlin), ixtiyoriy umumiy oqim (drift sm/s)."""
    p0 = o.location.copy(); d = Vector(drift)
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / FPS
        n = Vector((noise.noise(Vector((t * 1.3, seed, 0))), noise.noise(Vector((seed, t * 1.3, 0))), noise.noise(Vector((0, seed, t * 1.3)))))
        key(o, "location", f, p0 + n * amp + d * t)

# ---------- pufakcha ----------
def bubble_life(p0, f_birth, r0, r1, rise=4.0, grow_t=0.6, f_end=None, wobble=0.15, seed=1, slow=1.0, top=None, parent=None):
    """Pufakcha tug'iladi (r0), o'sadi (r1), ko'tariladi (rise sm/s); top dan oshsa yo'qoladi."""
    b = sphere(p0, 1.0, mats()["bub"], "fx", seg=14, parent=parent); f_end = f_end or FR + 1
    key(b, "scale", 1, (0, 0, 0)); key(b, "scale", max(1, f_birth - 1), (0, 0, 0))
    for f in range(f_birth, f_end + 1, 2):
        t = (f - f_birth) / FPS / slow
        r = r0 + (r1 - r0) * smooth01(t / grow_t)
        z = p0[2] + rise * max(0.0, t - grow_t * 0.5) ** 1.3
        x = p0[0] + wobble * math.sin(t * 9 + seed); y = p0[1] + wobble * math.cos(t * 7 + seed)
        if top is not None and z > top: key(b, "scale", f, (0, 0, 0)); break
        key(b, "location", f, (x, y, z)); key(b, "scale", f, (r, r, r))
    return b

# ---------- ko'pik favvorasi (ballistik, hisoblangan: g = 981 sm/s2) ----------
FOAM = []
def _foam_update(scene, *_):
    for d in FOAM: _foam_build(d, scene.frame_current)

def _foam_build(d, frame):
    """Ko'pik ustuni (uzluksiz oqim): og'izdan chiqqan har bir «bo'lak» yoshi a bo'yicha halqa.
    z(a) = z0 + v·a − g·a²/2, radius yosh bilan kattalashadi; sirt notekisligi oqim bilan birga ko'tariladi."""
    me = d["me"]; t = (frame - d["f0"]) / FPS / d["slow"]; me.clear_geometry()
    if t <= 0: return
    A = min(t, d["amax"]); n_r = max(2, int(A / d["da"])); seg = 48; vs = []; fs = []
    for i in range(n_r + 1):
        a = A * i / n_r; te = t - a
        v = d["v"](te); z = d["o"].z + v * a - 0.5 * G * a * a
        r = d["r0"] * (1 + 5.0 * (a / d["amax"]) ** 1.3) * (0.4 + 0.6 * smooth01(i / 2.0)) if i < n_r else 0.05
        cx = d["o"].x + 3.0 * noise.noise(Vector((te * 3, 0.5, 7))) * a; cy = d["o"].y + 3.0 * noise.noise(Vector((te * 3, 9, 1))) * a
        for j in range(seg):
            ang = 2 * math.pi * j / seg
            q = Vector((math.cos(ang), math.sin(ang), te * 16.0))
            nz = 1 + 0.32 * noise.noise(q * 1.6) + 0.16 * noise.noise(q * 4.5 + Vector((3, 1, 0))) + 0.08 * noise.noise(q * 11 + Vector((7, 2, 0)))
            vs.append((cx + r * nz * math.cos(ang), cy + r * nz * math.sin(ang), z))
    for i in range(n_r):
        for j in range(seg):
            j2 = (j + 1) % seg; fs.append((i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j))
    me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = True

def fountain(origin, f0, v0=560.0, slow=1.0, seed=7, n=900, decay=0.3, f_stop=None, spread=0.16, size=(0.35, 1.0)):
    """Mentos favvorasi: pastda uzluksiz ko'pik ustuni (mesh, har kadrda hisoblanadi), tepada — tezlik kamaygach —
    ustun bo'laklarga ajraladi va tojdek yoyilib, g = 981 sm/s² bilan pastga tushadi. slow — sekin harakat koeffitsiyenti.
    Oqim tezligi vaqt bilan kamayadi (gaz zaxirasi tugaydi): v(te) = v0·(1 − decay·te/T)."""
    random.seed(seed); o = Vector(origin); f_stop = f_stop or FR; T = max(0.3, (FR - f0) / FPS / slow)
    vfun = lambda te: v0 * max(0.2, 1.0 - decay * max(0.0, te) / T)
    amax = 0.72 * v0 / G
    me = bpy.data.meshes.new("foamcol"); ob = bpy.data.objects.new("foamcol", me); col("obj").objects.link(ob)
    me.materials.append(mats()["foam"])
    FOAM.append(dict(me=me, f0=f0, slow=slow, o=o, v=vfun, amax=amax, da=0.012, r0=1.35))
    if _foam_update not in bpy.app.handlers.frame_change_pre: bpy.app.handlers.frame_change_pre.append(_foam_update)
    # toj: ustun uchidan ajralgan ko'pik bo'laklari (sferalar), bir xil ballistik qonun
    m = mats()["foam"]
    for i in range(n):
        te = (f_stop - f0) / FPS / slow * (i / n) + 0.0
        fb = int(f0 + te * FPS * slow)
        if fb > FR: continue
        vz = vfun(te) * random.uniform(0.9, 1.05); vx, vy = random.gauss(0, spread) * v0, random.gauss(0, spread) * v0
        r = random.uniform(*size); sp = sphere(o, 1.0, m, "obj" if r > 0.8 else "fx", seg=10)
        key(sp, "scale", 1, (0, 0, 0))
        on = False
        for f in range(max(fb, 1), FR + 3, 2):
            a = (f - fb) / FPS / slow
            if a < amax * 0.92: continue
            z = o.z + vz * a - 0.5 * G * a * a
            if z < 0.5: key(sp, "scale", f, (0, 0, 0)); break
            if not on: key(sp, "scale", f - 1, (0, 0, 0)); on = True
            da_ = a - amax * 0.92; g = r * (1 + 0.8 * da_)
            key(sp, "location", f, (o.x + vx * da_, o.y + vy * da_, z)); key(sp, "scale", f, (g, g * 1.1, g))
    return ob

def frame_fountain(f0, slow, v0=560.0, n=900, seed=7):
    fountain((0, 0, 31.2), f0, n=n, v0=v0, slow=slow, seed=seed)

# ---------- tarozi ----------
def scale_platform(loc=(0, 0, 0), keys=((1, 2.0),), cname="obj"):
    """Tarozi: po'lat platforma + old tomonda strelkali siferblat (0..3 kg)."""
    mm = mats(); root = empty("scale", loc, cname=cname)
    b = box((16, 16, 2.4), (0, 0, 1.2), mm["steel"], cname, bevel=0.4); b.parent = root
    t = box((14, 14, 0.5), (0, 0, 2.65), mat("pad", GRAPH, 0.6), cname, bevel=0.15); t.parent = root
    g = gauge((0, -8.3, 1.25), keys=keys, vmax=3, r=1.0, cname=cname, name="kg"); g.parent = root; g.scale = (1.0, 1.0, 1.0)
    return root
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

def steel_mat():
    m = mat("steel", "C4C7CA", 0.5, metal=0.7); add_bump(m, 90.0, 0.03, detail=2.0)
    nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 25.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.34; mr.inputs["To Max"].default_value = 0.55
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], P(m).inputs["Roughness"])
    return m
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


# =====================================================================================
#  Kadrlar
# =====================================================================================
BIG = 10.0   # shisha sahnalari: qog'oz 400 sm, setka katagi 5 sm
def big_set(s=BIG): scene_set(s, cell=5.0)
def macro_set(): scene_set(1.0, cell=0.5)

def half_bottle(loc=(0, 0, 0), fill=24.0, cap=True):
    root, lq, cp = bottle(loc, fill=fill, half=True, light_=True, cap=cap)
    for ch in root.children:
        if ch.name.startswith(("pet", "liquid")): ch.rotation_euler = (0, 0, math.radians(90))
    return root, lq, cp

def molecules_in(root, n=60, seed=3, zmax=23.0, s=0.42, drift=(0, 0, 0), f0=1, amp=0.35, escape_top=None):
    """Kesimdagi erigan CO2 molekulalari (kesim tekisligi yaqinida, ko'rinadigan joyda)."""
    random.seed(seed); out = []
    for i in range(n):
        z = random.uniform(1.5, zmax); rmax = 4.6 if z < 20 else max(1.0, 4.6 - (z - 20) * 0.9)
        x = random.uniform(-rmax, rmax) * 0.92; y = random.uniform(0.2, 2.2)
        e = co2(Vector(root.location) + Vector((x, y, z)), s=s); out.append(e)
        jiggle(e, f0, FR + 1, amp=amp, drift=drift, seed=i + seed * 31)
        if escape_top is not None:  # sathga yetgan molekula yo'qoladi (gaz bo'lib chiqib ketadi)
            t_hit = (escape_top - z) / max(drift[2], 1e-3)
            fh = int(f0 + t_hit * FPS)
            if 1 < fh < FR: key(e, "scale", fh - 2, (1, 1, 1)); key(e, "scale", fh, (0, 0, 0))
    ANCH["mol"] = Vector(out[n // 2].location)
    return out

def M1():  # HOOK: ko'pik favvorasi otilib chiqadi (sekin harakat x4), ilk kadrdan harakat
    big_set(18.0); bottle(cap=False, level_keys=((1, 1.0), (FR, 0.93))); frame_fountain(-12, 4.0, n=320, seed=3)
    camera(Vector((0, 0, 52)), 120, 6, -24, -14, lens=50)

def M2():  # oddiy gazli ichimlik (yopiq shisha), sekin dolly-in
    big_set(); bottle()
    camera(Vector((0, 0, 21)), 84, 10, -28, -18, lens=50, dist1=74)

def M3():  # bitta konfet: Mentos makro, aylanadi
    macro_set(); m = mentos((0, 0, 0.42)); m["ease"] = 1
    key(m, "rotation_euler", 1, (0, 0, 0)); key(m, "rotation_euler", FR, (0, 0, math.radians(40)))
    ANCH["mentos"] = ("mentos", Vector((0.6, 0, 0.3)))
    camera(Vector((0, 0, 0.5)), 6.0, 24, -20, 5, lens=60)

def M4():  # konfet ochiq shisha og'ziga tushadi (erkin tushish, x7 sekin)
    big_set(); bottle(cap=False)
    m = mentos((0, 0, 45), rot=(math.radians(80), 0, 0)); slow = 7.0
    for f in range(1, FR + 1):
        t = (f - 1) / FPS / slow; z = 45 - 0.5 * G * t * t
        key(m, "location", f, (0, 0, max(z, 20))); key(m, "rotation_euler", f, (math.radians(80 + 120 * t), 0, math.radians(60 * t)))
    ANCH["mentos"] = ("mentos", Vector((0, 0, 0)))
    camera(Vector((0, 0, 34)), 30, 14, -30, -22, lens=50)

def M5():  # favvora — real tezlikda, umumiy plan
    big_set(18.0); bottle(cap=False, level_keys=((1, 1.0), (FR, 0.7))); frame_fountain(1, 1.0, n=300, seed=5)
    camera(Vector((0, 0, 62)), 240, 4, 10, 18, lens=50)

def M6():  # «kimyoviy reaksiya» — boshqa burchak, x2 sekin
    big_set(18.0); bottle(cap=False, level_keys=((1, 0.8), (FR, 0.65))); frame_fountain(-20, 2.0, n=300, seed=11)
    camera(Vector((0, 0, 58)), 170, 18, 60, 48, lens=50)

def M7():  # «aslida unday emas» — og'izdagi ko'pik yaqindan, x3 sekin
    big_set(18.0); bottle(cap=False, level_keys=((1, 0.7), (FR, 0.62))); frame_fountain(-30, 3.0, n=260, seed=13)
    camera(Vector((0, 0, 36)), 52, 8, -40, -30, lens=50)

def gauge_side(keys, loc=(9.5, 0, 18)):
    return gauge(loc, keys=keys, vmax=10, r=2.4, name="press")

def M8a():  # yopiq shisha kesimi: CO2 bosim ostida eritilgan (molekulalar), manometr yuqori
    big_set(); root, lq, cp = half_bottle(); molecules_in(root, 70); gauge_side(((1, 8.0), (FR, 8.0)))
    camera(Vector((2.5, 0, 22)), 84, 6, -8, -2, lens=50)

def M8b():  # yaqinroq: molekulalar suyuqlikda
    big_set(); root, lq, cp = half_bottle(); molecules_in(root, 70); gauge_side(((1, 8.0), (FR, 8.0)))
    camera(Vector((0, 0, 17)), 52, 4, 2, 10, lens=50)

def M9():  # qopqoq ochiladi: bosim tushadi
    big_set(); root, lq, cp = half_bottle(); molecules_in(root, 70); gauge_side(((1, 8.0), (14, 8.0), (34, 0.3), (FR, 0.3)))
    cp["ease"] = 1; key(cp, "location", 1, (0, 0, 31.0)); key(cp, "rotation_euler", 1, (0, 0, 0))
    key(cp, "rotation_euler", 16, (0, 0, math.radians(-300))); key(cp, "location", 16, (0, 0, 31.4)); key(cp, "location", 30, (0, 0, 36.0))
    key(cp, "rotation_euler", 30, (0, 0, math.radians(-400)))
    ANCH["cap"] = ("capr", Vector((0, 0, 1.0)))
    camera(Vector((2.5, 0, 25)), 80, 8, -6, 0, lens=50)

def M10():  # gaz chiqishga intiladi: molekulalar yuqoriga, sathda pufakcha bo'lib chiqadi
    big_set(); root, lq, cp = half_bottle(cap=False); molecules_in(root, 70, drift=(0, 0, 6.0), escape_top=23.6)
    random.seed(4)
    for i in range(18): bubble_life((random.uniform(-3, 3), random.uniform(0.3, 2), 23.0), random.randint(1, FR - 10), 0.05, 0.25, rise=3.0, grow_t=0.3, top=24.2)
    camera(Vector((0, 0, 22)), 62, 8, -4, 4, lens=50)

def M11():  # urug' kerak: silliq devor yonida molekulalar to'planib pufakcha hosil qilmoqchi, lekin u yo'qoladi
    macro_set(); mm = mats()
    wall = box((12, 0.2, 10), (0, 1.0, 4), mm["pet"], "obj"); liq = box((12, 2.0, 10), (0, -0.05, 4), mm["colaL"], "fx")
    random.seed(9); c = Vector((0, -0.1, 4.0))
    for i in range(16):
        a = i / 16 * 2 * math.pi; p = c + Vector((2.6 * math.cos(a), -0.3, 2.6 * math.sin(a)))
        e = co2(p, s=0.16)
        for f, w in ((1, 0.0), (int(FR * 0.45), 0.8), (int(FR * 0.75), 0.15), (FR, 0.0)):
            key(e, "location", f, p.lerp(c, w))
    b = sphere(c, 1.0, mm["bub"], "fx", seg=20)
    for f, r in ((1, 0.0), (int(FR * 0.35), 0.0), (int(FR * 0.5), 0.35), (int(FR * 0.62), 0.42), (int(FR * 0.8), 0.0), (FR, 0.0)): key(b, "scale", f, (r, r, r))
    ANCH["seed"] = c
    camera(Vector((0, 0, 4.0)), 11, 4, -8, 6, lens=50)

def M12():  # Mentos silliq ko'rinadi (makro, aylanadi)
    macro_set(); m = mentos((0, 0, 0.42)); m["ease"] = 1
    key(m, "rotation_euler", 1, (0, 0, math.radians(30))); key(m, "rotation_euler", FR, (0, 0, math.radians(70)))
    ANCH["mentos"] = ("mentos", Vector((0.5, 0, 0.35)))
    camera(Vector((0, 0, 0.45)), 4.0, 32, 10, 25, lens=60, dist1=3.0)

PITS = []
def micro_terrain(seed=21, n_pits=130, size=30.0, res=220):
    """Mikroskop ostidagi Mentos yuzasi (sxema): notekis tepaliklar + mayda chuqurchalar.
    Maqola: Mint Mentos rms g'adir-budurligi 442 nm (AFM, 10x10 µm) — masshtab AE yozuvida."""
    random.seed(seed); PITS.clear(); size = 60.0; res = 300
    for i in range(n_pits): PITS.append((random.uniform(-size * 0.42, size * 0.42), random.uniform(-size * 0.42, size * 0.42), random.uniform(0.5, 1.2)))
    bm = bmesh.new(); vs = {}
    for i in range(res + 1):
        for j in range(res + 1):
            x = -size / 2 + size * i / res; y = -size / 2 + size * j / res
            z = 0.9 * noise.noise(Vector((x * 0.18, y * 0.18, 1.3))) + 0.35 * noise.noise(Vector((x * 0.6, y * 0.6, 5.1)))
            for px, py, pr in PITS:
                d2 = ((x - px) ** 2 + (y - py) ** 2) / (pr * pr)
                if d2 < 1.6: z -= 0.9 * pr * math.exp(-d2 * 2.2)
            vs[(i, j)] = bm.verts.new((x, y, z))
    for i in range(res):
        for j in range(res): bm.faces.new([vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]])
    m = mat("sugar", "EEE6D6", 0.5); p_ = P(m); setp(p_, "Subsurface Weight", 0.2); setp(p_, "Subsurface Scale", 0.5)
    nt = m.node_tree; vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.4
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p_.inputs["Normal"])  # qand kristallari
    o = new_obj("micro", bm, m, "obj", smooth=True)
    return o

def micro_cam(z_t=0.0, dist=26, elev=38, az0=-10, az1=8, dist1=None):
    camera(Vector((0, 0, z_t)), dist, elev, az0, az1, lens=50, dist1=dist1, dof=(4.0, [(1, dist), (FR, dist1 or dist)]))

def micro_world():
    # mikro sahna: qog'oz fon o'rniga yumshoq fon (yuzaning o'zi kadrni to'ldiradi)
    k = float(os.environ.get("NS_LIGHT", 0.45))
    light("SUN", (0, 0, 10), (68, 0, -40), 3.4 * k * 1.25)  # yon tomondan past nur: g'adir-budurlik soyasi aniq ko'rinadi
    light("AREA", (12, 12, 14), (-40, 0, 140), 900 * k * 0.25, size=12, color=(0.9, 0.96, 1.0))
    micro_terrain()

def M13():  # «mikroskopda g'adir-budur»: yuzaga yaqinlashish
    micro_world(); micro_cam(0, 44, 62, -16, -4, dist1=28)
    ANCH["rough"] = Vector((4.0, -2.0, 0.5))

def M14():  # son-sanoqsiz mayda chuqurchalar
    micro_world(); micro_cam(0, 20, 64, 20, 32)
    px, py, pr = min(PITS, key=lambda q: (q[0] - 2) ** 2 + (q[1] + 2) ** 2); ANCH["pit"] = Vector((px, py, 0.2))

def M15():  # har chuqurchada pufakcha tug'iladi va o'sadi
    micro_world(); micro_cam(0, 24, 52, 36, 48)
    random.seed(5)
    for i, (px, py, pr) in enumerate(PITS):
        fb = random.randint(1, max(2, FR - 20))
        bubble_life((px, py, -0.2), fb, 0.1, pr * 1.3, rise=6.0, grow_t=0.8, seed=i)
    px, py, pr = min(PITS, key=lambda q: (q[0] - 2) ** 2 + (q[1] + 2) ** 2); ANCH["pit"] = Vector((px, py, 0.6))

FALL_T, FALL_SLOW = 0.7, 6.1  # maqola: Mentos 2 l shisha tubiga o'rtacha 0,7 s da yetadi
def fall_z(t):
    return 30.0 - 29.0 * min(1.0, t / FALL_T) ** 1.15

def fall_scene(t_off, f_total, cam):
    big_set(); root, lq, cp = half_bottle(cap=False)
    m = mentos((0, 0.8, 30), r=0.95, rot=(math.radians(70), 0, 0)); molecules_in(root, 40, seed=6)
    for f in range(1, FR + 1):
        t = t_off + (f - 1) / FPS / FALL_SLOW
        key(m, "location", f, (0.3 * math.sin(t * 9), 0.8, fall_z(t))); key(m, "rotation_euler", f, (math.radians(70 + 200 * t), math.radians(40 * t), 0))
    # pufakcha izi: konfet o'tgan joyda tug'iladi, ko'tariladi, kattalashadi (sekin harakat bilan bir xil vaqt)
    random.seed(2); k = 0
    for f in range(1, FR + 1, 1):
        t = t_off + (f - 1) / FPS / FALL_SLOW
        for _ in range(6):
            k += 1; p = (random.uniform(-1.0, 1.0), 0.8 + random.uniform(-0.3, 0.5), fall_z(t) + random.uniform(-0.5, 0.8))
            bubble_life(p, f, 0.06, random.uniform(0.25, 0.55), rise=18.0, grow_t=0.25, slow=FALL_SLOW, top=24.0, seed=k)
    ANCH["mentos"] = ("mentos", Vector((0, 0, 0)))
    cam()

def M16a(): fall_scene(0.0, None, lambda: camera(Vector((0, 0, 22)), 80, 6, -6, 0, lens=50))
def M16b(): fall_scene(SH["M16a"]["frames"] / FPS / FALL_SLOW, None, lambda: camera(Vector((0, 0, 14)), 80, 6, 4, 10, lens=50))

def trail_scene(cam, seed=8):
    big_set(); root, lq, cp = half_bottle(cap=False)
    m = mentos((0.2, 0.8, 0.9), rot=(math.radians(10), 0, 0)); molecules_in(root, 30, seed=7)
    random.seed(seed)
    for i in range(140):
        x, z = random.uniform(-1.6, 1.6), random.uniform(0.5, 22)
        bubble_life((x, 0.8 + random.uniform(-0.3, 0.6), z), random.randint(1, FR), 0.08, 0.15 + 0.5 * z / 22, rise=14.0, grow_t=0.4, top=24.0, seed=i)
    for i in range(40):  # konfet yuzasida doimiy tug'ilish
        a = random.uniform(0, 2 * math.pi)
        bubble_life((0.2 + 0.9 * math.cos(a), 0.8 + 0.4 * math.sin(a), 1.2), random.randint(1, FR), 0.05, 0.3, rise=10.0, grow_t=0.3, top=24.0, seed=i + 500)
    ANCH["mentos"] = ("mentos", Vector((0, 0, 0)))
    cam()

def M17a(): trail_scene(lambda: camera(Vector((0, 0, 19)), 70, 6, 6, 12, lens=50))
def M17b(): trail_scene(lambda: camera(Vector((0, 0, 14)), 42, 2, 14, 20, lens=50), seed=9)

def M18():  # tajriba: 2 l shisha tarozida, favvora boshlanadi
    big_set(); scale_platform((0, 0, 0), keys=((1, 2.05), (FR, 1.6)))
    root, lq, cp = bottle((0, 0, 2.9), cap=False, level_keys=((1, 1.0), (FR, 0.78)))
    fountain((0, 0, 34.1), 1, v0=560, slow=1.0, seed=21)
    ANCH["kg"] = ("kg", Vector((0, -1.0, 0.3)))
    camera(Vector((0, 0, 40)), 190, 6, -16, -8, lens=50)

def M19():  # 1 kg dan ko'p otilib chiqqan: sath tushadi, tarozi strelkasi
    big_set(); scale_platform((0, 0, 0), keys=((1, 1.6), (int(FR * 0.8), 0.68), (FR, 0.68)))
    root, lq, cp = bottle((0, 0, 2.9), cap=False, level_keys=((1, 0.78), (int(FR * 0.8), 0.32), (FR, 0.32)))
    fountain((0, 0, 34.1), -20, v0=420, slow=1.0, seed=23, decay=0.7)
    ANCH["kg"] = ("kg", Vector((0, -1.0, 0.3)))
    camera(Vector((0, -4, 30)), 110, 10, -10, -4, lens=50)

def mentos_in_liquid(cam, n_mol=26, seed=12):
    studio_s(1.0); mm = mats()
    liq = box((80, 8, 80), (0, 4.6, 4), mm["colaL"], "fx")  # suyuqlik foni; konfet oldinda — oq rangi aniq ko'rinadi
    m = mentos((0, -1.0, 4.0), r=1.2, rot=(math.radians(75), 0, 0))
    random.seed(seed); c = Vector((0, -1.0, 4.0))
    for i in range(n_mol):  # erigan molekulalar konfet yuzasidagi pufakchalarga oqib keladi
        a = random.uniform(0, 2 * math.pi); r = random.uniform(2.4, 4.0)
        p0 = c + Vector((r * math.cos(a), -0.6, r * math.sin(a))); e = co2(p0, s=0.16)
        tgt = c + Vector((1.3 * math.cos(a), -0.7, 1.3 * math.sin(a)))
        f1 = random.randint(int(FR * 0.3), FR); key(e, "location", 1, p0); key(e, "location", f1, tgt)
        key(e, "scale", f1 - 1, (1, 1, 1)); key(e, "scale", f1 + 1, (0, 0, 0))
    for i in range(18):  # yuzada pufakchalar o'sadi va uziladi
        a = i / 18 * 2 * math.pi
        bubble_life((c.x + 1.25 * math.cos(a), c.y - 0.5, c.z + 1.25 * math.sin(a)), random.randint(1, FR // 2), 0.05, 0.38, rise=2.5, grow_t=1.0, seed=i)
    ANCH["mentos"] = ("mentos", Vector((0, 0, 0)))
    cam()

def M20(): mentos_in_liquid(lambda: camera(Vector((0, -1.0, 4.0)), 13, 4, -10, 2, lens=50))
def M21(): mentos_in_liquid(lambda: camera(Vector((0.8, -1.0, 4.6)), 6.5, 2, 8, 16, lens=50), seed=14)

def henry_scene(cam):
    """Genri qonuni: chapda yopiq (bosim yuqori — ko'p molekula eriydi), o'ngda ochiq (bosim past — kam, pufakchalar chiqadi)."""
    big_set()
    rl, _, _ = half_bottle((-9, 0, 0)); molecules_in(rl, 70, seed=31)
    rr, _, _ = half_bottle((9, 0, 0), cap=False); molecules_in(rr, 14, seed=32)
    random.seed(3)
    for i in range(40): bubble_life((9 + random.uniform(-3, 3), random.uniform(0.3, 2), random.uniform(1, 20)), random.randint(1, FR), 0.08, 0.35, rise=9.0, grow_t=0.4, top=24.0, seed=i)
    gauge((-9, -1, 36.5), keys=((1, 8.0), (FR, 8.0)), vmax=10, r=2.2, name="pL")
    gauge((9, -1, 36.5), keys=((1, 0.3), (FR, 0.3)), vmax=10, r=2.2, name="pR")
    cam()

def M22(): henry_scene(lambda: camera(Vector((0, 0, 27)), 100, 6, -4, 2, lens=50))
def M23(): henry_scene(lambda: camera(Vector((0, 0, 42)), 118, 4, 3, 7, lens=50))  # obyektlar pastda, tepada c–P grafigi (AE)

def M24():  # bosim tushdi — gaz tashqariga shoshiladi: past burchakdan favvora
    big_set(18.0); bottle(cap=False, level_keys=((1, 0.9), (FR, 0.7))); frame_fountain(-15, 1.5, n=320, seed=17)
    camera(Vector((0, 0, 70)), 160, 12, -14, -4, lens=50)

def temp_pair(cam):
    """Savol: sovuq (6 °C, muz ichida) va iliq (47 °C) cola — maqoladagi harorat sinovlari."""
    big_set()
    bottle((-10, 0, 0), cap=True); bottle((10, 0, 0), cap=True)
    random.seed(4); im = ice_mat()
    for i in range(16):
        a = i / 16 * 2 * math.pi; r = 7.6 + random.uniform(-0.6, 0.6)
        b = box((2.6, 2.6, 2.6), (-10 + r * math.cos(a), r * math.sin(a), 1.3 + random.uniform(0, 1.2)), im, "obj", bevel=0.35)
        b.rotation_euler = (random.uniform(0, 0.6), random.uniform(0, 0.6), random.uniform(0, 3))
    thermometer((-19, -3, 0), h=22.0, t_keys=((1, 6), (FR, 6)), tmax=60.0)
    thermometer((19, -3, 0), h=22.0, t_keys=((1, 47), (FR, 47)), tmax=60.0)
    ANCH["cold"] = ("bottle", Vector((0, 0, 33)))
    cam()

def M25(): temp_pair(lambda: camera(Vector((0, 0, 16)), 110, 8, -6, 0, lens=50))
def M25b(): temp_pair(lambda: camera(Vector((0, 0, 14)), 118, 14, 6, 12, lens=50))
def M26():  # logo: shesterna + qizil nuqta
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

ALIAS = {}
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
