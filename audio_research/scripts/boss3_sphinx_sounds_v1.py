"""BOSS 3 "ECLIPSE SPHINX" SOUNDS v1 (2026-12-11, straight into the game at the user's request: "ทำเสียงแล้วเอาเข้าเกม").
A winged basalt sphinx with glowing gold cracks and a sun glaive: heavy stone body (grinds, deep thuds, gravel), big feathered wings
(heavy air + feather rustle), desert sand (hiss, puffs), sun fire (crackle / sizzle), the glaive (long swish + slice). Noise / foley only
(no tones, no instruments). Helpers of f1_monster_sounds_v1.py / boss1_mossback_sounds_v1.py / boss2_queen_sounds_v1.py reused.
Files (one per game event):
  Alert, Death (monster block of SoundClient), Glaive (basic slash),
  SweepCharge (1.9 s corona wind-up), Sweep (2.6 s spinning sun blade),
  SunMark (a small sun starts falling), SunBurst (each circle bursts),
  GaleCharge (1.5 s wings cock), Gale (wind wall sweeps the arena, 2.4 s),
  DyingRise (4.3 s: the sun dies), Dying (the arena blast),
  Mirage (blink + fakes appear), MirageStrike (the real one slams)
    .venv/Scripts/python.exe scripts/boss3_sphinx_sounds_v1.py
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_q = open(os.path.join(_here, "boss2_queen_sounds_v1.py"), encoding="utf-8").read()
exec(_q.split("# ---------------------------------------------------------------- Alert:")[0])
OUT = os.path.join(OUTPUT, "boss3_sphinx")
os.makedirs(OUT, exist_ok=True)


def sand(seed, dur, lo=1800, hi=6500):
    """desert sand: a dry grainy hiss that swells and fades"""
    t = t_axis(dur)
    x = bp(rng(seed).standard_normal(len(t)), lo, hi) * wobble(seed + 1, dur, 9, 0.4)
    return nrm(x * env_ar(len(t), dur * 0.4, dur * 0.6, 1.4))


def crackle(seed, dur, dens=60):
    """sun fire: dry crackle (sizzle + tiny pops), noise only"""
    x = np.zeros(n_of(dur))
    place(x, F.sizzle(seed, dur), 0.0, 0.7)
    r = rng(seed + 1)
    for k in range(int(dens * dur)):
        d = r.uniform(0.004, 0.012)
        b = bp(r.standard_normal(n_of(d)), 1500, 6000) * np.exp(-t_axis(d) / (d * 0.3))
        place(x, nrm(b), r.uniform(0, max(0.01, dur - 0.02)), r.uniform(0.2, 0.7))
    return nrm(x)


def feathers(seed, dur, dens=50):
    """big feathers: a soft papery rustle"""
    return nrm(lp(rustle(seed, dur, dens), 4500))


def stone(seed, dur=0.5):
    """basalt weight shift: a low grind + gravel"""
    x = np.zeros(n_of(dur))
    place(x, grind(seed, dur, 120, 380), 0.0, 0.8)
    place(x, gravel(seed + 1, dur * 0.7, -6, 1800), 0.05, 0.5)
    return nrm(x)


def glaive(seed, dur=0.55):
    """the sun glaive: a long heavy swish with a dry slice + a sand scrape"""
    x = np.zeros(n_of(dur))
    place(x, F.swish(dur * 0.85, 300, 3800, seed, 0.5, 0.2, 1.8), 0.0, 1.0)
    place(x, F.slice_tex(seed + 1, 0.08), dur * 0.45, 0.8)
    place(x, sand(seed + 2, dur * 0.5, 2200, 7000), dur * 0.4, 0.4)
    return nrm(x)


def wingbeat(seed, dur=0.7):
    x = np.zeros(n_of(dur))
    place(x, bigwhoosh(dur * 0.8, seed, 90, 900, 0.5), 0.0, 1.0)
    place(x, feathers(seed + 1, dur * 0.7), 0.05, 0.6)
    return nrm(x)


# ---------------------------------------------------------------- Alert: stone body shifts, wings half open, a sand breath
make2("Alert", 1.3, [(stone(9401, 0.6), 0.0, 0.8), (wingbeat(9402, 0.6), 0.25, 0.7), (rumble(9403, 1.0), 0.0, 0.5),
                     (sand(9404, 0.8), 0.35, 0.5), (crackle(9405, 0.6, 30), 0.4, 0.3)], -5.5)
# ---------------------------------------------------------------- Glaive (basic): the swing event fires ~0.12 s before the hit
make2("Glaive", 0.8, [(glaive(9411, 0.55), 0.0, 1.0), (stone(9412, 0.3), 0.0, 0.4), (crackle(9413, 0.3, 40), 0.2, 0.35)], -3.0)
# ---------------------------------------------------------------- Death: wings collapse, the stone body crashes down, cracks hiss out, sand settles
make2("Death", 3.0, [(wingbeat(9421, 0.9), 0.0, 0.8), (stone(9422, 0.8), 0.2, 0.8), (rumble(9423, 1.8), 0.3, 0.7),
                     (thud(9424, 2.6), 1.0, 1.0), (rocks(9425, 0.8, 8, 1.2), 1.02, 0.8), (gravel(9426, 0.9, -6, 2000), 1.05, 0.7),
                     (crackle(9427, 1.4, 25), 1.2, 0.5), (sand(9428, 1.5), 1.2, 0.6), (feathers(9429, 0.8), 1.4, 0.5)], -3.5)
# ---------------------------------------------------------------- Eclipse Sweep wind-up (1.9 s): the corona flares, air pulls in, the glaive is raised
make2("SweepCharge", 1.9, [(F.suck(1.7, 9431, 200, 2000), 0.0, 0.8), (crackle(9432, 1.7, 50), 0.1, 0.6), (stone(9433, 0.5), 0.0, 0.5),
                           (sand(9434, 1.4), 0.3, 0.4)], -4.5)
# ---------------------------------------------------------------- Eclipse Sweep (2.6 s): the sun blade spins, a long rolling whoosh + fire
sw = [(crackle(9441, 2.4, 70), 0.0, 0.6), (sand(9442, 2.4, 1600, 6000), 0.0, 0.5), (stone(9443, 0.6), 0.0, 0.5)]
for i in range(5):
    sw += [(F.swish(0.7, 220 + 60 * i, 3200, 9450 + i, 0.5, 0.25, 1.6), 0.42 * i, 0.85)]
make2("Sweep", 2.6, sw, -3.0)
# ---------------------------------------------------------------- Sunfall: a small sun starts falling (soft rising hiss + crackle)
make2("SunMark", 0.9, [(F.whoosh(0.8, 9461, 600, 3200, 0.75, 0.3), 0.0, 0.8), (crackle(9462, 0.8, 40), 0.0, 0.5)], -6.0)
# ---------------------------------------------------------------- Sunfall: a circle bursts (impact, fire, sand puff)
make2("SunBurst", 1.1, [(thud(9471, 1.8), 0.0, 1.0), (crackle(9472, 0.7, 80), 0.0, 0.7), (puff(9473, 0.6, 2600), 0.02, 0.7),
                        (sand(9474, 0.8, 2000, 7000), 0.05, 0.5), (rocks(9475, 0.4, 5, 0.7), 0.03, 0.5)], -3.0)
# ---------------------------------------------------------------- Wing Gale wind-up (1.5 s): wings cock up, feathers, air pulls in
make2("GaleCharge", 1.5, [(F.suck(1.3, 9481, 160, 1500), 0.0, 0.8), (feathers(9482, 1.2), 0.1, 0.7), (stone(9483, 0.4), 0.0, 0.4)], -4.5)
# ---------------------------------------------------------------- Wing Gale (2.4 s): one huge beat, then the sand wall rushes across
make2("Gale", 2.4, [(wingbeat(9491, 0.8), 0.0, 1.0), (airy(9492, 2.3, 0, 300, 0.5, 1600, 1, 900), 0.1, 0.8),
                    (sand(9493, 2.2, 1500, 6500), 0.15, 0.8), (feathers(9494, 1.0), 0.05, 0.5), (rumble(9495, 2.0), 0.1, 0.4)], -3.0)
# ---------------------------------------------------------------- Dying Sun (4.3 s): the sun swells and dies, fire grows, the ground rumbles
make2("DyingRise", 4.3, [(wingbeat(9501, 0.8), 0.0, 0.8), (rumble(9502, 4.0), 0.2, 0.7), (crackle(9503, 4.0, 40), 0.2, 0.6),
                         (airy(9504, 4.0, 0, 200, 0.85, 1400, 1, 2600), 0.2, 0.55), (sand(9505, 3.5), 0.6, 0.4)], -4.5)
# ---------------------------------------------------------------- Dying Sun blast: slam, a firestorm sweeps the floor
make2("Dying", 2.4, [(thud(9511, 2.8), 0.0, 1.0), (bigwhoosh(0.8, 9512, 200, 2600, 0.4), 0.0, 0.8), (crackle(9513, 2.0, 90), 0.05, 0.8),
                     (rumble(9514, 1.8), 0.05, 0.7), (rocks(9515, 0.9, 10, 1.0), 0.05, 0.6), (sand(9516, 1.8), 0.2, 0.6)], -2.5)
# ---------------------------------------------------------------- Mirage Court: the sphinx blinks away, the fakes appear (dark whoomp + sand grains)
make2("Mirage", 1.2, [(F.dark_whoomp(9521, 0.6), 0.0, 1.0), (F.grain_burst(9522, 0.6), 0.05, 0.6), (sand(9523, 0.9, 2400, 7500), 0.1, 0.5),
                      (feathers(9524, 0.5), 0.1, 0.4)], -4.0)
# ---------------------------------------------------------------- Mirage Court: the real one slams, light runs out through its slice
make2("MirageStrike", 1.6, [(thud(9531, 2.4), 0.0, 1.0), (glaive(9532, 0.5), 0.0, 0.7), (crackle(9533, 1.2, 70), 0.05, 0.6),
                            (rocks(9534, 0.6, 6, 0.9), 0.03, 0.5), (sand(9535, 1.2), 0.1, 0.5)], -2.5)
print("sounds in", OUT)
