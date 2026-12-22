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

L0, L1 = -2.38, 2.38
AX = (1.40, -1.36)  # old / orqa o'q
W_PTS = [(-2.38, 0.62), (-2.32, 0.80), (-2.2, 0.90), (-1.9, 0.955), (-1.36, 0.975), (-0.7, 0.93), (0.2, 0.915), (0.9, 0.935), (1.4, 0.955), (1.95, 0.92), (2.2, 0.83), (2.32, 0.70), (2.38, 0.50)]
ZB_PTS = [(-2.38, 0.42), (-2.32, 0.34), (-2.15, 0.22), (-1.8, 0.14), (1.8, 0.14), (2.15, 0.18), (2.32, 0.26), (2.38, 0.33)]
BELT_PTS = [(-2.38, 0.70), (-2.32, 0.78), (-2.1, 0.84), (-1.6, 0.85), (-0.8, 0.80), (0.3, 0.76), (0.9, 0.73), (1.4, 0.68), (1.9, 0.60), (2.2, 0.52), (2.32, 0.45), (2.38, 0.38)]
ROOF_PTS = [(-2.38, 0.72), (-2.32, 0.80), (-2.1, 0.87), (-1.6, 0.99), (-0.9, 1.12), (-0.2, 1.17), (0.35, 1.13), (0.85, 0.96), (1.15, 0.78), (1.5, 0.71), (1.9, 0.63), (2.2, 0.54), (2.32, 0.46), (2.38, 0.39)]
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

def side_y(x, z):
    pts = section(x)
    best = None
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if min(z0, z1) <= z <= max(z0, z1) and z1 != z0:
            y = y0 + (y1 - y0) * (z - z0) / (z1 - z0)
            best = y if best is None else max(best, y)
    return best or 0.9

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

def link(ob, col=None):
    (col or bpy.context.scene.collection).objects.link(ob); return ob

def bm_obj(name, bm, mats=(), smooth=True, col=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), col)
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def cyl(name, r, depth, seg=48, mats=(), col=None, axis='Y', bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    ob = bm_obj(name, bm, mats, smooth=True, col=col)
    if axis == 'Y': ob.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == 'X': ob.rotation_euler = (0, math.pi / 2, 0)
    if bevel:
        bv = ob.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    ws = ob.modifiers.new('ws', 'WEIGHTED_NORMAL') if False else None
    return ob

def box(name, size, loc, mats=(), col=None, bevel=0.01):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    ob = bm_obj(name, bm, mats, smooth=False, col=col); ob.location = loc
    if bevel:
        bv = ob.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 3
    return ob

def wheel(name, M, col=None):
    # shina (torus-ga yaqin profil) + 5 qirrali disk + tormoz diski + kaliper
    root = link(bpy.data.objects.new(name, None), col)
    R, Wt = 0.355, 0.27
    bm = bmesh.new()
    prof = [(0.255, -0.12), (0.30, -0.135), (0.345, -0.125), (R, -0.09), (R, 0.09), (0.345, 0.125), (0.30, 0.135), (0.255, 0.12)]
    seg = 64; rings = []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        rings.append([bm.verts.new((r * math.cos(a), y, r * math.sin(a))) for (r, y) in prof])
    for k in range(seg):
        A, B = rings[k], rings[(k + 1) % seg]
        for j in range(len(prof) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tire = bm_obj(name + '_Tire', bm, [M['rubber']], col=col); tire.parent = root
    rim = cyl(name + '_Rim', 0.258, 0.20, seg=64, mats=[M['rim']], col=col); rim.parent = root
    hub = cyl(name + '_Hub', 0.06, 0.24, seg=32, mats=[M['chrome']], col=col); hub.parent = root
    # spokes
    for k in range(5):
        a = 2 * math.pi * k / 5
        s = box(name + '_Spoke%d' % k, (0.20, 0.05, 0.055), (0, 0, 0), [M['rim']], col=col, bevel=0.012)
        s.parent = root; s.location = (math.cos(a) * 0.14, -0.115, math.sin(a) * 0.14); s.rotation_euler = (0, -a, 0)
    face = cyl(name + '_RimFace', 0.245, 0.02, seg=64, mats=[M['rimdark']], col=col); face.parent = root; face.location = (0, -0.095, 0)
    disc = cyl(name + '_Disc', 0.19, 0.028, seg=64, mats=[M['disc']], col=col); disc.parent = root; disc.location = (0, 0.02, 0)
    cal = box(name + '_Caliper', (0.13, 0.07, 0.09), (0, 0, 0), [M['caliper']], col=col, bevel=0.02)
    cal.parent = root; cal.location = (0.12, -0.02, 0.12); cal.rotation_euler = (0, -0.8, 0)
    return root

def materials(paint=(0.86, 0.88, 0.90)):
    M = {}
    M['paint'] = mat('VOLTA_Paint', paint, metal=0.55, rough=0.22, coat=1.0)
    M['glass'] = mat('VOLTA_Glass', (0.02, 0.025, 0.03), metal=0.0, rough=0.03, coat=1.0)
    M['black'] = mat('VOLTA_GlossBlack', (0.01, 0.011, 0.012), rough=0.15, coat=1.0)
    M['carbon'] = mat('VOLTA_Carbon', (0.03, 0.032, 0.035), metal=0.3, rough=0.32, coat=0.8)
    M['rubber'] = mat('VOLTA_Rubber', (0.02, 0.02, 0.021), rough=0.75)
    M['rim'] = mat('VOLTA_Rim', (0.55, 0.57, 0.6), metal=1.0, rough=0.22)
    M['rimdark'] = mat('VOLTA_RimDark', (0.04, 0.045, 0.05), metal=0.8, rough=0.35)
    M['chrome'] = mat('VOLTA_Chrome', (0.9, 0.92, 0.95), metal=1.0, rough=0.08)
    M['disc'] = mat('VOLTA_Disc', (0.32, 0.32, 0.33), metal=1.0, rough=0.38)
    M['caliper'] = mat('VOLTA_Caliper', (0.0, 0.55, 0.85), metal=0.2, rough=0.3, coat=1.0)
    M['ion'] = mat('VOLTA_IonLED', (0.0, 0.82, 1.0), emit=(0.0, 0.82, 1.0), estr=18.0)
    M['red'] = mat('VOLTA_TailLED', (0.9, 0.03, 0.05), emit=(1.0, 0.04, 0.06), estr=14.0)
    M['alu'] = mat('VOLTA_Alu', (0.75, 0.77, 0.8), metal=1.0, rough=0.3)
    M['copper'] = mat('VOLTA_Copper', (0.85, 0.45, 0.25), metal=1.0, rough=0.25)
    M['cell'] = mat('VOLTA_Cell', (0.08, 0.1, 0.13), metal=0.4, rough=0.35)
    M['orange'] = mat('VOLTA_HV', (1.0, 0.42, 0.05), rough=0.4)
    M['leather'] = mat('VOLTA_Leather', (0.05, 0.05, 0.055), rough=0.55)
    M['stitch'] = mat('VOLTA_Stitch', (0.0, 0.82, 1.0), emit=(0.0, 0.82, 1.0), estr=1.5)
    return M

def assign_body_materials(ob, M):
    me = ob.data
    me.materials.clear(); me.materials.append(M['paint']); me.materials.append(M['glass']); me.materials.append(M['black'])
    for p in me.polygons:
        c = p.center; x, y, z = c
        belt = interp(BELT_PTS, x); roof = interp(ROOF_PTS, x)
        cabin = roof - belt > 0.12
        p.material_index = 0
        if cabin and z > belt + 0.035:
            # tom markazi bo'yoq, qolgani oyna
            roof_band = abs(y) < 0.38 and -1.0 < x < 0.55 and z > roof - 0.06
            p.material_index = 0 if roof_band else 1
        if z < interp(ZB_PTS, x) + 0.11 and abs(x) < 2.0: p.material_index = 2

def build_exterior(col=None):
    M = materials()
    body = make_body(nx=96); body.name = 'VOLTA_Body'
    if col: bpy.context.scene.collection.objects.unlink(body); col.objects.link(body)
    assign_body_materials(body, M)
    sd = body.modifiers.new('sub', 'SUBSURF'); sd.levels = 2; sd.render_levels = 3
    for p in body.data.polygons: p.use_smooth = True
    # g'ildirak arkalari
    for i, ax in enumerate(AX):
        for sgn in (1, -1):
            c = cyl('ArchCut', 0.43, 0.7, seg=64, col=col); c.location = (ax, sgn * 0.95, 0.355)
            c.display_type = 'WIRE'; c.hide_render = True
            bo = body.modifiers.new('arch%d%d' % (i, sgn > 0), 'BOOLEAN'); bo.object = c; bo.operation = 'DIFFERENCE'; bo.solver = 'MANIFOLD'
            try: bo.material_mode = 'TRANSFER'
            except Exception: pass
            c.data.materials.append(M['black'])
            c.hide_set(True)
    wheels = []
    for ax in AX:
        for sgn in (1, -1):
            w = wheel('Wheel_%s_%s' % ('F' if ax > 0 else 'R', 'L' if sgn > 0 else 'R'), M, col)
            w.location = (ax, sgn * 0.83, 0.355)
            if sgn > 0: w.scale = (1, -1, 1)
            wheels.append(w)
    # LED chiziqlar
    fl = box('VOLTA_FrontLED', (0.03, 1.5, 0.022), (2.27, 0, 0.50), [M['ion']], col, bevel=0.008)
    tl = box('VOLTA_TailLED', (0.03, 1.62, 0.03), (-2.28, 0, 0.74), [M['red']], col, bevel=0.01)
    spl = box('VOLTA_Splitter', (0.35, 1.7, 0.03), (2.12, 0, 0.17), [M['carbon']], col, bevel=0.01)
    dif = box('VOLTA_Diffuser', (0.4, 1.5, 0.08), (-2.1, 0, 0.22), [M['carbon']], col, bevel=0.01)
    for sgn in (1, -1):
        mr = box('VOLTA_Mirror_%s' % ('L' if sgn > 0 else 'R'), (0.20, 0.10, 0.075), (0.78, sgn * (side_y(0.80, 0.80) + 0.10), 0.86), [M['paint']], col, bevel=0.03)
        ms = box('VOLTA_MirrorArm_%s' % ('L' if sgn > 0 else 'R'), (0.06, 0.10, 0.02), (0.80, sgn * (side_y(0.80, 0.80) + 0.03), 0.83), [M['black']], col, bevel=0.008)
        hd = box('VOLTA_Handle_%s' % ('L' if sgn > 0 else 'R'), (0.22, 0.01, 0.018), (-0.15, sgn * (side_y(-0.15, 0.70) + 0.004), 0.70), [M['black']], col, bevel=0.004)
        ch = box('VOLTA_ChargeDoor', (0.13, 0.01, 0.09), (-1.75, -(side_y(-1.75, 0.70) + 0.002), 0.70), [M['black']], col, bevel=0.01) if sgn < 0 else None
    lip = box('VOLTA_Spoiler', (0.16, 1.5, 0.025), (-2.22, 0, 0.885), [M['carbon']], col, bevel=0.01)
    lip.rotation_euler = (0, 0.12, 0)
    return M, body, wheels


def build_internals(M, col=None):
    G = {}
    def add(g, ob): G.setdefault(g, []).append(ob); return ob
    # alyumin rama
    for sgn in (1, -1):
        add('frame', box('Frame_Rail_%d' % (sgn > 0), (3.7, 0.07, 0.11), (0, sgn * 0.60, 0.30), [M['alu']], col, 0.012))
    for x in (1.40, 0.62, -0.62, -1.36):
        add('frame', box('Frame_Cross_%.1f' % x, (0.07, 1.20, 0.08), (x, 0, 0.30), [M['alu']], col, 0.01))
    # batareya bloki
    add('battery', box('Battery_Case', (2.30, 1.18, 0.05), (0, 0, 0.18), [M['carbon']], col, 0.01))
    for i in range(6):
        for j, sgn in enumerate((1, -1)):
            x = -0.95 + i * 0.38
            add('modules', box('Battery_Mod_%d%d' % (i, j), (0.34, 0.52, 0.085), (x, sgn * 0.29, 0.255), [M['cell']], col, 0.008))
            add('modules', box('Battery_Bus_%d%d' % (i, j), (0.30, 0.04, 0.008), (x, sgn * 0.29, 0.302), [M['copper']], col, 0.0))
    add('modules', box('Battery_HV', (2.2, 0.035, 0.035), (0, 0, 0.30), [M['orange']], col, 0.01))
    # elektromotorlar
    fm = add('motor_f', cyl('Motor_Front', 0.15, 0.34, seg=48, mats=[M['alu']], col=col, bevel=0.02)); fm.location = (1.40, 0, 0.36)
    add('motor_f', box('Gearbox_Front', (0.22, 0.16, 0.26), (1.40, 0.24, 0.36), [M['rimdark']], col, 0.03))
    for sgn in (1, -1):
        rm = add('motor_r', cyl('Motor_Rear_%d' % (sgn > 0), 0.15, 0.30, seg=48, mats=[M['alu']], col=col, bevel=0.02)); rm.location = (-1.36, sgn * 0.20, 0.36)
        rr = add('motor_r', cyl('Motor_RearRing_%d' % (sgn > 0), 0.155, 0.03, seg=48, mats=[M['ion']], col=col)); rr.location = (-1.36, sgn * 0.20, 0.36)
    ff = add('motor_f', cyl('Motor_FrontRing', 0.155, 0.03, seg=48, mats=[M['ion']], col=col)); ff.location = (1.40, 0, 0.36)
    # yarim o'qlar
    for ax in AX:
        for sgn in (1, -1):
            sh = add('shafts', cyl('Shaft_%.1f_%d' % (ax, sgn > 0), 0.028, 0.50, seg=24, mats=[M['chrome']], col=col)); sh.location = (ax, sgn * 0.52, 0.36)
    # invertor
    add('inverter', box('Inverter', (0.42, 0.56, 0.13), (-0.98, 0, 0.56), [M['alu']], col, 0.02))
    add('inverter', box('Inverter_Top', (0.36, 0.48, 0.02), (-0.98, 0, 0.635), [M['carbon']], col, 0.005))
    for sgn in (1, -1):
        c = add('inverter', box('Inverter_Cable_%d' % (sgn > 0), (0.38, 0.03, 0.03), (-1.18, sgn * 0.12, 0.48), [M['orange']], col, 0.01)); c.rotation_euler = (0, 0.5, 0)
    # amortizatorlar
    for ax in AX:
        for sgn in (1, -1):
            d = add('susp', cyl('Damper_%.1f_%d' % (ax, sgn > 0), 0.032, 0.40, seg=24, mats=[M['caliper']], col=col, axis='Z')); d.location = (ax - 0.05 * (1 if ax > 0 else -1), sgn * 0.66, 0.55); d.rotation_euler = (sgn * 0.25, 0, 0)
            sp = add('susp', cyl('Spring_%.1f_%d' % (ax, sgn > 0), 0.055, 0.22, seg=24, mats=[M['chrome']], col=col, axis='Z')); sp.location = d.location; sp.rotation_euler = d.rotation_euler
            sp.modifiers.new('wire', 'WIREFRAME').thickness = 0.012
            arm = add('susp', box('Arm_%.1f_%d' % (ax, sgn > 0), (0.30, 0.34, 0.025), (ax, sgn * 0.62, 0.24), [M['alu']], col, 0.008))
    # salon
    for sgn in (1, -1):
        add('seats', box('Seat_Base_%d' % (sgn > 0), (0.50, 0.46, 0.12), (-0.30, sgn * 0.38, 0.40), [M['leather']], col, 0.04))
        b = add('seats', box('Seat_Back_%d' % (sgn > 0), (0.12, 0.46, 0.62), (-0.58, sgn * 0.38, 0.70), [M['leather']], col, 0.05)); b.rotation_euler = (0, -0.28, 0)
        add('seats', box('Seat_Stripe_%d' % (sgn > 0), (0.02, 0.04, 0.56), (-0.52, sgn * 0.38, 0.70), [M['stitch']], col, 0.0)).rotation_euler = (0, -0.28, 0)
    sw = bpy.data.objects.new('Steering', bpy.data.meshes.new('Steering')); link(sw, col)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=48, radius=0.18)
    me = sw.data; bm.to_mesh(me); bm.free()
    sw.modifiers.new('sk', 'SKIN'); sw.location = (0.32, 0.38, 0.78); sw.rotation_euler = (0, math.radians(-65), 0)
    sk = sw.modifiers.new('sub', 'SUBSURF'); sk.levels = 2
    for v in sw.data.skin_vertices[0].data: v.radius = (0.022, 0.022)
    sw.data.materials.append(M['leather']); add('cockpit', sw)
    add('cockpit', box('Dash', (0.30, 1.50, 0.16), (0.55, 0, 0.70), [M['carbon']], col, 0.03))
    add('cockpit', box('Dash_Screen', (0.01, 0.55, 0.10), (0.395, 0, 0.80), [M['ion']], col, 0.0))
    for o in G['cockpit']:
        if o.name == 'Dash_Screen': o.data.materials[0] = mat('VOLTA_Screen', (0.0, 0.3, 0.45), emit=(0.0, 0.6, 0.9), estr=3.0)
    return G
clean()
M, body, wheels = build_exterior()
G = build_internals(M)
w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.35,0.38,0.42,1)
s = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun','SUN')); bpy.context.scene.collection.objects.link(s); s.rotation_euler=(0.7,0.2,0.6); s.data.energy=3
print('ok', len(bpy.data.objects), {k: len(v) for k, v in G.items()})
