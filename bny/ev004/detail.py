# ================================================================ EV 004 v2: real colours, deep teardown (exec'd inside ev004.py)
M["foam"] = add_noise_bump(mat("foam", (0.78, 0.25, 0.32), 0.85), 160, 1.0)          # pink polyurethane foam (InsideEVs teardown)
M["foam"].node_tree.nodes["Bump"].inputs["Distance"].default_value = .0012
M["pcbg"] = mat("pcbg", (0.010, 0.085, 0.030), 0.35, coat=0.45)
M["trace"] = mat("trace", (0.022, 0.15, 0.055), 0.35, coat=0.45)
M["solder"] = mat("solder", (0.72, 0.73, 0.75), 0.25, 1.0)
M["kapton"] = mat("kapton", (0.55, 0.20, 0.02), 0.3, coat=0.5)
M["paper"] = mat("paper", (0.80, 0.77, 0.68), 0.7)
M["mica"] = mat("mica", (0.55, 0.50, 0.40), 0.45, coat=0.3)
M["yellow"] = mat("yellow", (0.92, 0.60, 0.01), 0.45)
M["ferrite"] = mat("ferrite", (0.035, 0.035, 0.038), 0.55)
M["blue_cap"] = mat("blue_cap", (0.01, 0.05, 0.22), 0.4, coat=.3)
M["cathode"] = mat("cath2", (0.028, 0.028, 0.031), 0.8)
M["glow_b"] = mat("glow_b", (.05, .4, 1), .3, emit=(.05, .38, 1), emit_s=2.6)
M["tank"] = mat("tank", (.75, .78, .78), .35)
M["gasket"] = mat("gasket", (0.10, 0.03, 0.025), 0.7)
M["tin"] = mat("tin", (0.70, 0.70, 0.70), 0.32, 1.0)


def warn(loc, s, parent, rot=(0, 0, 0)):
    """Yellow high-voltage triangle with a bolt."""
    e = empty("warn", loc, parent); e.rotation_euler = rot
    tri = lambda k: [(k * s * math.cos(pi / 2 + i * 2 * pi / 3), k * s * math.sin(pi / 2 + i * 2 * pi / 3)) for i in range(3)]
    prism("wt", tri(1), .0004, M["ink"], e, z0=0); prism("wy", tri(.84), .0004, M["yellow"], e, z0=.0003)
    b = [(.05, .42), (-.20, -.04), (-.02, -.04), (-.08, -.40), (.20, .08), (.03, .08), (.14, .42)]
    prism("wb", [(x * s, y * s) for x, y in reversed(b)], .0004, M["ink"], e, z0=.0006)


def pcb(parent, w, d, seed=1, chips=4, conn=2, dens=1.0):
    """Populated green control board; top face at z = .0016."""
    e = empty("pcb", parent=parent); R = random.Random(seed); T = .0016
    box("b", (w, d, T), (0, 0, T / 2), M["pcbg"], .0002, parent=e)
    used = []
    def free(x, y, a, b):
        if abs(x) + a / 2 > w / 2 - .006 or abs(y) + b / 2 > d / 2 - .006: return False
        if any(abs(x - q[0]) < (a + q[2]) / 2 + .0015 and abs(y - q[1]) < (b + q[3]) / 2 + .0015 for q in used): return False
        used.append((x, y, a, b)); return True
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 - .008), sy * (d / 2 - .008); used.append((x, y, .014, .014))
            cyl("ring", .0055, .0003, (x, y, T), M["gold"], bev=0, parent=e); cyl("scr", .0042, .003, (x, y, T + .0015), M["steel"], verts=24, parent=e)
            cyl("hex", .0018, .0004, (x, y, T + .0031), M["ink"], verts=6, bev=0, parent=e)
    for i in range(conn):
        x = -w * .28 + i * w * .56 / max(1, conn - 1); y = -d / 2 + .016; a = .046
        used.append((x, y, a, .022))
        box("cn", (a, .017, .012), (x, y, T + .006), M["black_plastic"] if i % 2 else M["white_plastic"], .001, parent=e)
        merged_boxes("cp", [(x - a / 2 + .004 + q * .0042, y + k * .005, T + .0122, .0014, .0014, .003) for q in range(10) for k in (-1, 1)], M["gold"], e)
    sizes = [.026, .020, .016, .016, .013, .012, .012, .010]
    pins, tx = [], []
    for i in range(chips):
        a = sizes[i % 8]
        for _ in range(60):
            x, y = R.uniform(-w / 2, w / 2), R.uniform(-d / 2, d / 2)
            if free(x, y, a + .004, a + .004):
                box("ic", (a, a, .0018), (x, y, T + .0013), M["chip_black"], .0003, parent=e)
                cyl("dot", a * .035, .0002, (x - a * .38, y + a * .38, T + .0022), M["silk"], bev=0, parent=e)
                text(["VX-7", "GD-3", "SBC", "ISO", "MEM", "CAN"][i % 6], (x, y, T + .00222), a * .2, M["label"], extrude=0, parent=e)
                n = int(a / .0011)
                for q in range(n):
                    u = -a / 2 + (q + .5) * a / n
                    pins += [(x + u, y + s * (a / 2 + .0008), T + .0004, .0005, .0016, .0006) for s in (-1, 1)] + [(x + s * (a / 2 + .0008), y + u, T + .0004, .0016, .0005, .0006) for s in (-1, 1)]
                break
    merged_boxes("pins", pins, M["solder"], e)
    for i in range(int(5 * dens)):                        # electrolytic caps
        for _ in range(40):
            x, y = R.uniform(-w / 2, w / 2), R.uniform(-d / 2, d / 2)
            if free(x, y, .010, .010):
                cyl("ec", .0042, .009, (x, y, T + .0045), M["alu_fin"], parent=e); prism("em", [(-.0042 * math.sin(q), .0042 * math.cos(q)) for q in [(-.9 + k * .15) for k in range(13)]], .0002, M["ink"], e, z0=T + .0090).location = (x, y, 0); break
    for i in range(int(6 * dens)):                        # inductors, isolators
        for _ in range(40):
            x, y = R.uniform(-w / 2, w / 2), R.uniform(-d / 2, d / 2)
            if free(x, y, .010, .010): box("ind", (.0085, .0085, .005), (x, y, T + .0025), M["ferrite"], .001, parent=e); break
    body, ends, dark, tr = [], [], [], []
    for i in range(int(w * d * 14000 * dens)):
        a, b = R.choice([(.0032, .0016), (.002, .00125), (.0016, .0008)]); v = R.random() < .5
        x0 = round(R.uniform(-w / 2, w / 2) / .0025) * .0025; y0 = round(R.uniform(-d / 2, d / 2) / .0025) * .0025
        for k in range(R.choice([1, 3, 5])):
            x, y = (x0 + k * .0028, y0) if v else (x0, y0 + k * .0028)
            sx, sy = (b, a) if v else (a, b)
            if not free(x, y, sx - .0008, sy - .0008): continue
            (body if R.random() < .6 else dark).append((x, y, T + b * .35, sx * (.6 if not v else 1), sy * (.6 if v else 1), b * .7))
            ends.append((x, y, T + b * .33, sx, sy, b * .62))
    merged_boxes("smd_e", ends, M["solder"], e)
    grow = lambda L: [(x, y, z + .00004, sx * 1.02, sy * 1.02, sz * 1.03) for x, y, z, sx, sy, sz in L]
    merged_boxes("smd_b", grow(body), M["smd_tan"], e); merged_boxes("smd_d", grow(dark), M["smd_dark"], e)
    for i in range(int(420 * dens)):
        L = R.uniform(.01, .06); x, y = R.uniform(-w / 2, w / 2), R.uniform(-d / 2, d / 2)
        h = R.random() < .5
        if abs(x) + (L / 2 if h else 0) > w / 2 - .003 or abs(y) + (0 if h else L / 2) > d / 2 - .003: continue
        tr.append((x, y, T + .00003, L if h else .0005, .0005 if h else L, .0001))
    merged_boxes("tr", tr, M["trace"], e)
    return e


# ---------------------------------------------------------------- battery in layers
def foam_block(parent, x_max=9, z0=.012, z1=.0835, x_min=-9):
    """Foam between cells: hexagon tile with a round hole per cell; ribbon slots stay free."""
    v, f = [], []; K = 24; rh = .0232
    hexv = [(0, .02773), (-.024, .01387), (-.024, -.01387), (0, -.02773), (.024, -.01387), (.024, .01387)]
    def hexpt(a):
        d = Vector((math.cos(a), math.sin(a)))
        t = min(.024 / max(1e-9, abs(d.x * math.cos(q) + d.y * math.sin(q))) for q in (0, pi / 3, 2 * pi / 3))
        return d.x * t, d.y * t
    for r in range(ROWS):
        for c in range(COLS):
            x, y = cell_xy(c, r)
            if not x_min < x < x_max: continue
            b = len(v)
            for i in range(K):
                a = 2 * pi * i / K + pi / 6 * 0; hx, hy = hexpt(a)
                j = rnd.uniform(-.0006, .0014)
                v += [(x + rh * math.cos(a), y + rh * math.sin(a), z1 + .0012), (x + hx, y + hy, z1 + j * .0), (x + hx, y + hy, z0), (x + rh * math.cos(a), y + rh * math.sin(a), z0)]
            for i in range(K):
                j = (i + 1) % K
                for q in range(4):
                    w = (q + 1) % 4; f.append((b + i * 4 + q, b + i * 4 + w, b + j * 4 + w, b + j * 4 + q))
    return mesh("foam", v, f, M["foam"], parent)


def collectors(parent, z=.0935, frac=1.0):
    for r in range(0, ROWS - 1, 2):
        y0, y1 = cell_xy(0, r)[1], cell_xy(0, r + 1)[1]
        for g in range(int(9 * frac)):
            c0 = g * 4; x0 = cell_xy(c0, r)[0]
            it = [((x0 + 1.5 * PX + .012), (y0 + y1) / 2, z, 3.9 * PX - .010, .014, .0012)]
            for c in range(c0, c0 + 4):
                for rr in (r, r + 1):
                    x, y = cell_xy(c, rr); it.append((x, (y + (y0 + y1) / 2) / 2, z - .0003, .009, abs(y - (y0 + y1) / 2) + .012, .0008))
                    it.append((x + .016, (y + (y0 + y1) / 2) / 2, z - .0003, .004, abs(y - (y0 + y1) / 2) + .006, .0008))
            bevel(merged_boxes("coll", it, M["tin"] if g % 2 else M["bare_cu"], parent), .0003, 1)


def harness(parent, z=.0965):
    for r in range(1, ROWS - 1, 4):                       # amber flex strips to the management board
        y = (cell_xy(0, r)[1] + cell_xy(0, r + 1)[1]) / 2
        box("flex", (1.72, .012, .0004), (-.02, y, z), M["kapton"], 0, parent=parent)
        merged_boxes("ftr", [(-.02, y + k * .003, z + .0003, 1.70, .0008, .0002) for k in (-1, 0, 1)], M["bare_cu"], parent)
        merged_boxes("fch", [(-.80 + i * .192, y, z + .001, .008, .006, .0018) for i in range(9)], M["chip_black"], parent)


def tray(parent):
    L, W_, H = 2.02, 1.34, .118
    build = build_battery(parent, lid=-9, busbars=False)
    for o in list(build.children):
        if o.name.startswith(("cell", "ribbon", "manifold")): bpy.data.objects.remove(o)
    return build


def pack(parent, foam_x=9, coll=True, lid=None):
    e = build_battery(parent, lid=-9 if lid is None else lid, busbars=False)
    foam_block(e, foam_x)
    if coll: collectors(e); harness(e)
    for x in (-.5, .5):
        pass
    return e


def bms(parent, loc):
    e = empty("bms", loc, parent); b = pcb(e, .17, .56, 5, 8, 2, 1.0); return e


def lid_part(parent, z):
    L, W_ = 2.01, 1.334
    e = empty("lidp", (0, 0, z), parent)
    box("lid", (L, W_, .005), (0, 0, 0), M["ecoat"], .002, parent=e)
    ribs = [(-.72 + .18 * i, s * .33, .0045, .11, .50, .006) for i in range(10) for s in (-1, 1)]
    bevel(merged_boxes("r", ribs, M["ecoat"], e), .0028, 3)
    text("VELTRON", (.05, 0, .0085), .10, M["silk"], (0, 0, pi / 2), .0003, parent=e)
    warn((.93, -.45, .0028), .05, e, (0, 0, pi / 2)); warn((.93, .45, .0028), .05, e, (0, 0, pi / 2))
    return e


def layers():
    G = .30
    t = tray(root); t.location = (0, 0, .10)
    e1 = empty("L1", (0, 0, .10 + G), root)
    pl = []                                                # black plastic cell holder with round seats
    box("holder", (1.90, 1.16, .006), (0, 0, 0), M["slot_plastic"], .001, parent=e1)
    ring = bpy.data.meshes.new("seat")
    v = [(r * math.cos(2 * pi * i / 28), r * math.sin(2 * pi * i / 28), z) for i in range(28) for r, z in ((.0226, 0), (.0226, .009), (.0206, .009), (.0206, 0))]
    ring.from_pydata(v, [], [(i * 4 + q, ((i + 1) % 28) * 4 + q, ((i + 1) % 28) * 4 + q + 1, i * 4 + q + 1) for i in range(28) for q in range(3)]); ring.materials.append(M["black_plastic"])
    e2 = empty("L2", (0, 0, .10 + 2 * G), root)
    b = build_battery(e2, lid=-9, busbars=False)
    for o in list(b.children):
        if not o.name.startswith(("cell", "ribbon", "manifold")): bpy.data.objects.remove(o)
        elif o.name.startswith("cell"):
            s = link(bpy.data.objects.new("seat", ring), e1); s.location = (o.location.x, o.location.y, .003)
    e3 = empty("L3", (0, 0, .10 + 3.15 * G), root); foam_block(e3)
    e4 = empty("L4", (0, 0, .10 + 4.05 * G), root); collectors(e4); harness(e4)
    lid_part(root, .10 + 5.6 * G)


# ---------------------------------------------------------------- one cell, opened
def cell_open(parent, lift=.055, gap=1.0):
    A0, A1 = math.radians(25), math.radians(295)
    r, H = .023, .080
    can = empty("can", parent=parent)
    revolve("can", [(0, 0), (r, 0), (r, H - .008), (r - .0006, H - .008), (r - .0006, .0008), (0, .0008)], M["can"], can, A0, A1, n=140)
    e = empty("roll", (0, 0, .006 + lift * .35), parent)
    seq = [("bare_cu", .00022), ("graphite", .00062), ("separator", .00026), ("cathode", .00060), ("alufoil", .00022), ("cathode", .00060), ("separator", .00026), ("graphite", .00062)]
    rr = .0032; k = 0; hh = .066
    while rr < r - .0016:
        m, th = seq[k % 8]; top = hh + {"bare_cu": 0, "graphite": -.003, "separator": 0.0, "cathode": -.004, "alufoil": .0035}[m]
        bot = {"bare_cu": -.0030, "alufoil": .0035}.get(m, .0010)
        revolve("lay", [(rr, bot), (rr + th, bot), (rr + th, top), (rr, top)], M[m], e, A0, A1, n=96); rr += th; k += 1
    revolve("core", [(.0022, 0), (.0031, 0), (.0031, hh), (.0022, hh)], M["white_plastic"], e, n=48)
    # aluminium and copper collector discs with slots (tabless contact)
    def disc(z, m, n, name):
        d = empty(name, (0, 0, z), parent)
        for i in range(n):
            a = 2 * pi * i / n; w = 2 * pi / n
            revolve("pet", [(.0045, 0), (.0205, -.0012), (.0205, -.0008), (.0045, .0004)], M[m], d, a + w * .10, a + w * .90, n=16)
        revolve("cen", [(.0014, 0), (.0052, 0), (.0052, .0004), (.0014, .0004)], M[m], d, n=48)
        for i in range(n):
            a = 2 * pi * (i + .5) / n
            for q in (.009, .0125, .016): cyl("w", .0007, .0003, (q * math.cos(a), q * math.sin(a), .0002 - .0012 * (q - .0045) / .016), M["solder"], bev=0, verts=16, parent=d)
    disc(.006 + lift * .35 - .012, "bare_cu", 6, "flower")
    disc(.006 + lift * .35 + hh + .018, "alufoil", 6, "aldisc")
    c = empty("cap", (0, 0, .006 + lift * .35 + hh + .036), parent)
    revolve("capr", [(0, 0), (r - .0008, 0), (r, .0008), (r, .0040), (r - .0032, .0040), (r - .0036, .0026), (.0085, .0026), (.0080, .0044), (0, .0044)], M["cap"], c, n=96)
    revolve("ins", [(.0088, .0027), (.0108, .0027), (.0108, .0032), (.0088, .0032)], M["seal"], c, n=96)


# ---------------------------------------------------------------- inverter in layers
def module(parent, x, y, z):
    e = empty("pm", (x, y, z), parent); w, d = .092, .062
    frame_box("pf", (w, d), (w - .014, d - .012), .016, (0, 0, .008), M["black_plastic"], e, .001)
    box("base", (w - .004, d - .004, .003), (0, 0, .0015), M["copper"], .0004, parent=e)
    box("ceram", (w - .016, d - .014, .0008), (0, 0, .0034), M["white_plastic"], .0001, parent=e)
    wires = []
    for s in (-1, 1):
        box("cu", (.070, .020, .0004), (0, s * .0115, .0040), M["bare_cu"], .0001, parent=e)
        for q in range(4):
            xx = -.026 + q * .0173
            box("die", (.0075, .0075, .0006), (xx, s * .0115, .0045), M["mesh_dark"], .0001, parent=e)
            box("dieg", (.0062, .0062, .0002), (xx, s * .0115, .0048), M["tin"], 0, parent=e)
            for k in range(4):
                yy = s * .0115 - .0024 + k * .0016
                P = [(xx + .012 * t - 0, yy, .0049 + .0042 * math.sin(pi * t)) for t in [i / 10 for i in range(11)]]
                wires.append(P)
    for P in wires: tube_path("bw", P, .00020, M["alu_fin"], e, 2)
    for q in range(8):
        cyl("pin", .0006, .020, (-.036 + q * .0103, d / 2 - .003, .018), M["pin_metal"], verts=10, bev=0, parent=e)
    return e


def inverter_layers(parent, g=.105, only=None):
    W_, D = .36, .27
    base = empty("base", parent=parent)
    box("fl", (W_, D, .010), (0, 0, .005), M["cast"], .003, parent=base)
    frame_box("wall", (W_, D), (W_ - .022, D - .022), .055, (0, 0, .0370), M["cast"], base, .003)
    bevel(merged_boxes("fins", [(-.165 + i * .0165, s * .1375, .034, .005, .010, .050) for i in range(21) for s in (-1, 1)], M["cast"], base), .001, 2)
    for i in range(6):
        for s in (-1, 1): cyl("boss", .0085, .052, (-.150 + i * .06, s * .119, .036), M["cast"], parent=base); cyl("hole", .003, .001, (-.150 + i * .06, s * .119, .0622), M["ink"], bev=0, parent=base)
    pf = bpy.data.meshes.new("pinfin"); pv = [(.0018 * math.cos(2 * pi * i / 10), .0018 * math.sin(2 * pi * i / 10), z) for i in range(10) for z in (0, .009)]
    pf.from_pydata(pv, [], [(2 * i, 2 * ((i + 1) % 10), 2 * ((i + 1) % 10) + 1, 2 * i + 1) for i in range(10)] + [tuple(2 * i + 1 for i in range(10))]); pf.materials.append(M["alu_fin"])
    for i in range(19):
        for j in range(33):
            o = link(bpy.data.objects.new("pf", pf), base); o.location = (.010 - .046 + i * .0052, -.108 + j * .0066 + (i % 2) * .0033, .010)
    for y in (-.05, .05):
        cyl("dc", .013, .07, (-.205, y, .035), M["orange"], (0, pi / 2, 0), 32, parent=base); cyl("dcr", .018, .014, (-.186, y, .035), M["black_plastic"], (0, pi / 2, 0), 32, parent=base)
    for y in (-.075, 0, .075):
        cyl("ph", .013, .07, (.205, y, .035), M["orange"], (0, pi / 2, 0), 32, parent=base); cyl("phr", .018, .014, (.186, y, .035), M["black_plastic"], (0, pi / 2, 0), 32, parent=base)
    for y in (-.09, .09): cyl("cool", .009, .04, (.02, y * 1.0 + (.055 if y > 0 else -.055), .018), M["alu_fin"], (pi / 2, 0, 0), 32, parent=base)
    l1 = empty("l1", (0, 0, .055 + g * .55), parent)
    for y in (-.075, 0, .075):
        module(l1, .010, y, 0); bevel(merged_boxes("bb", [(.080, y, .012, .060, .022, .003), (.110, y, .0065, .003, .022, .014), (.125, y, .001, .032, .022, .003)], M["bare_cu"], l1), .0006, 2)
        cyl("bolt", .0055, .006, (.130, y, .0055), M["steel"], verts=6, parent=l1); frame_box("cs", (.012, .040), (.0121, .026), .030, (.150, y, .001), M["ferrite"], l1, .001)
    l2 = empty("l2", (0, 0, .055 + g * 1.35), parent)      # DC-link capacitor and laminated bus
    box("cap", (.095, .225, .046), (-.112, 0, 0), M["black_plastic"], .005, parent=l2)
    box("epoxy", (.085, .215, .001), (-.112, 0, .0232), M["ferrite"], .0003, parent=l2)
    text("DC-LINK", (-.125, 0, .0239), .020, M["silk"], (0, 0, pi / 2), .0002, parent=l2); text("450 V   900 \u00b5F", (-.098, 0, .0239), .012, M["silk"], (0, 0, pi / 2), .0002, parent=l2)
    for k, zz in ((0, .008), (1, .0125)):
        box("bus", (.055, .20, .0018), (-.040, 0, zz), M["bare_cu"], .0004, parent=l2)
        if not k: box("busi", (.058, .206, .0012), (-.040, 0, .0103), M["paper"], 0, parent=l2)
    for y in (-.075, 0, .075):
        for s in (-.014, .014): box("tab", (.012, .014, .0018), (-.008, y + s, .008 if s < 0 else .0125), M["bare_cu"], .0004, parent=l2); cyl("tb", .004, .004, (-.008, y + s, .012 if s < 0 else .016), M["steel"], verts=6, parent=l2)
    l3 = empty("l3", (0, 0, .055 + g * 2.25), parent); pcb(l3, .325, .225, 11, 12, 3, 1.0)
    l4 = empty("l4", (0, 0, .055 + g * 3.05), parent)
    frame_box("gsk", (.350, .260), (.342, .252), .002, (0, 0, 0), M["gasket"], l4, .0005)
    l5 = empty("l5", (0, 0, .055 + g * 3.45), parent)
    box("lid", (.36, .27, .009), (0, 0, 0), M["cast"], .004, parent=l5)
    bevel(merged_boxes("lr", [(-.13 + i * .0325, .0, .0060, .006, .20, .006) for i in range(9) if i not in (3, 4, 5)] , M["cast"], l5), .0015, 2)
    text("VELTRON", (0, .02, .0047), .024, M["ink"], (0, 0, pi / 2), .0002, parent=l5); warn((0, -.09, .0046), .022, l5, (0, 0, pi / 2))
    for i in range(6):
        for s in (-1, 1): cyl("lb", .005, .020, (-.150 + i * .06, s * .119, .030), M["steel"], verts=6, parent=l5); cyl("lbw", .0078, .0012, (-.150 + i * .06, s * .119, .0215), M["steel"], parent=l5)
    return [base, l1, l2, l3, l4, l5]


# ---------------------------------------------------------------- motor parts (axis = local Z)
HL, SL, RO, RI = .075, 48, .105, .0725


def stator_part(parent, a0=0.0, a1=2 * pi):
    t = 2 * pi / SL; i0, i1 = math.ceil(a0 / t - 1e-6), math.floor(a1 / t + 1e-6)
    spans = [(i0, i1)] if i1 - i0 < SL else [(0, 24), (24, 48)]
    for p, q_ in spans:
        pol = []
        for i in range(p, q_):
            c = (i + .5) * t
            for da, rr in ((-.5, RI), (-.10, RI), (-.10, RI + .0012), (-.24, RI + .002), (-.24, RI + .0215), (.24, RI + .0215), (.24, RI + .002), (.10, RI + .0012), (.10, RI), (.5, RI)):
                pol.append((rr * math.cos(c + da * t), rr * math.sin(c + da * t)))
        n = 120
        for u in range(n + 1):
            a = q_ * t - (q_ - p) * t * u / n; ro = RO - (.0018 if (u % 20) in (9, 10, 11) else 0)   # weld grooves on the stack
            pol.append((ro * math.cos(a), ro * math.sin(a)))
        prism("stack", pol, 2 * HL, M["lam"], parent)
    paths, tips, liner = [], [], []
    for i in range(i0, i1):
        c = (i + .5) * t
        for s in (-.225, .225):
            for zs in (-1, 1):
                a = c + s * t
                liner.append((a, zs))
        for L in range(4):
            rr = RI + .0048 + L * .0050; d = 1 if L % 2 else -1
            for zs in (-1, 1):
                pts = [(c, 0), (c, HL + .006)] + [(c + d * 3 * t * q / 8, HL + .006 + .027 * (1 - (1 - q / 8) ** 1.35)) for q in range(1, 9)]
                P = lambda L_: [(rr * math.cos(a), rr * math.sin(a), zs * z) for a, z in L_]
                if zs > 0:
                    paths.append(P(pts)); e_ = c + d * 3 * t; tips.append(P([(e_, HL + .0325), (e_, HL + .044)]))
                else: paths.append(P(pts + [(c + d * 3 * t, HL + .036)]))
    sweep("hairpins", paths, .0040, .0036, M["hairpin"], parent); sweep("tips", tips, .0036, .0032, M["bare_cu"], parent)
    v, f = [], []
    for a, zs in liner:
        b = len(v)
        for rr in (RI + .0022, RI + .0212):
            for z in (HL - .002, HL + .0032): v.append((rr * math.cos(a), rr * math.sin(a), zs * z))
        f.append((b, b + 1, b + 3, b + 2))
    mesh("liner", v, f, M["paper"], parent)
    for k, (z, dz) in enumerate(((HL + .020, 0),)):         # lacing cord
        pass


def rotor_part(parent, pull=0.0, segs=4):
    h = 2 * HL / segs
    for k in range(segs):
        z = -HL + h * (k + .5); a = (k - 1.5) * .030
        e = empty("seg", (0, 0, z), parent); e.rotation_euler[2] = a
        cyl("rs", .0712, h - .0009, (0, 0, 0), M["lam"], verts=160, bev=.0003, parent=e)
        top = k == segs - 1
        if top or k == 0:
            s = 1 if top else -1; zf = s * (h / 2 - .0003)
            for p in range(6):
                ph = 2 * pi * p / 6; up = s * pull * (1 if p % 2 == 0 else .4) if top else 0
                for rr, an, ln, wd, ro_ in ((.0530, ph - .215, .026, .0062, -.95), (.0530, ph + .215, .026, .0062, .95), (.0655, ph, .021, .0046, 0)):
                    P = (rr * math.cos(an), rr * math.sin(an))
                    q = box("slot", (ln + .004, wd + .0012, .0006), (*P, zf), M["ink"], 0, parent=e); q.rotation_euler[2] = ph + pi / 2 + ro_
                    m = box("mag", (ln, wd, .036), (*P, zf + up - s * .0172), M["magnet"], .0005, parent=e); m.rotation_euler = q.rotation_euler
                a2 = 2 * pi * (p + .5) / 6
                cyl("lh", .0085, .0006, (.040 * math.cos(a2), .040 * math.sin(a2), zf), M["ink"], bev=0, parent=e)
                cyl("rb", .0048, .006, (.040 * math.cos(2 * pi * p / 6), .040 * math.sin(2 * pi * p / 6), zf + s * .003), M["steel"], verts=6, parent=e)
    cyl("rshaft", .017, .36, (0, 0, .02), M["steel"], bev=.002, parent=parent); cyl("sh2", .0215, .19, (0, 0, 0), M["steel"], parent=parent)
    cyl("bore", .009, .001, (0, 0, .2004), M["ink"], bev=0, parent=parent)
    merged = []
    for i in range(20):                                    # splines on the output end
        a = 2 * pi * i / 20; cyl("spl", .0013, .030, (.0172 * math.cos(a), .0172 * math.sin(a), .183), M["steel"], verts=8, bev=0, parent=parent)


def bearing(parent, z, ri=.017, ro=.038, w=.016):
    e = empty("brg", (0, 0, z), parent); rm = (ri + ro) / 2; rb = (ro - ri) * .27
    revolve("bo", [(rm + rb * .62, -w / 2), (ro, -w / 2), (ro, w / 2), (rm + rb * .62, w / 2)], M["nickel_mirror"], e)
    revolve("bi", [(ri, -w / 2), (rm - rb * .62, -w / 2), (rm - rb * .62, w / 2), (ri, w / 2)], M["nickel_mirror"], e)
    revolve("cage", [(rm - .0012, -w * .2), (rm + .0012, -w * .2), (rm + .0012, w * .2), (rm - .0012, w * .2)], M["gold"], e)
    for i in range(10):
        a = 2 * pi * i / 10
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=rb, location=(rm * math.cos(a), rm * math.sin(a), 0))
        b = bpy.context.object; b.data.materials.append(M["nickel_mirror"]); b.parent = e; b.data.polygons.foreach_set("use_smooth", [True] * len(b.data.polygons))


def housing_part(parent, a0=0, a1=2 * pi, z=0):
    e = empty("hous", (0, 0, z), parent)
    prof = [(.1065, -.128), (.119, -.128), (.126, -.124)]
    for i in range(9):
        q = -.100 + i * .0245; prof += [(.119, q - .006), (.127, q - .004), (.127, q + .004), (.119, q + .006)]
    prof += [(.119, .110), (.140, .112), (.140, .128), (.1065, .128)]
    revolve("h", prof, M["cast"], e, a0, a1, n=144)
    for i in range(10):
        a = 2 * pi * (i + .5) / 10
        if a0 <= a <= a1: cyl("fh", .0045, .0006, (.131 * math.cos(a), .131 * math.sin(a), .1284), M["ink"], bev=0, parent=e)
    return e


def endcap(parent, z, s=1):
    e = empty("ecap", (0, 0, z), parent); e.rotation_euler[0] = 0 if s > 0 else pi
    revolve("ec", [(.039, 0), (.140, 0), (.140, .010), (.112, .013), (.060, .020), (.052, .030), (.039, .030)], M["cast"], e, n=128)
    for i in range(10):
        a = 2 * pi * i / 10; o = box("rib", (.062, .005, .010), (.085 * math.cos(a), .085 * math.sin(a), .017), M["cast"], .002, parent=e); o.rotation_euler = (0, .13, a)
        a += pi / 10; cyl("b", .0068, .010, (.131 * math.cos(a), .131 * math.sin(a), .016), M["steel"], verts=6, parent=e); cyl("bw", .0100, .0014, (.131 * math.cos(a), .131 * math.sin(a), .0112), M["steel"], parent=e)
    return e


def resolver(parent, z):
    e = empty("res", (0, 0, z), parent)
    revolve("rs", [(.024, -.004), (.036, -.004), (.036, .004), (.024, .004)], M["lam"], e)
    for i in range(12):
        a = 2 * pi * i / 12; o = box("coil", (.006, .0055, .012), (.0285 * math.cos(a), .0285 * math.sin(a), 0), M["bare_cu"], .0015, parent=e); o.rotation_euler[2] = a


def motor_layers():
    d = empty("mx", parent=root)
    endcap(d, -.31, -1); resolver(d, -.270); bearing(d, -.235)
    housing_part(d, math.radians(35), math.radians(325), -.075)
    st = empty("st", (0, 0, .150), d); stator_part(st)
    ro = empty("ro", (0, 0, .405), d); rotor_part(ro, .02)
    bearing(d, .635); endcap(d, .675, 1)
    return d


def cone_gear(z, r1, r2, h, parent, name="cg"):
    mod = 2 * r1 / z; P = gear_poly(z, mod); k = len(P); s = r2 / r1
    v = [(x, y, 0) for x, y in P] + [(x * s, y * s, h) for x, y in P]
    f = [(q, (q + 1) % k, k + (q + 1) % k, k + q) for q in range(k)] + [tuple(reversed(range(k))), tuple(k + q for q in range(k))]
    o = mesh(name, v, f, M["rim_cut"], parent, smooth=.5); bevel(o, .0003, 1); return o


def differential(parent):
    """Ring gear, half case cut open, two side gears and two planet gears on a cross pin."""
    e = empty("diff", parent=parent)
    ring = empty("rg", (0, 0, -.030), e); prism("rg", gear_poly(66, .0022), .026, M["rim_cut"], ring, twist=.15, steps=8)
    revolve("web", [(.036, .0128), (.062, .0128), (.062, .0136), (.036, .0136)], M["steel_dark"], ring)
    for i in range(10):
        a = 2 * pi * i / 10; cyl("rb", .0055, .007, (.054 * math.cos(a), .054 * math.sin(a), .017), M["steel"], verts=6, parent=ring)
    revolve("case", [(.040, -.016), (.047, -.016), (.047, .040), (.030, .058), (.021, .062), (.021, .084), (.0165, .084), (.0165, .056), (.027, .052), (.040, .036)], M["cast_dark"], e, math.radians(70), math.radians(290), n=96)
    c = empty("c", (0, 0, .012), e)
    for s in (1, -1):
        g = empty("sg", (0, 0, s * .024), c); g.rotation_euler[0] = 0 if s < 0 else pi
        cone_gear(16, .0235, .0125, .012, g)
        cyl("hs", .0125, .17 if s > 0 else .13, (0, 0, -(.085 if s > 0 else .06)), M["steel"], parent=g)
    for s in (1, -1):
        g = empty("pg", (0, s * .024, 0), c); g.rotation_euler = (s * pi / 2, 0, pi / 12)
        cone_gear(12, .0205, .0110, .011, g, "pg"); cyl("pw", .0125, .003, (0, 0, -.002), M["gold"], parent=g)
    cyl("pin", .0062, .092, (0, 0, 0), M["steel"], (pi / 2, 0, 0), parent=c)
    return e


# ---------------------------------------------------------------- charger, port, cooling
def coil_core(parent, loc, r=.017, wire="bare_cu", n=26):
    e = empty("tor", loc, parent)
    prof = [(r * .62, -.007), (r * 1.25, -.007), (r * 1.25, .007), (r * .62, .007)]
    revolve("core", prof, M["ferrite"], e, n=64)
    P = []
    for i in range(n * 12 + 1):
        a = 2 * pi * i / (n * 12) * .92; b = 2 * pi * i / 12; rr = r * .935 + (r * .315 + .0020) * math.cos(b) * 1.0
        P.append((rr * math.cos(a), rr * math.sin(a), .0092 * max(-1, min(1, 1.35 * math.sin(b)))))
    tube_path("wind", P, .00095, M[wire], e, 3); return e


def charger_open(parent):
    W_, D = .30, .22
    box("fl", (W_, D, .008), (0, 0, .004), M["cast"], .003, parent=parent); frame_box("wl", (W_, D), (W_ - .018, D - .018), .060, (0, 0, .038), M["cast"], parent, .003)
    bevel(merged_boxes("fn", [(-.138 + i * .0138, s * (D / 2 + .005), .036, .004, .010, .050) for i in range(21) for s in (-1, 1)], M["cast"], parent), .001, 2)
    for x in (-1, -.33, .33, 1):
        for s in (-1, 1): cyl("bs", .007, .058, (x * .139, s * .099, .039), M["cast"], parent=parent); cyl("bh", .003, .001, (x * .139, s * .099, .0684), M["ink"], bev=0, parent=parent)
    e = empty("in", (0, 0, .010), parent); b = pcb(e, .276, .196, 23, 5, 2, .55)
    for i in range(3): coil_core(e, (-.105, .062 - i * .043, .014), .016, "hairpin")
    for i in range(4): cyl("bc", .0135, .042, (-.050 + (i % 2) * .030, .070 - (i // 2) * .030, .023), M["blue_cap"], parent=e); cyl("bt", .0118, .0006, (-.050 + (i % 2) * .030, .070 - (i // 2) * .030, .0442), M["alu_fin"], bev=0, parent=e)
    for i in range(2):                                      # transformers: ferrite E-core with yellow tape
        x, y = .060, .045 - i * .070
        box("tf", (.050, .046, .030), (x, y, .018), M["ferrite"], .002, parent=e); box("ty", (.034, .054, .024), (x, y, .018), M["yellow"], .004, parent=e); box("tc", (.014, .058, .020), (x, y, .018), M["bare_cu"], .004, parent=e)
    for i in range(6): box("fet", (.004, .015, .020), (.112, .070 - i * .024, .013), M["chip_black"], .0005, parent=e); box("fth", (.0015, .015, .026), (.1150, .070 - i * .024, .016), M["tin"], .0003, parent=e)
    box("hs", (.006, .16, .034), (.1195, .010, .020), M["alu_fin"], .001, parent=e)
    for y in (-.05, .02): cyl("hv", .010, .07, (.175, y, .038), M["orange"], (0, pi / 2, 0), 32, parent=parent); cyl("hr", .014, .012, (.155, y, .038), M["black_plastic"], (0, pi / 2, 0), 32, parent=parent)


def port(parent):
    """CCS2 combined inlet: 7 signal/AC contacts on top, two large DC contacts below. Faces +X. Proportions approximate."""
    e = empty("port", parent=parent); e.rotation_euler = (pi / 2, 0, pi / 2)      # local XY = face, +Z = towards the viewer
    k = 40
    P1 = [(.031 * math.cos(a), .031 * math.sin(a)) for a in [math.radians(-215 + 250 * i / k + 0) for i in range(k + 1)]]
    P1 = [(x, min(y, .023)) for x, y in P1]
    box("plate", (.150, .190, .006), (0, -.018, -.022), M["black_plastic"], .012, parent=e, seg=6)
    # flap well (body colour), hinge, seals
    frame_box("well", (.166, .206), (.150, .190), .030, (0, -.018, -.012), M["paint"], e, .002)
    def shell(pol, name, off=.0035):
        cx = sum(p[0] for p in pol) / len(pol); cy = sum(p[1] for p in pol) / len(pol)
        o = [(cx + (x - cx) * (1 + off / .03), cy + (y - cy) * (1 + off / .03)) for x, y in pol]; n = len(pol); v = []; 
        for z in (-.020, .012): v += [(x, y, z) for x, y in o] + [(x, y, z) for x, y in pol]
        f = []
        for i in range(n):
            j = (i + 1) % n; f += [(i, j, 2 * n + j, 2 * n + i), (n + j, n + i, 3 * n + i, 3 * n + j), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i)]
        mesh(name, v, f, M["slot_plastic"], e, smooth=.5)
    shell(P1, "top"); prism("topf", [(x * .99, y * .99) for x, y in P1], .010, M["black_plastic"], e, z0=-.020)
    slot = [(.0365 * 0 + s * .0150 + .0165 * math.cos(a), -.054 + .0165 * math.sin(a)) for s, r0 in ((1, -90), (-1, 90)) for a in [math.radians(r0 + 180 * i / 20) for i in range(21)]]
    shell(slot, "dc"); prism("dcf", slot, .010, M["black_plastic"], e, z0=-.020)
    def contact(x, y, r):
        revolve("sl", [(r * 1.32, -.012), (r * 1.75, -.012), (r * 1.75, .009), (r * 1.32, .009)], M["black_plastic"], e, n=48).location = (x, y, 0)
        cyl("pn", r, .018, (x, y, -.004), M["tin"], bev=r * .35, parent=e); cyl("tip", r * .55, .001, (x, y, .0053), M["slot_plastic"], bev=0, parent=e)
    for x, y, r in ((0, 0, .0030), (-.0145, .0005, .0030), (.0145, .0005, .0030), (-.0085, -.0150, .0030), (.0085, -.0150, .0030), (-.0085, .0135, .0016), (.0085, .0135, .0016)): contact(x, y, r)
    for s in (-1, 1): contact(s * .0150, -.054, .0042)
    for x, y in ((-.066, .066), (.066, .066), (-.066, -.102), (.066, -.102)): cyl("scr", .005, .003, (x, y, -.018), M["steel"], parent=e); cyl("sx", .0022, .0004, (x, y, -.0163), M["ink"], verts=6, bev=0, parent=e)
    box("led", (.040, .0035, .001), (0, .052, -.0185), M["glow_g"], .0004, parent=e)
    # body panel around the opening + open flap
    frame_box("panel", (1.2, 1.2), (.166, .206), .004, (0, -.018, .004), M["paint"], e, .004)
    fl = empty("flap", (.090, -.018, .008), e); fl.rotation_euler[1] = -1.15
    box("flp", (.164, .204, .006), (.093, 0, 0), M["paint"], .012, parent=fl, seg=6); box("fli", (.150, .190, .003), (.093, 0, -.004), M["black_plastic"], .008, parent=fl)
    return e


M["paint"] = mat("paint", (0.42, 0.44, 0.46), 0.28, 0.75, coat=1.0, coat_r=0.03)


def dress(root_):
    """Extra real-world parts on the platform: clamps, plugs, stickers, tank, compressor, looms, tyre lettering."""
    for sx in (-1, 1):
        for y in (-.09, .09): warn((sx * 1.0 if sx > 0 else .90, y * 5.6, .2935), .03, root_, (0, 0, pi / 2))
    for x in (-.72, -.36, 0, .36, .72):
        for sy, h in ((-.48, .318), (-.53, .318)): cyl("clamp", .0150, .010, (x, sy, h), M["steel"], (0, pi / 2, 0), 32, parent=root_)
        for sy in (-.055, .055): box("clip", (.018, .030, .030), (x * .75, sy + .56, .309), M["black_plastic"], .004, parent=root_)
    t = empty("tank", (1.62, -.30, .60), root_)
    box("tb", (.16, .13, .12), (0, 0, 0), M["tank"], .022, parent=t, seg=5); cyl("tcap", .026, .022, (.02, 0, .072), M["blue_cap"], parent=t); box("tl", (.161, .131, .035), (0, 0, -.030), M["coolant"], .020, parent=t, seg=5)
    c = empty("ac", (1.70, .02, .52), root_)
    cyl("acb", .055, .17, (0, 0, 0), M["cast"], (pi / 2, 0, 0), parent=c); cyl("acc", .058, .03, (0, .09, 0), M["cast_dark"], (pi / 2, 0, 0), parent=c); cyl("ach", .013, .06, (-.03, .02, .07), M["orange"], parent=c)
    for sy in (-.60, .60):                                  # low-voltage looms along the sills
        cable([(-1.3, sy * .7, .42), (-1.0, sy, .33), (0, sy, .305), (1.0, sy, .33), (1.5, sy * .7, .42)], .0075, M["sleeve"], root_)
    for sx in (-1, 1):
        for sy in (-1, 1):                                  # half-shaft boots, brake hoses, tyre lettering
            for y in (.30, .56):
                for k in range(4): cyl("boot", .042 - k * .0055, .012, (sx * 1.45, sy * (y + (k * .012 if y < .4 else -k * .012)), .345), M["rubber"], (pi / 2, 0, 0), 40, bev=.004, parent=root_)
            cable([(sx * 1.45 - .1, sy * .46, .50), (sx * 1.45 - .12, sy * .60, .56), (sx * 1.45 - .09, sy * .72, .45)], .005, M["rubber"], root_)
            e = empty("letters", (sx * 1.45, sy * .81, .345), root_); e.rotation_euler = (-sy * pi / 2, 0, 0)
            for word, start in (("VELTRON", 1.1), ("235/45 R18", 4.2)):
                for i, ch in enumerate(word):
                    a = start - i * .115
                    text(ch, (.293 * math.cos(a), .293 * math.sin(a), .1218), .030, M["tyre_l"], (0, 0, a - pi / 2), .0008, parent=e)


M["tyre_l"] = mat("tyre_l", (0.05, 0.05, 0.052), 0.55)


def flow_path(pts, m, r, parent=None): return tube_path("flow", bezier_pts(pts, 24), r, M[m], parent)


def plat(lid=0.0, **k):
    b = build_platform(root, lid=lid, **k); dress(root); return b


def sh_plat():
    plat(); studio((0, 0, .4), 1.0, 1.7); c = cam((0, 0, 6.9), (0, 0, 0), 50); c.rotation_euler = (0, 0, pi / 2 + .16)
def sh_bdrop():
    root.location.z = .80; build_platform(root, raise_batt=-.72, top=False); studio((0, 0, .7), 1.0, 1.7); cam((3.6, -3.3, 1.55), (.25, 0, .62), 44)
def sh_bopen():
    pack(root); lid_part(root, .62); studio((0, 0, .25), 1.0, 1.1); cam((2.15, -1.75, 1.25), (0, 0, .30), 40)
def sh_layers():
    layers(); studio((0, 0, .95), 1.0, 1.7); cam((4.2, -3.5, 2.55), (0, 0, .92), 41)
def foam_cover(parent, x1):
    from mathutils import noise
    nx, ny = 330, 300; x0, y0, y1 = -.92, -.60, .60; v, f = [], []
    def h(x, y):
        edge = x1 + .05 * noise.noise(Vector((y * 7, 3, 1))) + .025 * noise.noise(Vector((y * 26, 9, 1)))
        t = max(0, min(1, (edge - x) / .035)); n = noise.noise(Vector((x * 16, y * 16, 0))) * .5 + noise.noise(Vector((x * 60, y * 60, 4))) * .25
        return .080 + (.0225 + .020 * n) * t * t * (3 - 2 * t) if t > 0 else .078
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + (x1 + .10 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny; v.append((x, y, h(x, y)))
    for i in range(nx):
        for j in range(ny):
            a = i * (ny + 1) + j; f.append((a, a + ny + 1, a + ny + 2, a + 1))
    mesh("cover", v, f, M["foam"], parent, smooth=3)


def sh_foam():
    pack(root, foam_x=.52, coll=False); foam_cover(root, .22); studio((.4, 0, .1), .8, .7); cam((1.32, -.52, .60), (.36, -.02, .07), 40, 18)
def sh_cells():
    pack(root, foam_x=-9, coll=False); studio((0, 0, .1), .9, .9); cam((1.02, -.10, .185), (-.2, .02, .07), 22, 16, (.55, -.05, .1))
def sh_hero():
    pack(root, foam_x=.18, coll=False); studio((.2, 0, .16), .8, .5)
    o = link(bpy.data.objects.new("hero", bpy.data.meshes["cell4680"]), root); o.location = (.35, -.02, .150); cam((.86, -.36, .30), (.35, -.02, .185), 60, 9)
def sh_cellcut():
    e = empty("ce", (0, 0, .001), root); e.rotation_euler[2] = math.radians(-20); cell_open(e); studio((0, 0, .06), 1.0, .17); cam((.235, -.20, .165), (0, 0, .074), 66, 22)
def sh_roll():
    e = empty("jr", (0, 0, .002), root); spiral_cell(e); studio((0, .03, .04), 1.0, .17); cam((.235, -.085, .235), (.022, .046, .026), 47, 20)
def sh_cable():
    plat(); flow("glow_o"); studio((0, .3, .4), .8, 1.3); cam((-1.10, .72, .56), (.5, .42, .30), 24, 11, (-.5, .5, .33))
def sh_inv():
    inverter_layers(root); studio((0, 0, .22), 1.0, .5); cam((.86, -.80, .74), (0, 0, .235), 50, 20)
def sh_pcb():
    L = inverter_layers(root, g=.105)
    for x in L[4:]:
        for o in x.children_recursive: o.hide_render = True
    studio((0, 0, .30), 1.0, .3); cam((.26, -.27, .50), (.02, -.02, .295), 52, 18)
def sh_sic():
    e = empty("m", parent=root); module(e, 0, 0, .0); module(e, 0, .075, 0); module(e, 0, -.075, 0); studio((0, 0, .01), 1.0, .11); cam((.085, -.085, .150), (.004, .004, .004), 58, 22)
def sh_motor():
    d, _ = build_drive(root, cut=CUT); d.rotation_euler = (pi / 2, 0, pi / 2); d.location = (0, 0, .26)
    for o in list(d.children):
        if o.name.startswith(("stator", "rotor")):
            for q in o.children_recursive: q.hide_render = True
    s = empty("s2", parent=d); stator_part(s, *CUT); r_ = empty("r2", parent=d); rotor_part(r_, 0); bearing(r_, .108); studio((0, 0, .26), .9, .42); cam((1.02, -.60, .60), (.09, .03, .27), 52, 18)
def sh_motorx():
    d = motor_layers(); d.rotation_euler = (0, 0, 0); d.location = (0, 0, .36); studio((0, 0, .54), 1.0, .8); cam((1.55, -1.35, 1.30), (0, 0, .535), 57, 20)
def sh_hair():
    s = empty("s", (0, 0, .25), root); s.rotation_euler = (pi / 2, 0, pi / 2); stator_part(s); h = empty("h", (0, 0, .25), root); h.rotation_euler = s.rotation_euler; housing_part(h); studio((.1, 0, .28), 1.0, .3); cam((.36, -.17, .40), (.095, -.040, .325), 62, 15)
def sh_mag():
    s = empty("s", (0, 0, .20), root); s.rotation_euler = (pi / 2, 0, pi / 2); rotor_part(s, .032); studio((.08, 0, .2), 1.0, .3); cam((.42, -.26, .36), (.075, 0, .20), 60, 18)
def sh_gears():
    sh_motor_only(); studio((.2, 0, .26), 1.0, .34); cam((.62, -.10, .50), (.185, .085, .255), 60, 18)
def sh_motor_only():
    d, _ = build_drive(root, cut=CUT); d.rotation_euler = (pi / 2, 0, pi / 2); d.location = (0, 0, .26)
    for o in list(d.children):
        if o.name.startswith(("stator", "rotor")):
            for q in o.children_recursive: q.hide_render = True
    s = empty("s2", parent=d); stator_part(s, *CUT); r_ = empty("r2", parent=d); rotor_part(r_, 0)
def sh_diff():
    e = empty("d", (0, 0, .12), root); e.rotation_euler = (0, pi / 2, 0); q = differential(e); q.rotation_euler[2] = math.radians(-118); studio((.02, 0, .12), 1.0, .22); cam((.27, -.30, .25), (.018, 0, .118), 58, 20)
def sh_wheel():
    plat(); studio((1.4, -.8, .4), .8, 1.1); cam((2.62, -1.72, .20), (1.25, -.62, .36), 28, 11, (1.45, -.85, .35))
def sh_regen():
    plat(); flow("glow_g"); studio((0, 0, .4), .75, 1.6); cam((-3.7, 3.1, 3.0), (0, .05, .15), 50)
def sh_port():
    e = empty("p", (0, 0, .80), root); port(e); studio((0, 0, .78), 1.0, .32)
    ld = bpy.data.lights.new("pf", "AREA"); ld.size = .25; ld.energy = 1.6; o = link(bpy.data.objects.new("pf", ld)); o.location = (.55, .12, .98); o.visible_camera = False; o.rotation_euler = (Vector((0, 0, .77)) - o.location).to_track_quat("-Z", "Y").to_euler()
    cam((.50, -.17, .85), (0, .006, .778), 58, 18)
def sh_obc():
    e = empty("o", (0, 0, .10), root); charger_open(e); studio((0, 0, .13), 1.0, .32); cam((.40, -.36, .50), (.0, .0, .125), 52, 20)
def sh_cool():
    b = plat(lid=-9)
    for o in list(b.children):
        if o.name.startswith("ribbon") and not o.name.startswith("ribbon_port"): o.data.materials[0] = M["glow_b"]
    for sy in (-.48, -.53): flow_path([(-1.15, sy + .3, .50), (-.98, sy + .1, .42), (-.85, sy, .318), (.85, sy, .318), (1.0, sy + .1, .42), (1.2, sy + .3, .50)], "glow_b", .0125, root)
    studio((0, 0, .4), .8, 1.7); cam((3.6, -3.1, 2.9), (.15, 0, .25), 50)
def sh_final():
    b = build_platform(root, lid=-9); dress(root); foam_block(b, .0); collectors(b, frac=.5); lid_part(root, .95)
    for o in bpy.data.objects:
        if o.name.startswith("inverter"): o.location.z += .42
        if o.name.startswith("obc") and o.type == "EMPTY": o.location.z += .78
        if o.name.startswith(("cable", "clip", "clamp")) and o.parent == root and (o.type != "CURVE" or o.data.bevel_depth < .02): o.hide_render = True
    studio((0, 0, .6), 1.0, 1.7); cam((4.6, -3.7, 3.3), (0, 0, .46), 47)
SHOTS = {k[3:]: v for k, v in list(globals().items()) if k.startswith("sh_") and k != "sh_motor_only"}
