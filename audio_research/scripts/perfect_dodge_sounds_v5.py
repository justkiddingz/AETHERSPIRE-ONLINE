"""PERFECT DODGE SOUND v5 (user: same as v4 but LESS sharp - ping a fourth lower, steel ring lower + softer, tick darker, LPF 7.5k, high shelf down).
S1 = pure gliding ping (v3). The sword layer is the 'clash': a very short bright noise tick + a struck-steel ring made of
inharmonic partials (1, 2.76, 5.4, 8.9 x f) with fast decay - metallic but short, so the star ping still leads.
  K1 clink ping   - S1 ping, with a light single steel clink at the start (two blades touching)
  K2 blade clash  - S1 ping, with a harder clash: scrape 'shk' + ring, the ping blooms after the contact
-> output/perfect_dodge_v5/K<n>_*.wav (S0_StarPing_ref.wav = the v3 S1 for A/B) + recipes.json

    .venv/Scripts/python.exe scripts/perfect_dodge_sounds_v4.py
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighpassFilter, HighShelfFilter, Limiter, LowpassFilter, Pedalboard, Reverb

from dsp import OUTPUT, SR, bp, fade, n_of, place, rng, save
import sys
sys.argv = sys.argv[:1]
from perfect_dodge_sounds_v3 import ping

OUT = os.path.join(OUTPUT, "perfect_dodge_v5")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def steel_ring(f, dur=0.25, decay=22.0, seed=1, gain=1.0):
    """struck blade: inharmonic partials with their own decay, plus a 3 ms bright noise tick for the contact."""
    n = n_of(dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for ratio, g, d in ((1.0, 1.0, 1.0), (2.76, 0.6, 1.4), (5.40, 0.35, 2.2), (8.93, 0.18, 3.2)):
        x += g * np.sin(2 * np.pi * f * ratio * t + ratio) * np.exp(-t * decay * d)
    tick = bp(rng(seed).standard_normal(n), 2200, 5200) * np.exp(-t * 700)
    x = x / 2.0 + 0.9 * tick
    return gain * x * np.minimum(1, t / 0.0006)


def scrape(dur=0.09, seed=5):
    """blades sliding across each other: bright band noise that sweeps up fast ('shk')."""
    from dsp import moving_bp, env_ar
    n = n_of(dur)
    tt = np.linspace(0, 1, n)
    x = moving_bp(rng(seed).standard_normal(n), 1800 + 2200 * tt ** 0.8, 5)
    x = x * env_ar(n, 0.01, dur - 0.01, 1.3)
    return x / (np.max(np.abs(x)) + 1e-12)


def master(x):
    x = Pedalboard([HighpassFilter(500), LowpassFilter(7500), HighShelfFilter(3000, gain_db=-4),
                    Compressor(threshold_db=-20, ratio=2.5, attack_ms=1, release_ms=80),
                    Reverb(room_size=0.18, wet_level=0.12, dry_level=0.9)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def snd(prefix, key, title, total, events, design, proc):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"{prefix}_{key}"
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": [], "processing": proc})
    print("wrote", name)


P = ["sine ping", "steel ring (inharmonic partials) + noise tick", "HPF 500", "LPF 7.5k", "shelf -4 dB @3k", "comp 2.5:1", "room 12 %", "peak -3 dBFS, limiter"]

snd("S0", "StarPing_ref", "star ping (v3 S1, reference)", 0.5, [(ping(2349, 0.45, glide=1.7, decay=8), 0.0, 1.0)],
    "the approved base, unchanged", P)

snd("K1", "ClinkPing", "clink ping", 0.55, [
    (steel_ring(2900, 0.18, decay=30, seed=11), 0.0, 0.4),
    (ping(2349, 0.45, glide=1.7, decay=8), 0.012, 1.0),
], "the star ping with one light steel clink at the very start: two blades touching", P)

snd("K2", "BladeClash", "blade clash", 0.6, [
    (scrape(0.08, 21), 0.0, 0.3),
    (steel_ring(2300, 0.3, decay=18, seed=22), 0.04, 0.6),
    (steel_ring(3500, 0.2, decay=26, seed=23), 0.052, 0.25),
    (ping(2349, 0.45, glide=1.7, decay=8), 0.07, 0.95),
], "a harder clash: blade scrape, a double steel ring, then the star ping blooms out of the contact", P)

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, indent=1, ensure_ascii=False)
