"""Shot list timed to audio/diktor_uz_v1.mp3 (30 fps). python tl.py -> "name start_frame frames" lines."""
FPS = 30; END = 158.4
TL = [("car1", 0), ("carport", 2.62), ("carrear", 4.30), ("carline", 6.16), ("carlift", 10.92), ("plat", 12.26), ("bdrop", 14.82), ("weight", 16.70), ("bopen", 21.22), ("layers", 22.45),
 ("foam", 26.13), ("cells", 30.86), ("team", 33.16), ("hero", 35.32), ("cellcut", 40.19), ("roll", 42.17), ("ion_in", 47.55), ("ion_out", 49.91), ("cable", 52.92), ("compare", 56.68), ("inv", 61.91),
 ("pcb", 64.90), ("sic", 66.60), ("waves3", 69.78), ("pedal", 72.30), ("motor", 75.78), ("motorx", 77.55), ("stator", 79.24), ("rotor", 81.66), ("hair", 83.84), ("mag", 87.39), ("reduct", 91.64),
 ("gears", 94.88), ("diff", 97.61), ("wheel", 100.56), ("coast", 102.15), ("wheelgen", 104.99), ("regen", 108.52), ("back22", 110.82), ("jar1", 114.56), ("jar2", 117.96), ("jar3", 120.72),
 ("port", 123.51), ("obc", 125.47), ("dcfast", 129.63), ("eighty", 132.80), ("crowd", 135.76), ("heat", 137.79), ("cool", 139.15), ("final", 144.35), ("carclose", 149.52), ("cardrive", 151.93)]
F = [round(t * FPS) for _, t in TL] + [round(END * FPS)]
SH = [(n, F[i], F[i + 1] - F[i]) for i, (n, _) in enumerate(TL)]
if __name__ == "__main__":
    for s in SH: print(*s)
