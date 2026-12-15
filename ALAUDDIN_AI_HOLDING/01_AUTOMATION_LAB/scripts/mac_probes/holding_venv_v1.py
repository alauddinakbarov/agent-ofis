# Holding venv v1 — ~/AgentOfis/holding_venv yaratadi (uv, Python 3.12) va numpy+Pillow o'rnatadi (bepul, tizimga tegmaydi).
# So'ng repo'ni yangilaydi (test logi git stash'ga saqlanadi, ff-only) va testlarni ishga tushiradi. Hech narsa o'chirilmaydi.
import os, subprocess, json
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {}
UV = H + "/.local/bin/uv"; V = H + "/AgentOfis/holding_venv"; D = H + "/AgentOfis/holding"
def run(k, cmd, cwd=None, t=600):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=t, cwd=cwd, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    R[k] = {"rc": p.returncode, "out": (p.stdout + p.stderr)[-800:]}; return p
if not os.path.isdir(V): run("venv", [UV, "venv", "--python", "3.12", V])
run("pip", [UV, "pip", "install", "--python", V + "/bin/python", "numpy", "pillow"])
run("stash", ["git", "stash", "push", "-m", "mac test log"], cwd=D)
run("pull", ["git", "pull", "--ff-only"], cwd=D)
p = run("tests", ["/bin/bash", D + "/ALAUDDIN_AI_HOLDING/01_AUTOMATION_LAB/tests/run_all.sh"])
lines = (p.stdout + p.stderr).splitlines()
R["tests"]["fails"] = [l for l in lines if l.startswith("FAIL") or "Error" in l][:40]
R["tests"]["result"] = [l for l in lines if "RESULT" in l]
R["tests"]["out"] = ""
json.dump(R, open(os.path.join(OUT, "holding_venv_v1.json"), "w"), ensure_ascii=False, indent=1)
print("OK holding_venv_v1", {k: v["rc"] for k, v in R.items()}, R["tests"]["result"])
