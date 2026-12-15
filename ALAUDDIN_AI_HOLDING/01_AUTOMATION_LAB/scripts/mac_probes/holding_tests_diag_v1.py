# Holding testlari Mac'da: faqat FAIL qatorlari va muhit (python versiya, numpy/PIL bormi). Faqat o'qish/test.
import os, subprocess, json, sys
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); D = os.path.join(H, "AgentOfis/holding/ALAUDDIN_AI_HOLDING")
p = subprocess.run(["/bin/bash", D + "/01_AUTOMATION_LAB/tests/run_all.sh"], capture_output=True, text=True, timeout=600)
lines = (p.stdout + p.stderr).splitlines()
bad = [l for l in lines if any(k in l for k in ("FAIL", "Error", "error", "not found", "No module", "Traceback", "command not found"))]
ctx = [lines[max(0, i-2):i+1] for i, l in enumerate(lines) if "FAIL" in l][:15]
env = {c: subprocess.run(["/bin/bash", "-lc", c], capture_output=True, text=True).stdout.strip()[:200] for c in
       ["python3 --version", "python3 -c 'import numpy,PIL;print(numpy.__version__, PIL.__version__)' 2>&1", "bash --version | head -1", "which ffprobe convert magick 2>&1"]}
json.dump({"rc": p.returncode, "fail_lines": bad[:60], "fail_context": ctx, "env": env, "sections": [l for l in lines if l.startswith("==")]},
          open(os.path.join(OUT, "holding_tests_diag_v1.json"), "w"), ensure_ascii=False, indent=1)
print("OK diag", p.returncode, len(bad))
