#!/usr/bin/env bash
set -u; H=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); fail=0
ok(){ [ "$1" = "$2" ] && echo "PASS $3" || { echo "FAIL $3"; fail=1; }; }
cat > "$W/good.json" <<'J'
{"floor":1,"height_m":3.1,"walls":[{"a":[0,0],"b":[10,0],"t":0.3,"kind":"exterior"},{"a":[10,0],"b":[10,8],"t":0.3,"kind":"exterior"},{"a":[5,0],"b":[5,8],"t":0.12,"kind":"interior"}],
 "openings":[{"wall":0,"at":2,"w":1.5,"h":1.5,"sill":0.9,"kind":"window"}],"outline":[[0,0],[10,0],[10,8],[0,8]]}
J
cat > "$W/bad.json" <<'J'
{"walls":[{"a":[0,0],"b":[1000,0],"t":3,"kind":"exterior"},{"a":[0,0],"b":[4,0],"t":0.1,"kind":"parapet"}],
 "openings":[{"wall":1,"at":3,"w":2,"h":1.5,"sill":0.9,"kind":"window"}],"outline":[[0,0],[0,8],[10,8],[10,0]]}
J
python3 "$H/scripts/plan_check.py" "$W/good.json" | grep -q "maydon: 80.00"; ok $? 0 "good plan passes, area 80 m2"
N=$(python3 "$H/scripts/plan_check.py" "$W/bad.json" | grep -c "  "); [ "$N" -ge 5 ]; ok $? 0 "bad plan: >=5 problems found ($N)"
rm -rf "$W"; exit $fail
