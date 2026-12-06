"""GREATSWORD (Config key "Axe", Ember Greatsword, fire red) BASIC COMBO SOUNDS v1 - chop / sweep / slam, TWO options (A / B).
Identity: a big two-handed blade = long LOW air cut, dull heavy body on contact, a little ember crackle (red theme, no explosion),
the finisher slams into the ground (crunch + deep body + sparks of grit). No metal ring, no notes.
Real moves: AxeChop1 keys 0/.14/.26/.32/.36 STRIKE, AxeSweep2 0/.16/.26/.34 STRIKE, AxeSlam3 0/.20/.36/.45/.52 STRIKE.
Impact at LEAD = 0.20 s in each file, SoundClient starts it at StrikeAt - 0.18 s (like bow / spear / staff).
    .venv/Scripts/python.exe scripts/greatsword_basic_sounds_v1.py
    .venv/Scripts/python.exe scripts/preview.py output/greatsword_v1 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "greatsword_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []
LEAD = 0.20


def master(x, room=0.14, wet=0.08):
    x = Pedalboard([HighpassFilter(70), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.07)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def pk(dur, peak, t):
    return max(0.0, t - dur * peak)


def big_cut(seed, dur=0.3, lo=150, hi=1700, peak=0.85):
    """a heavy blade through air: low, wide, slow-building."""
    return F.swish(dur, lo, hi, seed, peak=peak, width=0.22, q=1.0)


def blade_body(seed, size=1.0):
    """dull heavy contact: low noise body + a soft flat 'chuk' (no ring)."""
    d = 0.3 * size
    t = t_axis(d)
    low = lp(rng(seed).standard_normal(len(t)), 600) * np.exp(-t / (0.06 * size))
    x = F.nrm(low)
    place(x, lp(F.stab(seed + 1, 0.12), 1500), 0.0, 0.8)
    place(x, F.slice_tex(seed + 2, 0.06) * 0.35, 0.0, 1.0)
    return F.nrm(x)


def ember(seed, dur=0.5):
    """small ember crackle left by the red blade: faded fire crackle."""
    return F.nrm(lp(F.sizzle(seed, dur), 3400) * np.exp(-t_axis(dur) / (dur * 0.4)))


def ground(seed, dur=0.4):
    s = F.S("sand_pour")
    g = fit(resample_pitch(s[n_of(0.1):n_of(0.1) + n_of(0.6)], -6), dur)
    x = F.nrm(lp(g, 2200) * np.exp(-t_axis(dur) / (dur * 0.35))) * 0.7
    place(x, lp(F.stab(seed, 0.14), 1300), 0.0, 1.0)
    return F.nrm(x)


def render(name, events, total, design, timing, room=0.14, wet=0.08):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": name, "title": name, "approach": design, "sources": timing,
                    "processing": ["foley layers", "HPF 70", "LPF 7k", "shelf -3 dB @3k", "comp 3:1", "small room",
                                   "peak -3 dBFS, limiter"]})
    print("wrote", name)


# ---- 1 Chop: lift 0-0.26, cut 0.26 -> 0.36 STRIKE (a 0.10 s drop)
render("B1A_Chop", [
    (F.swish(0.2, 150, 1000, 11, peak=0.5, width=0.3), 0.04, 0.3),
    (big_cut(12, 0.18, 150, 1700), pk(0.18, 0.88, LEAD), 0.85),
    (blade_body(13, 0.9), LEAD, 0.85),
], 0.7, "A: cloak / arm lift, then a heavy downward cut, dull body on contact (clean)", ["0.00-0.12 lift", "0.04-0.20 cut", "0.20 contact (Strike)"])
render("B1B_Chop_Ember", [
    (F.swish(0.2, 150, 1000, 21, peak=0.5, width=0.3), 0.04, 0.3),
    (big_cut(22, 0.2, 130, 1800), pk(0.2, 0.88, LEAD), 0.9),
    (blade_body(23, 1.1), LEAD, 0.95), (F.dark_whoomp(24, 0.35), LEAD, 0.35),
    (ember(25, 0.5), LEAD + 0.02, 0.28),
], 0.8, "B: the same cut, heavier body underneath and a short ember crackle after contact", ["0.04-0.20 cut", "0.20 contact + low body", "0.22 embers"])

# ---- 2 Sweep: wind-up 0-0.26, wide sweep 0.26 -> 0.34 STRIKE then follows through to 0.50
render("B2A_Sweep", [
    (F.swish(0.2, 150, 900, 31, peak=0.5, width=0.3), 0.0, 0.25),
    (big_cut(32, 0.3, 180, 1900, 0.62), pk(0.3, 0.62, LEAD), 0.85),
    (blade_body(33, 0.9), LEAD, 0.8),
], 0.7, "A: a wide horizontal sweep - the whoosh builds before contact and rolls on after it", ["0.00-0.20 coil", "0.02-0.32 sweep (peak at Strike)", "0.20 contact"])
render("B2B_Sweep_Ember", [
    (F.swish(0.2, 150, 900, 41, peak=0.5, width=0.3), 0.0, 0.25),
    (big_cut(42, 0.32, 150, 2000, 0.62), pk(0.32, 0.62, LEAD), 0.9),
    (blade_body(43, 1.1), LEAD, 0.9), (F.dark_whoomp(44, 0.35), LEAD, 0.3),
    (ember(45, 0.5), LEAD + 0.03, 0.28),
], 0.8, "B: the sweep with more weight at contact and an ember tail", ["0.00-0.20 coil", "0.20 contact + body", "0.23 embers"])

# ---- 3 Slam (finisher): lift 0-0.36, hang 0.36-0.45, drive down to 0.52 STRIKE
render("B3A_Slam", [
    (F.suck(0.2, 51, 200, 1200), 0.0, 0.3),
    (F.swish(0.2, 150, 900, 52, peak=0.5, width=0.3), 0.0, 0.25),
    (big_cut(53, 0.2, 120, 1800, 0.95), pk(0.2, 0.95, LEAD), 0.9),
    (blade_body(54, 1.5), LEAD, 1.0), (F.dark_whoomp(55, 0.7), LEAD, 0.7),
    (ground(56, 0.4), LEAD + 0.005, 0.7),
    (F.nrm(F.grain_burst(57, 0.5, -2, 4, 1000)) * 0.8, LEAD + 0.02, 0.4),
], 0.9, "A: the finisher - air pulled in as the blade rises, a short heavy drop, deep body + ground crunch + grit", ["0.00-0.20 rise", "0.20 slam (Strike)", "0.22 grit"], 0.16, 0.1)
render("B3B_Slam_Ember", [
    (F.suck(0.2, 61, 200, 1200), 0.0, 0.3),
    (F.swish(0.2, 150, 900, 62, peak=0.5, width=0.3), 0.0, 0.25),
    (big_cut(63, 0.22, 110, 1900, 0.95), pk(0.22, 0.95, LEAD), 0.95),
    (blade_body(64, 1.7), LEAD, 1.0), (F.dark_whoomp(65, 0.9), LEAD, 0.9),
    (ground(66, 0.5), LEAD + 0.005, 0.8),
    (F.nrm(F.grain_burst(67, 0.6, -3, 3, 1100)) * 0.8, LEAD + 0.02, 0.45),
    (ember(68, 0.9), LEAD + 0.03, 0.4),
], 1.1, "B: the finisher at full weight - bigger body, longer rumble, grit and an ember crackle rolling out", ["0.00-0.20 rise", "0.20 slam (Strike)", "0.23-1.0 embers"], 0.18, 0.12)

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
