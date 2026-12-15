"""Nega shunday? pilot 01 — muz Ih panjarasi (3D, Blender bpy, Freestyle).

Ilmiy asos: muz Ih — geksagonal panjara (a=4.52 A, c=7.36 A), har O atomi 4 qo'shni O bilan
vodorod bog'ida (O...O ~2.76 A). Har O da aynan 2 ta H (Bernal-Fowler muz qoidalari):
periodik 4-darajali grafda Eyler aylanishi -> har tugunda kirish=chiqish=2.
Kamera: obyekt atrofida bir xil masofada, chiziqli (linear) tezlikda aylanadi.
Ishga tushirish: python3 ice_lattice.py OUT_DIR [frames]
"""
import math, sys, os
import bpy
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ns/s3"
NF = int(sys.argv[2]) if len(sys.argv) > 2 else 84
os.makedirs(OUT, exist_ok=True)

A, C = 4.52, 7.36
NX, NY, NZ = 6, 6, 2
basis = [(1/3, 2/3, 0.0625), (2/3, 1/3, 0.5625), (1/3, 2/3, 0.4375), (2/3, 1/3, 0.9375)]
a1 = Vector((A, 0, 0)); a2 = Vector((-A/2, A*math.sqrt(3)/2, 0)); a3 = Vector((0, 0, C))

def frac(i, j, k, b):
    return ((i + b[0]) % NX, (j + b[1]) % NY, (k + b[2]) % NZ)

# periodik supercell atomlari
atoms = []
for i in range(NX):
    for j in range(NY):
        for k in range(NZ):
            for b in basis:
                atoms.append(((i + b[0]) / NX, (j + b[1]) / NY, (k + b[2]) / NZ))

def cart(f):
    return a1 * (f[0] * NX) + a2 * (f[1] * NY) + a3 * (f[2] * NZ)

def mic(df):  # minimal image
    return tuple(d - round(d) for d in df)

N = len(atoms)
edges = []  # (i, j, shift_frac)
for i in range(N):
    for j in range(i + 1, N):
        df = mic(tuple(atoms[j][q] - atoms[i][q] for q in range(3)))
        d = (a1 * (df[0] * NX) + a2 * (df[1] * NY) + a3 * (df[2] * NZ)).length
        if d < 3.0:
            edges.append((i, j, df, d))
deg = [0] * N
for i, j, _, _ in edges:
    deg[i] += 1; deg[j] += 1
assert all(x == 4 for x in deg), deg
OO = sum(e[3] for e in edges) / len(edges)
print("atoms", N, "bonds", len(edges), "mean O-O", round(OO, 3))

# Eyler aylanishi (Hierholzer) -> yo'nalish; H yo'nalish boshidagi O ga yaqin
adj = {i: [] for i in range(N)}
for e_id, (i, j, _, _) in enumerate(edges):
    adj[i].append(e_id); adj[j].append(e_id)
used = [False] * len(edges); orient = [None] * len(edges)
stack = [(0, None)]; ptr = {i: 0 for i in range(N)}
while stack:
    v, _ = stack[-1]
    while ptr[v] < len(adj[v]) and used[adj[v][ptr[v]]]:
        ptr[v] += 1
    if ptr[v] == len(adj[v]):
        stack.pop(); continue
    e = adj[v][ptr[v]]; used[e] = True
    i, j, _, _ = edges[e]
    w = j if v == i else i
    orient[e] = (v, w)
    stack.append((w, e))
outdeg = [0] * N
for o in orient:
    outdeg[o[0]] += 1
assert all(x == 2 for x in outdeg), outdeg

# sahna
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 10
sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 648, 1152  # kompozitda 0.6 masshtab
sc.render.film_transparent = True
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, NF
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 1.5
vl = sc.view_layers[0]
ls = vl.freestyle_settings.linesets[0] if vl.freestyle_settings.linesets else vl.freestyle_settings.linesets.new("L")
ls.select_by_visibility = True
ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
if ls.linestyle is None:
    ls.linestyle = bpy.data.linestyles.new("LS")
ls.linestyle.color = (0.169, 0.169, 0.169)
ls.linestyle.thickness = 1.5

world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.98, 0.97, 0.95, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.9

def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    return m
# brend: urg'u qizil #C8102E (O), qog'oz-oq (H), grafit (bog')
def srgb(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
mO = mat("O", srgb("C8102E"), 0.45)
mH = mat("H", srgb("FAF8F3"), 0.5)
mB = mat("Bond", srgb("5A5A5A"), 0.7)
mHB = mat("HB", srgb("5A5A5A"), 0.8)
mHBr = mat("HBr", srgb("C8102E"), 0.6)
mOn = mat("On", srgb("E9E5DC"), 0.55)

root = bpy.data.objects.new("lattice", None); sc.collection.objects.link(root)
centre = cart((0.5, 0.5, 0.5))

def link(o):
    sc.collection.objects.link(o); o.parent = root

def sphere(p, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p - centre, segments=24, ring_count=14)
    o = bpy.context.active_object; o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); o.parent = root

def cyl(p1, p2, r, m):
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(p1 + p2) / 2 - centre, vertices=12)
    o = bpy.context.active_object
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(m); o.parent = root

# silindrsimon klaster (kanal o'qi atrofida), periodik yo'nalishdan foydalanib
AX = cart((3 / NX, 3 / NY, 0)); AX.z = 0
RCUT = 8.2
pos = [cart(a) for a in atoms]
keep = [((p - AX).to_2d().length < RCUT) and (C * 0.3 < p.z < C * 1.2) for p in pos]
zc = C * 1.0  # yuqori bilayer markazi (z frac 0.9375 va 1.0625)
ring = [k and (pos[i] - AX).to_2d().length < 2.9 and abs(pos[i].z - zc) < 0.6 for i, k in enumerate(keep)]
print("kept", sum(keep), "ring", sum(ring))
centre = Vector((AX.x, AX.y, C * 0.75))
for i, p in enumerate(pos):
    if keep[i]:
        sphere(p, 0.46, mO if ring[i] else mOn)
for e_id, (i, j, df, d) in enumerate(edges):
    s_, t_ = orient[e_id]
    ps, pt = pos[s_], pos[t_]
    if (pt - ps).length > 3.0:   # periodik chegara orqali: haqiqiy qo'shnini topish
        dd = mic(tuple(atoms[t_][q] - atoms[s_][q] for q in range(3)))
        pt = ps + a1 * (dd[0] * NX) + a2 * (dd[1] * NY) + a3 * (dd[2] * NZ)
    if not keep[s_]:
        continue
    u = (pt - ps).normalized(); pH = ps + u * 0.96
    sphere(pH, 0.22, mH); cyl(ps, pH, 0.1, mB)
    tgt_in = keep[t_] and (pt - pos[t_]).length < 1e-3
    if tgt_in:
        hb = mHBr if (ring[s_] and ring[t_]) else mHB
        for q in range(3):
            a_ = pH + (pt - pH) * (0.12 + q * 0.3); b_ = pH + (pt - pH) * (0.27 + q * 0.3)
            cyl(a_, b_, 0.06, hb)

# kamera: bir xil masofa, linear aylanish (90 daraja / sahna)
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 70
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
pivot = bpy.data.objects.new("pivot", None); sc.collection.objects.link(pivot)
cam.parent = pivot
R = 44.0; elev = math.radians(64)
cam.location = (0, -R * math.cos(elev), R * math.sin(elev))
cam.rotation_euler = (math.radians(90) - elev, 0, 0)
pivot.rotation_euler = (0, 0, math.radians(0))
pivot.keyframe_insert("rotation_euler", frame=1)
pivot.rotation_euler = (0, 0, math.radians(60))
pivot.keyframe_insert("rotation_euler", frame=NF)
for fc in pivot.animation_data.action.fcurves if hasattr(pivot.animation_data.action, "fcurves") else []:
    for k in fc.keyframe_points:
        k.interpolation = 'LINEAR'
try:
    for layer in pivot.animation_data.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = 'LINEAR'
except Exception as ex:
    print("layered action:", ex)
# panjara o'qini kamera tomonga: c-o'q vertikal, olti burchaklar yuqoridan ko'rinadi -> c o'qini kameraga burish


key = bpy.data.lights.new("Key", 'AREA'); key.energy = 2600; key.size = 20
ko = bpy.data.objects.new("Key", key); sc.collection.objects.link(ko)
ko.location = (-20, -30, 40); ko.rotation_euler = (math.radians(40), 0, math.radians(-30))

sc.render.filepath = os.path.join(OUT, "f_")
bpy.ops.render.render(animation=True)
print("DONE", OUT)
