"""GREATSWORD (Berserker, lava red) REDONE SKILL SOUNDS v1 - POWER SLASH (stab + 3 presses) and SEARING UPPERCUT (diagonal cut + wrist twist x2).
Timing = the NEW Blender moves (Assets/Blender/GreatswordSkillsV2), t = 0 at key press:
  GsPowerSlash : raise 0-0.26, stab into ground ~0.42, PRESSES at 0.70 / 1.10 / 1.50 (deeper each time, lava spike rings), pull out 1.95-2.2, end 2.6
  GsUppercut   : cock 0-0.14, cut 0.14-0.30 STRIKE (blade driven in), wrist twists 0.46/0.62/0.78/0.94, pull out 1.06-1.26, end 1.5
Identity: heavy low blade air, dull ground / body contact, grinding stone + creak for the press / twist, lava = low ember crackle + hiss. No metal, no notes.
Two options each: A (clean) / B (heavier, longer lava tail).
    .venv/Scripts/python.exe scripts/greatsword_skill_sounds_v2.py
    .venv/Scripts/python.exe scripts/preview.py output/greatsword_skills_v2 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "greatsword_skills_v2")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x, room=0.16, wet=0.10):
    x = Pedalboard([HighpassFilter(70), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.09)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def pk(dur, peak, t):
    return max(0.0, t - dur * peak)


def big_cut(seed, dur=0.3, lo=150, hi=1700, peak=0.85):
    return F.swish(dur, lo, hi, seed, peak=peak, width=0.22, q=1.0)


def blade_body(seed, size=1.0):
    d = 0.3 * size
    t = t_axis(d)
    x = F.nrm(lp(rng(seed).standard_normal(len(t)), 600) * np.exp(-t / (0.06 * size)))
    place(x, lp(F.stab(seed + 1, 0.12), 1500), 0.0, 0.8)
    place(x, F.slice_tex(seed + 2, 0.06) * 0.35, 0.0, 1.0)
    return F.nrm(x)


def ember(seed, dur=0.5):
    return F.nrm(lp(F.sizzle(seed, dur), 3400) * np.exp(-t_axis(dur) / (dur * 0.4)))


def lava_hiss(seed, dur=0.8):
    """lava breathing: slow low crackle + soft hiss, swelling then fading."""
    t = t_axis(dur)
    x = F.nrm(lp(F.sizzle(seed, dur), 2600)) * env_ar(len(t), dur * 0.25, dur * 0.75, 1.6)
    return F.nrm(x)


def ground(seed, dur=0.4, semis=-6):
    g = fit(resample_pitch(F.S("sand_pour")[n_of(0.1):n_of(0.7)], semis), dur)
    x = F.nrm(lp(g, 2200) * np.exp(-t_axis(dur) / (dur * 0.35))) * 0.7
    place(x, lp(F.stab(seed, 0.14), 1300), 0.0, 1.0)
    return F.nrm(x)


def press(seed, size, dur=0.45):
    """the blade pushed DEEPER into stone: grinding grit pitched down + low body, bigger with size (1..3)."""
    g = fit(resample_pitch(F.S("sand_pour")[n_of(0.15):n_of(0.8)], -9 - 2 * size), dur)
    x = F.nrm(lp(g, 1500 + 300 * size) * env_ar(int(dur * SR), 0.02, dur - 0.02, 1.8))
    place(x, F.dark_whoomp(seed, 0.35 + 0.1 * size), 0.0, 0.5 + 0.12 * size)
    place(x, lp(F.stab(seed + 1, 0.12), 1200), 0.0, 0.5)
    return F.nrm(x)


def twist_creak(seed, up, dur=0.15):
    """blade turning in the wound: a short wood-creak grind, pitch up or down, plus a rub."""
    c = fit(resample_pitch(F.S("wood_creak")[n_of(0.1):n_of(0.6)], (-5 if up else -8)), dur)
    r = fit(resample_pitch(F.S("hand_rub")[n_of(0.05):n_of(0.5)], -6), dur)
    x = F.nrm(lp(c, 2200)) + 0.5 * F.nrm(lp(r, 2600))
    return F.nrm(x * env_ar(len(x), 0.02, dur - 0.02, 1.4))


def render(name, events, total, design, timing, room=0.16, wet=0.10):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": name, "title": name, "approach": design, "sources": timing,
                    "processing": ["foley layers on the in-game timeline", "HPF 70", "LPF 7k", "shelf -3 dB @3k", "comp 3:1",
                                   "small room", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# ---------------------------------------------------------------- POWER SLASH
def power_slash(tag, s, heavy):
    ev = [(F.suck(0.28, s + 1, 180, 1100), 0.0, 0.3),
          (big_cut(s + 2, 0.22, 120, 1500, 0.9), pk(0.22, 0.9, 0.40), 0.7),          # blade dropping to the ground
          (ground(s + 3, 0.4), 0.42, 0.8), (blade_body(s + 4, 1.1), 0.42, 0.6)]      # the stab
    for i, at in enumerate((0.70, 1.10, 1.50)):
        size = i + 1
        ev.append((press(s + 10 + i, size), at, 0.7 + 0.12 * i))
        ev.append((ember(s + 20 + i, 0.5 + 0.1 * i), at + 0.03, 0.22 + 0.06 * i))      # lava rings bursting out
        if heavy:
            ev.append((F.dark_whoomp(s + 30 + i, 0.6), at, 0.35 + 0.15 * i))
    ev.append((lava_hiss(s + 40, 1.0 if heavy else 0.6), 1.55, 0.35 if heavy else 0.22))
    ev.append((F.nrm(F.grain_burst(s + 41, 0.4, -4, 0, 700)), 1.98, 0.35))           # the blade dragged out
    ev.append((F.suck(0.25, s + 42, 300, 900)[::-1], 2.0, 0.2))
    render("PS_" + tag, ev, 2.7,
           "stab into the ground, then three grinding presses, each lower + heavier, with a lava crackle burst per press" + (" + deep rumble and a long lava breath" if heavy else ""),
           ["0.00-0.28 raise", "0.42 stab", "0.70 / 1.10 / 1.50 presses", "1.98 pull out"], 0.18 if heavy else 0.15, 0.12 if heavy else 0.09)


power_slash("A_Clean", 100, False)
power_slash("B_Heavy", 200, True)


# ---------------------------------------------------------------- SEARING UPPERCUT
def uppercut(tag, s, heavy):
    ev = [(F.swish(0.14, 200, 900, s + 1, peak=0.5, width=0.3), 0.0, 0.25),                       # cock over the shoulder
          (big_cut(s + 2, 0.2, 180, 2000, 0.88), pk(0.2, 0.88, 0.30), 0.85),                       # diagonal cut
          (blade_body(s + 3, 1.0 if not heavy else 1.3), 0.30, 0.85),                             # blade driven in
          (ember(s + 4, 0.5), 0.32, 0.3)]
    if heavy:
        ev.append((F.dark_whoomp(s + 5, 0.4), 0.30, 0.35))
    for i, at in enumerate((0.46, 0.62, 0.78, 0.94)):                                              # wrist twists
        ev.append((twist_creak(s + 10 + i, i % 2 == 0), at, 0.55))
        ev.append((ember(s + 20 + i, 0.25), at + 0.02, 0.18))
    ev.append((lava_hiss(s + 30, 0.9), 0.4, 0.3 if heavy else 0.2))
    ev.append((F.slice_tex(s + 31, 0.08) * 0.5, 1.08, 0.5))                                        # pulling out
    ev.append((F.swish(0.2, 200, 800, s + 32, peak=0.4, width=0.3), 1.05, 0.25))
    render("UP_" + tag, ev, 1.55,
           "diagonal heavy cut ending in a dull stab, four grinding wrist-twist creaks with lava ember, a drag out" + (", heavier body + lava breath" if heavy else ""),
           ["0.00-0.14 cock", "0.14-0.30 cut (impact 0.30)", "0.46 / 0.62 / 0.78 / 0.94 twists", "1.06-1.26 pull out"], 0.16, 0.1)


uppercut("A_Clean", 300, False)
uppercut("B_Heavy", 400, True)

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
