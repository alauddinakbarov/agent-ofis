# Skills inbox audit v1 — tashqi skill repolarini ~/AgentOfis/skills_inbox/ ga (karantin) --depth 1 bilan klonlaydi.
# HECH NARSA ishga tushirilmaydi, o'rnatilmaydi. Faqat tarkib va xavfli naqshlar hisoboti $AGENT_OUT ga yoziladi.
import os, subprocess, json, re, glob
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); INBOX = H + "/AgentOfis/skills_inbox"
os.makedirs(INBOX, exist_ok=True)
REPOS = ["kajisho5/ffmpeg-skill", "ychol-kr/claude-ffmpeg-skill", "kurbaitaev/ghost-editor", "agricidaniel/claude-shorts",
         "cloudai-x/threejs-skills", "impertio-studio/threejs-claude-skill-package", "iart-ai/motion-skills",
         "Barty-Bart/motion-graphics", "mattypark/Motion-graphics-skill", "LPengYang/MotionClone", "Bujiazi/MotionClone",
         "zhuyansen/awesome-claude-video-skills"]
RISK = re.compile(r"curl[^\n|]*\|\s*(ba)?sh|wget[^\n|]*\|\s*(ba)?sh|rm\s+-rf\s+[~/$]|sudo\s|eval\(|exec\(|base64\s+-d|chmod\s+\+x|"
                  r"ANTHROPIC_API_KEY|OPENAI_API_KEY|api[_-]?key|\.ssh/|keychain|launchctl|crontab|osascript|nc\s+-e|/dev/tcp", re.I)
env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
R = {}
for repo in REPOS:
    d = os.path.join(INBOX, repo.replace("/", "__")); r = {}
    if not os.path.isdir(d):
        p = subprocess.run(["git", "clone", "--depth", "1", "--no-recurse-submodules", "https://github.com/%s.git" % repo, d],
                           capture_output=True, text=True, timeout=300, env=env)
        r["clone_rc"] = p.returncode; r["clone_err"] = p.stderr[-300:] if p.returncode else ""
    else: r["clone_rc"] = 0
    if os.path.isdir(d):
        r["head"] = subprocess.run(["git", "-C", d, "log", "-1", "--format=%H %cs"], capture_output=True, text=True).stdout.strip()
        files = [f for f in glob.glob(d + "/**/*", recursive=True) if os.path.isfile(f) and "/.git/" not in f]
        ext = {}
        for f in files: e = os.path.splitext(f)[1] or "(none)"; ext[e] = ext.get(e, 0) + 1
        r["n_files"] = len(files); r["ext"] = dict(sorted(ext.items(), key=lambda x: -x[1])[:12])
        r["size_mb"] = round(sum(os.path.getsize(f) for f in files) / 1e6, 2)
        r["skills"] = []
        for s in sorted(glob.glob(d + "/**/SKILL.md", recursive=True)):
            t = open(s, errors="replace").read()
            r["skills"].append({"path": os.path.relpath(s, d), "chars": len(t), "text": t[:2500]})
        hits = []
        for f in files:
            if os.path.getsize(f) > 2e6 or os.path.splitext(f)[1] in (".png", ".jpg", ".gif", ".mp4", ".webp", ".pt", ".ckpt", ".bin"): continue
            try:
                for i, line in enumerate(open(f, errors="replace"), 1):
                    if RISK.search(line): hits.append("%s:%d: %s" % (os.path.relpath(f, d), i, line.strip()[:160]))
            except Exception: pass
        r["risk_hits"] = hits[:40]; r["n_risk"] = len(hits)
        r["scripts"] = [os.path.relpath(f, d) for f in files if os.path.splitext(f)[1] in (".sh", ".py", ".js", ".mjs", ".ts")][:40]
        rd = [f for f in files if os.path.basename(f).lower() == "readme.md"]
        r["readme"] = open(rd[0], errors="replace").read()[:1500] if rd else ""
    R[repo] = r
json.dump(R, open(os.path.join(OUT, "skills_inbox_audit_v1.json"), "w"), ensure_ascii=False, indent=1)
print("OK audit", {k: (v.get("clone_rc"), len(v.get("skills", [])), v.get("n_risk")) for k, v in R.items()})
