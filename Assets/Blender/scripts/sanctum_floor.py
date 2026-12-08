"""
Aetherspire Online - Floor 7 "Aether Sanctum": WHOLE FLOOR + BOSS ARENA simulation (user 2026-12-07: "the grand version,
design the boss arena together so it looks connected, floor 7 ground flat and orderly, camp bottom-left, simulate in
Blender first"). Same sizes as the other floors: floor 312 x 572 studs, arena 210 x 210 studs, 85 studs between them.
Formal plan: one straight processional avenue, two long water channels, cross walks at the zone lines, packs on a grid.
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/sanctum_floor.py", encoding="utf-8").read(), {})
Scene "SanctumFloor"; renders Floor7Sanctum/Floor_<view>.png; positions -> Floor7Sanctum/floor7_layout.json
"""
import bpy, bmesh, math, os, random, json
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_VIEWS = _ns.get("FLOOR_VIEWS", ("top", "overview", "arena", "walk"))
_ns["KIT_RENDER"] = []
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sanctum_kit.py"), encoding="utf-8").read(), _ns)

_v2 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "sanctum_v2_concept.py"), encoding="utf-8").read().replace("\r\n", "\n")
exec(_v2[_v2.index("PAL.update({\"glassB\""):_v2.index("def scene_H(acc, rng):")], _ns)  # grand landmark pieces

S = 2.85


def st(v):
    return v / S


HW, HL = st(312) / 2, st(572) / 2
AH = st(210) / 2                          # arena half side
ARENA_Y = HL + st(85) + AH                # arena centre
CAMP_AT = (st(-110), -HL + st(50))        # bottom-left of the map
CAMP_R = 11.4
AVE = st(11)                              # avenue half width
CANAL_X, CANAL_HALF = st(19), st(3.2)
CROSS_Y = (-HL / 3, HL / 3)
ZONES = [("Starlit Approach\nLv 91-93", -HL, -HL / 3), ("Celestial Garden\nLv 94-97", -HL / 3, HL / 3),
         ("Throne Steps\nLv 98-100", HL / 3, HL)]
rng = random.Random(707)
PAL.update({"lawn": hexc("93B968"), "lawn2": hexc("A9C572"), "outer": hexc("7FA45E"), "pave": hexc("EDE6D2"), "paveD": hexc("D3C9B0")})


def new_scene():
    scn = bpy.data.scenes.get("SanctumFloor") or bpy.data.scenes.new("SanctumFloor")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    return scn


for _c in list(bpy.data.collections):
    if _c.name.startswith(("SQ_", "SA_")):
        for _o in list(_c.objects):
            if _c.name.startswith("SA_"):
                bpy.data.objects.remove(_o, do_unlink=True)
        bpy.data.collections.remove(_c)
PROTO = {}
for _c in list(KIT_SCENE.collection.children):
    meshes = [o for o in _c.objects if o.type == "MESH"]
    if meshes:
        pc = bpy.data.collections.new("SQ_" + _c.name[3:])
        for o in meshes:
            pc.objects.link(o)
        pc.instance_offset = meshes[0].location
        PROTO[_c.name[3:]] = pc

scn = new_scene()
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass
ROOTS = {}
for _n in ("Ground", "Boundary", "Landmarks", "Trees", "GroundProps", "Packs", "Camp", "Labels"):
    ROOTS[_n] = bpy.data.collections.new("SA_" + _n)
    scn.collection.children.link(ROOTS[_n])
LAYOUT, FLATS, BEDPOS, ONEOFF = [], [], [], []


def put(name, x, y, group, scale=1.0, rot=0.0, z=0.0):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = PROTO[name]
    e.location, e.scale, e.rotation_euler = (x, y, z), (scale, scale, scale), (0, 0, rot)
    e.empty_display_size = 0.1
    ROOTS[group].objects.link(e)
    LAYOUT.append({"prop": name, "group": group, "x": round(-x * S, 2), "z": round(y * S, 2), "y": round(z * S, 2),
                   "scale": round(scale, 2), "yaw": round(math.degrees(rot), 1)})


def build(name, group, fn, loc=(0, 0, 0), rot=0.0):
    """a one-off landmark piece built straight into the floor"""
    acc = Acc(name)
    fn(acc)
    coll = bpy.data.collections.new("SA_B_" + name)
    ONEOFF.append((name, coll.name, tuple(loc), rot))
    ROOTS[group].children.link(coll)
    acc.finish(coll)
    for ob in coll.objects:
        ob.location, ob.rotation_euler = loc, (0, 0, rot)
        if ob.type == "MESH":
            for p in ob.data.polygons:
                p.use_smooth = False


def flat(col, x0, y0, x1, y1, z, record=True):
    if record:
        FLATS.append((col, x0, y0, x1, y1, z))
    me = bpy.data.meshes.new("sa")
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.materials.append(material(col))
    ROOTS["Ground"].objects.link(bpy.data.objects.new("sa_" + col, me))


def paved(x0, y0, x1, y1, z=0.02, edge=True):
    flat("pave", x0, y0, x1, y1, z)
    if edge:
        long_y = (y1 - y0) >= (x1 - x0)
        for k in (0, 1):
            if long_y:
                ex = (x0, x1 - 0.22)[k]
                flat("gild", ex, y0, ex + 0.22, y1, z + 0.006)
            else:
                ey = (y0, y1 - 0.22)[k]
                flat("gild", x0, ey, x1, ey + 0.22, z + 0.007)


# ---------------------------------------------------------------- ground: flat lawns, avenue, cross walks, water channels
flat("outer", -HW - 90, -HL - 75, HW + 90, ARENA_Y + AH + 120, -0.08)
flat("lawn", -HW, -HL - st(76), HW, HL + st(14), 0.0)
paved(-AVE, -HL - st(76), AVE, HL + st(14), 0.03)
for cy in CROSS_Y:
    paved(-HW + 4, cy - 2.2, HW - 4, cy + 2.2, 0.018)
paved(CAMP_AT[0] + CAMP_R - 1.0, CAMP_AT[1] - 2.2, -AVE, CAMP_AT[1] + 2.2, 0.022)
SEGMENTS = []
breaks = sorted([-HL + 8.0] + [c for c in CROSS_Y] + [CAMP_AT[1], HL - 16.0] + [(a + b) / 2 for _, a, b in ZONES])
for a, b in zip(breaks, breaks[1:]):
    if b - a > 9.0:
        SEGMENTS.append((a + 3.4, b - 3.4))
for sx in (-1, 1):
    for a, b in SEGMENTS:
        x = sx * CANAL_X
        flat("marbleP", x - CANAL_HALF - 0.4, a - 0.4, x + CANAL_HALF + 0.4, b + 0.4, 0.04)
        flat("aqua", x - CANAL_HALF, a, x + CANAL_HALF, b, 0.05)
        for yy in (a - 0.4, b + 0.4):
            put("LightColumn", x, yy, "Landmarks", 0.45)

# ---------------------------------------------------------------- boundary: holy wall with white rock pillars behind it
GAP = 25.0                                  # opening at the bridges, wide enough for the two colossi at the north


def wall_edge(p0, p1, outward, gap=0.0):
    p0, p1, outward = Vector(p0), Vector(p1), Vector(outward)
    length, d = (p1 - p0).length, (p1 - p0).normalized()
    face = math.atan2(outward.y, outward.x) - math.pi / 2
    n = max(1, round(length / 24.0))
    k = length / n / 24.0
    for i in range(n):
        c = p0 + d * (i + 0.5) * length / n + outward * 1.4
        if gap and abs(c.x) < gap + 11.0 * k:
            continue
        put("HolyWall" if i % 2 == 0 else "HolyWallPlain", c.x, c.y, "Boundary", k, face)
    t = 4.0
    while t <= length:
        name = rng.choice(("CliffS", "CliffM", "CliffM", "CliffL"))
        sc = rng.uniform(0.8, 1.05)
        c = p0 + d * t + outward * (9.0 + {"CliffS": 0, "CliffM": 2, "CliffL": 4}[name])
        if not (gap and abs(c.x) < gap + 8.0):
            put(name, c.x, c.y, "Boundary", sc, face + rng.uniform(-0.08, 0.08))
        t += 15.0


wall_edge((-HW, -HL, 0), (-HW, HL, 0), (-1, 0, 0))
wall_edge((HW, -HL, 0), (HW, HL, 0), (1, 0, 0))
for sx in (-1, 1):
    put("HolyWall", sx * (HW - 12.5), -HL - 1.4, "Boundary", 1.0, math.pi)
    put("HolyWallPlain", sx * (HW - 36.5), -HL - 1.4, "Boundary", 1.0, math.pi)
    put("HolyWall", sx * (HW - 12.5), HL + 1.4, "Boundary", 1.0, 0.0)

# ---------------------------------------------------------------- camp (bottom-left)
put("Camp", CAMP_AT[0], CAMP_AT[1], "Camp", 1.0, math.pi / 2)
KEEP = [(CAMP_AT[0], CAMP_AT[1], CAMP_R + 2.0)]

# ---------------------------------------------------------------- monster packs on a grid (2 melee + 1 ranged)
PACKS, PACK_COUNT = [], []
COLS = (st(55), st(112))
for zi, (zname, y0, y1) in enumerate(ZONES):
    got = []
    for row, off in enumerate((32, 95, 158)):
        y = y0 + st(off)
        for sx in (-1, 1):
            for ci, cx in enumerate(COLS):
                x = sx * cx
                if zi == 0 and math.dist((x, y), CAMP_AT) < CAMP_R + st(55):
                    continue
                if zi == 1 and row == 1 and ci == 1:      # the two rotundas stand here
                    continue
                if zi == 2 and row == 1 and ci == 0:      # the two guardian statues stand here
                    continue
                got.append((x, y))
    PACKS += got
    PACK_COUNT.append(len(got))
for x, y in PACKS:
    put("MonsterPack", x, y, "Packs", 1.0, -(1 if x > 0 else -1) * math.pi / 2)
    KEEP.append((x, y, st(20)))

# ---------------------------------------------------------------- landmarks of the floor
mid = (ZONES[1][1] + ZONES[1][1] + st(190)) / 2
for sx in (-1, 1):
    ry = ZONES[1][1] + st(95)
    put("Rotunda", sx * st(115), ry, "Landmarks", 1.05)
    KEEP.append((sx * st(115), ry, 8.4))
    ay = ZONES[2][1] + st(95)
    put("AngelSword" if sx < 0 else "AngelSpear", sx * st(52), ay, "Landmarks", 1.25, sx * math.pi / 2 * -1)
    KEEP.append((sx * st(52), ay, 6.0))
for sx in (-1, 1):                                       # gates over the avenue at the zone lines and the entrance
    for cy in (-HL + 5.0,) + CROSS_Y:
        put("LightColumn", sx * (AVE + 1.2), cy - 3.2, "Landmarks", 1.2)
        put("LightColumn", sx * (AVE + 1.2), cy + 3.2, "Landmarks", 1.2)
for cy in (-HL + 5.0,) + CROSS_Y:
    put("HolyArch", 0, cy, "Landmarks", 2.1)
y, i = -HL + 13.0, 0
while y < HL - 22.0:
    if min(abs(y - c) for c in CROSS_Y + (CAMP_AT[1],)) > 5.5:
        for sx in (-1, 1):
            put("BlueBanner" if i % 2 else "HolyLamp", sx * (AVE + 0.8), y, "Landmarks", 1.15)
    y += 7.5
    i += 1
for y in (-HL + 30.0, 0.0, HL / 3 + 22.0, HL - 26.0):      # glowing seals on the avenue
    build(f"Seal{int(y)}", "Ground", lambda a: sigil(a, 0, AVE - 0.7), (0, y, -0.12))
for sx in (-1, 1):                                       # the colossi guard the way to the boss
    build(f"Colossus{sx}", "Landmarks", lambda a, s=sx: colossus(a, s * 16.0, 0.0, 2.0, s), (0, HL - 9.0, 0))
    KEEP.append((sx * 16.0, HL - 9.0, 9.0))

# ---------------------------------------------------------------- formal planting
def free(x, y, r):
    if abs(x) < CANAL_X + CANAL_HALF + 0.6 + r:
        return False
    if any(abs(y - c) < 2.4 + r * 0.7 for c in CROSS_Y):
        return False
    if x < -AVE and x > CAMP_AT[0] and abs(y - CAMP_AT[1]) < 2.4 + r * 0.7:
        return False
    return all((x - kx) ** 2 + (y - ky) ** 2 >= (r + kr) ** 2 for kx, ky, kr in KEEP)


TREES = ("WhiteTree", "GoldTree", "LilacTree")
for sx in (-1, 1):                                       # avenue of trees along both walls, x2 and x1 in turn
    y, i = -HL + 5.0, 0
    while y < HL - 4.0:
        x = sx * (HW - 4.5)
        if free(x, y, 1.5):
            big = i % 2 == 0
            name = "BlushTree" if big and i % 8 == 6 else TREES[(i // 2) % 3]
            put(name + ("X2" if big else "X1"), x, y, "Trees", rng.uniform(0.95, 1.1), rng.uniform(0, math.tau))
        y += 6.4
        i += 1
for cy in CROSS_Y:                                       # hedges along the cross walks
    for sx in (-1, 1):
        x = CANAL_X + 6.0
        while x < HW - 9.0:
            for side in (-1, 1):
                put("Hedge", sx * x, cy + side * 3.7, "GroundProps", 1.0)
            x += 6.2
BEDS = ("Flowers", "SunLilies", "BlushFlowers", "PearlMushrooms", "Flowers", "Grass")
gx = [CANAL_X + 4.6 + k * 6.4 for k in range(7)]
gy, y = [], -HL + 8.0
while y < HL - 6.0:
    gy.append(y)
    y += 6.4
for j, y in enumerate(gy):
    for i, ax in enumerate(gx):
        for sx in (-1, 1):
            x = sx * ax
            if abs(x) > HW - 8.5 or not free(x, y, 2.2):
                continue
            kind = (i + j) % 4
            if kind == 0 and free(x, y, 3.4):             # a tree in a round marble ring
                name = TREES[(i // 2 + j) % 3] + ("X2" if (i + j) % 8 == 0 else "X1")
                put(name, x, y, "Trees", 1.0, rng.uniform(0, math.tau))
            else:                                         # a square flower bed with a marble kerb
                for kx0, ky0, kx1, ky1 in ((-1.9, -1.9, 1.9, -1.6), (-1.9, 1.6, 1.9, 1.9), (-1.9, -1.6, -1.6, 1.6), (1.6, -1.6, 1.9, 1.6)):
                    flat("marbleP", x + kx0, y + ky0, x + kx1, y + ky1, 0.08, False)
                flat("lawn2", x - 1.6, y - 1.6, x + 1.6, y + 1.6, 0.012, False)
                BEDPOS.append((x, y))
                if kind == 2:
                    put("BushL" if (i % 2) else "BushS", x, y, "GroundProps", 1.0, rng.uniform(0, 6))
                else:
                    name = BEDS[(i + j * 2) % len(BEDS)]
                    for dx, dy in ((-0.7, -0.7), (0.7, 0.7), (-0.7, 0.8), (0.8, -0.7)):
                        put(name, x + dx, y + dy, "GroundProps", rng.uniform(0.75, 1.0), rng.uniform(0, 6))
y = -HL + 8.0
while y < HL - 6.0:                                      # rock groups of many sizes at the foot of the walls
    for sx in (-1, 1):
        x = sx * (HW - 1.8)
        put("RockL", x, y, "GroundProps", rng.uniform(0.5, 1.1), rng.uniform(0, 6))
        put("RockS", x - sx * 1.4, y + 1.5, "GroundProps", rng.uniform(0.8, 1.7), rng.uniform(0, 6))
    y += 11.0
for sx in (-1, 1):                                       # benches and sun dials by the cross walks
    for cy in CROSS_Y:
        put("MarbleBench", sx * (CANAL_X + 3.2), cy - 5.6, "GroundProps", 1.0, 0.0)
    put("SunDial", sx * st(34), -HL + st(95), "Landmarks", 0.8) if sx > 0 else None
    put("Fountain", sx * st(33), mid, "Landmarks", 0.62)

# ---------------------------------------------------------------- the lake and the bridge to the boss
LAKE0, LAKE1 = HL + st(14), ARENA_Y - AH
BHW = st(26.5) / 2
flat("marbleP", -HW, LAKE0 - 0.6, HW, LAKE0, 0.1)
flat("aqua", -HW - 40, LAKE0, HW + 40, LAKE1, -0.02)


def bridge(a):
    y = LAKE0 - 0.5
    while y < LAKE1 + 0.5:
        box(a, "marbleP", (0, y + 0.6, 0.12), (BHW * 2, 1.2, 0.2))
        box(a, "paveD", (0, y + 0.04, 0.23), (BHW * 2, 0.12, 0.04))
        y += 1.2
    L = LAKE1 - LAKE0
    for sx in (-1, 1):
        box(a, "gild", (sx * BHW, (LAKE0 + LAKE1) / 2, 1.15), (0.36, L, 0.2))
        for k in range(int(L / 2.0) + 1):
            box(a, "marbleP", (sx * BHW, LAKE0 + k * 2.0, 0.65), (0.34, 0.34, 0.9))
        for yy in (LAKE0, (LAKE0 + LAKE1) / 2, LAKE1):
            box(a, "stoneH", (sx * (BHW + 0.5), yy, 2.2), (1.1, 1.1, 4.4))
            crystal(a, sx * (BHW + 0.5), yy, 4.4, 1.8, 0.55, "gild")
            torus(a, "halo", (sx * (BHW + 0.5), yy, 6.8), 0.75, 0.09, 0.0, 0.0, 18)
    for yy in (LAKE0 + L * 0.28, LAKE0 + L * 0.72):        # arches of light over the way
        pointed_arch(a, 0, yy, BHW * 2 + 1.0, 5.6, 0.7, "marbleP", "gild")


build("BossBridge", "Landmarks", bridge)
for sx in (-1, 1):
    for yy in (LAKE0 + 6.0, LAKE1 - 7.0):
        put("WaterRock", sx * (HW - 10), yy, "Landmarks", 1.2, sx * -math.pi / 2)
        put("Pool", sx * 19.0, yy, "Landmarks", 0.8, 0.0, -0.15)

# ---------------------------------------------------------------- boss arena (standard: 210 x 210, both ends identical)
INNER = st(145) / 2                                        # open fight square
WALL_H = 12.5
GATE = st(22) / 2


def wall_run(a, axis, fixed, u0, u1):
    """tall white wall with stained glass on both faces; axis 'x' = runs east-west"""
    n = max(1, round((u1 - u0) / 6.2))
    w = (u1 - u0) / n
    for i in range(n):
        u = u0 + (i + 0.5) * w

        def P(du, dd, z):
            return (u + du, fixed + dd, z) if axis == "x" else (fixed + dd, u + du, z)

        def D(su, sd, sz):
            return (su, sd, sz) if axis == "x" else (sd, su, sz)

        box(a, "marbleP", P(0, 0, WALL_H / 2), D(w, 1.6, WALL_H))
        box(a, "gild", P(0, 0, WALL_H + 0.2), D(w + 0.05, 2.0, 0.4))
        box(a, "marbleP", P(0, 0, WALL_H + 0.9), D(w * 0.4, 1.7, 1.0))
        crystal(a, *P(0, 0, WALL_H + 1.4), 1.4, 0.5, "gild")
        box(a, "stoneH", P(-w / 2, 0, WALL_H / 2 + 0.4), D(0.9, 2.5, WALL_H + 0.8))
        for side in (-1, 1):
            for k in range(5):
                box(a, GLASS[(k + i) % 4], P(0, side * 0.84, 3.6 + k * 1.35), D(w * 0.36, 0.1, 1.2))
            for e in (-1, 1):
                box(a, "gild", P(e * w * 0.22, side * 0.87, 6.3), D(0.22, 0.14, 7.4))
            tube(a, "gild", [Vector(P(-w * 0.22, side * 0.9, 10.0)), Vector(P(0, side * 0.9, 11.6)), Vector(P(w * 0.22, side * 0.9, 10.0))],
                 [0.2] * 3, sides=5)


def gatehouse(a):
    """built facing -y at y = 0: the same piece at both ends of the arena"""
    for sx in (-1, 1):
        box(a, "marbleP", (sx * (GATE + 2.0), 0, 8.0), (4.0, 4.0, 16.0))
        for side in (-1, 1):
            window(a, sx * (GATE + 2.0), side * 2.1, 4.0, 2.2, 7.0)
        spire_tower(a, sx * (GATE + 6.2), 0, 0, 2.6, 21.0)
    box(a, "marbleP", (0, 0, 15.0), (GATE * 2 + 0.2, 3.2, 3.0))
    box(a, "gild", (0, 0, 16.7), (GATE * 2 + 8.6, 4.4, 0.5))
    gable(a, -1.0, 16.9, GATE * 2 + 8.0, 8.0)
    for side in (-1, 1):
        y = side * 1.75
        pointed_arch(a, 0, y, GATE * 2, 9.0, 0.8, "gild", "gildD")
        torus(a, "gild", (0, y, 19.6), 1.8, 0.28, 0.0, 0.0, 26)
        for i in range(12):
            t = i * math.tau / 12
            blade(a, GLASS[i % 4], (math.cos(t) * 0.35, y, 19.6 + math.sin(t) * 0.35), (math.cos(t) * 1.65, y, 19.6 + math.sin(t) * 1.65), 0.3, 0.12)


def arena_floor(a):
    box(a, "stoneH", (0, 0, 0.02), (AH * 2, AH * 2, 0.08))
    box(a, "pave", (0, 0, 0.08), (INNER * 2, INNER * 2, 0.06))
    for k in range(-5, 6):
        for q in (("x", k * INNER / 5.5), ("y", k * INNER / 5.5)):
            size = (INNER * 2, 0.09, 0.02) if q[0] == "x" else (0.09, INNER * 2, 0.02)
            box(a, "paveD", (0, q[1], 0.12) if q[0] == "x" else (q[1], 0, 0.121), size)
    R = st(60)
    for r, t, col in ((R, 0.4, "sigil"), (R - 1.4, 0.12, "gild"), (R * 0.62, 0.16, "gild"), (R * 0.3, 0.2, "sigil")):
        for i in range(96):
            a0, a1 = i * math.tau / 96, (i + 1) * math.tau / 96
            quad(a, col, [(math.cos(u) * rr, math.sin(u) * rr, 0.145 + t * 0.01) for u, rr in ((a0, r - t), (a0, r + t), (a1, r + t), (a1, r - t))])
    for k in range(8):
        t = k * math.tau / 8
        box(a, "gild", (math.cos(t) * R * 0.46, math.sin(t) * R * 0.46, 0.15), (R * 0.32, 0.3, 0.05), rotz=t)
        box(a, "royal", (math.cos(t) * R * 0.81, math.sin(t) * R * 0.81, 0.15), (R * 0.22, 1.1, 0.05), rotz=t)
    # shallow water channels in the border band, broken in front of the gates
    mid_band = (INNER + AH - 0.8) / 2
    for side in (-1, 1):
        box(a, "aqua", (side * mid_band, 0, 0.13), (2.4, INNER * 1.7, 0.06))
        for sx in (-1, 1):
            box(a, "aqua", (sx * (INNER + GATE + 2.4) / 2, side * mid_band, 0.132), (INNER - GATE - 4.0, 2.4, 0.06))


build("ArenaFloor", "Ground", arena_floor, (0, ARENA_Y, 0))


def arena_walls(a):
    wall_run(a, "y", -AH, -AH, AH)
    wall_run(a, "y", AH, -AH, AH)
    for fixed in (-AH, AH):
        wall_run(a, "x", fixed, -AH, -(GATE + 8.6))
        wall_run(a, "x", fixed, GATE + 8.6, AH)
    for cx in (-AH, AH):
        for cy in (-AH, AH):
            spire_tower(a, cx, cy, 0, 3.0, 19.0)


build("ArenaWalls", "Boundary", arena_walls, (0, ARENA_Y, 0))
build("GateSouth", "Landmarks", gatehouse, (0, ARENA_Y - AH, 0))
build("GateNorth", "Landmarks", gatehouse, (0, ARENA_Y + AH, 0), math.pi)
corner = (INNER + AH - 0.8) / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        put("AngelSpear" if sy > 0 else "AngelSword", sx * corner, ARENA_Y + sy * corner, "Landmarks", 0.85, sx * -math.pi / 2)
    for off in (-14.0, 0.0, 14.0):
        put("LightColumn", sx * (INNER + 1.2), ARENA_Y + off, "Landmarks", 1.35)
        put("BlueBanner", sx * (AH - 1.8), ARENA_Y + off + 7.0, "Landmarks", 1.7, sx * -math.pi / 2)


# ---------------------------------------------------------------- behind the arena: the sun ring and the world tree
HALO_Y, HALO_Z, HALO_R = ARENA_Y + AH + 20.0, 36.0, 18.0


def halo_with_piers(a):
    great_halo(a, 0, HALO_Z, HALO_R)
    root = HALO_Z - HALO_R * 0.75
    for sx in (-1, 1):
        box(a, "marbleP", (sx * 12.0, 0.5, root / 2), (5.0, 5.0, root), taper=0.8)
        box(a, "gild", (sx * 12.0, 0.5, root), (5.4, 5.4, 0.6))
    box(a, "marbleP", (0, 0, (HALO_Z - HALO_R) / 2), (9.0, 4.0, HALO_Z - HALO_R), taper=0.55)


build("GreatHalo", "Landmarks", halo_with_piers, (0, HALO_Y, 0))
build("WorldTree", "Trees", lambda a: grand_tree(a, random.Random(77), 0.0, 1.32), (0, HALO_Y + 34.0, 0))


_ir = random.Random(78)
for _n, (x, y, z, rad, f) in enumerate(((-92, -62, 26, 6.0, 18), (94, -30, 34, 7.0, 22), (-98, 22, 42, 7.5, 28), (90, 62, 24, 5.5, 16),
                                        (-84, 92, 30, 6.0, 20), (84, ARENA_Y - 20, 44, 8.0, 30), (-80, ARENA_Y, 36, 7.0, 26),
                                        (-62, ARENA_Y + 62, 58, 8.0, 34), (70, ARENA_Y + 56, 52, 6.5, 30))):
    build(f"Island{_n}", "Landmarks", lambda a: island(a, _ir, 0, 0, z, rad, f), (x, y, 0))

# ---------------------------------------------------------------- checks + data
gaps = [math.dist(a, b) * S for i, a in enumerate(PACKS) for b in PACKS[i + 1:]]
camp_gap = (min(math.dist(p, CAMP_AT) for p in PACKS) - CAMP_R) * S
print("packs per zone", PACK_COUNT, "| min pack gap", round(min(gaps)), "studs | nearest pack to camp fence", round(camp_gap))
print("kit instances", len(LAYOUT), "| est. MeshParts", sum(len(PROTO[e["prop"]].objects) for e in LAYOUT))
with open(os.path.join(OUT, "floor7_layout.json"), "w", encoding="utf-8") as f:
    json.dump({"size_studs": [312, 572], "origin": "floor centre; x/z = Roblox offsets", "arena_centre_z": round(ARENA_Y * S, 1),
               "packs": [[round(-x * S, 1), round(y * S, 1)] for x, y in PACKS], "props": LAYOUT}, f)

# ---------------------------------------------------------------- labels, light, cameras
textmat = bpy.data.materials.get("SN_Text")
labels = [(z[0], HW + 26, (z[1] + z[2]) / 2) for z in ZONES] + [("BOSS ARENA", HW + 26, ARENA_Y), ("CAMP", -HW - 58, CAMP_AT[1])]
for body, lx, ly in labels:
    cu = bpy.data.curves.new("zone", "FONT")
    cu.body, cu.align_x, cu.size = body, "LEFT", 7.0
    if textmat:
        cu.materials.append(textmat)
    t = bpy.data.objects.new("Label_" + body[:5], cu)
    t.location = (lx, ly, 40.0)
    ROOTS["Labels"].objects.link(t)
sun = bpy.data.objects.new("SA_Sun", bpy.data.lights.new("SA_Sun", "SUN"))
sun.data.energy, sun.data.color = 2.4, (1.0, 0.9, 0.68)
sun.rotation_euler = (math.radians(48), 0, math.radians(-34))
scn.collection.objects.link(sun)
w = bpy.data.worlds.get("SA_World") or bpy.data.worlds.new("SA_World")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*lin(hexc("6FA8E8")), 1)
bg.inputs["Strength"].default_value = 0.66
scn.world = w
cam = bpy.data.objects.new("SA_Cam", bpy.data.cameras.new("SA_Cam"))
scn.collection.objects.link(cam)
cam.data.clip_end = 3000
scn.camera = cam


def shot(name, loc, target, res, lens=None, ortho=None, labels=False, top=False):
    ROOTS["Labels"].hide_render = not labels
    cam.location = loc
    cam.rotation_euler = (0, 0, 0) if top else (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    scn.render.resolution_x, scn.render.resolution_y = res
    scn.render.filepath = os.path.join(OUT, f"Floor_{name}.png")
    bpy.ops.render.render(write_still=True)


TOP_MID = (-HL - 24 + ARENA_Y + AH + 66) / 2
for _v in _VIEWS:
    if _v == "top":
        shot("top", (0, TOP_MID, 900), None, (1200, 1900), ortho=(ARENA_Y + AH + 66) - (-HL - 24), labels=True, top=True)
    elif _v == "overview":
        shot("overview", (-120, -HL - 135, 190), (0, 36, 0), (1700, 1300), lens=34)
    elif _v == "arena":
        shot("arena", (-78, ARENA_Y - 105, 92), (0, ARENA_Y + 8, 6), (1700, 1100), lens=33)
    elif _v == "walk":
        shot("walk", (0, HL - 62, 13), (0, ARENA_Y, 27), (1700, 1000), lens=24)
ROOTS["Labels"].hide_render = False
