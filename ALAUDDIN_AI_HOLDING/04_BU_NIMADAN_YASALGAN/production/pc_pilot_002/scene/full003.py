"""Bu nimadan yasalgan? — PC yig'ilishi, to'liq video v4 (146 s, 41 kadr, v4 ovoz) — Blender 5.3 Cycles.

Modellar, materiallar, yorug'lik va render sozlamalari pilot002.py dan olinadi (bo'limlari exec qilinadi);
bu faylda faqat yangi vaqt chizig'i, yangi rekvizitlar, animatsiya va kameralar.
Env: pilot002.py bilan bir xil (MODE, RES, SAMPLES, FRAMES, CAM, FRAME, OUT, FONT). FRAMES ni doim bering (1-4380); PORTRAIT=1 -> 9:16.
Vaqtlar diktor_v3_davronbek.mp3 dagi pauzalardan olingan (taxminan +-0.3 s).
"""
import os, math
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "pilot002.py"), encoding="utf-8").read()
BAR = "# ============================================================== "
iA, iS, iR = SRC.index(BAR + "ANIMATION"), SRC.index(BAR + "STAND THE CASE UPRIGHT"), SRC.index(BAR + "RENDER SETTINGS")
iC = SRC.index("SU, SV = SOCK")
g = globals()
exec(compile(SRC[:iA], "pilot002_models", "exec"), g)          # models + scene assembly
exec(compile(SRC[iS:iC], "pilot002_look", "exec"), g)          # upright, world, floor, lights, camera helpers

from bpy_extras import anim_utils


def recolor(roots, src, base, rough=None, metal=None):
    """Per-part accent colour: copy material `src` on everything under `roots` and tint the copy."""
    new = None
    for r in roots:
        for o in [r] + list(r.children_recursive):
            if o.type in ("MESH", "CURVE", "FONT") and o.data.materials and o.data.materials[0].name == src:
                if new is None:
                    new = o.data.materials[0].copy(); new.name = src + "_" + roots[0].name
                    b = new.node_tree.nodes.get("Principled BSDF")
                    for l in list(b.inputs["Base Color"].links):
                        new.node_tree.links.remove(l)
                    b.inputs["Base Color"].default_value = (*base, 1)
                    if rough is not None and not b.inputs["Roughness"].links:
                        b.inputs["Roughness"].default_value = rough
                    if metal is not None:
                        b.inputs["Metallic"].default_value = metal
                o.data.materials[0] = new
    return new


_O = bpy.data.objects
PORTRAIT = bool(os.environ.get("PORTRAIT"))
# real-part look (owner, 2026-12-19): colours and small print as on real hardware, no fantasy accents
recolor([_O["psu"]], "label", (0.74, 0.74, 0.72), 0.45, 0.0)
_pt = bpy.data.materials["pcb_top"]                      # matte black board: no grey glare in close-ups
for _n in _pt.node_tree.nodes:
    if _n.type == "MAP_RANGE":
        _n.inputs["To Min"].default_value, _n.inputs["To Max"].default_value = 0.82, 0.62
    if _n.type == "BSDF_PRINCIPLED":
        _n.inputs["Coat Weight"].default_value = 0.0
        _n.inputs["Specular IOR Level"].default_value = 0.28
# video card fans: the rotor empty is tilted 90 deg, so spinning its Z euler tumbled the fan. Spin a child instead.
_spins = []
for _re in gpu_rots:
    _sp = empty(_re.name.replace("rotor", "spin"), (0, 0, 0), _re)
    for _ch in list(_re.children):
        if _ch is not _sp:
            _ch.parent = _sp
    _spins.append(_sp)
gpu_rots = _spins

END = 4380            # v4 voice: 145.4 s
bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"


def fr(t):
    return int(round(t * 30)) + 1


# ------------------------------------------------------------------ shots: (name, first frame)
CUTS3 = [
    ("S01", 1), ("S03", 173),
    ("S04", 279), ("S05", 348), ("S06", 473),
    ("S07", 565), ("S08", 675), ("S09", 832), ("S10", 906), ("S11", 979), ("S12", 1108),
    ("S13", 1163), ("S14", 1297), ("S15", 1437), ("S16", 1519),
    ("S17", 1600), ("S18", 1749), ("S19", 1941), ("S20", 2011),
    ("S21", 2066), ("S22", 2129), ("S23", 2267), ("S24", 2409),
    ("S27", 2488), ("S28", 2559), ("S29", 2641),
    ("S30", 2758), ("S31", 2824), ("S32", 2912),
    ("S33", 3110), ("S34", 3179), ("S35", 3257), ("S36", 3408),
    ("S37", 3485), ("S38", 3616), ("S39", 3681), ("S40", 3782),
    ("S41", 3862), ("S42", 3979), ("S43", 4084),
]

# v3 voice sentence starts (s) -> v4 voice sentence starts (s); cuts are remapped piecewise-linearly so every
# shot still lands on its sentence without stretching anything by more than a few frames.
ANCH = [(0.0, 0.0), (9.38, 8.91), (11.69, 11.13), (15.89, 15.02), (18.87, 18.04), (22.60, 21.65), (27.83, 26.78), (32.69, 31.64),
        (37.04, 35.86), (38.85, 37.47), (40.40, 38.93), (43.28, 41.79), (47.96, 46.38), (50.74, 48.99), (53.40, 51.63),
        (55.19, 53.31), (58.38, 56.60), (64.77, 63.01), (68.92, 67.06), (71.06, 69.20), (75.62, 73.86), (80.40, 78.65),
        (83.00, 81.20), (85.40, 83.48), (91.96, 90.21), (94.28, 92.45), (97.18, 95.42), (103.73, 101.92), (106.01, 104.17),
        (108.64, 106.79), (113.69, 111.77), (116.20, 114.14), (117.44, 115.39), (120.59, 118.52), (122.79, 120.74),
        (126.13, 124.04), (128.76, 126.72), (129.83, 127.85), (132.72, 130.64), (133.78, 131.70), (135.07, 133.02),
        (136.21, 134.09), (143.0, 140.9)]


def remap(f3):
    t = (f3 - 1) / 30.0
    for (a0, b0), (a1, b1) in zip(ANCH, ANCH[1:]):
        if a0 <= t <= a1:
            return fr(b0 + (t - a0) / (a1 - a0) * (b1 - b0))
    return f3


CUTS = [(n, remap(f)) for n, f in CUTS3]
CUTS = [(n, {"S01": 1, "S03": fr(7.55)}.get(n, f)) for n, f in CUTS] + [("S44", fr(139.8))]
I1 = dict(CUTS)["S04"] - 1                         # last intro frame
C = dict(CUTS)
NEXT = {CUTS[i][0]: (CUTS[i + 1][1] if i + 1 < len(CUTS) else END + 1) for i in range(len(CUTS))}

# ------------------------------------------------------------------ keying helpers (state-tracked, cut-aware)
STATE = {}
JUMPS = defaultdict(set)
PARK = Vector((-30.0, 0.0, -30.0))


def P(o, f, loc=None, rot=None, cut=False):
    """Key location/rotation at frame f. cut=True: hold the previous pose until f-1 (CONSTANT), then jump."""
    st = STATE.setdefault(o.name, [o.location.copy(), tuple(o.rotation_euler)])
    if cut and f > 1:
        o.location = st[0]; o.rotation_euler = st[1]
        o.keyframe_insert("location", frame=f - 1); o.keyframe_insert("rotation_euler", frame=f - 1)
        JUMPS[o.name].add(f - 1)
    if loc is not None:
        st[0] = Vector(loc)
    if rot is not None:
        st[1] = tuple(rot)
    o.location = st[0]; o.rotation_euler = st[1]
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)


def hold(o, f):
    P(o, f)


def float_drift(o, f0, f1, base, rot=None, amp=0.004, ph=0.0, rotamp=0.0, rax=2, cut=False):
    for f in range(f0, f1 + 1, 4):
        t = f / 30.0
        r = None
        if rot is not None:
            r = list(rot); r[rax] += rotamp * math.sin(0.6 * t + ph)
        P(o, f, Vector(base) + Vector((0, 0, amp * math.sin(0.9 * t + ph))), r, cut=(cut and f == f0))


def set_const(idblock, frames):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in frames:
                kp.interpolation = "CONSTANT"


def rad(d):
    return math.radians(d)


# ------------------------------------------------------------------ regroup: board + its parts move together
bgp = empty("board_group", (0, 0, 0), root)
for o in [mb, cpu, ssd, ssd_screw, cooler] + [r_[0] for r_ in ram]:
    o.parent = bgp
for o in list(bpy.data.objects):
    if o.name.startswith("standoff"):
        o.parent = case
STANDOFFS = [o for o in bpy.data.objects if o.name.startswith("standoff")]
for o in STANDOFFS:
    o.data.materials.clear(); o.data.materials.append(M["gold"])
PSU0 = psu.location.copy()
hinge, lever_arm = mbp["hinge"], bpy.data.objects["lever_arm"]
latches, pcie_latch = mbp["latches"], mbp["pcie_latch"]
CPU_ROT = (0, 0, -math.pi / 2)
SU, SV = SOCK
DV = sum(DIMM_V) / len(DIMM_V)
Hh = 0.122

# ------------------------------------------------------------------ new props
M["film"] = mat("film", (0.10, 0.42, 1.0), 0.12, 0.0, coat=1.0)
M["pea"] = mat("pea", (0.22, 0.52, 0.10), 0.45)
M["gum_foil"] = mat("gum_foil", (0.78, 0.80, 0.82), 0.28, 1.0)
M["gum_wrap"] = mat("gum_wrap", (0.10, 0.62, 0.36), 0.5)
M["sleeve_pink"] = M["sleeve"]
M["sleeve_orange"] = M["sleeve"]
M["sleeve_green"] = M["sleeve"]
_sb = M["sleeve"].node_tree.nodes["Principled BSDF"]
_sb.inputs["Base Color"].default_value = (0.035, 0.035, 0.038, 1)
M["sticker"] = mat("sticker", (0.80, 0.80, 0.78), 0.5)
M["usb_blue"] = mat("usb_blue", (0.02, 0.10, 0.55), 0.4)
M["jack_green"] = mat("jack_green", (0.10, 0.55, 0.15), 0.4)
M["jack_pink"] = mat("jack_pink", (0.80, 0.25, 0.35), 0.4)
M["jack_blue"] = mat("jack_blue", (0.15, 0.35, 0.80), 0.4)
RZ = (0, 0, -math.pi / 2)


def pin_grid(name, parent, cx, cy, ztop, nx, ny, pitch):
    """Connector face: square pin cavities with a gold pin in each."""
    holes, pins = [], []
    for i in range(nx):
        for j in range(ny):
            x, y = cx + (i - (nx - 1) / 2) * pitch, cy + (j - (ny - 1) / 2) * pitch
            holes.append((x, y, ztop + 0.00005, pitch * 0.74, pitch * 0.74, 0.0003))
            pins.append((x, y, ztop + 0.0001, pitch * 0.22, pitch * 0.22, 0.0006))
    merged_boxes(name + "_holes", holes, M["ink"], parent)
    merged_boxes(name + "_pins", pins, M["gold"], parent)


# board power sockets with real pin faces and latch ridges; silkscreen names as on a real board
pin_grid("atx24_face", mb, ATX24[0], ATX24[1], TOP + 0.0135, 12, 2, 0.0042)
box("atx24_latch", (0.006, 0.0016, 0.006), (ATX24[0], ATX24[1] + 0.0066, TOP + 0.0095), M["black_plastic"], 0.0004, parent=mb)
pin_grid("eps_face", mb, EPS[0], EPS[1], TOP + 0.0125, 2, 4, 0.0042)
box("eps_latch", (0.0016, 0.006, 0.006), (EPS[0] + 0.0054, EPS[1], TOP + 0.0085), M["black_plastic"], 0.0004, parent=mb)
pin_grid("gpu16_face", gpu, 0.0, -0.15, Hh + 0.012, 2, 6, 0.003)
for _t, _u, _v, _sz in (("ATX_PWR1", ATX24[0], ATX24[1] + 0.012, 0.0024), ("CPU_PWR1", EPS[0] - 0.011, EPS[1], 0.0022),
                        ("M2_1", M2[0] + 0.016, M2[1] - 0.04, 0.0022), ("PCIEX16_1", PCIE_U + 0.008, 0.02, 0.0022),
                        ("CPU_FAN1", SOCK[0] + 0.045, SOCK[1] - 0.045, 0.002)):
    text(_t, (_u, _v, TOP + 0.00006), _sz, M["silk"], rot=RZ, extrude=0, parent=mb, font=FONT_MED)
for _i, _nm in enumerate(("DIMM_A1", "DIMM_A2", "DIMM_B1", "DIMM_B2")):
    text(_nm, (DIMM_U - DIMM_LEN / 2 - 0.009, DIMM_V[_i], TOP + 0.00006), 0.0018, M["silk"], rot=RZ, extrude=0, parent=mb, font=FONT_MED)
# rear I/O ports on the board edge: real port faces (video, USB, network, audio)
for _i in range(6):
    _u, _v, _z = 0.012 + _i * 0.022, 0.1302, TOP + 0.009
    if _i == 0:
        box("io_face_hdmi", (0.011, 0.0005, 0.0045), (_u, _v, _z), M["ink"], 0.0008, parent=mb)
    elif _i in (1, 2, 3):
        for _dz in (-0.003, 0.003):
            box("io_face_usb", (0.011, 0.0005, 0.0042), (_u, _v, _z + _dz), M["ink"], 0.0003, parent=mb)
            box("io_face_usbt", (0.0095, 0.0007, 0.0014), (_u, _v, _z + _dz - 0.0006), M["usb_blue"], 0.0002, parent=mb)
    elif _i == 4:
        box("io_face_lan", (0.0105, 0.0005, 0.0085), (_u, _v, _z + 0.0005), M["ink"], 0.0004, parent=mb)
        box("io_face_lan_c", (0.008, 0.0007, 0.001), (_u, _v, _z + 0.0038), M["gold"], 0.0001, parent=mb)
    else:
        for _k, _m in enumerate(("jack_blue", "jack_green", "jack_pink")):
            cyl("io_face_jack", 0.0019, 0.0007, (_u + (_k - 1) * 0.0045, _v, _z), M[_m], rot=(math.pi / 2, 0, 0), verts=24, bev=0, parent=mb)
            cyl("io_face_jack_h", 0.0009, 0.0009, (_u + (_k - 1) * 0.0045, _v, _z), M["ink"], rot=(math.pi / 2, 0, 0), verts=16, bev=0, parent=mb)
# SSD: black board with a white product sticker, as sold
for _ch in ssd.children:
    if _ch.type == "FONT":
        _ch.data.materials.clear(); _ch.data.materials.append(M["ink"]); _ch.location.z = 0.00214
box("ssd_sticker", (0.0195, 0.052, 0.00006), (0, -0.045, 0.00206), M["sticker"], 0.0002, parent=ssd)
text("M.2 2280  NVMe  PCIe 5.0", (0, -0.066, 0.00214), 0.0013, M["ink"], extrude=0, parent=ssd, font=FONT_MED)
# PSU: spec lines on the label
for _t, _x, _sz in (("AC 100-240V ~ 50-60Hz", -0.021, 0.0030), ("+12V  70.8A  850W", -0.027, 0.0030)):
    text(_t, (_x, 0.0, 0.0754), _sz, M["ink"], rot=RZ, extrude=0, parent=psu, font=FONT_MED)

film = empty("film", (0, 0, -0.0003), cooler)
box("film_sheet", (0.040, 0.042, 0.0004), (0, 0, 0), M["film"], 0.0001, parent=film)
box("film_tab", (0.008, 0.012, 0.0004), (0.024, 0.012, 0), M["film"], 0.0001, parent=film)

pea = empty("pea", PARK, bgp)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, location=(0, 0, 0), segments=32, ring_count=16)
_o = bpy.context.active_object; _o.name = "pea_mesh"; _o.parent = pea; _o.data.materials.append(M["pea"])
for _p in _o.data.polygons:
    _p.use_smooth = True

gum = empty("gum", PARK, bgp)
box("gum_stick", (0.019, 0.073, 0.0022), (0, 0, 0), M["gum_foil"], 0.0005, parent=gum)
box("gum_band", (0.0192, 0.03, 0.0023), (0, 0, 0), M["gum_wrap"], 0.0005, parent=gum)


# 12V-2x6 (16-pin) cable: PSU shroud -> GPU top-edge connector
g16 = GPU_SEAT + Vector((0.0, -0.15, Hh + 0.012))
cab16 = cable_bundle("cable16", [(-0.123, g16.y, 0.15), (-0.10, g16.y, 0.19), (g16.x - 0.035, g16.y, g16.z + 0.045),
                                 (g16.x, g16.y, g16.z + 0.03), (g16.x, g16.y, g16.z + 0.006)], 2, 6, 0.003, root, 0.0014)
plug16 = empty("plug16", (g16.x, g16.y, g16.z + 0.004), root)
box("plug16_body", (0.0065, 0.0205, 0.011), (0, 0, 0), M["black_plastic"], 0.0006, parent=plug16)
box("plug16_clip", (0.0022, 0.006, 0.008), (-0.0042, 0, 0.001), M["black_plastic"], 0.0004, parent=plug16)
for _o in list(bpy.data.objects["cable24"].children) + [bpy.data.objects["cable24"], bpy.data.objects["cable24_plug"]]:
    bpy.data.objects.remove(_o, do_unlink=True)
h24 = W(ATX24[0], ATX24[1], TOP)
cable_bundle("cable24", [(0.16, -0.145, -0.02), (0.16, -0.145, 0.02), (0.155, -0.12, 0.06), (h24.x + 0.01, h24.y - 0.04, h24.z + 0.085),
                         (h24.x, h24.y, h24.z + 0.06), (h24.x, h24.y, h24.z + 0.0195)], 2, 12, 0.0042, root, 0.0017)
_p24 = empty("cable24_plug", (h24.x, h24.y, h24.z + 0.0125), root)
box("plug24_body", (0.0515, 0.0095, 0.014), (0, 0, 0), M["black_plastic"], 0.0006, parent=_p24)
box("plug24_clip", (0.007, 0.0022, 0.011), (0, 0.0056, 0.0025), M["black_plastic"], 0.0005, parent=_p24)
_pe = bpy.data.objects["eps_plug"]
box("plugeps_clip", (0.0022, 0.007, 0.010), (0.0064, 0, 0.002), M["black_plastic"], 0.0005, parent=_pe)
cab24, cabeps = bpy.data.objects["cable24"], bpy.data.objects["cable_eps"]
plug24, plugeps = bpy.data.objects["cable24_plug"], bpy.data.objects["eps_plug"]
for cab, mname in ((cab24, "sleeve_pink"), (cabeps, "sleeve_orange"), (cab16, "sleeve_green")):
    for w in cab.children:
        w.data.materials.clear(); w.data.materials.append(M[mname])

# GPU bracket screw
gscrew = empty("gpu_screw", PARK, root)
cyl("gpu_screw_head", 0.003, 0.0016, (0, 0, 0.0008), M["nickel"], verts=32, parent=gscrew)
box("gpu_screw_slot", (0.0036, 0.0006, 0.0003), (0, 0, 0.0016), M["ink"], 0, parent=gscrew)
GSCREW = GPU_SEAT + Vector((-0.012, 0.006, Hh + 0.0055))

# monitor cable (rear)
mon = empty("mon_cable", PARK, root)
box("mon_plug", (0.017, 0.032, 0.0075), (0, 0.016, 0), M["black_plastic"], 0.0012, parent=mon)
box("mon_tip", (0.015, 0.006, 0.0045), (0, -0.002, 0), M["steel"], 0.0004, parent=mon)
tube_path("mon_wire", [tuple(p) for p in bezier_pts([(0, 0.03, 0), (0, 0.12, 0), (-0.05, 0.22, 0.0), (-0.20, 0.27, 0.0), (-0.45, 0.28, 0.0)], 30)],
          0.0032, M["sleeve"], parent=mon)
HV = CW_V / 2
# rear exterior: board I/O plate and the video card's bracket with its ports
box("rear_io_plate", (0.158, 0.0012, 0.046), (0.13, HV + 0.0012, 0.03), M["steel"], 0.0004, parent=case)
for k_ in range(7):
    u_, y_, z_ = 0.065 + k_ * 0.02, HV + 0.0018, 0.03
    if k_ == 0:
        for d_ in (-0.004, 0.004):
            cyl("rear_ant", 0.0028, 0.006, (u_ + d_, HV + 0.004, z_), M["gold"], rot=(math.pi / 2, 0, 0), verts=24, parent=case)
    elif k_ == 1:
        box("rear_hdmi", (0.006, 0.001, 0.0145), (u_, y_, z_), M["ink"], 0.001, parent=case)
    elif k_ in (2, 3, 4):
        for d_ in (-0.0085, 0.0085):
            box("rear_usb", (0.0055, 0.001, 0.0135), (u_, y_, z_ + d_), M["ink"], 0.0004, parent=case)
            box("rear_usbt", (0.0018, 0.0013, 0.0115), (u_ - 0.001, y_, z_ + d_), M["usb_blue"], 0.0002, parent=case)
    elif k_ == 5:
        box("rear_lan", (0.012, 0.001, 0.015), (u_, y_, z_ + 0.008), M["ink"], 0.0005, parent=case)
        box("rear_usb", (0.0055, 0.001, 0.0135), (u_, y_, z_ - 0.011), M["ink"], 0.0004, parent=case)
        box("rear_usbt", (0.0018, 0.0013, 0.0115), (u_ - 0.001, y_, z_ - 0.011), M["usb_blue"], 0.0002, parent=case)
    else:
        for j_, m_ in enumerate(("jack_blue", "jack_green", "jack_pink")):
            cyl("rear_jack", 0.003, 0.0016, (u_, y_, z_ + (j_ - 1) * 0.011), M[m_], rot=(math.pi / 2, 0, 0), verts=24, bev=0, parent=case)
            cyl("rear_jack_h", 0.0016, 0.002, (u_, y_, z_ + (j_ - 1) * 0.011), M["ink"], rot=(math.pi / 2, 0, 0), verts=16, bev=0, parent=case)
box("rear_gpu_plate", (0.038, 0.0012, 0.105), (0.012, HV + 0.0012, 0.075), M["steel"], 0.0004, parent=gpu)
bpy.data.objects["rear_gpu_plate"].location = Vector((0.012, HV + 0.0012, 0.075)) - GPU_SEAT
for k_ in range(4):
    o_ = box("rear_gpu_port", (0.016, 0.0016, 0.006), Vector((0.012, HV + 0.0016, 0.03 + k_ * 0.02)) - GPU_SEAT, M["ink"], 0.0005, parent=gpu)
# rear exhaust grille and expansion-slot bars so the back is not a blank wall
for i_ in range(11):
    for j_ in range(11):
        du_, dz_ = (i_ - 5) * 0.0105 + (0.005 if j_ % 2 else 0), (j_ - 5) * 0.0095
        if du_ * du_ + dz_ * dz_ < 0.056 ** 2:
            box("rear_vent", (0.0082, 0.0012, 0.0072), (0.13 + du_, HV + 0.0008, 0.12 + dz_), M["ink"], 0.0025, parent=case)
for k_ in range(2, 7):
    box("rear_slot", (0.016, 0.0012, 0.105), (0.012 - k_ * 0.0203, HV + 0.0008, 0.075), M["steel"], 0.0004, parent=case)
box("rear_psu_frame", (0.088, 0.0012, 0.152), (-0.186, HV + 0.0008, 0.085), M["ink"], 0.0006, parent=case)
MON_WRONG = Vector((0.13, HV + 0.004, 0.03))
MON_RIGHT = Vector((0.012, HV + 0.004, 0.03))

# ------------------------------------------------------------------ PART ANIMATION
EX = {"cpu": Vector((0, 0, 0.11)), "ram0": Vector((0, -0.02, 0.13)), "ram1": Vector((0, -0.035, 0.16)),
      "ssd": Vector((-0.01, -0.01, 0.10)), "cooler": Vector((0.05, 0.02, 0.25))}
GPU_EX = GPU_SEAT + Vector((-0.05, -0.04, 0.33))
PSU_EX = PSU0 + Vector((0.0, -0.02, 0.34))
BG_EX = Vector((0, 0, 0.09))
Z0 = Vector((0, 0, 0))
ram0, seat0, slot0 = ram[0]
ram1, seat1, slot1 = ram[1]
scr0 = ssd_screw.location.copy()

# ---- hook (S01 exploded float + fly together, S03 assembled)
float_drift(bgp, 1, 84, BG_EX, (0, 0, 0), 0.003, 0.3)
P(bgp, 118, Z0)
float_drift(cpu, 1, 96, CPU_SEAT + EX["cpu"], CPU_ROT, 0.004, 0.0, 0.05); P(cpu, 124, CPU_SEAT, CPU_ROT)
float_drift(ram0, 1, 100, seat0 + EX["ram0"], (0, 0, 0), 0.004, 1.3); P(ram0, 128, seat0)
float_drift(ram1, 1, 104, seat1 + EX["ram1"], (0, 0, 0), 0.004, 2.3); P(ram1, 132, seat1)
float_drift(ssd, 1, 104, SSD_SEAT + EX["ssd"], (rad(-18), 0, 0), 0.004, 2.1); P(ssd, 130, SSD_SEAT, (0, 0, 0))
P(ssd_screw, 1, scr0, (0, 0, 0))
float_drift(cooler, 1, 112, COOL_SEAT + EX["cooler"], (0, 0, 0), 0.004, 0.7); P(cooler, 146, COOL_SEAT)
float_drift(psu, 1, 88, PSU_EX, (0, 0, 0), 0.004, 1.1); P(psu, 126, PSU0)
float_drift(gpu, 1, 124, GPU_EX, (0, rad(34), 0), 0.004, 0.2); P(gpu, 162, GPU_SEAT, (0, 0, 0))
P(case, 1, Z0, (0, 0, 0))
P(film, 1, PARK, (0, 0, 0))
P(pea, 1, PARK, (0, 0, 0)); P(gum, 1, PARK, (0, 0, 0)); P(gscrew, 1, PARK, (0, 0, 0)); P(mon, 1, PARK, (0, 0, 0))
P(paste, 1, PARK, (0, 0, 0))
PASTE0 = Vector((0, -0.001, 0.0041))
for o in (cab24, cabeps, cab16, plug24, plugeps, plug16):
    STATE[o.name] = [o.location.copy(), tuple(o.rotation_euler)]
CABHOME = {o.name: o.location.copy() for o in (cab24, cabeps, cab16, plug24, plugeps, plug16)}
for o in (cab24, cabeps, cab16, plug24, plugeps, plug16):
    P(o, 1, PARK)
    P(o, C["S03"], CABHOME[o.name], cut=True)
P(hinge, 1, None, (0, 0, 0)); P(lever_arm, 1, None, (0, rad(-4), 0))
for la in latches:
    P(la, 1, None, (0, 0, 0))
P(pcie_latch, 1, None, (0, 0, 0))

# ---- step 1: board alone (S04-S06)
c = C["S04"]
for o in (case, psu, gpu, cab24, cabeps, cab16, plug24, plugeps, plug16, cpu, ram0, ram1, ssd, ssd_screw, cooler):
    P(o, c, PARK, cut=True)
P(bgp, c, Z0, cut=True)
for la in latches:
    P(la, c, None, (0, rad(28), 0), cut=True)
P(pcie_latch, c, None, (rad(-22), 0, 0), cut=True)

# ---- step 2: CPU (S07-S12)
c = C["S07"]
P(cpu, c, CPU_SEAT + Vector((0, 0, 0.07)), (rad(25), 0, -math.pi / 2), cut=True)
P(cpu, C["S08"] - 1, CPU_SEAT + Vector((0, 0, 0.07)), (rad(165), 0, -math.pi / 2))
P(cpu, C["S08"], PARK, CPU_ROT, cut=True)                                   # S08: socket opens
hold(lever_arm, C["S08"] + 12); P(lever_arm, C["S08"] + 42, None, (0, rad(-95), 0))
hold(hinge, C["S08"] + 44); P(hinge, C["S08"] + 96, None, (0, rad(-112), 0))
float_drift(cpu, C["S09"], C["S10"] - 1, CPU_SEAT + Vector((0, 0, 0.016)), CPU_ROT, 0.0012, 0.5, cut=True)   # S09: marker macro
P(cpu, C["S10"], CPU_SEAT + Vector((0, 0, 0.038)), CPU_ROT, cut=True)       # S10: lowers under its own weight
P(cpu, C["S10"] + 40, CPU_SEAT + Vector((0, 0, 0.0012)))
P(cpu, C["S10"] + 48, CPU_SEAT)
hold(hinge, C["S12"] + 3); P(hinge, C["S12"] + 22, None, (0, 0, 0))         # S12: plate + lever close
hold(lever_arm, C["S12"] + 20); P(lever_arm, C["S12"] + 46, None, (0, rad(-4), 0))

# ---- step 3: RAM (S13-S16)
c = C["S13"]
RF0 = seat0 + Vector((0, -0.02, 0.09)); RF1 = seat1 + Vector((0, -0.035, 0.12))
P(ram0, c, RF0, (0, 0, 0), cut=True); P(ram1, c, RF1, (0, 0, 0), cut=True)
float_drift(ram0, c, C["S14"] - 1, RF0, (rad(8), 0, 0), 0.004, 1.3, 0.05, 0)
float_drift(ram1, c, C["S14"] - 1, RF1, (rad(-6), 0, 0), 0.004, 2.3, 0.05, 0)
P(ram1, C["S14"], PARK, (0, 0, 0), cut=True)
P(ram0, C["S14"], seat0 + Vector((0, 0, 0.034)), (0, 0, 0), cut=True)       # S14: notch lines up
P(ram0, C["S15"] - 1, seat0 + Vector((0, 0, 0.012)))
P(ram0, C["S15"] + 30, seat0 + Vector((0, 0, 0.004)))                        # S15: pressed, latch clicks
P(ram0, C["S15"] + 36, seat0 + Vector((0, 0, -0.0005))); P(ram0, C["S15"] + 40, seat0)
hold(latches[slot0], C["S15"] + 32); P(latches[slot0], C["S15"] + 37, None, (0, 0, 0))
P(ram1, C["S16"], seat1 + Vector((0, 0, 0.05)), (0, 0, 0), cut=True)        # S16: second stick
P(ram1, C["S16"] + 34, seat1 + Vector((0, 0, 0.004)))
P(ram1, C["S16"] + 40, seat1 + Vector((0, 0, -0.0005))); P(ram1, C["S16"] + 44, seat1)
hold(latches[slot1], C["S16"] + 36); P(latches[slot1], C["S16"] + 41, None, (0, 0, 0))

# ---- step 4: SSD (S17-S20)
c = C["S17"]
SF = SSD_SEAT + Vector((0, 0.0, 0.07))
P(ssd, c, SF, (rad(-30), 0, 0), cut=True)
P(ssd, C["S18"] - 1, SF, (rad(-30), rad(50), 0))
CMP = W(-0.005, 0.02, 0.085)                                                # S18: next to a stick of gum
P(ssd, C["S18"], CMP, (0, 0, 0), cut=True)
float_drift(ssd, C["S18"], C["S19"] - 1, CMP, (0, 0, 0), 0.0015, 0.4)
GUMP = W(-0.04, -0.02, 0.085)
P(gum, C["S18"], GUMP, (0, 0, 0), cut=True)
float_drift(gum, C["S18"], C["S19"] - 1, GUMP, (0, 0, 0), 0.0015, 1.4)
P(gum, C["S19"], PARK, cut=True)
P(ssd, C["S19"], SSD_SEAT + Vector((0, -0.03, 0.03)), (rad(-18), 0, 0), cut=True)   # S19: slides in at an angle
P(ssd, C["S19"] + 40, SSD_SEAT + Vector((0, 0, 0.0004)), (rad(-18), 0, 0))
hold(ssd, C["S20"] + 2); P(ssd, C["S20"] + 14, SSD_SEAT, (0, 0, 0))          # S20: laid flat + one screw
P(ssd_screw, C["S20"], scr0 + Vector((0, 0, 0.045)), (0, 0, 0), cut=True)
P(ssd_screw, C["S20"] + 18, scr0 + Vector((0, 0, 0.012)))
P(ssd_screw, C["S20"] + 26, scr0 + Vector((0, 0, 0.0015)), (0, 0, 0))
P(ssd_screw, C["S20"] + 50, scr0, (0, 0, rad(-720)))

# ---- step 5: cooler (S21-S24)
P(paste, C["S22"], PASTE0 + Vector((0, 0, 0.03)), cut=True)                  # S22: pea of paste
P(paste, C["S22"] + 12, PASTE0 + Vector((0, 0, 0.03)))
P(paste, C["S22"] + 34, PASTE0)
paste.scale = (1, 1, 0.5); paste.keyframe_insert("scale", frame=1); paste.keyframe_insert("scale", frame=C["S24"] + 36)
paste.scale = (2.3, 2.3, 0.08); paste.keyframe_insert("scale", frame=C["S24"] + 46)
PEAP = W(SU, SV - 0.0235, TOP + 0.0085)
P(pea, C["S22"], PEAP, cut=True); P(pea, C["S23"], PARK, cut=True)
CF = COOL_SEAT + Vector((0, 0, 0.16))                                        # S23: film on the base
float_drift(cooler, C["S23"], C["S24"] - 1, CF, (0, 0, 0), 0.002, 0.7, cut=True)
P(film, C["S23"], (0, 0, -0.0003), (0, 0, 0), cut=True)
P(film, C["S23"] + 70, (0, 0, -0.0003), (0, 0, 0))
P(film, C["S23"] + 110, (0.03, 0.01, -0.03), (0, rad(-55), 0))
P(film, C["S23"] + 135, (0.10, 0.03, -0.12), (0, rad(-80), rad(20)))
P(film, C["S24"], PARK, (0, 0, 0), cut=True)
P(cooler, C["S24"], COOL_SEAT + Vector((0, 0, 0.075)), (0, 0, 0), cut=True)  # S24: lowers, paste spreads
P(cooler, C["S24"] + 38, COOL_SEAT + Vector((0, 0, 0.002)))
P(cooler, C["S24"] + 46, COOL_SEAT)

# ---- step 6: into the case (S27-S29)
c = C["S27"]
P(case, c, Z0, cut=True)
P(bgp, c, PARK, cut=True)
for i_, o in enumerate(sorted(STANDOFFS, key=lambda o: (o.location.x, o.location.y))):   # S28: standoffs screw into the tray
    b_ = o.location.copy()
    P(o, 1, b_, (0, 0, 0)); P(o, c, b_ + Vector((0, 0, 0.045)), (0, 0, 0), cut=True)
    P(o, C["S28"] + 4 + i_ * 5, b_ + Vector((0, 0, 0.045)), (0, 0, 0))
    P(o, C["S28"] + 20 + i_ * 5, b_ + Vector((0, 0, 0.004)), (0, 0, rad(-360)))
    P(o, C["S28"] + 28 + i_ * 5, b_, (0, 0, rad(-900)))
P(bgp, C["S29"], Vector((0, 0, 0.26)), cut=True)
P(bgp, C["S29"] + 12, Vector((0, 0, 0.26)))
P(bgp, C["S29"] + 78, Vector((0, 0, 0.004)))
P(bgp, C["S29"] + 88, Z0)

# ---- step 7: PSU (S30-S32)
c = C["S30"]
PF = PSU0 + Vector((0, 0, 0.30))
P(psu, c, PF, (rad(-40), 0, 0), cut=True)
P(psu, C["S31"] - 1, PF, (rad(20), 0, 0))
P(psu, C["S31"], PF, (0, 0, 0), cut=True)
P(psu, C["S31"] + 8, PF)
P(psu, C["S31"] + 62, PSU0 + Vector((0, 0, 0.004)))
P(psu, C["S31"] + 70, PSU0)

# ---- step 8: GPU (S33-S36)
c = C["S33"]
for k in (0, 1):                                                              # slot covers removed first
    for nm in (f"slot_cover{k}", f"slot_cover_vent{k}"):
        o = bpy.data.objects[nm]
        P(o, 1); P(o, C["S04"], PARK, cut=True)
        if k > 1:
            P(o, C["S27"], STATE[o.name][0], cut=True)
GF = GPU_SEAT + Vector((-0.02, -0.02, 0.20))
P(gpu, c, GF, (0, rad(34), 0), cut=True)
float_drift(gpu, c, C["S35"] - 1, GF, (0, rad(34), 0), 0.003, 0.2)
grpS, grpF = [], []
for ch in gpu.children:
    if ch.name.startswith(("shroud", "gpu_fan", "gpu_rotor", "gpu_lightbar")) or (ch.type == "FONT" and ch.location.x < -0.01):
        grpS.append(ch)
    elif ch.name.startswith(("gpu_fins", "gpu_hp")):
        grpF.append(ch)
for grp, dx in ((grpS, -0.075), (grpF, -0.03)):
    for ch in grp:
        base = ch.location.copy()
        r0 = tuple(ch.rotation_euler)
        ch.keyframe_insert("location", frame=1)
        for f_, d in ((C["S34"] + 6, 0.0), (C["S34"] + 30, dx), (C["S34"] + 48, dx), (C["S34"] + 72, 0.0)):
            ch.location = base + Vector((d, 0, 0)); ch.keyframe_insert("location", frame=f_)
P(gpu, C["S35"], GPU_SEAT + Vector((0, 0, 0.12)), (0, rad(9), 0), cut=True)
P(gpu, C["S35"] + 40, GPU_SEAT + Vector((0, 0, 0.06)), (0, 0, 0))
P(gpu, C["S35"] + 84, GPU_SEAT + Vector((0, 0, 0.002)))
P(gpu, C["S35"] + 92, GPU_SEAT)
hold(pcie_latch, C["S35"] + 84); P(pcie_latch, C["S35"] + 90, None, (0, 0, 0))
P(gscrew, C["S36"], GSCREW + Vector((0, 0, 0.05)), (0, 0, 0), cut=True)
P(gscrew, C["S36"] + 26, GSCREW + Vector((0, 0, 0.004)), (0, 0, 0))
P(gscrew, C["S36"] + 62, GSCREW, (0, 0, rad(-900)))

# ---- step 9: cables are plugged in from above (S37-S40)
LIFT = 0.06


def lift_key(cab):
    """Shape key 'out': the plug end of every wire is lifted LIFT along +z, bending smoothly from the fixed far end."""
    kbs = []
    for w in cab.children:
        w.shape_key_add(name="Basis")
        kb = w.shape_key_add(name="out")
        n = len(kb.data)
        for i in range(n):
            t = min(1.0, max(0.0, (i / (n - 1) - 0.2) / 0.55))
            kb.data[i].co = kb.data[i].co + Vector((0, 0, LIFT)) * (t * t * (3 - 2 * t))
        kb.value = 0.0; kb.keyframe_insert("value", frame=1)
        kbs.append(kb)
    return kbs


def plug_keys(cab, plug, kbs, keys):
    """keys: [(frame, value)] with value 1 = fully lifted, 0 = seated."""
    for f, v in keys:
        for kb in kbs:
            kb.value = v; kb.keyframe_insert("value", frame=f)
        P(plug, f, CABHOME[plug.name] + Vector((0, 0, LIFT * v)))


for cab, plug, sn, d in ((cab24, plug24, "S37", 80), (cabeps, plugeps, "S38", 50), (cab16, plug16, "S39", 70)):
    c = C[sn]
    kbs = lift_key(cab)
    P(cab, c, CABHOME[cab.name], cut=True)
    P(plug, c, CABHOME[plug.name] + Vector((0, 0, LIFT)), cut=True)
    last = 0.085 if sn == "S39" else 0.0      # 16-pin first stops 5 mm short
    for kb in kbs:                                 # seated in the hook, lifted while parked (not visible)
        kb.value = 0.0; kb.keyframe_insert("value", frame=C["S04"] - 1)
        kb.value = 1.0; kb.keyframe_insert("value", frame=C["S04"])
    plug_keys(cab, plug, kbs, [(c, 1.0), (c + 8, 1.0), (c + d - 22, 0.22), (c + d - 8, 0.22), (c + d, last)])
    if sn == "S39":
        plug_keys(cab, plug, kbs, [(C["S40"] + 24, last), (C["S40"] + 40, 0.0)])

# ---- step 10: monitor cable wrong -> right, power on (S41-S43)
c = C["S41"]
OUTV = Vector((0, 0.09, 0))
P(mon, c, MON_WRONG + OUTV, (0, 0, 0), cut=True)
P(mon, c + 28, MON_WRONG)
P(mon, c + 52, MON_WRONG)
P(mon, c + 66, MON_WRONG + OUTV)
P(mon, c + 84, MON_RIGHT + OUTV)
P(mon, c + 104, MON_RIGHT)

for nm, fr_ in JUMPS.items():
    set_const(bpy.data.objects[nm], fr_)

# ------------------------------------------------------------------ fans, LEDs, lights
T_ON = remap(4012)


def spin(o, intervals, idx=2):
    ang = 0.0
    for f in range(1, END + 1):
        w = 0.0
        for a, b, rpm in intervals:
            if a <= f <= b:
                ramp = min(1.0, (f - a) / 40.0)
                w = ramp * ramp * (3 - 2 * ramp) * rpm
        ang += w / 60.0 * 2 * math.pi / 30.0
        r = list(o.rotation_euler); r[idx] = ang; o.rotation_euler = r
        o.keyframe_insert("rotation_euler", index=idx, frame=f)


spin(cooler_rot, [(176, I1, 900), (T_ON, END, 900)])
for k, gr in enumerate(gpu_rots):
    spin(gr, [(178 + k * 3, I1, 700), (T_ON + 6 + k * 3, END, 700)])
spin(rear_rot, [(176, I1, 700), (T_ON + 2, END, 700)])
for fr_ in front_rots:
    spin(fr_, [(176, I1, 650), (T_ON, END, 650)])
spin(psu_rot, [(180, I1, 500), (T_ON + 4, END, 500)])

led_in = M["led_white"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f_, v in ((1, 0.0), (170, 0.0), (190, 6.0), (I1, 6.0), (I1 + 1, 0.0), (T_ON + 38, 0.0), (T_ON + 66, 6.0)):
    led_in.default_value = v; led_in.keyframe_insert("default_value", frame=f_)

# per-step colour of the background glow and the cool rim (base stays black/graphite)
TINT = [(1, (0.70, 0.80, 1.00)), (C["S04"], (1.00, 0.90, 0.78)), (C["S07"], (0.25, 0.45, 1.00)), (C["S13"], (0.20, 0.90, 0.80)),
        (C["S17"], (0.60, 0.35, 1.00)), (C["S21"], (0.55, 0.85, 1.00)), (C["S27"], (0.80, 0.82, 0.88)), (C["S30"], (1.00, 0.62, 0.18)),
        (C["S33"], (0.20, 0.90, 0.50)), (C["S37"], (1.00, 0.32, 0.45)), (C["S41"], (0.70, 0.85, 1.00))]
for lname, mix in (("bg_glow", 1.0), ("rim_left", 0.22)):
    ld = bpy.data.objects[lname].data
    base = tuple(ld.color)
    prev = None
    for f_, col in TINT:
        colm = tuple(base[i] * (1 - mix) + col[i] * mix for i in range(3))
        if prev is not None:
            ld.color = prev; ld.keyframe_insert("color", frame=f_ - 1)
        ld.color = colm; ld.keyframe_insert("color", frame=f_)
        prev = colm

glow = area("power_glow", L2W((0.10, -0.05, 0.30)), L2W((0.02, 0.0, 0.0)), 0.30, 0.0, (0.40, 0.78, 1.0), sy=0.30)
for f_, e_ in ((1, 0), (T_ON + 38, 0), (T_ON + 66, 1.4), (T_ON + 98, 0.9), (END, 1.1)):
    glow.data.energy = e_ * LK; glow.data.keyframe_insert("energy", frame=f_)
_rr = bpy.data.objects["rim_right"].data
_rc, _re = tuple(_rr.color), _rr.energy
for f_, col_, e_ in ((1, _rc, _re), (C["S41"] - 1, _rc, _re), (C["S41"], (0.8, 0.86, 1.0), _re * 0.25), (C["S42"] - 1, (0.8, 0.86, 1.0), _re * 0.25), (C["S42"], _rc, _re)):
    _rr.color = col_; _rr.energy = e_; _rr.keyframe_insert("color", frame=f_); _rr.keyframe_insert("energy", frame=f_)
_f28 = area("s28_fill", L2W((MB_U - 0.12, MB_V - 0.18, 0.42)), L2W((MB_U, MB_V, 0.0)), 0.40, 0.0, (1.0, 0.96, 0.90), sy=0.40)
for f_, e_ in ((1, 0), (C["S28"] - 1, 0), (C["S28"], 2.6), (C["S29"] - 1, 2.6), (C["S29"], 0)):
    _f28.data.energy = e_ * LK; _f28.data.keyframe_insert("energy", frame=f_)
heat = area("heat", wb(SU - 0.03, SV - 0.03, 0.09), wb(SU, SV, 0.005), 0.05, 0.0, (1.0, 0.28, 0.06), sy=0.05)
for f_, e_ in ((1, 0), (C["S21"] - 1, 0), (C["S21"] + 14, 0.8), (C["S21"] + 30, 0.4), (C["S21"] + 46, 0.9), (C["S22"] - 1, 0.6), (C["S22"], 0)):
    heat.data.energy = e_ * LK; heat.data.keyframe_insert("energy", frame=f_)

# case walls: camera-visible only in wide shots
WIDE = [(1, I1), (C["S27"], C["S36"] - 1), (C["S41"], END)]
walls = [o for o in bpy.data.objects["case_walls"].children_recursive if o.type in ("MESH", "CURVE", "FONT")]
keys = []
for a, b in WIDE:
    keys += [(a, True), (b + 1, False)]
keys = [(1, any(a <= 1 <= b for a, b in WIDE))] + [k for k in keys if 1 < k[0] <= END]
for o in walls:
    for f_, vis in keys:
        for attr in ("visible_camera", "visible_glossy", "visible_diffuse"):
            setattr(o, attr, vis)
            o.keyframe_insert(attr, frame=f_)

# ------------------------------------------------------------------ real-hardware look (owner reference images, 2026-12-19)
def _bsdf(name):
    return bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs


for _mn, _col, _ro, _me in (("gunmetal", (0.022, 0.023, 0.026), 0.42, 0.55), ("dark_alu", (0.016, 0.017, 0.019), 0.5, 0.45),
                            ("ram_heat", (0.02, 0.021, 0.024), 0.4, 0.55), ("socket_plastic", (0.012, 0.012, 0.012), 0.45, 0.0),
                            ("grey_plastic", (0.035, 0.036, 0.04), 0.4, 0.0), ("choke", (0.05, 0.05, 0.055), 0.5, 0.3)):
    _i = _bsdf(_mn)
    _i["Base Color"].default_value = (*_col, 1); _i["Roughness"].default_value = _ro; _i["Metallic"].default_value = _me
for _n in bpy.data.materials["pcb_top"].node_tree.nodes:      # black solder mask, traces only just visible
    if _n.type == "MIX" and _n.data_type == "RGBA" and tuple(round(x, 3) for x in _n.inputs[7].default_value[:3]) == (0.03, 0.034, 0.036):
        _n.inputs[6].default_value = (0.006, 0.0065, 0.007, 1); _n.inputs[7].default_value = (0.013, 0.014, 0.015, 1)
    if _n.type == "BUMP":
        _n.inputs["Strength"].default_value = 0.15
for _o in bpy.data.objects:                                    # AM5 board: no Intel chipset name
    if _o.type == "FONT" and "Z890" in _o.data.body:
        _o.data.body = _o.data.body.replace("VELTRON  Z890  PRO", "VELTRON  AM5  PRO").replace("Z890", "VELTRON")
        if _o.data.body == "VELTRON":
            _o.data.size = 0.0048
text("AM5", (SOCK[0] + 0.0305, SOCK[1], TOP + 0.00125), 0.0034, M["steel_dark"], rot=RZ, extrude=0.00001, parent=mb, font=FONT_MED)
text("DDR5", (DIMM_U + DIMM_LEN / 2 + 0.012, DIMM_V[0] + 0.012, TOP + 0.00006), 0.0036, M["silk"], rot=RZ, extrude=0, parent=mb)
# power supply: black label with white print, like a real unit
M["psu_label"] = mat("psu_label", (0.012, 0.012, 0.013), 0.5)
for _o in _O["psu"].children_recursive:
    if _o.name.startswith("psu_label"):
        _o.data.materials.clear(); _o.data.materials.append(M["psu_label"])
    elif _o.type == "FONT":
        _o.data.materials.clear(); _o.data.materials.append(M["silk"])
for _x in (0.012, -0.0065, -0.0165, -0.0315):
    box("psu_label_rule", (0.0003, 0.086, 0.0002), (_x, 0, 0.0755), M["silk"], 0, parent=_O["psu"])
for _n in [n for m_ in ("socket_pins", "cpu_lands") for n in bpy.data.materials[m_].node_tree.nodes]:   # dull gold on black, not a white tile
    if _n.type == "MIX":
        _n.inputs[6].default_value = (0.008, 0.008, 0.008, 1); _n.inputs[7].default_value = (0.42, 0.30, 0.12, 1)
    if _n.type == "MAP_RANGE" and abs(_n.inputs["To Max"].default_value - 0.2) < 1e-4:
        _n.inputs["To Max"].default_value = 0.42
# exposure: the board close-ups were lit too hot (black parts read grey, metal blew out to white)
EXPB = float(os.environ.get("EXPB", "-1.5"))
for f_, e_ in ((1, 0.0), (C["S04"], EXPB), (C["S27"], 0.0)):
    sc.view_settings.exposure = e_; sc.view_settings.keyframe_insert("exposure", frame=f_)
for fc in anim_utils.action_get_channelbag_for_slot(sc.animation_data.action, sc.animation_data.action_slot).fcurves:
    if fc.data_path == "view_settings.exposure":
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ CAMERAS (one move per shot)
def orb(a, r, h, c=HC):
    a = math.radians(a)
    return Vector(c) + Vector((r * math.cos(a), r * math.sin(a), h))


def rl(x, y, z):
    return L2W((x, y, z))


def V(x, y, z):
    return Vector((x, y, z))


def shot(name, pos, look, focus=None, lens=50, fstop=5.6, roll=(0.0, 0.0), k=0.5, lens2=None, fstops=None):
    lf = LENSF.get(name, LENSF[""]) if PORTRAIT else 1.0
    lens = lens * lf
    lens2 = lens2 * lf if lens2 else None
    fstop = max(fstop * 2.4, 13.0)                 # owner: macro shots must stay sharp
    fstops = tuple(max(x * 2.4, 13.0) for x in fstops) if fstops else None
    cam = camera("CAM_" + name, (0, 0, 0), (0, 0, 1), lens=lens, fstop=fstop)
    path_keys(cam, C[name], NEXT[name] - 1, pos=pos, look=look, focus=focus, roll=roll, k=k,
              lens=(lens, lens2) if lens2 else None, fstops=fstops)
    mk = sc.timeline_markers.new("CAM_" + name, frame=C[name])
    mk.camera = cam


LENSF = {"": 0.80, "S01": 0.95, "S27": 1.0, "S43": 1.0, "S44": 1.1}
HX = HC + V(0, 0.10, 0.0)
shot("S01", [orb(97, 1.22, -0.04), orb(105, 1.15, 0.05), orb(113, 1.02, 0.12)], [HX, HC + V(0, 0.03, 0.02)], lens=35, fstop=7.1, k=0.6)
shot("S03", [orb(113, 1.02, 0.12), orb(108, 0.84, 0.10)], [HC + V(0, 0.03, 0.02)], lens=38, fstop=7.1, k=0.4)
shot("S04", [wb(0, 0, 0.68), wb(0, 0, 0.60)], [wb(0, 0, 0)], lens=35, fstop=8.0, roll=(8.0, 0.0), k=0.4)
shot("S05", [wb(-0.14, -0.24, 0.17), wb(0.0, -0.22, 0.15), wb(0.11, -0.18, 0.16)],
     [wb(-0.05, 0.0, 0.0), wb(0.03, 0.02, 0.0), wb(0.09, 0.03, 0.0)], lens=40, fstop=4.0, k=0.2)
shot("S06", [wb(-0.30, -0.28, 0.30), wb(-0.26, -0.32, 0.26)], [wb(0.01, 0, 0)], lens=40, fstop=7.1, k=0.3)
_c = wb(SU, SV, TOP + 0.075)
shot("S07", [orb(62, 0.22, 0.03, _c), orb(90, 0.20, 0.0, _c), orb(118, 0.22, -0.03, _c)], [_c], lens=70, fstop=6.3, k=0.2)
shot("S08", [wb(SU - 0.18, SV - 0.12, 0.11), wb(SU - 0.14, SV - 0.10, 0.17)], [wb(SU, SV, 0.0)], lens=50, fstop=9.0, k=0.5)
shot("S09", [wb(SU - 0.04, SV + 0.085, 0.17), wb(SU - 0.035, SV + 0.07, 0.14)], [wb(SU - 0.017, SV + 0.017, 0.012)],
     focus=[wb(SU - 0.0195, SV + 0.0195, 0.018), wb(SU - 0.0195, SV + 0.0195, 0.004)], lens=90, fstop=11, k=0.5)
shot("S10", [wb(SU + 0.12, SV - 0.16, 0.17), wb(SU + 0.10, SV - 0.13, 0.15)], [wb(SU, SV, 0.014)], lens=60, fstop=5.6, k=0.4)
shot("S11", [wb(SU, SV, 0.27), wb(SU, SV, 0.21)], [wb(SU, SV, 0)], lens=60, fstop=8.0, roll=(-6.0, 0.0), k=0.3)
shot("S12", [wb(SU + 0.07, SV - 0.17, 0.13), wb(SU + 0.05, SV - 0.15, 0.12)], [wb(SU, SV, 0.008)], lens=55, fstop=5.6, k=0.4)
shot("S13", [wb(DIMM_U - 0.20, DV - 0.40, 0.24), wb(DIMM_U + 0.08, DV - 0.38, 0.25)], [wb(DIMM_U, DV - 0.02, 0.10)], lens=45, fstop=5.6, k=0.2)
shot("S14", [wb(DIMM_U - 0.05, DV - 0.33, 0.09), wb(DIMM_U - 0.01, DV - 0.29, 0.08)], [wb(DIMM_U, DIMM_V[slot0], 0.02)], lens=60, fstop=6.3, k=0.4)
shot("S15", [wb(DIMM_U - 0.16, DV - 0.27, 0.14), wb(DIMM_U + 0.12, DV - 0.25, 0.15)],
     [wb(DIMM_U - 0.05, DIMM_V[slot0], 0.015), wb(DIMM_U + 0.06, DIMM_V[slot0], 0.015)], lens=60, fstop=13, k=0.2)
shot("S16", [wb(DIMM_U, DV, 0.31), wb(DIMM_U, DV, 0.25)], [wb(DIMM_U, DV, 0)], lens=50, fstop=7.1, roll=(0.0, 10.0), k=0.4)
_c = L2W(SSD_SEAT + Vector((0, -0.04, 0.07)))
shot("S17", [orb(68, 0.21, 0.03, _c), orb(100, 0.19, 0.0, _c)], [_c], lens=70, fstop=6.3, k=0.2)
shot("S18", [wb(-0.10, -0.10, 0.40), wb(-0.022, -0.04, 0.40), wb(0.03, 0.03, 0.36)], [wb(-0.022, -0.02, 0.085)], lens=85, fstop=8.0, k=0.3)
shot("S19", [wb(M2[0] - 0.13, M2[1] - 0.19, 0.11), wb(M2[0] - 0.11, M2[1] - 0.16, 0.10)], [wb(M2[0], M2[1] - 0.03, 0.008)], lens=60, fstop=5.6, k=0.4)
shot("S20", [wb(M2[0] + 0.005, M2[1] - 0.04, 0.24), wb(M2[0] + 0.002, M2[1] - 0.04, 0.17)], [wb(M2[0], M2[1] - 0.04, 0.0)],
     focus=[wb(M2[0], M2[1] - 0.04, 0.004)], roll=(25.0, 0.0), k=0.6)
shot("S21", [wb(SU - 0.10, SV - 0.12, 0.10), wb(SU - 0.08, SV - 0.10, 0.085)], [wb(SU, SV, 0.005)], lens=70, fstop=5.6, k=0.3)
shot("S22", [wb(SU - 0.10, SV - 0.11, 0.10), wb(SU - 0.085, SV - 0.095, 0.085)], [wb(SU, SV - 0.008, 0.009)], lens=75, fstop=16, k=0.4)
shot("S23", [wb(SU - 0.14, SV - 0.11, 0.045), wb(SU - 0.11, SV - 0.13, 0.06)], [wb(SU, SV, 0.172)], lens=50, fstop=6.3, k=0.4)
shot("S24", [wb(SU - 0.25, SV - 0.12, 0.04), wb(SU - 0.21, SV - 0.06, 0.035)], [wb(SU, SV, 0.085), wb(SU, SV + 0.01, 0.075)],
     focus=[wb(SU, SV, 0.12), wb(SU, SV, 0.09)], lens=32, fstops=(5.6, 7.1), k=0.5)
shot("S27", [orb(112, 0.80, 0.08), orb(104, 1.0, 0.12)], [HC + V(0, 0.03, 0.0)], lens=35, fstop=7.1, k=0.4)
shot("S28", [rl(MB_U - 0.24, MB_V - 0.22, 0.30), rl(MB_U - 0.12, MB_V - 0.24, 0.24)], [rl(MB_U, MB_V, 0.0)], lens=40, fstop=11, k=0.3)
shot("S29", [orb(128, 0.95, 0.10), orb(120, 0.88, 0.06)], [HC + V(0, 0.08, 0.0), HC + V(0, 0.03, 0.0)], lens=40, fstop=7.1, k=0.5)
_p = L2W(PSU0 + Vector((0, 0, 0.30)))
shot("S30", [orb(72, 0.44, 0.07, _p), orb(104, 0.42, 0.02, _p)], [_p], lens=50, fstop=6.3, k=0.2)
_p0 = L2W(PSU0)
shot("S31", [_p0 + V(-0.36, 0.86, 0.14), _p0 + V(-0.26, 0.74, 0.06)], [L2W(PSU0 + Vector((0, 0, 0.14))), L2W(PSU0 + Vector((0, 0, 0.06)))], lens=40, fstop=6.3, k=0.5)
shot("S32", [_p0 + V(-0.20, 0.52, 0.06), _p0 + V(0.0, 0.50, 0.03), _p0 + V(0.14, 0.40, 0.02)], [L2W(PSU0 + Vector((0, -0.01, 0.075)))], lens=70, fstop=6.3, k=0.3)
_g = L2W(GF + Vector((-0.02, -0.15, 0.06)))
shot("S33", [_g + V(-0.16, 0.46, -0.20), _g + V(-0.05, 0.50, 0.02)], [_g], lens=40, fstop=6.3, k=0.5)
shot("S34", [_g + V(0.06, 0.50, -0.19), _g + V(0.0, 0.54, -0.16)], [_g + V(0, 0, -0.03)], lens=45, fstop=7.1, k=0.3)
_s = L2W(GPU_SEAT + Vector((-0.02, -0.12, 0.06)))
shot("S35", [_s + V(-0.24, 0.48, 0.12), _s + V(-0.10, 0.44, 0.04)], [_s], lens=45, fstop=7.1, k=0.5)
_w = L2W(GSCREW)
shot("S36", [_w + V(-0.14, 0.20, 0.07), _w + V(-0.08, 0.17, 0.04)], [_w], lens=70, fstop=9.0, k=0.4)
shot("S37", [wb(ATX24[0] - 0.08, ATX24[1] + 0.04, 0.26), wb(ATX24[0] - 0.06, ATX24[1] + 0.06, 0.21)], [wb(ATX24[0], ATX24[1] - 0.025, 0.04)], lens=50, fstop=5.6, k=0.3)
shot("S38", [wb(EPS[0] + 0.12, EPS[1] + 0.04, 0.22), wb(EPS[0] + 0.09, EPS[1] + 0.01, 0.18)], [wb(EPS[0], EPS[1], 0.03)], lens=60, fstop=5.6, k=0.3)
shot("S39", [wb(PCIE_U - 0.22, -0.19, 0.32), wb(PCIE_U - 0.16, -0.15, 0.30)], [wb(PCIE_U - 0.03, -0.03, 0.15)], lens=50, fstop=5.6, k=0.4)
shot("S40", [wb(PCIE_U + 0.075, -0.125, 0.20), wb(PCIE_U + 0.06, -0.10, 0.19)], [wb(PCIE_U, -0.029, 0.145)], lens=85, fstop=5.6, k=0.4)
shot("S41", [rl(0.16, 0.80, 0.20), rl(0.10, 0.62, 0.15)], [rl(0.06, 0.22, 0.07)], lens=40, fstop=6.3, k=0.4)
shot("S42", [orb(100, 0.72, 0.02), orb(106, 0.64, 0.06)], [HC + V(0, 0.03, 0.0)], lens=40, fstop=7.1, k=0.4)
shot("S43", [orb(106, 0.64, 0.06), orb(112, 0.90, 0.12), orb(118, 1.05, 0.16)], [HC + V(0, 0.03, 0.02)], lens=36, fstop=7.1, k=0.5)
shot("S44", [orb(74, 1.02, 0.30), orb(86, 1.12, 0.16), orb(96, 1.22, 0.06)], [HC + V(0, 0.03, 0.02)], lens=35, fstop=7.1, k=0.5)

_R = SRC[iR:]
if PORTRAIT:
    _k = 'sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W_, H_, 100'
    assert _k in _R
    _R = _R.replace(_k, 'W_, H_ = H_, W_\n' + _k)
exec(compile(_R, "pilot002_render", "exec"), g)

if MODE == "sheet":      # QC: one still per listed frame, cameras follow the timeline markers
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    _sh = os.environ["SHEET"]
    _fl = {"mid": [(C[n] + NEXT[n]) // 2 for n, _ in CUTS], "ends": [NEXT[n] - 2 for n, _ in CUTS], "starts": [C[n] + 1 for n, _ in CUTS]}.get(_sh) or [int(x) for x in _sh.split(",")]
    print("CUTS", CUTS, "T_ON", T_ON, flush=True)
    for f in _fl:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, f"q_{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
    print("DONE sheet", flush=True)
