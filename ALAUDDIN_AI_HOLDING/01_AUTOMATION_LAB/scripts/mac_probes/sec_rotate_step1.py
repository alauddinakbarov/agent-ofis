# Xavfsizlik 1-qadam (egasi ruxsati 2026-12-19): worker tuzilishini maxfiy qiymatlarsiz ko'rish + YANGI token yaratish.
# Yangi token faqat ~/AgentOfis/.agent_token (chmod 600) ga yoziladi; hisobotga faqat sha256 xeshi chiqadi.
# worker.py ga tegilmaydi (faqat zaxira nusxa). Hech narsa o'chirilmaydi.
import os, re, json, glob, hashlib, secrets, shutil, plistlib, time
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {}
W = H + "/AgentOfis/worker.py"; TF = H + "/AgentOfis/.agent_token"
LIT = re.compile(r"""(['"])([A-Za-z0-9_\-\.]{24,})\1""")
def mask(line):
    line = LIT.sub(lambda m: m.group(1) + "<MASKED>" + m.group(1), line)
    if re.search(r"token|secret|api[_-]?key|password", line, re.I) and "=" in line and "environ" not in line and "open(" not in line:
        line = re.sub(r"=\s*.+$", "= <MASKED>", line)
    return line
src = open(W).read()
R["worker_masked"] = "\n".join(mask(l) for l in src.splitlines())
R["worker_sha256"] = hashlib.sha256(src.encode()).hexdigest()
bk = W + ".bak-20261219"
if not os.path.exists(bk): shutil.copy2(W, bk); os.chmod(bk, 0o600)
R["backup"] = bk
agents = []
for p in glob.glob(H + "/Library/LaunchAgents/*.plist"):
    try:
        d = plistlib.load(open(p, "rb"))
        if "worker" in json.dumps(d.get("ProgramArguments", [])) or "AgentOfis" in json.dumps(d.get("ProgramArguments", [])):
            agents.append({"plist": p, "Label": d.get("Label"), "ProgramArguments": d.get("ProgramArguments"),
                           "KeepAlive": d.get("KeepAlive"), "RunAtLoad": d.get("RunAtLoad"),
                           "env_keys": sorted((d.get("EnvironmentVariables") or {}).keys())})
    except Exception as e: agents.append({"plist": p, "err": repr(e)[:100]})
R["launch_agents"] = agents
if not os.path.exists(TF):
    with open(TF, "w") as f: f.write(secrets.token_urlsafe(32))
    os.chmod(TF, 0o600); R["new_token"] = "yaratildi"
else: R["new_token"] = "oldin bor (qayta yaratilmadi)"
R["new_token_sha256"] = hashlib.sha256(open(TF).read().strip().encode()).hexdigest()
R["new_token_mode"] = oct(os.stat(TF).st_mode & 0o777)
json.dump(R, open(os.path.join(OUT, "sec_rotate_step1.json"), "w"), ensure_ascii=False, indent=1)
print("OK step1", R["new_token"], "hash", R["new_token_sha256"][:16] + "...", "agents", [a.get("Label") for a in agents])
