# Holding probe v4 — bo'shliqlar diagnostikasi. Faqat o'qish + 1 ta minimal Claude Code headless sinovi.
import os, sys, json, subprocess, glob, re
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {}
def run(cmd, t=120, cwd=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=t, cwd=cwd)
        return {"rc": p.returncode, "out": (p.stdout + p.stderr)[-1200:]}
    except Exception as e: return {"rc": -1, "err": type(e).__name__}
R["worker_python"] = sys.executable
R["parent"] = run(["/bin/ps", "-o", "pid,ppid,command", "-p", str(os.getppid())])
R["grandparent"] = run(["/bin/bash", "-c", "ps -o command= -p $(ps -o ppid= -p %d)" % os.getppid()])
R["env_path"] = os.environ.get("PATH", "")
# Desktop / Downloads access (TCC)
for p in ["~/Desktop", "~/Downloads", "~/Documents"]:
    try: os.listdir(os.path.expanduser(p)); R["tcc_" + p[2:]] = "OK"
    except Exception as e: R["tcc_" + p[2:]] = type(e).__name__
# worker.py: faqat timeout/subprocess qatorlari (maxfiy qiymatlar emas)
try:
    lines = open(H + "/AgentOfis/worker.py").read().splitlines()
    R["worker_timeouts"] = [l.strip()[:140] for l in lines if re.search(r"timeout|AGENT_OUT|def |dastur", l) and not re.search(r"token|key|secret|password", l, re.I)][:60]
except Exception as e: R["worker_timeouts"] = type(e).__name__
# Claude Code headless minimal sinov
cl = H + "/.local/bin/claude"
R["claude_p"] = run([cl, "-p", "Reply with exactly: HOLDING_OK", "--max-turns", "1", "--output-format", "json"], t=180, cwd=H + "/AgentOfis/holding/ALAUDDIN_AI_HOLDING")
# Keyframes
kf = H + "/AgentOfis/keyframes"
R["kf_doctor"] = run(["/bin/bash", "-c", "export PATH=\"$PWD/.keyframes/bin:$PWD/.keyframes/node/bin:$PATH\"; node scripts/doctor.mjs 2>&1 | tail -30"], t=180, cwd=kf)
R["kf_skills"] = sorted(glob.glob(kf + "/.agents/skills/*/SKILL.md"))
R["kf_fullvisual_refs"] = sorted(os.path.relpath(p, kf) for p in glob.glob(kf + "/.agents/skills/full-visual/**/*", recursive=True) if os.path.isfile(p))[:80]
# Homebrew / ilovalar
R["brew"] = [p for p in ["/opt/homebrew/bin/brew", "/usr/local/bin/brew"] if os.path.exists(p)]
if R["brew"]: R["brew_casks"] = run([R["brew"][0], "info", "--cask", "davinci-resolve", "twinmotion", "epic-games"], t=120)
json.dump(R, open(os.path.join(OUT, "holding_probe_v4.json"), "w"), ensure_ascii=False, indent=1)
print("OK probe v4", R["claude_p"].get("rc"), R.get("tcc_Desktop"))
