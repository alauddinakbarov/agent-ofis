#!/usr/bin/env bash
set -u; H=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); fail=0
ok(){ [ "$1" = "$2" ] && echo "PASS $3" || { echo "FAIL $3"; fail=1; }; }
python3 -c "from PIL import Image; Image.new('RGB',(1080,1920),(20,30,60)).save('$W/i.png')"
python3 "$H/scripts/phi_grid.py" "$W/i.png" "$W/o.png" | grep -q "(413, 733)"; ok $? 0 "phi intersections correct (1080/phi^2=412.5)"
[ -s "$W/o.png" ]; ok $? 0 "overlay written"
python3 "$H/scripts/queue_row.py" --title T --kind REELS --media https://x/y.mp4 --at 2026-12-20T14:00:00Z --model "Veo 3.1" | grep -q "idea & words: Claude"; ok $? 0 "caption has AI disclosure"
python3 "$H/scripts/queue_row.py" --title T --kind REELS --media https://x/y.mp4 --at 2026-12-20T14:00:00Z >/dev/null; ok $? 1 "REELS without model rejected"
python3 "$H/scripts/queue_row.py" --title T --kind STORY_IMAGE --media http://x --at 2026-12-20T14:00:00 >/dev/null; ok $? 1 "http + naive time rejected"
rm -rf "$W"; exit $fail
