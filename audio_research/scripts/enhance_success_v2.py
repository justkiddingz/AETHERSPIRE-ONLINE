"""ENHANCE SUCCESS v2 (user 2026-12-09: "เสียงติดให้เป็นเสียงแบบปิ๊งๆ เอาเสียงดนตรีผสมกัน").
The user explicitly asks for MUSICAL tones here (overrides the usual no-notes rule, for this one sound).
Bright plucked chime notes (C major pentatonic) + the soft grain sparkle / bubbles from v1.
    .venv/Scripts/python.exe scripts/enhance_success_v2.py   -> output/enhance_success_v2/
"""
import json
import os

import numpy as np

import foley as F
from dsp import OUTPUT, SR, env_ar, n_of, place, rng, save, t_axis
import enhance_sounds_v1 as V1   # reuses master / glint (also rewrites v1 files, harmless)

OUT = os.path.join(OUTPUT, "enhance_success_v2")
os.makedirs(OUT, exist_ok=True)
REC = []


def chime(freq, dur=0.7, bright=1.0, decay=0.22):
    """plucked glass-ish chime: fundamental + 2x + 3x (+ slightly inharmonic 4.1x), fast attack, exponential decay, tiny pitch settle."""
    t = t_axis(dur)
    f = freq * (1 + 0.006 * np.exp(-t / 0.02))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.5 * bright * np.sin(2 * ph) * np.exp(-t / (decay * 0.6)) + 0.25 * bright * np.sin(3 * ph) * np.exp(-t / (decay * 0.4)) \
        + 0.12 * bright * np.sin(4.1 * ph) * np.exp(-t / (decay * 0.25))
    x *= env_ar(len(t), 0.002, dur, 1.0) * np.exp(-t / decay)
    return x / (np.max(np.abs(x)) + 1e-12)


N = {"C6": 1046.5, "D6": 1174.7, "E6": 1318.5, "G6": 1568.0, "A6": 1760.0, "C7": 2093.0, "E7": 2637.0, "G5": 783.99, "C5": 523.25, "E5": 659.25}


def make(name, title, total, events, design):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), V1.master(x, lpf=11000))
    REC.append({"id": name, "title": title, "approach": design, "sources": ["synthesized chimes + foley sparkle"],
                "processing": ["HPF 70", "LPF 11k", "comp 3:1", "small room 8 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


make("E2C_Ping_ping", "SUCCESS C - 'ปิ๊ง-ปิ๊ง' two bright chimes (E6 then C7) + sparkle", 1.0,
     [(chime(N["E6"], 0.5), 0.0, 0.8), (chime(N["C7"], 0.8, 1.1, 0.3), 0.11, 1.0), (V1.glint(51, 0.5), 0.1, 0.35)],
     "short double ping, second one higher and longer, light sparkle tail")
make("E2D_Arpeggio_up", "SUCCESS D - fast rising arpeggio C-E-G-C + sparkle", 1.2,
     [(chime(N["C6"], 0.5), 0.0, 0.7), (chime(N["E6"], 0.5), 0.07, 0.75), (chime(N["G6"], 0.6), 0.14, 0.85),
      (chime(N["C7"], 1.0, 1.1, 0.35), 0.21, 1.0), (V1.glint(52, 0.6), 0.18, 0.4)],
     "4-note pentatonic run up, last note rings: classic 'level up' ping")
make("E2E_Ping_bubbles", "SUCCESS E - one ping + chord shimmer + rising bubbles (buff family)", 1.0,
     [(chime(N["G6"], 0.45), 0.0, 0.8), (chime(N["C7"], 0.9, 1.0, 0.3), 0.09, 0.9), (chime(N["E7"], 0.7, 0.8, 0.22), 0.09, 0.45),
      (F.bubble_pops(53, 0.6, semis=2, speed=(1.2, 2.0)), 0.0, 0.5), (V1.glint(54, 0.4), 0.12, 0.3)],
     "ping + octave/third shimmer over bubbles, blends with the game's buff sound")
make("E2F_Soft_ding", "SUCCESS F - soft 'ติ๊ง' single warm chime + tiny sparkle", 0.9,
     [(chime(N["A6"], 0.8, 0.7, 0.28), 0.0, 1.0), (chime(N["E7"], 0.4, 0.6, 0.12), 0.0, 0.3), (V1.glint(55, 0.4), 0.04, 0.3)],
     "one gentle chime, least busy of the set")
with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(REC, f, indent=1, ensure_ascii=False)
