"""v2 (29-dek): ns07 asosida, suyak/disk materiallari realistik. Nega shunday? 05 «Nega kosmonavtning bo'yi uzayadi?» — hammasi 3D (Blender): kosmonavt, umurtqa, Yer, XKS, Oy.
Montaj After Effects'da (build_ae.py). Faktlar: NASA «What is your space height?»; Chang va boshq., Spine 41(24) 2016 — script.md.
Ishga tushirish: blender -b -P ns07.py -- SHOT OUT_DIR MODE   (MODE: full | still | stillfull | preview | anchors | draft)
Masshtab: 1 birlik = 1 sm. Odam 171 sm (Keyt Rubins, NASA). Yer, XKS va Oy masshtabsiz (sxema).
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
if MODE in ("draft", "full", "still") and os.environ.get("NS_RES"): W, H = map(int, os.environ["NS_RES"].split("x"))  # masalan 2160x3840 (4K)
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
LT = 2.4 * W / 1080.0 if W >= 1000 else 1.3  # chiziq qalinligi o'lchamga mos (4K da 4,8 px)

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


# =====================================================================================
#  05 «Nega kosmonavtning bo'yi uzayadi?» — obyektlar
#  Odam: 171 sm (Keyt Rubins, NASA PDF). Koinotda +3,4 sm (174,4 sm). Umurtqa ~62 sm (sxema).
# =====================================================================================
HB = 171.0
M = {}
def bone_mat():  # v2: haqiqiy suyak — fil suyagi rangi dog'lari, g'ovak sirt, ozgina subsurface
    m = mat("bone", "E6D9BC", 0.6); nt = m.node_tree; bsdf = P(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position = 0.3; e[0].color = (*srgb("DDCCA9"), 1); e[1].position = 0.75; e[1].color = (*srgb("F1E8D5"), 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    setp(bsdf, "Subsurface Weight", 0.12); setp(bsdf, "Subsurface Radius", (1.0, 0.6, 0.4)); setp(bsdf, "Subsurface Scale", 0.3)
    return m

def disc_mat():  # v2: tog'ay disk — oqish-kulrang, yarim shaffof, tolali halqa (to'lqin teksturasi)
    m = mat("disc", "DCD3C6", 0.4); nt = m.node_tree; bsdf = P(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 3.0
    try: wv.rings_direction = "Z"
    except Exception: pass
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].color = (*srgb("C7BDB0"), 1); e[1].color = (*srgb("EEE8DF"), 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    setp(bsdf, "Subsurface Weight", 0.45); setp(bsdf, "Subsurface Radius", (1.0, 0.7, 0.6)); setp(bsdf, "Subsurface Scale", 0.5)
    return m

def mats():
    M["suit"] = mat("suit", "3E5C86", 0.7); add_bump(M["suit"], 180.0, 0.05, detail=3.0)
    M["suit2"] = mat("suit2", "C9C6BE", 0.55)
    M["patch"] = mat("patch", RED, 0.45)
    M["boot"] = mat("boot", "4A4A4A", 0.5)
    M["skin"] = mat("skin", "D6A386", 0.48); setp(P(M["skin"]), "Subsurface Weight", 0.18); setp(P(M["skin"]), "Subsurface Radius", (1.0, 0.35, 0.2)); setp(P(M["skin"]), "Subsurface Scale", 0.6)
    M["hair"] = mat("hair", "3A281D", 0.7); add_bump(M["hair"], 300.0, 0.5, detail=4.0)
    M["eye"] = mat("eye", "F4F1EA", 0.08)
    M["bone"] = bone_mat()
    M["disc"] = disc_mat()
    M["shell"] = mat("shell", "E8B49A", 0.3); setp(P(M["shell"]), "Alpha", 0.16)
    for k_, v_ in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED"), ("show_transparent_back", False)):
        try: setattr(M["shell"], k_, v_)
        except Exception: pass
    M["wood"] = mat("wood", "C79A63", 0.55); add_bump(M["wood"], 25.0, 0.05)
    M["tick"] = mat("tick", GRAPH, 0.6); M["tickr"] = mat("tickr", RED, 0.5)
    M["metal"] = mat("metal", "B8BCC2", 0.25, metal=0.9)
    M["red"] = mat("redm", RED, 0.4); M["graph"] = mat("graphm", GRAPH, 0.5)
    M["blue"] = mat("bluem", "1F5FA8", 0.4)

# ---------- odam (kosmonavt) — sharnirli manekensimon tana, kapsulalar ----------
HUM = None
def hum_data():
    global HUM
    if HUM is None: HUM = json.load(open(os.path.join(HERE, "assets", "human.json")))
    return HUM

HUMS = {}
def human(loc=(0, 0, 0), face=0.0, pose="stand", ext=0.0, name="hum", m_body=None, shell=False, lying=False):
    """Haqiqiy inson tanasi: MakeHuman CC0 bazaviy mesh (171 sm) + skelet. Old tomon +X.
    pose: stand (qo'llar pastda) | float (vaznsizlikdagi neytral holat, NASA NBP: son/tizza bukilgan, qo'llar oldinda) | lie.
    Qaytaradi: (root, arm, None). Bo'y o'zgarishi set_ext(arm, None, f, ext): umurtqa suyaklari cho'ziladi."""
    d = hum_data()
    root = empty(name, loc); root.rotation_euler = (0, math.radians(-90) if lying else 0, math.radians(face))
    me = bpy.data.meshes.new(name + "_me"); me.from_pydata([tuple(v) for v in d["verts"]], [], [tuple(f) for f in d["faces"]])
    if shell: mlist = [m_body or M["shell"]] * 5
    else: mlist = [m_body or M["suit"], M["skin"], M["boot"], M["hair"], M["eye"]]
    for m_ in mlist: me.materials.append(m_)
    for pg, mi in zip(me.polygons, d["fmat"]): pg.material_index = mi; pg.use_smooth = True
    ob = bpy.data.objects.new(name + "_body", me); col("obj").objects.link(ob)
    ad = bpy.data.armatures.new(name + "_arm"); arm = bpy.data.objects.new(name + "_rig", ad); sc.collection.objects.link(arm)
    arm.parent = root; ob.parent = arm
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
    for bn, b in d["bones"].items():
        eb = ad.edit_bones.new(bn); eb.head = b["head"]; eb.tail = b["tail"]
    for bn, b in d["bones"].items():
        if b["parent"]: ad.edit_bones[bn].parent = ad.edit_bones[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for bn, lst in d["weights"].items():
        vg = ob.vertex_groups.new(name=bn)
        for vi, w in lst: vg.add([vi], w, "REPLACE")
    md = ob.modifiers.new("arm", "ARMATURE"); md.object = arm
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 0; sd.render_levels = 1
    for pb in arm.pose.bones: pb.rotation_mode = "QUATERNION"
    HUMS[arm.name] = dict(pose=pose, ext=0.0)
    hum_pose(arm, pose, 0.0)
    for pb in arm.pose.bones: pb.keyframe_insert("rotation_quaternion", frame=1); pb.keyframe_insert("scale", frame=1)
    ANCH[name + "_head"] = (ob.name, Vector((1.0, 0, 170.0)))
    return root, arm, None

SPINE_B = ["spine05", "spine04", "spine03", "spine02", "spine01"]
def _rot_world(arm, bn, axis, deg):
    pb = arm.pose.bones[bn]; bpy.context.view_layer.update()
    M_ = pb.matrix.copy(); hd = M_.translation.copy()
    R_ = Matrix.Rotation(math.radians(deg), 4, Vector(axis))
    pb.matrix = Matrix.Translation(hd) @ R_ @ Matrix.Translation(-hd) @ M_
    bpy.context.view_layer.update()

def _aim(arm, bn, d):
    """Suyakni dunyo yo'nalishi d ga buradi (boshi atrofida)."""
    pb = arm.pose.bones[bn]; bpy.context.view_layer.update()
    M_ = pb.matrix.copy(); hd = M_.translation.copy()
    cur = (M_.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    pb.matrix = Matrix.Translation(hd) @ q.to_matrix().to_4x4() @ Matrix.Translation(-hd) @ M_
    bpy.context.view_layer.update()

POSES = {
    "stand": {"upperarm01": (0.02, 0.16, -1), "upperarm02": (0.04, 0.14, -1), "lowerarm01": (0.16, 0.06, -1), "lowerarm02": (0.16, 0.05, -1)},
    "float": {"upperarm01": (0.55, 0.5, -0.45), "upperarm02": (0.6, 0.45, -0.4), "lowerarm01": (0.85, 0.3, 0.15), "lowerarm02": (0.85, 0.28, 0.2),
              "upperleg01": (0.6, 0.12, -0.8), "upperleg02": (0.62, 0.12, -0.78), "lowerleg01": (-0.5, 0.05, -0.86), "lowerleg02": (-0.5, 0.05, -0.86)},
}
def hum_pose(arm, pose, ext):
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    L = sum((arm.data.bones[b].tail_local - arm.data.bones[b].head_local).length for b in SPINE_B)
    k = 1.0 + ext / L
    for b in SPINE_B: arm.pose.bones[b].scale = (1, k, 1)
    bpy.context.view_layer.update()
    P_ = POSES["float" if pose == "float" else "stand"]
    order = ["upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02"]
    for sd in ("L", "R"):
        sg = 1 if sd == "L" else -1
        for bn in order:
            if bn in P_:
                x, y, z = P_[bn]; _aim(arm, bn + "." + sd, (x, sg * y, z))
    if pose == "float":
        _rot_world(arm, "neck01", (0, 1, 0), 8)

def set_ext(arm, _unused, f, ext):
    st = HUMS[arm.name]; hum_pose(arm, st["pose"], ext)
    for pb in arm.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("scale", frame=f)

# ---------- bo'y o'lchagich (stadiometr): har 1 sm chiziq, har 10 sm qizil uzun ----------
def stadiometer(loc=(0, 0, 0), h=200, head_keys=((1, HB),)):
    root = empty("stadio", loc)
    box((4, 30, h), (-2, 0, h / 2), M["wood"], parent=root, bevel=0.4)
    box((30, 50, 2), (10, 0, 1), M["wood"], parent=root, bevel=0.4)
    for c in range(0, int(h) + 1):
        big = c % 10 == 0; mid = c % 5 == 0
        w = 7.0 if big else (4.5 if mid else 2.6)
        box((0.3, w, 0.18 if not big else 0.32), (0.15, -15 + w / 2 + 0.5, c), M["tickr"] if big else M["tick"], parent=root)
    slider = box((16, 10, 1.4), (8, -4, HB), M["metal"], parent=root, bevel=0.3)
    for f, z in head_keys: key(slider, "location", f, (8, -4, z))
    return root, slider

# ---------- umurtqa pog'onasi: 24 umurtqa (7 bo'yin, 12 ko'krak, 5 bel) + disklar + dumg'aza ----------
SPN = []
def spine_layout(k=1.0, dscale=1.0):
    """S-egilish: burchak theta(s) — bel lordozi, ko'krak kifozi, bo'yin lordozi; k=1 Yer, k<1 to'g'rilangan.
    Qaytaradi: [(kind, idx, center(x,z), theta, h, r)] pastdan yuqoriga."""
    segs = []
    for i in range(24):
        if i < 5: kind, h, r, d = "L", 2.7, 2.3, 1.05
        elif i < 17: kind, h, r, d = "T", 2.0, 1.6, 0.55
        else: kind, h, r, d = "C", 1.35, 1.05, 0.4
        segs.append((kind, h, r, d * dscale))
    # theta profili (gradus) s bo'yicha: bel +20 -> -20, ko'krak -20 -> +22, bo'yin +22 -> -8
    total = sum(h + d for _, h, _, d in segs)
    def th(s):
        u = s / total
        if u < 0.30: a = 20 - 40 * (u / 0.30)
        elif u < 0.78: a = -20 + 42 * ((u - 0.30) / 0.48)
        else: a = 22 - 30 * ((u - 0.78) / 0.22)
        return math.radians(a * k)
    out = []; s = 0.0; x = 0.0; z = 0.0; step = 0.25
    def adv(length):
        nonlocal s, x, z
        n = max(1, int(length / step)); dl = length / n
        for _ in range(n):
            t = th(s + dl / 2); x += math.sin(t) * dl; z += math.cos(t) * dl; s += dl
    for kind, h, r, d in segs:
        x0, z0, s0 = x, z, s; adv(h)
        out.append(("V", kind, ((x0 + x) / 2, (z0 + z) / 2), th(s0 + h / 2), h, r))
        x0, z0, s0 = x, z, s; adv(d)
        out.append(("D", kind, ((x0 + x) / 2, (z0 + z) / 2), th(s0 + d / 2), d, r * 0.96))
    return out, (x, z)

def vertebra(kind, h, r, parent):
    m = M["bone"]
    o = cyl((0, 0, -h / 2), (0, 0, h / 2), r, m, v=24, parent=parent)
    pl = {"L": 3.4, "T": 3.0, "C": 2.0}[kind]
    # orqa o'simta (orqaga = -x, pastga qiyshiq), ko'ndalang o'simtalar (±y), yoy
    a = box((pl, r * 0.5, h * 0.55), (-r - pl / 2 - 0.3, 0, -h * 0.25), m, parent=o, bevel=0.15, seg=2); a.rotation_euler = (0, math.radians(-25 if kind == "T" else -10), 0)
    for sd in (-1, 1):
        b = box((r * 0.55, r * 1.3, h * 0.45), (-r * 0.75, sd * (r + r * 0.55), 0), m, parent=o, bevel=0.12, seg=2)
    ring = cyl((-r * 0.85, 0, -h * 0.35), (-r * 0.85, 0, h * 0.35), r * 0.62, m, v=16, parent=o)
    return o

def spine(loc=(0, 0, 0), k=1.0, name="spn"):
    root = empty(name, loc)
    lay, top = spine_layout(k)
    objs = []
    for kind_vd, kind, (x, z), t, h, r in lay:
        if kind_vd == "V": o = vertebra(kind, h, r, root)
        else: o = cyl((0, 0, -h / 2), (0, 0, h / 2), r, M["disc"], v=24, parent=root)
        o.location = (x, 0, z); o.rotation_euler = (0, t, 0); objs.append(o)
    # dumg'aza (sakrum): pastda uchburchak-ponasimon
    sac = cyl((0, 0, -9), (0.6, 0, -0.4), 1.2, M["bone"], v=20, parent=root, r2=3.0); sac.rotation_euler = (0, math.radians(24 * k), 0)
    SPN.append((root, objs))
    return root, objs, top

def spine_key(objs, f, k=1.0, dscale=1.0):
    lay, top = spine_layout(k, dscale)
    for o, (kind_vd, kind, (x, z), t, h, r) in zip(objs, lay):
        key(o, "location", f, (x, 0, z)); key(o, "rotation_euler", f, (0, t, 0))
        if kind_vd == "D": key(o, "scale", f, (1, 1, dscale))
    return top

# ---------- Yer, XKS, Oy (sxematik, masshtabsiz) ----------
def earth(loc=(0, 0, 0), R=60.0, spin=(0, 40)):
    root = empty("earth", loc)
    m = bpy.data.materials.new("earth"); m.use_nodes = True; nt = m.node_tree; p = P(m)
    tc0 = nt.nodes.new("ShaderNodeTexCoord"); tc = nt.nodes.new("ShaderNodeVectorMath"); tc.operation = "SCALE"; tc.inputs[3].default_value = 1.0 / R
    nt.links.new(tc0.outputs["Object"], tc.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 9.0
    try: nz.inputs["Roughness"].default_value = 0.62
    except Exception: pass
    nt.links.new(tc.outputs[0], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp; e.interpolation = "CONSTANT"
    e.elements[0].position = 0.0; e.elements[0].color = (*srgb("1C5AA6"), 1)
    e.elements[1].position = 0.535; e.elements[1].color = (*srgb("5E8C3A"), 1)
    e3 = e.elements.new(0.60); e3.color = (*srgb("8A7A4A"), 1)
    e4 = e.elements.new(0.66); e4.color = (*srgb("B49A62"), 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0])
    # qutblar: |z| katta joyda oq
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs[0], sep.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sep.outputs[2], ab.inputs[0])
    jit = nt.nodes.new("ShaderNodeMath"); jit.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Fac"], jit.inputs[0]); jit.inputs[1].default_value = 0.10
    nt.links.new(ab.outputs[0], jit.inputs[2])  # qirg'oq notekis: |z| + 0.10*shovqin
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 1.03; nt.links.new(jit.outputs[0], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(gt.outputs[0], mx.inputs[0])
    nt.links.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (0.95, 0.97, 1.0, 1)
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    rmx = nt.nodes.new("ShaderNodeMath"); rmx.operation = "MULTIPLY_ADD"; nt.links.new(cr.outputs[0], rmx.inputs[0])
    setp(p, "Roughness", 0.55); setp(p, "Specular IOR Level", 0.6)
    pl = sphere((0, 0, 0), R, m, seg=96, parent=root)
    # bulutlar: alohida qobiq, oq, shovqin bilan shaffof
    cm = bpy.data.materials.new("cloud"); cm.use_nodes = True; nt2 = cm.node_tree; p2 = P(cm)
    tc20 = nt2.nodes.new("ShaderNodeTexCoord"); tc2 = nt2.nodes.new("ShaderNodeVectorMath"); tc2.operation = "SCALE"; tc2.inputs[3].default_value = 1.0 / R
    nt2.links.new(tc20.outputs["Object"], tc2.inputs[0])
    n2 = nt2.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.2; n2.inputs["Detail"].default_value = 10.0
    nt2.links.new(tc2.outputs[0], n2.inputs["Vector"])
    cr2 = nt2.nodes.new("ShaderNodeValToRGB"); cr2.color_ramp.elements[0].position = 0.55; cr2.color_ramp.elements[1].position = 0.72
    nt2.links.new(n2.outputs["Fac"], cr2.inputs[0]); nt2.links.new(cr2.outputs[0], p2.inputs["Alpha"])
    setp(p2, "Base Color", (1, 1, 1, 1)); setp(p2, "Roughness", 0.9)
    for k_, v_ in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
        try: setattr(cm, k_, v_)
        except Exception: pass
    cl = sphere((0, 0, 0), R * 1.012, cm, seg=96, parent=root); cl["nofs"] = 1
    # atmosfera: chekka (fresnel) bo'ylab och ko'k nur
    am = bpy.data.materials.new("atm"); am.use_nodes = True; nt3 = am.node_tree
    for n_ in list(nt3.nodes):
        if n_.type == "BSDF_PRINCIPLED": nt3.nodes.remove(n_)
    lw = nt3.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    em = nt3.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*srgb("7FB2FF"), 1); em.inputs["Strength"].default_value = 2.2
    tr = nt3.nodes.new("ShaderNodeBsdfTransparent"); ms = nt3.nodes.new("ShaderNodeMixShader")
    pw = nt3.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.5
    nt3.links.new(lw.outputs["Facing"], pw.inputs[0]); nt3.links.new(pw.outputs[0], ms.inputs[0])
    nt3.links.new(tr.outputs[0], ms.inputs[1]); nt3.links.new(em.outputs[0], ms.inputs[2])
    out = [n_ for n_ in nt3.nodes if n_.type == "OUTPUT_MATERIAL"][0]; nt3.links.new(ms.outputs[0], out.inputs[0])
    for k_, v_ in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
        try: setattr(am, k_, v_)
        except Exception: pass
    at = sphere((0, 0, 0), R * 1.045, am, seg=96, parent=root); at["nofs"] = 1
    for o in (pl, cl, at):
        o.rotation_euler = (math.radians(23.4), 0, 0)
    key(pl, "rotation_euler", 1, (math.radians(23.4), 0, math.radians(spin[0]))); key(pl, "rotation_euler", FR, (math.radians(23.4), 0, math.radians(spin[1])))
    key(cl, "rotation_euler", 1, (math.radians(23.4), 0, math.radians(spin[0] * 1.1))); key(cl, "rotation_euler", FR, (math.radians(23.4), 0, math.radians(spin[1] * 1.1 + 4)))
    return root

def iss(loc=(0, 0, 0), s=1.0, name="iss", parent=None):
    """Xalqaro kosmik stansiya (soddalashtirilgan): ferma, 8 quyosh qanoti, modullar, radiatorlar."""
    root = empty(name, loc, parent=parent); root.scale = (s, s, s)
    white = mat("issw", "E6E4DE", 0.5); gold = mat("issg", "B08A3E", 0.35, metal=0.6)
    panel = mat("isspanel", "1D2C55", 0.25, metal=0.3)
    pn = panel.node_tree; br = pn.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 18.0
    br.inputs["Color1"].default_value = (*srgb("1D2C55"), 1); br.inputs["Color2"].default_value = (*srgb("22356A"), 1); br.inputs["Mortar"].default_value = (*srgb("B08A3E"), 1)
    br.inputs["Mortar Size"].default_value = 0.03
    pn.links.new(br.outputs["Color"], P(panel).inputs["Base Color"])
    box((40, 1.2, 1.2), (0, 0, 0), M["metal"], parent=root)                       # asosiy ferma
    for sx in (-17, -11, 11, 17):
        for sz in (-1, 1):
            w = box((2.6, 0.08, 10.0), (sx, 0, sz * 6.2), panel, parent=root)      # quyosh qanotlari
            box((0.3, 0.3, 11), (sx, 0, sz * 6.2), gold, parent=root)
    for sx in (-6, 6):
        box((1.4, 4.5, 0.1), (sx, 0, -3.5), white, parent=root)                   # radiatorlar
    cyl((0, -1, 0), (0, -14, 0), 1.4, white, v=20, parent=root)                   # modullar zanjiri
    cyl((0, -6, 0), (4, -6, 0), 1.2, white, v=20, parent=root)
    cyl((0, -9, 0), (-4, -9, 0), 1.2, white, v=20, parent=root)
    cyl((0, -14, 0), (0, -18, 0), 1.0, gold, v=20, parent=root)
    for sx in (-2.4, 2.4):
        box((2.8, 0.06, 1.6), (sx, -16, 0), panel, parent=root)
    return root

def moon(loc=(0, 0, 0), R=30.0):
    m = bpy.data.materials.new("moon"); m.use_nodes = True; nt = m.node_tree; p = P(m)
    tc0 = nt.nodes.new("ShaderNodeTexCoord"); tc = nt.nodes.new("ShaderNodeVectorMath"); tc.operation = "SCALE"; tc.inputs[3].default_value = 1.0 / R
    nt.links.new(tc0.outputs["Object"], tc.inputs[0])
    vr = nt.nodes.new("ShaderNodeTexVoronoi"); vr.inputs["Scale"].default_value = 6.0
    nt.links.new(tc.outputs[0], vr.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nt.links.new(tc.outputs[0], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*srgb("6E6B66"), 1); cr.color_ramp.elements[1].color = (*srgb("BDB8AE"), 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6
    nt.links.new(vr.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    setp(p, "Roughness", 0.95)
    o = sphere(loc, R, m, seg=96); return o

def orbit_ring(R, z=0.0, r=0.25, m=None, parent=None):
    cu = bpy.data.curves.new("ringc", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); sp.points.add(179)
    for i in range(180):
        a = i / 180 * 2 * math.pi; sp.points[i].co = (R * math.cos(a), R * math.sin(a), 0, 1)
    sp.use_cyclic_u = True
    oc = bpy.data.objects.new("ringc", cu); col("obj").objects.link(oc); cu.materials.append(m or M["red"])
    oc.location = (0, 0, z)
    if parent: oc.parent = parent
    return oc

def space_set(): scene_set(30.0, cell=10.0)

def bed(loc=(0, 0, 0)):
    root = empty("bed", loc)
    box((200, 90, 22), (0, 0, 32), mat("matt", "E7E2D6", 0.8), parent=root, bevel=4)
    box((206, 96, 8), (0, 0, 17), M["wood"], parent=root, bevel=1.0)
    for sx in (-98, 98):
        for sy in (-43, 43): box((6, 6, 14), (sx, sy, 7), M["wood"], parent=root)
    box((44, 60, 12), (-74, 0, 49), mat("pillow", "F3F0E8", 0.85), parent=root, bevel=5)
    box((120, 94, 3), (30, 0, 44.5), mat("blanket", "8FA9C9", 0.8), parent=root, bevel=1.2)
    return root

def module_interior(L=600.0, R=210.0):
    """XKS moduli ichi: silindr, oq panellar, tutqichlar, yoritgichlar (kamera ichkarida)."""
    root = empty("module")
    wall = mat("mwall", "E9E7E1", 0.55)
    br_ = wall.node_tree.nodes.new("ShaderNodeTexBrick"); br_.inputs["Scale"].default_value = 1.6; br_.offset = 0.0; br_.squash = 1.0
    br_.inputs["Brick Width"].default_value = 1.0; br_.inputs["Row Height"].default_value = 0.6
    br_.inputs["Color1"].default_value = (*srgb("F2F0EA"), 1); br_.inputs["Color2"].default_value = (*srgb("E6E3DB"), 1)
    br_.inputs["Mortar"].default_value = (*srgb("B5B1A8"), 1); br_.inputs["Mortar Size"].default_value = 0.004
    tc = wall.node_tree.nodes.new("ShaderNodeTexCoord"); mp = wall.node_tree.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.01, 0.01, 0.01)
    wall.node_tree.links.new(tc.outputs["Object"], mp.inputs["Vector"]); wall.node_tree.links.new(mp.outputs[0], br_.inputs["Vector"])
    wall.node_tree.links.new(br_.outputs["Color"], P(wall).inputs["Base Color"])
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=R, radius2=R, depth=L)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = new_obj("tube", bm, wall, "bg"); o.rotation_euler = (math.radians(90), 0, math.radians(22.5)); o.parent = root
    bag = mat("bag", "D8CFB8", 0.85); blue = mat("cbl", "2E4E7E", 0.5)
    for i in range(-2, 3):
        y = i * 110
        for a in range(8):
            ang = (a + 0.5) / 8 * 2 * math.pi
            c, s_ = math.cos(ang), math.sin(ang)
            rr = R * math.cos(math.pi / 8) - 6
            rail = cyl((c * rr, y - 30, s_ * rr), (c * rr, y + 30, s_ * rr), 1.4, M["metal"], v=10, parent=root)
            if (a + i) % 3 == 0:
                bx = box((34, 40, 22), (c * (rr - 8), y + 40, s_ * (rr - 8)), bag if a % 2 else blue, parent=root, bevel=3)
                bx.rotation_euler = (0, -ang + math.pi / 2, 0)
        lt = light("AREA", (0, y, R - 20), (0, 0, 0), float(os.environ.get("NS_MOD", 150000)), size=60, color=(1.0, 0.97, 0.92)); lt.parent = root
    return root

def floaty(o, f0, f1, amp=(4, 4, 4), rot=(10, 10, 10), seed=1):
    random.seed(seed); base = o.location.copy(); r0 = Vector(o.rotation_euler)
    ph = [random.uniform(0, 6.28) for _ in range(6)]
    for f in range(f0, f1 + 1, 6):
        t = (f - f0) / FPS
        o.location = base + Vector((amp[0] * math.sin(0.7 * t + ph[0]), amp[1] * math.sin(0.5 * t + ph[1]), amp[2] * math.sin(0.6 * t + ph[2])))
        o.keyframe_insert("location", frame=f)
        o.rotation_euler = (r0.x + math.radians(rot[0]) * math.sin(0.4 * t + ph[3]), r0.y + math.radians(rot[1]) * math.sin(0.3 * t + ph[4]), r0.z + math.radians(rot[2]) * math.sin(0.35 * t + ph[5]))
        o.keyframe_insert("rotation_euler", frame=f)

def gravity_arrow(p0, p1, r=2.4, f_on=1, name="garr"):
    a, b = arrow(p0, p1, r, M["red"]); keyvis(a, f_on); keyvis(b, f_on); return a, b

def human_set(s=30.0, cell=10.0):
    scene_set(s, cell=cell)

# =====================================================================================
#  KADRLAR
# =====================================================================================
def K1():  # HOOK: XKS moduli ichida kosmonavt suzib yuribdi, atrofida buyumlar suzadi
    mats(); module_interior()
    root, up, belly = human((0, 40, -50), face=-110, pose="float", name="ast")
    root.rotation_euler = (math.radians(8), math.radians(-12), math.radians(-110))
    key(root, "location", 1, (-10, 40, -60)); key(root, "location", FR, (12, 36, -52))
    key(root, "rotation_euler", 1, (math.radians(8), math.radians(-12), math.radians(-110))); key(root, "rotation_euler", FR, (math.radians(14), math.radians(-4), math.radians(-96)))
    random.seed(3)
    for i in range(9):  # suzib yurgan buyumlar: suv paketi, qalam, daftar
        loc = (random.uniform(-120, 120), random.uniform(-80, 160), random.uniform(-90, 90))
        o = box((random.uniform(4, 14), random.uniform(1, 8), random.uniform(6, 18)), loc, mat("it%d" % i, random.choice(["C8102E", "2B2B2B", "D8CFB8", "1F5FA8"]), 0.5), bevel=0.8)
        floaty(o, 1, FR, amp=(6, 5, 6), rot=(60, 50, 70), seed=i + 2)
    ANCH["ast"] = Vector((0, 40, 0))
    camera(Vector((0, 40, 18)), 330, 6, -14, -2, lens=24, dist1=280)

def board_scene(pose, ext_keys, cam, float_=False):
    human_set(); mats()
    st, sl = stadiometer((-12, 0, 0), h=210, head_keys=[(f, HB + e + (0 if not float_ else 0)) for f, e in ext_keys])
    z0 = 0.0 if not float_ else 8.0
    root, up, belly = human((0, 0, z0), face=0, pose="stand", name="ast")
    for f, e in ext_keys: set_ext(up, belly, f, e)
    if float_:  # vaznsizlik: oyoqlar poldan biroz ko'tarilgan, sekin tebranadi
        key(root, "location", 1, (0, 0, 8)); key(root, "location", FR // 2, (0, 0, 10)); key(root, "location", FR, (0, 0, 9))
        for f, e in ext_keys: key(sl, "location", f, (8, -4, HB + e + 9))
    ANCH["top"] = (sl.name, Vector((0, 0, 1.0))); ANCH["feet"] = Vector((0, 0, 0))
    cam()

def K2():  # Yerda: 171 sm — bo'y o'lchagich yonida
    board_scene("stand", [(1, 0.0), (FR, 0.0)], lambda: camera(Vector((0, 0, 110)), 560, 4, 24, 30, lens=50, dist1=520))
def K3():  # koinotda: 171 -> 174,4 sm (bo'y o'lchagich bilan, vaznsizlikda)
    board_scene("stand", [(1, 0.0), (int(FR * 0.25), 0.0), (int(FR * 0.85), 3.4), (FR, 3.4)], lambda: camera(Vector((0, 0, 140)), 300, 4, 34, 40, lens=50, dist1=270), float_=True)

def K4():  # bir necha kunda: bo'y grafigi (kun -> sm), 3% dastlabki 3–4 kunda
    scene_set(3.0, cell=1.0); mats()
    gm = M["graph"]
    cyl((-9, 0, 2), (9.5, 0, 2), 0.09, gm, v=10); cyl((-9, 0, 2), (-9, 0, 15.5), 0.09, gm, v=10)
    for d in range(0, 8):
        x = -9 + d * 2.4; cyl((x, 0, 1.6), (x, 0, 2.4), 0.06, gm, v=8)
    def hz(t):  # 0..7 kun: 3–4 kunda 3 % ga yetadi (NASA), keyin tekis
        return 4.0 + 8.5 * (1 - math.exp(-t / 1.2))
    cu = bpy.data.curves.new("hc", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.16; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); n = 120; sp.points.add(n - 1)
    for i in range(n):
        t = 7 * i / (n - 1); sp.points[i].co = (-9 + t * 2.4, -0.05, 2 + hz(t), 1)
    oc = bpy.data.objects.new("hcurve", cu); col("obj").objects.link(oc); cu.materials.append(M["red"])
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=1)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=int(FR * 0.85))
    dot = sphere((-9, -0.1, 2 + hz(0)), 0.45, M["red"], seg=24)
    for f in range(1, FR + 1, 2):
        t = 7 * min(1.0, (f - 1) / (FR * 0.85)); key(dot, "location", f, (-9 + t * 2.4, -0.1, 2 + hz(t)))
    ANCH["g00"] = Vector((-9, 0, 2)); ANCH["gx1"] = Vector((9.5, 0, 2)); ANCH["gy1"] = Vector((-9, 0, 15.5))
    ANCH["d3"] = Vector((-9 + 3.5 * 2.4, 0, 2)); ANCH["plateau"] = Vector((6, 0, 2 + hz(7)))
    camera(Vector((0, 0, 8.5)), 62, 2, -3, 3, lens=50)

def earth_stand(cam, arrows=True, f_arr=1, squeeze=None):
    human_set(); mats()
    root, up, belly = human((0, 0, 0), face=-20, name="ast")
    if squeeze:
        for f, e in squeeze: set_ext(up, belly, f, e)
    if arrows:
        gravity_arrow((40, -20, 150), (40, -20, 60), r=2.6, f_on=f_arr)
    ANCH["arr"] = Vector((40, -20, 100)); ANCH["head"] = Vector((0, 0, 171))
    cam()

def K5():  # Yerda og'irlik kuchi bizni doim pastga bosadi
    earth_stand(lambda: camera(Vector((0, 0, 100)), 470, 6, -18, -10, lens=50), f_arr=int(FR * 0.35))

def spine_in_body(cam, k_keys=((1, 1.0),), d_keys=None, shell_on=True, body_face=0, ext_keys=None, hl=None):
    human_set(); mats()
    if shell_on:
        root, up, belly = human((0, 0, 0), face=body_face, shell=True, name="shell")
        if ext_keys:
            for f, e in ext_keys: set_ext(up, belly, f, e)
    sroot, objs, top = spine((-6, 0, 92), k=k_keys[0][1])
    sroot.rotation_euler = (0, 0, math.radians(body_face))
    for f, kk in k_keys:
        ds = 1.0
        if d_keys:
            for fd, dd in d_keys:
                if fd <= f: ds = dd
        spine_key(objs, f, kk, ds)
    ANCH["sp_top"] = (objs[-1].name, Vector((0, 0, 0))); ANCH["sp_low"] = (objs[4].name, Vector((0, 0, 0)))
    ANCH["sp_mid"] = (objs[22].name, Vector((0, 0, 0))); ANCH["disc"] = (objs[5].name, Vector((0, 0, 0)))
    cam()
    return objs

def K6():  # umurtqa pog'onasi — tana shaffof bo'lib, ichidagi umurtqa ko'rinadi
    spine_in_body(lambda: camera(Vector((0, 0, 122)), 300, 4, -10, -2, lens=50, dist1=250))
def K7():  # yumshoq disklar — yaqindan (bel qismi)
    spine_in_body(lambda: camera(Vector((-6, 0, 100)), 62, 4, -24, -16, lens=50, dof=(4.0, [(1, 62)])), shell_on=False)
def K8():  # ustunning o'zi egilgan — yonidan, S-shakl
    spine_in_body(lambda: camera(Vector((-6, 0, 124)), 150, 2, -4, 4, lens=50), shell_on=False)

def K9():  # kun bo'yi: disklar biroz siqiladi, bo'y 1–2 sm pasayadi (Chang 2016: 1–2 sm kunlik)
    spine_in_body(lambda: camera(Vector((-6, 0, 140)), 230, 2, -2, 6, lens=50),
                  k_keys=((1, 1.0), (int(FR * 0.2), 1.0), (int(FR * 0.85), 1.12), (FR, 1.12)),
                  d_keys=((1, 1.0), (int(FR * 0.2), 1.0), (int(FR * 0.85), 0.72)), shell_on=True,
                  ext_keys=((1, 0.0), (int(FR * 0.2), 0.0), (int(FR * 0.85), -1.5), (FR, -1.5)))
    gravity_arrow((30, -10, 200), (30, -10, 150), r=2.0, f_on=1)
    ANCH["arr"] = Vector((30, -10, 175))

def K10():  # kechasi yotganda tiklanamiz: to'shakda yotgan odam, umurtqa qayta tiklanadi
    human_set(); mats(); bed((0, 0, 0))
    root, up, belly = human((90, 0, 56), face=0, shell=True, name="shell", lying=True)
    for f, e in ((1, -1.5), (int(FR * 0.2), -1.5), (int(FR * 0.85), 0.0), (FR, 0.0)): set_ext(up, belly, f, e)
    sroot, objs, top = spine((-2, 0, 50), k=1.12)
    sroot.rotation_euler = (0, math.radians(-90), 0)
    for f, kk, ds in ((1, 1.12, 0.72), (int(FR * 0.2), 1.12, 0.72), (int(FR * 0.85), 1.0, 1.0), (FR, 1.0, 1.0)): spine_key(objs, f, kk, ds)
    # kecha: sovuq ko'k yorug'lik, oy nuri
    light("AREA", (60, -160, 220), (35, 0, -20), 9000, size=140, color=(0.62, 0.72, 1.0))
    ANCH["head"] = Vector((-75, 0, 60)); ANCH["spine"] = Vector((-30, 0, 60))
    camera(Vector((0, 0, 50)), 560, 26, -20, -12, lens=50)

def orbit_scene(cam, R_orb=82.0, ang=(200, 250), ring=True, arrows=False, f_arr=1):
    space_set(); mats()
    E = earth((0, -10, 110), R=60.0, spin=(0, 18))
    piv = empty("opiv", (0, -10, 110)); piv.rotation_euler = (math.radians(70), 0, 0)
    st = iss((R_orb, 0, 0), s=1.5, parent=piv)
    oe = empty("orb", (0, 0, 0), parent=piv)
    st.parent = oe
    key(oe, "rotation_euler", 1, (0, 0, math.radians(ang[0]))); key(oe, "rotation_euler", FR, (0, 0, math.radians(ang[1])))
    if ring: orbit_ring(R_orb, r=0.35, parent=piv)
    if arrows:
        g = empty("garrs", (R_orb, 0, 0), parent=oe)
        a, b = arrow((0, 0, 0), (-30, 0, 0), 1.2, M["red"], parent=g); keyvis(a, f_arr); keyvis(b, f_arr)
        a2, b2 = arrow((0, 0, 0), (0, 34, 0), 1.2, M["graph"], parent=g); keyvis(a2, f_arr + 8); keyvis(b2, f_arr + 8)
        ANCH["iss"] = (st.name, Vector((0, 0, 0)))
    ANCH["earth"] = Vector((0, 0, 110)); ANCH["iss"] = (st.name, Vector((0, 0, 0)))
    cam()

def K11():  # orbitada: Yer atrofida XKS aylanadi
    orbit_scene(lambda: camera(Vector((0, -10, 110)), 470, 8, -10, 2, lens=50))
def K12():  # to'xtovsiz erkin tushish: tortishish (qizil) + tezlik (grafit) strelkalari
    orbit_scene(lambda: camera(Vector((0, -10, 110)), 450, 12, 4, 12, lens=50), arrows=True, f_arr=8, ang=(232, 262))

def K13():  # orbitada umurtqa to'g'rilanadi (egilishlar tekislanadi)
    spine_in_body(lambda: camera(Vector((-6, 0, 124)), 160, 2, -4, 4, lens=50),
                  k_keys=((1, 1.0), (int(FR * 0.15), 1.0), (int(FR * 0.85), 0.35), (FR, 0.35)), shell_on=False)
def K14():  # gavda 4–6 sm cho'ziladi: shaffof tana + umurtqa, yonida o'lchov
    objs = spine_in_body(lambda: camera(Vector((-6, 0, 130)), 330, 4, 4, 10, lens=50),
                         k_keys=((1, 1.0), (int(FR * 0.15), 1.0), (int(FR * 0.8), 0.3), (FR, 0.3)),
                         ext_keys=((1, 0.0), (int(FR * 0.15), 0.0), (int(FR * 0.8), 5.0), (FR, 5.0)))
    st, sl = stadiometer((-12, 0, 0), h=210, head_keys=((1, HB), (int(FR * 0.15), HB), (int(FR * 0.8), HB + 5.0), (FR, HB + 5.0)))
    st.rotation_euler = (0, 0, math.radians(0))
    ANCH["top"] = (sl.name, Vector((0, 0, 1.0)))

def disc_pair(cam):  # tomografiya: ikki bel diski yonma-yon — Yerda va orbitada, balandligi deyarli bir xil
    scene_set(2.5, cell=0.5); mats()
    for x, nm in ((-5.5, "L"), (5.5, "R")):
        r = 2.3
        lo = vertebra("L", 2.7, r, empty("v%s1" % nm, (x, 0, 2.0)))
        d = cyl((x, 0, 3.35), (x, 0, 4.4), r * 0.96, M["disc"], v=32)
        hi = vertebra("L", 2.7, r, empty("v%s2" % nm, (x, 0, 5.75)))
        for z in (3.35, 4.4):  # o'lchov chiziqlari (qizil)
            cyl((x + 3.0, -0.2, z), (x + 4.4, -0.2, z), 0.05, M["red"], v=8)
        cyl((x + 3.7, -0.2, 3.35), (x + 3.7, -0.2, 4.4), 0.05, M["red"], v=8)
        ANCH["d" + nm] = Vector((x, 0, 3.9)); ANCH["m" + nm] = Vector((x + 3.7, 0, 3.9))
    cam()
def K15a(): disc_pair(lambda: camera(Vector((0, 0, 4.0)), 46, 4, -8, -2, lens=50))
def K15b(): disc_pair(lambda: camera(Vector((0, 0, 4.0)), 40, 6, 4, 10, lens=50, dof=(5.6, [(1, 40)])))

def K16():  # demak: og'irlik kuchi siqib turadi — Yerdagi odam, katta strelka
    earth_stand(lambda: camera(Vector((0, 0, 100)), 430, 4, 14, 20, lens=50), f_arr=int(FR * 0.2),
                squeeze=((1, 0.0), (int(FR * 0.3), 0.0), (int(FR * 0.8), -1.5), (FR, -1.5)))

def law_scene(cam, f_arr=1, big=False):
    (scene_set(70, cell=10) if big else space_set()); mats()
    E = earth((0, -10, 90), R=60.0, spin=(0, 10))
    root, up, belly = human((0, -10, 149.5), face=-60, name="ast"); root.scale = (0.25, 0.25, 0.25)
    a, b = arrow((22, -10, 196), (22, -10, 158), 1.4, M["red"]); keyvis(a, f_arr); keyvis(b, f_arr)
    ANCH["earth"] = Vector((0, -10, 90)); ANCH["man"] = Vector((0, -10, 172)); ANCH["f"] = Vector((22, -10, 177))
    cam()
def K17(): law_scene(lambda: camera(Vector((0, -10, 150)), 440, 4, -4, 2, lens=50), f_arr=int(FR * 0.3))
def K18(): law_scene(lambda: camera(Vector((5, -10, 182)), 150, 4, 2, 6, lens=50), f_arr=1, big=True)

def K19():  # orbitada yuk sezilmaydi: XKS ichida suzayotgan kosmonavt, strelka yo'qoladi
    mats(); module_interior()
    root, up, belly = human((0, 40, -60), face=-80, pose="float", name="ast")
    root.rotation_euler = (math.radians(-6), math.radians(8), math.radians(-80))
    key(root, "location", 1, (0, 40, -62)); key(root, "location", FR, (-8, 44, -50))
    key(root, "rotation_euler", 1, (math.radians(-6), math.radians(8), math.radians(-80))); key(root, "rotation_euler", FR, (math.radians(-2), math.radians(16), math.radians(-70)))
    a, b = arrow((70, 20, 120), (70, 20, 40), 2.4, M["red"]); keyvis(a, 1, int(FR * 0.45)); keyvis(b, 1, int(FR * 0.45))
    ANCH["ast"] = Vector((0, 40, 20)); ANCH["arr"] = Vector((70, 20, 80))
    camera(Vector((0, 40, 55)), 300, 4, 10, 18, lens=24)

def K20():  # Yerga qaytgach: bo'y yana 171 sm ga qaytadi
    board_scene("stand", [(1, 3.4), (int(FR * 0.2), 3.4), (int(FR * 0.85), 0.0), (FR, 0.0)], lambda: camera(Vector((0, 0, 120)), 440, 4, 30, 36, lens=50, dist1=410))

def K21():  # Oy: tomoshabinga savol
    space_set(); mats()
    mo = moon((0, -10, 100), R=60.0)
    key(mo, "rotation_euler", 1, (0, 0, 0)); key(mo, "rotation_euler", FR, (0, 0, math.radians(14)))
    root, up, belly = human((0, -10, 159.5), face=-70, name="ast"); root.scale = (0.12, 0.12, 0.12)
    ANCH["moon"] = Vector((0, 0, 100)); ANCH["man"] = Vector((0, 0, 172))
    camera(Vector((0, 0, 131)), 360, 10, -12, -4, lens=50, dist1=330)
def K22():
    space_set(); mats()
    mo = moon((0, -10, 100), R=60.0)
    key(mo, "rotation_euler", 1, (0, 0, math.radians(14))); key(mo, "rotation_euler", FR, (0, 0, math.radians(24)))
    root, up, belly = human((0, -10, 159.5), face=-70, name="ast"); root.scale = (0.12, 0.12, 0.12)
    ANCH["moon"] = Vector((0, 0, 100)); ANCH["man"] = Vector((0, 0, 172))
    camera(Vector((0, -10, 172)), 130, 12, -2, 6, lens=50)

def K23():  # logo: shesterna + qizil nuqta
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
