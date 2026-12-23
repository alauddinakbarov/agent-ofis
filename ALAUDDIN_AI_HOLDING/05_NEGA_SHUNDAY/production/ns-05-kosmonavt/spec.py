"""NS 05 Kosmonavt grafika qatlami spetsifikatsiyasi (bitta manba): subtitr (so'zma-so'z, diktor vaqti), yorliqlar, hisoblagichlar,
formula, manba izohlari, logo/CTA. build_ae.py (After Effects, yakuniy) va draft.py (PIL qoralama) shu JSON'dan chizadi.
python3 spec_v4.py ANCHOR_DIR OUT_JSON
Raqamlar manbasi: NASA «What is your space height?»; Chang va b., Spine 41(24):1917 (2016) — ssenariy-v1.md.
"""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
AD = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ns5a"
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

KEYW = {"kosmonavtning", "uzayadi?", "171", "174,4", "og'irlik", "kuchi", "disklar,", "egilgan.", "1–2", "erkin", "tushadi", "4–6",
        "tomografiyada", "kattalashmagan.", "Nyutonning", "qonuni:", "Oyda", "o'zgaradimi?"}

# aytilgan son -> raqam (so'z soni o'zgarmaydi; ortiqcha so'z bo'sh ko'rsatiladi)
ZW = "\u200b"
T = [w[0] for w in WORDS]
for i in range(len(WORDS)):
    if T[i:i + 4] == ["yuz", "yetmish", "bir", "santimetr"]:
        WORDS[i][0] = ZW; WORDS[i + 1][0] = ZW; WORDS[i + 2][0] = "171"; WORDS[i + 3][0] = "sm"
    if T[i:i + 7] == ["yuz", "yetmish", "to'rt", "butun", "o'ndan", "to'rt", "santimetrga"]:
        for j in range(5): WORDS[i + j][0] = ZW
        WORDS[i + 5][0] = "174,4"; WORDS[i + 6][0] = "sm ga"
    if T[i] == "bir-ikki": WORDS[i][0] = "1–2"
    if T[i] == "santimetrga" and i > 0 and T[i - 1] == "bir-ikki": WORDS[i][0] = "sm ga"
    if T[i] == "to'rt-olti": WORDS[i][0] = "4–6"; WORDS[i + 1][0] = "sm gacha"
# ---- subtitr bo'laklari: gap oxiri, vergul/ikki nuqta/tire yoki 6 so'z (bo'sh so'z hisoblanmaydi, gap oxirida 1 so'z qolmaydi) ----
chunks, cur = [], []
def nvis(c): return sum(1 for i in c if WORDS[i][0] != ZW)
for i, (t, s, e) in enumerate(WORDS):
    cur.append(i)
    end_sent = t.endswith((".", "?", "!"))
    soft = t.endswith((",", ":")) or t == "—"
    nxt_end = i + 1 < len(WORDS) and WORDS[i + 1][0].endswith((".", "?", "!")) and not WORDS[i + 1][0][0].isupper()
    if t == "tomoni:": chunks.append(cur); cur = []; continue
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

LABELS = [
    ("K6", "disc", "", "disk", (220, 1180), 10, RED),
    ("K7", "disc", "", "disk", (250, 850), 2, RED),
    ("K7", "sp_low", "", "umurtqa", (250, 1010), 8, INK),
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


# Keyt Rubins: 171 -> 174,4 sm (NASA)
counter("K2", 10, [850, 700], 72, INK, 0.0, 171.0, 0, " sm", 24); text("K2", 14, "YERDA", "B", 40, INK2, [850, 760])
counter("K3", 8, [840, 560], 72, RED, 171.0, 174.4, 1, " sm", 70); text("K3", 8, "KOINOTDA", "B", 40, INK2, [840, 620])
text("K3", 82, "+3,4 sm", "B", 60, RED, [840, 700])
text("K4", 4, "≈ +3 %", "B", 60, RED, [820, 630]); text("K4", 10, "3–4 kunda", "S", 40, INK, [560, 1170])
text("K4", 2, "bo'y", "I", 30, INK2, [175, 610], just="L"); text("K4", 2, "kunlar", "I", 30, INK2, [940, 1200], just="R")
text("K5", 6, "OG'IRLIK KUCHI", "B", 46, RED, [800, 610])
text("K6", 8, "umurtqa pog'onasi", "S", 42, INK, [230, 1060])
text("K8", 4, "egilgan ustun", "S", 44, INK, [300, 900])
text("K9", 30, "−1–2 sm", "B", 70, RED, [220, 1050]); text("K9", 30, "kun davomida", "I", 32, INK2, [220, 1100])
text("K10", 6, "yotganda tiklanadi", "S", 44, INK, [540, 640])
text("K12", 6, "ERKIN TUSHISH", "B", 50, RED, [800, 1220])
text("K13", 6, "egilishlar tekislanadi", "S", 42, INK, [270, 1000])
text("K14", 4, "+4–6 sm", "B", 84, RED, [860, 900]); text("K14", 8, "gavda uzunligi", "I", 32, INK2, [860, 950])
text("K15a", 4, "MRT TEKSHIRUVI", "B", 56, RED, [540, 620], box=RED)
text("K15b", 2, "disk balandligi ≈ o'zgarmagan", "S", 46, INK, [540, 640])
text("K16", 6, "og'irlik kuchi siqadi", "S", 42, RED, [760, 580])
text("K17", 2, "BUTUN OLAM TORTISHISH QONUNI", "B", 54, RED, [540, 560], box=RED)
text("K17", 12, "F = G · m₁ · m₂ / r²", "M", 46, INK, [540, 640])
text("K18", 0, "F = G · m₁ · m₂ / r²", "M", 46, INK, [540, 600])
text("K18", 4, "F", "B", 90, RED, [930, 1080])
counter("K20", 10, [850, 560], 72, INK, 174.4, 171.0, 1, " sm", 50); text("K20", 10, "YERGA QAYTGACH", "B", 36, INK2, [850, 620])
text("K22", 6, "?", "B", 200, RED, [840, 960], plate=False)
text("K23", 12, "NEGA SHUNDAY?", "B", 120, INK, [540, 1520], plate=False)
text("K23", 18, "Javobingizni izohda yozing", "S", 48, RED, [540, 1590], plate=False)
NASA = "Manba: NASA, «What is your space height?»"
CH = "Manba: Chang va b., Spine 41(24), 2016"
SOURCES = {k: NASA for k in ("K2", "K3", "K10")}
SOURCES.update({k: CH for k in ("K9", "K13", "K14", "K15a", "K15b")})
SOURCES.update({"K20": "Manba: NASA; Scientific American", "K6": "sxema", "K7": "sxema", "K8": "sxema", "K11": "sxema · masshtab saqlanmagan",
                "K12": "sxema · masshtab saqlanmagan", "K21": "sxema", "K22": "sxema"})
for k, s_ in SOURCES.items(): text(k, 0, s_, "I", 26, INK2, [W - SAFE_S, SAFE_B + 50], just="R")
spec = dict(W=W, H=H, FPS=FPS, TOTAL=TOTAL, shots=[dict(k=k, f0=span(k)[0], f1=span(k)[1]) for k in SH], subs=subs, labels=labels,
            counters=counters, texts=texts, waves=waves, colors=dict(INK=INK, INK2=INK2, RED=RED, MUTE=MUTE, PAPER=PAPER), ASC=ASC)
json.dump(spec, open(OUT, "w"), ensure_ascii=False)
print("spec", OUT, "subs", len(subs), "chunks", len(chunks), "labels", len(labels), "counters", len(counters), "texts", len(texts), "waves", len(waves))
for ch in chunks: print(round(WORDS[ch[0]][1], 2), " ".join(WORDS[i][0] for i in ch))
