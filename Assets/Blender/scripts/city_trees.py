"""
Aetherspire Online - CAPITAL CITY TREES (user 2026-12-07: new theme for the capital, sculpt them anew with the same
method as place 1 = leaf CARDS clustered on visible twigs (lush_kit.py); only green, light green, pink and yellow, in
equal shares, no purple).

Look: tidy city planting - straight warm trunk, clipped rounded crowns. 3 shapes x 4 colours:
  Round  = ball crown (street tree)      Tall = narrow oval (avenue / wall side)      Tier = three clipped pads (garden)
Plus round bushes in the 4 colours.

Use: exec() it after lush_kit.py in the SAME namespace (needs tube, curve, foliage, card, flower, Acc, PAL, GREEN, PINK).
"""
import math
import random

from mathutils import Vector

PAL.update({
    "barkCity": hexc("8A6446"),
    "limeDeep": hexc("5E9640"), "limeDark": hexc("80B846"), "lime": hexc("A2CF52"), "limeLight": hexc("C2E36A"),
    "limeSun": hexc("DEF28E"),
    "sunDeep": hexc("B8871F"), "sunDark": hexc("D8A628"), "sun": hexc("EFC23A"), "sunLight": hexc("F9D95C"),
    "sunTip": hexc("FFEC96"),
    "roseDeep": hexc("C4546A"), "roseDark": hexc("E26C82"), "rose": hexc("F78CA0"), "roseLight": hexc("FFB0BC"),
    "roseSun": hexc("FFD6DA"),
})
LIME = ("limeDeep", "limeDark", "lime", "limeLight", "limeSun")
YELLOW = ("sunDeep", "sunDark", "sun", "sunLight", "sunTip")
CITY_RAMPS = {"Green": GREEN, "Lime": LIME, "Pink": ("roseDeep", "roseDeep", "roseDark", "rose", "roseSun"), "Yellow": YELLOW}


def _trunk(acc, rng, H, r):
    pts = curve((0, 0, -0.1), (0, 0, H), (0.04, -0.03, 0), 4)
    tube(acc, "barkCity", pts, [r * 1.4, r * 1.05, r * 0.95, r * 0.85, r * 0.75], sides=7)
    for i in range(4):
        a = i * math.tau / 4 + rng.uniform(-0.2, 0.2)
        tube(acc, "barkDark", curve((0, 0, 0.28), (math.cos(a) * r * 3.0, math.sin(a) * r * 3.0, -0.04), (0, 0, 0.1), 3),
             [r * 0.5, r * 0.35, r * 0.22, r * 0.1], sides=4)
    return pts[-1]


def _limbs(acc, fork, ends, r):
    for e in ends:
        e = Vector(e)
        tube(acc, "barkCity", curve(fork - Vector((0, 0, 0.12)), e, (0, 0, -0.18), 3), [r * 0.65, r * 0.46, r * 0.3, r * 0.14],
             sides=5)


def tree_round(acc, rng, ramp):
    fork = _trunk(acc, rng, 2.1, 0.17)
    c = fork + Vector((0, 0, 1.25))
    clumps = [c]
    for i in range(6):
        a = i * math.tau / 6 + rng.uniform(-0.15, 0.15)
        clumps.append(c + Vector((math.cos(a) * 0.95, math.sin(a) * 0.95, rng.uniform(-0.3, 0.15))))
    for i in range(3):
        a = i * math.tau / 3 + 0.5
        clumps.append(c + Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.8)))
    _limbs(acc, fork, clumps[1:7:2] + [c + Vector((0, 0, 0.7))], 0.17)
    for p in clumps:
        foliage(acc, rng, p, 0.84, 165, 0.43, ramp, fork.z, c.z + 1.5, twigs=3)


def tree_tall(acc, rng, ramp):
    fork = _trunk(acc, rng, 1.5, 0.15)
    top = fork.z + 3.7
    _limbs(acc, fork, [(0, 0, top - 0.5)], 0.19)
    for z, ring, rad, n in ((0.7, 0.5, 0.68, 4), (1.55, 0.5, 0.7, 4), (2.4, 0.36, 0.62, 3), (3.15, 0.0, 0.58, 1)):
        for i in range(n):
            a = i * math.tau / n + z * 1.7
            p = Vector((math.cos(a) * ring, math.sin(a) * ring, fork.z + z + rng.uniform(-0.1, 0.1)))
            foliage(acc, rng, p, rad * 1.14, 145, 0.41, ramp, fork.z, top, twigs=2)


def tree_tier(acc, rng, ramp):
    fork = _trunk(acc, rng, 1.9, 0.17)
    pads = [Vector((1.05, 0.25, fork.z + 0.5)), Vector((-0.95, -0.35, fork.z + 1.15)), Vector((0.15, 0.1, fork.z + 2.15))]
    _limbs(acc, fork, pads, 0.18)
    for p, w in zip(pads, (0.62, 0.68, 0.78)):
        foliage(acc, rng, p, w * 1.15, 185, 0.41, ramp, p.z - 0.5, p.z + 0.6, squash=0.55, twigs=3)
        for i in range(4):
            a = i * math.tau / 4 + rng.uniform(-0.3, 0.3)
            foliage(acc, rng, p + Vector((math.cos(a) * w * 0.7, math.sin(a) * w * 0.7, -0.08)), w * 0.75, 95, 0.38, ramp,
                    p.z - 0.5, p.z + 0.6, squash=0.55, twigs=0)


def city_bush(acc, rng, ramp):
    for k in range(4):
        a = k * math.tau / 4 + rng.uniform(-0.3, 0.3)
        tube(acc, "barkDark", curve((0, 0, -0.05), (math.cos(a) * 0.35, math.sin(a) * 0.35, 0.6), (0, 0, 0.08), 3),
             [0.045, 0.03, 0.018, 0.01], sides=4)
    foliage(acc, rng, (0, 0, 0.52), 0.8, 175, 0.33, ramp, 0.0, 1.2, squash=0.7, twigs=0)


CITY_SHAPES = {"Round": tree_round, "Tall": tree_tall, "Tier": tree_tier}
