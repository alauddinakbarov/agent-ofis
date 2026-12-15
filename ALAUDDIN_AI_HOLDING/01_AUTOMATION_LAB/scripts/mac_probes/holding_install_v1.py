# Holding o'rnatish v1 — repo'ni ~/AgentOfis/holding ga klonlaydi (bo'lsa faqat yangilaydi: fast-forward),
# keyin holding skill'larini ~/.claude/skills ga SYMLINK qiladi (mavjud narsa ustidan yozmaydi, hech narsa o'chirmaydi).
import os, subprocess, json
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {}
D = os.path.join(H, "AgentOfis/holding"); BR = "claude/intelligent-rubin-g37zbg"
env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
def run(k, cmd, cwd=None):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300, cwd=cwd, env=env)
    R[k] = {"rc": p.returncode, "out": (p.stdout + p.stderr)[-1500:]}; return p.returncode
if not os.path.isdir(os.path.join(D, ".git")):
    run("clone", ["git", "clone", "--depth", "20", "-b", BR, "https://github.com/alauddinakbarov/agent-ofis.git", D])
else:
    run("pull", ["git", "pull", "--ff-only"], cwd=D)
inst = os.path.join(D, "ALAUDDIN_AI_HOLDING/SHARED_SKILLS/install_shared_skills.sh")
if os.path.exists(inst):
    run("install", ["/bin/bash", inst, "--apply"])
    run("verify", ["/bin/ls", "-la", os.path.join(H, ".claude/skills")])
    run("tests", ["/bin/bash", os.path.join(D, "ALAUDDIN_AI_HOLDING/01_AUTOMATION_LAB/tests/run_all.sh")])
    R["tests"]["out"] = R["tests"]["out"][-400:]
json.dump(R, open(os.path.join(OUT, "holding_install_v1.json"), "w"), ensure_ascii=False, indent=1)
print("OK holding_install_v1", {k: v["rc"] for k, v in R.items()})
