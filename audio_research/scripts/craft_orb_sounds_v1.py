"""Blacksmith CRAFT effect sounds v1 (user 2026-12-09: "ทำเสียงกันแล้วเอาเข้าเกมได้เลย"). Noise / foley only (no notes, bells,
drums, metal). Timed to BlacksmithClient's 2D effect (t = 0 when the effect starts, right after the server answers):
  normal orb : rise 0-0.12, one loop 0.12-0.60, dive 0.60-0.73, ping + text change at 0.73
  Bloodsun   : same path but jerky, dives into the item picture at 0.73 (crack), outcome sound starts at 0.85
Writes output/craft_orb_v1/*.wav, a listening page, and the atlas ../Assets/Audio/UI/CraftOrb.wav + regions_craft_orb.json
"""
import json
import os

import numpy as np

_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rework_sounds_v2.py"), encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- SWORD & SHIELD")[0])
from dsp import load  # noqa: E402

OUT = os.path.join(OUTPUT, "craft_orb_v1")
os.makedirs(OUT, exist_ok=True)
HIT = 0.73


def swirl(seed, dur, f=700, climb=1.6):
    """the orb looping over the list: a soft airy whirl that speeds up (wind through a slow moving band)"""
    return ring_hum(seed, dur, f, climb)


def sparkle(seed, dur=0.5, n=14):
    """the 'ping': fine dry glitter ticks spraying out + airy grains rising (no glass ring)"""
    x = np.zeros(n_of(dur))
    place(x, crystal(seed, dur * 0.8, n, 1800, 4200), 0.0, 0.8)
    place(x, F.grain_burst(seed + 1, dur * 0.7, 2, 9, 1400), 0.0, 0.45)
    place(x, F.bubble_pops(seed + 2, dur * 0.6, 3, (1.6, 2.4)), 0.02, 0.25)
    return nrm(lp(x, 5000) * np.exp(-t_axis(dur) / (dur * 0.4)))


SOUNDS = []


def snd(key, total, events, cut=5200):
    SOUNDS.append((key, total, events, cut))


# normal orb: gathers, loops once, darts in, sparkles
snd("Craft_Orb", 1.4, E((F.suck(0.14, 1, 400, 2200), 0.0, 0.35), (swirl(2, 0.52), 0.1, 0.55), (whisper(3, 0.5), 0.12, 0.15),
                        (F.whoosh(0.16, 4, 500, 2600, peak=0.8), pk(0.16, 0.8, HIT), 0.6), (sparkle(5, 0.6), HIT, 0.85),
                        (thud(6, 0.35), HIT, 0.25), (glow(7, 0.45, 8, 0.2), HIT + 0.04, 0.3)))
# a failed try: the orb crumbles to dust
snd("Craft_Fail", 0.8, E((crunch(21, 0.28), 0.0, 0.7), (F.grain_burst(22, 0.5, 2, -7, 1000), 0.02, 0.6), (F.smoke_puff(23, 0.5), 0.03, 0.35)), 4200)
# Bloodsun: dark pull, jerky loop, dives into the item and cracks it
snd("Corrupt_Orb", 1.3, E((F.suck(0.2, 31, 150, 1300), 0.0, 0.55), (swirl(32, 0.5, 380, 1.3), 0.1, 0.5), (rumble(33, 0.6), 0.12, 0.35),
                          (whisper(34, 0.5), 0.15, 0.3), (F.whoosh(0.16, 35, 250, 1500, peak=0.8), pk(0.16, 0.8, HIT), 0.65),
                          (crack(36, 0.9), HIT, 0.85), (F.dark_whoomp(37, 0.45), HIT, 0.75), (thud(38, 0.8), HIT, 0.55),
                          (lp(F.sizzle(39, 0.3), 3200), HIT + 0.05, 0.25)), 4200)
# outcome: the numbers break their limits (a hiss sweeping down the rows + small cracks)
snd("Corrupt_Break", 0.75, E((lp(F.sizzle(41, 0.6), 3800), 0.0, 0.5), (F.grain_burst(42, 0.55, -3, 7, 1100), 0.02, 0.45),
                             (crack(43, 0.4), 0.05, 0.45), (crack(44, 0.35), 0.3, 0.35), (F.suck(0.2, 45, 300, 1800), 0.4, 0.3)), 4500)
# outcome: the golden 7th affix (jackpot): a bright rising glow + a big sparkle burst
snd("Corrupt_Golden", 0.95, E((glow(51, 0.35, 9, 0.85), 0.0, 0.55), (sparkle(52, 0.6, 22), 0.3, 1.0), (F.bubble_pops(53, 0.5, 2, (1.4, 2.2)), 0.33, 0.3),
                              (F.whoosh(0.3, 54, 400, 2400, peak=0.3), 0.28, 0.35)))

rows = []
for key, total, events, c in SOUNDS:
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, key + ".wav"), master(x, c, 0.15, 0.08))
    rows.append(key)

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write('<meta charset="utf-8"><title>Craft orb sounds v1</title><body style="font-family:sans-serif;background:#111;color:#eee">'
            + "".join('<p>%s<br><audio controls src="%s.wav"></audio></p>' % (k, k) for k in rows))

dst = os.path.normpath(os.path.join(OUT, "..", "..", "..", "Assets", "Audio", "UI"))
os.makedirs(dst, exist_ok=True)
parts, at, regions = [np.zeros(n_of(0.1))], 0.1, {}
for key in rows:
    x = load(os.path.join(OUT, key + ".wav"))
    regions[key] = [round(at, 4), round(len(x) / SR, 4)]
    parts += [x, np.zeros(n_of(0.5))]
    at += len(x) / SR + n_of(0.5) / SR
save(os.path.join(dst, "CraftOrb.wav"), np.concatenate(parts))
json.dump(regions, open(os.path.join(dst, "regions_craft_orb.json"), "w", encoding="utf-8"), indent=1)
print(len(rows), "sounds,", round(at, 1), "s ->", dst)
for k, v in regions.items():
    print(k, v)
