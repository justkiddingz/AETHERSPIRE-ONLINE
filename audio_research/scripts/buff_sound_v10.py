"""BUFF SOUND v10 (user 2026-12-04: liked v9 #4 "เรือง + ฟองลอยขึ้น" - "ชอบนะๆๆ แต่เรื่องแสงขอดีกว่านี้นิดนึง เอามา 3 แบบ").
Same skeleton as BUFF9_4_bubble_lift (cloth fwomp head + low bubbles rising, 0.42 s, warm), only the LIGHT ("glow") layer is
redesigned three ways. Still no notes / chords / bells, still not shrill (master LPF raised only to 5 kHz, shelf kept).
  1 RADIANT : glow opens further (to ~3.8 kHz) + a soft upper glow cluster above it -> brighter, "light switches on"
  2 HALO    : glow doubled into a wide shimmering halo (3 detuned copies + chorus) -> bigger, more radiant, softer edge
  3 TWINKLE : glow with fast flicker (16-24 Hz random amplitude shimmer) on its upper partials -> light that sparkles
-> output/buff_sound_v10/  (+ the v9 #4 original copied in as reference)

    .venv/Scripts/python.exe scripts/buff_sound_v10.py
"""
import json
import os
import shutil

import numpy as np
from pedalboard import (Chorus, Compressor, Delay, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard,
                        Reverb)

from dsp import (OUTPUT, SOURCES, SR, env_ar, fade, fit, load, lp, moving_lp, n_of, place, resample_pitch, rng, save,
                 stretch_pitch, t_axis)

OUT = os.path.join(OUTPUT, "buff_sound_v10")
SRC = os.path.join(SOURCES, "procedural")
RECIPES = []
D = 0.42
PARTIALS = (1.0, 1.41, 2.13, 2.87, 3.71, 4.6)


def S(name):
    return load(os.path.join(SRC, name + ".wav")).astype(np.float64)


def fx(chain, x):
    return Pedalboard(chain)(np.asarray(x, dtype=np.float32), SR).astype(np.float64)


def nrm(x):
    return x / (np.max(np.abs(x)) + 1e-12)


def finish(x, dur, lpf=5000, shelf=-3):
    x = fx([HighpassFilter(90), LowpassFilter(lpf), HighShelfFilter(2500, gain_db=shelf),
            Compressor(threshold_db=-16, ratio=3, attack_ms=2, release_ms=70)], x)
    x = fade(fit(x, dur), 0.001, 0.05)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-12) * 10 ** (-14 / 20)
    return np.clip(fx([Limiter(threshold_db=-1.5, release_ms=50)], x), -0.89, 0.89)


def fwomp(semis=-10, dur=0.14):
    c = S("cloth_swish")[n_of(0.22):n_of(0.6)]
    c = resample_pitch(c, semis)
    c = c[np.argmax(np.abs(c)) - n_of(0.02):]
    return lp(fit(c, dur), 1800) * env_ar(n_of(dur), 0.008, dur - 0.008, 2.2)


def bubbles():
    b = stretch_pitch(resample_pitch(S("water_bubbles"), -7), np.linspace(1.0, 2.4, n_of(0.9)))
    return lp(fit(b, D), 2500) * env_ar(n_of(D), 0.05, 0.35, 1.6)


def cluster(dur, base, lift, rise, seed, flicker=None, detune=0.0):
    t = t_axis(dur)
    g = 1 + (lift - 1) * np.clip(t / rise, 0, 1) ** 0.55
    x = np.zeros_like(t)
    for k, rr in enumerate(PARTIALS):
        am = 1 + 0.2 * np.sin(2 * np.pi * (7 + 3 * k) * t)
        if flicker is not None and k >= 2:                         # upper partials twinkle
            am = am * flicker[k]
        x += np.sin(2 * np.pi * np.cumsum(base * rr * g * (1 + detune)) / SR + rng(seed + k).uniform(0, 6)) * am / (1 + 0.5 * k)
    return x


def glow(dur, base, lift, rise, cut0, cut1, q, seed, **kw):
    t = t_axis(dur)
    cut = cut0 + (cut1 - cut0) * np.clip(t / (rise * 1.3), 0, 1) ** 0.7
    return moving_lp(cluster(dur, base, lift, rise, seed, **kw), cut, q)


def flicker_set(dur, seed):
    r = rng(seed)
    t = t_axis(dur)
    out = {}
    for k in range(len(PARTIALS)):
        rate = r.uniform(16, 24)
        steps = r.uniform(0.25, 1.0, int(dur * rate) + 2)                # random brightness per "twinkle"
        out[k] = np.interp(t * rate, np.arange(len(steps)), steps) ** 1.5
    return out


TAIL = [Chorus(rate_hz=1.1, depth=0.2, mix=0.25), Delay(0.06, 0.15, 0.15), Reverb(room_size=0.18, wet_level=0.12)]


def build(idx, key, title, layers, tail, approach, sources, processing, **fin):
    x = np.zeros(n_of(D))
    for layer, at, gain in layers:
        place(x, nrm(layer), at, gain)
    x = finish(fx(tail, x), D, **fin)
    name = f"BUFF10_{idx}_{key}"
    save(os.path.join(OUT, name + ".wav"), x)
    RECIPES.append({"id": name, "title": title, "approach": approach, "sources": sources, "processing": processing})
    print("wrote", name)


BASE_SRC = ["cloth_swish -10 st = fwomp head", "water_bubbles -7 st, speed ramp x1 -> x2.4 (LP 2.5 kHz)"]
E = env_ar(n_of(D), 0.02, 0.38, 2.0)

# 1 RADIANT: main glow opens further + a soft upper glow (base x2.3, inharmonic) blooming in 40 ms later
build(1, "radiant", "สว่างขึ้น (Radiant)", [
    (fwomp(), 0.0, 0.8),
    (glow(D, 250, 1.5, 0.14, 400, 3800, 3.5, 40) * E, 0.0, 0.75),
    (glow(D, 575, 1.4, 0.14, 800, 4200, 2.5, 50) * env_ar(n_of(D), 0.05, 0.33, 1.8), 0.04, 0.3),
    (bubbles(), 0.05, 0.35),
], TAIL, "v9#4 + brighter light: filter opens to 3.8 kHz + upper glow layer",
    BASE_SRC + ["glow: 6 inharmonic partials 250 Hz x1.5", "upper glow: same cluster at 575 Hz x1.4"],
    ["resonant LP 0.4 -> 3.8 kHz", "upper glow LP 0.8 -> 4.2 kHz", "chorus", "delay 60 ms", "room 12 %",
     "master LPF 5k, shelf -3 dB @2.5k, RMS -14"])

# 2 HALO: glow as 3 detuned copies (+-0.8 %) + wider chorus + slightly longer room = big soft halo
halo = sum(glow(D, 250, 1.5, 0.14, 400, 3200, 3.0, 60 + 10 * i, detune=d) for i, d in enumerate((-0.008, 0.0, 0.008)))
build(2, "halo", "รัศมีแสง (Halo)", [
    (fwomp(), 0.0, 0.8),
    (halo * E, 0.0, 0.85),
    (bubbles(), 0.05, 0.35),
], [Chorus(rate_hz=0.8, depth=0.45, mix=0.45), Delay(0.07, 0.2, 0.18), Reverb(room_size=0.26, wet_level=0.18)],
    "v9#4 + wide halo: glow tripled with detune, lush chorus, a bit more room",
    BASE_SRC + ["glow x3 copies detuned -0.8 / 0 / +0.8 %"],
    ["resonant LP 0.4 -> 3.2 kHz", "chorus 45 % depth 0.45", "delay 70 ms", "room 18 %", "master"])

# 3 TWINKLE: upper partials flicker randomly 16-24 Hz = sparkling light (no bell, no chime: it's the glow itself shimmering)
build(3, "twinkle", "แสงระยิบ (Twinkle)", [
    (fwomp(), 0.0, 0.8),
    (glow(D, 250, 1.5, 0.14, 400, 3600, 3.5, 70, flicker=flicker_set(D, 71)) * E, 0.0, 0.8),
    (bubbles(), 0.05, 0.35),
], TAIL, "v9#4 + sparkling light: the glow's upper partials twinkle at random 16-24 Hz",
    BASE_SRC + ["glow: 6 inharmonic partials 250 Hz x1.5, partials 3-6 random flicker"],
    ["random amplitude flicker 16-24 Hz on upper partials", "resonant LP 0.4 -> 3.6 kHz", "chorus", "delay", "room", "master"])

# reference: the liked v9 #4
shutil.copy(os.path.join(OUTPUT, "buff_sound_v9", "BUFF9_4_bubble_lift.wav"), os.path.join(OUT, "BUFF10_0_ref_v9_bubble_lift.wav"))
RECIPES.insert(0, {"id": "BUFF10_0_ref_v9_bubble_lift", "title": "ต้นแบบที่ชอบ (v9 เรือง + ฟองลอยขึ้น)",
                   "approach": "reference, unchanged", "sources": [], "processing": []})
with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
