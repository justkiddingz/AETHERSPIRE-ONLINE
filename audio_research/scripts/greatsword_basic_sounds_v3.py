"""GREATSWORD BASIC COMBO SOUNDS v3 (user 2026-12-06: "the tones are not alike - look at the real skill first, then make the sound; too shrill").
v2 rejected: C and D had different characters, D was shrill (centroid 2.2-2.5 kHz).
What the real swings look like (video of the live game, 2026-12-06):
  hit 1 Chop  (strike 0.36): ONE wide soft red crescent sweeping flat across the body, a thin hot trail on the blade.
  hit 2 Sweep (strike 0.34): the same wide red crescent, rising low-left -> high-right.
  hit 3 Slam  (strike 0.52): the air gathers first (0.28 s before), a big diagonal crescent, then a ring of red light + a crack line
                              runs out over the GROUND from the feet - the heaviest hit.
So: slow, wide, soft-edged and warm - NOT a thin rip. One VOICE for all three hits (same low air band, same warm body, same hot-air
glue layer); only the length, weight and the movement of the band change. Everything stays dark: master LPF 3.2 kHz, centroid < 700 Hz.
Two options with the same voice: A "Warm heavy", B "Deeper + longer tail".
Impact at LEAD = 0.20 s in every file (SoundClient would start it at StrikeAt - 0.18 s).
    .venv/Scripts/python.exe scripts/greatsword_basic_sounds_v3.py
    .venv/Scripts/python.exe scripts/preview.py output/greatsword_v3 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, moving_bp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "greatsword_v3")
os.makedirs(OUT, exist_ok=True)
RECIPES = []
LEAD = 0.20


def master(x, room=0.12, wet=0.07):
    x = Pedalboard([HighpassFilter(55), LowpassFilter(3200), HighShelfFilter(1800, gain_db=-5),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=4, release_ms=110),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def pk(dur, peak, t):
    return max(0.0, t - dur * peak)


def band(dur, seed, lo, hi, peak, width=0.3, up=0.0):
    """THE greatsword voice: a wide LOW air band (low Q = soft edged, like the crescent). up > 0 lets the band climb as the blade rises."""
    t = np.linspace(0, 1, n_of(dur))
    speed = np.exp(-((t - peak) / width) ** 2)
    centre = lo + (hi - lo) * speed + up * t
    x = moving_bp(rng(seed).standard_normal(len(t)), centre, 0.8) * speed ** 1.3
    return F.nrm(lp(x, 2600))


def warm_air(seed, dur):
    """the hot-air glue under every hit (same in all three): soft low rushing, the red heat of the blade."""
    t = t_axis(dur)
    x = lp(rng(seed).standard_normal(len(t)), 900) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return F.nrm(x)


def body(seed, size=1.0, tail=1.0):
    """dull heavy contact: a rounded low thump that rolls out (same recipe for all hits, only size changes)."""
    d = 0.5 * size * tail
    t = t_axis(d)
    x = lp(rng(seed).standard_normal(len(t)), 260) * np.exp(-t / (0.10 * size * tail))
    x = F.nrm(x)
    place(x, lp(F.dark_whoomp(seed + 1, 0.4 * size), 380), 0.0, 0.7)
    return F.nrm(x)


def ground(seed, dur=0.6):
    """hit 3 only: the ring + crack line running out over the ground - low sand rumble, no grit highs."""
    s = F.S("sand_pour")
    g = fit(resample_pitch(s[n_of(0.1):n_of(0.1) + n_of(0.6)], -9), dur)
    return F.nrm(lp(g, 900) * env_ar(len(g), 0.05, dur - 0.05, 1.6))


def render(name, events, total, design, timing, room=0.12, wet=0.07):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": name, "title": name, "approach": design, "sources": timing,
                    "processing": ["foley layers", "HPF 55", "LPF 3.2k", "shelf -5 dB @1.8k", "comp 3:1", "small room",
                                   "peak -3 dBFS, limiter"]})
    print("wrote", name)


for opt, tail, bodyg, label in (("A", 1.0, 0.9, "Warm heavy"), ("B", 1.5, 1.0, "Deeper + longer tail")):
    # 1 Chop: flat sweep across the body
    render(f"{opt}1_Chop", [
        (band(0.34, 11, 70, 520, 0.7, 0.3), pk(0.34, 0.7, LEAD), 0.9),
        (warm_air(12, 0.4), LEAD - 0.2, 0.3),
        (body(13, 0.9, tail), LEAD, bodyg),
    ], 0.5 + 0.5 * tail, f"{opt}: {label} - one wide low air band across the body, warm heat under it, dull rounded thump on contact",
        ["0.00-0.20 wide low air band", "0.20 contact (Strike)"])
    # 2 Sweep: same voice, the band CLIMBS (low-left -> high-right)
    render(f"{opt}2_Sweep", [
        (band(0.36, 21, 80, 620, 0.62, 0.3, up=260), pk(0.36, 0.62, LEAD), 0.9),
        (warm_air(22, 0.4), LEAD - 0.2, 0.3),
        (body(23, 0.9, tail), LEAD, bodyg),
    ], 0.5 + 0.5 * tail, f"{opt}: {label} - the same voice, the band rises as the blade climbs, then the same thump",
        ["0.00-0.22 rising low air band", "0.20 contact (Strike)"])
    # 3 Slam: air gathers, big diagonal crescent, ring + crack line over the ground
    render(f"{opt}3_Slam", [
        (F.suck(0.22, 31, 120, 700), 0.0, 0.3),
        (band(0.3, 32, 60, 440, 0.78, 0.3), pk(0.3, 0.78, LEAD), 1.0),
        (warm_air(33, 0.5), 0.0, 0.35),
        (body(34, 1.5, tail), LEAD, 1.0 * bodyg + 0.1),
        (ground(35, 0.6 * tail), LEAD + 0.02, 0.6),
    ], 0.5 + 1.1 * tail, f"{opt}: {label} - air gathers in, a big low crescent, the biggest thump, then the ring runs out over the ground",
        ["0.00-0.20 gather + crescent", "0.20 slam (Strike)", "0.22 ground ring"], 0.15, 0.09)

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
