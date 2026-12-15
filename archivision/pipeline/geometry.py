"""Archivision: building JSON -> categorised meshes (metres, Z up)."""
import json
import numpy as np
import trimesh
from shapely.geometry import Polygon, Point, LineString

COLORS = {
    "wall": [236, 232, 222, 255],
    "slab": [168, 166, 158, 255],
    "parapet": [90, 90, 64, 255],
    "glass": [120, 150, 165, 140],
    "frame": [40, 40, 38, 255],
    "door": [120, 150, 165, 140],
    "ground": [200, 205, 185, 255],
}


def load(path):
    with open(path) as f:
        return json.load(f)


def edges(poly):
    n = len(poly)
    return [(np.array(poly[i], float), np.array(poly[(i + 1) % n], float)) for i in range(n)]


def is_ccw(poly):
    return Polygon(poly).exterior.is_ccw


def box_on_edge(p0, p1, u0, u1, n0, n1, z0, z1, inward):
    """Box in edge frame: u along edge, n towards inside, z up."""
    d = p1 - p0
    u = d / np.linalg.norm(d)
    n = np.array([-u[1], u[0]]) if inward == "left" else np.array([u[1], -u[0]])
    corners = []
    for zz in (z0, z1):
        for uu, nn in ((u0, n0), (u1, n0), (u1, n1), (u0, n1)):
            xy = p0 + u * uu + n * nn
            corners.append([xy[0], xy[1], zz])
    v = np.array(corners)
    f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4],
         [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]]
    m = trimesh.Trimesh(v, f, process=False)
    m.fix_normals()
    return m


def extrude(poly, z0, z1):
    m = trimesh.creation.extrude_polygon(Polygon(poly), z1 - z0)
    m.apply_translation([0, 0, z0])
    return m


def wall_with_openings(p0, p1, openings, z0, H, t, inward, frame=0.06):
    """Return dict cat -> [meshes] for one wall edge."""
    L = float(np.linalg.norm(p1 - p0))
    out = {"wall": [], "glass": [], "frame": [], "door": []}
    ops = sorted(openings, key=lambda o: o["offset"])
    cur = t  # corner square belongs to the previous wall: no overlapping faces
    for o in ops:
        a, b = o["offset"], o["offset"] + o["width"]
        s, h = o["sill"], o["sill"] + o["height"]
        if a > cur:
            out["wall"].append(box_on_edge(p0, p1, cur, a, 0, t, z0, z0 + H, inward))
        if s > 0:
            out["wall"].append(box_on_edge(p0, p1, a, b, 0, t, z0, z0 + s, inward))
        if h < H:
            out["wall"].append(box_on_edge(p0, p1, a, b, 0, t, z0 + h, z0 + H, inward))
        cat = "door" if o["type"] == "door" else "glass"
        out[cat].append(box_on_edge(p0, p1, a, b, t * 0.45, t * 0.55, z0 + s, z0 + h, inward))
        fr = [
            (a, a + frame, z0 + s, z0 + h), (b - frame, b, z0 + s, z0 + h),
            (a, b, z0 + h - frame, z0 + h),
        ]
        if s > 0:
            fr.append((a, b, z0 + s, z0 + s + frame))
        for (ua, ub, za, zb) in fr:
            out["frame"].append(box_on_edge(p0, p1, ua, ub, t * 0.35, t * 0.65, za, zb, inward))
        cur = b
    if cur < L:
        out["wall"].append(box_on_edge(p0, p1, cur, L, 0, t, z0, z0 + H, inward))
    return out


def build(b):
    """Return dict group_name -> {cat: Trimesh}. Groups: ground, L0..Ln, roof."""
    t = b.get("wall_thickness", 0.3)
    st = b.get("slab_thickness", 0.25)
    groups = {}

    def add(group, cat, meshes):
        if not meshes:
            return
        g = groups.setdefault(group, {})
        g.setdefault(cat, []).extend(meshes if isinstance(meshes, list) else [meshes])

    add("ground", "ground", extrude(b["site"]["polygon"], -0.30, -0.25))
    levels = b["levels"]
    for i, lv in enumerate(levels):
        name = f"L{i}"
        poly = lv["outline"]
        inward = "left" if is_ccw(poly) else "right"
        ze, H = lv["elevation"], lv["height"]
        # floor slab: under this level, covering its outline (+ terrace)
        slab_poly = Polygon(poly)
        if "terrace" in lv:
            slab_poly = slab_poly.union(Polygon(lv["terrace"]["polygon"]))
        add(name, "slab", extrude(list(slab_poly.exterior.coords)[:-1], ze - st, ze))
        for ei, (p0, p1) in enumerate(edges(poly)):
            ops = [o for o in lv["openings"] if o["edge"] == ei]
            parts = wall_with_openings(p0, p1, ops, ze, H, t, inward)
            for cat, ms in parts.items():
                add(name, cat, ms)
        if "terrace" in lv:
            tp = lv["terrace"]["polygon"]
            tin = "left" if is_ccw(tp) else "right"
            ring = Polygon(poly).exterior
            ph = lv["terrace"]["parapet"]
            E = edges(tp)
            keep = [ring.distance(Point((p0 + p1) / 2)) > 1e-6 for p0, p1 in E]
            for k, (p0, p1) in enumerate(E):
                if not keep[k]:
                    continue
                u0 = 0.2 if keep[k - 1] else 0.0
                add(name, "parapet", box_on_edge(p0, p1, u0, float(np.linalg.norm(p1 - p0)), 0, 0.2, ze, ze + ph, tin))
    top = levels[-1]
    ztop = top["elevation"] + top["height"]
    add("roof", "slab", extrude(top["outline"], ztop, ztop + st))
    rp = b["roof"].get("parapet", 0)
    if rp > 0:
        inward = "left" if is_ccw(top["outline"]) else "right"
        for p0, p1 in edges(top["outline"]):
            add("roof", "parapet", box_on_edge(p0, p1, 0.2, float(np.linalg.norm(p1 - p0)), 0, 0.2,
                                               ztop + st, ztop + st + rp, inward))
    merged = {}
    for g, cats in groups.items():
        merged[g] = {c: trimesh.util.concatenate(ms) for c, ms in cats.items()}
    return merged


def to_scene(groups, explode=0.0):
    sc = trimesh.Scene()
    order = list(groups.keys())
    for gi, g in enumerate(order):
        for cat, m in groups[g].items():
            mm = m.copy()
            mm.visual = trimesh.visual.ColorVisuals(mm, face_colors=COLORS[cat])
            mat = trimesh.visual.material.PBRMaterial(
                name=cat, baseColorFactor=[c / 255 for c in COLORS[cat]],
                metallicFactor=0.0, roughnessFactor=0.15 if cat in ("glass", "door") else 0.85,
                alphaMode="BLEND" if cat in ("glass", "door") else "OPAQUE")
            mm.visual = trimesh.visual.TextureVisuals(material=mat)
            if explode:
                mm.apply_translation([0, 0, gi * explode])
            # glTF is Y-up: (x, y, z) -> (x, z, -y)
            mm.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
            sc.add_geometry(mm, node_name=f"{g}:{cat}", geom_name=f"{g}:{cat}")
    return sc
