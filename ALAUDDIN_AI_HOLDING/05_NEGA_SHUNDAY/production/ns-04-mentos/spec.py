"""NS 04 Mentos grafika qatlami spetsifikatsiyasi (bitta manba): subtitr (so'zma-so'z, diktor vaqti), yorliqlar, hisoblagichlar,
formula, manba izohlari, logo/CTA. build_ae.py (After Effects, yakuniy) va draft.py (PIL qoralama) shu JSON'dan chizadi.
python3 spec_v4.py ANCHOR_DIR OUT_JSON
Raqamlar manbasi: Coffey, Am. J. Phys. 76, 551 (2008) — ssenariy-v1.md.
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

KEYW = {"Mentos", "colani", "chiqaradi?", "kimyoviy", "emas.", "karbonat", "angidrid", "bosim", "«urug'»", "g'adir-budur",
        "chuqurchalar.", "0,7", "kilogrammdan", "Genri", "qonuni:", "bosimga", "sovuqdami", "iliqda?", "ozod"}

# aytilgan son -> raqam (so'z soni o'zgarmaydi; ortiqcha so'z bo'sh ko'rsatiladi)
ZW = "\u200b"
for i in range(len(WORDS) - 2):
    if WORDS[i][0] == "nol" and WORDS[i + 1][0] == "butun" and WORDS[i + 2][0] == "yetti":
        WORDS[i][0] = ZW; WORDS[i + 1][0] = ZW; WORDS[i + 2][0] = "0,7"
    if WORDS[i][0] == "ikki" and WORDS[i + 1][0] == "litrlik": WORDS[i][0] = "2"
    if WORDS[i][0] == "bir" and WORDS[i + 1][0] == "kilogrammdan": WORDS[i][0] = "1"
# ---- subtitr bo'laklari: gap oxiri, vergul/ikki nuqta/tire yoki 6 so'z (bo'sh so'z hisoblanmaydi, gap oxirida 1 so'z qolmaydi) ----
chunks, cur = [], []
def nvis(c): return sum(1 for i in c if WORDS[i][0] != ZW)
for i, (t, s, e) in enumerate(WORDS):
    cur.append(i)
    end_sent = t.endswith((".", "?", "!"))
    soft = t.endswith((",", ":")) or t == "—"
    nxt_end = i + 1 < len(WORDS) and WORDS[i + 1][0].endswith((".", "?", "!")) and not WORDS[i + 1][0][0].isupper()
    if end_sent or (soft and nvis(cur) >= 3) or (nvis(cur) >= 6 and not nxt_end):
        if t == "—" and nvis(cur) < 6: continue
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
subs = []
for ci, ch in enumerate(chunks):
    f_show = round(WORDS[ch[0]][1] * FPS) - 2
    f_hide = round(WORDS[chunks[ci + 1][0]][1] * FPS) - 2 if ci + 1 < len(chunks) else TOTAL - 45
    words = [WORDS[i][0] for i in ch]
    lines, line, wl = [], [], 0
    for j, w in enumerate(words):
        ww = F_SUB.getlength(w + " ") if w != ZW else 0.0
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

# ---- yorliqlar: (kadr, anchor, raqam, matn, label nuqtasi, kechikish kadr, rang) — label nuqtasi obyektdan tashqarida ----
LABELS = [
    ("M8a", "mol", "01", "erigan CO\u2082", (200, 600), 6, RED),
    ("M8a", "press", "02", "bosim yuqori", (900, 600), 14, INK),
    ("M9", "press", "↓", "bosim tushadi", (900, 640), 12, RED),
    ("M9", "cap", "01", "qopqoq ochildi", (200, 600), 4, INK),
    ("M11", "seed", "?", "pufakcha «urug'»i", (540, 1180), 10, RED),
    ("M12", "mentos", "01", "silliq ko'rinadi", (300, 1150), 6, INK),
    ("M14", "pit", "01", "chuqurcha", (300, 600), 6, RED),
    ("M15", "pit", "02", "pufakcha tug'iladi", (300, 600), 6, RED),
    ("M20", "mentos", "01", "Mentos yuzasi", (300, 600), 6, INK),
]
labels = []
for k, key, num, text_, (lx, ly), d0, col in LABELS:
    f0, f1 = span(k); tr = anc(k, key)
    if not all(-200 < p[0] < W + 200 and -200 < p[1] < H + 200 for p in tr): print("ANCHOR TASHQARIDA", k, key, tr[0]); continue
    labels.append(dict(shot=k, num=num, text=text_, lx=lx, ly=ly, f0=f0 + d0, f1=f1, col=col, track=tr, t0=f0))

counters, texts, waves = [], [], []
def counter(k, d0, pos, size, col, v0, v1, dec, suffix, dur=24):
    f0, f1 = span(k); counters.append(dict(pos=pos, size=size, col=col, v0=v0, v1=v1, dec=dec, suffix=suffix, c0=f0 + d0, c1=f0 + d0 + dur, f0=f0 + d0, f1=f1))
def text(k, d0, s, font, size, col, pos, just="C", d1=None, typed=False, box=None, plate=True):
    f0, f1 = span(k); texts.append(dict(text=s, font=font, size=size, col=col, pos=pos, just=just, f0=f0 + d0, f1=f1 if d1 is None else f0 + d1, typed=typed, box=box, plate=plate))
def wave(k, d0, pts, col, n=12, width=4, d1=None):
    f0, f1 = span(k); waves.append(dict(pts=pts, col=col, f0=f0 + d0, f1=f1 if d1 is None else f0 + d1, n=n, w=width))

# 0,7 s tushish taymeri: ikki kadr bo'ylab (sekin harakat x6,1 — real vaqt hisoblanadi)
SLOW = 6.1
a0, a1 = span("M16a"); b0, b1 = span("M16b")
tA = (a1 - a0) / FPS / SLOW; tB = tA + (b1 - b0) / FPS / SLOW
counter("M16a", 0, [190, 900], 110, RED, 0.0, round(tA, 2), 2, " s", a1 - a0)
counter("M16b", 0, [190, 900], 110, RED, round(tA, 2), round(min(tB, 0.7), 2), 2, " s", b1 - b0)
text("M16a", 0, "real vaqt", "I", 30, INK2, [190, 960]); text("M16b", 0, "real vaqt", "I", 30, INK2, [190, 960])
text("M17b", 4, "0,7 s — idish tagida", "B", 64, RED, [540, 1170], box=RED)
text("M7", 6, "KIMYOVIY REAKSIYA?", "B", 72, RED, [540, 600], box=RED)
text("M10", 6, "gaz chiqishga intiladi", "S", 44, INK, [540, 1180])
text("M13", 6, "MIKROSKOP OSTIDA", "B", 64, RED, [540, 580], box=RED)
counter("M19", 6, [540, 600], 110, RED, 0.0, 1.28, 2, " kg", 40); text("M19", 6, "OTILIB CHIQQAN ICHIMLIK", "S", 40, INK, [540, 660])
text("M19", 46, "2 l cola + 30 g Mentos · 6–47 °C da 1,28–1,45 kg", "I", 28, INK2, [540, 700])
text("M21", 6, "Mentos gaz YARATMAYDI — gazni OZOD qiladi", "B", 46, RED, [540, 1180], box=RED)
text("M22", 6, "yopiq: bosim yuqori", "S", 40, INK, [270, 1190]); text("M22", 14, "ochiq: bosim past", "S", 40, RED, [810, 1190])
# Genri qonuni: P = K·c (c — erigan gaz miqdori, P — gaz bosimi). Grafik tepada, obyektlar pastda (M23 kamerasi)
text("M23", 2, "GENRI QONUNI", "B", 64, RED, [540, 520], box=RED)
text("M23", 10, "P = K · c", "M", 60, INK, [540, 600])
GX0, GX1, GY0, GY1 = 300, 780, 790, 650
wave("M23", 14, [[GX0, GY1 - 10], [GX0, GY0], [GX1 + 10, GY0]], INK, n=6, width=3)
wave("M23", 18, [[GX0, GY0], [GX1, GY1]], RED, n=20, width=6)
text("M23", 18, "bosim P", "I", 28, INK2, [GX1 + 10, GY0 + 30], just="R"); text("M23", 18, "erigan gaz c", "I", 28, INK2, [GX0 - 10, GY1 - 20], just="L")
text("M25", 8, "6 °C", "B", 60, INK, [160, 700]); text("M25", 14, "47 °C", "B", 60, RED, [920, 700])
text("M25b", 6, "?", "B", 200, RED, [540, 760], plate=False)
text("M26", 12, "NEGA SHUNDAY?", "B", 120, INK, [540, 1520], plate=False)
text("M26", 18, "Javobingizni izohda yozing", "S", 48, RED, [540, 1590], plate=False)
SRC = "Manba: Coffey 2008, Am. J. Phys. 76, 551"
SOURCES = {k: SRC for k in ("M8a", "M8b", "M9", "M10", "M11", "M18", "M19", "M20", "M21", "M22", "M23", "M25", "M25b")}
SOURCES.update({k: "sekinlashtirilgan" for k in ("M1", "M4", "M6", "M7", "M24")})
SOURCES.update({"M16a": SRC + " · sekinlashtirilgan", "M16b": SRC + " · sekinlashtirilgan", "M17a": SRC, "M17b": SRC,
                "M13": "sxema · Mint Mentos g'adir-budurligi ≈ 442 nm (AFM) · Coffey 2008",
                "M14": "sxema · " + SRC, "M15": "sxema · " + SRC, "M8a": SRC + " · sxema", "M8b": SRC + " · sxema"})
for k, s_ in SOURCES.items(): text(k, 0, s_, "I", 26, INK2, [W - SAFE_S, SAFE_B + 50], just="R")
spec = dict(W=W, H=H, FPS=FPS, TOTAL=TOTAL, shots=[dict(k=k, f0=span(k)[0], f1=span(k)[1]) for k in SH], subs=subs, labels=labels,
            counters=counters, texts=texts, waves=waves, colors=dict(INK=INK, INK2=INK2, RED=RED, MUTE=MUTE, PAPER=PAPER), ASC=ASC)
json.dump(spec, open(OUT, "w"), ensure_ascii=False)
print("spec", OUT, "subs", len(subs), "chunks", len(chunks), "labels", len(labels), "counters", len(counters), "texts", len(texts), "waves", len(waves))
for ch in chunks: print(round(WORDS[ch[0]][1], 2), " ".join(WORDS[i][0] for i in ch))
