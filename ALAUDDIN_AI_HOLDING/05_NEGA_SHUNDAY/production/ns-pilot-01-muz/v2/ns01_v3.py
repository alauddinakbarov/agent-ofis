"""Nega shunday? pilot 01 v2 (boyitilgan) — 10 kadr, hammasi 3D (Blender). Montaj After Effects'da.

Ishga tushirish: sys.argv = ['x', SHOT, OUT_DIR, 'full'|'preview'|'anchors']
SHOT: K1..K10. Har kadr ~1,8 s (54 kadr), K10 1 s.
Qatlamlar: line (faqat Freestyle kontur), fill (rang), shade (oq diffuz -> AE'da shtrix soya),
           water (suv/dengiz), glass (stakan), fx (qor, oldingi pufakchalar).
Kamera qoidasi: obyektdan bir xil masofada, linear aylanish; yaqinlik masshtab sakrashi va fokus (DOF) bilan.
Fakt: aysberg hajmining 10% suv ustida (USGS ~90% ostida); kub 0,9168/0,9998 = 91,7% botadi (Arximed);
      muz Ih O...O ~2,76 A (model); bir xil hajmda 46 vs 42 molekula (zichlik nisbati 1,09).
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Quaternion, noise
from bpy_extras.object_utils import world_to_camera_view

SHOT = sys.argv[1] if len(sys.argv) > 1 else "K1"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/ns3"
MODE = sys.argv[3] if len(sys.argv) > 3 else "full"
os.makedirs(OUT, exist_ok=True)
FR = 30 if SHOT == "K10" else 54
W, H = (540, 960) if MODE == "preview" else (1080, 1920)

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
PAPER, GRAPH, GREY, RED = "FAF8F3", "2B2B2B", "5A5A5A", "C8102E"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
try:
    sc.render.engine = "BLENDER_EEVEE"
except Exception:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
if MODE == "preview" or os.environ.get("NS_CYCLES"):
    sc.render.engine = "CYCLES"; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
else:
    try: sc.eevee.taa_render_samples = 32
    except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = True
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, FR
NFR = int(os.environ.get("NS_FR", FR))  # diktor uzunligiga moslash: animatsiya vaqt bo'yicha cho'ziladi (time remap)
if NFR != FR:
    sc.render.frame_map_old, sc.render.frame_map_new = FR, NFR; sc.frame_end = NFR
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.render.use_freestyle = True; sc.render.line_thickness_mode = "ABSOLUTE"
LT = 2.6 if W >= 1000 else 1.4

world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*srgb(PAPER), 1); bg.inputs[1].default_value = 0.8
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 2.6; sun.angle = math.radians(6)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(48), math.radians(12), math.radians(-35))

COLS = {}
def col(name):
    if name not in COLS:
        c = bpy.data.collections.new(name); sc.collection.children.link(c); COLS[name] = c
    return COLS[name]

def mat(name, hexc, rough=0.75, zsplit=None, under=None, emis=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*srgb(hexc), 1); p.inputs["Roughness"].default_value = rough
    try: p.inputs["Specular IOR Level"].default_value = 0.12
    except Exception: pass
    if emis:
        p.inputs["Emission Color"].default_value = (*srgb(hexc), 1); p.inputs["Emission Strength"].default_value = emis
    if zsplit is not None:
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = zsplit
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs[2], lt.inputs[0])
        nt.links.new(lt.outputs[0], mix.inputs[0])
        mix.inputs[6].default_value = (*srgb(hexc), 1); mix.inputs[7].default_value = (*srgb(under), 1)
        nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m

def holdout_mat():
    m = bpy.data.materials.new("Hold"); m.use_nodes = True; nt = m.node_tree
    h = nt.nodes.new("ShaderNodeHoldout"); nt.links.new(h.outputs[0], nt.nodes["Material Output"].inputs[0]); return m

def new_obj(name, bm, m, cname="obj", smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col(cname).objects.link(o)
    if m: me.materials.append(m)
    if smooth:
        for pg in me.polygons: pg.use_smooth = True
    return o

def sphere(loc, r, m, cname="obj", seg=16, parent=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg * 2 // 3), radius=r)
    o = new_obj("sph", bm, m, cname, smooth=True); o.location = loc
    if parent: o.parent = parent
    return o

def cyl(p1, p2, r, m, cname="obj", v=10, parent=None):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r, depth=max(d.length, 1e-4))
    o = new_obj("cyl", bm, m, cname, smooth=True)
    o.location = (p1 + p2) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    if parent: o.parent = parent
    return o

def box(size, loc, m, cname="obj", bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=3, affect="EDGES")
    o = new_obj("box", bm, m, cname); o.location = loc; return o

def key(o, path, f, val):
    setattr(o, path, val); o.keyframe_insert(path, frame=f)

def fcurves_of(ob):
    ad = ob.animation_data
    if not ad or not ad.action: return []
    act = ad.action; fcs = list(getattr(act, "fcurves", []) or [])
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: fcs += list(cb.fcurves)
    except Exception: pass
    return fcs

def finalize_interp():
    for ob in list(bpy.data.objects) + [d for d in bpy.data.cameras]:
        for fc in fcurves_of(ob):
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER" if ob.get("ease") else "LINEAR"

PIV = None
def camera(target, dist, elev, az0, az1, lens=50, ortho=None, dof=None, dist1=None):
    global PIV
    cd = bpy.data.cameras.new("Cam"); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 2000
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    piv = bpy.data.objects.new("pivot", None); sc.collection.objects.link(piv); piv.location = target
    cam.parent = piv; e = math.radians(elev)
    cam.location = (0, -dist * math.cos(e), dist * math.sin(e)); cam.rotation_euler = (math.radians(90) - e, 0, 0)
    if dist1:  # sekin dolly-in (egasi ruxsati, 15-dek): masofa bir tekis kamayadi
        cam.keyframe_insert("location", frame=1); cam.location = (0, -dist1 * math.cos(e), dist1 * math.sin(e)); cam.keyframe_insert("location", frame=FR)
    key(piv, "rotation_euler", 1, (0, 0, math.radians(az0))); key(piv, "rotation_euler", FR, (0, 0, math.radians(az1)))
    if dof:  # rack focus: fokus masofasi o'zgaradi, kamera joyida
        cd.dof.use_dof = True; cd.dof.aperture_fstop = dof[0]
        for f, d in dof[1]:
            cd.dof.focus_distance = d; cd.dof.keyframe_insert("focus_distance", frame=f)
    PIV = piv
    return cam

ANCH = {}

# ---------- umumiy obyektlar ----------
def iceberg(scale=1.0):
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
        if above(mid) / vt > 0.10: hi = mid
        else: lo = mid
    for v in bm.verts: v.co.z += (lo + hi) / 2
    print("iceberg above fraction", round(above(0) / vt, 4))
    top = bm.copy()
    ice = new_obj("iceberg", bm, mat("ice", PAPER, 0.8, zsplit=0.0, under="F2C9CF"))
    r = bmesh.ops.bisect_plane(top, geom=top.verts[:] + top.edges[:] + top.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    wl = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    pts = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in wl]
    bmesh.ops.holes_fill(top, edges=wl)
    hold = new_obj("ice_top_hold", top, holdout_mat(), "water")
    redm = mat("wl", RED, 0.5)
    for a, b in pts: cyl(a, b, 0.02 * scale, redm, v=6)
    return ice, hold

def sea(size, res, amp, cname="water", hexc="BFC4C9"):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2)
    o = new_obj("sea", bm, mat("sea", hexc, 0.3), cname)
    tex = bpy.data.textures.new("waves", "CLOUDS"); tex.noise_scale = 1.6
    md = o.modifiers.new("disp", "DISPLACE"); md.texture = tex; md.strength = amp; md.mid_level = 0.5
    em = bpy.data.objects.new("wave_drift", None); sc.collection.objects.link(em)
    md.texture_coords = "OBJECT"; md.texture_coords_object = em
    key(em, "location", 1, (0, 0, 0)); key(em, "location", FR, (0.6, 0.35, 0))
    return o

def floes(n, rmin, rmax, seed=3):
    random.seed(seed); m = mat("floe", PAPER, 0.8, zsplit=0.0, under="F2C9CF")
    for i in range(n):
        ang = random.uniform(0, 6.28); d = random.uniform(3.0, 9.0)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        r = random.uniform(rmin, rmax)
        for v in bm.verts:
            v.co = Vector((v.co.x * r * 1.6, v.co.y * r * 1.2, v.co.z * r * 0.55)) * (1 + 0.3 * noise.noise(v.co * 2 + Vector((i, 0, 0))))
        o = new_obj("floe", bm, m); o.location = (d * math.cos(ang), abs(d * math.sin(ang)) - 1.0, -0.05 * r)
        o.rotation_euler = (0, 0, random.uniform(0, 6.28))

def snow(n, near_parent, seed=5):
    random.seed(seed); m = mat("snow", PAPER, 0.6)
    for i in range(n):
        p = Vector((random.uniform(-2.5, 2.5), random.uniform(-6.5, -3.0), random.uniform(-1.5, 4.0)))
        s = sphere(p, random.uniform(0.02, 0.05), m, "fx", seg=8, parent=None)
        key(s, "location", 1, p); key(s, "location", FR, p + Vector((0.3, 0, -1.1)))

def water_molecule(c, rotq, mO, mH, mB, parent, cname="obj"):
    e = bpy.data.objects.new("mol", None); col(cname).objects.link(e); e.parent = parent
    e.location = c; e.rotation_mode = "QUATERNION"; e.rotation_quaternion = rotq
    sphere((0, 0, 0), 0.105, mO, cname, seg=14, parent=e)
    half = math.radians(104.5 / 2)
    for sgn in (1, -1):
        h = Vector((0.17 * math.sin(sgn * half), 0, 0.17 * math.cos(half)))
        sphere(h, 0.062, mH, cname, seg=10, parent=e); cyl((0, 0, 0), h, 0.024, mB, cname, v=6, parent=e)
    return e

def glass_with_cube(a=0.9, ripple=True):
    frac = 0.9168 / 0.9998; Rg, Hg, hw = 1.0, 2.6, 1.75
    gm = mat("glass", "E9EDF0", 0.1)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=Rg * 0.92, radius2=Rg, depth=Hg)
    g = new_obj("glass", bm, gm, "glass", smooth=True); g.location = (0, 0, Hg / 2)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=Rg * 0.92, radius2=Rg * 0.92, depth=0.12)
    new_obj("glass_base", bm, gm, "glass", smooth=True).location = (0, 0, 0.06)
    rw = Rg * (0.92 + 0.08 * hw / Hg) - 0.03
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=Rg * 0.92 - 0.03, radius2=rw, depth=hw - 0.12)
    new_obj("water", bm, mat("water", "BFC4C9", 0.2), "water", smooth=True).location = (0, 0, 0.12 + (hw - 0.12) / 2)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=a); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.06, segments=3, affect="EDGES")
    cube = new_obj("cube", bm, mat("cube", PAPER, 0.8, zsplit=hw, under="F2C9CF")); cube["ease"] = 1
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=a * 0.995)
    hold = new_obj("cube_hold", bm, holdout_mat(), "water"); hold.parent = cube
    z0 = hw - a * frac + a / 2
    for f in range(1, FR + 1, 6):
        t = f / FR * 2 * math.pi
        key(cube, "location", f, (0.06 * math.sin(t), 0, z0 + 0.012 * math.sin(3 * t)))
        key(cube, "rotation_euler", f, (0.03 * math.sin(2 * t), 0.02 * math.cos(2 * t), 0.4 + 0.12 * t))
    if ripple:  # suv yuzida doira to'lqinlar
        rm = mat("ripple", GREY, 0.5)
        for k, f0 in enumerate((1, 22)):
            ring = bpy.data.objects.new("ripple%d" % k, None); col("water").objects.link(ring); ring.location = (0, 0, hw + 0.005)
            pts = [Vector((math.cos(t / 48 * 6.283), math.sin(t / 48 * 6.283), 0)) for t in range(49)]
            for t in range(48): cyl(pts[t], pts[t + 1], 0.012, rm, "water", v=5, parent=ring)
            key(ring, "scale", 1, (0.6, 0.6, 1)); key(ring, "scale", f0, (0.6, 0.6, 1)); key(ring, "scale", min(FR, f0 + 32), (rw * 0.97, rw * 0.97, 1))
    return cube, hw, a, frac

# ---------- kadrlar ----------
def K1():
    ice, hold = iceberg(1.0); sea(60, 220, 0.16); floes(9, 0.15, 0.4); snow(70, None)
    ANCH["pct"] = Vector((0, 0, 0.7))
    camera(Vector((0, 0, 0.1)), 12.5, 3, -25, -10, lens=40, dist1=10.8)

def K2():
    ice, hold = iceberg(1.0)
    random.seed(11); bm_ = mat("bub", PAPER, 0.3)
    for i in range(40):  # muz ostidan ko'tariladigan pufakchalar
        p = Vector((random.uniform(-1.3, 1.3), random.uniform(-1.0, 1.0), random.uniform(-2.6, -0.4)))
        s = sphere(p, random.uniform(0.02, 0.06), bm_, seg=10)
        key(s, "location", 1, p); key(s, "location", FR, p + Vector((0, 0, random.uniform(0.4, 0.9))))
    cam = camera(Vector((0, 0, 0.0)), 9.0, 0, 10, 28, lens=32, dof=(2.2, [(1, 3.2), (14, 3.2), (34, 9.0), (FR, 9.0)]))
    cam.data["ease"] = 1
    # kameraga bog'langan "akvarium" suv bloki: old yuzi doim kamera tomonda
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * 30, v.co.y * 30 + 11.5, v.co.z * 8 - 4.0))
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and e.verts[0].co.z > -0.1], cuts=120)
    wb = new_obj("waterblock", bm, mat("water", "BFC4C9", 0.25), "water"); wb.parent = PIV
    tex = bpy.data.textures.new("w2", "CLOUDS"); tex.noise_scale = 0.8
    md = wb.modifiers.new("d", "DISPLACE"); md.texture = tex; md.strength = 0.08; md.direction = "Z"
    near = mat("bubnear", PAPER, 0.3)
    for i in range(10):  # kameraga yaqin pufakchalar (fokus avval shularda)
        p = Vector((random.uniform(-0.6, 0.6), random.uniform(-6.2, -5.4), random.uniform(-1.4, -0.3)))
        s = sphere(p, random.uniform(0.03, 0.07), near, "fx", seg=10); s.parent = PIV
        key(s, "location", 1, p); key(s, "location", FR, p + Vector((0, 0, 0.5)))
    ANCH["under"] = Vector((0.3, 0, -1.4)); ANCH["top"] = Vector((0, 0, 0.6))

def K3():
    glass_with_cube()
    ANCH["under"] = ("cube", Vector((0, 0, -0.2))); ANCH["top"] = ("cube", Vector((0, 0, 0.45)))
    camera(Vector((0, 0, 1.75)), 7.6, 25, 15, 45, lens=50, dist1=6.9)

def K4():
    metal = mat("metal", GREY, 0.45); paper = mat("paper", PAPER, 0.8); dark = mat("dark", GRAPH, 0.6); red = mat("red", RED, 0.5)
    box((1.6, 1.0, 0.16), (0, 0, 0.08), paper)
    cyl((0, 0, 0.16), (0, 0, 3.0), 0.07, metal); sphere((0, 0, 3.05), 0.12, red)
    beam = bpy.data.objects.new("beam", None); sc.collection.objects.link(beam); beam.location = (0, 0, 3.05); beam["ease"] = 1
    L = 1.15; cyl((-L, 0, 0), (L, 0, 0), 0.05, dark, parent=beam)
    pans = {}
    for side, sx in (("water", 1), ("ice", -1)):
        hp = bpy.data.objects.new("hang_" + side, None); sc.collection.objects.link(hp); hp.parent = beam; hp.location = (sx * L, 0, 0); hp["ease"] = 1
        for ang in (0, 2.094, 4.189):
            cyl((0, 0, 0), (0.38 * math.cos(ang), 0.38 * math.sin(ang), -1.5), 0.012, metal, parent=hp)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.44, radius2=0.37, depth=0.07)
        pan = new_obj("pan_" + side, bm, metal, smooth=True); pan.parent = hp; pan.location = (0, 0, -1.54)
        pans[side] = hp
    box((0.5, 0.5, 0.5), (0, 0, -1.25), mat("wcube", "BFC4C9", 0.15)).parent = pans["water"]
    box((0.5, 0.5, 0.5), (0, 0, -1.25), mat("icube", PAPER, 0.8), bevel=0.03).parent = pans["ice"]
    # speed ramp: tez tushadi, keyin sekin harakatda to'xtaydi
    for f, a in ((1, 0), (6, 9.5), (14, 4.2), (26, 6.3), (40, 5.3), (FR, 5.6)):
        key(beam, "rotation_euler", f, (0, math.radians(a), 0))
        for hp in pans.values(): key(hp, "rotation_euler", f, (0, -math.radians(a), 0))
    ANCH["water"] = ("pan_water", Vector((0, 0, 0.35))); ANCH["ice"] = ("pan_ice", Vector((0, 0, 0.35)))
    camera(Vector((0, 0, 1.75)), 8.2, 5, 18, -6, lens=50)

def K5():
    paper = mat("paper", PAPER, 0.8)
    box((3.4, 1.6, 0.12), (0, 0, -0.06), paper, bevel=0.02)
    s = 0.9
    wc = box((s, s, s), (-0.9, 0, s / 2), mat("wcube", "BFC4C9", 0.15))
    gm = mat("edge", GRAPH, 0.6); hs = s / 2 + 0.01
    corners = [Vector((x, y, z)) for x in (-hs, hs) for y in (-hs, hs) for z in (-hs, hs)]
    for i, a in enumerate(corners):
        for b in corners[i + 1:]:
            if abs((a - b).length - 2 * hs) < 1e-6: cyl(a + Vector((-0.9, 0, s / 2)), b + Vector((-0.9, 0, s / 2)), 0.008, gm, v=5)
    box((s, s, s), (0.9, 0, s / 2), mat("icube", PAPER, 0.8), bevel=0.05)
    ANCH["water"] = Vector((-0.9, 0, s + 0.05)); ANCH["ice"] = Vector((0.9, 0, s + 0.05))
    camera(Vector((0, 0, 0.45)), 8.8, 16, -10, 8, lens=50)

def K6():
    random.seed(21)
    a = 3.0
    cube = box((a, a, a), (0, 0, -a / 2), mat("cube", PAPER, 0.85), bevel=0.12)
    fm = mat("frost", PAPER, 0.5); red = mat("frostr", RED, 0.5)
    corner = Vector((a / 2, -a / 2, 0))
    for i in range(110):  # qirov: olti burchakli yupqa plastinkalar (muz kristallari geksagonal)
        u, v = random.uniform(0.05, 1.1), random.uniform(0.05, 1.1)
        face = random.random()
        if face < 0.6: p = corner + Vector((-u, v, 0.005))
        elif face < 0.8: p = corner + Vector((0.005, v, -u))
        else: p = corner + Vector((-u, -0.005, -v))
        r = random.uniform(0.025, 0.06)
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=6, radius=r)
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=r * 0.15) if hasattr(bmesh.ops, "solidify") else None
        o = new_obj("frost", bm, red if i % 23 == 0 else fm); o.location = p
        o.rotation_euler = (random.uniform(-1.2, 1.2), random.uniform(-1.2, 1.2), random.uniform(0, 6.28))
    ANCH["corner"] = corner + Vector((0, 0, 0)); ANCH["bar0"] = corner + Vector((-0.6, 0.6, 0)); ANCH["bar1"] = corner + Vector((-0.5, 0.6, 0))
    camera(corner + Vector((-0.2, 0.2, -0.2)), 4.6, 30, 20, 36, lens=60, dof=(2.2, [(1, 4.5), (16, 4.5), (36, 5.0), (FR, 4.7)]), dist1=4.2)
    sc.camera.data["ease"] = 1

def K7():
    A, C = 4.52, 7.36; NX, NY, NZ = 6, 6, 2
    basis = [(1/3, 2/3, 0.0625), (2/3, 1/3, 0.5625), (1/3, 2/3, 0.4375), (2/3, 1/3, 0.9375)]
    a1 = Vector((A, 0, 0)); a2 = Vector((-A / 2, A * math.sqrt(3) / 2, 0)); a3 = Vector((0, 0, C))
    atoms = [((i + b[0]) / NX, (j + b[1]) / NY, (k + b[2]) / NZ) for i in range(NX) for j in range(NY) for k in range(NZ) for b in basis]
    cart = lambda f: a1 * (f[0] * NX) + a2 * (f[1] * NY) + a3 * (f[2] * NZ)
    mic = lambda df: tuple(d - round(d) for d in df)
    N = len(atoms); edges = []
    for i in range(N):
        for j in range(i + 1, N):
            d = cart(mic(tuple(atoms[j][q] - atoms[i][q] for q in range(3)))).length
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
    assert all(sum(1 for o in orient if o[0] == n) == 2 for n in range(N))
    pos = [cart(a) for a in atoms]
    AX = cart((3 / NX, 3 / NY, 0)); AX.z = 0
    keep = [((p - AX).to_2d().length < 8.6) and (C * 0.3 < p.z < C * 1.2) for p in pos]
    cen = Vector((AX.x, AX.y, C * 0.75)); s = 0.25
    # olti burchakli halqalar: kanal o'qlari (AX + panjara vektorlari) atrofidagi yuqori bilayer atomlari
    centers = sorted([AX + a1 * i + a2 * j for i in range(-2, 3) for j in range(-2, 3)], key=lambda c: (c - AX).length)
    ring_of = {}
    for ri, cc in enumerate(centers):
        mem = [i for i in range(N) if keep[i] and (pos[i] - cc).to_2d().length < 2.9 and abs(pos[i].z - C) < 0.6]
        if len(mem) == 6:
            for i in mem: ring_of.setdefault(i, ri)
    rings = sorted(set(ring_of.values()))
    print("K7 kept", sum(keep), "rings", len(rings))
    mOn, mH, mB = mat("On", "E9E5DC", 0.6), mat("H", PAPER, 0.6), mat("B", GREY, 0.7)
    rmats = {}
    for k, ri in enumerate(rings):  # halqalar birin-ketin qizil yonadi
        m = mat("ring%d" % ri, "E9E5DC", 0.55); p = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        f_on = 6 + k * 6
        p.default_value = (*srgb("E9E5DC"), 1); p.keyframe_insert("default_value", frame=1); p.keyframe_insert("default_value", frame=f_on)
        p.default_value = (*srgb(RED), 1); p.keyframe_insert("default_value", frame=f_on + 3)
        rmats[ri] = m
    for i, p in enumerate(pos):
        if keep[i]: sphere((p - cen) * s, 0.46 * s, rmats.get(ring_of.get(i), mOn), seg=16)
    hb_list = []
    for e, (i, j, d) in enumerate(edges):
        a_, b_ = orient[e]
        if not keep[a_]: continue
        pa, pb = pos[a_], pos[b_]
        if (pb - pa).length > 3.0: pb = pa + cart(mic(tuple(atoms[b_][q] - atoms[a_][q] for q in range(3))))
        u = (pb - pa).normalized(); pH = pa + u * 0.96
        sphere((pH - cen) * s, 0.22 * s, mH, seg=10); cyl((pa - cen) * s, (pH - cen) * s, 0.1 * s, mB, v=8)
        if keep[b_] and (pb - pos[b_]).length < 1e-3:
            for q in range(3):
                x0 = pH + (pb - pH) * (0.12 + q * 0.3); x1 = pH + (pb - pH) * (0.27 + q * 0.3)
                hb_list.append(cyl((x0 - cen) * s, (x1 - cen) * s, 0.06 * s, mB, v=6))
    hb_list.sort(key=lambda o: o.location.length)
    for k, o in enumerate(hb_list):  # vodorod bog'lari markazdan chetga "chizilib" chiqadi
        f = 1 + int(30 * k / len(hb_list)); sc0 = o.scale.copy()
        key(o, "scale", 1, (0, 0, 0)) if f > 1 else None; key(o, "scale", f, (0, 0, 0)); key(o, "scale", f + 4, sc0)
    r0 = [i for i in range(N) if ring_of.get(i) == rings[0]]
    nb = sorted(r0[1:], key=lambda i: (pos[i] - pos[r0[0]]).length)[0]
    ANCH["ring"] = (sum((pos[i] for i in r0), Vector()) / 6 - cen) * s
    ANCH["bar0"] = (pos[r0[0]] - cen) * s; ANCH["bar1"] = (pos[nb] - cen) * s
    print("K7 bar O-O A", round((pos[nb] - pos[r0[0]]).length, 3))
    camera(Vector((0, 0, 0)), 9.6, 62, 0, 60, lens=50, dist1=8.3)

def K8():
    random.seed(4)
    mO, mOi, mH, mB, mE = mat("O", "E9E5DC", 0.6), mat("Oi", RED, 0.5), mat("H", PAPER, 0.6), mat("B", GREY, 0.7), mat("E", GRAPH, 0.6)
    S = 1.6; hs = S / 2
    for side, cx in (("liq", -1.15), ("ice", 1.15)):
        root = bpy.data.objects.new(side, None); col("obj").objects.link(root); root.location = (cx, 0, 0)
        corners = [Vector((x, y, z)) for x in (-hs, hs) for y in (-hs, hs) for z in (-hs, hs)]
        for i, a in enumerate(corners):
            for b in corners[i + 1:]:
                if abs((a - b).length - S) < 1e-6: cyl(a, b, 0.012, mE, v=6, parent=root)
        if side == "liq":
            pts = []
            while len(pts) < 46:
                p = Vector([random.uniform(-hs + 0.2, hs - 0.2) for _ in range(3)])
                if all((p - q).length > 0.31 for q in pts): pts.append(p)
            for p in pts:
                q0 = Quaternion(Vector([random.uniform(-1, 1) for _ in range(3)]).normalized(), random.uniform(0, 6.28))
                m = water_molecule(p, q0, mO, mH, mB, root)
                for f in range(1, FR + 1, 4):  # suyuqlik: tez, tartibsiz issiqlik harakati
                    key(m, "location", f, p + Vector([random.uniform(-0.07, 0.07) for _ in range(3)]))
                    key(m, "rotation_quaternion", f, q0 @ Quaternion(Vector([random.uniform(-1, 1) for _ in range(3)]).normalized(), random.uniform(-0.6, 0.6)))
        else:
            # muz Ih: 3 qatlam x 14 molekula, olti burchakli halqalar orasida bo'shliq (kanal) ko'rinadi
            b = 0.33; sites = []
            for i in range(-6, 7):
                for j in range(-6, 7):
                    base = Vector((i * b * math.sqrt(3) + (j % 2) * b * math.sqrt(3) / 2, j * 1.5 * b, 0))
                    sites += [base, base + Vector((0, b, 0))]
            sites = [p for p in sites if abs(p.x) < hs - 0.12 and abs(p.y) < hs - 0.12]
            sites = sorted(sites, key=lambda p: p.length)[:14]
            pts = [Vector((p.x, p.y, zz + (0.06 if (round(p.y / (0.5 * b)) % 2) else -0.06))) for zz in (-0.5, 0.0, 0.5) for p in sites]
            for p in pts:
                nb = sorted([q for q in pts if q is not p], key=lambda q: (q - p).length)[:2]
                d1 = (nb[0] - p).normalized(); d2 = (nb[1] - p).normalized()
                z = (d1 + d2).normalized(); x = (d1 - d2).normalized(); y = z.cross(x)
                m = water_molecule(p, Matrix((x, y, z)).transposed().to_quaternion(), mOi, mH, mB, root)
                for f in range(1, FR + 1, 6):  # muz: faqat joyida mayda tebranish
                    key(m, "location", f, p + Vector([random.uniform(-0.008, 0.008) for _ in range(3)]))
            for i, p in enumerate(pts):
                for q in pts[i + 1:]:
                    if (q - p).length < b * 1.15:
                        for t in range(3):
                            cyl(p + (q - p) * (0.2 + t * 0.22), p + (q - p) * (0.31 + t * 0.22), 0.012, mB, v=5, parent=root)
            print("K8 ice molecules", len(pts))
            root.rotation_euler = (math.pi / 2, 0, 0)  # olti burchakli halqalar kameraga qaraydi: kanallar ko'rinadi
    ANCH["liq"] = Vector((-1.15, 0, 0.8)); ANCH["ice"] = Vector((1.15, 0, 0.8))
    camera(Vector((0, 0, -0.5)), 9.0, 12, 6, -6, lens=50, ortho=7.8)

def K9():
    ice, hold = iceberg(1.0); sea(60, 220, 0.16); floes(7, 0.15, 0.35, seed=8)
    ANCH["wl"] = Vector((1.15, 0, 0)); ANCH["under"] = Vector((0.2, 0, -1.6))
    camera(Vector((0, 0, -0.6)), 9.0, 35, 30, 55, lens=45, dist1=8.0)

def K10():
    teeth = 12; r0, r1 = 0.9, 1.15
    bm = bmesh.new(); vs = []
    for i in range(teeth * 4):
        ang = i / (teeth * 4) * 2 * math.pi; r = r1 if (i % 4) in (1, 2) else r0
        vs.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), 0)))
    f = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z += 0.3
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    gear = new_obj("gear", bm, mat("g", GRAPH, 0.6)); gear["ease"] = 1
    key(gear, "rotation_euler", 1, (math.radians(90), math.radians(-140), 0)); key(gear, "scale", 1, (0.01, 0.01, 0.01))
    key(gear, "scale", 12, (1, 1, 1)); key(gear, "rotation_euler", 16, (math.radians(90), 0, 0)); key(gear, "rotation_euler", FR, (math.radians(90), math.radians(8), 0))
    dot = sphere((0, -0.35, 3.0), 0.42, mat("dot", RED, 0.45), seg=32); dot["ease"] = 1
    for f, z in ((1, 3.2), (10, 3.2), (17, 0), (21, 0.25), (25, 0)):
        key(dot, "location", f, (0, -0.35, z))
    camera(Vector((0, 0, 0)), 9.0, 4, -6, 6, lens=50)

globals()[SHOT]()
finalize_interp()

# ---------- view layer'lar ----------
HOLD = holdout_mat()
WHITE = mat("white", "FFFFFF", 0.9)
layers = ["line", "fill", "shade"] + [n for n in ("water", "glass", "fx") if n in COLS]
vls = {}
for i, n in enumerate(layers):
    vl = sc.view_layers[0] if i == 0 else sc.view_layers.new(n); vl.name = n; vls[n] = vl
    src = "obj" if n in ("line", "fill", "shade") else n
    for lc in vl.layer_collection.children: lc.exclude = (lc.name != src)
    if n in ("line", "glass"): vl.material_override = HOLD
    if n == "shade": vl.material_override = WHITE
    vl.use_freestyle = n in ("line", "water", "glass", "fx")
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("L")
    ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("LS_" + n)
    ls.linestyle.color = srgb(GRAPH) if n in ("line", "glass") else srgb(GREY)
    ls.linestyle.thickness = LT if n == "line" else LT * 0.7
    fs.crease_angle = math.radians(125)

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
    frames = [1, sc.frame_end // 2, sc.frame_end] if MODE == "preview" else None
    for n in layers:
        for o in sc.view_layers: o.use = (o.name == n)
        if frames:
            for f in frames:
                sc.frame_set(f); sc.render.filepath = os.path.join(OUT, "%s_%s_%04d.png" % (SHOT, n, f))
                bpy.ops.render.render(write_still=True)
        else:
            d = os.path.join(OUT, SHOT, n); os.makedirs(d, exist_ok=True)
            sc.render.filepath = os.path.join(d, "f_"); bpy.ops.render.render(animation=True)
    print("DONE", SHOT, layers)
