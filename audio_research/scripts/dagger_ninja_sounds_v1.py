"""NINJA dagger sounds v1 (user 2026-12-09: "ทำเสียงและนำเข้าเกมได้เลย"). Noise / foley only (no notes, bells, drums, metal).
Timings = the move beats of Assets/Blender/scripts/dagger_ninja_skills.py (LEAD 0.20 s for the basics, strike-synced).
Writes output/dagger_ninja_v1/*.wav, a listening page, and the atlas ../Assets/Audio/Rework/Daggers_Ninja.wav + regions_daggers_ninja.json
"""
import json
import os

import numpy as np

_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rework_sounds_v2.py"), encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- SWORD & SHIELD")[0])
_a, _b = _src.index("def nick(seed, t, g=0.7, hi=3200):"), _src.index('add(w, "Dagger_Slash1"')
exec(_src[_a:_b])
from dsp import load  # noqa: E402

OUT = os.path.join(OUTPUT, "dagger_ninja_v1")
os.makedirs(OUT, exist_ok=True)


def whir(seed, dur, f=1700):
    """a spinning shuriken: fluttering air, irregular (never periodic)"""
    t = t_axis(dur)
    a = moving_bp(rng(seed).standard_normal(len(t)), f * (0.75 + 0.5 * _wobble(seed + 1, dur, 14, 0.0)), 1.7)
    return nrm(lp(a * _wobble(seed + 2, dur, 42, 0.08) * env_ar(len(t), dur * 0.25, dur * 0.75, 1.2), 5200))


def plant(seed, t, g=0.45):
    """a kunai driving into ground / wood"""
    return [(F.stab(seed, 0.07), t, g), (wood(seed + 1, 0.55), t, g * 0.6)]


def lunge(seed, t, g=0.6):
    """a shadow shooting past"""
    return [(F.whoosh(0.15, seed, 350, 2300, peak=0.8), pk(0.15, 0.8, t), g), *nick(seed + 1, t, g, 3000), (F.stab(seed + 3, 0.06), t, g * 0.5)]


SOUNDS = []


def snd(key, total, events):
    SOUNDS.append((key, total, events))


snd("Dagger_Slash1", 0.6, E(*nick(1, LEAD, 0.9), (F.stab(3, 0.07), 0.2, 0.35), (whisper(4, 0.2), 0.2, 0.12)))
snd("Dagger_Slash2", 0.6, E(*nick(5, LEAD, 0.9, 3700), (F.stab(7, 0.07), 0.2, 0.35), (whisper(8, 0.2), 0.2, 0.12)))
snd("Dagger_Slash3", 0.85, E(*nick(11, 0.17, 0.75), *nick(13, LEAD, 0.95, 3000), (whir(15, 0.34), 0.13, 0.45), (F.stab(16, 0.1), 0.2, 0.5),
                             (F.dark_whoomp(17, 0.3), 0.2, 0.45), (rip(18, 0.1), 0.38, 0.4)))
snd("ShadowStab_Skill", 1.9, E((F.suck(0.22, 101, 250, 1600), 0.04, 0.45), *nick(102, 0.28, 0.75), (F.stab(104, 0.07), 0.28, 0.45), *nick(105, 0.40, 0.75, 3400),
                               (F.smoke_puff(107, 0.3), 0.30, 0.25), *lunge(110, 0.44), (F.smoke_puff(114, 0.25), 0.38, 0.2), *lunge(115, 0.52), *lunge(120, 0.64),
                               *lunge(125, 0.76, 0.7), (F.suck(0.2, 130, 300, 2400), 0.80, 0.5), *hanging_burst(131, 1.02, 1.1), (thud(140, 0.9), 1.02, 0.45)))
snd("DancingBlades_Skill", 2.3, E((F.whoosh(0.4, 201, 300, 1700, peak=0.6), 0.1, 0.4), (whir(202, 1.1), 0.36, 0.55), (whir(203, 0.9, 2300), 0.5, 0.3),
                                  *flurry(204, (0.52, 0.72, 0.92)), *[e for i in range(10) for e in plant(220 + i * 3, 0.52 + 0.05 * i, 0.28)],
                                  (F.suck(0.22, 260, 300, 2600), 1.18, 0.65), (F.zip_up(261, 0.2, 500, 2200), 1.2, 0.35), *hanging_burst(262, 1.38, 1.1)))
snd("NerveStrike_Skill", 2.0, E((F.swish(0.14, 600, 2800, 301, peak=0.85), pk(0.14, 0.85, 0.22), 0.55), (whir(302, 0.16, 2000), 0.18, 0.35), *plant(303, 0.32, 0.8),
                                (whisper(306, 0.8), 0.34, 0.35), (F.smoke_puff(307, 0.4), 0.46, 0.7), (F.suck(0.14, 308, 400, 2400), 0.40, 0.4),
                                (F.whoosh(0.16, 309, 500, 2600, peak=0.4), 0.52, 0.5), *nick(310, 0.70, 0.8), (F.stab(312, 0.08), 0.70, 0.6),
                                *nick(313, 0.85, 0.8, 3400), (F.stab(315, 0.08), 0.85, 0.6), *hanging_burst(320, 1.08, 1.2), (wood(330, 1.2), 1.08, 0.45),
                                (thud(331, 0.8), 1.08, 0.4)))
snd("VenomCyclone_Skill", 2.2, E((F.suck(0.3, 501, 220, 1400), 0.12, 0.4), (whir(502, 1.0, 900), 0.36, 0.8), (F.whoosh(0.95, 503, 200, 1500, peak=0.6, width=0.4), 0.38, 0.55),
                                 *[e for i, t in enumerate((0.75, 0.98, 1.21)) for e in ((F.swish(0.2, 250, 2000, 510 + i, peak=0.85), pk(0.2, 0.85, t), 0.8),
                                                                                        (F.slice_tex(515 + i, 0.06), t, 0.5), (F.stab(520 + i, 0.07), t, 0.35))],
                                 *nick(530, 1.38, 0.9), (F.splash(532, 0.28), 1.38, 0.7), (F.dark_whoomp(533, 0.4), 1.38, 0.7), (crunch(534, 0.3), 1.40, 0.4),
                                 (lp(F.sizzle(535, 0.9), 4200), 0.8, 0.28), (F.bubble_pops(536, 0.7), 1.42, 0.35)))
snd("Hemorrhage_Skill", 2.1, E((F.suck(0.4, 401, 250, 1700), 0.1, 0.45), *flurry(402, (0.6, 0.8, 1.0)), *[e for i in range(9) for e in plant(440 + i * 3, 0.80 + 0.035 * i, 0.3)],
                               (F.splash(420, 0.2), 1.0, 0.3), *hanging_burst(421, 1.32), (F.splash(430, 0.3), 1.34, 0.65), (F.bubble_pops(431, 0.55), 1.45, 0.3)))
snd("UmbralFlash_Skill", 2.3, E((F.suck(0.5, 601, 200, 1800), 0.08, 0.5), (F.whoosh(0.22, 603, 400, 2400, peak=0.8), 0.36, 0.55), (whir(604, 0.45, 2000), 0.65, 0.55),
                                *[e for i in range(12) for e in plant(610 + i * 3, 0.94 + 0.012 * i, 0.26)], (lp(F.sizzle(650, 0.35), 3500), 1.0, 0.3),
                                (F.suck(0.2, 651, 150, 1500), 1.12, 0.55), *hanging_burst(652, 1.34, 1.15), (thud(660, 1.3), 1.34, 0.65),
                                (crunch(661, 0.35), 1.36, 0.35), (whisper(662, 0.6), 1.40, 0.3)))
snd("FadeStep_Skill", 0.9, E((F.smoke_puff(701, 0.55), 0.11, 0.85), (wood(702, 1.1), 0.17, 0.7), (F.whoosh(0.24, 703, 300, 2000, peak=0.35), 0.17, 0.6),
                             *nick(704, 0.55, 0.35), (whisper(706, 0.35), 0.35, 0.18)))
snd("SmokeVeil_Skill", 1.4, E((F.swish(0.18, 300, 1500, 801, peak=0.9), pk(0.18, 0.9, 0.25), 0.45), (wood(802, 0.6), 0.25, 0.45), (F.smoke_puff(803, 0.85), 0.25, 1.0),
                              (F.whoosh(0.5, 804, 200, 1300, peak=0.35), 0.35, 0.5), (whir(805, 0.5, 2100), 0.6, 0.18), (lp(F.sizzle(806, 0.8), 3800), 0.4, 0.18)))

rows = []
for key, total, events in SOUNDS:
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    basic = key.startswith("Dagger_")
    save(os.path.join(OUT, key + ".wav"), master(x, CUT["Daggers"], 0.12 if basic else 0.18, 0.06 if basic else 0.10))
    rows.append(key)

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write('<meta charset="utf-8"><title>Ninja dagger sounds v1</title><body style="font-family:sans-serif;background:#111;color:#eee">'
            + "".join('<p>%s<br><audio controls src="%s.wav"></audio></p>' % (k, k) for k in rows))

dst = os.path.normpath(os.path.join(OUT, "..", "..", "..", "Assets", "Audio", "Rework"))
parts, at, regions = [np.zeros(n_of(0.1))], 0.1, {}
for key in rows:
    x = load(os.path.join(OUT, key + ".wav"))
    regions[key] = [round(at, 4), round(len(x) / SR, 4)]
    parts += [x, np.zeros(n_of(0.5))]
    at += len(x) / SR + n_of(0.5) / SR
save(os.path.join(dst, "Daggers_Ninja.wav"), np.concatenate(parts))
json.dump(regions, open(os.path.join(dst, "regions_daggers_ninja.json"), "w", encoding="utf-8"), indent=1)
print(len(rows), "sounds,", round(at, 1), "s ->", dst)
for k, v in regions.items():
    print(k, v)
