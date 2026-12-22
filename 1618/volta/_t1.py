# 1618 Frames: VOLTA GT-E elektr kupe, parametrik model (Blender 5.x). Bepul.
import bpy, bmesh, math
from mathutils import Vector

def clean():
    bpy.ops.wm.read_homefile(use_empty=True)

def interp(pts, x):
    pts = sorted(pts); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    i = max(k for k in range(len(xs) - 1) if xs[k] <= x)
    x0, x1 = xs[i], xs[i + 1]; t = (x - x0) / (x1 - x0)
    def sl(k):
        k0, k1 = max(k - 1, 0), min(k + 1, len(xs) - 1)
        return (ys[k1] - ys[k0]) / (xs[k1] - xs[k0])
    h = x1 - x0; m0, m1 = sl(i) * h, sl(i + 1) * h
    t2, t3 = t * t, t * t * t
    return (2*t3 - 3*t2 + 1) * ys[i] + (t3 - 2*t2 + t) * m0 + (-2*t3 + 3*t2) * ys[i + 1] + (t3 - t2) * m1

L0, L1 = -2.34, 2.34
AX = (1.40, -1.36)  # old / orqa o'q
W_PTS = [(-2.34, 0.78), (-2.2, 0.90), (-1.9, 0.955), (-1.36, 0.975), (-0.7, 0.93), (0.2, 0.915), (0.9, 0.935), (1.4, 0.955), (1.95, 0.92), (2.2, 0.82), (2.34, 0.66)]
ZB_PTS = [(-2.34, 0.34), (-2.15, 0.22), (-1.8, 0.14), (1.8, 0.14), (2.15, 0.18), (2.34, 0.28)]
BELT_PTS = [(-2.34, 0.78), (-2.1, 0.84), (-1.6, 0.85), (-0.8, 0.80), (0.3, 0.76), (0.9, 0.73), (1.4, 0.68), (1.9, 0.60), (2.2, 0.52), (2.34, 0.44)]
ROOF_PTS = [(-2.34, 0.80), (-2.1, 0.87), (-1.6, 0.99), (-0.9, 1.12), (-0.2, 1.17), (0.35, 1.13), (0.85, 0.96), (1.15, 0.78), (1.5, 0.71), (1.9, 0.63), (2.2, 0.54), (2.34, 0.45)]
GH_PTS = [(-2.34, 0.58), (-1.6, 0.60), (-0.6, 0.62), (0.4, 0.64), (1.0, 0.70), (2.34, 0.74)]

def fender(x):
    import math
    return max(math.exp(-((x - AX[0]) / 0.62) ** 2) * 0.045, math.exp(-((x - AX[1]) / 0.62) ** 2) * 0.07)

def section(x):
    W0 = interp(W_PTS, x); zb = interp(ZB_PTS, x); belt = interp(BELT_PTS, x); roof = interp(ROOF_PTS, x)
    roof = max(roof, belt + 0.02); g = interp(GH_PTS, x); f = fender(x)
    W = W0 + f; h = roof - belt; cab = min(h / 0.28, 1.0)
    p = []
    p.append((0.0, zb))
    p.append((W * 0.62, zb))
    p.append((W * 0.88, zb + 0.015))
    p.append((W * 0.965, zb + 0.07))
    p.append((W * 0.99, zb + 0.18))
    p.append((W, zb + 0.30))
    p.append((W * 0.995, (zb + belt) * 0.5 + 0.08))
    p.append((W * 0.975, belt - 0.07))
    p.append((W * 0.94 - f * 0.6, belt - 0.015))
    p.append((W0 * (0.90 - 0.10 * cab), belt + 0.02 + h * 0.06))
    p.append((W0 * (0.90 - 0.10 * cab - (0.90 - g) * 0.45 * cab), belt + h * 0.40))
    p.append((W0 * (g + (0.84 - g) * (1 - cab)) * 0.97, belt + h * 0.78))
    p.append((W0 * g * 0.80, belt + h * 0.95))
    p.append((W0 * g * 0.42, roof - 0.003))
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
