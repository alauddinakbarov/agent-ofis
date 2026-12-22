"""04 Mentos: kadr kesimlari diktor so'z vaqtlaridan (A varianti, ikki gap kesilgan; diktor tezlashtirilMAYDI).
python3 make_shots.py -> shots.json, diktor_words.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
W = json.load(open(os.path.join(HERE, "diktor_words_raw.json")))
json.dump(W, open(os.path.join(HERE, "diktor_words.json"), "w"), ensure_ascii=False)
CUTS = [  # savol -> kirish -> tushuntirish -> Genri qonuni -> savol
    ("M1", 0.0), ("M2", 2.05), ("M3", 3.40), ("M4", 4.46), ("M5", 5.88), ("M6", 7.71), ("M7", 9.68),
    ("M8a", 11.00), ("M8b", 13.10), ("M9", 14.52), ("M10", 16.40), ("M11", 17.72),
    ("M12", 20.19), ("M13", 21.82), ("M14", 24.44), ("M15", 26.44),
    ("M16a", 28.42), ("M16b", 30.94), ("M17a", 32.69), ("M17b", 34.43),
    ("M18", 36.52), ("M19", 38.16), ("M20", 40.75), ("M21", 42.73),
    ("M22", 44.77), ("M23", 47.46), ("M24", 49.53), ("M25", 52.17), ("M25b", 55.06), ("M26", 56.66)]
END = 57.57 + 1.7
shots = []
for i, (k, t) in enumerate(CUTS):
    t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else END
    f0 = round(t * FPS); f1 = round(t1 * FPS)
    shots.append(dict(shot=k, start=t, end=t1, f_in=f0, frames=f1 - f0))
json.dump(dict(fps=FPS, total_frames=shots[-1]["f_in"] + shots[-1]["frames"], shots=shots), open(os.path.join(HERE, "shots.json"), "w"), indent=1)
for s in shots: print(s["shot"], s["frames"], round(s["frames"] / FPS, 2))
print("total", shots[-1]["f_in"] + shots[-1]["frames"])
