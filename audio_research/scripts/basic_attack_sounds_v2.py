"""BASIC ATTACK SOUNDS v2 - BOW with the string DRAW (user 2026-12-05: "เสียงธนูทำมาเพิ่มได้ไหม อิงจากเสียงสกิลเดิมแนวดึงสายคันธนู").
Bow A (soft thup + short whistle) was picked in v1; this round puts the dry draw creak of the bow skill set (draw_creak v2:
fine wood-fibre ticks that speed up and rise, NOT a low wobble) BEFORE the release. The release lands at LEAD = 0.20 s into
each file, so in game SoundClient starts the file at StrikeAt - 0.18 s.
    .venv/Scripts/python.exe scripts/basic_attack_sounds_v2.py
    .venv/Scripts/python.exe scripts/preview.py output/basic_attacks_v2 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "basic_attacks_v2")
os.makedirs(OUT, exist_ok=True)
RECIPES = []
LEAD = 0.20


def master(x):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=0.12, wet_level=0.06, dry_level=0.97)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.05)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def string_release(seed, size=1.0):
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


def draw_creak(seed, dur=0.5):
    """the bow skill set's draw creak v2: fine dry wood-fibre ticks speeding up and rising + a thin cloth/string rub, all above 600 Hz."""
    r = rng(seed)
    n = n_of(dur)
    x = np.zeros(n)
    c = F.S("wood_creak")
    t = 0.0
    while t < dur - 0.03:
        u = t / dur
        L = int(r.uniform(0.012, 0.03) * SR)
        st = int(r.uniform(0, len(c) - L - 1))
        g = F.hp(c[st:st + L], 700) * np.hanning(L)
        g = resample_pitch(g, 2 + 5 * u) if len(g) > 8 else g
        place(x, F.nrm(g) * (0.3 + 0.7 * u) * r.uniform(0.5, 1), t, 1.0)
        t += r.uniform(0.02, 0.06) * (1 - 0.6 * u)
    rub = F.moving_bp(r.standard_normal(n), 1200 + 1200 * np.linspace(0, 1, n), 3) * env_ar(n, dur * 0.8, dur * 0.2, 1.5) * 0.25
    return F.nrm(lp(F.hp(F.nrm(x) + rub, 600), 4500))


def option(key, title, events, design, timing, total=0.6):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"Bow_{key}"
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": timing,
                    "processing": ["foley layers", "HPF 80", "LPF 7k", "shelf -3 dB @3k", "comp 3:1", "small room 6 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# D1: plain - short dry draw ticks, then Bow A's thup + short whistle
option("D1_DrawThup", "Bow D1 - short draw creak + soft thup + short whistle", [
    (draw_creak(101, 0.19), 0.0, 0.55),
    (string_release(102, 0.9), LEAD, 0.9),
    (arrow_whistle(103, 0.22, 2600, 1500), LEAD + 0.01, 0.5),
], "Bow A exactly as picked, with the skill set's dry draw ticks leading in (0.19 s) - the cleanest",
    ["0.00-0.19 draw ticks (speeding up, rising)", "0.20 string release", "0.21-0.43 arrow whistle"])
# D2: lighter draw + a soft cloth rub of the fingers on the string right before the release
option("D2_FingerRub", "Bow D2 - light draw + finger/cloth rub + thup", [
    (draw_creak(111, 0.18) * 0.7, 0.0, 0.45),
    (F.nrm(lp(fit(F.S("cloth_swish")[n_of(0.25):n_of(0.4)], 0.1), 3500)) * np.hanning(n_of(0.1)), 0.09, 0.28),
    (string_release(112, 0.85), LEAD, 0.9),
    (arrow_whistle(113, 0.24, 2700, 1500), LEAD + 0.01, 0.5),
], "a quieter draw with a small cloth rub as the fingers let go - more 'archer' handling, softer",
    ["0.00-0.18 lighter draw ticks", "0.09 finger/cloth rub", "0.20 release", "0.21-0.45 whistle"])
# D3: a longer, fuller draw (two passes of ticks) with a small breath of air - the heavy-draw feel
option("D3_FullDraw", "Bow D3 - full draw creak + air breath + thup", [
    (draw_creak(121, 0.2), 0.0, 0.7),
    (F.suck(0.18, 122, 300, 1300) * 0.7, 0.02, 0.22),
    (string_release(123, 1.0), LEAD, 1.0),
    (arrow_whistle(124, 0.25, 2600, 1400), LEAD + 0.01, 0.55),
], "fuller and more tense: louder draw ticks over a faint pulled-air swell, then the thup - biggest, most 'bow' character",
    ["0.00-0.20 draw ticks louder", "0.02-0.20 faint air swell", "0.20 release", "0.21-0.46 whistle"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
