"""PC yig'ilishi v4 — yakuniy montaj (ffmpeg), to'liq ekran vertikal 9:16 (Reels / Shorts).
Kirish sarlavhasi + qadam yozuvlari + xulosa ro'yxati + yakuniy karta + diktor + ovoz effektlari.
Ishlatish: python3 montage_v4.py <f_%04d.png yoki video.mp4> <diktor_v4.mp3> <chiqish_papka> [font.ttf]
Kirish kadrlari 9:16 (1080x1920) bo'lishi kerak (full003.py PORTRAIT=1). Env: H (balandlik, 1920), FFMPEG.
Vaqtlar scene/full003.py kadrlari va diktor_v4 pauzalaridan olingan."""
import sys, os, subprocess, wave
import numpy as np

SRC, VO, OUTD = sys.argv[1], sys.argv[2], sys.argv[3]
FONT = sys.argv[4] if len(sys.argv) > 4 else "Montserrat-Black.ttf"
FF = os.environ.get("FFMPEG", "ffmpeg")
DUR, SR = 146.0, 48000
YEL, WHITE, RED, GREEN = "0xFFD23F", "white", "0xFF5A4F", "0x5BE08A"
STEPS = [(8.91, 17.8, "01", "ASOSIY TAXTA · ATX"), (18.04, 37.2, "02", "PROTSESSOR · AM5"), (37.47, 51.4, "03", "TEZKOR XOTIRA · DDR5"),
         (51.63, 66.8, "04", "XOTIRA DISKI · M.2"), (67.06, 80.9, "05", "SOVUTGICH"), (81.20, 90.0, "06", "KORPUS · ATX"),
         (90.21, 101.6, "07", "QUVVAT BLOKI · ATX 3.1"), (101.92, 113.9, "08", "VIDEOKARTA · PCI EXPRESS"),
         (114.14, 126.5, "", "SIMLAR · 24, 8 VA 16 OYOQLI")]
PARTS = ["ASOSIY TAXTA", "PROTSESSOR", "TEZKOR XOTIRA", "XOTIRA DISKI", "SOVUTGICH", "KORPUS", "QUVVAT BLOKI", "VIDEOKARTA"]
CLICKS = [30.75, 37.0, 49.0, 50.3, 65.7, 80.0, 89.1, 94.6, 109.6, 116.8, 120.1, 125.3, 130.1]
T_ON = 131.63
EN = os.environ.get("LANG_", "uz") == "en"          # LANG_=en -> English overlays for the "What Is It Made Of?" channel
TX = {"t1": "BU NIMADAN", "t2": "YASALGAN?", "obj": "KOMPYUTER", "n8": "8 TA QISM", "ord": "TO'G'RI TARTIBDA",
      "look": "KELING, KO'RIB CHIQAMIZ", "click": "CHIQ!", "bad": "XATO", "good": "TO'G'RI", "sum": "XULOSA",
      "now": "ENDI SIZ HAM BILASIZ", "send": "DO'STINGIZGA YUBORING", "out": "bny_pc_yigilishi_v4_9x16.mp4"}
if EN:
    TX = {"t1": "WHAT IS IT", "t2": "MADE OF?", "obj": "A COMPUTER", "n8": "8 PARTS", "ord": "IN THE RIGHT ORDER",
          "look": "LET'S TAKE A LOOK", "click": "CLICK!", "bad": "WRONG", "good": "RIGHT", "sum": "RECAP",
          "now": "NOW YOU KNOW", "send": "SEND IT TO A FRIEND", "out": "wiimo_pc_build_v4_9x16_en.mp4"}
    STEPS = [(a, b, n, t) for (a, b, n, _), t in zip(STEPS, ["MAINBOARD · ATX", "PROCESSOR · AM5", "MEMORY · DDR5", "STORAGE · M.2",
             "COOLER", "CASE · ATX", "POWER SUPPLY · ATX 3.1", "GRAPHICS CARD · PCI EXPRESS", "CABLES · 24, 8 AND 16 PIN"])]
    PARTS = ["MAINBOARD", "PROCESSOR", "MEMORY", "STORAGE", "COOLER", "CASE", "POWER SUPPLY", "GRAPHICS CARD"]


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\u2019").replace(",", "\\,")


def dt(text, x, y, size, color, t0, t1, border, fin=0.3):
    a = f"if(lt(t\\,{t0 + fin})\\,(t-{t0})/{fin}\\,if(gt(t\\,{t1 - 0.3})\\,({t1}-t)/0.3\\,1))"
    return (f"drawtext=fontfile={FONT}:text='{esc(text)}':x={x}:y={y}:fontsize={int(size)}:fontcolor={color}:alpha='{a}'"
            f":borderw={int(border)}:bordercolor=0x0A0D12:enable='between(t\\,{t0}\\,{t1})'")


def overlays(h):
    s = h / 1920.0
    cx, f = "(w-text_w)/2", []
    top = int(250 * s)
    # intro: the series title, then the hook
    f.append(dt(TX["t1"], cx, top, 104 * s, WHITE, 0.15, 4.3, 8 * s, 0.2))
    f.append(dt(TX["t2"], cx, top + 118 * s, 122 * s, YEL, 0.35, 4.3, 8 * s, 0.2))
    f.append(dt(TX["obj"], cx, "h*0.80", 86 * s, WHITE, 1.5, 4.3, 7 * s, 0.2))
    f.append(dt(TX["n8"], cx, top, 110 * s, YEL, 4.55, 7.3, 8 * s, 0.25))
    f.append(dt(TX["ord"], cx, top + 128 * s, 70 * s, WHITE, 5.0, 7.3, 6 * s, 0.25))
    f.append(dt(TX["look"], cx, top + 30 * s, 64 * s, WHITE, 7.55, 8.8, 6 * s, 0.2))
    # steps
    fs0 = 74 * s
    for t0, t1, num, title in STEPS:
        fs = fs0 * min(1.0, 19 / len(title))
        if num:
            f.append(dt(num, cx, top - 30 * s, fs0 * 1.5, YEL, t0, t1, 7 * s))
            f.append(dt(title, cx, top + 100 * s, fs, WHITE, t0, t1, 6 * s))
        else:
            f.append(dt(title, cx, top + 30 * s, 64 * s * min(1.0, 22 / len(title)) * 1.05, WHITE, t0, t1, 6 * s))
    for t0, t1, text, col in ((49.0, 50.3, TX["click"], YEL), (127.5, 128.9, TX["bad"], RED), (130.0, 131.3, TX["good"], GREEN)):
        f.append(dt(text, cx, "h*0.78", 110 * s, col, t0, t1, 8 * s, 0.15))
    # conclusion: the eight parts, one by one, then the end card
    f.append(dt(TX["sum"], cx, top - 30 * s, 96 * s, YEL, 134.1, 139.6, 7 * s, 0.2))
    for i, p in enumerate(PARTS):
        x = int((60 if i % 2 == 0 else 560) * s)
        y = int(top + (95 + (i // 2) * 70) * s)
        f.append(dt(f"{i + 1:02d} {p}", x, y, (41 if EN else 46) * s, WHITE, 134.7 + i * 0.5, 139.6, 4 * s, 0.2))
    f.append(dt(TX["now"], cx, top - 10 * s, 68 * s, WHITE, 139.8, 145.8, 6 * s))
    f.append(dt(TX["t1"], cx, top + 90 * s, 96 * s, WHITE, 140.9, 145.8, 8 * s))
    f.append(dt(TX["t2"], cx, top + 200 * s, 112 * s, YEL, 141.1, 145.8, 8 * s))
    f.append(dt(TX["send"], cx, "h*0.84", 58 * s, WHITE, 142.6, 145.8, 6 * s))
    return ",".join(f)


def sfx(path):
    n = int(DUR * SR); a = np.zeros(n); rng = np.random.default_rng(7)
    for t in CLICKS:                                   # soft mechanical click: short noise tick + low thud
        i = int(t * SR); m = int(0.12 * SR); x = np.arange(m) / SR
        tick = rng.standard_normal(m) * np.exp(-x * 220) * 0.35
        thud = np.sin(2 * np.pi * (95 * x - 140 * x * x)) * np.exp(-x * 38) * 0.5
        a[i:i + m] += tick + thud
    for t in (0.1, 4.5, 134.05, 139.75):               # soft whoosh under the title cards
        i = int(t * SR); m = int(0.45 * SR); x = np.arange(m) / SR
        w_ = np.convolve(rng.standard_normal(m), np.ones(60) / 60, mode="same") * np.sin(np.pi * x / 0.45) ** 2
        a[i:i + m] += w_ * 1.6
    i = int(T_ON * SR); m = int(0.18 * SR); x = np.arange(m) / SR
    a[i:i + m] += np.sin(2 * np.pi * 880 * x) * np.exp(-x * 14) * 0.25      # power button tone
    m = n - i; x = np.arange(m) / SR                                           # fans spin up
    hum = (np.sin(2 * np.pi * 118 * x) * 0.05 + rng.standard_normal(m) * 0.012) * np.clip(x / 1.6, 0, 1)
    a[i:] += np.convolve(hum, np.ones(24) / 24, mode="same")
    a[-SR:] *= np.linspace(1, 0, SR)
    a = np.clip(a * 0.5, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())


def run(args):
    r = subprocess.run([FF, "-y", "-v", "error"] + args, capture_output=True)
    if r.returncode:
        raise SystemExit(r.stderr.decode("utf-8", "replace")[-2000:])


os.makedirs(OUTD, exist_ok=True)
sfxp = os.path.join(OUTD, "sfx_v4.wav"); sfx(sfxp)
H = int(os.environ.get("H", "1920"))
vin = (["-framerate", "30", "-start_number", "1"] if "%" in SRC else []) + ["-i", SRC]
fc = (f"[0:v]scale=-2:{H},{overlays(H)},fade=t=in:st=0:d=0.3,fade=t=out:st={DUR - 0.5}:d=0.5[v];"
      "[1:a]aresample=48000,volume=1.0[v0];[2:a]volume=0.55[s0];[v0][s0]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]")
run(vin + ["-i", VO, "-i", sfxp, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
           "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "256k", "-t", str(DUR), "-movflags", "+faststart",
           os.path.join(OUTD, TX["out"])])
print("DONE", OUTD)
