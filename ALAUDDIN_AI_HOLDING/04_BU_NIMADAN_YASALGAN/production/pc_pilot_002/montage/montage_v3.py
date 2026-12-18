"""PC yig'ilishi v3 — yakuniy montaj (ffmpeg): yozuvlar + diktor + ovoz effektlari, 16:9 va 9:16.
Ishlatish: python3 montage_v3.py <video.mp4 yoki f_%04d.png> <diktor.mp3> <chiqish_papka> [font.ttf]
Vaqtlar scene/full003.py dagi kadrlar va diktor_v3 pauzalaridan olingan."""
import sys, os, subprocess, wave
import numpy as np

SRC, VO, OUTD = sys.argv[1], sys.argv[2], sys.argv[3]
FONT = sys.argv[4] if len(sys.argv) > 4 else "Montserrat-Black.ttf"
FF = os.environ.get("FFMPEG", "ffmpeg")
DUR, SR = 143.0, 48000
YEL, WHITE = "0xFFD23F", "white"
STEPS = [(0.4, 5.0, "", "BU NIMADAN YASALGAN?"), (9.37, 18.7, "01", "ASOSIY TAXTA · ATX"), (18.87, 38.6, "02", "PROTSESSOR · AM5"),
         (38.85, 53.2, "03", "TEZKOR XOTIRA · DDR5"), (53.4, 68.7, "04", "XOTIRA DISKI · M.2 SSD"), (68.92, 82.8, "05", "SOVUTGICH"),
         (83.0, 91.8, "06", "KORPUS · ATX"), (91.96, 103.5, "07", "QUVVAT BLOKI · ATX 3.1"), (103.74, 116.0, "08", "VIDEOKARTA · PCI EXPRESS 5.0"),
         (116.12, 128.5, "", "SIMLAR · 24, 8 VA 16 OYOQLI"), (139.3, 142.9, "", "ENDI BILASIZ.")]
NOTES = [(49.0, 50.2, "CHIQ!", YEL), (129.5, 130.7, "XATO", "0xFF5A4F"), (132.2, 133.5, "TO'G'RI", "0x5BE08A")]
CLICKS = [31.8, 38.4, 49.1, 52.0, 67.5, 81.8, 90.9, 96.4, 111.5, 118.3, 121.8, 127.5, 132.2]
T_ON = 133.7


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\u2019").replace(",", "\\,")


def dt(text, x, y, size, color, t0, t1, border):
    a = f"if(lt(t\\,{t0 + 0.35})\\,(t-{t0})/0.35\\,if(gt(t\\,{t1 - 0.3})\\,({t1}-t)/0.3\\,1))"
    return (f"drawtext=fontfile={FONT}:text='{esc(text)}':x={x}:y={y}:fontsize={size}:fontcolor={color}:alpha='{a}'"
            f":borderw={border}:bordercolor=0x0A0D12:enable='between(t\\,{t0}\\,{t1})'")


def overlays(h, top, big, maxch=99):
    s = h / 1080.0
    fs0, f = int(58 * s * big), []
    for t0, t1, num, title in STEPS:
        fs = int(fs0 * min(1.0, maxch / len(title)))
        if num:
            f.append(dt(num, f"(w-text_w)/2-{int(fs * 0.02)}", top, int(fs * 1.5), YEL, t0, t1, int(5 * s * big)))
            f.append(dt(title, "(w-text_w)/2", top + int(fs * 1.75), fs, WHITE, t0, t1, int(5 * s * big)))
        else:
            f.append(dt(title, "(w-text_w)/2", top + int(fs0 * 0.6), min(int(fs0 * 1.15), int(fs0 * 0.92 * maxch / len(title))), WHITE, t0, t1, int(5 * s * big)))
    for t0, t1, text, col in NOTES:
        f.append(dt(text, "(w-text_w)/2", f"h*0.74", int(fs0 * 1.5), col, t0, t1, int(6 * s * big)))
    return ",".join(f)


def sfx(path):
    n = int(DUR * SR); a = np.zeros(n); rng = np.random.default_rng(7)
    for t in CLICKS:                                   # soft mechanical click: short noise tick + low thud
        i = int(t * SR); m = int(0.12 * SR); x = np.arange(m) / SR
        tick = rng.standard_normal(m) * np.exp(-x * 220) * 0.35
        thud = np.sin(2 * np.pi * (95 * x - 140 * x * x)) * np.exp(-x * 38) * 0.5
        a[i:i + m] += tick + thud
    i = int(T_ON * SR); m = int(0.18 * SR); x = np.arange(m) / SR
    a[i:i + m] += np.sin(2 * np.pi * 880 * x) * np.exp(-x * 14) * 0.25      # power button tone
    m = n - i; x = np.arange(m) / SR                                           # fans spin up
    hum = (np.sin(2 * np.pi * 118 * x) * 0.05 + rng.standard_normal(m) * 0.012) * np.clip(x / 1.6, 0, 1)
    a[i:] += np.convolve(hum, np.ones(24) / 24, mode="same")
    a = np.clip(a * 0.5, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())


def run(args):
    r = subprocess.run([FF, "-y", "-v", "error"] + args, capture_output=True)
    if r.returncode:
        raise SystemExit(r.stderr.decode("utf-8", "replace")[-2000:])


os.makedirs(OUTD, exist_ok=True)
sfxp = os.path.join(OUTD, "sfx_v3.wav"); sfx(sfxp)
vin = (["-framerate", "30", "-start_number", "1"] if "%" in SRC else []) + ["-i", SRC]
aud = "[1:a]aresample=48000,volume=1.0[v0];[2:a]volume=0.55[s0];[v0][s0]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]"
enc = ["-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "256k", "-t", str(DUR), "-movflags", "+faststart"]
H = int(os.environ.get("H", "1080"))
if os.environ.get("ONLY", "16") != "9":
    fc = f"[0:v]scale=-2:{H},{overlays(H, int(H * 0.055), 1.0)}[v];{aud}"
    run(vin + ["-i", VO, "-i", sfxp, "-filter_complex", fc] + enc + [os.path.join(OUTD, "bny_pc_yigilishi_16x9.mp4")])
if os.environ.get("ONLY", "9") != "16":
    W9, H9 = (1080, 1920) if H >= 1080 else (540, 960)
    mh = int(W9 * 1.35 / 2) * 2
    fc = (f"[0:v]split[m0][b0];[b0]scale={W9}:{H9}:force_original_aspect_ratio=increase,crop={W9}:{H9},boxblur=30:4,eq=brightness=-0.22[bg];"
          f"[m0]crop=ih*{W9}/{mh}:ih,scale={W9}:{mh}[m];[bg][m]overlay=0:(H-h)/2,{overlays(H9 * 1080 / 1920, int(H9 * 0.045), 1.25, 19)}[v];{aud}")
    run(vin + ["-i", VO, "-i", sfxp, "-filter_complex", fc] + enc + [os.path.join(OUTD, "bny_pc_yigilishi_9x16.mp4")])
print("DONE", OUTD)
