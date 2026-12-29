"""NS 05 Kosmonavt v2 (29-dek): AI fotoreal kadrlar ustiga grafika. NS 05 Kosmonavt grafika qatlami spetsifikatsiyasi (bitta manba): subtitr (so'zma-so'z, diktor vaqti), yorliqlar, hisoblagichlar,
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

counters, texts, waves, arrows, leaders = [], [], [], [], []
def counter(k, d0, pos, size, col, v0, v1, dec, suffix, dur=24):
    f0, f1 = span(k); counters.append(dict(pos=pos, size=size, col=col, v0=v0, v1=v1, dec=dec, suffix=suffix, c0=f0 + d0, c1=f0 + d0 + dur, f0=f0 + d0, f1=f1))
def text(k, d0, s, font, size, col, pos, just="C", d1=None, typed=False, box=None, plate=True):
    f0, f1 = span(k); texts.append(dict(text=s, font=font, size=size, col=col, pos=pos, just=just, f0=f0 + d0, f1=f1 if d1 is None else f0 + d1, typed=typed, box=box, plate=plate))
def arrow(k, d0, p0, p1, col, w=10, d1=None, fade_out=None):  # strelka (trim bilan chiziladi); fade_out = kadr (shot ichida) — yo'qoladi
    f0, f1 = span(k); arrows.append(dict(p0=p0, p1=p1, col=col, w=w, f0=f0 + d0, f1=f1 if d1 is None else f0 + d1, fo=None if fade_out is None else f0 + fade_out))
def leader(k, d0, p_obj, p_txt, s, col):  # statik yorliq: nuqta -> chiziq -> matn
    f0, f1 = span(k); leaders.append(dict(p0=p_obj, p1=p_txt, text=s, col=col, f0=f0 + d0, f1=f1))
WHITE = "FFFFFF"

# Keyt Rubins: 171 -> 174,4 sm (NASA)
counter("A2", 14, [800, 1180], 80, INK, 0.0, 171.0, 0, " sm", 24); text("A2", 18, "YERDA", "B", 40, INK2, [800, 1240])
counter("A3", 10, [800, 1180], 80, RED, 171.0, 174.4, 1, " sm", 70); text("A3", 10, "KOINOTDA", "B", 40, INK2, [800, 1240])
text("A3", 84, "+3,4 sm", "B", 64, RED, [800, 1320])
text("K4", 4, "≈ +3 %", "B", 60, RED, [820, 630]); text("K4", 10, "3–4 kunda", "S", 40, INK, [560, 1170])
text("K4", 2, "bo'y", "I", 30, INK2, [175, 610], just="L"); text("K4", 2, "kunlar", "I", 30, INK2, [940, 1200], just="R")
text("A5", 6, "OG'IRLIK KUCHI", "B", 50, RED, [790, 640]); arrow("A5", 8, [790, 690], [790, 980], RED, 12)
text("S6", 8, "umurtqa pog'onasi", "S", 46, INK, [800, 1180])
leader("S7", 2, [700, 700], [930, 560], "disk", RED); leader("S7", 6, [720, 900], [930, 1010], "umurtqa", INK)
text("S8", 4, "egilgan ustun", "S", 46, INK, [800, 1160])
text("A7", 30, "−1–2 sm", "B", 76, RED, [820, 1150]); text("A7", 30, "kun davomida", "I", 34, INK2, [820, 1205])
text("A8", 6, "yotganda tiklanadi", "S", 46, INK, [540, 1180])
text("A9", 6, "ERKIN TUSHISH", "B", 54, RED, [540, 1180]); arrow("A9", 10, [540, 900], [540, 1080], RED, 12)
text("A10", 4, "umurtqaga yuk yo'q", "S", 46, INK, [540, 1180])
text("M13", 6, "egilishlar tekislanadi", "S", 46, INK, [800, 1150], d1=80)
text("M13", 84, "+4–6 sm", "B", 88, RED, [820, 1120]); text("M13", 88, "gavda uzunligi", "I", 34, INK2, [820, 1175])
text("A12", 4, "MRT TEKSHIRUVI", "B", 56, RED, [540, 1180], box=RED)
text("S15", 2, "disk balandligi ≈ o'zgarmagan", "S", 46, INK, [540, 1150])
text("S15", 8, "parvozdan oldin", "I", 32, INK2, [300, 1230]); text("S15", 8, "parvozdan keyin", "I", 32, INK2, [750, 1230])
text("A5b", 6, "og'irlik kuchi siqadi", "S", 46, RED, [790, 640]); arrow("A5b", 4, [790, 690], [790, 980], RED, 12)
text("A14", 2, "BUTUN OLAM TORTISHISH QONUNI", "B", 54, RED, [540, 560], box=RED)
text("A14", 14, "F = G · m₁ · m₂ / r²", "M", 50, INK, [540, 660])
arrow("A1b", 0, [820, 620], [820, 900], RED, 12, fade_out=24); text("A1b", 20, "yuk sezilmaydi", "S", 46, INK, [540, 1180])
counter("A15", 10, [800, 1180], 80, INK, 174.4, 171.0, 1, " sm", 50); text("A15", 10, "YERGA QAYTGACH", "B", 38, INK2, [800, 1240])
text("A16", 30, "?", "B", 220, RED, [840, 1150], plate=False)
text("LOGO", 0, "NEGA SHUNDAY?", "B", 120, INK, [540, 980], plate=False)
text("LOGO", 4, "Javobingizni izohda yozing", "S", 48, RED, [540, 1060], plate=False)
NASA = "Manba: NASA, «What is your space height?»"
CH = "Manba: Chang va b., Spine 41(24), 2016"
VIZ = "AI vizualizatsiya"
SOURCES = {k: NASA for k in ("A2", "A3", "K4")}
SOURCES.update({k: CH for k in ("A7", "M13", "A12", "S15")})
SOURCES.update({"A15": "Manba: NASA; Scientific American", "S6": "anatomik model", "S7": "anatomik model", "S8": "anatomik model",
                "A9": VIZ, "A14": VIZ + " · masshtab saqlanmagan", "A16": VIZ, "A1": VIZ, "A10": VIZ})
for k, s_ in SOURCES.items(): text(k, 0, s_, "I", 26, INK2, [W - SAFE_S, SAFE_B + 50], just="R")
spec = dict(W=W, H=H, FPS=FPS, TOTAL=TOTAL, shots=[dict(k=k, f0=span(k)[0], f1=span(k)[1]) for k in SH], subs=subs, labels=[], leaders=leaders,
            counters=counters, texts=texts, waves=waves, arrows=arrows, colors=dict(INK=INK, INK2=INK2, RED=RED, MUTE=MUTE, PAPER=PAPER), ASC=ASC)
json.dump(spec, open(OUT, "w"), ensure_ascii=False)
print("spec", OUT, "subs", len(subs), "chunks", len(chunks), "counters", len(counters), "texts", len(texts), "arrows", len(arrows), "leaders", len(leaders))
for ch in chunks: print(round(WORDS[ch[0]][1], 2), " ".join(WORDS[i][0] for i in ch))
