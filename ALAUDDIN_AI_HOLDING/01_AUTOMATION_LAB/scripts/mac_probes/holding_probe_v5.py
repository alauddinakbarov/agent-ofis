# Holding probe v5 — sog'liq tekshiruvi. Faqat o'qish + bitta yangi symlink (ffprobe yo'q bo'lsa ~/AgentOfis/tools/bin ga).
import os, sys, json, shutil, re, subprocess
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {}
TB = H + "/AgentOfis/tools/bin"; KF = H + "/AgentOfis/keyframes/.keyframes/bin"
R["which_before"] = {k: shutil.which(k) for k in ("ffmpeg", "ffprobe", "blender", "claude", "yt-dlp")}
R["tools_bin"] = sorted(os.listdir(TB)) if os.path.isdir(TB) else None
R["kf_bin"] = sorted(os.listdir(KF)) if os.path.isdir(KF) else None
dst = TB + "/ffprobe"
if not os.path.lexists(dst) and os.path.exists(KF + "/ffprobe") and os.path.isdir(TB):
    os.symlink(KF + "/ffprobe", dst); R["ffprobe_link"] = "yaratildi -> " + KF + "/ffprobe"
else:
    R["ffprobe_link"] = "kerak emas (bor)" if os.path.lexists(dst) else "manba yo'q"
p = subprocess.run([dst, "-version"], capture_output=True, text=True) if os.path.exists(dst) else None
R["ffprobe_version"] = p.stdout.splitlines()[0] if p and p.returncode == 0 else "yo'q"
try:
    L = open(H + "/AgentOfis/worker.py").read().splitlines()
    R["worker_consts"] = [l.strip()[:120] for l in L if re.match(r"\s*[A-Z_]+\s*=", l) and not re.search(r"token|key|secret|pass", l, re.I)][:30]
    R["worker_nofile_logic"] = [l.strip()[:160] for l in L if re.search(r"files|getsize|holat|xato", l) and not re.search(r"token|key|secret|pass", l, re.I)][:30]
except Exception as e: R["worker"] = repr(e)
st = shutil.disk_usage(H); R["disk_free_gb"] = round(st.free / 1e9, 1)
R["natijalar_gb"] = round(sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(H + "/AgentOfis/natijalar") for f in fs if not os.path.islink(os.path.join(dp, f))) / 1e9, 2)
R["gh_cred"] = subprocess.run(["git", "config", "--global", "credential.helper"], capture_output=True, text=True).stdout.strip() or "yo'q"
json.dump(R, open(os.path.join(OUT, "holding_probe_v5.json"), "w"), ensure_ascii=False, indent=1)
print("OK probe v5", R["ffprobe_link"], R["ffprobe_version"][:40], "disk", R["disk_free_gb"])
