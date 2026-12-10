"""BOSS 1 "ANCIENT MOSSBACK" SOUNDS v1 (2026-12-11, straight into the game at the user's request: "ทำเสียงแล้วเอาเข้าเกมส์ได้เลย").
A huge antler beetle: bark / chitin clacks, wing-case rattle, thin wing buzz-flutter (noise), moss + leaf rustle, pollen hiss, wood knocks, deep thuds.
Noise / foley only (no tones, no instruments). Helpers of f1_monster_sounds_v1.py reused.
Files (one per game event):
  Alert (the "!"), Attack (basic Antler Swipe, blow at HIT = 0.45 s), Death,
  Gust_Inhale (Spore Gust warning, 2.0 s), Gust (3 wing beats + spores), Slam (Antler Slam), Lines (Charge Lines), Storm (Bloom Storm: pod rain + pulse)
    .venv/Scripts/python.exe scripts/boss1_mossback_sounds_v1.py
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "f1_monster_sounds_v1.py"), encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- Slime")[0])
OUT = os.path.join(OUTPUT, "boss1_mossback")
os.makedirs(OUT, exist_ok=True)


def airy(seed, dur, *pts):
    t = t_axis(dur)
    x = moving_bp(rng(seed).standard_normal(len(t)), glide(dur, *pts), 2.4) * wobble(seed + 1, dur, 7, 0.45)
    return nrm(x * env_ar(len(t), dur * 0.35, dur * 0.65, 1.3))


def clicks(seed, n, dur, lo=700, hi=2800):
    """chitin / bark clacks: dull short band ticks"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        d = r.uniform(0.01, 0.028)
        b = bp(r.standard_normal(n_of(d)), lo, r.uniform(lo * 1.6, hi)) * np.exp(-t_axis(d) / (d * 0.3))
        place(x, nrm(b), r.uniform(0, max(0.01, dur - 0.04)), r.uniform(0.4, 1.0))
    return nrm(x)


def wingbuzz(seed, dur, f0=260, f1=420, rate=48):
    """thin wing flutter: band noise chopped by a fast flutter (a beat of insect wings), no tone"""
    t = t_axis(dur)
    n = moving_bp(rng(seed).standard_normal(len(t)), np.linspace(f0, f1, len(t)), 1.8)
    flut = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(np.full(len(t), float(rate))) / SR)
    return nrm(lp(n * (0.35 + 0.65 * flut) * env_ar(len(t), dur * 0.25, dur * 0.75, 1.3), 3200))


def bigwhoosh(dur, seed, lo=120, hi=1100, peak=0.5):
    """heavy air moved by a wing / a huge head"""
    return F.whoosh(dur, seed, lo, hi, peak)


def woodcrack(seed, n=4, dur=0.3):
    """thick wood / antler splitting: twig cracks pitched down + a dull knock"""
    x = np.zeros(n_of(dur))
    place(x, knock(seed, 1.6), 0.0, 0.9)
    place(x, resample_pitch(twig(seed + 1, n, dur), -5), 0.0, 0.8)
    return nrm(x)


def podrain(seed, dur, n):
    """soft heavy seed pods hitting soil: tiny dull thuds with a spore puff, scattered"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        at = r.uniform(0, dur - 0.2)
        place(x, thud(seed + 10 + k, r.uniform(0.25, 0.5)), at, r.uniform(0.3, 0.8))
        if r.random() < 0.5:
            place(x, puff(seed + 80 + k, 0.12, 2600), at, 0.35)
    return nrm(x)


def make2(key, dur, layers, peak=-2.5):
    x = np.zeros(n_of(dur))
    for layer, at, gain in layers:
        place(x, layer, at, gain)
    save(os.path.join(OUT, key + ".wav"), master(x, peak, 6000, 0.1))


# ---------------------------------------------------------------- Alert: wing cases rattle, antlers knock, low rumble
make2("Alert", 1.1, [(rumble(9001, 1.0), 0.0, 0.7), (clicks(9002, 10, 0.8), 0.05, 0.8), (woodcrack(9003, 3, 0.25), 0.25, 0.7),
                     (wingbuzz(9004, 0.5, 220, 360, 40), 0.35, 0.5), (rustle(9005, 0.6, 30), 0.1, 0.4)], -5.5)
# ---------------------------------------------------------------- Attack (blow at 0.45 s): antler sweep + bark hit
make2("Attack", 1.1, [(bigwhoosh(0.4, 9011, 130, 1300, 0.6), 0.0, 0.8), (clicks(9012, 4, 0.25), 0.1, 0.5),
                      (thud(9013, 1.8), HIT, 1.0), (woodcrack(9014, 4, 0.3), HIT, 0.8), (rocks(9015, 0.3, 4, 0.9), HIT, 0.5), (rustle(9016, 0.3, 40), HIT, 0.5)])
# ---------------------------------------------------------------- Death: wing cases clack open, legs fold, huge thud, moss settles
make2("Death", 2.6, [(clicks(9021, 14, 1.2), 0.0, 0.8), (wingbuzz(9022, 0.7, 330, 140, 30), 0.1, 0.6), (rumble(9023, 1.6), 0.2, 0.7),
                     (thud(9024, 2.2), 0.95, 1.0), (woodcrack(9025, 6, 0.5), 0.95, 0.8), (rocks(9026, 0.6, 7, 1.2), 1.0, 0.6),
                     (rustle(9027, 1.0, 45), 1.1, 0.7), (thud(9028, 1.0), 1.55, 0.5), (puff(9029, 0.8, 2200), 1.0, 0.7)], -3.5)
# ---------------------------------------------------------------- Spore Gust inhale (2.0 s warning): air + pollen gather, wings lift
make2("Gust_Inhale", 2.0, [(F.suck(1.9, 9031, 150, 1500), 0.0, 0.8), (airy(9032, 1.8, 0, 300, 0.7, 800, 1, 1800), 0.1, 0.6),
                           (wingbuzz(9033, 1.7, 180, 380, 36), 0.3, 0.5), (rustle(9034, 1.5, 28), 0.2, 0.5), (F.sizzle(9035, 1.0), 0.8, 0.4)], -4.5)
# ---------------------------------------------------------------- Spore Gust: three wing beats (0, .42, .84) with a spore hiss riding the cone
beats = []
for i in range(3):
    at = i * 0.42
    beats += [(bigwhoosh(0.45, 9040 + i, 150, 1300, 0.62), at, 0.9 - 0.08 * i), (wingbuzz(9044 + i, 0.4, 260, 480, 52), at, 0.45),
              (puff(9048 + i, 0.4, 3000), at + 0.04, 0.7)]
make2("Gust", 1.9, beats + [(airy(9052, 1.7, 0, 500, 0.5, 1600, 1, 700), 0.0, 0.5), (F.sizzle(9053, 1.2), 0.1, 0.45), (rustle(9054, 1.2, 40), 0.2, 0.5)], -3.0)
# ---------------------------------------------------------------- Antler Slam: head crashes down, ground breaks, tines erupt in three rings
make2("Slam", 2.0, [(thud(9061, 2.4), 0.0, 1.0), (woodcrack(9062, 6, 0.4), 0.0, 0.9), (rocks(9063, 0.6, 8, 1.3), 0.02, 0.7), (rumble(9064, 1.4), 0.05, 0.7),
                    (woodcrack(9065, 5, 0.3), 0.18, 0.8), (woodcrack(9066, 5, 0.3), 0.34, 0.8), (gravel(9067, 0.7, -6, 1800), 0.1, 0.7),
                    (puff(9068, 0.7, 2400), 0.05, 0.8), (rustle(9069, 0.9, 40), 0.5, 0.5)], -2.0)
# ---------------------------------------------------------------- Charge Lines: five lanes of antler thorns burst along the ground, fast to far
lines = [(bigwhoosh(0.9, 9071, 150, 1500, 0.65), 0.0, 0.7), (rumble(9072, 1.5), 0.0, 0.6)]
for i in range(8):
    lines += [(woodcrack(9080 + i, 3, 0.22), 0.05 + i * 0.1, 0.9 - 0.05 * i), (thud(9090 + i, 0.8), 0.05 + i * 0.1, 0.5)]
make2("Lines", 1.9, lines + [(rustle(9100, 1.0, 40), 0.1, 0.5), (puff(9101, 0.6, 2600), 0.3, 0.5)], -2.5)
# ---------------------------------------------------------------- Bloom Storm: spores swell, pods rain, then a big pulse and petals
make2("Storm", 3.6, [(airy(9111, 1.6, 0, 300, 0.7, 900, 1, 1600), 0.0, 0.6), (wingbuzz(9112, 1.4, 200, 420, 44), 0.0, 0.5),
                     (podrain(9113, 1.6, 34), 0.45, 0.9), (F.sizzle(9114, 1.2), 0.5, 0.5), (rustle(9115, 1.6, 45), 0.4, 0.5),
                     (thud(9116, 2.0), 1.75, 1.0), (rumble(9117, 1.4), 1.7, 0.7), (puff(9118, 0.9, 2800), 1.75, 0.8), (airy(9119, 1.2, 0, 600, 0.4, 2200, 1, 800), 1.8, 0.5),
                     (rustle(9120, 1.0, 40), 2.0, 0.6)], -2.5)
print("sounds in", OUT)
