#!/usr/bin/env bash
set -u; H=$(cd "$(dirname "$0")/.." && pwd); LAB=$(cd "$H/../../.." && pwd); W=$(mktemp -d); fail=0
ok(){ [ "$1" = "$2" ] && echo "PASS $3" || { echo "FAIL $3"; fail=1; }; }
mkdir -p "$W/ws/00_TEMUR/registry"; cp "$LAB/../00_TEMUR/registry/projects.json" "$W/ws/00_TEMUR/registry/"
python3 "$LAB/scripts/bootstrap_workspace.py" --root "$W/ws" | grep -q STRUCTURE_OK; ok $? 0 "bootstrap creates structure"
echo "MY NOTES" > "$W/ws/02_SXF_HOUSE/STATUS.md"
OUT=$(python3 "$LAB/scripts/bootstrap_workspace.py" --root "$W/ws"); echo "$OUT" | grep -q "created=0"; ok $? 0 "bootstrap idempotent"
grep -q "MY NOTES" "$W/ws/02_SXF_HOUSE/STATUS.md"; ok $? 0 "existing file preserved"
printf 'import os\nopen(os.environ["AGENT_OUT"]+"/a.txt","w").write("x")\n' > "$W/good.py"
python3 "$H/scripts/mac_job.py" --dastur python --script "$W/good.py" --fayl a.txt --run-id t | python3 -c 'import json,sys;json.load(sys.stdin)'; ok $? 0 "mac_job good script -> JSON"
printf 'print(1)\n' > "$W/bad.py"; python3 "$H/scripts/mac_job.py" --dastur python --script "$W/bad.py" --fayl a --run-id t >/dev/null; ok $? 1 "mac_job rejects no AGENT_OUT"
printf 'import os\napi_key="abcdefghijkl"\nos.environ["AGENT_OUT"]\n' > "$W/sec.py"; python3 "$H/scripts/mac_job.py" --dastur python --script "$W/sec.py" --fayl a --run-id t >/dev/null; ok $? 1 "mac_job rejects secret"
python3 "$LAB/scripts/check_stack.py" | grep -q ffmpeg; ok $? 0 "check_stack runs"
rm -rf "$W"; exit $fail
