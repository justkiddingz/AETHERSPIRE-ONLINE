"""
Aetherspire Online - Floor 2 "Mistfen Marsh" adventurers' camp (safe zone, user 2026-12-06).
Same camp rules as Floor 1 (camp_v2.py), swamp mood:
  - Campfire (stone hearth, crossed logs, embers, cooking spit) on a round plank deck, sittable log seats + stump stools
  - Warp waystone (same obelisk, mossy, rune ring + crystal) on its own plank path
  - Tents are replaced by: big thatched STILT HUT with porch + stairs, HAMMOCK lean-to, round DOME hut (bog-hut)
  - Quest board, crates / barrels / sacks, fish-drying rack, weapon rack, lantern posts (teal wisp light)
  - Reed-stake fence (N / S gates) + plank walkways from both gates to the deck
Origin = camp centre on the ground; path runs along Y (gates at +/-Y). Units metres (x 2.85 -> studs).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/camp_marsh.py", encoding="utf-8").read())
Scene "CampMarsh", collection "CampMarsh" (+ "CampMarsh_Preview" = mud ground + sun, not exported).
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["DH_KIT_ONLY"] = True
_ns["CAMP_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), _ns)
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), _ns)

random.seed(2206)
PAL.update({
    "plank": hexc("8B6B4A"), "plankDark": hexc("5F4A33"), "plankLight": hexc("A98A63"), "rope": hexc("C2AD80"),
    "thatch": hexc("C7B26A"), "thatchDark": hexc("9C8848"), "thatchLight": hexc("E0CD84"),
    "mossG": hexc("6E9A52"), "mossDark": hexc("4E7440"), "mud": hexc("5E5238"),
    "clothMoss": hexc("5F8A6A"), "clothOchre": hexc("D2A24A"), "clothTeal": hexc("3FA7B5"),
    "stem": hexc("EFE6CF"), "capTeal": hexc("34C8B8"), "capTealDark": hexc("1F8F86"),
    "fish": hexc("9DB7B2"), "fishDark": hexc("6F8F8A"),
    "wisp": hexc("A8FFF0"),
})
GLOW.update({"wisp"})
COLL, PREVIEW = "CampMarsh", "CampMarsh_Preview"
R_FENCE = 10.5
GATE_HALF = 1.6


def yaw_to(x, y):
    """yaw (deg) that makes local -Y (the door side) face the camp centre from (x, y)"""
    return math.degrees(math.atan2(-x, y))


def M3(M):
    return M.to_3x3().to_4x4()


# ------------------------------------------------------------------ deck + walkways
def deck(k):
    """round plank deck around the hearth + stone collar"""
    n = 30
    for i in range(n):
        a = i * math.tau / n
        for j, (r0, r1) in enumerate(((1.25, 2.6), (2.6, 4.0))):
            rm = (r0 + r1) / 2
            L = r1 - r0 + 0.04
            w = 2 * rm * math.sin(math.pi / n) * 0.92
            k.box("plankLight" if (i + j) % 3 == 0 else "plank", (math.cos(a) * rm, math.sin(a) * rm, 0.1), (L, w, 0.14),
                  rz(math.degrees(a) + random.uniform(-2, 2)), jitter=0.01)
    k.ring("plankDark", (0, 0, 0.0), 4.12, 3.96, 0.2, segs=30)           # rim band
    k.ring("stoneDark", (0, 0, 0.0), 1.32, 1.12, 0.24, segs=16)          # hearth collar
    for i in range(8):                                                   # stilts peeking out below the rim
        a = i * math.tau / 8 + 0.2
        k.box("plankDark", (math.cos(a) * 4.0, math.sin(a) * 4.0, -0.1), (0.22, 0.22, 0.5))


def walkway(k, x0, y0, x1, y1, w=1.7):
    """plank path between two points"""
    d = Vector((x1 - x0, y1 - y0, 0))
    L = d.length
    yaw = math.degrees(math.atan2(d.y, d.x))
    n = int(L / 0.46)
    u = d.normalized()
    for i in range(n):
        c = Vector((x0, y0, 0.07)) + u * (L * (i + 0.5) / n)
        k.box("plankLight" if i % 4 == 1 else "plank", c, (0.43, w, 0.1), rz(yaw + random.uniform(-1.5, 1.5)), jitter=0.008)
    for s in (-1, 1):
        for t in (0.0, 0.5, 1.0):
            c = Vector((x0, y0, 0)) + u * L * t + Vector((-u.y, u.x, 0)) * s * (w / 2 - 0.1)
            k.box("plankDark", (c.x, c.y, -0.05), (0.16, 0.16, 0.32))
        k.box("plankDark", (Vector((x0 + x1, y0 + y1, 0)) / 2 + Vector((-u.y, u.x, 0)) * s * (w / 2 - 0.1) + Vector((0, 0, 0.05))),
              (L, 0.1, 0.1), rz(yaw))


# ------------------------------------------------------------------ seats
def log_seat(k, x, y, yaw):
    """log bench lying on the deck, moss on top"""
    log(k, (x, y, 0.4), 1.6, 0.24, yaw, col="wood")
    for i in range(4):
        a = math.radians(yaw)
        o = random.uniform(-0.6, 0.6)
        k.gem("mossG", (x + math.cos(a) * o, y + math.sin(a) * o, 0.62), (0.2, 0.15, 0.06), segs=6, rings=3)
    for s in (-1, 1):  # wedge stones
        a = math.radians(yaw)
        k.box("stoneDark", (x + math.cos(a) * 0.55 * s, y + math.sin(a) * 0.55 * s, 0.2), (0.22, 0.4, 0.26), rz(yaw + 90), bevel=0.04)


def stump_seat(k, x, y):
    k.cyl("woodLight", (x, y, 0.17), 0.34, 0.42, segs=8, r_top=0.3)
    k.cyl("plankLight", (x, y, 0.58), 0.3, 0.03, segs=8)
    k.ring("wood", (x, y, 0.55), 0.31, 0.2, 0.03, segs=8)
    k.gem("mossG", (x + 0.15, y - 0.1, 0.45), (0.14, 0.12, 0.08), segs=6, rings=3)
    k.gem("capTeal", (x - 0.28, y + 0.08, 0.3), (0.1, 0.1, 0.06), segs=6, rings=3)


# ------------------------------------------------------------------ lanterns
def lantern_post(k, x, y, h=2.2):
    k.box("plankDark", (x, y, h / 2), (0.14, 0.14, h), bevel=0.02)
    k.box("plankDark", (x + 0.22, y, h - 0.04), (0.5, 0.07, 0.07))
    k.box("rope", (x + 0.42, y, h - 0.2), (0.025, 0.025, 0.28))
    k.cyl("iron", (x + 0.42, y, h - 0.55), 0.1, 0.05, segs=6)
    k.cyl("iron", (x + 0.42, y, h - 0.5), 0.12, 0.02, segs=6)
    k.gem("lampglow", (x + 0.42, y, h - 0.38), (0.1, 0.1, 0.13), segs=6, rings=4)
    k.gem("wisp", (x + 0.42, y, h - 0.38), (0.055, 0.055, 0.07), segs=5, rings=3)
    k.cyl("iron", (x + 0.42, y, h - 0.24), 0.12, 0.02, segs=6, r_top=0.03)
    k.box("stone", (x, y, 0.12), (0.4, 0.4, 0.24), bevel=0.04, jitter=0.02)


# ------------------------------------------------------------------ shelters
def thatch_slab(k, M, quad, up, col="thatch", thick=0.16, strips=4, strip_col="thatchDark"):
    """roof slab from a local quad + thickness vector, with straw strips across it"""
    q = [M @ Vector(p) for p in quad]
    k.hexa(col, q, (M.to_3x3() @ Vector(up)).normalized() * thick)
    n = (M.to_3x3() @ Vector(up)).normalized()
    for i in range(1, strips + 1):
        t = i / (strips + 1)
        a = q[0].lerp(q[3], t) + n * (thick + 0.01)
        b = q[1].lerp(q[2], t) + n * (thick + 0.01)
        seg3d(k, strip_col, a, b, 0.07)


def stilt_hut(k, x, y, yaw):
    """big thatched hut on stilts: porch, stairs, glowing windows, steep gable roof; door faces local -Y"""
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R3 = M3(M)
    W, D, FZ, WH, RISE, PORCH = 3.8, 3.2, 1.3, 2.0, 1.7, 1.0
    # stilts + braces
    for sx in (-1, 1):
        for yy in (-D / 2 + 0.15, 0.0, D / 2 - 0.15):
            k.box("plankDark", M @ Vector((sx * (W / 2 - 0.15), yy, FZ / 2)), (0.24, 0.24, FZ + 0.2), R3, bevel=0.02)
        k.box("plank", M @ Vector((sx * (W / 2 - 0.15), 0, 0.45)), (0.08, D, 0.1), R3)
    for sx in (-1, 1):
        seg3d(k, "plank", M @ Vector((sx * (W / 2 - 0.15), -D / 2 + 0.15, 0.2)), M @ Vector((sx * (W / 2 - 0.15), 0.0, FZ - 0.15)), 0.09)
        seg3d(k, "plank", M @ Vector((sx * (W / 2 - 0.15), D / 2 - 0.15, 0.2)), M @ Vector((sx * (W / 2 - 0.15), 0.0, FZ - 0.15)), 0.09)
    # floor + porch
    y0, y1 = -D / 2 - PORCH, D / 2
    n = 12
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + 0.5) / n
        k.box("plankLight" if i % 3 == 0 else "plank", M @ Vector((0, yy, FZ)), (W, (y1 - y0) / n * 0.93, 0.12), R3)
    for xx in (-W / 2 + 0.2, 0.0, W / 2 - 0.2):
        k.box("plankDark", M @ Vector((xx, (y0 + y1) / 2, FZ - 0.12)), (0.14, y1 - y0, 0.14), R3)
    # walls
    k.box("plank", M @ Vector((0, D / 2 - 0.07, FZ + WH / 2)), (W, 0.14, WH), R3)
    for sx in (-1, 1):
        k.box("plankLight", M @ Vector((sx * (W / 2 - 0.07), 0, FZ + WH / 2)), (0.14, D, WH), R3)
    dw = 0.6
    for sx in (-1, 1):
        k.box("plank", M @ Vector((sx * (dw + (W / 2 - dw) / 2), -D / 2 + 0.07, FZ + WH / 2)), (W / 2 - dw, 0.14, WH), R3)
    k.box("plankDark", M @ Vector((0, -D / 2 + 0.07, FZ + WH - 0.16)), (2 * dw + 0.2, 0.18, 0.28), R3)
    k.box("wood", M @ Vector((0, D / 2 - 0.2, FZ + 1.0)), (2 * dw - 0.1, 0.05, 1.8), R3)               # dark interior
    for sx in (-1, 1):
        k.box("plankDark", M @ Vector((sx * (dw + 0.06), -D / 2 + 0.08, FZ + 0.95)), (0.12, 0.2, 1.9), R3)
    for xx in (-1.3, -0.8, 0.8, 1.3):                                                                 # board battens
        k.box("plankDark", M @ Vector((xx, -D / 2 - 0.0, FZ + WH / 2)), (0.07, 0.04, WH - 0.1), R3)
        k.box("plankDark", M @ Vector((xx, D / 2 + 0.0, FZ + WH / 2)), (0.07, 0.04, WH - 0.1), R3)
    # glowing windows on both sides + shutters
    for sx in (-1, 1):
        wp = M @ Vector((sx * (W / 2 - 0.0), 0.2, FZ + 1.2))
        k.box("lampglow", wp, (0.05, 0.62, 0.5), R3)
        for (dy, dz, sy_, sz_) in ((0, 0.3, 0.72, 0.09), (0, -0.3, 0.72, 0.09), (0.34, 0, 0.09, 0.62), (-0.34, 0, 0.09, 0.62)):
            k.box("plankDark", M @ Vector((sx * (W / 2 + 0.01), 0.2 + dy, FZ + 1.2 + dz)), (0.08, sy_, sz_), R3)
        k.box("plankLight", M @ Vector((sx * (W / 2 + 0.05), 0.2 + 0.52, FZ + 1.2)), (0.05, 0.34, 0.55), R3)
    # roof
    eave_z, ridge_z = FZ + WH - 0.1, FZ + WH + RISE
    ov, ry0, ry1 = 0.7, y0 - 0.25, y1 + 0.3
    for s in (-1, 1):
        quad = [(0, ry0, ridge_z), (0, ry1, ridge_z), (s * (W / 2 + ov), ry1, eave_z), (s * (W / 2 + ov), ry0, eave_z)]
        thatch_slab(k, M, quad, (s * RISE, 0, W / 2 + ov), col="thatch" if s > 0 else "thatchLight", thick=0.2, strips=5)
        k.box("thatchDark", M @ Vector((s * (W / 2 + ov), (ry0 + ry1) / 2, eave_z - 0.05)), (0.16, ry1 - ry0, 0.14), R3)  # hem
    for yy in (-D / 2 - 0.02, D / 2 + 0.02):                                                              # gable triangles
        k.prism("plankLight", [(-W / 2 - 0.05, 0), (W / 2 + 0.05, 0), (0, RISE + 0.05)], 0.1,
                M @ basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (0, yy, FZ + WH - 0.1)))
    k.box("wood", M @ Vector((0, (ry0 + ry1) / 2, ridge_z + 0.1)), (0.16, ry1 - ry0 + 0.1, 0.16), R3)
    for s in (-1, 1):                                                                                      # crossed bargeboard horns
        k.box("plankDark", M @ Vector((s * 0.25, ry0 - 0.02, ridge_z + 0.28)), (0.1, 0.1, 1.0), R3 @ Matrix.Rotation(math.radians(-s * 28), 4, "Y"))
    k.gem("wisp", M @ Vector((0, ry0 - 0.05, ridge_z + 0.82)), (0.09, 0.09, 0.12), segs=5, rings=3)
    # porch posts, rails, hanging lantern
    for sx in (-1, 1):
        k.box("plankDark", M @ Vector((sx * (W / 2 - 0.15), y0 + 0.1, FZ + 1.2)), (0.14, 0.14, 2.4), R3)
        k.box("plankDark", M @ Vector((sx * (W / 2 - 0.12), (y0 - D / 2) / 2 - 0.0, FZ + 0.85)), (0.08, PORCH + 0.1, 0.08), R3)
    # stairs down the front
    steps = 5
    for i in range(steps):
        k.box("plank" if i % 2 else "plankLight", M @ Vector((0, y0 - 0.2 - i * 0.36, FZ - 0.25 - i * 0.25)), (1.1, 0.4, 0.1), R3)
    for sx in (-1, 1):
        seg3d(k, "plankDark", M @ Vector((sx * 0.6, y0 + 0.05, FZ - 0.1)), M @ Vector((sx * 0.6, y0 - 0.2 - steps * 0.36, 0.0)), 0.1)
    k.box("rope", M @ Vector((0, y0 + 0.02, FZ + 1.9)), (0.025, 0.025, 0.4), R3)
    k.cyl("iron", M @ Vector((0, y0 + 0.02, FZ + 1.38)), 0.13, 0.04, segs=6)
    k.gem("lampglow", M @ Vector((0, y0 + 0.02, FZ + 1.55)), (0.12, 0.12, 0.16), segs=6, rings=4)
    k.gem("wisp", M @ Vector((0, y0 + 0.02, FZ + 1.55)), (0.06, 0.06, 0.08), segs=5, rings=3)
    # moss clumps on the roof + hanging moss at the eaves
    for _ in range(9):
        s = random.choice((-1, 1))
        t = random.uniform(0.15, 0.9)
        yy = random.uniform(ry0 + 0.3, ry1 - 0.3)
        k.gem("mossG" if random.random() > 0.35 else "mossDark", M @ Vector((s * (W / 2 + ov) * t, yy, ridge_z + (eave_z - ridge_z) * t + 0.2)),
              (0.32, 0.26, 0.08), segs=6, rings=3)
    for _ in range(9):
        s = random.choice((-1, 1))
        yy = random.uniform(ry0 + 0.2, ry1 - 0.2)
        L = random.uniform(0.3, 0.7)
        k.box("mossG", M @ Vector((s * (W / 2 + ov), yy, eave_z - 0.1 - L / 2)), (0.05, 0.05, L), R3)
    # floor-colour banner (murky teal) on a pole beside the stairs
    bp = M @ Vector((-1.6, y0 - 0.2, 0))
    k.box("plankDark", (bp.x, bp.y, 1.4), (0.1, 0.1, 2.8))
    k.box("plankDark", (bp.x, bp.y, 2.7), (0.7, 0.06, 0.06), M3(M))
    k.prism("clothTeal", [(-0.28, 0), (-0.28, -1.15), (0, -0.9), (0.28, -1.15), (0.28, 0)], 0.05,
            M @ basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (-1.6, y0 - 0.2, 2.65)))
    k.gem("gold", (bp.x, bp.y, 2.9), (0.09, 0.09, 0.12), segs=6, rings=4)


def hammock_leanto(k, x, y, yaw):
    """open thatched lean-to with a hammock slung between two posts"""
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R3 = M3(M)
    for xx in (-1.7, 1.7):
        k.box("plankDark", M @ Vector((xx, -0.1, 1.2)), (0.16, 0.16, 2.4), R3, bevel=0.02)
        k.box("plankDark", M @ Vector((xx, 1.5, 0.75)), (0.16, 0.16, 1.5), R3, bevel=0.02)
        seg3d(k, "plank", M @ Vector((xx, -0.1, 2.0)), M @ Vector((xx, 1.5, 1.35)), 0.09)
    thatch_slab(k, M, [(-2.1, -0.55, 2.55), (2.1, -0.55, 2.55), (2.1, 2.0, 1.55), (-2.1, 2.0, 1.55)], (0, 0.35, 1.0), thick=0.18, strips=5)
    k.box("wood", M @ Vector((0, -0.5, 2.52)), (4.3, 0.12, 0.12), R3)
    for _ in range(5):
        t = random.uniform(0.1, 0.9)
        k.gem("mossG", M @ Vector((random.uniform(-1.8, 1.8), -0.3 + 2.3 * t, 2.55 - 1.0 * t + 0.22)), (0.3, 0.24, 0.07), segs=6, rings=3)
    # little deck
    for i in range(7):
        k.box("plankLight" if i % 3 == 1 else "plank", M @ Vector((0, -0.7 + i * 0.4, 0.12)), (3.7, 0.37, 0.1), R3)
    for xx in (-1.55, 1.55):
        k.box("plankDark", M @ Vector((xx, 0.75, 0.03)), (0.14, 2.3, 0.12), R3)
    # hammock: catenary of cloth strips
    n = 10
    prev = None
    for i in range(n + 1):
        t = i / n
        xx = -1.55 + 3.1 * t
        zz = 1.35 - 0.55 * 4 * t * (1 - t)
        p = Vector((xx, 0.5, zz))
        if prev is not None:
            seg3d(k, "clothMoss" if i % 2 else "clothTeal", M @ prev, M @ p, 0.06)
            seg3d(k, "clothMoss" if i % 2 else "clothTeal", M @ (prev + Vector((0, 0.25, 0))), M @ (p + Vector((0, 0.25, 0))), 0.06)
            seg3d(k, "clothMoss" if i % 2 else "clothTeal", M @ (prev - Vector((0, 0.25, 0))), M @ (p - Vector((0, 0.25, 0))), 0.06)
        prev = p
    for i in range(n):  # cloth body between the three edge cords
        t = (i + 0.5) / n
        p = Vector((-1.55 + 3.1 * t, 0.5, 1.35 - 0.55 * 4 * t * (1 - t) - 0.015))
        k.box("clothMoss" if i % 2 else "clothTeal", M @ p, (0.34, 0.5, 0.045), R3 @ Matrix.Rotation(math.radians(-(1 - 2 * t) * 28), 4, "Y"))
    for s in (-1, 1):
        seg3d(k, "rope", M @ Vector((s * 1.62, -0.1, 1.5)), M @ Vector((s * 1.55, 0.5, 1.35)), 0.03)
    k.gem("clothOchre", M @ Vector((-1.0, 0.5, 0.92)), (0.28, 0.2, 0.1), segs=6, rings=3)               # pillow
    # lantern + boots
    k.box("rope", M @ Vector((0, -0.4, 2.2)), (0.025, 0.025, 0.55), R3)
    k.gem("lampglow", M @ Vector((0, -0.4, 1.82)), (0.11, 0.11, 0.15), segs=6, rings=4)
    k.gem("wisp", M @ Vector((0, -0.4, 1.82)), (0.055, 0.055, 0.07), segs=5, rings=3)
    k.box("wood", M @ Vector((1.2, 0.0, 0.3)), (0.3, 0.2, 0.18), R3 @ Matrix.Rotation(0.4, 4, "Z"))


def dome_hut(k, x, y, yaw):
    """round bog-hut on short stilts with a beehive thatch dome, doorway + rope ladder"""
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R3 = M3(M)
    FZ = 0.95
    for i in range(7):
        a = i * math.tau / 7
        k.box("plankDark", M @ Vector((math.cos(a) * 1.25, math.sin(a) * 1.25, FZ / 2)), (0.22, 0.22, FZ + 0.1), R3)
    k.cyl("plank", M @ Vector((0, 0, FZ - 0.08)), 1.65, 0.14, segs=10)
    k.ring("plankDark", M @ Vector((0, 0, FZ - 0.1)), 1.68, 1.5, 0.2, segs=10)
    k.cyl("plankLight", M @ Vector((0, 0, FZ + 0.06)), 1.38, 1.35, segs=10, r_top=1.28)
    # door: dark opening + frame on the -Y side
    k.box("wood", M @ Vector((0, -1.28, FZ + 0.6)), (0.8, 0.12, 1.15), R3)
    for sx in (-1, 1):
        k.box("plankDark", M @ Vector((sx * 0.46, -1.3, FZ + 0.62)), (0.12, 0.2, 1.3), R3)
    k.box("plankDark", M @ Vector((0, -1.3, FZ + 1.28)), (1.04, 0.2, 0.14), R3)
    # round glowing window + wooden bands
    for a in (math.radians(100), math.radians(240)):
        wp = M @ Vector((math.cos(a) * 1.34, math.sin(a) * 1.34, FZ + 0.85))
        k.gem("lampglow", wp, (0.2, 0.2, 0.2), segs=6, rings=4)
    for z in (0.35, 1.0):
        k.ring("plankDark", M @ Vector((0, 0, FZ + z)), 1.37 - z * 0.06, 1.3 - z * 0.06, 0.1, segs=10)
    # thatch dome (stacked cones)
    layers = [(1.95, 1.55, 0.5, "thatch"), (1.62, 1.12, 0.46, "thatchDark"), (1.2, 0.68, 0.44, "thatch"), (0.74, 0.28, 0.4, "thatchDark")]
    z = FZ + 1.3
    for r0, r1, h, col in layers:
        k.cyl(col, M @ Vector((0, 0, z)), r0, h, segs=10, r_top=r1)
        k.ring("thatchLight", M @ Vector((0, 0, z - 0.04)), r0 + 0.04, r0 - 0.1, 0.08, segs=10)
        z += h - 0.08
    k.box("wood", M @ Vector((0, 0, z + 0.3)), (0.08, 0.08, 0.75), R3)
    k.gem("wisp", M @ Vector((0, 0, z + 0.7)), (0.1, 0.1, 0.14), segs=5, rings=3)
    for i in range(5):                                       # mushrooms + moss on the dome
        a = random.uniform(0, math.tau)
        rr, zz = random.uniform(1.0, 1.45), FZ + 1.35 + random.uniform(0.0, 0.35)
        pos = M @ Vector((math.cos(a) * rr, math.sin(a) * rr, zz))
        k.cyl("stem", (pos.x, pos.y, pos.z), 0.04, 0.16, segs=5)
        k.gem("capTeal", (pos.x, pos.y, pos.z + 0.17), (0.14, 0.14, 0.07), segs=6, rings=3)
    for _ in range(5):
        a = random.uniform(0, math.tau)
        k.gem("mossG", M @ Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, FZ + 1.75)), (0.3, 0.25, 0.08), segs=6, rings=3)
    # ladder
    for sx in (-1, 1):
        seg3d(k, "plankDark", M @ Vector((sx * 0.34, -1.62, FZ)), M @ Vector((sx * 0.34, -2.15, 0.0)), 0.07)
    for i in range(4):
        t = (i + 0.5) / 4
        k.box("plank", M @ Vector((0, -1.62 - 0.53 * t, FZ * (1 - t))), (0.7, 0.07, 0.06), R3)
    k.cyl("plankDark", M @ Vector((0, -2.45, 0.0)), 0.55, 0.06, segs=8)   # stepping stone mat


# ------------------------------------------------------------------ props
def barrel(k, x, y):
    k.cyl("woodLight", (x, y, 0), 0.3, 0.78, segs=8, r_top=0.27)
    for z in (0.12, 0.6):
        k.ring("iron", (x, y, z), 0.32, 0.28, 0.06)


def crate(k, x, y, z, s, yaw):
    k.box("plank", (x, y, z + s / 2), (s, s, s), rz(yaw), bevel=0.04)
    for sx in (-1, 1):
        k.box("plankDark", (x + sx * s * 0.42 * math.cos(math.radians(yaw)), y + sx * s * 0.42 * math.sin(math.radians(yaw)), z + s / 2),
              (0.08, s * 1.03, s * 1.03), rz(yaw))


def sack(k, x, y):
    k.gem("clothCream", (x, y, 0.28), (0.3, 0.26, 0.3), segs=7, rings=4)
    k.gem("clothOchre", (x, y, 0.5), (0.1, 0.09, 0.07), segs=5, rings=3)


def drying_rack(k, x, y, yaw):
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R3 = M3(M)
    for sx in (-1, 1):
        k.box("plankDark", M @ Vector((sx * 1.1, 0, 0.9)), (0.14, 0.14, 1.8), R3)
        seg3d(k, "plank", M @ Vector((sx * 1.1, 0.0, 0.15)), M @ Vector((sx * 1.1, 0.55, 0.0)), 0.08)
        seg3d(k, "plank", M @ Vector((sx * 1.1, 0.0, 0.15)), M @ Vector((sx * 1.1, -0.55, 0.0)), 0.08)
    for z in (1.45, 1.0):
        k.box("wood", M @ Vector((0, 0, z)), (2.4, 0.08, 0.08), R3)
    for i in range(6):
        xx = -0.9 + i * 0.36
        z = 1.45 if i % 2 else 1.0
        k.box("rope", M @ Vector((xx, 0, z - 0.1)), (0.02, 0.02, 0.2), R3)
        k.gem("fish" if i % 2 else "fishDark", M @ Vector((xx, 0, z - 0.4)), (0.07, 0.15, 0.3), segs=6, rings=3)
        k.box("fishDark", M @ Vector((xx, 0, z - 0.7)), (0.02, 0.12, 0.12), R3 @ Matrix.Rotation(0.7, 4, "X"))


def mossy_waystone_extras(k, x, y):
    """moss + vines + hanging lantern for the warp obelisk"""
    for i in range(9):
        a = i * math.tau / 9 + 0.3
        k.gem("mossG" if i % 2 else "mossDark", (x + math.cos(a) * 1.15, y + math.sin(a) * 1.15, 0.26), (0.34, 0.26, 0.12), segs=6, rings=3)
    for i in range(5):
        a = i * math.tau / 5 + 0.7
        k.gem("mossG", (x + math.cos(a) * 0.4, y + math.sin(a) * 0.4, 0.3 + 0.35 * (i % 3)), (0.2, 0.17, 0.1), segs=6, rings=3)
    for i in range(4):  # hanging vines from the upper gold band
        a = i * math.tau / 4 + 0.4
        k.box("mossG", (x + math.cos(a) * 0.3, y + math.sin(a) * 0.3, 1.45), (0.04, 0.04, 0.5))


def reed_fence(k):
    circ = math.tau * R_FENCE
    n = int(circ / 0.44)
    for i in range(n):
        a = i * math.tau / n
        x, yv = math.cos(a) * R_FENCE, math.sin(a) * R_FENCE
        if abs(x) < GATE_HALF:
            continue
        h = (1.3 + random.uniform(-0.15, 0.2)) * 1.4
        k.cyl("plankLight" if i % 4 else "plank", (x, yv, 0), 0.17, h, segs=6)
        k.pyramid("plankDark", (x, yv, h), 0.14, 0.3)
        if i % 6 == 0:  # reed bundle lashed beside it
            k.cyl("thatch", (x * 0.97, yv * 0.97, 0), 0.16, h * 0.8, segs=5, r_top=0.05)
    for z in (0.5, 1.2):
        for i in range(36):
            a0, a1 = i * math.tau / 36, (i + 1) * math.tau / 36
            am = (a0 + a1) / 2
            if abs(math.cos(am) * R_FENCE) < GATE_HALF + 0.2:
                continue
            L = 2 * R_FENCE * math.sin(math.pi / 36)
            k.box("rope", (math.cos(am) * (R_FENCE + 0.2), math.sin(am) * (R_FENCE + 0.2), z), (0.07, L + 0.05, 0.07), rz(math.degrees(am)))
    for sy in (-1, 1):  # gate posts with moss caps
        for sx in (-1, 1):
            px, py = sx * (GATE_HALF + 0.1), sy * R_FENCE
            k.box("plankDark", (px, py, 1.5), (0.3, 0.3, 3.0), bevel=0.03)
            k.pyramid("plankLight", (px, py, 3.0), 0.2, 0.3)
            k.gem("mossG", (px, py, 3.0), (0.26, 0.22, 0.08), segs=6, rings=3)
        k.box("rope", (0, sy * R_FENCE, 2.9), (2 * GATE_HALF + 0.3, 0.05, 0.05))
        for t in (-0.9, 0.0, 0.9):
            k.box("mossG", (t, sy * R_FENCE, 2.62), (0.05, 0.05, 0.55))
        lantern_post(k, GATE_HALF + 1.3, sy * (R_FENCE - 0.8), 2.4)
        lantern_post(k, -(GATE_HALF + 1.3), sy * (R_FENCE - 0.8), 2.4)


def build_camp():
    k = Kit("Camp")
    k.anchors = {}
    deck(k)
    campfire(k)
    # seats: three log benches + two stump stools, all on the deck
    seat_pts = []
    for i, ang in enumerate((52, 172, 292)):
        a = math.radians(ang)
        x, y = math.cos(a) * 2.5, math.sin(a) * 2.5
        log_seat(k, x, y, ang + 90)
        seat_pts.append((x, y, 0.63))
    for ang in (100, 232):
        a = math.radians(ang)
        x, y = math.cos(a) * 3.3, math.sin(a) * 3.3
        stump_seat(k, x, y)
        seat_pts.append((x, y, 0.6))
    # walkways: gates -> deck, deck -> waystone
    walkway(k, 0, 4.0, 0, R_FENCE - 0.5)
    walkway(k, 0, -4.0, 0, -(R_FENCE - 0.5))
    walkway(k, -3.9, -1.1, -5.1, -2.6, 1.5)
    # shelters (door faces the fire)
    hx, hy = -5.6, 4.4
    stilt_hut(k, hx, hy, yaw_to(hx, hy))
    lx, ly = 5.4, 5.2
    hammock_leanto(k, lx, ly, yaw_to(lx, ly))
    dx, dy = 6.4, -3.6
    dome_hut(k, dx, dy, yaw_to(dx, dy))
    # waystone + quest board
    crystal = waystone(k, -6.3, -3.6)
    mossy_waystone_extras(k, -6.3, -3.6)
    quest_board(k, 2.9, -7.2, -15)
    # supplies at the north gate (east side), fish rack at the south gate (west side), weapon rack east
    for (x, y) in ((3.2, 8.7), (3.9, 8.9)):
        barrel(k, x, y)
    crate(k, 2.8, 7.7, 0, 0.8, 12)
    crate(k, 3.6, 7.8, 0, 0.65, -18)
    crate(k, 3.1, 7.75, 0.8, 0.55, 30)
    sack(k, 4.8, 8.2)
    sack(k, 4.4, 8.9)
    drying_rack(k, -3.2, -7.4, 8)
    for s in (-1, 1):
        k.box("plankDark", (8.9, 0.9 + s * 0.6, 0.6), (0.1, 0.1, 1.2))
    k.box("plankDark", (8.9, 0.9, 1.1), (0.1, 1.4, 0.1))
    for i in range(3):
        k.box("iron", (8.95, 0.5 + i * 0.4, 0.65), (0.05, 0.06, 1.0))
        k.box("gold", (8.95, 0.5 + i * 0.4, 1.13), (0.05, 0.22, 0.05))
    # lantern posts around the deck
    for ang in (20, 125, 205, 335):
        a = math.radians(ang)
        lantern_post(k, math.cos(a) * 4.7, math.sin(a) * 4.7, 2.2)
    reed_fence(k)
    k.anchors.update({"Campfire": [0, 0, 0.6], "Waystone": list(crystal)})
    for i, p in enumerate(seat_pts):
        k.anchors["Seat%d" % (i + 1)] = list(p)
    return k


scn = bpy.data.scenes.get("CampMarsh") or bpy.data.scenes.new("CampMarsh")
bpy.context.window.scene = scn
coll = reset_collection(COLL)
k = build_camp()
objs = k.finish()
prev = reset_collection(PREVIEW)
gm = bpy.data.materials.get("CM_mud") or bpy.data.materials.new("CM_mud")
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("4A4630")), 1)
gm.diffuse_color = (*lin(hexc("4A4630")), 1)
bpy.ops.mesh.primitive_plane_add(size=34, location=(0, 0, -0.02))
g = bpy.context.active_object
g.name = "CampMarsh_Ground"
g.data.materials.append(gm)
for c in g.users_collection:
    c.objects.unlink(g)
prev.objects.link(g)
sd = bpy.data.lights.new("CampMarsh_Sun", type="SUN")
sd.energy = 3.0
sd.color = (0.85, 0.95, 1.0)
sun = bpy.data.objects.new("CampMarsh_Sun", sd)
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
prev.objects.link(sun)
w = bpy.data.worlds.get("SK_World") or bpy.data.worlds.new("SK_World")
scn.world = w
report("CAMP_MARSH", objs)
print("anchors", {kk: [round(v, 2) for v in vv] for kk, vv in k.anchors.items()})
