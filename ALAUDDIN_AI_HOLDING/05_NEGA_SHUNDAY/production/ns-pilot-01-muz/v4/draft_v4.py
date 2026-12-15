"""NS v4 QORALAMA kompozit (faqat ko'rib chiqish uchun; yakuniy montaj After Effects'da — build_ae4.py).
Blender kadrlari (har qanday o'lcham) + overlay_v4.json grafikasi -> 1080x1920 PNG -> ffmpeg + mix.
python3 draft_v4.py RENDER_DIR OVERLAY_JSON MIX OUT.mp4
"""
import json, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont

RD, OV, MIX, OUT = sys.argv[1:5]
FD = os.environ.get("NS_FONTS", "/tmp/ns/fonts")
S = json.load(open(OV)); W, H, FPS = S["W"], S["H"], S["FPS"]
FONTS = {"B": os.path.join(FD, "BarlowCondensed-Bold.ttf"), "S": os.path.join(FD, "BarlowCondensed-SemiBold.ttf"),
         "M": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf", "I": "/usr/share/fonts/opentype/inter/Inter-Medium.otf"}
_fc = {}
def F(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(FONTS[k], s)
    return _fc[(k, s)]
def C(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
tmp = "/tmp/ns8/draft_frames"; os.makedirs(tmp, exist_ok=True)

def frame_img(f):
    for sh in S["shots"]:
        if sh["f0"] <= f < sh["f1"]:
            p = os.path.join(RD, sh["k"], "f_%04d.png" % (f - sh["f0"] + 1))
            if os.path.exists(p): return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), sh
            return Image.new("RGB", (W, H), C("FAF8F3")), sh
    return Image.new("RGB", (W, H), C("FAF8F3")), None

def draw_text(d, s, font, col, pos, just="C", alpha=1.0):
    w = d.textlength(s, font=font); x = pos[0] - (w / 2 if just == "C" else (w if just == "R" else 0))
    asc = font.getmetrics()[0]; d.text((x, pos[1] - asc), s, font=font, fill=C(col) + (int(255 * alpha),))
    return x, w

ONLY = [int(x) for x in os.environ.get("NS_ONLY", "").split(",") if x]
for f in (ONLY or range(S["TOTAL"])):
    im, sh = frame_img(f); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # subtitr fon (yengil qog'oz plashka o'qilishi uchun)
    vis = [w for w in S["subs"] if w["f_show"] <= f < w["f_hide"]]
    if vis:
        y0 = min(w["y"] for w in vis) - 18; y1 = max(w["y"] for w in vis) + 96
        d.rounded_rectangle((40, y0, W - 40, y1), 18, fill=C("FAF8F3") + (205,))
    for w in vis:
        col = S["colors"]["MUTE"] if f < w["f_on"] else ((S["colors"]["RED"]) if w["key"] else (S["colors"]["INK"] if f < w["f_off"] else S["colors"]["INK2"]))
        d.text((w["x"], w["base"] - S["ASC"]), w["text"], font=F("B", 76), fill=C(col) + (255,))
        if w["key"] and f >= w["f_on"]:
            sc = 1 + 0.2 * (1 - ease((f - w["f_on"]) / 4)); bw = (w["w"] + 20) * sc; cx, cy = w["x"] + w["w"] / 2, w["y"] + 40
            d.rectangle((cx - bw / 2, cy - 46 * sc, cx + bw / 2, cy + 46 * sc), outline=C(S["colors"]["RED"]), width=3)
    for L in S["labels"]:
        if not (L["f0"] <= f < L["f1"]): continue
        a = L["track"][min(f - L["t0"], len(L["track"]) - 1)]; u = ease((f - L["f0"]) / 8); col = C(L["col"])
        ex, ey = a[0] + (L["lx"] - a[0]) * u, a[1] + (L["ly"] - a[1]) * u
        d.line((a[0], a[1], ex, ey), fill=col + (255,), width=3); d.ellipse((a[0] - 7, a[1] - 7, a[0] + 7, a[1] + 7), fill=col + (255,))
        if u >= 1:
            d.ellipse((L["lx"] - 26, L["ly"] - 26, L["lx"] + 26, L["ly"] + 26), outline=col + (255,), width=3, fill=C("FAF8F3") + (255,))
            draw_text(d, L["num"], F("M", 26), L["col"], (L["lx"], L["ly"] + 9))
            right = L["lx"] < 540; al = ease((f - L["f0"] - 8) / 5)
            draw_text(d, L["text"], F("S", 44), L["col"], (L["lx"] + (40 if right else -40), L["ly"] + 15), "L" if right else "R", al)
    for c in S["counters"]:
        if not (c["f0"] <= f < c["f1"]): continue
        v = c["v0"] + (c["v1"] - c["v0"]) * ease((f - c["c0"]) / max(1, c["c1"] - c["c0"]))
        draw_text(d, (("%." + str(c["dec"]) + "f") % v).replace(".", ",") + c["suffix"], F("M", c["size"]), c["col"], c["pos"])
    for t in S["texts"]:
        if not (t["f0"] <= f < t["f1"]): continue
        s = t["text"]
        if t["typed"]: s = s[:int((f - t["f0"]) / FPS * 24)]
        x, w_ = draw_text(d, s, F(t["font"], t["size"]), t["col"], t["pos"], t["just"], ease((f - t["f0"]) / 5))
        if t["box"] and s:
            d.rectangle((x - 24, t["pos"][1] - t["size"] * 0.9, x + w_ + 24, t["pos"][1] + t["size"] * 0.3), outline=C(t["box"]) + (255,), width=3)
    Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB").save(os.path.join(tmp, "f_%04d.jpg" % f), quality=92)
if ONLY: raise SystemExit(0)
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f_%04d.jpg"), "-i", MIX,
                "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", OUT], check=True)
print("draft", OUT)
