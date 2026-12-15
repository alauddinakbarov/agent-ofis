#!/usr/bin/env python3
"""Storyboard skeleton timed to the song: intro 12 s (ready-made), then shots of --shot seconds (>=2).
  storyboard.py --song-seconds 240 [--shot 4] --out storyboard.csv
Columns: #, start, end, plan, camera, what_is_seen, voice (to fill). Reused wides marked 'reuse'.
"""
import argparse, csv
ap = argparse.ArgumentParser(); ap.add_argument("--song-seconds", type=float, required=True); ap.add_argument("--shot", type=float, default=4.0); ap.add_argument("--out", required=True)
a = ap.parse_args()
if a.shot < 2: raise SystemExit("kadr 2 soniyadan qisqa bo'lmaydi")
rows, t, i = [[1, 0.0, 12.0, "zastavka", "—", "tayyor zastavka (qayta yasalmaydi)", "—"]], 12.0, 2
plans = ["umumiy (reuse)", "o'rta", "yaqin", "o'rta", "detal", "umumiy (reuse)"]
while t < a.song_seconds - 0.01:
    e = min(t + a.shot, a.song_seconds)
    if e - t < 2 and rows: rows[-1][2] = round(e, 2); break
    rows.append([i, round(t, 2), round(e, 2), plans[(i - 2) % len(plans)], "", "", ""]); t, i = e, i + 1
with open(a.out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["#", "start", "end", "plan", "camera", "what_is_seen", "voice"]); w.writerows(rows)
print(f"{len(rows)} kadr -> {a.out}")
