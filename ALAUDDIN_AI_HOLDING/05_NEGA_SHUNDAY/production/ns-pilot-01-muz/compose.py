"""Nega shunday? pilot 01 «Nega muz suvda cho'kmaydi?» — 2D qog'oz-chizma kadrlar + 3D qatlam kompoziti.

2D sahnalarda kamera qimirlamaydi: faqat elementlar harakatlanadi.
Raqamlar faqat script.md dagi manbalardan.
Ishga tushirish: python3 compose.py S3_DIR OUT_DIR FONT_DIR
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S3, OUT, FD = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
PAPER = (250, 248, 243); GRID = (217, 214, 206); INK = (43, 43, 43); INK2 = (90, 90, 90); RED = (200, 16, 46)
SAFE_T, SAFE_B, SAFE_S = 270, 1920 - 672, 65

def font(name, size):
    p = os.path.join(FD, name)
    return ImageFont.truetype(p if os.path.exists(p) else name, size)
F_SUB = font("BarlowCondensed-Bold.ttf", 76)
F_LAB = font("BarlowCondensed-SemiBold.ttf", 44)
F_NUM = ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf", 34)
F_BIG = ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf", 58)
F_SM = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 30)
F_LOGO = font("BarlowCondensed-Bold.ttf", 120)

# ---------- qog'oz ----------
rng = np.random.default_rng(7)
noise = rng.normal(0, 3.2, (H, W)).astype(np.float32)
noise = (noise + np.roll(noise, 1, 0) + np.roll(noise, 1, 1) + np.roll(noise, -1, 0)) / 2.0
fib = rng.normal(0, 1.0, (H // 4, W // 4)).astype(np.float32)
fib = np.kron(fib, np.ones((4, 4), np.float32)) * 2.0
base = np.zeros((H, W, 3), np.float32) + np.array(PAPER, np.float32)
base += (noise + fib)[..., None]
PAPER_IMG = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(PAPER_IMG)
for x in range(0, W + 1, 54):
    d.line([(x, 0), (x, H)], fill=GRID, width=3 if x % 270 == 0 else 1)
for y in range(0, H + 1, 54):
    d.line([(0, y), (W, y)], fill=GRID, width=3 if y % 270 == 0 else 1)

# ---------- qalam vositalari ----------
def boil(t, k=0):  # chizma "titrashi": har 4 kadrda o'zgaradi
    return random.Random(k * 1000 + t // 4)

def pline(dr, pts, t, k, width=5, fill=INK, amp=1.6, closed=False):
    r = boil(t, k)
    P = list(pts) + ([pts[0]] if closed else [])
    out = []
    for i in range(len(P) - 1):
        (x0, y0), (x1, y1) = P[i], P[i + 1]
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 18))
        for s in range(n):
            u = s / n
            out.append((x0 + (x1 - x0) * u + r.uniform(-amp, amp), y0 + (y1 - y0) * u + r.uniform(-amp, amp)))
    out.append(P[-1])
    dr.line(out, fill=fill, width=width, joint="curve")

def hatch(img, poly, t, k, step=14, ang=45, color=INK2, width=2):
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
    r = boil(t, k); a = math.radians(ang); dx, dy = math.cos(a), math.sin(a)
    for c in range(-H - W, H + W, step):
        x0, y0 = c * -dy, c * dx
        dl.line([(x0 - dx * 3000 + r.uniform(-1, 1), y0 - dy * 3000), (x0 + dx * 3000, y0 + dy * 3000 + r.uniform(-1, 1))], fill=color + (150,), width=width)
    img.paste(layer, (0, 0), Image.composite(layer, Image.new("RGBA", (W, H)), mask).split()[3])

def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def label(dr, num, text, anchor, tip, t, t0, k, color=INK):
    """raqamli yorliq: 01 doira + leader chizig'i + matn; t0 dan chiziladi."""
    p = ease((t - t0) / 10)
    if p <= 0: return
    ax, ay = anchor; tx, ty = tip
    ex, ey = tx + (ax - tx) * p, ty + (ay - ty) * p
    pline(dr, [(tx, ty), (ex, ey)], t, k, width=3, fill=color, amp=0.8)
    dr.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=color)
    if p >= 1:
        dr.ellipse([ax - 30, ay - 30, ax + 30, ay + 30], outline=color, width=4, fill=PAPER)
        dr.text((ax, ay), num, font=F_NUM, fill=color, anchor="mm")
        tw = dr.textlength(text, font=F_LAB)
        right = ax + 42 + tw > W - SAFE_S  # o'ngga sig'masa chapga
        dr.text((ax + (-42 if right else 42), ay), text, font=F_LAB, fill=color, anchor="rm" if right else "lm")

# ---------- subtitr: tepada, so'zma-so'z ----------
def subtitle(dr, words, key, t, t0, t1):
    n = len(words); dur = (t1 - t0) * 0.78
    cur = int((t - t0) / max(1, dur) * n); cur = min(cur, n - 1)
    lines, line, wline = [], [], 0
    for i, w in enumerate(words):
        ww = dr.textlength(w + " ", font=F_SUB)
        if wline + ww > W - 2 * SAFE_S - 20 and line:
            lines.append(line); line, wline = [], 0
        line.append((i, w, ww)); wline += ww
    lines.append(line)
    y = SAFE_T + 30
    for ln in lines:
        tot = sum(x[2] for x in ln); x = (W - tot) / 2
        for i, w, ww in ln:
            if i > cur: col = (200, 197, 190)
            elif i == cur: col = INK
            else: col = INK2
            if i in key and i <= cur:
                col = RED
                bw = dr.textlength(w, font=F_SUB)
                dr.rectangle([x - 10, y - 6, x + bw + 10, y + 86], outline=RED, width=3)
                for cx, cy in [(x - 10, y - 6), (x + bw + 10, y - 6), (x - 10, y + 86), (x + bw + 10, y + 86)]:
                    dr.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
            dr.text((x, y), w, font=F_SUB, fill=col)
            x += ww
        y += 96

# ---------- SAHNALAR ----------
SH = [  # (start, end, words, key word indices)
    (0, 78, "Muz qattiq va og'ir ko'rinadi. Nega cho'kmaydi?".split(), {6}),
    (78, 156, "Bir xil hajmda muz suvdan yengilroq.".split(), {5}),
    (156, 240, "Muzlaganda molekulalar olti burchakli panjara quradi.".split(), {2, 3}),
    (240, 318, "Panjara ichi bo'sh — shuning uchun zichligi kam.".split(), {2}),
    (318, 396, "Zichligi kam narsa suzadi: muz ham, aysberg ham.".split(), {3}),
    (396, 435, [], set()),
]
TOTAL = 435

def iceberg_polys(t):
    bob = 6 * math.sin(t / 14)
    wl = 730 + bob * 0  # suv sathi sobit; muz tebranadi
    top = [(430, wl), (470, wl - 99), (520, wl - 157), (585, wl - 125), (640, wl - 62), (668, wl)]
    bot = [(668, wl), (760, wl + 74), (840, wl + 213), (815, wl + 361), (700, wl + 459), (520, wl + 480), (360, wl + 410), (270, wl + 271), (300, wl + 123), (430, wl)]
    top = [(x, y + bob) for x, y in top]; bot = [(x, y + bob) for x, y in bot]
    return top, bot, wl

def area(P):
    return 0.5 * abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))))

def scene1(img, dr, t):
    top, bot, wl = iceberg_polys(t)
    # suv: to'lqinli sath + gorizontal shtrix
    wave = [(x, wl + 5 * math.sin(x / 40 + t / 6)) for x in range(SAFE_S - 65, W + 20, 20)]
    water = wave + [(W, SAFE_B + 40), (0, SAFE_B + 40)]
    hatch(img, water, t, 11, step=22, ang=0, color=(150, 148, 142), width=2)
    hatch(img, bot, t, 12, step=12, ang=60, color=(120, 118, 112), width=2)
    dr.polygon(top, fill=PAPER)
    hatch(img, [(585, wl - 125 + 6 * math.sin(t / 14)), (640, wl - 62), (668, wl), (585, wl)], t, 13, step=10, ang=45)
    pline(dr, top, t, 1, width=6, closed=True)
    pline(dr, bot, t, 2, width=6, fill=RED, closed=True)
    pline(dr, wave, t, 3, width=4)
    r = random.Random(5)
    for i in range(26):  # pufakchalar ko'tariladi
        bx = r.uniform(120, 980); sp = r.uniform(2, 5); ph = r.uniform(0, 400)
        by = SAFE_B + 30 - ((t * sp + ph) % (SAFE_B - wl - 40))
        rr = r.uniform(4, 10)
        if by > wl + 15: dr.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=INK2, width=2)
    for i in range(7):  # yoriqlar
        x0 = 330 + i * 60; pline(dr, [(x0, wl + 120 + i * 40), (x0 + 30, wl + 150 + i * 40), (x0 + 10, wl + 190 + i * 40)], t, 20 + i, width=2, fill=INK2)
    label(dr, "01", "~10% suv ustida", (780, wl - 170), (575, wl - 50), t, 18, 30)
    label(dr, "02", "~90% suv ostida", (660, SAFE_B - 30), (560, wl + 380), t, 34, 31, color=RED)
    dr.text((W - SAFE_S, SAFE_B + 30), "Manba: USGS", font=F_SM, fill=INK2, anchor="ra")

def cube(dr, cx, cy, s, t, k, col=INK, fill=None):
    o = s * 0.38
    f = [(cx - s / 2, cy - s / 2), (cx + s / 2, cy - s / 2), (cx + s / 2, cy + s / 2), (cx - s / 2, cy + s / 2)]
    b = [(x + o, y - o) for x, y in f]
    if fill: dr.polygon(f, fill=fill)
    pline(dr, f, t, k, width=5, fill=col, closed=True)
    pline(dr, [f[0], b[0], b[1], b[2], f[2]], t, k + 1, width=5, fill=col)
    pline(dr, [f[1], b[1]], t, k + 2, width=5, fill=col)
    return f, b

def scene2(img, dr, t):
    tt = t - 78
    tilt = math.radians(9) * ease(tt / 30)  # suv tomoni pastga
    px, py = 540, 1080
    L = 340
    lx, ly = px - L * math.cos(tilt), py + L * math.sin(tilt)
    rx, ry = px + L * math.cos(tilt), py - L * math.sin(tilt)
    pline(dr, [(px, py), (px, 1210)], t, 40, width=7)
    pline(dr, [(px - 140, 1210), (px + 140, 1210)], t, 41, width=7)
    dr.polygon([(px - 26, py + 36), (px + 26, py + 36), (px, py - 4)], fill=INK)
    pline(dr, [(lx, ly), (rx, ry)], t, 42, width=8)
    for (x, y, k) in [(lx, ly, 43), (rx, ry, 46)]:
        pline(dr, [(x, y), (x - 90, y + 160)], t, k, width=3); pline(dr, [(x, y), (x + 90, y + 160)], t, k + 1, width=3)
        pline(dr, [(x - 110, y + 160), (x + 110, y + 160)], t, k + 2, width=6)
    s = 150
    f, b = cube(dr, lx, ly + 160 - s / 2 - 4, s, t, 50, fill=(236, 233, 226))
    # suv kubi: ichida to'lqin shtrixi
    for j in range(5):
        yy = ly + 160 - s + 20 + j * 26
        pline(dr, [(lx - s / 2 + 10, yy), (lx + s / 2 - 10, yy + 4 * math.sin(t / 5 + j))], t, 60 + j, width=2, fill=INK2)
    f2, b2 = cube(dr, rx, ry + 160 - s / 2 - 4, s, t, 70, col=RED, fill=PAPER)
    for j in range(6):  # muz kristall chiziqlari
        a = j * math.pi / 3; cx, cy = rx, ry + 160 - s / 2 - 4
        pline(dr, [(cx, cy), (cx + 48 * math.cos(a), cy + 48 * math.sin(a))], t, 80 + j, width=2, fill=RED)
    vw = 0.9998 * ease(tt / 40); vi = 0.9168 * ease(tt / 40)
    dr.text((lx, 700), "SUV", font=F_LAB, fill=INK, anchor="mm")
    dr.text((lx, 760), f"{vw:.4f} g".replace(".", ","), font=F_BIG, fill=INK, anchor="mm")
    dr.text((rx, 700), "MUZ", font=F_LAB, fill=RED, anchor="mm")
    dr.text((rx, 760), f"{vi:.4f} g".replace(".", ","), font=F_BIG, fill=RED, anchor="mm")
    dr.text((540, 620), "1 sm³  ·  0 °C", font=F_NUM, fill=INK2, anchor="mm")
    dr.text((W - SAFE_S, SAFE_B + 30), "Manba: Lumen/OpenStax Chemistry", font=F_SM, fill=INK2, anchor="ra")

S3_FRAMES = sorted(f for f in os.listdir(S3) if f.endswith(".png")) if os.path.isdir(S3) else []

def scene3(img, dr, t):
    tt = t - 156
    if S3_FRAMES:
        fr = Image.open(os.path.join(S3, S3_FRAMES[min(tt, len(S3_FRAMES) - 1)])).convert("RGBA")
        # chetlarda kesilgan atomlar keskin ko'rinmasin: yon tomonda yumshoq so'nish
        a = np.array(fr.split()[3], np.float32)
        ramp = np.clip(np.minimum(np.arange(fr.width), fr.width - 1 - np.arange(fr.width)) / 70.0, 0, 1)
        fr.putalpha(Image.fromarray((a * ramp[None, :]).astype(np.uint8)))
        sc_ = 0.8
        fr = fr.resize((int(fr.width * sc_), int(fr.height * sc_)), Image.LANCZOS)
        img.alpha_composite(fr, ((W - fr.width) // 2, 351))
    # legenda (xavfsiz zonada)
    y0 = SAFE_B - 110
    dr.ellipse([SAFE_S + 10, y0, SAFE_S + 50, y0 + 40], fill=(233, 229, 220), outline=INK, width=3)
    dr.text((SAFE_S + 66, y0 + 20), "O — kislorod", font=F_LAB, fill=INK, anchor="lm")
    dr.ellipse([SAFE_S + 18, y0 + 64, SAFE_S + 42, y0 + 88], fill=PAPER, outline=INK, width=3)
    dr.text((SAFE_S + 66, y0 + 76), "H — vodorod", font=F_LAB, fill=INK, anchor="lm")
    for q in range(3):
        dr.line([(560 + q * 26, y0 + 20), (576 + q * 26, y0 + 20)], fill=INK2, width=6)
    dr.text((650, y0 + 20), "vodorod bog'i", font=F_LAB, fill=INK, anchor="lm")
    dr.ellipse([566, y0 + 62, 596, y0 + 92], fill=RED, outline=INK, width=3)
    dr.text((650, y0 + 76), "bitta olti burchak", font=F_LAB, fill=RED, anchor="lm")
    dr.text((W - SAFE_S, SAFE_B + 30), "Muz Ih: O···O ≈ 2,76 Å (model)", font=F_SM, fill=INK2, anchor="ra")

def molecule(dr, x, y, ang, col=INK, s=1.0):
    r = 15 * s
    dr.ellipse([x - r, y - r, x + r, y + r], fill=(233, 229, 220) if col == INK else (246, 214, 219), outline=col, width=3)
    for da in (-52, 52):  # H-O-H burchagi ~104.5
        a = ang + math.radians(da); hx, hy = x + 24 * s * math.cos(a), y + 24 * s * math.sin(a)
        dr.ellipse([hx - 7 * s, hy - 7 * s, hx + 7 * s, hy + 7 * s], fill=PAPER, outline=col, width=2)

def scene4(img, dr, t):
    tt = t - 240
    top, bot = 560, 1180
    pline(dr, [(80, top), (520, top), (520, bot), (80, bot)], t, 90, width=5, closed=True)
    pline(dr, [(560, top), (1000, top), (1000, bot), (560, bot)], t, 91, width=5, fill=RED, closed=True)
    dr.text((300, top - 40), "SUV (suyuq)", font=F_LAB, fill=INK, anchor="mm")
    dr.text((780, top - 40), "MUZ (qattiq)", font=F_LAB, fill=RED, anchor="mm")
    # muz: olti burchakli panjara, markazlari bo'sh
    hx = 64
    cells = []
    for row in range(-1, 8):
        for col in range(-1, 6):
            cx = 600 + col * hx * math.sqrt(3) + (row % 2) * hx * math.sqrt(3) / 2
            cy = top + 40 + row * hx * 1.5
            cells.append((cx, cy))
    seen = set()
    for (cx, cy) in cells:
        if not (560 < cx < 1000 and top < cy < bot): continue
        ring = [(cx + hx * math.cos(math.radians(60 * k + 30)), cy + hx * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        p = ease((tt - 8) / 20)
        if p > 0:
            rr = 22 * p
            dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=RED, width=3)
        for k in range(6):
            a, b = ring[k], ring[(k + 1) % 6]
            if all(565 < q[0] < 995 and top + 5 < q[1] < bot - 5 for q in (a, b)):
                for q in range(3):
                    u0, u1 = 0.2 + q * 0.22, 0.32 + q * 0.22
                    dr.line([(a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0), (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)], fill=INK2, width=4)
        for (vx, vy) in ring:
            key = (round(vx), round(vy))
            if key in seen or not (575 < vx < 985 and top + 15 < vy < bot - 15): continue
            seen.add(key)
            molecule(dr, vx + 1.5 * math.sin(t / 3 + vx), vy, math.radians(90) + 0.2 * math.sin(vx), col=INK, s=0.8)
    # suyuq: bir xil maydonda 0,9998/0,9168 ≈ 1,09 marta ko'p molekula (tartibsiz, harakatda)
    n_liq = round(len(seen) * 0.9998 / 0.9168)
    r = random.Random(9); pts = []
    while len(pts) < n_liq:
        x0, y0 = r.uniform(112, 488), r.uniform(top + 30, bot - 30)
        if all((x0 - a) ** 2 + (y0 - b) ** 2 > 46 ** 2 for a, b, _ in pts) or r.random() < 0.002:
            pts.append((x0, y0, r.uniform(0, 6.28)))
    for x0, y0, ph in pts:
        molecule(dr, x0 + 7 * math.sin(t / 4 + ph), y0 + 7 * math.cos(t / 5 + ph * 1.3), ph + t / 9, s=0.8)
    dr.text((300, bot + 34), f"{n_liq} ta molekula", font=F_NUM, fill=INK, anchor="mm")
    dr.text((780, bot + 34 + 0), "", font=F_NUM, fill=RED, anchor="mm")
    NICE = len(seen)
    label(dr, "03", f"{NICE} ta · bo'shliq", (640, bot + 34), (600 + hx * math.sqrt(3) * 1.5, top + 40 + 2 * hx * 1.5), t, 262, 95, color=RED)
    dr.text((W - SAFE_S, SAFE_B + 30), "Sxema (masshtabsiz). Manba: PSU MATSE 81", font=F_SM, fill=INK2, anchor="ra")

def scene5(img, dr, t):
    tt = t - 318
    gx0, gx1, gy0, gy1 = 300, 780, 560, 1200
    wl = 760 + 4 * math.sin(t / 7)
    water = [(gx0 + 10, wl), (gx1 - 10, wl), (gx1 - 25, gy1 - 10), (gx0 + 25, gy1 - 10)]
    hatch(img, water, t, 100, step=20, ang=0, color=(150, 148, 142))
    pline(dr, [(gx0, gy0), (gx0 + 25, gy1), (gx1 - 25, gy1), (gx1, gy0)], t, 101, width=6)
    pline(dr, [(gx0 + 10, wl + 4 * math.sin(t / 5)), (gx1 - 10, wl - 4 * math.sin(t / 5))], t, 102, width=4)
    # muz kubi: 0,9168/0,9998 ≈ 0,917 qismi botgan (chuchuk suv)
    s = 190; sub = 0.9168 / 0.9998
    cy_top = wl - s * (1 - sub) + 3 * math.sin(t / 9)
    cx = 540 + 8 * math.sin(t / 13)
    cube_poly = [(cx - s / 2, cy_top), (cx + s / 2, cy_top), (cx + s / 2, cy_top + s), (cx - s / 2, cy_top + s)]
    dr.polygon(cube_poly, fill=(238, 236, 230))
    hatch(img, [(cx - s / 2, wl), (cx + s / 2, wl), (cx + s / 2, cy_top + s), (cx - s / 2, cy_top + s)], t, 103, step=11, ang=60, color=(120, 118, 112))
    pline(dr, cube_poly, t, 104, width=6, fill=RED, closed=True)
    r = random.Random(3)
    for i in range(14):
        bx = r.uniform(gx0 + 50, gx1 - 50); sp = r.uniform(1.5, 3.5); ph = r.uniform(0, 300)
        by = gy1 - 30 - ((t * sp + ph) % (gy1 - wl - 60)); rr = r.uniform(3, 8)
        dr.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=INK2, width=2)
    label(dr, "04", "≈92% botgan", (860, 640), (cx + s / 2 - 10, cy_top + s * 0.6), t, 330, 105, color=RED)
    dr.text((540, 1232), "0,9168 ÷ 0,9998 ≈ 0,917", font=F_NUM, fill=INK, anchor="mm")
    dr.text((W - SAFE_S, SAFE_B + 30), "Hisob: Arximed qonuni, chuchuk suv", font=F_SM, fill=INK2, anchor="ra")

def gear(dr, cx, cy, R, t):
    teeth = 9; pts = []
    for i in range(teeth * 4):
        a = i / (teeth * 4) * 2 * math.pi + t / 60
        rr = R if (i % 4) in (1, 2) else R * 0.8
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pline(dr, pts, t, 200, width=14, closed=True, amp=0.6)
    dr.ellipse([cx - R * 0.45, cy - R * 0.45, cx + R * 0.45, cy + R * 0.45], outline=INK, width=8)
    p = ease((t - 400) / 12); rr = R * 0.22 * p
    dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=RED)

def scene6(img, dr, t):
    gear(dr, 540, 780, 170, t)
    dr.text((540, 1020), "NEGA SHUNDAY?", font=F_LOGO, fill=INK, anchor="mm")
    if t >= 410:
        dr.text((540, 1130), "Keyingi savolingizni izohda yozing", font=F_LAB, fill=RED, anchor="mm")

SCENES = [scene1, scene2, scene3, scene4, scene5, scene6]

ONLY = [int(x) for x in os.environ.get("FRAMES", "").split(",") if x]
for t in (ONLY or range(TOTAL)):
    img = PAPER_IMG.copy().convert("RGBA"); dr = ImageDraw.Draw(img)
    for si, (a, b, words, key) in enumerate(SH):
        if a <= t < b:
            SCENES[si](img, dr, t)
            dr = ImageDraw.Draw(img)
            if words: subtitle(dr, words, key, t, a, b)
            # sahnalar orasida qisqa qog'oz "varaq" o'tishi (3 kadr)
            if t - a < 3 and si > 0:
                fade = Image.new("RGBA", (W, H), PAPER + (int(255 * (1 - (t - a) / 3)),))
                img.alpha_composite(fade)
            break
    img.convert("RGB").save(os.path.join(OUT, f"c_{t + 1:04d}.png"), optimize=False, compress_level=1)
    if t % 50 == 0: print("frame", t, flush=True)
print("DONE")
