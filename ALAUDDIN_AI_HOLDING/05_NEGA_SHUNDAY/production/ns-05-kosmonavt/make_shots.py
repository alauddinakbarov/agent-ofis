"""05 Kosmonavt: kadr kesimlari diktor so'z vaqtlaridan (A varianti — egasi 23-dek tanladi; tezlashtirilMAYDI).
python3 make_shots.py -> shots.json, diktor_words.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
W = json.load(open(os.path.join(HERE, "diktor_words_raw.json")))
json.dump(W, open(os.path.join(HERE, "diktor_words.json"), "w"), ensure_ascii=False)
CUTS = [  # savol -> kirish -> tushuntirish -> Nyuton qonuni -> savol (A varianti so'z vaqtlari, tools/align_take.py)
    ("K1", 0.00), ("K2", 2.77), ("K3", 5.99), ("K4", 10.00), ("K5", 12.58), ("K6", 15.12),
    ("K7", 17.86), ("K8", 18.96), ("K9", 20.97), ("K10", 24.25), ("K11", 26.47), ("K12", 29.15),
    ("K13", 32.08), ("K14", 34.93), ("K15a", 37.64), ("K15b", 39.93), ("K16", 41.76), ("K17", 44.59),
    ("K18", 47.30), ("K19", 48.44), ("K20", 50.86), ("K21", 53.91), ("K22", 56.01), ("K23", 57.86)]
END = 57.86 + 1.7
shots = []
for i, (k, t) in enumerate(CUTS):
    t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else END
    f0 = round(t * FPS); f1 = round(t1 * FPS)
    shots.append(dict(shot=k, start=t, end=t1, f_in=f0, frames=f1 - f0))
json.dump(dict(fps=FPS, total_frames=shots[-1]["f_in"] + shots[-1]["frames"], shots=shots), open(os.path.join(HERE, "shots.json"), "w"), indent=1)
for s in shots: print(s["shot"], s["frames"], round(s["frames"] / FPS, 2))
print("total", shots[-1]["f_in"] + shots[-1]["frames"])
