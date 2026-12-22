# VELTRON body in Blender: surface from body.npz (bodygen.py) + paint shader driven by distance attributes + trim, lamps, mirrors, cabin.
import numpy as np
def _sh(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt
def body_material(hole=0.):
    m, nt = _sh("car"); N = nt.nodes; L = nt.links
    def at(n):
        a = N.new("ShaderNodeAttribute"); a.attribute_name = "a_" + n; return a.outputs["Fac"]
    def mth(op, a, b=None, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, s in enumerate((a, b, c)):
            if s is None: continue
            if isinstance(s, (int, float)): q.inputs[i].default_value = s
            else: L.new(s, q.inputs[i])
        return q.outputs[0]
    def below(v, t, s=.0012):   # 1 where v < t
        q = N.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = t - s; q.inputs["From Max"].default_value = t + s
        q.inputs["To Min"].default_value = 1; q.inputs["To Max"].default_value = 0; L.new(v, q.inputs["Value"]); return q.outputs["Result"]
    def pbsdf(col, rough, metal=0., coat=0., **k):
        b = N.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .03; return b
    def mix(a, b, f):
        q = N.new("ShaderNodeMixShader"); L.new(f, q.inputs[0]); L.new(a, q.inputs[1]); L.new(b, q.inputs[2]); return q.outputs[0]
    paint = pbsdf((.36, .37, .385), .34, 1., 1.); 
    # fine flake
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1400; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], vo.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .22; mr.inputs["To Max"].default_value = .31
    sp = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sp.inputs[0]); L.new(sp.outputs[0], mr.inputs["Value"]); L.new(mr.outputs[0], paint.inputs["Roughness"])
    plast = pbsdf((.014, .0145, .016), .42); gap = pbsdf((.004, .004, .004), .9)
    lampb = pbsdf((.012, .012, .014), .08, 0, 1.)
    # tinted glass: clear reflection over dark see-through
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.34, .36, .37, 1); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .02
    fr = N.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.52; gmx = N.new("ShaderNodeMixShader"); gb = N.new("ShaderNodeNewGeometry"); L.new(mth("MULTIPLY", fr.outputs[0], mth("SUBTRACT", 1, gb.outputs["Backfacing"])), gmx.inputs[0]); L.new(tr.outputs[0], gmx.inputs[1]); L.new(gl.outputs[0], gmx.inputs[2])
    blackglass = pbsdf((.006, .006, .007), .05, 0, 1.)
    dlo, rg = at("dlo"), at("rg")
    glassy = mth("MINIMUM", dlo, rg)
    s = paint.outputs[0]
    ln = None                                            # shut lines, 3.2 mm
    for k, w in (("df", .0019), ("dr", .0019), ("hoodl", .0019), ("gate", .0019), ("flap", .0016), ("hand", .0014)):
        q = below(mth("ABSOLUTE", at(k)), w, .0009); ln = q if ln is None else mth("MAXIMUM", ln, q)
    s = mix(s, gap.outputs[0], ln)
    blk = mth("MAXIMUM", below(at("arch"), .4560), below(at("sill"), 0.))
    blk = mth("MAXIMUM", blk, below(mth("MINIMUM", at("gr"), at("vent")), .004)); s = mix(s, plast.outputs[0], blk)
    s = mix(s, lampb.outputs[0], below(mth("MINIMUM", at("lamp"), at("tl")), 0.))
    g2 = mix(gmx.outputs[0], blackglass.outputs[0], mth("MAXIMUM", below(at("pil"), 0.), below(mth("MULTIPLY", glassy, -1), .020)))
    s = mix(s, g2, below(glassy, 0.))
    # inside face: dark lining
    ge = N.new("ShaderNodeNewGeometry"); lin = pbsdf((.02, .02, .022), .8)
    notg = mth("SUBTRACT", 1, below(glassy, -.02)); s = mix(s, lin.outputs[0], mth("MULTIPLY", ge.outputs["Backfacing"], notg))
    tp = N.new("ShaderNodeBsdfTransparent"); s = mix(s, tp.outputs[0], below(at("arch"), .394, .0008))
    vh = N.new("ShaderNodeValue"); vh.name = "hole"; vh.outputs[0].default_value = hole
    s = mix(s, tp.outputs[0], mth("MULTIPLY", vh.outputs[0], below(at("flap"), .0005, .0006)))
    o = N.new("ShaderNodeOutputMaterial"); L.new(s, o.inputs[0]); return m
def ribbon(name, P, w, m, parent, up=(0, 0, 1), depth=.006):
    """Thin raised strip (w tall) following points P."""
    P = [Vector(p) for p in P]; v, f = [], []; up = Vector(up)
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = t.cross(up).normalized()
        if n.x * p.x + n.y * p.y < 0: n = -n
        for a, b in ((-1, 0), (-1, 1), (1, 1), (1, 0)): v.append(p + up * a * w / 2 + n * (b - .5) * depth)
    for i in range(len(P) - 1):
        for q in range(4):
            r = (q + 1) % 4; f.append((i * 4 + q, i * 4 + r, i * 4 + 4 + r, i * 4 + 4 + q))
    o = mesh(name, v, f, m, parent, smooth=.6); return o
def build_body(parent=None, cabin=True, flap=False):
    D = np.load(os.path.join(HERE, "body.npz")); root_ = empty("body", parent=parent)
    M["led"] = mat("led", (1, 1, 1), .3, emit=(1, .97, .93), emit_s=9.0)
    M["ledr"] = mat("ledr", (.6, .01, .008), .25, emit=(1, .015, .008), emit_s=4.0)
    M["lens"] = mat("lens", (.75, .78, .82), .06, 1.0)
    M["satin"] = mat("satin", (.014, .0145, .016), .38)
    M["paint"] = mat("paint", (.36, .37, .385), .34, 1.0, coat=1.0, coat_r=.03)
    M["cabin"] = mat("cabin", (.045, .046, .05), .65); M["cabin2"] = mat("cabin2", (.10, .10, .105), .55)
    car = body_material(1. if flap else 0.)
    for s in (1, -1):
        v, f, n = D["v"] * [1, s, 1], D["f"], D["n"] * [1, s, 1]
        if s < 0: f = f[:, ::-1]
        me = bpy.data.meshes.new("skin"); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel()); me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.validate()
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        for k in D.files:
            if not k.startswith("a_"): continue
            a = me.attributes.new(k, "FLOAT", "POINT"); d = D[k]
            if k == "a_flap" and s < 0: d = np.ones_like(d)
            a.data.foreach_set("value", d)
        if flap and s > 0:                                # the charge-port door is cut from the real skin
            pick = (D["a_flap"][f] < .0).all(1); u_, inv = np.unique(f[pick], return_inverse=True)
            hx = np.array([float(D["fp"][0, 0]) + .092, float(D["fp"][0, 1]) - .006, float(D["fp"][0, 2])])
            fd = empty("fdoor", tuple(hx), root_); vv = v[u_] - hx; ff = inv.reshape(-1, 3); nv = n[u_]
            o_ = mesh("fd_out", vv, ff.tolist(), M["paint"], fd); o_.data.polygons.foreach_set("use_smooth", [True] * len(ff)); o_.data.normals_split_custom_set_from_vertices(nv.tolist())
            o_ = mesh("fd_in", vv - nv * .004, ff[:, ::-1].tolist(), M["black_plastic"], fd)
        me.normals_split_custom_set_from_vertices(n.astype(np.float32).tolist()); me.materials.append(car)
        link(bpy.data.objects.new("skin", me), root_)
        # wheel-arch cladding lip and liner
        for q, cx in (("r", -1.45), ("f", 1.45)):
            I, Oo = D[f"arch_{q}_392"] * [1, s, 1], D[f"arch_{q}_455"] * [1, s, 1]; k = len(I); vv = []
            for i in range(k):
                a, b = I[i], Oo[i]; o_ = np.array([0, s, 0])
                vv += [b - o_ * .002, b * .92 + a * .08 + o_ * .007, a * .9 + b * .1 + o_ * .009, a + o_ * .004, a - o_ * .03, [a[0], s * .56, a[2]]]
            ff = [(i * 6 + j, i * 6 + 6 + j, i * 6 + 7 + j, i * 6 + 1 + j) for i in range(k - 1) for j in range(5)]
            mesh("arch", vv, ff, M["satin"], root_, smooth=.9)
        d = D["dlo"] * [1, s, 1]; tube_path("dlotrim", [Vector(p) for p in np.vstack([d, d[:2]])], .0055, M["satin"], root_)
        mirror(root_, s)
        for p, n_ in zip(D["pr"] * [1, s, 1], D["pn"] * [1, s, 1]):     # projector modules behind the lamp glass
            e = empty("proj", tuple(p), root_); e.rotation_euler = Vector(n_).to_track_quat("Z", "Y").to_euler()
            cyl("pr_ring", .0175, .004, (0, 0, 0), M["satin"], bev=.001, parent=e); cyl("pr_lens", .014, .006, (0, 0, .001), M["lens"], bev=.0025, parent=e)
            cyl("pr_led", .007, .007, (0, 0, .0015), M["led"], bev=.002, parent=e)
    ribbon("frontbar", D["fb"], .013, M["led"], root_); ribbon("tailbar", D["tb"], .022, M["ledr"], root_)
    for q in ("fb", "tb"): ribbon("barback", D[q] * [.9955, .992, 1], .045, M["cabin"], root_, depth=.004)
    for i in range(4):
        z_ = .302 + i * .022; w_ = .57 - 1.1 * (z_ - .335)
        P = [Vector((2.225 - .30 * y ** 2 - .48 * y ** 4, y, z_)) for y in np.linspace(-w_, w_, 41)]; ribbon("slat", P, .007, M["satin"], root_, depth=.03)
    if cabin: cabin_(root_)
    return root_
def mirror(parent, s):
    e = empty("mirror", (.70, s * .955, 1.160), parent); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); o = bpy.context.object
    o.parent = e; o.scale = (.10, .115, .072)
    for v in o.data.vertices:                              # flat glass face at the back, tapered nose
        c = v.co; c.x = max(c.x, -.45); c.z = c.z * (1 - .12 * c.x) if c.z > 0 else c.z * .85
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=.6); o.data.materials.append(M["paint"])
    box("mglass", (.004, .185, .10), (-.046, 0, -.002), M["nickel_mirror"], .02, parent=e, seg=5)
    tube_path("marm", bezier_pts([(.02, -s * .02, -.045), (.02, -s * .10, -.075), (.03, -s * .20, -.075)], 12), .021, M["satin"], e)
def cabin_(p):
    c = empty("cabin", parent=p)
    box("pan", (2.35, 1.45, .02), (-.12, 0, .395), M["cabin"], .004, parent=c)
    for x, y in ((.12, .37), (.12, -.37), (-.86, .37), (-.86, -.37)):
        s = empty("seat", (x, y, .42), c)
        box("sb", (.50, .50, .16), (0, 0, .13), M["cabin2"], .06, parent=s, seg=6)
        b = box("bk", (.14, .50, .62), (-.30, 0, .47), M["cabin2"], .06, (0, -.30, 0), s, 6)
        box("hd", (.10, .27, .17), (-.42, 0, .84), M["cabin2"], .045, (0, -.2, 0), s, 6)
    box("dash", (.34, 1.46, .20), (.86, 0, .92), M["cabin"], .07, parent=c, seg=6)
    box("scr", (.015, .40, .23), (.66, 0, 1.03), M["black_plastic"], .006, (0, -.15, 0), c)
    w = empty("stw", (.60, .37, .98), c); w.rotation_euler = (0, -.45, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=.175, minor_radius=.014, major_segments=64, minor_segments=12, rotation=(0, pi / 2, 0)); t = bpy.context.object; t.parent = w; t.data.materials.append(M["cabin"])
    box("stc", (.03, .30, .05), (0, 0, 0), M["cabin"], .012, parent=w); box("cons", (1.0, .22, .22), (.2, 0, .53), M["cabin"], .04, parent=c, seg=5)

def car_studio(key=1.0, dark=0.0, back=(.040, .042, .046)):
    """Large car studio: long overhead softbox, two side strips and a softly lit concrete floor and wall."""
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.030, .032, .036, 1)
    prof = [(-26, 0), (-9.0, 0)]; P = [(-14, 0)]; R_ = 3.0
    ring = [(r, 0) for r in (0.01, 4, 8, 11)] + [(11 + R_ * math.sin(a * pi / 32), R_ - R_ * math.cos(a * pi / 32)) for a in range(1, 17)] + [(14, 40)]
    c = add_noise_bump(mat("concrete", back, .38), 3.2, .05, (.16, .42)); nt = c.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .9; nz.inputs["Detail"].default_value = 9
    cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = .3; cr.inputs["From Max"].default_value = .7; cr.inputs["To Min"].default_value = .55; cr.inputs["To Max"].default_value = 1.25
    vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs[0].default_value = back
    nt.links.new(g.outputs["Position"], nz.inputs["Vector"]); nt.links.new(nz.outputs[0], cr.inputs["Value"]); nt.links.new(cr.outputs[0], vm.inputs["Scale"]); nt.links.new(vm.outputs[0], b.inputs["Base Color"])
    v, f = [], []; n = 96; k = len(ring)
    for i in range(n):
        a = 2 * pi * i / n; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in ring]
    for i in range(n):
        j = (i + 1) % n; f += [(i * k + q, i * k + q + 1, j * k + q + 1, j * k + q) for q in range(k - 1)]
    mesh("room", v, f, c, None, smooth=.6)
    L_ = {}
    for o in list(bpy.data.objects):
        if o.name.startswith("floor"): bpy.data.objects.remove(o)
    def area(name, loc, tgt, sx, sy, power, col=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = sx, sy; ld.energy = power * key; ld.color = col
        ld.use_nodes = True; q = ld.node_tree; em = q.nodes["Emission"]; ge = q.nodes.new("ShaderNodeNewGeometry"); sx_ = q.nodes.new("ShaderNodeSeparateXYZ"); q.links.new(ge.outputs["Parametric"], sx_.inputs[0]); last = None
        for a_ in (0, 1):                                  # feathered softbox edge
            pp = q.nodes.new("ShaderNodeMath"); pp.operation = "PINGPONG"; pp.inputs[1].default_value = .5; q.links.new(sx_.outputs[a_], pp.inputs[0])
            mm = q.nodes.new("ShaderNodeMapRange"); mm.interpolation_type = "SMOOTHSTEP"; mm.inputs["From Max"].default_value = .32; mm.inputs["To Max"].default_value = 1.35; q.links.new(pp.outputs[0], mm.inputs["Value"])
            if last: mu = q.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; q.links.new(last, mu.inputs[0]); q.links.new(mm.outputs[0], mu.inputs[1]); last = mu.outputs[0]
            else: last = mm.outputs[0]
        q.links.new(last, em.inputs["Strength"])
        o = link(bpy.data.objects.new(name, ld)); o.location = loc; d = Vector(tgt) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
        if abs(d.x) + abs(d.y) < 1e-3: o.rotation_euler = (0, 0, 0)
        L_[name] = o; return o
    area("top", (0, 0, 4.4), (0, 0, 0), 6.4, 1.7, 520, (1, .985, .965))
    area("sideL", (0, 6.2, 2.5), (0, 0, .7), 7.5, .9, 420, (.95, .975, 1)); area("sideR", (0, -6.2, 2.5), (0, 0, .7), 7.5, .9, 420, (.95, .975, 1))
    area("front", (7.6, 0, 2.6), (1.5, 0, .7), 4.0, 1.0, 260); area("back", (-7.6, 0, 2.6), (-1.5, 0, .7), 4.0, 1.0, 210)
    return L_

def port_in_body(root_):
    """The CCS2 inlet from detail.py set into the left rear fender behind the door."""
    D = np.load(os.path.join(HERE, "body.npz")); p, n_ = Vector(D["fp"][0]), Vector(D["fn"][0]); h = empty("ph", tuple(p - n_ * .024), root_)
    h.rotation_euler = n_.to_track_quat("X", "Z").to_euler(); e = port(h); e.location = (0, 0, .020); e.scale = (1.13, 1.12, 1)
    box("phb", (.01, .27, .31), (-.034, 0, 0), M["cabin"], .002, parent=h)
    for sz, lo in (((.014, .010, .25), (-.030, .106, 0)), ((.014, .010, .25), (-.030, -.106, 0)), ((.014, .21, .010), (-.030, 0, .127)), ((.014, .21, .010), (-.030, 0, -.127))): box("phw", sz, lo, M["cabin"], .001, parent=h)
    for o in list(e.children):
        if o.name.split(".")[0] in ("panel", "flap"): 
            for c in list(o.children): bpy.data.objects.remove(c)
            bpy.data.objects.remove(o)
    return h
