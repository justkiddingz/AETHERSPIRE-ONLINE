"""DRILL SOCKET SOUNDS v1 (user 2026-12-10: small effect + sound for drilling a socket, "just small and light").
Played in the blacksmith window when a drill try is made: a short grind (stone drill biting), then the result:
  SUCCESS = a soft hollow pop + a little sand puff + tiny glint grains, FAIL = a small dry crack + a few crumbs falling.
Foley only (noise / grains), warm (LPF 6.5 kHz), no notes, no UI clicks. Two grind variants and two open variants to pick from.
    .venv/Scripts/python.exe scripts/drill_sounds_v1.py
-> output/drill_v1/*.wav + recipes.json
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, lp, n_of, place, rng, save, t_axis, moving_bp

OUT = os.path.join(OUTPUT, "drill_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x, lpf=6500):
    x = Pedalboard([HighpassFilter(70), LowpassFilter(lpf), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=2, release_ms=90),
                    Reverb(room_size=0.12, wet_level=0.07, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.0005, 0.05)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def nrm(x):
    return x / (np.max(np.abs(x)) + 1e-12)


def grind_stone(seed, dur=0.55):
    """a stone drill biting: gritty band noise chopped by a ~16 Hz twist, pitch creeping up, little grit ticks on top."""
    t = t_axis(dur)
    r = rng(seed)
    body = bp(r.standard_normal(len(t)), 700, 3400)
    twist = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(14 + 6 * t / dur) / SR * 1.0)
    twist = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(np.full(len(t), 15.0) + 8 * t / dur) / SR)
    x = body * twist * env_ar(len(t), 0.02, dur * 0.55, 1.2)
    for _ in range(int(dur * 38)):
        at = int(r.random() * (len(t) - 600))
        L = int(r.uniform(0.002, 0.006) * SR)
        x[at:at + L] += bp(r.standard_normal(L), 1800, 5200) * np.exp(-np.linspace(0, 6, L)) * r.uniform(0.15, 0.5)
    return nrm(x)


def grind_scrape(seed, dur=0.55):
    """softer, breathy scrape: a moving band-pass sweeping up on noise, slow wobble (wood-and-sand feel)."""
    t = t_axis(dur)
    r = rng(seed)
    n = r.standard_normal(len(t))
    centre = 900 + 1800 * (t / dur) ** 1.2
    x = moving_bp(n, centre, 2.2)
    x *= (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(np.full(len(t), 9.0)) / SR)) * env_ar(len(t), 0.03, dur * 0.5, 1.4)
    x += 0.25 * bp(r.standard_normal(len(t)), 300, 900) * env_ar(len(t), 0.02, dur * 0.4, 1.5)
    return nrm(x)


def pop(seed, dur=0.28):
    """soft hollow pop: short low-mid thump with a fast pitch drop + a breath of air."""
    t = t_axis(dur)
    r = rng(seed)
    f = 330 - 190 * np.clip(t / 0.06, 0, 1)
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ar(len(t), 0.0008, 0.07, 2.2)
    air = bp(r.standard_normal(len(t)), 1200, 4200) * env_ar(len(t), 0.001, 0.05, 2.5)
    return nrm(thump * 0.9 + air * 0.35)


def glint(seed, dur=0.35):
    n = n_of(dur)
    r = rng(seed)
    x = np.zeros(n)
    for i in range(22):
        u = i / 22
        at = int(u * (n - 3000) * (0.4 + 0.6 * u))
        L = int(r.uniform(0.007, 0.016) * SR)
        c = 1800 + 2600 * u
        x[at:at + L] += bp(r.standard_normal(L), c * 0.8, c * 1.25) * np.hanning(L) * (1.0 - u * 0.5)
    return nrm(x)


def sand_trickle(seed, dur=0.4):
    """a little sand falling out of the new hole: sparse soft ticks thinning out."""
    n = n_of(dur)
    r = rng(seed)
    x = np.zeros(n)
    for _ in range(40):
        u = r.random() ** 1.6
        at = int(u * (n - 1500))
        L = int(r.uniform(0.003, 0.009) * SR)
        x[at:at + L] += bp(r.standard_normal(L), 1400, 4200) * np.exp(-np.linspace(0, 6, L)) * (1 - u * 0.6) * r.uniform(0.3, 0.9)
    return nrm(x)


def crack(seed, dur=0.14):
    t = t_axis(dur)
    r = rng(seed)
    x = bp(r.standard_normal(len(t)), 900, 5500) * env_ar(len(t), 0.0004, 0.04, 3.5)
    x += bp(r.standard_normal(len(t)), 300, 1400) * env_ar(len(t), 0.001, 0.07, 3) * 0.5
    return nrm(x)


def crumbs(seed, dur=0.4):
    n = n_of(dur)
    r = rng(seed)
    x = np.zeros(n)
    for _ in range(16):
        u = r.random() ** 1.7
        at = int(u * (n - 1500))
        L = int(r.uniform(0.004, 0.012) * SR)
        x[at:at + L] += bp(r.standard_normal(L), 1500, 4500) * np.exp(-np.linspace(0, 6, L)) * (1 - u * 0.6) * r.uniform(0.4, 1.0)
    return nrm(x)


def sound(name, title, total, events, design):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": ["procedural foley"],
                    "processing": ["HPF 70", "LPF 6.5k", "shelf -3 dB @3k", "comp 3:1", "small room 7 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


sound("D1A_Grind_stone", "D1 Grind A - stone drill biting (gritty, ~16 Hz twist)", 0.7, [(grind_stone(1), 0.0, 1.0)],
      "gritty band noise chopped by a fast twist, pitch creeping up, grit ticks")
sound("D1B_Grind_scrape", "D1 Grind B - soft breathy scrape (sand and wood)", 0.7, [(grind_scrape(2), 0.0, 1.0)],
      "moving band-pass sweeping up on noise, slow wobble")
sound("D2A_Open_pop_glint", "D2 Hole opens A - soft pop + tiny glint grains", 0.6,
      [(pop(11), 0.0, 1.0), (glint(12, 0.35), 0.03, 0.55), (F.smoke_puff(13, 0.3), 0.0, 0.2)], "hollow pop, a few sparkle grains, tiny puff")
sound("D2B_Open_pop_sand", "D2 Hole opens B - soft pop + sand trickling out", 0.7,
      [(pop(21), 0.0, 1.0), (sand_trickle(22, 0.45), 0.05, 0.7)], "hollow pop, then a little sand falling out of the hole")
sound("D3A_Fail_crumble", "D3 Try fails - small dry crack + crumbs", 0.6,
      [(crack(31), 0.0, 1.0), (crumbs(32, 0.4), 0.05, 0.7)], "the drill slips: dry crack and a few crumbs")
sound("D4A_Success_full", "D4 Full: grind A + pop & glint (success)", 1.3,
      [(grind_stone(1), 0.0, 0.9), (pop(11), 0.58, 1.0), (glint(12, 0.35), 0.61, 0.55), (F.smoke_puff(13, 0.3), 0.58, 0.2)],
      "what the player hears on a successful try")
sound("D4B_Success_full_sand", "D4 Full: grind B + pop & sand (success)", 1.3,
      [(grind_scrape(2), 0.0, 0.9), (pop(21), 0.58, 1.0), (sand_trickle(22, 0.45), 0.63, 0.7)], "grind B variant of the success sequence")
sound("D4C_Fail_full", "D4 Full: grind A + crack & crumbs (fail)", 1.2,
      [(grind_stone(3), 0.0, 0.9), (crack(31), 0.58, 1.0), (crumbs(32, 0.4), 0.63, 0.7)], "what the player hears on a failed try")

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, indent=1, ensure_ascii=False)
