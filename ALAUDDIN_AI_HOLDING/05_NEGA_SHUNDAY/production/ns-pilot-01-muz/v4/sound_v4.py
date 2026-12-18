"""NS v4 ovoz miksi: diktor (Davronbek) + musiqa (ElevenLabs music v2.5, diktor ostida pasayadi) + ElevenLabs SFX v3.
Ishga tushirish: python3 sound_v4.py AUDIO_DIR OUT.wav
SFX vaqtlari kadr kesimlari (shots_v4.json) va fizik voqealardan: S1 muz suvga urilishi t = sqrt(2*0,04/9,81)/0,35 = 0,26 s,
S2 tosh t = 1,96 + sqrt(2*0,04/9,81)/0,25 = 2,32 s. Yakun: -14 LUFS (ikki bosqichli loudnorm), true peak -1,5 dBTP.
"""
import json, os, subprocess, sys

A = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/nega-shunday/v4/audio"
OUT = sys.argv[2] if len(sys.argv) > 2 else "mix_v4.wav"
DUR = 55.0
# (fayl, boshlanish s, dB, davomiylik s yoki None)
CUES = [
    ("ice_drop_glass", 0.18, -3, None), ("whoosh_soft", 1.80, -12, None),
    ("stone_plunk", 2.26, -4, None), ("bubbles_rise", 2.70, -12, 1.6),
    ("ice_crack", 4.30, -9, None), ("ice_clink", 4.75, -13, None),
    ("ice_clink", 5.70, -11, None), ("whoosh_soft", 7.15, -13, None),
    ("arctic_amb", 7.32, -13, 4.18), ("iceberg_creak", 7.90, -11, None),
    ("underwater_amb", 9.16, -13, 3.88), ("bubbles_rise", 11.50, -13, 1.5), ("counter_tick", 11.60, -11, None),
    ("whoosh_zoom", 13.00, -6, None), ("ui_pop", 15.80, -10, None), ("ui_pop", 16.30, -10, None),
    ("molecule_plinks", 17.64, -11, None), ("molecule_plinks", 19.84, -12, 2.0),
    ("freeze_shimmer", 21.92, -8, None), ("lattice_snaps", 23.84, -8, None), ("lattice_snaps", 25.50, -11, None),
    ("whoosh_soft", 26.85, -13, None), ("counter_tick", 28.95, -10, None), ("ui_pop", 30.40, -10, None),
    ("scale_creak", 31.84, -6, None), ("counter_tick", 33.80, -9, None),
    ("pencil_sketch", 35.80, -8, None), ("ice_bob_slosh", 37.90, -11, None), ("whoosh_soft", 40.40, -13, None),
    ("ui_pop", 43.20, -10, None), ("ice_bob_slosh", 45.12, -6, None), ("reveal_ding", 46.90, -7, None),
    ("frozen_lake_amb", 48.04, -11, 3.92), ("ice_crack", 50.10, -8, None), ("bubbles_rise", 50.40, -13, 1.5),
    ("ui_pop", 52.00, -8, None),
]
MUSIC = "musiqa_1.mp3"

def ff(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y"] + args, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stderr

inputs = ["-i", os.path.join(A, "diktor_v4.mp3"), "-i", os.path.join(A, MUSIC)]
for f, *_ in CUES: inputs += ["-i", os.path.join(A, f + ".mp3")]
# diktor: dinamik loudnorm oxirini (~2,7 s) kesib yuborardi -> o'lchab, chiziqli kuchaytirish + apad
_vs = ff(["-i", os.path.join(A, "diktor_v4.mp3"), "-af", "loudnorm=I=-16:TP=-2:LRA=7:print_format=json", "-f", "null", "-"])
_vj = json.loads(_vs[_vs.rindex("{"):_vs.rindex("}") + 1])
VO_GAIN = -16.0 - float(_vj["input_i"])
fc = ["[0:a]aresample=48000,volume=%.2fdB,alimiter=limit=0.79,apad=whole_dur=%.2f,asplit=2[vo][sc]" % (VO_GAIN, DUR),
      "[1:a]aresample=48000,volume=-9dB,afade=t=in:d=0.6,afade=t=out:st=%.2f:d=2.0,atrim=0:%.2f[mu0]" % (DUR - 2.0, DUR),
      "[mu0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450:makeup=1[mu]"]
lab = []
for i, (f, t, db, d) in enumerate(CUES):
    tr = "atrim=0:%.2f,afade=t=out:st=%.2f:d=0.4," % (d, max(0, d - 0.4)) if d else ""
    fc.append("[%d:a]aresample=48000,%svolume=%ddB,adelay=%d|%d[s%d]" % (i + 2, tr, db, int(t * 1000), int(t * 1000), i))
    lab.append("[s%d]" % i)
fc.append("[vo][mu]%samix=inputs=%d:normalize=0:duration=longest,atrim=0:%.2f,apad=whole_dur=%.2f[mx]" % ("".join(lab), len(lab) + 2, DUR, DUR))
tmp = OUT + ".pre.wav"
ff(inputs + ["-filter_complex", ";".join(fc), "-map", "[mx]", "-ac", "2", "-ar", "48000", tmp])
st = ff(["-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"])
js = json.loads(st[st.rindex("{"):st.rindex("}") + 1])
ff(["-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true" %
    (js["input_i"], js["input_tp"], js["input_lra"], js["input_thresh"], js["target_offset"]), "-ar", "48000", OUT])
os.remove(tmp)
print(ff(["-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"]).split("Summary:")[-1])
