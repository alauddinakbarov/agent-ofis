"""NS04 Mentos ovoz miksi: diktor (Davronbek, tezlashtirishsiz) + musiqa (ElevenLabs music v2.5, diktor ostida pasayadi) + SFX (kutubxona: ElevenLabs SFX v3, avval yaratilgan).
Ishga tushirish: python3 sound.py AUDIO_DIR OUT.wav   (AUDIO_DIR: diktor_04.wav, musiqa.mp3, sfx/*.mp3 — kutubxonadan, yangi pullik generatsiya yo'q)
SFX vaqtlari: shots.json kesimlari + ns06.py dagi voqea kadrlari (t = shot.start + (kadr-1)/30).
Yakun: -14 LUFS (ikki bosqichli loudnorm, linear), TP -1.5 dBTP.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/nega-shunday/04-mentos/audio"
OUT = sys.argv[2] if len(sys.argv) > 2 else "mix_04.wav"
SH = {s["shot"]: s for s in json.load(open(os.path.join(HERE, "shots.json")))["shots"]}
DUR = json.load(open(os.path.join(HERE, "shots.json")))["total_frames"] / 30.0

def T(shot, f=1):
    return SH[shot]["start"] + (f - 1) / 30.0

# (fayl, boshlanish s, dB, davomiylik s yoki None)
DROP = 4.46 + (28.0 / 981.0) ** 0.5 * 7.0  # M4: konfet og'izga yetadi (45 -> 31 sm erkin tushish, x7 sekin)
CUES = [
    ("steam_hiss", T("M1"), -6, None), ("boil_bubbles", T("M1"), -8, 1.9),
    ("whoosh_soft", T("M2") - 0.15, -18, None), ("ui_pop", T("M3", 3), -16, None),
    ("stone_plunk", DROP - 0.03, -6, None),
    ("steam_hiss", T("M5"), -4, None), ("boil_bubbles", T("M5"), -6, 1.8),
    ("boil_bubbles", T("M6"), -10, 1.9), ("steam_hiss", T("M6", 4), -12, None), ("steam_hiss", T("M7"), -15, 1.2),
    ("molecule_plinks", T("M8a"), -15, None),
    ("steam_hiss", T("M9", 14), -6, None), ("gauge_tick", T("M9", 14), -12, None),
    ("bubbles_rise", T("M10"), -10, None), ("molecule_plinks", T("M11"), -14, None),
    ("whoosh_zoom", T("M13") - 0.1, -8, None), ("bubbles_rise", T("M15"), -10, 1.9),
    ("counter_tick", T("M16a"), -15, None), ("bubbles_rise", T("M16a", 6), -12, None), ("bubbles_rise", T("M16b"), -11, None),
    ("bubbles_rise", T("M17a"), -10, None), ("bubbles_rise", T("M17b"), -12, None),
    ("steam_hiss", T("M18"), -8, None), ("boil_bubbles", T("M18"), -10, 1.6),
    ("scale_creak", T("M19"), -12, None), ("counter_tick", T("M19", 6), -12, None),
    ("bubbles_rise", T("M20"), -12, None), ("molecule_plinks", T("M21"), -15, None),
    ("reveal_ding", T("M22", 7), -10, None), ("ui_pop", T("M23", 3), -14, None),
    ("steam_hiss", T("M24"), -6, None), ("boil_bubbles", T("M24"), -9, 1.9),
    ("ice_clink", T("M25"), -10, None), ("reveal_ding", T("M26", 12), -11, None),
]
MUSIC = "musiqa.mp3"
VO = "diktor_04.wav"  # A varianti, 2 gap kesilgan (egasi ma'qulladi 22-dek), tezlashtirishsiz

def ff(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y"] + args, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stderr

def src(f):
    return os.path.join(A, f) if f in (VO, MUSIC) else os.path.join(A, "sfx", f + ".mp3")

inputs = ["-i", src(VO), "-i", src(MUSIC)]
for f, *_ in CUES: inputs += ["-i", src(f)]
# musiqa (kutubxona, eleven_music_v2_5) ~56 s da tabiiy tugaydi -> atempo 0.95: yakuni logo kadriga (M26) tushadi
# diktor: chiziqli kuchaytirish (dinamik loudnorm oxirini kesadi — 18-dek saboq)
_vs = ff(["-i", src(VO), "-af", "loudnorm=I=-16:TP=-2:LRA=7:print_format=json", "-f", "null", "-"])
_vj = json.loads(_vs[_vs.rindex("{"):_vs.rindex("}") + 1])
VO_GAIN = -16.0 - float(_vj["input_i"])
fc = ["[0:a]aresample=48000,volume=%.2fdB,alimiter=limit=0.79,apad=whole_dur=%.2f,asplit=2[vo][sc]" % (VO_GAIN, DUR),
      "[1:a]aresample=48000,atempo=0.95,volume=-9dB,afade=t=in:d=0.6,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.8[mu0]" % (DUR, DUR - 0.8),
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
