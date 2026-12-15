#!/usr/bin/env bash
# contact_sheet.sh <video> <out.jpg> [cols] [rows] — one tile per second (max cols*rows)
set -euo pipefail
V=$1; O=$2; C=${3:-5}; R=${4:-3}
ffmpeg -v error -y -i "$V" -vf "fps=1,scale=384:-1,tile=${C}x${R}:padding=6:color=0x111111" -frames:v 1 -q:v 3 "$O"
echo "$O"
