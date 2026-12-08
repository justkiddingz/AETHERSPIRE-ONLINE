"""
Aetherspire Online - Floor 6 "Stormreach Ruins" PROP KIT + CAMP, direction A + C mixed (user 2026-12-07: "A mixed with C",
"go"). Ruined navy-violet citadel (A) with an ancient lightning engine in copper and teal (C). Zones: Shattered Gardens
76-80, Conduit Fields 81-85, Broken Keep 86-90. No skulls, no modelled smoke, nothing floating. Nothing goes into Studio
before the user approves. Every prop: origin = ground centre, metres (x 2.85 = studs), collection "SK_<Name>".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/storm_kit.py", encoding="utf-8").read(), {})
Scene "StormKit"; sheets rendered to Assets/Blender/Floor6Storm/Kit_<group>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["STORM_TAGS"] = ""  # helpers only
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "storm_concepts.py"), encoding="utf-8").read(), _ns)
PAL.update({"patch": hexc("2A2C40"), "melee": hexc("D9D2C4"), "ranged": hexc("FFC24D"), "tentS": hexc("5C46A0"), "tentSd": hexc("372A66"),
            "tentT": hexc("2E8A80"), "paper": hexc("E8DFC6"), "woodS": hexc("6A4F42"), "woodSD": hexc("42302A"), "water": hexc("4FA6D8"),
            "warm": hexc("FFB347"), "lanternW": hexc("FFD98A")})
GLOW.update({"warm", "lanternW"})

INDIGO = ("indDeep", "indDeep", "indDark", "ind", "indLight")
TEAL = ("tealDeep", "tealDeep", "tealDark", "teal", "tealLight")
LILACS = ("lilacDeep", "lilacDeep", "lilacDark", "lilac", "lilacLight")
LEAF_S = {"leafSun": "indLight", "leafLight": "ind", "leaf": "indDark", "leafDark": "indDeep", "leafDeep": "indDeep",
          "mossLight": "tealLight", "moss": "teal", "mossDark": "tealDeep", "stone": "slate", "stoneDark": "slateD", "stoneLight": "slateL"}
ROCKS_S = {"stone": "slate", "stoneDark": "slateD", "stoneLight": "slateL", "moss": "tealDark", "mossLight": "teal", "mossDark": "tealDeep"}


def quad(acc, col, pts):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    acc.add(col, bm)


def beam(acc, col, a, b, r, sides=6):
    tube(acc, col, [Vector(a), Vector(b)], [r, r], sides=sides)


def vein(acc, pts, r=0.12, col="violet"):
    tube(acc, col, [Vector(p) for p in pts], [r] * (len(pts) - 1) + [r * 0.3], sides=4)


def rune_stone(acc, x, y, h, w, yaw=0.0, tilt=0.0):
    """weathered standing stone with a carved, softly glowing mark (user 2026-12-07: no mushrooms, no crystals)"""
    face = Vector((math.sin(yaw), -math.cos(yaw), 0))
    side = Vector((math.cos(yaw), math.sin(yaw), 0))
    box(acc, "slate", (x, y, h / 2), (w, w * 0.55, h), rotz=yaw, taper=0.78)
    box(acc, "slateL", (x, y, h + w * 0.12), (w * 0.62, w * 0.36, w * 0.3), rotz=yaw, taper=0.3)
    c = Vector((x, y, h * 0.55)) + face * (w * 0.29)
    pts = [c + side * (w * 0.18) + Vector((0, 0, h * 0.24)), c - side * (w * 0.14) + Vector((0, 0, h * 0.05)),
           c + side * (w * 0.14) + Vector((0, 0, -h * 0.04)), c - side * (w * 0.16) + Vector((0, 0, -h * 0.24))]
    tube(acc, "violet", pts, [w * 0.055] * 4, sides=4)


def shards(acc, rng, x, y, s, n=7, cols=("violet", "winV", "violet")):
    if cols[0] == "arc":                                  # machines: electric sparks leaping off the break
        for k in range(3):
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 0.2), rng.uniform(0.6, 1.4))) * s * 1.6
            p = Vector((x, y, 0.25))
            vein(acc, [p, p + d * 0.4 + Vector((s * 0.5, 0, 0)), p + d * 0.6 - Vector((s * 0.4, 0, 0)), p + d], 0.12 * s, "arc")
        return
    for k, (dx, dy, h) in enumerate(((0.0, 0.0, 1.5), (0.95, -0.25, 0.9), (-0.9, 0.15, 0.7))):
        rune_stone(acc, x + dx * s, y + dy * s, h * s, 0.7 * s, rng.uniform(-0.4, 0.4))


# ---------------------------------------------------------------- boundary
def p_crags(acc, rng, H, R):
    for dx, dy, h, r in ((0, 0, H, R), (-R * 0.85, 0.2 * R, H * 0.62, R * 0.65), (R * 0.85, 0.1 * R, H * 0.7, R * 0.65),
                         (0.2 * R, -R * 0.6, H * 0.3, R * 0.5)):
        spire(acc, rng, dx, dy, h, r, "slate", "slateD", seam=False)
    for sx in (-1, 1):
        shards(acc, rng, sx * R * 0.6, -R * 0.75, R * 0.2)
    vein(acc, [(0.1 * R, -R * 0.86, 0.4), (-0.06 * R, -R * 0.66, H * 0.22), (0.1 * R, -R * 0.52, H * 0.38)], R * 0.035)


def p_rampart(acc, rng, broken=False):
    n = 7
    for i in range(n):
        x = -9.0 + i * 3.0
        h = 7.5 if not broken else (7.5 if i in (0, 6) else rng.uniform(2.5, 6.0))
        box(acc, "slate" if i % 2 else "slateD", (x, 0, h / 2), (3.02, 2.0, h))
        if not broken or i in (0, 6):
            box(acc, "slateL", (x, 0, h + 0.2), (3.05, 2.4, 0.4))
            box(acc, "slate", (x - 0.7, 0, h + 0.9), (1.2, 2.2, 1.1))
        if i % 2 and h > 5:
            box(acc, "winV", (x, -1.03, h * 0.58), (0.5, 0.1, 1.6))
    for sx in (-1, 1):
        box(acc, "slateL", (sx * 10.2, 0, 4.4), (2.0, 2.8, 8.8), taper=0.85)
        crystal(acc, sx * 10.2, 0, 8.8, 2.2, 0.7, "roofV")
    if broken:
        for k in range(9):
            box(acc, rng.choice(("slate", "slateD", "slateL")), (rng.uniform(-6, 6), -rng.uniform(1.4, 3.0), 0.4),
                (rng.uniform(0.7, 1.6), rng.uniform(0.6, 1.2), rng.uniform(0.5, 0.9)), rotz=rng.uniform(0, 3))


# ---------------------------------------------------------------- nature
def p_tree(acc, rng, k, ramp):
    ember_tree(acc, rng, 0, 0, k, ramp)


def p_struck(acc, rng):
    dead_tree(acc, rng, 0, 0, 4.8)
    vein(acc, [(0.1, -0.4, 0.2), (-0.12, -0.34, 1.3), (0.14, -0.3, 2.2), (0.0, -0.24, 3.0)], 0.06, "arc")
    shards(acc, rng, 0.8, -0.3, 0.35, 5, ("arc", "arcCore"))


def p_bush(acc, rng, s, ramp):
    t = Acc("b")
    bush(t, rng, r=0.9, leaves=150)
    place(acc, t, 0, 0, s, 0.0, {"leafSun": ramp[4], "leafLight": ramp[3], "leaf": ramp[2], "leafDark": ramp[1], "leafDeep": ramp[0]})


def p_rock(acc, rng, s):
    t = Acc("r")
    lush_rock(t, rng, 0.8, moss=0.4)
    keep(t, ("stone", "moss"))
    place(acc, t, 0, 0, s, 0.0, ROCKS_S)


def p_grass(acc, rng):
    t = Acc("g")
    grass(t, rng, n=46, rad=0.7)
    place(acc, t, 0, 0, 1.1, 0.0, {"leafLight": "indLight", "leaf": "grassX", "leafDark": "tealDark"})


def p_flowers(acc, rng):
    small_flowers(acc, rng, ("violet", "arc", "boltCore"), 16, 0.75)


def p_reeds(acc, rng):
    """tall rain reeds with copper-brown heads, for the pool edges"""
    for k in range(26):
        a, d = rng.uniform(0, math.tau), rng.uniform(0, 0.8)
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((math.cos(a) * d * 0.4, math.sin(a) * d * 0.4, rng.uniform(0.9, 1.9)))
        tube(acc, "tealDark" if k % 2 else "grassX", [base, base.lerp(top, 0.6) + Vector((0.03, 0, 0.05)), top], [0.035, 0.025, 0.01], sides=4)
        if k % 3 == 0:
            tube(acc, "copper", [top - Vector((0, 0, 0.32)), top], [0.075, 0.06], sides=6)


def p_bell(acc, rng):
    """the keep's great bell, fallen with its frame"""
    def bell_part(col, prof, tilt, at):
        bm = lathe(acc, col, prof, segs=12)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, "Y"), verts=bm.verts)
        acc.add(col, bm)

    at, tilt = Vector((0, 0, 0.75)), math.radians(28)
    bell_part("copper", [(2.0, -0.7), (1.75, -0.2), (1.3, 0.7), (1.15, 1.7), (0.8, 2.3), (0.0, 2.45)], tilt, at)
    bell_part("copperL", [(2.12, -0.72), (2.1, -0.45), (1.8, -0.35)], tilt, at)
    bell_part("verd", [(1.36, 0.8), (1.34, 1.05), (1.2, 1.1)], tilt, at)
    bell_part("slateD", [(0.5, 2.4), (0.45, 2.9), (0.0, 2.95)], tilt, at)
    for sx, h in ((-1, 3.6), (1, 1.8)):
        box(acc, "slate", (sx * 3.0, 0, h / 2), (0.9, 1.1, h), taper=0.85)
    beam(acc, "woodSD", (-3.0, 0, 3.5), (1.9, -0.5, 0.35), 0.24, 7)
    for k in range(6):
        box(acc, rng.choice(("slate", "slateL", "slateD")), (rng.uniform(-3, 3), rng.uniform(-2.2, -1.4), 0.22),
            (rng.uniform(0.5, 1.0), 0.6, 0.44), rotz=rng.uniform(0, 3))


def p_armillary(acc, rng):
    """a broken star globe on its pedestal - the old storm watchers' instrument"""
    spun_at(acc, "slateD", 0, 0, [(1.7, 0), (1.5, 0.5), (0.0, 0.5)], segs=10)
    spun_at(acc, "slateL", 0, 0, [(0.7, 0.5), (0.5, 1.7), (0.9, 2.0), (0.0, 2.0)], segs=10)
    c = Vector((0, 0, 3.55))
    torus(acc, "copperL", c, 1.55, 0.13, 0.0, 0.0, 30)
    torus(acc, "copper", c, 1.55, 0.11, math.radians(90), 0.0, 30)
    torus(acc, "verd", c, 1.3, 0.1, math.radians(35), math.radians(40), 26)
    glow_orb(acc, "arc", c, 0.32)
    beam(acc, "copper", (-1.3, 0, 2.2), (1.3, 0, 4.9), 0.07)
    torus(acc, "copper", (2.2, -0.9, 0.35), 1.1, 0.1, math.radians(72), 0.5, 22)  # the ring that fell off


def p_monolith(acc, rng):
    rune_stone(acc, 0, 0, 4.4, 1.7, 0.0)
    for x, y, h, yaw in ((-1.9, 0.3, 1.5, 0.35), (1.85, -0.1, 1.1, -0.4)):
        rune_stone(acc, x, y, h, 0.85, yaw)
    spun_at(acc, "slateD", 0, 0, [(3.0, 0), (2.8, 0.14), (0.0, 0.14)], segs=12)


def p_log(acc, rng):
    t = Acc("l")
    log_prop(t, rng, L=2.6, r=0.32, moss=0.5, extras=False)
    place(acc, t, 0, 0, 1.0, 0.0, {"bark": "woodSD", "moss": "teal", "mossDark": "tealDark", "mossLight": "tealLight"})


# ---------------------------------------------------------------- ruins
def p_tower(acc, rng, broken):
    tower(acc, rng, 0, 0, 12 if broken else 15, 4.6, broken)
    for k in range(6):
        a = k * 1.1
        box(acc, "slateD", (math.cos(a) * 3.4, math.sin(a) * 3.4, 0.3), (rng.uniform(0.7, 1.4), 0.7, 0.6), rotz=a)


def p_arch(acc, rng, w, h, t):
    pointed_arch(acc, 0, 0, w, h, t, "slate", "slateL")
    box(acc, "slateD", (-w / 2, 0, 0.3), (t * 1.5, t * 1.5, 0.6))
    box(acc, "slateD", (w / 2, 0, 0.3), (t * 1.5, t * 1.5, 0.6))
    glow_orb(acc, "violet", Vector((0, 0, h + w * 0.38)), t * 0.24)
    beam(acc, "copper", (0, 0, h + w * 0.55), (0, 0, h + w * 0.38 + t * 0.2), t * 0.06)


def p_wall(acc, rng, broken):
    for i in range(4):
        x = -4.5 + i * 3.0
        h = 5.5 if not broken else rng.uniform(1.4, 4.6)
        box(acc, "slate" if i % 2 else "slateD", (x, 0, h / 2), (3.02, 1.2, h))
        if not broken:
            box(acc, "slateL", (x, 0, h + 0.18), (3.05, 1.5, 0.36))
    if not broken:
        for x in (-1.5, 3.0):
            box(acc, "slateL", (x, -0.64, 2.8), (1.5, 0.14, 2.6))
            box(acc, "winV", (x, -0.7, 2.7), (1.0, 0.08, 2.2))
            beam(acc, "slateD", (x, -0.76, 1.6), (x, -0.76, 3.8), 0.07, 4)
    else:
        for k in range(8):
            box(acc, rng.choice(("slate", "slateL")), (rng.uniform(-6, 6), -rng.uniform(0.9, 2.2), 0.3),
                (rng.uniform(0.6, 1.3), 0.7, rng.uniform(0.4, 0.7)), rotz=rng.uniform(0, 3))


def p_columns_broken(acc, rng):
    for x, y, h in ((-2.0, 0, 4.6), (0.3, 0.8, 2.6), (2.2, -0.3, 1.4)):
        box(acc, "slateD", (x, y, 0.2), (1.7, 1.7, 0.4))
        spun_at(acc, "slateL", x, y, [(0.62, 0.4), (0.55, h), (0.0, h)], segs=9)
        spun_at(acc, "copper", x, y, [(0.66, 0.4), (0.66, 0.66), (0.56, 0.66)], segs=9)
        spun_at(acc, "slate", x + 0.12, y, [(0.5, h), (0.0, h + 0.55)], segs=5)


def p_fallen(acc, rng):
    for i in range(3):
        x = -2.6 + i * 2.4
        tube(acc, "slateL", [Vector((x, i * 0.2, 0.55)), Vector((x + 2.0, i * 0.2 + 0.25, 0.55))], [0.58, 0.55], sides=9)
        tube(acc, "copper", [Vector((x + 0.1, i * 0.2 + 0.01, 0.55)), Vector((x + 0.35, i * 0.2 + 0.045, 0.55))], [0.62, 0.62], sides=9)
    box(acc, "slate", (4.6, 0.7, 0.35), (1.5, 1.5, 0.7), rotz=0.4)


def p_rubble(acc, rng):
    for k in range(16):
        a, d = rng.uniform(0, math.tau), rng.uniform(0, 1.7)
        s = rng.uniform(0.4, 1.0) * (1.2 - d / 3)
        box(acc, rng.choice(("slate", "slateD", "slateL")), (math.cos(a) * d, math.sin(a) * d, s * 0.35), (s, s * 0.85, s * 0.7),
            rotz=rng.uniform(0, 3), taper=0.8)
    shards(acc, rng, 1.2, -1.0, 0.3, 4)


def p_banner(acc, rng):
    for sx in (-1, 1):
        beam(acc, "slateL", (sx * 1.2, 0, 0), (sx * 1.2, 0, 4.6), 0.14, 7)
        glow_orb(acc, "goldY", Vector((sx * 1.2, 0, 4.72)), 0.18)
        crystal(acc, sx * 1.2, 0, 4.85, 0.45, 0.07, "copper")
    beam(acc, "copper", (-1.25, 0, 4.3), (1.25, 0, 4.3), 0.08)
    for k, (z, w) in enumerate(((3.4, 1.9), (2.0, 1.7))):
        box(acc, "bannerX", (0.04 * k, -0.04, z), (w, 0.07, 1.5))
    box(acc, "bannerX", (-0.4, -0.04, 1.0), (0.7, 0.07, 0.7), taper=0.2)
    box(acc, "goldY", (0, -0.12, 3.2), (0.55, 0.06, 0.55), roty=math.pi / 4)


def p_fountain(acc, rng):
    spun_at(acc, "slate", 0, 0, [(3.0, 0), (3.2, 0.9), (2.7, 1.0), (2.5, 0.5), (0.0, 0.5)], segs=10)
    spun_at(acc, "water", 0, 0, [(2.55, 0.72), (0.0, 0.73)], segs=10)
    spun_at(acc, "slateL", 0, 0, [(0.7, 0.5), (0.45, 2.4), (1.3, 2.7), (1.1, 2.9), (0.0, 2.8)], segs=9)
    beam(acc, "copper", (0, 0, 2.8), (0, 0, 4.0), 0.1)
    glow_orb(acc, "arc", Vector((0, 0, 4.2)), 0.34)
    for k in range(4):
        box(acc, "slateD", (rng.uniform(2.8, 3.8), rng.uniform(-2.5, 0), 0.25), (0.8, 0.6, 0.5), rotz=rng.uniform(0, 3))


def p_keep_gate(acc, rng):
    """landmark: the way into the Broken Keep (walk through)"""
    pointed_arch(acc, 0, 0, 7.0, 6.5, 1.8, "slate", "slateL")
    for sx in (-1, 1):
        tower(acc, rng, sx * 7.0, 0, 14, 4.8)
        box(acc, "bannerX", (sx * 7.0, -2.45, 7.0), (1.9, 0.1, 5.4))
        box(acc, "goldY", (sx * 7.0, -2.54, 8.0), (0.7, 0.08, 0.7), roty=math.pi / 4)
        torus(acc, "copperL", (sx * 7.0, 0, 11.0), 3.5, 0.22, math.pi / 2, 0, 18)
    torus(acc, "copperL", (0, 0, 13.0), 2.2, 0.26, 0.0, 0.0, 24)
    beam(acc, "copper", (0, 0, 10.2), (0, 0, 11.0), 0.2)
    glow_orb(acc, "arc", Vector((0, 0, 13.0)), 0.9)


# ---------------------------------------------------------------- engine
def p_core(acc, rng):
    spun_at(acc, "slateD", 0, 0, [(8.6, 0), (8.0, 1.8), (6.4, 2.1), (0.0, 2.1)], segs=14)
    spun_at(acc, "slate", 0, 0, [(5.2, 2.1), (4.6, 3.8), (0.0, 3.8)], segs=14)
    tube(acc, "copper", [Vector((0, 0, 3.6)), Vector((0, 0, 9.0))], [1.0, 0.55], sides=8)
    glow_orb(acc, "arc", Vector((0, 0, 10.8)), 1.7)
    glow_orb(acc, "arcCore", Vector((0, -1.55, 10.8)), 0.75)
    torus(acc, "copperL", (0, 0, 10.8), 6.2, 0.42, 0.0, 0.0, 40)
    torus(acc, "verd", (0, 0, 10.8), 4.7, 0.3, math.radians(55), math.radians(25), 34)
    torus(acc, "copper", (0, 0, 10.8), 3.4, 0.24, math.radians(-40), math.radians(-30), 28)
    for k in range(16):
        a = k * math.tau / 16
        box(acc, "copper", (math.cos(a) * 6.75, 0, 10.8 + math.sin(a) * 6.75), (0.7, 0.7, 0.7), roty=-a)
    for sx in (-1, 1):
        rod(acc, rng, sx * 7.0, -2.0, 6.5, 0.7)


def p_rod(acc, rng, h):
    rod(acc, rng, 0, 0, h, 0.75)


def p_rod_pair(acc, rng):
    for sx in (-1, 1):
        rod(acc, rng, sx * 2.4, 0, 5.2, 0.65)
    tube(acc, "arc", [Vector((-2.4, 0, 5.5)), Vector((-1.2, 0, 4.6)), Vector((-0.2, 0, 5.9)), Vector((0.9, 0, 5.0)), Vector((2.4, 0, 5.5))],
         [0.11] * 5, sides=4)


def p_pipe(acc, rng):
    beam(acc, "verdD", (-3.2, 0, 0.85), (3.2, 0, 0.85), 0.7, 9)
    for x in (-3.1, -1.0, 1.0, 3.1):
        beam(acc, "copper", (x - 0.14, 0, 0.85), (x + 0.14, 0, 0.85), 0.86, 9)
    for x in (-2.0, 2.0):
        box(acc, "slateD", (x, 0, 0.18), (0.7, 1.5, 0.36))
    vein(acc, [(-0.5, -0.72, 0.9), (0.0, -0.74, 1.05), (0.5, -0.72, 0.85)], 0.07, "arc")


def p_pipe_broken(acc, rng):
    beam(acc, "verdD", (-2.6, 0, 0.85), (0.2, 0, 0.85), 0.7, 9)
    beam(acc, "verdD", (1.4, 0.3, 0.3), (3.4, 1.0, 1.5), 0.7, 9)
    for x in (-2.5, 0.1):
        beam(acc, "copper", (x - 0.14, 0, 0.85), (x + 0.14, 0, 0.85), 0.86, 9)
    shards(acc, rng, 0.8, -0.2, 0.4, 5, ("arc", "arcCore"))
    box(acc, "slateD", (-1.6, 0, 0.18), (0.7, 1.5, 0.36))


def p_gear(acc, rng, s):
    torus(acc, "copper", (0, 0, 0.6 * s), 4.0 * s, 0.7 * s, math.radians(12), 0.0, 22)
    torus(acc, "verdD", (0, 0, 0.6 * s), 1.4 * s, 0.4 * s, math.radians(12), 0.0, 14)
    m = Matrix.Rotation(math.radians(12), 3, "X")
    for k in range(12):
        a = k * math.tau / 12
        d = Vector((math.cos(a), 0, math.sin(a)))
        if d.z > -0.15:
            q = Vector((0, 0, 0.6 * s)) + m @ (d * 4.9 * s)
            box(acc, "copperL", tuple(q), (1.05 * s, 1.25 * s, 1.05 * s), roty=-a)
        if k % 3 == 0 and d.z > -0.15:
            beam(acc, "copper", tuple(Vector((0, 0, 0.6 * s)) + m @ (d * 1.4 * s)), tuple(Vector((0, 0, 0.6 * s)) + m @ (d * 4.0 * s)), 0.28 * s)
    box(acc, "slateD", (0, 0, 0.2), (5.0 * s, 1.8 * s, 0.4))


def p_coil(acc, rng):
    spun_at(acc, "slate", 0, 0, [(2.2, 0), (1.9, 0.9), (0.0, 0.9)], segs=10)
    beam(acc, "slateD", (0, 0, 0.9), (0, 0, 3.8), 0.5, 8)
    for k in range(7):
        torus(acc, "copperL" if k % 2 else "copper", (0, 0, 1.2 + k * 0.38), 0.9, 0.16, math.pi / 2, 0, 14)
    spun_at(acc, "verd", 0, 0, [(0.0, 3.8), (1.5, 4.1), (1.2, 4.6), (0.0, 4.8)], segs=12)
    glow_orb(acc, "arc", Vector((0, 0, 5.3)), 0.5)
    for sx in (-1, 1):
        vein(acc, [(sx * 0.4, 0, 5.4), (sx * 1.5, -0.2, 4.9), (sx * 1.35, -0.3, 4.3)], 0.07, "arc")


def p_lantern(acc, rng):
    """night light of the roads"""
    box(acc, "slateD", (0, 0, 0.2), (0.9, 0.9, 0.4))
    beam(acc, "copper", (0, 0, 0.3), (0, 0, 2.8), 0.12, 7)
    for z in (2.8, 3.7):
        box(acc, "verd", (0, 0, z), (0.72, 0.72, 0.12))
    box(acc, "arc", (0, 0, 3.25), (0.42, 0.42, 0.7))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "copper", (sx * 0.28, sy * 0.28, 3.25), (0.08, 0.08, 0.86))
    crystal(acc, 0, 0, 3.75, 0.55, 0.3, "verdD")


def p_pool(acc, rng, r):
    spun_at(acc, "water", 0, 0, [(r, 0.0), (r, 0.05), (0.0, 0.05)], segs=14)
    n = int(r * 5) + 6
    for k in range(n):
        a = k * math.tau / n
        s = rng.uniform(0.45, 0.95)
        box(acc, rng.choice(("slate", "slateD", "slateL")), (math.cos(a) * r * 1.04, math.sin(a) * r * 1.04, s * 0.16),
            (s, s * 0.8, s * 0.45), rotz=a + rng.uniform(-0.4, 0.4), taper=0.75)
    shards(acc, rng, -r * 0.9, r * 0.5, 0.35, 4)


def p_bridge(acc, rng):
    for i in range(10):
        y = -4.5 + i * 1.0
        z = 0.55 * math.sin((i + 0.5) / 10 * math.pi)
        box(acc, "slateL" if i % 2 else "slate", (0, y, z * 0.5 + 0.12), (4.6, 1.02, 0.24 + z))
        for sx in (-1, 1):
            box(acc, "slateD", (sx * 2.45, y, z + 0.62), (0.42, 1.02, 0.5))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "slate", (sx * 2.45, sy * 4.9, 0.9), (0.7, 0.7, 1.8))
            glow_orb(acc, "arc", Vector((sx * 2.45, sy * 4.9, 2.1)), 0.26)


# ---------------------------------------------------------------- camp: storm watchers (safe spot: campfire, warp, quests)
def storm_tent(acc, x, y, yaw, cloth="tentS"):
    """hexagonal watcher tent: banded cloth, copper ribs, a little grounded lightning rod on top"""
    def P(a, r, z):
        return Vector((x + math.cos(a + yaw) * r, y + math.sin(a + yaw) * r, z))

    for k in range(6):
        a0, a1 = k * math.tau / 6 - math.pi / 2 - math.pi / 6, (k + 1) * math.tau / 6 - math.pi / 2 - math.pi / 6
        col = cloth if k % 2 else "tentSd"
        quad(acc, col, [P(a0, 1.9, 0), P(a1, 1.9, 0), P(a1, 1.75, 1.5), P(a0, 1.75, 1.5)])
        quad(acc, col, [P(a0, 2.1, 1.45), P(a1, 2.1, 1.45), P(a1, 0.12, 3.2), P(a0, 0.12, 3.2)])
        beam(acc, "copper", P(a0, 2.12, 1.45), P(a0, 0.12, 3.24), 0.055, 5)
        beam(acc, "copper", P(a0, 1.78, 0), P(a0, 1.78, 1.5), 0.07, 5)
        beam(acc, "goldY", P(a0, 2.12, 1.45), P(a1, 2.12, 1.45), 0.06, 5)
    front = -math.pi / 2 + yaw
    c = Vector((x + math.cos(front) * 1.66, y + math.sin(front) * 1.66, 0.7))
    box(acc, "woodSD", tuple(c), (1.0, 0.12, 1.4), rotz=yaw, taper=0.7)
    box(acc, "warm", (c.x + math.cos(front) * 0.07, c.y + math.sin(front) * 0.07, 0.32), (0.5, 0.05, 0.5), rotz=yaw, taper=0.3)
    beam(acc, "copper", (x, y, 3.1), (x, y, 4.3), 0.05)
    torus(acc, "copperL", (x, y, 3.8), 0.22, 0.04, math.pi / 2, 0, 10)
    glow_orb(acc, "arc", Vector((x, y, 4.4)), 0.14)


def observatory(acc, x, y):
    """the watch-master's dome with a brass telescope"""
    spun_at(acc, "slate", x, y, [(1.9, 0.0), (1.8, 1.8), (0.0, 1.8)], segs=10)
    spun_at(acc, "copper", x, y, [(1.95, 1.7), (1.95, 1.9), (1.7, 1.9)], segs=10)
    spun_at(acc, "verd", x, y, [(1.75, 1.9), (1.5, 2.7), (0.9, 3.25), (0.0, 3.45)], segs=12)
    box(acc, "woodSD", (x, y - 1.84, 0.75), (1.0, 0.14, 1.5))
    box(acc, "warm", (x, y - 1.92, 0.4), (0.55, 0.05, 0.6), taper=0.4)
    for sx in (-1, 1):
        box(acc, "lanternW", (x + sx * 0.85, y - 1.82, 1.25), (0.26, 0.16, 0.34))
    tube(acc, "copperL", [Vector((x + 0.3, y - 0.2, 2.9)), Vector((x + 1.35, y - 1.35, 4.2))], [0.28, 0.2], sides=9)
    tube(acc, "goldY", [Vector((x + 1.28, y - 1.28, 4.11)), Vector((x + 1.45, y - 1.46, 4.32))], [0.25, 0.25], sides=9)
    beam(acc, "copper", (x, y, 3.4), (x, y, 4.6), 0.06)
    box(acc, "goldY", (x, y, 4.4), (1.0, 0.05, 0.07))
    box(acc, "tentT", (x + 0.55, y, 4.4), (0.3, 0.04, 0.34), taper=0.1, roty=math.pi / 2)


def camp_props(acc, rng):
    # research table with charts and a small orrery
    box(acc, "woodS", (4.7, -1.6, 0.82), (2.0, 1.0, 0.12))
    for sx in (-1, 1):
        box(acc, "woodSD", (4.7 + sx * 0.85, -1.6, 0.4), (0.14, 0.9, 0.8))
    box(acc, "paper", (4.4, -1.65, 0.89), (0.7, 0.55, 0.02), rotz=0.2)
    box(acc, "paper", (5.0, -1.45, 0.9), (0.5, 0.4, 0.02), rotz=-0.4)
    beam(acc, "copper", (5.35, -1.7, 0.88), (5.35, -1.7, 1.25), 0.04)
    glow_orb(acc, "arc", Vector((5.35, -1.7, 1.4)), 0.12)
    torus(acc, "goldY", (5.35, -1.7, 1.4), 0.26, 0.025, math.radians(55), 0.3, 14)
    # coil lamp that charges at the camp edge
    for x, y in ((-4.4, 4.6), (4.2, 4.9)):
        beam(acc, "copper", (x, y, 0), (x, y, 2.2), 0.1)
        for k in range(4):
            torus(acc, "copperL", (x, y, 0.9 + k * 0.26), 0.26, 0.05, math.pi / 2, 0, 10)
        glow_orb(acc, "lanternW", Vector((x, y, 2.45)), 0.26)
    # crates, barrels, rain barrel
    for x, y, q, z in ((-4.6, -2.4, 0.9, 0), (-5.4, -1.7, 0.7, 0), (-4.6, -2.4, 0.6, 0.9)):
        box(acc, "woodS", (x, y, z + q / 2), (q, q, q))
        box(acc, "woodSD", (x, y, z + q - 0.06), (q + 0.05, q + 0.05, 0.1))
    for x, y, full in ((-3.6, -3.2, True), (3.4, 3.4, False)):
        spun_at(acc, "woodS", x, y, [(0.4, 0), (0.5, 0.5), (0.4, 1.0), (0.0, 1.0)], segs=10)
        for z in (0.2, 0.8):
            spun_at(acc, "copper", x, y, [(0.49, z), (0.49, z + 0.09), (0.42, z + 0.09)], segs=10)
        if full:
            spun_at(acc, "water", x, y, [(0.36, 1.01), (0.0, 1.02)], segs=10)
    # cooking pot
    for a in (0.3, 2.4, 4.5):
        beam(acc, "woodSD", (2.2 + math.cos(a) * 0.6, 2.3 + math.sin(a) * 0.6, 0), (2.2, 2.3, 1.4), 0.05)
    spun_at(acc, "slateD", 2.2, 2.3, [(0.2, 0.45), (0.42, 0.65), (0.36, 0.95), (0.0, 0.9)], segs=10)
    flame(acc, rng, 2.2, 2.3, 0.05, 0.35)
    # bedrolls, woodpile
    for x, y, a, col in ((-2.9, 3.4, 0.5, "tentT"), (-1.9, 4.1, 0.2, "tentS")):
        box(acc, col, (x, y, 0.1), (0.8, 1.7, 0.2), rotz=a)
        box(acc, "paper", (x - math.sin(a) * 0.65, y + math.cos(a) * 0.65, 0.26), (0.6, 0.32, 0.14), rotz=a)
    for i, (dx, z) in enumerate(((0, 0.16), (0.34, 0.16), (0.68, 0.16), (0.17, 0.44), (0.51, 0.44), (0.34, 0.72))):
        beam(acc, "woodS" if i % 2 else "woodSD", (-5.9 + dx, 1.4 - 2.0, z), (-5.9 + dx, 1.4 - 0.9, z), 0.16, 7)


def p_camp(acc, rng):
    acc.add("pathX", lathe(acc, "pathX", [(0.0, 0.03), (11.0, 0.03), (11.4, 0.0), (0.0, 0.0)], segs=28))
    for k in range(18):
        a = k * math.tau / 18
        box(acc, "slateD" if k % 2 else "slateL", (math.cos(a) * 1.75, math.sin(a) * 1.75, 0.07), (0.56, 0.5, 0.14), rotz=a)
    for k in range(10):
        a = k * math.tau / 10
        box(acc, "slate", (math.cos(a) * 1.25, math.sin(a) * 1.25, 0.2), (0.55, 0.42, 0.42), rotz=a)
    for k in range(5):
        a = k * math.tau / 5
        beam(acc, "woodSD", (math.cos(a) * 0.9, math.sin(a) * 0.9, 0.1), (0, 0, 1.25), 0.14)
    flame(acc, rng, 0, 0, 0.2, 1.1)
    for a in (-0.5, 0.75, 2.4, 3.65):
        c = Vector((math.cos(a) * 2.7, math.sin(a) * 2.7, 0.32))
        d = Vector((-math.sin(a), math.cos(a), 0))
        tube(acc, "woodS", [c - d * 0.9, c + d * 0.9], [0.32, 0.32], sides=8)
        for k in (-0.55, 0.55):
            tube(acc, "copper", [c + d * (k - 0.05), c + d * (k + 0.05)], [0.34, 0.34], sides=8)
    storm_tent(acc, -6.2, 1.8, math.radians(65))
    observatory(acc, 0.3, 6.8)
    storm_tent(acc, 6.4, 2.0, math.radians(-65), "tentT")
    camp_props(acc, rng)


def p_packspot(acc, rng):
    acc.add("patch", lathe(acc, "patch", [(0.0, 0.04), (4.9, 0.04), (5.1, 0.0), (0.0, 0.0)], segs=24))
    for x, y, col in ((-1.8, -1.2, "melee"), (1.8, -1.2, "melee"), (0.0, 2.2, "ranged")):
        box(acc, col, (x, y, 0.8), (1.0, 0.8, 1.2))
        box(acc, col, (x, y, 1.7), (0.7, 0.7, 0.6))
    for k in range(5):
        a = k * 1.3
        t = Acc("pr")
        lush_rock(t, rng, 0.5, moss=0.4)
        keep(t, ("stone", "moss"))
        place(acc, t, math.cos(a) * 5.0, math.sin(a) * 5.0, rng.uniform(0.5, 0.9), a, ROCKS_S)


GROUPS = {
    "1_Boundary": [("CragsS", lambda a, r: p_crags(a, r, 12, 4.5), 16, 11), ("CragsM", lambda a, r: p_crags(a, r, 18, 6), 21, 14),
                   ("CragsL", lambda a, r: p_crags(a, r, 26, 8), 28, 18), ("Rampart", lambda a, r: p_rampart(a, r, False), 23, 5),
                   ("RampartBroken", lambda a, r: p_rampart(a, r, True), 23, 8)],
    "2_Trees": [("IndigoTreeX1", lambda a, r: p_tree(a, r, 1, INDIGO), 6, 5), ("IndigoTreeX2", lambda a, r: p_tree(a, r, 2, INDIGO), 11, 8),
                ("TealTreeX1", lambda a, r: p_tree(a, r, 1, TEAL), 6, 5), ("TealTreeX2", lambda a, r: p_tree(a, r, 2, TEAL), 11, 8),
                ("LilacTreeX1", lambda a, r: p_tree(a, r, 1, LILACS), 6, 5), ("LilacTreeX2", lambda a, r: p_tree(a, r, 2, LILACS), 11, 8),
                ("StruckTree", p_struck, 5, 5)],
    "3_Ground": [("BushS", lambda a, r: p_bush(a, r, 1.2, INDIGO), 3, 3), ("BushL", lambda a, r: p_bush(a, r, 1.8, TEAL), 4, 4),
                 ("RockS", lambda a, r: p_rock(a, r, 0.7), 2.5, 3), ("RockL", lambda a, r: p_rock(a, r, 2.0), 4.5, 4),
                 ("Grass", p_grass, 2.5, 3), ("StormFlowers", p_flowers, 2.5, 3), ("RainReeds", p_reeds, 3, 3),
                 ("FallenBell", p_bell, 9, 6), ("StarGlobe", p_armillary, 6, 5),
                 ("RuneStones", lambda a, r: shards(a, r, 0, 0, 1.1), 4, 3), ("RuneMonolith", p_monolith, 7, 6),
                 ("MossLog", p_log, 4, 3)],
    "4_Ruins": [("KeepGate", p_keep_gate, 21, 8), ("RuinTower", lambda a, r: p_tower(a, r, False), 9, 9),
                ("RuinTowerBroken", lambda a, r: p_tower(a, r, True), 9, 9), ("GothicArch", lambda a, r: p_arch(a, r, 5.0, 5.0, 1.1), 8, 3),
                ("ArchSmall", lambda a, r: p_arch(a, r, 3.2, 3.2, 0.8), 6, 3), ("RuinWall", lambda a, r: p_wall(a, r, False), 14, 4),
                ("RuinWallBroken", lambda a, r: p_wall(a, r, True), 14, 6), ("BrokenColumns", p_columns_broken, 7, 4),
                ("FallenColumn", p_fallen, 11, 3), ("Rubble", p_rubble, 5, 5), ("StormBanner", p_banner, 5, 3),
                ("DryFountain", p_fountain, 9, 8)],
    "5_Engine": [("StormCore", p_core, 18, 18), ("LightningRodS", lambda a, r: p_rod(a, r, 4.5), 3, 3),
                 ("LightningRodL", lambda a, r: p_rod(a, r, 8.0), 4, 4), ("RodPair", p_rod_pair, 8, 3), ("ConduitPipe", p_pipe, 8, 3),
                 ("PipeBroken", p_pipe_broken, 8, 3), ("GiantGear", lambda a, r: p_gear(a, r, 1.0), 12, 4),
                 ("GearSmall", lambda a, r: p_gear(a, r, 0.45), 6, 2), ("CoilStation", p_coil, 5, 5), ("StormLantern", p_lantern, 3, 3),
                 ("RainPool", lambda a, r: p_pool(a, r, 2.6), 7, 6), ("StoneBridge", p_bridge, 8, 12)],
    "6_Camp": [("Camp", p_camp, 25, 24), ("MonsterPack", p_packspot, 12, 12)],
}
ROWS = {"1_Boundary": 5, "2_Trees": 7, "3_Ground": 6, "4_Ruins": 6, "5_Engine": 6, "6_Camp": 2}
COLUMNS = [("6_Camp", "3_Ground", "2_Trees", "1_Boundary"), ("4_Ruins", "5_Engine")]

OUT = os.path.join(REPO, "Assets", "Blender", "Floor6Storm")
# the same sheet builder / renderer as the Floor 5 kit, under this floor's names, ground and sky
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "cinder_kit.py"), encoding="utf-8").read().replace("\r\n", "\n")
_src = _src[_src.index("def hash_name(name):"):_src.index("KIT_SCENE, KIT_CAM, KIT_LAYOUT = build_all()")]
for _a, _b in (("CinderKit", "StormKit"), ("CK_", "SK_"), ('"6A5658"', '"4A5272"'), ('"D08266"', '"545C92"'),
               ("(1.0, 0.86, 0.72)", "(0.86, 0.88, 1.0)"), ('"FFF1DC"', '"F4F0FF"')):
    _src = _src.replace(_a, _b)
exec(_src, _ns)


def add_floor_camp_pieces():
    """the SAME warp waystone, quest board, palisade, torches and banners as the other floor camps (camp_v2.py)"""
    g = {"CAMP_KIT_ONLY": True, "__name__": "stormcamp"}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), g)
    random.seed(17)
    coll = bpy.data.collections["SK_Camp"]
    at = next(o for o in coll.objects if o.type == "MESH").location.copy()
    g["coll"] = coll
    k = g["Kit"]("SCamp")
    k.colliders, k.anchors = [], {}
    g["waystone"](k, -5.6, -3.4)
    g["quest_board"](k, 3.4, -6.4, -15)
    g["palisade"](k)
    half, r = g["GATE_HALF"], g["R_FENCE"]
    for sy in (-1, 1):
        for sx in (-1, 1):
            g["torch"](k, sx * (half + 0.75), sy * (r - 0.7))
    for sx in (-1, 1):
        g["banner_pole"](k, sx * (half + 1.6), -r - 0.6, 0 if sx > 0 else 180)
    for ob in k.finish():
        ob.location = at


KIT_SCENE, KIT_CAM, KIT_LAYOUT = build_all()
add_floor_camp_pieces()
for _g in globals().get("KIT_RENDER", list(GROUPS)):
    render_group(KIT_SCENE, KIT_CAM, KIT_LAYOUT, _g, elev={"6_Camp": 42, "4_Ruins": 48, "5_Engine": 45}.get(_g, 30))
for _c in KIT_SCENE.collection.children:
    _c.hide_render = False
