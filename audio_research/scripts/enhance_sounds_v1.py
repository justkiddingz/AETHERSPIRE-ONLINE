"""ENHANCE (+) SOUNDS v1 (user 2026-12-09: "ทำเสียงให้ฉันฟังหน่อย เสียงเคาะ ติด แตก").
Played to everyone within ~15 studs of the player who is enhancing: hammer on anvil x2, then SUCCESS or FAIL.
Two variants each so the user can pick. Warm (LPF 6.5 kHz), short, no bells / notes: the knock is a damped thud + a short,
dull metal tick (a forge hammer is metal, so the tick is allowed but kept dark); success = airy bubbles rising + soft glint of grains;
fail = dry crack + falling crumble + low thud.
    .venv/Scripts/python.exe scripts/enhance_sounds_v1.py
-> output/enhance_v1/*.wav + recipes.json
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, lp, n_of, place, rng, save, t_axis

OUT = os.path.join(OUTPUT, "enhance_v1")
RECIPES = []


def master(x, lpf=6500):
    x = Pedalboard([HighpassFilter(70), LowpassFilter(lpf), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=2, release_ms=90),
                    Reverb(room_size=0.15, wet_level=0.08, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.0005, 0.06)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def knock(seed, heavy=1.0, ring=1.0, dur=0.45):
    """hammer on anvil: thud body + noise transient + a short damped dark metal tick (inharmonic, not a note)."""
    t = t_axis(dur)
    r = rng(seed)
    thud = np.sin(2 * np.pi * np.cumsum(150 - 90 * np.clip(t / 0.05, 0, 1)) / SR) * env_ar(len(t), 0.001, 0.09, 2.5)
    click = bp(r.standard_normal(len(t)), 1800, 5500) * env_ar(len(t), 0.0005, 0.012, 3)
    tick = np.zeros(len(t))
    for f, g, d in ((830, 0.5, 0.11), (1370, 0.35, 0.08), (2210, 0.22, 0.05)):           # inharmonic damped modes, dark
        f *= 1.0 + r.uniform(-0.04, 0.04)
        tick += g * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    tick = lp(tick, 3200) * ring
    x = thud * 0.9 * heavy + click * 0.55 + tick * 0.35
    return x / (np.max(np.abs(x)) + 1e-12)


def crack(seed, dur=0.2):
    t = t_axis(dur)
    r = rng(seed)
    x = bp(r.standard_normal(len(t)), 900, 6000) * env_ar(len(t), 0.0004, 0.05, 3.5)
    x += bp(r.standard_normal(len(t)), 300, 1500) * env_ar(len(t), 0.001, 0.09, 3) * 0.6
    return x / (np.max(np.abs(x)) + 1e-12)


def crumble(seed, dur=0.6):
    """small pieces falling: sparse ticks that thin out."""
    n = n_of(dur)
    r = rng(seed)
    x = np.zeros(n)
    for _ in range(26):
        u = r.random() ** 1.7
        at = int(u * (n - 2000))
        L = int(r.uniform(0.004, 0.014) * SR)
        tk = bp(r.standard_normal(L), r.uniform(1500, 4500), r.uniform(5000, 7000)) * np.exp(-np.linspace(0, 6, L))
        x[at:at + L] += tk * (1 - u * 0.6) * r.uniform(0.4, 1.0)
    return x / (np.max(np.abs(x)) + 1e-12)


def glint(seed, dur=0.5):
    """soft sparkle: dense short grains of band noise rising in pitch, tapering off (no pitch, no bell)."""
    n = n_of(dur)
    r = rng(seed)
    x = np.zeros(n)
    for i in range(34):
        u = i / 34
        at = int(u * (n - 3000) * (0.35 + 0.65 * u))
        L = int(r.uniform(0.008, 0.02) * SR)
        c = 1400 + 3200 * u
        g = bp(r.standard_normal(L), c * 0.8, c * 1.25) * np.hanning(L)
        x[at:at + L] += g * (1.0 - u * 0.6)
    return x / (np.max(np.abs(x)) + 1e-12)


def sound(name, title, total, events, design, lpf=6500):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, lpf))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": ["procedural foley, laid on the effect timeline"],
                    "processing": ["HPF 70", "LPF 6.5k", "shelf -3 dB @3k", "comp 3:1", "small room 8 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# timeline of the picture: hit 1 at 0.46 s, hit 2 at 1.08 s (frames 11 / 26 at 24 fps), result word at 1.17 s
sound("E1A_Knock_heavy", "E1 Hammer on anvil A - heavy thud + dull tick", 0.6,
      [(knock(1, 1.0, 1.0), 0.0, 1.0)], "one strike: low thud, dark metal tick (play it twice: hit 2 is the same sound, pitched a bit lower in game)")
sound("E1B_Knock_dull", "E1 Hammer on anvil B - dull, almost no ring", 0.6,
      [(knock(2, 1.2, 0.35), 0.0, 1.0)], "one strike: thud-heavy, tiny tick, like a hammer on a padded anvil")
sound("E1C_Knock_x2_demo", "E1 Both strikes in a row (A, as in the picture)", 1.6,
      [(knock(1, 1.0, 1.0), 0.0, 0.85), (knock(3, 1.15, 1.1), 0.62, 1.0)], "demo of hit 1 + hit 2 at the picture's rhythm")

sound("E2A_Success_glint", "E2 SUCCESS A - soft sparkle grains rising + warm swell", 0.9,
      [(glint(11, 0.55), 0.0, 0.8), (F.whoosh(0.4, 12, 400, 2200, peak=0.7, width=0.3), 0.0, 0.35),
       (F.bubble_pops(13, 0.5, semis=2, speed=(1.2, 2.0)), 0.05, 0.4)],
      "grain sparkle going up + airy rise + a few bubbles: 'ติด!'")
sound("E2B_Success_bubbles", "E2 SUCCESS B - rising bubbles + light puff", 0.8,
      [(F.bubble_pops(21, 0.6, semis=0, speed=(1.0, 2.2)), 0.0, 0.9), (F.smoke_puff(22, 0.4), 0.0, 0.25),
       (glint(23, 0.35), 0.1, 0.45)], "like the buff sound family: bubbles rising, lighter puff underneath")

sound("E3A_Fail_crack", "E3 FAIL A - dry crack + crumble + low thud", 1.0,
      [(crack(31), 0.0, 1.0), (crumble(32, 0.7), 0.06, 0.7), (knock(33, 1.3, 0.0, 0.3), 0.02, 0.6)],
      "item breaks: sharp crack, thud, little pieces falling")
sound("E3B_Fail_shatter", "E3 FAIL B - brittle shatter, longer scatter", 1.2,
      [(crack(41), 0.0, 0.9), (crack(42, 0.14), 0.05, 0.6), (crumble(43, 0.95), 0.05, 0.9), (F.dark_whoomp(44, 0.35), 0.0, 0.35)],
      "double crack, many pieces scattering, dark whoomp underneath")

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, indent=1, ensure_ascii=False)
