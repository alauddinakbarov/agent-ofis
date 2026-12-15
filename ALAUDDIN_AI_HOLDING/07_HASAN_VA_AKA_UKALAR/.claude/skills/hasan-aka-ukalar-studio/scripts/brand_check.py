#!/usr/bin/env python3
"""Share of image pixels close to the Hasan brand palette (Lab-ish RGB distance).
  brand_check.py frame.png [--min 0.18]   -> PASS if >= min of saturated pixels are near brand hues
"""
import argparse, json, sys
import numpy as np
from PIL import Image
PAL = {"sariq #F4B93E": (244, 185, 62), "ko'k #4FA3E0": (79, 163, 224), "yashil #6CC04A": (108, 192, 74),
       "krem #FFF4E0": (255, 244, 224), "jigarrang #4A2E1A": (74, 46, 26)}
ap = argparse.ArgumentParser(); ap.add_argument("img"); ap.add_argument("--min", type=float, default=0.18); a = ap.parse_args()
px = np.asarray(Image.open(a.img).convert("RGB").resize((320, 180)), np.float32).reshape(-1, 3)
d = np.stack([np.linalg.norm(px - np.array(c), axis=1) for c in PAL.values()], 1)
near = d.min(1) < 60
share = {k: round(float((d.argmin(1) == i)[near].mean()) if near.any() else 0, 3) for i, k in enumerate(PAL)}
res = {"near_brand_share": round(float(near.mean()), 3), "by_colour": share}
res["verdict"] = "PASS" if res["near_brand_share"] >= a.min else "FAIL"
print(json.dumps(res, ensure_ascii=False)); sys.exit(0 if res["verdict"] == "PASS" else 1)
