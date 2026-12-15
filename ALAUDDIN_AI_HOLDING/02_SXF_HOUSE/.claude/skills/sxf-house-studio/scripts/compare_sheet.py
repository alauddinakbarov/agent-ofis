#!/usr/bin/env python3
"""Side-by-side comparison sheet (model render vs real photo or photoreal pass).
  compare_sheet.py a.png b.png out.jpg [--labels "Model" "Foto"] [--h 1080]
"""
import argparse
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("out")
ap.add_argument("--labels", nargs=2, default=["Model", "Foto"]); ap.add_argument("--h", type=int, default=1080)
x = ap.parse_args()
ims = [Image.open(p).convert("RGB") for p in (x.a, x.b)]
ims = [im.resize((round(im.width * x.h / im.height), x.h)) for im in ims]
pad = 24; W = sum(i.width for i in ims) + pad * 3; H = x.h + pad * 2 + 60
sheet = Image.new("RGB", (W, H), (18, 18, 20)); d = ImageDraw.Draw(sheet)
try: f = ImageFont.load_default(size=36)
except TypeError: f = ImageFont.load_default()
cx = pad
for im, lab in zip(ims, x.labels):
    sheet.paste(im, (cx, pad + 60)); d.text((cx, pad), lab, fill=(240, 240, 240), font=f); cx += im.width + pad
sheet.save(x.out, quality=92); print(x.out, sheet.size)
