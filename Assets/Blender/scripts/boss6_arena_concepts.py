"""
Aetherspire Online - Floor 6 boss arena CONCEPTS (user 2026-12-07). Boss-arena standard: 210 x 210 studs, open fight
square half-side 25.5 m with nothing to bump into, every prop in the border band, gates 7.7 m in the middle of S and N,
BOTH ENDS IDENTICAL, walls tall enough that the arena cannot be seen from outside, bright floor ring at r60 studs.
Units metres (x 2.85 = studs). No statues, no trees, no skulls.
  A  Thunder Cathedral : a roofless gothic nave - violet lancet windows, buttresses, great rose window over each gate
  B  Heart of the Engine : OPEN platform of the machine - great gears standing round the rim, coil towers, storm core gates
  C  Lightning Court   : OPEN sky court - lightning rods with arcs, rain channels, storm crags, observatory gates
(user 2026-12-07: not every arena needs walls - only A is walled now)
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss6_arena_concepts.py", encoding="utf-8").read(), {})
Scene "Boss6Arena", renders Assets/Blender/Boss6Arena/Concept_<A|B|C>[_in].png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B6_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss6_concepts.py"), encoding="utf-8").read(), _ns)
_a5 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss5_arena_concepts.py"), encoding="utf-8").read().replace("\r\n", "\n")
exec(_a5[_a5.index("def pos(side"):_a5.index("def banner(acc")], _ns)       # pos, sbox, ring_flat
OUT6A = os.path.join(REPO, "Assets", "Blender", "Boss6Arena")
os.makedirs(OUT6A, exist_ok=True)

H, INNER, GHW = 36.85, 25.5, 3.85
OFFS = {"A": -92.0, "B": 0.0, "C": 92.0, "D": 184.0}
YAW = {"N": 0.0, "S": math.pi, "E": -math.pi / 2, "W": math.pi / 2}
ST = 1 / 2.85
WALL = 19.0
PAL.update({"flr": hexc("4A4F70"), "flrD": hexc("353958"), "flrL": hexc("6C729A"), "inlay": hexc("9AA0C8")})


def merlons(acc, side, d, u0, u1, z=WALL, col="slate"):
    n = max(1, int((u1 - u0) / 2.65))
    for k in range(n):
        sbox(acc, col, side, u0 + (k + 0.5) * (u1 - u0) / n, d, z + 1.2, (1.4, 1.8, 1.3))


def lancet(acc, side, u, d, z, w, h):
    sbox(acc, "slateD", side, u, d, z + h / 2, (w + 0.7, 0.2, h + 0.5))
    sbox(acc, "violet", side, u, d - 0.14, z + h / 2, (w, 0.1, h))
    sbox(acc, "winV", side, u, d - 0.2, z + h * 0.36, (w * 0.55, 0.06, h * 0.6))
    for s in (-1, 1):
        plate(acc, "violet", [pos(side, u + s * w / 2, d - 0.24, z + h), pos(side, u, d - 0.24, z + h + w * 0.8),
                              pos(side, u + s * 0.02, d - 0.24, z + h)], 0.1)
        limb(acc, "slateL", [pos(side, u + s * (w / 2 + 0.3), d - 0.28, z + h - 0.1), pos(side, u, d - 0.28, z + h + w * 0.95)],
             [0.24, 0.24], 5)
    sbox(acc, "slateD", side, u, d - 0.3, z + h / 2, (0.18, 0.1, h))
    sbox(acc, "slateD", side, u, d - 0.3, z + h * 0.62, (w, 0.1, 0.18))


def wall_banner(acc, side, u, d, top):
    sbox(acc, "copper", side, u, d, top, (3.0, 0.2, 0.22))
    sbox(acc, "bannerX", side, u, d - 0.08, top - 3.6, (2.6, 0.1, 7.0))
    sbox(acc, "bannerX", side, u, d - 0.1, top - 7.6, (1.3, 0.08, 1.2), taper=0.2)
    sbox(acc, "goldY", side, u, d - 0.18, top - 2.8, (1.0, 0.1, 1.0), roty=math.pi / 4)


def gear_flat(acc, side, u, d, z, r, col="copper"):
    """a great gear standing against a wall"""
    c = pos(side, u, d, z)
    m = Matrix.Rotation(YAW[side], 3, "Z")

    def at(a, rad, dy=0.0):
        return c + m @ Vector((math.cos(a) * rad, dy, math.sin(a) * rad))

    for rad, t, cc in ((r, r * 0.12, col), (r * 0.36, r * 0.08, "verd")):
        pts = [at(i * math.tau / 28, rad) for i in range(29)]
        limb(acc, cc, pts, [t] * 29, 6)
    for k in range(12):
        a = k * math.tau / 12
        box(acc, "copperL", tuple(at(a, r * 1.17)), (r * 0.24, r * 0.2, r * 0.24), roty=-a, rotz=YAW[side])
        if k % 2 == 0:
            limb(acc, col, [at(a, r * 0.36), at(a, r)], [r * 0.07, r * 0.07], 5)
    rock(acc, "arc", at(0, 0.0, -r * 0.1), r * 0.17, seed=2)


def coil_tower(acc, rng, x, y, h, s):
    spun_at(acc, "slate", x, y, [(2.6 * s, 0), (2.2 * s, 2.0), (0.0, 2.0)], segs=10)
    box(acc, "slateD", (x, y, h / 2), (1.5 * s, 1.5 * s, h))
    n = int((h - 5) / 1.5)
    for k in range(n):
        torus(acc, "copperL" if k % 2 else "copper", (x, y, 3.4 + k * 1.5), 1.7 * s, 0.3 * s, math.pi / 2, 0, 14)
    spun_at(acc, "verd", x, y, [(0.0, h - 0.2), (2.4 * s, h + 0.5), (1.8 * s, h + 1.4), (0.0, h + 1.7)], segs=12)
    rock(acc, "arc", (x, y, h + 2.9), 1.1 * s, seed=3)


def big_rod(acc, rng, x, y, h):
    box(acc, "slate", (x, y, 1.2), (3.4, 3.4, 2.4), taper=0.8)
    limb(acc, "copper", [(x, y, 2.2), (x, y, h)], [0.7, 0.28], 8)
    for k in range(6):
        torus(acc, "copperL", (x, y, h * 0.42 + k * h * 0.08), 1.7 - k * 0.2, 0.2, math.pi / 2, 0, 14)
    rock(acc, "arc", (x, y, h + 0.7), 1.0, seed=4)
    rock(acc, "arcCore", (x, y - 0.7, h + 0.7), 0.45, seed=5)


def floor_std(acc, rng, style):
    """boss-floor standard: bright ring at r60 studs, theme pattern inside it"""
    export = globals().get("B6_EXPORT")
    if not export:
        ring_flat(acc, "arc", 59.4 * ST, 60.4 * ST, 0.09, 120)
        ring_flat(acc, "violet", 51.7 * ST, 52.3 * ST, 0.085, 72, 3)
        ring_flat(acc, "arc", 25.4 * ST, 26.4 * ST, 0.08, 64)
        ring_flat(acc, "flrL", 41.0 * ST, 41.5 * ST, 0.075, 72)
    if style == "A":                      # eight-point storm star
        for k in range(8):
            a = k * math.tau / 8
            d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            tip = 50 * ST if k % 2 == 0 else 40 * ST
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(q + Vector((0, 0, 0.07))) for q in (d * 28 * ST + n * 3.4 * ST, d * tip, d * 28 * ST - n * 3.4 * ST)])
            acc.add("violet" if k % 2 == 0 else "inlay", bm)
    elif style == "B":                    # gear teeth and conduit lines
        for k in range(16):
            a = k * math.tau / 16
            box(acc, "copper", (math.cos(a) * 44 * ST, math.sin(a) * 44 * ST, 0.04), (5 * ST, 4 * ST, 0.05), rotz=a)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            d = Vector((math.cos(a), math.sin(a), 0))
            box(acc, "copperL", tuple(d * 44 * ST + Vector((0, 0, 0.05))), (30 * ST, 2.0 * ST, 0.05), rotz=a)
            box(acc, "arc", tuple(d * 44 * ST + Vector((0, 0, 0.09))), (30 * ST, 0.5 * ST, 0.04), rotz=a)
    elif style == "C":                    # forked lightning burnt into the stone
        for k in range(6):
            a = k * math.tau / 6 + 0.3
            pts = [Vector((math.cos(a + rng.uniform(-0.14, 0.14)) * r, math.sin(a + rng.uniform(-0.14, 0.14)) * r, 0.07))
                   for r in (27 * ST, 35 * ST, 43 * ST, 51 * ST, 58 * ST)]
            limb(acc, "violet", pts, [0.17, 0.14, 0.1, 0.07, 0.01], 4)
    for k in range(46):
        a, r = rng.uniform(0, math.tau), rng.uniform(5, 24)
        x, y = math.cos(a) * r, math.sin(a) * r
        if max(abs(x), abs(y)) < INNER - 1.5:
            box(acc, rng.choice(("flrD", "flrD", "flrL")), (x, y, 0.005 + k * 0.0001),
                (rng.uniform(1.2, 2.6), rng.uniform(1.0, 2.0), 0.02), rotz=rng.uniform(0, 3.1))
    if style == "D" and not export:       # the cathedral star inside the engine's gear ring
        for k in range(8):
            a = k * math.tau / 8
            d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            tip = 50 * ST if k % 2 == 0 else 38 * ST
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(q + Vector((0, 0, 0.07))) for q in (d * 28 * ST + n * 3.4 * ST, d * tip, d * 28 * ST - n * 3.4 * ST)])
            acc.add("violet" if k % 2 == 0 else "inlay", bm)
        for k in range(24):
            a = k * math.tau / 24 + math.tau / 48
            box(acc, "copper", (math.cos(a) * 55.5 * ST, math.sin(a) * 55.5 * ST, 0.045), (4 * ST, 3.4 * ST, 0.05), rotz=a)
    r60 = 60.4 * ST
    for y0, y1 in ((-H, -r60), (r60, H)):  # runner from each gate to the range ring
        mid, ln = (y0 + y1) / 2, y1 - y0
        box(acc, "bannerX" if style != "B" else "verdD", (0, mid, 0.05), (5.6, ln, 0.04))
        for sx in (-1, 1):
            box(acc, "goldY" if style != "B" else "copperL", (sx * 3.0, mid, 0.08), (0.35, ln, 0.04))


def both_ends(acc, builder, rng):
    tmp = Acc("end")
    builder(tmp, rng)
    for turn in (Matrix.Identity(3), Matrix.Rotation(math.pi, 3, "Z")):
        for col, (verts, faces) in tmp.acc.items():
            dst = acc.acc.setdefault(col, ([], []))
            base = len(dst[0])
            dst[0].extend(turn @ Vector(v) for v in verts)
            dst[1].extend([base + i for i in f] for f in faces)


def end_walls(acc, wall="slateD", cap="slateL"):
    for sx in (-1, 1):
        box(acc, wall, (sx * 20.7, 35.8, WALL / 2), (32.3, 1.8, WALL))
        box(acc, cap, (sx * 20.7, 35.5, WALL + 0.2), (32.3, 2.4, 0.6))
        merlons(acc, "N", 10.2, sx * 20.7 - 16.1, sx * 20.7 + 16.1)
    box(acc, wall, (0, 35.25, 16.4), (9.0, 3.1, 5.6))
    # raised portcullis closes the top of the opening: the arena cannot be seen from outside
    box(acc, "ink", (0, 34.4, 10.4), (8.6, 0.5, 7.2))
    for k in range(7):
        x = -3.6 + k * 1.2
        box(acc, "copper", (x, 34.0, 10.4), (0.3, 0.3, 7.2))
    for z in (7.6, 10.4, 13.0):
        box(acc, "copperL", (0, 33.9, z), (8.6, 0.25, 0.3))


# ---------------------------------------------------------------- A  THUNDER CATHEDRAL
def end_A(acc, rng):
    end_walls(acc)
    for sx in (-1, 1):
        tower(acc, rng, sx * 8.0, 33.6, 25.0, 6.0)
        wall_banner(acc, "N", sx * 8.0, 4.9, 17.0)
        for u in (15.5, 23.0, 30.5):
            lancet(acc, "N", sx * u, 9.3, 4.0, 3.2, 9.0)
        for u in (19.2, 26.8):
            sbox(acc, "slate", "N", sx * u, 8.6, 7.0, (1.4, 2.4, 14.0), taper=0.75)
            crystal(acc, sx * u, INNER + 8.6, 14.0, 2.6, 0.6, "roofV")
    # great rose window above the gate
    c = Vector((0, 34.0, 23.5))
    box(acc, "slate", (0, 35.0, 22.0), (11.0, 2.2, 7.0))
    for r, t, col in ((6.4, 0.6, "slateL"), (5.5, 0.22, "winV"), (3.3, 0.2, "violet"), (1.4, 0.2, "slateL")):
        ring(acc, col, c, r, t, 40)
    for k in range(12):
        a = k * math.tau / 12
        out = Vector((math.sin(a), 0, math.cos(a)))
        limb(acc, "slateL", [c + out * 1.4, c + out * 6.0], [0.18, 0.18], 5)
        rock(acc, "violet" if k % 2 else "winV", c + out * 4.4, 0.62, (1, 0.25, 1), seed=k)
    rock(acc, "arc", c, 1.1, (1, 0.35, 1), seed=2)
    crystal(acc, 0, 34.6, 29.8, 4.4, 0.8, "roofV")


def arena_A(acc, rng):
    floor_std(acc, rng, "A")
    for side in "EW":
        sbox(acc, "slateD", side, 0, 10.5, WALL / 2, (2 * H, 1.6, WALL))
        sbox(acc, "slateL", side, 0, 10.2, WALL + 0.2, (2 * H, 2.2, 0.6))
        merlons(acc, side, 10.2, -H, H)
        for u in (-24, -12, 0, 12, 24):
            lancet(acc, side, u, 9.6, 3.6, 3.6, 9.4)
        for u in (-30, -18, -6, 6, 18, 30):  # buttresses with a lamp
            sbox(acc, "slate", side, u, 8.4, 7.5, (1.8, 3.0, 15.0), taper=0.78)
            p = pos(side, u, 7.6)
            crystal(acc, p.x, p.y, 15.0, 3.2, 0.7, "roofV")
            sbox(acc, "copper", side, u, 6.7, 6.0, (0.6, 0.6, 0.3))
            rock(acc, "arc", pos(side, u, 6.7, 6.7), 0.5, seed=3)
    both_ends(acc, end_A, rng)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tower(acc, rng, sx * 34.0, sy * 34.0, 27.0, 5.6)


# ---------------------------------------------------------------- open arenas
def kerb(acc, base="slate", cap="slateL", post="copper"):
    """a knee-high edge instead of walls: the sky stays open all round"""
    for side in "NSEW":
        gate = side in "NS"
        for a, b in (((-H, -GHW - 1.2), (GHW + 1.2, H)) if gate else ((-H, H),)):
            sbox(acc, base, side, (a + b) / 2, H - INNER - 0.5, 0.35, (b - a, 1.0, 0.7))
            sbox(acc, cap, side, (a + b) / 2, H - INNER - 0.5, 0.78, (b - a, 1.2, 0.18))
            n = int((b - a) / 7.0)
            for k in range(n + 1):
                u = a + 0.5 + k * (b - a - 1.0) / n
                sbox(acc, cap, side, u, H - INNER - 0.5, 0.85, (1.0, 1.4, 1.7))
                rock(acc, "arc", pos(side, u, H - INNER - 0.5, 2.0), 0.32, seed=k)


# ---------------------------------------------------------------- B  HEART OF THE ENGINE (open)
def end_B(acc, rng):
    for sx in (-1, 1):
        coil_tower(acc, rng, sx * 7.4, 33.0, 17.0, 1.3)
    limb(acc, "copper", [(-7.4, 33.0, 15.0), (7.4, 33.0, 15.0)], [0.9, 0.9], 9)
    for x in (-4.0, 0.0, 4.0):
        limb(acc, "copperL", [(x - 0.25, 33.0, 15.0), (x + 0.25, 33.0, 15.0)], [1.15, 1.15], 9)
    limb(acc, "copper", [(0, 33.0, 15.5), (0, 33.0, 18.0)], [0.9, 0.6], 8)
    c = Vector((0, 33.0, 22.5))
    rock(acc, "arc", c, 1.8, seed=2, jit=0.04)
    rock(acc, "arcCore", c + Vector((0, -1.5, 0)), 0.75, seed=3)
    ring(acc, "copperL", c, 5.4, 0.45, 44, 0.0)
    ring(acc, "verd", c, 4.0, 0.3, 36, 0.8)
    ring(acc, "copper", c, 2.9, 0.25, 30, -0.7)
    for k in range(14):
        a = k * math.tau / 14
        box(acc, "copper", (math.cos(a) * 5.95, c.y, c.z + math.sin(a) * 5.95), (0.75, 0.75, 0.75), roty=-a)
    for sx in (-1, 1):
        zap(acc, rng, (sx * 5.4, 32.8, 22.5), (sx * 7.4, 33.0, 20.4), 0.14, 0.5, 6)


def arena_B(acc, rng):
    floor_std(acc, rng, "B")
    kerb(acc)
    for side in "EW":
        gear_flat(acc, side, 0, 7.6, 6.0, 8.0)          # half sunk into the platform
        for u in (-15.5, 15.5):
            gear_flat(acc, side, u, 7.0, 2.6, 4.6, "copper")
        limb(acc, "verdD", [pos(side, -H + 3, 4.0, 0.7), pos(side, H - 3, 4.0, 0.7)], [0.65, 0.65], 9)
        for u in range(-30, 31, 6):
            limb(acc, "copper", [pos(side, u - 0.2, 4.0, 0.7), pos(side, u + 0.2, 4.0, 0.7)], [0.85, 0.85], 9)
        for u in (-24.5, 24.5):
            p = pos(side, u, 6.5)
            coil_tower(acc, rng, p.x, p.y, 12.0, 0.9)
    both_ends(acc, end_B, rng)
    for sx in (-1, 1):
        for sy in (-1, 1):
            coil_tower(acc, rng, sx * 33.0, sy * 33.0, 22.0, 1.6)
            gear_flat(acc, "N" if sy > 0 else "S", sx * sy * 20.0, 8.2, 2.2, 4.0)


# ---------------------------------------------------------------- C  LIGHTNING COURT (open)
def end_C(acc, rng):
    for sx in (-1, 1):
        box(acc, "slateL", (sx * 7.4, 33.4, 9.0), (4.6, 4.2, 18.0), taper=0.84)
        spun_at(acc, "verd", sx * 7.4, 33.4, [(2.7, 18.0), (2.45, 19.6), (1.5, 21.0), (0.0, 21.5)], segs=12)
        torus(acc, "copperL", (sx * 7.4, 33.4, 18.1), 2.8, 0.24, math.pi / 2, 0, 18)
        limb(acc, "copper", [(sx * 7.4, 33.4, 21.3), (sx * 7.4, 33.4, 26.0)], [0.26, 0.1], 6)
        rock(acc, "arc", (sx * 7.4, 33.4, 26.4), 0.65, seed=3)
        box(acc, "winV", (sx * 7.4, 31.3, 12.0), (1.1, 0.1, 3.4))
        wall_banner(acc, "N", sx * 7.4, 5.5, 9.4)
    zap(acc, rng, (-7.4, 33.4, 26.4), (7.4, 33.4, 26.4), 0.22, 1.3, 12)
    pointed_arch(acc, 0, 33.4, 9.6, 8.0, 1.2, "slate", "slateL")
    rock(acc, "arc", (0, 33.4, 13.0), 0.8, (1, 0.5, 1.2), seed=2)


def arena_C(acc, rng):
    floor_std(acc, rng, "C")
    kerb(acc, post="slate")
    for side in "EW":
        sbox(acc, "water", side, 0, 2.6, 0.06, (2 * INNER, 2.6, 0.06))
        for d in (1.1, 4.1):
            sbox(acc, "slateL", side, 0, d, 0.2, (2 * INNER, 0.5, 0.4))
        for u in (-18, 0, 18):
            p = pos(side, u, 7.4)
            big_rod(acc, rng, p.x, p.y, 20.0)
    both_ends(acc, end_C, rng)
    for sx in (-1, 1):
        x = sx * (INNER + 7.4)
        for y0, y1 in ((-18.0, 0.0), (0.0, 18.0)):
            zap(acc, rng, (x, y0, 20.7), (x, y1, 20.7), 0.18, 1.5, 12)
        for sy in (-1, 1):
            big_rod(acc, rng, sx * 33.4, sy * 33.4, 27.0)
    # storm crags rising from below, just outside the platform
    for side, u, hh in (("E", -22, 17), ("E", 8, 24), ("E", 30, 13), ("W", -28, 22), ("W", -2, 14), ("W", 22, 19),
                        ("N", -24, 26), ("N", 25, 22), ("S", -26, 9), ("S", 24, 8)):
        p = pos(side, u, 17.0)
        spire(acc, rng, p.x, p.y, hh, 5.2, "slate", "slateD", seam=False)
        for k in (-1, 1):
            q = pos(side, u + k * 4.6, 15.5)
            spire(acc, rng, q.x, q.y, hh * 0.55, 3.2, "slate", "slateD", seam=False)


# ---------------------------------------------------------------- D  A + B, no walls (user 2026-12-07)
def window_bay(acc, rng, side, u, d):
    """a free-standing piece of the cathedral: two piers and one violet lancet window between them"""
    sbox(acc, "slate", side, u, d + 0.5, 6.2, (4.4, 0.9, 12.4))
    lancet(acc, side, u, d - 0.05, 2.6, 3.0, 8.0)
    for s_ in (-1, 1):
        sbox(acc, "slateL", side, u + s_ * 2.7, d + 0.2, 6.8, (1.3, 2.0, 13.6), taper=0.82)
        p = pos(side, u + s_ * 2.7, d + 0.2)
        crystal(acc, p.x, p.y, 13.6, 3.0, 0.6, "roofV")
    sbox(acc, "slateL", side, u, d + 0.4, 12.6, (4.6, 1.3, 0.5))
    p = pos(side, u, d + 0.4)
    crystal(acc, p.x, p.y, 12.8, 3.2, 0.9, "roofV")
    sbox(acc, "slateD", side, u, d + 0.4, 0.4, (7.4, 2.6, 0.8))


def coiled_tower(acc, rng, x, y, h, w):
    """gothic tower wound with the engine's copper coils"""
    tower(acc, rng, x, y, h, w)
    for k in range(5):
        torus(acc, "copperL" if k % 2 else "copper", (x, y, h * 0.22 + k * h * 0.1), w * 0.82, 0.28, math.pi / 2, 0, 18)


def end_D(acc, rng):
    for sx in (-1, 1):
        coiled_tower(acc, rng, sx * 8.4, 33.4, 21.0, 5.4)
        wall_banner(acc, "N", sx * 8.4, 4.9, 11.0)
        window_bay(acc, rng, "N", sx * 17.5, 8.2)
        gear_flat(acc, "N", sx * 27.0, 8.4, 2.6, 4.4)
    pointed_arch(acc, 0, 33.4, 10.0, 8.4, 1.4, "slate", "slateL")
    box(acc, "slateL", (0, 33.4, 15.6), (11.6, 2.0, 1.2))
    box(acc, "copper", (0, 33.4, 16.5), (4.0, 1.6, 0.8))
    limb(acc, "copper", [(0, 33.4, 16.6), (0, 33.4, 18.0)], [0.8, 0.55], 8)
    c = Vector((0, 33.4, 23.0))
    rock(acc, "arc", c, 1.5, seed=2, jit=0.04)
    rock(acc, "arcCore", c + Vector((0, -1.25, 0)), 0.65, seed=3)
    ring(acc, "slateL", c, 5.4, 0.5, 40, 0.0)
    ring(acc, "winV", c, 4.5, 0.2, 40, 0.0)
    for k in range(12):
        a = k * math.tau / 12
        out = Vector((math.sin(a), 0, math.cos(a)))
        limb(acc, "copper", [c + out * 1.7, c + out * 5.0], [0.16, 0.16], 5)
        rock(acc, "violet" if k % 2 else "winV", c + out * 3.5, 0.55, (1, 0.25, 1), seed=k)
        box(acc, "copperL", tuple(c + out * 6.15), (0.75, 0.75, 0.75), roty=a)
    for sx in (-1, 1):
        zap(acc, rng, (sx * 5.6, 33.2, 23.0), (sx * 8.4, 33.4, 24.5), 0.14, 0.5, 6)


def arena_D(acc, rng):
    floor_std(acc, rng, "D")
    kerb(acc)
    for side in "EW":
        gear_flat(acc, side, 0, 8.0, 5.6, 7.4)                 # great gear half sunk in the platform
        for u in (-13.5, 13.5):
            window_bay(acc, rng, side, u, 7.6)
        for u in (-23.5, 23.5):
            p = pos(side, u, 7.4)
            coil_tower(acc, rng, p.x, p.y, 13.0, 0.9)
        limb(acc, "verdD", [pos(side, -H + 4, 4.0, 0.7), pos(side, H - 4, 4.0, 0.7)], [0.6, 0.6], 9)
        for u in range(-30, 31, 6):
            limb(acc, "copper", [pos(side, u - 0.2, 4.0, 0.7), pos(side, u + 0.2, 4.0, 0.7)], [0.8, 0.8], 9)
    both_ends(acc, end_D, rng)
    for sx in (-1, 1):
        for sy in (-1, 1):
            coiled_tower(acc, rng, sx * 33.2, sy * 33.2, 23.0, 5.2)
            rock(acc, "arc", (sx * 33.2, sy * 33.2, 33.5), 0.9, seed=4)


# ---------------------------------------------------------------- build + shoot
scn = bpy.data.scenes.get("Boss6Arena") or bpy.data.scenes.new("Boss6Arena")
bpy.context.window.scene = scn
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for c in list(scn.collection.children):
    scn.collection.children.unlink(c)
    bpy.data.collections.remove(c)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass
TAGS = globals().get("B6_TAGS", "D")
for tag, fn in [t for t in (("A", arena_A), ("B", arena_B), ("C", arena_C), ("D", arena_D)) if t[0] in TAGS]:
    coll = bpy.data.collections.new("Boss6_" + tag)
    scn.collection.children.link(coll)
    random.seed(600 + ord(tag))
    acc = Acc("Boss6_" + tag)
    fn(acc, random.Random(600 + ord(tag)))
    box(acc, "flr", (0, 0, -0.55), (2 * H, 2 * H, 1.0))
    box(acc, "ink", (0, 0, -3.6), (2 * H - 1.2, 2 * H - 1.2, 5.0))
    if not globals().get("B6_EXPORT"):
        hero(acc, 0.0, -H + 4.0)
        hero(acc, -2.5, -12.0)
        hero(acc, 3.0, -6.0)
    for col, (verts, faces) in acc.acc.items():
        me = bpy.data.meshes.new(f"B6A{tag}_{col}")
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.materials.append(material(col))
        ob = bpy.data.objects.new(f"B6A{tag}_{col}", me)
        ob.location.x = OFFS[tag]
        coll.objects.link(ob)
if globals().get("B6_EXPORT"):
    raise SystemExit
world = bpy.data.worlds.get("B6A_World") or bpy.data.worlds.new("B6A_World")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.09, 0.08, 0.22, 1)
bg.inputs["Strength"].default_value = 1.0
scn.world = world
for name, energy, colour, rot in (("key", 3.4, (0.92, 0.92, 1.0), (50, 0, -30)), ("fill", 1.6, (0.7, 0.62, 1.0), (60, 0, 70))):
    sun = bpy.data.objects.new("B6A_" + name, bpy.data.lights.new("B6A_" + name, "SUN"))
    sun.data.energy, sun.data.color = energy, colour
    sun.rotation_euler = tuple(math.radians(a) for a in rot)
    scn.collection.objects.link(sun)
cam = bpy.data.objects.new("B6A_Cam", bpy.data.cameras.new("B6A_Cam"))
scn.collection.objects.link(cam)
scn.camera = cam
cam.data.clip_end = 2000
scn.render.resolution_x, scn.render.resolution_y = 1500, 1100
for tag in TAGS:
    for c in scn.collection.children:
        c.hide_render = not c.name.endswith("_" + tag)
    off = Vector((OFFS[tag], 0, 0))
    for name, at, look_at, lens in (("", (12.0, -86.0, 140.0), (0, -1.0, 6.0), 47), ("_in", (1.0, -28.0, 17.0), (0, 22.0, 11.0), 22)):
        cam.data.lens = lens
        cam.location = off + Vector(at)
        cam.rotation_euler = (off + Vector(look_at) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(OUT6A, f"Concept_{tag}{name}.png")
        bpy.ops.render.render(write_still=True)
for c in scn.collection.children:
    c.hide_render = False
print("boss6 arenas rendered")
