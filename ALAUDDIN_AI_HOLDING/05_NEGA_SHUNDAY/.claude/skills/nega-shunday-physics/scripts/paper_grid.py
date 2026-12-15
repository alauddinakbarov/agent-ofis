#!/usr/bin/env python3
"""Brand paper background with square grid for 'Nega shunday?' (1080x1920 default).
  paper_grid.py out.png [--w 1080 --h 1920 --cell 54 --guides]
--guides draws the safe zone (top 270, bottom 672, sides 65 px) in brand red for layout checks only.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
ap.add_argument("--cell", type=int, default=54); ap.add_argument("--guides", action="store_true"); ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args(); rng = np.random.default_rng(a.seed)
paper = np.array([0xFA, 0xF8, 0xF3], np.float32)
fib = rng.normal(0, 1, (a.h // 4, a.w // 4)).astype(np.float32)
fib = np.array(Image.fromarray(((fib - fib.min()) / np.ptp(fib) * 255).astype("uint8")).resize((a.w, a.h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
img = paper[None, None, :] * (0.965 + 0.035 * fib[..., None]) + rng.normal(0, 1.2, (a.h, a.w, 1))
im = Image.fromarray(np.clip(img, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
grid = (0xD9, 0xD6, 0xCE)
for x in range(0, a.w, a.cell):
    d.line([(x, 0), (x, a.h)], fill=grid, width=2 if (x // a.cell) % 5 == 0 else 1)
for y in range(0, a.h, a.cell):
    d.line([(0, y), (a.w, y)], fill=grid, width=2 if (y // a.cell) % 5 == 0 else 1)
if a.guides:
    d.rectangle([65, 270, a.w - 65, a.h - 672], outline=(0xC8, 0x10, 0x2E), width=3)
im.save(a.out); print(a.out, im.size)
