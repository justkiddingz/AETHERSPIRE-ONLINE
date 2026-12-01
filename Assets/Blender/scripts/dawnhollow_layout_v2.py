"""
Dawnhollow (Floor 0) layout v2 PLAN - a top-down blockout in Blender for review before anything moves in Studio.
All plan data is in ROBLOX STUDS (X, Z); Blender shows it at 1/2.85 scale with Roblox (X, Z) -> Blender (-X/2.85, Z/2.85),
so the Blender top view = Roblox seen from above with north (+Z, Floor 1 gate) at the top.

Draws: island, stream, plaza, roads, OLD footprints (grey outline) vs NEW footprints (filled, yellow strip = front),
fixed points (Fountain, Spawn, Gate, Warp), trees (green; red = in the way of the new layout and must move),
and places the real Inn v2 model (collection "InnV2", run inn_v2.py first) at its new spot.
"""
import bpy, math
from mathutils import Vector

S = 1 / 2.85
COLL = "VillageLayout"

# ---------------- plan (studs) ----------------
FIXED = {  # name: (x, z, w, d, front)   - not moved
    "Fountain": (0, 0, 14, 14, None),
    "Gate": (0, 42, 20.5, 5.5, (0, -1)),
    "WarpPedestal": (-17, 28.5, 10.5, 10.5, None),
}
SPAWN = (0, -15)
# new spots: (x, z, w = width along the front, d = depth, front direction (x, z))
NEW = {
    "Inn":        (50, 4,    28, 22, (-1, 0)),      # landmark of the east street, terrace opens onto it
    "Stall1":     (24, -14,  7.6, 6.3, (-0.85, 0.5)),
    "Shop":       (30, -34,  20, 17, (-0.7, 0.7)),
    "Tailor":     (-30, -34, 17, 17, (0.7, 0.7)),
    "Shrine":     (-62, -32, 19, 19, (1, 0.35)),
    "Blacksmith": (-52, -2,  25, 16, (1, 0)),
    "HouseA":     (36, 32,   12, 13, (0, -1)),
    "HouseB":     (-50, 28,  16, 17.5, (0.45, -1)),
    "HouseC":     (66, -30,  14, 14, (-1, 0.2)),
    "NoticeBoard": (14, 28,  7, 2, (-0.8, -0.6)),
    "Props1":     (-40, 12,  3.5, 4.6, (1, 0)),
    "Props2":     (44, -44,  4, 4, (-1, 1)),
    "Bench1":     (0, -10.3, 4.6, 1.3, (0, -1)),
    "Bench2":     (0, 10.3,  4.6, 1.3, (0, 1)),
}
OLD = {
    "Inn": (27.7, 11.4, 19.6, 23.9), "Shop": (16, -25.6, 19.6, 17), "Tailor": (-7.7, -26, 17.1, 16.6),
    "Shrine": (-30.2, -25.6, 18.9, 18.9), "Blacksmith": (-23.7, 3.3, 16.1, 24.8), "HouseA": (33, -14.8, 11.8, 13.1),
    "HouseB": (30.2, 35.3, 15.9, 17.5), "HouseC": (-32.5, 33.1, 14.1, 14.3), "Stall1": (22.9, -5, 7.6, 6.3),
    "NoticeBoard": (16, 30, 7.1, 6.3),
}
LAMPS = [(19.8, 19.8), (-19.8, 19.8), (19.8, -19.8), (-19.8, -19.8), (34, -6), (-34, 6), (6, 36), (-6, 36),
         (8, -40), (-3, -55), (-40, -22), (44, 20)]
ROADS = [  # polylines (studs) + width
    ([(0, 25), (0, 44)], 14),                              # north: plaza -> gate -> Floor 1 bridge
    ([(0, -25), (4, -40), (5, -73)], 8),                   # south: plaza -> footbridge
    ([(25, 1), (40, 3)], 10),                              # east street -> Inn terrace
    ([(-25, -1), (-42, -2)], 9),                           # west street -> Blacksmith forge yard
    ([(17, -18), (22, -24)], 6),                           # SE -> Shop front
    ([(-17, -18), (-22, -24)], 6),                         # SW -> Tailor front
    ([(-36, -10), (-46, -20), (-52, -28)], 5),             # footpath -> Shrine grove
    ([(-14, 23), (-26, 22), (-44, 20)], 5),                # footpath -> HouseB
    ([(14, 23), (26, 24), (35, 25)], 5),                   # footpath -> HouseA
    ([(4, 36), (14, 31)], 4),                              # gate -> notice board
    ([(38, -18), (50, -24), (59, -29)], 5),                # riverside path -> HouseC
]
PLAZA_R = 25
STREAM = [(-74, -60), (-68, -58), (-59, -55), (-51, -55), (-44, -57), (-36, -60), (-28, -63), (-21, -67), (-15, -71),
          (-8, -74), (0, -74), (7, -73), (15, -70), (22, -67), (29, -62), (37, -59), (44, -58), (51, -60), (58, -63),
          (66, -65), (74, -67), (82, -69)]
TREES = [(27, -94), (67, -92), (63, 40), (66, 21), (-60, -34), (60, -34), (-53, 33), (47, 1), (68, -41), (-52, 6),
         (-71, -84), (-7, -49), (-45, -14), (-50, 21), (67, -22), (-27, -83), (73, 10), (-61, -94), (62, -76),
         (-45, -74), (-21, -50), (-72, -26), (58, -46), (13, -52), (57, 6), (-67, -43), (-53, -83), (-10, -86),
         (-42, -34), (-33, -48), (59, -8), (-51, -44), (-69, 36), (24, -53), (20, -84), (-75, 16), (45, -93),
         (52, 30), (48, -19), (38, -45), (41, -80), (51, 15), (73, 34), (-36, -92), (-72, -13), (-70, -1), (-56, -17)]

COLORS = {
    "island": (0.49, 0.71, 0.28), "water": (0.30, 0.62, 0.92), "plaza": (0.78, 0.74, 0.68), "road": (0.86, 0.74, 0.52),
    "old": (0.25, 0.25, 0.28), "front": (1.0, 0.85, 0.2), "fixed": (0.45, 0.85, 1.0), "tree": (0.18, 0.42, 0.16),
    "treeMove": (0.92, 0.15, 0.15), "lamp": (1.0, 0.75, 0.3), "spawn": (1.0, 1.0, 1.0),
    "Inn": (0.76, 0.33, 0.23), "shop": (0.95, 0.55, 0.25), "craft": (0.55, 0.5, 0.6), "home": (0.95, 0.88, 0.72),
    "spirit": (0.3, 0.37, 0.66), "small": (0.66, 0.39, 0.23),
}
KIND = {"Inn": "Inn", "Stall1": "shop", "Shop": "shop", "Tailor": "shop", "Shrine": "spirit", "Blacksmith": "craft",
        "HouseA": "home", "HouseB": "home", "HouseC": "home", "NoticeBoard": "small", "Props1": "small",
        "Props2": "small", "Bench1": "small", "Bench2": "small"}


def B(x, z, h=0.0):
    return Vector((-x * S, z * S, h))


def mat(name):
    m = bpy.data.materials.get("LAY_" + name) or bpy.data.materials.new("LAY_" + name)
    c = COLORS[name]
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*c, 1)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*c, 1)
        bsdf.inputs["Emission Strength"].default_value = 0.35
    m.diffuse_color = (*c, 1)
    return m


old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)


def link(ob, col):
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)
    if col:
        ob.data.materials.clear()
        ob.data.materials.append(mat(col))
    return ob


def rect(name, x, z, w, d, ang, h, th, col):
    bpy.ops.mesh.primitive_cube_add(size=1, location=B(x, z, h + th / 2))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (w * S, d * S, th)
    ob.rotation_euler = (0, 0, ang)
    return link(ob, col)


def blender_angle(front):
    fx, fy = -front[0], front[1]          # Roblox front -> Blender front
    return math.atan2(fx, -fy)            # rotate local -Y onto the front


def segment(name, p0, p1, w, h, col):
    (x0, z0), (x1, z1) = p0, p1
    L = math.hypot(x1 - x0, z1 - z0)
    ang = math.atan2(-(x1 - x0), (z1 - z0))   # blender angle of the segment's +Y
    rect(name, (x0 + x1) / 2, (z0 + z1) / 2, w, L + w * 0.6, ang, h, 0.04, col)


def disc(name, x, z, r, h, th, col, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r * S, depth=th, location=B(x, z, h + th / 2))
    ob = bpy.context.active_object
    ob.name = name
    return link(ob, col)


def label(text, x, z, size=1.6, h=1.0):
    cu = bpy.data.curves.new("lbl_" + text, "FONT")
    cu.body = text
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new("Label_" + text, cu)
    ob.location = B(x, z, h)
    coll.objects.link(ob)
    cu.materials.append(mat("old"))
    return ob


# island + stream
rect("Island", 0, -28, 156, 144, 0, -0.3, 0.3, "island")
for i in range(len(STREAM) - 1):
    segment(f"Stream{i}", STREAM[i], STREAM[i + 1], 9, 0.0, "water")
disc("Spring", -80, -58, 6, 0.0, 0.04, "water")

# plaza + roads
disc("Plaza", 0, 0, PLAZA_R, 0.02, 0.05, "plaza", 40)
for i, (pts, w) in enumerate(ROADS):
    for j in range(len(pts) - 1):
        segment(f"Road{i}_{j}", pts[j], pts[j + 1], w, 0.03, "road")

# old footprints (outline)
for n, (x, z, w, d) in OLD.items():
    for k, (ox, oz, sw, sd) in enumerate(((0, d / 2, w, 0.6), (0, -d / 2, w, 0.6), (w / 2, 0, 0.6, d), (-w / 2, 0, 0.6, d))):
        rect(f"Old_{n}_{k}", x + ox, z + oz, sw, sd, 0, 0.1, 0.05, "old")


def in_box(px, pz, x, z, w, d, front, pad=3.0):
    """Is point inside the footprint (+pad)?  footprint axes: across = perpendicular to the front."""
    fx, fz = front if front else (0, -1)
    L = math.hypot(fx, fz)
    fx, fz = fx / L, fz / L
    dx, dz = px - x, pz - z
    along = dx * fx + dz * fz
    across = dx * (-fz) + dz * fx
    return abs(across) <= w / 2 + pad and abs(along) <= d / 2 + pad


# new footprints
for n, (x, z, w, d, front) in NEW.items():
    ang = blender_angle(front)
    if n != "Inn":
        rect(f"New_{n}", x, z, w, d, ang, 0.1, 0.5 if KIND[n] != "small" else 0.25, KIND[n])
    fx, fz = front
    L = math.hypot(fx, fz)
    rect(f"Front_{n}", x + fx / L * (d / 2 + 0.6), z + fz / L * (d / 2 + 0.6), w * 0.6, 1.2, ang, 0.1, 0.55, "front")
    if KIND[n] != "small":
        label(n, x, z, 1.5, 3.0 if n != "Inn" else 5.0)

for n, (x, z, w, d, front) in FIXED.items():
    if front:
        rect(f"Fixed_{n}", x, z, w, d, blender_angle(front), 0.1, 0.6, "fixed")
    else:
        disc(f"Fixed_{n}", x, z, w / 2, 0.1, 0.6, "fixed", 12)
    label(n, x, z + (0 if n != "Gate" else -6), 1.3, 2.0)
disc("Spawn", SPAWN[0], SPAWN[1], 2.5, 0.1, 0.3, "spawn", 12)
label("Spawn", SPAWN[0], SPAWN[1] - 4, 1.2, 1.0)
for i, (x, z) in enumerate(LAMPS):
    disc(f"Lamp{i}", x, z, 1.3, 0.1, 0.8, "lamp", 8)

# trees: red if inside a new footprint (+pad) or on a road
move = []
for i, (x, z) in enumerate(TREES):
    blocked = any(in_box(x, z, *v) for v in NEW.values())
    for pts, w in ROADS:
        for j in range(len(pts) - 1):
            (x0, z0), (x1, z1) = pts[j], pts[j + 1]
            vx, vz = x1 - x0, z1 - z0
            t = max(0, min(1, ((x - x0) * vx + (z - z0) * vz) / (vx * vx + vz * vz)))
            if math.hypot(x - (x0 + vx * t), z - (z0 + vz * t)) < w / 2 + 3:
                blocked = True
    if math.hypot(x, z) < PLAZA_R + 3:
        blocked = True
    if blocked:
        move.append((x, z))
    disc(f"Tree{i}", x, z, 3.2, 0.1, 0.9, "treeMove" if blocked else "tree", 8)

# the real Inn v2 at its new spot
inn = bpy.data.collections.get("InnV2")
if inn:
    x, z, w, d, front = NEW["Inn"]
    inst = bpy.data.objects.new("Inn_v2_instance", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = inn
    inst.location = B(x, z, 0.1)
    inst.rotation_euler = (0, 0, blender_angle(front))
    coll.objects.link(inst)

# clearance report between new footprints (approx, using bounding circles of the boxes)
items = list(NEW.items()) + [(k, v) for k, v in FIXED.items()]
tight = []
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        (a, (ax, az, aw, ad, _)), (b, (bx, bz, bw, bd, _)) = items[i], items[j]
        if KIND.get(a) == "small" or KIND.get(b) == "small":
            continue
        gap = math.hypot(ax - bx, az - bz) - (max(aw, ad) / 2) - (max(bw, bd) / 2)
        if gap < 8:
            tight.append((a, b, round(gap, 1)))
print("[LAYOUT] trees to move", len(move), move)
print("[LAYOUT] tight pairs (<8 studs, bounding-circle approx):", tight)
