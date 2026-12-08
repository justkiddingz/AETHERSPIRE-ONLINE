"""
Aetherspire Online - one bridge style per floor theme (user 2026-12-07: every bridge in its floor's theme, only the first
town's bridge stays). CONCEPT STAGE: build + render; export comes after the user approves.
Every builder: fn(acc, L, rng) - deck TOP at z = 0, deck runs along Y (centre at 0), walkway 7.7 m (22 studs), any length L (m).
Rules: nothing on the walkway, rails / tall things at |x| >= W/2 (the game keeps its invisible rails), ends level and open.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/bridge_themes.py", encoding="utf-8").read(), {})
"""
import bpy, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_VIEWS = _ns.get("BRIDGE_TAGS")
_ns["SANCTUM_TAGS"] = ""
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sanctum_concepts.py"), encoding="utf-8").read(), _ns)
OUT = os.path.join(REPO, "Assets", "Blender", "BridgeThemes")
os.makedirs(OUT, exist_ok=True)

W = 7.7
H2 = W / 2

PAL.update({k: hexc(v) for k, v in {
    # 1 verdant
    "bvWood": "7A5232", "bvWoodL": "A3764A", "bvWoodD": "50341F", "bvVine": "4E7A2C", "bvFlower": "F6E27A", "bvFlower2": "F29BC0",
    # 2 mist fen
    "bmWood": "55564A", "bmWoodL": "6F6E5C", "bmWoodD": "37392F", "bmRope": "8C8460", "bmReed": "7F9A4C", "bmMoss": "5E7F3F",
    "bmGlow": "9CFFC8",
    # 3 desert
    "bdStone": "D8A862", "bdStoneL": "EBC585", "bdStoneD": "A9743F", "bdTeal": "2F9C98", "bdGold": "F0B93E", "bdCloth": "B4452F",
    "bdFire": "FFB347",
    # 4 frost
    "bfStone": "8FA6BF", "bfStoneD": "61778F", "bfSnow": "F2F8FF", "bfIce": "9FE0FF", "bfIceD": "5FB4E8", "bfWood": "6B5444",
    "bfCloth": "3C6FB0",
    # 5 cinder
    "bcRock": "34292A", "bcRockL": "4D3C3B", "bcRockD": "1F1718", "bcIron": "2A2A30", "bcLava": "FF6A1E", "bcLavaH": "FFC14A",
    "bcRed": "8E2A20",
    # 6 storm
    "bsStone": "5D5878", "bsStoneL": "827CA4", "bsStoneD": "3A3653", "bsBrass": "C08A45", "bsBolt": "B58CFF", "bsBoltH": "EBDCFF",
    # warp
    "bwStone": "E4E9F2", "bwStoneD": "AAB6CC", "bwCrys": "55E6F2", "bwCrysH": "D5FCFF", "bwTrim": "3A5AA8",
    # capital
    "baStone": "CFC6B4", "baStoneL": "E6DFD0", "baStoneD": "9C917E", "baBlue": "27489A", "baGold": "E7B440", "baRoof": "33518F",
    "baLamp": "FFE3A0",
}.items()})
GLOW.update({"bmGlow", "bdFire", "bfIce", "bcLava", "bcLavaH", "bsBolt", "bsBoltH", "bwCrys", "bwCrysH", "baLamp"})


def V(x, y, z):
    return Vector((x, y, z))


def bar(acc, col, a, b, r, sides=6):
    tube(acc, col, [Vector(a), Vector(b)], [r, r], sides=sides)


def stations(L, step):
    n = max(1, int(round(L / step)))
    return [-L / 2 + L * i / n for i in range(n + 1)]


def arch_under(acc, col, x, L, depth, r, n=18):
    pts = [V(x, -L / 2 + L * i / n, -0.45 - depth * math.sin(math.pi * i / n)) for i in range(n + 1)]
    tube(acc, col, pts, [r] * len(pts), sides=6)
    return pts


def stone_arches(acc, cols, L, spans, depth, thick):
    """a masonry underside: `spans` round arches between piers"""
    sl = L / spans
    for s in range(spans):
        y0 = -L / 2 + s * sl
        m = 12
        for i in range(m):
            t = (i + 0.5) / m
            h = thick + (depth - thick) * (1 - math.sin(math.pi * t)) ** 1.4
            box(acc, cols[i % 2], (0, y0 + t * sl, -0.3 - h / 2), (W - 0.3, sl / m + 0.04, h))
    for s in range(spans + 1):
        y = -L / 2 + s * sl
        box(acc, cols[2], (0, y, -0.3 - (depth + 0.9) / 2), (W + 0.35, 0.9, depth + 0.9), taper=1.0)


def deck_slabs(acc, cols, L, step, rng, gap=0.04, t=0.3, jitter=0.0):
    n = int(round(L / step))
    for i in range(n):
        y = -L / 2 + (i + 0.5) * L / n
        box(acc, cols[rng.randrange(len(cols))], (rng.uniform(-jitter, jitter), y, -t / 2), (W - rng.uniform(0, jitter * 2), L / n - gap, t))


# ------------------------------------------------------------------ 1  Verdant Glade: a living-wood bridge
def b_verdant(acc, L, rng):
    deck_slabs(acc, ("bvWood", "bvWoodL", "bvWoodL"), L, 0.55, rng, t=0.24, jitter=0.1)
    for sx in (-1, 1):
        x = sx * (H2 + 0.15)
        m = int(L * 1.5)
        pts = [V(x + math.sin(i * 1.9) * 0.14, -L / 2 + L * i / m, -0.2 + math.sin(i * 1.3) * 0.08) for i in range(m + 1)]
        tube(acc, "bvWoodD", pts, [0.34] * len(pts), sides=7)                       # great root beams
        m = int(L * 1.9)
        rail = [V(x + sx * math.sin(i * 2.4) * 0.16, -L / 2 + L * i / m, 1.0 + math.sin(i * 1.1) * 0.22) for i in range(m + 1)]
        tube(acc, "bvWood", rail, [0.13] * len(rail), sides=6)                      # twisting hand rail
        m = int(L * 2.8)
        vine = [V(x + math.sin(i * 1.7) * 0.2, -L / 2 + L * i / m, 0.78 + math.cos(i * 1.7) * 0.28) for i in range(m + 1)]
        tube(acc, "bvVine", vine, [0.05] * len(vine), sides=5)
        for i, y in enumerate(stations(L, 1.9)):
            tube(acc, "bvWoodD", [V(x, y, -0.3), V(x + sx * 0.12, y + rng.uniform(-0.2, 0.2), 0.55), V(x, y, 1.15)],
                 [0.2, 0.15, 0.11], sides=6)
            if i % 2 == 0:
                lift(acc, 0.75, shrub, rng, x + sx * 0.35, y + 0.5, 0.55, MOSS if i % 4 else GREEN)
            for _ in range(4):
                glow_c = "bvFlower" if rng.random() < 0.6 else "bvFlower2"
                ball(acc, glow_c, (x + sx * rng.uniform(0.15, 0.45), y + rng.uniform(-0.8, 0.8), rng.uniform(0.6, 1.25)), 0.09)
        arch_under(acc, "bvWoodD", sx * (H2 - 0.8), L, 2.2, 0.36)
        for y in stations(L, 3.6)[1:-1]:                                           # hanging roots
            tube(acc, "bvWoodD", [V(x, y, -0.3), V(x - sx * 0.3, y + 0.3, -1.7), V(x - sx * 0.1, y + 0.1, -3.0)], [0.14, 0.08, 0.02], sides=5)
        for sy in (-1, 1):                                                         # leafy trees as gate posts
            y = sy * (L / 2 - 0.3)
            tube(acc, "bvWoodD", [V(sx * (H2 + 0.7), y, -1.6), V(sx * (H2 + 0.85), y, 1.4), V(sx * (H2 + 0.35), y, 3.4),
                                  V(sx * 1.6, y, 4.7)], [0.55, 0.42, 0.28, 0.12], sides=7)
            for q, dz in ((H2 + 0.7, 3.3), (H2 - 0.7, 4.1), (1.7, 4.4)):
                lift(acc, dz, shrub, rng, sx * q, y, 1.15, GREEN)
            ball(acc, "bvFlower", (sx * (H2 - 0.2), y, 2.9), 0.2)


# ------------------------------------------------------------------ 2  Mistfen Marsh: rotten planks, rope, reed lamps
def b_mist(acc, L, rng):
    n = int(L / 0.52)
    for i in range(n):
        y = -L / 2 + (i + 0.5) * L / n
        box(acc, ("bmWood", "bmWoodL", "bmWood", "bmWoodD")[rng.randrange(4)], (rng.uniform(-0.18, 0.18), y, -0.12 + rng.uniform(-0.02, 0.02)),
            (W + rng.uniform(-0.35, 0.25), L / n - 0.07, 0.2), rotz=rng.uniform(-0.03, 0.03))
        if rng.random() < 0.16:
            box(acc, "bmMoss", (rng.choice((-1, 1)) * (H2 - rng.uniform(0.2, 0.7)), y, 0.0), (rng.uniform(0.4, 0.9), 0.4, 0.04))
    ys = stations(L, 3.0)
    for sx in (-1, 1):
        x = sx * (H2 + 0.15)
        box(acc, "bmWoodD", (sx * (H2 - 0.2), 0, -0.4), (0.4, L, 0.36))
        for i, y in enumerate(ys):
            lean = rng.uniform(-0.18, 0.18)
            tube(acc, "bmWoodD", [V(x, y, -4.6), V(x + sx * 0.1, y + lean * 0.3, 0.2), V(x + sx * 0.18, y + lean, 1.5 + rng.uniform(-0.15, 0.4))],
                 [0.24, 0.2, 0.14], sides=7)
            for k in range(2):
                torus(acc, "bmRope", (x + sx * 0.16, y + lean * 0.8, 1.05 + k * 0.14), 0.22, 0.045, 0.0, 0.0, 12)
            if i % 2 == 0:
                bar(acc, "bmWoodD", (x + sx * 0.18, y + lean, 1.7), (x + sx * 0.85, y + lean, 1.95), 0.06)
                bar(acc, "bmRope", (x + sx * 0.82, y + lean, 1.93), (x + sx * 0.82, y + lean, 1.5), 0.02)
                ball(acc, "bmGlow", (x + sx * 0.82, y + lean, 1.3), 0.2, (1, 1, 1.35))
                box(acc, "bmWoodD", (x + sx * 0.82, y + lean, 1.62), (0.42, 0.42, 0.08))
        for a, b in zip(ys, ys[1:]):
            for z, sag in ((1.12, 0.3), (0.55, 0.22)):
                pts = [V(x + sx * 0.15, a + (b - a) * t / 6, z - sag * math.sin(math.pi * t / 6)) for t in range(7)]
                tube(acc, "bmRope", pts, [0.06] * 7, sides=5)
            if rng.random() < 0.7:                                                  # hanging moss
                for k in range(5):
                    yy = a + (b - a) * rng.random()
                    bar(acc, "bmMoss", (x + sx * 0.16, yy, 0.85), (x + sx * 0.16, yy, 0.85 - rng.uniform(0.3, 0.9)), 0.035, 4)
        for sy in (-1, 1):                                                          # reeds + crooked mangrove arch at the ends
            y = sy * (L / 2 - 0.3)
            for k in range(14):
                bx, by = sx * (H2 + rng.uniform(0.4, 1.5)), y + rng.uniform(-0.9, 0.9)
                tube(acc, "bmReed", [V(bx, by, -1.2), V(bx + rng.uniform(-0.2, 0.2), by, rng.uniform(0.5, 1.5))], [0.05, 0.015], sides=4)
            tube(acc, "bmWoodD", [V(sx * (H2 + 0.9), y, -2.0), V(sx * (H2 + 0.5), y + 0.2, 1.6), V(sx * (H2 + 1.0), y - 0.1, 2.8),
                                  V(sx * 1.4, y + 0.1, 4.3), V(-sx * 0.2, y, 4.2)], [0.5, 0.36, 0.28, 0.2, 0.07], sides=7)
            for k in range(9):
                px = sx * rng.uniform(0.4, H2 + 0.6)
                bar(acc, "bmMoss", (px, y, 4.15), (px, y, 4.15 - rng.uniform(0.5, 1.4)), 0.04, 4)
            ball(acc, "bmGlow", (sx * 2.0, y, 3.2), 0.24, (1, 1, 1.35))
            bar(acc, "bmRope", (sx * 2.0, y, 3.4), (sx * 2.0, y, 4.2), 0.025)


# ------------------------------------------------------------------ 3  Sunscar Dunes: sandstone arches, obelisks
def b_dune(acc, L, rng):
    deck_slabs(acc, ("bdStoneL", "bdStoneL", "bdStone"), L, 1.1, rng)
    stone_arches(acc, ("bdStone", "bdStoneD", "bdStoneD"), L, max(1, round(L / 7)), 2.6, 0.5)
    for sx in (-1, 1):
        x = sx * (H2 + 0.28)
        box(acc, "bdStoneD", (x, 0, -0.02), (0.55, L, 0.3))
        box(acc, "bdTeal", (sx * (H2 - 0.18), 0, 0.02), (0.18, L, 0.04))
        box(acc, "bdStone", (x, 0, 0.42), (0.34, L, 0.58))
        box(acc, "bdStoneL", (x, 0, 0.8), (0.52, L, 0.2))
        for y in stations(L, 0.9):
            box(acc, "bdTeal", (x - sx * 0.19, y, 0.42), (0.05, 0.3, 0.3))
        for i, y in enumerate(stations(L, 4.4)):
            box(acc, "bdStoneD", (x, y, 0.65), (0.72, 0.72, 1.35))
            box(acc, "bdGold", (x, y, 1.38), (0.84, 0.84, 0.12))
            if i % 2 == 1:
                spun_at(acc, "bdGold", x, y, [(0.12, 1.4), (0.36, 1.75), (0.4, 1.85), (0.3, 1.85)], segs=8)
                for k, (r, z) in enumerate(((0.24, 1.98), (0.15, 2.22), (0.07, 2.45))):
                    ball(acc, "bdFire", (x, y, z), r)
        for sy in (-1, 1):
            y = sy * (L / 2 - 0.4)
            ox = sx * (H2 + 0.75)
            box(acc, "bdStoneD", (ox, y, 0.1), (1.5, 1.5, 1.4))
            box(acc, "bdStoneL", (ox, y, 3.3), (1.05, 1.05, 5.0), taper=0.68)
            spun_at(acc, "bdGold", ox, y, [(0.5, 5.8), (0.0, 6.7)], segs=4)
            for z in (1.5, 2.4, 3.3):
                box(acc, "bdTeal", (ox, y - sy * 0.0, z), (1.03 - z * 0.05, 1.03 - z * 0.05, 0.22))
            box(acc, "bdCloth", (ox - sx * 0.62, y, 2.6), (0.06, 0.78, 2.1))
            box(acc, "bdGold", (ox - sx * 0.64, y, 3.7), (0.1, 0.96, 0.14))


# ------------------------------------------------------------------ 4  Frostveil Peaks: snowy stone, ice crystals
def b_frost(acc, L, rng):
    deck_slabs(acc, ("bfStone", "bfStone", "bfStoneD"), L, 0.9, rng)
    stone_arches(acc, ("bfStone", "bfStoneD", "bfStoneD"), L, max(1, round(L / 9)), 2.8, 0.55)
    for sx in (-1, 1):
        x = sx * (H2 + 0.28)
        box(acc, "bfSnow", (sx * (H2 - 0.25), 0, 0.03), (0.5, L, 0.06))
        for k in range(int(L / 1.1)):
            ball(acc, "bfSnow", (sx * (H2 - rng.uniform(0.05, 0.4)), -L / 2 + rng.uniform(0.4, L - 0.4), 0.02), rng.uniform(0.18, 0.4),
                 (1.0, 1.7, 0.32))
        ys = stations(L, 2.5)
        for y in ys:
            box(acc, "bfStoneD", (x, y, 0.55), (0.55, 0.55, 1.2))
            ball(acc, "bfSnow", (x, y, 1.22), 0.42, (1, 1, 0.55))
        for a, b in zip(ys, ys[1:]):
            pts = [V(x, a + (b - a) * t / 6, 0.95 - 0.28 * math.sin(math.pi * t / 6)) for t in range(7)]
            tube(acc, "bfStoneD", pts, [0.09] * 7, sides=5)
            tube(acc, "bfSnow", [p + V(0, 0, 0.09) for p in pts], [0.07] * 7, sides=5)
            for t in range(1, 6):
                p = pts[t]
                tube(acc, "bfIce", [p + V(0, 0, -0.05), p + V(0, 0, -0.05 - rng.uniform(0.18, 0.55))], [0.05, 0.008], sides=4)
        for y in stations(L, 0.6):                                                  # icicles under the deck edge
            tube(acc, "bfIce", [V(sx * (H2 + 0.1), y, -0.3), V(sx * (H2 + 0.1), y, -0.3 - rng.uniform(0.2, 1.1))], [0.09, 0.01], sides=4)
        for sy in (-1, 1):
            y = sy * (L / 2 - 0.4)
            ox = sx * (H2 + 0.9)
            box(acc, "bfStone", (ox, y, 0.3), (1.8, 1.6, 1.8), taper=0.85)
            ball(acc, "bfSnow", (ox, y, 1.25), 1.0, (1, 1, 0.45))
            crystal(acc, ox, y, 1.1, 4.6, 0.62, "bfIce", (sx * 0.08, 0.0))
            crystal(acc, ox + sx * 0.6, y + 0.3, 1.0, 2.6, 0.4, "bfIceD", (sx * 0.4, 0.1))
            crystal(acc, ox - sx * 0.1, y - 0.55, 1.0, 1.8, 0.3, "bfIceD", (sx * 0.1, -0.35))


# ------------------------------------------------------------------ 5  Cinder Depths: basalt slabs, chains, braziers
def b_cinder(acc, L, rng):
    box(acc, "bcLava", (0, 0, -0.24), (W - 0.5, L, 0.1))
    n = int(L / 1.15)
    for i in range(n):
        y = -L / 2 + (i + 0.5) * L / n
        cuts = [-H2, rng.uniform(-1.6, -0.5), rng.uniform(0.6, 1.8), H2]
        for a, b in zip(cuts, cuts[1:]):
            box(acc, ("bcRock", "bcRockL", "bcRock")[rng.randrange(3)], ((a + b) / 2, y, -0.12), (b - a - 0.09, L / n - 0.09, 0.26))
    for k in range(26):
        y = -L / 2 + L * (k + 0.5) / 26
        box(acc, "bcRockD", (0, y, -0.55 - 1.7 * (abs(y) / (L / 2)) ** 2), (W - 0.4 - rng.uniform(0, 0.8), L / 26 + 0.08, 0.6 + rng.uniform(0, 0.5)))
    for sx in (-1, 1):
        x = sx * (H2 + 0.3)
        box(acc, "bcRockD", (x, 0, -0.1), (0.6, L, 0.42))
        box(acc, "bcLava", (sx * (H2 + 0.02), 0, 0.12), (0.06, L, 0.05))
        ys = stations(L, 3.2)
        for i, y in enumerate(ys):
            box(acc, "bcRock", (x, y, 0.7), (0.66, 0.66, 1.4), taper=0.8)
            box(acc, "bcIron", (x, y, 1.45), (0.74, 0.74, 0.14))
            tube(acc, "bcIron", [V(x, y, 1.5), V(x, y, 2.0)], [0.34, 0.05], sides=4)
        for a, b in zip(ys, ys[1:]):
            chain(acc, V(x, a + 0.3, 1.15), V(x, b - 0.3, 1.15), 0.4)
        for y in stations(L, 5.5)[1:-1]:                                            # lava dripping off the edge
            tube(acc, "bcLavaH", [V(sx * (H2 + 0.62), y, -0.1), V(sx * (H2 + 0.66), y, -1.8), V(sx * (H2 + 0.66), y, -4.4)],
                 [0.14, 0.1, 0.02], sides=6)
        for sy in (-1, 1):
            y = sy * (L / 2 - 0.45)
            ox = sx * (H2 + 0.95)
            box(acc, "bcRock", (ox, y, 1.5), (1.6, 1.6, 4.2), taper=0.7)
            box(acc, "bcRed", (ox - sx * 0.74, y, 2.2), (0.06, 0.7, 1.9))
            for q in (-1, 1):
                tube(acc, "bcRockD", [V(ox + q * 0.45, y, 3.4), V(ox + q * 1.0, y, 5.2)], [0.28, 0.02], sides=5)
            spun_at(acc, "bcIron", ox, y, [(0.35, 3.6), (0.8, 4.0), (0.86, 4.2), (0.6, 4.2)], segs=10)
            for r, z in ((0.55, 4.35), (0.38, 4.85), (0.2, 5.35)):
                ball(acc, "bcLavaH" if z > 4.6 else "bcLava", (ox, y, z), r, (1, 1, 1.4))


# ------------------------------------------------------------------ 6  Stormreach Ruins: violet citadel stone, coils
def b_storm(acc, L, rng):
    deck_slabs(acc, ("bsStone", "bsStone", "bsStoneL"), L, 1.15, rng)
    stone_arches(acc, ("bsStone", "bsStoneD", "bsStoneD"), L, max(1, round(L / 7)), 2.7, 0.5)
    for sx in (-1, 1):
        x = sx * (H2 + 0.28)
        box(acc, "bsStoneD", (x, 0, 0.02), (0.56, L, 0.34))
        box(acc, "bsBolt", (sx * (H2 - 0.2), 0, 0.02), (0.09, L, 0.04))
        box(acc, "bsBrass", (x, 0, 1.12), (0.18, L, 0.14))
        for y in stations(L, 1.5):
            box(acc, "bsStoneL", (x, y, 0.62), (0.3, 0.3, 0.95), taper=0.75)
        ys = stations(L, 5.2)
        for y in ys[1:-1]:                                                          # tesla posts
            box(acc, "bsStoneD", (x, y, 0.9), (0.7, 0.7, 1.9), taper=0.75)
            bar(acc, "bsBrass", (x, y, 1.8), (x, y, 3.1), 0.12)
            for k in range(4):
                torus(acc, "bsBrass", (x, y, 2.05 + k * 0.24), 0.34 - k * 0.04, 0.06, 0.0, 0.0, 14)
            ball(acc, "bsBoltH", (x, y, 3.3), 0.24)
        for sy in (-1, 1):
            y = sy * (L / 2 - 0.45)
            ox = sx * (H2 + 0.9)
            box(acc, "bsStone", (ox, y, 1.9), (1.5, 1.5, 5.0), taper=0.78)
            box(acc, "bsStoneL", (ox, y, 4.5), (1.5, 1.5, 0.3))
            torus(acc, "bsBrass", (ox, y, 5.6), 0.85, 0.12, math.pi / 2, 0.0, 22)
            crystal(acc, ox, y, 4.7, 2.0, 0.42, "bsBolt")
            box(acc, "bsBolt", (ox - sx * 0.68, y, 2.3), (0.05, 0.28, 1.7))
        for a, b in ((-L / 2 + 0.45, ys[1]), (ys[-2], L / 2 - 0.45)):               # arcs of lightning
            p0, p1 = V(x, a, 5.2 if a < ys[1] - 1 else 3.3), V(x, b, 3.3 if a < 0 else 5.2)
            pts = [p0] + [p0.lerp(p1, t / 7) + V(rng.uniform(-0.2, 0.2), 0, rng.uniform(-0.35, 0.35)) for t in range(1, 7)] + [p1]
            tube(acc, "bsBoltH", pts, [0.035] * len(pts), sides=4)


# ------------------------------------------------------------------ warp plazas + mine: aether crystal
def b_warp(acc, L, rng):
    deck_slabs(acc, ("bwStone", "bwStone", "bwStoneD"), L, 1.3, rng, gap=0.12)
    box(acc, "bwCrys", (0, 0, -0.34), (W + 0.3, L, 0.06))
    for sx in (-1, 1):
        x = sx * (H2 + 0.25)
        box(acc, "bwStone", (x, 0, -0.12), (0.5, L, 0.42))
        box(acc, "bwCrys", (x, 0, 0.12), (0.12, L, 0.07))
        box(acc, "bwTrim", (x + sx * 0.27, 0, -0.12), (0.06, L, 0.2))
        m = int(L * 2.4)
        pts = [V(x, -L / 2 + L * i / m, 1.05 + 0.22 * math.sin(i / m * math.pi * L / 2.9)) for i in range(m + 1)]
        tube(acc, "bwCrysH", pts, [0.06] * (m + 1), sides=5)                             # ribbon of light = the rail
        for i, y in enumerate(stations(L, 2.9)):
            box(acc, "bwStoneD", (x, y, 0.4), (0.36, 0.36, 0.8), taper=0.7)
            crystal(acc, x, y, 0.85, 0.85, 0.2, "bwCrys")
        for y in stations(L, 4.2):                                                  # floating keystones instead of piers
            crystal(acc, sx * (H2 - 1.2), y, -2.4, 1.5, 0.45, "bwCrys")
            tube(acc, "bwStoneD", [V(sx * (H2 - 1.2), y, -0.45), V(sx * (H2 - 1.2), y, -1.3)], [0.5, 0.2], sides=6)
        for sy in (-1, 1):
            y = sy * (L / 2 - 0.4)
            ox = sx * (H2 + 0.8)
            box(acc, "bwStone", (ox, y, 1.2), (1.2, 1.2, 3.2), taper=0.66)
            torus(acc, "bwTrim", (ox, y, 4.3), 0.95, 0.14, math.pi / 2, 0.0, 24)
            torus(acc, "bwCrys", (ox, y, 4.3), 0.7, 0.07, math.pi / 2, 0.0, 24)
            crystal(acc, ox, y, 3.7, 1.4, 0.32, "bwCrysH")


# ------------------------------------------------------------------ capital Aurelion: royal stone
def b_capital(acc, L, rng):
    deck_slabs(acc, ("baStoneL", "baStoneL", "baStone"), L, 0.95, rng)
    box(acc, "baBlue", (0, 0, 0.015), (2.4, L, 0.03))
    for q in (-1, 1):
        box(acc, "baGold", (q * 1.26, 0, 0.025), (0.12, L, 0.05))
    stone_arches(acc, ("baStone", "baStoneD", "baStoneD"), L, max(1, round(L / 7)), 2.8, 0.55)
    for sx in (-1, 1):
        x = sx * (H2 + 0.3)
        box(acc, "baStone", (x, 0, 0.05), (0.6, L, 0.4))
        box(acc, "baStoneL", (x, 0, 1.12), (0.5, L, 0.2))
        for y in stations(L, 0.65):
            spun_at(acc, "baStoneL", x, y, [(0.12, 0.25), (0.2, 0.55), (0.09, 0.9), (0.13, 1.02)], segs=6)
        for y in stations(L, 4.6)[1:-1]:
            box(acc, "baStoneD", (x, y, 0.75), (0.75, 0.75, 1.5))
            bar(acc, "bcIron", (x, y, 1.5), (x, y, 2.9), 0.08)
            ball(acc, "baLamp", (x, y, 3.15), 0.26, (1, 1, 1.3))
            tube(acc, "baGold", [V(x, y, 3.45), V(x, y, 3.8)], [0.32, 0.02], sides=8)
        for sy in (-1, 1):
            y = sy * (L / 2 - 0.5)
            ox = sx * (H2 + 0.95)
            box(acc, "baStone", (ox, y, 1.9), (1.7, 1.7, 5.0))
            box(acc, "baStoneL", (ox, y, 4.5), (2.0, 2.0, 0.28))
            spun_at(acc, "baRoof", ox, y, [(1.15, 4.65), (0.7, 5.5), (0.0, 7.0)], segs=8)
            ball(acc, "baGold", (ox, y, 7.1), 0.18)
            box(acc, "baBlue", (ox - sx * 0.88, y, 2.5), (0.06, 0.95, 2.4))
            box(acc, "baGold", (ox - sx * 0.9, y, 3.75), (0.1, 1.15, 0.14))
            box(acc, "baLamp", (ox, y - sy * 0.87, 3.4), (0.5, 0.06, 0.7))


# theme -> (under-sheet colour, end sill colour)
SEAL = {"Verdant": ("bvWoodD", "bvWood"), "Mist": ("bmWoodD", "bmWood"), "Dune": ("bdStoneD", "bdStone"),
        "Frost": ("bfStoneD", "bfStone"), "Cinder": ("bcRockD", "bcRock"), "Storm": ("bsStoneD", "bsStone"),
        "Warp": ("bwStoneD", "bwStone"), "Capital": ("baStoneD", "baStone")}


def seal(acc, tag, L):
    under, sill = SEAL[tag]
    if tag not in ("Cinder", "Warp"):                       # those two already have a glowing sheet under the slabs
        box(acc, under, (0, 0, -0.34), (W + 0.3, L, 0.16))
    else:
        box(acc, under, (0, 0, -0.46), (W + 0.3, L, 0.12))
    for sy in (-1, 1):                                       # top 0.09 studs under the floor: closes the joint, never flickers
        box(acc, sill, (0, sy * (L / 2 + 0.12), -0.382), (W + 0.5, 0.6, 0.7))


BRIDGES = {
    "Verdant": (b_verdant, "8FC4F0", "5E8F4A", "3E7FA8"),
    "Mist": (b_mist, "6E8C86", "55704A", "3E5F55"),
    "Dune": (b_dune, "9FD0F2", "D9B36C", "B98A4C"),
    "Frost": (b_frost, "A9C6E6", "E8F1FB", "6FA6D0"),
    "Cinder": (b_cinder, "3A1F26", "3A2D2E", "E4571C"),
    "Storm": (b_storm, "3B3560", "4B4668", "1F1C38"),
    "Warp": (b_warp, "7FB6E8", "9FB28C", "3A6FB8"),
    "Capital": (b_capital, "8FC0EE", "C8BFA8", "3F8FC0"),
}


def flat_mat(name, col, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*lin(hexc(col)), 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = emit
    return m


def slab_obj(coll, name, x0, x1, y0, y1, z0, z1, material):
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(material)
    coll.objects.link(bpy.data.objects.new(name, me))


def render(tag, L=17.0):
    fn, sky, ground, below = BRIDGES[tag]
    scn = bpy.data.scenes.get("Bridge_" + tag) or bpy.data.scenes.new("Bridge_" + tag)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    old = bpy.data.collections.get("BT_" + tag)
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new("BT_" + tag)
    scn.collection.children.link(coll)
    rng = random.Random(len(tag) * 31 + ord(tag[0]))
    random.seed(7)
    acc = Acc("bt" + tag)
    fn(acc, L, rng)
    seal(acc, tag, L)
    person(acc, -1.0, -L / 2 + 3.0)
    acc.finish(coll)
    for ob in coll.objects:
        for p in ob.data.polygons:
            p.use_smooth = False
    gm = flat_mat("BT_G" + tag, ground)
    for sy in (-1, 1):                                          # the two floors the bridge joins
        slab_obj(coll, "bank", -26, 26, min(sy * L / 2, sy * 34), max(sy * L / 2, sy * 34), -6, -0.02, gm)
    slab_obj(coll, "below", -60, 60, -L / 2, L / 2, -6.5, -5.2, flat_mat("BT_B" + tag, below, 1.2 if tag == "Cinder" else 0.15))
    w = bpy.data.worlds.get("BT_W" + tag) or bpy.data.worlds.new("BT_W" + tag)
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin(hexc(sky)), 1)
    bg.inputs["Strength"].default_value = 0.8
    scn.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("BT_Sun" + tag, "SUN"))
    sun.data.energy = 2.6 if tag not in ("Cinder", "Storm") else 2.0
    sun.data.color = (1.0, 0.92, 0.8)
    sun.rotation_euler = (math.radians(46), 0, math.radians(38))
    coll.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("BT_Cam" + tag))
    cam.data.lens = 34
    cam.location = V(17.0, -L / 2 - 12.0, 10.5)
    cam.rotation_euler = (V(-0.5, -1.0, 0.3) - cam.location).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(cam)
    scn.camera = cam
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scn.render.engine = engine
            break
        except TypeError:
            pass
    scn.render.resolution_x, scn.render.resolution_y = 1200, 800
    scn.render.filepath = os.path.join(OUT, tag + ".png")
    bpy.ops.render.render(write_still=True, scene=scn.name)


for _t in (_VIEWS if _VIEWS is not None else BRIDGES):
    render(_t)
    print("rendered", _t)
