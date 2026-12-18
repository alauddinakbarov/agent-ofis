"""NEYRO Buds - exploded-view animation (run after neyro_scene.py in live Blender).
400 frames @25fps (16 s). AE adds end card + CTA after.
"""
import bpy, math
from mathutils import Vector, Euler

S = bpy.context.scene
D = bpy.data
R = math.radians
S.frame_start, S.frame_end = 1, 400
S.render.fps = 25

root = D.objects['NEYRO_Bud']
cam = D.objects['Cam']
tgt = D.objects['CamTarget']

# clean old animation
for o in list(D.objects):
    o.animation_data_clear()
for m in D.materials:
    if m.node_tree: m.node_tree.animation_data_clear()
for l in D.lights: l.animation_data_clear()
for c in D.cameras: c.animation_data_clear()
if 'NEYRO_Bud2' in D.objects:
    D.objects.remove(D.objects['NEYRO_Bud2'], do_unlink=True)


def key(obj, path, frame, value, interp='BEZIER', idx=-1):
    if idx >= 0:
        getattr(obj, path)[idx] = value
    else:
        setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame, index=idx)


def set_interp(idblock, interp='BEZIER', easing=None):
    ad = idblock.animation_data
    if not ad or not ad.action: return
    fcs = getattr(ad.action, 'fcurves', None)
    if fcs is None:  # Blender 4.4+/5 layered actions
        fcs = []
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcs += list(cb.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            if easing: kp.easing = easing

# ---------------- exploded layout (local Z) ----------------
EXP = {
    'P01_Ear_Tip': -2.55, 'P02_Mesh': -2.12, 'P03b_Nozzle': -1.72,
    'P04_Diaphragm': -1.22, 'P05_Voice_Coil': -0.86, 'P06_Magnet': -0.50,
    'P03_Shell_Inner': -0.02, 'P07_Battery': 0.48, 'P07b_Battery_Band': 0.48,
    'P07c_PCB': 0.95, 'P07e_Antenna': 1.28, 'P08_Shell_Outer': 1.78,
    'P09b_Titan_Ring': 2.25, 'P09_Touch_Glass': 2.42, 'P09c_Ion_Ring': 2.58,
}
SPIN = {  # extra twist (deg) while exploded
    'P01_Ear_Tip': 40, 'P02_Mesh': -60, 'P03b_Nozzle': 30, 'P04_Diaphragm': -90,
    'P05_Voice_Coil': 120, 'P06_Magnet': -45, 'P03_Shell_Inner': 25, 'P07_Battery': -35,
    'P07b_Battery_Band': -35, 'P07c_PCB': 70, 'P07e_Antenna': -110, 'P08_Shell_Outer': 20,
    'P09b_Titan_Ring': -50, 'P09_Touch_Glass': 35, 'P09c_Ion_Ring': 90,
}
order = sorted(EXP, key=lambda n: abs(EXP[n]))
for i, name in enumerate(order):
    o = D.objects[name]
    z0 = o['z0']; ze = EXP[name]
    d = i * 0.6  # stagger, centre parts leave first
    o.location = (0, 0, z0); o.rotation_euler = (0, 0, 0)
    o.keyframe_insert('location', frame=1)
    o.keyframe_insert('rotation_euler', frame=1)
    o.keyframe_insert('location', frame=int(124 + d))
    o.keyframe_insert('rotation_euler', frame=int(124 + d))
    # overshoot then settle
    o.location.z = z0 + (ze - z0) * 1.08
    o.keyframe_insert('location', frame=int(140 + d))
    o.location.z = ze
    o.keyframe_insert('location', frame=int(152 + d))
    # slow drift while exploded
    o.location.z = ze * 1.04
    o.keyframe_insert('location', frame=272)
    o.rotation_euler.z = R(SPIN[name])
    o.keyframe_insert('rotation_euler', frame=272)
    # snap back (fast, hits on f300)
    o.location.z = z0; o.rotation_euler.z = R(360 if SPIN[name] > 0 else -360)
    o.keyframe_insert('location', frame=300)
    o.keyframe_insert('rotation_euler', frame=300)
    set_interp(o)
    # make snap-in an exponential ease-in (accelerating impact)
    ad = o.animation_data.action
    fcs = getattr(ad, 'fcurves', None)
    if fcs is None:
        fcs = [fc for l in ad.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            if 268 <= kp.co.x <= 273:
                kp.interpolation = 'EXPO'; kp.easing = 'EASE_IN'
            if 120 <= kp.co.x <= 130:
                kp.interpolation = 'EXPO'; kp.easing = 'EASE_OUT'
        fc.update()

# ---------------- root rotation ----------------
RK = [(1, (70, 0, 25)), (110, (18, 0, 40)), (150, (10, 0, 70)), (272, (10, 0, 170)),
      (300, (28, 0, 205)), (400, (58, 0, 228))]
for f, r in RK:
    root.rotation_euler = Euler([R(a) for a in r]); root.keyframe_insert('rotation_euler', frame=f)
set_interp(root)

# ---------------- camera target (child of bud, local coords) ----------------
tgt.parent = root; tgt.matrix_parent_inverse.identity()
TK = [(1, (0.32, -0.25, 0.61)), (45, (0.18, -0.12, 0.6)), (110, (0, 0, 0.12)), (150, (0, 0, 0)),
      (170, (0, 0, -2.0)), (272, (0, 0, 2.3)), (290, (0, 0, 0.3)), (300, (0, 0, 0.1)), (400, (0.25, 0, 0.1))]
for f, p in TK:
    tgt.location = p; tgt.keyframe_insert('location', frame=f)
set_interp(tgt)

# ---------------- camera (world) ----------------
def dirv(az, el):
    a, e = R(az), R(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))

# frame, azimuth, elevation, distance, lens, fstop
CK = [(1, 18, 12, 2.3, 85, 2.0), (45, 24, 10, 2.6, 85, 2.2), (110, 30, 12, 6.8, 85, 4.0),
      (150, 20, 4, 9.5, 50, 5.6), (170, 35, -8, 4.2, 50, 3.2), (272, 70, 18, 4.4, 50, 3.2),
      (288, 45, 8, 10.0, 50, 5.6), (300, 30, 10, 6.4, 85, 4.0), (312, 28, 10, 7.0, 85, 4.0),
      (400, 15, 14, 8.6, 85, 4.0)]
cd = cam.data
cd.dof.use_dof = True; cd.dof.focus_object = tgt
for f, az, el, dist, lens, fs in CK:
    S.frame_set(f)
    t = tgt.matrix_world.translation.copy()
    cam.location = t + dirv(az, el) * dist
    cam.keyframe_insert('location', frame=f)
    cd.lens = lens; cd.keyframe_insert('lens', frame=f)
    cd.dof.aperture_fstop = fs; cd.dof.keyframe_insert('aperture_fstop', frame=f)
set_interp(cam); set_interp(cd)

# ---------------- light + Ion ring power ----------------
ion = D.materials['NB_Ion_LED'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in [(1, 0.0), (22, 0.0), (34, 40.0), (46, 18.0), (296, 18.0), (300, 120.0), (318, 18.0), (400, 18.0)]:
    ion.default_value = v; ion.keyframe_insert('default_value', frame=f)
rim = D.objects['Rim_Ion'].data
for f, v in [(1, 0), (30, 1400), (60, 900), (296, 900), (300, 2600), (320, 900), (400, 900)]:
    rim.energy = v; rim.keyframe_insert('energy', frame=f)
keyl = D.objects['Key'].data
for f, v in [(1, 60), (40, 450), (400, 450)]:
    keyl.energy = v; keyl.keyframe_insert('energy', frame=f)
set_interp(D.materials['NB_Ion_LED'].node_tree); set_interp(rim); set_interp(keyl)

# ---------------- second bud (collection instance) ----------------
col = D.collections.get('BudCol') or D.collections.new('BudCol')
def walk(o):
    yield o
    for c in o.children: yield from walk(c)
for o in walk(root):
    if o.name == 'CamTarget': continue
    if o.name not in col.objects: col.objects.link(o)
b2 = D.objects.new('NEYRO_Bud2', None)
S.collection.objects.link(b2)
b2.instance_type = 'COLLECTION'; b2.instance_collection = col
for f, loc, rot in [(1, (40, 40, -40), (0, 0, 0)), (318, (6.5, 3.5, -5.0), (-40, 25, 80)),
                    (372, (1.55, 1.3, -1.55), (-95, 10, 120)), (400, (1.45, 1.35, -1.6), (-100, 12, 128))]:
    b2.location = loc; b2.rotation_euler = Euler([R(a) for a in rot])
    b2.keyframe_insert('location', frame=f); b2.keyframe_insert('rotation_euler', frame=f)
set_interp(b2)
ad = b2.animation_data.action
fcs = getattr(ad, 'fcurves', None)
if fcs is None:
    fcs = [fc for l in ad.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for fc in fcs:
    fc.keyframe_points[0].interpolation = 'CONSTANT'

# ---------------- render ----------------
S.render.use_motion_blur = True
S.render.motion_blur_shutter = 0.5
S.frame_set(1)
print('NEYRO anim ok')
