"""03 popkorn v2: kadr kesimlari diktor so'z vaqtlaridan (diktor tezlashtirilMAYDI — egasi qoidasi, 19-dek).
python3 make_shots.py  -> shots.json, diktor_words.json (tezlashtirilgan vaqtlar)"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); K = 1.0; FPS = 30
W = json.load(open(os.path.join(HERE, "diktor_words_raw.json")))
WF = [[t, round(s / K, 3), round(e / K, 3)] for t, s, e in W]
json.dump(WF, open(os.path.join(HERE, "diktor_words.json"), "w"), ensure_ascii=False)
CUTS = [  # (kadr, boshlanish s) — ssenariy v2: savol -> kirish -> tushuntirish -> qonun -> savol
    ("S1", 0.0), ("S4", 1.55), ("S3", 3.38), ("SDROP", 4.98), ("S23", 6.82), ("S12b", 8.27), ("S2", 9.33),
    ("S5", 10.24), ("S5b", 12.54), ("S6", 15.32), ("S7", 17.02), ("S8a", 18.74), ("S8b", 20.90), ("S24a", 22.58),
    ("S9a", 24.42), ("S9b", 25.96), ("S10", 27.26), ("S11", 29.38), ("S12a", 30.98), ("S24b", 32.35),
    ("S13", 33.96), ("S14a", 35.71), ("S17", 38.10), ("S18", 39.53), ("S19", 41.70), ("S21b", 43.56),
    ("SLAW", 45.90), ("SLAW2", 48.62), ("S21a", 51.24), ("S1b", 52.98), ("S25a", 53.78), ("S25b", 55.62), ("S26", 57.42)]
END = 57.44 / K + 1.7  # logo + CTA uchun 1,6 s
shots = []
for i, (k, t) in enumerate(CUTS):
    t0 = t / K; t1 = CUTS[i + 1][1] / K if i + 1 < len(CUTS) else END
    f0 = round(t0 * FPS); f1 = round(t1 * FPS)
    shots.append(dict(shot=k, start=round(t0, 3), end=round(t1, 3), f_in=f0, frames=f1 - f0))
json.dump(dict(fps=FPS, total_frames=shots[-1]["f_in"] + shots[-1]["frames"], shots=shots), open(os.path.join(HERE, "shots.json"), "w"), indent=1)
for s in shots: print(s["shot"], s["frames"], round(s["frames"] / FPS, 2))
print("total", shots[-1]["f_in"] + shots[-1]["frames"], "frames")
