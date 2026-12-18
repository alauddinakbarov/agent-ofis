"""NS03 popkorn ovoz miksi: diktor (Davronbek, atempo 1.03) + musiqa (ElevenLabs music v2.5, diktor ostida pasayadi) + ElevenLabs SFX v3.
Ishga tushirish: python3 sound.py AUDIO_DIR OUT.wav   (AUDIO_DIR: diktor_v1.mp3, musiqa.mp3, sfx/*.mp3)
SFX vaqtlari: shots.json kesimlari + ns05.py dagi voqea kadrlari (t = shot.start + (kadr-1)/30).
S20 ataylab jim: maqola bo'yicha yoriqning o'zi ovoz bermaydi. Yakun: -14 LUFS (ikki bosqichli loudnorm, linear), TP -1.5 dBTP.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/nega-shunday/03-popkorn/audio"
OUT = sys.argv[2] if len(sys.argv) > 2 else "mix_03.wav"
SH = {s["shot"]: s for s in json.load(open(os.path.join(HERE, "shots.json")))["shots"]}
DUR = json.load(open(os.path.join(HERE, "shots.json")))["total_frames"] / 30.0

def T(shot, f=1):
    return SH[shot]["start"] + (f - 1) / 30.0

# (fayl, boshlanish s, dB, davomiylik s yoki None)
CUES = [
    ("pop_single", T("S1", 4) - 0.03, -3, None), ("steam_hiss", T("S1", 6), -14, None),
    ("steam_hiss", T("S2", 2), -15, None),
    ("pan_sizzle", T("S3"), -17, 2.0), ("pop_single", T("S3", 48) - 0.03, -9, None),
    ("pan_sizzle", T("S7"), -15, 1.0), ("gauge_tick", T("S7", 3), -13, None),
    ("boil_bubbles", T("S8a"), -10, 1.8), ("boil_bubbles", T("S8b"), -13, 1.6),
    ("gauge_tick", T("S9a", 2), -12, None), ("gauge_tick", T("S9b", 2), -10, None), ("gauge_tick", T("S10", 8), -14, None),
    ("shell_crack", T("S11", 44), -6, None),
    ("pop_single", T("S12a", 2) - 0.03, -6, None), ("steam_hiss", T("S12a", 4), -13, None),
    ("gauge_tick", T("S14b", 3), -13, None),
    ("spring_bounce", T("S15", 8), -8, None),
    ("steam_hiss", T("S16", 3), -9, None),
    ("spring_bounce", T("S18", int(SH["S18"]["frames"] * 0.55)), -8, None),
    ("pop_single", T("S19", 2) - 0.03, -10, None),
    # S20: jim (yoriq ovozsiz)
    ("steam_hiss", T("S21a", 4), -8, None),
    ("pop_single", T("S21b", 1), -3, None), ("steam_hiss", T("S21b", 2), -11, None),
    ("shell_crack", T("S22", 2), -12, None), ("steam_hiss", T("S22", 34), -9, None),
    ("popcorn_pan", T("S23"), -6, SH["S23"]["end"] - SH["S23"]["start"] + 0.3), ("pan_sizzle", T("S23"), -16, 2.3),
    ("boil_bubbles", T("S24a"), -11, 1.4),
    ("pop_single", T("S24b", 6) - 0.03, -4, None), ("steam_hiss", T("S24b", 8), -12, None),
    ("popcorn_pan", T("S25a"), -14, 1.3),
]
MUSIC = "musiqa.mp3"
VO = "diktor_v1.mp3"

def ff(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y"] + args, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stderr

def src(f):
    return os.path.join(A, f) if f in (VO, MUSIC) else os.path.join(A, "sfx", f + ".mp3")

inputs = ["-i", src(VO), "-i", src(MUSIC)]
for f, *_ in CUES: inputs += ["-i", src(f)]
# musiqa o'zi ~56 s da tugaydi -> atempo 0.94 bilan tabiiy yakuni logo kadriga (S26) tushadi
# diktor: chiziqli kuchaytirish (dinamik loudnorm oxirini kesadi — 18-dek saboq)
_vs = ff(["-i", src(VO), "-af", "loudnorm=I=-16:TP=-2:LRA=7:print_format=json", "-f", "null", "-"])
_vj = json.loads(_vs[_vs.rindex("{"):_vs.rindex("}") + 1])
VO_GAIN = -16.0 - float(_vj["input_i"])
fc = ["[0:a]aresample=48000,volume=%.2fdB,alimiter=limit=0.79,apad=whole_dur=%.2f,asplit=2[vo][sc]" % (VO_GAIN, DUR),
      "[1:a]aresample=48000,atempo=0.94,volume=-9dB,afade=t=in:d=0.6,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.8[mu0]" % (DUR, DUR - 0.8),
      "[mu0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450:makeup=1[mu]"]
lab = []
for i, (f, t, db, d) in enumerate(CUES):
    tr = "atrim=0:%.2f,afade=t=out:st=%.2f:d=0.4," % (d, max(0, d - 0.4)) if d else ""
    ms = int(max(0, t) * 1000)
    fc.append("[%d:a]aresample=48000,%svolume=%ddB,adelay=%d|%d[s%d]" % (i + 2, tr, db, ms, ms, i))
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
