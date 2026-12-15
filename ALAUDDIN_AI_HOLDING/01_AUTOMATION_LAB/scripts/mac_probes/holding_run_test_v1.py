# Holding run test v1 — repo'ni yangilaydi (ff-only) va holding_run.py orqali Mac Claude Code'ga kichik BEPUL topshiriq beradi.
# Topshiriq faqat o'qish + bitta markdown yozish ($AGENT_OUT). Pul/nashr/o'chirish yo'q. Claude obunasi ishlatiladi.
import os, subprocess, json
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); D = H + "/AgentOfis/holding"; R = {}
def run(k, cmd, cwd=None, t=900):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=t, cwd=cwd, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    R[k] = {"rc": p.returncode, "out": (p.stdout + p.stderr)[-1500:]}; return p
run("stash", ["git", "stash", "push", "-m", "mac test log"], cwd=D)
run("pull", ["git", "pull", "--ff-only"], cwd=D)
py = H + "/AgentOfis/holding_venv/bin/python"
run("holding_run", [py if os.path.exists(py) else "python3", D + "/ALAUDDIN_AI_HOLDING/01_AUTOMATION_LAB/scripts/holding_run.py",
    "--project", "automation-lab", "--run-id", "lab-20261215-holdingrun-test", "--model", "sonnet", "--max-turns", "10", "--timeout", "800",
    "--task", "STATUS.md va MEMORY.md ni o'qi. Loyiha holati haqida 5 qatorli o'zbekcha xulosani holding_run_xulosa.md fayliga yoz. Boshqa hech narsa qilma."])
json.dump(R, open(os.path.join(OUT, "holding_run_test_v1.json"), "w"), ensure_ascii=False, indent=1)
print("OK holding_run_test_v1", {k: v["rc"] for k, v in R.items()})
