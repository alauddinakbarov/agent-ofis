"""Nega shunday? pilot 01 v2 — barcha obyektlar 3D (Blender), qatlamlar alohida render, montaj After Effects'da.

Ishga tushirish (Blender ichida yoki bpy):
  sys.argv = ['x', SCENE, OUT_DIR, (opt) 'preview'|'anchors']
SCENE: S1 aysberg, S2 tarozi, S3 panjara, S4 suyuq-vs-muz, S5 stakan, S6 logo
Har sahna: kamera obyekt atrofida bir xil masofada, linear tezlikda aylanadi (har sahna boshqa burchak).
Qatlamlar (view layer): obj (obyekt + Freestyle), water (suv to'ldirish), glass (stakan chiziqlari) — AE'da kompozit.
anchors: AE yorliqlari uchun 3D nuqtalarning har kadrdagi ekran koordinatalari (JSON).
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, noise
from bpy_extras.object_utils import world_to_camera_view

SCENE = sys.argv[1] if len(sys.argv) > 1 else "S1"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/ns2"
MODE = sys.argv[3] if len(sys.argv) > 3 else "full"
os.makedirs(OUT, exist_ok=True)

FR = {"S1": 78, "S2": 78, "S3": 84, "S4": 78, "S5": 78, "S6": 39}[SCENE]
W, H = (1080, 1920)
if MODE == "preview":
    W, H = 540, 960

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

PAPER, GRAPH, GREY, GRID, RED = "FAF8F3", "2B2B2B", "5A5A5A", "D9D6CE", "C8102E"

# ---------------- sahna asosi ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
eng = None
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = e; eng = e; break
    except Exception:
        pass
if MODE == "preview" or eng is None or os.environ.get("NS_CYCLES"):
    sc.render.engine = "CYCLES"; sc.cycles.samples = 8; sc.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"; prefs.get_devices()
        for d in prefs.devices: d.use = True
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"
else:
    try:
        sc.eevee.taa_render_samples = 32
    except Exception:
        pass
print("ENGINE", sc.render.engine)
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, FR
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.render.use_freestyle = True
sc.render.line_thickness_mode = "ABSOLUTE"
LT = 2.6 if W >= 1000 else 1.4

world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (*srgb(PAPER), 1); bg.inputs[1].default_value = 0.85

sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 2.2; sun.angle = math.radians(8)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))

COLS = {}
def col(name):
    if name not in COLS:
        c = bpy.data.collections.new(name); sc.collection.children.link(c); COLS[name] = c
    return COLS[name]

def put(o, cname="obj"):
    for c in o.users_collection: c.objects.unlink(o)
    col(cname).objects.link(o)
    return o

def mat(name, hexc, rough=0.75, alpha=1.0, zsplit=None, under=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*srgb(hexc), 1)
    p.inputs["Roughness"].default_value = rough
    try: p.inputs["Specular IOR Level"].default_value = 0.15
    except Exception: pass
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    if zsplit is not None:  # suv ostidagi qism qizil tusda (dunyo Z < zsplit)
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        cmp_ = nt.nodes.new("ShaderNodeMath"); cmp_.operation = "LESS_THAN"; cmp_.inputs[1].default_value = zsplit
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs[2], cmp_.inputs[0])
        nt.links.new(cmp_.outputs[0], mix.inputs[0])
        mix.inputs[6].default_value = (*srgb(hexc), 1); mix.inputs[7].default_value = (*srgb(under), 1)
        nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m

def holdout_mat():
    m = bpy.data.materials.new("Hold"); m.use_nodes = True
    nt = m.node_tree; out = nt.nodes["Material Output"]
    h = nt.nodes.new("ShaderNodeHoldout"); nt.links.new(h.outputs[0], out.inputs[0])
    return m

def new_obj(name, bm, m, cname="obj", smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col(cname).objects.link(o)
    if m: me.materials.append(m)
    if smooth:
        for pg in me.polygons: pg.use_smooth = True
    return o

def sphere(loc, r, m, cname="obj", seg=20):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg * 2 // 3), radius=r)
    o = new_obj("sph", bm, m, cname, smooth=True); o.location = loc; return o

def cyl(p1, p2, r, m, cname="obj", v=12, parent=None):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r, depth=d.length)
    o = new_obj("cyl", bm, m, cname, smooth=True)
    o.location = (p1 + p2) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    if parent: o.parent = parent
    return o

def box(size, loc, m, cname="obj"):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = new_obj("box", bm, m, cname); o.location = loc; return o

def linear_all():
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not ad or not ad.action: continue
        act = ad.action
        fcs = list(getattr(act, "fcurves", []) or [])
        try:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags: fcs += list(cb.fcurves)
        except Exception:
            pass
        for fc in fcs:
            for k in fc.keyframe_points:
                if k.interpolation != "BEZIER" or ob.get("lin", 1):
                    k.interpolation = "LINEAR"

def camera(target, dist, elev_deg, az0, az1, lens=50, ortho=None):
    cd = bpy.data.cameras.new("Cam"); cd.lens = lens; cd.clip_end = 1000
    if ortho:  # teng hajmlar teng ko'rinsin (perspektiva buzmasin)
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    piv = bpy.data.objects.new("pivot", None); sc.collection.objects.link(piv); piv.location = target
    cam.parent = piv; e = math.radians(elev_deg)
    cam.location = (0, -dist * math.cos(e), dist * math.sin(e))
    cam.rotation_euler = (math.radians(90) - e, 0, 0)
    piv.rotation_euler = (0, 0, math.radians(az0)); piv.keyframe_insert("rotation_euler", frame=1)
    piv.rotation_euler = (0, 0, math.radians(az1)); piv.keyframe_insert("rotation_euler", frame=FR)
    return cam

ANCH = {}  # nom -> 3D nuqta (dunyo) yoki obyekt+lokal nuqta

# ---------------- S1: aysberg (90% suv ostida, USGS) ----------------
def scene_S1():
    random.seed(7)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    for v in bm.verts:
        p = v.co.copy()
        n = noise.fractal(p * 1.3 + Vector((3.1, 1.7, 0.4)), 0.6, 2.1, 4)
        ridge = 0.18 * abs(noise.noise(p * 2.7 + Vector((9, 2, 5))))
        s = Vector((1.25, 1.0, 1.55))
        v.co = Vector((p.x * s.x, p.y * s.y, p.z * s.z)) * (1 + 0.28 * n - ridge)
        if v.co.z > 0.9:  # yuqori qism: qirrali, uchli
            v.co.z = 0.9 + (v.co.z - 0.9) * 1.6
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # suv chizig'i: hajmning 10% tepada bo'lsin (USGS: ~90% suv ostida)
    def frac_above(dz):
        b2 = bm.copy()
        for v in b2.verts: v.co.z += dz
        geom = b2.verts[:] + b2.edges[:] + b2.faces[:]
        r = bmesh.ops.bisect_plane(b2, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
        bmesh.ops.holes_fill(b2, edges=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
        va = b2.calc_volume(); b2.free(); return va
    vtot = bm.calc_volume()
    lo, hi = -3.0, 3.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if frac_above(mid) / vtot > 0.10: hi = mid
        else: lo = mid
    dz = (lo + hi) / 2
    for v in bm.verts: v.co.z += dz
    print("S1 above fraction", round(frac_above(0) / vtot, 4))
    top_bm = bm.copy()
    ice = new_obj("iceberg", bm, mat("ice", PAPER, 0.8, zsplit=0.0, under="F2C9CF"), "obj")
    r = bmesh.ops.bisect_plane(top_bm, geom=top_bm.verts[:] + top_bm.edges[:] + top_bm.faces[:],
                               plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    wl = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    wl_pts = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in wl]
    bmesh.ops.holes_fill(top_bm, edges=wl)
    new_obj("ice_top_hold", top_bm, holdout_mat(), "water")
    redm = mat("wl", RED, 0.5)
    for a, b in wl_pts:
        cyl(a, b, 0.018, redm, "obj", v=6)
    # suv: "diorama" silindr (kesim) — alohida qatlam
    wm = mat("water", "BFC4C9", 0.2)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=2.3, radius2=2.3, depth=4.2)
    wat = new_obj("water", bm, wm, "water", smooth=True); wat.location = (0, 0, -2.1)
    # to'lqin: suv yuzi sekin chayqaladi (shkala bo'yicha kichik tebranish)
    for f, s in ((1, 1.0), (40, 1.004), (FR, 1.0)):
        wat.scale = (1, 1, s); wat.keyframe_insert("scale", frame=f)
    ice["lin"] = 0
    for f in range(1, FR + 1, 13):  # muz sekin tebranadi
        ice.location = (0, 0, 0.015 * math.sin(f / FR * 2 * math.pi)); ice.keyframe_insert("location", frame=f)
        ice.rotation_euler = (0.01 * math.sin(f / 20), 0, 0); ice.keyframe_insert("rotation_euler", frame=f)
    ANCH["top"] = Vector((0, 0, 0.6)); ANCH["under"] = Vector((0.3, 0, -1.4)); ANCH["wl"] = Vector((1.15, 0, 0))
    camera(Vector((0, 0, -0.75)), 10.5, 9, -20, 15, lens=50)

# ---------------- S2: tarozi (1 sm3 suv 0,9998 g vs 1 sm3 muz 0,9168 g) ----------------
def scene_S2():
    metal = mat("metal", GREY, 0.45); paper = mat("paper", PAPER, 0.8); dark = mat("dark", GRAPH, 0.6)
    red = mat("red", RED, 0.5)
    box((1.6, 1.0, 0.16), (0, 0, 0.09), paper)                    # asos
    cyl((0, 0, 0.18), (0, 0, 3.0), 0.07, metal)                     # ustun
    sphere((0, 0, 3.05), 0.12, red)                                  # o'q
    beam_piv = bpy.data.objects.new("beam", None); sc.collection.objects.link(beam_piv); beam_piv.location = (0, 0, 3.05)
    L = 1.15
    cyl((-L, 0, 3.05), (L, 0, 3.05), 0.05, dark, parent=None).parent = beam_piv
    for o in list(col("obj").objects)[-1:]:
        o.location = o.location - beam_piv.location
    pans = {}
    for side, sx in (("water", 1), ("ice", -1)):
        hp = bpy.data.objects.new("hang_" + side, None); sc.collection.objects.link(hp)
        hp.parent = beam_piv; hp.location = (sx * L, 0, 0)
        for ang in (0, 2.094, 4.189):
            a = Vector((0.38 * math.cos(ang), 0.38 * math.sin(ang), -1.5))
            c = cyl((0, 0, 0), a, 0.012, metal, parent=hp); c.location = c.location
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.44, radius2=0.37, depth=0.07)
        pan = new_obj("pan_" + side, bm, metal, smooth=True); pan.parent = hp; pan.location = (0, 0, -1.54)
        pans[side] = hp
    # suv kubi: shisha idishdagi 1 sm3 suv; muz kubi: 1 sm3
    wcube = box((0.5, 0.5, 0.5), (0, 0, -1.25), mat("wcube", "BFC4C9", 0.15)); wcube.parent = pans["water"]
    icube = box((0.5, 0.5, 0.5), (0, 0, -1.25), mat("icube", PAPER, 0.8)); icube.parent = pans["ice"]
    # og'irroq tomon (suv) pastga: tebranib to'xtaydi
    beam_piv["lin"] = 0
    for f, a in ((1, 0), (12, 7.5), (22, 4.0), (32, 6.2), (42, 5.2), (52, 5.6), (FR, 5.5)):
        beam_piv.rotation_euler = (0, math.radians(a), 0); beam_piv.keyframe_insert("rotation_euler", frame=f)
        for side, hp in pans.items():  # pallalar vertikal qoladi
            hp.rotation_euler = (0, -math.radians(a), 0); hp.keyframe_insert("rotation_euler", frame=f)
    for o in (beam_piv, *pans.values()):
        o["lin"] = 0
    ANCH["water"] = ("pan_water", Vector((0, 0, 0.35))); ANCH["ice"] = ("pan_ice", Vector((0, 0, 0.35)))
    camera(Vector((0, 0, 1.75)), 8.2, 12, -12, 12, lens=50)

# ---------------- S3: muz Ih panjarasi (ilmiy model) ----------------
def scene_S3():
    A, C = 4.52, 7.36; NX, NY, NZ = 6, 6, 2
    basis = [(1/3, 2/3, 0.0625), (2/3, 1/3, 0.5625), (1/3, 2/3, 0.4375), (2/3, 1/3, 0.9375)]
    a1 = Vector((A, 0, 0)); a2 = Vector((-A / 2, A * math.sqrt(3) / 2, 0)); a3 = Vector((0, 0, C))
    atoms = [((i + b[0]) / NX, (j + b[1]) / NY, (k + b[2]) / NZ) for i in range(NX) for j in range(NY) for k in range(NZ) for b in basis]
    cart = lambda f: a1 * (f[0] * NX) + a2 * (f[1] * NY) + a3 * (f[2] * NZ)
    mic = lambda df: tuple(d - round(d) for d in df)
    N = len(atoms); edges = []
    for i in range(N):
        for j in range(i + 1, N):
            df = mic(tuple(atoms[j][q] - atoms[i][q] for q in range(3)))
            d = cart(df).length
            if d < 3.0: edges.append((i, j, d))
    deg = [0] * N
    for i, j, _ in edges: deg[i] += 1; deg[j] += 1
    assert all(x == 4 for x in deg)
    adj = {i: [] for i in range(N)}
    for e, (i, j, _) in enumerate(edges): adj[i].append(e); adj[j].append(e)
    used = [False] * len(edges); orient = [None] * len(edges); stack = [0]; ptr = {i: 0 for i in range(N)}
    while stack:
        v = stack[-1]
        while ptr[v] < len(adj[v]) and used[adj[v][ptr[v]]]: ptr[v] += 1
        if ptr[v] == len(adj[v]): stack.pop(); continue
        e = adj[v][ptr[v]]; used[e] = True; i, j, _ = edges[e]; w = j if v == i else i
        orient[e] = (v, w); stack.append(w)
    out = [0] * N
    for o in orient: out[o[0]] += 1
    assert all(x == 2 for x in out)
    pos = [cart(a) for a in atoms]
    AX = cart((3 / NX, 3 / NY, 0)); AX.z = 0
    keep = [((p - AX).to_2d().length < 8.2) and (C * 0.3 < p.z < C * 1.2) for p in pos]
    ring = [k and (pos[i] - AX).to_2d().length < 2.9 and abs(pos[i].z - C) < 0.6 for i, k in enumerate(keep)]
    cen = Vector((AX.x, AX.y, C * 0.75))
    s = 0.25  # sahna masshtabi
    mO, mOn, mH, mB = mat("O", RED, 0.5), mat("On", "E9E5DC", 0.6), mat("H", PAPER, 0.6), mat("B", GREY, 0.7)
    for i, p in enumerate(pos):
        if keep[i]: sphere((p - cen) * s, 0.46 * s, mO if ring[i] else mOn, seg=18)
    for e, (i, j, d) in enumerate(edges):
        a_, b_ = orient[e]
        if not keep[a_]: continue
        pa, pb = pos[a_], pos[b_]
        if (pb - pa).length > 3.0:
            dd = mic(tuple(atoms[b_][q] - atoms[a_][q] for q in range(3))); pb = pa + cart(dd)
        u = (pb - pa).normalized(); pH = pa + u * 0.96
        sphere((pH - cen) * s, 0.22 * s, mH, seg=12); cyl((pa - cen) * s, (pH - cen) * s, 0.1 * s, mB, v=8)
        if keep[b_] and (pb - pos[b_]).length < 1e-3:
            hb = mO if (ring[a_] and ring[b_]) else mB
            for q in range(3):
                x0 = pH + (pb - pH) * (0.12 + q * 0.3); x1 = pH + (pb - pH) * (0.27 + q * 0.3)
                cyl((x0 - cen) * s, (x1 - cen) * s, 0.06 * s, hb, v=6)
    ringc = sum((pos[i] for i in range(N) if ring[i]), Vector()) / max(1, sum(ring))
    ANCH["ring"] = (ringc - cen) * s
    ANCH["O"] = (pos[[i for i in range(N) if keep[i] and not ring[i]][5]] - cen) * s
    print("S3 kept", sum(keep), "ring", sum(ring))
    camera(Vector((0, 0, 0)), 8.2, 62, 0, 60, lens=50)

# ---------------- S4: bir xil hajm: suyuq suv 46 ta vs muz 42 ta molekula ----------------
def water_molecule(c, rotq, mO, mH, mB, parent):
    e = bpy.data.objects.new("mol", None); col("obj").objects.link(e); e.parent = parent
    e.location = c; e.rotation_mode = "QUATERNION"; e.rotation_quaternion = rotq
    sphere((0, 0, 0), 0.105, mO, seg=14).parent = e
    half = math.radians(104.5 / 2)
    for sgn in (1, -1):
        h = Vector((0.17 * math.sin(sgn * half), 0, 0.17 * math.cos(half)))
        sphere(h, 0.062, mH, seg=10).parent = e
        cyl((0, 0, 0), h, 0.024, mB, v=6).parent = e
    return e

def scene_S4():
    random.seed(4)
    from mathutils import Quaternion
    mO, mOi, mH, mB, mE = mat("O", "E9E5DC", 0.6), mat("Oi", RED, 0.5), mat("H", PAPER, 0.6), mat("B", GREY, 0.7), mat("E", GRAPH, 0.6)
    S = 1.6  # kub tomoni
    for side, cz in (("liq", 1.15), ("ice", -1.15)):
        root = bpy.data.objects.new(side, None); col("obj").objects.link(root); root.location = (0, 0, cz)
        hs = S / 2
        corners = [Vector((x, y, z)) for x in (-hs, hs) for y in (-hs, hs) for z in (-hs, hs)]
        for i, a in enumerate(corners):
            for b in corners[i + 1:]:
                if (a - b).length - S < 1e-6 and abs((a - b).length - S) < 1e-6:
                    cyl(a, b, 0.012, mE, v=6).parent = root
        if side == "liq":
            pts = []
            while len(pts) < 46:
                p = Vector([random.uniform(-hs + 0.2, hs - 0.2) for _ in range(3)])
                if all((p - q).length > 0.36 for q in pts): pts.append(p)
            for p in pts:
                q0 = Quaternion(Vector([random.uniform(-1, 1) for _ in range(3)]).normalized(), random.uniform(0, 6.28))
                m = water_molecule(p, q0, mO, mH, mB, root); m["lin"] = 0
                for f in range(1, FR + 1, 8):  # issiqlik harakati: molekulalar tartibsiz siljiydi
                    m.location = p + Vector([random.uniform(-0.06, 0.06) for _ in range(3)])
                    m.rotation_quaternion = q0 @ Quaternion(Vector([random.uniform(-1, 1) for _ in range(3)]).normalized(), random.uniform(-0.5, 0.5))
                    m.keyframe_insert("location", frame=f); m.keyframe_insert("rotation_quaternion", frame=f)
        else:
            b = 0.29; sites = []
            for i in range(-6, 7):
                for j in range(-6, 7):
                    base = Vector((i * b * math.sqrt(3) + (j % 2) * b * math.sqrt(3) / 2, j * 1.5 * b, 0))
                    sites.append(base); sites.append(base + Vector((0, b, 0)))
            sites = sorted(sites, key=lambda p: p.length)[:21]
            pts = []
            for k, zz in enumerate((-0.33, 0.33)):
                for p in sites:
                    pts.append(Vector((p.x, p.y, zz + (0.06 if (round(p.y / (0.5 * b)) % 2) else -0.06))))
            for p in pts:
                nb = sorted([q for q in pts if q is not p], key=lambda q: (q - p).length)[:2]
                d1 = (nb[0] - p).normalized(); d2 = (nb[1] - p).normalized()
                z = (d1 + d2).normalized(); x = (d1 - d2).normalized(); y = z.cross(x)
                rq = Matrix((x, y, z)).transposed().to_quaternion()
                water_molecule(p, rq, mOi, mH, mB, root)
            for i, p in enumerate(pts):
                for q in pts[i + 1:]:
                    if (q - p).length < b * 1.15:
                        for t in range(3):
                            a_ = p + (q - p) * (0.2 + t * 0.22); b_ = p + (q - p) * (0.31 + t * 0.22)
                            cyl(a_, b_, 0.012, mB, v=5).parent = root
            print("S4 ice molecules", len(pts))
    ANCH["liq"] = Vector((0.8, 0, 1.8)); ANCH["ice"] = Vector((0.8, 0, -0.2))
    camera(Vector((0, 0, 0)), 9.0, 30, 14, -10, lens=50, ortho=5.4)

# ---------------- S5: stakandagi muz kubi (0,9168/0,9998 = 0,917 suv ostida) ----------------
def scene_S5():
    frac = 0.9168 / 0.9998
    Rg, Hg = 1.0, 2.6; hw = 1.75; a = 0.9
    glass = mat("glass", "E9EDF0", 0.1, alpha=0.08)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=Rg * 0.92, radius2=Rg, depth=Hg)
    bm2 = bmesh.new()
    g = new_obj("glass", bm, glass, "glass", smooth=True); g.location = (0, 0, Hg / 2)
    bmesh.ops.create_cone(bm2, cap_ends=True, segments=96, radius1=Rg * 0.92, radius2=Rg * 0.92, depth=0.12)
    gb = new_obj("glass_base", bm2, glass, "glass", smooth=True); gb.location = (0, 0, 0.06)
    wm = mat("water", "BFC4C9", 0.2)
    bm = bmesh.new(); rw = Rg * (0.92 + 0.08 * hw / Hg) - 0.03
    bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=Rg * 0.92 - 0.03, radius2=rw, depth=hw - 0.12)
    wat = new_obj("water", bm, wm, "water", smooth=True); wat.location = (0, 0, 0.12 + (hw - 0.12) / 2)
    cm = mat("cube", PAPER, 0.8, zsplit=hw, under="F2C9CF")
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=a)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.06, segments=3, affect="EDGES")
    cube = new_obj("cube", bm, cm, "obj"); cube["lin"] = 0
    z0 = hw - a * frac + a / 2  # 91,7% suv ostida
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=a)
    hold = new_obj("cube_hold", bm, holdout_mat(), "water"); hold.parent = cube
    for f in range(1, FR + 1, 6):
        t = f / FR * 2 * math.pi
        cube.location = (0.08 * math.sin(t), 0, z0 + 0.012 * math.sin(3 * t))
        cube.rotation_euler = (0.03 * math.sin(2 * t), 0.02 * math.cos(2 * t), 0.4 + 0.1 * t)
        cube.keyframe_insert("location", frame=f); cube.keyframe_insert("rotation_euler", frame=f)
    redm = mat("wl", RED, 0.5)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=96, radius=rw)
    ANCH["top"] = ("cube", Vector((0, 0, a / 2))); ANCH["under"] = ("cube", Vector((0, 0, -a / 4))); ANCH["glass"] = Vector((Rg, 0, Hg * 0.9))
    camera(Vector((0, 0, 1.35)), 7.6, 20, 0, 40, lens=50)

# ---------------- S6: logo (shesterna + qizil nuqta) ----------------
def scene_S6():
    teeth = 12; r0, r1 = 0.9, 1.15
    bm = bmesh.new(); vs = []
    for i in range(teeth * 4):
        ang = i / (teeth * 4) * 2 * math.pi; r = r1 if (i % 4) in (1, 2) else r0
        vs.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), 0)))
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z += 0.3
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    gear = new_obj("gear", bm, mat("g", GRAPH, 0.6)); gear.rotation_euler = (math.radians(90), 0, 0)
    gear["lin"] = 1
    for fr, a in ((1, 0), (FR, 25)):
        gear.rotation_euler = (math.radians(90), math.radians(a), 0); gear.keyframe_insert("rotation_euler", frame=fr)
    sphere((0, -0.35, 0), 0.42, mat("dot", RED, 0.45), seg=32)
    camera(Vector((0, 0, 0)), 9.0, 4, -8, 8, lens=50)

{"S1": scene_S1, "S2": scene_S2, "S3": scene_S3, "S4": scene_S4, "S5": scene_S5, "S6": scene_S6}[SCENE]()
linear_all()

# ---------------- view layer'lar ----------------
vl0 = sc.view_layers[0]; vl0.name = "obj"
layers = ["obj"] + [n for n in ("water", "glass") if n in COLS]
for n in layers[1:]:
    sc.view_layers.new(n)
for vl in sc.view_layers:
    for lc in vl.layer_collection.children:
        lc.exclude = (lc.name != vl.name)
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("L")
    ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("LS_" + vl.name)
    ls.linestyle.color = srgb(GRAPH) if vl.name != "water" else srgb(GREY)
    ls.linestyle.thickness = LT if vl.name == "obj" else LT * 0.7
    fs.crease_angle = math.radians(120)

# ---------------- yorliq nuqtalari (AE uchun) ----------------
def anchors():
    res = {}
    for f in range(1, FR + 1):
        sc.frame_set(f)
        for k, v in ANCH.items():
            if isinstance(v, tuple):
                ob = bpy.data.objects[v[0]]; p = ob.matrix_world @ v[1]
            else:
                p = v
            c = world_to_camera_view(sc, sc.camera, p)
            res.setdefault(k, []).append([round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)])
    json.dump(res, open(os.path.join(OUT, SCENE + "_anchors.json"), "w"))
    print("ANCHORS", {k: v[0] for k, v in res.items()})

anchors()
if MODE == "anchors":
    sys.exit(0) if not bpy.app.background else None
else:
    frames = [1, FR // 2, FR] if MODE == "preview" else None
    for vl in sc.view_layers:
        for o in sc.view_layers: o.use = (o == vl)
        if frames:
            for f in frames:
                sc.frame_set(f); sc.render.filepath = os.path.join(OUT, "%s_%s_%04d.png" % (SCENE, vl.name, f))
                bpy.ops.render.render(write_still=True)
        else:
            d = os.path.join(OUT, SCENE, vl.name); os.makedirs(d, exist_ok=True)
            sc.render.filepath = os.path.join(d, "f_")
            bpy.ops.render.render(animation=True)
    print("DONE", SCENE, layers)
