#!/usr/bin/env bash
# Holding-wide test run: validate every SKILL.md and run every skill's tests. Writes a log to REPORTS/.
set -u; R=$(cd "$(dirname "$0")/../.." && pwd); cd "$R"; LOG="REPORTS/$(date +%F)_tests_run_all.log"; fail=0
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
echo "== RESULT: $([ $fail -eq 0 ] && echo ALL PASS || echo FAILURES)"
} 2>&1 | tee "$LOG"; grep -q "ALL PASS" "$LOG"
