"""Archivision massing animation: 9 stages, one isometric model, 1080x1920, ~30 s MP4 with a generated (license-free) sound bed.

usage: python3 animate.py ../data/sample_house.json ../web/public/project
"""
import os
import sys
import json
import math
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cairosvg
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(__file__))
from geometry import load, build, extrude, COLORS  # noqa: E402
import diagrams as D  # noqa: E402

W, H, FPS = 1080, 1920, 30
STAGE_S = 3.3          # seconds per stage
MOVE = 0.62            # share of the stage spent moving, the rest holds
INTRO, OUTRO = 0.8, 1.0
WALL = "#ECE8DE"
VOID = "#B4553A"


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def stage_data(b):
    g = build(b)
    lv = b["levels"]
    st = b.get("slab_thickness", 0.25)
    fp = unary_union([Polygon(l["outline"]) for l in lv] + [Polygon(l["terrace"]["polygon"]) for l in lv if "terrace" in l])
    fpc = list(fp.exterior.coords)[:-1]
    ztop = lv[-1]["elevation"] + lv[-1]["height"] + st
    roof_top = ztop + b["roof"].get("parapet", 0)
    gross = sum(Polygon(l["outline"]).area for l in lv)
    terr = sum(Polygon(l["terrace"]["polygon"]).area for l in lv if "terrace" in l)
    rooms = sum(len(l["rooms"]) for l in lv)
    ops = sum(len(l["openings"]) for l in lv)
    site = Polygon(b["site"]["polygon"]).area
    glaze = sum(o["width"] * o["height"] for l in lv for o in l["openings"])
    perim = sum(Polygon(l["outline"]).length * l["height"] for l in lv)
    metrics = [
        f"Uchastka {site:.0f} m²",
        f"Qurilish dog'i {fp.area:.0f} m² · {fp.area / site * 100:.0f}%",
        f"Balandlik {roof_top:.2f} m",
        f"{len(lv)} qavat · umumiy {gross:.0f} m²",
        f"Terrasa {terr:.0f} m²",
        f"Tom +{roof_top:.2f} m, parapet {b['roof'].get('parapet', 0):.2f} m",
        f"{rooms} ta xona",
        f"{ops} ta teshik · oynalash {glaze / perim * 100:.0f}%",
        "Geometry Lock: chizma bilan mos",
    ]
    return g, fpc, ztop, metrics


NAMES = ["Uchastka", "Asos massasi", "Vertikal ekstruziya", "Massa artikulyatsiyasi", "Bo'shliq o'yish",
         "Tom kompozitsiyasi", "Funksional tashkil", "Fasad va material", "Yakuniy loyiha"]


def layers_at(b, g, fpc, ztop, k, t):
    """Model layers for stage k (0..8) at local progress t (0..1)."""
    lv = b["levels"]
    st = b.get("slab_thickness", 0.25)
    e = ease(t)
    G = (g["ground"]["ground"], "#D6D9C8", 1.0 if k > 0 else e, -1e6)
    out = [G]
    lvl = [extrude(l["outline"], l["elevation"] - st, l["elevation"] + l["height"]) for l in lv]
    voids = [extrude(l["terrace"]["polygon"], l["elevation"], l["elevation"] + l["height"]) for l in lv if "terrace" in l]
    roof = [(m, D.rgb2hex(np.array(COLORS[c][:3])), 1.0) for c, m in g["roof"].items()]
    if k == 0:
        out.append((extrude(fpc, -0.25, -0.15), D.OLIVE, e))
    elif k == 1:
        out.append((extrude(fpc, -0.25, -0.25 + max(0.05, 0.85 * e)), WALL, 1.0))
    elif k == 2:
        out.append((extrude(fpc, -0.25, 0.6 + (ztop - 0.6) * e), WALL, 1.0))
    elif k == 3:
        out.append((extrude(fpc, -0.25, ztop), WALL, 1 - e))
        out += [(m, WALL, e) for m in lvl]
    elif k == 4:
        out += [(m, WALL, 1.0) for m in lvl]
        out += [(v, VOID, 0.55 * math.sin(math.pi * min(1, t * 1.15))) for v in voids]
    elif k == 5:
        out += [(m, WALL, 1.0) for m in lvl]
        for m, c, a in roof:
            mm = m.copy()
            mm.apply_translation([0, 0, 4.0 * (1 - e)])
            out.append((mm, c, e))
    elif k == 6:
        out += [(m, WALL, 1 - e) for m in lvl]
        out += [(m, c, e) for m, c, _, _, _ in D.room_volumes(b)]
        out += roof
    else:
        a = e if k == 7 else 1.0
        for gname, cats in g.items():
            if gname == "ground":
                continue
            for c, m in cats.items():
                al = (0.55 if c in ("glass", "door") else 1.0) * a
                out.append((m, D.rgb2hex(np.array(COLORS[c][:3])), al))
        if k == 7:
            out += [(m, c, 1 - e) for m, c, _, _, _ in D.room_volumes(b)]
    return out


def frame_svg(b, g, fpc, ztop, metrics, k, t, az, scale, off, sample, gt):
    axo = D.Axo(az, 30)
    items = []
    for mesh, color, alpha, *rest in layers_at(b, g, fpc, ztop, k, t):
        if alpha <= 0.01:
            continue
        bias = rest[0] if rest else 0.0
        items += [(d + bias, r, f, a) for d, r, f, a in D.mesh_facets(axo, mesh, color, alpha)]
    items.sort(key=lambda x: x[0])
    body = []
    for d, rings, fill, alpha in items:
        dd = " ".join("M " + " L ".join(f"{x*scale+off[0]:.1f},{y*scale+off[1]:.1f}" for x, y in r[:-1]) + " Z" for r in rings)
        body.append(f"<path d='{dd}' fill='{fill}' fill-opacity='{alpha:.3f}' stroke='{D.INK}' stroke-width='1.1' "
                    f"stroke-opacity='{min(1, alpha + 0.2):.3f}' stroke-linejoin='round'/>")
    F = D.FONT
    serif = "font-family='Iowan Old Style, Palatino, Georgia, serif'"
    txt_a = ease(t * 3)
    total = len(NAMES) * STAGE_S + INTRO + OUTRO
    prog = gt / total
    s = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>",
         f"<rect width='{W}' height='{H}' fill='{D.BG}'/>",
         f"<text x='80' y='150' {F} font-size='30' letter-spacing='6' fill='{D.OLIVE}'>ARCHIVISION</text>",
         f"<text x='80' y='215' {serif} font-size='58' fill='{D.INK}'>Massa evolyutsiyasi</text>",
         "".join(body),
         f"<g opacity='{txt_a:.3f}'>",
         f"<text x='80' y='1560' {F} font-size='150' font-weight='200' fill='{D.INK}'>{k+1:02d}</text>",
         f"<text x='300' y='1505' {F} font-size='30' fill='{D.OLIVE}'>/ 09</text>",
         f"<text x='300' y='1558' {serif} font-size='54' fill='{D.INK}'>{NAMES[k]}</text>",
         f"<text x='82' y='1640' {F} font-size='34' fill='{D.OLIVE}'>{metrics[k]}</text>",
         "</g>",
         f"<rect x='80' y='1740' width='{W-160}' height='4' rx='2' fill='#DDDCD2'/>",
         f"<rect x='80' y='1740' width='{(W-160)*prog:.1f}' height='4' rx='2' fill='{D.OLIVE}'/>"]
    for i in range(9):
        x = 80 + (W - 160) * (INTRO + i * STAGE_S) / total
        s.append(f"<circle cx='{x:.1f}' cy='1742' r='7' fill='{D.OLIVE if i <= k else '#DDDCD2'}'/>")
    if sample:
        s.append(f"<text x='80' y='1820' {F} font-size='26' fill='#B4553A'>Namuna bino · real chizma emas</text>")
    s.append("</svg>")
    return "".join(s)


def render_one(args):
    path, svg = args
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_width=W, output_height=H)
    return path


def main(src, out):
    b = load(src)
    g, fpc, ztop, metrics = stage_data(b)
    sample = "SAMPLE" in b["meta"]["source"].upper()
    # fixed camera: fit the final model + ground once, keep it for every frame
    azs = (-40, -28)
    allpts = []
    for az in azs:
        axo = D.Axo(az, 30)
        for cats in g.values():
            for m in cats.values():
                allpts.append(axo.p2(m.vertices))
        roof_up = [m.vertices + [0, 0, 4.0] for m in g["roof"].values()]
        allpts += [axo.p2(v) for v in roof_up]
    P = np.vstack(allpts)
    mn, mx = P.min(0), P.max(0)
    box = (80, 330, W - 80, 1380)
    scale = min((box[2] - box[0]) / (mx[0] - mn[0]), (box[3] - box[1]) / (mx[1] - mn[1]))
    off = np.array([(box[0] + box[2]) / 2 - scale * (mn[0] + mx[0]) / 2, (box[1] + box[3]) / 2 - scale * (mn[1] + mx[1]) / 2])

    tmp = "/tmp/archivision_frames"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    total = len(NAMES) * STAGE_S + INTRO + OUTRO
    n = int(round(total * FPS))
    jobs, cache, seq = [], {}, []
    for f in range(n):
        gt = f / FPS
        lt = gt - INTRO
        k = int(min(max(lt // STAGE_S, 0), 8))
        t = 0.0 if lt < 0 else min(1.0, (lt - k * STAGE_S) / (STAGE_S * MOVE))
        az = azs[0]
        if k == 8:
            az = azs[0] + (azs[1] - azs[0]) * ease(min(1, max(0, (lt - 8 * STAGE_S) / (STAGE_S + OUTRO))))
            t = min(1.0, t)
        key = (k, round(t, 3), round(az, 2), int(gt * 4))  # progress bar moves in 0.25 s steps while holding
        if key not in cache:
            p = os.path.join(tmp, f"u{len(cache):05d}.png")
            cache[key] = p
            jobs.append((p, frame_svg(b, g, fpc, ztop, metrics, k, t, az, scale, off, sample, gt)))
        seq.append(cache[key])
    with ProcessPoolExecutor() as ex:
        list(ex.map(render_one, jobs, chunksize=4))
    for i, p in enumerate(seq):
        os.link(p, os.path.join(tmp, f"f{i:05d}.png"))
    # sound bed: soft pad + a short chime at each stage start (generated, no third-party audio)
    starts = [INTRO + i * STAGE_S for i in range(9)]
    chime = "+".join(f"0.18*sin(2*PI*{660 + 40*i}*t)*exp(-6*(t-{s:.2f}))*gt(t,{s:.2f})" for i, s in enumerate(starts))
    pad = "0.06*sin(2*PI*110*t)+0.05*sin(2*PI*164.8*t)+0.04*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))"
    audio = os.path.join(tmp, "bed.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"aevalsrc='({pad})+({chime})':s=48000:d={total:.2f}",
                    "-af", f"afade=in:d=1,afade=out:st={total-1.5:.2f}:d=1.5,loudnorm=I=-20", audio], check=True)
    mp4 = os.path.join(out, "massing.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%05d.png"),
                    "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "slow",
                    "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", "-shortest", mp4], check=True)
    poster = os.path.join(out, "massing_poster.jpg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", seq[-1], "-q:v", "3", poster], check=True)
    chapters = [{"n": i + 1, "name": NAMES[i], "t": round(INTRO + i * STAGE_S, 2), "metric": metrics[i]} for i in range(9)]
    with open(os.path.join(out, "massing.json"), "w") as f:
        json.dump({"duration": round(total, 2), "size": [W, H], "fps": FPS, "chapters": chapters}, f, ensure_ascii=False, indent=1)
    print(f"{n} frames ({len(jobs)} unique), {total:.1f} s -> {mp4}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
