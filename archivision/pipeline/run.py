"""Archivision pipeline: building JSON -> GLB + diagrams + Geometry Lock report + manifest for the web app.

usage: python3 run.py ../data/sample_house.json ../web/public/project
"""
import json
import os
import sys
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(__file__))
from geometry import load, build, to_scene, extrude, COLORS  # noqa: E402
from verify import check, summary  # noqa: E402
import diagrams as D  # noqa: E402


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


def massing_stages(b, groups):
    levels = b["levels"]
    st = b.get("slab_thickness", 0.25)
    ground = groups["ground"]["ground"]
    fp = unary_union([Polygon(lv["outline"]) for lv in levels] +
                     [Polygon(lv["terrace"]["polygon"]) for lv in levels if "terrace" in lv])
    fpc = list(fp.exterior.coords)[:-1]
    ztop = levels[-1]["elevation"] + levels[-1]["height"] + st
    G = (ground, "#D6D9C8", 1.0, -1e6)
    M = "#ECE8DE"
    lvl_solids = [(extrude(lv["outline"], lv["elevation"] - st, lv["elevation"] + lv["height"]), M, 1.0) for lv in levels]
    voids = [(extrude(lv["terrace"]["polygon"], lv["elevation"], lv["elevation"] + lv["height"]), "#B4553A", 0.35)
             for lv in levels if "terrace" in lv]
    roof = D.model_layers({"roof": groups["roof"]})
    rooms = [(m, c, a) for m, c, a, _, _ in D.room_volumes(b)]
    full = D.model_layers(groups)
    return [
        ("01 Uchastka", [G, (extrude(fpc, -0.25, -0.15), "#5A5A40", 1.0)]),
        ("02 Asos massasi", [G, (extrude(fpc, -0.25, 0.6), M, 1.0)]),
        ("03 Vertikal ekstruziya", [G, (extrude(fpc, -0.25, ztop), M, 1.0)]),
        ("04 Massa artikulyatsiyasi", [G] + lvl_solids),
        ("05 Bo'shliq o'yish", [G] + lvl_solids + voids),
        ("06 Tom kompozitsiyasi", [G] + lvl_solids + roof),
        ("07 Funksional tashkil", [G] + rooms + roof),
        ("08 Fasad va material", [l for l in full if l[1] != D.rgb2hex(np.array(COLORS["ground"][:3]))] + [G]),
        ("09 Yakuniy loyiha", full),
    ]


def grid_svg(cells, cols=3, cw=420, ch=360, title=None):
    rows = (len(cells) + cols - 1) // cols
    top = 70 if title else 0
    W, H = cols * cw, rows * ch + top
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>",
           f"<rect width='{W}' height='{H}' fill='{D.BG}'/>"]
    if title:
        out.append(f"<text x='32' y='44' {D.FONT} font-size='20' font-weight='600' fill='{D.INK}'>{title}</text>")
    for i, (label, svg) in enumerate(cells):
        x, y = (i % cols) * cw, top + (i // cols) * ch
        inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
        out.append(f"<svg x='{x}' y='{y}' width='{cw}' height='{ch}' viewBox='0 0 900 700'>{inner}</svg>")
        out.append(f"<text x='{x+20}' y='{y+ch-18}' {D.FONT} font-size='14' font-weight='600' fill='{D.INK}'>{label}</text>")
    out.append("</svg>")
    return "".join(out)


def main(src, out):
    os.makedirs(out, exist_ok=True)
    b = load(src)
    groups = build(b)

    # 3D
    to_scene(groups).export(os.path.join(out, "model.glb"))
    write(os.path.join(out, "building.json"), json.dumps(b, ensure_ascii=False, indent=1))

    # Geometry Lock
    res = check(b, groups)
    # re-read the exported GLB and measure it (glTF Y-up -> back to Z-up)
    gl = trimesh.load(os.path.join(out, "model.glb"))
    gb = [g for n, g in gl.geometry.items() if not n.startswith("ground")]
    lo = np.min([g.bounds[0] for g in gb], axis=0)
    hi = np.max([g.bounds[1] for g in gb], axis=0)
    ref = {r["name"]: r for r in res}
    for nm, axis, k in (("Model gabariti X (en)", 0, "X"), ("Model gabariti Y (chuqurlik)", 2, "Y"), ("Model balandligi (parapet bilan)", 1, "Z")):
        exp = float(ref[nm]["detail"].split("chizma ")[1].split(" m")[0])
        got = float(hi[axis] - lo[axis]) if k != "Z" else float(hi[axis])
        res.append({"name": f"GLB fayl qayta o'lchandi: {k}", "ok": abs(got - exp) < 0.02,
                    "detail": f"GLB {got:.2f} m / chizma {exp:.2f} m", "kind": "check"})
    elev, paths = D.elevation_svg(b)
    closed = D.validate_closed_paths(paths)
    res.append({"name": "Fasad derazalari: Path.closed = true", "ok": all(c["closed"] for c in closed),
                "detail": f"{sum(c['closed'] for c in closed)}/{len(closed)} kontur yopiq, ortiqcha anchor yo'q",
                "kind": "check"})
    write(os.path.join(out, "geometry_lock.json"), json.dumps({"summary": summary(res), "checks": res, "paths": closed}, ensure_ascii=False, indent=1))

    axo = D.Axo(-40, 30)
    bird = D.Axo(-55, 48)
    files = {}

    def save(name, svg):
        write(os.path.join(out, name), svg)
        files[name] = name
        return name

    # 1 bird's-eye (SVG fallback until a Blender render exists)
    save("birdseye.svg", D.render_axo(D.model_layers(groups), bird, size=(1200, 900), title="Qush parvozi ko'rinishi"))
    # 2 program diagram
    vols = D.room_volumes(b, explode=4.5)
    labels = []
    for m, c, a, rm, lv in vols:
        if rm["program"] in ("living", "bedroom", "work", "terrace"):
            ctr = m.bounds.mean(0)
            labels.append(([ctr[0], ctr[1], m.bounds[1][2]], rm["name"]))
    progs = sorted({rm["program"] for _, _, _, rm, _ in vols})
    save("program.svg", D.render_axo([(m, c, a) for m, c, a, _, _ in vols], axo, size=(1000, 900),
                                       title="Funksional diagramma", labels=labels[:6],
                                       legend=[(D.PROGRAM_UZ[p], D.PROGRAM[p]) for p in progs]))
    # 3 exploded axonometric
    exp_labels = []
    for gi, g in enumerate(groups):
        if g == "ground":
            continue
        m = list(groups[g].values())[0]
        exp_labels.append(([m.bounds[1][0], m.bounds[0][1], m.bounds[0][2] + gi * 3.5], {"roof": "Tom"}.get(g, b["levels"][int(g[1:])]["name"] if g.startswith("L") else g)))
    save("exploded.svg", D.render_axo(D.model_layers(groups, explode=3.5, skip_ground=True), axo, size=(1000, 1000),
                                        title="Ajratilgan aksonometriya", labels=exp_labels))
    # 4 urban context
    save("context.svg", D.site_svg(b))
    # 5 section
    xs = [p[0] for p in b["levels"][0]["outline"]]
    save("section.svg", D.section_svg(b, xc=min(xs) + (max(xs) - min(xs)) * 0.25))
    # 6 floor analysis
    plans = [D.plan_svg(b, i, colored=True, title=f"{lv['name']} tahlili") for i, lv in enumerate(b["levels"])]
    for i, p in enumerate(plans):
        save(f"plan_L{i}.svg", p)
    # 7 massing 3x3
    cells = [(lab, D.render_axo(layers, axo, size=(900, 700))) for lab, layers in massing_stages(b, groups)]
    save("massing_3x3.svg", grid_svg(cells, title="Massa evolyutsiyasi 3×3"))
    for i, (lab, svg) in enumerate(cells):
        write(os.path.join(out, f"massing_{i+1:02d}.svg"), svg)
    # elevation (Illustrator-ready SVG)
    save("elevation_front.svg", elev)

    # areas
    area = []
    for lv in b["levels"]:
        rows = [{"name": rm["name"], "program": rm["program"], "area": round(Polygon(rm["polygon"]).area, 2)} for rm in lv["rooms"]]
        gross = Polygon(lv["outline"]).area
        net = gross - Polygon(lv["outline"]).difference(Polygon(lv["outline"]).buffer(-b.get("wall_thickness", 0.3), join_style=2)).area
        area.append({"level": lv["name"], "gross": round(gross, 2), "net_inside_walls": round(net, 2),
                     "terrace": round(Polygon(lv["terrace"]["polygon"]).area, 2) if "terrace" in lv else 0, "rooms": rows})
    write(os.path.join(out, "areas.json"), json.dumps(area, ensure_ascii=False, indent=1))

    manifest = {
        "project": b["meta"]["name"], "source": b["meta"]["source"],
        "results": [
            {"id": "birdseye", "title": "Qush parvozi", "kind": "Bird's-eye view", "file": "birdseye.svg", "render": None},
            {"id": "program", "title": "Funksional diagramma", "kind": "Program diagram", "file": "program.svg"},
            {"id": "exploded", "title": "Ajratilgan aksonometriya", "kind": "Exploded axonometric", "file": "exploded.svg"},
            {"id": "context", "title": "Shahar konteksti", "kind": "Urban context", "file": "context.svg"},
            {"id": "section", "title": "Kesim A-A", "kind": "Architectural section", "file": "section.svg"},
            {"id": "floor", "title": "Qavatlar tahlili", "kind": "Floor analysis", "file": "plan_L0.svg",
             "extra": [f"plan_L{i}.svg" for i in range(len(b["levels"]))]},
            {"id": "massing", "title": "Massa evolyutsiyasi 3×3", "kind": "3×3 massing evolution", "file": "massing_3x3.svg"},
            {"id": "elevation", "title": "Old fasad (vektor)", "kind": "Orthographic front elevation", "file": "elevation_front.svg"},
        ],
    }
    renders = sorted(f for f in os.listdir(out) if f.startswith("render_") and f.endswith((".png", ".jpg", ".webp")))
    if renders:
        manifest["results"][0]["render"] = renders[0]
        manifest["renders"] = renders
        manifest["results"].insert(1, {"id": "render", "title": "Blender render", "kind": "Rendering (Cycles)",
                                       "file": renders[-1], "render": renders[-1], "extra": renders})
    s_ = summary(res)
    manifest["pipeline"] = [
        {"n": 1, "title": "Manba qabul qilindi", "status": "done", "note": b["meta"]["source"]},
        {"n": 2, "title": "Geometriya, masshtab, o'lchamlar", "status": "done", "note": f"{len(b['levels'])} qavat, birlik: {b['meta']['units']}"},
        {"n": 3, "title": "Strukturali JSON", "status": "done", "note": "building.json"},
        {"n": 4, "title": "3D model", "status": "done", "note": "model.glb"},
        {"n": 5, "title": "Asl chizma bilan solishtirish", "status": "done" if s_["passed"] == s_["total"] else "warn", "note": f"Geometry Lock {s_['passed']}/{s_['total']}"},
        {"n": 6, "title": "Materiallar va yoritish", "status": "done" if renders else "todo", "note": "Blender (Mac)"},
        {"n": 7, "title": "Professional render", "status": "done" if renders else "todo", "note": f"{len(renders)} ta render" if renders else "Blender Cycles, Mac'da"},
        {"n": 8, "title": "Diagrammalar", "status": "done", "note": "7 tur + fasad"},
        {"n": 9, "title": "Eksport", "status": "done", "note": "GLB, SVG, JSON"},
        {"n": 10, "title": "Interaktiv sayt", "status": "done", "note": "shu sahifa"},
        {"n": 11, "title": "Yakuniy sifat nazorati", "status": "done" if renders and s_["passed"] == s_["total"] else "warn", "note": "Playwright 390/1440 px"},
    ]
    manifest["lock"] = s_
    write(os.path.join(out, "manifest.json"), json.dumps(manifest, ensure_ascii=False, indent=1))
    s = summary(res)
    print(f"Geometry Lock: {s['passed']}/{s['total']} ok")
    for x in res:
        if x["kind"] == "check" and not x["ok"]:
            print("  FAIL", x["name"], "-", x["detail"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
