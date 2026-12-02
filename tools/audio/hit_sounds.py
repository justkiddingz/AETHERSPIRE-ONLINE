"""Hit sounds, synthesized in code (user 2026-12-02: "a hit sound with a classic 2D-MMO feel; normal and element hits
share one sound, crits heavier"). Original - no sound copied from any game.
  Hit_Normal (0.16 s): bright short "thwack" - noise crack (2 ms) + pitched-down mid knock (650 -> 420 Hz) + a little
                       high click. Snappy, readable at fast attack speeds.
  Hit_Crit   (0.32 s): same crack, louder + a LOW body thump (140 -> 70 Hz) + a short metallic ring tail.
Mono 44.1 kHz 16-bit -> Assets/Audio/Combat/
    python tools/audio/hit_sounds.py
"""
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Audio", "Combat")
rng = np.random.default_rng(23)


def t_axis(d):
    return np.arange(int(SR * d)) / SR


def hp(x, c):
    a = np.exp(-2 * np.pi * c / SR)
    y = np.zeros_like(x)
    px = py = 0.0
    for i, v in enumerate(x):
        py = a * (py + v - px)
        px = v
        y[i] = py
    return y


def sweep(t, f0, f1, tau):
    f = f1 + (f0 - f1) * np.exp(-t / tau)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def crack(t, decay):
    return hp(rng.standard_normal(len(t)), 1800) * np.exp(-t / decay)


def norm(x, db):
    x = x * np.clip(t_axis(len(x) / SR) / 0.0006, 0, 1)
    tail = int(0.012 * SR)
    x[-tail:] *= np.linspace(1, 0, tail)
    return x / np.max(np.abs(x)) * 10 ** (db / 20)


def hit_normal():
    t = t_axis(0.16)
    knock = sweep(t, 650, 420, 0.012) * np.exp(-t / 0.035)
    click = np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.006) * 0.3
    return norm(crack(t, 0.004) * 0.7 + knock + click, -4)


def hit_crit():
    t = t_axis(0.32)
    knock = sweep(t, 700, 430, 0.012) * np.exp(-t / 0.04)
    thump = sweep(t, 140, 70, 0.03) * np.exp(-t / 0.09) * 1.3
    ring = (np.sin(2 * np.pi * 1870 * t) + 0.6 * np.sin(2 * np.pi * 2930 * t)) * np.exp(-t / 0.07) * 0.22
    return norm(crack(t, 0.006) * 0.9 + knock + thump + ring, -1.5)


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("wrote", p)


if __name__ == "__main__":
    write("Hit_Normal", hit_normal())
    write("Hit_Crit", hit_crit())
