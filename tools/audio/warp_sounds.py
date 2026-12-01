"""Warp (waystone teleport) sounds, synthesized in code (user 2026-12-01) -> original, no licensing issues.
Sound standard (.claude/skills/anim-vfx-standard 4b): a signature for this action, phases mapped to the animation:
  Warp_Charge  (2.0 s, Phase "charge") : aether chord swelling + rising pitch, crystal sparkles getting denser, soft
                                          wind swell -> peaks right at 2.0 s (the moment you become light)
  Warp_Ascend  (0.7 s, Phase "attack") : bright bell "ting" transient (the flash) + noise whoosh sweeping UP
  Warp_Land    (1.1 s, Phase "impact") : short whoosh sweeping DOWN (0.22 s) -> soft low thoom + crystal chord tail
Layers per moment <= 3 (transient / body / texture). Mono 44.1 kHz 16-bit WAV -> Assets/Blender/WarpFX/*.wav

    python tools/audio/warp_sounds.py
"""
import math
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Blender", "WarpFX")
rng = np.random.default_rng(7)


def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def lowpass(x, cutoff):
    """one-pole low-pass; cutoff may be an array (sweeps)"""
    cutoff = np.broadcast_to(cutoff, x.shape)
    a = 1 - np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def bandnoise(n, lo, hi):
    """noise between two (possibly time-varying) cutoffs"""
    w = rng.standard_normal(n)
    return lowpass(w, hi) - lowpass(w, lo)


def env_adsr(n, a, d, s, r):
    e = np.ones(n) * s
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    e[:A] = np.linspace(0, 1, A, endpoint=False) if A else e[:A]
    e[A:A + D] = np.linspace(1, s, D, endpoint=False)[: len(e[A:A + D])]
    if R:
        e[-R:] *= np.linspace(1, 0, R)
    return e


def bell(t, f, decay, partials=((1, 1), (2.76, 0.4), (5.4, 0.2))):
    out = np.zeros_like(t)
    for mul, amp in partials:
        out += amp * np.sin(2 * np.pi * f * mul * t) * np.exp(-t / (decay / mul ** 0.5))
    return out


def save(name, x, peak=0.85):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("wrote", path, f"{len(x) / SR:.2f}s")


# ---------------- Warp_Charge: 2.0 s swell, peak at the end
dur = 2.05
t = t_axis(dur)
n = len(t)
swell = (t / 2.0).clip(0, 1) ** 1.6
pitch = 1 + 0.12 * (t / 2.0).clip(0, 1) ** 2  # chord rises a little
chord = np.zeros(n)
for f, a in ((220.0, 0.5), (277.2, 0.35), (329.6, 0.35), (440.0, 0.25), (659.3, 0.12)):  # A major, airy
    for det in (-0.6, 0.6):  # gentle chorus
        phase = 2 * np.pi * np.cumsum((f + det) * pitch) / SR
        chord += a * np.sin(phase)
chord *= swell * 0.55
sparkle = np.zeros(n)
k = 0.0
while k < 2.0:  # crystal pings, denser toward the end
    dens = 4 + 26 * (k / 2.0) ** 1.5
    k += rng.exponential(1 / dens)
    if k >= 2.0:
        break
    i0 = int(k * SR)
    seg = t_axis(0.25)
    ping = bell(seg, rng.uniform(1800, 4200), 0.07, ((1, 1), (2.0, 0.3)))
    sparkle[i0:i0 + len(seg)] += ping[: n - i0] * (0.25 + 0.5 * k / 2.0)
wind = bandnoise(n, 300, 1200 + 2500 * swell) * swell * 0.35
charge = chord + sparkle * 0.5 + wind
charge *= np.minimum(1, (dur - t) / 0.05)  # cut clean at the end (the ascend sound takes over)
save("Warp_Charge", charge)

# ---------------- Warp_Ascend: ting + upward whoosh
dur = 0.75
t = t_axis(dur)
n = len(t)
ting = bell(t, 1760, 0.18) * 0.7
sweep_hi = 800 + 7000 * (t / dur) ** 1.3
whoosh = bandnoise(n, sweep_hi * 0.25, sweep_hi) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
glide = np.sin(2 * np.pi * np.cumsum(600 + 2400 * (t / dur) ** 2) / SR) * np.exp(-t / 0.35) * 0.25
save("Warp_Ascend", ting + whoosh * 1.1 + glide)

# ---------------- Warp_Land: downward whoosh -> thoom + crystal chord tail
dur = 1.15
t = t_axis(dur)
n = len(t)
fall = 0.22
sweep = np.where(t < fall, 6000 - 5000 * (t / fall), 1000)
down = bandnoise(n, sweep * 0.3, sweep) * np.where(t < fall, (t / fall) ** 1.5, np.exp(-(t - fall) / 0.04))
ti = np.clip(t - fall, 0, None)
thoom = np.sin(2 * np.pi * (70 + 50 * np.exp(-ti / 0.05)) * ti) * np.exp(-ti / 0.18) * (t >= fall)
tail = np.zeros(n)
for f, a in ((880.0, 0.5), (1108.7, 0.4), (1318.5, 0.35), (1760.0, 0.25)):
    tail += a * bell(ti, f, 0.5, ((1, 1), (3.0, 0.15))) * (t >= fall)
save("Warp_Land", down * 0.9 + thoom * 0.9 + tail * 0.35)
