"""PERFECT DODGE SOUND v3 (user 2026-12-05: NOT scratchy - a pure 'fing / ping' like a star twinkle, 'ฟิ๊งๆ ปิ๊งๆ').
Pitched sparkle: pure sine pings with a quick upward glide at the start (the 'fwi-' of fwing), fast exponential decay,
a faint octave partial for brightness. No metal / inharmonic bell partials, no noise scrape. The user explicitly asked for this
pitched sparkle (older rule 'no notes' is overridden for this one sound).
  S1 star ping    - one gliding ping, rings out ~0.3 s
  S2 twinkle two  - two quick ascending pings (fi-ing)
  S3 sparkle three- three ascending pings, a soft shimmer tail
-> output/perfect_dodge_v3/S<n>_*.wav + recipes.json

    .venv/Scripts/python.exe scripts/perfect_dodge_sounds_v3.py
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

from dsp import OUTPUT, SR, fade, n_of, place, save

OUT = os.path.join(OUTPUT, "perfect_dodge_v3")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def ping(f, dur=0.3, glide=1.6, glide_t=0.035, decay=9.0, partial=0.25, gain=1.0):
    """pure sine ping: starts at f/glide and slides up to f in glide_t seconds, then rings out exponentially."""
    n = n_of(dur)
    t = np.arange(n) / SR
    fr = f * (1 + (1 / glide - 1) * np.exp(-t / (glide_t / 3)))        # f/glide -> f
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) + partial * np.sin(2 * ph) * np.exp(-t * 6)
    x += 0.35 * np.sin(ph * 1.003)                                       # tiny detune = shimmer
    env = np.minimum(1, t / 0.002) * np.exp(-t * decay)
    return gain * x * env / 1.6


def master(x):
    x = Pedalboard([HighpassFilter(500), LowpassFilter(10000),
                    Compressor(threshold_db=-20, ratio=2.5, attack_ms=1, release_ms=80),
                    Reverb(room_size=0.18, wet_level=0.12, dry_level=0.9)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def snd(key, title, total, events, design):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"S{len(RECIPES) + 1}_{key}"
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": [],
                    "processing": ["sine pings", "HPF 500", "LPF 10k", "comp 2.5:1", "room 12 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


snd("StarPing", "star ping", 0.5, [
    (ping(3136, 0.45, glide=1.7, decay=8), 0.0, 1.0),
], "one pure ping that slides up into G7 and rings out")

snd("TwinkleTwo", "twinkle two", 0.55, [
    (ping(2637, 0.3, glide=1.6, decay=11), 0.0, 0.8),
    (ping(3951, 0.4, glide=1.5, decay=9), 0.075, 1.0),
], "two quick ascending pings, E7 then B7: fi-ing")

snd("SparkleThree", "sparkle three", 0.7, [
    (ping(2349, 0.25, glide=1.6, decay=12), 0.0, 0.65),
    (ping(3136, 0.3, glide=1.5, decay=11), 0.065, 0.85),
    (ping(4699, 0.5, glide=1.4, decay=8), 0.135, 1.0),
    (ping(6272, 0.3, glide=1.2, decay=16, partial=0.0), 0.2, 0.25),
], "three ascending pings (D7 G7 D8) and a faint high glint on top: ฟิ๊ง ปิ๊ง ปิ๊ง")

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, indent=1, ensure_ascii=False)
