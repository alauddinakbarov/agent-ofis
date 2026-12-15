"""Bu nimadan yasalgan? — PC pilot 001 — photoreal hero frame (Blender 5.3, Cycles).

Runs headless both in the cloud (bpy module) and on the Mac (blender -b -P):
  python hero_scene.py                      (bpy venv)
  blender -b -P hero_scene.py               (Mac; Metal GPU if GPU=1)
Env: RES=preview|half|4k  SAMPLES=n  OUT=/path/frame.png  GPU=0|1  SAVE_BLEND=path
Brand rules: fictional brand VELTRON only, natural colours, dark living background
(pc-video-fon-tizimi), no real logos.
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector

RES = os.environ.get("RES", "preview")
SAMPLES = int(os.environ.get("SAMPLES", "48"))
OUT = os.environ.get("OUT", "/tmp/hero.png")
rnd = random.Random(1618)
np_rng = np.random.default_rng(1618)

# ---------------------------------------------------------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection

BW, BD, BT = 0.305, 0.244, 0.0016  # ATX board, metres
BZ = 0.008                          # board bottom height (standoffs)
TOP = BZ + BT


# ---------------------------------------------------------------- helpers
def mat(name, base, rough=0.5, metal=0.0, aniso=0.0, coat=0.0, emit=None, emit_s=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in (("Anisotropic", aniso), ("Coat Weight", coat), ("Specular IOR Level", spec)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_s
    return m


def link(o):
    col.objects.link(o)
    return o


def bevel(o, w=0.0006, seg=3):
    md = o.modifiers.new("bev", "BEVEL")
    md.width, md.segments, md.limit_method = w, seg, "ANGLE"
    md.harden_normals = False
    return o


def box(name, size, loc, m, bev=0.0006, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = (s / 2 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    if bev:
        bevel(o, min(bev, min(size) * 0.45))
    return o


def cyl(name, r, h, loc, m, rot=(0, 0, 0), verts=48, bev=0.0004):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    if bev:
        bevel(o, min(bev, r * 0.3, h * 0.3), 2)
    return o


def text(s, loc, size, m, rot=(0, 0, 0), extrude=0.00008, align="CENTER"):
    cu = bpy.data.curves.new("t_" + s, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, extrude, align, "CENTER"
    o = link(bpy.data.objects.new("t_" + s, cu))
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    return o


def merged_boxes(name, items, m):
    """Many small boxes in one mesh (SMD parts, pins). items: (cx,cy,cz,sx,sy,sz)."""
    v, f = [], []
    for cx, cy, cz, sx, sy, sz in items:
        b = len(v)
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        v += [(cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz), (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
              (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz), (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz)]
        f += [(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4),
              (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    o.data.materials.append(m)
    return o


# ---------------------------------------------------------------- materials
M = {
    "pcb_edge": mat("pcb_edge", (0.05, 0.045, 0.035), 0.6),
    "black_plastic": mat("black_plastic", (0.012, 0.012, 0.013), 0.42),
    "slot_plastic": mat("slot_plastic", (0.02, 0.021, 0.024), 0.33),
    "grey_plastic": mat("grey_plastic", (0.16, 0.165, 0.17), 0.4),
    "gunmetal": mat("gunmetal", (0.16, 0.165, 0.175), 0.32, 1.0, 0.3),
    "dark_alu": mat("dark_alu", (0.05, 0.052, 0.058), 0.36, 1.0, 0.5),
    "alu_brushed": mat("alu_brushed", (0.86, 0.87, 0.88), 0.2, 1.0, 0.75),
    "nickel": mat("nickel", (0.78, 0.76, 0.72), 0.14, 1.0),
    "copper": mat("copper", (0.93, 0.56, 0.38), 0.18, 1.0),
    "gold": mat("gold", (1.0, 0.77, 0.36), 0.22, 1.0),
    "steel": mat("steel", (0.62, 0.63, 0.65), 0.3, 1.0),
    "chip_black": mat("chip_black", (0.018, 0.018, 0.02), 0.55),
    "smd_tan": mat("smd_tan", (0.33, 0.25, 0.16), 0.5),
    "choke": mat("choke", (0.09, 0.09, 0.095), 0.5, 0.3),
    "silk": mat("silk", (0.82, 0.82, 0.8), 0.55),
    "paste": mat("paste", (0.55, 0.56, 0.58), 0.38, 0.2),
    "fan_blade": mat("fan_blade", (0.03, 0.031, 0.034), 0.45),
    "rubber": mat("rubber", (0.025, 0.025, 0.025), 0.75),
    "ram_heat": mat("ram_heat", (0.035, 0.037, 0.042), 0.3, 1.0, 0.4),
    "ram_accent": mat("ram_accent", (0.6, 0.62, 0.64), 0.22, 1.0, 0.6),
    "gpu_shroud": mat("gpu_shroud", (0.06, 0.062, 0.068), 0.35, 0.8),
    "dust": mat("dust", (1, 1, 1), 0.5, emit=(1.0, 0.86, 0.66), emit_s=3.0),
    "dust_cool": mat("dust_cool", (1, 1, 1), 0.5, emit=(0.62, 0.8, 1.0), emit_s=2.5),
}

# ---------------------------------------------------------------- PCB texture (numpy, no PIL)
TW, TH = (4096, 3277) if RES == "4k" else (2048, 1638)
tx = lambda x: int((x + BW / 2) / BW * TW)
ty = lambda y: int((BD / 2 - y) / BD * TH)
R = np.zeros((TH, TW), np.float32)   # traces
G = np.zeros((TH, TW), np.float32)   # silkscreen
B = np.zeros((TH, TW), np.float32)   # gold pads / vias
s = TW / 4096
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def stamp(a, x, y, r, val=1.0):
    a[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1] = val


for _ in range(int(210)):
    x0, y0 = rnd.randrange(TW), rnd.randrange(TH)
    nlines, sp, w = rnd.randint(3, 12), max(3, int(9 * s)), max(1, int(2 * s))
    d0 = rnd.choice(DIRS[:4])
    segs = []
    d = d0
    for _k in range(rnd.randint(2, 5)):
        if rnd.random() < 0.35:
            d = rnd.choice(DIRS[4:])
        elif rnd.random() < 0.7:
            d = rnd.choice(DIRS[:4])
        segs.append((d, int(rnd.randint(60, 520) * s)))
    for k in range(nlines):
        x, y = x0 - d0[1] * k * sp, y0 + d0[0] * k * sp
        for (dx, dy), ln in segs:
            for _t in range(0, ln, max(1, w)):
                x += dx * max(1, w)
                y += dy * max(1, w)
                if 0 <= x < TW and 0 <= y < TH:
                    stamp(R, x, y, w)
        if 0 <= x < TW and 0 <= y < TH and rnd.random() < 0.6:
            stamp(B, x, y, int(5 * s))
yy, xx = np.mgrid[-8:9, -8:9]
ring = ((xx ** 2 + yy ** 2) <= 64) & ((xx ** 2 + yy ** 2) >= 16)
for _ in range(1800):
    x, y = rnd.randrange(10, TW - 10), rnd.randrange(10, TH - 10)
    rr = int(8 * s) or 1
    sl = ring[8 - rr:8 + rr + 1, 8 - rr:8 + rr + 1]
    B[y - rr:y + rr + 1, x - rr:x + rr + 1] = np.maximum(B[y - rr:y + rr + 1, x - rr:x + rr + 1], sl * 0.9)


def silk_rect(x0, y0, x1, y1, t=2):
    a, b_, c, d = tx(x0), ty(y1), tx(x1), ty(y0)
    t = max(1, int(t * s))
    G[b_:d, a:a + t] = G[b_:d, c - t:c] = 1
    G[b_:b_ + t, a:c] = G[d - t:d, a:c] = 1


for _ in range(260):  # small component outlines
    cx, cy = rnd.uniform(-0.14, 0.14), rnd.uniform(-0.11, 0.11)
    wv, hv = rnd.uniform(0.002, 0.01), rnd.uniform(0.002, 0.008)
    silk_rect(cx - wv, cy - hv, cx + wv, cy + hv, 1.5)
# mounting holes: gold rings
for hx, hy in [(-0.145, 0.115), (0.08, 0.115), (-0.145, -0.115), (0.145, -0.115), (0.145, 0.04), (0.08, -0.03)]:
    X, Y = tx(hx), ty(hy)
    rr = int(46 * s)
    yy2, xx2 = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    d2 = xx2 ** 2 + yy2 ** 2
    B[Y - rr:Y + rr + 1, X - rr:X + rr + 1] = np.maximum(B[Y - rr:Y + rr + 1, X - rr:X + rr + 1], ((d2 <= rr * rr) & (d2 >= (rr * 0.55) ** 2)) * 1.0)
# board-edge silkscreen frame
silk_rect(-BW / 2 + 0.003, -BD / 2 + 0.003, BW / 2 - 0.003, BD / 2 - 0.003, 3)
R = np.clip(R - B, 0, 1)
rgba = np.stack([R, G, B, np.ones_like(R)], -1)[::-1].astype(np.float32)
img = bpy.data.images.new("pcb_masks", TW, TH, alpha=True, float_buffer=False)
img.colorspace_settings.name = "Non-Color"
img.pixels.foreach_set(rgba.ravel())
img.pack()

pcb = bpy.data.materials.new("pcb_top")
pcb.use_nodes = True
nt = pcb.node_tree
N, L = nt.nodes, nt.links
bsdf = N.get("Principled BSDF")
ti = N.new("ShaderNodeTexImage"); ti.image = img; ti.interpolation = "Cubic"
sep = N.new("ShaderNodeSeparateColor")
L.new(ti.outputs["Color"], sep.inputs["Color"])


def mixc(fac, a, b):
    m_ = N.new("ShaderNodeMix"); m_.data_type = "RGBA"
    L.new(fac, m_.inputs["Factor"])
    m_.inputs[6].default_value = (*a, 1)
    m_.inputs[7].default_value = (*b, 1)
    return m_


base_c = (0.006, 0.0075, 0.008)
c1 = mixc(sep.outputs["Red"], base_c, (0.014, 0.018, 0.019))
c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"
L.new(sep.outputs["Green"], c2.inputs["Factor"]); L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.75, 0.75, 0.72, 1)
c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"
L.new(sep.outputs["Blue"], c3.inputs["Factor"]); L.new(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (1.0, 0.76, 0.38, 1)
L.new(c3.outputs[2], bsdf.inputs["Base Color"])
rough = N.new("ShaderNodeMapRange")
L.new(sep.outputs["Red"], rough.inputs["Value"]); rough.inputs["To Min"].default_value = 0.5; rough.inputs["To Max"].default_value = 0.3
rmix = N.new("ShaderNodeMix"); rmix.data_type = "FLOAT"
L.new(sep.outputs["Blue"], rmix.inputs["Factor"]); L.new(rough.outputs["Result"], rmix.inputs[2]); rmix.inputs[3].default_value = 0.2
L.new(rmix.outputs[0], bsdf.inputs["Roughness"])
L.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
hsum = N.new("ShaderNodeMath"); hsum.operation = "ADD"
L.new(sep.outputs["Red"], hsum.inputs[0]); L.new(sep.outputs["Blue"], hsum.inputs[1])
bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.00005
L.new(hsum.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
if "Coat Weight" in bsdf.inputs:
    bsdf.inputs["Coat Weight"].default_value = 0.12
    bsdf.inputs["Coat Roughness"].default_value = 0.18

# ---------------------------------------------------------------- board
box("pcb_core", (BW, BD, BT), (0, 0, BZ + BT / 2), M["pcb_edge"], bev=0.0002)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, TOP + 0.00002))
top = bpy.context.active_object; top.name = "pcb_top"; top.scale = (BW, BD, 1)
top.data.materials.append(pcb)
for hx, hy in [(-0.145, 0.115), (0.08, 0.115), (-0.145, -0.115), (0.145, -0.115), (0.145, 0.04), (0.08, -0.03)]:
    cyl("standoff", 0.0028, BZ, (hx, hy, BZ / 2), M["nickel"], verts=6, bev=0.0002)
    cyl("screw", 0.0029, 0.0016, (hx, hy, TOP + 0.0008), M["steel"], verts=32)

# CPU socket + CPU with thermal paste
SX, SY = -0.035, 0.045
box("socket_frame", (0.066, 0.07, 0.004), (SX, SY, TOP + 0.002), M["steel"], 0.0004)
box("socket_plate", (0.058, 0.058, 0.0012), (SX, SY, TOP + 0.0046), M["steel"], 0.0003)
cyl("socket_lever", 0.0011, 0.07, (SX + 0.036, SY, TOP + 0.0045), M["steel"], rot=(math.pi / 2, 0, 0), verts=16)
box("cpu_sub", (0.0375, 0.045, 0.0012), (SX, SY, TOP + 0.0058), M["pcb_edge"], 0.0002)
box("cpu_ihs", (0.032, 0.034, 0.0032), (SX, SY, TOP + 0.0078), M["nickel"], 0.0012)
text("VELTRON", (SX, SY + 0.006, TOP + 0.0094), 0.0042, M["chip_black"], extrude=0.00001)
text("V-9 7900K", (SX, SY - 0.002, TOP + 0.0094), 0.0024, M["chip_black"], extrude=0.00001)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0042, location=(SX, SY, TOP + 0.0094), segments=48, ring_count=24)
paste = bpy.context.active_object; paste.name = "thermal_paste"; paste.scale = (1, 1, 0.42)
paste.data.materials.append(M["paste"]); [setattr(p, "use_smooth", True) for p in paste.data.polygons]

# VRM chokes + heatsinks
items = []
for i in range(10):
    items.append((-0.083, 0.012 + i * 0.0085, TOP + 0.003, 0.007, 0.007, 0.006))
for i in range(8):
    items.append((-0.075 + i * 0.0085, 0.087, TOP + 0.003, 0.007, 0.007, 0.006))
merged_boxes("chokes", items, M["choke"])


def finned_heatsink(name, size, loc, m, fins_axis="x", nfin=9):
    sx, sy, sz = size
    box(name + "_base", (sx, sy, sz * 0.35), (loc[0], loc[1], loc[2] + sz * 0.175), m, 0.0008)
    n = nfin
    for i in range(n):
        if fins_axis == "x":
            fx = loc[0] - sx / 2 + sx * (i + 0.5) / n
            box(f"{name}_fin{i}", (sx / n * 0.55, sy, sz * 0.65), (fx, loc[1], loc[2] + sz * 0.675), m, 0.0005)
        else:
            fy = loc[1] - sy / 2 + sy * (i + 0.5) / n
            box(f"{name}_fin{i}", (sx, sy / n * 0.55, sz * 0.65), (loc[0], fy, loc[2] + sz * 0.675), m, 0.0005)


finned_heatsink("vrm_left", (0.018, 0.082, 0.026), (-0.098, 0.052, TOP), M["dark_alu"], "y", 11)
finned_heatsink("vrm_top", (0.07, 0.018, 0.024), (-0.04, 0.104, TOP), M["dark_alu"], "x", 10)
# rear I/O shroud
box("io_shroud", (0.034, 0.13, 0.038), (-0.135, 0.054, TOP + 0.019), M["gunmetal"], 0.003)
box("io_shroud_inlay", (0.0008, 0.11, 0.024), (-0.1179, 0.054, TOP + 0.019), M["alu_brushed"], 0.0002)
text("VELTRON", (-0.1172, 0.054, TOP + 0.019), 0.0085, M["silk"], rot=(math.pi / 2, 0, math.pi / 2), extrude=0.00005)
box("cpu_8pin", (0.017, 0.009, 0.012), (-0.072, 0.116, TOP + 0.006), M["black_plastic"], 0.0006)

# DIMM slots (4) along y, right of CPU
DX0, DSP, DLEN, DY = 0.048, 0.0098, 0.137, 0.045
for i in range(4):
    x = DX0 + i * DSP
    box(f"dimm{i}", (0.0062, DLEN, 0.0085), (x, DY, TOP + 0.00425), M["slot_plastic"], 0.0006)
    for e in (-1, 1):
        box(f"latch{i}{e}", (0.0066, 0.006, 0.013), (x, DY + e * (DLEN / 2 + 0.002), TOP + 0.0065), M["grey_plastic"], 0.0008)


def ram_stick(name, x, z):
    h, ln = 0.034, 0.133
    box(name + "_pcb", (0.0012, ln, 0.03), (x, DY, z + 0.015), M["pcb_edge"], 0.0002)
    # gold contacts
    pins = [(x + sgn * 0.00065, DY - ln / 2 + 0.003 + k * 0.00083, z + 0.0018, 0.0001, 0.0006, 0.0034)
            for k in range(152) for sgn in (-1, 1) if abs(k - 76) > 1]
    merged_boxes(name + "_pins", pins, M["gold"])
    for sgn in (-1, 1):
        box(f"{name}_spreader{sgn}", (0.0016, ln - 0.002, h - 0.008), (x + sgn * 0.0015, DY, z + 0.004 + (h - 0.008) / 2), M["ram_heat"], 0.0005)
        box(f"{name}_accent{sgn}", (0.0004, ln - 0.03, 0.0035), (x + sgn * 0.0024, DY, z + h - 0.007), M["ram_accent"], 0.0001)
        text("VELTRON", (x + sgn * 0.0024, DY + 0.035, z + 0.017), 0.0048, M["silk"], rot=(math.pi / 2, 0, sgn * math.pi / 2), extrude=0.00002)
    box(name + "_top", (0.0046, ln - 0.004, 0.0025), (x, DY, z + h - 0.0035), M["ram_heat"], 0.0008)


ram_stick("ram_a", DX0 + DSP, TOP + 0.0055)        # installed (slot A2)
ram_stick("ram_b", DX0 + 3 * DSP, TOP + 0.0055)    # installed (slot B2)
ram_stick("ram_c", DX0, TOP + 0.0055 + 0.028)       # hovering: being inserted (A1)

# 24-pin ATX
box("atx24", (0.011, 0.052, 0.013), (0.137, 0.035, TOP + 0.0065), M["black_plastic"], 0.0006)
# PCIe slots + armour
for i, y in enumerate((-0.042, -0.098)):
    box(f"pcie{i}", (0.089, 0.0075, 0.011), (-0.045, y, TOP + 0.0055), M["slot_plastic"], 0.0006)
    if i == 0:
        box("pcie_armour", (0.091, 0.0088, 0.0118), (-0.045, y, TOP + 0.0058), M["steel"], 0.0007)
for i, y in enumerate((-0.07, -0.118)):
    box(f"pcie_x1_{i}", (0.025, 0.0062, 0.011), (-0.075, y + 0.008, TOP + 0.0055), M["slot_plastic"], 0.0006)
# M.2 heatsink
box("m2_heatsink", (0.084, 0.024, 0.006), (-0.01, -0.07, TOP + 0.003), M["gunmetal"], 0.0012)
for k in range(6):
    box(f"m2_groove{k}", (0.07, 0.0007, 0.0008), (-0.01, -0.079 + k * 0.0035, TOP + 0.0062), M["dark_alu"], 0)
# chipset heatsink
box("chipset_hs", (0.05, 0.045, 0.009), (0.085, -0.075, TOP + 0.0045), M["gunmetal"], 0.002)
text("VELTRON  Z890", (0.085, -0.075, TOP + 0.0091), 0.0042, M["silk"], extrude=0.00002)
# SATA ports
for k in range(4):
    box(f"sata{k}", (0.008, 0.0065, 0.009), (0.141, -0.04 - k * 0.0095, TOP + 0.0045), M["black_plastic"], 0.0005)
# CMOS battery
cyl("cmos", 0.01, 0.0032, (0.035, -0.105, TOP + 0.0016), M["steel"], verts=64, bev=0.0006)
# audio caps (gold) + polymer caps
for k in range(7):
    cyl(f"audio_cap{k}", 0.0032, 0.009, (-0.13 + (k % 4) * 0.008, -0.1 - (k // 4) * 0.009, TOP + 0.0045), M["gold"], verts=24)
for k in range(14):
    cyl(f"pcap{k}", 0.0026, 0.0075, (-0.087 + (k % 2) * 0.006, 0.01 + (k // 2) * 0.012, TOP + 0.00375), M["nickel"], verts=24)
# SMD swarm
smd = []
for _ in range(700):
    x, y = rnd.uniform(-0.145, 0.145), rnd.uniform(-0.115, 0.115)
    if (abs(x - SX) < 0.04 and abs(y - SY) < 0.04) or (0.04 < x < 0.09 and abs(y - DY) < 0.072) or x < -0.115:
        continue
    big = rnd.random() < 0.035
    sx, sy = (rnd.uniform(0.004, 0.009), rnd.uniform(0.004, 0.009)) if big else rnd.choice([(0.0016, 0.0008), (0.001, 0.0005), (0.002, 0.0012)])
    if rnd.random() < 0.5:
        sx, sy = sy, sx
    smd.append((x, y, TOP + 0.0004 + (0.0004 if big else 0), sx, sy, 0.0009 if big else 0.0005))
chips = [p for p in smd if p[3] > 0.003]
merged_boxes("smd_small", [p for p in smd if p[3] <= 0.003], M["smd_tan"])
merged_boxes("smd_ic", chips, M["chip_black"])

# ---------------------------------------------------------------- tower cooler (hovering, being lowered)
HOV = 0.042
CB = TOP + 0.0094 + HOV            # cooler base bottom z
box("cooler_base", (0.04, 0.04, 0.007), (SX, SY, CB + 0.0035), M["copper"], 0.001)
box("cooler_base_top", (0.044, 0.05, 0.006), (SX, SY, CB + 0.01), M["nickel"], 0.0015)
FIN_Z0, NF, PITCH = CB + 0.045, 62, 0.00215
fin = box("fin", (0.05, 0.126, 0.0004), (SX, SY, FIN_Z0), M["alu_brushed"], 0)
arr = fin.modifiers.new("arr", "ARRAY")
arr.count, arr.use_relative_offset, arr.use_constant_offset = NF, False, True
arr.constant_offset_displace = (0, 0, PITCH)
FIN_TOP = FIN_Z0 + NF * PITCH
box("cooler_cap", (0.054, 0.13, 0.008), (SX, SY, FIN_TOP + 0.004), M["ram_heat"], 0.002)
text("VELTRON", (SX, SY, FIN_TOP + 0.0081), 0.011, M["alu_brushed"], rot=(0, 0, math.pi / 2), extrude=0.00008)
for k, dy in enumerate((-0.021, -0.007, 0.007, 0.021)):
    for dx in (-0.012, 0.012):  # U-shaped pipes: two legs each
        cyl(f"hp{k}{dx}", 0.003, FIN_TOP - CB + 0.003, (SX + dx, SY + dy, CB + (FIN_TOP - CB) / 2 + 0.003), M["copper"], verts=24, bev=0)
        cyl(f"hpend{k}{dx}", 0.0031, 0.003, (SX + dx, SY + dy, FIN_TOP + 0.0095), M["nickel"], verts=24)
# fan on +x face
FX = SX + 0.025 + 0.0135
fz = FIN_Z0 + NF * PITCH / 2
fan_parts = []
box("fan_frame_l", (0.026, 0.006, 0.12), (FX, SY - 0.057, fz), M["black_plastic"], 0.0015)
box("fan_frame_r", (0.026, 0.006, 0.12), (FX, SY + 0.057, fz), M["black_plastic"], 0.0015)
box("fan_frame_t", (0.026, 0.12, 0.006), (FX, SY, fz + 0.057), M["black_plastic"], 0.0015)
box("fan_frame_b", (0.026, 0.12, 0.006), (FX, SY, fz - 0.057), M["black_plastic"], 0.0015)
for cx, cy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
    box("fan_corner", (0.026, 0.016, 0.016), (FX, SY + cy * 0.052, fz + cx * 0.052), M["black_plastic"], 0.0015)
    cyl("fan_pad", 0.006, 0.002, (FX + 0.0135, SY + cy * 0.052, fz + cx * 0.052), M["rubber"], rot=(0, math.pi / 2, 0), verts=24)
cyl("fan_hub", 0.019, 0.02, (FX, SY, fz), M["black_plastic"], rot=(0, math.pi / 2, 0), verts=64, bev=0.002)
text("VELTRON", (FX + 0.0102, SY, fz), 0.0055, M["silk"], rot=(math.pi / 2, 0, math.pi / 2), extrude=0.00002)
def fan_rotor(name, cx, cy, cz, n_bl, r_hub, r_tip, depth, m, axis="x", span=0.62, sweep=0.5, pitch=0.9, camber=0.0025):
    """Curved, swept, twisted fan blades as one mesh (+Solidify)."""
    v, f, NU, NV = [], [], 14, 10
    for b in range(n_bl):
        base = b * 2 * math.pi / n_bl
        o = len(v)
        for i in range(NU):
            u = i / (NU - 1)
            r = r_hub + u * (r_tip - r_hub)
            sp = span * (0.75 + 0.45 * u) * 2 * math.pi / n_bl
            sw = sweep * u * u
            tw = pitch * (1.15 - 0.45 * u)          # twist: steeper at the hub
            for j in range(NV):
                w = j / (NV - 1)
                th = base + sw + (w - 0.5) * sp
                ax = (w - 0.5) * depth * math.sin(tw) * 0.9 + camber * math.sin(math.pi * w)
                p_ = (r * math.cos(th), r * math.sin(th))
                v.append((cx + ax, cy + p_[0], cz + p_[1]) if axis == "x" else (cx + p_[0], cy + p_[1], cz + ax))
        for i in range(NU - 1):
            for j in range(NV - 1):
                a_ = o + i * NV + j
                f.append((a_, a_ + 1, a_ + NV + 1, a_ + NV))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    ob = link(bpy.data.objects.new(name, me)); ob.data.materials.append(m)
    for pl in ob.data.polygons:
        pl.use_smooth = True
    so = ob.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.0011; so.offset = 0
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    return ob


fan_rotor("fan_rotor", FX, SY, fz, 9, 0.0185, 0.0555, 0.02, M["fan_blade"])
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.0585, depth=0.025, location=(FX, SY, fz), rotation=(0, math.pi / 2, 0), end_fill_type="NOTHING")
ven = bpy.context.active_object; ven.name = "fan_venturi"; ven.data.materials.append(M["black_plastic"])
for pl in ven.data.polygons:
    pl.use_smooth = True
sv = ven.modifiers.new("sol", "SOLIDIFY"); sv.thickness = 0.0025
for k in range(4):  # struts at back side
    a = math.pi / 4 + k * math.pi / 2
    box("strut", (0.002, 0.004, 0.08), (FX - 0.011, SY + 0.036 * math.cos(a), fz + 0.036 * math.sin(a)), M["black_plastic"], 0.0005, rot=(a + math.pi / 2, 0, 0))
# mounting bracket legs (spring screws) below base
for dx in (-0.026, 0.026):
    box("mount_bar", (0.006, 0.07, 0.003), (SX + dx, SY, CB + 0.008), M["steel"], 0.0006)

# ---------------------------------------------------------------- GPU lying on desk behind (context, defocused)
GX, GY = -0.06, 0.29
box("gpu_pcb", (0.31, 0.12, 0.0016), (GX, GY, 0.0009), M["pcb_edge"], 0.0003)
box("gpu_shroud", (0.32, 0.128, 0.045), (GX, GY, 0.0245), M["gpu_shroud"], 0.006)
box("gpu_backplate_stripe", (0.30, 0.004, 0.0006), (GX, GY - 0.05, 0.0471), M["alu_brushed"], 0.0002)
box("gpu_bracket", (0.0012, 0.12, 0.05), (GX - 0.163, GY, 0.025), M["steel"], 0.0003)
for i, fx in enumerate((-0.1, 0.0, 0.1)):
    cyl(f"gpu_fan_ring{i}", 0.044, 0.004, (GX + fx, GY, 0.0475), M["gunmetal"], verts=64, bev=0.0008)
    cyl(f"gpu_fan_hub{i}", 0.014, 0.004, (GX + fx, GY, 0.049), M["black_plastic"], verts=48, bev=0.0008)
    fan_rotor(f"gpu_rotor{i}", GX + fx, GY, 0.048, 11, 0.014, 0.042, 0.006, M["fan_blade"], axis="z", pitch=0.7)
text("VELTRON", (GX + 0.13, GY - 0.05, 0.0475), 0.008, M["silk"], extrude=0.00003)
# loose screws on the desk (assembly context)
for k, (x, y) in enumerate([(0.2, -0.11), (0.215, -0.085), (0.19, -0.14)]):
    cyl(f"loose_screw{k}", 0.0028, 0.0014, (x, y, 0.0007), M["steel"], verts=32)
    cyl(f"loose_thread{k}", 0.0016, 0.006, (x + 0.003, y, 0.0016), M["steel"], rot=(0, math.pi / 2, 0.4 * k), verts=16)

# ---------------------------------------------------------------- environment
desk_m = bpy.data.materials.new("desk")
desk_m.use_nodes = True
dn = desk_m.node_tree.nodes
db = dn.get("Principled BSDF")
noise = dn.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 18; noise.inputs["Detail"].default_value = 8
ramp = dn.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.006, 0.007, 0.009, 1); ramp.color_ramp.elements[1].color = (0.016, 0.018, 0.021, 1)
desk_m.node_tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
desk_m.node_tree.links.new(ramp.outputs["Color"], db.inputs["Base Color"])
rmap = dn.new("ShaderNodeMapRange"); rmap.inputs["To Min"].default_value = 0.55; rmap.inputs["To Max"].default_value = 0.85
desk_m.node_tree.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
desk_m.node_tree.links.new(rmap.outputs["Result"], db.inputs["Roughness"])
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
bpy.context.active_object.data.materials.append(desk_m)
# backdrop glow (living background: dark base + tinted centre glow)
bg = bpy.data.materials.new("backdrop")
bg.use_nodes = True
bn, bl_ = bg.node_tree.nodes, bg.node_tree.links
for n_ in list(bn):
    bn.remove(n_)
outn = bn.new("ShaderNodeOutputMaterial")
em = bn.new("ShaderNodeEmission")
grad = bn.new("ShaderNodeTexGradient"); grad.gradient_type = "SPHERICAL"
tc = bn.new("ShaderNodeTexCoord")
mp = bn.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
cr = bn.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (0.006, 0.0075, 0.01, 1)
cr.color_ramp.elements[1].color = (0.022, 0.036, 0.052, 1)
cr.color_ramp.elements[1].position = 0.85
bl_.new(tc.outputs["Object"], mp.inputs["Vector"]); bl_.new(mp.outputs["Vector"], grad.inputs["Vector"])
bl_.new(grad.outputs["Fac"], cr.inputs["Fac"]); bl_.new(cr.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 1.0
bl_.new(em.outputs["Emission"], outn.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.35, 1.4, 0.45), rotation=(math.radians(90), 0, math.radians(-18)))
bd = bpy.context.active_object; bd.scale = (3.2, 1.8, 1); bd.data.materials.append(bg)
bd.visible_shadow = False
# floating dust motes (bokeh)
for k in range(55):
    p = Vector((rnd.uniform(-0.6, 0.5), rnd.uniform(-0.05, 1.1), rnd.uniform(0.04, 0.55)))
    bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.00025, 0.0007), location=p, subdivisions=1)
    o = bpy.context.active_object
    o.data.materials.append(M["dust"] if rnd.random() < 0.6 else M["dust_cool"])
    o.visible_shadow = False

world = bpy.data.worlds.new("w"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.002, 0.0028, 0.004, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0


def area(name, loc, target, size, power, color, shape="RECTANGLE", sy=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape, ld.size, ld.energy, ld.color = shape, size, power, color
    if sy:
        ld.size_y = sy
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


tgt = (SX + 0.01, SY - 0.01, 0.06)
area("key", (-0.32, -0.30, 0.58), tgt, 0.45, 14, (1.0, 0.88, 0.76), sy=0.3)
area("fill", (0.6, -0.45, 0.16), tgt, 0.5, 1.6, (0.75, 0.85, 1.0))
area("rim_cool", (0.3, 0.6, 0.36), tgt, 0.08, 20, (0.5, 0.72, 1.0), sy=0.8)
area("rim_warm", (-0.55, 0.3, 0.26), tgt, 0.08, 12, (1.0, 0.7, 0.42), sy=0.7)
area("fin_graze", (-0.28, -0.12, 0.2), (SX, SY, 0.15), 0.05, 5, (0.9, 0.95, 1.0), sy=0.35)
area("top_strip", (SX - 0.05, SY - 0.1, 0.6), (SX, SY, 0.0), 0.03, 6, (1.0, 0.97, 0.93), sy=0.45)

# ---------------------------------------------------------------- camera
cd = bpy.data.cameras.new("cam")
cd.lens, cd.sensor_width = 50, 36
cam = link(bpy.data.objects.new("cam", cd))
cam.location = (0.50, -0.50, 0.36)
look = Vector((SX + 0.03, SY - 0.01, 0.112))
cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.rotation_euler.y += math.radians(-2.0)  # slight dutch for energy
cd.dof.use_dof = True
cd.dof.focus_distance = (Vector((SX + 0.01, SY - 0.005, TOP + 0.03)) - cam.location).length
cd.dof.aperture_fstop = 4.0
sc.camera = cam

# ---------------------------------------------------------------- render settings
sc.render.engine = "CYCLES"
cy = sc.cycles
cy.samples = SAMPLES
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.008
cy.use_denoising = True
try:
    cy.denoiser = "OPENIMAGEDENOISE"
except TypeError:
    pass
cy.max_bounces, cy.glossy_bounces, cy.diffuse_bounces, cy.transmission_bounces = 8, 5, 3, 4
cy.caustics_reflective = cy.caustics_refractive = False
cy.sample_clamp_indirect = 4.0
cy.blur_glossy = 0.5
if os.environ.get("GPU") == "1":
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "METAL"
    pr.get_devices()
    for d in pr.devices:
        d.use = True
    cy.device = "GPU"
else:
    cy.device = "CPU"
W, H = {"preview": (960, 540), "half": (1920, 1080), "4k": (3840, 2160)}[RES]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.view_settings.view_transform = "AgX"
for look_name in ("AgX - Medium High Contrast", "Medium High Contrast"):
    try:
        sc.view_settings.look = look_name
        break
    except TypeError:
        continue
sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_depth = "16"
sc.render.filepath = OUT
if os.environ.get("SAVE_BLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE_BLEND"])
print(f"RENDER {W}x{H} samples={SAMPLES} -> {OUT}", flush=True)
bpy.ops.render.render(write_still=True)
print("DONE", OUT, flush=True)
