"""NS v4 grafika qatlami spetsifikatsiyasi (bitta manba): subtitr (so'zma-so'z, diktor vaqti), yorliqlar, hisoblagichlar,
formula, manba izohlari, logo/CTA. build_ae4.py (After Effects, yakuniy) va draft_v4.py (PIL qoralama) shu JSON'dan chizadi.
python3 spec_v4.py ANCHOR_DIR OUT_JSON
Raqamlar manbasi script_v4.md da (USGS, HyperPhysics, OpenStax, Lumen/OpenStax).
"""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
AD = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ns8/a"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "overlay_v4.json")
FD = os.environ.get("NS_FONTS", "/tmp/ns/fonts")
W, H, FPS = 1080, 1920, 30
SAFE_T, SAFE_B, SAFE_S = 270, 1920 - 672, 65
INK, INK2, RED, MUTE, PAPER = "2B2B2B", "5A5A5A", "C8102E", "C8C5BE", "FAF8F3"
F_SUB = ImageFont.truetype(os.path.join(FD, "BarlowCondensed-Bold.ttf"), 76); ASC = F_SUB.getmetrics()[0]

SH = {s["shot"]: s for s in json.load(open(os.path.join(HERE, "shots_v4.json")))["shots"]}
TOTAL = json.load(open(os.path.join(HERE, "shots_v4.json")))["total_frames"]
WORDS = json.load(open(os.path.join(HERE, "diktor_words_v4.json")))
def span(k): s = SH[k]; return s["f_in"], s["f_in"] + s["frames"]
def anc(k, key):
    a = json.load(open(os.path.join(AD, k + "_anchors.json")))[key]; f0, f1 = span(k)
    return [a[min(i, len(a) - 1)] for i in range(f1 - f0)]

DISPLAY = {"to'qson": "90", "to'qqiz": "9"}  # aytilgan son -> raqam (so'z soni o'zgarmaydi)
KEYW = {"cho'kmaydi?", "qattiq", "90", "molekulalardan", "tartibsiz", "zich", "olti", "burchakli", "bo'sh", "kamroq", "9",
        "yengilroq", "Arximed", "qonuni", "siqib", "chiqargan", "suzadi.", "og'ir", "izohda"}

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
subs = []
for ci, ch in enumerate(chunks):
    f_show = round(WORDS[ch[0]][1] * FPS) - 2
    f_hide = round(WORDS[chunks[ci + 1][0]][1] * FPS) - 2 if ci + 1 < len(chunks) else TOTAL - 45
    words = [DISPLAY.get(WORDS[i][0], WORDS[i][0]) for i in ch]
    lines, line, wl = [], [], 0
    for j, w in enumerate(words):
        ww = F_SUB.getlength(w + " ")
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
    ("S2", "stone", "01", "tosh — cho'kadi", (760, 1120), 22, INK),
    ("S3", "cube", "01", "muz — qattiq jism", (300, 560), 6, INK),
    ("S4", "cube", "02", "muz — suzadi", (780, 560), 6, RED),
    ("S6", "wl", "01", "suv sathi", (860, 600), 8, RED),
    ("S9", "O", "O", "kislorod", (260, 1380), 8, RED),
    ("S9", "H1", "H", "vodorod", (850, 600), 16, INK),
    ("S9", "H2", "H", "vodorod", (230, 600), 22, INK),
    ("S11", "c", "01", "zich: oraliq kichik", (760, 560), 10, RED),
    ("S13b", "ring", "01", "olti burchakli halqa", (620, 560), 10, RED),
    ("S14", "chan", "02", "bo'sh joy (kanal)", (760, 560), 8, RED),
    ("S15a", "liq", "01", "SUV · 46 ta", (150, 545), 4, INK),
    ("S15a", "ice", "02", "MUZ · 42 ta", (930, 545), 12, RED),
    ("S16a", "water", "01", "SUV", (900, 600), 4, INK),
    ("S16a", "ice", "02", "MUZ", (180, 600), 8, RED),
    ("S18a", "vol", "01", "siqib chiqarilgan hajm", (720, 1120), 14, RED),
    ("S18b", "ghost", "02", "shu suvning og'irligi", (760, 1120), 26, RED),
    ("S19a", "Fb", "↑", "suzish kuchi", (820, 560), 14, RED),
    ("S19a", "Fw", "↓", "og'irlik", (830, 1150), 8, INK),
    ("S19c", "above", "01", "≈ 8,3% ustida", (820, 560), 6, INK),
    ("S19c", "below", "02", "≈ 91,7% ostida", (830, 1150), 12, RED),
]
labels = []
for k, key, num, text, (lx, ly), d0, col in LABELS:
    f0, f1 = span(k)
    labels.append(dict(shot=k, num=num, text=text, lx=lx, ly=ly, f0=f0 + d0, f1=f1, col=col, track=anc(k, key), t0=f0))

counters, texts = [], []
def counter(k, d0, pos, size, col, v0, v1, dec, suffix, dur=24):
    f0, f1 = span(k); counters.append(dict(pos=pos, size=size, col=col, v0=v0, v1=v1, dec=dec, suffix=suffix, c0=f0 + d0, c1=f0 + d0 + dur, f0=f0 + d0, f1=f1))
def text(k, d0, s, font, size, col, pos, just="C", d1=None, typed=False, box=None):
    f0, f1 = span(k); texts.append(dict(text=s, font=font, size=size, col=col, pos=pos, just=just, f0=f0 + d0, f1=f1 if d1 is None else f0 + d1, typed=typed, box=box))

counter("S7", 4, [540, 1060], 150, RED, 0, 90, 0, "%", 26); text("S7", 10, "SUV OSTIDA", "S", 46, INK, [540, 1120])
counter("S6", 6, [270, 700], 96, INK, 0, 10, 0, "%", 20); text("S6", 10, "suv ustida", "S", 40, INK2, [270, 750])
for side, val, x, col in (("SUV · 1 sm³", 0.9998, 260, INK), ("MUZ · 1 sm³", 0.9168, 820, RED)):
    text("S16b", 4, side, "S", 44, col, [x, 600]); counter("S16b", 4, [x, 672], 64, col, 0, val, 4, " g", 22)
text("S16b", 34, "≈ 9% yengil", "B", 70, RED, [540, 1180], box=RED)
text("S17", 4, "ARXIMED QONUNI", "B", 64, RED, [540, 1090])
text("S17", 12, "F = ρ · g · V", "M", 72, INK, [540, 1170], typed=True)
text("S17", 30, "ρ — suv zichligi · V — botgan qism hajmi", "I", 30, INK2, [540, 1222])
text("S18b", 40, "F = siqib chiqarilgan suv og'irligi", "S", 44, INK, [540, 1180], box=INK)
text("S19b", 20, "muz suzadi", "B", 72, RED, [540, 1160], box=RED)
text("S20b", 6, "?", "B", 260, RED, [540, 760])
text("S20b", 12, "Agar muz og'ir bo'lsa...", "S", 46, INK, [540, 1170])
text("S21", 12, "NEGA SHUNDAY?", "B", 120, INK, [540, 1520])
text("S21", 18, "Javobingizni izohda yozing", "S", 48, RED, [540, 1590])
SOURCES = {"S5": "Manba: USGS", "S6": "Manba: USGS (~90% suv ostida)", "S7": "Manba: USGS",
           "S13a": "Manba: HyperPhysics — ochiq olti burchakli panjara", "S13b": "Muz Ih modeli", "S14": "Manba: HyperPhysics",
           "S15a": "Sxema. Hisob: 0,9998 ÷ 0,9168 ≈ 1,09", "S15b": "Sxema. Hisob: 0,9998 ÷ 0,9168 ≈ 1,09",
           "S16b": "Manba: Lumen/OpenStax (0 °C); USGS (~9%)", "S17": "Manba: OpenStax College Physics 11.7",
           "S18a": "Hisob: 0,9168 ÷ 0,9998 ≈ 0,917", "S18b": "Manba: OpenStax 11.7", "S19c": "Hisob: 0,9168 ÷ 0,9998 ≈ 0,917",
           "S1": "≈3× sekinlashtirilgan", "S2": "4× sekinlashtirilgan"}
for k, s in SOURCES.items(): text(k, 0, s, "I", 26, INK2, [W - SAFE_S, SAFE_B + 50], just="R")

spec = dict(W=W, H=H, FPS=FPS, TOTAL=TOTAL, shots=[dict(k=k, f0=span(k)[0], f1=span(k)[1]) for k in SH], subs=subs, labels=labels,
            counters=counters, texts=texts, colors=dict(INK=INK, INK2=INK2, RED=RED, MUTE=MUTE, PAPER=PAPER), ASC=ASC)
json.dump(spec, open(OUT, "w"), ensure_ascii=False)
print("spec", OUT, "subs", len(subs), "chunks", len(chunks), "labels", len(labels), "counters", len(counters), "texts", len(texts))
for ch in chunks: print(round(WORDS[ch[0]][1], 2), " ".join(DISPLAY.get(WORDS[i][0], WORDS[i][0]) for i in ch))
