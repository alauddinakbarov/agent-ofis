#!/usr/bin/env bash
set -u; H=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); fail=0
python3 -c "from PIL import Image; Image.new('RGB',(1600,900),(90,90,90)).save('$W/a.png'); Image.new('RGB',(1200,900),(150,120,90)).save('$W/b.png')"
python3 "$H/scripts/compare_sheet.py" "$W/a.png" "$W/b.png" "$W/s.jpg" --h 540 >/dev/null
python3 -c "
from PIL import Image; im=Image.open('$W/s.jpg'); assert im.size==(960+720+72, 540+108), im.size
assert abs(im.getpixel((24+400,24+60+200))[0]-90)<6 and abs(im.getpixel((24+960+24+300,300))[0]-150)<6
print('PASS compare_sheet layout and content')" || fail=1
rm -rf "$W"; exit $fail
