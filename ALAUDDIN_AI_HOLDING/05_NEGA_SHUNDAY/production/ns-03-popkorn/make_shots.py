"""03 popkorn: kadr kesimlari diktor so'z vaqtlaridan (diktor 1,03x tezlashtirilgan -> vaqt / 1,03).
python3 make_shots.py  -> shots.json, diktor_words.json (tezlashtirilgan vaqtlar)"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); K = 1.03; FPS = 30
W = json.load(open(os.path.join(HERE, "diktor_words_raw.json")))
WF = [[t, round(s / K, 3), round(e / K, 3)] for t, s, e in W]
json.dump(WF, open(os.path.join(HERE, "diktor_words.json"), "w"), ensure_ascii=False)
CUTS = [  # (kadr, boshlanish xom s) — gap/ibora chegaralari
    ("S1", 0.0), ("S2", 1.49), ("S3", 2.92), ("S4", 4.98), ("S5", 6.60), ("S6", 8.84), ("S7", 11.0),
    ("S8a", 12.04), ("S8b", 13.90), ("S9a", 15.62), ("S9b", 17.06), ("S10", 18.50), ("S11", 20.74),
    ("S12a", 22.58), ("S12b", 24.28), ("S13", 25.64), ("S14a", 28.03), ("S14b", 30.20), ("S15", 32.26),
    ("S16", 34.03), ("S17", 36.02), ("S18", 38.05), ("S19", 40.50), ("S20", 42.50), ("S21a", 45.08), ("S21b", 46.28),
    ("S22", 48.10), ("S23", 50.58), ("S24a", 53.00), ("S24b", 54.44), ("S25a", 56.90), ("S25b", 58.20), ("S26", 59.86)]
END = 60.80 / K + 1.6  # logo + CTA uchun 1,6 s
shots = []
for i, (k, t) in enumerate(CUTS):
    t0 = t / K; t1 = CUTS[i + 1][1] / K if i + 1 < len(CUTS) else END
    f0 = round(t0 * FPS); f1 = round(t1 * FPS)
    shots.append(dict(shot=k, start=round(t0, 3), end=round(t1, 3), f_in=f0, frames=f1 - f0))
json.dump(dict(fps=FPS, total_frames=shots[-1]["f_in"] + shots[-1]["frames"], shots=shots), open(os.path.join(HERE, "shots.json"), "w"), indent=1)
for s in shots: print(s["shot"], s["frames"], round(s["frames"] / FPS, 2))
print("total", shots[-1]["f_in"] + shots[-1]["frames"], "frames")
