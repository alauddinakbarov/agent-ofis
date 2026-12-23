"""NS05 Kosmonavt ovoz miksi: diktor (Davronbek, tezlashtirishsiz) + musiqa (ElevenLabs music v2.5, diktor ostida pasayadi) + SFX (kutubxona: ElevenLabs SFX v3, avval yaratilgan).
Ishga tushirish: python3 sound.py AUDIO_DIR OUT.wav   (AUDIO_DIR: diktor_05.mp3, musiqa.mp3, sfx/*.mp3 — kutubxonadan, yangi pullik generatsiya yo'q)
SFX vaqtlari: shots.json kesimlari + ns07.py dagi voqea kadrlari (t = shot.start + (kadr-1)/30).
Yakun: -14 LUFS (ikki bosqichli loudnorm, linear), TP -1.5 dBTP.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/nega-shunday/05-kosmonavt/audio"
OUT = sys.argv[2] if len(sys.argv) > 2 else "mix_05.wav"
SH = {s["shot"]: s for s in json.load(open(os.path.join(HERE, "shots.json")))["shots"]}
DUR = json.load(open(os.path.join(HERE, "shots.json")))["total_frames"] / 30.0

def T(shot, f=1):
    return SH[shot]["start"] + (f - 1) / 30.0

# (fayl, boshlanish s, dB, davomiylik s yoki None) — kutubxona SFX (ElevenLabs SFX v3, avval yaratilgan; yangi pullik generatsiya yo'q)
CUES = [
    ("whoosh_soft", T("K1"), -14, None), ("freeze_shimmer", T("K1", 6), -18, None),
    ("counter_tick", T("K2", 10), -15, None), ("counter_tick", T("K3", 8), -14, None), ("ui_pop", T("K3", 82), -14, None),
    ("pencil_sketch", T("K4"), -16, 2.2), ("ui_pop", T("K4", 4), -16, None),
    ("whoosh_soft", T("K5", 4), -14, None), ("whoosh_zoom", T("K6") - 0.1, -12, None), ("molecule_plinks", T("K7"), -18, None),
    ("scale_creak", T("K9", 4), -15, None), ("whoosh_soft", T("K10"), -18, None),
    ("whoosh_zoom", T("K11") - 0.1, -10, None), ("freeze_shimmer", T("K11", 8), -17, None),
    ("scale_creak", T("K13", 4), -15, None), ("counter_tick", T("K14", 4), -14, None), ("ui_pop", T("K14", 4), -15, None),
    ("whoosh_zoom", T("K15a") - 0.1, -11, None), ("ui_pop", T("K15a", 4), -16, None),
    ("whoosh_soft", T("K16", 4), -15, None), ("reveal_ding", T("K17", 2), -10, None), ("ui_pop", T("K17", 12), -15, None),
    ("freeze_shimmer", T("K19"), -17, None), ("counter_tick", T("K20", 10), -15, None),
    ("whoosh_zoom", T("K21") - 0.1, -11, None), ("ui_pop", T("K22", 6), -14, None), ("reveal_ding", T("K23", 12), -11, None),
]
MUSIC = "musiqa.mp3"  # kutubxona: v4/audio/musiqa_1.mp3 (eleven_music_v2_5, 60 s; 04 da ishlatilmagan)
VO = "takeA.mp3"  # A varianti — egasi 23-dek 09:23Z tanladi, tezlashtirishsiz

def ff(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y"] + args, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stderr

def src(f):
    return os.path.join(A, f) if f in (VO, MUSIC) else os.path.join(A, "sfx", f + ".mp3")

inputs = ["-i", src(VO), "-i", src(MUSIC)]
for f, *_ in CUES: inputs += ["-i", src(f)]
# musiqa 60 s, video 59,8 s: tempo o'zgarmaydi
# diktor: chiziqli kuchaytirish (dinamik loudnorm oxirini kesadi — 18-dek saboq)
_vs = ff(["-i", src(VO), "-af", "loudnorm=I=-16:TP=-2:LRA=7:print_format=json", "-f", "null", "-"])
_vj = json.loads(_vs[_vs.rindex("{"):_vs.rindex("}") + 1])
VO_GAIN = -16.0 - float(_vj["input_i"])
fc = ["[0:a]aresample=48000,volume=%.2fdB,alimiter=limit=0.79,apad=whole_dur=%.2f,asplit=2[vo][sc]" % (VO_GAIN, DUR),
      "[1:a]aresample=48000,volume=-9dB,afade=t=in:d=0.6,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.8[mu0]" % (DUR, DUR - 0.8),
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
