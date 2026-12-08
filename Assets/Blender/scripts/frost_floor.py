"""
Aetherspire Online - Floor 4 "Frostveil Peaks": WHOLE-FLOOR SIMULATION from the approved prop kit (user 2026-12-07).
Real size 312 x 572 studs (1 m = 2.85 studs). +Y = north (to the boss arena), -Y = south (from the town).
Walled by the pointed mountains; openings only at the two bridges. Zones south -> north: alpine village Lv46-50,
frozen ruins Lv51-55, glacier Lv56-60. 10 monster packs per zone (2 melee + 1 ranged).
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/frost_floor.py", encoding="utf-8").read(), {})
Scene "FrostFloor"; renders Floor4Frost/Floor_<view>.png; positions -> Floor4Frost/floor4_layout.json
"""
import bpy, bmesh, math, os, random, json
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["KIT_RENDER"] = []
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "frost_kit.py"), encoding="utf-8").read(), _ns)

S = 2.85
HW, HL = 312 / S / 2, 572 / S / 2          # half width / half length in metres
PACK_GAP = 55 / S                          # between pack centres
PATCH_R = 14 / S
CLEAR_R = 20 / S
CAMP_AT = (0.0, -HL + 34.0)
CAMP_R = 11.4
BRIDGE_HALF = 26.5 / S / 2 + 1.5
# big mountains stand OUTSIDE the usable floor; at both ends the map runs EDGE past the floor and the bridge starts there
# (user 2026-12-07: same usable space, bridge ends exactly at the map edge, the walk in is longer)
EDGE = 76 / S
ZONES = [("Village  Lv 46-50", -HL, -HL / 3), ("Ruins  Lv 51-55", -HL / 3, HL / 3), ("Glacier  Lv 56-60", HL / 3, HL)]
rng = random.Random(404)
PAL.update({"trail": hexc("A9BEDC"), "trailStone": hexc("8797B5"), "groundOut": hexc("8FA4C8")})


def trail_x(y):
    """main road: straight at the bridges and through the camp, meanders elsewhere"""
    t = min(1.0, max(0.0, (y - (CAMP_AT[1] + 14)) / 20.0)) * min(1.0, max(0.0, (HL - 8 - y) / 20.0))
    return 13.0 * math.sin((y - CAMP_AT[1]) / 26.0) * t


# ---------------------------------------------------------------- scene + prototypes
def new_scene():
    scn = bpy.data.scenes.get("FrostFloor") or bpy.data.scenes.new("FrostFloor")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
        bpy.data.collections.remove(c)
    return scn


PROTO = {}
for _c in list(bpy.data.collections):
    if _c.name.startswith("FP_"):
        bpy.data.collections.remove(_c)
for _c in list(KIT_SCENE.collection.children):
    name = _c.name[3:]
    meshes = [o for o in _c.objects if o.type == "MESH"]
    if not meshes:
        continue
    pc = bpy.data.collections.new("FP_" + name)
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
    ROOTS[_n] = bpy.data.collections.new("FF_" + _n)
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
    me = bpy.data.meshes.new("ff")
    me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))])
    me.materials.append(material(col))
    ob = bpy.data.objects.new("ff_" + col, me)
    ROOTS[group].objects.link(ob)
    return ob


# ---------------------------------------------------------------- ground, trail, frozen water
flat("groundOut", [(-HW - 60, -HL - 60), (HW + 60, -HL - 60), (HW + 60, HL + 60), (-HW - 60, HL + 60)], -0.06)
for (zname, y0, y1), col in zip(ZONES, ("snow", "snowShade", "nightSnow")):
    flat(col, [(-HW, y0), (HW, y0), (HW, y1), (-HW, y1)], 0.0)
_acc = Acc("trail")
y = -HL
while y < HL:
    x, nx = trail_x(y), trail_x(y + 2.2)
    flat("trail", [(x - 3.2, y), (x + 3.2, y), (nx + 3.2, y + 2.3), (nx - 3.2, y + 2.3)], 0.02)
    for k in range(2):
        box(_acc, "trailStone", (x + rng.uniform(-2.2, 2.2), y + rng.uniform(0, 2.2), 0.05), (rng.uniform(0.7, 1.3), rng.uniform(0.6, 1.0), 0.08), rotz=rng.uniform(-0.3, 0.3))
    y += 2.2
_acc.finish(ROOTS["Ground"])


def blob(col, cx, cy, rx, ry, z, n=18):
    pts = [(cx + math.cos(k * math.tau / n) * rx * rng.uniform(0.85, 1.12), cy + math.sin(k * math.tau / n) * ry * rng.uniform(0.85, 1.12)) for k in range(n)]
    flat(col, pts, z)


POND = (-31.0, -HL + 56.0, 13.0, 9.0)
STREAM_Y = -HL / 3 - 3.0
x = -HW
while x < HW:  # frozen stream between the village and the ruins (walkable ice)
    flat("lake", [(x, STREAM_Y - 2.4 + math.sin(x / 9) * 2), (x + 4, STREAM_Y - 2.4 + math.sin((x + 4) / 9) * 2),
                  (x + 4, STREAM_Y + 2.4 + math.sin((x + 4) / 9) * 2), (x, STREAM_Y + 2.4 + math.sin(x / 9) * 2)], 0.03)
    x += 4
blob("lake", POND[0], POND[1], POND[2], POND[3], 0.035)

# ---------------------------------------------------------------- mountain wall (openings only at the two bridges)
sizes = {"MountainS": 8.0, "MountainM": 10.0, "MountainL": 12.0}


def wall_edge(p0, p1, outward, gap=False):
    p0, p1, outward = Vector(p0), Vector(p1), Vector(outward)
    length = (p1 - p0).length
    d = (p1 - p0).normalized()
    t = 0.0
    face = math.atan2(outward.y, outward.x) - math.pi / 2  # local -Y looks into the floor
    while t <= length:
        name = rng.choice(("MountainS", "MountainM", "MountainM", "MountainL"))
        sc = rng.uniform(0.85, 1.15)
        R = sizes[name] * sc
        c = p0 + d * t + outward * (min(R * 1.12, EDGE - R * 0.95) if gap else R * 1.12)
        if not (gap and abs(c.x) < BRIDGE_HALF + R * 1.35):
            put(name, c.x, c.y, "Mountains", sc, face + rng.uniform(-0.12, 0.12))
        t += R * 1.15
    if gap:  # shoulders that close the sides of the bridge opening
        for sx in (-1, 1):
            put("MountainS", sx * (BRIDGE_HALF + 11.0), p0.y + outward.y * 10.0, "Mountains", 1.0, face)


wall_edge((-HW, -HL, 0), (-HW, HL, 0), (-1, 0, 0))
wall_edge((HW, -HL, 0), (HW, HL, 0), (1, 0, 0))
wall_edge((-HW, -HL, 0), (HW, -HL, 0), (0, -1, 0), gap=True)
wall_edge((-HW, HL, 0), (HW, HL, 0), (0, 1, 0), gap=True)

# ---------------------------------------------------------------- camp
put("Camp", CAMP_AT[0], CAMP_AT[1], "Camp")
KEEP = [(CAMP_AT[0], CAMP_AT[1], CAMP_R + 3.0), (0, -HL + 4, 10.0), (0, HL - 4, 10.0)]  # camp + both bridge mouths


def structure(name, x, y, r, scale=1.0, rot=0.0, z=0.0):
    put(name, x, y, "Landmarks", scale, rot, z)
    KEEP.append((x, y, r))


# village (south)
structure("LodgeBig", -24, -HL + 27, 6.5, 1.0, math.radians(35))
structure("LodgeSmall", 25, -HL + 24, 5.5, 1.0, math.radians(-40))
structure("LodgeSmall", -36, -HL + 40, 5.5, 1.0, math.radians(70))
structure("LodgeBig", 36, -HL + 50, 6.5, 1.0, math.radians(-70))
for n, x, y in (("Woodpile", -18, -HL + 30), ("Woodpile", 31, -HL + 28), ("Sled", -29, -HL + 33), ("Sled", 20, -HL + 29)):
    structure(n, x, y, 2.0, 1.0, rng.uniform(0, 6))
structure("PrayerFlags", trail_x(-HL + 15), -HL + 15, 1.0, 1.3)
structure("PrayerFlags", trail_x(-HL + 51), -HL + 51, 1.0, 1.3)
for yy in (-HL + 9, -HL + 50, -HL + 58):
    structure("Cairn", trail_x(yy) + 4.8, yy, 1.2, 1.2, rng.uniform(0, 6))
structure("RopeBridge", trail_x(STREAM_Y), STREAM_Y + math.sin(trail_x(STREAM_Y) / 9) * 2, 5.0, 1.15, 0.0, -0.25)

# ruins (middle)
gy = -HL / 3 + 7.0
gx = trail_x(gy)
structure("RuinGate", gx, gy, 10.0, 1.15)
for sx in (-1, 1):
    structure("RuinWall", gx + sx * 14.5, gy + 0.5, 5.5)
    structure("RuinWallBroken", gx + sx * 25.0, gy + 2.5, 5.5, 1.0, sx * 0.2)
KING = (trail_x(4.0) + (17.0 if trail_x(4.0) < 0 else -17.0), 4.0)
structure("FrozenKing", KING[0], KING[1], 6.0, 1.5, math.radians(-25 if KING[0] > 0 else 25))
for sx in (-1, 1):
    structure("Banner", KING[0] + sx * 6.5, KING[1] - 3.0, 1.0)
    structure("FallenColumn", KING[0] + sx * 8.0, KING[1] + 6.0, 4.0, 1.0, sx * 0.7)
structure("BrokenTower", -41, -12, 5.5, 1.25)
structure("BrokenTower", 42, 23, 5.5, 1.0, 2.0)
structure("RuinWallBroken", -36, 20, 5.5, 1.0, 1.3)
structure("RuinWall", 37, -16, 5.5, 1.0, -1.4)
yy = gy + 7
while yy < HL / 3 - 4:
    for sx in (-1, 1):
        structure("AetherLamp", trail_x(yy) + sx * 4.4, yy, 0.8)
    yy += 13

# glacier (north)
ry = HL / 3 + 22.0
structure("BeastRibs", trail_x(ry), ry, 9.0, 1.15)
SKULL = (trail_x(ry + 13) + (15.0 if trail_x(ry + 13) < 0 else -15.0), ry + 13)
structure("BeastSkull", SKULL[0], SKULL[1], 6.0, 1.3, math.radians(-30 if SKULL[0] > 0 else 30))
structure("IceArch", trail_x(HL - 15), HL - 15, 6.0, 1.25)
for x, y, sc in ((-40, HL / 3 + 6, 1.4), (39, HL / 3 + 14, 1.0), (-28, HL - 13, 1.2), (30, HL - 22, 1.6), (-42, HL - 38, 1.0), (44, HL - 48, 1.2)):
    structure("CrystalCluster", x, y, 3.5 * sc, sc, rng.uniform(0, 6))
for x, y, sc in ((-22, HL / 3 + 14, 1.0), (24, HL - 34, 1.3), (-14, HL - 10, 0.8), (33, HL / 3 + 32, 1.0)):
    structure("FloatingShard", x, y, 2.0, sc, rng.uniform(0, 6))


# ---------------------------------------------------------------- monster packs: 10 per zone, 55+ studs apart
def free(x, y, r):
    return all((x - kx) ** 2 + (y - ky) ** 2 >= (r + kr) ** 2 for kx, ky, kr in KEEP)


def sample_packs(y0, y1, want=10):
    best = []
    for attempt in range(60):
        got = []
        for i in range(2500):
            x = rng.uniform(-HW + PATCH_R + 3, HW - PATCH_R - 3)
            y = rng.uniform(y0 + PATCH_R + 1, y1 - PATCH_R - 1)
            if abs(x - trail_x(y)) < PATCH_R + 5.3 or not free(x, y, PATCH_R + 0.5):
                continue
            if (x - CAMP_AT[0]) ** 2 + (y - CAMP_AT[1]) ** 2 < (CAMP_R + PACK_GAP) ** 2:
                continue
            if abs(y - STREAM_Y) < PATCH_R + 3 or ((x - POND[0]) / (POND[2] + PATCH_R)) ** 2 + ((y - POND[1]) / (POND[3] + PATCH_R)) ** 2 < 1:
                continue
            if any((x - a) ** 2 + (y - b) ** 2 < PACK_GAP ** 2 for a, b in got + PACKS):
                continue
            got.append((x, y))
            if len(got) == want:
                return got
        if len(got) > len(best):
            best = got
    return best


PACKS = []
PACK_COUNT = []
for zname, y0, y1 in ZONES:
    got = sample_packs(y0, y1)
    PACKS += got
    PACK_COUNT.append(len(got))
for x, y in PACKS:
    side = 1 if x > trail_x(y) else -1  # melee face the road, the ranged one stands behind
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
        if abs(x - trail_x(y)) < trail_gap + rr * 0.5 or not free(x, y, rr * radius):
            continue
        if abs(y - STREAM_Y - math.sin(x / 9) * 2) < 2.6 or ((x - POND[0]) / (POND[2] + 1)) ** 2 + ((y - POND[1]) / (POND[3] + 1)) ** 2 < 1:
            continue
        put(name, x, y, group, sc, rng.uniform(0, math.tau))
        if group == "Trees":
            KEEP.append((x, y, rr * 0.35))
        n += 1
    return n


def tree_for(mix):
    def choose():
        name = rng.choices([m[0] for m in mix], [m[1] for m in mix])[0]
        big = rng.random() < 0.5
        radius = {"PineX1": 2.2, "FrostTreeX1": 2.4, "LilacTreeX1": 2.4, "DeadTree": 1.6}[name]
        return name, (2.0 if big else 1.0) * rng.uniform(0.9, 1.1), radius
    return choose


# trees thick along the walls first (they hide the foot of the mountains), then through each zone
def edge_tree():
    name, sc, r = tree_for((("PineX1", 8), ("FrostTreeX1", 1), ("LilacTreeX1", 1)))()
    return name, sc, r


for i in range(900):
    y = rng.uniform(-HL + 2, HL - 2)
    x = rng.choice((-1, 1)) * (HW - rng.uniform(0.5, 6.0))
    if rng.random() < 0.28:
        x, y = rng.uniform(-HW + 2, HW - 2), rng.choice((-1, 1)) * (HL - rng.uniform(0.5, 6.0))
    name, sc, r = edge_tree()
    if abs(x - trail_x(y)) > 8 and free(x, y, r * sc * 0.35):
        put(name, x, y, "Trees", sc, rng.uniform(0, math.tau))
        KEEP.append((x, y, r * sc * 0.35))

scatter(75, tree_for((("PineX1", 7), ("FrostTreeX1", 2), ("LilacTreeX1", 1))), 0.8, 5.0, "Trees", 0)
scatter(55, tree_for((("PineX1", 4), ("DeadTree", 3), ("FrostTreeX1", 2), ("LilacTreeX1", 2))), 0.8, 5.0, "Trees", 1)
scatter(45, tree_for((("PineX1", 4), ("FrostTreeX1", 3), ("LilacTreeX1", 3), ("DeadTree", 1))), 0.8, 5.0, "Trees", 2)


def pick(*items):
    def choose():
        name, lo, hi, r = rng.choice(items)
        return name, rng.uniform(lo, hi), r
    return choose


scatter(170, pick(("BushS", 0.9, 1.2, 1.4), ("BushL", 0.9, 1.1, 2.0)), 0.7, 3.8, "GroundProps")
scatter(120, pick(("RockS", 0.8, 1.6, 0.8), ("RockS", 1.0, 2.0, 0.8), ("RockL", 0.6, 1.2, 1.8)), 0.8, 3.8, "GroundProps")
scatter(320, pick(("DryGrass", 0.8, 1.6, 0.6), ("FrostFlowers", 0.8, 1.5, 0.6)), 0.4, 3.2, "GroundProps")
scatter(70, pick(("SnowDrift", 0.6, 1.3, 1.6)), 0.5, 4.0, "GroundProps")
scatter(40, pick(("SnowLog", 0.8, 1.3, 1.4), ("SnowStump", 0.9, 1.5, 0.9)), 0.8, 3.8, "GroundProps", 0)
scatter(35, pick(("IceMushrooms", 0.8, 2.0, 0.8)), 0.6, 3.5, "GroundProps", 1)
scatter(45, pick(("IceMushrooms", 0.8, 2.2, 0.8), ("IceShards", 0.8, 2.2, 0.9)), 0.6, 3.5, "GroundProps", 2)
scatter(25, pick(("IceShards", 0.8, 1.6, 0.9)), 0.6, 3.5, "GroundProps", 1)

# ---------------------------------------------------------------- checks + data
gaps = [math.dist(a, b) * S for i, a in enumerate(PACKS) for b in PACKS[i + 1:]]
camp_gap = min(math.dist(p, CAMP_AT) for p in PACKS) * S - CAMP_R * S
counts = {}
for e in LAYOUT:
    counts[e["group"]] = counts.get(e["group"], 0) + 1
parts = sum(len(PROTO[e["prop"]].objects) for e in LAYOUT)
tris = 0
for e in LAYOUT:
    for o in PROTO[e["prop"]].objects:
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
print("packs per zone", PACK_COUNT, "min pack gap", round(min(gaps)), "studs; nearest pack to camp fence", round(camp_gap), "studs")
print("instances", counts, "| est. MeshParts", parts, "| triangles", tris)
with open(os.path.join(OUT, "floor4_layout.json"), "w", encoding="utf-8") as f:
    json.dump({"size_studs": [312, 572], "origin": "floor centre; x/z = Roblox offsets", "trail": [[round(-trail_x(y) * S, 1), round(y * S, 1)] for y in range(int(-HL), int(HL) + 1, 4)],
               "packs": [[round(-x * S, 1), round(y * S, 1)] for x, y in PACKS], "props": LAYOUT}, f)

# ---------------------------------------------------------------- labels, light, cameras
textmat = bpy.data.materials.get("FK_Text")
for zname, y0, y1 in ZONES:
    cu = bpy.data.curves.new("zone", "FONT")
    cu.body, cu.align_x, cu.size = zname.replace("  ", "\n"), "RIGHT", 5.0
    cu.materials.append(textmat)
    t = bpy.data.objects.new("Label_" + zname[:5], cu)
    t.location = (-HW - 30, (y0 + y1) / 2, 0.2)
    ROOTS["Labels"].objects.link(t)
sun = bpy.data.objects.new("FF_Sun", bpy.data.lights.new("FF_Sun", "SUN"))
sun.data.energy, sun.data.color = 2.7, (1.0, 0.93, 0.85)
sun.rotation_euler = (math.radians(48), 0, math.radians(34))
scn.collection.objects.link(sun)
scn.world = bpy.data.worlds["FK_World"]
cam = bpy.data.objects.new("FF_Cam", bpy.data.cameras.new("FF_Cam"))
scn.collection.objects.link(cam)
cam.data.clip_end = 3000
scn.camera = cam


def shot(name, loc, target, res, lens=None, ortho=None, labels=False, roll_top=False):
    ROOTS["Labels"].hide_render = not labels
    cam.location = loc
    if roll_top:
        cam.rotation_euler = (0, 0, 0)
    else:
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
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
        print("could not save", name, "(image open in a viewer?)", err)


for _v in globals().get("FLOOR_VIEWS", ("top", "overview", "village", "ruins", "glacier")):
    if _v == "top":
        shot("top", (-16, 0, 600), None, (1200, 1500), ortho=(HL + 24) * 2, labels=True, roll_top=True)
    elif _v == "overview":
        shot("overview", (0, -HL - 105, 135), (0, -8, 0), (1600, 1100), lens=40)
    elif _v == "village":
        shot("village", (0, CAMP_AT[1] - 32, 17), (0, CAMP_AT[1] + 20, 2), (1600, 900), lens=26)
    elif _v == "ruins":
        shot("ruins", (gx, gy - 34, 15), (gx, gy + 14, 3), (1600, 900), lens=26)
    elif _v == "glacier":
        shot("glacier", (trail_x(ry - 30), ry - 34, 15), (trail_x(ry), ry + 14, 3), (1600, 900), lens=26)
ROOTS["Labels"].hide_render = False
