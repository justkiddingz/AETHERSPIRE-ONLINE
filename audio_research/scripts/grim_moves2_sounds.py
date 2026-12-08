"""GRIMOIRE sounds for the 2026-12-09 rework (grim_rework_all.py timings). Noise / foley only, no tones.
Skill files are timed from the start of the RELEASE; basics have the release at 0.20 s and the blade lands 0.20 s later.
-> Assets/Audio/Rework/Grimoire_Rework2.wav + grimoire2_regions.json {key: [start_s, length_s]}"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = {"__file__": os.path.join(HERE, "rework_sounds_v2.py"), "__name__": "layers"}
_src = open(os.path.join(HERE, "rework_sounds_v2.py"), encoding="utf-8").read()
exec(_src[:_src.index("\nfor weapon, items in S.items():")], G)   # helpers only, nothing is rendered / overwritten
(F, place, n_of, nrm, thud, crunch, creak, links, growl, rumble, slap, whisper, claw, swipe, summon, giant, master, pk) = (
    G[k] for k in ("F", "place", "n_of", "nrm", "thud", "crunch", "creak", "links", "growl", "rumble", "slap", "whisper", "claw",
                   "swipe", "summon", "giant", "master", "pk"))
from dsp import save  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "Assets", "Audio", "Rework"))


def snap(t, seed, size=1.6, g=0.9):  # jaws / palms closing
    return [(slap(seed, size), t, g), (thud(seed + 1, size * 0.8), t, g * 0.8), (crunch(seed + 2, 0.2), t + 0.01, g * 0.55)]


def flick(t, seed, g=0.35):
    return [(F.swish(0.09, 500, 2400, seed, peak=0.7), t, g)]


S = {
    "Grimoire_Cast1": (0.75, [(whisper(1, 0.3), 0.02, 0.45), (F.suck(0.18, 2, 250, 1400), 0.02, 0.45), (F.swish(0.2, 350, 2200, 4, peak=0.8), 0.16, 0.8),
                              (F.dark_whoomp(3, 0.25), 0.2, 0.45), (F.stab(5, 0.09), 0.4, 0.6), (claw(6, 0.12), 0.38, 0.4)]),
    "Grimoire_Cast2": (0.75, [(whisper(11, 0.3), 0.02, 0.45), (F.suck(0.18, 12, 300, 1600), 0.02, 0.45), (F.swish(0.18, 400, 2300, 14, peak=0.8), 0.14, 0.65),
                              (F.swish(0.18, 320, 1900, 15, peak=0.8), 0.19, 0.65), (F.dark_whoomp(13, 0.25), 0.2, 0.45), (F.stab(16, 0.09), 0.4, 0.6),
                              (F.stab(17, 0.09), 0.43, 0.45)]),
    "Grimoire_Cast3": (1.1, [(whisper(21, 0.45), 0.0, 0.55), (F.suck(0.2, 22, 180, 1300), 0.0, 0.55), (F.whoosh(0.3, 23, 180, 1500, peak=0.75), 0.12, 0.85),
                             (F.dark_whoomp(24, 0.55), 0.2, 0.8), (F.stab(25, 0.12), 0.4, 0.7), (thud(26, 1.0), 0.4, 0.8), (crunch(27, 0.18), 0.41, 0.4)]),
    "ShadowSwap_Skill": (2.5, summon(501, 0.3) + [(F.whoosh(0.22, 510, 300, 1900, peak=0.85), 0.1, 0.7), (F.smoke_puff(511, 0.5), 0.3, 0.7),
                              (F.dark_whoomp(512, 0.3), 0.3, 0.55)] + swipe(520, 0.62, 0.9) + swipe(530, 0.92, 0.95)
                         + [(F.suck(0.28, 540, 250, 1900), 1.06, 0.6)] + swipe(550, 1.35, 1.0, 1.4) + giant(560, 1.35, 1.4, 0.9)
                         + [(crunch(570, 0.35), 1.38, 0.5), (F.smoke_puff(571, 0.6), 2.0, 0.45)]),
    "GnawingShade_Skill": (2.2, summon(101, 0.17) + swipe(110, 0.18, 0.65) + swipe(120, 0.38, 0.7) + swipe(130, 0.58, 0.75)
                           + [(growl(135, 0.3, 200, 640), 0.62, 0.35)] + swipe(140, 0.90, 0.85) + swipe(150, 1.08, 0.9)
                           + [(F.suck(0.25, 160, 200, 1500), 1.18, 0.55)] + snap(1.45, 161, 1.5, 1.0)
                           + [(F.dark_whoomp(165, 0.5), 1.45, 0.6), (whisper(166, 0.6), 1.55, 0.45)]),
    "ShadowBind_Skill": (2.3, summon(301, 0.26) + [(links(310, 0.3, 16, True), 0.04, 0.35), (claw(311, 0.18), 0.18, 0.6), (F.dark_whoomp(312, 0.4), 0.28, 0.7),
                              (links(313, 0.25, 12), 0.28, 0.4), (creak(314, 0.5), 0.36, 0.4), (F.suck(0.35, 315, 180, 1400), 0.55, 0.55)]
                         + swipe(320, 0.92, 1.0, 1.4) + giant(330, 0.92, 1.5, 0.95)
                         + [(crunch(340, 0.3), 0.97, 0.5), (creak(341, 0.4), 1.05, 0.3), (whisper(342, 0.8), 1.2, 0.35)]),
    "GiantsFist_Skill": (2.6, summon(601, 0.38) + [(growl(605, 0.55, 90, 300), 0.05, 0.6)] + giant(610, 0.40, 1.4, 0.85) + giant(620, 0.85, 1.6, 0.9)
                         + [(growl(630, 0.4, 100, 330), 0.92, 0.45), (F.suck(0.3, 635, 150, 1000), 1.03, 0.5)] + giant(640, 1.35, 2.2, 1.0)
                         + [(crunch(645, 0.45), 1.4, 0.5), (rumble(650, 0.9), 1.4, 0.5)]),
    "DevouringMire_Skill": (2.8, summon(401, 0.36) + [(F.bubble_pops(410, 1.6, -9, (0.8, 1.2)), 0.25, 0.55), (F.splash(411, 0.3), 0.43, 0.65),
                                 (F.dark_whoomp(412, 0.4), 0.43, 0.6)] + swipe(420, 0.43, 0.55) + swipe(425, 0.78, 0.7) + [(F.splash(426, 0.26), 0.78, 0.5)]
                            + swipe(430, 1.13, 0.75) + [(F.splash(435, 0.26), 1.13, 0.5), (F.suck(0.45, 440, 150, 1100), 1.08, 0.55),
                               (growl(441, 0.55, 100, 340), 1.05, 0.5)] + snap(1.55, 450, 2.0, 1.0) + giant(455, 1.55, 1.7, 0.85)
                            + [(F.splash(460, 0.4), 1.57, 0.65), (F.smoke_puff(461, 0.7), 1.9, 0.45)]),
    "NightClap_Skill": (2.4, summon(201, 0.38) + giant(210, 0.40, 1.1, 0.65) + [(F.suck(0.6, 220, 180, 1600), 0.42, 0.65),
                             (F.whoosh(0.5, 221, 130, 900, peak=0.92), 0.55, 0.6), (growl(222, 0.45, 100, 320), 0.5, 0.4)]
                        + snap(1.05, 230, 2.5, 1.0) + giant(240, 1.05, 2.0, 1.0) + [(rumble(250, 0.9), 1.1, 0.45), (whisper(251, 0.7), 1.45, 0.3)]),
    "GiantsEmbrace_Skill": (1.6, summon(801, 0.3) + [(growl(802, 0.55, 90, 300), 0.05, 0.5)] + giant(810, 0.32, 1.6, 0.9)
                            + [(creak(820, 0.4), 0.4, 0.35), (crunch(821, 0.25), 0.36, 0.4), (F.dark_whoomp(822, 0.6), 0.5, 0.45),
                               (F.suck(0.35, 823, 200, 1100), 0.55, 0.3)]),
    "UmbralVeil_Skill": (1.5, [(F.suck(0.2, 701, 200, 1400), 0.0, 0.65), (F.whoosh(0.25, 702, 250, 1500, peak=0.7), 0.08, 0.7),
                               (F.smoke_puff(703, 0.8), 0.22, 0.8), (whisper(704, 0.9), 0.2, 0.5), (F.dark_whoomp(705, 0.5), 0.22, 0.55)]
                         + flick(0.34, 706) + flick(0.46, 707, 0.3) + flick(0.6, 708, 0.25) + flick(0.74, 709, 0.2)),
}

parts, regions, at = [np.zeros(n_of(0.1))], {}, 0.1
listen = os.path.join(HERE, "..", "output", "grim_moves2")
os.makedirs(listen, exist_ok=True)
for key, (total, events) in S.items():
    x = np.zeros(n_of(total))
    for snd, t, g in events:
        place(x, np.asarray(snd) * 1.0, t, g)
    basic = not key.endswith("_Skill")
    y = master(x, 4800, 0.12 if basic else 0.3, 0.06 if basic else 0.14)[:len(x)]
    save(os.path.join(listen, key + ".wav"), y)
    regions[key] = [round(at, 3), round(len(y) / 44100, 3)]
    parts += [y, np.zeros(n_of(0.5))]
    at += len(y) / 44100 + 0.5
from dsp import SR  # noqa: E402
if SR != 44100:
    at = n_of(0.1) / SR
    for key in regions:
        n = n_of(S[key][0])
        regions[key] = [round(at, 3), round(n / SR, 3)]
        at += (n + n_of(0.5)) / SR
save(os.path.join(ROOT, "Grimoire_Rework2.wav"), np.concatenate(parts))
json.dump(regions, open(os.path.join(ROOT, "grimoire2_regions.json"), "w"), indent=1)
print(SR, round(at, 2), "s", regions)
