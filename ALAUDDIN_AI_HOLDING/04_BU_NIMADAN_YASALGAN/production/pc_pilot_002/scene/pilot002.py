"""Bu nimadan yasalgan? — PC pilot 002 — premium photoreal assembly (Blender 5.3 Cycles).

Run on the Mac:  Blender -b -P pilot002.py -- (env vars below)
  MODE   = hero | anim | still        (hero: frame 1 with hero camera; anim: render FRAMES; still: FRAME with CAM)
  RES    = preview | half | 4k
  SAMPLES= int
  FRAMES = "a-b" (anim)   FRAME = int (still)   CAM = camera name (still)
  OUT    = output path (file for hero/still, prefix dir for anim)
  SAVE_BLEND = path (optional)
World axes = case lying on its side: X = tower height (+X top), Y = tower depth (+Y rear), Z up (open side).
Real dimensions in metres (sources in docs/research.md). Fictional brand VELTRON only.
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Quaternion, Vector, Matrix

MODE = os.environ.get("MODE", "hero")
RES = os.environ.get("RES", "preview")
SAMPLES = int(os.environ.get("SAMPLES", "64"))
OUT = os.environ.get("OUT", "/tmp/p002.png")
FONT = os.environ.get("FONT", os.path.expanduser("~/AgentOfis/pc_video/fonts/Montserrat-Black.ttf"))
FONT_MED = FONT.replace("Black", "Bold")
rnd = random.Random(2026)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, 390
COL = sc.collection

# ============================================================== helpers
def mat(name, base, rough=0.5, metal=0.0, aniso=0.0, coat=0.0, emit=None, emit_s=0.0, spec=0.5, coat_r=0.1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in (("Anisotropic", aniso), ("Coat Weight", coat), ("Specular IOR Level", spec), ("Coat Roughness", coat_r)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_s
    return m


def add_noise_bump(m, scale=900.0, strength=0.06, rough_var=None):
    """Micro surface (powder coat, anodising) via noise bump; optional roughness variation."""
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = 0.00002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if rough_var:
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough_var
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def brushed(m, axis_scale=(1.0, 1.0, 400.0), strength=0.04):
    """Anisotropic brushed metal: stretched noise -> bump + roughness."""
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (axis_scale[0] * 2, axis_scale[1] * 2, axis_scale[2])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60
    nz.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = 0.00001
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def link(o, parent=None):
    COL.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None), parent)
    o.empty_display_size = 0.01
    o.location = loc
    return o


def bevel(o, w=0.0006, seg=3):
    md = o.modifiers.new("bev", "BEVEL")
    md.width, md.segments, md.limit_method = w, seg, "ANGLE"
    md.harden_normals = False
    return o


def box(name, size, loc, m, bev=0.0006, rot=(0, 0, 0), parent=None, seg=3):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = (s / 2 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    me.update()
    o = link(bpy.data.objects.new(name, me), parent)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    if bev:
        bevel(o, min(bev, min(size) * 0.45), seg)
    return o


def cyl(name, r, h, loc, m, rot=(0, 0, 0), verts=48, bev=0.0004, parent=None, fill=True):
    me = bpy.data.meshes.new(name)
    v, f = [], []
    for i in range(verts):
        a = 2 * math.pi * i / verts
        v += [(r * math.cos(a), r * math.sin(a), -h / 2), (r * math.cos(a), r * math.sin(a), h / 2)]
    for i in range(verts):
        j = (i + 1) % verts
        f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    if fill:
        f.append(tuple(2 * i for i in reversed(range(verts))))
        f.append(tuple(2 * i + 1 for i in range(verts)))
    me.from_pydata(v, [], f)
    me.update()
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    o = link(bpy.data.objects.new(name, me), parent)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    if bev:
        bevel(o, min(bev, r * 0.3, h * 0.3), 2)
    return o


def text(s, loc, size, m, rot=(0, 0, 0), extrude=0.00005, align="CENTER", parent=None, font=None):
    cu = bpy.data.curves.new("t_" + s[:10], "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, extrude, align, "CENTER"
    fp = font or FONT
    if os.path.exists(fp):
        cu.font = bpy.data.fonts.load(fp, check_existing=True)
    o = link(bpy.data.objects.new("t_" + s[:10], cu), parent)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    return o


def merged_boxes(name, items, m, parent=None):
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
    o = link(bpy.data.objects.new(name, me), parent)
    o.data.materials.append(m)
    return o


def frame_box(name, outer, inner, h, loc, m, parent=None, bev=0.0004):
    """Rectangular ring (4 boxes): outer (sx,sy), inner (ix,iy)."""
    ox, oy = outer
    ix, iy = inner
    e = empty(name, loc, parent)
    wx, wy = (ox - ix) / 2, (oy - iy) / 2
    box(name + "_a", (ox, wy, h), (0, (oy - wy) / 2, 0), m, bev, parent=e)
    box(name + "_b", (ox, wy, h), (0, -(oy - wy) / 2, 0), m, bev, parent=e)
    box(name + "_c", (wx, iy, h), ((ox - wx) / 2, 0, 0), m, bev, parent=e)
    box(name + "_d", (wx, iy, h), (-(ox - wx) / 2, 0, 0), m, bev, parent=e)
    return e


def tube_path(name, pts, r, m, parent=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, res
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    o = link(bpy.data.objects.new(name, cu), parent)
    o.data.materials.append(m)
    return o


def bezier_pts(ctrl, n=60):
    """Catmull-Rom through control points -> smooth polyline."""
    P = [Vector(c) for c in ctrl]
    P = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return out


def frames_along(pts):
    """Parallel-transport frames along polyline."""
    T = []
    for i in range(len(pts)):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        T.append((b - a).normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = [T[0].cross(up).normalized()]
    for i in range(1, len(pts)):
        n = N[-1] - T[i] * N[-1].dot(T[i])
        N.append(n.normalized() if n.length > 1e-6 else N[-1])
    B = [T[i].cross(N[i]) for i in range(len(pts))]
    return T, N, B


# ============================================================== materials
M = {
    "pcb_edge": mat("pcb_edge", (0.04, 0.036, 0.03), 0.6),
    "pcb_dark": mat("pcb_dark", (0.008, 0.009, 0.010), 0.45, coat=0.2),
    "pcb_ram": mat("pcb_ram", (0.01, 0.03, 0.022), 0.45, coat=0.25),
    "pcb_ssd": mat("pcb_ssd", (0.006, 0.008, 0.012), 0.42, coat=0.3),
    "black_plastic": add_noise_bump(mat("black_plastic", (0.014, 0.014, 0.015), 0.45), 1500, 0.04, (0.38, 0.5)),
    "gloss_plastic": mat("gloss_plastic", (0.01, 0.01, 0.011), 0.18, coat=0.4),
    "slot_plastic": mat("slot_plastic", (0.022, 0.023, 0.026), 0.32),
    "socket_plastic": mat("socket_plastic", (0.03, 0.028, 0.025), 0.4),
    "grey_plastic": mat("grey_plastic", (0.2, 0.205, 0.21), 0.38),
    "white_plastic": mat("white_plastic", (0.7, 0.7, 0.68), 0.35),
    "gunmetal": brushed(mat("gunmetal", (0.17, 0.175, 0.185), 0.3, 1.0, 0.6)),
    "dark_alu": add_noise_bump(mat("dark_alu", (0.045, 0.047, 0.052), 0.34, 1.0, 0.3), 2000, 0.03),
    "alu_brushed": brushed(mat("alu_brushed", (0.88, 0.89, 0.9), 0.18, 1.0, 0.8)),
    "alu_fin": mat("alu_fin", (0.9, 0.91, 0.92), 0.3, 1.0),
    "nickel": brushed(mat("nickel", (0.8, 0.78, 0.74), 0.16, 1.0, 0.4), strength=0.02),
    "nickel_mirror": mat("nickel_mirror", (0.85, 0.83, 0.8), 0.06, 1.0),
    "copper": mat("copper", (0.95, 0.58, 0.40), 0.16, 1.0),
    "gold": mat("gold", (1.0, 0.78, 0.38), 0.2, 1.0),
    "steel": brushed(mat("steel", (0.62, 0.63, 0.65), 0.28, 1.0, 0.5)),
    "steel_dark": mat("steel_dark", (0.2, 0.2, 0.21), 0.35, 1.0),
    "chip_black": add_noise_bump(mat("chip_black", (0.02, 0.02, 0.022), 0.6), 3000, 0.05),
    "smd_tan": mat("smd_tan", (0.36, 0.27, 0.17), 0.5),
    "smd_dark": mat("smd_dark", (0.06, 0.06, 0.065), 0.45),
    "choke": mat("choke", (0.07, 0.07, 0.075), 0.45, 0.4),
    "silk": mat("silk", (0.85, 0.85, 0.82), 0.55),
    "label": mat("label", (0.32, 0.33, 0.34), 0.5, 0.3),
    "ink": mat("ink", (0.01, 0.01, 0.012), 0.5),
    "paste": mat("paste", (0.5, 0.51, 0.53), 0.34, 0.3, coat=0.3),
    "fan_blade": mat("fan_blade", (0.025, 0.026, 0.029), 0.4),
    "rubber": mat("rubber", (0.03, 0.03, 0.03), 0.8),
    "rubber_grommet": mat("rubber_grommet", (0.02, 0.02, 0.02), 0.65),
    "ram_heat": brushed(mat("ram_heat", (0.16, 0.165, 0.175), 0.26, 1.0, 0.5)),
    "ram_accent": brushed(mat("ram_accent", (0.72, 0.73, 0.75), 0.18, 1.0, 0.7)),
    "gpu_shroud": add_noise_bump(mat("gpu_shroud", (0.05, 0.052, 0.057), 0.36, 0.7), 1800, 0.04),
    "case_coat": add_noise_bump(mat("case_coat", (0.016, 0.017, 0.019), 0.55), 2500, 0.12, (0.5, 0.62)),
    "sleeve": mat("sleeve", (0.012, 0.012, 0.013), 0.55),
    "pin_metal": mat("pin_metal", (0.85, 0.8, 0.65), 0.25, 1.0),
    "led_white": mat("led_white", (1, 1, 1), 0.3, emit=(0.85, 0.92, 1.0), emit_s=6.0),
    "mesh_dark": mat("mesh_dark", (0.02, 0.02, 0.022), 0.5, 0.6),
}

# braided sleeve: wave texture bump
_m = M["sleeve"]
_nt = _m.node_tree
_wv = _nt.nodes.new("ShaderNodeTexWave")
_wv.inputs["Scale"].default_value = 900
_wv.inputs["Distortion"].default_value = 2
_wv.inputs["Detail"].default_value = 3
_bp = _nt.nodes.new("ShaderNodeBump")
_bp.inputs["Strength"].default_value = 0.35
_bp.inputs["Distance"].default_value = 0.0001
_nt.links.new(_wv.outputs["Fac"], _bp.inputs["Height"])
_nt.links.new(_bp.outputs["Normal"], _nt.nodes["Principled BSDF"].inputs["Normal"])


def masked_material(name, mask, c0, c1, r0, r1, m0, m1, bump=0.0, coat=0.0):
    """Material from a numpy mask (H,W) in [0,1]: mixes two PBR looks."""
    H, W = mask.shape
    img = bpy.data.images.new(name + "_mask", W, H, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.stack([mask, mask, mask, np.ones_like(mask)], -1)[::-1].astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    ti.interpolation = "Cubic"
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(ti.outputs["Color"], mx.inputs["Factor"])
    mx.inputs[6].default_value = (*c0, 1)
    mx.inputs[7].default_value = (*c1, 1)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    for inp, a, c in (("Roughness", r0, r1), ("Metallic", m0, m1)):
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = a, c
        nt.links.new(ti.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs[inp])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.00004
        nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.15
    return m


def textured_plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new(name)
    sx, sy = size[0] / 2, size[1] / 2
    me.from_pydata([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.update()
    o = link(bpy.data.objects.new(name, me), parent)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    return o


# ============================================================== MOTHERBOARD (ATX 305 x 244)
BW, BD, BT = 0.305, 0.244, 0.0016
TOP = BT  # local: board bottom at z=0


def pcb_texture(W=4096, H=3277):
    """Traces (organised buses), vias, silkscreen.  R=copper traces, G=silk, B=gold pads."""
    R = np.zeros((H, W), np.float32)
    G = np.zeros((H, W), np.float32)
    Bm = np.zeros((H, W), np.float32)
    s = W / 4096
    tx = lambda u: int((u + BW / 2) / BW * W)
    ty = lambda v: int((BD / 2 - v) / BD * H)
    def line(a, x0, y0, x1, y1, w):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        xs = np.linspace(x0, x1, n).astype(int)
        ys = np.linspace(y0, y1, n).astype(int)
        for dx in range(-w, w + 1):
            for dy in range(-w, w + 1):
                xx = np.clip(xs + dx, 0, W - 1)
                yy = np.clip(ys + dy, 0, H - 1)
                a[yy, xx] = 1
    # memory bus: from socket to DIMMs, many parallel traces with 45° jogs
    def bus(x0, y0, x1, y1, n, sp, w, jog=0.5):
        for k in range(n):
            ox = k * sp
            xm = x0 + (x1 - x0) * jog
            line(R, x0, y0 + ox, xm, y0 + ox, w)
            line(R, xm, y0 + ox, xm + abs(y1 - y0 - ox) * 0, y1 + ox, w)
            line(R, xm, y1 + ox, x1, y1 + ox, w)
    # buses from socket region to DIMMs (DIMMs at v -0.03..-0.06, socket at (0.075, 0.025))
    for k in range(28):
        y0 = ty(0.0 - k * 0.0011)
        x0 = tx(0.04 + (k % 3) * 0.001)
        line(R, x0, y0, tx(0.005), y0, max(1, int(1.6 * s)))
    for k in range(40):
        y = ty(-0.024 - k * 0.0011)
        line(R, tx(0.0), y, tx(0.145), y, max(1, int(1.4 * s)))
    # PCIe lanes from socket down to slot (u -0.03), along u with jog
    for k in range(32):
        v = 0.02 + k * 0.0026
        line(R, tx(0.04), ty(v), tx(-0.01), ty(v), max(1, int(1.6 * s)))
        line(R, tx(-0.01), ty(v), tx(-0.02), ty(v + 0.004), max(1, int(1.6 * s)))
    # random routed buses elsewhere
    DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    for _ in range(260):
        x, y = rnd.randrange(W), rnd.randrange(H)
        n, sp, w = rnd.randint(4, 14), max(3, int(8 * s)), max(1, int(1.5 * s))
        d = rnd.choice(DIRS)
        segs = []
        for _k in range(rnd.randint(2, 4)):
            ln = int(rnd.randint(80, 600) * s)
            segs.append((d, ln))
            d = (d[1], d[0]) if rnd.random() < 0.5 else (-d[1], -d[0])
        for k in range(n):
            px, py = x - d[1] * k * sp, y + d[0] * k * sp
            for (dx, dy), ln in segs:
                nx, ny = px + dx * ln, py + dy * ln
                line(R, px, py, nx, ny, w)
                px, py = nx + d[1] * 0, ny
            if 0 <= px < W and 0 <= py < H:
                rr = max(1, int(2 * s))
                Bm[max(0, py - rr):py + rr, max(0, px - rr):px + rr] = 0.6
    # vias (tiny rings, sparse, in fields near chips)
    yy, xx = np.mgrid[-6:7, -6:7]
    ring = (((xx ** 2 + yy ** 2) <= 12) & ((xx ** 2 + yy ** 2) >= 4)).astype(np.float32)
    for _ in range(int(380)):
        cx, cy = rnd.randrange(8, W - 8), rnd.randrange(8, H - 8)
        Bm[cy - 6:cy + 7, cx - 6:cx + 7] = np.maximum(Bm[cy - 6:cy + 7, cx - 6:cx + 7], ring * 0.85)
    # silkscreen: component outlines + reference designators as short ticks
    def silk_rect(u0, v0, u1, v1, t=2):
        a, b_, c, d = tx(u0), ty(v1), tx(u1), ty(v0)
        t = max(1, int(t * s))
        G[b_:d, a:a + t] = G[b_:d, c - t:c] = 1
        G[b_:b_ + t, a:c] = G[d - t:d, a:c] = 1
    for _ in range(30):
        cu, cv = rnd.uniform(-0.145, 0.145), rnd.uniform(-0.115, 0.115)
        w_, h_ = rnd.uniform(0.0008, 0.0025), rnd.uniform(0.0006, 0.002)
        silk_rect(cu - w_, cv - h_, cu + w_, cv + h_, 1.0)
    silk_rect(-BW / 2 + 0.002, -BD / 2 + 0.002, BW / 2 - 0.002, BD / 2 - 0.002, 3)
    # mounting holes gold rings
    for (hu, hv) in HOLES:
        X, Y = tx(hu), ty(hv)
        rr = int(44 * s)
        y2, x2 = np.mgrid[-rr:rr + 1, -rr:rr + 1]
        d2 = x2 ** 2 + y2 ** 2
        Bm[Y - rr:Y + rr + 1, X - rr:X + rr + 1] = np.maximum(Bm[Y - rr:Y + rr + 1, X - rr:X + rr + 1], ((d2 <= rr * rr) & (d2 >= (rr * 0.5) ** 2)) * 1.0)
    R = np.clip(R - Bm, 0, 1)
    return R, G, Bm


HOLES = [(0.145, 0.114), (0.145, -0.045), (0.145, -0.114), (0.03, 0.114), (0.03, -0.085),
         (-0.11, 0.114), (-0.11, -0.03), (-0.14, -0.114), (-0.14, 0.04)]
SOCK = (0.075, 0.025)          # socket centre (u,v)
DIMM_U, DIMM_V = 0.072, [-0.030, -0.0395, -0.049, -0.0585]
DIMM_LEN = 0.1395
PCIE_U, PCIE_V0, PCIE_V1 = -0.03, 0.017, 0.106
M2 = (0.003, 0.058)            # connector position (u, v); SSD extends towards -v
ATX24 = (0.07, -0.111)
EPS = (0.146, 0.072)


def build_motherboard(parent):
    W, H = (4096, 3277) if RES == "4k" else (2560, 2048)
    R, G, Bm = pcb_texture(W, H)
    rgba = np.stack([R, G, Bm, np.ones_like(R)], -1)[::-1].astype(np.float32)
    img = bpy.data.images.new("pcb_masks", W, H, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    m = bpy.data.materials.new("pcb_top")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N.get("Principled BSDF")
    ti = N.new("ShaderNodeTexImage"); ti.image = img; ti.interpolation = "Cubic"
    sep = N.new("ShaderNodeSeparateColor")
    L.new(ti.outputs["Color"], sep.inputs["Color"])
    def mix(fac, a, bcol):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"
        L.new(fac, x.inputs["Factor"])
        if isinstance(a, tuple):
            x.inputs[6].default_value = (*a, 1)
        else:
            L.new(a, x.inputs[6])
        x.inputs[7].default_value = (*bcol, 1)
        return x.outputs[2]
    c = mix(sep.outputs["Red"], (0.011, 0.012, 0.013), (0.03, 0.034, 0.036))
    c = mix(sep.outputs["Green"], c, (0.32, 0.32, 0.31))
    c = mix(sep.outputs["Blue"], c, (1.0, 0.77, 0.4))
    L.new(c, b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.55; rr.inputs["To Max"].default_value = 0.35
    L.new(sep.outputs["Red"], rr.inputs["Value"])
    rm = N.new("ShaderNodeMix"); rm.data_type = "FLOAT"
    L.new(sep.outputs["Blue"], rm.inputs["Factor"]); L.new(rr.outputs["Result"], rm.inputs[2]); rm.inputs[3].default_value = 0.22
    L.new(rm.outputs[0], b.inputs["Roughness"])
    L.new(sep.outputs["Blue"], b.inputs["Metallic"])
    hs = N.new("ShaderNodeMath"); hs.operation = "ADD"
    L.new(sep.outputs["Red"], hs.inputs[0]); L.new(sep.outputs["Blue"], hs.inputs[1])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.00004
    L.new(hs.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.1
    b.inputs["Coat Roughness"].default_value = 0.35

    mb = parent
    box("pcb_core", (BW, BD, BT), (0, 0, BT / 2), M["pcb_edge"], 0.0002, parent=mb)
    textured_plane("pcb_top", (BW, BD), (0, 0, TOP + 0.00002), m, parent=mb)
    for hu, hv in HOLES:
        cyl("mb_screw", 0.0028, 0.0018, (hu, hv, TOP + 0.0009), M["steel"], verts=32, parent=mb)
        cyl("mb_screw_slot", 0.0019, 0.0003, (hu, hv, TOP + 0.0019), M["steel_dark"], verts=6, bev=0, parent=mb)

    su, sv = SOCK
    # ---- LGA socket: plastic body, contact field, ILM frame, load plate (hinged), lever
    box("socket_body", (0.050, 0.058, 0.0028), (su, sv, TOP + 0.0014), M["socket_plastic"], 0.0004, parent=mb)
    # contact field (dense gold dot grid on dark)
    n = 768
    yy, xx = np.mgrid[0:n, 0:n]
    pitch = 20
    dots = ((((xx % pitch) - pitch / 2) ** 2 + ((yy % pitch) - pitch / 2) ** 2) < (pitch * 0.28) ** 2).astype(np.float32)
    hole = (np.abs(xx - n / 2) < n * 0.17) & (np.abs(yy - n / 2) < n * 0.2)
    dots[hole] = 0
    pm = masked_material("socket_pins", dots, (0.02, 0.019, 0.018), (1.0, 0.8, 0.45), 0.5, 0.2, 0.0, 1.0, bump=0.5)
    textured_plane("socket_pins", (0.040, 0.040), (su, sv, TOP + 0.0029), pm, rot=(0, 0, math.pi / 2), parent=mb)
    # ILM stiffener frame (steel), with 4 screws
    frame_box("ilm_frame", (0.068, 0.076), (0.052, 0.060), 0.0012, (su, sv, TOP + 0.0006), M["steel"], parent=mb)
    for dx in (-0.03, 0.03):
        for dy in (-0.034, 0.034):
            cyl("ilm_screw", 0.0022, 0.0016, (su + dx, sv + dy, TOP + 0.0016), M["steel_dark"], verts=24, parent=mb)
    # load plate: hinge at u = su - 0.026 ; plate extends +u
    hinge = empty("loadplate_hinge", (su - 0.026, sv, TOP + 0.0035), mb)
    lp = frame_box("loadplate", (0.052, 0.052), (0.0385, 0.0385), 0.0008, (0.026, 0, 0), M["steel"], parent=hinge)
    box("loadplate_tongue", (0.008, 0.012, 0.0008), (0.054, 0, 0.0), M["steel"], 0.0003, parent=hinge)
    # lever: rod along v at u = su + 0.033, rotates around its own axis (v)
    lever = empty("lever_pivot", (su + 0.033, sv - 0.03, TOP + 0.0025), mb)
    cyl("lever_rod", 0.0009, 0.062, (0, 0.031, 0), M["steel"], rot=(math.pi / 2, 0, 0), verts=16, bev=0.0002, parent=lever)
    box("lever_hook", (0.0018, 0.004, 0.0018), (-0.0016, 0.044, 0.0), M["steel"], 0.0003, parent=lever)
    arm = empty("lever_arm", (0, 0, 0), lever)
    cyl("lever_handle", 0.0011, 0.016, (0.008, -0.0005, 0), M["steel"], rot=(0, math.pi / 2, 0), verts=16, bev=0.0003, parent=arm)
    cyl("lever_grip", 0.0016, 0.006, (0.0175, -0.0005, 0), M["black_plastic"], rot=(0, math.pi / 2, 0), verts=24, parent=arm)
    sock_parts = {"hinge": hinge, "lever": lever}

    # ---- VRM: chokes, power stages, finned heatsinks
    items = []
    for i in range(12):
        items.append((0.128 - 0.0, -0.02 + i * 0.0072 - 0.0 if False else -0.022 + i * 0.0072, 0, 0, 0, 0))
    chokes = []
    for i in range(11):
        chokes.append((0.118, -0.018 + i * 0.0072, TOP + 0.003, 0.0064, 0.0064, 0.006))
    for i in range(9):
        chokes.append((0.03 + i * 0.0085, 0.064, TOP + 0.003, 0.0064, 0.0064, 0.006))
    merged_boxes("chokes", chokes, M["choke"], mb)
    def heatsink(name, size, loc, nfin, axis):
        sx, sy, sz = size
        e = empty(name, loc, mb)
        box(name + "_base", (sx, sy, sz * 0.3), (0, 0, sz * 0.15), M["dark_alu"], 0.001, parent=e)
        fins = []
        for i in range(nfin):
            if axis == "u":
                fx = -sx / 2 + sx * (i + 0.5) / nfin
                fins.append((fx, 0, sz * 0.62, sx / nfin * 0.5, sy, sz * 0.64))
            else:
                fy = -sy / 2 + sy * (i + 0.5) / nfin
                fins.append((0, fy, sz * 0.62, sx, sy / nfin * 0.5, sz * 0.64))
        o = merged_boxes(name + "_fins", fins, M["dark_alu"], e)
        bevel(o, 0.0003, 2)
        box(name + "_cap", (sx * 0.98, sy * 0.98, 0.0015), (0, 0, sz - 0.0007), M["gunmetal"], 0.0006, parent=e)
        return e
    heatsink("vrm_top", (0.024, 0.088, 0.03), (0.135, 0.02, TOP), 12, "v")
    heatsink("vrm_rear", (0.09, 0.02, 0.03), (0.075, 0.079, TOP), 12, "u")
    # rear I/O shroud (gunmetal, brushed insert, logo)
    box("io_shroud", (0.145, 0.03, 0.042), (0.075, 0.106, TOP + 0.021), M["gunmetal"], 0.004, parent=mb)
    box("io_shroud_inlay", (0.12, 0.0008, 0.026), (0.075, 0.0907, TOP + 0.022), M["dark_alu"], 0.0002, parent=mb)
    text("VELTRON", (0.075, 0.0902, TOP + 0.022), 0.009, M["silk"], rot=(math.pi / 2, 0, 0), extrude=0.00004, parent=mb)
    box("led_strip", (0.1, 0.0006, 0.0012), (0.075, 0.0904, TOP + 0.037), M["led_white"], 0, parent=mb)
    # rear I/O ports protruding past edge
    for i in range(6):
        box(f"io_port{i}", (0.014, 0.012, 0.012), (0.012 + i * 0.022, 0.124, TOP + 0.009), M["steel"], 0.0008, parent=mb)
    # EPS 8-pin
    box("eps_header", (0.0095, 0.019, 0.0125), (EPS[0], EPS[1], TOP + 0.00625), M["black_plastic"], 0.0006, parent=mb)
    # DIMM slots: single latch at +u end
    latches = []
    for i, v in enumerate(DIMM_V):
        box(f"dimm{i}", (DIMM_LEN, 0.0064, 0.0088), (DIMM_U, v, TOP + 0.0044), M["slot_plastic"], 0.0006, parent=mb)
        box(f"dimm{i}_slit", (DIMM_LEN - 0.006, 0.0016, 0.0004), (DIMM_U, v, TOP + 0.0089), M["ink"], 0, parent=mb)
        box(f"dimm{i}_end", (0.004, 0.0066, 0.011), (DIMM_U - DIMM_LEN / 2 - 0.001, v, TOP + 0.0055), M["slot_plastic"], 0.0005, parent=mb)
        lp_ = empty(f"latch{i}", (DIMM_U + DIMM_LEN / 2 + 0.0015, v, TOP + 0.002), mb)
        box(f"latch{i}_body", (0.0045, 0.0066, 0.014), (0.0005, 0, 0.007), M["grey_plastic"], 0.0007, parent=lp_)
        box(f"latch{i}_tab", (0.003, 0.0066, 0.003), (0.0028, 0, 0.0135), M["grey_plastic"], 0.0006, parent=lp_)
        lp_.rotation_euler = (0, math.radians(28), 0)   # open
        latches.append(lp_)
    # 24-pin ATX (right-angle, plug from front)
    box("atx24", (0.052, 0.012, 0.0135), (ATX24[0], ATX24[1], TOP + 0.0068), M["black_plastic"], 0.0006, parent=mb)
    # PCIe x16 (armoured) + second x16 + x1
    box("pcie16", (0.0076, PCIE_V1 - PCIE_V0, 0.011), (PCIE_U, (PCIE_V0 + PCIE_V1) / 2, TOP + 0.0055), M["slot_plastic"], 0.0006, parent=mb)
    box("pcie16_armour", (0.0090, PCIE_V1 - PCIE_V0 + 0.002, 0.0115), (PCIE_U, (PCIE_V0 + PCIE_V1) / 2 + 0.0005, TOP + 0.0059), M["steel"], 0.0007, parent=mb)
    box("pcie16_slit", (0.0016, PCIE_V1 - PCIE_V0 - 0.004, 0.0004), (PCIE_U, (PCIE_V0 + PCIE_V1) / 2, TOP + 0.0118), M["ink"], 0, parent=mb)
    pl = empty("pcie_latch", (PCIE_U, PCIE_V0 - 0.003, TOP + 0.002), mb)
    box("pcie_latch_body", (0.0076, 0.006, 0.011), (0, -0.001, 0.0055), M["grey_plastic"], 0.0006, parent=pl)
    pl.rotation_euler = (math.radians(-22), 0, 0)
    box("pcie16b", (0.0076, PCIE_V1 - PCIE_V0, 0.011), (-0.11, (PCIE_V0 + PCIE_V1) / 2, TOP + 0.0055), M["slot_plastic"], 0.0006, parent=mb)
    box("pcie1", (0.0062, 0.025, 0.011), (-0.07, 0.093, TOP + 0.0055), M["slot_plastic"], 0.0006, parent=mb)
    # M.2 slot 1 (no heatsink: SSD shown) + standoff at 80 mm
    box("m2_conn", (0.023, 0.0062, 0.0045), (M2[0], M2[1], TOP + 0.00225), M["black_plastic"], 0.0004, parent=mb)
    cyl("m2_standoff", 0.0021, 0.0032, (M2[0], M2[1] - 0.0815, TOP + 0.0016), M["nickel"], verts=24, parent=mb)
    box("m2_pad", (0.022, 0.08, 0.0003), (M2[0], M2[1] - 0.042, TOP + 0.00015), M["ink"], 0.0001, parent=mb)
    # M.2 slot 2 heatsink + chipset heatsink
    box("m2b_heatsink", (0.026, 0.085, 0.007), (-0.07, 0.06, TOP + 0.0035), M["gunmetal"], 0.0015, parent=mb)
    for k in range(5):
        box(f"m2b_groove{k}", (0.0007, 0.07, 0.0008), (-0.079 + k * 0.0045, 0.06, TOP + 0.0071), M["dark_alu"], 0, parent=mb)
    box("chipset_hs", (0.05, 0.048, 0.0095), (-0.088, -0.062, TOP + 0.00475), M["gunmetal"], 0.002, parent=mb)
    text("Z890", (-0.088, -0.062, TOP + 0.0096), 0.006, M["silk"], extrude=0.00002, parent=mb)
    # SATA (angled) + headers bottom edge
    for k in range(4):
        box(f"sata{k}", (0.0065, 0.009, 0.009), (-0.12 + k * 0.0095, -0.117, TOP + 0.0045), M["black_plastic"], 0.0005, parent=mb)
    hdr = []
    for k in range(6):
        for p_ in range(10):
            for q in range(2):
                hdr.append((-0.148, -0.1 + k * 0.03 + p_ * 0.00254, TOP + 0.003 + q * 0.0, 0.0006, 0.0006, 0.006))
    merged_boxes("header_pins", hdr, M["gold"], mb)
    for k in range(6):
        box(f"header_base{k}", (0.006, 0.026, 0.0025), (-0.148, -0.1 + k * 0.03 + 0.0115, TOP + 0.00125), M["black_plastic"], 0.0003, parent=mb)
    # fan headers
    for (u, v) in ((0.146, 0.035), (0.146, -0.09), (-0.03, -0.117)):
        box("fan_hdr", (0.004, 0.009, 0.006), (u, v, TOP + 0.003), M["white_plastic"], 0.0003, parent=mb)
    # CMOS battery
    cyl("cmos", 0.01, 0.0032, (-0.04, -0.095, TOP + 0.0016), M["nickel"], verts=64, bev=0.0006, parent=mb)
    text("CR2032", (-0.04, -0.095, TOP + 0.0033), 0.0028, M["ink"], extrude=0.00001, parent=mb, font=FONT_MED)
    # audio: gold caps behind
    for k in range(8):
        cyl(f"audio_cap{k}", 0.0032, 0.009, (-0.143 + (k % 4) * 0.0075, 0.075 + (k // 4) * 0.009, TOP + 0.0045), M["gold"], verts=24, parent=mb)
    # polymer caps around VRM
    for k in range(10):
        cyl(f"pcap{k}", 0.0026, 0.0075, (0.105, -0.016 + k * 0.0078, TOP + 0.00375), M["nickel"], verts=24, parent=mb)
    # ICs: chips with SMD halos (structured, not random crumbs)
    ics = [(0.02, -0.095, 0.012, 0.012), (-0.03, -0.075, 0.009, 0.009), (-0.12, -0.02, 0.008, 0.008),
           (0.11, -0.095, 0.007, 0.007), (-0.05, 0.11, 0.01, 0.006), (-0.13, 0.03, 0.006, 0.006)]
    chips, smd = [], []
    for cu_, cv_, w_, h_ in ics:
        chips.append((cu_, cv_, TOP + 0.0006, w_, h_, 0.0012))
        for k in range(int(w_ * 2000)):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0.6, 1.1) * max(w_, h_)
            smd.append((cu_ + rr * math.cos(a), cv_ + rr * math.sin(a), TOP + 0.0003, 0.0016, 0.0008, 0.0005))
    # rows of SMD caps along buses
    for k in range(40):
        smd.append((0.005 + k * 0.0035, -0.07, TOP + 0.0003, 0.001, 0.0005, 0.0005))
        smd.append((0.04 + (k % 20) * 0.002, 0.045 + (k // 20) * 0.002 - 0.0, TOP + 0.0003, 0.0005, 0.001, 0.0005))
    for k in range(60):
        smd.append((0.11 + (k % 3) * 0.0022, -0.02 + (k // 3) * 0.0036, TOP + 0.0003, 0.0012, 0.0006, 0.0005))
    merged_boxes("ics", chips, M["chip_black"], mb)
    merged_boxes("smd", smd, M["smd_tan"], mb)
    # silkscreen logo on board
    text("VELTRON  Z890  PRO", (-0.06, -0.105, TOP + 0.00005), 0.0055, M["silk"], extrude=0, parent=mb)
    return {"latches": latches, "pcie_latch": pl, **sock_parts}


# ============================================================== CPU (AM5 / LGA1718 package: 40 x 40 mm)
def build_cpu(parent):
    e = parent
    # substrate (green-black FR4) + land grid underside texture
    box("cpu_sub", (0.040, 0.040, 0.0012), (0, 0, 0.0006), M["pcb_dark"], 0.0002, parent=e)
    n = 1024
    yy, xx = np.mgrid[0:n, 0:n]
    p = 18
    pads = ((np.abs((xx % p) - p / 2) < p * 0.3) & (np.abs((yy % p) - p / 2) < p * 0.3)).astype(np.float32)
    pads[(np.abs(xx - n / 2) < n * 0.16) & (np.abs(yy - n / 2) < n * 0.18)] = 0
    pm = masked_material("cpu_lands", pads, (0.02, 0.05, 0.035), (1.0, 0.8, 0.42), 0.45, 0.18, 0.0, 1.0, bump=0.3)
    textured_plane("cpu_lands", (0.0395, 0.0395), (0, 0, -0.00002), pm, rot=(math.pi, 0, 0), parent=e)
    # underside capacitors in the centre
    caps = []
    for i in range(8):
        for j in range(6):
            caps.append((-0.006 + i * 0.0017, -0.005 + j * 0.002, -0.0003, 0.001, 0.0005, 0.0005))
    merged_boxes("cpu_caps", caps, M["smd_dark"], e)
    # top-side SMD caps along edges
    tcaps = []
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # caps sit in the IHS cut-outs (two per side)
        for off in (-0.0085, 0.0085):
            for k in range(4):
                d = off - 0.0024 + k * 0.0016
                tcaps.append((sx * 0.0172 + sy * d, sy * 0.0172 + sx * d, 0.0014, 0.0008, 0.0005, 0.0004))
    merged_boxes("cpu_topcaps", tcaps, M["smd_tan"], e)
    # gold triangle (pin-1 marker)
    tri = bpy.data.meshes.new("pin1")
    tri.from_pydata([(-0.0195, -0.0195, 0), (-0.0165, -0.0195, 0), (-0.0195, -0.0165, 0)], [], [(0, 1, 2)])
    o = link(bpy.data.objects.new("pin1", tri), e); o.location.z = 0.00122; o.data.materials.append(M["gold"])
    # IHS with ears (nickel)
    # AM5 heat spreader: square body with eight legs (corners + side centres), cut-outs between them
    box("ihs_body", (0.030, 0.030, 0.0028), (0, 0, 0.0012 + 0.0014), M["nickel"], 0.0011, parent=e)
    for lx, ly in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        box("ihs_leg_c", (0.0065, 0.0065, 0.0022), (lx * 0.0157, ly * 0.0157, 0.0012 + 0.0011), M["nickel"], 0.0008, parent=e)
    for lx, ly in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        box("ihs_leg_m", (0.0065 if lx else 0.0075, 0.0075 if lx else 0.0065, 0.0022), (lx * 0.0157, ly * 0.0157, 0.0012 + 0.0011), M["nickel"], 0.0008, parent=e)
    text("VELTRON", (0, 0.0045, 0.0041), 0.0042, M["steel_dark"], extrude=0.000005, parent=e)
    text("VX-9  PRO", (0, -0.0005, 0.0041), 0.0022, M["steel_dark"], extrude=0.000005, parent=e, font=FONT_MED)
    text("X4M21  2026", (0, -0.0045, 0.0041), 0.0016, M["steel_dark"], extrude=0.000005, parent=e, font=FONT_MED)
    # thermal paste (pea) — shown from the cooler shot on
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0036, location=(0, -0.001, 0.0041), segments=48, ring_count=24)
    paste = bpy.context.active_object
    paste.name = "thermal_paste"
    paste.scale = (1, 1, 0.5)
    paste.parent = e
    paste.data.materials.append(M["paste"])
    for pl in paste.data.polygons:
        pl.use_smooth = True
    return paste


# ============================================================== RAM (DDR5 DIMM 133.35 mm, 288 pins)
def build_ram(parent, name):
    e = parent
    ln, h = 0.13335, 0.0312
    box(name + "_pcb", (ln, 0.0012, h), (0, 0, h / 2), M["pcb_ram"], 0.0002, parent=e)
    pins = []
    notch = -0.0095   # off-centre key
    for k in range(144):
        u = -ln / 2 + 0.0035 + k * 0.00085
        if abs(u - notch) < 0.0012:
            continue
        for sgn in (-1, 1):
            pins.append((u, sgn * 0.00065, 0.0021, 0.00058, 0.0001, 0.0036))
    merged_boxes(name + "_pins", pins, M["gold"], e)
    box(name + "_notch", (0.0022, 0.0014, 0.0045), (notch, 0, 0.0016), M["ink"], 0, parent=e)  # visual notch shadow
    # PMIC + heat spreaders with fins on top edge
    for sgn in (-1, 1):
        box(f"{name}_spr{sgn}", (ln - 0.002, 0.0016, h - 0.006), (0, sgn * 0.0016, 0.006 + (h - 0.006) / 2), M["ram_heat"], 0.0005, parent=e)
        box(f"{name}_acc{sgn}", (ln - 0.03, 0.0004, 0.0032), (0, sgn * 0.00245, h - 0.0045), M["ram_accent"], 0.0001, parent=e)
        text("VELTRON", (0.028, sgn * 0.0025, 0.0165), 0.0048, M["silk"], rot=(math.pi / 2, 0, 0 if sgn < 0 else math.pi), extrude=0.00002, parent=e)
        text("DDR5  32GB  6400", (-0.025, sgn * 0.0025, 0.0165), 0.0026, M["ram_accent"], rot=(math.pi / 2, 0, 0 if sgn < 0 else math.pi), extrude=0.00001, parent=e, font=FONT_MED)
    fins = [(-ln / 2 + 0.004 + k * 0.0042, 0, h + 0.0018, 0.0026, 0.0046, 0.0036) for k in range(31)]
    o = merged_boxes(name + "_topfins", fins, M["ram_heat"], e)
    bevel(o, 0.0004, 2)
    box(name + "_toplight", (ln - 0.006, 0.0028, 0.0012), (0, 0, h + 0.0002), M["gloss_plastic"], 0.0003, parent=e)


# ============================================================== SSD (M.2 2280, M-key)
def build_ssd(parent):
    e = parent
    box("ssd_pcb", (0.022, 0.08, 0.0008), (0, -0.04, 0.0004), M["pcb_ssd"], 0.0002, parent=e)
    fingers = []
    for k in range(67):
        u = -0.0098 + k * 0.0003
        if -0.0065 < u < -0.0045:    # M-key notch region
            continue
        if k % 2:
            continue
        fingers.append((u, -0.002, 0.00085, 0.00022, 0.0035, 0.00005))
    merged_boxes("ssd_fingers", fingers, M["gold"], e)
    box("ssd_ctrl", (0.012, 0.012, 0.0012), (0, -0.016, 0.0014), M["chip_black"], 0.0003, parent=e)
    box("ssd_ctrl_lid", (0.009, 0.009, 0.0002), (0, -0.016, 0.0021), M["steel_dark"], 0.0001, parent=e)
    for k, v in enumerate((-0.036, -0.056)):
        box(f"ssd_nand{k}", (0.014, 0.017, 0.0011), (0, v, 0.0014), M["chip_black"], 0.0003, parent=e)
        text("V-NAND 1TB", (0, v + 0.003, 0.00205), 0.0018, M["silk"], extrude=0, parent=e, font=FONT_MED)
    box("ssd_dram", (0.008, 0.01, 0.0009), (0, -0.07, 0.0013), M["chip_black"], 0.0002, parent=e)
    smd = [(-0.009 + (k % 6) * 0.0035, -0.025 - (k // 6) * 0.0022, 0.00095, 0.001, 0.0005, 0.0004) for k in range(24)]
    merged_boxes("ssd_smd", smd, M["smd_tan"], e)
    text("VELTRON", (0, -0.0255, 0.0021), 0.0032, M["silk"], extrude=0, parent=e)
    # screw (separate, animates)
    return e


# ============================================================== FAN (120 mm) rotor
def fan_rotor(name, n_bl, r_hub, r_tip, depth, m, parent, span=0.62, sweep=0.5, pitch=0.9, camber=0.0025):
    v, f, NU, NV = [], [], 14, 10
    for b in range(n_bl):
        base = b * 2 * math.pi / n_bl
        o = len(v)
        for i in range(NU):
            u = i / (NU - 1)
            r = r_hub + u * (r_tip - r_hub)
            sp = span * (0.75 + 0.45 * u) * 2 * math.pi / n_bl
            sw = sweep * u * u
            tw = pitch * (1.15 - 0.45 * u)
            for j in range(NV):
                w = j / (NV - 1)
                th = base + sw + (w - 0.5) * sp
                ax = (w - 0.5) * depth * math.sin(tw) * 0.9 + camber * math.sin(math.pi * w)
                v.append((r * math.cos(th), r * math.sin(th), ax))
        for i in range(NU - 1):
            for j in range(NV - 1):
                a_ = o + i * NV + j
                f.append((a_, a_ + 1, a_ + NV + 1, a_ + NV))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    ob = link(bpy.data.objects.new(name, me), parent)
    ob.data.materials.append(m)
    for pl in ob.data.polygons:
        pl.use_smooth = True
    so = ob.modifiers.new("sol", "SOLIDIFY")
    so.thickness, so.offset = 0.0011, 0
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    return ob


def build_fan120(parent, name, thick=0.025, logo=True):
    """Fan in local XY plane, axis = local +Z (air outflow +Z). Returns spinning rotor empty."""
    e = parent
    s = 0.12
    # frame: square plates with venturi ring
    for (x, y, sx, sy) in ((0, s / 2 - 0.004, s, 0.008), (0, -s / 2 + 0.004, s, 0.008), (s / 2 - 0.004, 0, 0.008, s), (-s / 2 + 0.004, 0, 0.008, s)):
        box(name + "_rail", (sx, sy, thick), (x, y, 0), M["black_plastic"], 0.0015, parent=e)
    for cx in (-1, 1):
        for cy in (-1, 1):
            box(name + "_corner", (0.017, 0.017, thick), (cx * 0.0515, cy * 0.0515, 0), M["black_plastic"], 0.002, parent=e)
            cyl(name + "_pad", 0.0062, 0.0015, (cx * 0.0525, cy * 0.0525, thick / 2 + 0.0007), M["rubber"], verts=24, parent=e)
            cyl(name + "_hole", 0.0024, 0.0016, (cx * 0.0525, cy * 0.0525, thick / 2 + 0.0012), M["ink"], verts=16, bev=0, parent=e)
    me = bpy.data.meshes.new(name + "_venturi")
    vv, ff, NS = [], [], 96
    for i in range(NS):
        a = 2 * math.pi * i / NS
        for z in (-thick / 2, thick / 2):
            vv.append((0.0585 * math.cos(a), 0.0585 * math.sin(a), z))
    for i in range(NS):
        j = (i + 1) % NS
        ff.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    me.from_pydata(vv, [], ff)
    me.update()
    ven = link(bpy.data.objects.new(name + "_venturi", me), e)
    ven.data.materials.append(M["black_plastic"])
    for pl in me.polygons:
        pl.use_smooth = True
    sv = ven.modifiers.new("sol", "SOLIDIFY")
    sv.thickness = 0.003
    # fill between ring and square (4 corner webs)
    for cx in (-1, 1):
        for cy in (-1, 1):
            box(name + "_web", (0.02, 0.02, thick * 0.92), (cx * 0.049, cy * 0.049, 0), M["black_plastic"], 0.001, rot=(0, 0, math.pi / 4), parent=e)
    # motor hub + struts at back (-Z)
    cyl(name + "_motor", 0.02, thick * 0.6, (0, 0, -thick * 0.15), M["black_plastic"], verts=64, bev=0.002, parent=e)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2 + 0.2
        box(name + "_strut", (0.04, 0.0025, 0.004), (0.039 * math.cos(a), 0.039 * math.sin(a), -thick / 2 + 0.002), M["black_plastic"], 0.0006, rot=(0, 0, a), parent=e)
    rot = empty(name + "_rotor", (0, 0, 0.001), e)
    fan_rotor(name + "_blades", 9, 0.0195, 0.0565, 0.02, M["fan_blade"], rot)
    cyl(name + "_cap", 0.0195, 0.003, (0, 0, thick / 2 - 0.003), M["fan_blade"], verts=64, bev=0.0012, parent=rot)
    if logo:
        cyl(name + "_sticker", 0.014, 0.0002, (0, 0, thick / 2 - 0.0014), M["label"], verts=64, bev=0, parent=rot)
        text("VELTRON", (0, 0, thick / 2 - 0.00125), 0.0042, M["ink"], extrude=0, parent=rot)
    return rot


# ============================================================== CPU tower cooler
def build_cooler(parent):
    """Local frame: base contact at z=0, tower up +Z, fan on -Y face blowing +Y. Width along X (u)."""
    e = parent
    box("cooler_contact", (0.038, 0.04, 0.003), (0, 0, 0.0015), M["nickel_mirror"], 0.0004, parent=e)
    box("cooler_block", (0.044, 0.042, 0.012), (0, 0, 0.009), M["nickel"], 0.0015, parent=e)
    box("cooler_clamp", (0.05, 0.03, 0.005), (0, 0, 0.0175), M["steel_dark"], 0.001, parent=e)
    for dx in (-0.032, 0.032):
        box("cooler_mountbar", (0.01, 0.084, 0.003), (dx, 0, 0.0095), M["steel"], 0.0008, parent=e)
        for dy in (-0.036, 0.036):
            cyl("cooler_spring", 0.0028, 0.008, (dx, dy, 0.0135), M["steel"], verts=24, parent=e)
            cyl("cooler_thumb", 0.0035, 0.004, (dx, dy, 0.019), M["steel_dark"], verts=32, parent=e)
    FIN0, NF, PITCH = 0.04, 58, 0.0021
    fin_me = bpy.data.meshes.new("fin")
    # fin plate with slight sawtooth leading edge (8 teeth)
    W2, D2 = 0.0625, 0.026
    pts = [(-W2, D2)]
    for k in range(17):
        x = -W2 + k * (2 * W2 / 16)
        pts.append((x, -D2 + (0.0025 if k % 2 else 0)))
    pts.append((W2, D2))
    nv = len(pts)
    verts = [(x, y, 0) for x, y in pts] + [(x, y, 0.0004) for x, y in pts]
    faces = [tuple(range(nv))[::-1], tuple(range(nv, 2 * nv))]
    for i in range(nv):
        j = (i + 1) % nv
        faces.append((i, j, j + nv, i + nv))
    fin_me.from_pydata(verts, [], faces)
    fin_me.update()
    fin = link(bpy.data.objects.new("cooler_fin", fin_me), e)
    fin.location = (0, 0, FIN0)
    fin.data.materials.append(M["alu_fin"])
    arr = fin.modifiers.new("arr", "ARRAY")
    arr.count, arr.use_relative_offset, arr.use_constant_offset = NF, False, True
    arr.constant_offset_displace = (0, 0, PITCH)
    TOPZ = FIN0 + NF * PITCH
    box("cooler_topcover", (0.127, 0.054, 0.006), (0, 0, TOPZ + 0.0035), M["ram_heat"], 0.002, parent=e)
    box("cooler_topinsert", (0.1, 0.03, 0.0006), (0, 0, TOPZ + 0.0066), M["alu_brushed"], 0.0002, parent=e)
    text("VELTRON", (0, 0, TOPZ + 0.0070), 0.0095, M["ink"], extrude=0.00002, parent=e)
    # 4 U heatpipes, base runs along X, legs rise through stack
    legs = [(0.044, -0.012), (0.03, -0.004), (0.03, 0.004), (0.044, 0.012)]
    for k, (L, vy) in enumerate(legs):
        Lk = L if k % 2 == 0 else L * 1.0
        r = 0.011
        pts = []
        zt = TOPZ + 0.002
        zb = 0.009
        for z in np.linspace(zt, zb + r, 10):
            pts.append((-Lk, vy, z))
        for a in np.linspace(math.pi, 1.5 * math.pi, 8)[1:]:
            pts.append((-Lk + r + r * math.cos(a), vy, zb + r + r * math.sin(a)))
        for x in np.linspace(-Lk + r, Lk - r, 8)[1:]:
            pts.append((x, vy, zb))
        for a in np.linspace(1.5 * math.pi, 2 * math.pi, 8)[1:]:
            pts.append((Lk - r + r * math.cos(a), vy, zb + r + r * math.sin(a)))
        for z in np.linspace(zb + r, zt, 10)[1:]:
            pts.append((Lk, vy, z))
        tube_path(f"heatpipe{k}", pts, 0.003, M["copper"], parent=e)
        for sx in (-1, 1):
            cyl("hp_cap", 0.0031, 0.002, (sx * Lk, vy, zt + 0.006), M["nickel"], verts=24, parent=e)
    # fan on -Y face; fan local +Z -> world +Y
    fz = FIN0 + NF * PITCH / 2
    fe = empty("cooler_fan", (0, -0.026 - 0.0135, fz), e)
    fe.rotation_euler = (-math.pi / 2, 0, 0)
    rotor = build_fan120(fe, "cfan")
    # fan clips (wire) along sides
    for sx in (-1, 1):
        tube_path("fan_clip", [(sx * 0.063, -0.03, fz + 0.055), (sx * 0.064, -0.02, fz + 0.06), (sx * 0.064, 0.0, fz + 0.06)], 0.0006, M["steel"], parent=e)
        tube_path("fan_clip", [(sx * 0.063, -0.03, fz - 0.055), (sx * 0.064, -0.02, fz - 0.06), (sx * 0.064, 0.0, fz - 0.06)], 0.0006, M["steel"], parent=e)
    return rotor


# ============================================================== GPU (3-fan, ~300 x 125 x 50 mm)
def build_gpu(parent):
    """Local: PCB in YZ plane at x=0. Fingers at bottom edge (z=0) along Y. Card length along -Y from bracket (y=0).
    Cooler/fans on -X side (thickness ~0.048). Backplate on +X."""
    e = parent
    L, Hh = 0.30, 0.122
    box("gpu_pcb", (0.0016, L - 0.01, Hh - 0.012), (0, -L / 2 + 0.005, 0.012 + (Hh - 0.012) / 2 - 0.006), M["pcb_dark"], 0.0002, parent=e)
    # PCIe x16 fingers: along y from y=-0.0105 .. -0.0895 (relative to bracket), bottom edge
    fing = []
    for k in range(82):
        y = -0.012 - k * 0.001
        if -0.0235 < y < -0.0205:
            continue
        for sgn in (-1, 1):
            fing.append((sgn * 0.00085, y, 0.0045, 0.0001, 0.0007, 0.0075))
    merged_boxes("gpu_fingers", fing, M["gold"], e)
    box("gpu_finger_pcb", (0.0016, 0.08, 0.008), (0, -0.0505, 0.004), M["pcb_dark"], 0.0002, parent=e)
    # backplate (+X)
    box("gpu_backplate", (0.002, L - 0.012, Hh - 0.012), (0.0025, -L / 2 + 0.004, 0.012 + (Hh - 0.012) / 2), M["dark_alu"], 0.0012, parent=e)
    for k in range(9):
        box("bp_vent", (0.0004, 0.0035, 0.06), (0.0036, -0.215 - k * 0.0075, 0.075), M["ink"], 0.0002, parent=e)
    text("VELTRON", (0.0037, -0.07, 0.09), 0.012, M["alu_brushed"], rot=(math.pi / 2, 0, math.pi / 2), extrude=0.00003, parent=e)
    # heatsink fin stack (visible through shroud gaps): thin plates along Y
    fins = [(-0.022, -0.012 - k * 0.0021, 0.068, 0.036, 0.0004, 0.105) for k in range(132)]
    merged_boxes("gpu_fins", fins, M["alu_fin"], e)
    for k in range(5):
        tube_path(f"gpu_hp{k}", [(-0.008, -0.02, 0.03 + k * 0.016), (-0.008, -0.15, 0.03 + k * 0.016), (-0.008, -0.27, 0.035 + k * 0.014)], 0.003, M["nickel"], parent=e)
    # shroud (-X) : faceted plates
    SX = -0.044
    box("shroud_main", (0.006, L, Hh + 0.004), (SX, -L / 2, 0.012 + Hh / 2 - 0.004), M["gpu_shroud"], 0.003, parent=e)
    box("shroud_top", (0.046, L, 0.004), (-0.022, -L / 2, Hh + 0.012), M["gpu_shroud"], 0.0015, parent=e)
    box("shroud_endcap", (0.046, 0.006, Hh), (-0.022, -L + 0.003, 0.012 + Hh / 2), M["gpu_shroud"], 0.002, parent=e)
    # accent bars
    for zz in (0.02, Hh + 0.002):
        box("shroud_accent", (0.0008, L - 0.02, 0.003), (SX - 0.0032, -L / 2, zz), M["alu_brushed"], 0.0003, parent=e)
    box("gpu_lightbar", (0.0008, 0.09, 0.0018), (-0.02, -0.08, Hh + 0.0142), M["led_white"], 0, parent=e)
    text("VELTRON", (-0.022, -0.19, Hh + 0.0142), 0.0085, M["alu_brushed"], extrude=0.00003, parent=e)
    rotors = []
    for i, fy in enumerate((-0.055, -0.15, -0.245)):
        cyl(f"gpu_fanhole{i}", 0.047, 0.0005, (SX - 0.0032, fy, 0.07), M["ink"], rot=(0, math.pi / 2, 0), verts=96, bev=0, parent=e)
        ring = cyl(f"gpu_fanring{i}", 0.0475, 0.007, (SX - 0.001, fy, 0.07), M["gunmetal"], rot=(0, math.pi / 2, 0), verts=96, bev=0.001, parent=e)
        cyl(f"gpu_fanring_in{i}", 0.0455, 0.008, (SX - 0.001, fy, 0.07), M["ink"], rot=(0, math.pi / 2, 0), verts=96, bev=0, parent=e)
        re = empty(f"gpu_rotor{i}", (SX - 0.004, fy, 0.07), e)
        re.rotation_euler = (0, -math.pi / 2, 0)
        fan_rotor(f"gpu_blades{i}", 11, 0.015, 0.0445, 0.008, M["fan_blade"], re, pitch=0.75)
        cyl(f"gpu_hub{i}", 0.015, 0.004, (0, 0, -0.002), M["fan_blade"], verts=64, bev=0.001, parent=re)
        cyl(f"gpu_hubsticker{i}", 0.011, 0.0002, (0, 0, -0.0041), M["gunmetal"], verts=64, bev=0, parent=re)
        rotors.append(re)
    # I/O bracket at y=0 (+ ports) — extends below for the slot tab
    box("gpu_bracket", (0.02, 0.0012, 0.12), (-0.012, 0.004, 0.064), M["steel"], 0.0003, parent=e)
    box("gpu_bracket_tab", (0.012, 0.0012, 0.012), (-0.01, 0.004, 0.0), M["steel"], 0.0002, parent=e)
    for k in range(4):
        box("gpu_port", (0.008, 0.0016, 0.012 if k < 3 else 0.014), (-0.012, 0.0048, 0.03 + k * 0.018), M["ink"], 0.0005, parent=e)
    for k in range(5):
        box("gpu_bracket_vent", (0.012, 0.0016, 0.0025), (-0.014, 0.0048, 0.1 + k * 0.0045 - 0.012), M["ink"], 0.0005, parent=e)
    # 12V-2x6 connector on top edge
    box("gpu_pwr_conn", (0.006, 0.019, 0.008), (0.0, -0.15, Hh + 0.008), M["black_plastic"], 0.0005, parent=e)
    return rotors


# ============================================================== PSU (ATX 150 x 86 x 140)
def build_psu(parent):
    """Local: X = 86 (height in tower), Y = 140 depth (rear +Y), Z = 150 width. Fan on -X face."""
    e = parent
    box("psu_body", (0.086, 0.14, 0.15), (0, 0, 0), M["case_coat"], 0.003, parent=e)
    # side label (+Z face)
    box("psu_label", (0.07, 0.1, 0.0003), (0, 0, 0.0752), M["label"], 0.0003, parent=e)
    text("VELTRON", (0.02, 0.0, 0.0754), 0.011, M["ink"], rot=(0, 0, -math.pi / 2), extrude=0, parent=e)
    text("850 W  ATX 3.1", (0.003, 0.0, 0.0754), 0.0055, M["ink"], rot=(0, 0, -math.pi / 2), extrude=0, parent=e, font=FONT_MED)
    text("80 PLUS GOLD", (-0.012, 0.0, 0.0754), 0.0045, M["ink"], rot=(0, 0, -math.pi / 2), extrude=0, parent=e, font=FONT_MED)
    # rear face: honeycomb grill + IEC + switch
    hexes = []
    for i in range(16):
        for j in range(12):
            y0 = -0.055 + i * 0.0068 + (0.0034 if j % 2 else 0)
            z0 = -0.065 + j * 0.0062
            if abs(y0) > 0.06 or z0 > 0.025:
                continue
            hexes.append((0, 0, 0))
    grill = bpy.data.meshes.new("psu_grill")
    gv, gf = [], []
    for i in range(14):
        for j in range(9):
            cx = -0.038 + i * 0.0058 + (0.0029 if j % 2 else 0)
            cz = -0.068 + j * 0.0053
            if cx > 0.038:
                continue
            b = len(gv)
            for k in range(6):
                a = math.pi / 6 + k * math.pi / 3
                gv.append((cx + 0.0026 * math.cos(a), 0, cz + 0.0026 * math.sin(a)))
            gf.append(tuple(range(b, b + 6)))
    grill.from_pydata(gv, [], gf)
    grill.update()
    go = link(bpy.data.objects.new("psu_grill", grill), e)
    go.location = (0, 0.0702, 0)
    go.data.materials.append(M["ink"])
    box("psu_iec", (0.028, 0.002, 0.022), (-0.015, 0.0705, 0.045), M["black_plastic"], 0.001, parent=e)
    box("psu_switch", (0.012, 0.003, 0.018), (0.02, 0.0705, 0.045), M["gloss_plastic"], 0.001, parent=e)
    # front modular panel (-Y)
    for k in range(6):
        box("psu_mod", (0.012, 0.002, 0.016), (0.025 - (k // 3) * 0.022, -0.0705, -0.05 + (k % 3) * 0.025), M["black_plastic"], 0.0006, parent=e)
    box("psu_mod24", (0.018, 0.002, 0.03), (-0.025, -0.0705, 0.04), M["black_plastic"], 0.0006, parent=e)
    # fan (-X face): grill rings + rotor
    fe = empty("psu_fan", (-0.0432, 0, 0), e)
    fe.rotation_euler = (0, -math.pi / 2, 0)
    for r in (0.025, 0.04, 0.055, 0.066):
        cyl("psu_grill_ring", r, 0.0012, (0, 0, 0.0008), M["steel_dark"], verts=96, bev=0, parent=fe, fill=False)
    for k in range(4):
        box("psu_grill_spoke", (0.13, 0.0015, 0.0012), (0, 0, 0.0008), M["steel_dark"], 0, rot=(0, 0, k * math.pi / 4), parent=fe)
    rot = empty("psu_rotor", (0, 0, -0.004), fe)
    fan_rotor("psu_blades", 7, 0.02, 0.064, 0.012, M["fan_blade"], rot, pitch=0.7)
    return rot


# ============================================================== CASE (mid-tower lying on its side)
CW_U, CW_V, CW_Z = 0.46, 0.44, 0.23     # tower height, depth, width


def build_case(parent):
    e = parent
    t = 0.0012
    hu, hv = CW_U / 2, CW_V / 2
    # tray (floor) with cutouts drawn as recessed dark panels
    box("tray", (CW_U, CW_V, t), (0, 0, -t / 2), M["case_coat"], 0.0006, parent=e)
    box("tray_cpu_cutout", (0.09, 0.085, 0.0004), (0.13, 0.105, 0.00002), M["ink"], 0.0004, parent=e)
    # walls: top (+u), bottom (-u), front (-v), rear (+v) -> own group (hidden from camera in close-ups)
    tray_e = e
    e = empty("case_walls", (0, 0, 0), tray_e)
    box("wall_top", (t * 1.5, CW_V, CW_Z), (hu, 0, CW_Z / 2), M["case_coat"], 0.0008, parent=e)
    box("wall_bottom", (t * 1.5, CW_V, CW_Z), (-hu, 0, CW_Z / 2), M["case_coat"], 0.0008, parent=e)
    box("wall_rear", (CW_U, t * 1.5, CW_Z), (0, hv, CW_Z / 2), M["case_coat"], 0.0008, parent=e)
    box("wall_front", (CW_U, t * 1.5, CW_Z), (0, -hv, CW_Z / 2), M["case_coat"], 0.0008, parent=e)
    # rolled rims on open side
    for (x, y, sx, sy) in ((hu, 0, 0.012, CW_V), (-hu, 0, 0.012, CW_V), (0, hv, CW_U, 0.012), (0, -hv, CW_U, 0.012)):
        box("rim", (sx, sy, 0.003), (x - math.copysign(0.006, x) if sx == 0.012 else x, y - math.copysign(0.006, y) if sy == 0.012 else y, CW_Z - 0.0015), M["case_coat"], 0.001, parent=e)
    # top wall: mesh vent slots
    slots = [(hu - 0.0002, -0.15 + k * 0.012, CW_Z / 2, 0.002, 0.006, CW_Z * 0.7) for k in range(26)]
    merged_boxes("top_vents", slots, M["ink"], e)
    # rear: I/O cutout, 7 slot covers, exhaust fan
    box("rear_io_cut", (0.16, 0.002, 0.048), (0.13, hv - 0.0002, 0.03), M["ink"], 0.0003, parent=e)
    for k in range(7):
        box(f"slot_cover{k}", (0.0185, 0.002, 0.012), (0.022 - k * 0.0203, hv - 0.002, 0.03), M["case_coat"], 0.0004, parent=e)
        box(f"slot_cover_vent{k}", (0.012, 0.0022, 0.003), (0.022 - k * 0.0203, hv - 0.0021, 0.042), M["ink"], 0.0004, parent=e)
    ref = empty("rear_fan", (0.13, hv - 0.0135, 0.12), e)
    ref.rotation_euler = (-math.pi / 2, 0, 0)
    rear_rot = build_fan120(ref, "rfan")
    # front: 3 intake fans behind mesh
    front_rots = []
    for k in range(3):
        fe = empty(f"front_fan{k}", (0.15 - k * 0.125, -hv + 0.0145, CW_Z / 2), e)
        fe.rotation_euler = (-math.pi / 2, 0, 0)
        front_rots.append(build_fan120(fe, f"ffan{k}"))
    e = tray_e
    # PSU shroud: divider plate at u = -0.125 with vent slots and grommets
    SH = -0.124
    box("shroud_wall", (0.0015, CW_V - 0.004, CW_Z - 0.012), (SH, 0, (CW_Z - 0.012) / 2), M["case_coat"], 0.0008, parent=e)
    vents = [(SH + 0.0009, -0.14 + k * 0.007, 0.16, 0.0006, 0.0035, 0.05) for k in range(30)]
    merged_boxes("shroud_vents", vents, M["ink"], e)
    text("VELTRON", (SH + 0.0009, 0.1, 0.16), 0.014, M["silk"], rot=(math.pi / 2, 0, math.pi / 2), extrude=0.00004, parent=e)
    # rubber grommets row (front of board) on tray, through which cables pass
    for k in range(3):
        g = cyl(f"grommet{k}", 0.012, 0.004, (0.16 - k * 0.07, -0.145, 0.001), M["rubber_grommet"], verts=48, bev=0.0015, parent=e)
        cyl(f"grommet_slit{k}", 0.008, 0.0045, (0.16 - k * 0.07, -0.145, 0.001), M["ink"], verts=48, bev=0, parent=e)
    cyl("grommet_eps", 0.009, 0.004, (0.214, 0.16, 0.001), M["rubber_grommet"], verts=48, bev=0.0015, parent=e)
    # feet (on bottom wall outer face)
    for dv in (-0.17, 0.17):
        for dz in (0.03, 0.2):
            cyl("foot", 0.012, 0.012, (-hu - 0.006, dv, dz), M["rubber"], rot=(0, math.pi / 2, 0), verts=32, parent=e)
    return rear_rot, front_rots


# ============================================================== CABLES (sleeved bundles)
def cable_bundle(name, ctrl, rows, cols, pitch, parent, r=0.0014):
    pts = bezier_pts(ctrl, 24)
    T, Nn, Bb = frames_along(pts)
    e = empty(name, (0, 0, 0), parent)
    for i in range(rows):
        for j in range(cols):
            off_n = (i - (rows - 1) / 2) * pitch
            off_b = (j - (cols - 1) / 2) * pitch
            wp = [pts[k] + Nn[k] * off_n + Bb[k] * off_b for k in range(len(pts))]
            tube_path(f"{name}_w{i}{j}", [tuple(p) for p in wp], r, M["sleeve"], parent=e, res=3)
    return e


# ============================================================== SCENE ASSEMBLY
root = empty("world_root")
case = empty("case", (0, 0, 0), root)
rear_rot, front_rots = build_case(case)

# motherboard in case: rear edge at v = 0.205, top edge at u = 0.205
MB_U, MB_V, MB_Z = 0.205 - BW / 2, 0.205 - BD / 2, 0.0064
mb = empty("motherboard", (MB_U, MB_V, MB_Z), root)
for hu, hv in HOLES:
    cyl("standoff", 0.0028, MB_Z, (MB_U + hu, MB_V + hv, MB_Z / 2), M["nickel"], verts=6, bev=0.0002, parent=root)
mbp = build_motherboard(mb)


def W(u, v, z=0.0):
    """board-local (u,v,z above board bottom) -> world"""
    return Vector((MB_U + u, MB_V + v, MB_Z + z))


# PSU in chamber: u in [-0.229, -0.143], v rear at 0.218, z centre 0.085
psu = empty("psu", (-0.186, 0.218 - 0.07, 0.083), root)
psu_rot = build_psu(psu)

# seated poses (board-local)
CPU_SEAT = W(SOCK[0], SOCK[1], TOP + 0.0028)
cpu = empty("cpu", CPU_SEAT, root)
cpu.rotation_euler = (0, 0, -math.pi / 2)    # 45 mm along v
paste = build_cpu(cpu)

ram = []
for k, slot in enumerate((1, 3)):   # A2, B2 (dual channel)
    seat = W(DIMM_U, DIMM_V[slot], TOP + 0.0025)
    r_ = empty(f"ram{k}", seat, root)
    build_ram(r_, f"ram{k}")
    ram.append((r_, seat, slot))

SSD_SEAT = W(M2[0], M2[1], TOP + 0.0032)
ssd = empty("ssd", SSD_SEAT, root)
build_ssd(ssd)
ssd_screw = empty("ssd_screw", W(M2[0], M2[1] - 0.0815, TOP + 0.0045), root)
cyl("ssd_screw_head", 0.0022, 0.0012, (0, 0, 0.0006), M["nickel"], verts=32, parent=ssd_screw)
box("ssd_screw_slot", (0.0026, 0.0005, 0.0003), (0, 0, 0.0012), M["ink"], 0, parent=ssd_screw)

COOL_SEAT = W(SOCK[0], SOCK[1], TOP + 0.0028 + 0.0041 + 0.0002)
cooler = empty("cooler", COOL_SEAT, root)
cooler_rot = build_cooler(cooler)

GPU_SEAT = W(PCIE_U, 0.121, TOP + 0.0035)   # bracket at board rear edge, fingers in slot
gpu = empty("gpu", GPU_SEAT, root)
gpu_rots = build_gpu(gpu)

# cables: 24-pin (from front grommet) and EPS 8-pin (from top-rear grommet)
a24 = W(ATX24[0], ATX24[1] - 0.006, TOP + 0.0068)
cable_bundle("cable24", [(0.16 - 0.0, -0.145, -0.02), (0.16, -0.145, 0.012), (0.15, -0.14, 0.03), (a24.x + 0.005, a24.y - 0.035, a24.z + 0.012), (a24.x, a24.y - 0.012, a24.z), (a24.x, a24.y, a24.z)], 2, 12, 0.0032, root, 0.0015)
box("cable24_plug", (0.054, 0.016, 0.0145), (a24.x, a24.y - 0.008, a24.z), M["black_plastic"], 0.0008, parent=root)
ae = W(EPS[0], EPS[1], 0.0125 + TOP)
cable_bundle("cable_eps", [(0.214, 0.16, -0.02), (0.214, 0.16, 0.015), (0.21, 0.13, 0.05), (ae.x, ae.y + 0.012, ae.z + 0.03), (ae.x, ae.y, ae.z + 0.012)], 2, 4, 0.0032, root, 0.0015)
box("eps_plug", (0.011, 0.021, 0.014), (ae.x, ae.y, ae.z + 0.004), M["black_plastic"], 0.0008, parent=root)

# ============================================================== ANIMATION
F = {"A0": 61, "A1": 120, "B0": 121, "B1": 180, "C0": 181, "C1": 225, "D0": 226, "D1": 285, "E0": 286, "E1": 390}

EXPLODE = {   # board-local offsets: +u = up, -v = towards case front, +z = towards camera
    "cpu": Vector((0.0, 0.0, 0.11)),
    "ram0": Vector((0.0, -0.02, 0.13)),
    "ram1": Vector((0.0, -0.035, 0.16)),
    "ssd": Vector((-0.01, -0.01, 0.10)),
    "cooler": Vector((0.05, 0.02, 0.25)),
    "gpu": Vector((-0.05, -0.04, 0.21)),
}
PARK = Vector((-30.0, 0.0, -30.0))   # board-local: 30 m below floor and behind the board (never in any view)
JUMPS = {}


def stage(o, ex, shot_frame, phase=0.0, rot=None, rotamp=0.0):
    """Exploded drift in shot 0, then parked off-screen until its own shot (cuts hide the jumps)."""
    drift(o, ex, 1, F["A0"] - 1, 0.004, phase, rotamp, rot)
    key_loc(o, F["A0"] - 1, ex)
    jumps = [F["A0"] - 1]
    if shot_frame > F["A0"]:
        key_loc(o, F["A0"], PARK)
        key_loc(o, shot_frame - 1, PARK)
        jumps += [F["A0"], shot_frame - 1]
    JUMPS[o.name] = jumps


def key_loc(o, f, loc):
    o.location = loc
    o.keyframe_insert("location", frame=f)


def key_rot(o, f, rot):
    o.rotation_euler = rot
    o.keyframe_insert("rotation_euler", frame=f)


def drift(o, base, f0, f1, amp=0.004, phase=0.0, rotamp=0.0, baserot=None):
    """Gentle floating while exploded: per-frame keys (smooth sine)."""
    for f in range(f0, f1 + 1, 3):
        t = f / 30.0
        key_loc(o, f, base + Vector((0, 0, amp * math.sin(0.9 * t + phase))))
        if baserot is not None:
            key_rot(o, f, (baserot[0], baserot[1], baserot[2] + rotamp * math.sin(0.5 * t + phase)))


bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"

# CPU: floating -> descends (A), seats with tiny settle; load plate + lever close
cpu_ex = CPU_SEAT + EXPLODE["cpu"]
stage(cpu, cpu_ex, F["A0"], 0.0, (0, 0, -math.pi / 2), 0.05)
key_rot(cpu, F["A0"] - 1, (0, 0, -math.pi / 2))
key_loc(cpu, F["A0"], CPU_SEAT + Vector((0, 0, 0.035)))
key_loc(cpu, F["A0"] + 30, CPU_SEAT + Vector((0, 0, 0.0012)))
key_loc(cpu, F["A0"] + 36, CPU_SEAT)
hinge, lever = mbp["hinge"], mbp["lever"]
key_rot(hinge, 1, (0, math.radians(-112), 0))
key_rot(hinge, F["A0"] + 40, (0, math.radians(-112), 0))
key_rot(hinge, F["A0"] + 52, (0, 0, 0))
lever_arm = bpy.data.objects["lever_arm"]
key_rot(lever_arm, 1, (0, math.radians(-95), 0))
key_rot(lever_arm, F["A0"] + 50, (0, math.radians(-95), 0))
key_rot(lever_arm, F["A1"] - 2, (0, math.radians(-4), 0))

# RAM: two sticks descend (B), latches snap
for k, (r_, seat, slot) in enumerate(ram):
    ex = seat + EXPLODE[f"ram{k}"]
    stage(r_, ex, F["B0"], 1.3 + k)
    t0 = F["B0"] + 4 + k * 10
    key_loc(r_, F["B0"], seat + Vector((0, 0, 0.05 + 0.02 * k)))
    key_loc(r_, t0, seat + Vector((0, 0, 0.045)))
    key_loc(r_, t0 + 22, seat + Vector((0, 0, 0.004)))
    key_loc(r_, t0 + 27, seat + Vector((0, 0, -0.0005)))
    key_loc(r_, t0 + 30, seat)
    la = mbp["latches"][slot]
    key_rot(la, t0 + 24, (0, math.radians(28), 0))
    key_rot(la, t0 + 28, (0, 0, 0))

# SSD: (C) inserted at 18 deg along -v... then pressed down, screw turns in
ssd_ex = SSD_SEAT + EXPLODE["ssd"]
stage(ssd, ssd_ex, F["C0"], 2.1)
key_rot(ssd, 1, (math.radians(-18), 0, 0))
key_rot(ssd, F["C0"] + 2, (math.radians(-18), 0, 0))
key_loc(ssd, F["C0"], SSD_SEAT + Vector((0, -0.03, 0.03)))
key_loc(ssd, F["C0"] + 18, SSD_SEAT + Vector((0, 0, 0.0004)))
key_rot(ssd, F["C0"] + 18, (math.radians(-18), 0, 0))
key_loc(ssd, F["C0"] + 26, SSD_SEAT)
key_rot(ssd, F["C0"] + 26, (0, 0, 0))
scr0 = ssd_screw.location.copy()
key_loc(ssd_screw, 1, PARK)
key_loc(ssd_screw, F["C0"] - 1, PARK)
JUMPS["ssd_screw"] = [F["C0"] - 1]
key_loc(ssd_screw, F["C0"], scr0 + Vector((0, 0, 0.045)))
key_loc(ssd_screw, F["C0"] + 26, scr0 + Vector((0, 0, 0.02)))
key_loc(ssd_screw, F["C0"] + 32, scr0 + Vector((0, 0, 0.0015)))
key_loc(ssd_screw, F["C1"], scr0)
key_rot(ssd_screw, F["C0"] + 30, (0, 0, 0))
key_rot(ssd_screw, F["C1"], (0, 0, math.radians(-720)))

# paste appears at D0 (applied between shots)
paste.hide_render = True
paste.keyframe_insert("hide_render", frame=1)
paste.keyframe_insert("hide_render", frame=F["D0"] - 1)
paste.hide_render = False
paste.keyframe_insert("hide_render", frame=F["D0"])
paste.scale = (1, 1, 0.5)
paste.keyframe_insert("scale", frame=F["D0"] + 30)
paste.scale = (2.3, 2.3, 0.08)
paste.keyframe_insert("scale", frame=F["D0"] + 38)

# Cooler: (D) lowers, screws tighten implied; fan spins up after contact
cool_ex = COOL_SEAT + EXPLODE["cooler"]
stage(cooler, cool_ex, F["D0"], 0.7)
key_loc(cooler, F["D0"], COOL_SEAT + Vector((0, 0, 0.075)))
key_loc(cooler, F["D0"] + 34, COOL_SEAT + Vector((0, 0, 0.002)))
key_loc(cooler, F["D0"] + 40, COOL_SEAT)

# GPU: (E) lowers into slot, PCIe latch clicks
gpu_ex = GPU_SEAT + EXPLODE["gpu"]
stage(gpu, gpu_ex, F["E0"], 0.2)
GPU_TILT = (0, math.radians(34), 0)
key_rot(gpu, 1, GPU_TILT)
key_rot(gpu, F["E0"], (0, math.radians(9), 0))
key_rot(gpu, F["E0"] + 30, (0, 0, 0))
key_loc(gpu, F["E0"], GPU_SEAT + Vector((0, 0, 0.12)))
key_loc(gpu, F["E0"] + 36, GPU_SEAT + Vector((0, 0, 0.002)))
key_loc(gpu, F["E0"] + 42, GPU_SEAT)
pl = mbp["pcie_latch"]
key_rot(pl, F["E0"] + 36, (math.radians(-22), 0, 0))
key_rot(pl, F["E0"] + 41, (0, 0, 0))


from bpy_extras import anim_utils


def set_const(o, frames):
    ad = o.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in frames:
                kp.interpolation = "CONSTANT"


for nm, fr_ in JUMPS.items():
    set_const(bpy.data.objects[nm], set(fr_))

# case walls: visible to camera only in the wide shots (0 and E); they still light/shadow the scene
walls = [o for o in bpy.data.objects["case_walls"].children_recursive if o.type in ("MESH", "CURVE", "FONT")]
for o in walls:
    for f_, vis in ((1, True), (F["A0"] - 1, True), (F["A0"], False), (F["E0"] - 1, False), (F["E0"], True)):
        for attr in ("visible_camera", "visible_glossy", "visible_diffuse"):
            setattr(o, attr, vis)
            o.keyframe_insert(attr, frame=f_)

# fan rotation baked per frame (spin-up curves)
def spin(o, axis, f_on, rpm, f0=1, f1=390, idx=2, sign=1):
    ang = 0.0
    for f in range(f0, f1 + 1):
        if f >= f_on:
            ramp = min(1.0, (f - f_on) / 40.0)
            ramp = ramp * ramp * (3 - 2 * ramp)
            ang += sign * ramp * rpm / 60.0 * 2 * math.pi / 30.0
        r = list(o.rotation_euler)
        r[idx] = ang
        o.rotation_euler = r
        o.keyframe_insert("rotation_euler", index=idx, frame=f)


spin(cooler_rot, None, F["D0"] + 42, 900)
for k, gr in enumerate(gpu_rots):
    spin(gr, None, F["E0"] + 52 + k * 3, 700)
spin(rear_rot, None, F["E0"] + 50, 700)
for fr in front_rots:
    spin(fr, None, F["E0"] + 48, 650)
spin(psu_rot, None, F["E0"] + 55, 500)


# ============================================================== STAND THE CASE UPRIGHT
# local X (tower height) -> world Z, local Y (rear) -> world X, local Z (open side) -> world Y (towards camera)
RM = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))
ROOT_T = Vector((0, 0, CW_U / 2 + 0.012))
root.rotation_euler = RM.to_euler()
root.location = ROOT_T


def L2W(p):
    return RM @ Vector(p) + ROOT_T


# ============================================================== LOOK: studio, lights, cameras
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
# Studio reflection environment: camera rays see near-black, reflections see soft gradient + softbox strips
wn, wl = world.node_tree.nodes, world.node_tree.links
bgn = wn["Background"]
bgn.inputs["Color"].default_value = (0.0012, 0.0013, 0.0016, 1)
ENV = float(os.environ.get("ENV", "1.0"))
tc_ = wn.new("ShaderNodeTexCoord")
sxyz = wn.new("ShaderNodeSeparateXYZ")
wl.new(tc_.outputs["Generated"], sxyz.inputs["Vector"])


def mnode(op, a=None, b=None, va=None, vb=None):
    n_ = wn.new("ShaderNodeMath"); n_.operation = op
    if a is not None: wl.new(a, n_.inputs[0])
    else: n_.inputs[0].default_value = va
    if b is not None: wl.new(b, n_.inputs[1])
    elif vb is not None: n_.inputs[1].default_value = vb
    return n_.outputs[0]


def band(sock, lo, hi, soft=0.06):
    """1 inside [lo,hi] with soft edges"""
    a = wn.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = lo - soft; a.inputs["From Max"].default_value = lo
    wl.new(sock, a.inputs["Value"])
    b = wn.new("ShaderNodeMapRange"); b.inputs["From Min"].default_value = hi + soft; b.inputs["From Max"].default_value = hi
    wl.new(sock, b.inputs["Value"])
    return mnode("MULTIPLY", a.outputs["Result"], b.outputs["Result"])


X_, Y_, Z_ = sxyz.outputs["X"], sxyz.outputs["Y"], sxyz.outputs["Z"]
grad = wn.new("ShaderNodeMapRange"); grad.inputs["From Min"].default_value = -0.05; grad.inputs["From Max"].default_value = 0.9
grad.inputs["To Min"].default_value = 0.02
grad.inputs["To Max"].default_value = 0.15
wl.new(Z_, grad.inputs["Value"])
sb1 = mnode("MULTIPLY", band(X_, -1.0, -0.4, 0.1), band(Z_, -0.15, 0.8, 0.1))   # big left softbox
sb2 = mnode("MULTIPLY", band(X_, -0.25, 0.25, 0.05), band(Y_, 0.5, 1.0))         # front tall strip
sb3 = mnode("MULTIPLY", band(X_, 0.45, 1.0, 0.06), band(Z_, -0.15, 0.7, 0.08))   # right strip
sb4 = mnode("MULTIPLY", band(Z_, 0.8, 1.0, 0.08), band(Y_, -0.5, 0.6))           # overhead
tot = mnode("ADD", mnode("ADD", mnode("MULTIPLY", sb1, None, vb=1.6), mnode("MULTIPLY", sb2, None, vb=1.2)),
            mnode("ADD", mnode("MULTIPLY", sb3, None, vb=1.0), mnode("MULTIPLY", sb4, None, vb=1.4)))
tot = mnode("ADD", tot, grad.outputs["Result"])
tot = mnode("MULTIPLY", tot, None, vb=ENV)
env_bg = wn.new("ShaderNodeBackground")
cmb = wn.new("ShaderNodeCombineColor")
wl.new(tot, cmb.inputs[0]); wl.new(tot, cmb.inputs[1]); wl.new(tot, cmb.inputs[2])
wl.new(cmb.outputs[0], env_bg.inputs["Color"])
lp_ = wn.new("ShaderNodeLightPath")
mixs = wn.new("ShaderNodeMixShader")
wl.new(lp_.outputs["Is Camera Ray"], mixs.inputs[0])
wl.new(env_bg.outputs[0], mixs.inputs[1])
wl.new(bgn.outputs[0], mixs.inputs[2])
wl.new(mixs.outputs[0], wn["World Output"].inputs["Surface"])

floor_m = bpy.data.materials.new("graphite_floor")
floor_m.use_nodes = True
fn = floor_m.node_tree.nodes
fb = fn.get("Principled BSDF")
fnz = fn.new("ShaderNodeTexNoise"); fnz.inputs["Scale"].default_value = 40; fnz.inputs["Detail"].default_value = 10
fr = fn.new("ShaderNodeValToRGB")
fr.color_ramp.elements[0].color = (0.008, 0.0085, 0.0095, 1)
fr.color_ramp.elements[1].color = (0.018, 0.019, 0.021, 1)
floor_m.node_tree.links.new(fnz.outputs["Fac"], fr.inputs["Fac"])
floor_m.node_tree.links.new(fr.outputs["Color"], fb.inputs["Base Color"])
fmr = fn.new("ShaderNodeMapRange"); fmr.inputs["To Min"].default_value = 0.3; fmr.inputs["To Max"].default_value = 0.5
floor_m.node_tree.links.new(fnz.outputs["Fac"], fmr.inputs["Value"])
floor_m.node_tree.links.new(fmr.outputs["Result"], fb.inputs["Roughness"])
fb.inputs["Specular IOR Level"].default_value = 0.4
me = bpy.data.meshes.new("cyc")
vv, ff = [], []
NS = 40
for i in range(NS + 1):
    t = i / NS
    if t < 0.5:
        y, z = 3.0 - t / 0.5 * 3.8, 0.0
    else:
        a_ = (t - 0.5) / 0.5 * (math.pi / 2)
        y, z = -0.8 - 0.9 * math.sin(a_), 0.9 * (1 - math.cos(a_))
        if i == NS:
            y, z = -1.7, 3.0
    vv += [(-4, y, z), (4, y, z)]
for i in range(NS):
    ff.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
me.from_pydata(vv, [], ff)
me.update()
for p_ in me.polygons:
    p_.use_smooth = True
cyc = link(bpy.data.objects.new("cyclorama", me))
cyc.data.materials.append(floor_m)


def area(name, loc, target, size, power, color, sy=None, shape="RECTANGLE", spread=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape, ld.size, ld.energy, ld.color = shape, size, power, color
    if sy:
        ld.size_y = sy
    if spread:
        ld.spread = spread
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc
    o.visible_camera = False   # back face of an area light renders as a black card
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


BC = L2W((MB_U, MB_V, 0.05))          # board centre, a bit in front
LK = float(os.environ.get("LIGHT", "3.6"))
area("front_key", (-0.75, 1.15, 0.95), BC, 0.7, 10 * LK, (1.0, 0.96, 0.92), sy=0.5)
area("key_softbox", (-0.45, 0.85, 1.05), BC, 0.9, 16 * LK, (1.0, 0.95, 0.9), sy=0.6)
area("top_strip", (0.1, 0.25, 1.05), BC, 0.12, 6 * LK, (0.95, 0.97, 1.0), sy=1.0)
area("rim_left", (-0.95, 0.25, 0.5), BC, 0.08, 14 * LK, (0.62, 0.78, 1.0), sy=0.9)
area("rim_right", (0.95, 0.3, 0.55), BC, 0.08, 12 * LK, (1.0, 0.82, 0.62), sy=0.9)
area("fill_front", (0.25, 1.25, 0.2), BC, 1.0, 1.6 * LK, (0.85, 0.9, 1.0), sy=0.4)
area("cooler_strip", (0.05, 0.35, 0.95), L2W(W(SOCK[0], SOCK[1], 0.12)), 0.06, 5 * LK, (1.0, 0.98, 0.95), sy=0.6)
area("bg_glow", (0.0, -0.3, 1.2), (0.0, -1.6, 0.4), 0.8, 10 * LK, (0.7, 0.8, 1.0), sy=0.8)


def camera(name, loc, look, lens=50, fstop=2.8, focus=None):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.sensor_width = lens, 36
    cd.clip_start = 0.005
    o = link(bpy.data.objects.new(name, cd))
    o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = True
    cd.dof.focus_distance = ((Vector(focus) if focus else Vector(look)) - Vector(loc)).length
    cd.dof.aperture_fstop = fstop
    return o


def orbit_keys(cam, f0, f1, center, radius, height, a0, a1, look_off=(0, 0, 0), focus=None):
    """Constant-speed (linear) orbit around world Z at constant distance (owner rule)."""
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0)
        a = math.radians(a0 + (a1 - a0) * t)
        p = Vector(center) + Vector((radius * math.cos(a), radius * math.sin(a), height))
        cam.location = p
        cam.rotation_euler = (Vector(center) + Vector(look_off) - p).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        if focus is not None:
            cam.data.dof.focus_distance = (Vector(focus) - p).length
            cam.data.dof.keyframe_insert("focus_distance", frame=f)
    for fc in []:
        pass


def wb(u, v, z):
    return L2W(W(u, v, z))


cs = wb(SOCK[0], SOCK[1], 0.004)
CEN = L2W((0.0, 0.0, 0.11))
HC = L2W((MB_U + 0.02, MB_V - 0.02, 0.11))
cam_hero = camera("CAM_HERO", HC + Vector((-0.52, 0.86, 0.1)), HC + Vector((0.0, 0.03, 0.02)), lens=36, fstop=7.1, focus=HC + Vector((0.0, 0.06, 0.0)))
def _cr(p0, p1, p2, p3, t):
    """Catmull-Rom point."""
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def _spline(pts, t):
    pts = [Vector(p) for p in pts]
    if len(pts) == 1:
        return pts[0]
    n = len(pts) - 1
    x = min(max(t, 0.0), 1.0) * n
    i = min(int(x), n - 1)
    lt = x - i
    p0 = pts[max(i - 1, 0)]
    p3 = pts[min(i + 2, n)]
    return _cr(p0, pts[i], pts[i + 1], p3, lt)


def ease(t, k=0.5):
    """blend of linear and smoothstep: k=0 linear, k=1 full ease-in-out"""
    sm = t * t * (3 - 2 * t)
    return (1 - k) * t + k * sm


def path_keys(cam, f0, f1, pos, look, focus=None, roll=(0.0, 0.0), k=0.5, lens=None, fstops=None):
    """Spline camera move through waypoint lists (pos/look/focus), eased time, optional roll (deg) and lens/fstop ramps."""
    for f in range(f0, f1 + 1):
        t = ease((f - f0) / max(1, f1 - f0), k)
        p = _spline(pos, t)
        L = _spline(look, t)
        q = (L - p).to_track_quat("-Z", "Y")
        r = math.radians(roll[0] + (roll[1] - roll[0]) * t)
        q = q @ Quaternion((0, 0, 1), r)
        cam.rotation_mode = "QUATERNION"
        if f > f0 and cam.rotation_quaternion.dot(q) < 0:
            q.negate()          # keep hemisphere continuity for motion-blur sub-frames
        cam.location = p
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        fp = _spline(focus, t) if focus else L
        cam.data.dof.focus_distance = (fp - p).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        if lens:
            cam.data.lens = lens[0] + (lens[1] - lens[0]) * t
            cam.data.keyframe_insert("lens", frame=f)
        if fstops:
            cam.data.dof.aperture_fstop = fstops[0] + (fstops[1] - fstops[0]) * t
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


SU, SV = SOCK
# --- 0: hero reveal: crane up from below the GPU + arc, rack focus GPU -> cooler
cam0 = camera("CAM_0", (0, 0, 0), (0, 0, 0), lens=35, fstop=5.6)
def orb(a, r, h, c=HC):
    a = math.radians(a)
    return Vector(c) + Vector((r * math.cos(a), r * math.sin(a), h))
path_keys(cam0, 1, F["A0"] - 1,
          pos=[orb(100, 0.95, -0.22), orb(110, 0.9, -0.02), orb(118, 0.88, 0.12)],
          look=[HC + Vector((0, 0.03, -0.08)), HC + Vector((0, 0.03, 0.02))],
          focus=[wb(PCIE_U, 0.07, 0.2), HC + Vector((0.0, 0.06, 0.0)), HC + Vector((0.0, 0.06, 0.04))],
          k=0.7, fstops=(4.0, 6.3))
# --- A: CPU, grazing slider across the socket at board level, rack focus pins -> IHS, ends pushing in
camA = camera("CAM_A", (0, 0, 0), (0, 0, 0), lens=70, fstop=5.6)
_cA = wb(SU, SV, 0.006)
path_keys(camA, F["A0"], F["A1"],
          pos=[orb(38, 0.25, 0.12, _cA), orb(55, 0.21, 0.09, _cA), orb(72, 0.17, 0.06, _cA)],
          look=[_cA + Vector((0, 0, 0.012)), _cA, _cA],
          focus=[wb(SU, SV, 0.03), wb(SU, SV, 0.008), wb(SU, SV, 0.0075)],
          k=0.5, fstops=(4.5, 6.3))
# --- B: RAM, tracking dolly along the DIMM bank (length runs along u), low side angle
DV = sum(DIMM_V) / len(DIMM_V)
camB = camera("CAM_B", (0, 0, 0), (0, 0, 0), lens=55, fstop=4.0)
path_keys(camB, F["B0"], F["B1"],
          pos=[wb(DIMM_U - 0.17, DV - 0.16, 0.10), wb(DIMM_U - 0.05, DV - 0.17, 0.11), wb(DIMM_U + 0.07, DV - 0.15, 0.12)],
          look=[wb(DIMM_U - 0.03, DV, 0.02), wb(DIMM_U + 0.02, DV, 0.02), wb(DIMM_U + 0.05, DV, 0.02)],
          focus=[wb(DIMM_U, DIMM_V[1], 0.03), wb(DIMM_U, DIMM_V[2], 0.03)],
          k=0.2, fstops=(4.0, 5.6))
# --- C: SSD, straight-down (board-normal) view, rolling 28 deg -> 0 while easing in
camC = camera("CAM_C", (0, 0, 0), (0, 0, 0), lens=50, fstop=5.6)
path_keys(camC, F["C0"], F["C1"],
          pos=[wb(M2[0] + 0.005, M2[1] - 0.04, 0.24), wb(M2[0] + 0.002, M2[1] - 0.04, 0.17)],
          look=[wb(M2[0], M2[1] - 0.04, 0.0)],
          focus=[wb(M2[0], M2[1] - 0.04, 0.004)],
          roll=(25.0, 0.0), k=0.6)
# --- D: cooler, worm's-eye low angle from below the socket, slow push + arc
camD = camera("CAM_D", (0, 0, 0), (0, 0, 0), lens=32, fstop=5.6)
path_keys(camD, F["D0"], F["D1"],
          pos=[wb(SU - 0.25, SV - 0.12, 0.04), wb(SU - 0.21, SV - 0.06, 0.035)],
          look=[wb(SU, SV, 0.085), wb(SU, SV + 0.01, 0.075)],
          focus=[wb(SU, SV, 0.12), wb(SU, SV, 0.09)],
          k=0.5, fstops=(5.6, 7.1))
# --- E: GPU lands close-up at the slot, then the camera pulls out and arcs to the final hero wide
camE = camera("CAM_E", (0, 0, 0), (0, 0, 0), lens=40, fstop=5.6)
path_keys(camE, F["E0"], F["E1"],
          pos=[wb(PCIE_U - 0.11, 0.05, 0.36), wb(PCIE_U - 0.09, 0.0, 0.42), orb(118, 0.78, 0.0), orb(110, 0.86, 0.14)],
          look=[wb(PCIE_U, 0.06, 0.02), wb(PCIE_U + 0.02, 0.03, 0.03), HC + Vector((0, 0.03, 0.0)), HC + Vector((0, 0.03, 0.02))],
          focus=[wb(PCIE_U, 0.06, 0.04), wb(PCIE_U, 0.05, 0.05), HC + Vector((0.0, 0.05, -0.02)), HC + Vector((0.0, 0.06, 0.0))],
          k=0.8, lens=(65.0, 40.0), fstops=(4.5, 8.0))

for nm, f0 in (("CAM_0", 1), ("CAM_A", F["A0"]), ("CAM_B", F["B0"]), ("CAM_C", F["C0"]), ("CAM_D", F["D0"]), ("CAM_E", F["E0"])):
    mk = sc.timeline_markers.new(nm, frame=f0)
    mk.camera = bpy.data.objects[nm]

# ============================================================== RENDER SETTINGS
sc.render.engine = "CYCLES"
cy = sc.cycles
cy.samples = SAMPLES
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.01
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces, cy.glossy_bounces, cy.diffuse_bounces, cy.transmission_bounces = 8, 4, 3, 4
cy.caustics_reflective = cy.caustics_refractive = False
cy.sample_clamp_indirect = 3.0
cy.blur_glossy = 0.6
pr = bpy.context.preferences.addons["cycles"].preferences
import sys
if sys.platform == "darwin":
    pr.compute_device_type = "METAL"
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "METAL"
    cy.device = "GPU"
else:
    cy.device = "CPU"   # cloud preview renders
W_, H_ = {"tiny": (640, 360), "preview": (960, 540), "half": (1920, 1080), "4k": (3840, 2160)}[RES]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W_, H_, 100
sc.view_settings.view_transform = "AgX"
for ln in ("AgX - Medium High Contrast", "Medium High Contrast"):
    try:
        sc.view_settings.look = ln
        break
    except TypeError:
        pass
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.render.motion_blur_position = "START"   # jumps happen exactly on cut frames -> no ghost smear
sc.render.use_persistent_data = True

if os.environ.get("SAVE_BLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE_BLEND"])

if MODE == "hero":
    sc.timeline_markers.clear()
    sc.camera = cam_hero
    sc.frame_set(1)
    sc.render.use_motion_blur = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "16"
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
elif MODE == "still":
    f = int(os.environ.get("FRAME", "1"))
    cname = os.environ.get("CAM")
    if cname:
        sc.timeline_markers.clear()
        sc.camera = bpy.data.objects[cname]
    sc.frame_set(f)
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
elif MODE == "anim":
    a, b = (int(x) for x in os.environ.get("FRAMES", "1-390").split("-"))
    sc.frame_start, sc.frame_end = a, b
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    sc.render.filepath = OUT
    sc.render.use_overwrite = False   # resumable: existing frames are skipped
    sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True)
print("DONE", MODE, OUT, flush=True)
