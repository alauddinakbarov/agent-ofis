# Holding probe v1 — FAQAT O'QISH. Hech narsa o'chirmaydi, o'rnatmaydi, tarmoqqa yubormaydi.
# Mac'dagi dasturlar, skill papkalari va Claude Code borligini nomlar darajasida tekshiradi.
import os, json, glob, shutil, subprocess, platform, datetime
H = os.path.expanduser("~")
def names(p, limit=200):
    p = os.path.expanduser(p)
    try: return sorted(os.listdir(p))[:limit]
    except Exception as e: return "YO'Q: " + type(e).__name__
def ver(cmd):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()[:200]
    except Exception as e: return "YO'Q: " + type(e).__name__
apps = {}
for a in ["Blender","FreeCAD","Twinmotion","DaVinci Resolve","CapCut","Shapr3D","Figma","Canva","Claude","Cursor","Visual Studio Code","Keyframes"]:
    hits = glob.glob(f"/Applications/{a}*.app") + glob.glob(f"{H}/Applications/{a}*.app") + glob.glob(f"/Applications/*/{a}*.app")
    apps[a] = [os.path.basename(h) for h in hits]
kf = []
for root in [f"{H}/Desktop", f"{H}/Downloads", f"{H}/Documents"]:
    for p in glob.glob(root + "/*"):
        if "keyframe" in os.path.basename(p).lower(): kf.append(p.replace(H, "~"))
out = {
  "probe": "holding_probe_v1", "vaqt": datetime.datetime.now().isoformat(timespec="seconds"),
  "macos": platform.mac_ver()[0], "arch": platform.machine(),
  "apps": apps, "keyframes_topildi": kf,
  "cli": {c: shutil.which(c) for c in ["claude","node","npx","ffmpeg","uv","uvx","python3","git","blender","freecadcmd"]},
  "claude_version": ver(["claude","--version"]) if shutil.which("claude") else "YO'Q",
  "node_version": ver(["node","--version"]) if shutil.which("node") else "YO'Q",
  "claude_skills": names("~/.claude/skills"), "agents_skills": names("~/.agents/skills"),
  "claude_plugins": names("~/.claude/plugins"), "desktop": names("~/Desktop", 120),
  "agentofis": names("~/AgentOfis"), "sxf_house": names("~/Downloads/SXF_House", 80),
  "remotion_npm_global": ver(["npm","ls","-g","--depth=0"]) if shutil.which("npm") else "YO'Q",
}
d = os.environ.get("AGENT_OUT", ".")
with open(os.path.join(d, "holding_probe_v1.json"), "w") as f: json.dump(out, f, ensure_ascii=False, indent=1)
print("OK holding_probe_v1")
