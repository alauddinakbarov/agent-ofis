#!/usr/bin/env bash
# Holding-wide test run: validate every SKILL.md and run every skill's tests. Writes a log to REPORTS/.
set -u; R=$(cd "$(dirname "$0")/../.." && pwd); cd "$R"; LOG="REPORTS/$(date +%F)_tests_run_all.log"; fail=0
{
echo "== validate_skill (all)"
python3 SHARED_SKILLS/quality-control/scripts/validate_skill.py SHARED_SKILLS/quality-control */.claude/skills/*/ || fail=1
for t in SHARED_SKILLS/quality-control/tests/run_tests.sh 00_TEMUR/tests/run_tests.sh */.claude/skills/*/tests/run_tests.sh; do
  echo "== $t"; bash "$t" || fail=1
done
echo "== RESULT: $([ $fail -eq 0 ] && echo ALL PASS || echo FAILURES)"
} 2>&1 | tee "$LOG"; grep -q "ALL PASS" "$LOG"
