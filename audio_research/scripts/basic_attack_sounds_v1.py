"""BASIC ATTACK SOUNDS v1 (user 2026-12-05): 3 options each for the DAGGER and the BOW basic attack, the user picks.
Basic attack = the light swing/shot sound played per combo hit. The generic hit thud already plays on every damage number, so these
carry ONLY the swing / release. In game SoundClient starts the file at StrikeAt - 0.12 s (melee) / - 0.02 s (bow): the contact
(dagger) falls at 0.12 s into the file, the string release (bow) at 0.02 s.  Same foley method + master chain as the skill sets.
    .venv/Scripts/python.exe scripts/basic_attack_sounds_v1.py
    .venv/Scripts/python.exe scripts/preview.py output/basic_attacks_v1 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "basic_attacks_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=0.12, wet_level=0.06, dry_level=0.97)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.05)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def string_release(seed, size=1.0):
    """bowstring let go: soft damped 'thup' (same recipe as the bow skill set)."""
    d = 0.14 * size
    t = t_axis(d)
    r = rng(seed)
    body = bp(r.standard_normal(len(t)), 180, 900 / size ** 0.5) * np.exp(-t / (0.022 * size))
    rattle = bp(r.standard_normal(len(t)), 900, 2600) * np.exp(-t / 0.012) * (0.5 + 0.5 * np.sin(2 * np.pi * 70 * t))
    c = F.S("cloth_swish")[n_of(0.3):n_of(0.42)]
    cl = fit(resample_pitch(c, -4), d) * np.exp(-t / 0.02)
    return F.nrm(F.nrm(body) + 0.45 * F.nrm(rattle) + 0.3 * F.nrm(cl))


def arrow_whistle(seed, dur=0.22, f0=2600, f1=1500):
    t = np.linspace(0, 1, n_of(dur))
    x = F.moving_bp(rng(seed).standard_normal(len(t)), f0 + (f1 - f0) * t, 5) * env_ar(len(t), 0.01, dur - 0.01, 1.6)
    return F.nrm(lp(x, 4800))


def option(weapon, key, title, total, events, design, timing):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"{weapon}_{key}"
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": timing,
                    "processing": ["foley layers", "HPF 80", "LPF 7k", "shelf -3 dB @3k", "comp 3:1", "small room 6 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# ------------------------------------------------------------------ DAGGER (contact at 0.12 s into the file)
# A: one thin fast air cut + a crisp fibre tick right on contact
option("Dagger", "A_ThinCut", "Dagger A - thin air cut", 0.32, [
    (F.swish(0.2, 800, 3400, 11, peak=0.62, width=0.16, q=2.0), 0.02, 0.8),
    (F.slice_tex(12, 0.05), 0.11, 0.3),
], "one narrow, quick air cut (band noise rushing up in pitch) with a tiny fibre tick as the edge passes - the cleanest and sharpest",
    ["0.02-0.22 thin swish, peak at 0.12 = contact", "0.11 crisp edge tick"])
# B: sleeve + blade: a cloth flick under a lower, softer swish (a wrist flick)
option("Dagger", "B_SleeveFlick", "Dagger B - sleeve + blade flick", 0.34, [
    (F.swish(0.22, 500, 2400, 21, peak=0.58, width=0.2, q=1.5), 0.02, 0.7),
    (F.nrm(lp(fit(F.S("cloth_swish")[n_of(0.25):n_of(0.4)], 0.14), 3800)) * np.hanning(n_of(0.14)), 0.03, 0.45),
    (F.slice_tex(22, 0.05), 0.12, 0.2),
], "a slightly softer, rounder swish riding on a cloth sleeve flick (the wrist turning over) - more body, less edge",
    ["0.03 cloth flick", "0.02-0.24 blade swish, peak ~0.12", "0.12 faint tick"])
# C: two very fast cuts 55 ms apart - the pair of daggers
option("Dagger", "C_TwinCut", "Dagger C - twin quick cuts", 0.34, [
    (F.swish(0.14, 900, 3200, 31, peak=0.6, width=0.18, q=2.0), 0.03, 0.65),
    (F.swish(0.16, 700, 3000, 32, peak=0.6, width=0.18, q=2.0), 0.09, 0.8),
    (F.slice_tex(33, 0.045), 0.13, 0.28),
], "two overlapping short cuts (left blade, then right blade, 60 ms apart) - the dual-dagger flurry feel, busier",
    ["0.03 first cut", "0.09 second cut (contact ~0.12)", "0.13 edge tick"])

# ------------------------------------------------------------------ BOW (string release at 0.02 s into the file)
# A: the plain soft thup + a short arrow whistle
option("Bow", "A_SoftThup", "Bow A - soft thup + short whistle", 0.4, [
    (string_release(41, 0.9), 0.02, 0.9),
    (arrow_whistle(42, 0.22, 2600, 1500), 0.03, 0.5),
], "the bow-set signature: a damped string 'thup' (no pitched note) with a short thin whistle as the arrow leaves - same family as the bow skills",
    ["0.02 string release", "0.03-0.25 arrow whistle gliding down"])
# B: lighter pluck, longer fine whistle going away
option("Bow", "B_LongWhistle", "Bow B - light thup + long fading whistle", 0.5, [
    (string_release(51, 0.75), 0.02, 0.75),
    (arrow_whistle(52, 0.38, 3000, 1100), 0.03, 0.55),
    (F.swish(0.12, 600, 2200, 53, peak=0.5, width=0.25), 0.02, 0.25),
], "a lighter string pluck, then a longer thin whistle that falls away as the arrow travels far - feels long-range",
    ["0.02 lighter release", "0.03-0.41 long whistle falling 3 kHz -> 1.1 kHz"])
# C: drier snap - more string rattle, whisk of the fingers/cloth, short air whip
option("Bow", "C_DrySnap", "Bow C - dry string snap + air whip", 0.36, [
    (string_release(61, 0.6), 0.02, 0.85),
    (F.slice_tex(62, 0.05), 0.02, 0.35),
    (arrow_whistle(63, 0.14, 3000, 2000), 0.03, 0.45),
    (F.swish(0.14, 700, 2800, 64, peak=0.4, width=0.2), 0.02, 0.3),
], "a tighter, drier snap (small light bow): string rattle + a fibre tick + a very short air whip - the quickest, lightest",
    ["0.02 snap", "0.02 fibre tick", "0.03-0.17 short whip"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
