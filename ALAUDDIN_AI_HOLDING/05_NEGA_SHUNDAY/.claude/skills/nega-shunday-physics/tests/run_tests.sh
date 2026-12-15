#!/usr/bin/env bash
set -u; H=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); fail=0
python3 "$H/scripts/paper_grid.py" "$W/p.png" --guides >/dev/null && python3 - "$W/p.png" <<'PY' || fail=1
import sys; from PIL import Image; im=Image.open(sys.argv[1]).convert("RGB")
assert im.size==(1080,1920), im.size
r,g,b=im.getpixel((567,127)); assert r>230 and g>225, (r,g,b)   # paper tone
assert im.getpixel((65,1000))[0]>150 and im.getpixel((65,1000))[1]<80  # red guide at side margin
print("PASS paper_grid size/colour/guides")
PY
rm -rf "$W"; exit $fail
