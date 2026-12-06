"""PERFECT DODGE SOUND v1 (user 2026-12-05: gold glow around the character + a short 'fwing' so you know the dodge worked).
Same method / master as the mount + buff sounds: procedural organic foley (scripts/foley.py), warm, no notes / bells / metal.
'fwing' = a quick bright air-zip that rises and lets go, a hint of glittering grains on the tail. Short (< 0.6 s), plays on the player.
  P1 air zip      - one fast rising airy zip, soft landing
  P2 glint sweep  - zip + fine bright grains falling away (sparkle without bells)
  P3 breath ring  - a gather, the zip, a soft airy bloom (the gold glow opening)
-> output/perfect_dodge_v1/P<n>_*.wav + recipes.json

    .venv/Scripts/python.exe scripts/perfect_dodge_sounds_v1.py
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, fade, n_of, place, save

OUT = os.path.join(OUTPUT, "perfect_dodge_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x):
    x = Pedalboard([HighpassFilter(150), LowpassFilter(7000), HighShelfFilter(3500, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=2, release_ms=80),
                    Reverb(room_size=0.12, wet_level=0.07, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.07)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def snd(key, title, total, events, design):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"P{len(RECIPES) + 1}_{key}"
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": [],
                    "processing": ["foley layers", "HPF 150", "LPF 7k", "shelf -3 dB @3.5k", "comp 3:1", "small room 7 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


snd("AirZip", "air zip", 0.45, [
    (F.zip_up(301, 0.16, 900, 3800), 0.0, 0.9),
    (F.swish(0.3, 500, 2200, 302, peak=0.35, width=0.2), 0.04, 0.35),
], "one fast rising airy zip with a soft whoosh under it")

snd("GlintSweep", "glint sweep", 0.55, [
    (F.zip_up(311, 0.14, 1100, 4200), 0.0, 0.85),
    (F.grain_burst(312, 0.38, 4, 9, 900), 0.1, 0.28),
    (F.swish(0.25, 600, 2400, 313, peak=0.3, width=0.2), 0.03, 0.25),
], "zip, then fine bright grains falling away: sparkle made from air, not bells")

snd("BreathRing", "breath ring", 0.6, [
    (F.suck(0.1, 321, 400, 2200), 0.0, 0.3),
    (F.zip_up(322, 0.15, 1000, 4000), 0.08, 0.85),
    (F.whoosh(0.4, 323, 400, 1600, peak=0.3, width=0.3), 0.12, 0.3),
    (F.grain_burst(324, 0.3, 5, 10, 500), 0.2, 0.15),
], "tiny gather, the zip, then a soft airy bloom as the gold glow opens")

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, indent=1, ensure_ascii=False)
