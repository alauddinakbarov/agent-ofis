#!/usr/bin/env bash
# Self-test: generate a good and a bad image, check verdicts; lint this skill.
set -u
H=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d)
python3 - "$T" <<'PY'
import sys, numpy as np
from PIL import Image
t=sys.argv[1]; h,w=2160,3840
y,x=np.mgrid[0:h,0:w]
g=(0.05+0.6*np.exp(-((x-w/2)**2+(y-h/2)**2)/(2*(w/5)**2)))
chk=((x//40+y//40)%2)*0.25*(abs(x-w/2)<w/4)*(abs(y-h/2)<h/4)
img=np.clip(np.stack([g+chk]*3,-1)*np.array([1,0.95,0.9]),0,1)
Image.fromarray((img*255).astype('uint8')).save(t+'/good.png')
Image.fromarray(np.full((1080,1920,3),255,'uint8')).save(t+'/bad.png')
PY
fail=0
python3 "$H/scripts/qc_check.py" image "$T/good.png" --profile hero-4k >/dev/null; [ $? -eq 0 ] && echo "PASS good image" || { echo "FAIL good image"; fail=1; }
python3 "$H/scripts/qc_check.py" image "$T/bad.png" --profile hero-4k >/dev/null; [ $? -eq 1 ] && echo "PASS bad image rejected" || { echo "FAIL bad image not rejected"; fail=1; }
python3 "$H/scripts/qc_check.py" image "$T/missing.png" >/dev/null; [ $? -eq 2 ] && echo "PASS missing file -> exit 2" || { echo "FAIL missing"; fail=1; }
ffmpeg -v error -f lavfi -i testsrc2=s=1080x1920:r=30:d=12 -pix_fmt yuv420p "$T/v.mp4" && \
python3 "$H/scripts/qc_check.py" video "$T/v.mp4" --profile pilot >/dev/null; [ $? -eq 0 ] && echo "PASS video pilot" || { echo "FAIL video"; fail=1; }
python3 "$H/scripts/validate_skill.py" "$H" || fail=1
rm -rf "$T"; exit $fail
