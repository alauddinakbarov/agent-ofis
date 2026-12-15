"""Pilot 01 sound design (bepul, sintez): yengil pad + qog'oz shitirlashi + muz jiringlashi + pufakchalar.
Diktor yo'q (ElevenLabs pullik — ruxsat kutilmoqda). Chiqish: WAV 48 kHz stereo.
python3 sound.py out.wav
"""
import sys, wave
import numpy as np

SR = 48000; DUR = 14.5; N = int(SR * DUR)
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

cuts = [78, 156, 240, 318, 396]
for c in cuts:
    add(swish(), c / 30 - 0.05, pan=rng.uniform(-0.4, 0.4))
add(clink(2100), 2.7, -0.3); add(clink(2350), 3.3, 0.3)   # kubiklar tarozida
add(clink(1900), 10.7, 0.1)                                 # stakandagi muz
for k in range(18):                                          # pufakchalar
    tt0 = rng.uniform(0.3, 2.5) if k < 10 else rng.uniform(10.7, 12.9)
    add(bubble(rng.uniform(380, 900)), tt0, rng.uniform(-0.6, 0.6))
add(ding(), 13.35)

st = np.stack([L, R], 1)
st /= np.max(np.abs(st)) / 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok")
