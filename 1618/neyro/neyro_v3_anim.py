"""NEYRO Buds v3 — quti ochiladi -> quloqchin chiqadi -> qatlamma-qatlam ochilish (yozuvlar AE'da) -> yig'ilish -> qutiga qaytadi.
560 kadr @25fps (22.4 s), 1080x1920. Live Blender'da neyro_v3.blend ustida ishlatiladi (quti allaqachon qurilgan)."""
import bpy, math, json, os
from mathutils import Vector, Euler
S = bpy.context.scene; D = bpy.data; R = math.radians
S.frame_start, S.frame_end = 1, 560; S.render.fps = 25
root = D.objects['NEYRO_Bud']; cam = D.objects['Cam']; tgt = D.objects['CamTarget']
case = D.objects['NEYRO_Case']; piv = D.objects['Case_LidPivot']

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, 'fcurves') and a.fcurves is not None and len(getattr(a,'layers',[]))==0:
        return list(a.fcurves)
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

def ease(idb, interp='BEZIER'):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = interp; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()

for o in D.objects: o.animation_data_clear()
for m in D.materials:
    if m.node_tree: m.node_tree.animation_data_clear()
for l in D.lights: l.animation_data_clear()
for c in D.cameras: c.animation_data_clear()

# ---------- exploded layout (local Z), groups ----------
K = 1.15
EXP = {'P01_Ear_Tip': -2.55, 'P02_Mesh': -2.12, 'P03b_Nozzle': -1.72, 'P04_Diaphragm': -1.22,
       'P05_Voice_Coil': -0.86, 'P06_Magnet': -0.50, 'P03_Shell_Inner': -0.02, 'P07_Battery': 0.48,
       'P07b_Battery_Band': 0.48, 'P07c_PCB': 0.95, 'P07e_Antenna': 1.28, 'P08_Shell_Outer': 1.78,
       'P09b_Titan_Ring': 2.25, 'P09_Touch_Glass': 2.42, 'P09c_Ion_Ring': 2.58}
GROUP = {  # start frame of separation
    'P09c_Ion_Ring': 178, 'P09_Touch_Glass': 178, 'P09b_Titan_Ring': 178,
    'P08_Shell_Outer': 206,
    'P07e_Antenna': 234, 'P07c_PCB': 234, 'P07_Battery': 234, 'P07b_Battery_Band': 234,
    'P01_Ear_Tip': 262, 'P02_Mesh': 262, 'P03b_Nozzle': 262,
    'P06_Magnet': 290, 'P05_Voice_Coil': 290, 'P04_Diaphragm': 290,
    'P03_Shell_Inner': 290}
MOVE = 26; SNAP0, SNAP1 = 392, 420
for name, ze in EXP.items():
    o = D.objects[name]; z0 = o['z0']; ze = ze * K
    o.rotation_euler = (0, 0, 0)
    f0 = GROUP[name]
    o.location = (0, 0, z0)
    for f in (1, f0): o.keyframe_insert('location', frame=f)
    o.keyframe_insert('rotation_euler', frame=1)
    o.location.z = ze; o.keyframe_insert('location', frame=f0 + MOVE)
    o.location.z = ze * 1.025; o.keyframe_insert('location', frame=SNAP0)
    o.rotation_euler.z = R(25 if hash(name) % 2 else -25); o.keyframe_insert('rotation_euler', frame=SNAP0)
    o.location.z = z0; o.rotation_euler.z = 0
    o.keyframe_insert('location', frame=SNAP1); o.keyframe_insert('rotation_euler', frame=SNAP1)
    o.keyframe_insert('rotation_euler', frame=f0 + MOVE)
    ease(o)
    for fc in fcurves(o):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - SNAP0) < 0.5: kp.interpolation = 'EXPO'; kp.easing = 'EASE_IN'
        fc.update()

# ---------- case: lid opens, case leaves and returns ----------
for f, a in [(1, 0), (18, 0), (62, -108), (560, -108)]:
    piv.rotation_euler = (R(a), 0, 0); piv.keyframe_insert('rotation_euler', frame=f)
ease(piv)
CP = [(1, -3.2), (104, -3.2), (160, -12.0), (440, -12.0), (500, -3.2), (560, -3.2)]
for f, z in CP:
    case.location = (0, 0, z); case.keyframe_insert('location', frame=f)
for f, rz in [(1, -8), (560, 6)]:
    case.rotation_euler = (0, 0, R(rz)); case.keyframe_insert('rotation_euler', frame=f)
ease(case)

# ---------- bud root (world) ----------
def slot(f):  # bud position inside case at frame f (case z at f)
    S.frame_set(f); return case.matrix_world @ Vector((-1.3, 0, -0.3))
RK = [(1, None, (0, 0, -8)), (72, None, (0, 0, -8)), (134, (0, 0, 0), (0, 0, 150)),
      (176, (0, 0, 0), (0, 0, 200)), (392, (0, 0, 0), (0, 0, 250)), (420, (0, 0, 0), (0, 0, 290)),
      (468, (0, 0, 0.1), (32, 0, 360)), (520, None, (0, 0, 365)), (560, None, (0, 0, 366))]
for f, loc, rot in RK:
    S.frame_set(f)
    root.location = slot(f) if loc is None else Vector(loc)
    root.rotation_euler = Euler([R(a) for a in rot])
    root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
ease(root)

# ---------- camera ----------
tgt.parent = None; tgt.matrix_parent_inverse.identity()
def dirv(az, el):
    a, e = R(az), R(el); return Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
#        f, target, az, el, dist, lens, fstop
CK = [(1, (0, 0, -3.5), 24, 40, 10.5, 50, 4.0), (70, (0, 0, -3.4), 18, 34, 9.2, 50, 4.0),
      (134, (0, 0, 0.1), 22, 12, 9.0, 50, 4.0), (176, (0, 0, 0.0), 18, 8, 10.6, 50, 8.0),
      (330, (0, 0, 0.0), 4, 7, 10.4, 50, 8.0), (392, (0, 0, 0.0), -6, 9, 10.8, 50, 8.0),
      (420, (0, 0, 0.1), 0, 10, 7.0, 50, 4.0), (468, (0, 0, 0.2), 10, 16, 6.6, 50, 4.0),
      (515, (0, 0, -3.4), 16, 36, 9.6, 50, 4.0), (560, (0, 0, -3.4), 20, 40, 10.2, 50, 4.0)]
cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.sensor_fit = 'AUTO'
for f, t, az, el, dist, lens, fs in CK:
    tgt.location = t; tgt.keyframe_insert('location', frame=f)
    cam.location = Vector(t) + dirv(az, el) * dist; cam.keyframe_insert('location', frame=f)
    cd.lens = lens; cd.keyframe_insert('lens', frame=f)
    cd.dof.aperture_fstop = fs; cd.dof.keyframe_insert('aperture_fstop', frame=f)
ease(tgt); ease(cam); ease(cd)

# ---------- lights ----------
ion = D.materials['NB_Ion_LED'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in [(1, 0.0), (30, 0.0), (52, 30.0), (66, 16.0), (416, 16.0), (420, 120.0), (440, 16.0), (560, 16.0)]:
    ion.default_value = v; ion.keyframe_insert('default_value', frame=f)
ease(D.materials['NB_Ion_LED'].node_tree)
rim = D.objects['Rim_Ion'].data
for f, v in [(1, 500), (60, 900), (416, 900), (420, 2600), (444, 900), (560, 900)]:
    rim.energy = v; rim.keyframe_insert('energy', frame=f)
ease(rim)
fill = D.objects['Fill'].data
for f, v in [(1, 0), (150, 0), (190, 250), (392, 250), (430, 0), (560, 0)]:
    fill.energy = v; fill.keyframe_insert('energy', frame=f)
ease(fill)

S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4
S.frame_set(1)
print('NEYRO v3 anim ok')
