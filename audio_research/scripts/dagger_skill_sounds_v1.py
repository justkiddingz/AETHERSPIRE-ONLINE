"""DAGGER SKILL SOUNDS v1 (user 2026-12-04: "ต่อไปเสียงของสกิล เริ่มจาก dagger ก่อน เอามาให้ครบทุกสกิลให้ฉันฟัง").
Method = the one that produced the approved buff sound: procedural organic foley (scripts/foley.py) shaped per action, short,
warm (LPF 7 kHz, shelf down above 3 kHz), no notes / chords / bells, no hard "knock" heads.
Identity of the Dagger (Shadow) class: thin fast air cuts, shadow = air being sucked in / dark low whoomps, poison = hiss + bubbles.
Each file is laid out on the skill's REAL in-game timeline (t = 0 at key press, hits at Config.Skills.<id>.HitTimes / HitDelay)
so the user hears it as it would play. The generic hit thud (CombatHit_*) already plays on every damage number in game, so these
carry the SKILL's identity and only a light impact accent. The 3 buffs (B1-B3) use the shared buff sound already in game.
-> output/dagger_skills_v1/D<nn>_<slot>_<Skill>.wav + recipes.json

    .venv/Scripts/python.exe scripts/dagger_skill_sounds_v1.py
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, fade, n_of, place, save

OUT = os.path.join(OUTPUT, "dagger_skills_v1")
RECIPES = []


def master(x):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=0.18, wet_level=0.1, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)          # pedalboard's limiter adds make-up: re-cap the peak


def skill(slot, sid, title, total, events, design, timing):
    """events = [(layer, time_s, gain)]"""
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"D{len(RECIPES) + 1:02d}_{slot}_{sid}"            # numbered = preview order follows the skill list
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": f"{slot} {title}", "approach": design, "sources": timing,
                    "processing": ["foley layers on the in-game timeline", "HPF 80", "LPF 7k", "shelf -3 dB @3k", "comp 3:1",
                                   "small room 10 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# S1 Shadow Stab: dash up to 26 studs, stabs at 0.28 / 0.36  ->  "ชึบ-ชึบ" + crisp stab
skill("S1", "ShadowStab", "Shadow Stab", 0.8, [
    (F.suck(0.12, 101, 300, 1400), 0.0, 0.35),
    (F.whoosh(0.32, 102, 300, 1600, peak=0.7, width=0.3), 0.0, 0.8),
    (F.swish(0.12, 1500, 4200, 103, peak=0.6, width=0.15), 0.20, 0.9),
    (F.stab(104), 0.28, 0.55), (F.slice_tex(105), 0.28, 0.35),
    (F.swish(0.12, 1700, 4500, 106, peak=0.6, width=0.15), 0.28, 0.9),
    (F.stab(107), 0.36, 0.6), (F.slice_tex(108), 0.36, 0.35),
    (F.suck(0.25, 109, 1200, 300)[::-1] * 0.5, 0.40, 0.4),
], "dash whoosh -> two thin stab swishes 'ชึบ-ชึบ' + blade-in 'chuk' + shadow wisp out",
    ["0.00 shadow suck-in + dash whoosh (0.3-1.6 kHz)", "0.20 / 0.28 thin swishes (1.5-4.5 kHz) peaking on the stabs",
     "0.28 / 0.36 stab + slice texture (= HitTimes)", "0.40 wisp out"])

# A1 Dancing Blades: 2 low spins, hit at 0.6, radius 10
spins = [(0.08 + 0.11 * k, 1600 + 250 * (k % 2)) for k in range(8)]
skill("A1", "DancingBlades", "Dancing Blades", 1.3, [
    (F.suck(0.15, 111, 200, 1200), 0.0, 0.3),
    (F.whoosh(0.9, 112, 250, 1100, peak=0.5, width=0.35), 0.05, 0.55),
    *[(F.swish(0.14, lo, lo + 2400, 113 + k, peak=0.55, width=0.16), at, 0.5 + 0.06 * k) for k, (at, lo) in enumerate(spins)],
    *[(F.slice_tex(130 + k), 0.6 + 0.035 * k, 0.4) for k in range(4)],
    (F.dark_whoomp(140, 0.45), 0.58, 0.35),
], "spinning: a low body whoosh + 8 alternating blade swishes getting louder (2 spins) -> rapid slices on the hit",
    ["0.00 suck-in", "0.05-0.95 body whoosh", "0.08-0.85 8 swishes, one every 0.11 s", "0.60 hit (= HitDelay): 4 rapid slices + soft dark whoomp"])

# D1 Fade Step: fade into shadow, slide 9 studs, iframes - very light
skill("D1", "FadeStep", "Fade Step", 0.8, [
    (F.suck(0.25, 151, 250, 1300), 0.0, 0.7),
    (F.whoosh(0.35, 152, 300, 1200, peak=0.4, width=0.3), 0.22, 0.6),
    (F.grain_burst(153, 0.35, 0, -8, 500), 0.25, 0.18),
], "very light 'วูบ': air sucked in as the body fades, a soft slide whoosh, a faint shadow-dust trail",
    ["0.00 suck-in (fade)", "0.22 slide whoosh (move at HitDelay 0.25)", "0.25 faint grain trail falling in pitch"])

# S2 Nerve Strike: approach, stab the neck at 0.5, stun 5 s
skill("S2", "NerveStrike", "Nerve Strike", 0.9, [
    (F.swish(0.2, 600, 2200, 161, peak=0.7, width=0.25), 0.28, 0.6),
    (F.swish(0.1, 1600, 4000, 162, peak=0.6, width=0.15), 0.43, 0.8),
    (F.stab(163, 0.11), 0.5, 0.8), (F.slice_tex(164), 0.5, 0.25),
    (F.zip_up(165, 0.12, 500, 1500), 0.52, 0.35),
    (F.dark_whoomp(166, 0.35), 0.5, 0.3),
], "quick 'ฟึ่บ' lunge -> short crisp 'จึก' at the neck + a small rising zip = nerve locked (stun)",
    ["0.28 approach swish", "0.43 thin stab swish", "0.50 stab (= HitDelay) + slice", "0.52 stun zip (noise band 0.5 -> 1.5 kHz)"])

# A2 Venom Cyclone: smear poison, fling it around, hit at 0.7, DoT 8 s
skill("A2", "VenomCyclone", "Venom Cyclone", 1.4, [
    (F.splash(171), 0.15, 0.5),
    (F.bubble_pops(172, 0.3, -2), 0.18, 0.3),
    (F.whoosh(0.4, 173, 300, 1300, peak=0.75, width=0.25), 0.35, 0.6),
    (F.swish(0.18, 1200, 3500, 174, peak=0.6), 0.55, 0.6),
    (F.swish(0.18, 1100, 3200, 175, peak=0.6), 0.62, 0.55),
    (F.splash(176, 0.3), 0.7, 0.6),
    (F.sizzle(177, 0.7), 0.7, 0.4),
    (F.bubble_pops(178, 0.6, -6, (1.0, 1.4)), 0.78, 0.35),
], "poison: a little vial splash + bubbles while coating the blades -> fling (whoosh + 2 swishes) -> wet splash + hiss + bubbling",
    ["0.15 vial splash + bubbles (coat)", "0.35-0.75 fling whoosh + swishes", "0.70 hit (= HitDelay): splash + poison hiss",
     "0.78 bubbling tail (DoT ticks will get their own tiny pop)"])

# D2 Smoke Veil: slam the hilt, smoke bursts, jump back 8 studs, iframes 2.5 s
skill("D2", "SmokeVeil", "Smoke Veil", 1.4, [
    (F.stab(181, 0.06), 0.18, 0.25),
    (F.smoke_puff(182, 0.9), 0.22, 1.0),
    (F.whoosh(0.35, 183, 250, 1100, peak=0.5, width=0.3), 0.28, 0.5),
    (F.grain_burst(184, 0.8, -2, -10, 700), 0.3, 0.25),
], "soft 'ฟึ่ม' smoke burst (low noise + hiss, no explosion) + jump-back whoosh + smoke settling (grains falling)",
    ["0.18 hilt tap (very soft)", "0.22 smoke puff (HitDelay 0.25)", "0.28 jump-back whoosh", "0.30 smoke grains drifting down"])

# S3 Hemorrhage: leap up to 14 studs, X slashes at 0.6 and 0.78, bleed DoT 10 s
skill("S3", "Hemorrhage", "Hemorrhage", 1.4, [
    (F.suck(0.2, 191, 300, 1500), 0.0, 0.35),
    (F.whoosh(0.55, 192, 250, 1500, peak=0.75, width=0.3), 0.05, 0.75),
    *[(F.swish(0.11, 1500 + 200 * k, 4200, 193 + k, peak=0.6, width=0.15), at, 0.85)
      for k, at in enumerate((0.53, 0.6, 0.71, 0.78))],
    *[(F.slice_tex(200 + k), at, 0.4) for k, at in enumerate((0.6, 0.62, 0.78, 0.8))],
    (F.stab(205, 0.08), 0.6, 0.4), (F.stab(206, 0.08), 0.78, 0.45),
    (F.bubble_pops(207, 0.5, -12, (0.8, 1.0)), 0.85, 0.25),
], "leap whoosh -> 4 fast cuts (two X's) on the hits -> a low wet drip tail (bleed)",
    ["0.00 suck + leap whoosh", "0.53 / 0.60 / 0.71 / 0.78 four blade swishes", "0.60 / 0.78 slices + blade-in (= HitTimes)",
     "0.85 low slow bubbles = drip (bleed)"])

# A3 Umbral Flash: spring up, flash at the top at 0.8 (radius 11), stun 6 s
skill("A3", "UmbralFlash", "Umbral Flash", 1.6, [
    (F.suck(0.6, 211, 200, 1800), 0.15, 0.6),
    (F.whoosh(0.45, 212, 300, 1500, peak=0.4, width=0.3), 0.05, 0.6),
    (F.dark_whoomp(213, 0.6), 0.78, 1.0),
    (F.grain_burst(214, 0.5, 4, -6, 1500), 0.8, 0.6),
    (F.zip_up(215, 0.14, 500, 1700), 0.84, 0.35),
    (F.smoke_puff(216, 0.6) * 0.5, 0.85, 0.4),
], "'วืด' rising spring + shadow gathering (long suck) -> 'แปะ' flash: dark whoomp + burst of grains spreading + stun zip + smoke settling",
    ["0.05 spring whoosh", "0.15-0.75 shadow gathering (suck)", "0.80 flash (= HitDelay): dark whoomp + grain burst",
     "0.84 stun zip", "0.85 shadow smoke falling"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
