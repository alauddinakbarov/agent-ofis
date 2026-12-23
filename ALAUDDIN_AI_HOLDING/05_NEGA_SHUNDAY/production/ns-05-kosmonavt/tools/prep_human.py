"""MakeHuman (CC0, makehumancommunity/makehuman: data/3dobjs/base.obj, rigs/default.mhskel, default_weights.mhw)
asosiy tanasini ixcham JSON ga aylantiradi: assets/human.json.
Birlik: sm, bo'y 171 sm (Keyt Rubins, NASA). O'qlar: Blender Z yuqoriga, old tomon +X.
python3 tools/prep_human.py /tmp/hm assets/human.json"""
import json, sys, math
src, out = sys.argv[1], sys.argv[2]
V = []; groups = {}; cur = None
for ln in open(src + "/base.obj"):
    if ln.startswith("v "):
        x, y, z = map(float, ln.split()[1:4]); V.append((z, x, y))      # MH (x, y-up, z-old) -> Blender (old=+X, chap=+Y, yuqori=+Z)
    elif ln.startswith("g "): cur = ln.split()[1]
    elif ln.startswith("f "):
        idx = [int(t.split("/")[0]) - 1 for t in ln.split()[1:]]
        groups.setdefault(cur, []).append(idx)
skel = json.load(open(src + "/default.mhskel")); W = json.load(open(src + "/default_weights.mhw"))["weights"]
def jpos(name):
    ids = skel["joints"][name]; n = len(ids)
    return [sum(V[i][k] for i in ids) / n for k in range(3)]
keep_faces = [("body", 0), ("helper-hair", 3), ("helper-l-eye", 4), ("helper-r-eye", 4)]
used = sorted({i for g, _ in keep_faces for f in groups[g] for i in f})
zs = [V[i][2] for i in used if True]
body_v = {i for f in groups["body"] for i in f}
zmin = min(V[i][2] for i in body_v); zmax = max(V[i][2] for i in body_v)
S = 171.0 / (zmax - zmin)
def tr(p): return [round(p[0] * S, 2), round(p[1] * S, 2), round((p[2] - zmin) * S, 2)]
remap = {o: n for n, o in enumerate(used)}
verts = [tr(V[i]) for i in used]
B = skel["bones"]
MAIN = ["root", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head",
        "clavicle.L", "clavicle.R", "shoulder01.L", "shoulder01.R", "upperarm01.L", "upperarm01.R", "upperarm02.L", "upperarm02.R",
        "lowerarm01.L", "lowerarm01.R", "lowerarm02.L", "lowerarm02.R", "wrist.L", "wrist.R", "pelvis.L", "pelvis.R",
        "upperleg01.L", "upperleg01.R", "upperleg02.L", "upperleg02.R", "lowerleg01.L", "lowerleg01.R", "lowerleg02.L", "lowerleg02.R", "foot.L", "foot.R"]
def keeper(b):
    while b not in MAIN: b = B[b]["parent"]
    return b
bones = {}
for b in MAIN:
    bones[b] = dict(head=tr(jpos(B[b]["head"])), tail=tr(jpos(B[b]["tail"])), parent=B[b]["parent"] if B[b]["parent"] in MAIN or B[b]["parent"] is None else keeper(B[b]["parent"]))
wts = {}
for b, lst in W.items():
    k = keeper(b)
    for vi, w in lst:
        if vi in remap: wts.setdefault(k, {}); wts[k][remap[vi]] = wts[k].get(remap[vi], 0) + w
weights = {b: [[i, round(w, 3)] for i, w in sorted(d.items()) if w > 0.004] for b, d in wts.items()}
# hudud (material): 0 kostyum, 1 teri (bosh/bo'yin yuqori qismi, kaftlar), 2 botinka, 3 soch, 4 ko'z
neck_z = tr(jpos(B["neck02"]["head"]))[2]; ank = {s: tr(jpos(B["foot." + s]["head"])) for s in "LR"}
wr = {s: (tr(jpos(B["wrist." + s]["head"])), tr(jpos(B["lowerarm02." + s]["head"]))) for s in "LR"}
faces = []; fmat = []
for g, mi in keep_faces:
    for f in groups[g]:
        nf = [remap[i] for i in f]
        if mi == 0:
            c = [sum(verts[i][k] for i in nf) / len(nf) for k in range(3)]
            if c[2] > neck_z: mi2 = 1
            elif c[2] < ank["L"][2] + 4.0: mi2 = 2
            else:
                mi2 = 0
                for s in "LR":
                    w0, la = wr[s]; d = [w0[k] - la[k] for k in range(3)]; L = math.sqrt(sum(x * x for x in d))
                    t = sum((c[k] - w0[k]) * d[k] for k in range(3)) / L
                    dist = math.sqrt(sum((c[k] - w0[k]) ** 2 for k in range(3)))
                    if t > -1.0 and dist < 24: mi2 = 1
            fmat.append(mi2)
        else:
            if mi == 3:  # soch: helper-hair uzun; yelkagacha kesiladi (Keyt Rubins: kalta soch)
                c = [sum(verts[i][k] for i in nf) / len(nf) for k in range(3)]
                if c[2] < 151.0 or (c[0] > 4.0 and c[2] < 163.0): continue
            fmat.append(mi)
        faces.append(nf)
json.dump(dict(src="MakeHuman base mesh + default rig (CC0 1.0), github.com/makehumancommunity/makehuman", height=171.0,
               verts=verts, faces=faces, fmat=fmat, bones=bones, weights=weights), open(out, "w"), separators=(",", ":"))
print("verts", len(verts), "faces", len(faces), "bones", len(bones), "scale", S, "zrange", zmin, zmax)
