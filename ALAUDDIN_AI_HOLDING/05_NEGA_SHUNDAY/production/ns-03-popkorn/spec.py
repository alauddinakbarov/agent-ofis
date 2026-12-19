"""NS 03 popkorn grafika qatlami spetsifikatsiyasi (bitta manba): subtitr (so'zma-so'z, diktor vaqti), yorliqlar, hisoblagichlar,
formula, manba izohlari, logo/CTA. build_ae.py (After Effects, yakuniy) va draft.py (PIL qoralama) shu JSON'dan chizadi.
python3 spec_v4.py ANCHOR_DIR OUT_JSON
Raqamlar manbasi script.md da (Virot & Ponomarenko 2015).
"""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
AD = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ns8/a"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "overlay.json")
FD = os.environ.get("NS_FONTS", "/tmp/ns/fonts")
W, H, FPS = 1080, 1920, 30
SAFE_T, SAFE_B, SAFE_S = 270, 1920 - 672, 65
INK, INK2, RED, MUTE, PAPER = "2B2B2B", "5A5A5A", "C8102E", "C8C5BE", "FAF8F3"
F_SUB = ImageFont.truetype(os.path.join(FD, "BarlowCondensed-Bold.ttf"), 76); ASC = F_SUB.getmetrics()[0]

SH = {s["shot"]: s for s in json.load(open(os.path.join(HERE, "shots.json")))["shots"]}
TOTAL = json.load(open(os.path.join(HERE, "shots.json")))["total_frames"]
WORDS = json.load(open(os.path.join(HERE, "diktor_words.json")))
def span(k): s = SH[k]; return s["f_in"], s["f_in"] + s["frames"]
def anc(k, key):
    a = json.load(open(os.path.join(AD, k + "_anchors.json")))[key]; f0, f1 = span(k)
    return [a[min(i, len(a) - 1)] for i in range(f1 - f0)]

DISPLAY = {"yigirma": "20", "Yuz": "100", "sakson": "180", "o'n": "10", "ikki": "2", "sakkiz": "8", "olti": "6"}  # aytilgan son -> raqam (so'z soni o'zgarmaydi)
KEYW = {"yoriladi?", "paq!", "bosimli", "qozon.", "20", "suv", "qobiq", "100", "180", "10", "yoriladi.", "kraxmal", "2", "8",
        "oyoq", "bug'", "Klapeyron-Klauzius", "qonuni:", "bosimi", "yorilmaydi?"}

# ---- subtitr bo'laklari: gap oxiri, vergul/ikki nuqta/tire yoki 6 so'z ----
chunks, cur = [], []
for i, (t, s, e) in enumerate(WORDS):
    cur.append(i)
    end_sent = t.endswith((".", "?", "!"))
    soft = t.endswith((",", ":")) or t == "—"
    if end_sent or (soft and len(cur) >= 3) or len(cur) >= 6:
        if t == "—" and len(cur) < 6: continue
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
# "bir yuz sakson" -> "180": "bir" va "yuz" so'zlari bo'sh ko'rsatiladi (so'z soni o'zgarmaydi)
for i in range(len(WORDS) - 2):
    if WORDS[i][0] == "bir" and WORDS[i + 1][0] == "yuz" and WORDS[i + 2][0] == "sakson":
        WORDS[i][0] = "\u200b"; WORDS[i + 1][0] = "\u200b"
subs = []
for ci, ch in enumerate(chunks):
    f_show = round(WORDS[ch[0]][1] * FPS) - 2
    f_hide = round(WORDS[chunks[ci + 1][0]][1] * FPS) - 2 if ci + 1 < len(chunks) else TOTAL - 45
    words = [DISPLAY.get(WORDS[i][0].rstrip(".,"), WORDS[i][0]) + (WORDS[i][0][-1] if WORDS[i][0][-1:] in ".," and WORDS[i][0].rstrip(".,") in DISPLAY else "") for i in ch]
    lines, line, wl = [], [], 0
    for j, w in enumerate(words):
        ww = F_SUB.getlength(w + " ") if w != "\u200b" else 0.0
        if wl + ww > W - 2 * SAFE_S - 20 and line: lines.append(line); line, wl = [], 0
        line.append((j, w, ww)); wl += ww
    lines.append(line); y = SAFE_T + 20
    for ln in lines:
        tot = sum(x[2] for x in ln) - F_SUB.getlength(" "); x = (W - tot) / 2
        for j, w, ww in ln:
            gi = ch[j]; f_on = max(f_show, round(WORDS[gi][1] * FPS))
            f_off = round(WORDS[gi + 1][1] * FPS) if j + 1 < len(ch) else f_hide
            subs.append(dict(text=w, x=round(x, 1), y=y, base=y + ASC, f_show=max(0, f_show), f_on=f_on, f_off=max(f_on + 1, f_off),
                             f_hide=f_hide, key=w in KEYW or w.rstrip(".,?:") in KEYW, w=round(F_SUB.getlength(w), 1)))
            x += ww
        y += 92

# ---- yorliqlar: (kadr, anchor, raqam, matn, label nuqtasi, kechikish kadr, rang) ----
LABELS = [
    ("S4", "k", "01", "makkajo'xori doni", (300, 560), 6, INK),
    ("S5b", "water", "01", "suv · ~20 mg", (820, 560), 10, RED),
    ("S6", "hull", "02", "qattiq qobiq · ~0,16 mm", (560, 560), 10, RED),
    ("S7", "k", "01", "don", (260, 600), 4, INK),
    ("S8a", "water", "01", "suv qaynaydi", (820, 560), 6, RED),
    ("S8b", "p", "↗", "bug' bosimi", (800, 1160), 8, RED),
    ("S10", "g1", "01", "havo · 1 bar", (230, 560), 4, INK),
    ("S10", "g10", "02", "don ichi · ~10 bar", (860, 560), 18, RED),
    ("S11", "c", "01", "yoriq", (800, 1180), 8, RED),
    ("S13", "k", "01", "don · R ≈ 3,1 mm", (230, 520), 4, INK),
    ("S13", "fl", "02", "popkorn · R ≈ 6,5 mm", (850, 680), 12, RED),
    ("S14a", "k", "01", "don: zich", (300, 1160), 4, INK),
    ("S14a", "fl", "02", "ko'pik: 8× siyrak", (840, 1060), 12, RED),
    ("S17", "leg", "01", "kraxmal «oyog'i»", (820, 1180), 6, RED),
    ("S18", "leg", "02", "tovaga bosiladi", (820, 1180), 6, RED),
    ("S19", "top", "↑", "~1 sm", (840, 600), 10, RED),
    ("S25b", "k", "?", "yorilmagan don", (780, 560), 6, RED),
]
labels = []
for k, key, num, text_, (lx, ly), d0, col in LABELS:
    f0, f1 = span(k)
    labels.append(dict(shot=k, num=num, text=text_, lx=lx, ly=ly, f0=f0 + d0, f1=f1, col=col, track=anc(k, key), t0=f0))

counters, texts, waves = [], [], []
def counter(k, d0, pos, size, col, v0, v1, dec, suffix, dur=24):
    f0, f1 = span(k); counters.append(dict(pos=pos, size=size, col=col, v0=v0, v1=v1, dec=dec, suffix=suffix, c0=f0 + d0, c1=f0 + d0 + dur, f0=f0 + d0, f1=f1))
def text(k, d0, s, font, size, col, pos, just="C", d1=None, typed=False, box=None):
    f0, f1 = span(k); texts.append(dict(text=s, font=font, size=size, col=col, pos=pos, just=just, f0=f0 + d0, f1=f1 if d1 is None else f0 + d1, typed=typed, box=box))
def wave(k, d0, pts, col, n=12, width=4, d1=None):
    f0, f1 = span(k); waves.append(dict(pts=pts, col=col, f0=f0 + d0, f1=f1 if d1 is None else f0 + d1, n=n, w=width))

# harorat va bosim hisoblagichlari
counter("S7", 2, [540, 1120], 120, INK, 20, 100, 0, " °C", 28)
counter("S9a", 2, [330, 1120], 150, RED, 100, 180, 0, "°C", 30)
counter("S9b", 2, [540, 640], 150, RED, 1, 10, 0, " bar", 30); text("S9b", 6, "DON ICHIDAGI BOSIM", "S", 46, INK, [540, 700])
text("S10", 30, "10× ko'p", "B", 80, RED, [540, 1200], box=RED)
text("S13", 30, "2× katta", "B", 80, RED, [540, 1160], box=RED)
for k, ms in (("S17", "6,9 ms"), ("S18", "13,8 ms"), ("S19", "20,7 ms")):
    text(k, 2, ms, "M", 88, RED, [540, 620]); text(k, 2, "yorilgandan keyin", "I", 32, INK2, [540, 670])
text("S2", 4, "oppoq, yumshoq popkorn", "S", 50, INK, [540, 1180], box=INK)
text("S21b", 10, "kichkina bosimli qozon", "B", 70, RED, [540, 1180], box=RED)
# Klapeyron–Klauzius: to'yingan suv bug'i bosimi p(T) = 1,013·exp(L/R·(1/373,15 − 1/T)), L = 40,65 kJ/mol — hisob
import math as _m
def p_bar(Tc): return 1.01325 * _m.exp(40650.0 / 8.314 * (1 / 373.15 - 1 / (Tc + 273.15)))
text("SLAW", 4, "KLAPEYRON–KLAUZIUS QONUNI", "B", 72, RED, [540, 600], box=RED)
text("SLAW", 16, "harorat ↑  →  bug' bosimi keskin ↑", "S", 46, INK, [540, 680])
X0, X1, Y0, Y1 = 170, 910, 840, 540   # grafik: T 100..180 °C (x), p 0..11 bar (y)
curve = [[X0 + (X1 - X0) * i / 80, Y0 - (Y0 - Y1) * p_bar(100 + 80 * i / 80) / 11.0] for i in range(81)]
axes = [[X0, Y1 - 20], [X0, Y0], [X1 + 20, Y0]]
wave("SLAW2", 2, axes, INK, n=6, width=3); wave("SLAW2", 6, curve, RED, n=40, width=6)
text("SLAW2", 6, "100 °C · 1 bar", "M", 32, INK, [X0 + 30, Y0 - 50], just="L")
text("SLAW2", 30, "180 °C · ~%d bar" % round(p_bar(180)), "M", 32, RED, [X1, Y1 - 40], just="R")
text("SLAW2", 2, "p (bar)", "I", 28, INK2, [X0 - 10, Y1 - 50], just="L")
text("S25b", 8, "?", "B", 220, RED, [540, 760])
text("S26", 12, "NEGA SHUNDAY?", "B", 120, INK, [540, 1520])
text("S26", 18, "Javobingizni izohda yozing", "S", 48, RED, [540, 1590])
SRC = "Manba: Virot & Ponomarenko 2015, J. R. Soc. Interface"
SOURCES = {k: SRC for k in ("S5", "S5b", "S6", "S9a", "S9b", "S10", "S13", "S14a", "S17", "S18", "S19", "S21b")}
SOURCES.update({"S1": "sekinlashtirilgan", "S1b": "sekinlashtirilgan", "S12a": "sekinlashtirilgan", "SDROP": "sekinlashtirilgan",
                "S10": SRC + " · 1 bar ≈ havo bosimi", "S5": SRC + " · sxema",
                "SLAW": "Clausius–Clapeyron relation · " + SRC.replace("Manba: ", ""),
                "SLAW2": "Hisob: p = 1,013·e^(L/R·(1/373 − 1/T)), L = 40,65 kJ/mol"})
for k, s in SOURCES.items(): text(k, 0, s, "I", 26, INK2, [W - SAFE_S, SAFE_B + 50], just="R")

spec = dict(W=W, H=H, FPS=FPS, TOTAL=TOTAL, shots=[dict(k=k, f0=span(k)[0], f1=span(k)[1]) for k in SH], subs=subs, labels=labels,
            counters=counters, texts=texts, waves=waves, colors=dict(INK=INK, INK2=INK2, RED=RED, MUTE=MUTE, PAPER=PAPER), ASC=ASC)
json.dump(spec, open(OUT, "w"), ensure_ascii=False)
print("spec", OUT, "subs", len(subs), "chunks", len(chunks), "labels", len(labels), "counters", len(counters), "texts", len(texts), "waves", len(waves))
for ch in chunks: print(round(WORDS[ch[0]][1], 2), " ".join(WORDS[i][0] for i in ch))
