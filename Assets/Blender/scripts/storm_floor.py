"""
Aetherspire Online - Floor 6 "Stormreach Ruins": WHOLE-FLOOR LAYOUT from the approved prop kit (user 2026-12-07).
Same method and sizes as cinder_floor.py: usable 312 x 572 studs, the map runs EDGE past both ends, navy crags OUTSIDE
the floor, openings only at the bridges. Zones south -> north: Shattered Gardens 76-80, Conduit Fields 81-85, Broken Keep
86-90; 10 packs each (2 melee + 1 ranged). One winding diagonal rain stream with one stone bridge. Roads stay clear.
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/storm_floor.py", encoding="utf-8").read(), {})
Scene "StormFloor"; renders Floor6Storm/Floor_<view>.png; positions -> Floor6Storm/floor6_layout.json
"""
import bpy, bmesh, math, os, random, json
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["KIT_RENDER"] = []
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "storm_kit.py"), encoding="utf-8").read(), _ns)

S = 2.85
HW, HL = 312 / S / 2, 572 / S / 2
PACK_GAP = 55 / S
PATCH_R = 14 / S
CLEAR_R = 20 / S
CAMP_AT = (-HW + 21.0, -14.0)          # middle of the floor, left-hand side
CAMP_R = 11.4
CAMP_YAW = math.pi / 2                 # a palisade gate faces the main road
BRIDGE_HALF = 26.5 / S / 2 + 1.5
EDGE = 76 / S
ZONES = [("Shattered Gardens  Lv 76-80", -HL, -HL / 3), ("Conduit Fields  Lv 81-85", -HL / 3, HL / 3),
         ("Broken Keep  Lv 86-90", HL / 3, HL)]
RIVER_CTRL = [(-62, -66), (-44, -55), (-26, -45), (-10, -38), (8, -37), (22, -29), (31, -14), (27, 4), (30, 20),
              (38, 34), (50, 44), (62, 50)]
CROSS = (6.0, -37.0)
RIVER_HALF = 6.0 / S
rng = random.Random(606)
PAL.update({"groundA": hexc("4A5272"), "groundOut": hexc("2E3350"), "trail": hexc("7A7F9C"), "road": hexc("8E92AE")})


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
    key = (round(x * 2), round(y * 2))
    if key not in _RD:
        px, py, best = key[0] / 2, key[1] / 2, 1e9
        for (ax, ay), (bx, by) in zip(RIVER, RIVER[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(px - ax - dx * t, py - ay - dy * t))
        _RD[key] = best
    return _RD[key]


def trail_x(y):
    """the main road: meanders, straight at the stream bridge, at both ends and from the keep gate on"""
    t = min(1.0, max(0.0, (y - (-HL + 18)) / 20.0)) * min(1.0, max(0.0, (HL / 3 - y) / 14.0))
    x = 13.0 * math.sin((y + HL) / 26.0) * t
    w = max(0.0, min(1.0, (22.0 - abs(y - CROSS[1])) / 11.0))
    w = w * w * (3 - 2 * w)
    return x * (1 - w) + CROSS[0] * w


# ---------------------------------------------------------------- scene + prototypes
def new_scene():
    scn = bpy.data.scenes.get("StormFloor") or bpy.data.scenes.new("StormFloor")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
        bpy.data.collections.remove(c)
    return scn


for _c in list(bpy.data.collections):
    if _c.name.startswith("SP_"):
        bpy.data.collections.remove(_c)
PROTO = {}
for _c in list(KIT_SCENE.collection.children):
    meshes = [o for o in _c.objects if o.type == "MESH"]
    if meshes:
        pc = bpy.data.collections.new("SP_" + _c.name[3:])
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
for _n in ("Ground", "Mountains", "Landmarks", "Trees", "GroundProps", "Packs", "Camp", "Labels"):
    ROOTS[_n] = bpy.data.collections.new("SF_" + _n)
    scn.collection.children.link(ROOTS[_n])
LAYOUT = []


def put(name, x, y, group, scale=1.0, rot=0.0, z=0.0):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = PROTO[name]
    e.location, e.scale, e.rotation_euler = (x, y, z), (scale, scale, scale), (0, 0, rot)
    e.empty_display_size = 0.1
    ROOTS[group].objects.link(e)
    LAYOUT.append({"prop": name, "group": group, "x": round(-x * S, 2), "z": round(y * S, 2), "y": round(z * S, 2),
                   "scale": round(scale, 2), "yaw": round(math.degrees(rot), 1), "ob": e.name})
    return e


def drop(entry):
    LAYOUT.remove(entry)
    ob = bpy.data.objects.get(entry["ob"])
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)


def flat(col, pts, z):
    me = bpy.data.meshes.new("sf")
    me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))])
    me.materials.append(material(col))
    ROOTS["Ground"].objects.link(bpy.data.objects.new("sf_" + col, me))


# ---------------------------------------------------------------- ground, road, stream
flat("groundOut", [(-HW - 70, -HL - 60), (HW + 150, -HL - 60), (HW + 150, HL + 60), (-HW - 70, HL + 60)], -0.06)
flat("groundA", [(-HW, -HL - EDGE), (HW, -HL - EDGE), (HW, HL + EDGE), (-HW, HL + EDGE)], 0.0)
y = -HL - EDGE
while y < HL + EDGE:
    x, nx = trail_x(y), trail_x(y + 2.2)
    flat("road" if y > HL / 3 + 2 else "trail", [(x - 3.0, y), (x + 3.0, y), (nx + 3.0, y + 2.3), (nx - 3.0, y + 2.3)], 0.02)
    y += 2.2
for (ax, ay), (bx, by) in zip(RIVER, RIVER[1:]):
    if abs((ax + bx) / 2) > HW:
        continue
    d = Vector((by - ay, ax - bx)).normalized() * RIVER_HALF
    flat("water", [(ax - d.x, ay - d.y), (bx - d.x, by - d.y), (bx + d.x, by + d.y), (ax + d.x, ay + d.y)], 0.03)

# ---------------------------------------------------------------- crag wall
SIZES = {"CragsS": 6.8, "CragsM": 9.0, "CragsL": 12.0}


def wall_edge(p0, p1, outward, gap=False):
    p0, p1, outward = Vector(p0), Vector(p1), Vector(outward)
    length, d, t = (p1 - p0).length, (p1 - p0).normalized(), 0.0
    face = math.atan2(outward.y, outward.x) - math.pi / 2
    while t <= length:
        name = rng.choice(("CragsS", "CragsM", "CragsM", "CragsL"))
        sc = rng.uniform(0.85, 1.15)
        R = SIZES[name] * sc
        c = p0 + d * t + outward * (min(R * 0.95, EDGE - R * 0.8) if gap else R * 0.95)
        if not (gap and abs(c.x) < BRIDGE_HALF + R * 1.35):
            put(name, c.x, c.y, "Mountains", sc, face + rng.uniform(-0.12, 0.12))
        t += R * 1.1
    if gap:
        for sx in (-1, 1):
            put("CragsS", sx * (BRIDGE_HALF + 11.0), p0.y + outward.y * 10.0, "Mountains", 1.0, face)


wall_edge((-HW, -HL, 0), (-HW, HL, 0), (-1, 0, 0))
wall_edge((HW, -HL, 0), (HW, HL, 0), (1, 0, 0))
wall_edge((-HW, -HL, 0), (HW, -HL, 0), (0, -1, 0), gap=True)
wall_edge((-HW, HL, 0), (HW, HL, 0), (0, 1, 0), gap=True)

# ---------------------------------------------------------------- camp + its side road
put("Camp", CAMP_AT[0], CAMP_AT[1], "Camp", 1.0, CAMP_YAW)
_x0, _x1 = trail_x(CAMP_AT[1]), CAMP_AT[0] + CAMP_R - 1.0
SIDE = [(_x0 + (_x1 - _x0) * k / 12, CAMP_AT[1]) for k in range(13)]
for (xa, ya), (xb, yb) in zip(SIDE, SIDE[1:]):
    flat("trail", [(xa, ya - 2.4), (xb, yb - 2.4), (xb, yb + 2.4), (xa, ya + 2.4)], 0.025)
KEEP = [(CAMP_AT[0], CAMP_AT[1], CAMP_R + 3.0), (0, -HL + 4, 10.0), (0, HL - 4, 10.0)] + [(x, y, 3.2) for x, y in SIDE[1:]]
SOFT = ("RainPool", "RuneStones", "ArchSmall", "Rubble", "LightningRodS", "PipeBroken", "GearSmall", "FallenColumn",
        "BrokenColumns", "RuinWallBroken", "CoilStation", "RodPair", "ConduitPipe", "LightningRodL", "RuinWall",
        "ArchSmall", "GothicArch")
SOFT_AT = []


def structure(name, x, y, r, scale=1.0, rot=0.0, z=0.0):
    if math.dist((x, y), CAMP_AT) < CAMP_R + 1.5 + r * 0.6 or (abs(y - CAMP_AT[1]) < 3.0 + r * 0.5 and CAMP_AT[0] < x < trail_x(y) - 3):
        return
    put(name, x, y, "Landmarks", scale, rot, z)
    KEEP.append((x, y, r))
    if name in SOFT:
        SOFT_AT.append((len(KEEP) - 1, LAYOUT[-1], x, y, r))


def inward(x):
    return math.pi / 2 if x < 0 else -math.pi / 2


structure("StoneBridge", CROSS[0], CROSS[1] + 0.2, 7.0, 1.0, 0.0, -0.05)
for sx in (-1, 1):
    KEEP.append((CROSS[0] + sx * 6.0, CROSS[1], 2.0))
# road lanterns all the way up (night light)
yy = -HL + 10
while yy < HL - 6:
    if abs(yy - CROSS[1]) > 9 and abs(yy - CAMP_AT[1]) > 6:
        sx = 1 if int(yy / 12) % 2 else -1
        structure("StormLantern", trail_x(yy) + sx * 5.4, yy, 1.0, 1.25)
    yy += 12.0

# Shattered Gardens (south): fountains, arches, the star globes, rune monoliths, rain pools
structure("DryFountain", -24, -HL + 25, 6.0, 1.15)
structure("DryFountain", 30, -HL + 44, 5.0, 0.9)
structure("StarGlobe", 25, -HL + 17, 4.0, 1.3, -0.6)
structure("StarGlobe", -34, -HL + 50, 3.5, 1.0, 0.8)
structure("RuneMonolith", 34, -HL + 29, 4.5, 1.1, inward(1))
structure("RuneMonolith", -37, -HL + 12, 4.0, 1.0, inward(-1))
for x, y, sc, a in ((-15, -HL + 14, 1.2, 0.3), (16, -HL + 30, 1.1, -0.4), (-18, -HL + 40, 1.0, 1.2), (40, -HL + 9, 1.1, 0.9)):
    structure("GothicArch", x, y, 4.0 * sc, sc, a)
for x, y in ((-44, -HL + 33), (13, -HL + 52), (-8, -HL + 52), (45, -HL + 55)):
    structure("ArchSmall", x, y, 2.6, 1.2, rng.uniform(0, 6))
for x, y, sc in ((18, -HL + 8, 1.0), (-30, -HL + 36, 1.2), (44, -HL + 24, 0.9), (-14, -HL + 62, 0.8)):
    structure("RainPool", x, y, 3.4 * sc, sc, rng.uniform(0, 6))
for x, y in ((-46, -HL + 55), (22, -HL + 58), (47, -HL + 41)):
    structure("RuinWallBroken", x, y, 6.5, 1.0, inward(x) + rng.uniform(-0.4, 0.4))

# Conduit Fields (middle): the storm core, lightning rods, short broken pipes, gears, coils
structure("StormCore", 7, 21, 10.0, 0.95, math.radians(20))
structure("StormCore", -40, 21, 7.0, 0.65, math.radians(40))
for x, y, sc in ((16, -12, 1.0), (-12, 4, 1.1), (44, 20, 1.15), (-14, -24, 1.0)):
    structure("CoilStation", x, y, 3.0 * sc, sc, rng.uniform(0, 6))
for x, y, a in ((18, -22, 0.4), (-34, 4, 1.3), (44, 6, -0.7), (-24, 37, 0.2)):
    structure("RodPair", x, y, 4.0, 1.0, a)
for x, y in ((13, 2), (34, -24), (46, 34), (-46, 4), (-32, -28)):
    structure("LightningRodL", x, y, 2.0, rng.uniform(0.9, 1.3), rng.uniform(0, 6))
for x, y, a in ((-40, 20, 0.7), (34, 6, -0.5), (-20, -8, 1.9), (40, -36, 0.3), (-8, 46, -0.9)):
    structure("PipeBroken" if rng.random() < 0.5 else "ConduitPipe", x, y, 4.0, 1.0, a)
for x, y, name, sc in ((-46, 40, "GiantGear", 1.0), (46, -22, "GiantGear", 0.8), (-26, 6, "GearSmall", 1.1),
                       (24, 34, "GearSmall", 1.0), (12, -26, "GearSmall", 0.9)):
    structure(name, x, y, 5.0 * sc, sc, inward(x) + rng.uniform(-0.3, 0.3))
for x, y in ((-6, -16), (22, -2), (-36, -4)):
    structure("RuneStones", x, y, 2.2, 1.1, rng.uniform(-0.4, 0.4))

# Broken Keep (north): the gate over the road, ramparts, towers, banners, the fallen bell
gy = HL / 3 + 9.0
structure("KeepGate", 0, gy, 13.0)
for sx in (-1, 1):
    structure("Rampart", sx * 23.0, gy + 0.5, 11.0)
    structure("RampartBroken", sx * 43.0, gy + 2.0, 11.0, 1.0, sx * 0.12)
    structure("StormBanner", sx * 8.4, gy - 6.0, 1.6, 1.2)
    structure("StormBanner", sx * 8.4, HL - 13, 1.6, 1.2)
    structure("Rampart", sx * 26.0, HL - 7, 11.0)
yy = gy + 12.0
while yy < HL - 20:
    for sx in (-1, 1):
        structure("BrokenColumns", sx * 11.5, yy, 3.8, 1.0, rng.uniform(0, 6))
    yy += 15.0
structure("RuinTower", -30, gy + 18, 6.0, 1.15, 0.3)
structure("RuinTower", 33, HL - 24, 6.0, 1.0, -0.3)
structure("RuinTowerBroken", 28, gy + 16, 6.0, 1.1, -0.6)
structure("RuinTowerBroken", -36, HL - 22, 6.0, 1.0, 0.5)
structure("FallenBell", -24, HL - 30, 6.0, 1.15, 0.4)
structure("StarGlobe", 23, gy + 36, 4.0, 1.2, 1.0)
for x, y in ((-44, gy + 28), (44, gy + 30), (-18, gy + 30), (40, gy + 50), (-48, HL - 38), (18, HL - 18)):
    structure("RuinWall" if rng.random() < 0.4 else "RuinWallBroken", x, y, 6.5, 1.0, inward(x) + rng.uniform(-0.5, 0.5))
for x, y in ((19, gy + 24), (-17, HL - 16), (46, HL - 12), (-42, gy + 48)):
    structure("FallenColumn", x, y, 5.0, 1.0, rng.uniform(0, 6))


def free(x, y, r):
    return all((x - kx) ** 2 + (y - ky) ** 2 >= (r + kr) ** 2 for kx, ky, kr in KEEP)


def near_river(x, y, gap):
    return river_dist(x, y) < RIVER_HALF + gap


# ---------------------------------------------------------------- monster packs: 10 per zone, 55+ studs apart
PACKS, PACK_COUNT = [], []


def sample_packs(y0, y1, want=10):
    best = []
    for attempt in range(250):
        got = []
        for i in range(2500):
            x = rng.uniform(-HW + PATCH_R + 3, HW - PATCH_R - 3)
            y = rng.uniform(y0 + PATCH_R + 1, y1 - PATCH_R - 1)
            if abs(x - trail_x(y)) < PATCH_R + 5.3 or not free(x, y, PATCH_R + 0.5) or near_river(x, y, PATCH_R + 1.5):
                continue
            if (x - CAMP_AT[0]) ** 2 + (y - CAMP_AT[1]) ** 2 < (CAMP_R + PACK_GAP) ** 2:
                continue
            if any((x - a) ** 2 + (y - b) ** 2 < PACK_GAP ** 2 for a, b in got + PACKS):
                continue
            got.append((x, y))
            if len(got) == want:
                return got
        if len(got) > len(best):
            best = got
    return best


_soft = {a[0] for a in SOFT_AT}
_all, KEEP[:] = list(KEEP), [k for i, k in enumerate(KEEP) if i not in _soft]
for zname, y0, y1 in ZONES:
    got = sample_packs(y0, y1)
    PACKS += got
    PACK_COUNT.append(len(got))
KEEP[:] = _all
_gone = [e for _, e, x, y, r in SOFT_AT if any(math.dist((x, y), p) < PATCH_R + r for p in PACKS)]
for e in _gone:
    drop(e)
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
        x, y = rng.uniform(-HW + 1.5, HW - 1.5), rng.uniform(y0 + 1.5, y1 - 1.5)
        rr = r * sc
        if abs(x - trail_x(y)) < trail_gap + rr * 0.5 or not free(x, y, rr * radius) or near_river(x, y, 0.6 + rr * 0.3):
            continue
        put(name, x, y, group, sc, rng.uniform(0, math.tau))
        if group == "Trees":
            KEEP.append((x, y, rr * 0.35))
        n += 1
    return n


def tree_for(mix):
    def choose():
        name = rng.choices([m[0] for m in mix], [m[1] for m in mix])[0]
        if name == "StruckTree":
            return name, rng.uniform(0.9, 1.4), 1.6
        big = rng.random() < 0.5
        return name + ("X2" if big else "X1"), rng.uniform(0.9, 1.1), 4.8 if big else 2.4
    return choose


edge_mix = tree_for((("IndigoTree", 5), ("TealTree", 3), ("LilacTree", 2)))
for i in range(600):
    y = rng.uniform(-HL + 2, HL - 2)
    x = rng.choice((-1, 1)) * (HW - rng.uniform(0.5, 6.0))
    if rng.random() < 0.28:
        x, y = rng.uniform(-HW + 2, HW - 2), rng.choice((-1, 1)) * (HL - rng.uniform(0.5, 6.0))
    name, sc, r = edge_mix()
    if abs(x - trail_x(y)) > 8 and free(x, y, r * sc * 0.35) and not near_river(x, y, 2.0):
        put(name, x, y, "Trees", sc, rng.uniform(0, math.tau))
        KEEP.append((x, y, r * sc * 0.35))

scatter(62, tree_for((("TealTree", 5), ("LilacTree", 3), ("IndigoTree", 3))), 0.8, 5.0, "Trees", 0)
scatter(44, tree_for((("IndigoTree", 4), ("TealTree", 2), ("StruckTree", 4))), 0.8, 5.0, "Trees", 1)
scatter(38, tree_for((("IndigoTree", 4), ("LilacTree", 4), ("StruckTree", 2))), 0.8, 5.0, "Trees", 2)


def pick(*items):
    def choose():
        name, lo, hi, r = rng.choice(items)
        return name, rng.uniform(lo, hi), r
    return choose


scatter(160, pick(("BushS", 0.9, 1.2, 1.4), ("BushL", 0.9, 1.1, 2.0)), 0.7, 3.8, "GroundProps")
scatter(130, pick(("RockS", 0.8, 1.6, 0.8), ("RockS", 1.0, 2.0, 0.8), ("RockL", 0.6, 1.2, 1.8)), 0.8, 3.8, "GroundProps")
scatter(340, pick(("Grass", 0.8, 1.6, 0.6), ("StormFlowers", 0.8, 1.5, 0.6)), 0.4, 3.2, "GroundProps")
scatter(36, pick(("Rubble", 0.8, 1.3, 1.7)), 0.8, 4.0, "GroundProps")
scatter(22, pick(("MossLog", 0.8, 1.3, 1.4)), 0.8, 3.8, "GroundProps", 0)
scatter(26, pick(("RuneStones", 0.6, 1.0, 1.5)), 0.8, 4.0, "GroundProps")

# the keep has little room between its walls: its own extra layer so it is as dense as the other zones
scatter(60, pick(("BushS", 0.9, 1.3, 1.4), ("BushL", 0.9, 1.2, 2.0)), 0.6, 3.8, "GroundProps", 2)
scatter(110, pick(("Grass", 0.8, 1.6, 0.6), ("StormFlowers", 0.8, 1.5, 0.6)), 0.3, 3.2, "GroundProps", 2)
scatter(24, pick(("Rubble", 0.7, 1.2, 1.7), ("RockL", 0.6, 1.1, 1.8)), 0.6, 4.0, "GroundProps", 2)

# rain reeds along the stream
n = 0
for i in range(len(RIVER) - 1):
    (ax, ay), (bx, by) = RIVER[i], RIVER[i + 1]
    d = Vector((by - ay, ax - bx)).normalized()
    for side in (-1, 1):
        if rng.random() < 0.55:
            x, y = ax + d.x * side * (RIVER_HALF + 1.2), ay + d.y * side * (RIVER_HALF + 1.2)
            if abs(x) < HW - 2 and abs(x - trail_x(y)) > 7:
                put("RainReeds", x, y, "GroundProps", rng.uniform(0.8, 1.3), rng.uniform(0, 6))
                n += 1
print("reeds", n)


# ---------------------------------------------------------------- nothing in the stream, nothing on the roads
def low_box(name):
    pc = PROTO[name]
    off = pc.instance_offset
    v = [o.matrix_world @ p.co - off for o in pc.objects if o.type == "MESH" for p in o.data.vertices]
    v = [p for p in v if p.z < 2.5]
    return min(p.x for p in v), max(p.x for p in v), min(p.y for p in v), max(p.y for p in v)


def on_road(x, y):
    if abs(y) < HL + EDGE and abs(x - trail_x(y)) < 3.7:
        return True
    return abs(y - CAMP_AT[1]) < 3.7 and CAMP_AT[0] + CAMP_R - 0.5 < x < trail_x(y)


def in_water(x, y):
    return abs(x) < HW and near_river(x, y, 0.8)


bpy.context.view_layer.update()
BOXES, WET, BLOCKING = {}, [], []
for e in list(LAYOUT):
    name = e["prop"]
    if e["group"] not in ("Landmarks", "Trees", "GroundProps") or name in ("StoneBridge", "KeepGate", "RainReeds"):
        continue                                   # the keep gate stands over the road on purpose
    if "Tree" in name:
        x0, x1, y0, y1 = -0.7, 0.7, -0.7, 0.7      # the trunk; leaves may hang over
    else:
        x0, x1, y0, y1 = BOXES.setdefault(name, low_box(name))
    x, y, sc, a = -e["x"] / S, e["z"] / S, e["scale"], math.radians(e["yaw"])
    ca, sa = math.cos(a), math.sin(a)
    pts = [((x0 + (x1 - x0) * i / 8) * sc, (y0 + (y1 - y0) * j / 8) * sc) for i in range(9) for j in range(9)]
    world = [(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in pts]
    if any(in_water(*p) for p in world):
        WET.append(e)
        drop(e)
    elif any(on_road(*p) for p in world):
        BLOCKING.append(e)
        drop(e)


def tally(lst):
    c = {}
    for e in lst:
        c[e["prop"]] = c.get(e["prop"], 0) + 1
    return c


print("taken out of the stream:", len(WET), tally(WET))
print("taken off the road:", len(BLOCKING), tally(BLOCKING))

# ---------------------------------------------------------------- checks + data
gaps = [math.dist(a, b) * S for i, a in enumerate(PACKS) for b in PACKS[i + 1:]]
camp_gap = min(math.dist(p, CAMP_AT) for p in PACKS) * S - CAMP_R * S
counts = {}
for e in LAYOUT:
    counts[e["group"]] = counts.get(e["group"], 0) + 1
print("packs per zone", PACK_COUNT, "min pack gap", round(min(gaps)), "studs; nearest pack to camp fence", round(camp_gap))
print("instances", counts, "| est. MeshParts", sum(len(PROTO[e["prop"]].objects) for e in LAYOUT))
with open(os.path.join(OUT, "floor6_layout.json"), "w", encoding="utf-8") as f:
    json.dump({"size_studs": [312, 572], "origin": "floor centre; x/z = Roblox offsets",
               "trail": [[round(-trail_x(y) * S, 1), round(y * S, 1)] for y in range(int(-HL - EDGE), int(HL + EDGE) + 1, 4)],
               "side": [[round(-x * S, 1), round(y * S, 1)] for x, y in SIDE],
               "river": [[round(-x * S, 1), round(y * S, 1)] for x, y in RIVER],
               "packs": [[round(-x * S, 1), round(y * S, 1)] for x, y in PACKS], "props": LAYOUT}, f)

# ---------------------------------------------------------------- labels, light, cameras
textmat = bpy.data.materials.get("SK_Text")
for zname, y0, y1 in ZONES:
    cu = bpy.data.curves.new("zone", "FONT")
    cu.body, cu.align_x, cu.size = zname.replace("  ", "\n"), "LEFT", 5.0
    if textmat:
        cu.materials.append(textmat)
    t = bpy.data.objects.new("Label_" + zname[:5], cu)
    t.location = (HW + 24, (y0 + y1) / 2, 0.2)
    ROOTS["Labels"].objects.link(t)
sun = bpy.data.objects.new("SF_Sun", bpy.data.lights.new("SF_Sun", "SUN"))
sun.data.energy, sun.data.color = 3.0, (0.86, 0.88, 1.0)
sun.rotation_euler = (math.radians(48), 0, math.radians(34))
scn.collection.objects.link(sun)
scn.world = bpy.data.worlds.get("SK_World") or KIT_SCENE.world
cam = bpy.data.objects.new("SF_Cam", bpy.data.cameras.new("SF_Cam"))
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
