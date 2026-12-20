#!/usr/bin/env bash
# Holding-wide test run: validate every SKILL.md and run every skill's tests. Writes a log to REPORTS/.
set -u; R=$(cd "$(dirname "$0")/../.." && pwd); cd "$R"
# Mac: holding venv (numpy, Pillow) va AgentOfis ffmpeg PATH boshiga qo'yiladi (bo'lsa)
for d in "${HOLDING_VENV:-$HOME/AgentOfis/holding_venv}/bin" "$HOME/AgentOfis/tools/bin" "$HOME/AgentOfis/keyframes/.keyframes/bin"; do [ -d "$d" ] && PATH="$d:$PATH"; done; export PATH
LOG="REPORTS/$(date +%F)_tests_run_all.log"; fail=0
{
echo "== validate_skill (all)"
OWN=$(for d in */.claude/skills/*/; do n=$(basename "$d"); grep -qx "$n" SHARED_SKILLS/external_skills.txt || echo "$d"; done)
python3 SHARED_SKILLS/quality-control/scripts/validate_skill.py SHARED_SKILLS/quality-control $OWN || fail=1
echo "== external skills (frontmatter + references only)"
for n in $(cat SHARED_SKILLS/external_skills.txt); do for d in */.claude/skills/$n/; do
  python3 -c "import re,os,sys;d=sys.argv[1];t=open(d+'SKILL.md').read();fm=re.match(r'^---\n(.*?)\n---\n',t,re.S).group(1);assert re.search(r'^name: *'+os.path.basename(d.rstrip('/'))+'$',fm,re.M) and 'description:' in fm;[os.stat(d+r) for r in re.findall(r'references/[\w.-]+\.md',t)];print('PASS external',d)" "$d" || fail=1; done; done
for t in SHARED_SKILLS/quality-control/tests/run_tests.sh 00_TEMUR/tests/run_tests.sh */.claude/skills/*/tests/run_tests.sh; do
  echo "== $t"; bash "$t" || fail=1
done
echo "== isolation (brendlar aralashmasligi)"
python3 SHARED_SKILLS/quality-control/scripts/isolation_check.py || fail=1
echo "== project memory + CLAUDE.md imports"
for d in 0*_*/; do for f in MEMORY.md brand/brand-card.md; do [ -s "$d$f" ] || { echo "FAIL yo'q: $d$f"; fail=1; }; done
  grep -q "@MEMORY.md" "${d}CLAUDE.md" || { echo "FAIL import yo'q: ${d}CLAUDE.md"; fail=1; }; done; echo "PASS memory/imports"
echo "== install_shared_skills (temp HOME, 2 marta: idempotent)"
TH=$(mktemp -d); CLAUDE_SKILLS_DIR=$TH/s bash SHARED_SKILLS/install_shared_skills.sh --apply >/dev/null
CLAUDE_SKILLS_DIR=$TH/s bash SHARED_SKILLS/install_shared_skills.sh --apply | grep -q "new=0 kept=[1-9]" && echo "PASS install idempotent" || { echo "FAIL install"; fail=1; }
[ -f "$TH/s/quality-control/SKILL.md" ] && echo "PASS shared skill resolves" || { echo "FAIL shared skill"; fail=1; }; rm -rf "$TH"
echo "== Claude Project instructions (bo'limlar, izolyatsiya, maxfiy kalit yo'q)"
python3 01_AUTOMATION_LAB/scripts/build_project_instructions.py >/dev/null && python3 - <<'PY' || fail=1
import json,re,pathlib,sys
reg=json.load(open("00_TEMUR/registry/projects.json"))["projects"]; bad=0
need=["## Brend kartasi","## Agentlar","## Skills","## Dasturlar","## Ish ketma-ketligi","## Topshiriqni ijroga","## Sifat nazorati","## Ruxsatlar"]
for p in reg:
    f=pathlib.Path("INTEGRATIONS/claude_projects")/(p["dir"]+".md"); t=f.read_text()
    miss=[n for n in need if n not in t]
    leak=[x for o in reg if o["dir"]!=p["dir"] for x in o.get("brand_tokens",[]) if x.lower() in t.lower()]
    sec=re.findall(r"(sk-[A-Za-z0-9]{20,}|eyJ[A-Za-z0-9_-]{30,}|AKIA[0-9A-Z]{16})",t)
    ok=not(miss or leak or sec) and len(t)<12000
    bad+=not ok; print(("PASS" if ok else "FAIL"),f.name,miss,leak,len(sec))
sys.exit(1 if bad else 0)
PY
echo "== mac_job_helpers + mac_job lint"
TJ=$(mktemp -d); mkdir -p "$TJ/fr" "$TJ/out"; python3 - "$TJ" <<'PY' || fail=1
import os,sys; t=sys.argv[1]
from PIL import Image
for i in range(10): Image.new("RGB",(64,96),(i*20,90,200)).save(f"{t}/fr/f{i:04d}.png")
os.environ["AGENT_OUT"]=t+"/out"; open(t+"/out/zero.bin","w").close()
exec(open("01_AUTOMATION_LAB/scripts/mac_lib/mac_job_helpers.py").read())
finish("t",log="x",frames_dir=t+"/fr",files=[t+"/fr/f0001.png"])
o=sorted(os.listdir(t+"/out")); ok="hisobot.txt" in o and "zero.bin" not in o and all(os.path.getsize(t+"/out/"+f)>0 for f in o)
print("PASS helpers" if ok else "FAIL helpers", o); sys.exit(0 if ok else 1)
PY
printf 'import subprocess\nsubprocess.run(["git","push"])\n' > "$TJ/bad.py"
python3 01_AUTOMATION_LAB/.claude/skills/automation-lab-engineer/scripts/mac_job.py --dastur python --script "$TJ/bad.py" --fayl x --run-id t 2>&1 | grep -q "git push" && echo "PASS lint git push" || { echo "FAIL lint git push"; fail=1; }
grep -q "kutilmoqda" INTEGRATIONS/claude_projects/04_BU_NIMADAN_YASALGAN.md && echo "PASS mac rules in instructions" || { echo "FAIL mac rules"; fail=1; }
rm -rf "$TJ"
echo "== RESULT: $([ $fail -eq 0 ] && echo ALL PASS || echo FAILURES)"
} 2>&1 | tee "$LOG"; grep -q "ALL PASS" "$LOG"
