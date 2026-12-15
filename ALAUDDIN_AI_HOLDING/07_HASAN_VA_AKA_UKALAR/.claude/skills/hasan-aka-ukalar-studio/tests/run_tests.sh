#!/usr/bin/env bash
set -u; H=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); fail=0
ok(){ [ "$1" = "$2" ] && echo "PASS $3" || { echo "FAIL $3"; fail=1; }; }
python3 -c "
from PIL import Image, ImageDraw
im=Image.new('RGB',(640,360),(255,244,224)); d=ImageDraw.Draw(im); d.rectangle([0,0,300,360],fill=(244,185,62)); d.ellipse([350,80,550,280],fill=(79,163,224)); im.save('$W/good.png')
Image.new('RGB',(640,360),(200,0,200)).save('$W/bad.png')"
python3 "$H/scripts/brand_check.py" "$W/good.png" >/dev/null; ok $? 0 "brand palette frame passes"
python3 "$H/scripts/brand_check.py" "$W/bad.png" >/dev/null; ok $? 1 "off-brand magenta fails"
python3 "$H/scripts/storyboard.py" --song-seconds 30 --out "$W/s.csv" >/dev/null
python3 - "$W/s.csv" <<'PY' && echo "PASS storyboard timing (>=2s, covers song)" || { echo "FAIL storyboard"; exit 1; }
import csv,sys; r=list(csv.DictReader(open(sys.argv[1])))
assert r[0]['plan']=='zastavka' and float(r[-1]['end'])==30.0
assert all(float(x['end'])-float(x['start'])>=2 for x in r)
PY
[ $? -eq 0 ] || fail=1
python3 "$H/scripts/storyboard.py" --song-seconds 30 --shot 1 --out "$W/x.csv" >/dev/null 2>&1; ok $? 1 "shot <2s rejected"
rm -rf "$W"; exit $fail
