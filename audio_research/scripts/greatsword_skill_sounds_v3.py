"""GREATSWORD (Berserker, lava red) - ALL SKILL SOUNDS v3, made in ONE go (user 2026-12-06: "why not make them all at once").
Same VOICE as the approved basic-attack set (greatsword_basic_sounds_v3, option A): wide LOW air band, warm hot-air glue, dull rounded thump,
low sand rumble for ground. Dark master (LPF 3.2 kHz), not shrill. Lava = low ember crackle + soft breath (LPF 1.6-2.4 kHz).
Buffs (Blazing Blade, Bloodfire Rage, Ember Heart) use the shared buff sound - no file here.
Timeline per skill, t = 0 at key press (real Config.Skills HitTimes + moves in GreatswordMoves / Blender):
  CinderCleave   dash 0-0.28, cuts 0.28 (rising) / 0.50 (backhand) / 0.78 (heavy chop, biggest)
  SearingUppercut (Molten Twist) cock 0-0.14, diagonal cut -> blade driven in 0.30, wrist twists 0.46/0.62/0.78/0.94, pull out 1.06-1.26
  MagmaCrusher   wind-up 0-0.5, smash 0.60, lava spikes burst, stun lava breath
  FlameWave      drive blade 0-0.35, wave bursts 0.35 over a 16-stud cone, burn crackle tail
  PowerSlash     (Volcanic Plunge) raise 0-0.26, stab 0.42, presses 0.70 / 1.10 / 1.50 (deeper, lava rings), pull out ~2.0
  LeapSlam       crouch + jump 0-0.6, air 0.6-0.8, landing 0.80 (stun shockwave r 11)
  GreatParry     _Skill = guard raised (cast); _Counter = dash to the attacker + 2 cuts at +0.22 / +0.50 after the trigger
  SanguineBulwark guard 0.5, block swell, heal breath
Output: output/greatsword_skills_v3/<SkillId>_Skill.wav (+ GreatParry_Counter.wav)
    .venv/Scripts/python.exe scripts/greatsword_skill_sounds_v3.py
    .venv/Scripts/python.exe scripts/preview.py output/greatsword_skills_v3 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, env_ar, fade, fit, lp, moving_bp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "greatsword_skills_v3")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x, room=0.15, wet=0.09):
    x = Pedalboard([HighpassFilter(55), LowpassFilter(3200), HighShelfFilter(1800, gain_db=-5),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=4, release_ms=110),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.1)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def pk(dur, peak, t):
    return max(0.0, t - dur * peak)


# ---- the voice (identical recipes to the approved basic set) ----
def band(dur, seed, lo, hi, peak, width=0.3, up=0.0):
    t = np.linspace(0, 1, n_of(dur))
    speed = np.exp(-((t - peak) / width) ** 2)
    x = moving_bp(rng(seed).standard_normal(len(t)), lo + (hi - lo) * speed + up * t, 0.8) * speed ** 1.3
    return F.nrm(lp(x, 2600))


def warm_air(seed, dur):
    t = t_axis(dur)
    return F.nrm(lp(rng(seed).standard_normal(len(t)), 900) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5)


def body(seed, size=1.0, tail=1.0):
    d = 0.5 * size * tail
    t = t_axis(d)
    x = F.nrm(lp(rng(seed).standard_normal(len(t)), 260) * np.exp(-t / (0.10 * size * tail)))
    place(x, lp(F.dark_whoomp(seed + 1, 0.4 * size), 380), 0.0, 0.7)
    return F.nrm(x)


def ground(seed, dur=0.6, semis=-9):
    s = F.S("sand_pour")
    g = fit(resample_pitch(s[n_of(0.1):n_of(0.1) + n_of(0.6)], semis), dur)
    return F.nrm(lp(g, 900) * env_ar(len(g), 0.05, dur - 0.05, 1.6))


def lava(seed, dur, peakat=0.3):
    """lava breathing: slow low crackle + soft hiss (dark)."""
    t = t_axis(dur)
    x = F.nrm(lp(F.sizzle(seed, dur), 2000)) * env_ar(len(t), dur * peakat, dur * (1 - peakat), 1.6)
    return F.nrm(x)


def ember(seed, dur=0.5):
    return F.nrm(lp(F.sizzle(seed, dur), 2200) * np.exp(-t_axis(dur) / (dur * 0.4)))


def grind(seed, size, dur=0.45):
    g = fit(resample_pitch(F.S("sand_pour")[n_of(0.15):n_of(0.8)], -9 - 2 * size), dur)
    x = F.nrm(lp(g, 1100 + 150 * size) * env_ar(int(dur * SR), 0.02, dur - 0.02, 1.8))
    place(x, lp(F.dark_whoomp(seed, 0.35 + 0.1 * size), 400), 0.0, 0.5 + 0.12 * size)
    return F.nrm(x)


def creak(seed, up, dur=0.15):
    c = fit(resample_pitch(F.S("wood_creak")[n_of(0.1):n_of(0.6)], (-5 if up else -8)), dur)
    r = fit(resample_pitch(F.S("hand_rub")[n_of(0.05):n_of(0.5)], -6), dur)
    x = F.nrm(lp(c, 1800)) + 0.5 * F.nrm(lp(r, 1800))
    return F.nrm(x * env_ar(len(x), 0.02, dur - 0.02, 1.4))


def render(name, events, total, design, timing, room=0.15, wet=0.09):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, max(0.0, at), g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": name, "title": name, "approach": design, "sources": timing,
                    "processing": ["foley layers on the in-game timeline", "HPF 55", "LPF 3.2k", "shelf -5 dB @1.8k", "comp 3:1",
                                   "small room", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# ---------------------------------------------------------------- CINDER CLEAVE (dash + 3 cuts)
render("CinderCleave_Skill", [
    (band(0.3, 11, 60, 420, 0.7, 0.35, up=100), pk(0.3, 0.7, 0.20), 0.7),                 # the dash: body rushing at the target
    (warm_air(12, 0.4), 0.0, 0.3),
    (band(0.2, 13, 70, 560, 0.7, 0.3, up=200), pk(0.2, 0.7, 0.28), 0.85),                  # cut 1 rising
    (body(14, 0.8), 0.28, 0.8),
    (band(0.2, 15, 70, 520, 0.5, 0.3), pk(0.2, 0.5, 0.50), 0.85),                         # cut 2 back-hand
    (body(16, 0.8), 0.50, 0.8),
    (band(0.3, 17, 55, 420, 0.8, 0.3), pk(0.3, 0.8, 0.78), 1.0),                          # cut 3 heavy chop
    (body(18, 1.5), 0.78, 1.0), (ground(19, 0.6), 0.80, 0.55), (ember(20, 0.6), 0.80, 0.25),
], 1.7, "a body rushing in, then three cuts of the same voice: rising, back-hand, and a heavy chop with ground rumble + embers",
    ["0.00-0.28 dash", "0.28 / 0.50 cuts", "0.78 chop (biggest)"])

# ---------------------------------------------------------------- MOLTEN TWIST (Searing Uppercut)
ev = [(F.swish(0.14, 90, 500, 31, peak=0.5, width=0.3), 0.0, 0.2),
      (band(0.26, 32, 70, 560, 0.75, 0.3, up=120), pk(0.26, 0.75, 0.30), 0.9),
      (body(33, 1.1), 0.30, 0.9), (ember(34, 0.5), 0.32, 0.28)]
for i, at in enumerate((0.46, 0.78)):                                                  # user 2026-12-06: only TWO twist sounds (one per back-and-forth)
    ev += [(creak(40 + i, i % 2 == 0, 0.3), at, 0.6), (ember(50 + i, 0.4), at + 0.03, 0.2)]
ev += [(lava(60, 1.0, 0.25), 0.4, 0.22), (F.slice_tex(61, 0.08) * 0.4, 1.08, 0.4),
       (band(0.25, 62, 70, 380, 0.4, 0.3), 1.0, 0.3)]
render("SearingUppercut_Skill", ev, 1.7,
       "diagonal cut ending in a dull stab, four low grinding wrist-twist creaks with lava embers, a drag out",
       ["0.14-0.30 cut (impact 0.30)", "0.46 / 0.78 twists (two only)", "1.06-1.26 pull out"])

# ---------------------------------------------------------------- MAGMA CRUSHER (smash + spikes + 4 s stun)
render("MagmaCrusher_Skill", [
    (F.suck(0.5, 71, 100, 600), 0.05, 0.35),
    (band(0.3, 72, 55, 440, 0.8, 0.3), pk(0.3, 0.8, 0.60), 1.0),
    (body(73, 1.6), 0.60, 1.0), (ground(74, 0.6), 0.62, 0.6),
    (ember(75, 0.8), 0.64, 0.35),
    (grind(76, 2, 0.4), 0.70, 0.45),                                                       # lava spikes pushing up round the target
    (lava(77, 1.8, 0.2), 0.75, 0.3),                                                       # the stun, held by lava
], 2.7, "air pulled in during the wind-up, one huge flat smash with ground rumble, lava spikes grinding up, a long soft lava breath for the stun",
    ["0.05-0.5 wind-up", "0.60 smash", "0.70 spikes", "0.75-2.5 lava breath"], 0.17, 0.11)

# ---------------------------------------------------------------- FLAME WAVE
render("FlameWave_Skill", [
    (F.suck(0.3, 81, 120, 700), 0.0, 0.3),
    (band(0.3, 82, 60, 460, 0.8, 0.3), pk(0.3, 0.8, 0.35), 0.9),
    (body(83, 1.2), 0.35, 0.85),
    (F.nrm(lp(F.S("sand_pour")[n_of(0.1):n_of(0.1) + n_of(0.9)], 1100)) * 0.7, 0.36, 0.5),
    (lava(84, 1.4, 0.15), 0.35, 0.45),                                                     # the wave of flame roaring out
    (ember(85, 1.0), 0.45, 0.3),
], 2.0, "blade driven in, a low roar of flame spreading out over the cone, then embers crackling where it burns",
    ["0.00-0.35 drive in", "0.35 wave bursts", "0.45-1.6 burn crackle"], 0.16, 0.1)

# ---------------------------------------------------------------- VOLCANIC PLUNGE (PowerSlash)
ev = [(F.suck(0.28, 91, 120, 700), 0.0, 0.3),
      (band(0.22, 92, 60, 420, 0.9, 0.3), pk(0.22, 0.9, 0.42), 0.8),
      (ground(93, 0.4, -6), 0.42, 0.7), (body(94, 1.0), 0.42, 0.6)]
for i, at in enumerate((0.70, 1.10, 1.50)):
    ev += [(grind(100 + i, i + 1), at, 0.7 + 0.12 * i), (ember(110 + i, 0.5 + 0.1 * i), at + 0.03, 0.22 + 0.06 * i),
           (F.dark_whoomp(120 + i, 0.6), at, 0.3 + 0.12 * i)]
ev += [(lava(130, 1.0, 0.25), 1.55, 0.3), (F.nrm(F.grain_burst(131, 0.4, -4, 0, 700)) * 0.5, 1.98, 0.3),
       (band(0.3, 132, 60, 340, 0.4, 0.3), 1.95, 0.25)]
render("PowerSlash_Skill", ev, 2.8,
       "blade dropped into the ground, then three grinding presses each lower and heavier with a lava burst per press, a drag out",
       ["0.42 stab", "0.70 / 1.10 / 1.50 presses", "1.98 pull out"], 0.17, 0.1)

# ---------------------------------------------------------------- LEAP SLAM
render("LeapSlam_Skill", [
    (F.suck(0.45, 141, 100, 500), 0.0, 0.3),
    (band(0.5, 142, 50, 360, 0.6, 0.35, up=60), 0.25, 0.55),                              # airborne rush
    (band(0.28, 143, 50, 440, 0.85, 0.3), pk(0.28, 0.85, 0.80), 1.0),                    # coming down
    (body(144, 2.0), 0.80, 1.0), (ground(145, 0.8), 0.82, 0.75),                         # landing + shockwave rumble
    (F.dark_whoomp(146, 0.9), 0.80, 0.5), (ember(147, 0.8), 0.85, 0.3),
], 2.2, "crouch, a long low rush through the air, then the biggest landing: huge thump, ground rumble rolling out as the stun wave",
    ["0.00-0.45 crouch + jump", "0.25-0.75 air", "0.80 landing"], 0.18, 0.12)

# ---------------------------------------------------------------- GREAT PARRY (guard + counter)
render("GreatParry_Skill", [
    (band(0.3, 151, 70, 380, 0.5, 0.35), 0.05, 0.5),
    (warm_air(152, 0.5), 0.0, 0.3), (body(153, 0.6), 0.25, 0.4),                          # guard planted
], 0.9, "the guard is raised: a soft low air swell and a small planted thump - then quiet while it waits",
    ["0.05-0.35 raise", "0.25 planted"])
render("GreatParry_Counter", [
    (band(0.3, 161, 60, 440, 0.7, 0.35, up=100), 0.0, 0.75),                              # dash at the attacker
    (band(0.2, 162, 70, 540, 0.7, 0.3, up=140), pk(0.2, 0.7, 0.22), 0.85), (body(163, 0.9), 0.22, 0.85),
    (band(0.2, 164, 70, 520, 0.5, 0.3), pk(0.2, 0.5, 0.50), 0.9), (body(165, 1.1), 0.50, 0.95),
    (ember(166, 0.5), 0.52, 0.2),
], 1.3, "t = 0 is the moment the guard is hit: dash at the attacker, counter-cut 1 at +0.22, counter-cut 2 at +0.50 (a bit heavier)",
    ["0.00-0.22 dash", "0.22 cut 1", "0.50 cut 2"])

# ---------------------------------------------------------------- SANGUINE BULWARK
render("SanguineBulwark_Skill", [
    (band(0.4, 171, 60, 380, 0.7, 0.35), pk(0.4, 0.7, 0.5), 0.8),
    (body(172, 1.3), 0.5, 0.9),
    (warm_air(173, 1.6), 0.5, 0.3),                                                       # the block holding (2.5 s, low and steady)
    (lava(174, 1.4, 0.4), 0.9, 0.2),                                                      # blood-red heat gathering for the heal
], 2.2, "guard slammed up, one dull heavy thump, then a low steady warm breath while the block holds",
    ["0.50 guard up", "0.5-2.1 block breath"], 0.14, 0.08)

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
