#!/usr/bin/env python3
"""Split narration into chunk boundaries at pauses (ffmpeg silencedetect).

  silence_timing.py voice.mp3 [--noise -32dB] [--min 0.18]  -> JSON [{start,end}] speech segments
If no file is given timing must be estimated — say so in the report.
"""
import argparse, json, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("audio"); ap.add_argument("--noise", default="-32dB"); ap.add_argument("--min", type=float, default=0.18)
a = ap.parse_args()
err = subprocess.run(["ffmpeg", "-v", "info", "-i", a.audio, "-af", f"silencedetect=n={a.noise}:d={a.min}", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()[2]) + 60 * int(re.search(r"Duration: (\d+):(\d+)", err).group(2))
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
segs, t = [], 0.0
for s_, e_ in zip(starts, ends + [dur] * (len(starts) - len(ends))):
    if s_ - t > 0.05:
        segs.append({"start": round(t, 3), "end": round(s_, 3)})
    t = e_
if dur - t > 0.05:
    segs.append({"start": round(t, 3), "end": round(dur, 3)})
print(json.dumps(segs))
