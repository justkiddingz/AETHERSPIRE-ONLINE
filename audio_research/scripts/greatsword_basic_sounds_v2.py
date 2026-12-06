"""GREATSWORD BASIC COMBO SOUNDS v2 (user 2026-12-06: "delete ALL old greatsword sounds, make new ones for me to listen to first").
The v1 set (Sword_* files, archived in Assets/Audio/_retired_greatsword) is gone from the game; nothing goes back in before the user says OK.
Different design from v1 (v1 = clean cut + dull body + ember crackle). Two NEW options per hit, chop / sweep / slam:
  C "Heavy air": long LOW air mass shoved aside (cloth + wind, no crackle), the contact is a deep wooden-stone thump that rolls out.
  D "Tearing cut": shorter, higher, sharper rip of air, the contact is a tight dry crack with very little body; the slam adds a grit burst.
Moves: GreatswordChop1 strike 0.36, GreatswordSweep2 0.34, GreatswordSlam3 0.52. Impact at LEAD = 0.20 s in every file
(SoundClient starts it at StrikeAt - 0.18 s, same as bow / spear / staff).
    .venv/Scripts/python.exe scripts/greatsword_basic_sounds_v2.py
    .venv/Scripts/python.exe scripts/preview.py output/greatsword_v2 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "greatsword_v2")
os.makedirs(OUT, exist_ok=True)
RECIPES = []
LEAD = 0.20


def master(x, room=0.12, wet=0.07):
    x = Pedalboard([HighpassFilter(60), LowpassFilter(6500), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.07)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def pk(dur, peak, t):
    return max(0.0, t - dur * peak)


def air_mass(seed, dur, peak=0.8):
    """C: a big slab of air pushed aside - very low band + slow cloth, no hiss."""
    sw = F.swish(dur, 90, 1100, seed, peak=peak, width=0.3, q=0.8)
    cloth = lp(F.S("cloth_swish")[: n_of(dur)], 1400) if len(F.S("cloth_swish")) >= n_of(dur) else sw * 0
    x = sw.copy()
    if len(cloth) == len(sw):
        x = F.nrm(sw) * 0.85 + F.nrm(cloth) * 0.35
    return F.nrm(x)


def rip(seed, dur, peak=0.85):
    """D: a thin fast rip of air."""
    return F.swish(dur, 380, 3200, seed, peak=peak, width=0.16, q=1.6)


def thump(seed, size=1.0):
    """C contact: deep rounded thump + a long low roll-out."""
    d = 0.5 * size
    t = t_axis(d)
    x = lp(rng(seed).standard_normal(len(t)), 320) * np.exp(-t / (0.11 * size))
    x = F.nrm(x)
    place(x, lp(F.dark_whoomp(seed + 1, 0.45 * size), 420), 0.0, 0.7)
    return F.nrm(x)


def crack(seed, size=1.0):
    """D contact: tight dry crack, short and bright-ish, almost no body."""
    d = 0.14 * size
    t = t_axis(d)
    x = bp(rng(seed).standard_normal(len(t)), 900, 3800) * np.exp(-t / (0.018 * size))
    place_body = lp(rng(seed + 1).standard_normal(len(t)), 500) * np.exp(-t / (0.03 * size))
    return F.nrm(F.nrm(x) * 0.9 + F.nrm(place_body) * 0.35)


def grit(seed, dur=0.5):
    return F.nrm(F.grain_burst(seed, dur, -2, 4, 1200)) * 0.8


def render(name, events, total, design, timing, room=0.12, wet=0.07):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": name, "title": name, "approach": design, "sources": timing,
                    "processing": ["foley layers", "HPF 60", "LPF 6.5k", "shelf -3 dB @3k", "comp 3:1", "small room",
                                   "peak -3 dBFS, limiter"]})
    print("wrote", name)


# ---- 1 Chop (strike 0.36 = LEAD 0.20 in file)
render("C1_Chop_HeavyAir", [
    (air_mass(11, 0.3, 0.7), pk(0.3, 0.7, LEAD), 0.9),
    (thump(12, 0.9), LEAD, 0.95),
], 0.8, "C: a slab of air shoved down, then a deep rounded thump that rolls out", ["0.00-0.20 air mass", "0.20 contact (Strike)"])
render("D1_Chop_Tearing", [
    (rip(21, 0.16), pk(0.16, 0.9, LEAD), 0.9),
    (crack(22, 0.9), LEAD, 0.9),
], 0.5, "D: a short sharp rip of air and a tight dry crack on contact", ["0.04-0.20 rip", "0.20 contact (Strike)"])

# ---- 2 Sweep (strike 0.34)
render("C2_Sweep_HeavyAir", [
    (air_mass(31, 0.42, 0.55), pk(0.42, 0.55, LEAD), 0.9),
    (thump(32, 0.85), LEAD, 0.85),
], 0.85, "C: the air mass travels sideways and keeps rolling after the thump", ["0.00-0.40 air mass", "0.20 contact (Strike)"])
render("D2_Sweep_Tearing", [
    (rip(41, 0.26, 0.6), pk(0.26, 0.6, LEAD), 0.9),
    (crack(42, 0.85), LEAD, 0.85),
], 0.55, "D: a longer rip that crosses the contact, then the crack", ["0.00-0.26 rip", "0.20 contact (Strike)"])

# ---- 3 Slam finisher (strike 0.52)
render("C3_Slam_HeavyAir", [
    (F.suck(0.2, 51, 160, 900), 0.0, 0.3),
    (air_mass(52, 0.22, 0.95), pk(0.22, 0.95, LEAD), 1.0),
    (thump(53, 1.6), LEAD, 1.0),
    (F.nrm(lp(F.S("sand_pour")[: n_of(0.5)], 1600)) * np.exp(-t_axis(0.5) / 0.2) * 0.5, LEAD + 0.02, 0.5),
], 1.2, "C: air pulled up, a heavy drop, huge low thump with a ground rumble underneath", ["0.00-0.20 rise", "0.20 slam (Strike)"], 0.16, 0.1)
render("D3_Slam_Tearing", [
    (F.suck(0.2, 61, 300, 1800), 0.0, 0.25),
    (rip(62, 0.2, 0.95), pk(0.2, 0.95, LEAD), 0.95),
    (crack(63, 1.4), LEAD, 1.0),
    (grit(64, 0.5), LEAD + 0.015, 0.55),
], 0.9, "D: sharp rise, a hard rip, a big dry crack and a burst of grit", ["0.00-0.20 rise", "0.20 slam (Strike)", "0.215 grit"], 0.14, 0.08)

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
