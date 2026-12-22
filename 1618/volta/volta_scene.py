# 1618 Frames: VOLTA GT-E sahna + animatsiya (tungi ho'l yo'l, 9:16, 600 kadr @25). volta_model.py dan keyin ishlatiladi.
import bpy, math, json, os, random
from mathutils import Vector
S = bpy.context.scene; D = bpy.data; R = math.radians
S.frame_start, S.frame_end = 1, 600; S.render.fps = 25
S.render.resolution_x, S.render.resolution_y = 1080, 1920

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    out = []
    try:
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
    except Exception: pass
    if not out:
        try: out = list(a.fcurves)
        except Exception: pass
    return out

def ease(idb, interp='BEZIER', handle='AUTO_CLAMPED'):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = interp; kp.handle_left_type = kp.handle_right_type = handle
        fc.update()

def build_all():
    global S
    clean()
    S = bpy.context.scene
    S.frame_start, S.frame_end = 1, 600; S.render.fps = 25
    S.render.resolution_x, S.render.resolution_y = 1080, 1920
    M, body, wheels = build_exterior()
    G = build_internals(M)
    car = link(bpy.data.objects.new('VOLTA_Car', None))
    ext = [o for o in D.objects if o.name.startswith('VOLTA_') and o.parent is None and o.name != 'VOLTA_Car']
    G['body'] = ext
    G['wheels'] = wheels
    for g, obs in G.items():
        for o in obs:
            if o.parent is None: o.parent = car
    return M, G, car

# ---------------- muhit ----------------
def environment(M):
    w = D.worlds.new('VOLTA_Night'); S.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    bg.inputs[0].default_value = (0.006, 0.009, 0.016, 1); bg.inputs[1].default_value = 1.0
    # yo'l
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * 160 - 40, v.co.y * 40, 0))
    road = bm_obj('Road', bm, smooth=False)
    m = D.materials.new('Road_Wet'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (0.010, 0.011, 0.012, 1)
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 6
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[1].position = 0.58
    cr.color_ramp.elements[0].color = (0.035, 0.035, 0.035, 1); cr.color_ramp.elements[1].color = (0.24, 0.24, 0.24, 1)
    l.new(nz.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], b.inputs['Roughness'])
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 60; nz2.inputs['Detail'].default_value = 3
    l.new(tc.outputs['Object'], nz2.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.002
    l.new(nz2.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    road.data.materials.append(m)
    # yo'l chiziqlari
    paint = mat('Road_Line', (0.75, 0.75, 0.72), rough=0.35)
    for k in range(-20, 8):
        x = k * 6.0
        box('LaneDash_%d' % k, (3.0, 0.12, 0.004), (x, 2.2, 0.002), [paint], bevel=0)
    for sgn in (1, -1):
        box('EdgeLine_%d' % (sgn > 0), (160, 0.14, 0.004), (0, sgn * 6.4, 0.002), [paint], bevel=0).location.x = -40
    # chiroq ustunlari (fon bokeh)
    lampm = mat('Lamp_Warm', (1.0, 0.75, 0.45), emit=(1.0, 0.72, 0.42), estr=40.0)
    lampc = mat('Lamp_Ion', (0.0, 0.82, 1.0), emit=(0.0, 0.82, 1.0), estr=30.0)
    polem = mat('Pole', (0.03, 0.03, 0.035), metal=0.8, rough=0.4)
    for k in range(-9, 3):
        for sgn in (1, -1):
            x = k * 14.0 + (7 if sgn > 0 else 0)
            p = box('Pole_%d_%d' % (k, sgn > 0), (0.12, 0.12, 6.5), (x, sgn * 8.2, 3.25), [polem], bevel=0)
            h = box('Lamp_%d_%d' % (k, sgn > 0), (0.7, 0.35, 0.08), (x, sgn * 7.7, 6.5), [lampm], bevel=0.02)
    # uzoqdagi shahar chiroqlari
    random.seed(7)
    for i in range(320):
        x = random.uniform(-170, -55); y = random.uniform(-130, 130); z = random.uniform(0.5, 4 + 30 * random.random() ** 2)
        sz = random.uniform(0.15, 0.5)
        o = box('City_%d' % i, (sz, sz, sz), (x, y, z), [lampm if random.random() < 0.65 else lampc], bevel=0)
    # yorug'lik
    def area(name, loc, rot, size, energy, col, shape='RECTANGLE', sy=None):
        L = D.lights.new(name, 'AREA'); L.shape = shape; L.size = size; L.size_y = sy or size; L.energy = energy; L.color = col
        o = link(D.objects.new(name, L)); o.location = loc; o.rotation_euler = rot; return o
    area('Key_Top', (0.3, 0, 5.2), (0, 0, 0), 5.0, 520, (0.92, 0.96, 1.0), sy=2.2)
    area('Strip_L', (0.0, 4.2, 1.4), (R(-90), 0, 0), 5.5, 350, (0.85, 0.93, 1.0), sy=0.25)
    area('Strip_R', (0.0, -4.2, 1.4), (R(90), 0, 0), 5.5, 350, (0.85, 0.93, 1.0), sy=0.25)
    area('Rim_Ion', (-4.5, 0, 1.2), (0, R(-90), 0), 3.0, 900, (0.0, 0.75, 1.0), sy=1.2).visible_glossy = False
    area('Front_Fill', (6.0, -3.0, 1.0), (R(80), 0, R(60)), 2.0, 120, (1.0, 0.9, 0.8))
    # faralar nuri
    for sgn in (1, -1):
        sp = D.lights.new('Head_%d' % (sgn > 0), 'SPOT'); sp.energy = 900; sp.color = (0.55, 0.88, 1.0); sp.spot_size = R(55); sp.spot_blend = 0.6
        o = link(D.objects.new('Head_%d' % (sgn > 0), sp)); o.location = (2.3, sgn * 0.55, 0.52); o.rotation_euler = (0, R(-84), 0)
        o.parent = D.objects['VOLTA_Car']
    # kalit nur faqat mashinaga (yo'lda oq dog' bo'lmasin)
    cc = D.collections.new('CarParts')
    car = D.objects['VOLTA_Car']
    for o in D.objects:
        q = o
        while q.parent: q = q.parent
        if q == car and o.type == 'MESH': cc.objects.link(o)
    kt = D.objects['Key_Top']
    try:
        kt.light_linking.receiver_collection = cc; kt.light_linking.blocker_collection = cc
    except Exception as e: print('light link', e)
    return road

# ---------------- animatsiya ----------------
EXP = {  # guruh: (boshlanish kadri, siljish vektori)
    'body': (172, (0, 0, 1.80)),
    'cockpit': (204, (0, 0, 1.10)),
    'seats': (204, (0, 0, 0.80)),
    'wheels': (232, None), 'susp': (232, None), 'shafts': (232, None),
    'motor_f': (258, (0.95, 0, 0.05)),
    'motor_r': (258, (-0.95, 0, 0.05)),
    'inverter': (258, (-0.35, 0, 0.55)),
    'modules': (284, (0, 0, -0.62)),
    'battery': (284, (0, 0, -1.02)),
    'frame': (999, (0, 0, 0)),
}
DUR = 30; BACK0, BACK1 = 400, 446

def side_off(o, k):
    y = o.matrix_world.translation.y if o.parent is None else (o.location.y)
    return Vector((0, (1 if y > 0 else -1) * k, 0))

def explode(G):
    for g, obs in G.items():
        f0, v = EXP.get(g, (999, None))
        if f0 >= 999: continue
        for o in obs:
            base = o.location.copy()
            if g == 'wheels': off = side_off(o, 0.78)
            elif g == 'susp': off = side_off(o, 0.42)
            elif g == 'shafts': off = side_off(o, 0.26)
            elif g == 'modules':
                off = Vector(v) + Vector((base.x * 0.16, base.y * 0.35, 0))
            else: off = Vector(v)
            for f, p in [(1, base), (f0, base), (f0 + DUR, base + off), (BACK0, base + off), (BACK1, base)]:
                o.location = p; o.keyframe_insert('location', frame=f)
            ease(o)
            # qaytish: tezlanib yopilish
            for fc in fcurves(o):
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - BACK0) < 0.5: kp.interpolation = 'EXPO'; kp.easing = 'EASE_IN'

def xpos(f):
    t = min(max((f - 1) / 109.0, 0), 1); return -46.0 * (1 - t) ** 2.2

def drive(car, wheels):
    # 1..110: -46 m dan 0 gacha sekinlashib keladi
    for f in range(1, 112, 2):
        car.location = (xpos(f), 0, 0); car.keyframe_insert('location', frame=f)
    for f, z in [(150, 0.0), (196, 1.15), (BACK0, 1.15), (BACK1 + 6, 0.0), (600, 0.0)]:
        car.location = (0, 0, z); car.keyframe_insert('location', frame=f)
    for w in wheels:
        sgn = -1 if w.scale.y < 0 else 1
        for f in range(1, 112, 2):
            w.rotation_euler = (0, sgn * xpos(f) / 0.355, 0); w.keyframe_insert('rotation_euler', frame=f)
    for fc in fcurves(car) + [fc for w in wheels for fc in fcurves(w)]:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR' if kp.co.x < 112 else 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()

def camera():
    cam = link(D.objects.new('Cam', D.cameras.new('Cam'))); S.camera = cam
    tgt = link(D.objects.new('CamTarget', None))
    c = cam.constraints.new('TRACK_TO'); c.target = tgt
    cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_object = tgt
    def dirv(az, el):
        a, e = R(az), R(el); return Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    # az: X o'qidan (mashina oldi) soat strelkasiga teskari; -60 = old-o'ng tomoni
    CK = [(f, (xpos(f) + 0.6, 0, 0.55), -30 - 16 * (f - 1) / 109.0, 4 + 2 * (f - 1) / 109.0, 8.4, 42, 2.8) for f in range(1, 104, 6)]
    CK += [
          (150, (0, 0, 1.0), -50, 16, 10.8, 40, 5.6),
          (200, (0, 0, 2.05), -42, 16, 12.6, 38, 8.0),
          (320, (0, 0, 2.0), -50, 17, 12.8, 38, 8.0),
          (400, (0, 0, 1.95), -58, 16, 12.6, 38, 8.0),
          (452, (0.3, 0, 0.6), -60, 8, 9.4, 42, 4.0),
          (520, (0.6, 0, 0.55), -34, 5, 8.2, 45, 2.8),
          (600, (0.6, 0, 0.55), -28, 5, 8.0, 45, 2.8)]
    for f, t, az, el, dist, lens, fs in CK:
        tgt.location = t; tgt.keyframe_insert('location', frame=f)
        cam.location = Vector(t) + dirv(az, el) * dist; cam.keyframe_insert('location', frame=f)
        cd.lens = lens; cd.keyframe_insert('lens', frame=f)
        cd.dof.aperture_fstop = fs; cd.dof.keyframe_insert('aperture_fstop', frame=f)
    ease(tgt); ease(cam); ease(cd)
    return cam, tgt

def lights_anim(M):
    ion = M['ion'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in [(1, 22.0), (446, 22.0), (452, 140.0), (470, 26.0), (600, 26.0)]:
        ion.default_value = v; ion.keyframe_insert('default_value', frame=f)
    rim = D.objects['Rim_Ion'].data
    for f, v in [(1, 700), (446, 700), (452, 2600), (476, 900), (600, 900)]:
        rim.energy = v; rim.keyframe_insert('energy', frame=f)

def render_setup():
    S.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
        for d in prefs.devices: d.use = True
        S.cycles.device = 'GPU'
    except Exception as e: print('gpu', e)
    S.cycles.samples = 96; S.cycles.use_denoising = True
    S.cycles.max_bounces = 8; S.cycles.glossy_bounces = 4; S.cycles.transmission_bounces = 4
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35
    S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_depth = '8'

def labels_export(cam, path):
    from bpy_extras.object_utils import world_to_camera_view
    A = [  # matn, obyekt, lokal siljish, kirish kadri
        ("Kuzov", 'VOLTA_Body', (0.0, 0, 1.17), 202),
        ("LED faralar", 'VOLTA_FrontLED', (0, 0, 0), 206),
        ("Rul va displey", 'Steering', (0, 0, 0), 234),
        ("Sport o\u2018rindiqlar", 'Seat_Back_0', (0, 0, 0.2), 236),
        ("G\u2018ildirak", 'Wheel_F_R', (0, 0, 0.25), 262),
        ("Tormoz tizimi", 'Wheel_R_R_Caliper', (0, 0, 0), 266),
        ("Amortizator", 'Damper_1.4_0', (0, 0, 0.15), 270),
        ("Old elektromotor", 'Motor_Front', (0, 0, 0), 288),
        ("Orqa ikki motor", 'Motor_Rear_0', (0, 0, 0), 292),
        ("Invertor", 'Inverter', (0, 0, 0.07), 296),
        ("Batareya bloki", 'Battery_Mod_51', (0, 0, 0), 316),
        ("Alyumin rama", 'Frame_Rail_0', (0.9, 0, 0), 320),
    ]
    out = []; W, H = S.render.resolution_x, S.render.resolution_y
    for text, name, loc, fin in A:
        o = D.objects[name]; pts = []
        for f in range(fin, BACK0 + 2, 2):
            S.frame_set(f)
            p = o.matrix_world @ Vector(loc)
            c = world_to_camera_view(S, cam, p)
            pts.append([f, 0, 0, round(c.x * W, 1), round((1 - c.y) * H, 1)])
        side = 'L' if pts[0][3] < W / 2 else 'R'
        out.append({'text': text, 'side': side, 'in': fin, 'out': BACK0 + 2, 'pts': pts})
    json.dump({'labels': out}, open(path, 'w'), ensure_ascii=False)
    S.frame_set(1)
    return out
