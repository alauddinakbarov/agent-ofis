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
KEYW = {"portlaydi.", "bosimli", "qozon.", "20", "suv", "qobiq", "100", "180", "10", "yoriladi.", "kraxmal", "2", "8",
        "raketa", "oyoq", "bug'", "6", "millisekund", "bosimi", "yorilmaydi?"}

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
    ("S5", "water", "01", "suv · ~20 mg", (820, 560), 14, RED),
    ("S6", "hull", "02", "qattiq qobiq · ~0,16 mm", (560, 560), 10, RED),
    ("S7", "k", "01", "don", (260, 600), 4, INK),
    ("S8a", "water", "01", "suv qaynaydi", (820, 560), 6, RED),
    ("S8b", "p", "↗", "bug' bosimi", (800, 1160), 8, RED),
    ("S10", "g1", "01", "havo · 1 bar", (230, 560), 4, INK),
    ("S10", "g10", "02", "don ichi · ~10 bar", (860, 560), 18, RED),
    ("S11", "c", "01", "yoriq", (800, 1180), 8, RED),
    ("S13", "k", "01", "don · R ≈ 3,1 mm", (250, 600), 4, INK),
    ("S13", "fl", "02", "popkorn · R ≈ 6,5 mm", (830, 600), 12, RED),
    ("S14a", "k", "01", "don: zich", (300, 1160), 4, INK),
    ("S14a", "fl", "02", "ko'pik: 8× siyrak", (820, 1160), 12, RED),
    ("S14b", "k", "01", "don · ~172 mg", (280, 1160), 4, INK),
    ("S14b", "fl", "02", "popkorn · ~165 mg", (800, 1160), 10, RED),
    ("S16", "fl", "01", "bug' chiqadi", (800, 600), 6, INK),
    ("S17", "leg", "01", "kraxmal «oyog'i»", (820, 1180), 6, RED),
    ("S18", "leg", "02", "tovaga bosiladi", (820, 1180), 6, RED),
    ("S19", "top", "↑", "~1 sm", (840, 600), 10, RED),
    ("S20", "c", "01", "yoriq", (820, 600), 6, INK),
    ("S22", "c", "01", "yoriq", (240, 600), 2, INK),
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
counter("S9a", 2, [540, 1120], 150, RED, 100, 180, 0, " °C", 30)
counter("S9b", 2, [540, 640], 150, RED, 1, 10, 0, " bar", 30); text("S9b", 6, "DON ICHIDAGI BOSIM", "S", 46, INK, [540, 700])
text("S10", 30, "10× ko'p", "B", 80, RED, [540, 1200], box=RED)
text("S13", 30, "2× katta", "B", 80, RED, [540, 1160], box=RED)
text("S14b", 26, "massa deyarli bir xil", "S", 50, INK, [540, 600], box=INK)
text("S15", 4, "?", "B", 260, RED, [540, 720])
text("S16", 20, "✕  raketa effekti yo'q", "B", 64, RED, [540, 1180], box=RED)
for k, ms in (("S17", "6,9 ms"), ("S18", "13,8 ms"), ("S19", "20,7 ms")):
    text(k, 2, ms, "M", 88, RED, [540, 620]); text(k, 2, "yorilgandan keyin", "I", 32, INK2, [540, 670])
# ovoz to'lqini (sxema): S20 tekis (yoriq ovozsiz), S21 bug' chiqqanda «pop», S22 vaqt chizig'i
import math as _m
X0, X1, YB = 140, 940, 1150
flat = [[X0 + (X1 - X0) * i / 60, YB + 3 * _m.sin(i * 1.7)] for i in range(61)]
wave("S20", 8, flat, INK2, n=20); text("S20", 10, "ovoz yo'q", "S", 44, INK2, [540, 1230])
def popwave(xs):
    pts = []
    for i in range(121):
        x = X0 + (X1 - X0) * i / 120; t = (x - xs) / 60.0
        a = 0 if x < xs else 130 * _m.exp(-max(t, 0) * 1.1) * abs(_m.sin(i * 1.9))
        pts.append([x, YB - a * (1 if i % 2 else -1)])
    return pts
wave("S21a", 4, flat, INK2, n=10); wave("S21b", 2, popwave(440), RED, n=24); text("S21b", 20, "«pop»", "B", 72, RED, [690, 960])
wave("S22", 2, popwave(620), RED, n=30)
text("S22", 2, "0 ms · yoriq", "M", 34, INK, [260, 1260], just="C"); text("S22", 30, "6 ms · «pop»", "M", 34, RED, [640, 1260], just="C")
text("S25b", 8, "?", "B", 220, RED, [540, 760])
text("S26", 12, "NEGA SHUNDAY?", "B", 120, INK, [540, 1520])
text("S26", 18, "Javobingizni izohda yozing", "S", 48, RED, [540, 1590])
SRC = "Manba: Virot & Ponomarenko 2015, J. R. Soc. Interface"
SOURCES = {k: SRC for k in ("S5", "S6", "S9a", "S9b", "S10", "S13", "S14a", "S14b", "S16", "S17", "S18", "S19", "S21b", "S22")}
SOURCES.update({"S1": "sekinlashtirilgan", "S2": "sekinlashtirilgan", "S12a": "sekinlashtirilgan", "S10": SRC + " · 1 bar ≈ havo bosimi",
                "S14b": "Hisob: Table 1 (172 ± 30 mg / 165 ± 26 mg) · " + SRC.replace("Manba: ", ""),
                "S21b": "Olimlar taxmini (hypothesis) · " + SRC.replace("Manba: ", ""), "S5": SRC + " · sxema"})
for k, s in SOURCES.items(): text(k, 0, s, "I", 26, INK2, [W - SAFE_S, SAFE_B + 50], just="R")

spec = dict(W=W, H=H, FPS=FPS, TOTAL=TOTAL, shots=[dict(k=k, f0=span(k)[0], f1=span(k)[1]) for k in SH], subs=subs, labels=labels,
            counters=counters, texts=texts, waves=waves, colors=dict(INK=INK, INK2=INK2, RED=RED, MUTE=MUTE, PAPER=PAPER), ASC=ASC)
json.dump(spec, open(OUT, "w"), ensure_ascii=False)
print("spec", OUT, "subs", len(subs), "chunks", len(chunks), "labels", len(labels), "counters", len(counters), "texts", len(texts), "waves", len(waves))
for ch in chunks: print(round(WORDS[ch[0]][1], 2), " ".join(WORDS[i][0] for i in ch))
