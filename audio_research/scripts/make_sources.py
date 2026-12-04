"""SOURCE MATERIAL (raw, unprocessed-for-game) - procedural "organic" foley models made in Python, no downloads, no third-party
audio (user 2026-12-04: licensed libraries are only REPORTED for now, not downloaded). Physically-inspired models in the
spirit of procedural audio (A. Farnell, "Designing Sound"): noise shaped by the physics of the action, not oscillators playing notes.
Each source is long-ish (0.8-2 s) and deliberately plain: it is raw material, processing happens in the design scripts.
-> audio_research/sources/procedural/<name>.wav  (+ sources/procedural/SOURCES.md)

    audio_research/.venv/Scripts/python.exe audio_research/scripts/make_sources.py
"""
import os

import numpy as np

from dsp import (SOURCES, bp, env_ar, fade, hp, lp, moving_bp, n_of, norm, place, rng, save, t_axis)

OUT = os.path.join(SOURCES, "procedural")
DOC = []


def src(name, x, how):
    save(os.path.join(OUT, name + ".wav"), norm(fade(x), -3))
    DOC.append((name, len(x) / 48000, how))
    print("source", name)


# cloth swish: a sleeve swung through the air - band noise whose level and brightness follow the swing speed,
# plus fibre "ticks" (tiny random clicks) that get denser at the fastest point
r = rng(1)
t = t_axis(0.9)
speed = np.exp(-((t - 0.35) / 0.14) ** 2)
x = moving_bp(r.standard_normal(len(t)), 900 + 3200 * speed, 1.2) * speed
ticks = np.zeros_like(t)
for _ in range(400):
    at = r.uniform(0, 0.9)
    if r.uniform() < np.exp(-((at - 0.35) / 0.14) ** 2):
        place(ticks, hp(r.standard_normal(40), 3000) * np.hanning(40), at, 0.6)
src("cloth_swish", x + ticks, "band noise, centre 0.9-4.1 kHz following a gaussian swing-speed curve + ~400 fibre micro-clicks")

# hand rub: two palms rubbed quickly - broadband hiss amplitude-modulated at the rubbing rate (~9 Hz, irregular)
r = rng(2)
t = t_axis(1.2)
rate = 9 + 2 * np.sin(2 * np.pi * 0.7 * t)
am = 0.5 + 0.5 * np.abs(np.sin(np.pi * np.cumsum(rate) / 48000))
x = bp(r.standard_normal(len(t)), 1800, 7000) * am ** 3 * env_ar(len(t), 0.05, 1.1, 1.0)
src("hand_rub", x, "1.8-7 kHz noise, |sin| AM at ~9 Hz (wobbling), slow envelope")

# breath inhale / exhale: noise through vocal-tract-like formants ("hhh" / "haa"), soft swell
r = rng(3)
t = t_axis(1.0)
n = r.standard_normal(len(t))
form = bp(n, 500, 900) * 0.8 + bp(n, 1100, 1600) * 0.6 + bp(n, 2400, 3200) * 0.35 + hp(n, 5000) * 0.15
src("breath_inhale", form * np.sin(np.pi * np.clip(t / 0.8, 0, 1)) ** 1.5, "noise through 3 formant bands (~700/1350/2800 Hz) + hiss, sine swell")
t = t_axis(0.8)
n = r.standard_normal(len(t))
form = bp(n, 700, 1200) * 0.9 + bp(n, 1200, 1900) * 0.5 + hp(n, 4000) * 0.2
src("breath_exhale", form * env_ar(len(t), 0.03, 0.7, 2.5), "open 'haa' formants, fast attack, long decay")

# wind gust: low-passed noise with a slow wandering resonance
r = rng(4)
t = t_axis(2.0)
centre = 400 + 900 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t + 1)) + 300 * np.sin(2 * np.pi * 1.7 * t)
x = moving_bp(r.standard_normal(len(t)), centre, 3.0) * np.sin(np.pi * t / 2.0)
src("wind_gust", x, "noise through a resonant band-pass (q 3) wandering 400-1600 Hz, slow swell")

# sand / grain pour: Poisson stream of tiny filtered impacts, density envelope
r = rng(5)
t = t_axis(1.5)
x = np.zeros_like(t)
for _ in range(2500):
    at = r.uniform(0, 1.5)
    if r.uniform() < np.sin(np.pi * at / 1.5):
        g = bp(r.standard_normal(60), r.uniform(2000, 6000), 9000) * np.exp(-np.arange(60) / 12)
        place(x, g, at, r.uniform(0.2, 1))
src("sand_pour", x, "~2500 micro-impacts (60-sample band-passed noise ticks), sine density envelope")

# water bubbles: Minnaert-style bubble = sine whose pitch rises while it decays (physical bubble model)
r = rng(6)
x = np.zeros(n_of(1.4))
for _ in range(40):
    at = r.uniform(0, 1.3)
    f0 = r.uniform(400, 1400)
    tb = t_axis(r.uniform(0.03, 0.09))
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 2.5 * tb / tb[-1])) / 48000
    place(x, np.sin(ph) * np.exp(-tb / (tb[-1] / 4)), at, r.uniform(0.3, 1))
src("water_bubbles", x, "40 bubbles: sine 0.4-1.4 kHz with rising chirp + exp decay (Minnaert-style)")

# paper flutter: a sheet flapping - noise bursts at an irregular 18-30 Hz flap rate
r = rng(7)
t = t_axis(1.0)
x = np.zeros_like(t)
tt = 0.05
while tt < 0.95:
    burst = bp(r.standard_normal(n_of(0.018)), 1200, 6500) * np.hanning(n_of(0.018))
    place(x, burst, tt, r.uniform(0.4, 1.0) * np.sin(np.pi * tt))
    tt += 1 / r.uniform(18, 30)
src("paper_flutter", x, "18 ms band-noise bursts at irregular 18-30 Hz flap rate")

# fire crackle: hiss bed + sparse sharp crackles
r = rng(8)
t = t_axis(1.5)
x = lp(r.standard_normal(len(t)), 1500) * 0.25
for _ in range(60):
    c = hp(r.standard_normal(n_of(0.004)), 2500) * np.exp(-np.arange(n_of(0.004)) / 30)
    place(x, c, r.uniform(0, 1.5), r.uniform(0.5, 2.5))
src("fire_crackle", x, "low-passed hiss bed + 60 sharp high-passed crackles")

# wood creak: stick-slip - an irregular pulse train (60-140 Hz, jittered) exciting two wooden body resonances
r = rng(9)
t = t_axis(1.0)
x = np.zeros_like(t)
tt = 0.0
while tt < 1.0:
    place(x, np.array([1.0, -0.6]), tt, r.uniform(0.6, 1.0))
    tt += 1 / (60 + 80 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * tt))) * r.uniform(0.85, 1.15)
x = bp(x, 250, 600) + 0.6 * bp(x, 1100, 1700) + 0.3 * bp(x, 2600, 3400)
src("wood_creak", x * np.sin(np.pi * t), "jittered stick-slip pulse train 60-140 Hz -> 3 wood body resonances")

with open(os.path.join(OUT, "SOURCES.md"), "w", encoding="utf-8") as f:
    f.write("# Procedural source material (raw)\n\nMade by `scripts/make_sources.py` (no downloaded / third-party audio). "
            "Raw material only: the game-ready sounds are built from these in `output/`.\n\n| Source | Length | Model |\n|---|---|---|\n")
    for name, d, how in DOC:
        f.write(f"| `{name}.wav` | {d:.2f} s | {how} |\n")
print("done", len(DOC))
