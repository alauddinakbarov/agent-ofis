#!/usr/bin/env python3
"""Validate a digitised floor plan JSON before modelling. Usage: plan_check.py plan.json"""
import json, math, sys
p = json.load(open(sys.argv[1])); E = []
W = p.get("walls", [])
if not W: E.append("devorlar yo'q")
rng = {"exterior": (0.2, 0.6), "interior": (0.08, 0.3), "parapet": (0.08, 0.35)}
for i, w in enumerate(W):
    L = math.dist(w["a"], w["b"])
    if L < 0.05: E.append(f"devor {i}: uzunlik {L:.3f} m juda qisqa")
    k = w.get("kind", "interior")
    if k not in rng: E.append(f"devor {i}: noma'lum tur {k}")
    elif not rng[k][0] <= w.get("t", 0) <= rng[k][1]: E.append(f"devor {i}: qalinlik {w.get('t')} {k} uchun {rng[k]} oralig'ida emas")
    if any(abs(c) > 500 for c in w["a"] + w["b"]): E.append(f"devor {i}: koordinata metrda emasga o'xshaydi")
for j, o in enumerate(p.get("openings", [])):
    if o["wall"] >= len(W): E.append(f"teshik {j}: devor indeksi yo'q"); continue
    L = math.dist(W[o["wall"]]["a"], W[o["wall"]]["b"])
    if o["at"] < 0 or o["at"] + o["w"] > L + 1e-6: E.append(f"teshik {j}: devor uzunligidan ({L:.2f}) chiqib ketadi")
    if W[o["wall"]].get("kind") == "parapet" and o.get("kind") == "window": E.append(f"teshik {j}: parapetda deraza — loggia chizig'i devor deb olinganmi?")
    if o.get("sill", 0) + o.get("h", 0) > p.get("height_m", 3.1): E.append(f"teshik {j}: qavat balandligidan baland")
ol = p.get("outline", [])
if len(ol) < 3: E.append("outline yo'q")
else:
    area2 = sum(ol[i][0] * ol[(i + 1) % len(ol)][1] - ol[(i + 1) % len(ol)][0] * ol[i][1] for i in range(len(ol)))
    if area2 <= 0: E.append("outline soat strelkasi bo'yicha yoki nol yuzali (CCW kerak)")
    else: print(f"maydon: {area2 / 2:.2f} m2")
print("PASS" if not E else "FAIL\n  " + "\n  ".join(E)); sys.exit(1 if E else 0)
