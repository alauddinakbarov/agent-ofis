# 1618 Frames: VOLTA GT-E elektr kupe, parametrik model (Blender 5.x). Bepul.
import bpy, bmesh, math
from mathutils import Vector

def clean():
    bpy.ops.wm.read_homefile(use_empty=True)

def interp(pts, x):
    pts = sorted(pts)
    if x <= pts[0][0]: return pts[0][1]
    if x >= pts[-1][0]: return pts[-1][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0); t = t * t * (3 - 2 * t)
            return y0 + (y1 - y0) * t

L0, L1 = -2.32, 2.32
W_PTS = [(-2.32, 0.80), (-2.15, 0.93), (-1.6, 0.99), (-1.2, 0.985), (0.0, 0.955), (1.2, 0.975), (1.9, 0.94), (2.2, 0.84), (2.32, 0.70)]
ZB_PTS = [(-2.32, 0.30), (-2.1, 0.19), (-1.6, 0.15), (1.6, 0.15), (2.1, 0.17), (2.32, 0.26)]
BELT_PTS = [(-2.32, 0.80), (-2.0, 0.86), (-1.4, 0.84), (-0.4, 0.79), (0.6, 0.76), (1.2, 0.72), (1.8, 0.64), (2.2, 0.56), (2.32, 0.46)]
ROOF_PTS = [(-2.32, 0.84), (-2.0, 0.90), (-1.5, 1.02), (-0.9, 1.15), (-0.25, 1.215), (0.25, 1.20), (0.75, 1.05), (1.1, 0.86), (1.5, 0.74), (1.9, 0.67), (2.2, 0.58), (2.32, 0.47)]
GH_PTS = [(-2.32, 0.60), (-1.6, 0.66), (-0.6, 0.66), (0.4, 0.68), (1.1, 0.78), (2.32, 0.80)]  # greenhouse top half-width factor

def section(x):
    W = interp(W_PTS, x); zb = interp(ZB_PTS, x); belt = interp(BELT_PTS, x); roof = interp(ROOF_PTS, x)
    roof = max(roof, belt + 0.02); g = interp(GH_PTS, x)
    p = []
    p.append((0.0, zb))
    p.append((W * 0.70, zb))
    p.append((W * 0.94, zb + 0.03))
    p.append((W, zb + 0.16))
    p.append((W * 1.0, (zb + belt) * 0.5 + 0.02))
    p.append((W * 0.985, belt - 0.06))
    p.append((W * 0.95, belt))
    h = roof - belt
    p.append((W * (0.95 - 0.08 * min(h / 0.3, 1)), belt + h * 0.12))
    p.append((W * (0.95 - 0.95 * (1 - g) * 0.55 - 0.12 * min(h / 0.3, 1)), belt + h * 0.55))
    p.append((W * g * 0.92, belt + h * 0.88))
    p.append((W * g * 0.55, roof - h * 0.01))
    p.append((0.0, roof))
    return p

def make_body(nx=64):
    me = bpy.data.meshes.new('VOLTA_Body'); bm = bmesh.new()
    rows = []
    for i in range(nx + 1):
        x = L0 + (L1 - L0) * i / nx
        half = section(x)
        full = [(-y, z) for (y, z) in reversed(half[1:-1])] + [(y, z) for (y, z) in half]
        # ring: start at roof center going around: build closed loop from bottom center
        ring = half + [(-y, z) for (y, z) in reversed(half[1:-1])]
        rows.append([bm.verts.new((x, y, z)) for (y, z) in ring])
    n = len(rows[0])
    for i in range(nx):
        for j in range(n):
            a, b = rows[i][j], rows[i][(j + 1) % n]; c, d = rows[i + 1][(j + 1) % n], rows[i + 1][j]
            bm.faces.new((a, b, c, d))
    for r in (rows[0], rows[-1]):
        f = bm.faces.new(r if r is rows[-1] else list(reversed(r)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('VOLTA_Body', me); bpy.context.scene.collection.objects.link(ob)
    return ob

def mat(name, col, metal=0.0, rough=0.4, coat=0.0, emit=None, estr=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    try: b.inputs['Coat Weight'].default_value = coat
    except Exception: pass
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    return m
clean()
b = make_body()
sd = b.modifiers.new('sub', 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
for p in b.data.polygons: p.use_smooth = True
b.data.materials.append(mat('Paint', (0.85, 0.87, 0.9), metal=0.6, rough=0.25, coat=1.0))
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); bpy.context.scene.collection.objects.link(cam)
cam.location = (6.5, -6.0, 2.6); bpy.context.scene.camera = cam
tgt = bpy.data.objects.new('T', None); bpy.context.scene.collection.objects.link(tgt); tgt.location = (0, 0, 0.6)
c = cam.constraints.new('TRACK_TO'); c.target = tgt
cam.data.lens = 40
print(len(b.data.vertices))
