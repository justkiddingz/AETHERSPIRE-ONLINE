"""GREATSWORD sounds for the second rework (user 2026-12-08: "make new sounds, based on the old ones, and put them in the game").
Same voice as rework_sounds_v2.py (low air, soft thuds, thorns, growl, heart; noise / foley only, no tones), re-timed to the new moves,
plus the jaw: wake (growl + creak), bite (dry clack + crunch + tear). Basics = the approved greatsword_v3 files with the second beat added.
    .venv/Scripts/python.exe scripts/greatsword_basic_sounds_v3.py     (rebuilds the approved basics)
    .venv/Scripts/python.exe scripts/gs_jaw_sounds.py
-> output/gs_jaw/*.wav + ../Assets/Audio/Rework/Greatsword_Jaw.wav + gs_jaw_regions.json (one upload, PlaybackRegions)
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "rework_sounds_v2.py"), encoding="utf-8").read()
exec(compile(_src.split("# ---------------------------------------------------------------- SWORD & SHIELD")[0], "v2_head", "exec"))
from dsp import load  # noqa: E402

OUTDIR = os.path.join(OUTPUT, "gs_jaw")
os.makedirs(OUTDIR, exist_ok=True)


def hew(seed, t, dur=0.26, g=1.0):
    return (F.swish(dur, 140, 1200, seed, peak=0.88, width=0.2), pk(dur, 0.88, t), g)


def bite(seed, t, size=1.0, g=1.0):
    """the jaw closing: two dry heavy clacks, crunch, a tear and a body thud"""
    return [(wood(seed, 1.2 * size), t, 0.75 * g), (wood(seed + 1, 0.7 * size), t + 0.018, 0.5 * g), (crunch(seed + 2, 0.22 * size), t, 0.8 * g),
            (rip(seed + 3, 0.09 * size), max(0.0, t - 0.03), 0.5 * g), (thud(seed + 4, 0.9 * size), t, 0.75 * g)]


def wake(seed, t, dur=0.45, g=0.55):
    """the blade waking up: a beast breathing out + gristle creaking"""
    return [(growl(seed, dur, 110, 400), t, g), (creak(seed + 1, dur * 0.8), t + 0.04, g * 0.45)]


S = []


def add(key, total, events, lead_basic=False):
    S.append((key, total, events))


# ---------------------------------------------------------------- skills: file t = move time
add("CinderCleave_Skill", 1.9, E((F.whoosh(0.3, 101, 160, 1100, peak=0.75), 0.18, 0.65), hew(102, 0.46), (thud(103, 0.8), 0.46, 0.7), (rip(104, 0.1), 0.38, 0.4),
                                 hew(105, 0.8), (thud(106, 0.9), 0.8, 0.75), (rip(107, 0.1), 0.72, 0.4), *wake(108, 0.86, 0.34, 0.5),
                                 hew(109, 1.24, 0.3), *bite(110, 1.24, 1.3), (thorns(111, 0.4), 1.25, 0.65), (F.dark_whoomp(112, 0.5), 1.25, 0.5)))
add("SearingUppercut_Skill", 3.1, E(*wake(201, 0.28, 0.5), (heart(202), 0.45, 0.5), hew(203, 0.92, 0.24), (F.stab(204, 0.14), 0.92, 0.8), (thud(205, 0.8), 0.92, 0.7),
                                    *bite(206, 1.10, 1.3), (growl(207, 0.3, 120, 420), 1.14, 0.45),
                                    *bite(210, 1.34, 0.7, 0.75), (rip(215, 0.16), 1.40, 0.55), *bite(220, 1.58, 0.7, 0.75), (rip(225, 0.16), 1.64, 0.55),
                                    *bite(230, 1.80, 0.7, 0.75), (growl(235, 0.28, 130, 440), 1.80, 0.4), *bite(240, 1.98, 0.8, 0.8), (heart(245), 2.1, 0.5),
                                    (F.whoosh(0.26, 246, 150, 1200, peak=0.9), pk(0.26, 0.9, 2.40), 0.7), hew(247, 2.40, 0.24), (rip(248, 0.24), 2.38, 0.95),
                                    (thud(249, 1.4), 2.40, 0.9), (thorns(250, 0.35), 2.42, 0.6), (ember(251, 0.6), 2.55, 0.2)))
add("MagmaCrusher_Skill", 2.2, E((growl(301, 0.5, 100, 340), 0.15, 0.4), hew(302, 0.82, 0.34), (slap(303, 1.6), 0.82, 0.8), (thud(304, 1.4), 0.82, 0.85),
                                 *wake(305, 0.94, 0.42, 0.5), (F.suck(0.3, 306, 200, 1000), 1.12, 0.35), hew(307, 1.46, 0.34), *bite(308, 1.46, 1.8),
                                 (thud(313, 1.9), 1.46, 1.0), (F.whoosh(0.55, 314, 120, 800, peak=0.2, width=0.4), 1.47, 0.5), (rumble(315, 0.6), 1.5, 0.45),
                                 (F.zip_up(316, 0.2, 300, 900), 1.66, 0.22)))
add("PowerSlash_Skill", 4.8, E((F.swish(0.2, 200, 1200, 401), 0.18, 0.55), (thud(402, 1.0), 0.34, 0.75), (F.stab(403, 0.14), 0.34, 0.65), *wake(404, 0.62, 0.55, 0.65),
                               (heart(406), 0.84, 0.45), (heart(407), 1.14, 0.45),
                               hew(408, 1.52, 0.34), *bite(409, 1.52, 1.2), (thorns(414, 0.4, 9), 1.52, 0.7),
                               hew(415, 2.04, 0.3), *bite(416, 2.04, 1.1), (thorns(421, 0.35, 8), 2.04, 0.65),
                               (F.suck(0.55, 422, 150, 1000), 2.55, 0.45), *wake(423, 2.6, 0.65, 0.6),
                               hew(425, 3.32, 0.34), (thud(426, 1.7), 3.32, 0.95), (thorns(427, 0.4, 10), 3.32, 0.7),
                               (rumble(428, 0.45), 3.34, 0.7), (growl(429, 0.4, 80, 300), 3.34, 0.7),
                               *bite(430, 3.62, 2.2), (thud(435, 2.2), 3.62, 1.0), (F.dark_whoomp(436, 0.9), 3.62, 0.7), (thorns(437, 0.55, 16), 3.63, 0.9),
                               (rumble(438, 0.9), 3.68, 0.5), (rip(439, 0.22), 4.05, 0.4)))
add("FlameWave_Skill", 2.1, E((F.swish(0.2, 200, 1100, 501), 0.12, 0.45), hew(502, 0.52, 0.28), (thud(503, 0.9), 0.52, 0.6),
                              (F.whoosh(0.4, 504, 160, 1200, peak=0.35, width=0.4), 0.55, 0.55), (crunch(505, 0.14), 0.66, 0.45), (crunch(506, 0.14), 0.8, 0.45),
                              *bite(507, 0.95, 0.8, 0.7), hew(512, 0.98, 0.3), (thud(513, 1.1), 0.98, 0.8), (growl(514, 0.45, 100, 360), 0.98, 0.55),
                              (F.whoosh(0.5, 515, 130, 1000, peak=0.5, width=0.4), 1.0, 0.65), (rumble(516, 0.5), 1.0, 0.5),
                              (thorns(517, 0.25, 6), 1.1, 0.55), (thorns(518, 0.25, 6), 1.28, 0.55), *bite(519, 1.45, 1.6), (F.dark_whoomp(524, 0.5), 1.45, 0.5)))
add("LeapSlam_Skill", 2.3, E((crunch(601, 0.2), 0.34, 0.6), (F.whoosh(0.42, 602, 150, 1100, peak=0.55), 0.42, 0.7), (growl(603, 0.45, 120, 420), 0.55, 0.5),
                             hew(604, 1.02, 0.36), (thud(605, 2.0), 1.02, 1.0), (thorns(606, 0.55, 16), 1.02, 0.85), (F.dark_whoomp(607, 0.8), 1.02, 0.65),
                             *bite(608, 1.24, 1.5), *bite(613, 1.265, 1.0, 0.7), (rumble(618, 0.8), 1.28, 0.45)))
add("GreatParry_Skill", 2.8, E((F.swish(0.3, 200, 1200, 701), 0.08, 0.55), (F.whoosh(0.9, 702, 180, 1100, peak=0.5, width=0.4), 0.2, 0.5), (wood(703, 1.5), 0.46, 0.4),
                               *wake(704, 0.4, 0.5, 0.4), (heart(706), 0.6, 0.55), (heart(707), 1.2, 0.5), (heart(708), 1.8, 0.45), (heart(709), 2.4, 0.4)))
add("GreatParry_Counter", 1.4, E((shatter(711, 0.8), 0.0, 0.35), (slap(712, 1.2), 0.0, 0.7), (F.whoosh(0.22, 713, 200, 1500, peak=0.85), 0.04, 0.8),
                                 hew(714, 0.30, 0.2), (thud(715, 1.0), 0.30, 0.8), (growl(716, 0.34, 120, 420), 0.34, 0.45), hew(717, 0.68, 0.24),
                                 *bite(718, 0.68, 1.6), (thorns(723, 0.35), 0.69, 0.7)))
add("SanguineBulwark_Skill", 3.1, E((F.whoosh(0.4, 801, 140, 900, peak=0.9), pk(0.4, 0.9, 0.46), 0.5), (thud(802, 1.5), 0.46, 0.9), (thorns(803, 0.4, 12), 0.46, 0.8),
                                    *bite(804, 0.62, 1.7, 0.9), (heart(809), 0.9, 0.5), (heart(810), 1.5, 0.5), (heart(811), 2.1, 0.5),
                                    (F.suck(0.35, 812, 150, 900), 2.14, 0.4), (growl(813, 0.5, 100, 340), 2.46, 0.55), (thud(814, 1.8), 2.50, 0.95),
                                    (thorns(815, 0.5, 14), 2.50, 0.85), (F.dark_whoomp(816, 0.6), 2.50, 0.55)))

# ---------------------------------------------------------------- basics: the approved files as they are, ONE beat each (hit at 0.20)
APPROVED = os.path.join(OUTPUT, "greatsword_v3")


def old(name):
    return load(os.path.join(APPROVED, name + ".wav"))


BASICS = [("Greatsword_Chop", 1.0, [(old("A1_Chop"), 0.0, 1.0)]), ("Greatsword_Sweep", 1.0, [(old("A2_Sweep"), 0.0, 1.0)]),
          ("Greatsword_Slam", 1.6, [(old("A3_Slam"), 0.0, 1.0)])]

# ====================================================================== render + pack
GAP = 0.5
parts, at, regions = [np.zeros(n_of(0.1))], 0.1, {}
rendered = []
for key, total, events in BASICS:
    x = np.zeros(n_of(total))
    for layer, t0, g in events:
        place(x, fade(np.array(layer), 0.001, 0.05), t0, g)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)
    rendered.append((key, x))
for key, total, events in S:
    x = np.zeros(n_of(total))
    for layer, t0, g in events:
        place(x, layer, t0, g)
    rendered.append((key, master(x, CUT["Greatsword"], 0.18, 0.10)))
for key, x in rendered:
    save(os.path.join(OUTDIR, key + ".wav"), x)
    regions[key] = [round(at, 4), round(len(x) / SR, 4)]
    parts += [x, np.zeros(n_of(GAP))]
    at += len(x) / SR + n_of(GAP) / SR
DST = os.path.normpath(os.path.join(HERE, "..", "..", "Assets", "Audio", "Rework"))
save(os.path.join(DST, "Greatsword_Jaw.wav"), np.concatenate(parts))
json.dump(regions, open(os.path.join(DST, "gs_jaw_regions.json"), "w", encoding="utf-8"), indent=1)
for k, v in regions.items():
    print(k, v)
print("total", round(at, 1), "s")
