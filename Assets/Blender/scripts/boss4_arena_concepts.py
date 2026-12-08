"""
Aetherspire Online - Floor 4 boss arena CONCEPTS for Rimefang, the giant ice sabertooth (user 2026-12-07: "3 options,
keep the standard"). Standard (boss 2 / 3 arenas): 210 x 210 studs (73.7 m), open fight square half-side 25.5 m with
nothing to bump into (invisible wall), every prop in the 11.35 m border band, gates 7.7 m (22 studs) in the middle of the
S (in) and N (out) sides, Boss-1 ranges unchanged (wake 60 studs, arena 69 studs). Units metres (x 2.85 = studs).
  A  Fang Glacier Den      : ice cliffs, giant sabertooth skulls over the gates, beast ribs, crystal corners
  B  Frozen King's Court   : the floor's ruined kingdom - walls, four towers, two colossal sabertooth statues
  C  Moon Summit Altar     : mountain-top ring of peaks, crescent ice moon, prayer flags, snow forest
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/boss4_arena_concepts.py", encoding="utf-8").read())
Scene "Boss4Arena", renders Assets/Blender/Boss4Arena/Concept_<A|B|C>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["FROST_TAGS"] = ""  # helpers only
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "frost_concepts.py"), encoding="utf-8").read(), _ns)
OUT4 = os.path.join(REPO, "Assets", "Blender", "Boss4Arena")
os.makedirs(OUT4, exist_ok=True)

H, INNER, GHW = 36.85, 25.5, 3.85
OFFS = {"A": -92.0, "B": 0.0, "C": 92.0}
PAL.update({"pv_red": hexc("FF5A5A"), "pv_blue": hexc("4FA8FF"), "pv_green": hexc("57E070"), "pv_gold": hexc("FFC247"),
            "fang": hexc("F4EFDD"), "fangShade": hexc("CFC5A8")})
GLOW.update({"pv_red", "pv_blue", "pv_green", "pv_gold"})
YAW = {"N": 0.0, "S": math.pi, "E": -math.pi / 2, "W": math.pi / 2}


def pos(side, u, d, z=0.0):
    """u = along the side, d = metres outward from the invisible wall"""
    return Matrix.Rotation(YAW[side], 3, "Z") @ Vector((u, INNER + d, 0)) + Vector((0, 0, z))


def sbox(acc, col, side, u, d, z, size, **kw):
    kw["rotz"] = kw.get("rotz", 0.0) + YAW[side]
    box(acc, col, tuple(pos(side, u, d, z)), size, **kw)


def spun(acc, col, x, y, prof, segs=8):
    bm = lathe(acc, col, prof, segs=segs)
    bmesh.ops.translate(bm, vec=(x, y, 0), verts=bm.verts)
    acc.add(col, bm)


def cluster(acc, rng, x, y, s, cols=("crysCyan", "ice", "icePale", "iceDeep", "crysViolet")):
    for k in range(8):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.4, 2.2) * s if k else 0.0
        h = rng.uniform(2.5, 6.0) * s if k else 8.5 * s
        crystal(acc, x + math.cos(a) * d, y + math.sin(a) * d, 0, h, (rng.uniform(0.35, 0.65) if k else 0.95) * s,
                cols[k % len(cols)], (math.cos(a) * d * 0.1, math.sin(a) * d * 0.1))
    drift(acc, x, y, 2.2 * s, 0.7 * s)


# ---------------------------------------------------------------- floor decals (flat, each on its own height: no flicker)
def ring_flat(acc, col, r0, r1, z, n=64, gap=0):
    for i in range(n):
        if gap and i % gap == 0:
            continue
        a = (i + 0.5) * math.tau / n
        r = (r0 + r1) / 2
        box(acc, col, (math.cos(a) * r, math.sin(a) * r, z + (i % 2) * 0.002), (math.tau * r / n * 1.04, r1 - r0, 0.02),
            rotz=a + math.pi / 2)


def claw_marks(acc, rng, col, n):
    for k in range(n):
        a, r = rng.uniform(0, math.tau), rng.uniform(6, 19)
        x, y, t = math.cos(a) * r, math.sin(a) * r, rng.uniform(0, math.pi)
        for j in (-1, 0, 1):
            ox, oy = -math.sin(t) * j * 0.75, math.cos(t) * j * 0.75
            box(acc, col, (x + ox, y + oy, 0.035 + k * 0.001), (4.2 - abs(j) * 0.9, 0.22, 0.02), rotz=t)


# ---------------------------------------------------------------- shared landmarks
def sabre_skull(acc, side, z, s, face):
    """giant sabertooth skull above a gate (face -1 = looks into the arena, +1 = looks down the bridge);
    the two sabres curve down beside the opening, never into it"""
    def d(x):
        return 4.9 + face * x

    def b(col, u, f, zz, size, **kw):
        sbox(acc, col, side, u * s, d(f * s), z + zz * s, (size[0] * s, size[1] * s, size[2] * s), **kw)

    b("boneIce", 0, -0.7, 2.7, (5.6, 3.2, 3.0), taper=0.55)           # rounded cranium
    b("boneIce", 0, 0.2, 1.3, (6.6, 3.0, 1.2))                          # cheek line
    b("boneIceDark", 0, 1.2, 2.45, (5.6, 1.2, 0.55))                    # brow ridge
    b("boneIce", 0, 2.0, 1.0, (3.2, 2.4, 1.6), taper=0.75)              # long muzzle
    b("cliffDark", 0, 3.22, 1.15, (0.9, 0.12, 0.75), taper=1.6)         # nose hole
    for sx in (-1, 1):
        b("cliffDark", sx * 1.7, 1.75, 1.8, (1.5, 0.35, 0.9), roty=sx * 0.28)   # slanted sockets
        b("crysCyan", sx * 1.55, 1.98, 1.78, (0.6, 0.12, 0.3), roty=sx * 0.28)
        b("boneIceDark", sx * 3.35, 0.1, 1.0, (0.7, 2.0, 1.5), taper=0.6)       # cheekbones
        b("boneIceDark", sx * 2.4, -1.0, 4.5, (0.9, 0.7, 1.4), taper=0.15)      # ears
        p0 = pos(side, sx * 1.55 * s, d(2.2 * s), z + 0.5 * s)
        p1 = pos(side, sx * (GHW + 2.7), d(3.1), z - 1.2)
        p2 = pos(side, sx * (GHW + 0.7), d(2.9), 1.0)
        pts = [p0 * ((1 - t) ** 2) + p1 * (2 * (1 - t) * t) + p2 * (t * t) for t in [k / 10 for k in range(11)]]
        tube(acc, "fang", pts, [1.0 * s * (1 - 0.92 * (k / 10) ** 1.6) for k in range(11)], sides=7)
    for k in (-2, -1, 1, 2):
        p = pos(side, k * 0.62 * s, d(2.7 * s), z + 0.25 * s)
        tube(acc, "fang", [p, p - Vector((0, 0, (1.2 if abs(k) == 2 else 0.8) * s))], [0.24 * s, 0.02], sides=5)


def sabre_statue(acc, cx, cy, yaw, s, body="ice", dark="iceDeep", plinth=True):
    """seated sabertooth facing local -Y"""
    R = Matrix.Rotation(yaw, 3, "Z")

    def at(x, y, z):
        return R @ Vector((x * s, y * s, 0)) + Vector((cx, cy, (z - (0 if plinth else 2.0)) * s))

    def b(col, x, y, z, sx, sy, sz, **kw):
        kw["rotz"] = kw.get("rotz", 0.0) + yaw
        box(acc, col, tuple(at(x, y, z)), (sx * s, sy * s, sz * s), **kw)

    if plinth:
        b("castleDark", 0, 0, 0.8, 6.4, 7.2, 1.6)
        b("castleLight", 0, 0, 1.85, 5.6, 6.4, 0.5)

    b(body, 0, 1.2, 3.7, 4.0, 3.4, 3.2, taper=0.8)                      # haunches
    b(body, 0, -0.5, 5.3, 3.2, 2.8, 4.6, taper=0.85)                    # chest, sitting upright
    b(dark, 0, -0.1, 7.4, 3.9, 3.0, 1.8, taper=0.7)                     # mane
    for sx in (-1, 1):
        b(body, sx * 1.15, -2.0, 3.7, 1.05, 1.15, 3.4)                  # front legs
        b(dark, sx * 1.15, -2.45, 2.3, 1.3, 1.9, 0.6)                   # paws
        b(body, sx * 2.1, 0.6, 2.8, 0.9, 3.2, 1.4, taper=0.8)           # folded hind legs
        b(dark, sx * 1.0, -0.9, 10.5, 0.65, 0.6, 1.1, taper=0.2)        # ears
        b("crysCyan", sx * 0.72, -2.9, 9.35, 0.55, 0.12, 0.28)          # eyes
        tube(acc, "fang", [at(sx * 0.7, -3.35, 8.35), at(sx * 0.78, -3.75, 6.9), at(sx * 0.66, -3.4, 5.7)],
             [0.34 * s, 0.24 * s, 0.02], sides=6)
    b(body, 0, -1.55, 9.0, 3.0, 2.6, 2.4, taper=0.85)                   # head
    b(body, 0, -3.0, 8.55, 1.9, 1.1, 1.2, taper=0.85)                   # muzzle
    b(dark, 0, -3.6, 8.9, 0.7, 0.2, 0.45)                               # nose
    tube(acc, dark, [at(1.6, 2.6, 2.4), at(2.9, 1.0, 2.5), at(2.4, -1.6, 2.5), at(1.2, -2.8, 2.7)],
         [0.55 * s, 0.5 * s, 0.4 * s, 0.1 * s], sides=6)


# ======================================================================= A  FANG GLACIER DEN
def arena_A(acc, rng):
    for side in "NSEW":
        gate = side in "NS"
        u = -H + 1.0
        while u < H - 1.0:
            w = rng.uniform(2.6, 4.4)
            c = u + w / 2
            u += w * 0.82
            if gate and abs(c) < GHW + 4.6:
                continue
            tall = rng.uniform(7.0, 13.0) * (0.55 if side == "S" else 1.0)
            p = pos(side, c, rng.uniform(7.6, 9.4))
            crystal(acc, p.x, p.y, 0, tall, w * 0.62, rng.choice(("ice", "iceDeep", "ice", "snowDeep")),
                    (rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)))
            p = pos(side, c + rng.uniform(-1, 1), rng.uniform(3.6, 5.4))
            crystal(acc, p.x, p.y, 0, tall * rng.uniform(0.28, 0.5), w * 0.35, rng.choice(("icePale", "ice")),
                    (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2)))
            if rng.random() < 0.6:
                q = pos(side, c, rng.uniform(2.0, 9.0))
                drift(acc, q.x, q.y, rng.uniform(0.9, 1.9), rng.uniform(0.35, 0.9))
        if gate:
            for sx in (-1, 1):
                sbox(acc, "cliff", side, sx * (GHW + 3.3), 4.6, 5.0, (2.8, 4.4, 10.0), taper=0.82)
                sbox(acc, "snow", side, sx * (GHW + 3.3), 4.6, 10.2, (2.5, 4.0, 0.4))
            sbox(acc, "cliffDark", side, 0, 4.9, 10.2, (GHW * 2 + 5.0, 3.0, 1.8))
            for k in range(11):
                u0 = -GHW + (k + 0.5) * GHW * 2 / 11
                p = pos(side, u0, 3.5, 9.3)
                tube(acc, "icePale", [p, p - Vector((0, 0, rng.uniform(0.5, 1.7)))], [0.17, 0.01], sides=5)
            sabre_skull(acc, side, 11.1, 1.2 if side == "N" else 0.85, -1 if side == "N" else 1)
    for side in "EW":  # ribs of a huge dead beast arching over the side bands
        for i in range(6):
            u0 = -17.0 + i * 6.8
            pts = [pos(side, u0, 10.0 - 8.2 * math.sin(t * math.pi / 2) * 0.9, 0.2 + 13.0 * math.sin(t * math.pi * 0.62))
                   for t in [k / 8 for k in range(9)]]
            tube(acc, "boneIce" if i % 2 else "boneIceDark", pts, [0.85 * (1 - k / 10) for k in range(9)], sides=6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cluster(acc, rng, sx * 31.5, sy * 31.5, 1.5 if sy > 0 else 0.95)
    ring_flat(acc, "iceDeep", 6.2, 7.0, 0.015, 40, gap=5)
    ring_flat(acc, "ice", 3.0, 6.0, 0.012, 30)
    claw_marks(acc, rng, "iceDeep", 9)


# ======================================================================= B  FROZEN KING'S COURT
def arena_B(acc, rng):
    for side in "NSEW":
        gate = side in "NS"
        low = side == "S"
        u = -H + 8.4
        k = 0
        while u < H - 8.4:
            w = 4.6
            c = u + w / 2
            u += w
            k += 1
            if gate and abs(c) < GHW + 5.2:
                continue
            if not gate and abs(c) < 6.6:
                continue  # alcove for the guardian statue
            h = (4.6 if low else 7.8) * (rng.uniform(0.45, 0.75) if rng.random() < 0.2 else 1.0)
            sbox(acc, "castle" if k % 2 else "castleDark", side, c, 7.0, h / 2, (w + 0.05, 2.2, h))
            sbox(acc, "snow", side, c, 7.0, h + 0.16, (w + 0.2, 2.5, 0.32))
            if h > 4.0:
                for j in (-1, 1):
                    sbox(acc, "castleLight", side, c + j * 1.2, 6.3, h + 0.8, (1.0, 0.8, 0.95))
                for j in range(5):
                    p = pos(side, c - 1.8 + j * 0.9, 5.8, h + 0.05)
                    tube(acc, "icePale", [p, p - Vector((0, 0, rng.uniform(0.4, 1.4)))], [0.13, 0.01], sides=5)
            if h > 6.0 and k % 2 == 0:
                sbox(acc, "goldOld", side, c, 5.8, h - 0.7, (1.9, 0.16, 0.16))
                sbox(acc, "banner", side, c, 5.8, h - 2.6, (1.6, 0.1, 3.6))
                sbox(acc, "goldOld", side, c, 5.7, h - 2.3, (0.6, 0.08, 0.6), roty=math.pi / 4)
        if gate:
            for sx in (-1, 1):
                p = pos(side, sx * (GHW + 3.0), 6.0)
                tower(acc, rng, p.x, p.y, 9.0 if low else 13.0, 2.7)
                q = pos(side, sx * (GHW + 1.0), 2.4)
                spun(acc, "castleDark", q.x, q.y, [(0.75, 0), (0.45, 0.4), (0.4, 1.7), (0.95, 2.3), (0.0, 2.3)])
                glow_orb(acc, "crysCyan", Vector((q.x, q.y, 2.85)), 0.62)
            z = 6.2 if low else 8.6
            sbox(acc, "castle", side, 0, 6.0, z, (GHW * 2 + 1.4, 2.4, 2.0))
            sbox(acc, "castleLight", side, 0, 6.0, z + 1.15, (GHW * 2 + 1.8, 2.8, 0.3))
            for j in range(10):
                p = pos(side, -GHW + (j + 0.5) * GHW * 2 / 10, 4.9, z - 1.0)
                tube(acc, "icePale", [p, p - Vector((0, 0, rng.uniform(0.4, 1.3)))], [0.14, 0.01], sides=5)
            p = pos(side, 0, 6.0, z + 2.3)
            glow_orb(acc, "crysCyan", p, 0.9)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tower(acc, rng, sx * 32.0, sy * 32.0, 9.0 if sy < 0 else 15.0, 3.8, roof=not (sx > 0 and sy < 0))
    for sx in (-1, 1):  # the two guardians, facing the fight
        sabre_statue(acc, sx * 30.8, 0.0, -math.pi / 2 if sx < 0 else math.pi / 2, 1.2)
        side = "E" if sx > 0 else "W"
        sbox(acc, "castleDark", side, 0, 10.2, 6.0, (13.4, 1.4, 12.0))
        sbox(acc, "snow", side, 0, 10.2, 12.2, (13.8, 1.8, 0.35))
        for j in (-1, 1):
            sbox(acc, "castle", side, j * 6.2, 8.4, 4.8, (1.2, 4.4, 9.6))
            sbox(acc, "snow", side, j * 6.2, 8.4, 9.75, (1.5, 4.7, 0.3))
    for sx in (-1, 1):
        for y in (-17.0, 17.0):
            cluster(acc, rng, sx * 29.0, y, 0.55)
    ring_flat(acc, "castleDark", 8.6, 9.4, 0.016, 48)
    ring_flat(acc, "castleLight", 5.6, 8.6, 0.012, 40)
    ring_flat(acc, "goldOld", 5.1, 5.6, 0.018, 36)
    for i in range(8):
        a = i * math.tau / 8
        box(acc, "banner", (math.cos(a) * 13.2, math.sin(a) * 13.2, 0.022 + i * 0.001), (6.4, 0.55, 0.02), rotz=a)
    ring_flat(acc, "castle", 20.2, 20.8, 0.014, 72, gap=9)


# ======================================================================= C  MOON SUMMIT ALTAR
SPOTS = []


def arena_C(acc, rng):
    # HEIGHT STANDARD (user 2026-12-07): other arenas reach 110-122 studs = about 39-43 m, tall on all four sides.
    # NO OVERLAPPING PROPS (same day): every prop claims a circle on the ground; small props only go where it is free.
    # Mountains stand at the floor edge (they may merge with each other, nothing else may touch them).
    taken = []

    def free(x, y, r):
        return all((x - a) ** 2 + (y - b) ** 2 >= (r + c) ** 2 for a, b, c in taken)

    def claim(x, y, r):
        taken.append((x, y, r))

    for sx in (-1, 1):
        for sy in (-1, 1):  # four great summits in the corners
            peak(acc, rng, sx * 36.0, sy * 36.0, 40.0, 8.0)
            claim(sx * 36.0, sy * 36.0, 9.6)
    for side in "NSEW":
        if side in "NS":  # fixed run beside the gate: the wall stays closed but never touches the pillars
            run = [(sx * u, r, h) for sx in (-1, 1) for u, r, h in ((11.6, 4.0, 25.0), (17.8, 5.2, 31.0), (24.6, 5.0, 23.0))]
        else:
            run, u = [], -H + 3.0
            while u < H - 3.0:
                r = rng.uniform(4.6, 6.0)
                run.append((u + r, r, rng.uniform(20.0, 32.0)))
                u += r * 1.3
        for c, r, h in run:
            p = pos(side, c, 11.0)
            peak(acc, rng, p.x, p.y, h, r)
            claim(p.x, p.y, r * 1.2)
    # gate pillars
    for side in "NS":
        for sx in (-1, 1):
            p = pos(side, sx * (GHW + 2.4), 5.0)
            h = 19.0
            spun(acc, "cliff", p.x, p.y, [(2.3, 0), (1.8, h * 0.35), (1.45, h * 0.7), (1.15, h), (0.0, h + 1.2)], segs=6)
            for zz, rr in ((h * 0.35, 2.0), (h * 0.7, 1.65)):  # frost bands break up the shaft
                spun(acc, "snow", p.x, p.y, [(rr * 0.9, zz - 0.5), (rr, zz), (rr * 0.8, zz + 0.45)], segs=6)
            crystal(acc, p.x, p.y, h + 1.3, 5.0, 1.1, "crysCyan")
            crystal(acc, p.x, p.y, h + 1.3, -1.4, 1.1, "iceDeep")
            drift(acc, p.x, p.y, 1.9, 0.6)
            claim(p.x, p.y, 2.7)
    # the crescent moon floats high above the north gate, clear of the pillars and the mountains
    cz, R = 47.0, 13.5
    base = pos("N", 0, 9.4)
    angles = [math.radians(95 + 215 * k / 22) for k in range(23)]
    arc = [Vector((math.cos(a) * R, base.y, cz + math.sin(a) * R)) for a in angles]
    tube(acc, "icePale", arc, [0.08 + 4.0 * math.sin(math.pi * k / 22) ** 1.2 for k in range(23)], sides=8)
    inner = [Vector((math.cos(a) * R * 0.76, base.y - 1.6, cz + math.sin(a) * R * 0.76)) for a in angles[2:-2]]
    tube(acc, "crysCyan", inner, [0.08 + 0.32 * math.sin(math.pi * k / 18) for k in range(19)], sides=5)
    glow_orb(acc, "crysViolet", Vector((3.4, base.y, cz + 1.0)), 2.3)
    # rock spires carrying prayer flags, just outside the fight square
    poles = []
    E = INNER + 1.7
    for x0, y0 in ((13.5, E), (E, E), (E, 13), (E, -13), (E, -E), (13.5, -E), (-13.5, -E),
                   (-E, -E), (-E, -13), (-E, 13), (-E, E), (-13.5, E)):
        h = 13.0
        spun(acc, "cliffDark", x0, y0, [(1.0, 0), (0.65, h * 0.5), (0.45, h), (0.0, h + 0.5)], segs=6)
        drift(acc, x0, y0, 0.9, 0.5)
        claim(x0, y0, 1.3)
        poles.append(Vector((x0, y0, h)))
    cols = ("flagR", "flagY", "flagG", "crysCyan", "snow")
    for i in range(len(poles)):
        a, b = poles[i], poles[(i + 1) % len(poles)]
        if abs(a.x) < 15 and abs(b.x) < 15:
            continue  # never across a gate
        pts = [a.lerp(b, k / 12) - Vector((0, 0, math.sin(math.pi * k / 12) * 1.6)) for k in range(13)]
        tube(acc, "rope", pts, [0.07] * 13, sides=4)
        ang = math.atan2(b.y - a.y, b.x - a.x)
        for k in range(1, 12):
            box(acc, cols[k % 5], (pts[k].x, pts[k].y, pts[k].z - 0.55), (1.0, 0.06, 1.0), rotz=ang)
    # crystals, snow forest and undergrowth fill only the free spots of the front strip
    spots = [pos(side, u, d) for side in "NSEW" for u in range(-28, 29, 2) for d in (1.6, 2.6, 3.8)
             if not (side in "NS" and abs(u) < GHW + 6)]
    rng.shuffle(spots)
    made = {"crystal": 0, "pine": 0, "tree": 0, "bush": 0}
    for p in spots:
        for kind, rad, limit in (("crystal", 1.8, 6), ("pine", 1.7, 14), ("tree", 1.9, 12), ("bush", 1.4, 16)):
            if made[kind] >= limit or not free(p.x, p.y, rad):
                continue
            if kind == "crystal":
                cluster(acc, rng, p.x, p.y, 0.55, ("crysViolet", "ice", "icePale", "crysCyan"))
            else:
                sc_ = rng.choice((0.9, 1.0, 1.2)) if kind == "pine" else 1.0
                name = {"pine": "PineX1", "tree": "LilacTreeX1" if made[kind] % 2 else "FrostTreeX1",
                        "bush": ("BushL", "BushS")[made[kind] % 2]}[kind]
                SPOTS.append((name, round(p.x, 3), round(p.y, 3), sc_, round(rng.uniform(0, 360), 1)))
                if not globals().get("B4_EXPORT"):  # in game these are the Floor 4 FrostKit pieces
                    if kind == "pine":
                        snow_pine(acc, rng, p.x, p.y, sc_)
                    elif kind == "tree":
                        frost_tree(acc, rng, p.x, p.y, 1.0, LILAC if made[kind] % 2 else FROST)
                    else:
                        undergrowth(acc, rng, [(p.x, p.y)])
            made[kind] += 1
            claim(p.x, p.y, rad)
            break
    print("arena C props", made)
    # moon phases on the ground
    ring_flat(acc, "snowDeep", 7.4, 8.2, 0.035, 48)
    ring_flat(acc, "icePale", 3.2, 3.8, 0.037, 30)
    for i in range(8):
        a = i * math.tau / 8
        x, y = math.cos(a) * 11.5, math.sin(a) * 11.5
        spun(acc, "iceDeep", x, y, [(1.2, 0.0), (1.2, 0.044), (0.0, 0.044)], segs=14)
        k = abs(i - 4) / 4
        if k > 0:
            spun(acc, "snow", x + 0.35 * (1 - k), y, [(1.0 * k, 0.046), (1.0 * k, 0.06), (0.0, 0.06)], segs=14)


# ======================================================================= preview
def preview(acc):
    """range rings, fight square, arena edge and scale figures - never exported"""
    for r, col in ((60 / 2.85, "pv_green"), (69 / 2.85, "pv_blue")):
        ring_flat(acc, col, r - 0.12, r + 0.12, 0.06, 96)
    for side in "NSEW":
        gate = side in "NS"
        for a, b in (((-INNER, -GHW), (GHW, INNER)) if gate else ((-INNER, INNER),)):
            sbox(acc, "pv_red", side, (a + b) / 2, 0, 0.08, (b - a, 0.16, 0.12))
        sbox(acc, "pv_gold", side, 0, H - INNER, 0.08, (2 * H, 0.25, 0.12))
    person(acc, 0.0, -H + 4.0)
    person(acc, 0.0, -17.0)
    # boss stand-in: a sabertooth about 4 m at the shoulder
    sabre_statue(acc, 0.0, 0.0, 0.0, 0.62, body="boneIce", dark="iceDeep", plinth=False)


def build(tag, fn):
    scn = bpy.data.scenes.get("Boss4Arena") or bpy.data.scenes.new("Boss4Arena")
    bpy.context.window.scene = scn
    for name in ("Boss4_" + tag, "Boss4_Preview_" + tag):
        old = bpy.data.collections.get(name)
        if old:
            for ob in list(old.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(old)
    out = []
    rng = random.Random(400 + ord(tag))
    random.seed(400 + ord(tag))
    for name, builder in (("Boss4_" + tag, lambda a: fn(a, rng)), ("Boss4_Preview_" + tag, preview)):
        coll = bpy.data.collections.new(name)
        scn.collection.children.link(coll)
        acc = Acc(name)
        builder(acc)
        if name == "Boss4_" + tag:
            box(acc, "snow", (0, 0, -0.55), (2 * H, 2 * H, 1.0))
            box(acc, "cliffDark", (0, 0, -3.6), (2 * H - 1.2, 2 * H - 1.2, 5.0), taper=1.0)
        tris = acc.finish(coll)
        for ob in coll.objects:
            ob.location.x = OFFS[tag]
            for p in ob.data.polygons:
                p.use_smooth = False
        out.append(tris)
    return out[0]


def shoot(tag, cam, res=(1500, 980)):
    scn = bpy.data.scenes["Boss4Arena"]
    for c in scn.collection.children:
        c.hide_render = not c.name.endswith("_" + tag)
    off = Vector((OFFS[tag], 0, 0))
    cam.location = off + (Vector((24.0, -158.0, 128.0)) if tag == "C" else Vector((18.0, -104.0, 80.0)))
    cam.rotation_euler = (off + Vector((0, 1.0, 20.0 if tag == "C" else 4.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 43 if tag == "C" else 45
    scn.render.resolution_x, scn.render.resolution_y = res
    scn.render.filepath = os.path.join(OUT4, f"Concept_{tag}.png")
    bpy.ops.render.render(write_still=True)


if globals().get("B4_EXPORT"):
    SPOTS.clear()
    build("C", arena_C)
    raise SystemExit
TRIS = {}
for _tag, _fn in (("A", arena_A), ("B", arena_B), ("C", arena_C)):
    TRIS[_tag] = build(_tag, _fn)
_scn = bpy.data.scenes["Boss4Arena"]
try:
    _scn.view_settings.view_transform = "Standard"
except TypeError:
    pass
for _n in ("Boss4_Sun", "Boss4_Cam"):
    if _n in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[_n], do_unlink=True)
_sun = bpy.data.objects.new("Boss4_Sun", bpy.data.lights.new("Boss4_Sun", "SUN"))
_sun.data.energy, _sun.data.color = 2.6, (1.0, 0.95, 0.9)
_sun.rotation_euler = (math.radians(52), 0, math.radians(30))
_scn.collection.objects.link(_sun)
_w = bpy.data.worlds.get("B4_World") or bpy.data.worlds.new("B4_World")
_w.use_nodes = True
_bg = next(n for n in _w.node_tree.nodes if n.type == "BACKGROUND")
_bg.inputs["Color"].default_value = (*lin(hexc("9FBBE0")), 1)
_bg.inputs["Strength"].default_value = 0.75
_scn.world = _w
_cam = bpy.data.objects.new("Boss4_Cam", bpy.data.cameras.new("Boss4_Cam"))
_scn.collection.objects.link(_cam)
_scn.camera = _cam
for _tag in "ABC":
    shoot(_tag, _cam)
for _c in _scn.collection.children:
    _c.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT4, "Boss4Arena_concepts.blend"), copy=True)
print("boss4 arenas", TRIS)
