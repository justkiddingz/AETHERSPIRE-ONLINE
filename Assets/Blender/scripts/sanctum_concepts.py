"""
Aetherspire Online - Floor 7 "Aether Sanctum" (Lv 91-100, the top of the spire): THREE tone concepts for the user to pick.
  X  HEAVEN'S THRONE    - white / gold by day: great stair up to a halo gate, needle spire, blossom trees, high terraces
  Y  STARLIGHT GARDEN   - midnight blue / silver: moon gate, astrolabe, glowing trees, star pools, lanterns
  Z  PRISM HEIGHTS      - pastel crystal: giant prisms, aether river with a stone bridge, mint and lilac trees
All keep the road clear, have height steps, nothing floats.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/sanctum_concepts.py", encoding="utf-8").read(), {})
Renders Assets/Blender/Floor7Sanctum/Concept_<X|Y|Z>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_TAGS7 = _ns.get("SANCTUM_TAGS", "XYZ")
_ns["STORM_TAGS"] = ""
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "storm_concepts.py"), encoding="utf-8").read(), _ns)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor7Sanctum")
os.makedirs(OUT, exist_ok=True)

PAL.update({
    # X
    "ivory": hexc("F2EDE0"), "ivoryD": hexc("C9C1AE"), "ivoryL": hexc("FFFCF2"), "gild": hexc("F0BC45"), "gildD": hexc("B9852A"),
    "royal": hexc("2E4F9E"), "halo": hexc("FFE9A0"), "haloCore": hexc("FFFDF0"),
    "blsDeep": hexc("B4607E"), "blsDark": hexc("D98AA4"), "bls": hexc("F2B6C8"), "blsLight": hexc("FFE4EC"),
    "grassH": hexc("A7C27A"), "pathH": hexc("E9DFC4"),
    # Y
    "night": hexc("2B3366"), "nightD": hexc("1B2148"), "nightL": hexc("465291"), "silver": hexc("C8D2F0"), "silverD": hexc("8D99C4"),
    "star": hexc("A8D8FF"), "starCore": hexc("F5FBFF"), "starPink": hexc("FF9EE6"), "pool": hexc("3C7BE0"),
    "slvDeep": hexc("2E3A78"), "slvDark": hexc("4B63B0"), "slv": hexc("7FA2E6"), "slvLight": hexc("CFE2FF"),
    "grassN": hexc("34437C"), "pathN": hexc("6F7AB0"),
    # Z
    "opal": hexc("D8D4EC"), "opalD": hexc("A6A0C8"), "opalL": hexc("F1EEFF"), "priC": hexc("63EBDD"), "priP": hexc("FF8FCB"),
    "priL": hexc("B79BFF"), "priG": hexc("FFE58A"), "river": hexc("7FF2F0"), "riverD": hexc("38B8D0"),
    "mintDeep": hexc("1F6E6A"), "mintDark": hexc("33A596"), "mint": hexc("66D3BA"), "mintLight": hexc("BFF5DE"),
    "lilDeep": hexc("5A3F96"), "lilDark": hexc("8466C4"), "lil": hexc("B496EC"), "lilLight": hexc("E4D4FF"),
    "grassP": hexc("86B9A6"), "pathP": hexc("E7E0F2"),
})
PAL.update({"gemP": hexc("E0559E"), "gemL": hexc("7E5CE0"), "gemG": hexc("F2C23C")})
GLOW.update({"halo", "haloCore", "star", "starCore", "starPink", "pool", "priC", "priP", "priL", "priG", "river"})


def lift(acc, z, fn, *args):
    t = Acc("lf")
    fn(t, *args)
    for col, (verts, faces) in t.acc.items():
        V, F = acc.acc.setdefault(col, ([], []))
        n = len(V)
        V.extend(Vector(v) + Vector((0, 0, z)) for v in verts)
        F.extend([n + i for i in f] for f in faces)


def terraces(acc, rng, side_col, top_col, ramp, rim=None):
    """two raised steps on each side of the road, planted on top (height difference standard)"""
    for sx in (-1, 1):
        for x0, y0, y1, h in ((13.0, 2.0, 30.0, 1.6), (20.0, 10.0, 34.0, 3.6)):
            w = 34.0 - x0
            box(acc, side_col, (sx * (x0 + w / 2), (y0 + y1) / 2, h / 2), (w, y1 - y0, h))
            box(acc, top_col, (sx * (x0 + w / 2), (y0 + y1) / 2, h + 0.06), (w + 0.3, y1 - y0 + 0.3, 0.14))
            if rim:
                box(acc, rim, (sx * x0, (y0 + y1) / 2, h + 0.1), (0.45, y1 - y0 + 0.4, 0.24))
            for i in range(4):
                lift(acc, h, tree, rng, sx * (x0 + 3.0 + (i % 2) * 2.5), y0 + 3 + i * (y1 - y0 - 6) / 3, 2.0 if (i + (h > 2)) % 2 else 1.0, ramp)
                lift(acc, h, shrub, rng, sx * (x0 + 1.4), y0 + 1.5 + i * (y1 - y0 - 3) / 3, rng.uniform(0.9, 1.4), ramp)


def planting(acc, rng, ramp, rocks, clear=5.0):
    for sx in (-1, 1):
        for i in range(3):
            tree(acc, rng, sx * rng.uniform(12, 17), -9 + i * 3.6, 2.0 if i == 1 else 1.0, ramp)
        for i in range(9):
            shrub(acc, rng, sx * rng.uniform(clear, 12), rng.uniform(-11, 24), rng.uniform(0.9, 1.6), ramp)
            boulder(acc, rng, sx * rng.uniform(clear, 12.5), rng.uniform(-10, 28), rng.uniform(0.35, 1.0), rocks)


def stair(acc, y0, z_top, w, col, edge):
    n = int(z_top / 0.45)
    for k in range(n):
        z = 0.45 * (k + 1)
        box(acc, col, (0, y0 + k * 0.8 + 0.4, z / 2), (w, 0.8, z))
        box(acc, edge, (0, y0 + k * 0.8 + 0.03, z + 0.02), (w, 0.14, 0.08))
    return y0 + n * 0.8


# ---------------------------------------------------------------- X  HEAVEN'S THRONE
def scene_X7(acc, rng):
    top = stair(acc, 20.0, 5.4, 10.0, "ivory", "gild")
    box(acc, "ivoryD", (0, top + 8, 2.7), (30, 16, 5.4))
    box(acc, "ivoryL", (0, top + 8, 5.47), (30.4, 16.4, 0.14))
    c = Vector((0, top + 5, 16.0))
    torus(acc, "gild", c, 8.6, 0.75, 0.0, 0.0, 48)
    torus(acc, "halo", c, 7.4, 0.28, 0.0, 0.0, 48)
    for k in range(16):
        a = k * math.tau / 16
        out = Vector((math.cos(a), 0, math.sin(a)))
        if math.sin(a) > -0.6:
            tube(acc, "gild", [c + out * 9.1, c + out * (12.4 if k % 2 == 0 else 10.8)], [0.4, 0.03], sides=4)
    for sx in (-1, 1):
        box(acc, "ivory", (sx * 8.2, top + 5, 11.0), (3.0, 3.0, 11.2), taper=0.8)
        box(acc, "gild", (sx * 8.2, top + 5, 16.7), (3.2, 3.2, 0.5))
        box(acc, "royal", (sx * 8.2, top + 3.3, 11.0), (1.5, 0.1, 6.6))
        for x, h in ((13.0, 13.0), (19.0, 9.5)):
            spun_at(acc, "ivory", sx * x, top + 8, [(1.7, 5.4), (1.4, h + 5.4), (0.0, h + 5.4)], segs=10)
            spun_at(acc, "royal", sx * x, top + 8, [(2.0, h + 5.4), (0.0, h + 11.0)], segs=8)
            tube(acc, "gild", [Vector((sx * x, top + 8, h + 10.6)), Vector((sx * x, top + 8, h + 13.0))], [0.2, 0.02], sides=5)
        for i in range(4):
            column_m(acc, sx * 6.0, -3 + i * 6.0, 5.4, 0.55)
            box(acc, "royal", (sx * 5.3, -3 + i * 6.0, 3.8), (0.1, 1.1, 2.6))
    # the needle spire of the world
    spun_at(acc, "ivory", 0, 72, [(9, 0), (5.5, 30), (3.0, 52), (0.0, 74)], segs=8)
    for z, r in ((30, 8.5), (46, 6.0), (58, 4.2)):
        torus(acc, "gild", (0, 72, z), r, 0.5, math.pi / 2, 0, 24)
    for x, y, h in ((-48, 90, 24), (46, 98, 30), (-26, 112, 20), (30, 120, 24)):
        spun_at(acc, "ivoryD", x, y, [(5, 0), (3.6, h), (0.0, h)], segs=8)
        spun_at(acc, "royal", x, y, [(4.4, h), (0.0, h + 11)], segs=8)
    ramp = ("blsDeep", "blsDark", "blsDark", "bls", "blsLight")
    terraces(acc, rng, "ivoryD", "grassH", ramp, "gild")
    planting(acc, rng, ramp, ("ivory", "ivoryD", "ivoryL"), 7.4)
    road(acc, rng, "pathH", "ivoryL")
    ground_cover(acc, rng, ("grassH", "grassH", "blsDark"), ("ivoryL", "halo", "blsLight"))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- Y  STARLIGHT GARDEN
def lantern(acc, x, y, h=3.4):
    spun_at(acc, "silverD", x, y, [(0.5, 0), (0.2, 0.5), (0.14, h), (0.0, h)], segs=8)
    ball(acc, "star", (x, y, h + 0.55), 0.55, (1, 1, 1.3))
    ball(acc, "starCore", (x, y - 0.45, h + 0.55), 0.22)
    torus(acc, "silver", (x, y, h + 0.55), 0.78, 0.07, 0.0, 0.0, 18)


def pond(acc, x, y, r):
    spun_at(acc, "silverD", x, y, [(r * 1.14, 0), (r * 1.1, 0.35), (r, 0.35), (r, 0.05)], segs=16)
    spun_at(acc, "pool", x, y, [(r, 0.05), (r, 0.14), (0.0, 0.14)], segs=16)
    for k in range(7):
        a = k * 2.4
        d = r * 0.12 * k
        crystal(acc, x + math.cos(a) * d, y + math.sin(a) * d, 0.1, 0.25 + 0.05 * (k % 3), 0.09, "starCore")


def scene_Y7(acc, rng):
    top = stair(acc, 22.0, 3.6, 9.0, "nightL", "silver")
    box(acc, "night", (0, top + 8, 1.8), (28, 16, 3.6))
    box(acc, "nightL", (0, top + 8, 3.67), (28.4, 16.4, 0.14))
    c = Vector((0, top + 4, 12.6))
    torus(acc, "silver", c, 9.0, 1.0, 0.0, 0.0, 52)      # moon gate standing on the terrace
    torus(acc, "star", c, 7.7, 0.2, 0.0, 0.0, 52)
    for k in range(9):
        a = math.radians(20) + k * math.radians(17.5)
        ball(acc, "starCore" if k % 2 else "starPink", c + Vector((math.cos(a) * 9.0, -1.1, math.sin(a) * 9.0)), 0.5, (1, 0.5, 1))
    for sx in (-1, 1):
        box(acc, "nightL", (sx * 8.6, top + 4, 5.4), (3.2, 3.2, 3.8), taper=0.8)
        # astrolabes on pedestals
        spun_at(acc, "silverD", sx * 17, top + 6, [(2.6, 3.6), (1.6, 6.4), (0.0, 6.4)], segs=10)
        a0 = Vector((sx * 17, top + 6, 10.2))
        ball(acc, "star", a0, 1.3)
        torus(acc, "silver", a0, 3.6, 0.28, 0.0, 0.0, 30)
        torus(acc, "silverD", a0, 3.0, 0.2, math.radians(60), math.radians(30), 28)
        torus(acc, "silver", a0, 2.3, 0.16, math.radians(-45), math.radians(-35), 24)
        for i in range(4):
            lantern(acc, sx * 4.4, -2 + i * 6.4)
    pond(acc, -9.4, 6, 3.4)
    pond(acc, 10.0, 15, 4.0)
    pond(acc, -9.0, 21, 2.6)
    for x, y, h in ((-46, 84, 34), (-28, 100, 22), (34, 92, 40), (52, 80, 24), (6, 110, 46)):
        spun_at(acc, "nightD", x, y, [(5.5, 0), (3.8, h), (0.0, h)], segs=8)
        spun_at(acc, "nightL", x, y, [(4.8, h), (0.0, h + 14)], segs=6)
        for z in (h * 0.45, h * 0.7, h * 0.9):
            box(acc, "star", (x, y - 4.6, z), (0.6, 0.1, 1.8))
        ball(acc, "starCore", (x, y, h + 14.4), 0.9)
    for _ in range(150):
        glow_orb(acc, rng.choice(("star", "starCore", "starPink")), Vector((rng.uniform(-55, 55), rng.uniform(70, 150), rng.uniform(14, 62))),
                 rng.uniform(0.1, 0.34))
    ramp = ("slvDeep", "slvDark", "slvDark", "slv", "slvLight")
    terraces(acc, rng, "night", "grassN", ramp, "silverD")
    planting(acc, rng, ramp, ("nightL", "night", "silverD"), 5.4)
    road(acc, rng, "pathN", "silverD")
    ground_cover(acc, rng, ("slvDark", "grassN", "slvDeep"), ("star", "starPink", "starCore"), 90)
    for _ in range(60):
        glow_orb(acc, rng.choice(("starCore", "star")), Vector((rng.uniform(-18, 18), rng.uniform(-8, 26), rng.uniform(0.8, 5.0))),
                 rng.uniform(0.03, 0.08))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- Z  PRISM HEIGHTS
def prism(acc, rng, x, y, s, cols=("priC", "gemP", "gemL"), z=0.0):
    for k in range(7):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.5, 2.0) * s if k else 0.0
        h = rng.uniform(2.0, 4.8) * s if k else 8.0 * s
        crystal(acc, x + math.cos(a) * d, y + math.sin(a) * d, z, h, (rng.uniform(0.3, 0.6) if k else 0.9) * s, cols[k % len(cols)],
                (math.cos(a) * d * 0.13 / s, math.sin(a) * d * 0.13 / s))
    boulder(acc, rng, x, y, 1.2 * s, ("opalD", "opal", "opalL"))


def river(acc, rng):
    """winding aether stream crossing diagonally, with the bridge in line with the road"""
    pts = []
    for i in range(49):
        x = -36 + i * 1.5
        y = 11.0 + x * 0.34 + math.sin(x * 0.23) * 2.4
        if abs(x) < 5:
            y = 11.0 + x * 0.34
        pts.append((x, y))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        a = math.atan2(y1 - y0, x1 - x0)
        L = math.hypot(x1 - x0, y1 - y0)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if abs(mx) > 12.5:
            continue
        box(acc, "riverD", (mx, my, 0.05), (L + 0.2, 4.4, 0.06), rotz=a)
        box(acc, "river", (mx, my, 0.09 + rng.uniform(0, 0.005)), (L + 0.1, 3.0, 0.05), rotz=a)
        for s in (-1, 1):
            nx, ny = -math.sin(a) * s * 2.5, math.cos(a) * s * 2.5
            if abs(mx) > 3.6:
                boulder(acc, rng, mx + nx, my + ny, rng.uniform(0.28, 0.55), ("opalD", "opal", "opalL"))
    for i in range(9):  # arched stone bridge
        t = (i - 4) / 4.0
        z = 1.15 * (1 - t * t) + 0.25
        box(acc, "opalL" if i % 2 else "opal", (0, 11 + (i - 4) * 0.92, z), (5.4, 0.95, 0.4))
        for sx in (-1, 1):
            box(acc, "opalD", (sx * 2.75, 11 + (i - 4) * 0.92, z + 0.55), (0.35, 0.95, 0.7))
    for sx in (-1, 1):
        for y in (6.8, 15.2):
            box(acc, "opalD", (sx * 2.75, y, 0.8), (0.7, 0.7, 1.6))
            crystal(acc, sx * 2.75, y, 1.6, 1.1, 0.28, "priC")


def scene_Z7(acc, rng):
    top = stair(acc, 24.0, 4.5, 9.0, "opal", "gemL")
    box(acc, "opalD", (0, top + 8, 2.25), (26, 16, 4.5))
    box(acc, "opalL", (0, top + 8, 4.57), (26.4, 16.4, 0.14))
    # the great prism on its dais
    spun_at(acc, "opal", 0, top + 8, [(7.5, 4.5), (6.4, 6.2), (0.0, 6.2)], segs=8)
    crystal(acc, 0, top + 8, 5.6, 22.0, 3.4, "priC")
    for k in range(6):
        a = k * math.tau / 6
        crystal(acc, math.cos(a) * 4.8, top + 8 + math.sin(a) * 4.8, 5.8, 7.0 + (k % 2) * 3, 1.0, "gemP" if k % 2 else "gemL",
                (math.cos(a) * 0.22, math.sin(a) * 0.22))
    for sx in (-1, 1):
        prism(acc, rng, sx * 17, top + 6, 1.7)
        prism(acc, rng, sx * 30, 52, 2.8, ("gemL", "priC", "gemP"))
        prism(acc, rng, sx * 9.5, -1, 0.6, ("gemP", "gemG", "priC"))
        prism(acc, rng, sx * 11, 22, 0.9)
        pts = [Vector((sx * 6.6, 20, 0)), Vector((sx * 6.2, 20, 6.0)), Vector((sx * 3.6, 20, 9.2)), Vector((0, 20, 10.4))]
        tube(acc, "opal", pts, [1.0, 0.8, 0.6, 0.45], sides=6)
    crystal(acc, 0, 20, 10.4, 2.4, 0.55, "gemG")
    for x, y, s in ((-52, 90, 4.0), (48, 100, 5.0), (-18, 115, 3.2), (24, 124, 4.0)):
        prism(acc, rng, x, y, s, ("gemL", "gemP", "opalL"))
    river(acc, rng)
    mint = ("mintDeep", "mintDark", "mintDark", "mint", "mintLight")
    lil = ("lilDeep", "lilDark", "lilDark", "lil", "lilLight")
    terraces(acc, rng, "opalD", "grassP", lil, "opalL")
    for sx in (-1, 1):
        for i in range(3):
            tree(acc, rng, sx * rng.uniform(12, 17), -9 + i * 3.4, 2.0 if i == 1 else 1.0, mint if i % 2 == 0 else lil)
        for i in range(9):
            y = rng.uniform(-11, 4) if i % 2 else rng.uniform(18, 24)
            shrub(acc, rng, sx * rng.uniform(5.6, 12), y, rng.uniform(0.9, 1.5), mint if i % 3 else lil)
    road(acc, rng, "pathP", "opalL")
    ground_cover(acc, rng, ("mintLight", "grassP", "lilDark"), ("gemP", "gemG", "opalL"))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- user 2026-12-07: "A is good, more difference, three more"
PAL.update({
    "marbleP": hexc("F6F1E6"), "stoneH": hexc("D9D2C2"), "stoneHD": hexc("A99F8C"), "crimson": hexc("B23A48"),
    "fallW": hexc("8FE6F5"), "foam": hexc("EFFFFF"), "grassE": hexc("7DBE72"), "grassF": hexc("C9BE62"),
    "goldDeep": hexc("A86A12"), "goldDark": hexc("D2941E"), "goldMid": hexc("F2BE38"), "goldLeaf": hexc("FFE277"),
    "whtDeep": hexc("9DB8C8"), "whtDark": hexc("BED6DE"), "wht": hexc("E4F0EE"), "whtLight": hexc("FFFFFF"),
    "barkW": hexc("E8E0CE"), "barkWD": hexc("B8AC94"),
})
PAL.update({"aqua": hexc("3FB4E0")})
GOLDEN = ("goldDeep", "goldDark", "goldDark", "goldMid", "goldLeaf")
WHITE = ("whtDeep", "whtDark", "whtDark", "wht", "whtLight")


def blade(acc, col, p0, p1, w, t=0.3):
    """flat pointed feather / blade between two points, seen from the front"""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    side = Vector((-d.z, 0, d.x)).normalized() * w
    m = p0.lerp(p1, 0.55)
    bm = bmesh.new()
    front = [bm.verts.new(q + Vector((0, -t / 2, 0))) for q in (p0, m + side, p1, m - side)]
    back = [bm.verts.new(q + Vector((0, t / 2, 0))) for q in (p0, m + side, p1, m - side)]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((front[i], back[i], back[j], front[j]))
    acc.add(col, bm)


def angel(acc, x, y, z, s, sx):
    """colossal guardian: robe, shoulders, helm, great sword, layered wings"""
    def P(dx, dy, dz):
        return Vector((x + dx * s, y + dy * s, z + dz * s))
    box(acc, "stoneHD", tuple(P(0, 0, 0.6)), (4.6 * s, 4.0 * s, 1.2 * s))
    spun_at(acc, "marbleP", x, y, [(1.9 * s, 1.2 * s), (1.25 * s, 4.5 * s), (0.85 * s, 6.6 * s), (0.0, 6.6 * s)], segs=8, z=z)
    box(acc, "marbleP", tuple(P(0, 0, 7.7)), (2.1 * s, 1.3 * s, 2.3 * s), taper=1.25)
    box(acc, "gild", tuple(P(0, 0, 6.65)), (2.0 * s, 1.5 * s, 0.35 * s))
    for k in (-1, 1):
        box(acc, "gild", tuple(P(k * 1.45, 0, 8.7)), (1.1 * s, 1.5 * s, 0.8 * s), taper=0.6)
        tube(acc, "marbleP", [P(k * 1.45, 0, 8.4), P(k * 1.3, -0.7, 6.9), P(k * 0.15, -1.5, 6.6)], [0.42 * s, 0.34 * s, 0.28 * s], sides=6)
    ball(acc, "ivory", tuple(P(0, -0.1, 9.8)), 0.8 * s)
    spun_at(acc, "gild", x, y - 0.1 * s, [(0.9 * s, 10.0 * s), (0.5 * s, 10.7 * s), (0.0, 11.6 * s)], segs=8, z=z)
    torus(acc, "halo", tuple(P(0, 0.5, 10.2)), 1.5 * s, 0.1 * s, 0.0, 0.0, 28)
    blade(acc, "silver", P(0, -1.6, 6.4), P(0, -1.6, 1.2), 0.42 * s, 0.25 * s)
    box(acc, "gild", tuple(P(0, -1.6, 6.5)), (1.9 * s, 0.4 * s, 0.3 * s))
    for k in (-1, 1):
        root = P(k * 0.9, 0.9, 8.2)
        for i in range(8):  # long flight feathers fanning from raised to hanging
            a = math.radians(66 - i * 17)
            L = (4.9 - i * 0.28) * s
            elbow = root + Vector((k * (1.7 - i * 0.05) * s, 0.04 * i * s, (1.6 - i * 0.42) * s))
            blade(acc, "marbleP" if i % 2 else "ivoryL", elbow, elbow + Vector((k * math.cos(a) * L, 0, math.sin(a) * L)), 0.55 * s, 0.22 * s)
        tube(acc, "gild", [root, root + Vector((k * 1.9 * s, 0, 2.0 * s)), root + Vector((k * 3.2 * s, 0, 3.1 * s))],
             [0.4 * s, 0.32 * s, 0.12 * s], sides=6)


def citadel_back(acc, roof):
    for x, y, h in ((-46, 92, 26), (-26, 108, 20), (30, 116, 24), (50, 96, 30)):
        spun_at(acc, "ivoryD", x, y, [(5, 0), (3.6, h), (0.0, h)], segs=8)
        spun_at(acc, roof, x, y, [(4.4, h), (0.0, h + 11)], segs=8)


# ---------------------------------------------------------------- D  GUARDIANS OF THE DAWN (angel colossi, golden evening)
def scene_D(acc, rng):
    top = stair(acc, 19.0, 4.95, 11.0, "marbleP", "gild")
    box(acc, "stoneH", (0, top + 9, 2.45), (32, 18, 4.9))
    box(acc, "marbleP", (0, top + 9, 4.97), (32.4, 18.4, 0.14))
    for sx in (-1, 1):
        angel(acc, sx * 12.4, top + 3.0, 4.95, 1.3, sx)
    # tall golden doors of the throne hall
    box(acc, "marbleP", (0, top + 15, 14.0), (15, 3, 18))
    for sx in (-1, 1):
        box(acc, "gild", (sx * 2.3, top + 13.4, 11.4), (4.2, 0.3, 12.8))
        box(acc, "gildD", (sx * 2.3, top + 13.2, 11.4), (3.0, 0.2, 11.2))
        box(acc, "marbleP", (sx * 8.6, top + 14, 14.0), (3.4, 3.4, 18.4), taper=0.84)
        spun_at(acc, "gild", sx * 8.6, top + 14, [(2.2, 23.2), (1.6, 24.8), (0.0, 29.0)], segs=8)
    pointed_arch(acc, 0, top + 13.2, 9.4, 17.0, 1.2, "gild", "gildD")
    ball(acc, "halo", (0, top + 13.0, 20.4), 1.6, (1, 0.25, 1))
    for k in range(12):
        a = k * math.tau / 12
        blade(acc, "gild", (math.cos(a) * 2.0, top + 13.1, 20.4 + math.sin(a) * 2.0), (math.cos(a) * 3.8, top + 13.1, 20.4 + math.sin(a) * 3.8), 0.3)
    for sx in (-1, 1):
        for i in range(3):  # banners and braziers of light along the road
            y = -1 + i * 7.0
            tube(acc, "gild", [Vector((sx * 5.6, y, 0)), Vector((sx * 5.6, y, 7.4))], [0.22, 0.12], sides=6)
            box(acc, "crimson", (sx * 5.6, y - 0.15, 5.0), (1.6, 0.1, 3.8))
            box(acc, "gild", (sx * 5.6, y - 0.2, 6.9), (2.0, 0.2, 0.22))
            ball(acc, "halo", (sx * 5.6, y, 7.8), 0.42)
    citadel_back(acc, "crimson")
    terraces(acc, rng, "stoneH", "grassF", GOLDEN, "gild")
    planting(acc, rng, GOLDEN, ("ivory", "ivoryD", "ivoryL"), 7.6)
    road(acc, rng, "pathH", "marbleP")
    box(acc, "crimson", (0, 3, 0.1), (2.2, 32, 0.04))
    ground_cover(acc, rng, ("grassF", "grassF", "goldDark"), ("ivoryL", "crimson", "halo"))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- E  SKY FALLS (white cliffs, waterfalls, water channels)
def cliff(acc, rng, x, y, w, d, h):
    box(acc, "stoneH", (x, y, h / 2), (w, d, h))
    for k in range(int(w / 2.6)):
        u = x - w / 2 + 1.3 + k * 2.6
        hh = h * rng.uniform(0.55, 0.98)
        box(acc, "stoneHD" if k % 2 else "ivoryD", (u, y - d / 2 - rng.uniform(0.1, 0.7), hh / 2), (2.2, 1.4, hh), taper=0.88)
    box(acc, "grassE", (x, y, h + 0.1), (w + 0.4, d + 0.4, 0.24))


def fall(acc, rng, x, y, h, w):
    box(acc, "aqua", (x, y, h / 2), (w, 0.35, h))
    for k in range(5):
        box(acc, "foam", (x + rng.uniform(-0.4, 0.4) * w, y - 0.22, rng.uniform(h * 0.2, h * 0.8)), (0.22, 0.1, rng.uniform(1.5, 3.5)))
    for k in range(12):
        ball(acc, "foam", (x + rng.uniform(-0.65, 0.65) * w, y - rng.uniform(0.1, 1.2), 0.15), rng.uniform(0.25, 0.65), (1.2, 1.0, 0.7))
    spun_at(acc, "aqua", x, y - 2.2, [(w * 0.9, 0.0), (w * 0.9, 0.14), (0.0, 0.14)], segs=12)


def scene_E(acc, rng):
    for sx in (-1, 1):
        cliff(acc, rng, sx * 22, 24, 18, 12, 8.0)
        cliff(acc, rng, sx * 27, 38, 22, 12, 15.0)
        fall(acc, rng, sx * 17.5, 16.6, 8.2, 4.0)
        fall(acc, rng, sx * 24, 30.4, 15.2, 5.0)
        for i in range(3):
            lift(acc, 8.2, tree, rng, sx * (16 + i * 5.5), 25 + (i % 2) * 2, 2.0 if i == 1 else 1.4, WHITE)
            lift(acc, 15.2, tree, rng, sx * (19 + i * 7), 39, 2.0, WHITE)
        # arched aqueduct from the cliffs to the temple
        for i in range(3):
            pointed_arch(acc, sx * (5.0 + i * 4.6), 38, 4.0, 7.0, 1.0, "marbleP", "gild")
        box(acc, "marbleP", (sx * 10.0, 38, 10.2), (17, 2.0, 0.8))
        box(acc, "aqua", (sx * 10.0, 38, 10.65), (17, 1.2, 0.12))
    top = stair(acc, 26.0, 4.05, 9.0, "marbleP", "gild")
    box(acc, "stoneH", (0, top + 7, 2.0), (22, 14, 4.0))
    box(acc, "marbleP", (0, top + 7, 4.07), (22.4, 14.4, 0.14))
    for k in range(8):  # round open temple with a dome
        a = k * math.tau / 8 + math.tau / 16
        spun_at(acc, "marbleP", math.cos(a) * 6.4, top + 7 + math.sin(a) * 6.4, [(0.7, 4.0), (0.55, 12.0), (0.0, 12.0)], segs=8)
    lift(acc, 0.0, dome, 0, top + 7, 12.8, 7.6, "gild")
    ball(acc, "halo", (0, top + 7, 8.0), 1.5)
    # winding stream across the road, golden bridge in line with it
    for i in range(34):
        x = -17 + i * 1.03
        yy = 9.0 - x * 0.3 + (math.sin(x * 0.4) * 1.5 if abs(x) > 4 else 0)
        x1 = x + 1.03
        yy1 = 9.0 - x1 * 0.3 + (math.sin(x1 * 0.4) * 1.5 if abs(x1) > 4 else 0)
        a = math.atan2(yy1 - yy, x1 - x)
        box(acc, "aqua", ((x + x1) / 2, (yy + yy1) / 2, 0.07 + i * 0.0001), (math.hypot(x1 - x, yy1 - yy) + 0.25, 3.4, 0.05), rotz=a)
        for side in (-1, 1):
            if abs(x) > 3.4:
                boulder(acc, rng, x - math.sin(a) * side * 2.1, yy + math.cos(a) * side * 2.1, rng.uniform(0.28, 0.55), ("ivory", "ivoryD", "stoneH"))
    for i in range(9):
        t = (i - 4) / 4.0
        z = 1.2 * (1 - t * t) + 0.25
        box(acc, "marbleP", (0, 9 + (i - 4) * 0.92, z), (5.4, 0.95, 0.4))
        for sx in (-1, 1):
            box(acc, "gild", (sx * 2.75, 9 + (i - 4) * 0.92, z + 0.65), (0.3, 0.95, 0.3))
            if i % 2 == 0:
                box(acc, "marbleP", (sx * 2.75, 9 + (i - 4) * 0.92, z + 0.3), (0.34, 0.34, 0.7))
    for x, y, h in ((-40, 90, 34), (36, 100, 42)):
        cliff(acc, rng, x, y, 24, 14, h)
        fall(acc, rng, x, y - 8, h, 6.0)
    for sx in (-1, 1):
        for i in range(3):
            tree(acc, rng, sx * rng.uniform(11, 15), -9 + i * 3.6, 2.0 if i == 1 else 1.0, WHITE if i % 2 else GOLDEN)
        for i in range(8):
            shrub(acc, rng, sx * rng.uniform(5.4, 13), rng.uniform(-11, 3) if i % 2 else rng.uniform(16, 24), rng.uniform(0.9, 1.5),
                  WHITE if i % 3 else GOLDEN)
    road(acc, rng, "pathH", "marbleP")
    ground_cover(acc, rng, ("grassE", "grassE", "grassE"), ("ivoryL", "aqua", "goldLeaf"), 100)
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- F  THE GOLDEN WORLD TREE
def scene_F(acc, rng):
    top = stair(acc, 22.0, 4.5, 10.0, "marbleP", "gild")
    box(acc, "stoneH", (0, top + 8, 2.25), (24, 16, 4.5))
    box(acc, "marbleP", (0, top + 8, 4.57), (24.4, 16.4, 0.14))
    ty = top + 16
    trunk = [Vector((0, ty, 0)), Vector((-1.2, ty, 7)), Vector((0.8, ty, 13)), Vector((0, ty, 18))]
    tube(acc, "barkW", trunk, [6.2, 4.0, 3.2, 2.4], sides=10)
    for k in range(7):  # roots spreading and climbing over the dais
        a = math.radians(180 + k * 30)
        tube(acc, "barkW" if k % 2 else "barkWD",
             [Vector((math.cos(a) * 3.0, ty + math.sin(a) * 3.0, 7.0)), Vector((math.cos(a) * 8.5, ty + math.sin(a) * 6.5, 5.0)),
              Vector((math.cos(a) * 15, ty + math.sin(a) * 10, 0.0))], [2.0, 1.1, 0.35], sides=7)
    tips = ((-17, 0, 29), (-10, -2, 36), (0, 1, 40), (11, -2, 35), (18, 0, 28), (-7, -4, 29), (8, -4, 28), (0, -3, 32),
            (-22, 2, 23), (23, 2, 22), (-13, 3, 31), (14, 3, 31), (5, 3, 36), (-4, 3, 35))
    for i, (dx, dy, z) in enumerate(tips):
        z = z * 0.78
        end = Vector((dx, ty + dy, z))
        tube(acc, "barkW", [trunk[2] if i % 2 else trunk[3], trunk[3].lerp(end, 0.55) + Vector((0, 0, 2)), end], [1.7, 0.9, 0.35], sides=6)
        for j in range(7):
            lift(acc, z - 2.6 + rng.uniform(-1.8, 1.8), shrub, rng, dx + rng.uniform(-3.6, 3.6), ty + dy + rng.uniform(-2.5, 2.5),
                 rng.uniform(3.6, 5.2), GOLDEN)
    # golden ring shrine at the foot of the tree
    c = Vector((0, ty - 7.0, 10.4))
    torus(acc, "gild", c, 5.2, 0.5, 0.0, 0.0, 40)
    torus(acc, "halo", c, 4.4, 0.18, 0.0, 0.0, 40)
    crystal(acc, 0, ty - 7.0, 8.4, 4.0, 1.1, "halo")
    spun_at(acc, "marbleP", 0, ty - 7.0, [(2.4, 4.5), (1.4, 8.2), (0.0, 8.2)], segs=8)
    for sx in (-1, 1):
        for i in range(4):  # white arches grown along the road
            y = -2 + i * 6.2
            pts = [Vector((sx * 6.4, y, 0)), Vector((sx * 6.6, y, 3.6)), Vector((sx * 5.0, y, 5.8)), Vector((sx * 2.9, y, 6.4))]
            tube(acc, "barkW", pts, [0.6, 0.42, 0.3, 0.1], sides=7)
            ball(acc, "halo", (sx * 2.9, y, 5.75), 0.36)
        spun_at(acc, "stoneH", sx * 9.8, 12, [(3.6, 0), (3.5, 0.5), (3.0, 0.5), (3.0, 0.1)], segs=14)
        spun_at(acc, "aqua", sx * 9.8, 12, [(3.0, 0.1), (3.0, 0.2), (0.0, 0.2)], segs=14)
    citadel_back(acc, "royal")
    terraces(acc, rng, "stoneH", "grassF", WHITE, "gild")
    planting(acc, rng, WHITE, ("ivory", "ivoryD", "ivoryL"), 7.4)
    road(acc, rng, "pathH", "marbleP")
    ground_cover(acc, rng, ("grassF", "grassF", "goldDark"), ("ivoryL", "goldLeaf", "halo"), 100)
    for _ in range(70):
        glow_orb(acc, "halo", Vector((rng.uniform(-20, 20), rng.uniform(-6, 30), rng.uniform(1.0, 14))), rng.uniform(0.04, 0.1))
    person(acc, 0.6, -6.0)


# ---------------------------------------------------------------- G  A1 layout + A3 mood (user 2026-12-07)
def world_tree(acc, rng, ty, k_=1.0):
    trunk = [Vector((0, ty, 0)), Vector((-1.5, ty, 12 * k_)), Vector((1.0, ty, 22 * k_)), Vector((0, ty, 30 * k_))]
    tube(acc, "barkW", trunk, [8.0, 5.0, 4.0, 3.0], sides=10)
    tips = ((-26, 0, 34), (-17, -2, 44), (-7, 0, 50), (6, -2, 51), (17, 0, 45), (27, -1, 35), (-33, 2, 26), (34, 2, 27),
            (-12, -4, 38), (12, -4, 39), (0, -4, 43), (-22, 3, 37), (22, 3, 37), (0, 4, 56))
    for i, (dx, dy, z) in enumerate(tips):
        end = Vector((dx, ty + dy, z * k_))
        tube(acc, "barkW", [trunk[2] if i % 2 else trunk[3], trunk[3].lerp(end, 0.55) + Vector((0, 0, 3)), end], [2.2, 1.2, 0.45], sides=6)
        for j in range(7):
            lift(acc, z * k_ - 3.4 + rng.uniform(-2.4, 2.4), shrub, rng, dx + rng.uniform(-4.8, 4.8), ty + dy + rng.uniform(-3, 3),
                 rng.uniform(4.8, 6.8), GOLDEN)


def scene_G(acc, rng):
    top = stair(acc, 19.0, 4.95, 11.0, "marbleP", "gild")
    box(acc, "stoneH", (0, top + 9, 2.45), (32, 18, 4.9))
    box(acc, "marbleP", (0, top + 9, 4.97), (32.4, 18.4, 0.14))
    for sx in (-1, 1):
        angel(acc, sx * 12.4, top + 3.0, 4.95, 1.3, sx)
    box(acc, "marbleP", (0, top + 15, 13.0), (15, 3, 16))
    for sx in (-1, 1):
        box(acc, "gild", (sx * 2.3, top + 13.4, 11.0), (4.2, 0.3, 12.0))
        box(acc, "royal", (sx * 2.3, top + 13.2, 11.0), (3.0, 0.2, 10.4))
        box(acc, "marbleP", (sx * 8.6, top + 14, 13.0), (3.4, 3.4, 16.4), taper=0.84)
        spun_at(acc, "royal", sx * 8.6, top + 14, [(2.2, 21.2), (1.6, 22.8), (0.0, 27.0)], segs=8)
    pointed_arch(acc, 0, top + 13.2, 9.4, 16.0, 1.2, "gild", "gildD")
    torus(acc, "gild", (0, top + 13.0, 19.6), 2.6, 0.35, 0.0, 0.0, 30)
    ball(acc, "halo", (0, top + 13.0, 19.6), 1.2, (1, 0.3, 1))
    world_tree(acc, rng, top + 26, 0.86)
    for sx in (-1, 1):
        for i in range(3):
            y = -1 + i * 7.0
            tube(acc, "gild", [Vector((sx * 5.6, y, 0)), Vector((sx * 5.6, y, 7.4))], [0.22, 0.12], sides=6)
            box(acc, "royal", (sx * 5.6, y - 0.15, 5.0), (1.6, 0.1, 3.8))
            box(acc, "gild", (sx * 5.6, y - 0.2, 6.9), (2.0, 0.2, 0.22))
            ball(acc, "halo", (sx * 5.6, y, 7.8), 0.42)
        spun_at(acc, "stoneH", sx * 10.0, 11, [(3.4, 0), (3.3, 0.5), (2.8, 0.5), (2.8, 0.1)], segs=14)
        spun_at(acc, "aqua", sx * 10.0, 11, [(2.8, 0.1), (2.8, 0.2), (0.0, 0.2)], segs=14)
    citadel_back(acc, "royal")
    terraces(acc, rng, "stoneH", "grassF", WHITE, "gild")
    for sx in (-1, 1):
        for i in range(3):
            tree(acc, rng, sx * rng.uniform(13, 17), -9 + i * 3.6, 2.0 if i == 1 else 1.0, WHITE if i % 2 == 0 else GOLDEN)
        for i in range(8):
            shrub(acc, rng, sx * rng.uniform(7.4, 12), rng.uniform(-11, 3) if i % 2 else rng.uniform(15, 18), rng.uniform(0.9, 1.5),
                  WHITE if i % 3 else GOLDEN)
            boulder(acc, rng, sx * rng.uniform(7.6, 12.5), rng.uniform(-10, 4), rng.uniform(0.35, 0.9), ("ivory", "ivoryD", "ivoryL"))
    road(acc, rng, "pathH", "marbleP")
    box(acc, "royal", (0, 3, 0.1), (2.2, 32, 0.04))
    ground_cover(acc, rng, ("grassF", "grassF", "goldDark"), ("ivoryL", "goldLeaf", "halo"), 100)
    for _ in range(90):
        glow_orb(acc, "halo", Vector((rng.uniform(-22, 22), rng.uniform(-6, 34), rng.uniform(1.0, 16))), rng.uniform(0.04, 0.11))
    person(acc, 0.6, -6.0)


VIEW = dict(cam_loc=(0, -25, 13.0), cam_tgt=(0, 20, 7.0))
for _tag in _TAGS7:
    if _tag == "G":
        vignette("G", scene_G, "8FC0EE", "A8A04E", (math.radians(48), 0, math.radians(-34)), (1.0, 0.9, 0.68), 2.3, (0, -32, 16.0),
                 (0, 20, 13.0), world=0.62, lamps=(((0, 31, 18), (1.0, 0.8, 0.4), 3000),))
    elif _tag == "D":
        vignette("D", scene_D, "F2B27A", "C2A45C", (math.radians(62), 0, math.radians(-42)), (1.0, 0.76, 0.5), 2.3, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=0.65, lamps=(((0, 31, 18), (1.0, 0.75, 0.35), 4000),))
    elif _tag == "E":
        vignette("E", scene_E, "8CC8F4", "82B478", (math.radians(48), 0, math.radians(-34)), (1.0, 0.95, 0.84), 2.6, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=0.65, lamps=(((0, 33, 8), (1.0, 0.85, 0.5), 2000),))
    elif _tag == "F":
        vignette("F", scene_F, "9CC6EE", "A8A04E", (math.radians(46), 0, math.radians(-30)), (1.0, 0.9, 0.68), 2.4, (0, -33, 16.0),
                 (0, 20, 12.5), world=0.65, lamps=(((0, 22, 12), (1.0, 0.8, 0.4), 4000),))
    elif _tag == "X":
        vignette("X", scene_X7, "A9D4FA", "AFC284", (math.radians(50), 0, math.radians(-38)), (1.0, 0.93, 0.78), 2.7, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=0.7, lamps=(((0, 28, 16), (1.0, 0.85, 0.5), 3000),))
    elif _tag == "Y":
        vignette("Y", scene_Y7, "141A44", "2C3868", (math.radians(55), 0, math.radians(30)), (0.7, 0.78, 1.0), 2.4, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=1.0, lamps=(((0, 22, 12), (0.5, 0.7, 1.0), 6000), ((-9, 6, 3), (0.4, 0.65, 1.0), 900),
                                                    ((10, 15, 3), (0.4, 0.65, 1.0), 1200), ((4, 4, 4), (1.0, 0.6, 0.95), 500)))
    else:
        vignette("Z", scene_Z7, "8E7CC4", "5F8F88", (math.radians(52), 0, math.radians(-30)), (1.0, 0.9, 0.95), 2.0, VIEW["cam_loc"],
                 VIEW["cam_tgt"], world=0.6, lamps=(((0, 28, 14), (0.4, 1.0, 0.95), 5000), ((0, 11, 3), (0.4, 1.0, 0.95), 600)))
