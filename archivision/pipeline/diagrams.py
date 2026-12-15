"""Archivision diagrams: axonometric SVG renderer + 2D orthographic drawings from the same data."""
import math
import numpy as np
import trimesh
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from geometry import edges, extrude, COLORS

BG = "#F5F5F0"
INK = "#151513"
OLIVE = "#5A5A40"
PROGRAM = {
    "living": "#C9B37E", "kitchen": "#B9785A", "bedroom": "#8FA3A8", "service": "#BFBFB4",
    "circulation": "#5A5A40", "work": "#9AA67A", "terrace": "#D9D3C2",
}
PROGRAM_UZ = {"living": "Yashash", "kitchen": "Oshxona", "bedroom": "Yotoq", "service": "Xizmat",
              "circulation": "Kommunikatsiya", "work": "Ish", "terrace": "Terrasa"}
FONT = "font-family='Inter, Helvetica, Arial, sans-serif'"


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def rgb2hex(c):
    c = np.clip(c, 0, 255).astype(int)
    return "#%02x%02x%02x" % tuple(c)


class Axo:
    def __init__(self, az=-40, el=32):
        a, e = math.radians(az), math.radians(el)
        self.c = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        self.r = np.cross([0, 0, 1], self.c)
        self.r /= np.linalg.norm(self.r)
        self.u = np.cross(self.c, self.r)
        self.light = np.array([-0.4, -0.7, 0.9])
        self.light /= np.linalg.norm(self.light)

    def p2(self, P):
        P = np.atleast_2d(P)
        return np.stack([P @ self.r, -(P @ self.u)], axis=1)

    def depth(self, P):
        return np.atleast_2d(P) @ self.c


def mesh_facets(axo, mesh, color, alpha=1.0):
    """Visible coplanar facets of a mesh: list of (depth, [ring2d,...], fill, alpha)."""
    from shapely.geometry import Polygon as SP
    m = mesh.copy()
    m.merge_vertices()
    V, F, N = m.vertices, m.faces, m.face_normals
    groups = [list(f) for f in m.facets]
    used = set(i for g in groups for i in g)
    groups += [[i] for i in range(len(F)) if i not in used]
    base = hex2rgb(color) if isinstance(color, str) else np.array(color[:3], float)
    out = []
    for g in groups:
        n = N[g[0]]
        if n @ axo.c <= 1e-6:
            continue
        shade = 0.6 + 0.4 * max(0.0, n @ axo.light)
        tris = [SP(axo.p2(V[F[i]])) for i in g]
        tris = [t.buffer(1e-4) for t in tris if t.area > 1e-12]
        if not tris:
            continue
        poly = unary_union(tris)
        rings = []
        for pg in getattr(poly, "geoms", [poly]):
            rings.append(np.array(pg.exterior.coords))
        d = float(axo.depth(V[F[g].reshape(-1)]).mean())
        out.append((d, rings, rgb2hex(base * shade), alpha))
    return out


def render_axo(layers, axo, size=(900, 700), scale=None, title=None, labels=(), legend=None, pad=60):
    """layers: list of (mesh, color, alpha). labels: list of (xyz, text). Output in pixel coordinates."""
    items, pts = [], []
    for mesh, color, alpha, *rest in layers:
        bias = rest[0] if rest else 0.0
        items += [(d + bias, r, f, a) for d, r, f, a in mesh_facets(axo, mesh, color, alpha)]
        pts.append(axo.p2(mesh.vertices))
    P = np.vstack(pts)
    mn, mx = P.min(0), P.max(0)
    W, H = size
    top = 70 if title else 20
    bottom = 60 if legend else 20
    s = scale or min((W - 2 * pad) / (mx[0] - mn[0]), (H - top - bottom - pad) / (mx[1] - mn[1]))
    off = np.array([(W - s * (mx[0] - mn[0])) / 2 - s * mn[0],
                    top + (H - top - bottom - s * (mx[1] - mn[1])) / 2 - s * mn[1]])
    items.sort(key=lambda x: x[0])
    body = []
    for d, rings, fill, alpha in items:
        dd = " ".join("M " + " L ".join(f"{x*s+off[0]:.1f},{y*s+off[1]:.1f}" for x, y in r[:-1]) + " Z" for r in rings)
        body.append(f"<path d='{dd}' fill='{fill}' fill-opacity='{alpha}' stroke='{INK}' "
                    f"stroke-width='0.7' stroke-opacity='{min(1, alpha + 0.25):.2f}' stroke-linejoin='round'/>")
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>",
           f"<rect width='{W}' height='{H}' fill='{BG}'/>"]
    if title:
        out.append(f"<text x='32' y='44' {FONT} font-size='20' font-weight='600' fill='{INK}'>{title}</text>")
    out.append("".join(body))
    for xyz, text in labels:
        q = axo.p2(np.array(xyz))[0] * s + off
        out.append(f"<circle cx='{q[0]:.1f}' cy='{q[1]:.1f}' r='3' fill='{OLIVE}'/>"
                   f"<line x1='{q[0]:.1f}' y1='{q[1]:.1f}' x2='{q[0]+40:.1f}' y2='{q[1]-24:.1f}' stroke='{OLIVE}'/>"
                   f"<text x='{q[0]+44:.1f}' y='{q[1]-26:.1f}' {FONT} font-size='13' fill='{INK}'>{text}</text>")
    if legend:
        x = 32
        for name, col in legend:
            out.append(f"<rect x='{x}' y='{H-40}' width='14' height='14' rx='3' fill='{col}'/>"
                       f"<text x='{x+20}' y='{H-28}' {FONT} font-size='13' fill='{INK}'>{name}</text>")
            x += 30 + 8 * len(name)
    out.append("</svg>")
    return "".join(out)


def model_layers(groups, explode=0.0, only=None, skip_ground=False):
    layers = []
    for gi, (g, cats) in enumerate(groups.items()):
        if skip_ground and g == "ground":
            continue
        for cat, m in cats.items():
            if only and cat not in only:
                continue
            mm = m.copy()
            if explode and g != "ground":
                mm.apply_translation([0, 0, gi * explode])
            col = COLORS[cat]
            alpha = 0.55 if cat in ("glass", "door") else 1.0
            layers.append((mm, rgb2hex(np.array(col[:3])), alpha, -1e6 if g == "ground" else 0.0))
    return layers


def room_volumes(b, explode=0.0, inset=0.08):
    out = []
    for i, lv in enumerate(b["levels"]):
        for rm in lv["rooms"]:
            p = Polygon(rm["polygon"]).buffer(-inset, join_style=2)
            m = extrude(list(p.exterior.coords)[:-1], lv["elevation"] + i * explode,
                        lv["elevation"] + lv["height"] * 0.92 + i * explode)
            out.append((m, PROGRAM.get(rm["program"], "#999"), 1.0, rm, lv))
        if "terrace" in lv:
            p = Polygon(lv["terrace"]["polygon"]).buffer(-inset, join_style=2)
            m = extrude(list(p.exterior.coords)[:-1], lv["elevation"] + i * explode,
                        lv["elevation"] + 0.15 + i * explode)
            out.append((m, PROGRAM["terrace"], 1.0, {"name": "Terrasa", "program": "terrace"}, lv))
    return out


# ---------------------------------------------------------------- 2D drawings
class Sheet:
    def __init__(self, W, H, title=None, sub=None):
        self.W, self.H = W, H
        self.parts = [f"<rect width='{W}' height='{H}' fill='{BG}'/>"]
        if title:
            self.parts.append(f"<text x='32' y='44' {FONT} font-size='20' font-weight='600' fill='{INK}'>{title}</text>")
        if sub:
            self.parts.append(f"<text x='32' y='66' {FONT} font-size='12' fill='{OLIVE}'>{sub}</text>")

    def add(self, s):
        self.parts.append(s)

    def svg(self):
        return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.W} {self.H}' "
                f"width='{self.W}' height='{self.H}'>" + "".join(self.parts) + "</svg>")


def path_closed(pts):
    """Closed path string: M ... L ... Z, no duplicated closing point."""
    if np.allclose(pts[0], pts[-1]):
        pts = pts[:-1]
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def dim_h(x0, x1, y, label, tick=6):
    return (f"<line x1='{x0:.1f}' y1='{y:.1f}' x2='{x1:.1f}' y2='{y:.1f}' stroke='{INK}' stroke-width='0.8'/>"
            f"<line x1='{x0-tick/2:.1f}' y1='{y+tick/2:.1f}' x2='{x0+tick/2:.1f}' y2='{y-tick/2:.1f}' stroke='{INK}' stroke-width='1.2'/>"
            f"<line x1='{x1-tick/2:.1f}' y1='{y+tick/2:.1f}' x2='{x1+tick/2:.1f}' y2='{y-tick/2:.1f}' stroke='{INK}' stroke-width='1.2'/>"
            f"<text x='{(x0+x1)/2:.1f}' y='{y-5:.1f}' {FONT} font-size='11' text-anchor='middle' fill='{INK}'>{label}</text>")


def dim_v(x, y0, y1, label, tick=6):
    return (f"<line x1='{x:.1f}' y1='{y0:.1f}' x2='{x:.1f}' y2='{y1:.1f}' stroke='{INK}' stroke-width='0.8'/>"
            f"<line x1='{x-tick/2:.1f}' y1='{y0+tick/2:.1f}' x2='{x+tick/2:.1f}' y2='{y0-tick/2:.1f}' stroke='{INK}' stroke-width='1.2'/>"
            f"<line x1='{x-tick/2:.1f}' y1='{y1+tick/2:.1f}' x2='{x+tick/2:.1f}' y2='{y1-tick/2:.1f}' stroke='{INK}' stroke-width='1.2'/>"
            f"<text x='{x-6:.1f}' y='{(y0+y1)/2:.1f}' {FONT} font-size='11' text-anchor='middle' fill='{INK}' "
            f"transform='rotate(-90 {x-6:.1f} {(y0+y1)/2:.1f})'>{label}</text>")


def plan_svg(b, li, s=38, colored=False, title=None):
    lv = b["levels"][li]
    t = b.get("wall_thickness", 0.3)
    out = Polygon(lv["outline"])
    allp = out.union(Polygon(lv["terrace"]["polygon"])) if "terrace" in lv else out
    minx, miny, maxx, maxy = unary_union([Polygon(l["outline"]) for l in b["levels"]] + [allp]).bounds
    W = int((maxx - minx) * s + 200)
    H = int((maxy - miny) * s + 220)
    ox, oy = 100 - minx * s, H - 90 + miny * s  # y up -> svg y down

    def T(x, y):
        return ox + x * s, oy - y * s
    sh = Sheet(W, H, title or f"{lv['name']} rejasi", "1:100 · o'lchamlar metrda")
    if "terrace" in lv:
        tp = [T(*p) for p in lv["terrace"]["polygon"]]
        sh.add(f"<path d='{path_closed(tp)}' fill='{PROGRAM['terrace']}' stroke='{INK}' stroke-width='0.8' stroke-dasharray='4 3'/>")
    for rm in lv["rooms"]:
        pts = [T(*p) for p in rm["polygon"]]
        fill = PROGRAM.get(rm["program"], "#ccc") if colored else "#FFFFFF"
        sh.add(f"<path d='{path_closed(pts)}' fill='{fill}' fill-opacity='{0.85 if colored else 1}' stroke='#9A9A90' stroke-width='0.6'/>")
        c = Polygon(rm["polygon"]).representative_point()
        cx, cy = T(c.x, c.y)
        a = Polygon(rm["polygon"]).area
        tc, ac = (("#FFFFFF", "#F5F5F0") if colored and rm["program"] == "circulation" else (INK, OLIVE))
        sh.add(f"<text x='{cx:.1f}' y='{cy-2:.1f}' {FONT} font-size='11' text-anchor='middle' fill='{tc}'>{rm['name']}</text>"
               f"<text x='{cx:.1f}' y='{cy+12:.1f}' {FONT} font-size='10' text-anchor='middle' fill='{ac}'>{a:.1f} m²</text>")
    # walls: outline ring
    ring = out.difference(out.buffer(-t, join_style=2))
    for geom in getattr(ring, "geoms", [ring]):
        pts = [T(*p) for p in geom.exterior.coords]
        d = path_closed(pts)
        for hole in geom.interiors:
            d += " " + path_closed([T(*p) for p in hole.coords])
        sh.add(f"<path d='{d}' fill='{INK}' fill-rule='evenodd'/>")
    # openings
    E = edges(lv["outline"])
    for o in lv["openings"]:
        p0, p1 = E[o["edge"]]
        u = (p1 - p0) / np.linalg.norm(p1 - p0)
        n = np.array([-u[1], u[0]])
        a = p0 + u * o["offset"]
        bb = p0 + u * (o["offset"] + o["width"])
        quad = [T(*(a - n * 0.02)), T(*(bb - n * 0.02)), T(*(bb + n * (t + 0.02))), T(*(a + n * (t + 0.02)))]
        sh.add(f"<path d='{path_closed(quad)}' fill='#FFFFFF'/>")
        if o["type"] == "window":
            for k in (0.35, 0.65):
                q0, q1 = T(*(a + n * t * k)), T(*(bb + n * t * k))
                sh.add(f"<line x1='{q0[0]:.1f}' y1='{q0[1]:.1f}' x2='{q1[0]:.1f}' y2='{q1[1]:.1f}' stroke='{INK}' stroke-width='0.8'/>")
        else:
            r = o["width"] * s
            q0 = T(*(a + n * t))
            q1 = T(*(a + n * (t + o["width"])))
            q2 = T(*(bb + n * t))
            sh.add(f"<line x1='{q0[0]:.1f}' y1='{q0[1]:.1f}' x2='{q1[0]:.1f}' y2='{q1[1]:.1f}' stroke='{INK}' stroke-width='0.8'/>"
                   f"<path d='M {q1[0]:.1f},{q1[1]:.1f} A {r:.1f},{r:.1f} 0 0 {1 if o['edge'] in (0, 2) else 0} {q2[0]:.1f},{q2[1]:.1f}' "
                   f"fill='none' stroke='{INK}' stroke-width='0.5' stroke-dasharray='3 2'/>")
    # overall dimensions
    x0, y0 = T(minx, miny)
    x1, y1 = T(maxx, maxy)
    sh.add(dim_h(x0, x1, y0 + 40, f"{maxx-minx:.2f}"))
    sh.add(dim_v(x0 - 40, y0, y1, f"{maxy-miny:.2f}"))
    # north arrow
    sh.add(f"<g transform='translate({W-50},{100})'><path d='M 0,-18 L 7,8 L 0,3 L -7,8 Z' fill='{INK}'/>"
           f"<text x='0' y='24' {FONT} font-size='11' text-anchor='middle'>N</text></g>")
    return sh.svg()


def elevation_svg(b, s=40):
    """Front (south, edge 0) elevation. Every window/door is one independent closed path (id=win-*)."""
    levels = b["levels"]
    st = b.get("slab_thickness", 0.25)
    xs = [p[0] for lv in levels for p in lv["outline"]]
    minx, maxx = min(xs), max(xs)
    top = levels[-1]["elevation"] + levels[-1]["height"] + st + b["roof"].get("parapet", 0)
    W = int((maxx - minx) * s + 200)
    H = int((top + 0.5) * s + 200)
    ox, oy = 100 - minx * s, H - 90

    def T(x, z):
        return ox + x * s, oy - z * s
    sh = Sheet(W, H, "Old fasad (janub)", "Har deraza alohida yopiq vektor kontur · 1:100")
    paths = []
    front_parts = []
    sh.add(f"<line x1='20' y1='{oy+st*s:.1f}' x2='{W-20}' y2='{oy+st*s:.1f}' stroke='{INK}' stroke-width='2'/>")
    for i, lv in enumerate(levels):
        E = edges(lv["outline"])
        p0, p1 = E[0]
        ze, Hh = lv["elevation"], lv["height"]
        y_front = p0[1]
        wall = [T(p0[0], ze), T(p1[0], ze), T(p1[0], ze + Hh), T(p0[0], ze + Hh)]
        sh.add(f"<path id='wall-L{i}' d='{path_closed(wall)}' fill='#ECE8DE' stroke='{INK}' stroke-width='1.2'/>")
        slab_x = [p[0] for p in (lv.get("terrace", {}).get("polygon") or lv["outline"])]
        slab = [T(min(slab_x), ze - st), T(max(slab_x), ze - st), T(max(slab_x), ze), T(min(slab_x), ze)]
        sh.add(f"<path id='slab-L{i}' d='{path_closed(slab)}' fill='#A8A69E' stroke='{INK}' stroke-width='1'/>")
        if "terrace" in lv:
            ph = lv["terrace"]["parapet"]
            tx = [p[0] for p in lv["terrace"]["polygon"]]
            par = [T(min(tx), ze), T(max(tx), ze), T(max(tx), ze + ph), T(min(tx), ze + ph)]
            front_parts.append(f"<path id='parapet-L{i}' d='{path_closed(par)}' fill='{OLIVE}' stroke='{INK}' stroke-width='1'/>")
        for k, o in enumerate([o for o in lv["openings"] if o["edge"] == 0]):
            a = p0[0] + o["offset"]
            bx = a + o["width"]
            pts = [T(a, ze + o["sill"]), T(bx, ze + o["sill"]), T(bx, ze + o["sill"] + o["height"]), T(a, ze + o["sill"] + o["height"])]
            pid = f"win-L{i}-{k}"
            d = path_closed(pts)
            paths.append((pid, d, pts))
            # hidden behind terrace parapet? still drawn: it is a vector source for Illustrator
            sh.add(f"<path id='{pid}' d='{d}' fill='#8FA3AE' stroke='{INK}' stroke-width='1.2'/>")
        for fp_ in front_parts:
            sh.add(fp_)
        front_parts.clear()
    tl = levels[-1]
    zt = tl["elevation"] + tl["height"]
    tx = [p[0] for p in tl["outline"]]
    roof = [T(min(tx), zt), T(max(tx), zt), T(max(tx), zt + st + b["roof"].get("parapet", 0)), T(min(tx), zt + st + b["roof"].get("parapet", 0))]
    sh.add(f"<path id='roof' d='{path_closed(roof)}' fill='{OLIVE}' stroke='{INK}' stroke-width='1.2'/>")
    # level marks
    for lv in levels:
        y = T(0, lv["elevation"])[1]
        sh.add(f"<line x1='{W-90}' y1='{y:.1f}' x2='{W-40}' y2='{y:.1f}' stroke='{OLIVE}'/>"
               f"<text x='{W-90}' y='{y-4:.1f}' {FONT} font-size='11' fill='{OLIVE}'>{'±' if lv['elevation'] == 0 else '+'}{lv['elevation']:.2f}</text>")
    ytop = T(0, top)[1]
    sh.add(f"<text x='{W-90}' y='{ytop-4:.1f}' {FONT} font-size='11' fill='{OLIVE}'>+{top:.2f}</text>")
    sh.add(dim_h(T(minx, 0)[0], T(maxx, 0)[0], oy + st * s + 40, f"{maxx-minx:.2f}"))
    return sh.svg(), paths


def validate_closed_paths(paths):
    """Path.closed check: starts with M, ends with Z, >=3 unique anchors, no duplicate anchors, no zero-length segments."""
    report = []
    for pid, d, pts in paths:
        uniq = {(round(x, 2), round(y, 2)) for x, y in pts}
        ok = d.startswith("M") and d.strip().endswith("Z") and len(uniq) == len(pts) >= 3
        report.append({"id": pid, "closed": ok, "anchors": len(pts)})
    return report


def section_svg(b, xc, s=40):
    """Vertical section on plane x = xc, looking east (+x)."""
    levels = b["levels"]
    t = b.get("wall_thickness", 0.3)
    st = b.get("slab_thickness", 0.25)
    ys = [p[1] for lv in levels for p in lv["outline"]] + [p[1] for lv in levels if "terrace" in lv for p in lv["terrace"]["polygon"]]
    miny, maxy = min(ys), max(ys)
    top = levels[-1]["elevation"] + levels[-1]["height"] + st + b["roof"].get("parapet", 0)
    W = int((maxy - miny) * s + 200)
    H = int((top + 1) * s + 200)
    ox, oy = 100 - miny * s, H - 90

    def T(y, z):
        return ox + y * s, oy - z * s
    sh = Sheet(W, H, f"Kesim A-A (x = {xc:.2f} m)", "Qora: kesilgan devor va yopmalar · 1:100")
    gy = T(0, -0.25)[1]
    sh.add(f"<rect x='20' y='{gy:.1f}' width='{W-40}' height='30' fill='#D9D3C2'/>")
    cut = LineString([(xc, -1e3), (xc, 1e3)])

    def slab_at(poly, z0, z1):
        inter = Polygon(poly).intersection(cut)
        if inter.is_empty:
            return
        for g in getattr(inter, "geoms", [inter]):
            yy = [c[1] for c in g.coords]
            pts = [T(min(yy), z0), T(max(yy), z0), T(max(yy), z1), T(min(yy), z1)]
            sh.add(f"<path d='{path_closed(pts)}' fill='{INK}'/>")
    for i, lv in enumerate(levels):
        ze, Hh = lv["elevation"], lv["height"]
        sp = Polygon(lv["outline"])
        if "terrace" in lv:
            sp = sp.union(Polygon(lv["terrace"]["polygon"]))
        slab_at(list(sp.exterior.coords)[:-1], ze - st, ze)
        for ei, (p0, p1) in enumerate(edges(lv["outline"])):
            if abs(p1[0] - p0[0]) < 1e-9:
                continue  # parallel to cut plane
            lo, hi = sorted([p0[0], p1[0]])
            if not (lo < xc < hi):
                continue
            u_at = abs(xc - p0[0]) / abs(p1[0] - p0[0]) * np.linalg.norm(p1 - p0)
            y = p0[1] + (p1[1] - p0[1]) * (u_at / np.linalg.norm(p1 - p0))
            inward = 1 if (Polygon(lv["outline"]).contains(Polygon([(xc - .01, y + .01), (xc + .01, y + .01), (xc + .01, y + .02)]))) else -1
            y0, y1 = sorted([y, y + inward * t])
            spans = [(0, Hh)]
            for o in lv["openings"]:
                if o["edge"] == ei and o["offset"] <= u_at <= o["offset"] + o["width"]:
                    spans = [(0, o["sill"]), (o["sill"] + o["height"], Hh)]
                    gl = [T(y0 + t * .4, ze + o["sill"]), T(y0 + t * .6, ze + o["sill"]), T(y0 + t * .6, ze + o["sill"] + o["height"]), T(y0 + t * .4, ze + o["sill"] + o["height"])]
                    sh.add(f"<path d='{path_closed(gl)}' fill='#8FA3AE' stroke='{INK}' stroke-width='0.6'/>")
            for z0, z1 in spans:
                if z1 - z0 > 1e-6:
                    pts = [T(y0, ze + z0), T(y1, ze + z0), T(y1, ze + z1), T(y0, ze + z1)]
                    sh.add(f"<path d='{path_closed(pts)}' fill='{INK}'/>")
        if "terrace" in lv:
            inter = Polygon(lv["terrace"]["polygon"]).intersection(cut)
            if not inter.is_empty:
                yy = [c[1] for c in inter.coords]
                ymin = min(yy)
                ph = lv["terrace"]["parapet"]
                pts = [T(ymin, ze), T(ymin + 0.2, ze), T(ymin + 0.2, ze + ph), T(ymin, ze + ph)]
                sh.add(f"<path d='{path_closed(pts)}' fill='{INK}'/>")
        # room labels in section
        for rm in lv["rooms"]:
            inter = Polygon(rm["polygon"]).intersection(cut)
            if inter.is_empty or inter.length < 0.5:
                continue
            yy = [c[1] for g in getattr(inter, "geoms", [inter]) for c in g.coords]
            cx, cy = T((min(yy) + max(yy)) / 2, ze + Hh / 2)
            sh.add(f"<text x='{cx:.1f}' y='{cy:.1f}' {FONT} font-size='11' text-anchor='middle' fill='{OLIVE}'>{rm['name']}</text>")
        yA = T(maxy, ze)[1]
        sh.add(f"<text x='{W-70}' y='{yA-4:.1f}' {FONT} font-size='11' fill='{OLIVE}'>{'±' if ze == 0 else '+'}{ze:.2f}</text>"
               f"<line x1='{W-70}' y1='{yA:.1f}' x2='{W-30}' y2='{yA:.1f}' stroke='{OLIVE}'/>")
        sh.add(dim_v(T(miny, 0)[0] - 40, T(0, ze)[1], T(0, ze + Hh)[1], f"{Hh:.2f}"))
    tl = levels[-1]
    zt = tl["elevation"] + tl["height"]
    slab_at(tl["outline"], zt, zt + st)
    inter = Polygon(tl["outline"]).intersection(cut)
    yy = [c[1] for c in inter.coords]
    rp = b["roof"].get("parapet", 0)
    for yv, sgn in ((min(yy), 1), (max(yy), -1)):
        y0, y1 = sorted([yv, yv + sgn * 0.2])
        pts = [T(y0, zt + st), T(y1, zt + st), T(y1, zt + st + rp), T(y0, zt + st + rp)]
        sh.add(f"<path d='{path_closed(pts)}' fill='{INK}'/>")
    return sh.svg()


def site_svg(b, s=14):
    site = Polygon(b["site"]["polygon"])
    minx, miny, maxx, maxy = site.bounds
    W, H = int((maxx - minx) * s + 200), int((maxy - miny) * s + 200)
    ox, oy = 100 - minx * s, H - 100 + miny * s

    def T(x, y):
        return ox + x * s, oy - y * s
    sh = Sheet(W, H, "Shahar konteksti / bosh reja", "Manzil berilmagan: atrof (OSM) qo'shilmagan")
    sh.add(f"<path d='{path_closed([T(*p) for p in site.exterior.coords])}' fill='#E4E4DA' stroke='{INK}' stroke-dasharray='6 4'/>")
    fp = unary_union([Polygon(lv["outline"]) for lv in b["levels"]])
    sh.add(f"<path d='{path_closed([T(*p) for p in fp.exterior.coords])}' fill='{INK}'/>")
    for lv in b["levels"]:
        if "terrace" in lv:
            sh.add(f"<path d='{path_closed([T(*p) for p in lv['terrace']['polygon']])}' fill='{OLIVE}'/>")
    x0, y0 = T(minx, miny)
    sh.add(dim_h(x0, T(maxx, miny)[0], y0 + 36, f"Uchastka {maxx-minx:.1f} m"))
    sh.add(f"<g transform='translate({W-50},{100})'><path d='M 0,-18 L 7,8 L 0,3 L -7,8 Z' fill='{INK}'/>"
           f"<text x='0' y='24' {FONT} font-size='11' text-anchor='middle'>N</text></g>")
    sh.add(f"<text x='{W/2:.0f}' y='{H-24}' {FONT} font-size='12' text-anchor='middle' fill='{OLIVE}'>"
           f"Qurilish dog'i {fp.area:.1f} m² · uchastka {site.area:.0f} m² · zichlik {fp.area/site.area*100:.1f}%</text>")
    return sh.svg()
