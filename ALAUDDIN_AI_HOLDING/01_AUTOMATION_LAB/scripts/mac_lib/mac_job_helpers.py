"""Mac navbat job'lari uchun yordamchi (worker xatolarining oldini oladi).

Muammo (2026-12-15..19 navbat tahlili):
- Render natijasi loyiha papkasiga yozilib, AGENT_OUT bo'sh qolsa worker "xato" deydi (8 ta soxta xato).
- AGENT_OUT da 0 baytli fayl bo'lsa n8n Drive yuklashi butunlay yiqiladi ("Invalid identifier").
- Katta fayl (>~40 MB) yuklash sekin/xatoli; Mac'dan git push ishlamaydi (GitHub login yo'q).

Ishlatish (job skripti oxirida):
    exec(open(os.path.expanduser('~/AgentOfis/holding/ALAUDDIN_AI_HOLDING/01_AUTOMATION_LAB/scripts/mac_lib/mac_job_helpers.py')).read())
    finish("NEYRO v3 1-140", log=r.stdout[-3000:], frames_dir=H+'/AgentOfis/1618/neyro/frames_v3', files=[...])
"""
import os, glob, shutil, subprocess

MAX_MB = 40


def _ffmpeg():
    for p in [os.path.expanduser("~/AgentOfis/tools/bin/ffmpeg"), os.path.expanduser("~/AgentOfis/keyframes/.keyframes/bin/ffmpeg"),
              "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"]:
        if os.path.exists(p):
            return p
    return shutil.which("ffmpeg")


def contact_sheet(frames_dir, out_path, n=12, cols=4, width=360):
    """frames_dir dagi PNG/JPG kadrlardan n ta tekis tanlab bitta JPG yig'adi. True/False qaytaradi."""
    fr = sorted(glob.glob(os.path.join(frames_dir, "*.png")) + glob.glob(os.path.join(frames_dir, "*.jpg")))
    ff = _ffmpeg()
    if not fr or not ff:
        return False
    pick = [fr[round(i * (len(fr) - 1) / max(n - 1, 1))] for i in range(min(n, len(fr)))]
    lst = out_path + ".txt"
    with open(lst, "w") as f:
        for p in pick:
            f.write("file '%s'\n" % os.path.abspath(p).replace("'", "'\\''"))
    rows = (len(pick) + cols - 1) // cols
    r = subprocess.run([ff, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-vf", "scale=%d:-1,tile=%dx%d" % (width, cols, rows), "-frames:v", "1", out_path],
                       capture_output=True, text=True)
    try:
        os.remove(lst)  # faqat o'zimiz yaratgan vaqtinchalik ro'yxat
    except OSError:
        pass
    return r.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0


def finish(title, log="", frames_dir=None, files=(), out=None):
    """AGENT_OUT ga bo'sh bo'lmagan hisobot + (bo'lsa) kontakt-varaq + kichik fayllarni qo'yadi; 0 baytli fayllarni olib tashlaydi."""
    out = out or os.environ.get("AGENT_OUT", ".")
    os.makedirs(out, exist_ok=True)
    lines = [title]
    if frames_dir:
        n = len(glob.glob(os.path.join(frames_dir, "*.png")) + glob.glob(os.path.join(frames_dir, "*.jpg")))
        ok = contact_sheet(frames_dir, os.path.join(out, "kadrlar_sheet.jpg"))
        lines.append("kadrlar: %d ta (%s); kontakt-varaq: %s" % (n, frames_dir, "bor" if ok else "yo'q"))
    for f in files:
        if not os.path.exists(f):
            lines.append("YO'Q: " + f)
        elif os.path.getsize(f) == 0:
            lines.append("BO'SH (yuklanmadi): " + f)
        elif os.path.getsize(f) > MAX_MB * 1e6:
            lines.append("KATTA %.1f MB (Mac'da qoldi): %s" % (os.path.getsize(f) / 1e6, f))
        else:
            shutil.copy2(f, out)
            lines.append("yuklandi: " + os.path.basename(f))
    lines += ["", "LOG:", (log or "(log yo'q)").strip()[-6000:] or "(log yo'q)"]
    with open(os.path.join(out, "hisobot.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    for p in os.listdir(out):  # worker 0 baytli faylni Drive'ga yubora olmaydi
        fp = os.path.join(out, p)
        if os.path.isfile(fp) and os.path.getsize(fp) == 0:
            os.remove(fp)
    print("\n".join(lines[:8]))
    return out
