"""MOUNT SMOKE SOUND v1 (user 2026-12-05: short smoke effect sound when pressing ride, ONE shared sound for every mount, 3 samples to hear).
Matches the white cloud puff VFX (MountClient `puff`: big fast burst, pieces pop outward in ~0.35 s, rise and fade in ~1.2 s).
Same method + master as the buff / dagger sounds: procedural organic foley (scripts/foley.py), warm, no notes / bells / clicks.
  M1 soft fwum   - a single round puff, short and dry
  M2 airy poof   - a quick puff + fine dust falling out of it
  M3 cloud billow- a small air gather, a fuller puff, soft hiss trailing off as the cloud rises
-> output/mount_smoke_v1/M<n>_*.wav + recipes.json

    .venv/Scripts/python.exe scripts/mount_smoke_sounds_v1.py
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, fade, n_of, place, save

OUT = os.path.join(OUTPUT, "mount_smoke_v1")
RECIPES = []


def master(x):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(6000), HighShelfFilter(3000, gain_db=-4),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=0.15, wet_level=0.08, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)          # pedalboard's limiter adds make-up: re-cap the peak


def snd(key, title, total, events, design):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"M{len(RECIPES) + 1}_{key}"
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": [],
                    "processing": ["foley layers", "HPF 80", "LPF 6k", "shelf -4 dB @3k", "comp 3:1", "small room 8 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


snd("SoftFwum", "soft fwum", 0.6, [
    (F.smoke_puff(201, 0.5), 0.0, 0.9),
], "one round dry puff: low noise burst + slower hiss, tiny sub drop")

snd("AiryPoof", "airy poof", 0.75, [
    (F.smoke_puff(211, 0.4), 0.0, 0.8),
    (F.grain_burst(212, 0.45, 2, -6, 700), 0.05, 0.22),
], "quick puff, then fine dust grains falling in pitch")

snd("CloudBillow", "cloud billow", 0.9, [
    (F.suck(0.1, 221, 250, 1200), 0.0, 0.3),
    (F.smoke_puff(222, 0.7), 0.08, 0.85),
    (F.whoosh(0.5, 223, 300, 1000, peak=0.3, width=0.3), 0.1, 0.25),
    (F.grain_burst(224, 0.4, 0, -8, 450), 0.25, 0.15),
], "tiny air gather, fuller puff, soft airy wash as the cloud rises")

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, indent=1, ensure_ascii=False)
