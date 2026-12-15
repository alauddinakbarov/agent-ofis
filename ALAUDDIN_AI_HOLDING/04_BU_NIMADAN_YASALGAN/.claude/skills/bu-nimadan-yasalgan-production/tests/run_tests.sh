#!/usr/bin/env bash
set -u; H=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); fail=0
ok(){ [ "$1" = "$2" ] && echo "PASS $3" || { echo "FAIL $3"; fail=1; }; }
# speech 0-1s, silence 1-1.6s, speech 1.6-2.6s
ffmpeg -v error -f lavfi -i "sine=f=220:d=1" -f lavfi -i "anullsrc=r=44100:cl=mono:d=0.6" -f lavfi -i "sine=f=330:d=1" \
  -filter_complex "[0][1][2]concat=n=3:v=0:a=1" "$W/v.wav"
N=$(python3 "$H/scripts/silence_timing.py" "$W/v.wav" | python3 -c 'import json,sys;print(len(json.load(sys.stdin)))'); ok "$N" 2 "silence_timing finds 2 segments"
ffmpeg -v error -f lavfi -i testsrc2=s=1080x1920:r=30:d=6 -pix_fmt yuv420p "$W/t.mp4"
bash "$H/scripts/contact_sheet.sh" "$W/t.mp4" "$W/s.jpg" >/dev/null && [ -s "$W/s.jpg" ]; ok $? 0 "contact_sheet created"
rm -rf "$W"; exit $fail
