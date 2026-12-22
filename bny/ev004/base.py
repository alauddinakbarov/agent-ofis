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
