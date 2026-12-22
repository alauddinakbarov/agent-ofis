"""EV 004 animation: every shot = build + camera path + part motion, baked per frame (so motion blur works).
Env: SHOT=<name> FR=a-b (local frames) or AT=0,.5,1 (sheet stills), DUR=<seconds>, OUT=<prefix>, RES, SAMPLES."""
import os
SH = os.environ["SHOT"]; os.environ["SHOT"] = "_none"
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ev004.py")).read().replace("\nrender()\n", "\n")
exec(src)
FPS = 30; DUR = float(os.environ.get("DUR", "4")); N = max(2, round(DUR * FPS))
O = bpy.data.objects
cl = lambda x, a=0., b=1.: max(a, min(b, x))
seg = lambda u, a, b: cl((u - a) / (b - a))
io = lambda t: t * t * (3 - 2 * t)                       # smooth
out = lambda t: 1 - (1 - t) ** 3                          # fast start, soft stop
inn = lambda t: t ** 3
back = lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2   # overshoot
mixv = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
TR = []                                                   # (object, fn(u)->{loc,rot,scale,hide})
PR = []                                                   # (id, path, fn(u)->value)


def mv(o, fn): TR.append((o, o.location.copy(), o.rotation_euler.copy(), fn)); return o
def prop(owner, path, fn): PR.append((owner, path, fn))
def named(p): return [o for o in O if o.name.split(".")[0] == p]


def path(*K, focus=None, fstop=None, ease=io, shake=None):
    """Camera keys (u, loc, look, lens). Spline in position, eased globally; look and lens follow."""
    c = sc.camera or cam(K[0][1], K[0][2], K[0][3], 18); TR.append((c, None, None, None)); c["k"] = 1
    P = [Vector(k[1]) for k in K]; L = [Vector(k[2]) for k in K]
    def ev(A, i, t):
        a, b = A[i], A[i + 1]; p = A[i - 1] if i else a * 2 - b; n = A[i + 2] if i + 2 < len(A) else b * 2 - a
        return .5 * ((2 * a) + (b - p) * t + (2 * p - 5 * a + 4 * b - n) * t * t + (3 * a - p - 3 * b + n) * t ** 3)
    def f(u):
        u = ease(u) if ease else u; i = 0
        while i < len(K) - 2 and u > K[i + 1][0]: i += 1
        t = seg(u, K[i][0], K[i + 1][0]); lo, lk = ev(P, i, t), ev(L, i, t)
        if shake:
            k = shake(u); lo = lo + Vector((math.sin(u * 211), math.sin(u * 173 + 1), math.sin(u * 251 + 2))) * k
        return lo, lk, K[i][3] + (K[i + 1][3] - K[i][3]) * t
    path.f = f; path.focus = focus; path.fstop = fstop


def bake(frames):
    c = sc.camera; sc.frame_start, sc.frame_end = 0, N
    for fr in frames:
        u = fr / N; lo, lk, ln = path.f(u)
        c.location = lo; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = (lk - lo).to_track_quat("-Z", "Y"); c.data.lens = ln
        fo = path.focus(u) if path.focus else lk; c.data.dof.focus_distance = (Vector(fo) - lo).length
        for p in ("location", "rotation_quaternion"): c.keyframe_insert(p, frame=fr)
        c.data.keyframe_insert("lens", frame=fr); c.data.dof.keyframe_insert("focus_distance", frame=fr)
        for o, l0, r0, fn in TR:
            if fn is None: continue
            d = fn(u)
            if "loc" in d: o.location = l0 + Vector(d["loc"]); o.keyframe_insert("location", frame=fr)
            if "rot" in d: o.rotation_euler = [a + b for a, b in zip(r0, d["rot"])]; o.keyframe_insert("rotation_euler", frame=fr)
            if "scale" in d: s = d["scale"]; o.scale = s if isinstance(s, tuple) else (s,) * 3; o.keyframe_insert("scale", frame=fr)
            if "hide" in d: o.hide_render = d["hide"]; o.keyframe_insert("hide_render", frame=fr)
        for ow, pa, fn in PR:
            exec(f"ow.{pa} = fn(u)"); ow.keyframe_insert(pa, frame=fr)


def flowtube(pts, r, m, a, b, tail=.22, parent=None):
    """Light pulse running through a tube between u=a and u=b; stays lit behind it when tail >= 1."""
    o = tube_path("flow", pts, r, M[m], parent); d = o.data; d.use_fill_caps = True
    prop(d, "bevel_factor_end", lambda u: cl(seg(u, a, b) * (1 + (tail if tail < 1 else 0)), .001, 1))
    prop(d, "bevel_factor_start", lambda u: cl(seg(u, a, b) * (1 + tail) - tail, 0, .999) if tail < 1 else 0)
    return o


HV = lambda sy: bezier_pts([(-.92, sy, .345), (-.6, sy + .56, .315), (.6, sy + .56, .315), (1.0, sy + .3, .36), (1.12, sy, .52), (1.25, sy, .56)], 24)


def rotating_field(strength=5.0, turns=1.5, col=(1, .30, .04), start=0):
    """Copper lights up in a 3-pole-pair wave that travels around the stator."""
    for nm in ("hairpin", "bare_cu"):
        nt = M[nm].node_tree; b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); at = nt.nodes.new("ShaderNodeMath"); at.operation = "ARCTAN2"
        ph = nt.nodes.new("ShaderNodeValue"); m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = "MULTIPLY_ADD"; m3.inputs[1].default_value = 3
        sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; pw = nt.nodes.new("ShaderNodeMapRange"); pw.interpolation_type = "SMOOTHERSTEP"
        pw.inputs["From Min"].default_value = .2; pw.inputs["To Max"].default_value = strength
        nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs["Y"], at.inputs[0]); nt.links.new(sp.outputs["X"], at.inputs[1])
        nt.links.new(at.outputs[0], m3.inputs[0]); nt.links.new(ph.outputs[0], m3.inputs[2]); nt.links.new(m3.outputs[0], sn.inputs[0]); nt.links.new(sn.outputs[0], pw.inputs["Value"])
        nt.links.new(pw.outputs[0], b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = (*col, 1)
        prop(nt, f'nodes["{ph.name}"].outputs[0].default_value', lambda u: -2 * pi * 3 * turns * inn(cl(u)) if False else -2 * pi * turns * u * (.35 + .65 * u) * 3)


def ball(p, r, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=p); o = bpy.context.object
    o.data.materials.append(M[m]); o.parent = parent; o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o


M["glass"] = mat("glass", (.9, .95, 1), .03, coat=.5)
M["glass"].node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1
M["liq_o"] = mat("liq_o", (1, .28, .03), .15, emit=(1, .25, .02), emit_s=1.2)
M["heat"] = mat("heat", (1, .12, .03), .4, emit=(1, .08, .01), emit_s=1.6)
M["dim"] = mat("dim", (.05, .05, .055), .5)
A = {}
def shot(f): A[f.__name__[2:]] = f; return f


# ------------------------------------------------------------ platform and battery
@shot
def a_plat():
    sh_plat(); c = sc.camera
    path((0, (0, .02, 5.2), (0, 0, 0), 42), (1, (0, .02, 7.0), (0, 0, 0), 50), ease=out)
    old = path.f; r = lambda u: pi / 2 + .50 - .42 * out(u)
    path.roll = r
@shot
def a_bdrop():
    sh_bdrop(); b = O["battery"]; mv(b, lambda u: {"loc": (0, 0, .72 * (1 - out(seg(u, .05, .75))) - .0)})
    path((0, (3.1, -3.7, 1.95), (.25, 0, 1.05), 44), (1, (3.9, -2.9, 1.40), (.25, 0, .52), 44))
@shot
def a_weight():
    e = pack(root); lid_part(e, .126); box("ph", (.20, .62, .055), (-.89, 0, .150), M["ecoat"], .012, parent=e)
    mv(e, lambda u: {"loc": (0, 0, .9 * (1 - inn(seg(u, 0, .16)))) if u < .16 else (0, 0, .035 * abs(math.sin(seg(u, .16, .32) * pi)) * (1 - seg(u, .16, .32)))})
    studio((0, 0, .2), 1.0, 1.1); path((0, (2.3, -1.5, .34), (.1, 0, .16), 26), (1, (1.62, -1.10, .24), (.1, 0, .12), 24), ease=None, shake=lambda u: .012 * max(0, 1 - abs(u - .19) / .06))
@shot
def a_bopen():
    sh_bopen(); l = O["lidp"]; mv(l, lambda u: {"loc": (0, 0, -.49 * (1 - back(seg(u, .08, .9)))), "rot": (0, -.10 * io(seg(u, .25, 1)), 0)})
    path((0, (2.2, -1.85, .70), (0, 0, .16), 42), (1, (1.75, -1.45, 1.42), (.05, 0, .22), 40))
@shot
def a_layers():
    sh_layers(); t = O["battery"]
    P = [(O["L1"], .30, .0, .010), (O["L2"], .60, .12, 0), (O["L3"], .945, .24, 0), (O["L4"], 1.215, .36, 0), (O["lidp"], 1.68, .48, .126)]
    for o, h, a, z in P: mv(o, lambda u, h=h, a=a, z=z: {"loc": (0, 0, -(h - z) * (1 - back(seg(u, .02 + (.5 - a) * .55, .42 + (.5 - a) * .75))))})
    path((0, (3.4, -3.3, 1.2), (0, 0, .35), 46), (.6, (4.2, -2.9, 2.2), (0, 0, .85), 41), (1, (4.6, -2.2, 2.7), (0, 0, .92), 41))
@shot
def a_foam():
    pack(root, foam_x=.80, coll=False); studio((.4, 0, .1), .8, .7)
    foam_cover(root, .60); c = O["cover"]; foam_cover(root, -.10); d = O["cover.001"]; foam_cover(root, .25); e_ = O["cover.002"]
    mv(c, lambda u: {"loc": (0, 0, -.05 * io(seg(u, .05, .35)))}); mv(e_, lambda u: {"loc": (0, 0, -.05 * io(seg(u, .35, .65)))}); mv(d, lambda u: {"loc": (0, 0, 0)})
    path((0, (1.55, -.70, .62), (.62, -.10, .07), 40), (1, (1.02, -.42, .52), (.10, .02, .07), 40))
@shot
def a_cells():
    sh_cells(); path((0, (.86, -.10, .155), (.1, -.03, .085), 20), (.75, (.05, .0, .150), (-.7, .02, .085), 20), (1, (-.22, .02, .30), (-.95, .04, .10), 24), ease=None)
@shot
def a_hero():
    sh_hero(); h = O["hero"]; mv(h, lambda u: {"loc": (0, 0, -.138 * (1 - out(seg(u, 0, .4)))), "rot": (0, 0, 1.6 * u)})
    path((0, (.80, -.50, .22), (.35, -.02, .13), 58), (.4, (.86, -.36, .30), (.35, -.02, .185), 62), (1, (.93, -.12, .30), (.35, -.02, .190), 72))
@shot
def a_cellcut():
    sh_cellcut(); dz = {"flower": .006, "aldisc": -.018, "cap": -.036}
    lift = .055 * .35
    for n_, k in (("roll", -lift), ("flower", -lift + .011), ("aldisc", -lift - .016), ("cap", -lift - .032)): mv(O[n_], lambda u, k=k, n_=n_: {"loc": (0, 0, k * (1 - back(seg(u, .30 + .08 * (n_ == "roll"), .85))))})
    path((0, (-.02, -.31, .14), (0, 0, .055), 66), (.45, (.20, -.24, .16), (0, 0, .062), 66), (1, (.25, -.175, .165), (0, 0, .072), 66))
@shot
def a_roll():
    sh_roll(); path((0, (.10, -.13, .20), (.004, .002, .05), 70), (.4, (.22, -.10, .23), (.02, .03, .035), 52), (1, (.24, .04, .19), (.040, .085, .030), 50))


def lattice(charge):
    """Between two electrode sheets: lithium dots travel through the separator into the graphite (or back)."""
    studio((0, 0, .05), .8, .16); e = empty("lat", parent=root)
    box("cu", (.004, .10, .09), (-.046, 0, .05), M["bare_cu"], .0005, parent=e); box("al", (.004, .10, .09), (.046, 0, .05), M["alufoil"], .0005, parent=e)
    for i in range(9): box("gr", (.020, .096, .0022), (-.032, 0, .012 + i * .0095), M["graphite"], .0006, parent=e)
    R = random.Random(3)
    for i in range(150):
        o = ball((.022 + R.random() * .020, R.uniform(-.045, .045), R.uniform(.010, .090)), R.uniform(.0028, .0050), "cathode", e)
    box("sep", (.0016, .098, .088), (-.003, 0, .05), M["separator"], .0003, parent=e).data.materials[0] = M["glass"]
    for i in range(34):
        y = R.uniform(-.040, .040); z0 = R.uniform(.015, .085); lane = .0168 + R.randrange(8) * .0095; t0 = R.uniform(0, .5)
        o = ball((0, 0, 0), .0019, "glow_g" if charge else "glow_o", e)
        def f(u, y=y, z0=z0, lane=lane, t0=t0):
            t = io(seg(u, t0, t0 + .5)); t = t if charge else 1 - t
            return {"loc": (.018 - .052 * t, y, z0 + (lane - z0) * cl(t * 1.5))}
        mv(o, f)
    a, b = (.075, -.215, .115), (-.02, -.215, .125)
    if charge: path((0, a, (.004, 0, .05), 50), (1, b, (-.012, 0, .055), 54))
    else:
        flowtube([(-.0485, -.052, .008), (-.0485, -.052, .092), (-.0485, .0, .100), (-.0485, .06, .12)], .0016, "glow_o", .3, 1, 1, e); path((0, b, (-.012, 0, .055), 54), (1, (-.085, -.190, .125), (-.026, 0, .055), 50))
A["ion_in"] = lambda: lattice(True); A["ion_out"] = lambda: lattice(False)


# ------------------------------------------------------------ inverter
@shot
def a_cable():
    plat(); studio((0, .3, .4), .8, 1.3)
    for sy in (-.055, .055): flowtube(HV(sy), .0128, "glow_o", 0, .92, .35, root)
    path((0, (-1.25, .82, .60), (-.4, .52, .32), 24), (.55, (-.25, .78, .50), (.6, .50, .32), 22), (1, (.75, .60, .52), (1.35, .02, .50), 24), ease=None)
@shot
def a_inv():
    sh_inv(); K = [("l1", .058, .28), ("l2", .142, .21), ("l3", .236, .14), ("l4", .320, .07), ("l5", .362, 0)]
    for n_, h, a in K: mv(O[n_], lambda u, h=h, a=a: {"loc": (0, 0, -(h - (.03 if n_ == "" else 0)) * .92 * (1 - back(seg(u, .22 + a, .62 + a))))})
    for o in named("lb"): mv(o, lambda u: {"loc": (0, 0, -.021 + .050 * out(seg(u, .0, .22)) - .029 * 0), "rot": (0, 0, 14 * seg(u, 0, .22))})
    for o in named("lbw"): mv(o, lambda u: {"loc": (0, 0, -.021 + .050 * out(seg(u, .0, .22)))})
    path((0, (.55, -.95, .52), (0, 0, .08), 52), (.45, (.80, -.86, .64), (0, 0, .15), 50), (1, (1.02, -.56, .78), (0, 0, .24), 50))
@shot
def a_pcb():
    sh_pcb(); z = .055 + .105 * 2.25 + .0024
    for q in range(5):
        y = -.08 + q * .037; flowtube([Vector((-.15 + .3 * i / 30, y + .012 * math.copysign(1, math.sin(i * .7 + q)) * (i % 7 > 3), z)) for i in range(31)], .0007, "glow_o", q * .1, .5 + q * .1, .15, root)
    path((0, (-.04, -.24, .40), (-.08, -.03, .295), 50), (1, (.22, -.17, .44), (.06, .02, .292), 56), ease=None)
@shot
def a_sic():
    sh_sic(); D = [o for o in O if o.name.split(".")[0] == "dieg"]; D.sort(key=lambda o: (o.parent.location.y, o.location.x, o.location.y))
    for i, o in enumerate(D):
        m = mat("dg", (.7, .7, .7), .3, 1.0, emit=(1, .33, .04), emit_s=0); o.data.materials[0] = m
        ph = (i % 8) * .125 + (i // 8) / 3
        prop(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', lambda u, ph=ph: 6 * max(0, math.sin(2 * pi * (u * 7 + ph))) ** 4)
    path((0, (.02, -.12, .11), (-.018, .0, .004), 62), (1, (.095, -.05, .10), (.016, .008, .004), 62), ease=None)


def wave_pts(phase, amp, x0, x1, y, z, n=90, k=3.0, f=lambda x: 1): return [Vector((x0 + (x1 - x0) * i / n, y, z + amp * f(i / n) * math.sin(2 * pi * k * i / n + phase))) for i in range(n + 1)]
@shot
def a_waves3():
    L = inverter_layers(root, g=.0); [setattr(o, "hide_render", True) for l in L[2:] for o in l.children_recursive]; studio((.25, 0, .1), .9, .5)
    for i, y in enumerate((-.075, 0, .075)):
        P = wave_pts(i * 2 * pi / 3, .038, .24, .95, y, .10, f=lambda t: io(cl(t * 4))); P[0] = Vector((.235, y, .035)); flowtube(P, .0042, "glow_o", .18 + i * .16, .60 + i * .16, 1, root)
    for y in (-.05, .05): flowtube([Vector((-.60 + i * .02, y, .035)) for i in range(20)], .0042, "glow_o", 0, .22, 1, root)
    path((0, (-.45, -.70, .45), (-.10, 0, .05), 36), (1, (.95, -.80, .52), (.38, 0, .08), 38))


# ------------------------------------------------------------ motor
def spin(o, turns, axis=2, e=lambda u: u * u): return mv(o, lambda u: {"rot": tuple(2 * pi * turns * e(u) if i == axis else 0 for i in range(3))})
def motor_gears(turns, e=lambda u: u):
    r = O.get("r2"); spin(r, turns, e=e); d = O["g1"]; spin(d, turns, e=e); spin(O["g2"], -turns / 3, e=e); spin(O["g3"], -turns / 3, e=e); spin(O["g4"], turns / 9, e=e)
@shot
def a_motor():
    sh_motor(); rotating_field(3.0, .8); motor_gears(.9, lambda u: u * u)
    path((0, (1.5, -.25, .72), (.09, .03, .26), 46), (1, (.86, -.72, .52), (.09, .03, .27), 52), ease=out)
@shot
def a_motorx():
    sh_motorx(); d = O["mx"]; K = []
    for o in d.children:
        z = o.location.z; tgt = {"st": 0, "ro": .0, "hous": 0}.get(o.name, .0); K.append(o)
        if o.name.startswith("ecap"): tgt = .130 if z > 0 else -.130
        if o.name.startswith("brg"): tgt = .108 if z > 0 else -.108
        if o.name.startswith("res"): tgt = -.120
        a = .30 * (1 - cl((z + .31) / .985)); mv(o, lambda u, z=z, t=tgt, a=a: {"loc": (0, 0, (t - z) * (1 - back(seg(u, .05 + a, .55 + a))))})
    path((0, (1.0, -1.3, .60), (0, 0, .36), 60), (1, (1.75, -1.0, 1.35), (0, 0, .535), 56))
@shot
def a_stator():
    s = empty("s", (0, 0, .25), root); s.rotation_euler = (pi / 2, 0, pi / 2); stator_part(s); h = empty("h", (0, 0, .25), root); h.rotation_euler = s.rotation_euler; housing_part(h); studio((.1, 0, .25), 1.0, .4)
    path((0, (1.05, -.12, .33), (0, 0, .25), 60), (.8, (.72, -.02, .26), (0, 0, .25), 66), (1, (.72, -.02, .26), (0, 0, .25), 66), ease=out)
@shot
def a_rotor():
    sh_motor_only(); h = O["r2"]; mv(h, lambda u: {"loc": (0, 0, .30 * io(seg(u, 0, .7))), "rot": (0, 0, 2 * pi * 2 * u * u)})
    for o in O["gears"].children_recursive: o.hide_render = True
    studio((.12, 0, .26), .9, .45); path((0, (.82, -.62, .52), (.06, 0, .25), 50), (1, (1.02, -.74, .52), (.22, 0, .25), 50))
@shot
def a_hair():
    sh_hair(); rotating_field(6.0, 1.2); path((0, (.36, -.17, .40), (.095, -.040, .325), 62), (1, (.34, .16, .41), (.095, .045, .325), 60))
@shot
def a_mag():
    sh_mag()
    for o in named("mag"):
        if o.parent == O["seg.003"] or o.location.z > 0: mv(o, lambda u: {"loc": (0, 0, -.0322 + .0322 * out(seg(u, .05, .35)) - .0322 * io(seg(u, .50, .68)))})
    spin(O["s"], .0); s = O["s"]; TR.pop(); w = empty("w", s.location, root); w.rotation_euler = s.rotation_euler
    for c in list(s.children): c.parent = w
    mv(w, lambda u: {"rot": (2 * pi * 2.2 * seg(u, .62, 1) ** 2, 0, 0)})
    path((0, (.50, -.33, .40), (.075, 0, .20), 60), (.5, (.36, -.18, .33), (.085, 0, .205), 60), (1, (.52, -.06, .28), (.08, 0, .20), 56))
@shot
def a_reduct():
    sh_gears(); motor_gears(3.0); path((0, (.60, -.22, .44), (.165, .0, .25), 78), (1, (.58, -.16, .46), (.175, .05, .25), 72), focus=lambda u: mixv((.19, 0, .26), (.22, .17, .27), io(seg(u, .35, .7)))); sc.camera.data.dof.aperture_fstop = 9
@shot
def a_gears():
    sh_gears(); motor_gears(2.25); path((0, (.62, -.16, .50), (.175, .02, .25), 64), (1, (.66, .02, .42), (.20, .10, .26), 62))
@shot
def a_diff():
    sh_diff(); q = O["diff"]; mv(q, lambda u: {"rot": (0, 0, -.55 + .75 * u)})
    path((0, (.34, -.34, .29), (.01, 0, .118), 58), (1, (.24, -.27, .20), (.04, 0, .118), 56))
@shot
def a_wheel():
    sh_wheel()
    for o in named("wheel_spin"): s = 1 if o.parent.location.y > 0 else -1; mv(o, lambda u: {})
    d = lambda u: 5.2 * inn(seg(u, .10, 1))
    mv(root, lambda u: {"loc": (d(u), 0, 0)})
    TR[:] = [t for t in TR if not t[0].name.startswith("wheel_spin")]
    for o in named("wheel"): mv(o, lambda u: {"rot": (0, d(u) / .345, 0)})
    path((0, (2.62, -1.72, .20), (1.25, -.62, .36), 28), (.45, (2.62, -1.72, .20), (1.5, -.62, .36), 26), (1, (2.75, -1.80, .18), (3.2, -.4, .40), 22), ease=None)


# ------------------------------------------------------------ energy back
@shot
def a_coast():
    plat(); studio((.4, 0, .4), .9, 1.5)
    d = lambda u: 6 * (u - .5 * u * u)
    for o in named("wheel"): mv(o, lambda u: {"rot": (0, d(u) / .345, 0)})
    M["floor"].node_tree.nodes["Noise Texture"]; fl_ = [n for n in M["floor"].node_tree.nodes if n.type == "TEX_COORD"][0]
    mp = M["floor"].node_tree.nodes.new("ShaderNodeMapping"); nz = [n for n in M["floor"].node_tree.nodes if n.type == "TEX_NOISE"][0]; nz.inputs["Scale"].default_value = 3
    M["floor"].node_tree.links.new(fl_.outputs["Object"], mp.inputs[0]); M["floor"].node_tree.links.new(mp.outputs[0], nz.inputs["Vector"])
    prop(M["floor"].node_tree, f'nodes["{mp.name}"].inputs[1].default_value', lambda u: (d(u), 0, 0))
    lanes = [box("lane", (.9, .07, .002), (x * 2.4, s * 1.35, .001), M["silk"], 0) for x in range(-4, 7) for s in (-1, 1)]
    for o in lanes: mv(o, lambda u: {"loc": (-d(u), 0, 0)})
    path((0, (3.5, -3.3, 1.75), (.35, 0, .28), 42), (1, (2.7, -3.7, 1.35), (.55, 0, .30), 46))
@shot
def a_wheelgen():
    sh_motor(); rotating_field(3.5, -.9, (.05, 1, .30)); motor_gears(-1.3, lambda u: u)
    path((0, (.55, .30, .40), (.20, .14, .27), 52), (1, (.95, -.62, .52), (.08, .0, .27), 52))
@shot
def a_regen():
    plat(); studio((0, 0, .4), .75, 1.6)
    for sy in (-.055, .055): flowtube(list(reversed(HV(sy))), .0128, "glow_g", 0, .85, .40, root)
    path((0, (2.0, .75, 1.35), (1.0, .2, .42), 34), (.4, (.6, 1.75, 1.25), (.4, .4, .30), 36), (1, (-2.3, 2.3, 1.7), (-.5, .15, .25), 40))
@shot
def a_back22():
    b = plat(lid=-9); foam_block(b); collectors(b); studio((0, 0, .4), .75, 1.6)
    for k, sy in enumerate((-.055, .055)): flowtube(list(reversed(HV(sy))), .0128, "glow_g", 0, .3, 1, root)
    m = mat("lv22", (.1, 1, .35), .3, emit=(.08, 1, .32), emit_s=1.4); lv = box("level", (1.80, 1.10, .004), (.03, 0, .165 + .100), m, .001, parent=root)
    mv(lv, lambda u: {"scale": (max(.002, .22 * out(seg(u, .15, .7))), 1, 1), "loc": (-.90 * (1 - .22 * out(seg(u, .15, .7))), 0, 0)})
    path((0, (-2.6, 2.3, 2.0), (-.1, 0, .2), 44), (1, (-3.1, 2.4, 3.6), (0, 0, .15), 42))


def jars(level_b, steam, u0=.1):
    studio((0, 0, .22), .9, .55)
    for x, lv, m in ((-.13, .89, "glow_o"), (.13, .30, "liq_o")):
        e = empty("jar", (x, 0, 0), root); revolve("g", [(.085, 0), (.090, 0), (.090, .40), (.085, .40)], M["glass"], e, n=96); cyl("base", .096, .014, (0, 0, .007), M["cast_dark"], parent=e); cyl("rim", .094, .008, (0, 0, .402), M["cast"], fill=False, parent=e)
        on = x < 0 or level_b
        l = cyl("liq", .082, .38, (0, 0, .206), M["liq_o"] if on else M["dim"], parent=e); l.hide_render = not on
        done = (x < 0 and level_b); f = (lambda u, lv=lv: lv) if (done or (steam and x > 0)) else (lambda u, lv=lv: lv * out(seg(u, u0, .7)))
        mv(l, lambda u, f=f: {"scale": (1, 1, max(.001, f(u))), "loc": (0, 0, -.19 * (1 - f(u)))})
        for i in range(10): box("tick", (.012 if i % 5 else .022, .001, .0015), (0, -.0915, .02 + .038 * (i + 1)), M["silk"], 0, parent=e)
    if steam:
        R = random.Random(5)
        for i in range(260):
            a = R.uniform(0, 2 * pi); r = .07 * math.sqrt(R.random()); t0 = R.random(); s = R.uniform(.0008, .0028); o = ball((.13 + r * math.cos(a), r * math.sin(a), .15), s, "heat", root)
            mv(o, lambda u, t0=t0, a=a: (lambda t: {"loc": (.03 * math.sin(t * 7 + a), .02 * math.cos(t * 5 + a), .62 * t), "scale": max(.01, math.sin(pi * t))})((u * 1.4 + t0) % 1))
J0, J1 = (.55, -1.15, .46), (0, 0, .20)
def a_jar1(): jars(False, False); path((0, J0, J1, 56), (1, J0, J1, 56))
def a_jar2(): jars(True, False); path((0, J0, J1, 56), (1, J0, J1, 56))
def a_jar3(): jars(True, True); path((0, J0, J1, 56), (1, (.62, -1.05, .74), (.08, 0, .42), 50))
for f in (a_jar1, a_jar2, a_jar3): shot(f)


# ------------------------------------------------------------ charging and cooling
def plug(parent):
    """CCS2 plug: grip, body and mating face (pins side -Z)."""
    e = empty("plug", parent=parent)
    P1 = [(.0275 * math.cos(a), min(.0195, .0275 * math.sin(a))) for a in [math.radians(-215 + 250 * i / 40) for i in range(41)]]
    prism("pf", P1, .045, M["slot_plastic"], e, z0=0); slot = [(s * .0150 + .0135 * math.cos(a), -.054 + .0135 * math.sin(a)) for s, r0 in ((1, -90), (-1, 90)) for a in [math.radians(r0 + 180 * i / 20) for i in range(21)]]
    prism("ps", slot, .045, M["slot_plastic"], e, z0=0); box("pb", (.086, .128, .085), (0, -.020, .085), M["black_plastic"], .022, parent=e, seg=6); box("pt", (.050, .004, .040), (0, .0445, .085), M["orange"], .0015, parent=e)
    tube_path("grip", bezier_pts([(0, -.03, .11), (0, -.05, .19), (0, -.12, .25), (0, -.20, .27)], 16), .026, M["black_plastic"], e); tube_path("cab", bezier_pts([(0, -.19, .268), (0, -.30, .28), (0, -.55, .24), (0, -.9, .30)], 20), .016, M["orange"], e); return e
@shot
def a_port():
    sh_port(); w = empty("pw", (0, 0, .80), root); w.rotation_euler = (pi / 2, 0, pi / 2); g = plug(w); g.location = (0, 0, -.006)
    mv(g, lambda u: {"loc": (0, .06 * (1 - out(seg(u, .0, .55))), .34 * (1 - io(seg(u, .05, .62))) + .02 * 0)})
    path((0, (.78, -.42, .98), (.16, .0, .80), 46), (1, (.42, -.34, .86), (.03, 0, .775), 50))
@shot
def a_obc():
    sh_obc(); z = .10 + .034
    flowtube(wave_pts(0, .010, -.148, -.02, .02, z + .022, k=4), .0022, "glow_o", .0, .45, 1, root); flowtube([Vector((-.02 + i * .008, .02 - .0035 * i, z + .022)) for i in range(20)], .0022, "glow_o", .45, .80, 1, root)
    path((0, (-.10, -.46, .46), (-.04, 0, .125), 50), (1, (.44, -.26, .42), (.03, 0, .125), 52))
@shot
def a_dcfast():
    b = plat(); studio((0, 0, .4), .8, 1.5)
    P = bezier_pts([(-1.95, .70, .78), (-1.60, .55, .62), (-1.25, .50, .44), (-1.0, .56, .325), (-.6, .60, .33), (-.2, .3, .325)], 24); tube_path("dcc", P, .018, M["orange"], root); flowtube(P, .0200, "glow_o", 0, .5, .5, root)
    path((0, (-2.7, 1.2, 1.75), (-1.45, .5, .5), 42), (1, (-1.2, 1.7, 1.75), (-.55, .3, .30), 40), ease=None)
@shot
def a_eighty():
    e = pack(root, foam_x=-9, coll=False); studio((0, 0, .1), .7, .9)
    C = sorted(named("cell"), key=lambda o: o.location.x); g = [mat(f"g{i}", (.03, .05, .04), .3, emit=(.08, 1, .32), emit_s=0) for i in range(36)]
    lev = lambda u: .8 * out(seg(u, 0, .42)) + .12 * seg(u, .42, 1)
    for i, m in enumerate(g): prop(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', lambda u, i=i: 1.3 * cl((lev(u) * 36 - i)))
    dm = bpy.data.meshes.new("dsk"); K = 28; dm.from_pydata([(.0165 * math.cos(2 * pi * q / K), .0165 * math.sin(2 * pi * q / K), .0818) for q in range(K)], [], [tuple(range(K))]); dm.materials.append(None)
    for i, o in enumerate(C):
        d = link(bpy.data.objects.new("dk", dm), e); d.location = o.location; d.material_slots[0].link = "OBJECT"; d.material_slots[0].material = g[min(35, i // 23)]
    path((0, (-1.05, -1.75, 1.15), (-.45, 0, .08), 38), (.42, (.85, -1.95, 1.25), (.25, 0, .08), 38), (1, (1.15, -1.85, 1.25), (.42, 0, .08), 38), ease=None)
@shot
def a_heat():
    sh_motor(); m = M["cast"].node_tree.nodes["Principled BSDF"]; m.inputs["Emission Color"].default_value = (1, .06, .01, 1)
    prop(M["cast"].node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', lambda u: .16 * io(u)); motor_gears(3); path((0, (.95, -.60, .52), (.05, .02, .27), 62), (1, (.82, -.55, .48), (.04, .02, .27), 72))
@shot
def a_cool():
    b = plat(lid=-9); studio((0, 0, .4), .8, 1.7); nt = M["glow_b"].node_tree; bs = nt.nodes["Principled BSDF"]
    P = lambda sy: bezier_pts([(1.2, sy + .3, .50), (1.0, sy + .1, .42), (.85, sy, .318), (-.85, sy, .318), (-.98, sy + .1, .42), (-1.15, sy + .3, .50)], 24)
    for sy in (-.48, -.53): flowtube(P(sy), .0128, "glow_b", 0, .55, 1, root)
    for i, o in enumerate(sorted([o for o in b.children if o.name.split(".")[0] == "ribbon"], key=lambda o: o.name)):
        m = mat(f"rb{i}", (.4, .6, .8), .3, .6, emit=(.05, .38, 1), emit_s=0); o.data.materials[0] = m; prop(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', lambda u, i=i: 2.4 * io(seg(u, .25 + i * .04, .40 + i * .04)))
    path((0, (2.2, -.9, 1.55), (1.0, -.25, .40), 32), (.5, (1.2, -2.3, 2.1), (.2, -.1, .25), 34), (1, (-2.4, -2.9, 2.6), (-.1, 0, .22), 42), ease=None)
@shot
def a_final():
    sh_final(); l = O["lidp"]; sy = [o for o in O if o.name.startswith("inverter") and o.type == "EMPTY"]; oc = [O["obc"]]
    mv(O["battery"], lambda u: {"loc": (0, 0, 0)}); mv(l, lambda u: {"loc": (0, 0, -(.95 - .165 - .124) * io(seg(u, .10, .30)))})
    for o in sy: mv(o, lambda u: {"loc": (0, 0, -.42 * back(seg(u, .28, .46)))})
    for o in oc: mv(o, lambda u: {"loc": (0, 0, -.78 * back(seg(u, .66, .84)))})
    for y_ in (-.48, -.53): flowtube(bezier_pts([(1.2, y_ + .3, .50), (1.0, y_ + .1, .42), (.85, y_, .318), (-.85, y_, .318), (-.98, y_ + .1, .42), (-1.15, y_ + .3, .50)], 24), .0128, "glow_b", .80, .97, 1, root)
    path((0, (4.6, -3.7, 3.0), (0, 0, .46), 47), (.5, (4.4, 3.6, 2.6), (0, 0, .40), 47), (1, (-3.9, 4.0, 2.4), (0, 0, .34), 47))


# ------------------------------------------------------------ the car (body.py)
exec(open(os.path.join(HERE, "body.py")).read())
M["glow2"] = mat("glow2", (1, .20, .01), .4, emit=(1, .13, .002), emit_s=1.15)
EMI = 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value'
def car(flap=False, full=False):
    build_body(root, flap=flap)
    if full: plat()
    else:
        for sx in (-1, 1):
            for sy in (-1, 1): build_wheel(root, (sx * 1.45, sy * .81, .345), sy)
        box("under", (4.05, 1.10, .10), (0, 0, .235), M["satin"], .03, parent=root)
def lamps(fn): prop(M["led"].node_tree, EMI, lambda u: 9 * fn(u)); prop(M["ledr"].node_tree, EMI, lambda u: 4 * fn(u))
def dim(L, fn):
    for o in L.values(): e0 = o.data.energy; prop(o.data, "energy", lambda u, e0=e0, n=o.name: e0 * fn(n, u))
flick = lambda t: 0 if t <= 0 else (1.0 if t < .10 else .15 if t < .22 else 1)
@shot
def a_car1():
    car(); L = car_studio(); on = 1.55 / DUR
    dim(L, lambda n, u: {"top": .10 + .9 * io(seg(u, .02, .55)), "back": 1.4 * io(seg(u, 0, .25))}.get(n, .02 + .98 * io(seg(u, on - .02, on + .25))))
    lamps(lambda u: flick((u - on) / .3)); path((0, (5.0, -3.9, .42), (.10, .1, .78), 30), (1, (5.6, -2.5, .62), (.10, .05, .78), 32), ease=None)
@shot
def a_carport():
    car(flap=True); port_in_body(root); L = car_studio(1.15); ld = bpy.data.lights.new("pl", "AREA"); ld.size = .35; ld.energy = 9; pl = link(bpy.data.objects.new("pl", ld)); pl.location = (-1.95, 1.75, 1.45); pl.rotation_euler = (Vector((-1.76, .92, .92)) - pl.location).to_track_quat("-Z", "Y").to_euler(); pl.visible_camera = False; fd = O["fdoor"]; mv(fd, lambda u: {"rot": (0, 0, -2.0 * back(seg(u, .12, .62)))})
    path((0, (-3.7, 3.6, 1.35), (-1.3, .8, .85), 34), (1, (-2.02, 1.62, 1.06), (-1.755, .90, .925), 44), ease=out)
@shot
def a_carrear():
    car(); L = car_studio(1.1); path((0, (-4.0, 1.5, .10), (-2.0, .35, .52), 25), (1, (-3.95, -1.5, .12), (-2.0, -.35, .52), 25), ease=None)
@shot
def a_carline():
    car(); L = car_studio(.8); dim(L, lambda n, u: 1 - .72 * io(seg(u, .25, .5))); D = np.load(os.path.join(HERE, "body.npz")); P = [Vector(p) for p in D["top"]]
    flowtube(P, .010, "glow2", .30, .97, .45, root); flowtube(P, .0035, "glow2", .30, .97, 1, root)
    path((0, (5.4, -1.9, .75), (.8, 0, .75), 27), (.30, (4.7, -1.5, 1.55), (.9, 0, .85), 27), (.65, (2.6, -1.3, 3.4), (.1, 0, .9), 27), (1, (-1.6, -1.1, 5.6), (-.25, 0, .6), 30), ease=None)
@shot
def a_carlift():
    car(full=True); car_studio(1.1); b = O["body"]; mv(b, lambda u: {"loc": (0, 0, 1.75 * io(seg(u, .05, 1)) ** 1.15)})
    path((0, (5.4, -3.8, 1.9), (0, 0, .85), 27), (1, (5.5, -4.1, 1.15), (0, 0, 1.12), 26))
@shot
def a_carclose():
    car(full=True); car_studio(1.0); b = O["body"]; mv(b, lambda u: {"loc": (0, 0, 1.75 * (1 - inn(seg(u, .22, .74))))})
    for sy in (-.055, .055): flowtube(HV(sy), .0128, "glow2", 0, .42, .5, root)
    lamps(lambda u: flick((u - .80) / .15)); path((0, (5.3, -4.1, 1.2), (0, 0, 1.0), 26), (1, (5.0, -3.9, 1.7), (.1, 0, .75), 27), shake=lambda u: .012 * max(0, 1 - abs(u - .75) / .04))
def rollout(d, wheels=True):
    mv(root, lambda u: {"loc": (d(u), 0, 0)})
    for o in named("wheel"): mv(o, lambda u: {"rot": (0, d(u) / .345, 0)})
@shot
def a_cardrive():
    car(); L = car_studio(.9); t0 = 1.40 / DUR; d = lambda u: 1.0 * u * DUR * 1.0 + 3.6 * max(0, u * DUR - .35) ** 2; rollout(d); dim(L, lambda n, u: 1 - .80 * io(seg(u, t0, t0 + .25)))
    for y in (-.81, .81):                                  # light trail left by the wheels
        o = box("trail", (1, .10, .003), (0, y, .003), M["glow2"], 0, parent=None); mv(o, lambda u, y=y: {"scale": (max(.01, d(u) - .2), 1, 1), "loc": (-1.45 + d(u) / 2 - .1, 0, 0)})
    path((0, (5.0, -3.9, .42), (.10, .1, .66), 25), (.30, (4.6, -4.1, .62), (1.2, 0, .62), 25), (.55, (-2.2, -4.2, 2.0), (3.5, 0, .4), 26), (1, (-5.2, -.9, 2.7), (4.0, 0, .2), 28), ease=None)
@shot
def a_compare():
    studio((0, 0, .3), .55, .6); Y = 0
    c = link(bpy.data.objects.new("bat", bpy.data.meshes["cell4680"] if "cell4680" in bpy.data.meshes else cell_mesh()), root); c.location = (-.150, 0, .392); c.scale = (1.5,) * 3
    m2 = lambda x, z: tube_path("wire", [Vector((-.115 + .004 * i, 0, z)) for i in range(96)], .0032, M["bare_cu"], root); m2(0, .452)
    for k in range(9):                                     # pulses always run one way
        o = ball((0, 0, .452), .0075, "glow2", root); mv(o, lambda u, k=k: {"loc": (-.105 + .360 * ((k / 9 + u * DUR * .32) % 1), 0, 0)})
    on = 2.6 / DUR
    g = []
    for i, (y, m) in enumerate(((0, "glow2"),)):
        P = [Vector((-.60 + .003 * j, 0, .045 * math.sin(2 * pi * j * .003 / .15))) for j in range(361)]; o = tube_path("wv", P, .0042, M[m], root); o.location = (0, 0, .165)
        mv(o, lambda u: {"scale": (1, 1, max(.02, out(seg(u, on - .03, on + .12)))), "loc": (.15 * ((u * DUR * 1.1) % 1), 0, 0)}); g.append(o)
    for s in (-1, 1): box("mask", (.6, .02, .30), (s * .512, -.03, .17), M["floor"], 0, parent=root)
    path((0, (0, -1.25, .30), (0, 0, .30), 62), (1, (0, -1.25, .30), (0, 0, .30), 62))
@shot
def a_pedal():
    studio((0, 0, .15), .5, .42); M["carpet"] = add_noise_bump(mat("carpet", (.03, .031, .034), .9), 420, .5)
    box("wall", (.02, 1.6, 1.1), (-.18, 0, .42), M["carpet"], .004, (0, -.28, 0), root); box("mat_", (.60, .9, .006), (.16, 0, .003), M["carpet"], .003, parent=root)
    def pedal(y, w, h, name):
        box("brk", (.055, .060, .070), (-.050, y, .400), M["ecoat"], .008, parent=root); cyl("piv", .010, .074, (-.028, y, .392), M["steel"], (pi / 2, 0, 0), parent=root)
        p = empty(name, (-.028, y, .392), root); p.rotation_euler = (0, -.24, 0)
        tube_path("arm", bezier_pts([(0, 0, 0), (.030, 0, -.07), (.028, 0, -.15), (.0, 0, -.215)], 16), .0085, M["cast"], p)
        q = empty("pad", (.008, 0, -.235), p); q.rotation_euler = (0, -.22, 0); box("padb", (.010, w, h), (0, 0, 0), M["brushed"] if "brushed" in M else M["cast"], .008, parent=q, seg=6)
        for i in range(int(h / .0175)): box("rib", (.007, w * .80, .0085), (.007, 0, -h / 2 + .017 + i * .0168), M["tyre"], .003, parent=q, seg=4)
        return p
    p = pedal(0, .060, .135, "ped"); pedal(-.135, .092, .070, "brake")
    mv(p, lambda u: {"rot": (0, .34 * io(seg(u, .08, .42)), 0)})
    amp = lambda u: .14 + .86 * io(seg(u, .10, .62))
    for i in range(3):
        L_ = .16; P = [Vector((0, -.70 + .004 * j, .055 * math.sin(2 * pi * j * .004 / L_ + i * 2 * pi / 3))) for j in range(351)]; o = tube_path("wv", P, .0034, M["glow2"], root); o.location = (.16 - .03 * i, 0, .50)
        mv(o, lambda u: {"scale": (1, 1, amp(u)), "loc": (0, L_ * ((u * u * DUR * 1.6) % 1) - L_, 0)})
    path((0, (.60, .42, .34), (0, -.03, .20), 44), (.45, (.74, .22, .40), (0, -.03, .27), 38), (1, (.84, .04, .46), (.04, -.03, .36), 38))
@shot
def a_crowd():
    lattice(True); PRe = 1
    path((0, (.10, -.17, .075), (-.012, 0, .060), 58), (1, (.055, -.115, .070), (-.012, 0, .062), 62))
@shot
def a_team():
    a_eighty(); PR.clear(); g = [m for m in bpy.data.materials if m.name[0] == "g" and m.name[1:].isdigit()]
    for m in g:
        i = int(m.name[1:]); b_ = m.node_tree.nodes["Principled BSDF"]; b_.inputs["Emission Color"].default_value = (1, .28, .03, 1)
        prop(m.node_tree, EMI, lambda u, i=i: 1.5 * math.exp(-((i - 44 * seg(u, .05, .75)) / 4.) ** 2) + 1.1 * io(seg(u, .68, .85)))
    path((0, (-1.2, -1.2, .75), (-.35, 0, .08), 32), (1, (.35, -1.75, 1.55), (.05, 0, .06), 34))

A[SH]()
c = sc.camera; c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = 36
if path.fstop: c.data.dof.aperture_fstop = path.fstop
AT = os.environ.get("AT"); sc.render.use_persistent_data = not AT; sc.render.use_motion_blur = not AT; sc.render.motion_blur_shutter = .45
if AT: fr = [round(float(a) * (N - 1)) for a in AT.split(",")]; bk = fr
else:
    a, b = (int(x) for x in os.environ.get("FR", f"0-{N - 1}").split("-")); fr = range(a, b + 1); bk = range(max(0, a - 1), b + 2)
bake(bk)
roll = getattr(path, "roll", None); _op = bpy.ops.render.render
class _R:                                                 # reuse render() settings, then loop over frames
    pass
OUTP = os.environ.get("OUT", "/tmp/a_"); first = True
for f_ in fr:
    p = f"{OUTP}{f_:04d}.png"
    if os.path.exists(p) and not AT: continue
    os.environ["OUT"] = p; sc.frame_set(f_)
    if roll:
        c.rotation_mode = "XYZ"; c.animation_data_clear(); lo, lk, ln = path.f(f_ / N); c.location = lo; c.data.lens = ln; c.rotation_euler = (0, 0, roll(f_ / N))
    if first: render(); first = False
    else: sc.render.filepath = p; bpy.ops.render.render(write_still=True)
