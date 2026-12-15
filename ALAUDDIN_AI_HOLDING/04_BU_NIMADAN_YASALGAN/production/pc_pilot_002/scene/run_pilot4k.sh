#!/bin/bash
# full 13 s pilot at 3840x2160, 64 samples + OIDN; resumable
D=/Users/alauddin/AgentOfis/bny_pilot002
mkdir -p $D/pilot4k
rm -f $D/renders/pilot4k_done.txt
start=$(date +%s)
MODE=anim RES=4k SAMPLES=64 FRAMES=1-390 OUT=$D/pilot4k/f_ '/Volumes/Blender/Blender.app/Contents/MacOS/Blender' -b --factory-startup -P $D/scene/pilot002.py > $D/renders/pilot4k.log 2>&1
echo "DONE $(( $(date +%s) - start )) s" > $D/renders/pilot4k_done.txt
