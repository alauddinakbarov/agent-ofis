#!/usr/bin/env python3
"""Overlay phi grid + golden spiral on an image to judge composition.
  phi_grid.py in.png out.png [--flip h|v|hv]
Prints the four phi intersections in pixels.
"""
import argparse, math
from PIL import Image, ImageDraw
PHI = (1 + 5 ** 0.5) / 2
ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--flip", default="")
a = ap.parse_args()
im = Image.open(a.inp).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im, "RGBA")
xs, ys = [W / PHI ** 2, W / PHI], [H / PHI ** 2, H / PHI]
for x in xs: d.line([(x, 0), (x, H)], fill=(255, 210, 63, 170), width=max(2, W // 600))
for y in ys: d.line([(0, y), (W, y)], fill=(255, 210, 63, 170), width=max(2, W // 600))
# golden spiral by quarter arcs in successive squares (landscape or portrait handled by scaling)
pts, x0, y0, w, h, k = [], 0.0, 0.0, 1.0, 1 / PHI, 0
for _ in range(10):
    s = min(w, h)
    if k % 4 == 0: c, a0, nx = (x0 + s, y0 + s), 180, (x0 + s, y0, w - s, h)
    elif k % 4 == 1: c, a0, nx = (x0 + w - s, y0 + s), 270, (x0, y0 + s, w, h - s)
    elif k % 4 == 2: c, a0, nx = (x0 + w - s, y0 + h - s), 0, (x0, y0, w - s, h)
    else: c, a0, nx = (x0 + s, y0 + h - s), 90, (x0, y0, w, h - s)
    for t in range(0, 91, 5):
        ang = math.radians(a0 + t); pts.append((c[0] + s * math.cos(ang), c[1] + s * math.sin(ang)))
    x0, y0, w, h = nx; k += 1
sx, sy = W / 1.0, H / (1 / PHI)
P = [(px * sx, py * sy) for px, py in pts]
if "h" in a.flip: P = [(W - x, y) for x, y in P]
if "v" in a.flip: P = [(x, H - y) for x, y in P]
d.line(P, fill=(255, 255, 255, 200), width=max(2, W // 500))
im.save(a.out)
print({"intersections": [(round(x), round(y)) for x in xs for y in ys]})
