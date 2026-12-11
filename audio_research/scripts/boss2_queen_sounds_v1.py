"""BOSS 2 "MIST WING QUEEN" SOUNDS v1 (2026-12-11, straight into the game at the user's request: "ทำเสียง แล้วก็เอาเข้าเกม").
A giant pale mantis queen: silk-thin scythe blades (slices / swishes), chitin clicks, 4 big wings (flutter buzz + heavy air), marsh mist hiss,
water splashes on landing. Noise / foley only (no tones, no instruments). Helpers of f1_monster_sounds_v1.py + boss1_mossback_sounds_v1.py reused.
Files (one per game event):
  Alert, Death (monster block of SoundClient), Swipe (one blade of Twin Scythe, played per blow),
  GaleCharge (1.9 s wind-up of each cone), Gale (wing-beat cone), PounceCharge (1.9 s crouch + leap), Pounce (landing),
  Grid (mist clones dash along the lines), DriftRise (3.5 s hover while the safe circles drift), Drift (the blade rain lands)
    .venv/Scripts/python.exe scripts/boss2_queen_sounds_v1.py
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_b1 = open(os.path.join(_here, "boss1_mossback_sounds_v1.py"), encoding="utf-8").read()
exec(_b1.split("# ---------------------------------------------------------------- Alert")[0])
OUT = os.path.join(OUTPUT, "boss2_queen")
os.makedirs(OUT, exist_ok=True)


def blade(seed, dur=0.35, lo=900, hi=5200, peak=0.5):
    """one thin scythe: a fast bright swish + a metal-less glassy slice tick (noise only)"""
    x = np.zeros(n_of(dur))
    place(x, F.swish(dur * 0.8, lo, hi, seed, peak, 0.12, 2.2), 0.0, 0.8)
    place(x, F.slice_tex(seed + 1, 0.06), dur * 0.42, 0.9)
    place(x, F.stab(seed + 2, 0.08), dur * 0.44, 0.5)
    return nrm(x)


def mist(seed, dur, lo=1200, hi=4200):
    """marsh mist: a soft airy hiss that swells and fades"""
    t = t_axis(dur)
    x = bp(rng(seed).standard_normal(len(t)), lo, hi) * wobble(seed + 1, dur, 3, 0.55)
    return nrm(x * env_ar(len(t), dur * 0.45, dur * 0.55, 1.6))


def splashy(seed, n=3, dur=0.5):
    x = np.zeros(n_of(dur))
    r = rng(seed)
    for k in range(n):
        place(x, F.splash(seed + k, r.uniform(0.15, 0.3)), r.uniform(0, dur * 0.4), r.uniform(0.5, 1.0))
    return nrm(x)


# ---------------------------------------------------------------- Alert: wings snap open, chitin clicks, a mist breath
make2("Alert", 1.2, [(wingbuzz(9201, 0.8, 240, 520, 46), 0.05, 0.7), (clicks(9202, 9, 0.6, 1200, 4200), 0.0, 0.7),
                     (bigwhoosh(0.5, 9203, 200, 1500, 0.6), 0.2, 0.6), (mist(9204, 0.9), 0.25, 0.5), (rumble(9205, 0.8), 0.0, 0.35)], -5.5)
# ---------------------------------------------------------------- Swipe: one scythe (event fires ~0.12 s before the first blow, the 2nd blow fires on its own)
make2("Swipe", 0.6, [(blade(9211, 0.36), 0.0, 1.0), (clicks(9212, 3, 0.15, 1500, 4800), 0.0, 0.4), (wingbuzz(9213, 0.25, 300, 520, 50), 0.02, 0.25)], -3.5)
# ---------------------------------------------------------------- Death: wings flutter out, legs fold, the body falls into the shallows, mist settles
make2("Death", 2.8, [(wingbuzz(9221, 1.0, 520, 160, 34), 0.0, 0.7), (clicks(9222, 16, 1.2, 1000, 4000), 0.0, 0.7), (rumble(9223, 1.6), 0.3, 0.6),
                     (thud(9224, 2.0), 1.05, 1.0), (splashy(9225, 4, 0.6), 1.05, 0.9), (clicks(9226, 8, 0.5, 700, 2400), 1.1, 0.6),
                     (mist(9227, 1.4), 1.2, 0.7), (thud(9228, 0.8), 1.6, 0.5)], -3.5)
# ---------------------------------------------------------------- Gale Pursuit wind-up (1.9 s): wings cock back, air pulls in, mist gathers
make2("GaleCharge", 1.9, [(F.suck(1.7, 9231, 220, 1800), 0.0, 0.8), (wingbuzz(9232, 1.5, 200, 460, 38), 0.2, 0.55),
                          (mist(9233, 1.6), 0.1, 0.6), (clicks(9234, 6, 0.6, 1200, 3800), 0.0, 0.5)], -4.5)
# ---------------------------------------------------------------- Gale Pursuit: one huge wing beat, a gust + mist rush along the cone
make2("Gale", 1.4, [(bigwhoosh(0.6, 9241, 140, 1500, 0.55), 0.0, 1.0), (bigwhoosh(0.5, 9242, 220, 2200, 0.5), 0.08, 0.7),
                    (wingbuzz(9243, 0.5, 300, 560, 56), 0.0, 0.5), (airy(9244, 1.2, 0, 700, 0.4, 2600, 1, 900), 0.05, 0.7),
                    (mist(9245, 1.1, 1600, 5200), 0.1, 0.6), (F.sizzle(9246, 0.8), 0.15, 0.3)], -3.0)
# ---------------------------------------------------------------- Lotus Pounce wind-up (1.9 s): crouch clicks, then the wings blast her up
make2("PounceCharge", 1.9, [(clicks(9251, 8, 0.45, 800, 3000), 0.0, 0.8), (rumble(9252, 0.5), 0.0, 0.4), (bigwhoosh(0.6, 9253, 120, 1200, 0.5), 0.45, 1.0),
                            (wingbuzz(9254, 1.3, 220, 480, 44), 0.5, 0.6), (airy(9255, 1.3, 0, 400, 0.6, 1400, 1, 2200), 0.55, 0.5)], -4.0)
# ---------------------------------------------------------------- Lotus Pounce landing: impact, water + mud splash, both blades stab
make2("Pounce", 1.8, [(thud(9261, 2.4), 0.0, 1.0), (splashy(9262, 4, 0.6), 0.0, 0.9), (rumble(9263, 1.2), 0.02, 0.7), (blade(9264, 0.3, 700, 3800), 0.0, 0.7),
                      (blade(9265, 0.3, 800, 4200), 0.04, 0.6), (mist(9266, 1.0), 0.15, 0.6), (puff(9267, 0.6, 2400), 0.05, 0.6)], -2.0)
# ---------------------------------------------------------------- Mirage Grid: mist clones dash along every line (staggered swishes) + slices
grid = [(airy(9271, 1.2, 0, 900, 0.4, 3000, 1, 1200), 0.0, 0.5)]
for i in range(5):
    grid += [(F.swish(0.4, 600 + 150 * i, 4800, 9280 + i, 0.5, 0.12, 2.0), 0.03 * i, 0.8 - 0.06 * i), (F.slice_tex(9290 + i, 0.06), 0.18 + 0.04 * i, 0.6)]
make2("Grid", 1.4, grid + [(mist(9296, 1.0, 1800, 5200), 0.1, 0.5)], -3.0)
# ---------------------------------------------------------------- Moonveil Drift (3.5 s): she hovers, wings hum, mist swells over the arena
make2("DriftRise", 3.5, [(bigwhoosh(0.7, 9301, 120, 1100, 0.5), 0.0, 0.8), (wingbuzz(9302, 3.3, 200, 340, 40), 0.1, 0.55),
                         (mist(9303, 3.3, 1000, 3800), 0.1, 0.7), (airy(9304, 3.2, 0, 300, 0.8, 1200, 1, 2400), 0.2, 0.5),
                         (clicks(9305, 6, 1.0, 1400, 4200), 2.4, 0.4)], -4.5)
# ---------------------------------------------------------------- Moonveil Drift: blades of light rain down on the whole arena
rain = [(bigwhoosh(0.6, 9311, 300, 3200, 0.4), 0.0, 0.7), (thud(9312, 1.8), 0.1, 0.9), (rumble(9313, 1.4), 0.1, 0.7)]
r_ = rng(9314)
for i in range(18):
    rain += [(F.stab(9320 + i, 0.08), 0.05 + r_.uniform(0, 0.8), r_.uniform(0.3, 0.7))]
make2("Drift", 2.2, rain + [(mist(9340, 1.6), 0.2, 0.6), (splashy(9341, 5, 0.9), 0.1, 0.5)], -2.5)
print("sounds in", OUT)
