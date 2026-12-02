"""UI sounds, synthesized in code (user 2026-12-02: "a standard sound for clicking UI") -> original, no licensing issues.
  UI_Click (0.12 s): the standard click for EVERY button in the game (UiSoundClient plays it automatically).
    transient : 2 ms filtered noise tick (the "contact")
    body      : short metallic-wood "tock" (two damped partials around 1.4 kHz / 3.1 kHz) - matches the gold-framed UI
    tail      : tiny crystal shimmer (5.2 kHz, very low) - the Aether theme, fades in < 0.1 s
Layers <= 3, peak -3 dBFS, mono 44.1 kHz 16-bit WAV -> Assets/Audio/UI/UI_Click.wav

    python tools/audio/ui_sounds.py
"""
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Audio", "UI")
rng = np.random.default_rng(11)


def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def onepole_hp(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    prev_x = prev_y = 0.0
    for i, v in enumerate(x):
        prev_y = a * (prev_y + v - prev_x)
        prev_x = v
        y[i] = prev_y
    return y


def click():
    t = t_axis(0.12)
    n = len(t)
    # transient: 2 ms high-passed noise burst
    tick = onepole_hp(rng.standard_normal(n), 2500) * np.exp(-t / 0.0012)
    # body: damped partials with a quick pitch drop (feels "pressed")
    f1 = 1450 * (1 + 0.08 * np.exp(-t / 0.004))
    f2 = 3120 * (1 + 0.05 * np.exp(-t / 0.004))
    body = (np.sin(2 * np.pi * np.cumsum(f1) / SR) * np.exp(-t / 0.018) * 0.9
            + np.sin(2 * np.pi * np.cumsum(f2) / SR) * np.exp(-t / 0.010) * 0.35)
    # tail: soft crystal shimmer
    shimmer = np.sin(2 * np.pi * 5200 * t) * np.exp(-t / 0.035) * 0.08 * np.clip(t / 0.004, 0, 1)
    x = tick * 0.45 + body + shimmer
    x *= np.clip(t / 0.0008, 0, 1)          # no click-at-zero pop
    x[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return x / np.max(np.abs(x)) * 10 ** (-3 / 20)


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("wrote", path, round(len(x) / SR, 3), "s")


if __name__ == "__main__":
    write("UI_Click", click())
