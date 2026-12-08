"""
Aetherspire Online - Floor 5 "Cinder Depths": WHOLE-FLOOR LAYOUT from the prop kit (user 2026-12-07: "import it into the
map, don't forget the camp and the monster spawn points"). Same method and sizes as frost_floor.py:
usable 312 x 572 studs, the map runs EDGE past both ends, red peaks OUTSIDE the floor, openings only at the bridges.
Zones south -> north: Ashen Tunnels 61-65, Lava Rivers 66-70, Obsidian Forge 71-75; 10 packs each (2 melee + 1 ranged).
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/cinder_floor.py", encoding="utf-8").read(), {})
Scene "CinderFloor"; renders Floor5Cinder/Floor_<view>.png; positions -> Floor5Cinder/floor5_layout.json
"""
import bpy, bmesh, math, os, random, json
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["KIT_RENDER"] = []
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "cinder_kit.py"), encoding="utf-8").read(), _ns)

S = 2.85
HW, HL = 312 / S / 2, 572 / S / 2
PACK_GAP = 55 / S
PATCH_R = 14 / S
CLEAR_R = 20 / S
# user 2026-12-07: camp in the middle of the map, on the right-hand side (walking north = Blender +X), between the two lava rivers
CAMP_AT = (HW - 21.0, -15.0)
CAMP_R = 11.4
CAMP_YAW = -math.pi / 2          # a palisade gate faces the main road
T0 = -HL + 34.0                  # the main road meanders from here
BRIDGE_HALF = 26.5 / S / 2 + 1.5
EDGE = 76 / S
ZONES = [("Ashen Tunnels  Lv 61-65", -HL, -HL / 3), ("Lava Rivers  Lv 66-70", -HL / 3, HL / 3), ("Obsidian Forge  Lv 71-75", HL / 3, HL)]
# user 2026-12-07: ONE winding lava stream from the lower right corner to the upper left corner (no streams across the floor)
RIVER_CTRL = [(60, -64), (42, -53), (24, -42), (10, -36.5), (-8, -35.5), (-22, -28), (-32, -12), (-27, 6), (-30, 24),
              (-38, 42), (-39, 60), (-46, 76), (-60, 88)]
CROSS = (-6.0, -36.0)          # where the main road goes over it, on the only bridge
RIVER_HALF = 6.0 / S


def _smooth(c, n=8):
    out = []
    for i in range(len(c) - 1):
        p0, p1, p2, p3 = c[max(i - 1, 0)], c[i], c[i + 1], c[min(i + 2, len(c) - 1)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[d] + (-p0[d] + p2[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t * t
                                    + (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t ** 3) for d in (0, 1)))
    out.append(c[-1])
    return out


RIVER = _smooth(RIVER_CTRL)


_RD = {}


def river_dist(x, y):
    key = (round(x * 2), round(y * 2))        # cached on a half-metre grid
    if key not in _RD:
        _RD[key] = _river_dist(key[0] / 2, key[1] / 2)
    return _RD[key]


def _river_dist(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(RIVER, RIVER[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best

rng = random.Random(505)
PAL.update({"groundA": hexc("56484A"), "groundOut": hexc("3C3036"), "trail": hexc("806C68"), "road": hexc("8A8084")})


def _wander(y):
    t = min(1.0, max(0.0, (y - (T0 + 14)) / 20.0)) * min(1.0, max(0.0, (HL - 8 - y) / 20.0))
    t *= min(1.0, max(0.0, (HL / 3 - y) / 14.0))   # straight from before the forge gate on
    return -13.0 * math.sin((y - T0) / 26.0) * t


def trail_x(y):
    w = max(0.0, min(1.0, (22.0 - abs(y - CROSS[1])) / 11.0))
    w = w * w * (3 - 2 * w)
    return _wander(y) * (1 - w) + CROSS[0] * w


# ---------------------------------------------------------------- scene + prototypes
def new_scene():
    scn = bpy.data.scenes.get("CinderFloor") or bpy.data.scenes.new("CinderFloor")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
        bpy.data.collections.remove(c)
    return scn


PROTO = {}
for _c in list(bpy.data.collections):
    if _c.name.startswith("CP_"):
        bpy.data.collections.remove(_c)
for _c in list(KIT_SCENE.collection.children):
    name = _c.name[3:]
    meshes = [o for o in _c.objects if o.type == "MESH"]
    if not meshes:
        continue
    pc = bpy.data.collections.new("CP_" + name)
    for o in meshes:
        pc.objects.link(o)
    pc.instance_offset = meshes[0].location
    PROTO[name] = pc

scn = new_scene()
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass
ROOTS = {}
for _n in ("Ground", "Mountains", "Landmarks", "Trees", "GroundProps", "Packs", "Camp", "Labels"):
    ROOTS[_n] = bpy.data.collections.new("CF_" + _n)
    scn.collection.children.link(ROOTS[_n])
LAYOUT = []


def put(name, x, y, group, scale=1.0, rot=0.0, z=0.0):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = PROTO[name]
    e.location = (x, y, z)
    e.scale = (scale, scale, scale)
    e.rotation_euler = (0, 0, rot)
    e.empty_display_size = 0.1
    ROOTS[group].objects.link(e)
    LAYOUT.append({"prop": name, "group": group, "x": round(-x * S, 2), "z": round(y * S, 2), "y": round(z * S, 2),
                   "scale": round(scale, 2), "yaw": round(math.degrees(rot), 1)})
    return e


def flat(col, pts, z, group="Ground"):
    me = bpy.data.meshes.new("cf")
    me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))])
    me.materials.append(material(col))
    ob = bpy.data.objects.new("cf_" + col, me)
    ROOTS[group].objects.link(ob)
    return ob


# ---------------------------------------------------------------- ground, trail, lava
flat("groundOut", [(-HW - 150, -HL - 60), (HW + 70, -HL - 60), (HW + 70, HL + 60), (-HW - 150, HL + 60)], -0.06)
flat("groundA", [(-HW, -HL - EDGE), (HW, -HL - EDGE), (HW, HL + EDGE), (-HW, HL + EDGE)], 0.0)
y = -HL - EDGE
while y < HL + EDGE:
    x, nx = trail_x(y), trail_x(y + 2.2)
    col = "road" if y > HL / 3 + 2 else "trail"
    flat(col, [(x - 3.0, y), (x + 3.0, y), (nx + 3.0, y + 2.3), (nx - 3.0, y + 2.3)], 0.02)
    y += 2.2
for (ax, ay), (bx, by) in zip(RIVER, RIVER[1:]):
    if abs((ax + bx) / 2) > HW:
        continue
    d = Vector((by - ay, ax - bx)).normalized() * RIVER_HALF
    flat("lava", [(ax - d.x, ay - d.y), (bx - d.x, by - d.y), (bx + d.x, by + d.y), (ax + d.x, ay + d.y)], 0.03)

# ---------------------------------------------------------------- red peak wall + volcano
sizes = {"PeaksS": 7.0, "PeaksM": 9.5, "PeaksL": 12.5}


def wall_edge(p0, p1, outward, gap=False):
    p0, p1, outward = Vector(p0), Vector(p1), Vector(outward)
    length = (p1 - p0).length
    d = (p1 - p0).normalized()
    t = 0.0
    face = math.atan2(outward.y, outward.x) - math.pi / 2
    while t <= length:
        name = rng.choice(("PeaksS", "PeaksM", "PeaksM", "PeaksL"))
        sc = rng.uniform(0.85, 1.15)
        R = sizes[name] * sc
        c = p0 + d * t + outward * (min(R * 0.95, EDGE - R * 0.8) if gap else R * 0.95)
        if not (gap and abs(c.x) < BRIDGE_HALF + R * 1.35):
            put(name, c.x, c.y, "Mountains", sc, face + rng.uniform(-0.12, 0.12))
        t += R * 1.1
    if gap:
        for sx in (-1, 1):
            put("PeaksS", sx * (BRIDGE_HALF + 11.0), p0.y + outward.y * 10.0, "Mountains", 1.0, face)


wall_edge((-HW, -HL, 0), (-HW, HL, 0), (-1, 0, 0))
wall_edge((HW, -HL, 0), (HW, HL, 0), (1, 0, 0))
wall_edge((-HW, -HL, 0), (HW, -HL, 0), (0, -1, 0), gap=True)
wall_edge((-HW, HL, 0), (HW, HL, 0), (0, 1, 0), gap=True)

# ---------------------------------------------------------------- camp
put("Camp", CAMP_AT[0], CAMP_AT[1], "Camp", 1.0, CAMP_YAW)
# side road from the main road to the camp gate
SIDE = []
_x0, _x1 = trail_x(CAMP_AT[1]), CAMP_AT[0] - CAMP_R + 1.0
for k in range(13):
    SIDE.append((_x0 + (_x1 - _x0) * k / 12, CAMP_AT[1]))
for (xa, ya), (xb, yb) in zip(SIDE, SIDE[1:]):
    flat("trail", [(xa, ya - 2.4), (xb, yb - 2.4), (xb, yb + 2.4), (xa, ya + 2.4)], 0.025)
KEEP = [(CAMP_AT[0], CAMP_AT[1], CAMP_R + 3.0), (0, -HL + 4, 10.0), (0, HL - 4, 10.0)]


KEEP += [(x, y, 3.2) for x, y in SIDE[1:]]


SOFT = ("LavaPoolS", "LavaVent", "RuneStone", "ChainPosts", "BrokenPillar", "IngotStack", "CratesBarrel", "OreCart")
SOFT_AT = []          # small scenery that gives way to a monster camp


def structure(name, x, y, r, scale=1.0, rot=0.0, z=0.0):
    if math.dist((x, y), CAMP_AT) < CAMP_R + 1.5 + r * 0.6 or (abs(y - CAMP_AT[1]) < 3.0 + r * 0.5 and trail_x(y) + 3 < x < CAMP_AT[0]):
        return   # nothing on the camp or its side road
    put(name, x, y, "Landmarks", scale, rot, z)
    KEEP.append((x, y, r))
    if name in SOFT:
        SOFT_AT.append((len(KEEP) - 1, len(LAYOUT) - 1, x, y, r))


def inward(x):
    """yaw that turns a prop's front (-Y) towards the middle of the floor"""
    return math.pi / 2 if x < 0 else -math.pi / 2


# Ashen Tunnels (south): mine mouths in the walls, hoists, carts
for x, y, sc in ((-HW + 9, -HL + 31, 1.0), (HW - 9, -HL + 21, 1.15), (-HW + 9, -HL + 13, 0.9)):
    structure("MineEntrance", x, y, 8.0 * sc, sc, inward(x))
    structure("OreCart", x - math.copysign(11.0, x), y + 4.5, 2.5, 1.0, inward(x) + math.pi / 2)
    structure("CratesBarrel", x - math.copysign(8.0, x), y - 7.5, 2.2, 1.2, rng.uniform(0, 6))
for x, y, sc in ((-25, -HL + 24, 1.15), (27, -HL + 31, 1.0), (30, -HL + 13, 1.2)):
    structure("MineHoist", x, y, 5.0 * sc, sc, rng.uniform(-0.6, 0.6))
for n, x, y in (("OreCart", -19, -HL + 36), ("CratesBarrel", 18, -HL + 24), ("CratesBarrel", -16, -HL + 20)):
    structure(n, x, y, 2.2, 1.0, rng.uniform(0, 6))
for yy in (-HL + 12, -HL + 50, -HL + 60, -HL + 70):
    structure("LanternPost", trail_x(yy) + 5.8, yy, 1.0, 1.2, math.pi)
    structure("LanternPost", trail_x(yy) - 5.8, yy, 1.0, 1.2, 0.0)

# the stream's one bridge, small falls where it comes out of the walls, and a few small pools
structure("StoneBridge", CROSS[0], CROSS[1] + 0.2, 7.0, 1.0, 0.0, -0.05)
for sx in (-1, 1):
    KEEP.append((CROSS[0] + sx * 6.0, CROSS[1], 2.0))
for x, y, sc in ((49, -57, 0.65), (-49, 81, 0.65), (47, 22, 0.5), (-47, -46, 0.45)):
    structure("LavaFall", x, y, 7.0 * sc, sc, inward(x))
for x, y, sc in ((22, -22, 0.8), (-46, -6, 0.9), (-18, -52, 0.75), (16, 4, 0.8), (34, 14, 1.0), (-14, 26, 0.85), (24, 30, 0.75),
                 (40, -42, 0.8), (-46, 30, 0.7), (-14, -8, 0.7), (20, -62, 0.7), (14, HL - 40, 0.75), (-12, HL - 44, 0.75),
                 (32, HL / 3 + 18, 0.8)):
    if river_dist(x, y) > 6.0:
        structure("LavaPoolS", x, y, 2.6 * sc + 0.8, sc, rng.uniform(0, 6))
for x, y in ((-16, -8), (19, -2), (-35, 12), (28, 14), (12, 30), (-11, 31), (42, -24), (-40, -24)):
    structure("LavaVent", x, y, 2.2, rng.uniform(0.9, 1.5), rng.uniform(0, 6))
for yy in (-45, -27, -3, 15, 26):
    structure("RuneStone", trail_x(yy) + (5.6 if yy % 2 else -5.6), yy, 1.4, 1.2, rng.uniform(-0.3, 0.3))
structure("ChainPosts", trail_x(2) + 13.0, 2, 5.0, 1.0, math.pi / 2)

# Obsidian Forge (north): gate, forge road with channels and braziers, anvil, crucibles, furnaces
gy = HL / 3 + 9.0
structure("ForgeGate", 0, gy, 14.0, 1.0)
for sx in (-1, 1):
    structure("ForgeWall", sx * 20.0, gy + 0.5, 7.0)
    structure("ForgeWallBroken", sx * 34.0, gy + 2.0, 7.0, 1.0, sx * 0.15)
    structure("ForgeBanner", sx * 8.6, gy - 5.0, 1.0, 1.2)
    structure("ForgeBanner", sx * 8.6, HL - 14, 1.0, 1.2)
yy = gy + 8.0
while yy < HL - 8:
    for sx in (-1, 1):
        structure("Brazier", sx * 4.8, yy, 0.8, 1.1)
    yy += 11.0
structure("GiantAnvil", -21, gy + 20, 9.0, 1.25, math.radians(25))
structure("Crucible", 25, gy + 20, 7.0, 1.15, math.radians(-70))
structure("Crucible", -21, HL - 22, 7.0, 1.0, math.radians(60))
for x, y, sc in ((38, gy + 38, 1.2), (-20, HL - 11, 1.0), (22, HL - 16, 1.1)):
    structure("Furnace", x, y, 4.0 * sc, sc, inward(x))
    structure("IngotStack", x - math.copysign(5.0, x), y - 2.0, 1.8, 1.3, rng.uniform(0, 6))
for x, y in ((-16, gy + 14), (17, gy + 34), (-30, HL - 36), (36, HL - 34)):
    structure("BrokenPillar", x, y, 3.5, 1.1, rng.uniform(0, 6))
for sx in (-1, 1):
    structure("ForgeWall", sx * 34.0, HL - 8, 7.0)
    structure("ForgeWallBroken", sx * 21.0, HL - 8, 7.0, 1.0, -sx * 0.1)


def free(x, y, r):
    return all((x - kx) ** 2 + (y - ky) ** 2 >= (r + kr) ** 2 for kx, ky, kr in KEEP)


# ---------------------------------------------------------------- small volcanoes (user 2026-12-07)
# The giant volcano beside the map is gone: the same mountain, shrunk, stands here and there ON the floor.
VOLCANOES = []
for zone, (zname, y0, y1) in enumerate(ZONES):
    want, got, tries = (2, 3, 2)[zone], 0, 0
    while got < want and tries < 6000:
        tries += 1
        sc = rng.uniform(0.12, 0.17)
        r = 35.0 * sc
        x, y = rng.uniform(-HW + r + 1, HW - r - 1), rng.uniform(y0 + r + 1, y1 - r - 1)
        if abs(x - trail_x(y)) < r + 5.0 or river_dist(x, y) < r + RIVER_HALF + 2.0 or not free(x, y, r * 0.9):
            continue
        if math.dist((x, y), CAMP_AT) < CAMP_R + r + 6 or any(math.dist((x, y), v) < 30 for v in VOLCANOES):
            continue
        structure("Volcano", x, y, r, sc, rng.uniform(0, math.tau))
        VOLCANOES.append((x, y))
        got += 1
print("small volcanoes:", len(VOLCANOES))

# ---------------------------------------------------------------- monster packs: 10 per zone, 55+ studs apart
def near_river(x, y, gap):
    return river_dist(x, y) < RIVER_HALF + gap


def sample_packs(y0, y1, want=10):
    best = []
    for attempt in range(250):
        got = []
        for i in range(2500):
            x = rng.uniform(-HW + PATCH_R + 3, HW - PATCH_R - 3)
            y = rng.uniform(y0 + PATCH_R + 1, y1 - PATCH_R - 1)
            if abs(x - trail_x(y)) < PATCH_R + 5.3 or not free(x, y, PATCH_R + 0.5):
                continue
            if (x - CAMP_AT[0]) ** 2 + (y - CAMP_AT[1]) ** 2 < (CAMP_R + PACK_GAP) ** 2:
                continue
            if near_river(x, y, PATCH_R + 1.5):
                continue
            if any((x - a) ** 2 + (y - b) ** 2 < PACK_GAP ** 2 for a, b in got + PACKS):
                continue
            got.append((x, y))
            if len(got) == want:
                return got
        if len(got) > len(best):
            best = got
    return best


_hard = [k for i, k in enumerate(KEEP) if i not in {a[0] for a in SOFT_AT}]
_all, KEEP[:] = list(KEEP), _hard
PACKS = []
PACK_COUNT = []
for zname, y0, y1 in ZONES:
    got = sample_packs(y0, y1)
    PACKS += got
    PACK_COUNT.append(len(got))
KEEP[:] = _all
_gone = [LAYOUT[i] for _, i, x, y, r in SOFT_AT if any(math.dist((x, y), p) < PATCH_R + r for p in PACKS)]
for e in _gone:
    LAYOUT.remove(e)
    for ob in list(ROOTS["Landmarks"].objects):
        if ob.instance_collection == PROTO[e["prop"]] and abs(ob.location.x + e["x"] / S) < 0.01 and abs(ob.location.y - e["z"] / S) < 0.01:
            bpy.data.objects.remove(ob, do_unlink=True)
print("taken for monster camps:", len(_gone))
for x, y in PACKS:
    side = 1 if x > trail_x(y) else -1
    put("MonsterPack", x, y, "Packs", 1.0, -side * math.pi / 2)
    KEEP.append((x, y, CLEAR_R))


# ---------------------------------------------------------------- scenery (floor standard: dense, x1 / x2 mixed)
def scatter(count, choose, radius, trail_gap, group, zone=None):
    n = 0
    for i in range(count * 40):
        if n >= count:
            break
        name, sc, r = choose()
        y0, y1 = (-HL, HL) if zone is None else ZONES[zone][1:]
        x = rng.uniform(-HW + 1.5, HW - 1.5)
        y = rng.uniform(y0 + 1.5, y1 - 1.5)
        rr = r * sc
        if abs(x - trail_x(y)) < trail_gap + rr * 0.5 or not free(x, y, rr * radius) or near_river(x, y, 0.6 + rr * 0.3):
            continue
        put(name, x, y, group, sc, rng.uniform(0, math.tau))
        if group == "Trees":
            KEEP.append((x, y, rr * 0.35))
        n += 1
    return n


TREE_R = {"EmberTreeX1": 2.4, "EmberTreeX2": 2.4, "FlameTreeX1": 2.4, "PlumTreeX1": 2.4, "PlumTreeX2": 2.4, "AshTreeX1": 2.4, "CharredTree": 1.6}
BIG = {"EmberTreeX1": "EmberTreeX2", "PlumTreeX1": "PlumTreeX2"}


def tree_for(mix):
    def choose():
        name = rng.choices([m[0] for m in mix], [m[1] for m in mix])[0]
        big = rng.random() < 0.5
        if big and name in BIG:
            return BIG[name], rng.uniform(0.9, 1.1), TREE_R[name] * 2
        sc = (1.6 if big else 1.0) * rng.uniform(0.9, 1.1)
        return name, sc, TREE_R[name]
    return choose


# trees thick along the walls first (they hide the foot of the peaks)
edge_mix = tree_for((("EmberTreeX1", 5), ("FlameTreeX1", 2), ("PlumTreeX1", 2), ("AshTreeX1", 1)))
for i in range(650):
    y = rng.uniform(-HL + 2, HL - 2)
    x = rng.choice((-1, 1)) * (HW - rng.uniform(0.5, 6.0))
    if rng.random() < 0.28:
        x, y = rng.uniform(-HW + 2, HW - 2), rng.choice((-1, 1)) * (HL - rng.uniform(0.5, 6.0))
    name, sc, r = edge_mix()
    if abs(x - trail_x(y)) > 8 and free(x, y, r * sc * 0.35) and not near_river(x, y, 2.0):
        put(name, x, y, "Trees", sc, rng.uniform(0, math.tau))
        KEEP.append((x, y, r * sc * 0.35))

scatter(60, tree_for((("EmberTreeX1", 5), ("AshTreeX1", 3), ("CharredTree", 2), ("PlumTreeX1", 1))), 0.8, 5.0, "Trees", 0)
scatter(50, tree_for((("FlameTreeX1", 4), ("EmberTreeX1", 3), ("CharredTree", 3), ("PlumTreeX1", 2))), 0.8, 5.0, "Trees", 1)
scatter(40, tree_for((("PlumTreeX1", 4), ("CharredTree", 4), ("AshTreeX1", 2), ("EmberTreeX1", 2))), 0.8, 5.0, "Trees", 2)


def pick(*items):
    def choose():
        name, lo, hi, r = rng.choice(items)
        return name, rng.uniform(lo, hi), r
    return choose


scatter(150, pick(("BushS", 0.9, 1.2, 1.4), ("BushL", 0.9, 1.1, 2.0)), 0.7, 3.8, "GroundProps")
scatter(130, pick(("RockS", 0.8, 1.6, 0.8), ("RockS", 1.0, 2.0, 0.8), ("RockL", 0.6, 1.2, 1.8)), 0.8, 3.8, "GroundProps")
scatter(320, pick(("DryGrass", 0.8, 1.6, 0.6), ("FireFlowers", 0.8, 1.5, 0.6)), 0.4, 3.2, "GroundProps")
scatter(45, pick(("BasaltColumns", 0.7, 1.4, 2.4), ("ObsidianShards", 0.8, 2.0, 1.2)), 0.8, 4.0, "GroundProps")
scatter(30, pick(("CharredLog", 0.8, 1.3, 1.4)), 0.8, 3.8, "GroundProps", 0)
scatter(30, pick(("FireMushrooms", 0.8, 2.0, 0.8)), 0.6, 3.5, "GroundProps", 0)
scatter(14, pick(("GiantMushroomRed", 0.8, 1.5, 2.6), ("GiantMushroomPlum", 0.8, 1.6, 2.0)), 0.8, 4.5, "GroundProps", 0)
scatter(30, pick(("ObsidianShards", 0.8, 2.2, 1.2), ("FireMushrooms", 0.8, 1.6, 0.8)), 0.6, 3.5, "GroundProps", 1)
scatter(45, pick(("ObsidianShards", 0.9, 2.4, 1.2), ("IngotStack", 0.8, 1.1, 1.4)), 0.6, 3.8, "GroundProps", 2)

# ---------------------------------------------------------------- nothing stands in the lava (user 2026-12-07)
# Only what was designed to be there: the stone bridges, the lava falls with their rocks, pool rims, channel kerbs.
ON_LAVA_OK = {"StoneBridge", "LavaFall", "LavaPoolS", "LavaPoolL", "LavaChannel"}
POOLS, CHANNELS = [], []
for e in LAYOUT:
    x, y, sc, a = -e["x"] / S, e["z"] / S, e["scale"], math.radians(e["yaw"])
    if e["prop"] in ("LavaPoolS", "LavaPoolL"):
        POOLS.append((x, y, (2.0 if e["prop"] == "LavaPoolS" else 3.8) * sc + 0.6))
    elif e["prop"] == "LavaFall":
        POOLS.append((x + 5.4 * sc * math.sin(a), y - 5.4 * sc * math.cos(a), 2.6 * sc + 0.6))
    elif e["prop"] == "LavaChannel":
        CHANNELS.append((x, y))


def in_lava(x, y):
    if abs(x) < HW and near_river(x, y, 1.4):       # lava + its bank
        return True
    if any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b, r in POOLS):
        return True
    return any(abs(x - a) < 1.4 and abs(y - b) < 4.0 for a, b in CHANNELS)


def low_box(name):
    pc = PROTO[name]
    off = pc.instance_offset
    v = [o.matrix_world @ p.co - off for o in pc.objects if o.type == "MESH" for p in o.data.vertices]
    v = [p for p in v if p.z < 2.5]
    return min(p.x for p in v), max(p.x for p in v), min(p.y for p in v), max(p.y for p in v)


bpy.context.view_layer.update()
BOXES = {}
WET = []
for e in LAYOUT:
    name = e["prop"]
    if name in ON_LAVA_OK or e["group"] not in ("Landmarks", "Trees", "GroundProps"):
        continue
    if "Tree" in name:
        x0, x1, y0, y1 = -0.6, 0.6, -0.6, 0.6        # the trunk; leaves may hang over the lava
    else:
        x0, x1, y0, y1 = BOXES.setdefault(name, low_box(name))
    x, y, sc, a = -e["x"] / S, e["z"] / S, e["scale"], math.radians(e["yaw"])
    ca, sa = math.cos(a), math.sin(a)
    pts = [((x0 + (x1 - x0) * i / 8) * sc, (y0 + (y1 - y0) * j / 8) * sc) for i in range(9) for j in range(9)]
    if any(in_lava(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in pts):
        WET.append(e)
for e in WET:
    LAYOUT.remove(e)
    for ob in list(ROOTS[e["group"]].objects):
        if ob.instance_collection == PROTO[e["prop"]] and abs(ob.location.x + e["x"] / S) < 0.01 and abs(ob.location.y - e["z"] / S) < 0.01:
            bpy.data.objects.remove(ob, do_unlink=True)
_lm = {}
for e in WET:
    _lm[e["prop"]] = _lm.get(e["prop"], 0) + 1
print("taken out of the lava:", len(WET), _lm)

# ---------------------------------------------------------------- the roads stay clear (user 2026-12-07)
ROAD_CLEAR = 3.7          # metres each side of the road centre (the painted road is 3.0)


def on_road(x, y):
    if abs(y) < HL + EDGE and abs(x - trail_x(y)) < ROAD_CLEAR:
        return True
    return abs(y - CAMP_AT[1]) < ROAD_CLEAR and trail_x(y) < x < CAMP_AT[0] - CAMP_R + 0.5


BLOCKING = []
for e in LAYOUT:
    name = e["prop"]
    if name in ("ForgeGate", "StoneBridge") or e["group"] not in ("Landmarks", "Trees", "GroundProps"):
        continue          # the gate stands over the road on purpose: its opening is wider than the road
    if "Tree" in name:
        x0, x1, y0, y1 = -0.7, 0.7, -0.7, 0.7
    else:
        x0, x1, y0, y1 = BOXES.setdefault(name, low_box(name))
    x, y, sc, a = -e["x"] / S, e["z"] / S, e["scale"], math.radians(e["yaw"])
    ca, sa = math.cos(a), math.sin(a)
    pts = [((x0 + (x1 - x0) * i / 8) * sc, (y0 + (y1 - y0) * j / 8) * sc) for i in range(9) for j in range(9)]
    if any(on_road(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in pts):
        BLOCKING.append(e)
for e in BLOCKING:
    LAYOUT.remove(e)
    for ob in list(ROOTS[e["group"]].objects):
        if ob.instance_collection == PROTO[e["prop"]] and abs(ob.location.x + e["x"] / S) < 0.01 and abs(ob.location.y - e["z"] / S) < 0.01:
            bpy.data.objects.remove(ob, do_unlink=True)
_rd = {}
for e in BLOCKING:
    _rd[e["prop"]] = _rd.get(e["prop"], 0) + 1
print("taken off the road:", len(BLOCKING), _rd)

# ---------------------------------------------------------------- checks + data
gaps = [math.dist(a, b) * S for i, a in enumerate(PACKS) for b in PACKS[i + 1:]]
camp_gap = min(math.dist(p, CAMP_AT) for p in PACKS) * S - CAMP_R * S
counts = {}
for e in LAYOUT:
    counts[e["group"]] = counts.get(e["group"], 0) + 1
print("packs per zone", PACK_COUNT, "min pack gap", round(min(gaps)), "studs; nearest pack to camp fence", round(camp_gap), "studs")
print("instances", counts, "| est. MeshParts", sum(len(PROTO[e["prop"]].objects) for e in LAYOUT))
with open(os.path.join(OUT, "floor5_layout.json"), "w", encoding="utf-8") as f:
    json.dump({"size_studs": [312, 572], "origin": "floor centre; x/z = Roblox offsets",
               "trail": [[round(-trail_x(y) * S, 1), round(y * S, 1)] for y in range(int(-HL - EDGE), int(HL + EDGE) + 1, 4)],
               "side": [[round(-x * S, 1), round(y * S, 1)] for x, y in SIDE],
               "river": [[round(-x * S, 1), round(y * S, 1)] for x, y in RIVER],
               "packs": [[round(-x * S, 1), round(y * S, 1)] for x, y in PACKS], "props": LAYOUT}, f)

# ---------------------------------------------------------------- labels, light, cameras
textmat = bpy.data.materials.get("CK_Text")
for zname, y0, y1 in ZONES:
    cu = bpy.data.curves.new("zone", "FONT")
    cu.body, cu.align_x, cu.size = zname.replace("  ", "\n"), "LEFT", 5.0
    cu.materials.append(textmat)
    t = bpy.data.objects.new("Label_" + zname[:5], cu)
    t.location = (HW + 24, (y0 + y1) / 2, 0.2)
    ROOTS["Labels"].objects.link(t)
sun = bpy.data.objects.new("CF_Sun", bpy.data.lights.new("CF_Sun", "SUN"))
sun.data.energy, sun.data.color = 3.0, (1.0, 0.86, 0.72)
sun.rotation_euler = (math.radians(48), 0, math.radians(34))
scn.collection.objects.link(sun)
scn.world = bpy.data.worlds["CK_World"]
cam = bpy.data.objects.new("CF_Cam", bpy.data.cameras.new("CF_Cam"))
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
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError as err:
        print("could not save", name, err)


for _v in globals().get("FLOOR_VIEWS", ("top", "overview")):
    if _v == "top":
        shot("top", (12, 0, 700), None, (1200, 1500), ortho=(HL + 34) * 2, labels=True, top=True)
    elif _v == "overview":
        shot("overview", (0, -HL - 115, 145), (0, -8, 0), (1600, 1100), lens=40)
ROOTS["Labels"].hide_render = False
