"""Pilot 01 v3 (diktor vaqtiga moslangan, timing.json) sound design (bepul, sintez): yengil pad + qog'oz shitirlashi + muz jiringlashi + pufakchalar.
Original hodisalar 54 kadrlik kadrlar uchun yozilgan; M() ularni yangi kadr chegaralariga o'tkazadi.
python3 sound_v3.py timing.json out.wav
"""
import sys, wave
import numpy as np, json
TM = json.load(open(sys.argv[1])); SH = TM['shots']

def M(t):  # eski vaqt (54 kadr/kadr) -> yangi vaqt
    i = min(int(t * 30 // 54), 9); k = 'K%d' % (i + 1); a, b = SH[k]; L0 = 30 if k == 'K10' else 54
    return (a + (t * 30 - i * 54) * (b - a) / L0) / 30

SR = 48000; DUR = TM['total'] / 30; N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)

def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR); j = min(N, i + len(sig)); s = sig[: j - i] * gain
    L[i:j] += s * (1 - pan) * 0.5 * 2 ** 0.5; R[i:j] += s * (1 + pan) * 0.5 * 2 ** 0.5

# pad: Am9 (A2 E3 B3 C4) sekin, sinus + yengil detune
env = np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 1.5, 0, 1)
for f, g in [(110, 0.5), (164.81, 0.35), (246.94, 0.25), (261.63, 0.2), (329.63, 0.12)]:
    pad = np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.003 * t + 1)
    lfo = 0.8 + 0.2 * np.sin(2 * np.pi * 0.15 * t + f)
    L += pad * g * env * lfo * 0.09; R += np.roll(pad, 240) * g * env * lfo * 0.09

def swish(d=0.28):
    n = int(SR * d); x = rng.normal(0, 1, n)
    k = np.exp(-np.linspace(0, 1, n) * 4) * np.sin(np.linspace(0, np.pi, n))
    x = np.convolve(x, np.ones(6) / 6, "same")  # yumshoq qog'oz
    return x * k * 0.35

def clink(f0=2100):
    n = int(SR * 0.9); tt = np.arange(n) / SR; s = np.zeros(n)
    for m, g, dec in [(1, 1, 7), (1.76, 0.6, 9), (2.52, 0.4, 12), (3.9, 0.25, 16)]:
        s += g * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * dec)
    return s * 0.22

def bubble(f0):
    n = int(SR * 0.12); tt = np.arange(n) / SR
    f = f0 * (1 + 2.5 * tt / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 40) * 0.18

def ding():
    n = int(SR * 1.2); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 880 * tt) + 0.4 * np.sin(2 * np.pi * 1320 * tt)) * np.exp(-tt * 4) * 0.25

for k in list(SH)[1:]:
    add(swish(), SH[k][0] / 30 - 0.05, pan=rng.uniform(-0.4, 0.4))
for k in range(16):                              # K2: suv osti pufakchalari
    add(bubble(rng.uniform(380, 900)), M(rng.uniform(1.85, 3.5)), rng.uniform(-0.6, 0.6))
add(clink(1900), M(3.75), 0.1)                      # K3: stakandagi muz
add(clink(2100), M(5.45), -0.3); add(clink(2350), M(5.75), 0.3)   # K4: tarozi pallalari
add(clink(2600), M(7.95), 0.2)                      # K5: to'g'ri javob
for k in range(7):                               # K7: halqalar yonishi
    add(clink(2800 + 120 * k) * 0.35, M(10.8 + (6 + 6 * k) / 30), rng.uniform(-0.5, 0.5))
add(ding(), SH['K10'][0] / 30 + 0.4)                               # logo
st = np.stack([L, R], 1)
st /= np.max(np.abs(st)) / 0.8
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok")
