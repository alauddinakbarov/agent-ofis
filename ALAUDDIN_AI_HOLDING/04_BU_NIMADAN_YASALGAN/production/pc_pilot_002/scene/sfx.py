"""Synthesised sound design for PC pilot 002 (13.0 s, 48 kHz stereo). No samples, no paid services.
Events are tied to the animation frames in pilot002.py (30 fps).  Usage: python3 sfx.py out.wav
"""
import sys
import wave

import numpy as np

SR = 48000
DUR = 13.0
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(7)
fr = lambda f: (f - 1) / 30.0


def place(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(s)] += s * np.sqrt(0.5 * (1 + pan))


def env(n, a=0.002, d=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


def click(freq=3200, dur=0.035, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * freq * t) * env(n, 0.0005, dur / 5)
    tick = bandnoise(n, 2000, 12000) * env(n, 0.0002, 0.004) * bright
    return body * 0.6 + tick


def metal(freqs=(1200, 2750, 4100, 6300), dur=0.5, damp=0.09):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / (damp * (1.4 - k * 0.2))) / (k + 1) for k, f in enumerate(freqs))
    y += bandnoise(n, 1500, 9000) * env(n, 0.0003, 0.006) * 0.8
    return y / np.abs(y).max()


def thud(freq=70, dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1 + 0.8 * np.exp(-t / 0.03))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * env(n, 0.001, 0.12) + bandnoise(n, 80, 1200) * env(n, 0.0005, 0.02) * 0.5
    return y / np.abs(y).max()


def whoosh(dur=0.6, lo=300, hi=5000):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = bandnoise(n, lo, hi)
    e = np.sin(np.pi * t) ** 2
    return x * e


def screw(dur=0.5):
    n = int(dur * SR)
    y = np.zeros(n)
    k = 0
    while k < n:
        c = click(rng.uniform(4000, 6000), 0.012, 0.6)
        m = min(len(c), n - k)
        y[k:k + m] += c[:m] * rng.uniform(0.4, 0.8)
        k += int(rng.uniform(0.022, 0.035) * SR)
    return y


def fan_spinup(dur, f0=20, f1=110, blade=9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ramp = np.clip(t / 1.4, 0, 1)
    ramp = ramp * ramp * (3 - 2 * ramp)
    rot = f0 * 0 + f1 * ramp                      # revolutions per second
    bpf = rot * blade                              # blade-pass frequency
    ph = 2 * np.pi * np.cumsum(bpf) / SR
    tone = np.sin(ph) * 0.25 + np.sin(2 * ph) * 0.08
    air = bandnoise(n, 200, 4000) * 0.6
    air_env = ramp * 0.9 + 0.1 * ramp
    hum = np.sin(2 * np.pi * np.cumsum(rot * 2) / SR) * 0.15
    y = (tone + air * air_env + hum) * ramp
    return y


def pad(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in (55, 82.4, 110.2, 164.8):
        for det in (-0.3, 0.3):
            y += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    y /= np.abs(y).max()
    swell = np.clip(t / 2.0, 0, 1) * np.clip((dur - t) / 1.2, 0, 1)
    air = bandnoise(n, 60, 600) * 0.25
    return (y * 0.7 + air) * swell


def pulse(t0):
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 880 * t) * 0.4 + np.sin(2 * np.pi * 1320 * t) * 0.25
    y *= np.exp(-t / 0.25) * np.minimum(1, t / 0.005)
    y += np.sin(2 * np.pi * 45 * t) * np.exp(-t / 0.3) * 0.8
    place(y, t0, 0.35)


# ambience
place(pad(DUR), 0.0, 0.16)
# cuts
for f in (1, 61, 121, 181, 226, 286):
    place(whoosh(0.55, 400, 6000), max(0, fr(f) - 0.3), 0.22, rng.uniform(-0.4, 0.4))
# CPU (A0 = 61)
place(click(2400, 0.05), fr(91), 0.35)
place(metal((2100, 4600, 7200), 0.25, 0.05), fr(97), 0.4)
place(metal((900, 2300, 3700, 5200), 0.6, 0.1), fr(113), 0.55, -0.2)
place(click(3500, 0.04), fr(118), 0.6, 0.2)
# RAM (B0 = 121): contact + latch, two sticks
for t0 in (125, 135):
    place(click(1800, 0.04, 0.5), fr(t0 + 22), 0.3)
    place(click(3000, 0.05, 1.2), fr(t0 + 28), 0.75, -0.3 if t0 == 125 else 0.3)
# SSD (C0 = 181)
place(click(4200, 0.03, 0.8), fr(199), 0.35)
place(click(2600, 0.04, 0.9), fr(207), 0.45)
place(screw(0.55), fr(211), 0.5)
# cooler (D0 = 226)
place(bandnoise(int(0.25 * SR), 300, 3000) * env(int(0.25 * SR), 0.02, 0.06), fr(228), 0.1)   # paste
place(thud(65, 0.7), fr(260), 0.8)
place(metal((700, 1650, 2900), 0.5, 0.08), fr(260), 0.35)
place(fan_spinup(13.0 - fr(268), blade=9), fr(268), 0.18, 0.15)
# GPU (E0 = 286)
place(thud(55, 0.8), fr(322), 0.9)
place(metal((500, 1300, 2600, 3900), 0.7, 0.12), fr(322), 0.4)
place(click(2800, 0.05, 1.2), fr(327), 0.8, -0.2)
place(fan_spinup(13.0 - fr(334), blade=11), fr(334), 0.16, -0.25)
pulse(fr(338))
# master: soft limiter, fade out
mix = np.stack([L, R], 1)
mix /= max(1e-9, np.abs(mix).max()) / 0.89
fade = np.ones(N)
fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
mix *= fade[:, None]
pcm = (np.tanh(mix * 1.1) / np.tanh(1.1) * 32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else "pilot_sfx.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok")
