#!/bin/bash
# Renders every shot of tl.py on the Mac: frames -> $OUTD/<shot>/f_0000.png ; finished frames are skipped, so it can be restarted.
cd "$(dirname "$0")"; OUTD=${OUTD:-$HOME/AgentOfis/bny_ev004/frames}; B=/Applications/Blender.app/Contents/MacOS/Blender
export FONT="$PWD/fonts/Montserrat-Black.ttf" SAMPLES=${SAMPLES:-48} RES=${RES:-full}
python3 tl.py | while read s a n; do
  [ -n "$ONLY" ] && [[ " $ONLY " != *" $s "* ]] && continue
  mkdir -p "$OUTD/$s"; have=$(ls "$OUTD/$s" | wc -l); [ $have -ge $n ] && continue
  echo "$(date +%H:%M:%S) $s $n"
  SHOT=$s DUR=$(python3 -c "print($n/30)") FR=${FR:-0-$((n-1))} OUT="$OUTD/$s/f_" $B -b --factory-startup -noaudio -P anim.py < /dev/null > "$OUTD/$s.log" 2>&1 || echo "FAIL $s"
done
echo "$(date +%H:%M:%S) DONE"
