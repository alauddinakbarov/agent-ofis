"""05 Kosmonavt: kadr kesimlari diktor so'z vaqtlaridan (B varianti, tezlashtirilMAYDI).
python3 make_shots.py -> shots.json, diktor_words.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
W = json.load(open(os.path.join(HERE, "diktor_words_raw.json")))
json.dump(W, open(os.path.join(HERE, "diktor_words.json"), "w"), ensure_ascii=False)
CUTS = [  # savol -> kirish -> tushuntirish -> Nyuton qonuni -> savol
    ("K1", 0.0), ("K2", 2.76), ("K3", 5.96), ("K4", 9.79),
    ("K5", 12.24), ("K6", 14.77), ("K7", 17.48), ("K8", 18.54), ("K9", 20.36), ("K10", 23.73),
    ("K11", 26.21), ("K12", 28.72), ("K13", 31.64), ("K14", 34.32), ("K15a", 37.16), ("K15b", 39.40),
    ("K16", 41.32), ("K17", 44.27), ("K18", 46.94), ("K19", 48.13), ("K20", 50.52),
    ("K21", 53.56), ("K22", 56.00), ("K23", 58.10)]
END = 58.10 + 1.7
shots = []
for i, (k, t) in enumerate(CUTS):
    t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else END
    f0 = round(t * FPS); f1 = round(t1 * FPS)
    shots.append(dict(shot=k, start=t, end=t1, f_in=f0, frames=f1 - f0))
json.dump(dict(fps=FPS, total_frames=shots[-1]["f_in"] + shots[-1]["frames"], shots=shots), open(os.path.join(HERE, "shots.json"), "w"), indent=1)
for s in shots: print(s["shot"], s["frames"], round(s["frames"] / FPS, 2))
print("total", shots[-1]["f_in"] + shots[-1]["frames"])
