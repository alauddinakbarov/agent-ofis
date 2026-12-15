"""Geometry Lock: check the built model against the source data, and the data against itself."""
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from geometry import edges

TOL = 0.02  # metres


def check(b, groups, glb_bounds=None):
    res = []

    def r(name, ok, detail, kind="check"):
        res.append({"name": name, "ok": bool(ok), "detail": detail, "kind": kind})

    t = b.get("wall_thickness", 0.3)
    levels = b["levels"]
    # 1. level stacking
    for i in range(1, len(levels)):
        prev = levels[i - 1]
        exp = prev["elevation"] + prev["height"] + b.get("slab_thickness", 0.25)
        r(f"{levels[i]['name']}: qavat balandligi zanjiri", abs(levels[i]["elevation"] - exp) < TOL,
          f"elevation {levels[i]['elevation']:.2f} m, kutilgan {exp:.2f} m")
    for lv in levels:
        out = Polygon(lv["outline"])
        L = [float(np.linalg.norm(p1 - p0)) for p0, p1 in edges(lv["outline"])]
        # 2. openings fit their wall and do not overlap
        by_edge = {}
        for o in lv["openings"]:
            by_edge.setdefault(o["edge"], []).append(o)
        for e, ops in by_edge.items():
            ops = sorted(ops, key=lambda o: o["offset"])
            fits = all(o["offset"] >= t - 1e-6 and o["offset"] + o["width"] <= L[e] - t + 1e-6 for o in ops)
            r(f"{lv['name']} devor {e}: teshiklar devorga sig'adi", fits,
              ", ".join(f"{o['type']} {o['offset']:.2f}+{o['width']:.2f}" for o in ops) + f" / devor {L[e]:.2f} m")
            ovl = any(ops[k]["offset"] + ops[k]["width"] > ops[k + 1]["offset"] - 0.1 for k in range(len(ops) - 1))
            r(f"{lv['name']} devor {e}: teshiklar ustma-ust emas", not ovl, f"{len(ops)} ta teshik")
            tall = [o for o in ops if o["sill"] + o["height"] > lv["height"] - 0.2]
            r(f"{lv['name']} devor {e}: teshik yopma ostida", not tall,
              "ok" if not tall else f"{len(tall)} ta teshik shiftga tegadi")
        # 3. rooms tile the interior
        rooms = [Polygon(rm["polygon"]) for rm in lv["rooms"]]
        u = unary_union(rooms)
        gap = out.area - u.area
        overlap = sum(p.area for p in rooms) - u.area
        r(f"{lv['name']}: xonalar konturni to'ldiradi", abs(gap) < 0.05 and overlap < 0.05,
          f"kontur {out.area:.2f} m², xonalar {u.area:.2f} m², ustma-ust {overlap:.2f} m²")
        outside = [rm["name"] for rm, p in zip(lv["rooms"], rooms) if p.difference(out).area > 0.01]
        r(f"{lv['name']}: xonalar kontur ichida", not outside, ", ".join(outside) or "ok")
    # 4. built model vs data
    g_last = levels[-1]
    ztop = g_last["elevation"] + g_last["height"] + b.get("slab_thickness", 0.25) + b["roof"].get("parapet", 0)
    allpoly = unary_union([Polygon(lv["outline"]) for lv in levels] +
                          [Polygon(lv["terrace"]["polygon"]) for lv in levels if "terrace" in lv])
    minx, miny, maxx, maxy = allpoly.bounds
    bb = None
    for g, cats in groups.items():
        if g == "ground":
            continue
        for m in cats.values():
            bb = m.bounds if bb is None else np.array([np.minimum(bb[0], m.bounds[0]), np.maximum(bb[1], m.bounds[1])])
    r("Model gabariti X (en)", abs((bb[1][0] - bb[0][0]) - (maxx - minx)) < TOL,
      f"model {bb[1][0]-bb[0][0]:.2f} m / chizma {maxx-minx:.2f} m")
    r("Model gabariti Y (chuqurlik)", abs((bb[1][1] - bb[0][1]) - (maxy - miny)) < TOL,
      f"model {bb[1][1]-bb[0][1]:.2f} m / chizma {maxy-miny:.2f} m")
    r("Model balandligi (parapet bilan)", abs(bb[1][2] - ztop) < TOL,
      f"model {bb[1][2]:.2f} m / chizma {ztop:.2f} m")
    for i, lv in enumerate(levels):
        g = groups[f"L{i}"]
        n_data = len(lv["openings"])
        # count glazing pieces = connected components in glass + door meshes
        n_model = sum(len(g[c].split(only_watertight=False)) for c in ("glass", "door") if c in g)
        r(f"{lv['name']}: teshiklar soni", n_data == n_model, f"model {n_model} / chizma {n_data}")
    # parapets: plan length of the built parapet = expected run (terrace open edges + roof perimeter)
    for i, lv in enumerate(levels):
        if "terrace" not in lv:
            continue
        ring = Polygon(lv["outline"]).exterior
        exp = sum(float(np.linalg.norm(p1 - p0)) for p0, p1 in edges(lv["terrace"]["polygon"])
                  if ring.distance(Point((p0 + p1) / 2)) > 1e-6)
        m = groups[f"L{i}"]["parapet"]
        got = m.volume / (0.2 * lv["terrace"]["parapet"]) + 0.2 * 0  # length along centre = volume / (thickness*height)
        r(f"{lv['name']}: terrasa parapeti uzunligi", abs(got - exp) < 0.5,
          f"model {got:.2f} m / chizma {exp:.2f} m (burchaklarda 0.2 m farq mumkin)")
    for a in b["meta"].get("assumptions", []):
        r("Taxmin", True, a, kind="assumption")
    return res


def summary(res):
    checks = [x for x in res if x["kind"] == "check"]
    return {"passed": sum(x["ok"] for x in checks), "total": len(checks),
            "assumptions": [x["detail"] for x in res if x["kind"] == "assumption"]}
