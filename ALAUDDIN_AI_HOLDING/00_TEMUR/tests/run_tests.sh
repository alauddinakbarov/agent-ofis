#!/usr/bin/env bash
# TEMUR self-test in a throwaway copy of the workspace (never touches real runs).
set -u
SRC=$(cd "$(dirname "$0")/../.." && pwd); W=$(mktemp -d); cp -r "$SRC/00_TEMUR" "$SRC/REPORTS" "$W/" 2>/dev/null
for d in $(python3 -c "import json;print(' '.join(p['dir'] for p in json.load(open('$SRC/00_TEMUR/registry/projects.json'))['projects']))"); do mkdir -p "$W/$d"; touch "$W/$d/TASKS.md" "$W/$d/STATUS.md"; done
rm -rf "$W/00_TEMUR/runs"; mkdir -p "$W/00_TEMUR/runs" "$W/REPORTS"; T="$W/00_TEMUR/scripts/temur.py"; fail=0
ok(){ if [ "$1" = "$2" ]; then echo "PASS $3"; else echo "FAIL $3 (got '$1' want '$2')"; fail=1; fi; }
ok "$(python3 $T route 'Kompyuter yigʻish videosi kerak' | python3 -c 'import json,sys;print(json.load(sys.stdin)["project_id"])')" bu-nimadan-yasalgan "route PC video"
ok "$(python3 $T route 'Hasan va Husan non epizodi' | python3 -c 'import json,sys;print(json.load(sys.stdin)["project_id"])')" hasan-va-aka-ukalar "route Hasan"
ok "$(python3 $T route 'n8n workflow xatosi' | python3 -c 'import json,sys;print(json.load(sys.stdin)["project_id"])')" automation-lab "route n8n"
python3 $T new --project nope --title x --criteria y >/dev/null 2>&1; ok $? 1 "unknown project rejected"
python3 $T new --project 1618-frames --title x >/dev/null 2>&1; ok $? 1 "no criteria rejected"
R=$(python3 $T new --project bu-nimadan-yasalgan --title "Test hero" --input res=4K --criteria "fayl bor" --approval "pullik ovoz|5 USD")
python3 $T validate $R >/dev/null; ok $? 0 "schema valid"
python3 $T status $R done >/dev/null; ok $? 1 "done without evidence rejected"
echo x > "$W/out.txt"; python3 $T output $R "$W/out.txt" >/dev/null; python3 $T meet $R 0 --evidence "out.txt mavjud" >/dev/null
python3 $T status $R done >/dev/null; ok $? 1 "done with pending approval rejected"
python3 $T approve $R 0 granted >/dev/null; python3 $T status $R done >/dev/null; ok $? 0 "done after evidence+approval"
echo '{"verdict":"FAIL"}' > "$W/q.json"; R2=$(python3 $T new --project nega-shunday --title "qc test" --criteria c)
python3 $T output $R2 "$W/out.txt" --qc "$W/q.json" >/dev/null; python3 $T meet $R2 0 --evidence e >/dev/null
python3 $T gate $R2 >/dev/null; ok $? 1 "QC FAIL blocks gate"
python3 $T report $R >/dev/null; ls "$W/REPORTS/"*"$R"*.md >/dev/null 2>&1; ok $? 0 "report written"
grep -q "$R" "$W/04_BU_NIMADAN_YASALGAN/TASKS.md"; ok $? 0 "TASKS.md appended"
J='import json,sys;d=json.load(sys.stdin);print('
ok "$(python3 $T plan 'Hasan qoshigi uchun ElevenLabs ovoz' | python3 -c "$J"'"voice" in d["approval_required"])')" True "plan: pullik ovoz tasdiq talab qiladi"
ok "$(python3 $T plan 'Instagramga joylash' --project nega-shunday | python3 -c "$J"'"publish" in d["approval_required"])')" True "plan: nashr tasdiq talab qiladi"
ok "$(python3 $T plan 'Twinmotion render' --project sxf-house | python3 -c "$J"'[u["id"] for u in d["unavailable"]])')" "['twinmotion']" "plan: yo'q vosita yashirilmaydi"
ok "$(python3 $T plan 'Blender render' --project bu-nimadan-yasalgan | python3 -c "$J"'d["project_skill"])')" bu-nimadan-yasalgan-production "plan: loyiha skill'i"
ok "$(python3 $T intake 'FreeCAD chizma' --project ai-architecture | python3 -c "$J"'sorted(d)==sorted(["project_id","run_id","manba","topshiriq","ijrochi","skill","holat","tasdiq","acceptance_criteria","natija","izoh"]))')" True "intake: jadval ustunlari"
rm -rf "$W"; exit $fail
