"""05 Kosmonavt v2: kadr kesimlari yangi diktor (eleven_v4, 29-dek tanlangan, 59,12 s) so'z vaqtlaridan.
A* = AI fotoreal video (Higgsfield seedance), S* = AI fotoreal rasm + kamera harakati, M13 = umurtqa to'g'rilanishi (boshlang'ich+oxirgi rasm orasida AI video), K4 = Blender grafik (ns08.py), LOGO = AE. python3 make_shots_v2.py -> shots.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
CUTS = [("A1", 0.00), ("A2", 2.92), ("A3", 6.52), ("K4", 10.24), ("A5", 12.68), ("S6", 15.40), ("S7", 18.24),
        ("S8", 19.36), ("A7", 21.25), ("A8", 24.88), ("A9", 26.96), ("A10", 30.72), ("M13", 32.72),
        ("A12", 38.21), ("S15", 39.96), ("A5b", 42.40), ("A14", 45.08), ("A1b", 49.32), ("A15", 51.32),
        ("A16", 54.44), ("LOGO", 59.30)]
END = 60.30
shots = []
for i, (k, t) in enumerate(CUTS):
    t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else END
    f0 = round(t * FPS); f1 = round(t1 * FPS)
    shots.append(dict(shot=k, start=t, end=t1, f_in=f0, frames=f1 - f0))
json.dump(dict(fps=FPS, total_frames=shots[-1]["f_in"] + shots[-1]["frames"], shots=shots), open(os.path.join(HERE, "shots.json"), "w"), indent=1)
for s in shots: print(s["shot"], s["frames"], round(s["frames"] / FPS, 2))
print("total", shots[-1]["f_in"] + shots[-1]["frames"])
