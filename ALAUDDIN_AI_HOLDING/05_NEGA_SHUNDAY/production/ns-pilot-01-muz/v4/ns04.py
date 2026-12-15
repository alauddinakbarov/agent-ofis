"""Nega shunday? pilot 01 v4 — 28 kadr, hammasi 3D (Blender), real muz/suv materiallari. Montaj After Effects'da.

Ishga tushirish: blender -b -P ns04.py -- SHOT OUT_DIR MODE   (yoki bpy: sys.argv = ['x', SHOT, OUT, MODE])
MODE: full (Eevee, 1080x1920, butun kadr) | preview (Cycles, 540x960, 3 kadr) | still (Cycles, 1 o'rta kadr) | anchors
Kadr uzunligi shots_v4.json dan (diktor jumlalari bo'yicha kesilgan).

Uslub: qog'oz siklorama (kvadrat setka) sahna ichida -> muz/suv uni sindiradi (refraksiya); grafit Freestyle kontur.
Real muz: transmission 1, IOR 1,31, mayda notekis sirt (bump), oq bulutli yadro, havo pufakchalari, yoriqlar.
Suv: IOR 1,333, och moviy yutilish. Harakat hisoblangan: suzish/tebranish ODE (Arximed + qarshilik), sachrash ballistik,
tosh oxirgi tezlikda cho'kadi, pufakcha ko'tariladi. Real masshtab: 1 m = 30 birlik (3 sm kub = 0,9).
Faktlar: muz 0,9168, suv 0,9998 g/sm3 (0 C) -> 91,7% botadi; aysberg ~90% suv ostida (USGS);
muz Ih olti burchakli panjara; bir xil hajmda 46 suv / 42 muz molekulasi (nisbat 1,09).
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
SH = {s["shot"]: s for s in json.load(open(os.path.join(HERE, "shots_v4.json")))["shots"]}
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
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*srgb(PAPER), 1); bg.inputs[1].default_value = float(os.environ.get("NS_WORLD", 0.45))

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
    light("SUN", (0, 0, 10), (42, 8, key_az), sun * k)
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

def empty(name, loc=(0, 0, 0), parent=None, cname="obj"):
    e = bpy.data.objects.new(name, None); col(cname).objects.link(e); e.location = loc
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

# ---------- fizika ----------
def float_sim(a, z_start, v0, t_end, dt=1 / 600, cd=1.05, bottom=None, rho_obj=RHO_I):
    """Kub (tomoni a, m) suv yuzasiga nisbatan: z = kub tubi balandligi (m). Arximed + kvadrat qarshilik + qo'shilgan massa.
    Qaytaradi: [(t, z_bottom, v)]."""
    out = []; z, v, t = z_start, v0, 0.0; m = rho_obj * a ** 3
    while t <= t_end + 1e-9:
        sub = min(max(-z, 0.0), a)
        Fb = RHO_W * G * a * a * sub
        Fd = -0.5 * RHO_W * cd * a * a * v * abs(v) * (sub / a) - (0.5 * RHO_W * cd * a * a * v * abs(v) * 0.0012 if sub == 0 else 0)
        madd = m + 0.5 * RHO_W * a * a * sub * 0.6
        acc = (-m * G + Fb + Fd) / madd
        v += acc * dt; z += v * dt
        if bottom is not None and z < bottom: z, v = bottom, -0.25 * v  # stakan tubiga urilib qaytadi
        out.append((t, z, v)); t += dt
    return out

def sample(sim, t):
    i = min(int(round(t / (sim[1][0] - sim[0][0]))), len(sim) - 1); return sim[max(i, 0)]

# ---------- obyektlar ----------
def ice_cube(a=0.9, name="icecube", bubbles=26, seed=1, cracks=2, cname="obj"):
    """Real muz kubi: yumaloq qirralar, bulutli yadro, havo pufakchalari, ichki yoriqlar."""
    random.seed(seed)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=a)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=a * 0.13, segments=6, affect="EDGES", profile=0.5)
    for v in bm.verts:  # erigan sirt: yuzlar ozgina bo'rtiq/notekis (real kub tekis emas)
        v.co *= 1 + 0.015 * noise.noise(v.co * (5 / a) + Vector((seed, 0, 0)))
    cube = new_obj(name, bm, ice_mat(name + "_m"), cname, smooth=True)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=a * 0.26)
    for v in bm.verts:
        v.co = Vector((v.co.x * 1.15, v.co.y * 1.0, v.co.z * 0.8)) * (1 + 0.35 * noise.noise(v.co * (8 / a) + Vector((0, seed, 0))))
    core = new_obj(name + "_core", bm, ice_core_mat(), "fx", smooth=True); core.parent = cube
    bmm = bubble_mat()
    for i in range(bubbles):
        p = Vector([random.gauss(0, a * 0.16) for _ in range(3)])
        if max(abs(c) for c in p) > a * 0.38: continue
        sphere(p, a * random.uniform(0.006, 0.02), bmm, "fx", seg=8, parent=cube)
    cm = mat(name + "_crack", "FFFFFF", 0.3); setp(P(cm), "Alpha", 0.35); setp(P(cm), "Transmission Weight", 0.6); eevee_refr(cm)
    for k in range(cracks):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=6, y_segments=6, size=a * random.uniform(0.15, 0.24))
        for v in bm.verts: v.co.z += a * 0.02 * noise.noise(v.co * 20)
        c = new_obj(name + "_cr", bm, cm, "fx"); c.parent = cube
        c.location = Vector([random.uniform(-a * 0.2, a * 0.2) for _ in range(3)])
        c.rotation_euler = [random.uniform(0, 3.14) for _ in range(3)]
    return cube

def glass_water(Rg=1.35, Hg=3.6, hw=2.3, cname="obj", tint=0.0):
    """Stakan (qalin shisha, tubi qalin) + suv (meniskusli yuzasi). Qaytaradi: (stakan, suv, suv sathi z)."""
    th = 0.07
    # stakan: profilni o'q atrofida aylantirib (lathe) yopiq, to'g'ri normalli qalin shisha
    Rb = Rg * 0.9; tb = 0.28
    prof = [(0.0, 0.0), (Rb - 0.06, 0.0), (Rb, 0.06), (Rg, Hg - 0.03), (Rg - th * 0.5, Hg), (Rg - th, Hg - 0.03),
            (Rb - th + (Rg - Rb) * tb / Hg, tb + 0.04), (Rb - th - 0.04, tb), (0.0, tb)]
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=128, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    g = new_obj("glass", bm, glass_mat(), cname, smooth=True)
    g.data.set_sharp_from_angle(angle=math.radians(40)) if hasattr(g.data, "set_sharp_from_angle") else None
    rw0 = Rg * 0.9; rw1 = Rg * (0.9 + 0.1 * hw / Hg)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=128, radius1=rw0 - 0.004, radius2=rw1 - 0.004, depth=hw - 0.28)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    w = new_obj("water", bm, water_mat("water", tint), cname, smooth=True); w.location = (0, 0, 0.28 + (hw - 0.28) / 2)
    return g, w, hw

def ripple_rings(center, z, t0, n=3, rmax=1.2, m=None, cname="obj"):
    """Kapillyar-gravitatsion to'lqin: radius ~ 0,23 m/s * t (real), masshtabda."""
    m = m or water_mat("ripple")
    rings = []
    for k in range(n):
        bm = bmesh.new()
        segs, rs = 64, 8
        for i in range(segs):
            for j in range(rs):
                a = i / segs * 2 * math.pi; b = j / rs * 2 * math.pi
                bm.verts.new(((1 + 0.012 * math.cos(b)) * math.cos(a), (1 + 0.012 * math.cos(b)) * math.sin(a), 0.006 * math.sin(b)))
        bm.verts.ensure_lookup_table()
        for i in range(segs):
            for j in range(rs):
                i2, j2 = (i + 1) % segs, (j + 1) % rs
                bm.faces.new([bm.verts[i * rs + j], bm.verts[i2 * rs + j], bm.verts[i2 * rs + j2], bm.verts[i * rs + j2]])
        o = new_obj("ripple", bm, m, "fx", smooth=True); o.location = (center[0], center[1], z + 0.004)
        f0 = int(T(t0 + k * 0.09))
        speed = 0.23 * U  # birlik/s (real vaqt)
        key(o, "scale", 1, (0.001, 0.001, 1))
        if f0 > 1: key(o, "scale", f0, (0.001, 0.001, 1))
        for f in range(f0, FR + 1, 3):
            r = min(0.2 + speed * (f - f0) / FPS * TS, rmax); key(o, "scale", f, (r, r, max(0.2, 1 - (f - f0) / 40)))
        rings.append(o)
    return rings

TS = 1.0  # sekinlashtirish koeffitsienti (0,25 = 4x slow-mo); real vaqt t_real = t_ekran * TS

def splash(center, z, t_imp, n=40, seed=7, speed=(0.25, 0.9), a=0.9, cname="obj"):
    """Sachrash tomchilari: ballistik (g), suvga qaytganda yo'qoladi."""
    random.seed(seed); m = water_mat("drop")
    for i in range(n):
        ang = random.uniform(0, 2 * math.pi); r0 = a * random.uniform(0.45, 0.75)
        vu = random.uniform(*speed); vr = random.uniform(0.08, 0.45)
        p0 = Vector((center[0] + r0 * math.cos(ang), center[1] + r0 * math.sin(ang), z))
        d = sphere(p0, random.uniform(0.012, 0.035), m, "fx", seg=10)
        f0 = int(T(t_imp)); d.scale = (0, 0, 0); d.keyframe_insert("scale", frame=1); d.keyframe_insert("scale", frame=max(1, f0 - 1))
        d.scale = (1, 1, 1); d.keyframe_insert("scale", frame=f0)
        for f in range(f0, FR + 1):
            t = (f - f0) / FPS * TS
            zz = z + (vu * t - 0.5 * G * t * t) * U
            p = p0 + Vector((math.cos(ang), math.sin(ang), 0)) * vr * t * U
            key(d, "location", f, (p.x, p.y, max(zz, z - 0.05)))
            if zz < z - 0.02:
                key(d, "scale", f, (0, 0, 0)); break

def rise_bubbles(region, n, t0, seed=3, vr=(0.18, 0.3), rr=(0.01, 0.04), ztop=None, cname="obj"):
    """Suvda ko'tariladigan pufakchalar: 2-5 mm pufak ~0,2-0,3 m/s (real), ozgina chayqalib."""
    random.seed(seed); m = bubble_mat() if CYC else mat("bubw", "FFFFFF", 0.05)
    if not CYC: setp(P(m), "Alpha", 0.6); eevee_refr(m)
    (x0, x1), (y0, y1), (z0, z1) = region
    for i in range(n):
        p = Vector((random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1)))
        b = sphere(p, random.uniform(*rr), m, "fx", seg=10); v = random.uniform(*vr) * U; ph = random.uniform(0, 6.28)
        f_on = int(T(t0 + random.uniform(0, 0.15)))
        if f_on > 1: keyvis(b, f_on)
        for f in range(1, FR + 1, 2):
            t = max(0, (f - 1) / FPS - t0) * TS
            z = p.z + v * t
            if ztop is not None and z > ztop: z = ztop
            key(b, "location", f, (p.x + 0.04 * math.sin(ph + t * 25), p.y + 0.03 * math.cos(ph + t * 21), z))

def stone(r=0.55, seed=4):
    random.seed(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=r)
    for v in bm.verts:
        p = v.co.copy(); n = noise.fractal(p * (2.2 / r) + Vector((seed, 2, 1)), 0.6, 2.0, 4)
        v.co = Vector((p.x * 1.25, p.y * 0.95, p.z * 0.75)) * (1 + 0.22 * n)
    o = new_obj("stone", bm, stone_mat(), smooth=True); return o

def iceberg(scale=1.0, frac_above=0.10):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    for v in bm.verts:
        p = v.co.copy()
        n = noise.fractal(p * 1.3 + Vector((3.1, 1.7, 0.4)), 0.6, 2.1, 4)
        ridge = 0.18 * abs(noise.noise(p * 2.7 + Vector((9, 2, 5))))
        v.co = Vector((p.x * 1.25, p.y * 1.0, p.z * 1.55)) * (1 + 0.28 * n - ridge)
        if v.co.z > 0.9: v.co.z = 0.9 + (v.co.z - 0.9) * 1.6
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for v in bm.verts: v.co *= scale
    def above(dz):
        b2 = bm.copy()
        for v in b2.verts: v.co.z += dz
        r = bmesh.ops.bisect_plane(b2, geom=b2.verts[:] + b2.edges[:] + b2.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
        bmesh.ops.holes_fill(b2, edges=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
        va = b2.calc_volume(); b2.free(); return va
    vt = bm.calc_volume(); lo, hi = -4.0 * scale, 4.0 * scale
    for _ in range(40):
        mid = (lo + hi) / 2
        if above(mid) / vt > frac_above: hi = mid
        else: lo = mid
    for v in bm.verts: v.co.z += (lo + hi) / 2
    print("iceberg above fraction", round(above(0) / vt, 4))
    return new_obj("iceberg", bm, glacier_mat(0.0), smooth=True)

def ocean(size=80, res=300, amp=0.08, tint=0.08, t_speed=1.0, cut_front=None):
    """Okean yuzasi: Ocean modifier (FFT spektral to'lqinlar), bo'lmasa noise displace."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2)
    o = new_obj("sea", bm, water_mat("sea", tint), "fx", smooth=True)
    sol = o.modifiers.new("depth", "SOLIDIFY"); sol.thickness = 12.0; sol.offset = -1  # yopiq hajm: chuqurlik moviylashadi
    try:
        md = o.modifiers.new("ocean", "OCEAN"); md.geometry_mode = "DISPLACE"; md.resolution = 10
        md.spatial_size = 50; md.wave_scale = amp * 2; md.choppiness = 0.35; md.wind_velocity = 5
        md.time = 1.0; md.keyframe_insert("time", frame=1); md.time = 1.0 + DUR * t_speed; md.keyframe_insert("time", frame=FR)
        bpy.ops.object.select_all(action="DESELECT") if False else None
        o.modifiers.move(o.modifiers.find("ocean"), 0)
    except Exception as ex:
        print("ocean modifier fallback", ex)
        tex = bpy.data.textures.new("waves", "CLOUDS"); tex.noise_scale = 1.6
        md = o.modifiers.new("disp", "DISPLACE"); md.texture = tex; md.strength = amp * 2
    return o

def water_block(x, y, z0, z1, tint=0.12, name="wblock"):
    """Kesimli suv hajmi (akvarium kabi): old yuzi kamera tomonda; ichida yutilish (chuqurlik moviylashadi)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * (x[1] - x[0]) + (x[0] + x[1]) / 2, v.co.y * (y[1] - y[0]) + (y[0] + y[1]) / 2, v.co.z * (z1 - z0) + (z0 + z1) / 2))
    return new_obj(name, bm, water_mat(name, tint), "obj")

def water_molecule(c, rotq, mO, mH, mB, parent, cname="obj", s=1.0):
    e = bpy.data.objects.new("mol", None); col(cname).objects.link(e); e.parent = parent
    e.location = c; e.rotation_mode = "QUATERNION"; e.rotation_quaternion = rotq
    sphere((0, 0, 0), 0.105 * s, mO, cname, seg=18, parent=e)
    half = math.radians(104.5 / 2)
    for sgn in (1, -1):
        h = Vector((0.17 * s * math.sin(sgn * half), 0, 0.17 * s * math.cos(half)))
        sphere(h, 0.062 * s, mH, cname, seg=14, parent=e); cyl((0, 0, 0), h, 0.024 * s, mB, cname, v=8, parent=e)
    return e

def mol_mats():
    mO = mat("O", "E9E5DC", 0.35); setp(P(mO), "Coat Weight", 0.5)
    mOr = mat("Or", RED, 0.35); setp(P(mOr), "Coat Weight", 0.5)
    mH = mat("H", "FFFFFF", 0.3); setp(P(mH), "Coat Weight", 0.5)
    mB = mat("B", GREY, 0.6)
    return mO, mOr, mH, mB

def ice_lattice(NX=6, NY=6, NZ=2, s=0.25, rmax=8.6):
    """Muz Ih (geksagonal): O atomlari tetraedr bo'yicha 4 qo'shnili, bernal-fowler qoidasi bilan H joylashadi."""
    A, C = 4.52, 7.36
    basis = [(1/3, 2/3, 0.0625), (2/3, 1/3, 0.5625), (1/3, 2/3, 0.4375), (2/3, 1/3, 0.9375)]
    a1 = Vector((A, 0, 0)); a2 = Vector((-A / 2, A * math.sqrt(3) / 2, 0)); a3 = Vector((0, 0, C))
    atoms = [((i + b[0]) / NX, (j + b[1]) / NY, (k + b[2]) / NZ) for i in range(NX) for j in range(NY) for k in range(NZ) for b in basis]
    cart = lambda f: a1 * (f[0] * NX) + a2 * (f[1] * NY) + a3 * (f[2] * NZ)
    mic = lambda df: tuple(d - round(d) for d in df)
    N = len(atoms); edges = []
    for i in range(N):
        for j in range(i + 1, N):
            d = cart(mic(tuple(atoms[j][q] - atoms[i][q] for q in range(3)))).length
            if d < 3.0: edges.append((i, j))
    adj = {i: [] for i in range(N)}
    for e, (i, j) in enumerate(edges): adj[i].append(e); adj[j].append(e)
    used = [False] * len(edges); orient = [None] * len(edges); stack = [0]; ptr = {i: 0 for i in range(N)}
    while stack:
        v = stack[-1]
        while ptr[v] < len(adj[v]) and used[adj[v][ptr[v]]]: ptr[v] += 1
        if ptr[v] == len(adj[v]): stack.pop(); continue
        e = adj[v][ptr[v]]; used[e] = True; i, j = edges[e]; w = j if v == i else i
        orient[e] = (v, w); stack.append(w)
    pos = [cart(a) for a in atoms]
    AX = cart((3 / NX, 3 / NY, 0)); AX.z = 0
    keep = [((p - AX).to_2d().length < rmax) and (C * 0.3 < p.z < C * 1.2) for p in pos]
    cen = Vector((AX.x, AX.y, C * 0.75))
    centers = sorted([AX + a1 * i + a2 * j for i in range(-2, 3) for j in range(-2, 3)], key=lambda c: (c - AX).length)
    ring_of = {}
    for ri, cc in enumerate(centers):
        mem = [i for i in range(N) if keep[i] and (pos[i] - cc).to_2d().length < 2.9 and abs(pos[i].z - C) < 0.6]
        if len(mem) == 6:
            for i in mem: ring_of.setdefault(i, ri)
    Hs = []
    for e, (i, j) in enumerate(edges):
        a_, b_ = orient[e]
        pa = pos[a_]; pb = pa + cart(mic(tuple(atoms[b_][q] - atoms[a_][q] for q in range(3))))
        u = (pb - pa).normalized(); Hs.append((a_, b_, pa, pa + u * 0.96, pb))
    L = dict(pos=[(p - cen) * s for p in pos], keep=keep, ring_of=ring_of, rings=sorted(set(ring_of.values())),
             H=[(a, b, (pa - cen) * s, (ph - cen) * s, (pb - cen) * s) for a, b, pa, ph, pb in Hs],
             channels=[(c - cen) * s for c in centers[:7]], s=s, C=C)
    return L

def draw_lattice(L, mO, mH, mB, ring_mats=None, hb_draw=(1, 30), parent=None, show_h=True):
    s = L["s"]; objs = {}
    for i, p in enumerate(L["pos"]):
        if not L["keep"][i]: continue
        m = (ring_mats or {}).get(L["ring_of"].get(i), mO)
        objs[i] = sphere(p, 0.46 * s, m, seg=18, parent=parent)
    hb = []
    for a, b, pa, ph, pb in L["H"]:
        if not L["keep"][a]: continue
        if show_h:
            sphere(ph, 0.22 * s, mH, seg=12, parent=parent); cyl(pa, ph, 0.1 * s, mB, v=8, parent=parent)
        if L["keep"][b] and (pb - L["pos"][b]).length < 1e-3:
            for q in range(3):
                x0 = ph + (pb - ph) * (0.12 + q * 0.3); x1 = ph + (pb - ph) * (0.27 + q * 0.3)
                hb.append(cyl(x0, x1, 0.06 * s, mB, v=6, parent=parent))
    if hb_draw:
        hb.sort(key=lambda o: o.location.length)
        for k, o in enumerate(hb):
            f = hb_draw[0] + int((hb_draw[1] - hb_draw[0]) * k / len(hb)); sc0 = o.scale.copy()
            if f > 1: key(o, "scale", 1, (0, 0, 0)); key(o, "scale", f, (0, 0, 0))
            key(o, "scale", f + 4, sc0)
    return objs

def ring_mats_anim(L, f0, step):
    out = {}
    for k, ri in enumerate(L["rings"]):
        m = mat("ring%d" % ri, "E9E5DC", 0.35); p = P(m).inputs["Base Color"]
        fo = f0 + k * step
        p.default_value = (*srgb("E9E5DC"), 1); p.keyframe_insert("default_value", frame=1); p.keyframe_insert("default_value", frame=max(1, fo))
        p.default_value = (*srgb(RED), 1); p.keyframe_insert("default_value", frame=fo + 3)
        out[ri] = m
    return out

def liquid_points(n, hs, dmin, seed=4):
    random.seed(seed); pts = []
    while len(pts) < n:
        p = Vector([random.uniform(-hs + 0.2, hs - 0.2) for _ in range(3)])
        if all((p - q).length > dmin for q in pts): pts.append(p)
    return pts

def ice_points(hs, b=0.33, n=14):
    sites = []
    for i in range(-6, 7):
        for j in range(-6, 7):
            base = Vector((i * b * math.sqrt(3) + (j % 2) * b * math.sqrt(3) / 2, j * 1.5 * b, 0))
            sites += [base, base + Vector((0, b, 0))]
    sites = [p for p in sites if abs(p.x) < hs - 0.12 and abs(p.y) < hs - 0.12]
    sites = sorted(sites, key=lambda p: p.length)[:n]
    return [Vector((p.x, p.y, zz + (0.06 if (round(p.y / (0.5 * b)) % 2) else -0.06))) for zz in (-0.5, 0.0, 0.5) for p in sites]

def box_edges(S, m, parent, r=0.012):
    hs = S / 2; corners = [Vector((x, y, z)) for x in (-hs, hs) for y in (-hs, hs) for z in (-hs, hs)]
    for i, a in enumerate(corners):
        for b in corners[i + 1:]:
            if abs((a - b).length - S) < 1e-6: cyl(a, b, r, m, v=6, parent=parent)

def jitter_keys(o, p, q0, amp, ramp, step, seed):
    rnd = random.Random(seed)
    for f in range(1, FR + 1, step):
        key(o, "location", f, p + Vector([rnd.uniform(-amp, amp) for _ in range(3)]))
        key(o, "rotation_quaternion", f, q0 @ Quaternion(Vector([rnd.uniform(-1, 1) for _ in range(3)]).normalized(), rnd.uniform(-ramp, ramp)))

# =============================== KADRLAR ===============================
A_CUBE = 0.03  # real kub tomoni, m

def cube_in_glass(t_drop=None, h_drop=0.05, settle_from=None, bubbles=26, seed=1):
    """Stakan + suv + muz kubi. Harakat float_sim (real fizika) bo'yicha. Qaytaradi (cube, hw)."""
    g, w, hw = glass_water()
    a = A_CUBE * U; cube = ice_cube(a, bubbles=bubbles, seed=seed); cube.rotation_mode = "XYZ"
    if t_drop is not None:  # tepadan tushadi
        z0 = h_drop; v_imp = -math.sqrt(2 * G * h_drop)
        t_imp = t_drop + math.sqrt(2 * h_drop / G) / TS
        sim = float_sim(A_CUBE, 0.0, v_imp, DUR * TS + 0.1, bottom=(0.30 - hw) / U)
        for f in range(1, FR + 1):
            t = (f - 1) / FPS
            if t < t_drop: zb = z0
            elif t < t_imp: tt = (t - t_drop) * TS; zb = z0 - 0.5 * G * tt * tt
            else: zb = sample(sim, (t - t_imp) * TS)[1]
            key(cube, "location", f, (0, 0, hw + zb * U + a / 2))
            wob = math.exp(-max(0, t - t_imp) * TS * 3) * (0.25 if t > t_imp else 0)
            key(cube, "rotation_euler", f, (0.35 + wob * math.sin(t * TS * 22), 0.12 + wob * math.cos(t * TS * 17), 0.5 + 0.08 * t))
        return cube, hw, t_imp, g, w
    zb0 = settle_from if settle_from is not None else -A_CUBE * RHO_I / RHO_W
    sim = float_sim(A_CUBE, zb0, 0.0, DUR * TS + 0.1)
    for f in range(1, FR + 1):
        t = (f - 1) / FPS; zb = sample(sim, t * TS)[1]
        key(cube, "location", f, (0.05 * math.sin(t * 0.9), 0, hw + zb * U + a / 2))
        key(cube, "rotation_euler", f, (0.03 * math.sin(2.1 * t), 0.025 * math.cos(1.7 * t), 0.5 + 0.06 * t))
    return cube, hw, None, g, w

def S1():  # HOOK: muz stakanga tushadi (4x sekin), sachraydi, qalqib chiqadi
    global TS; TS = 0.35
    paper_set(); studio()
    cube, hw, t_imp, g, w = cube_in_glass(t_drop=0.0, h_drop=0.04)
    splash((0, 0), hw, t_imp, n=46); ripple_rings((0, 0), hw, t_imp, n=3, rmax=1.25)
    rise_bubbles(((-0.4, 0.4), (-0.4, 0.4), (hw - 1.0, hw - 0.4)), 18, t_imp + 0.05, ztop=hw - 0.02)
    ANCH["cube"] = ("icecube", Vector((0, 0, 0)))
    camera(Vector((0, 0, 2.5)), 12.5, 8, -12, 4, lens=50)

def S2():  # tosh cho'kadi (4x sekin): oxirgi tezlik ~1 m/s (Cd 0,47), pufakchalar
    global TS; TS = 0.25
    paper_set(); studio(key_az=-20)
    g, w, hw = glass_water()
    st = stone(0.42); st.rotation_mode = "XYZ"; zbot = 0.28 + 0.3
    d = 0.025; V = math.pi * d ** 3 / 6; A = math.pi * d * d / 4; m = 2650 * V
    z, v, t = 0.04, 0.0, 0.0; traj = []
    while t < DUR * TS + 0.1:
        inw = z < 0
        Fb = RHO_W * G * V if inw else 0; Fd = -0.5 * (RHO_W if inw else 1.2) * 0.47 * A * v * abs(v)
        v += ((-m * G + Fb + Fd) / (m + (0.5 * RHO_W * V if inw else 0))) * (1 / 1200); z += v * (1 / 1200); t += 1 / 1200
        zz = hw + z * U
        if zz < zbot: zz = zbot; v = 0
        traj.append(zz)
    for f in range(1, FR + 1):
        tt = (f - 1) / FPS * TS; zz = traj[min(int(tt * 1200), len(traj) - 1)]
        key(st, "location", f, (0.1, 0, zz)); key(st, "rotation_euler", f, (0.4 + tt * 6, 0.2 + tt * 3, 0.3))
    t_imp = math.sqrt(2 * 0.04 / G) / TS
    splash((0.1, 0), hw, t_imp, n=34, seed=9, speed=(0.3, 1.0), a=0.6); ripple_rings((0.1, 0), hw, t_imp, n=3)
    rise_bubbles(((-0.25, 0.4), (-0.25, 0.25), (0.7, hw - 0.3)), 30, t_imp, seed=12, ztop=hw - 0.02)
    ANCH["stone"] = ("stone", Vector((0, 0, 0)))
    camera(Vector((0, 0, 1.9)), 12.0, -3, 22, 34, lens=50)

def S3():  # muz kubi makro: shaffof, ichida bulutli yadro va pufakchalar, erigan tomchi
    paper_set(cell=0.25); studio(key_az=-60, sun=3.6)
    a = 1.6; cube = ice_cube(a, bubbles=60, seed=5, cracks=3); cube.location = (0, 0, a / 2 - 0.02); cube.rotation_euler = (0, 0, 0.5)
    wm = water_mat("melt")
    for i, (x, y) in enumerate(((0.95, -0.3), (-0.7, -0.85), (0.4, -0.95))):  # erigan suv ko'lmakchasi
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.22 - i * 0.04)
        for v in bm.verts: v.co.z *= 0.12; v.co.x *= 1 + 0.3 * noise.noise(v.co * 3)
        new_obj("puddle", bm, wm, "fx", smooth=True).location = (x, y, 0.0)
    dr = sphere((0.55, -0.62, a - 0.05), 0.05, wm, seg=16)  # qirradan tomchi oqadi
    key(dr, "location", 1, (0.55, -0.62, a - 0.05)); key(dr, "location", FR, (0.6, -0.68, a * 0.45))
    ANCH["cube"] = Vector((0, 0, a * 0.9))
    camera(Vector((0, 0, a * 0.5)), 6.4, 22, 30, 52, lens=55, dof=(2.8, [(1, 6.0), (FR, 6.4)]))

def S4():  # stakanda suzayotgan kub (yuqoridan-yon), kaustika
    paper_set(); studio(key_az=-50)
    cube, hw, _, g, w = cube_in_glass(settle_from=-A_CUBE * 0.80, seed=2)
    ANCH["cube"] = ("icecube", Vector((0, 0, 0.5)))
    camera(Vector((0, 0, 2.0)), 11.5, 32, -24, -8, lens=50)

def outdoor(strength=1.05):
    bg.inputs[1].default_value = strength

def S5():  # okean va aysberg
    outdoor(); ice = iceberg(1.0); ocean(amp=0.06, tint=0.05)
    studio(key_az=-120, sun=4.0)
    for i in range(7):  # mayda muz parchalari (aysberg kabi 10% ustida)
        random.seed(30 + i); r = random.uniform(0.1, 0.3)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for v in bm.verts: v.co = Vector((v.co.x * 1.5, v.co.y * 1.2, v.co.z * 0.8)) * (1 + 0.3 * noise.noise(v.co * 4 + Vector((i, 0, 0))))
        o = new_obj("floe", bm, glacier_mat(0.0), smooth=True); ang = random.uniform(0, 6.28); d = random.uniform(3.5, 9)
        o.location = (d * math.cos(ang), abs(d * math.sin(ang)) - 1.0, 0.4 * r)
    ANCH["top"] = Vector((0, 0, 0.8))
    camera(Vector((0, 0, 0.4)), 9.0, 11, -30, -16, lens=35)

def S6():  # kesim: suv chizig'i, aysbergning katta qismi pastda
    outdoor(); ice = iceberg(1.0); studio(key_az=-80, sun=3.4)
    water_block((-9, 9), (-3.0, 12), -7, 0.0, tint=0.07)
    red = mat("wl", RED, 0.4); cyl((-9, -3.02, 0.0), (9, -3.02, 0.0), 0.02, red, v=8)  # suv sathi chizig'i
    ANCH["wl"] = Vector((1.3, -3.0, 0)); ANCH["under"] = Vector((0, -1.0, -1.6))
    camera(Vector((0, 0, -0.9)), 11.0, 8, 0, 14, lens=40)

def S7():  # suv ostidan yuqoriga: 90% hisoblagich
    outdoor(); ice = iceberg(1.0); studio(key_az=-100, sun=3.6)
    water_block((-12, 12), (-3.0, 14), -9, 0.0, tint=0.07)
    red = mat("wl", RED, 0.4); cyl((-12, -3.02, 0.0), (12, -3.02, 0.0), 0.02, red, v=8)
    rise_bubbles(((-2.5, 2.5), (-2.9, -2.3), (-5, -1)), 30, 0.0, seed=21, vr=(0.15, 0.25), rr=(0.02, 0.06), ztop=-0.05)
    ANCH["pct"] = Vector((0, -1.0, -0.9))
    camera(Vector((0, 0, -0.9)), 10.5, -3, -6, 6, lens=35)

def S8():  # muz ichiga kiramiz: muz sirtiga sekin dolly-in, qirov kristallari
    paper_set(cell=0.25); studio(key_az=-40, sun=3.6)
    a = 2.6; cube = ice_cube(a, bubbles=80, seed=8, cracks=4); cube.location = (0, 0, a / 2)
    random.seed(21); fm = ice_mat("frost", 0.6)
    corner = Vector((a / 2, -a / 2, a))
    for i in range(140):  # qirov: olti burchakli yupqa plastinkalar
        u, v = random.uniform(0.05, 1.2), random.uniform(0.05, 1.2)
        p = corner + Vector((-u, v, 0.01))
        r = random.uniform(0.03, 0.08)
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=6, radius=r)
        o = new_obj("frost", bm, fm); o.location = p
        o.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 6.28))
    ANCH["focus"] = corner + Vector((-0.5, 0.5, 0))
    camera(corner + Vector((-0.5, 0.5, -0.1)), 4.4, 38, 20, 32, lens=60, dist1=1.6, dof=(2.0, [(1, 4.4), (FR, 1.6)]))
    sc.camera.parent["ease"] = 1

def S9():  # bitta H2O molekulasi: 104,5 daraja, O va H
    paper_set(cell=0.5); studio()
    mO, mOr, mH, mB = mol_mats()
    root = empty("root", (0, 0, 1.6)); m = water_molecule(Vector(), Quaternion(), mOr, mH, mB, root, s=7.0)
    m["ease"] = 1; key(m, "rotation_quaternion", 1, Quaternion((1, 0, 0), 0.15)); key(m, "rotation_quaternion", FR, Quaternion((1, 0, 0), -0.1))
    half = math.radians(104.5 / 2)
    ANCH["O"] = Vector((0, 0, 1.6)); ANCH["H1"] = Vector((1.19 * math.sin(half), 0, 1.6 + 1.19 * math.cos(half))); ANCH["H2"] = Vector((-1.19 * math.sin(half), 0, 1.6 + 1.19 * math.cos(half)))
    camera(Vector((0, 0, 1.9)), 7.0, 6, -14, 6, lens=50)

def liquid_box(n=46, S=1.6, amp=0.07, step=3, seed=4, mats=None, parent=None):
    mO, mOr, mH, mB = mats or mol_mats()
    hs = S / 2; pts = liquid_points(n, hs, 0.31, seed); mols = []
    for k, p in enumerate(pts):
        q0 = Quaternion(Vector([random.uniform(-1, 1) for _ in range(3)]).normalized(), random.uniform(0, 6.28))
        m = water_molecule(p, q0, mO, mH, mB, parent); jitter_keys(m, p, q0, amp, 0.6, step, seed * 100 + k); mols.append(m)
    return pts, mols

def S10():  # suyuq suv: tartibsiz, tez issiqlik harakati
    paper_set(cell=0.5); studio()
    root = empty("root", (0, 0, 1.3)); root.scale = (1.7, 1.7, 1.7)
    mm = mat("edge", GRAPH, 0.6); box_edges(1.6, mm, root)
    liquid_box(parent=root)
    ANCH["box"] = Vector((0, 0, 2.8))
    camera(Vector((0, 0, 1.3)), 9.5, 22, -30, -8, lens=50)

def S11():  # zich joylashuv: yaqin qo'shnilar orasidagi masofa qisqa (qizil uzuq chiziq)
    paper_set(cell=0.5); studio()
    root = empty("root", (0, 0, 1.3)); root.scale = (2.4, 2.4, 2.4)
    mats = mol_mats(); pts, mols = liquid_box(amp=0.05, mats=mats, parent=root, seed=6)
    red = mat("redl", RED, 0.4)
    c = min(pts, key=lambda p: p.length); nb = sorted(pts, key=lambda p: (p - c).length)[1:5]
    for k, q in enumerate(nb):
        for t in range(4):
            a_ = c + (q - c) * (0.2 + t * 0.17); b_ = c + (q - c) * (0.28 + t * 0.17)
            o = cyl(a_, b_, 0.012, red, v=6, parent=root); keyvis(o, 8 + k * 6)
    ANCH["c"] = Vector(c * 2.4 + Vector((0, 0, 1.3)))
    camera(Vector((0, 0, 1.3)), 6.2, 10, 70, 86, lens=50, dof=(3.5, [(1, 6.2), (FR, 6.2)]))

def S12():  # muzlash boshlanadi: molekulalar tartibsiz joydan panjara joyiga o'tadi, harakat sekinlashadi
    paper_set(cell=0.5); studio(key_az=-10)
    mO, mOr, mH, mB = mol_mats()
    root = empty("root", (0, 0, 1.4)); root.scale = (1.8, 1.8, 1.8)
    box_edges(1.6, mat("edge", GRAPH, 0.6), root)
    dst = ice_points(0.8); random.seed(3); src = liquid_points(len(dst), 0.8, 0.28, seed=9)
    for k, (p, q) in enumerate(zip(src, dst)):
        q0 = Quaternion(Vector([random.uniform(-1, 1) for _ in range(3)]).normalized(), random.uniform(0, 6.28))
        m = water_molecule(p, q0, mO, mH, mB, root); rnd = random.Random(k)
        for f in range(1, FR + 1, 2):
            u = min(1, max(0, (f - 6) / (FR - 14))); u = u * u * (3 - 2 * u); amp = 0.07 * (1 - u) + 0.006
            key(m, "location", f, p.lerp(q, u) + Vector([rnd.uniform(-amp, amp) for _ in range(3)]))
        key(m, "rotation_quaternion", 1, q0); key(m, "rotation_quaternion", FR, Quaternion((1, 0, 0), 0))
    root.rotation_euler = (math.pi / 2, 0, 0)
    pp = P(mO).inputs["Base Color"]; pp.default_value = (*srgb("E9E5DC"), 1); pp.keyframe_insert("default_value", frame=1)
    pp.keyframe_insert("default_value", frame=int(FR * 0.5)); pp.default_value = (*srgb(RED), 1); pp.keyframe_insert("default_value", frame=FR)
    ANCH["box"] = Vector((0, 0, 2.9))
    camera(Vector((0, 0, 1.4)), 9.0, 14, 12, 26, lens=50)

def S13a():  # panjara quriladi: vodorod bog'lari markazdan chetga "chiziladi"
    paper_set(cell=0.5); studio()
    mO, mOr, mH, mB = mol_mats(); L = ice_lattice()
    root = empty("root", (0, 0, 1.6)); draw_lattice(L, mO, mH, mB, hb_draw=(1, FR - 8), parent=root)
    ANCH["c"] = Vector((0, 0, 1.6))
    camera(Vector((0, 0, 1.6)), 9.4, 30, -40, -18, lens=50)

def S13b():  # olti burchakli halqalar qizil yonadi (yuqoridan, c o'qi bo'ylab)
    paper_set(cell=0.5); studio()
    mO, mOr, mH, mB = mol_mats(); L = ice_lattice()
    root = empty("root", (0, 0, 1.6)); draw_lattice(L, mO, mH, mB, ring_mats=ring_mats_anim(L, 4, 5), hb_draw=None, parent=root)
    r0 = [i for i in range(len(L["pos"])) if L["ring_of"].get(i) == L["rings"][0]]
    ANCH["ring"] = sum((L["pos"][i] for i in r0), Vector()) / 6 + Vector((0, 0, 1.6))
    camera(Vector((0, 0, 1.6)), 9.0, 72, 0, 22, lens=50)

def S14():  # kanallar: panjara ichidagi bo'sh joy (qizil yarim shaffof silindr)
    paper_set(cell=0.5); studio()
    mO, mOr, mH, mB = mol_mats(); L = ice_lattice()
    root = empty("root", (0, 0, 1.6)); draw_lattice(L, mO, mH, mB, hb_draw=None, parent=root)
    cm = mat("chan", RED, 0.3); setp(P(cm), "Alpha", 0.35); setp(P(cm), "Emission Color", (*srgb(RED), 1)); setp(P(cm), "Emission Strength", 0.4)
    try: cm.blend_method = "BLEND"; cm.surface_render_method = "BLENDED"
    except Exception: pass
    zr = (L["C"] * 0.3 - L["C"] * 0.75) * L["s"], (L["C"] * 1.2 - L["C"] * 0.75) * L["s"]
    for k, c in enumerate(L["channels"][:3]):
        o = cyl((c.x, c.y, zr[0]), (c.x, c.y, zr[1]), 0.36, cm, v=6, parent=root); keyvis(o, 6 + k * 8)
    ANCH["chan"] = Vector((L["channels"][0].x, L["channels"][0].y, 1.6 + zr[1]))
    camera(Vector((0, 0, 1.6)), 8.4, 58, 200, 222, lens=50, dof=(4.0, [(1, 8.4), (FR, 8.4)]))

def S15(az0, az1, elev):  # teng hajm: suv 46 / muz 42
    paper_set(cell=0.5); studio()
    mO, mOr, mH, mB = mol_mats(); mE = mat("E", GRAPH, 0.6)
    S = 1.6; hs = S / 2
    rl = empty("liq", (-1.15, 0, 1.4)); box_edges(S, mE, rl)
    pts = liquid_points(46, hs, 0.31, 4)
    for k, p in enumerate(pts):
        q0 = Quaternion(Vector([random.uniform(-1, 1) for _ in range(3)]).normalized(), random.uniform(0, 6.28))
        m = water_molecule(p, q0, mO, mH, mB, rl); jitter_keys(m, p, q0, 0.06, 0.5, 4, 400 + k)
    ri = empty("ice", (1.15, 0, 1.4)); box_edges(S, mE, ri)
    ip = ice_points(hs)
    for p in ip:
        nb = sorted([q for q in ip if q is not p], key=lambda q: (q - p).length)[:2]
        d1 = (nb[0] - p).normalized(); d2 = (nb[1] - p).normalized(); z = (d1 + d2).normalized(); x = (d1 - d2).normalized(); y = z.cross(x)
        m = water_molecule(p, Matrix((x, y, z)).transposed().to_quaternion(), mOr, mH, mB, ri)
        for f in range(1, FR + 1, 6): key(m, "location", f, p + Vector([random.uniform(-0.008, 0.008) for _ in range(3)]))
    for i, p in enumerate(ip):
        for q in ip[i + 1:]:
            if (q - p).length < 0.33 * 1.15:
                for t in range(3): cyl(p + (q - p) * (0.2 + t * 0.22), p + (q - p) * (0.31 + t * 0.22), 0.012, mB, v=5, parent=ri)
    ri.rotation_euler = (math.pi / 2, 0, 0)
    print("S15 liquid", len(pts), "ice", len(ip))
    ANCH["liq"] = Vector((-1.15, 0, 2.3)); ANCH["ice"] = Vector((1.15, 0, 2.3))
    camera(Vector((0, 0, 1.4)), 8.6, elev, az0, az1, lens=50)
def S15a(): S15(6, -4, 10)
def S15b(): S15(-24, -12, 26)

def scale_rig(left_obj_fn, right_obj_fn, angles):
    metal = mat("metal", "8A8F94", 0.3, metal=1.0); dark = mat("dark", GRAPH, 0.5); red = mat("red", RED, 0.4)
    box((1.6, 1.0, 0.16), (0, 0, 0.08), mat("wood", "B9A68A", 0.6), bevel=0.02)
    cyl((0, 0, 0.16), (0, 0, 3.0), 0.07, metal); sphere((0, 0, 3.05), 0.12, red)
    beam = empty("beam", (0, 0, 3.05)); beam["ease"] = 1
    L = 1.15; cyl((-L, 0, 0), (L, 0, 0), 0.05, dark, parent=beam)
    pans = {}
    for side, sx in (("water", 1), ("ice", -1)):
        hp = empty("hang_" + side, (sx * L, 0, 0), parent=beam); hp["ease"] = 1
        for ang in (0, 2.094, 4.189): cyl((0, 0, 0), (0.38 * math.cos(ang), 0.38 * math.sin(ang), -1.5), 0.012, metal, parent=hp)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.44, radius2=0.37, depth=0.07)
        pan = new_obj("pan_" + side, bm, metal, smooth=True); pan.parent = hp; pan.location = (0, 0, -1.54)
        pans[side] = hp
    right_obj_fn(pans["water"]); left_obj_fn(pans["ice"])
    for f, a in angles:
        key(beam, "rotation_euler", f, (0, math.radians(a), 0))
        for hp in pans.values(): key(hp, "rotation_euler", f, (0, -math.radians(a), 0))
    return pans

def water_cubelet(parent, s=0.5):  # shisha idishdagi suv (bir xil hajm)
    g = box((s + 0.04, s + 0.04, s + 0.02), (0, 0, -1.25), glass_mat(), parent=parent)
    box((s, s, s - 0.02), (0, 0, -1.255), water_mat("wc", 0.15), parent=parent)

def S16a():  # tarozi: bir xil hajm — suv og'ir, muz yengil (zichlik nisbati bo'yicha qiyalik, sekin to'xtaydi)
    paper_set(); studio()
    def ice_side(hp): c = ice_cube(0.5, bubbles=10, seed=11); c.parent = hp; c.location = (0, 0, -1.25)
    rnd = [(1, 0), (6, 9.5), (14, 4.2), (26, 6.3), (40, 5.3), (FR, 5.6)]
    scale_rig(ice_side, water_cubelet, rnd)
    ANCH["water"] = ("pan_water", Vector((0, 0, 0.45))); ANCH["ice"] = ("pan_ice", Vector((0, 0, 0.45)))
    camera(Vector((0, 0, 1.75)), 8.2, 5, 18, 4, lens=50)

def S16b():  # 1 sm3: suv 0,9998 g, muz 0,9168 g (raqamlar AE'da)
    paper_set(cell=0.25); studio(key_az=-55)
    s = 0.9
    box((s + 0.05, s + 0.05, s + 0.03), (-0.9, 0, s / 2 + 0.015), glass_mat()); box((s, s, s - 0.02), (-0.9, 0, s / 2 + 0.01), water_mat("wc", 0.12))
    c = ice_cube(s, bubbles=18, seed=12); c.location = (0.9, 0, s / 2)
    ANCH["water"] = Vector((-0.9, 0, s + 0.25)); ANCH["ice"] = Vector((0.9, 0, s + 0.25))
    camera(Vector((0, 0, 0.45)), 6.6, 16, -10, 4, lens=50)

def S17():  # Arximed: stakan kesimida kub (formula AE'da)
    paper_set(); studio(key_az=-70)
    cube, hw, _, g, w = cube_in_glass(seed=3)
    ANCH["cube"] = ("icecube", Vector((0, 0, 0.6))); ANCH["water"] = Vector((0, 0, hw * 0.45))
    camera(Vector((0, 0, 2.0)), 12.0, 4, 60, 74, lens=50)

def S18a():  # siqib chiqarilgan hajm: kubning suv ostidagi qismi qizil (91,7%)
    paper_set(); studio(key_az=-30)
    cube, hw, _, g, w = cube_in_glass(seed=3)
    a = A_CUBE * U; frac = RHO_I / RHO_W
    rm = mat("disp", RED, 0.3); setp(P(rm), "Alpha", 0.45); setp(P(rm), "Emission Color", (*srgb(RED), 1)); setp(P(rm), "Emission Strength", 0.3)
    try: rm.blend_method = "BLEND"; rm.surface_render_method = "BLENDED"
    except Exception: pass
    vol = box((a * 1.01, a * 1.01, a * frac), (0, 0, hw - a * frac / 2), rm); keyvis(vol, 10)
    ANCH["vol"] = Vector((a * 0.6, 0, hw - a * frac / 2))
    camera(Vector((0, 0, hw)), 6.0, 2, -40, -26, lens=50)

def S18b():  # suv kubni siqib chiqarilgan suv og'irligiga teng kuch bilan yuqoriga itaradi
    paper_set(); studio(key_az=-30)
    cube, hw, _, g, w = cube_in_glass(seed=3)
    a = A_CUBE * U; frac = RHO_I / RHO_W
    red = mat("redA", RED, 0.4)
    ar = empty("Fb", (0, 0, hw - a * frac)); arrow((0, 0, 0), (0, 0, 1.4), 0.05, red, parent=ar)
    key(ar, "scale", 1, (1, 1, 0.01)); key(ar, "scale", int(FR * 0.45), (1, 1, 1)); ar["ease"] = 1
    rm = mat("ghost", RED, 0.3); setp(P(rm), "Alpha", 0.35)
    try: rm.blend_method = "BLEND"; rm.surface_render_method = "BLENDED"
    except Exception: pass
    gh = box((a, a, a * frac), (0, 0, hw - a * frac / 2), rm); gh["ease"] = 1  # "siqib chiqarilgan suv" chetga chiqadi
    key(gh, "location", int(FR * 0.35), (0, 0, hw - a * frac / 2)); key(gh, "location", FR, (2.6, 0, 0.6 + a * frac / 2))
    box((1.2, 1.0, 0.1), (2.6, 0, 0.55), mat("plate", "8A8F94", 0.3, metal=1.0))
    ANCH["Fb"] = Vector((0, 0, hw + 1.0)); ANCH["ghost"] = Vector((2.6, 0, 1.6))
    camera(Vector((1.0, 0, 2.0)), 10.2, 10, -8, 6, lens=50)

def S19a():  # kuchlar: og'irlik (grafit, pastga) = suzish kuchi (qizil, yuqoriga) — muvozanat
    paper_set(); studio(key_az=-45)
    cube, hw, _, g, w = cube_in_glass(seed=4)
    a = A_CUBE * U; gm = mat("gA", GRAPH, 0.4); red = mat("rA", RED, 0.4)
    for nm, m, d, f0 in (("Fw", gm, -1, 4), ("Fb", red, 1, 10)):
        e = empty(nm); e.parent = cube; arrow((0.12 * d, 0, 0), (0.12 * d, 0, d * 1.3), 0.045, m, parent=e)
        key(e, "scale", 1, (1, 1, 0.01)); key(e, "scale", f0, (1, 1, 0.01)); key(e, "scale", f0 + 14, (1, 1, 1)); e["ease"] = 1
    ANCH["Fw"] = ("icecube", Vector((0.4, 0, -1.4))); ANCH["Fb"] = ("icecube", Vector((-0.4, 0, 1.4)))
    camera(Vector((0, 0, hw)), 9.5, 6, 100, 112, lens=50)

def S19b():  # kub suvga qo'yiladi va 91,7% botgan holatda to'xtaydi (so'nuvchi tebranish, hisoblangan)
    global TS; TS = 0.5
    paper_set(); studio(key_az=-20)
    g, w, hw = glass_water(); a = A_CUBE * U
    cube = ice_cube(a, bubbles=24, seed=6); cube.rotation_mode = "XYZ"
    sim = float_sim(A_CUBE, -0.0255, 0.0, DUR * TS + 0.1)  # muvozanatga yaqin ohista qo`yiladi; tepasi suv ostiga tushmaydi
    for f in range(1, FR + 1):
        t = (f - 1) / FPS; zb = sample(sim, t * TS)[1]
        key(cube, "location", f, (0, 0, hw + zb * U + a / 2)); key(cube, "rotation_euler", f, (0.05 * math.exp(-t * 2) * math.sin(t * 9), 0, 0.3))
    ripple_rings((0, 0), hw, 0.02, n=3, rmax=1.25)
    ANCH["cube"] = ("icecube", Vector((0, 0, 0.6)))
    camera(Vector((0, 0, hw)), 8.0, 2, -70, -58, lens=50)

def S19c():  # muvozanat: suv sathi chizig'i kubda qizil halqa (8,3% ustida)
    paper_set(); studio(key_az=-40)
    cube, hw, _, g, w = cube_in_glass(seed=6)
    a = A_CUBE * U; frac = RHO_I / RHO_W; red = mat("wl", RED, 0.4)
    ring = empty("wlring"); ring.parent = cube; ring.location = (0, 0, -a / 2 + a * frac)
    hs = a / 2 + 0.01; cs = [Vector((x, y, 0)) for x, y in ((-hs, -hs), (hs, -hs), (hs, hs), (-hs, hs))]
    for i in range(4): cyl(cs[i], cs[(i + 1) % 4], 0.012, red, v=8, parent=ring)
    keyvis(ring, 6)
    ANCH["above"] = ("icecube", Vector((0, 0, a / 2 + 0.2))); ANCH["below"] = ("icecube", Vector((0.0, 0, -0.1)))
    camera(Vector((0, 0, hw)), 4.6, 10, 200, 212, lens=60)

def lake(section=False, sinking=False):
    """Qishki ko'l: muz qatlami ustida qor, qirg'oq; section=True — kesim (suv, tub)."""
    snow = snow_mat(); im = ice_mat("lakeice", 0.15)
    if not section:
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=200, y_segments=200, size=18)
        for v in bm.verts:
            r = math.hypot(v.co.x / 1.2, v.co.y)
            v.co.z = (max(0, (r - 4.95)) * 0.45 + 0.3 * noise.noise(v.co * 0.5) * min(1, max(0, r - 4.95))) if r > 4.95 else -0.06
        new_obj("banks", bm, snow, smooth=True).location = (0, 0, -0.02)
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=4.8)
        for v in bm.verts: v.co.x *= 1.2
        lm = mat("lakeice_top", "5E8A94", 0.12); setp(P(lm), "Coat Weight", 1.0); add_bump(lm, 1.5, 0.15)
        o = new_obj("lakeice", bm, lm, smooth=True)  # ko'l muzi: qorong'i suv ustidagi tiniq muz (ko'kimtir-kulrang, yaltiroq)
        o.location.z = 0.02
        crm = mat("crk", "E8F0F2", 0.3); random.seed(2)
        for i in range(12):  # muzdagi oq yoriqlar
            p = Vector((random.uniform(-3, 3), random.uniform(-2.5, 2.5), 0.005)); d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)).normalized()
            for k in range(4):
                q = p + d * random.uniform(0.3, 0.7); cyl(p + Vector((0, 0, 0.02)), q + Vector((0, 0, 0.02)), 0.012, crm, "fx", v=5); d = (d + Vector((random.uniform(-.6, .6), random.uniform(-.6, .6), 0))).normalized(); p = q
        random.seed(5)
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=5.0)
        for v in bm.verts: v.co.x *= 1.2
        new_obj("deep", bm, mat("deep", "2E5E66", 0.4), "fx").location = (0, 0, -0.7)  # muz ostidagi qorong'i suv
        for i in range(14):  # qamishlar
            ang = random.uniform(0, 6.28); r = 4.9
            p = Vector((1.2 * r * math.cos(ang), r * math.sin(ang), 0))
            cyl(p, p + Vector((random.uniform(-0.1, 0.1), 0, random.uniform(0.8, 1.4))), 0.015, mat("reed", "8A7A5A", 0.8), v=6)
        return
    # ko'l kesimi: tuproq kosasi, suv, (faraz) cho'kayotgan muz parchalari
    prof = [(-6.5 + 13 * i / 64) for i in range(65)]
    zb = lambda x: -2.6 * max(0.0, 1 - (x / 5.2) ** 2) - 0.05
    def prism(top, bot, y0, y1, m, name):
        bm = bmesh.new(); vs = []
        for x in prof: vs.append((bm.verts.new((x, y0, bot(x))), bm.verts.new((x, y0, top(x))), bm.verts.new((x, y1, top(x))), bm.verts.new((x, y1, bot(x)))))
        for i in range(len(vs) - 1):
            for k in range(4):
                bm.faces.new((vs[i][k], vs[i + 1][k], vs[i + 1][(k + 1) % 4], vs[i][(k + 1) % 4]))
        bm.faces.new([v[k] for v, k in zip([vs[0]] * 4, (3, 2, 1, 0))]); bm.faces.new([vs[-1][k] for k in range(4)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return new_obj(name, bm, m, "obj", smooth=False)
    soil = stone_mat(); soilm = mat("soil", "7A6A55", 0.95); add_bump(soilm, 8, 0.4)
    prism(lambda x: zb(x), lambda x: -3.6, -0.9, 0.9, soilm, "soil")
    prism(lambda x: 0.0, lambda x: zb(x) + 0.01, -0.88, 0.88, water_mat("lakew", 0.30), "lakewater")
    for sx in (-1, 1):
        o = box((1.6, 1.9, 0.35), (sx * 6.0, 0, 0.12), snow, bevel=0.1)
    random.seed(8); pile = {}
    for i in range(18):
        x = random.uniform(-4.0, 4.0); w_ = random.uniform(0.45, 0.9)
        o = box((w_, 0.7, 0.26), (x, 0, -0.08), im, bevel=0.05); o["ease"] = 1
        bucket = round(x / 0.9); h = pile.get(bucket, 0); pile[bucket] = h + 1
        zf = zb(x) + 0.14 + 0.24 * h
        fs = random.randint(1, max(2, FR // 3))
        key(o, "location", 1, (x, 0, -0.08)); key(o, "location", fs, (x, 0, -0.08))
        key(o, "location", min(FR, fs + 34), (x, 0, zf)); key(o, "rotation_euler", min(FR, fs + 34), (0, random.uniform(-0.3, 0.3), 0))
    rise_bubbles(((-4, 4), (-0.3, 0.3), (-2.2, -0.5)), 20, 0.0, seed=3, ztop=-0.05)

def S20a():  # qishki ko'l (havodan), muz yuzada
    outdoor(0.95); studio(key_az=-140, sun=3.0); lake()
    ANCH["lake"] = Vector((0, 0, 0.2))
    camera(Vector((0, 0, 0)), 13.0, 38, -20, -6, lens=35)

def S20b():  # kesim: agar muz og'ir bo'lsa — tubga cho'kadi (savol belgisi AE'da)
    studio(key_az=-60, sun=3.6); lake(section=True, sinking=True)
    paper_set(z0=-3.6, cell=0.5, y_bend=2.0)
    ANCH["q"] = Vector((0, 0, 1.2))
    camera(Vector((0, 0, -1.3)), 10.5, 14, -4, 6, lens=40)

def S21():  # logo: shesterna + qizil nuqta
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

globals()[SHOT]()
finalize_interp()

# ---------- Freestyle: faqat "obj" kolleksiyasi (qog'oz fonda chiziq yo'q) ----------
vl = sc.view_layers[0]; vl.use_freestyle = True
fs = vl.freestyle_settings; fs.crease_angle = math.radians(130)
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("L")
ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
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
        sc.render.filepath = os.path.join(d, "f_"); bpy.ops.render.render(animation=True)
    else:
        frames = [FR // 2] if MODE == "still" else [1, FR // 2, FR]
        for f in frames:
            sc.frame_set(f); sc.render.filepath = os.path.join(OUT, "%s_%04d.png" % (SHOT, f))
            bpy.ops.render.render(write_still=True)
    print("DONE", SHOT, FR)
