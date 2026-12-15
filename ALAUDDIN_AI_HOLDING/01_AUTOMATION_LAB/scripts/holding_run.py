#!/usr/bin/env python3
"""Holding runner: topshiriqni Mac'dagi Claude Code'ga (headless, `claude -p`) loyiha papkasida, loyiha skill'lari bilan beradi.
Claude Project → n8n mac_navbat (python job) → shu skript → Claude Code → natija $AGENT_OUT → Google Drive.

Xavfsizlik (o'zgarmas):
- Faqat ruxsat etilgan vositalar (ALLOWED). Diqqat: python ruxsat etilgani uchun DENIED to'liq to'siq emas — asosiy himoya prompt qoidalari, alohida ish papkasi va egasi tasdig'i. O'chirish, git push, tarmoqqa yuklash, nashr va MCP vositalari taqiqlangan (DENIED).
- Prompt pul sarflash, pullik generatsiya, nashr, fayl o'chirishni taqiqlaydi; kerak bo'lsa "ruxsat kerak" deb to'xtaydi.
- Bitta job = bitta run_id; natija va hisobot $AGENT_OUT ga yoziladi.
Ishlatish:
  holding_run.py --project bu-nimadan-yasalgan --run-id bny-20261215-1200-x --task "..." [--max-turns 40] [--dry-run]
"""
import argparse, json, os, pathlib, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[2]
CLAUDE = os.environ.get("CLAUDE_BIN", os.path.expanduser("~/.local/bin/claude"))
ALLOWED = ["Read", "Write", "Edit", "Glob", "Grep", "Skill", "TodoWrite",
           "Bash(python3:*)", "Bash(python:*)", "Bash(bash ../01_AUTOMATION_LAB/tests/run_all.sh)", "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)",
           "Bash(mkdir:*)", "Bash(cp:*)", "Bash(ffmpeg:*)", "Bash(ffprobe:*)", "Bash(node:*)", "Bash(npx remotion:*)",
           "Bash(/Applications/Blender.app/Contents/MacOS/Blender:*)", "Bash(/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd:*)",
           "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)"]
DENIED = ["Bash(rm:*)", "Bash(rmdir:*)", "Bash(mv:*)", "Bash(git push:*)", "Bash(git reset:*)", "Bash(curl:*)", "Bash(wget:*)",
          "Bash(sudo:*)", "Bash(open:*)", "WebFetch", "mcp__*"]

PROMPT = """Sen Alauddin AI Holding'ning «{name}» loyihasi agentisan. Ish papkasi: {dir}. Avval CLAUDE.md, MEMORY.md, brand/brand-card.md va loyiha skill'i `{skill}` ni o'qi va ularga qat'iy amal qil.
run_id: {rid}
TOPSHIRIQ: {task}

Qoidalar: pul sarflama, pullik API/generatsiya chaqirma, hech narsani joylama (nashr qilma), fayl o'chirma yoki ko'chirma, maxfiy kalitni yozma.
Agar topshiriq shulardan birini talab qilsa — bajarmasdan to'xta va hisobotda "ruxsat_kerak" ga nima, qaysi vosita, taxminiy narxini yoz.
Natija fayllarini `{out}` papkasiga saqla. Sifatni `quality-control` skill'i bilan tekshir (render bo'lmasa "tayyor" dema).
Eng oxirida faqat bitta JSON qaytar: {{"run_id": "{rid}", "holat": "tayyor|xato|ruxsat_kerak", "natijalar": [fayl nomlari], "qc": "PASS|FAIL|yo'q", "ruxsat_kerak": "", "izoh": "qisqa o'zbekcha"}}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True); ap.add_argument("--run-id", required=True); ap.add_argument("--task", required=True)
    ap.add_argument("--max-turns", type=int, default=40); ap.add_argument("--timeout", type=int, default=3300)
    ap.add_argument("--model", default=None, help="masalan: sonnet, opus, haiku (bo'sh = Claude Code standarti)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    reg = {p["id"]: p for p in json.loads((ROOT / "00_TEMUR/registry/projects.json").read_text())["projects"]}
    if a.project not in reg:
        sys.exit(f"noma'lum loyiha: {a.project}")
    p = reg[a.project]
    out = pathlib.Path(os.environ.get("AGENT_OUT", ROOT / p["dir"] / "output" / a.run_id)).resolve()
    prompt = PROMPT.format(name=p["name"], dir=p["dir"], skill=p["skill"], rid=a.run_id, task=a.task, out=out)
    cmd = [CLAUDE, "-p", prompt, "--output-format", "json", "--max-turns", str(a.max_turns),
           "--permission-mode", "acceptEdits", "--add-dir", str(out),
           "--allowedTools", *ALLOWED, "--disallowedTools", *DENIED]
    if a.model:
        cmd[3:3] = ["--model", a.model]
    rep = {"run_id": a.run_id, "project": a.project, "cwd": str(ROOT / p["dir"]), "out": str(out), "allowed": ALLOWED, "denied": DENIED}
    if a.dry_run:
        rep["cmd_head"] = cmd[:2] + ["<prompt>"] + cmd[3:9]; print(json.dumps(rep, ensure_ascii=False, indent=1)); return 0
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    env = dict(os.environ)
    for d in [os.path.expanduser("~/AgentOfis/holding_venv/bin"), os.path.expanduser("~/AgentOfis/keyframes/.keyframes/bin"), os.path.expanduser("~/AgentOfis/tools/bin"), "/usr/local/bin", "/opt/homebrew/bin"]:
        if os.path.isdir(d): env["PATH"] = d + ":" + env.get("PATH", "")
    try:
        r = subprocess.run(cmd, cwd=ROOT / p["dir"], capture_output=True, text=True, timeout=a.timeout, env=env)
        rep.update(rc=r.returncode, sec=round(time.time() - t0, 1))
        try:
            j = json.loads(r.stdout); rep["claude"] = {k: j.get(k) for k in ("result", "num_turns", "total_cost_usd", "is_error", "subtype")}
        except Exception:
            rep["stdout_tail"] = r.stdout[-2000:]
        rep["stderr_tail"] = r.stderr[-1500:]
    except subprocess.TimeoutExpired:
        rep.update(rc=-1, err="timeout", sec=a.timeout)
    (out / f"holding_run_{a.run_id}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    print("HOLDING_RUN", a.run_id, rep.get("rc"))
    return 0 if rep.get("rc") == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
