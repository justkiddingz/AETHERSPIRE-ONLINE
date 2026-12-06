"""
Aetherspire Online - Floor 2 boss arena "The Sunken Maw" (Bogmaw lair), preview for the user (2026-12-06).
Arena = 140 x 140 studs square (same size as the Floor 1 World Tree arena, radius 69 studs) = 49.1 m. Origin = arena centre on the
ground; the bridge enters at -Y (south), 16 studs (5.6 m) wide. Units metres (x 2.85 -> studs).
Layout: central bog pit (the Bogmaw's lair, rune ring, stone rim), a half-sunk ribcage + skull on the north rim of the pit, 4 mud
geysers, 4 broken pillars in the corners, entrance landing with lantern posts + stepping-stone path, dead trees / reeds / glow
mushrooms / boulders round the edge. The middle (inner 97 x 97 studs) stays OPEN and flat for dodging boss skills; every prop sits in the border band behind an invisible wall.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/boss2_arena.py", encoding="utf-8").read())
Scene "Boss2Arena": collection "Boss2Arena" (the props), "Boss2Arena_Preview" (mud ground, edge lines, scale refs - not exported).
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["DH_KIT_ONLY"] = True
_ns["CAMP_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), _ns)
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), _ns)

random.seed(2207)
PAL.update({
    "plank": hexc("8B6B4A"), "plankDark": hexc("5F4A33"), "plankLight": hexc("A98A63"), "rope": hexc("C2AD80"),
    "mossG": hexc("6E9A52"), "mossDark": hexc("4E7440"), "mud": hexc("5E5238"), "mudDark": hexc("3F3826"),
    "dead": hexc("6F6757"), "deadDark": hexc("4A443A"), "deadLight": hexc("9A917C"),
    "bone": hexc("D9D2BC"), "boneDark": hexc("A8A08A"),
    "reed": hexc("8FA05A"), "reedDark": hexc("5E7040"), "cattail": hexc("6B4A2E"),
    "pool": hexc("1B4D5A"), "poolLight": hexc("2A7A86"), "lily": hexc("5E9A5A"),
    "capTeal": hexc("34C8B8"), "capTealDark": hexc("1F8F86"), "stem": hexc("EFE6CF"),
    "wisp": hexc("A8FFF0"), "rune": hexc("5FE8FF"), "eye": hexc("8FFFE8"),
})
GLOW.update({"wisp", "rune", "eye", "capTeal"})
COLL, PREVIEW = "Boss2Arena", "Boss2Arena_Preview"
H = 24.55  # half side (m): 140 studs / 2.85 / 2
INNER = 17.0  # half side of the OPEN fight area (m) = 60 studs = the Boss-1 WAKE radius, so the wake circle touches all 4 walls equally (user 2026-12-06); props live only in the band outside it, behind an invisible wall


def M3(M):
    return M.to_3x3().to_4x4()


def lantern_post(k, x, y, h=2.4):
    k.box("plankDark", (x, y, h / 2), (0.16, 0.16, h), bevel=0.02)
    k.box("plankDark", (x + 0.24, y, h - 0.04), (0.55, 0.08, 0.08))
    k.box("rope", (x + 0.46, y, h - 0.2), (0.03, 0.03, 0.3))
    k.cyl("iron", (x + 0.46, y, h - 0.58), 0.11, 0.05, segs=6)
    k.cyl("iron", (x + 0.46, y, h - 0.53), 0.13, 0.02, segs=6)
    k.gem("wisp", (x + 0.46, y, h - 0.4), (0.1, 0.1, 0.13), segs=6, rings=4)
    k.cyl("iron", (x + 0.46, y, h - 0.26), 0.13, 0.02, segs=6, r_top=0.03)
    k.box("stone", (x, y, 0.13), (0.45, 0.45, 0.26), bevel=0.04, jitter=0.02)


def boulder(k, x, y, s, moss=True, col=None):
    col = col or random.choice(("stone", "stoneDark", "stone"))
    yaw = random.uniform(0, 90)
    k.box(col, (x, y, s * 0.32), (s * random.uniform(0.9, 1.3), s * random.uniform(0.8, 1.2), s * random.uniform(0.6, 0.85)), rz(yaw), bevel=s * 0.12, jitter=s * 0.12)
    if s > 0.9 and random.random() < 0.6:
        k.box(col, (x + random.uniform(-0.3, 0.3) * s, y + random.uniform(-0.3, 0.3) * s, s * 0.7), (s * 0.55, s * 0.5, s * 0.45), rz(yaw + 30), bevel=s * 0.08, jitter=s * 0.08)
    if moss:
        k.gem("mossG", (x + random.uniform(-0.15, 0.15) * s, y + random.uniform(-0.15, 0.15) * s, s * 0.6), (s * 0.5, s * 0.45, s * 0.12), segs=6, rings=3)


def reed_clump(k, x, y, n=7, h=1.8):
    for i in range(n):
        a = random.uniform(0, math.tau)
        d = random.uniform(0, 0.35)
        bx, by = x + math.cos(a) * d, y + math.sin(a) * d
        hh = h * random.uniform(0.7, 1.15)
        lean = Vector((random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35), 0))
        top = Vector((bx, by, hh)) + lean
        seg3d(k, "reed" if i % 3 else "reedDark", (bx, by, 0), top, 0.05)
        if i % 4 == 0:
            seg3d(k, "cattail", top - Vector((0, 0, 0.02)), top + Vector((0, 0, 0.3)).normalized() * 0.3 + lean * 0.1, 0.09)


def mushrooms(k, x, y, n=4, big=1.0):
    for i in range(n):
        a = random.uniform(0, math.tau)
        d = random.uniform(0.1, 0.55) * big
        mx, my = x + math.cos(a) * d, y + math.sin(a) * d
        r = random.uniform(0.1, 0.22) * big
        hh = random.uniform(0.15, 0.4) * big
        k.cyl("stem", (mx, my, 0), r * 0.35, hh, segs=5, r_top=r * 0.28)
        k.gem("capTeal" if i % 2 == 0 else "capTealDark", (mx, my, hh), (r, r, r * 0.55), segs=6, rings=3)


def dead_tree(k, x, y, s=1.0):
    h = random.uniform(4.2, 6.0) * s
    lean = Vector((random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), 0))
    k.cyl("dead", (x, y, 0), 0.55 * s, h * 0.55, segs=7, r_top=0.4 * s)
    mid = Vector((x, y, h * 0.55))
    top = mid + Vector((0, 0, h * 0.45)) + lean
    seg3d(k, "dead", mid, top, 0.5 * s)
    seg3d(k, "deadDark", mid + Vector((0, 0, 0.3)), top - Vector((0, 0, 0.3)), 0.22 * s)
    for i in range(3 + random.randint(0, 2)):  # bare branches
        t = random.uniform(0.25, 0.95)
        base = mid.lerp(top, t)
        a = random.uniform(0, math.tau)
        L = random.uniform(1.2, 2.4) * s
        tip = base + Vector((math.cos(a) * L, math.sin(a) * L, random.uniform(0.3, 1.2) * s))
        seg3d(k, "dead", base, tip, 0.2 * s)
        sub = tip + Vector((math.cos(a + 0.7) * L * 0.4, math.sin(a + 0.7) * L * 0.4, 0.5 * s))
        seg3d(k, "deadDark", tip, sub, 0.1 * s)
    for i in range(4):  # roots
        a = i * math.tau / 4 + random.uniform(-0.3, 0.3)
        seg3d(k, "deadDark", (x, y, 0.5 * s), (x + math.cos(a) * 1.3 * s, y + math.sin(a) * 1.3 * s, 0.0), 0.28 * s)
    for i in range(3):  # hanging moss
        k.gem("mossG", (x + random.uniform(-0.6, 0.6) * s, y + random.uniform(-0.6, 0.6) * s, h * random.uniform(0.45, 0.8)), (0.35 * s, 0.3 * s, 0.5 * s), segs=5, rings=3)


def pillar(k, x, y, h=6.0, yaw=0.0):
    """broken swamp pillar: stacked drums, one slipped, moss + vines, glowing mushrooms + wisp at the foot"""
    k.box("stoneDark", (x, y, 0.2), (2.2, 2.2, 0.4), rz(yaw), bevel=0.06)
    z = 0.4
    n = 4
    for i in range(n):
        dh = h / n
        off = Vector((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), 0)) * (i + 1) * 0.5
        k.cyl("stone" if i % 2 else "stoneDark", (x + off.x, y + off.y, z), 0.85 - i * 0.03, dh, segs=8, rot=math.radians(yaw))
        k.ring("stoneDark", (x + off.x, y + off.y, z + dh - 0.06), 0.92 - i * 0.03, 0.8 - i * 0.03, 0.1, segs=8, rot=math.radians(yaw))
        k.gem("mossG", (x + off.x + 0.5, y + off.y - 0.2, z + dh * 0.5), (0.3, 0.3, 0.18), segs=6, rings=3)
        z += dh
    # broken top: jagged shards
    for i in range(3):
        a = i * 2.1 + yaw
        k.box("stone", (x + math.cos(a) * 0.35, y + math.sin(a) * 0.35, z + 0.25), (0.35, 0.3, 0.55 + 0.25 * i), rz(math.degrees(a)), bevel=0.04, jitter=0.05)
    # fallen drum
    ax = yaw + 110
    fx, fy = x + math.cos(math.radians(ax)) * 2.2, y + math.sin(math.radians(ax)) * 2.2
    k.box("stone", (fx, fy, 0.42), (1.5, 0.95, 0.85), rz(ax + 40), bevel=0.12, jitter=0.05)
    k.gem("mossG", (fx, fy, 0.82), (0.55, 0.4, 0.1), segs=6, rings=3)
    for i in range(5):  # vines
        a = i * math.tau / 5
        seg3d(k, "mossDark", (x + math.cos(a) * 0.82, y + math.sin(a) * 0.82, z - 0.1), (x + math.cos(a) * 0.86, y + math.sin(a) * 0.86, z - 1.6 - random.random() * 1.4), 0.06)
    mushrooms(k, x + 1.2, y - 0.8, 5)
    k.gem("wisp", (x + 0.2, y + 0.1, z + 1.3), (0.2, 0.2, 0.26), segs=6, rings=4)
    k.gem("wisp", (x - 0.6, y + 0.4, z + 0.8), (0.1, 0.1, 0.13), segs=5, rings=3)


def vent(k, x, y):
    """mud geyser vent: FLAT decal-like plate (walkable, marks where the Bog Geyser skill erupts)"""
    k.cyl("mud", (x, y, 0), 2.2, 0.06, segs=12, r_top=1.9)
    k.ring("stoneDark", (x, y, 0.04), 1.7, 1.25, 0.06, segs=10)
    k.cyl("mudDark", (x, y, 0.06), 1.25, 0.03, segs=10)
    k.gem("poolLight", (x, y, 0.1), (0.95, 0.95, 0.03), segs=8, rings=3)
    k.gem("rune", (x, y, 0.12), (0.4, 0.4, 0.03), segs=6, rings=3)
    for i in range(6):
        a = i * math.tau / 6
        k.box("stone" if i % 2 else "stoneDark", (x + math.cos(a) * 2.0, y + math.sin(a) * 2.0, 0.04), (0.5, 0.42, 0.08), rz(math.degrees(a) + random.uniform(-15, 15)), bevel=0.02, jitter=0.01)


def pit(k):
    """the lair: stone-rimmed bog pool, rune ring, lily pads, reeds"""
    R = 7.0  # flat painted lair: no raised rim, nothing to bump into (walkable)
    k.cyl("mudDark", (0, 0, 0), R + 1.2, 0.05, segs=26, r_top=R + 0.8)
    k.cyl("pool", (0, 0, 0.05), R - 0.2, 0.03, segs=26)
    k.cyl("poolLight", (0, 0, 0.08), R * 0.62, 0.02, segs=20)
    # rim stones
    n = 30
    for i in range(n):
        a = i * math.tau / n + random.uniform(-0.04, 0.04)
        r = R + random.uniform(0.0, 0.5)
        s = random.uniform(0.9, 1.5)
        k.box("stone" if i % 3 else "stoneDark", (math.cos(a) * r, math.sin(a) * r, 0.05), (s, 0.85, 0.1), rz(math.degrees(a) + 90), bevel=0.02, jitter=0.01)
        if i % 4 == 0:
            k.gem("mossG", (math.cos(a) * r, math.sin(a) * r, 0.1), (0.5, 0.35, 0.03), segs=6, rings=3)
    # rune dashes around the pit (glowing)
    for i in range(14):
        a = i * math.tau / 14 + 0.12
        r = R + 2.3
        k.box("rune", (math.cos(a) * r, math.sin(a) * r, 0.08), (0.14, 1.5, 0.04), rz(math.degrees(a) + 90))
        k.box("stoneDark", (math.cos(a) * r, math.sin(a) * r, 0.03), (0.4, 1.8, 0.05), rz(math.degrees(a) + 90))
    # lily pads + bubbles
    for i in range(14):
        a = random.uniform(0, math.tau)
        d = random.uniform(1.5, R - 0.8)
        k.cyl("lily", (math.cos(a) * d, math.sin(a) * d, 0.1), random.uniform(0.3, 0.55), 0.02, segs=7)
    for i in range(5):
        a = random.uniform(0, math.tau)
        d = random.uniform(0.5, R - 2)
        k.gem("wisp", (math.cos(a) * d, math.sin(a) * d, 0.5 + random.random() * 0.8), (0.07, 0.07, 0.09), segs=5, rings=3)


def ribcage(k, cx, cy, yaw):
    """half-sunk giant ribcage on the north rim of the pit + skull; faces the pit"""
    M = Matrix.Translation(Vector((cx, cy, 0))) @ rz(yaw) @ Matrix.Scale(0.78, 4)
    for i in range(7):
        y0 = (i - 3) * 1.2
        W = 4.3 - abs(i - 3) * 0.38
        pts = []
        for j in range(9):
            t = j / 8.0
            a = math.pi * t
            pts.append(M @ Vector((math.cos(a) * W, y0, math.sin(a) * W * 1.1 - 0.6)))
        for j in range(8):
            if pts[j].z < -0.1 and pts[j + 1].z < -0.1:
                continue
            p0 = Vector((pts[j].x, pts[j].y, max(pts[j].z, 0.0)))
            p1 = Vector((pts[j + 1].x, pts[j + 1].y, max(pts[j + 1].z, 0.0)))
            seg3d(k, "bone" if (i + j) % 3 else "boneDark", p0, p1, 0.34 - 0.01 * i)
        if i in (1, 5):
            seg3d(k, "bone", pts[2] + Vector((0, 0, 0.3)), pts[5] + Vector((0, 0.4, 0.1)), 0.14)
    spine = [M @ Vector((0, (i - 3.4) * 1.2, 0.2)) for i in range(8)]
    for a, b in zip(spine, spine[1:]):
        k.gem("boneDark", (a + b) / 2, (0.46, 0.62, 0.34), segs=6, rings=3)
    # skull (x1.6, horned, glowing eyes)
    S = Matrix.Translation(Vector((cx, cy, 0))) @ rz(yaw + 180)
    c = 1.25
    sx, sy = 0.0, -6.2
    P = lambda x, y, z: S @ Vector((x * c, sy + y * c, z * c))
    k.box("bone", P(sx, 0.0, 0.62), (2.2 * c, 2.8 * c, 1.5 * c), M3(S), bevel=0.25, jitter=0.06)
    k.box("boneDark", P(sx, 1.8, 0.4), (1.5 * c, 1.4 * c, 0.7 * c), M3(S), bevel=0.15)
    for s_ in (-1, 1):
        k.gem("eye", P(s_ * 0.6, 1.12, 0.75), (0.34 * c, 0.2 * c, 0.34 * c), segs=6, rings=3)
        k.box("deadDark", P(s_ * 0.6, 1.2, 0.75), (0.62 * c, 0.1 * c, 0.62 * c), M3(S), bevel=0.06)
        k.box("bone", P(s_ * 0.95, 0.35, 1.05), (0.4 * c, 0.9 * c, 0.5 * c), M3(S), bevel=0.1)
        seg3d(k, "bone", P(s_ * 1.0, 0.2, 1.15), P(s_ * 2.2, -0.1, 2.5), 0.42)
        seg3d(k, "boneDark", P(s_ * 2.2, -0.1, 2.5), P(s_ * 1.9, -0.2, 3.3), 0.24)
    for i in range(6):
        k.box("bone", P((i - 2.5) * 0.28, 2.45, 0.0), (0.16 * c, 0.2 * c, 0.5 * c), M3(S))
    k.gem("mossG", P(0.3, -0.2, 1.2), (0.9 * c, 0.8 * c, 0.2 * c), segs=6, rings=3)


def entrance(k, m=1):
    """bridge landing (m = 1 south entrance, m = -1 north EXIT to the next floor): plank deck, low rails, lantern posts, reed gate
    posts, stepping-stone path toward the pit. Everything sits in the border band except the flat stones."""
    y0 = -H
    Y = lambda t: m * (y0 + t)
    for i in range(12):  # deck planks across the 5.6 m opening
        k.box("plankLight" if i % 4 == 1 else "plank", (0, Y(0.5 + i * 0.4), 0.09), (5.4, 0.37, 0.16), rz(random.uniform(-1, 1)), jitter=0.01)
    for s in (-1, 1):
        for t in (0.0, 0.5, 1.0):
            k.box("plankDark", (s * 2.6, Y(0.5 + t * 4.4), 0.2), (0.2, 0.2, 0.7))
        k.box("rope", (s * 2.6, Y(2.7), 0.62), (0.07, 4.6, 0.07))
        lantern_post(k, s * 3.6, Y(1.4), 2.6)
        for j in range(3):
            reed_clump(k, s * (4.2 + j * 0.6), Y(0.8 + j * 0.5), n=6, h=2.3)
    for s in (-1, 1):  # tall gate posts with a hanging banner of moss
        k.box("plankDark", (s * 3.0, Y(4.9), 1.9), (0.38, 0.38, 3.8), bevel=0.04)
        k.pyramid("plankLight", (s * 3.0, Y(4.9), 3.8), 0.26, 0.4)
        k.gem("mossG", (s * 3.0, Y(4.9), 3.8), (0.34, 0.3, 0.1), segs=6, rings=3)
    k.box("rope", (0, Y(4.9), 3.5), (6.0, 0.06, 0.06))
    for t in (-2.0, -0.7, 0.8, 2.1):
        k.box("mossG", (t, Y(4.9), 3.15), (0.06, 0.06, 0.65))
    for i in range(9):  # flat stepping stones toward the pit
        y = Y(6.2 + i * 1.35)
        x = math.sin(i * 0.9 + (0 if m > 0 else 1.7)) * 1.3
        k.cyl("stoneDark" if i % 2 else "stone", (x, y, 0), random.uniform(0.55, 0.8), 0.07, segs=7, r_top=0.55)


def build():
    k = Kit("Arena")
    pit(k)
    if not _ns.get("TALL_PREVIEW"):
        ribcage(k, -20.6, 6.0, 0)  # (the tall-prop preview replaces it with giant rib arches)
    # 4 mud geysers
    for (x, y) in ((-11.5, -3.5), (11.5, -3.5), (-8.0, 9.5), (8.0, 9.5)):
        vent(k, x, y)
    # 4 corner pillars (north corners bigger)
    for (x, y, h, yaw) in ((-19.5, 19.5, 7.0, 10), (19.5, 19.5, 7.0, 40), (-19.8, -16.5, 5.2, 22), (19.8, -16.5, 5.2, 70)):
        if _ns.get("TALL_PREVIEW"):
            continue  # north corners get giant mangroves in the tall-prop preview
        pillar(k, x, y, h, yaw)
    entrance(k, 1)   # south: from the bridge in
    entrance(k, -1)  # north: the way OUT after the boss, to the next floor
    # edge dressing
    taken = []

    def free(x, y, r):
        for (px, py, pr) in taken:
            if (x - px) ** 2 + (y - py) ** 2 < (r + pr) ** 2:
                return False
        return True

    def edge_point(depth_lo, depth_hi):
        side = random.randint(0, 3)
        d = H - random.uniform(depth_lo, depth_hi)
        t = random.uniform(-H + 1.0, H - 1.0)
        return {0: (t, d), 1: (t, -d), 2: (d, t), 3: (-d, t)}[side]

    def blocked_entrance(x, y):
        return abs(y) > H - 8 and abs(x) < 6.5

    # reserved: pit area, pillars, vents
    taken += [(-20.6, 9.5, 5.5)] if not _ns.get("TALL_PREVIEW") else []
    if _ns.get("TALL_PREVIEW"):  # bone cage (boss2_tall.py): keep small dressing off the obelisks / corner mushrooms / fangs
        taken += [(sx * 8.6, sy * 21.8, 3.4) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 21.0, -21.2, 6.0) for sx in (-1, 1)]
    taken += [(x, y, 3.6) for (x, y) in ((-19.5, 19.5), (19.5, 19.5), (-19.8, -16.5), (19.8, -16.5))]
    n = 0
    tries = 0
    while n < 26 and tries < 900:
        tries += 1
        x, y = edge_point(0.8, 3.2)
        if blocked_entrance(x, y) or not free(x, y, 1.4):
            continue
        dead_tree(k, x, y, random.uniform(0.9, 1.6))
        taken.append((x, y, 1.6))
        n += 1
    n = 0
    tries = 0
    while n < 36 and tries < 1200:
        tries += 1
        x, y = edge_point(0.6, 5.5)
        if blocked_entrance(x, y) or not free(x, y, 1.0):
            continue
        boulder(k, x, y, random.choice((0.7, 1.0, 1.3, 1.8, 2.6, 3.2)))
        taken.append((x, y, 1.0))
        n += 1
    for i in range(64):
        x, y = edge_point(0.5, 6.8)
        if blocked_entrance(x, y):
            continue
        reed_clump(k, x, y, n=random.randint(5, 9), h=random.uniform(1.6, 2.4))
    n = 0
    tries = 0
    while n < 20 and tries < 800:
        tries += 1
        x, y = edge_point(1.0, 6.5)
        if blocked_entrance(x, y) or not free(x, y, 0.9):
            continue
        mushrooms(k, x, y, n=random.randint(3, 6), big=random.uniform(0.8, 1.6))
        taken.append((x, y, 0.9))
        n += 1
    # bones + fallen logs + broken planks scattered between pit and edge
    for i in range(7):
        x, y = edge_point(1.0, 6.0)
        if blocked_entrance(x, y) or not free(x, y, 0.8):
            continue
        yaw = random.uniform(0, 180)
        if i % 3 == 0:
            log(k, (x, y, 0.3), random.uniform(2.2, 3.6), 0.3, yaw, col="dead")
            k.gem("mossG", (x, y, 0.58), (0.7, 0.2, 0.07), segs=6, rings=3)
        elif i % 3 == 1:
            for j in range(4):
                k.box("plank", (x + j * 0.5 - 0.7, y + random.uniform(-0.3, 0.3), 0.05 + 0.03 * j), (0.45, 1.6, 0.08), rz(yaw + random.uniform(-25, 25)), jitter=0.02)
        else:
            for j in range(5):
                a = random.uniform(0, math.tau)
                seg3d(k, "bone", (x, y, 0.15), (x + math.cos(a) * 0.8, y + math.sin(a) * 0.8, 0.2 + random.random() * 0.3), 0.15)
            k.gem("bone", (x, y, 0.22), (0.35, 0.3, 0.22), segs=6, rings=3)
    return k


scn = bpy.data.scenes.get("Boss2Arena") or bpy.data.scenes.new("Boss2Arena")
bpy.context.window.scene = scn
coll = reset_collection(COLL)
k = build()
def finish_chunked(kk, limit=8000):
    out = []
    for col, bm in list(kk.acc.items()):
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        n = 1 if tris <= limit else int(math.ceil(tris / limit))
        # split big colours into a strip grid along x so each MeshPart stays small and has a tight bounding box
        parts = []
        if n == 1:
            parts = [bm]
        else:
            cells = max(2, n)
            for ci in range(cells):
                lo, hi = -H - 6 + ci * (2 * H + 12) / cells, -H - 6 + (ci + 1) * (2 * H + 12) / cells
                c = bm.copy()
                dead = [f for f in c.faces if not (lo <= f.calc_center_median().x < hi)]
                bmesh.ops.delete(c, geom=dead, context="FACES")
                if len(c.faces):
                    parts.append(c)
                else:
                    c.free()
            bm.free()
        for i, pbm in enumerate(parts):
            name = f"{kk.name}_{col}" + (f"_{i}" if len(parts) > 1 else "")
            me = bpy.data.meshes.new(name)
            pbm.to_mesh(me)
            pbm.free()
            ob = bpy.data.objects.new(name, me)
            coll.objects.link(ob)
            ob.data.materials.append(material(col))
            for pl in ob.data.polygons:
                pl.use_smooth = False
            out.append(ob)
    kk.acc = {}
    return out


objs = finish_chunked(k)

# ---------------- preview only (not exported): mud ground, edge squares, scale refs, sun
prev = reset_collection(PREVIEW)
gm = bpy.data.materials.get("B2_mud") or bpy.data.materials.new("B2_mud")
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("4A4630")), 1)
gm.diffuse_color = (*lin(hexc("4A4630")), 1)
bpy.ops.mesh.primitive_plane_add(size=2 * H + 10, location=(0, 0, -0.02))
g = bpy.context.active_object
g.name = "Boss2Arena_Ground"
g.data.materials.append(gm)
for c in g.users_collection:
    c.objects.unlink(g)
prev.objects.link(g)


def preview_line(name, pts, col="ffffff", t=0.06):
    kk = Kit("Pv" + name)
    for a, b in zip(pts, pts[1:]):
        seg3d(kk, "pv_" + name, (a[0], a[1], 0.02), (b[0], b[1], 0.02), t)
    PAL["pv_" + name] = hexc(col)
    GLOW.add("pv_" + name)
    global coll
    keep = coll
    coll = prev
    kk.finish()
    coll = keep


preview_line("square", [(-H, -H), (H, -H), (H, H), (-H, H), (-H, -H)], "ffd070")  # the 140 x 140 stud arena edge
preview_line("wall", [(-INNER, -INNER), (INNER, -INNER), (INNER, INNER), (-INNER, INNER), (-INNER, -INNER)], "ff5a5a", 0.09)  # INVISIBLE WALL: props only outside it
preview_line("circle", [(24.2 * math.cos(i * math.tau / 48), 24.2 * math.sin(i * math.tau / 48)) for i in range(49)], "70c0ff", 0.04)  # Floor 1 arena for comparison
# scale reference: R15 player, 5.5 studs = 1.93 m
pk = Kit("PlayerRef")
PAL["pv_player"] = hexc("e8e8e8")
pk.box("pv_player", (0, -H + 3.0, 0.97), (0.5, 0.35, 1.93), bevel=0.05)
keep = coll
coll = prev
pk.finish()
coll = keep
sd = bpy.data.lights.new("Boss2Arena_Sun", type="SUN")
sd.energy = 3.0
sd.color = (0.85, 0.95, 1.0)
sun = bpy.data.objects.new("Boss2Arena_Sun", sd)
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
prev.objects.link(sun)
w = bpy.data.worlds.get("SK_World") or bpy.data.worlds.new("SK_World")
scn.world = w
report("BOSS2_ARENA", objs)
