"""
Aetherspire Online - Floor 7 "Aether Sanctum" PROP KIT + CAMP (user 2026-12-07: the A1 layout with the A3 mood,
"map theme first"). White marble, gold and royal blue under a clear sky: angel guardians, the golden world tree,
white / gold / lilac trees, clear water. Zones: Starlit Approach 91-93, Celestial Garden 94-97, Throne Steps 98-100.
No skulls, nothing floating. Nothing goes into Studio before the user approves.
Every prop: origin = ground centre, metres (x 2.85 = studs), collection "SN_<Name>".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sanctum_kit.py", encoding="utf-8").read(), {})
Scene "SanctumKit"; sheets rendered to Assets/Blender/Floor7Sanctum/Kit_<group>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_KIT_RENDER = _ns.get("KIT_RENDER")
_ns["SANCTUM_TAGS"] = ""  # helpers only
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sanctum_concepts.py"), encoding="utf-8").read(), _ns)
PAL.update({"patch7": hexc("B9A868"), "melee": hexc("D9D2C4"), "ranged": hexc("FFC24D"), "bluD7": hexc("1D3678"), "paper": hexc("E8DFC6"),
            "woodS": hexc("8A6A48"), "woodSD": hexc("5A4230"), "warm": hexc("FFB347"), "lanternW": hexc("FFD98A")})
GLOW.update({"warm", "lanternW"})

LILAC7 = ("lilDeep", "lilDeep", "lilDark", "lil", "lilLight")
BLUSH = ("blsDeep", "blsDeep", "blsDark", "bls", "blsLight")
ROCKS_7 = {"stone": "stoneH", "stoneDark": "stoneHD", "stoneLight": "marbleP", "moss": "goldDark", "mossLight": "goldMid", "mossDark": "goldDeep"}

_storm = open(os.path.join(REPO, "Assets", "Blender", "scripts", "storm_kit.py"), encoding="utf-8").read().replace("\r\n", "\n")


def _borrow(first, last, swaps=()):
    src = _storm[_storm.index(first):_storm.index(last)]
    for a, b in swaps:
        src = src.replace(a, b)
    exec(src, _ns)


_borrow("def quad(acc, col, pts):", "def vein(acc, pts")
_borrow("# ---------------------------------------------------------------- camp: storm watchers", "GROUPS = {",
        (('"slateD"', '"stoneHD"'), ('"slateL"', '"marbleP"'), ('"slate"', '"stoneH"'), ('"copperL"', '"gild"'), ('"copper"', '"gildD"'),
         ('"verd"', '"royal"'), ('"tentSd"', '"bluD7"'), ('"tentS"', '"royal"'), ('"tentT"', '"ivory"'), ('"arc"', '"halo"'),
         ('"pathX"', '"pathH"'), ('"patch"', '"patch7"'), ('"water"', '"aqua"'), ("ROCKS_S", "ROCKS_7")))


# ---------------------------------------------------------------- boundary
def pillar(acc, rng, x, y, r, h, z=0.0):
    """one white hexagonal rock pillar with a turfed top and a thin gold seam"""
    col = rng.choice(("stoneH", "stoneH", "marbleP", "stoneHD"))
    spun_at(acc, col, x, y, [(r * 1.08, -0.3), (r, h * 0.55), (r * 0.92, h), (0.0, h)], segs=6, z=z)
    spun_at(acc, "grassF" if rng.random() < 0.6 else "grassE", x, y, [(r * 0.95, h - 0.05), (r * 0.9, h + 0.3), (0.0, h + 0.45)], segs=6, z=z)
    if rng.random() < 0.45:
        spun_at(acc, "gild", x, y, [(r * 0.97, h * 0.72), (r * 0.97, h * 0.72 + 0.22), (r * 0.9, h * 0.72 + 0.22)], segs=6, z=z)


def p_cliff(acc, rng, w, h, water=False):
    r = w / 9.0
    spots = []
    for row, (hk, dy) in enumerate(((1.5, r * 2.6), (1.0, r * 0.9), (0.45, -r * 0.8))):
        n = (5, 6, 7)[row]
        for k in range(n):
            x = -w / 2 + (k + 0.5) * w / n + rng.uniform(-0.25, 0.25) * r
            if water and row == 2 and abs(x + w * 0.18) < r * 1.7:
                continue
            hh = h * hk * rng.uniform(0.74, 1.12) * (1.0 - 0.22 * abs(x) / w)
            pillar(acc, rng, x, dy + rng.uniform(-0.2, 0.2) * r, r * rng.uniform(0.92, 1.2), hh)
            spots.append((row, x, dy, hh))
    if water:
        fall(acc, rng, -w * 0.18, -r * 0.4, h * 0.82, r * 2.0)
    for i, (row, x, dy, hh) in enumerate([s_ for s_ in spots if s_[0] == 2][::2]):
        lift(acc, hh + 0.2, shrub, rng, x, dy, rng.uniform(1.2, 1.9), (WHITE, GOLDEN, LILAC7)[i % 3])
    top = max((s_ for s_ in spots if s_[0] == 0), key=lambda s_: s_[3])
    lift(acc, top[3] + 0.2, tree, rng, top[1], top[2], 1.6, WHITE)


def p_wall(acc, rng, arched=True):
    for i in range(6):
        x = -8.75 + i * 3.5
        box(acc, "marbleP", (x, 0, 3.5), (3.5, 1.4, 7.0))
        if arched:
            box(acc, "royal", (x, -0.74, 3.4), (1.5, 0.1, 3.4))
            crystal(acc, x, -0.74, 5.1, 0.9, 0.75, "royal")
            tube(acc, "gild", [Vector((x - 0.85, -0.8, 1.7)), Vector((x - 0.85, -0.8, 5.0)), Vector((x, -0.8, 6.1)), Vector((x + 0.85, -0.8, 5.0)),
                               Vector((x + 0.85, -0.8, 1.7))], [0.12] * 5, sides=5)
        box(acc, "gild", (x, 0, 7.15), (3.52, 1.7, 0.3))
        box(acc, "marbleP", (x, 0, 7.75), (1.4, 1.5, 0.9))
    for sx in (-1, 1):
        box(acc, "stoneH", (sx * 11.0, 0, 4.7), (2.2, 2.4, 9.4), taper=0.88)
        spun_at(acc, "royal", sx * 11.0, 0, [(1.5, 9.4), (0.0, 12.4)], segs=8)
        beam(acc, "gild", (sx * 11.0, 0, 12.1), (sx * 11.0, 0, 13.4), 0.09)


# ---------------------------------------------------------------- nature
def p_tree(acc, rng, k, ramp):
    ember_tree(acc, rng, 0, 0, k, ramp)


def p_bush(acc, rng, s, ramp):
    t = Acc("b")
    bush(t, rng, r=0.9, leaves=150)
    place(acc, t, 0, 0, s, 0.0, {"leafSun": ramp[4], "leafLight": ramp[3], "leaf": ramp[2], "leafDark": ramp[1], "leafDeep": ramp[0]})


def p_hedge(acc, rng):
    """clipped white-gold hedge in a marble planter, for the garden walks"""
    box(acc, "marbleP", (0, 0, 0.4), (5.0, 1.4, 0.8))
    box(acc, "gild", (0, 0, 0.84), (5.15, 1.55, 0.12))
    for i in range(5):
        lift(acc, 0.6, shrub, rng, -1.9 + i * 0.95, 0, 0.85, WHITE if i % 2 else GOLDEN)


def p_rock(acc, rng, s):
    t = Acc("r")
    lush_rock(t, rng, 0.8, moss=0.35)
    keep(t, ("stone", "moss"))
    place(acc, t, 0, 0, s, 0.0, ROCKS_7)


def p_grass(acc, rng):
    t = Acc("g")
    grass(t, rng, n=46, rad=0.7)
    place(acc, t, 0, 0, 1.1, 0.0, {"leafLight": "goldLeaf", "leaf": "grassF", "leafDark": "grassE"})


def p_flowers(acc, rng, cols):
    small_flowers(acc, rng, cols, 18, 0.8)


def p_lilies(acc, rng):
    """tall white sun lilies with golden hearts"""
    for k in range(11):
        a, d = rng.uniform(0, math.tau), rng.uniform(0.05, 0.85)
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((math.cos(a) * d * 0.35, math.sin(a) * d * 0.35, rng.uniform(0.7, 1.5)))
        tube(acc, "grassE", [base, base.lerp(top, 0.6) + Vector((0.03, 0, 0.05)), top], [0.04, 0.03, 0.02], sides=4)
        for j in range(5):
            b = j * math.tau / 5
            tip = top + Vector((math.cos(b) * 0.27, math.sin(b) * 0.27, 0.16))
            tube(acc, "whtLight", [top, top.lerp(tip, 0.55) + Vector((0, 0, 0.07)), tip], [0.03, 0.085, 0.008], sides=4)
        ball(acc, "halo", tuple(top + Vector((0, 0, 0.08))), 0.06)


def p_mushrooms(acc, rng):
    """pearl mushrooms with a soft gold rim"""
    for x, y, h, r in ((0, 0, 1.0, 0.55), (0.65, -0.3, 0.6, 0.34), (-0.55, -0.35, 0.45, 0.26), (-0.4, 0.5, 0.7, 0.36), (0.45, 0.45, 0.35, 0.2)):
        spun_at(acc, "marbleP", x, y, [(r * 0.28, 0), (r * 0.22, h), (0.0, h)], segs=7)
        spun_at(acc, "halo", x, y, [(r * 0.98, h - 0.03), (r, h + 0.04), (r * 0.9, h + 0.05)], segs=10)
        spun_at(acc, "lil", x, y, [(r * 0.95, h + 0.05), (r * 0.7, h + r * 0.45), (0.0, h + r * 0.65)], segs=10)


# ---------------------------------------------------------------- architecture
def p_hall(acc, rng):
    """landmark: the throne hall doors at the north end (walk through)"""
    for sx in (-1, 1):
        box(acc, "marbleP", (sx * 6.0, 0, 8.0), (4.4, 3.4, 16.0))
        box(acc, "gild", (sx * 3.7, -1.8, 6.4), (0.5, 0.3, 12.8))
        box(acc, "royal", (sx * 6.0, -1.76, 8.0), (1.8, 0.1, 9.0))
        box(acc, "gild", (sx * 6.0, -1.85, 11.0), (0.8, 0.08, 0.8), roty=math.pi / 4)
        box(acc, "stoneH", (sx * 9.4, 0, 9.0), (3.2, 3.6, 18.0), taper=0.86)
        spun_at(acc, "royal", sx * 9.4, 0, [(2.1, 18.0), (1.5, 19.6), (0.0, 24.0)], segs=8)
        beam(acc, "gild", (sx * 9.4, 0, 23.4), (sx * 9.4, 0, 25.6), 0.12)
    box(acc, "marbleP", (0, 0, 15.0), (8.0, 3.0, 2.6))
    pointed_arch(acc, 0, -1.7, 7.4, 11.6, 0.8, "gild", "gildD")
    box(acc, "gild", (0, 0, 16.45), (16.6, 3.8, 0.35))
    torus(acc, "gild", (0, -0.4, 19.6), 2.8, 0.38, 0.0, 0.0, 30)
    ball(acc, "halo", (0, -0.4, 19.6), 1.15, (1, 0.35, 1))
    for k in range(12):
        a = k * math.tau / 12
        if math.sin(a) > -0.7:
            blade(acc, "gild", (math.cos(a) * 3.1, -0.4, 19.6 + math.sin(a) * 3.1), (math.cos(a) * 4.6, -0.4, 19.6 + math.sin(a) * 4.6), 0.34)


def p_angel(acc, rng, spear):
    angel(acc, 0, 0, 0, 1.0, 1)
    if spear:  # the other guardian holds a spear and a shield
        beam(acc, "gild", (3.0, -1.5, 1.2), (3.0, -1.5, 12.2), 0.16, 7)
        blade(acc, "silver", (3.0, -1.5, 12.0), (3.0, -1.5, 14.2), 0.55, 0.22)
        tube(acc, "marbleP", [Vector((1.4, -0.4, 8.2)), Vector((2.5, -1.0, 7.2)), Vector((3.0, -1.5, 6.8))], [0.4, 0.34, 0.28], sides=6)
        c = Vector((-2.3, -1.7, 4.3))
        blade(acc, "gild", c + Vector((0, 0, 3.0)), c + Vector((0, 0, -3.1)), 1.5, 0.3)
        blade(acc, "royal", c + Vector((0, -0.22, 2.3)), c + Vector((0, -0.22, -2.4)), 1.05, 0.12)
        ball(acc, "halo", tuple(c + Vector((0, -0.35, 0.2))), 0.34)


def p_arch(acc, rng, w, h, t):
    pointed_arch(acc, 0, 0, w, h, t, "marbleP", "gild")
    for sx in (-1, 1):
        box(acc, "stoneH", (sx * w / 2, 0, 0.3), (t * 1.5, t * 1.5, 0.6))
    torus(acc, "gild", (0, 0, h + w * 0.55 + t * 0.75), t * 0.7, t * 0.12, 0.0, 0.0, 18)
    ball(acc, "halo", (0, 0, h + w * 0.55 + t * 0.75), t * 0.3)


def p_colonnade(acc, rng):
    for i in range(4):
        column_m(acc, -6.0 + i * 4.0, 0, 6.2, 0.6)
    box(acc, "marbleP", (0, 0, 7.5), (14.4, 1.8, 0.8))
    box(acc, "gild", (0, 0, 8.0), (14.8, 2.1, 0.22))
    for x in (-4.0, 4.0):
        box(acc, "royal", (x, -0.9, 5.6), (1.6, 0.08, 2.8))


def p_column(acc, rng):
    column_m(acc, 0, 0, 5.4, 0.65)
    ball(acc, "halo", (0, 0, 6.75), 0.45)


def p_rotunda(acc, rng):
    for k, (r, z) in enumerate(((7.2, 0.35), (6.4, 0.7))):
        spun_at(acc, "stoneH" if k == 0 else "marbleP", 0, 0, [(r, z - 0.35), (r, z), (0.0, z)], segs=16)
    for k in range(8):
        a = k * math.tau / 8 + math.tau / 16
        spun_at(acc, "marbleP", math.cos(a) * 5.4, math.sin(a) * 5.4, [(0.62, 0.7), (0.5, 7.6), (0.0, 7.6)], segs=8)
    dome(acc, 0, 0, 8.4, 6.4, "gild")
    spun_at(acc, "marbleP", 0, 0, [(0.9, 0.7), (0.6, 2.0), (0.0, 2.0)], segs=8)
    crystal(acc, 0, 0, 2.0, 2.2, 0.55, "halo")


def p_banner(acc, rng):
    beam(acc, "gild", (0, 0, 0), (0, 0, 5.4), 0.15, 7)
    box(acc, "stoneH", (0, 0, 0.2), (0.9, 0.9, 0.4))
    box(acc, "gild", (0, -0.2, 4.9), (2.2, 0.2, 0.2))
    box(acc, "royal", (0, -0.2, 3.35), (1.7, 0.08, 2.9))
    box(acc, "royal", (-0.42, -0.2, 1.62), (0.8, 0.08, 0.6), taper=0.15)
    box(acc, "royal", (0.42, -0.2, 1.62), (0.8, 0.08, 0.6), taper=0.15)
    box(acc, "gild", (0, -0.27, 3.6), (0.55, 0.06, 0.55), roty=math.pi / 4)
    ball(acc, "halo", (0, 0, 5.75), 0.36)


def p_lamp(acc, rng):
    box(acc, "stoneH", (0, 0, 0.2), (0.9, 0.9, 0.4))
    beam(acc, "marbleP", (0, 0, 0.3), (0, 0, 2.8), 0.16, 8)
    for z in (2.8, 3.7):
        box(acc, "gild", (0, 0, z), (0.72, 0.72, 0.12))
    box(acc, "lanternW", (0, 0, 3.25), (0.42, 0.42, 0.7))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "gild", (sx * 0.28, sy * 0.28, 3.25), (0.08, 0.08, 0.86))
    crystal(acc, 0, 0, 3.75, 0.6, 0.3, "royal")


def p_sundial(acc, rng):
    """the sun dial of the sanctum"""
    spun_at(acc, "stoneH", 0, 0, [(3.2, 0), (3.0, 0.45), (0.0, 0.45)], segs=14)
    spun_at(acc, "marbleP", 0, 0, [(2.5, 0.45), (2.4, 0.8), (0.0, 0.8)], segs=14)
    torus(acc, "gild", (0, 0, 0.84), 2.0, 0.08, math.pi / 2, 0, 28)
    for k in range(12):
        a = k * math.tau / 12
        box(acc, "gild", (math.cos(a) * 1.6, math.sin(a) * 1.6, 0.84), (0.34, 0.1, 0.07), rotz=a)
    blade(acc, "gild", (0, 0, 0.8), (0.9, 0, 3.2), 0.45, 0.16)
    torus(acc, "gildD", (0, 0, 2.3), 1.9, 0.1, 0.35, 0.4, 30)


def p_bench(acc, rng):
    box(acc, "marbleP", (0, 0, 0.55), (3.0, 1.0, 0.24))
    for sx in (-1, 1):
        box(acc, "stoneH", (sx * 1.15, 0, 0.22), (0.36, 0.9, 0.44))
        box(acc, "gild", (sx * 1.42, 0.38, 0.95), (0.16, 0.2, 0.8))
    box(acc, "marbleP", (0, 0.42, 1.1), (3.0, 0.18, 0.55))
    box(acc, "gild", (0, 0.42, 1.42), (3.05, 0.22, 0.1))


# ---------------------------------------------------------------- world tree + water
def p_world_tree(acc, rng):
    world_tree(acc, rng, 0, 0.86)
    for k in range(7):
        a = k * math.tau / 7 + 0.4
        tube(acc, "barkW" if k % 2 else "barkWD", [Vector((math.cos(a) * 5.0, math.sin(a) * 5.0, 5.0)),
                                                   Vector((math.cos(a) * 9.5, math.sin(a) * 9.5, 1.4)),
                                                   Vector((math.cos(a) * 14, math.sin(a) * 14, -0.2))], [2.4, 1.2, 0.35], sides=7)


def p_pool(acc, rng, r):
    spun_at(acc, "marbleP", 0, 0, [(r * 1.14, 0), (r * 1.1, 0.4), (r, 0.4), (r, 0.05)], segs=16)
    spun_at(acc, "aqua", 0, 0, [(r, 0.05), (r, 0.2), (0.0, 0.2)], segs=16)
    torus(acc, "gild", (0, 0, 0.42), r * 1.06, 0.07, math.pi / 2, 0, 32)


def p_fountain(acc, rng):
    p_pool(acc, rng, 3.2)
    spun_at(acc, "marbleP", 0, 0, [(0.9, 0.2), (0.5, 2.0), (1.7, 2.35), (1.5, 2.6), (0.0, 2.5)], segs=12)
    spun_at(acc, "aqua", 0, 0, [(1.5, 2.56), (0.0, 2.6)], segs=12)
    spun_at(acc, "marbleP", 0, 0, [(0.35, 2.5), (0.25, 3.6), (0.8, 3.85), (0.65, 4.0), (0.0, 3.95)], segs=10)
    ball(acc, "halo", (0, 0, 4.5), 0.4)
    for k in range(8):
        a = k * math.tau / 8
        tube(acc, "aqua", [Vector((math.cos(a) * 1.55, math.sin(a) * 1.55, 2.45)), Vector((math.cos(a) * 2.05, math.sin(a) * 2.05, 2.0)),
                           Vector((math.cos(a) * 2.3, math.sin(a) * 2.3, 0.25))], [0.09, 0.07, 0.05], sides=5)


def p_water_rock(acc, rng):
    cliff(acc, rng, 0, 0, 9, 5, 6.0)
    fall(acc, rng, 0, -3.4, 6.2, 3.0)
    box(acc, "aqua", (0, -0.6, 6.28), (3.0, 3.8, 0.1))
    for sx in (-1, 1):
        lift(acc, 6.2, shrub, rng, sx * 3.0, 0, 1.8, WHITE if sx > 0 else GOLDEN)


def p_bridge(acc, rng):
    for i in range(10):
        y = -4.5 + i * 1.0
        z = 0.55 * math.sin((i + 0.5) / 10 * math.pi)
        box(acc, "marbleP" if i % 2 else "stoneH", (0, y, z * 0.5 + 0.12), (4.6, 1.02, 0.24 + z))
        for sx in (-1, 1):
            box(acc, "marbleP", (sx * 2.45, y, z + 0.62), (0.3, 0.3, 0.5))
            box(acc, "gild", (sx * 2.45, y, z + 0.94), (0.36, 1.04, 0.18))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "marbleP", (sx * 2.45, sy * 4.9, 0.9), (0.7, 0.7, 1.8))
            ball(acc, "halo", (sx * 2.45, sy * 4.9, 2.1), 0.28)


def p_aqueduct(acc, rng):
    for i in range(3):
        pointed_arch(acc, -4.4 + i * 4.4, 0, 4.0, 4.4, 0.9, "marbleP", "gild")
    box(acc, "marbleP", (0, 0, 7.1), (14.0, 1.9, 0.8))
    box(acc, "aqua", (0, 0, 7.56), (14.0, 1.1, 0.14))
    for sy in (-1, 1):
        box(acc, "gild", (0, sy * 0.86, 7.62), (14.2, 0.24, 0.3))


GROUPS = {
    "1_Boundary": [("CliffS", lambda a, r: p_cliff(a, r, 14, 9), 17, 10), ("CliffM", lambda a, r: p_cliff(a, r, 19, 14, True), 22, 13),
                   ("CliffL", lambda a, r: p_cliff(a, r, 24, 20), 27, 16), ("HolyWall", p_wall, 25, 5),
                   ("HolyWallPlain", lambda a, r: p_wall(a, r, False), 25, 5)],
    "2_Trees": [("WhiteTreeX1", lambda a, r: p_tree(a, r, 1, WHITE), 6, 5), ("WhiteTreeX2", lambda a, r: p_tree(a, r, 2, WHITE), 11, 8),
                ("GoldTreeX1", lambda a, r: p_tree(a, r, 1, GOLDEN), 6, 5), ("GoldTreeX2", lambda a, r: p_tree(a, r, 2, GOLDEN), 11, 8),
                ("LilacTreeX1", lambda a, r: p_tree(a, r, 1, LILAC7), 6, 5), ("LilacTreeX2", lambda a, r: p_tree(a, r, 2, LILAC7), 11, 8),
                ("BlushTreeX2", lambda a, r: p_tree(a, r, 2, BLUSH), 11, 8)],
    "3_Ground": [("BushS", lambda a, r: p_bush(a, r, 1.2, WHITE), 3, 3), ("BushL", lambda a, r: p_bush(a, r, 1.8, GOLDEN), 4, 4),
                 ("RockS", lambda a, r: p_rock(a, r, 0.7), 2.5, 3), ("RockL", lambda a, r: p_rock(a, r, 2.0), 4.5, 4),
                 ("Grass", p_grass, 2.5, 3), ("Flowers", lambda a, r: p_flowers(a, r, ("whtLight", "goldMid", "aqua")), 2.5, 3),
                 ("BlushFlowers", lambda a, r: p_flowers(a, r, ("bls", "lil", "whtLight")), 2.5, 3), ("SunLilies", p_lilies, 3, 3),
                 ("PearlMushrooms", p_mushrooms, 3, 3), ("Hedge", p_hedge, 7, 3), ("MarbleBench", p_bench, 4.5, 3),
                 ("SunDial", p_sundial, 8, 7)],
    "4_Architecture": [("ThroneHall", p_hall, 25, 6), ("AngelSword", lambda a, r: p_angel(a, r, False), 14, 6),
                       ("AngelSpear", lambda a, r: p_angel(a, r, True), 14, 6), ("Rotunda", p_rotunda, 17, 16),
                       ("HolyArch", lambda a, r: p_arch(a, r, 5.0, 5.0, 1.1), 8, 3), ("ArchSmall", lambda a, r: p_arch(a, r, 3.2, 3.2, 0.8), 6, 3),
                       ("Colonnade", p_colonnade, 17, 4), ("LightColumn", p_column, 4, 4), ("BlueBanner", p_banner, 4, 3),
                       ("HolyLamp", p_lamp, 3, 3)],
    "5_TreeAndWater": [("WorldTree", p_world_tree, 84, 40), ("Fountain", p_fountain, 10, 9), ("Pool", lambda a, r: p_pool(a, r, 3.4), 9, 9),
                       ("WaterRock", p_water_rock, 12, 10), ("MarbleBridge", p_bridge, 8, 12), ("Aqueduct", p_aqueduct, 17, 4)],
    "6_Camp": [("Camp", p_camp, 25, 24), ("MonsterPack", p_packspot, 12, 12)],
}
ROWS = {"1_Boundary": 5, "2_Trees": 7, "3_Ground": 6, "4_Architecture": 5, "5_TreeAndWater": 6, "6_Camp": 2}
COLUMNS = [("6_Camp", "3_Ground", "2_Trees", "1_Boundary"), ("4_Architecture", "5_TreeAndWater")]

OUT = os.path.join(REPO, "Assets", "Blender", "Floor7Sanctum")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "cinder_kit.py"), encoding="utf-8").read().replace("\r\n", "\n")
_src = _src[_src.index("def hash_name(name):"):_src.index("KIT_SCENE, KIT_CAM, KIT_LAYOUT = build_all()")]
for _a, _b in (("CinderKit", "SanctumKit"), ("CK_", "SN_"), ('"6A5658"', '"A8A04E"'), ('"D08266"', '"7FA8D4"'),
               ("(1.0, 0.86, 0.72)", "(1.0, 0.92, 0.76)"), ('"FFF1DC"', '"FFF6E4"')):
    _src = _src.replace(_a, _b)
exec(_src, _ns)


def add_floor_camp_pieces():
    """the SAME warp waystone, quest board, palisade, torches and banners as the other floor camps (camp_v2.py)"""
    g = {"CAMP_KIT_ONLY": True, "__name__": "sanctumcamp"}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), g)
    random.seed(17)
    coll = bpy.data.collections["SN_Camp"]
    at = next(o for o in coll.objects if o.type == "MESH").location.copy()
    g["coll"] = coll
    k = g["Kit"]("NCamp")
    k.colliders, k.anchors = [], {}
    g["waystone"](k, -5.6, -3.4)
    g["quest_board"](k, 3.4, -6.4, -15)
    half, r = g["GATE_HALF"], g["R_FENCE"]
    for sy in (-1, 1):
        for sx in (-1, 1):
            g["torch"](k, sx * (half + 0.75), sy * (r - 0.7))
    for sx in (-1, 1):
        g["banner_pole"](k, sx * (half + 1.6), -r - 0.6, 0 if sx > 0 else 180)
    for ob in k.finish():
        ob.location = at
    fence = Acc("holyfence")
    holy_fence(fence, half, r)
    before = set(coll.objects)
    fence.finish(coll)
    for ob in set(coll.objects) - before:
        ob.location = at


def holy_fence(acc, half, r):
    """white and gold camp fence (this floor only), openings at the two gates"""
    gate = math.asin(min(0.95, (half + 0.4) / r))
    n = 64
    posts = []
    for i in range(n):
        a = i * math.tau / n
        if min(abs(math.remainder(a - math.pi / 2, math.tau)), abs(math.remainder(a + math.pi / 2, math.tau))) < gate:
            continue
        posts.append((a, math.cos(a) * r, math.sin(a) * r))
    for a, x, y in posts:
        box(acc, "marbleP", (x, y, 0.85), (0.34, 0.34, 1.7), rotz=a)
        crystal(acc, x, y, 1.7, 0.55, 0.22, "gild")
    for (a0, x0, y0), (a1, x1, y1) in zip(posts, posts[1:] + posts[:1]):
        if math.hypot(x1 - x0, y1 - y0) > r * math.tau / n * 1.5:
            continue
        for z, t in ((1.35, 0.09), (0.7, 0.07)):
            tube(acc, "gild", [Vector((x0, y0, z)), Vector((x1, y1, z))], [t, t], sides=5)
    for sy in (-1, 1):
        for sx in (-1, 1):
            x, y = sx * (half + 0.45), sy * math.sqrt(max(0.0, r * r - (half + 0.45) ** 2))
            box(acc, "stoneH", (x, y, 1.7), (0.75, 0.75, 3.4))
            ball(acc, "halo", (x, y, 3.75), 0.34)


KIT_SCENE, KIT_CAM, KIT_LAYOUT = build_all()
add_floor_camp_pieces()
for _g in (_KIT_RENDER if _KIT_RENDER is not None else list(GROUPS)):
    render_group(KIT_SCENE, KIT_CAM, KIT_LAYOUT, _g, elev={"6_Camp": 42, "4_Architecture": 28, "5_TreeAndWater": 36}.get(_g, 28))
for _c in KIT_SCENE.collection.children:
    _c.hide_render = False
