"""Bu nimadan yasalgan? EV 004: skateboard platform, battery, cell cutaway, drive unit (Blender 5.3 Cycles).
Env: SHOT=platform|battery|cell|motor  RES=preview|full  SAMPLES  OUT  FONT
Axes: X forward, Y left, Z up, metres. base.py = helper part of pilot002.py. Fictional brand VELTRON."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("FONT", os.path.join(HERE, "fonts/Montserrat-Black.ttf"))
exec(open(os.path.join(HERE, "base.py")).read())
SHOT = os.environ.get("SHOT", "platform")
pi = math.pi

# ---------------------------------------------------------------- materials
M["cast"] = add_noise_bump(mat("cast", (0.55, 0.56, 0.58), 0.42, 1.0), 700, 0.25, (0.36, 0.5))
M["cast_dark"] = add_noise_bump(mat("cast_dark", (0.16, 0.165, 0.175), 0.45, 1.0), 700, 0.2)
M["orange"] = mat("orange", (0.90, 0.16, 0.004), 0.38, coat=0.2)
M["hairpin"] = mat("hairpin", (0.62, 0.20, 0.045), 0.28, 1.0, coat=0.8)   # copper under amber enamel
M["bare_cu"] = mat("bare_cu", (0.93, 0.50, 0.32), 0.22, 1.0)
M["lam"] = brushed(mat("lam", (0.30, 0.31, 0.33), 0.32, 1.0, 0.3), (1, 400, 1), 0.10)
M["magnet"] = mat("magnet", (0.62, 0.62, 0.63), 0.2, 1.0)
M["can"] = brushed(mat("can", (0.74, 0.75, 0.77), 0.22, 1.0, 0.5), (1, 1, 60), 0.02)
M["cap"] = mat("cap", (0.86, 0.86, 0.87), 0.2, 1.0)
M["seal"] = mat("seal", (0.02, 0.10, 0.32), 0.4)
M["graphite"] = mat("graphite", (0.018, 0.018, 0.02), 0.7)
M["cathode"] = mat("cathode", (0.05, 0.045, 0.06), 0.75)
M["separator"] = mat("separator", (0.85, 0.86, 0.88), 0.5)
M["alufoil"] = mat("alufoil", (0.9, 0.9, 0.92), 0.2, 1.0)
M["tyre"] = add_noise_bump(mat("tyre", (0.012, 0.012, 0.013), 0.72), 500, 0.15)
M["rim"] = mat("rim", (0.10, 0.105, 0.115), 0.25, 1.0, coat=0.6)
M["rim_cut"] = brushed(mat("rim_cut", (0.82, 0.83, 0.85), 0.2, 1.0, 0.5))
M["disc"] = brushed(mat("disc", (0.5, 0.5, 0.52), 0.3, 1.0, 0.7))
M["coolant"] = mat("coolant", (0.02, 0.25, 0.75), 0.25, coat=0.6)
M["tray"] = brushed(mat("tray", (0.50, 0.51, 0.53), 0.35, 1.0, 0.4), (300, 1, 1), 0.05)
M["ecoat"] = add_noise_bump(mat("ecoat", (0.02, 0.021, 0.024), 0.42, coat=0.3), 1200, 0.06)
M["ribbon"] = mat("ribbon", (0.80, 0.81, 0.83), 0.3, 1.0)
M["hose"] = mat("hose", (0.012, 0.012, 0.013), 0.5)
M["floor"] = add_noise_bump(mat("floor", (0.030, 0.031, 0.033), 0.4), 30, 0.03, (0.26, 0.46))


def mesh(name, v, f, m, parent=None, smooth=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], f)
    me.update()
    if smooth is not None:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=smooth)
    o = link(bpy.data.objects.new(name, me), parent)
    o.data.materials.append(m)
    return o


def revolve(name, prof, m, parent=None, a0=0.0, a1=2 * pi, n=128, closed=True):
    """Closed (r, z) profile swept about Z from a0 to a1; end caps when not a full turn."""
    full = abs(a1 - a0 - 2 * pi) < 1e-6
    k = len(prof)
    cnt = n if full else n + 1
    v = []
    for i in range(cnt):
        a = a0 + (a1 - a0) * i / n
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    f = []
    for i in range(n):
        j = (i + 1) % cnt
        for q in range(k if closed else k - 1):
            w = (q + 1) % k
            f.append((i * k + q, j * k + q, j * k + w, i * k + w))
    if not full and closed:
        f += [tuple(reversed(range(k))), tuple(n * k + q for q in range(k))]
    o = mesh(name, v, f, m, parent, smooth=0.6)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def prism(name, poly, h, m, parent=None, twist=0.0, steps=1, z0=None):
    """Extrude 2D polygon along Z (optional twist for helical teeth)."""
    k = len(poly); z0 = -h / 2 if z0 is None else z0
    v, f = [], []
    for s in range(steps + 1):
        a = twist * (s / steps - .5); c, d = math.cos(a), math.sin(a)
        v += [(x * c - y * d, x * d + y * c, z0 + h * s / steps) for x, y in poly]
    for s in range(steps):
        for q in range(k):
            w = (q + 1) % k
            f.append((s * k + q, s * k + w, (s + 1) * k + w, (s + 1) * k + q))
    f += [tuple(reversed(range(k))), tuple(steps * k + q for q in range(k))]
    return mesh(name, v, f, m, parent, smooth=0.5)


def sweep(name, paths, w, h, m, parent=None):
    """Many rectangular-section wires (w radial, h tangential) in one mesh, oriented to the Z axis."""
    v, f = [], []
    for pts in paths:
        pts = [Vector(p) for p in pts]; b0 = len(v)
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            rad = Vector((p.x, p.y, 0)).normalized()
            rad = (rad - t * rad.dot(t)).normalized(); s = t.cross(rad)
            v += [p + rad * w / 2 * a + s * h / 2 * b for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(len(pts) - 1):
            for q in range(4):
                r = (q + 1) % 4
                f.append((b0 + i * 4 + q, b0 + i * 4 + r, b0 + i * 4 + 4 + r, b0 + i * 4 + 4 + q))
        e = b0 + (len(pts) - 1) * 4
        f += [(b0 + 3, b0 + 2, b0 + 1, b0), (e, e + 1, e + 2, e + 3)]
    o = mesh(name, v, f, m, parent)
    bevel(o, min(w, h) * .18, 2)
    return o


# ---------------------------------------------------------------- 4680 cell
def cell_mesh():
    """One 46 x 80 mm cell with 3 material zones, shared by all 828 instances."""
    r, H = .023, .080
    prof = [(0, 0), (r - .0012, 0), (r, .0012), (r, H - .006), (r - .0009, H - .0052), (r - .0009, H - .0042),
            (r, H - .0034), (r, H - .001), (r - .001, H), (r - .0032, H), (r - .0036, H - .0008),
            (r - .0060, H - .0008), (r - .0062, H - .0002), (.0085, H - .0002), (.0080, H + .0012), (0, H + .0012)]
    zone = [0] * 9 + [1] * 3 + [2] * 6
    n = 40; v, f, mi = [], [], []
    for i in range(n):
        a = 2 * pi * i / n
        v += [(p * math.cos(a), p * math.sin(a), z) for p, z in prof]
    k = len(prof)
    for i in range(n):
        j = (i + 1) % n
        for q in range(k - 1):
            f.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1)); mi.append(zone[q])
    me = bpy.data.meshes.new("cell4680"); me.from_pydata(v, [], f); me.update()
    for m in ("can", "seal", "cap"):
        me.materials.append(M[m])
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", [True] * len(f)); me.set_sharp_from_angle(angle=.6)
    return me


COLS, ROWS, PX, PY, GAP = 36, 23, .048, .0416, .007


def cell_xy(c, r):
    x = (c - (COLS - 1) / 2) * PX + (PX / 2 if r % 2 else 0) - PX / 4
    y = (r - (ROWS - 1) / 2) * PY + (r // 2 - (ROWS // 2) / 2) * GAP
    return x, y


def build_battery(parent, lid=0.0, busbars=True):
    e = empty("battery", parent=parent)
    L, W_, H = 2.02, 1.34, .118
    # tray: floor, extruded side rails with crush chambers, cross rails
    box("tray_floor", (L, W_, .006), (0, 0, .003), M["tray"], .001, parent=e)
    for s in (-1, 1):
        box("rail", (L, .052, H), (0, s * (W_ / 2 - .026), H / 2), M["tray"], .004, parent=e)
        box("rail_flange", (L * .96, .06, .010), (0, s * (W_ / 2 + .028), .02), M["tray"], .002, parent=e)
        for i in range(12):
            cyl("bolt", .009, .012, (-L * .46 + i * L * .92 / 11, s * (W_ / 2 + .032), .029), M["steel_dark"], verts=6, parent=e)
        box("endrail", (.05, W_ - .104, H), (s * (L / 2 - .025), 0, H / 2), M["tray"], .004, parent=e)
        for i in range(22):
            cyl("lidbolt", .0045, .005, (-L * .485 + i * L * .97 / 21, s * (W_ / 2 - .02), H + .0025), M["steel"], verts=6, bev=.0006, parent=e)
    me = cell_mesh()
    for r in range(ROWS):
        for c in range(COLS):
            x, y = cell_xy(c, r)
            o = link(bpy.data.objects.new("cell", me), e); o.location = (x, y, .010); o.rotation_euler[2] = rnd.random() * 6
    # serpentine cooling ribbons in the gaps between row pairs
    for r in range(1, ROWS - 1, 2):
        ya = (cell_xy(0, r)[1] + cell_xy(0, r + 1)[1]) / 2
        v, f = [], []
        N = COLS * 12
        for i in range(N + 1):
            x = -COLS * PX / 2 - .02 + (COLS * PX + .04) * i / N
            y = ya + .0052 * math.cos(2 * pi * (x - cell_xy(0, r)[0]) / PX)
            v += [(x, y - .0012, .014), (x, y + .0012, .014), (x, y + .0012, .080), (x, y - .0012, .080)]
        for i in range(N):
            for q in range(4):
                w = (q + 1) % 4
                f.append((i * 4 + q, i * 4 + 4 + q, i * 4 + 4 + w, i * 4 + w))
        mesh("ribbon", v, f, M["ribbon"], e, smooth=1.0)
        for s in (-1, 1):
            cyl("ribbon_port", .007, .03, (s * (COLS * PX / 2 + .028), ya, .05), M["black_plastic"], (pi / 2, 0, 0), 24, parent=e)
    for s in (-1, 1):
        cyl("manifold", .010, 1.12, (s * (COLS * PX / 2 + .046), 0, .05), M["black_plastic"], (pi / 2, 0, 0), 32, parent=e)
    if busbars:   # thin stamped collector sheets, one per 2-row string, over part of the pack
        for r in range(0, ROWS - 1, 2):
            y0, y1 = cell_xy(0, r)[1], cell_xy(0, r + 1)[1]
            nb = 9 if r < 14 else 5
            for g in range(nb):
                c0 = g * 4
                x0 = cell_xy(c0, r)[0]
                items = [((x0 + 1.5 * PX + .012), (y0 + y1) / 2, .0935, 3.9 * PX - .012, .012, .0012)]
                for c in range(c0, c0 + 4):
                    for rr in (r, r + 1):
                        x, y = cell_xy(c, rr)
                        items.append((x, (y + (y0 + y1) / 2) / 2, .0932, .007, abs(y - (y0 + y1) / 2) + .01, .0008))
                o = merged_boxes("busbar", items, M["copper"], e); bevel(o, .0003, 1)
    # electronics bay on the rear end
    box("penthouse", (.20, .62, .055), (-L / 2 + .12, 0, H + .030 + lid), M["ecoat"], .012, parent=e)
    if lid >= 0:
        lid_o = box("lid", (L - .01, W_ - .006, .005), (0, 0, H + .004 + lid), M["ecoat"], .002, parent=e)
        ribs = [(-.72 + .18 * i, s * .33, H + .0085 + lid, .11, .50, .006) for i in range(10) for s in (-1, 1)]
        bevel(merged_boxes("lid_ribs", ribs, M["ecoat"], e), .0028, 3)
        text("VELTRON", (.05, 0, H + .0125 + lid), .10, M["silk"], (0, 0, pi / 2), .0003, parent=e)
    return e


# ---------------------------------------------------------------- wheel (axis = Y)
def build_wheel(parent, loc, side):
    w = empty("wheel", loc, parent)
    s = empty("wheel_spin", parent=w); s.rotation_euler = (-side * pi / 2, 0, 0)   # local +Z = outboard
    R, B = .345, .235
    prof = [(.245, -B / 2 + .012), (.262, -B / 2), (.300, -B / 2 - .004), (.330, -B / 2 + .010), (.342, -B / 2 + .030)]
    for i in range(5):       # 4 circumferential grooves
        a = -B / 2 + .034 + i * .0345
        prof += [(R, a), (R, a + .027)] + ([(R - .008, a + .0285), (R - .008, a + .0330)] if i < 4 else [])
    prof += [(.342, B / 2 - .030), (.330, B / 2 - .010), (.300, B / 2 + .004), (.262, B / 2), (.245, B / 2 - .012)]
    revolve("tyre", prof, M["tyre"], s, n=160)
    blocks = []
    v, f = [], []            # lateral sipes: thin dark slots cut as raised shoulder blocks
    for i in range(72):
        a = 2 * pi * i / 72
        for zc in (-B / 2 + .022, B / 2 - .022):
            b = len(v)
            for da, dz in ((-.030, -.013), (.030, -.013), (.030, .013), (-.030, .013)):
                for rr in (.322, .3455 if dz * zc < 0 else .3335):
                    v.append((rr * math.cos(a + da), rr * math.sin(a + da), zc + dz))
            f += [(b + 1, b + 3, b + 5, b + 7), (b, b + 2, b + 3, b + 1), (b + 2, b + 4, b + 5, b + 3), (b + 4, b + 6, b + 7, b + 5), (b + 6, b, b + 1, b + 7)]
    bevel(mesh("tread", v, f, M["tyre"], s), .002, 2)
    revolve("barrel", [(.246, -B / 2 + .012), (.250, -B / 2 + .006), (.254, -B / 2 + .012), (.232, -B / 2 + .04), (.228, B / 2 - .05), (.254, B / 2 - .010), (.250, B / 2 - .002), (.240, B / 2 - .006), (.222, B / 2 - .05), (.226, -B / 2 + .04)], M["rim"], s)
    revolve("lip", [(.244, B / 2 - .008), (.2535, B / 2 - .003), (.2535, B / 2 + .0005), (.243, B / 2 - .003)], M["rim_cut"], s)
    for i in range(5):       # five twin spokes, machined face over dark sides
        for d in (-1, 1):
            a = 2 * pi * i / 5 + d * .15
            z = B / 2 - .028
            def pt(rr, off, zz):
                aa = a + d * .05 * (rr - .05) / .2
                return (rr * math.cos(aa) - off * math.sin(aa), rr * math.sin(aa) + off * math.cos(aa), zz)
            v, f, vt = [], [], []
            N = 10
            for q in range(N + 1):
                t = q / N; rr = .045 + .200 * t; wd = .0165 + .010 * t - .003 * math.sin(pi * t); zz = z + .016 * t - .018 * math.sin(pi * t) * .5
                v += [pt(rr, -wd, zz - .030), pt(rr, wd, zz - .030), pt(rr, wd, zz), pt(rr, -wd, zz)]
                vt += [pt(rr, -wd * .88, zz + .0006), pt(rr, wd * .88, zz + .0006)]
            for q in range(N):
                for k in range(4):
                    j = (k + 1) % 4
                    f.append((q * 4 + k, q * 4 + j, q * 4 + 4 + j, q * 4 + 4 + k))
            f += [(0, 3, 2, 1), (N * 4, N * 4 + 1, N * 4 + 2, N * 4 + 3)]
            bevel(mesh("spoke", v, f, M["rim"], s), .002, 2)
            mesh("spoke_face", vt, [(2 * q, 2 * q + 2, 2 * q + 3, 2 * q + 1) for q in range(N)], M["rim_cut"], s)
    cyl("hub", .062, .045, (0, 0, B / 2 - .050), M["rim"], bev=.004, parent=s)
    cyl("hubcap", .030, .008, (0, 0, B / 2 - .025), M["rim_cut"], bev=.002, parent=s)
    for i in range(5):
        a = 2 * pi * (i + .5) / 5
        cyl("lug", .0095, .022, (.046 * math.cos(a), .046 * math.sin(a), B / 2 - .024), M["steel"], verts=6, parent=s)
    # brake disc + caliper
    revolve("disc", [(.085, -.012), (.178, -.012), (.178, .012), (.085, .012)], M["disc"], s, n=128)
    revolve("hat", [(.030, .012), (.090, .012), (.090, -.006), (.078, .045), (.030, .045)], M["steel_dark"], s, n=64)
    hol = empty("holes", parent=s)
    for i in range(36):
        a = 2 * pi * i / 36
        rr = .110 + .018 * (i % 3)
        cyl("dh", .004, .0246, (rr * math.cos(a), rr * math.sin(a), 0), M["mesh_dark"], verts=12, bev=0, parent=hol)
    cal = empty("caliper", parent=w)
    revolve("cal", [(.120, -.045), (.196, -.045), (.205, -.030), (.205, .030), (.196, .045), (.120, .045), (.120, .018), (.184, .018), (.184, -.018), (.120, -.018)], M["cast_dark"], cal, a0=-.42, a1=.42, n=24).rotation_euler = (-side * pi / 2, 0, 0)
    cal.rotation_euler = (0, pi * .02, 0)
    return w


# ---------------------------------------------------------------- drive unit (motor axis = local Z)
def gear_poly(z, mod, bore=0):
    r, ra, rf = z * mod / 2, z * mod / 2 + mod * .95, z * mod / 2 - mod * 1.2
    p = []
    for i in range(z):
        a = 2 * pi * i / z; t = 2 * pi / z
        for da, rr in ((-.30, rf), (-.235, r), (-.115, ra), (.115, ra), (.235, r), (.30, rf)):
            p.append((rr * math.cos(a + da * t), rr * math.sin(a + da * t)))
    return p


def gear(name, z, mod, w, loc, parent, hand=1, web=True):
    e = empty(name, loc, parent)
    o = prism(name + "_t", gear_poly(z, mod), w, M["rim_cut"], e, twist=hand * w * math.tan(.42) / (z * mod / 2), steps=8)
    bevel(o, .0002, 1)
    r = z * mod / 2
    if web and r > .03:      # lightened web: dark recess rings + holes on both faces
        for s in (-1, 1):
            revolve("web", [(r * .42, s * (w / 2 + .0004)), (r * .84, s * (w / 2 + .0004)), (r * .84, s * (w / 2 + .0001)), (r * .42, s * (w / 2 + .0001))], M["steel_dark"], e, n=96)
            for i in range(6):
                a = 2 * pi * i / 6
                cyl("wh", r * .13, .0012, (r * .63 * math.cos(a), r * .63 * math.sin(a), s * (w / 2 + .0004)), M["mesh_dark"], verts=40, bev=0, parent=e)
    cyl("shaft", max(.010, r * .26), w + .05, (0, 0, 0), M["steel"], parent=e)
    return e


def build_drive(parent, cut=(0.0, 0.0), explode=0.0):
    """cut = (a0, a1) solid angle range for housing and stator; full when equal."""
    e = empty("drive", parent=parent)
    a0, a1 = cut if cut[0] != cut[1] else (0, 2 * pi)
    HL = .075                # half stack length
    S, Ro, Ri = 48, .105, .0725
    # housing with cooling fins (rings) and flange
    prof = [(.108, -.128)] + [(.119, -.128), (.126, -.124)]
    for i in range(9):
        z = -.100 + i * .0245
        prof += [(.119, z - .006), (.127, z - .004), (.127, z + .004), (.119, z + .006)]
    prof += [(.119, .110), (.138, .112), (.138, .128), (.108, .128)]
    revolve("housing", prof, M["cast"], e, a0, a1, n=144)
    for i in range(10):
        a = 2 * pi * (i + .5) / 10
        if a0 <= a <= a1:
            cyl("fb", .0065, .012, (.131 * math.cos(a), .131 * math.sin(a), .132), M["steel_dark"], verts=6, parent=e)
    revolve("endcap", [(.030, -.128), (.108, -.128), (.108, -.120), (.050, -.116), (.030, -.116)], M["cast"], e, a0, a1, n=96)
    # stator laminations: toothed sector
    st = empty("stator", parent=e)
    t = 2 * pi / S
    i0, i1 = math.ceil(a0 / t), math.floor(a1 / t)
    pol = []
    for i in range(i0, i1):
        c = (i + .5) * t
        for da, rr in ((-.5, Ri), (-.10, Ri), (-.10, Ri + .0012), (-.24, Ri + .002), (-.24, Ri + .0215), (.24, Ri + .0215), (.24, Ri + .002), (.10, Ri + .0012), (.10, Ri), (.5, Ri)):
            pol.append((rr * math.cos(c + da * t), rr * math.sin(c + da * t)))
    n = 200
    pol += [(Ro * math.cos(i1 * t - (i1 - i0) * t * q / n), Ro * math.sin(i1 * t - (i1 - i0) * t * q / n)) for q in range(n + 1)]
    if i1 - i0 == S:         # full ring: two halves avoid a self-touching ngon
        pass
    prism("stack", pol, 2 * HL, M["lam"], st)
    # hairpins: 4 layers, each leg bends over the end and meets the leg 6 slots away
    paths = []
    for i in range(i0, i1):
        c = (i + .5) * t
        for L in range(4):
            rr = Ri + .0048 + L * .0050
            d = 1 if L % 2 else -1
            for zs in (-1, 1):
                pts = [(c, 0), (c, HL + .006)]
                for q in range(1, 9):
                    u = q / 8
                    pts.append((c + d * 3 * t * u, HL + .006 + .027 * (1 - (1 - u) ** 1.35)))
                pts.append((c + d * 3 * t, HL + .0385))
                paths.append([((rr) * math.cos(a), (rr) * math.sin(a), zs * z) for a, z in pts])
    sweep("hairpins", paths, .0040, .0036, M["hairpin"], st)
    ins = []
    # rotor
    ro = empty("rotor", (0, 0, explode), e)
    cyl("rstack", .0712, 2 * HL - .002, (0, 0, 0), M["lam"], verts=160, bev=.0004, parent=ro)
    for zs in (-1, 1):
        revolve("rend", [(.024, zs * (HL + .0002)), (.045, zs * (HL + .0002)), (.045, zs * (HL + .004)), (.024, zs * (HL + .006))], M["alu_fin"], ro)
        for p in range(6):   # V-shaped magnets seen on the rotor end face
            for d in (-1, 1):
                a = 2 * pi * p / 6 + d * .235
                o = box("mag", (.027, .0062, .002), (.0575 * math.cos(a), .0575 * math.sin(a), zs * (HL + .0002)), M["magnet"], .0003, parent=ro)
                o.rotation_euler[2] = 2 * pi * p / 6 + pi / 2 + d * -.62
    cyl("rshaft", .017, .34, (0, 0, .02), M["steel"], bev=.002, parent=ro)
    for zs in (-1, 1):
        revolve("bearing_o", [(.032, zs * .100), (.038, zs * .100), (.038, zs * .116), (.032, zs * .116)], M["nickel_mirror"], ro)
        revolve("bearing_i", [(.017, zs * .100), (.022, zs * .100), (.022, zs * .116), (.017, zs * .116)], M["nickel_mirror"], ro)
        for i in range(10):
            a = 2 * pi * i / 10
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.0052, location=(.027 * math.cos(a), .027 * math.sin(a), zs * .108))
            b = bpy.context.object; b.data.materials.append(M["nickel_mirror"]); b.parent = ro
            b.data.polygons.foreach_set("use_smooth", [True] * len(b.data.polygons))
    # 9:1 two-stage reduction: 20->60, 22->66
    g = empty("gears", (0, 0, .165), e)
    m1, m2 = .0018, .0022
    d1, d2 = (20 + 60) / 2 * m1, (22 + 66) / 2 * m2
    A = math.radians(-28); B_ = math.radians(28)
    p1 = Vector((d1 * math.cos(A), d1 * math.sin(A), 0)); p2 = p1 + Vector((d2 * math.cos(B_), d2 * math.sin(B_), 0))
    gear("g1", 20, m1, .030, (0, 0, 0), g, 1)
    gear("g2", 60, m1, .026, p1, g, -1).rotation_euler[2] = A + pi + pi / 60 - A
    gear("g3", 22, m2, .036, p1 + Vector((0, 0, .034)), g, -1)
    gear("g4", 66, m2, .032, p2 + Vector((0, 0, .034)), g, 1)
    e["out_x"], e["out_y"] = p2.x, p2.y
    return e, p2


def build_inverter(parent, loc, open_=False):
    e = empty("inverter", loc, parent)
    box("inv_body", (.36, .27, .075), (0, 0, 0), M["cast_dark"], .010, parent=e)
    fr = [(-.165 + i * .0165, s * .1375, 0, .005, .010, .055) for i in range(21) for s in (-1, 1)]
    bevel(merged_boxes("inv_fins", fr, M["cast_dark"], e), .001, 2)
    if not open_:
        box("inv_lid", (.35, .26, .010), (0, 0, .0425), M["cast"], .004, parent=e)
        text("VELTRON", (0, .02, .0480), .045, M["ink"], extrude=.0002, parent=e)
        text("400 V", (0, -.045, .0480), .024, M["ink"], extrude=.0002, parent=e)
        for i in range(6):
            for s in (-1, 1):
                cyl("ib", .005, .006, (-.155 + i * .062, s * .118, .050), M["steel"], verts=6, parent=e)
    for i in range(3):
        cyl("ph", .013, .05, (.195, -.06 + i * .06, .005), M["orange"], (0, pi / 2, 0), 32, parent=e)
        cyl("phr", .017, .012, (.186, -.06 + i * .06, .005), M["black_plastic"], (0, pi / 2, 0), 32, parent=e)
    return e


def studio(center, key=1.0, scale=1.0, dark=False):
    """Dark graphite studio: glossy floor, gradient backdrop, big softboxes and cool/warm rims."""
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.020, .024, .032, 1)
    nt = w.node_tree; bg = nt.nodes["Background"]; lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"; mx.inputs[6].default_value = (.020, .024, .032, 1); mx.inputs[7].default_value = (.016, .0165, .0175, 1)
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0])
    C = Vector(center); s = scale; k = s * s * key
    def area(name, loc, size, power, color, sy=None):
        ld = bpy.data.lights.new(name, "AREA"); ld.shape = "RECTANGLE"; ld.size = size * s; ld.size_y = (sy or size) * s
        ld.energy = power * k; ld.color = color
        o = link(bpy.data.objects.new(name, ld)); o.location = C + Vector(loc) * s; o.visible_camera = False
        o.rotation_euler = (C - o.location).to_track_quat("-Z", "Y").to_euler(); return o
    fade_floor(center, 2.2 * scale)
    area("key", (1.4, -1.6, 2.4), 1.6, 130, (1, .985, .96), 1.0)
    area("top", (0, .2, 2.6), .35, 70, (.95, .97, 1), 2.6)
    area("rimL", (-2.4, 1.2, 1.0), .25, 95, (.86, .93, 1), 2.0)
    area("rimR", (2.0, 2.2, .9), .25, 85, (1, .93, .84), 2.0)
    area("fill", (-1.8, -2.4, .8), 1.8, 42, (.95, .97, 1), 1.0)


def floor(z=0.0):
    N = 40; v = []; prof = [(-9, 0), (4.0, 0)] + [(4.0 + 1.5 * math.sin(a * pi / 24), 1.5 - 1.5 * math.cos(a * pi / 24)) for a in range(1, 13)] + [(5.5, 9)]
    return prof


def fade_floor(center, r):
    """Floor dissolves into the backdrop, so there is no horizon line."""
    nt = M["floor"].node_tree; out = nt.nodes["Material Output"]; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry"); d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (center[0], center[1], 0)
    m = nt.nodes.new("ShaderNodeMapRange"); m.interpolation_type = "SMOOTHSTEP"; m.inputs["From Min"].default_value = r * .55; m.inputs["From Max"].default_value = r * 1.9
    t = nt.nodes.new("ShaderNodeBsdfTransparent"); x = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(g.outputs["Position"], d.inputs[0]); nt.links.new(d.outputs["Value"], m.inputs["Value"]); nt.links.new(m.outputs["Result"], x.inputs[0])
    nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0])


def cam(loc, look, lens, fstop=16, focus=None):
    c = camera("cam", loc, look, lens, fstop, focus); c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = 36
    sc.camera = c; return c


def render():
    sc.render.engine = "CYCLES"; cy = sc.cycles
    cy.samples = int(os.environ.get("SAMPLES", "64")); cy.use_denoising = True; cy.denoising_use_gpu = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .015; cy.max_bounces = 8
    try:
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
        for d in p.devices: d.use = d.type != "CPU" or os.environ.get("HYBRID") == "1"
        cy.device = "GPU"
    except Exception:
        cy.device = "CPU"
    q = {"full": 1.0, "tiny": .25}.get(os.environ.get("RES"), .5)
    sc.render.resolution_x, sc.render.resolution_y = int(1080 * q), int(1920 * q)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = float(os.environ.get("EXP", "0"))
    sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.environ.get("OUT", "/tmp/ev.png")
    bpy.ops.render.render(write_still=True)


def cable(pts, r, m, parent=None):
    return tube_path("cable", bezier_pts(pts, 24), r, m, parent)


def build_platform(root, lid=0.0, raise_batt=0.0, top=True):
    WB, TR, ZR = 2.90, 1.62, .345
    b = build_battery(root, lid=lid); b.location = (0, 0, .165 + raise_batt)
    for sx in (-1, 1):
        for sy in (-1, 1):
            build_wheel(root, (sx * WB / 2, sy * TR / 2, ZR), sy)
        # subframe + control arms + dampers
        sub = empty("subframe", (sx * WB / 2, 0, 0), root)
        for dx in (-.24, .24):
            cable([(dx, -.46, .22), (dx, -.2, .19), (dx, .2, .19), (dx, .46, .22)], .026, M["ecoat"], sub)
        for sy in (-1, 1):
            cable([(-.26, sy * .42, .21), (0, sy * .44, .20), (.26, sy * .42, .21)], .024, M["ecoat"], sub)
            for dx in (-.20, .20):
                cable([(dx, sy * .42, .22), (dx * .55, sy * .56, .215), (0, sy * .70, .21)], .017, M["cast"], sub)
                cable([(dx * .8, sy * .40, .50), (dx * .4, sy * .56, .515), (0, sy * .68, .51)], .013, M["cast"], sub)
            box("knuckle", (.07, .045, .34), (0, sy * .70, .36), M["cast"], .015, parent=sub)
            d = empty("damper", (.07, sy * .55, .24), sub); d.rotation_euler = (sy * .14, 0, 0)
            cyl("dtube", .024, .26, (0, 0, .13), M["steel_dark"], parent=d); cyl("drod", .010, .22, (0, 0, .36), M["nickel_mirror"], parent=d)
            hel = [(.050 * math.cos(q * .35), .050 * math.sin(q * .35), .16 + q * .0021) for q in range(130)]
            tube_path("spring", hel, .0065, M["orange"] if False else M["steel"], d)
            cyl("dtop", .058, .02, (0, 0, .45), M["ecoat"], parent=d)
            cable([(0, sy * .12, .345), (0, sy * .4, .345), (0, sy * .68, .345)], .016, M["steel"], sub)
        dr, out = build_drive(sub)
        dr.rotation_euler = (pi / 2, 0, 0) if sx < 0 else (pi / 2, 0, pi)
        # output gear centre sits on the wheel axis
        off = Vector((out.x, 0, out.y)) if sx < 0 else Vector((-out.x, 0, out.y))
        dr.location = (-off.x, -.02 * sx, .345 - off.z)
        cg = box("gearcase", (.40, .11, .22), (-off.x * .45, .205 * (-1 if sx < 0 else 1) - .02 * sx, .345), M["cast"], .05, parent=sub, seg=6)
        build_inverter(sub, (-off.x, .0, .56))
        for i in range(3):
            y = -.06 + i * .06
            cable([(-off.x + .21, y, .565), (-off.x + .27, y, .53), (-off.x + .25, y * .8, .44), (-off.x + .13, y * .8, .40)], .009, M["orange"], sub)
    if not top:
        return b
    for sy, m in ((-.055, "orange"), (.055, "orange")):     # high-voltage run over the pack
        cable([(-1.12, sy, .56), (-1.0, sy, .50), (-.98, sy, .36), (-.90, sy, .325)], .013, M[m], root)
        cable([(-.92, sy, .345), (-.6, sy + .56, .315), (.6, sy + .56, .315), (1.0, sy + .3, .36), (1.12, sy, .52), (1.25, sy, .56)], .011, M[m], root)
    for sy in (-.48, -.53):                                  # coolant hoses
        cable([(-1.15, sy + .3, .50), (-.98, sy + .1, .42), (-.85, sy, .318), (.85, sy, .318), (1.0, sy + .1, .42), (1.2, sy + .3, .50)], .0115, M["hose"], root)
    # charger box, 12 V battery, front crash beam
    ob = empty("obc", (-.86, .38, .36), root)
    box("obc_b", (.24, .34, .09), (0, 0, 0), M["cast"], .01, parent=ob)
    bevel(merged_boxes("obc_f", [(-.105 + i * .015, 0, .050, .004, .32, .018) for i in range(15)], M["cast"], ob), .0008, 2)
    lv = empty("lv", (1.86, .30, .42), root)
    box("lv_b", (.17, .23, .17), (0, 0, 0), M["black_plastic"], .008, parent=lv)
    box("lv_t", (.172, .232, .02), (0, 0, .09), M["slot_plastic"], .004, parent=lv)
    text("12 V", (.0862, 0, 0), .06, M["silk"], (pi / 2, 0, pi / 2), .0003, parent=lv)
    for sy in (-1, 1):
        box("longeron", (.46, .07, .10), (1.62, sy * .46, .40), M["tray"], .012, parent=root)
        box("longeron_r", (.40, .07, .10), (-1.62, sy * .46, .40), M["tray"], .012, parent=root)
    cable([(1.84, -.70, .40), (1.90, -.3, .40), (1.90, .3, .40), (1.84, .70, .40)], .045, M["tray"], root)
    cable([(-1.80, -.66, .40), (-1.86, -.3, .40), (-1.86, .3, .40), (-1.80, .66, .40)], .040, M["tray"], root)
    rad = empty("radiator", (1.80, 0, .30), root)
    box("rad", (.03, .60, .24), (0, 0, 0), M["black_plastic"], .006, parent=rad)
    merged_boxes("radf", [(.016, 0, -.105 + i * .006, .004, .56, .0018) for i in range(36)], M["alu_fin"], rad)
    return b



def spiral_cell(parent, unroll=.11):
    """Jelly roll seen from above: 4 layers, last part unrolled into a flat tail (pitch exaggerated for legibility)."""
    H, pitch = .068, .0030
    order = [("copper", .0005), ("graphite", .0009), ("separator", .0004), ("alufoil", .0005), ("cathode", .0007)]
    off = 0.0
    turns = 6; r0 = .0025
    for li, (mname, th) in enumerate(order):
        pts = []
        N = turns * 72
        for i in range(N + 1):
            a = 2 * pi * i / 72
            r = r0 + pitch * a / (2 * pi) + off
            pts.append(((r + 0) * math.cos(a), (r + 0) * math.sin(a), math.cos(a), math.sin(a)))
        xe, ye, nx, ny = pts[-1]
        fan = li * .011                     # layers separate along the tail
        for i in range(1, 61):
            t = i / 60
            pts.append((xe + fan * t * t, ye + unroll * t, 1, 0))
        h = H - li * .009
        v, f = [], []
        for x, y, nx, ny in pts:
            v += [(x, y, 0), (x + nx * th, y + ny * th, 0), (x + nx * th, y + ny * th, h), (x, y, h)]
        for i in range(len(pts) - 1):
            for q in range(4):
                w = (q + 1) % 4
                f.append((i * 4 + q, i * 4 + 4 + q, i * 4 + 4 + w, i * 4 + w))
        f += [(3, 2, 1, 0), tuple(len(v) - 4 + q for q in range(4))]
        mesh("layer_" + mname, v, f, M[mname], parent, smooth=.8)
        off += th + .00002


def inverter_open(parent, loc):
    e = empty("inv_open", loc, parent)
    W_, D, H = .36, .27, .075
    box("ib", (W_, D, .008), (0, 0, -H / 2), M["cast_dark"], .003, parent=e)
    for s in (-1, 1):
        box("iw", (W_, .010, H), (0, s * (D / 2 - .005), 0), M["cast_dark"], .003, parent=e)
        box("iw2", (.010, D, H), (s * (W_ / 2 - .005), 0, 0), M["cast_dark"], .003, parent=e)
        for i in range(6):
            cyl("lb", .004, .004, (-.155 + i * .062, s * (D / 2 - .005), H / 2 + .001), M["steel"], verts=6, parent=e)
    fr = [(-.165 + i * .0165, s * .1375, 0, .005, .010, .055) for i in range(21) for s in (-1, 1)]
    bevel(merged_boxes("inv_fins", fr, M["cast_dark"], e), .001, 2)
    box("cap", (.10, .22, .050), (-.112, 0, -.006), M["black_plastic"], .005, parent=e)
    text("DC-LINK", (-.112, 0, .0195), .020, M["silk"], (0, 0, pi / 2), .0002, parent=e)
    for k in range(3):
        y = -.075 + k * .075
        box("pm", (.095, .062, .018), (.010, y, -.018), M["chip_black"], .002, parent=e)
        for q in range(4):
            box("die", (.012, .012, .0012), (-.018 + q * .018, y, -.0086), M["gold"], .0002, parent=e)
        for q in range(7):
            cyl("gp", .0009, .016, (-.030 + q * .010, y + .026, -.001), M["pin_metal"], verts=12, bev=0, parent=e)
        tube = [(.058, y, -.012, .012, .022, .003), (.100, y, -.004, .075, .022, .003)]
        bevel(merged_boxes("bb", tube, M["copper"], e), .0006, 2)
        box("bb_in", (.03, .022, .003), (-.050, y, -.004), M["copper"], .0006, parent=e)
        cyl("bolt", .0055, .006, (.125, y, .001), M["steel"], verts=6, parent=e)
        cyl("cs", .013, .012, (.150, y, -.004), M["slot_plastic"], (0, pi / 2, 0), 40, parent=e)
        cyl("ph", .013, .06, (.200, y, -.004), M["orange"], (0, pi / 2, 0), 32, parent=e)
        cyl("phr", .017, .012, (.186, y, -.004), M["black_plastic"], (0, pi / 2, 0), 32, parent=e)
    for y in (-.05, .05):
        cyl("dc", .013, .07, (-.205, y, -.004), M["orange"], (0, pi / 2, 0), 32, parent=e)
        cyl("dcr", .017, .012, (-.186, y, -.004), M["black_plastic"], (0, pi / 2, 0), 32, parent=e)
    smd = [(rnd.uniform(-.02, .05), rnd.uniform(-.11, .11), -.003, .003, .002, .002) for _ in range(0)]
    return e


M["glow_o"] = mat("glow_o", (1, .35, .05), .3, emit=(1, .33, .04), emit_s=float(os.environ.get("GLOW", "2.6")))
M["glow_g"] = mat("glow_g", (.1, 1, .35), .3, emit=(.08, 1, .32), emit_s=2.2)

root = empty("root")
fl = mesh("floor", [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], M["floor"])
CUT = (math.radians(40), math.radians(310))


def motor(explode=0.0, z=.26):
    d, _ = build_drive(root, cut=CUT, explode=explode)
    d.rotation_euler = (pi / 2, 0, pi / 2); d.location = (0, 0, z)
    return d


def flow(mname, rev=False):
    for sy in (-.055, .055):
        p = bezier_pts([(-.92, sy, .345), (-.6, sy + .56, .315), (.6, sy + .56, .315), (1.0, sy + .3, .36), (1.12, sy, .52), (1.25, sy, .56)], 24)
        tube_path("flow", p[18:86], .0125, M[mname], root)


exec(open(os.path.join(HERE, "detail.py")).read())
if SHOT in SHOTS:
    SHOTS[SHOT]()
elif SHOT == "s06":
    build_platform(root); studio((0, 0, .4), 1.0, 1.7)
    c = cam((0, 0, 6.9), (0, 0, 0), 50); c.rotation_euler = (0, 0, -pi / 2 + .16)
elif SHOT == "s09":
    root.location.z = .80; build_platform(root, raise_batt=-.72, top=False); studio((0, 0, .7), 1.0, 1.7)
    cam((3.6, -3.3, 1.55), (0.25, 0, .62), 44)
elif SHOT == "s10":
    e = build_battery(root); studio((0, 0, .2), 1.0, 1.1)
    cam((1.72, -1.22, .30), (.1, .0, .13), 24)
elif SHOT == "s11":
    e = build_battery(root, lid=.52); studio((0, 0, .25), 1.0, 1.1)
    ld = bpy.data.lights.new("in", "AREA"); ld.shape = "RECTANGLE"; ld.size = 1.7; ld.size_y = 1.0; ld.energy = 26; ld.color = (.55, .78, 1)
    o = link(bpy.data.objects.new("in", ld)); o.location = (0, 0, .60); o.visible_camera = False
    c = cam((2.15, -1.75, 1.25), (.0, .0, .30), 40)
elif SHOT == "s12":
    e = build_battery(root, lid=-9); studio((0, 0, .1), .9, .9)
    cam((1.02, -.10, .185), (-.2, .02, .07), 22, 16, (.55, -.05, .1))
elif SHOT == "s13":
    e = build_battery(root, lid=-9, busbars=False); studio((.2, 0, .16), .8, .5)
    o = link(bpy.data.objects.new("hero", bpy.data.meshes["cell4680"]), root); o.location = (.35, -.02, .150); o.rotation_euler = (.0, 0, 0)
    o.visible_shadow = True
    cam((.86, -.36, .30), (.35, -.02, .185), 60, 9)
elif SHOT == "s15":
    e = empty("jr", (0, 0, .002), root); spiral_cell(e); studio((0, .03, .04), 1.0, .17)
    cam((.235, -.085, .235), (.022, .046, .026), 47, 20)
elif SHOT == "s18":
    build_platform(root); flow("glow_o"); studio((0, .3, .4), .8, 1.3)
    cam((-1.10, .72, .56), (.5, .42, .30), 24, 11, (-.5, .5, .33))
elif SHOT == "s20":
    inverter_open(root, (0, 0, .14)); studio((0, 0, .14), 1.0, .42)
    cam((.50, -.42, .62), (.012, .0, .125), 52, 18)
elif SHOT == "s22":
    motor(); studio((0, 0, .26), .9, .42)
    cam((1.02, -.60, .60), (.09, .03, .27), 52, 18)
elif SHOT == "s24":
    motor(explode=.25)
    for o in bpy.data.objects["gears"].children_recursive:
        o.hide_render = True
    studio((.12, 0, .26), .9, .45); cam((.92, -.78, .62), (.13, .0, .25), 48, 18)
elif SHOT == "s25":
    motor(); studio((.1, 0, .28), 1.0, .3)
    cam((.32, -.20, .40), (.092, -.045, .325), 62, 14)
elif SHOT == "s28":
    motor(); studio((.2, 0, .26), 1.0, .34)
    cam((.62, -.10, .50), (.185, .085, .255), 60, 18)
elif SHOT == "s30":
    build_platform(root); studio((1.4, -.8, .4), .8, 1.1)
    cam((2.62, -1.72, .20), (1.25, -.62, .36), 28, 11, (1.45, -.85, .35))
elif SHOT == "s33":
    build_platform(root); flow("glow_g"); studio((0, 0, .4), .75, 1.6)
    cam((-3.7, 3.1, 3.0), (.0, .05, .15), 50)
elif SHOT == "s44":
    b = build_platform(root, lid=.62)
    for o in bpy.data.objects:
        if o.name.startswith("inverter"): o.location.z += .42
        if o.name.startswith("obc") and o.type == "EMPTY": o.location.z += .78
        if o.name.startswith("cable") and o.parent == root and o.data.bevel_depth < .02: o.hide_render = True
    studio((0, 0, .6), 1.0, 1.7); cam((4.6, -3.7, 3.3), (0, 0, .42), 47)
render()
