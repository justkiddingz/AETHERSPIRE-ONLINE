"""PERFECT DODGE SOUND v2 (user: more "fwing", a little sharper / brighter than v1) (user 2026-12-05: gold glow around the character + a short 'fwing' so you know the dodge worked).
Same method / master as the mount + buff sounds: procedural organic foley (scripts/foley.py), warm, no notes / bells / metal.
'fwing' = a quick bright air-zip that rises and lets go, a hint of glittering grains on the tail. Short (< 0.6 s), plays on the player.
  P1 bright zip   - one fast, high, thin rising zip
  P2 double fwing - a quick low-to-high zip then a second higher flick (fwi-ing)
  P3 sharp glint  - high zip with thin bright air grains falling after it
-> output/perfect_dodge_v2/P<n>_*.wav + recipes.json

    .venv/Scripts/python.exe scripts/perfect_dodge_sounds_v1.py
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, fade, n_of, place, save

OUT = os.path.join(OUTPUT, "perfect_dodge_v2")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x):
    x = Pedalboard([HighpassFilter(300), LowpassFilter(9500), HighShelfFilter(4000, gain_db=2),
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
                    "processing": ["foley layers", "HPF 300", "LPF 9.5k", "shelf +2 dB @4k", "comp 3:1", "small room 7 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


snd("BrightZip", "bright zip", 0.4, [
    (F.zip_up(401, 0.14, 2200, 7200), 0.0, 0.9),
    (F.swish(0.25, 1500, 4500, 402, peak=0.3, width=0.18, q=3), 0.02, 0.3),
], "one fast, high, thin rising zip with a bright air flick under it")

snd("DoubleFwing", "double fwing", 0.5, [
    (F.zip_up(411, 0.12, 1500, 5200), 0.0, 0.8),
    (F.zip_up(412, 0.12, 3500, 8000), 0.1, 0.9),
    (F.swish(0.25, 1800, 5000, 413, peak=0.4, width=0.2, q=3), 0.06, 0.22),
], "a zip, then a second higher flick right after: fwi-ing")

snd("SharpGlint", "sharp glint", 0.55, [
    (F.zip_up(421, 0.13, 2500, 8000), 0.0, 0.85),
    (F.grain_burst(422, 0.3, 8, 13, 700), 0.1, 0.25),
    (F.swish(0.2, 2000, 5500, 423, peak=0.3, width=0.2, q=3), 0.03, 0.22),
], "high zip, then thin bright air grains falling away (still no bells)")

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, indent=1, ensure_ascii=False)
