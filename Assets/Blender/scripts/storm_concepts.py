"""
Aetherspire Online - Floor 6 "Stormreach Ruins" (Lv 76-90): THREE tone concepts (user 2026-12-07: "let me choose in Blender").
Each has its own shape language, landmarks and sky.
  X  THUNDER CITADEL   - navy / violet: broken gothic towers and arches, lightning, indigo trees, violet crystals
  Y  SKY TEMPLE        - white marble / gold under a bright blue sky, storm far away: colonnades, domes, golden trees
  Z  STORM ENGINE      - teal / copper: an ancient lightning machine, verdigris domes and rings, rods with cyan arcs
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/storm_concepts.py", encoding="utf-8").read(), {})
Renders Assets/Blender/Floor6Storm/Concept_<X|Y|Z>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["CINDER_TAGS"] = ""
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "cinder_concepts.py"), encoding="utf-8").read(), _ns)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor6Storm")
os.makedirs(OUT, exist_ok=True)

PAL.update({
    # X
    "slate": hexc("59607E"), "slateD": hexc("3A3F5C"), "slateL": hexc("8189A8"), "roofV": hexc("453A7A"),
    "bolt": hexc("C9A8FF"), "boltCore": hexc("F4ECFF"), "violet": hexc("9A63FF"), "winV": hexc("B58CFF"),
    "indDeep": hexc("1F2150"), "indDark": hexc("33387A"), "ind": hexc("5058B0"), "indLight": hexc("8C8FE8"),
    "grassX": hexc("4E6E8A"), "pathX": hexc("767C99"), "bannerX": hexc("5B2E91"),
    # Y
    "marble": hexc("E9E4D8"), "marbleD": hexc("BDB6A8"), "marbleL": hexc("FBF8EE"), "goldY": hexc("E8B84A"),
    "roofB": hexc("3F7FC4"), "waterY": hexc("6FD3F0"), "bannerY": hexc("2F6DB5"),
    "autDeep": hexc("A8661A"), "autDark": hexc("D08A22"), "aut": hexc("EDB233"), "autLight": hexc("FFDD72"),
    "grassY": hexc("93B85A"), "pathY": hexc("E6DCC2"),
    # Z
    "copper": hexc("B4693A"), "copperL": hexc("DD9357"), "verd": hexc("3E9C8C"), "verdD": hexc("246B63"), "verdL": hexc("7CD0BC"),
    "stoneZ": hexc("6E6A62"), "stoneZD": hexc("4A4843"), "stoneZL": hexc("938E82"), "arc": hexc("5FF2FF"), "arcCore": hexc("E8FEFF"),
    "tealDeep": hexc("0F3B3A"), "tealDark": hexc("16605A"), "teal": hexc("26948A"), "tealLight": hexc("6FD6B8"),
    "grassZ": hexc("4F6B4A"), "pathZ": hexc("8C7A5E"),
})
GLOW.update({"bolt", "boltCore", "violet", "winV", "waterY", "arc", "arcCore"})


# ---------------------------------------------------------------- shared pieces
def ball(acc, col, c, r, s=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) + Vector(c)
    acc.add(col, bm)


def bolt(acc, rng, top, bottom, r=0.22, col="bolt", core="boltCore"):
    top, bottom = Vector(top), Vector(bottom)
    pts = [top]
    for i in range(1, 8):
        p = top.lerp(bottom, i / 8)
        p += Vector((rng.uniform(-1.6, 1.6), rng.uniform(-0.6, 0.6), rng.uniform(-0.4, 0.4)))
        pts.append(p)
    pts.append(bottom)
    tube(acc, col, pts, [r] * 8 + [r * 0.4], sides=4)
    tube(acc, core, [p + Vector((0, -r, 0)) for p in pts], [r * 0.45] * 8 + [r * 0.2], sides=4)
    j = rng.randint(2, 5)
    b2 = pts[j] + Vector((rng.choice((-1, 1)) * rng.uniform(2, 4), 0, -rng.uniform(1.5, 3.5)))
    tube(acc, col, [pts[j], pts[j].lerp(b2, 0.5) + Vector((rng.uniform(-0.8, 0.8), 0, 0)), b2], [r * 0.6, r * 0.4, 0.02], sides=4)


def tree(acc, rng, x, y, scale, ramp, leaves=80):
    ember_tree(acc, rng, x, y, scale, ramp, leaves)


def ground_cover(acc, rng, tufts, flowers, n=70):
    for k in range(n):
        x, y = rng.uniform(-26, 26), rng.uniform(-14, 34)
        if abs(x) < 3.4:
            continue
        t = Acc("tg")
        if k % 4 == 0:
            flower_patch(t, rng, flowers, n=7, rad=0.7)
        else:
            grass(t, rng, n=26, rad=0.6)
        place(acc, t, x, y, rng.uniform(0.9, 1.5), rng.uniform(0, math.tau), {"leafLight": tufts[0], "leaf": tufts[1], "leafDark": tufts[2]})


def shrub(acc, rng, x, y, s, ramp):
    t = Acc("tb")
    bush(t, rng, r=0.9, leaves=110)
    place(acc, t, x, y, s, rng.uniform(0, math.tau),
          {"leafSun": ramp[4], "leafLight": ramp[3], "leaf": ramp[2], "leafDark": ramp[1], "leafDeep": ramp[0]})


def boulder(acc, rng, x, y, s, cols):
    for k in range(3):
        ball(acc, cols[k % len(cols)], (x + rng.uniform(-0.8, 0.8) * s, y + rng.uniform(-0.5, 0.5) * s, 0.35 * s * (1 - k * 0.2)),
             s * (1 - k * 0.25), (1.2, 1.0, 0.75))


def road(acc, rng, col, col2):
    for i in range(34):
        y = -13 + i * 1.35
        box(acc, col if i % 3 else col2, (rng.uniform(-0.2, 0.2), y, 0.03 + i * 0.0002), (4.4, 1.4, 0.05), rotz=rng.uniform(-0.08, 0.08))


# ---------------------------------------------------------------- X  THUNDER CITADEL
def tower(acc, rng, x, y, H, w, broken=False):
    box(acc, "slate", (x, y, H / 2), (w, w, H), taper=0.86)
    for z in (H * 0.33, H * 0.66):
        box(acc, "slateL", (x, y, z), (w * 1.04, w * 1.04, 0.35))
    for z in (H * 0.2, H * 0.5, H * 0.8):
        box(acc, "winV", (x, y - w * 0.47, z), (w * 0.14, 0.1, w * 0.4))
    if broken:
        for k in range(5):
            box(acc, "slateD", (x + rng.uniform(-0.4, 0.4) * w, y + rng.uniform(-0.3, 0.3) * w, H + rng.uniform(0, 0.8)),
                (w * 0.28, w * 0.28, rng.uniform(0.6, 2.4)), taper=0.5)
    else:
        spun_at(acc, "roofV", x, y, [(w * 0.78, H), (0.0, H + w * 1.6)], segs=4)
        tube(acc, "slateL", [Vector((x, y, H + w * 1.5)), Vector((x, y, H + w * 2.1))], [0.12, 0.04], sides=5)


def pointed_arch(acc, x, y, w, h, t, col="slate", cap="slateL"):
    for s in (-1, 1):
        box(acc, col, (x + s * w / 2, y, h / 2), (t, t, h))
        box(acc, cap, (x + s * w / 2, y, h), (t * 1.2, t * 1.2, 0.4))
        pts = [Vector((x + s * w / 2, y, h)), Vector((x + s * w * 0.34, y, h + w * 0.34)), Vector((x, y, h + w * 0.55))]
        tube(acc, col, pts, [t * 0.55, t * 0.45, t * 0.35], sides=4)


def scene_X(acc, rng):
    # the broken citadel ahead
    pointed_arch(acc, 0, 30, 8.0, 8.0, 2.2)
    for sx in (-1, 1):
        tower(acc, rng, sx * 8.5, 31, 17, 4.6)
        tower(acc, rng, sx * 17, 36, 12, 4.0, broken=True)
        tower(acc, rng, sx * 30, 48, 22, 6.0, broken=sx > 0)
        box(acc, "slateD", (sx * 13, 33.5, 3.5), (6.0, 1.6, 7.0))
        box(acc, "slateD", (sx * 23, 40, 2.5), (9.0, 1.6, 5.0))
        box(acc, "bannerX", (sx * 8.5, 28.5, 9.0), (1.8, 0.1, 6.0))
    tower(acc, rng, 3, 70, 34, 9.0)
    for x, y, H in ((-52, 80, 26), (50, 90, 30), (-24, 100, 22), (28, 110, 26)):
        tower(acc, rng, x, y, H, 7.0, broken=True)
    for i, (x, y) in enumerate(((-11, 9), (11.5, 15), (-13, 21))):  # broken arches along the road
        pointed_arch(acc, x, y, 4.0, 4.0 + i, 0.9, "slateL", "slate")
    for x, y in ((-6, 4), (7, 8), (-18, 14), (17, 6), (9, 22), (-8, 24)):
        cx = x + rng.uniform(-1, 1)
        box(acc, "slateL", (cx, y, 0.45), (rng.uniform(2.2, 3.6), 0.9, 0.9), rotz=rng.uniform(0, 3))  # fallen drums
    for x, y, s in ((-8.5, 15, 1.0), (8.0, 1.5, 0.8), (14, 23, 1.4), (-20, 5, 1.2)):
        for k in range(5):
            crystal(acc, x + rng.uniform(-1, 1) * s, y + rng.uniform(-1, 1) * s, 0, rng.uniform(1.0, 2.8) * s, rng.uniform(0.2, 0.4) * s,
                    "violet" if k % 2 else "winV", (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))
    for sx in (-1, 1):
        for i in range(7):
            tree(acc, rng, sx * rng.uniform(13, 24), -8 + i * 6 + rng.uniform(-2, 2), 2.0 if i % 2 else 1.0,
                 ("indDeep", "indDeep", "indDark", "ind", "indLight"))
        for i in range(8):
            shrub(acc, rng, sx * rng.uniform(5, 18), rng.uniform(-10, 28), rng.uniform(1.0, 1.7), ("indDeep", "indDark", "indDark", "ind", "indLight"))
            boulder(acc, rng, sx * rng.uniform(5, 27), rng.uniform(-9, 30), rng.uniform(0.4, 1.3), ("slate", "slateD", "slateL"))
    bolt(acc, rng, (3, 70, 66), (3, 70, 49), 0.5)
    bolt(acc, rng, (-34, 55, 46), (-30, 48, 23), 0.35)
    bolt(acc, rng, (26, 40, 34), (17, 36, 12.5), 0.28)
    road(acc, rng, "pathX", "slateL")
    ground_cover(acc, rng, ("indLight", "grassX", "indDark"), ("violet", "boltCore"))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- Y  SKY TEMPLE
def column_m(acc, x, y, h, r=0.75, broken=False, rng=None):
    box(acc, "marbleD", (x, y, 0.25), (r * 2.8, r * 2.8, 0.5))
    spun_at(acc, "marble", x, y, [(r, 0.5), (r * 0.82, h), (0.0, h)], segs=10)
    spun_at(acc, "goldY", x, y, [(r * 1.06, 0.5), (r * 1.06, 0.8), (r * 0.9, 0.8)], segs=10)
    if broken:
        spun_at(acc, "marbleL", x + 0.15, y, [(r * 0.8, h), (0.0, h + 0.7)], segs=5)
    else:
        box(acc, "goldY", (x, y, h + 0.15), (r * 2.2, r * 2.2, 0.3))
        box(acc, "marbleL", (x, y, h + 0.55), (r * 2.8, r * 2.8, 0.5))


def dome(acc, x, y, z, r, col="roofB"):
    spun_at(acc, "marble", x, y, [(r * 1.08, z - 0.6), (r * 1.08, z), (0.0, z)], segs=14)
    spun_at(acc, col, x, y, [(r, z), (r * 0.92, z + r * 0.45), (r * 0.62, z + r * 0.8), (r * 0.2, z + r), (0.0, z + r * 1.02)], segs=14)
    tube(acc, "goldY", [Vector((x, y, z + r * 0.98)), Vector((x, y, z + r * 1.7))], [0.22, 0.03], sides=6)
    ball(acc, "goldY", (x, y, z + r * 1.3), 0.36)


def scene_Y(acc, rng):
    # the temple on its steps
    for k in range(5):
        box(acc, "marbleD" if k % 2 else "marble", (0, 31 + k * 0.9, 0.35 + k * 0.7), (24 - k * 1.4, 12 - k * 0.6, 0.7))
    for x in (-9, -5.4, 5.4, 9):
        spun_at(acc, "marble", x, 32.5, [(0.8, 3.5), (0.66, 11.5), (0.0, 11.5)], segs=10)
        box(acc, "goldY", (x, 32.5, 11.65), (2.0, 2.0, 0.35))
    box(acc, "marbleL", (0, 32.5, 12.5), (21.5, 2.8, 1.4))
    bm = bmesh.new()
    a, b, c = (-11.0, 31.2, 13.2), (11.0, 31.2, 13.2), (0.0, 31.2, 17.0)
    bm.faces.new([bm.verts.new(p) for p in (a, b, c)])
    acc.add("marble", bm)
    tube(acc, "goldY", [Vector(a), Vector(c), Vector(b)], [0.28, 0.28, 0.28], sides=5)
    ball(acc, "goldY", (0, 31.0, 14.6), 0.9, (1, 0.35, 1))
    dome(acc, 0, 39, 14.0, 6.5)
    for sx in (-1, 1):
        dome(acc, sx * 20, 45, 9.0, 3.6)
        box(acc, "marble", (sx * 20, 45, 4.2), (7.0, 7.0, 8.4), taper=0.92)
        for i in range(5):  # colonnade down the road, some broken
            br = (i + (sx > 0)) % 3 == 0
            column_m(acc, sx * 6.2, -1 + i * 6.0, rng.uniform(2.2, 3.4) if br else 6.2, 0.6, br)
        box(acc, "marbleL", (sx * 6.2, 14.0, 7.55), (1.4, 8.0, 0.55))
        box(acc, "bannerY", (sx * 5.4, 14.0, 5.3), (0.1, 2.0, 3.8))
        # aqueduct in the distance with water
        for i in range(7):
            x = sx * (28 + i * 8)
            box(acc, "marbleD", (x, 70 + i * 3, 7), (2.4, 2.4, 14))
            box(acc, "marble", (x + sx * 4, 71.5 + i * 3, 14.4), (8.6, 3.0, 1.4), rotz=sx * 0.36)
        for k in range(3):
            box(acc, "waterY", (sx * 14.5, 24 + k * 0.5, 0.1 + k * 0.001), (5.0 - k, 5.0 - k, 0.08), rotz=0.2 * k)
    for x, y in ((-10, 6), (10.5, 20), (-12, 25)):
        box(acc, "marble", (x, y, 0.5), (3.4, 1.0, 1.0), rotz=rng.uniform(0, 3))
    for x, y, H in ((-62, 100, 24), (58, 110, 30), (-20, 130, 20)):
        spire(acc, rng, x, y, H, H * 0.5, "marbleD", "marble", seam=False)
    for sx in (-1, 1):
        for i in range(7):
            tree(acc, rng, sx * rng.uniform(13, 25), -8 + i * 6 + rng.uniform(-2, 2), 2.0 if i % 2 else 1.0,
                 ("autDeep", "autDeep", "autDark", "aut", "autLight"))
        for i in range(8):
            shrub(acc, rng, sx * rng.uniform(8, 20), rng.uniform(-10, 28), rng.uniform(1.0, 1.7), ("autDeep", "autDark", "autDark", "aut", "autLight"))
            boulder(acc, rng, sx * rng.uniform(8, 27), rng.uniform(-9, 30), rng.uniform(0.4, 1.2), ("marble", "marbleD", "marbleL"))
    bolt(acc, rng, (-58, 100, 56), (-62, 100, 24), 0.45)  # the storm is still far off
    road(acc, rng, "pathY", "marble")
    ground_cover(acc, rng, ("grassY", "grassY", "autDark"), ("marbleL", "waterY", "autLight"))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- Z  STORM ENGINE
def torus(acc, col, c, r, t, tilt=0.0, yaw=0.0, n=30):
    m = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")
    pts = [Vector(c) + m @ Vector((math.cos(i * math.tau / n) * r, 0, math.sin(i * math.tau / n) * r)) for i in range(n + 1)]
    tube(acc, col, pts, [t] * len(pts), sides=6)


def rod(acc, rng, x, y, H, s=1.0):
    spun_at(acc, "stoneZD", x, y, [(1.2 * s, 0), (0.8 * s, 1.0 * s), (0.0, 1.0 * s)], segs=8)
    tube(acc, "copper", [Vector((x, y, 0.8 * s)), Vector((x, y, H))], [0.34 * s, 0.14 * s], sides=7)
    for k in range(3):
        torus(acc, "copperL", (x, y, H * (0.45 + k * 0.17)), (0.9 - k * 0.2) * s, 0.12 * s, math.pi / 2, 0, 14)
    ball(acc, "arc", (x, y, H + 0.4 * s), 0.55 * s)
    ball(acc, "arcCore", (x, y - 0.45 * s, H + 0.4 * s), 0.24 * s)


def scene_Z(acc, rng):
    # the engine: a great verdigris hall with rings turning round a core
    spun_at(acc, "stoneZ", 0, 40, [(15, 0), (14, 3), (11, 3.4), (0.0, 3.4)], segs=14)
    spun_at(acc, "stoneZL", 0, 40, [(9, 3.4), (8, 6.5), (0.0, 6.5)], segs=14)
    ball(acc, "arc", (0, 40, 15), 2.6)
    ball(acc, "arcCore", (0, 37.6, 15), 1.2)
    tube(acc, "copper", [Vector((0, 40, 6)), Vector((0, 40, 12.6))], [1.5, 0.8], sides=8)
    torus(acc, "copperL", (0, 40, 15), 8.6, 0.55, 0.0, 0.0, 40)
    torus(acc, "verd", (0, 40, 15), 6.6, 0.42, math.radians(55), math.radians(25), 36)
    torus(acc, "copper", (0, 40, 15), 4.8, 0.34, math.radians(-40), math.radians(-30), 30)
    for k in range(16):
        a = k * math.tau / 16
        box(acc, "copper", (math.cos(a) * 9.4, 40, 15 + math.sin(a) * 9.4), (1.0, 1.0, 1.0), roty=-a)
    for sx in (-1, 1):
        spun_at(acc, "stoneZ", sx * 17, 40, [(4.6, 0), (4.2, 9), (0.0, 9)], segs=10)
        spun_at(acc, "verd", sx * 17, 40, [(5.0, 9), (4.4, 11.5), (2.6, 13.3), (0.0, 14)], segs=10)
        torus(acc, "copperL", (sx * 17, 40, 9.1), 4.9, 0.3, math.pi / 2, 0, 20)
        rod(acc, rng, sx * 17, 40, 21, 1.0)
        for i in range(4):  # lightning rods along the road
            rod(acc, rng, sx * 6.4, 0 + i * 7.0, 5.6, 0.6)
        # copper conduit pipes
        tube(acc, "verdD", [Vector((sx * 17, 36, 2.0)), Vector((sx * 11, 28, 1.0)), Vector((sx * 9.5, 12, 0.9)), Vector((sx * 10, -8, 0.9))],
             [0.9] * 4, sides=8)
        for y in (30, 20, 10, 0):
            torus(acc, "copper", (sx * (9.6 if y < 28 else 11.8), y, 0.9), 1.1, 0.2, 0.0, 0.0, 14)
        for x, y, H in ((sx * 34, 60, 18), (sx * 55, 90, 26), (sx * 24, 100, 20)):
            spun_at(acc, "stoneZD", x, y, [(6, 0), (5, H), (0.0, H)], segs=8)
            spun_at(acc, "verdD", x, y, [(5.6, H), (3.4, H + 3.6), (0.0, H + 4.6)], segs=10)
    # half-buried giant gear
    torus(acc, "copper", (-14.5, 17, 0.6), 4.6, 0.8, math.radians(12), math.radians(35), 24)
    for k in range(12):
        a = k * math.tau / 12
        if math.sin(a) > -0.15:
            m = Matrix.Rotation(math.radians(35), 3, "Z") @ Matrix.Rotation(math.radians(12), 3, "X")
            p = Vector((-14.5, 17, 0.6)) + m @ Vector((math.cos(a) * 5.6, 0, math.sin(a) * 5.6))
            box(acc, "copperL", tuple(p), (1.2, 1.4, 1.2), rotz=math.radians(35), roty=-a)
    for sx in (-1, 1):
        for i in range(7):
            tree(acc, rng, sx * rng.uniform(14, 25), -8 + i * 6 + rng.uniform(-2, 2), 2.0 if i % 2 else 1.0,
                 ("tealDeep", "tealDeep", "tealDark", "teal", "tealLight"))
        for i in range(8):
            shrub(acc, rng, sx * rng.uniform(4.5, 20), rng.uniform(-10, 28), rng.uniform(1.0, 1.7), ("tealDeep", "tealDark", "tealDark", "teal", "tealLight"))
            boulder(acc, rng, sx * rng.uniform(5, 27), rng.uniform(-9, 30), rng.uniform(0.4, 1.3), ("stoneZ", "stoneZD", "stoneZL"))
    bolt(acc, rng, (0, 40, 52), (0, 40, 24.5), 0.45, "arc", "arcCore")
    bolt(acc, rng, (-20, 40, 36), (-17, 40, 22), 0.25, "arc", "arcCore")
    for sx in (-1, 1):
        tube(acc, "arc", [Vector((sx * 6.4, 7, 6.0)), Vector((sx * 6.9, 10.5, 5.2)), Vector((sx * 6.2, 12, 6.4)), Vector((sx * 6.4, 14, 6.0))],
             [0.09] * 4, sides=4)
    road(acc, rng, "pathZ", "stoneZL")
    ground_cover(acc, rng, ("tealLight", "grassZ", "tealDark"), ("arc", "copperL"))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- M  THUNDER CITADEL + STORM ENGINE (user: "mix A and C")
def scene_M(acc, rng):
    INDIGO = ("indDeep", "indDeep", "indDark", "ind", "indLight")
    TEAL = ("tealDeep", "tealDeep", "tealDark", "teal", "tealLight")
    # the engine stands in the broken keep: plinth, core and three rings
    spun_at(acc, "slateD", 0, 40, [(13, 0), (12, 2.6), (9.5, 3.0), (0.0, 3.0)], segs=14)
    spun_at(acc, "slate", 0, 40, [(8, 3.0), (7, 5.6), (0.0, 5.6)], segs=14)
    tube(acc, "copper", [Vector((0, 40, 5.4)), Vector((0, 40, 13.6))], [1.5, 0.8], sides=8)
    ball(acc, "arc", (0, 40, 16), 2.5)
    ball(acc, "arcCore", (0, 37.7, 16), 1.15)
    torus(acc, "copperL", (0, 40, 16), 9.2, 0.6, 0.0, 0.0, 44)
    torus(acc, "verd", (0, 40, 16), 7.0, 0.44, math.radians(55), math.radians(25), 36)
    torus(acc, "copper", (0, 40, 16), 5.0, 0.36, math.radians(-40), math.radians(-30), 30)
    for k in range(16):
        a = k * math.tau / 16
        box(acc, "copper", (math.cos(a) * 10.0, 40, 16 + math.sin(a) * 10.0), (1.05, 1.05, 1.05), roty=-a)
    for sx in (-1, 1):
        tower(acc, rng, sx * 14, 36, 17, 5.0)
        torus(acc, "copperL", (sx * 14, 36, 11.5), 3.7, 0.28, math.pi / 2, 0, 18)
        tower(acc, rng, sx * 23, 42, 12, 4.4, broken=True)
        tower(acc, rng, sx * 34, 52, 22, 6.0, broken=sx > 0)
        box(acc, "slateD", (sx * 18.5, 40, 3.5), (6.0, 1.6, 7.0))
        box(acc, "slateD", (sx * 28.5, 46, 2.5), (8.0, 1.6, 5.0))
        box(acc, "bannerX", (sx * 14, 33.4, 7.5), (1.9, 0.1, 5.6))
        for i in range(4):                      # lightning rods line the road
            rod(acc, rng, sx * 6.4, 1 + i * 7.0, 5.6, 0.6)
        tube(acc, "verdD", [Vector((sx * 13, 34, 1.6)), Vector((sx * 10, 26, 0.9)), Vector((sx * 9.6, 10, 0.9)), Vector((sx * 10.2, -8, 0.9))],
             [0.75] * 4, sides=8)
        for y in (28, 19, 10, 1):
            torus(acc, "copper", (sx * 9.7, y, 0.9), 0.95, 0.18, 0.0, 0.0, 14)
    for x, y, H in ((-54, 82, 26), (52, 92, 30), (-24, 100, 22), (28, 108, 26), (4, 96, 36)):
        tower(acc, rng, x, y, H, 7.0, broken=x != 4)
    for x, y, h in ((-13.5, 9, 4.0), (14, 17, 5.2)):
        pointed_arch(acc, x, y, 4.0, h, 0.9, "slateL", "slate")
    torus(acc, "copper", (-16.5, 21, 0.6), 4.0, 0.7, math.radians(12), math.radians(35), 22)  # half-buried gear
    for k in range(12):
        a = k * math.tau / 12
        if math.sin(a) > -0.15:
            m = Matrix.Rotation(math.radians(35), 3, "Z") @ Matrix.Rotation(math.radians(12), 3, "X")
            q = Vector((-16.5, 21, 0.6)) + m @ Vector((math.cos(a) * 4.9, 0, math.sin(a) * 4.9))
            box(acc, "copperL", tuple(q), (1.05, 1.25, 1.05), rotz=math.radians(35), roty=-a)
    for x, y, s in ((-8, 15, 1.0), (8.0, 1.5, 0.8), (14.5, 25, 1.4), (-21, 4, 1.2)):
        for k in range(5):
            crystal(acc, x + rng.uniform(-1, 1) * s, y + rng.uniform(-1, 1) * s, 0, rng.uniform(1.0, 2.8) * s, rng.uniform(0.2, 0.4) * s,
                    "violet" if k % 2 else "winV", (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))
    for x, y in ((-6, 3), (7, 9), (-18, 14), (17, 5)):
        box(acc, "slateL", (x, y, 0.45), (rng.uniform(2.2, 3.4), 0.9, 0.9), rotz=rng.uniform(0, 3))
    for sx in (-1, 1):
        for i in range(7):
            tree(acc, rng, sx * rng.uniform(14, 25), -8 + i * 6 + rng.uniform(-2, 2), 2.0 if i % 2 else 1.0,
                 TEAL if (i + (sx > 0)) % 3 == 0 else INDIGO)
        for i in range(8):
            shrub(acc, rng, sx * rng.uniform(5, 19), rng.uniform(-10, 28), rng.uniform(1.0, 1.7), TEAL if i % 3 == 0 else INDIGO)
            boulder(acc, rng, sx * rng.uniform(5, 27), rng.uniform(-9, 30), rng.uniform(0.4, 1.3), ("slate", "slateD", "slateL"))
    bolt(acc, rng, (0, 40, 56), (0, 40, 26.2), 0.5, "arc", "arcCore")
    bolt(acc, rng, (-36, 55, 48), (-34, 52, 31), 0.35)
    bolt(acc, rng, (28, 42, 36), (23, 42, 13), 0.28)
    for sx in (-1, 1):
        tube(acc, "arc", [Vector((sx * 6.4, 8, 6.0)), Vector((sx * 6.9, 11.5, 5.2)), Vector((sx * 6.2, 13, 6.4)), Vector((sx * 6.4, 15, 6.0))],
             [0.09] * 4, sides=4)
    road(acc, rng, "pathX", "slateL")
    ground_cover(acc, rng, ("indLight", "grassX", "tealDark"), ("violet", "arc"))
    person(acc, 0.6, -6.0)


VIEW = dict(cam_loc=(0, -25, 13.0), cam_tgt=(0, 20, 7.0))
for _tag in globals().get("STORM_TAGS", "XYZ"):
    if _tag == "X":
        vignette("X", scene_X, "2B2A52", "414A68", (math.radians(55), 0, math.radians(30)), (0.72, 0.76, 1.0), 2.8, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=1.0, lamps=(((0, 27, 6), (0.55, 0.35, 1.0), 5000), ((-8, 14, 3), (0.55, 0.35, 1.0), 900),
                                                     ((12, 22, 3), (0.55, 0.35, 1.0), 1200)))
    elif _tag == "Y":
        vignette("Y", scene_Y, "9CCBF2", "A9B27C", (math.radians(50), 0, math.radians(-38)), (1.0, 0.93, 0.78), 3.2, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=0.75, lamps=())
    elif _tag == "M":
        vignette("M", scene_M, "333463", "46506A", (math.radians(55), 0, math.radians(-32)), (0.82, 0.84, 1.0), 3.4, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=1.15, lamps=(((0, 33, 16), (0.3, 0.9, 1.0), 9000), ((-14, 28, 5), (0.55, 0.35, 1.0), 2500),
                                                      ((14, 26, 5), (0.55, 0.35, 1.0), 2500), ((-6, 8, 6), (0.3, 0.9, 1.0), 700),
                                                      ((6, 15, 6), (0.3, 0.9, 1.0), 700)))
    else:
        vignette("Z", scene_Z, "35545A", "55604A", (math.radians(58), 0, math.radians(-34)), (1.0, 0.86, 0.68), 2.9, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=0.95, lamps=(((0, 33, 15), (0.3, 0.9, 1.0), 9000), ((-6, 7, 6), (0.3, 0.9, 1.0), 600),
                                                     ((6, 14, 6), (0.3, 0.9, 1.0), 600)))
