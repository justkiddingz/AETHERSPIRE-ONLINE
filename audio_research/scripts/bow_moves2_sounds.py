"""BOW sounds for the new moves (bow_moves_v2.py, 2026-12-09). The shot / hit sounds the game already plays stay as they are
(sliced out of Assets/Audio/Rework/Bow_Rework.wav); this only LAYERS movement foley on the new body actions (noise / foley only).
-> Assets/Audio/Rework/Bow_Moves2.wav + bow_moves2_regions.json {key: [start_s, length_s]}"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = {"__file__": os.path.join(HERE, "rework_sounds_v2.py"), "__name__": "layers"}
_src = open(os.path.join(HERE, "rework_sounds_v2.py"), encoding="utf-8").read()
exec(_src[:_src.index("\nfor weapon, items in S.items():")], G)   # helpers only, nothing is rendered / overwritten
F, place, n_of, lp, fit, nrm, thud, crunch, wood, creak, resample_pitch, t_axis, env_ar, master = (
    G[k] for k in ("F", "place", "n_of", "lp", "fit", "nrm", "thud", "crunch", "wood", "creak", "resample_pitch", "t_axis", "env_ar", "master"))
from dsp import SR, load, save  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "Assets", "Audio", "Rework"))
SHEET = load(os.path.join(ROOT, "Bow_Rework.wav"))
OLD = json.load(open(os.path.join(ROOT, "regions.json"), encoding="utf-8"))


def land(t, seed, size=0.7, g=0.8):
    return [(thud(seed, size), t, g), (crunch(seed + 1, 0.14), t + 0.005, g * 0.55)]


def jump(t, seed, g=0.6):
    return [(crunch(seed, 0.1), t, g * 0.7), (F.whoosh(0.28, seed + 1, 220, 1400, peak=0.35), t, g)]


def spin(t, seed, dur=0.22, g=0.55):
    return [(F.swish(dur, 260, 1500, seed), t, g)]


def slide(t, seed, dur, g=0.55):
    s = F.S("sand_pour")
    x = fit(resample_pitch(s[n_of(0.1):n_of(0.9)], -4), dur)
    return [(nrm(lp(x, 2600)) * env_ar(len(x), dur * 0.2, dur * 0.8, 1.2), t, g)]


def tap(t, seed, size=0.8, g=0.6):
    return [(wood(seed, size), t, g)]


# times = the moment in the move (skills play from the cast; basics start 0.18 s before the strike)
ADD = {
    "Bow_Shot1": land(0.17, 900, 0.45, 0.45),
    "Bow_Shot2": spin(0.04, 902, 0.14, 0.4),
    "Bow_Shot3": slide(0.22, 904, 0.26, 0.55),
    "SerratedArrow_Skill": tap(0.28, 910, 0.9, 0.65) + jump(0.53, 911, 0.55) + land(0.84, 913, 0.8, 0.8),
    "ArrowRain_Skill": jump(0.14, 920, 0.65) + spin(0.2, 922, 0.26) + land(0.84, 923, 0.9, 0.8),
    "ShockwaveArrow_Skill": jump(0.14, 930, 0.7) + land(0.84, 932, 1.0, 0.85),
    "SomersaultVolley_Skill": slide(0.07, 940, 0.19, 0.65) + spin(0.27, 941, 0.3, 0.6) + land(0.64, 942, 0.8, 0.75),
    "PinningShot_Skill": slide(0.1, 950, 0.52, 0.6),
    "BarbedVolley_Skill": land(0.62, 960, 0.5, 0.55) + jump(0.92, 961, 0.55) + land(1.34, 963, 0.8, 0.75),
    "EvasiveRoll_Skill": jump(0.09, 970, 0.6) + spin(0.17, 972, 0.24, 0.7) + land(0.52, 973, 0.8, 0.8),
    "MirageStep_Skill": spin(0.15, 980, 0.2, 0.6) + land(0.4, 981, 0.5, 0.55),
}
# new: the three buffs now have their own body sound (the shared buff sound still plays on top at the strike)
NEW = {
    "HawkEye_Skill": (1.0, spin(0.18, 990, 0.16, 0.7) + [(creak(991, 0.2), 0.32, 0.75)]),
    "RapidNock_Skill": (1.0, spin(0.06, 992, 0.1, 0.6) + spin(0.15, 993, 0.1, 0.65) + spin(0.24, 994, 0.1, 0.7)
                        + tap(0.40, 995, 0.5, 0.6) + tap(0.45, 996, 0.5, 0.55) + tap(0.52, 997, 0.6, 0.75)),
    "SnipersFocus_Skill": (1.2, tap(0.28, 998, 1.3, 0.8) + land(0.31, 999, 0.6, 0.6) + [(creak(1000, 0.22), 0.34, 0.7)]),
}


def mix(total, events):
    x = np.zeros(n_of(total))
    for snd, at, g in events:
        place(x, np.asarray(snd) * 1.0, at, g)
    return x


parts, regions, at = [np.zeros(n_of(0.1))], {}, 0.1
out = {}
for key, ev in ADD.items():
    _, start, length = OLD[key]
    base = SHEET[n_of(start):n_of(start) + n_of(length)].copy()
    layer = master(mix(len(base) / SR, ev), 5200, 0.1, 0.06)[:len(base)]
    y = base.copy()
    y[:len(layer)] += layer * np.max(np.abs(base)) * 0.55
    peak = np.max(np.abs(y))
    out[key] = y * min(1.0, 10 ** (-1.5 / 20) / peak)
for key, (total, ev) in NEW.items():
    out[key] = master(mix(total, ev), 5200, 0.12, 0.08) * 0.8
for key, x in out.items():
    regions[key] = [round(at, 4), round(len(x) / SR, 4)]
    parts += [x, np.zeros(n_of(0.5))]
    at += len(x) / SR + n_of(0.5) / SR
save(os.path.join(ROOT, "Bow_Moves2.wav"), np.concatenate(parts))
json.dump(regions, open(os.path.join(ROOT, "bow_moves2_regions.json"), "w", encoding="utf-8"), indent=1)
print(len(regions), "regions,", round(at, 1), "s")
