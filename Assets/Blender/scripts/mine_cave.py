"""
Aetherspire Online - big cave shell over the mine floor (2026-12-07), preview for approval.
Floor = 210 x 210 studs (73.7 m square). Mouth on +X (faces the bridge). Shell + instanced boulders / stalactites (few unique meshes).
Run in background Blender. Output: Assets/Blender/Mine/MineCave.blend + cave_outside.png / cave_inside.png / cave_plan.png
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Quaternion, noise

_here = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts"
exec(open(os.path.join(_here, "mine_kit.py"), encoding="utf-8").read().split("# ---- row of ores")[0], globals())
random.seed(33)

HALF = 36.85                       # floor half size (m)
SHELL = mat("caveShell", "675A54")
SHELL_IN = mat("caveShellDark", "4E4442")
BOULDER = mat("caveRock", "7C6E64")
BOULDER_D = mat("caveRockDark", "574C48")
MOSS = mat("caveMoss", "56704A")
FLOOR = mat("caveFloor", "6A5C50")

GAP = math.radians(8.6)            # half angle of the mouth
PROFILE = ((1.09, -1.5), (1.05, 3.0), (1.09, 8.0), (1.04, 13.0), (0.97, 17.5), (0.87, 21.5), (0.74, 25.0), (0.58, 27.5),
           (0.42, 29.2), (0.27, 30.3), (0.14, 30.9))
SKY = ((-14.0, 10.0, 6.5), (12.0, -13.0, 5.0), (8.0, 17.0, 4.0))   # skylight holes (x, y, radius)


def rim(a):
    """rounded square radius of the floor outline"""
    c, s = abs(math.cos(a)), abs(math.sin(a))
    return HALF / (c ** 5 + s ** 5) ** 0.2


def shell_point(a, row, push=0.0):
    k, z = PROFILE[row]
    r = rim(a) * k + push
    p = Vector((math.cos(a) * r, math.sin(a) * r, z))
    n = noise.noise(Vector((p.x * 0.11, p.y * 0.11, p.z * 0.16)))
    m = noise.noise(Vector((p.x * 0.31 + 7, p.y * 0.31, p.z * 0.4)))
    d = n * 3.4 + m * 1.5
    return Vector((p.x + math.cos(a) * d, p.y + math.sin(a) * d, p.z + (m * 1.6 if row > 3 else 0)))


def shell():
    SEG = 104
    bms = {"wall": bmesh.new(), "roof": bmesh.new()}
    angles = [i * math.tau / SEG for i in range(SEG)]
    pts = [[shell_point(a, row) for a in angles] for row in range(len(PROFILE))]
    for key, rows in (("wall", range(0, 4)), ("roof", range(4, len(PROFILE) - 1))):
        bm = bms[key]
        cache = {}

        def V(r, i):
            if (r, i) not in cache:
                cache[(r, i)] = bm.verts.new(pts[r][i % SEG])
            return cache[(r, i)]

        for r in rows:
            for i in range(SEG):
                am = (i + 0.5) * math.tau / SEG
                am = math.atan2(math.sin(am), math.cos(am))
                if abs(am) < GAP and r < 2:        # the mouth
                    continue
                quad = (V(r, i), V(r, (i + 1) % SEG), V(r + 1, (i + 1) % SEG), V(r + 1, i))
                mid = sum((v.co for v in quad), Vector()) / 4
                if r >= 4 and any((mid.x - sx) ** 2 + (mid.y - sy) ** 2 < sr ** 2 for sx, sy, sr in SKY):
                    continue
                bm.faces.new((quad[0], quad[1], quad[2]))
                bm.faces.new((quad[0], quad[2], quad[3]))
    top = bms["roof"]
    last = len(PROFILE) - 1
    cap = [top.verts.new(pts[last][i]) for i in range(SEG)]
    centre = top.verts.new((0, 0, 31.6))
    for i in range(SEG):
        top.faces.new((cap[i], cap[(i + 1) % SEG], centre))
    bmesh.ops.remove_doubles(top, verts=top.verts, dist=0.001)
    out = {}
    for key, m in (("wall", SHELL), ("roof", SHELL_IN)):
        out[key] = obj("cave_" + key, bms[key], m)
        md = out[key].modifiers.new("thick", "SOLIDIFY")
        md.thickness = 1.4
        md.offset = 0
    return out


def variant(name, m, seed, sub=2, jit=0.3):
    rr = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + rr.uniform(-jit, jit)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def cone_variant(name, m, seed):
    rr = random.Random(seed)
    bm = bmesh.new()
    rings = []
    for z, r in ((0.0, 1.0), (0.3, 0.68), (0.62, 0.38)):
        rings.append([bm.verts.new((math.cos(i * math.tau / 7) * r * rr.uniform(0.8, 1.2) + rr.uniform(-0.05, 0.05),
                                    math.sin(i * math.tau / 7) * r * rr.uniform(0.8, 1.2), z)) for i in range(7)])
    tip = bm.verts.new((rr.uniform(-0.12, 0.12), 0, 1.0))
    for a, b in zip(rings, rings[1:]):
        for i in range(7):
            bm.faces.new((a[i], a[(i + 1) % 7], b[(i + 1) % 7], b[i]))
    for i in range(7):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % 7], tip))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def place(me, loc, scale, rot=(0, 0, 0), name="inst"):
    o = bpy.data.objects.new(name, me)
    o.location, o.scale, o.rotation_euler = loc, scale, rot
    scene.collection.objects.link(o)
    return o


ROCKS = [variant("rockA", BOULDER, 1), variant("rockB", BOULDER_D, 2), variant("rockC", BOULDER, 3, 1, 0.34),
         variant("rockD", BOULDER_D, 4, 1, 0.34), variant("rockM", MOSS, 5, 1, 0.25)]
SPIKES = [cone_variant("spikeA", BOULDER_D, 11), cone_variant("spikeB", BOULDER, 12), cone_variant("spikeC", SHELL, 13)]
parts = shell()


def mouth(a, margin=0.0):
    return abs(math.atan2(math.sin(a), math.cos(a))) < GAP + margin


# boulders: a base row and two ledges, hiding the seam with the floor
for tier, (count, inward, z, size) in enumerate(((78, 0.0, 0.8, 3.1), (52, -0.6, 6.5, 2.5), (16, -0.4, 14.0, 2.0))):
    for i in range(count):
        a = i * math.tau / count + random.uniform(-0.03, 0.03) + tier * 0.04
        if mouth(a, 0.055 if tier < 2 else -0.05):
            continue
        r = rim(a) * 1.02 + inward + random.uniform(-0.8, 1.0)
        s = size * random.uniform(0.7, 1.35)
        shell_r = min(math.hypot(*shell_point(a, row).xy) for row in ((0, 1), (1, 2), (3, 3))[tier])
        r = min(r, shell_r - s * 1.15)
        place(random.choice(ROCKS[:4]), (math.cos(a) * r, math.sin(a) * r, z + random.uniform(-0.8, 1.2)),
              (s, s * random.uniform(0.8, 1.2), s * random.uniform(0.7, 1.15)),
              (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, math.tau)), "boulder")
        if tier == 1 and i % 4 == 0:
            place(ROCKS[4], (math.cos(a) * (r - 1.2), math.sin(a) * (r - 1.2), z + s * 0.75), (s * 0.8, s * 0.8, s * 0.28), (0, 0, a), "moss")
# the mouth: rock jaws against the cave, then a timber porch standing well out in front of it
for sy in (-1, 1):
    for j, (dx, dy, z, sz) in enumerate(((1.2, 8.4, 1.4, 3.2), (0.4, 9.4, 5.8, 3.0), (-0.4, 8.0, 10.6, 2.7))):
        place(ROCKS[j % 4], (HALF + dx, sy * dy, z), (sz, sz * 0.9, sz), (0.2, 0.1 * j, j + sy), "jaw")
for j, y in enumerate((-5.0, 0.0, 5.0)):
    place(ROCKS[(j + 1) % 4], (HALF + 0.2, y, 13.6 + (j == 1) * 0.8), (3.0, 3.2, 2.3), (0.1, 0.2, j * 2.0), "lintel")
FRONT = HALF + 8.2
box(BOULDER_D, (HALF + 4.2, 0, -1.0), (9.6, 15.6, 1.9), bevel=0.5, jitter=0.25)          # stone apron under the porch
for x in (HALF + 3.0, FRONT):
    for sy in (-1, 1):
        box(BOULDER, (x, sy * 5.7, 0.5), (1.9, 1.9, 1.1), bevel=0.25, jitter=0.12)
        box(WOOD, (x, sy * 5.6, 5.0), (1.15, 1.2, 10.0), RX(sy * 0.035), 0.14, 0.04)
        box(IRON, (x, sy * 5.5, 8.9), (1.35, 1.4, 0.45), bevel=0.06)
        box(WOOD_L, (x, sy * 4.2, 8.7), (0.65, 0.7, 3.0), RX(sy * 0.75), 0.08)
    box(WOOD, (x, 0, 10.2), (1.3, 14.2, 1.1), bevel=0.16, jitter=0.05)
for sy in (-1, 1):
    box(WOOD_L, (HALF + 4.2, sy * 5.5, 10.9), (9.4, 0.8, 0.5), bevel=0.08)
for i in range(11):                                                                       # plank roof
    box(WOOD if i % 2 else WOOD_L, (HALF + 0.6 + i * 0.82, 0, 11.35 + 0.06 * (i % 3)), (0.78, 13.2, 0.3), bevel=0.04, jitter=0.07)
box(WOOD_L, (FRONT + 0.75, 0, 11.9), (0.5, 7.6, 2.6), bevel=0.14, jitter=0.04)             # sign board
for z in (10.75, 13.1):
    box(IRON, (FRONT + 0.85, 0, z), (0.5, 8.0, 0.3), bevel=0.05)
_before = set(scene.collection.objects)
_c = Vector((FRONT + 1.2, 0, 11.9))
for sg in (-1, 1):
    pickaxe(_c + Vector((sg * 0.9, 0.12 * sg, -1.1)), sg * math.radians(-48), 2.2)
_turn = Matrix.Translation(_c) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation(-_c)
for o in set(scene.collection.objects) - _before:
    o.matrix_basis = _turn @ o.matrix_basis                                               # face the bridge, not edge-on
for sy in (-1, 1):
    lantern((FRONT + 0.95, sy * 5.6, 6.4))
    lamp((FRONT + 2.2, sy * 5.6, 6.4), "FFC766", 900, 0.6)
lamp((FRONT + 5.0, 0, 12.5), "FFD9A0", 700, 1.5)
lamp((HALF + 3.0, 0, 8.0), "FFC766", 500, 0.8)
# outer crags: break up the smooth dome, hide the wall / roof seam, cap the apex
def surface(a, row):
    """shell point and its outward normal"""
    p = shell_point(a, row)
    du = shell_point(a + 0.04, row) - shell_point(a - 0.04, row)
    dv = shell_point(a, min(row + 1, len(PROFILE) - 1)) - shell_point(a, row - 1)
    n = du.cross(dv).normalized()
    if n.dot(Vector((p.x, p.y, p.z - 6.0))) < 0:
        n.negate()
    return p, n


def crag(p, n, s, flat, name):
    """boulder lying flat ON the shell: its short axis follows the normal, the underside is sunk into the rock"""
    q = n.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), random.uniform(0, math.tau))
    place(random.choice(ROCKS[:4]), p + n * (s * flat * 0.5), (s, s * random.uniform(0.8, 1.25), s * flat), q.to_euler(), name)


def open_sky(p, extra):
    return any((p.x - sx) ** 2 + (p.y - sy) ** 2 < (sr + extra) ** 2 for sx, sy, sr in SKY)


for row, count, size in ((6, 5, 3.6), (8, 3, 3.8)):
    for i in range(count):
        a = i * math.tau / count + random.uniform(-0.08, 0.08) + row
        s = size * random.uniform(0.55, 1.15)
        p, n = surface(a, row)
        if not open_sky(p, s):
            crag(p, n, s, random.uniform(0.42, 0.6), "crag")
crag(Vector((0, 0, 31.4)), Vector((0, 0, 1)), 4.5, 0.4, "crag")
for sx, sy, sr in SKY:                                    # jagged lips around the skylights
    for i in range(4):
        a = i * math.tau / 4 + 0.4
        x, y = sx + math.cos(a) * (sr + 2.2), sy + math.sin(a) * (sr + 2.2)
        ang, d = math.atan2(y, x), math.hypot(x, y)
        row = min(range(4, len(PROFILE)), key=lambda r: abs(math.hypot(*shell_point(ang, r).xy) - d))
        p, n = surface(ang, row)
        crag(p, n, random.uniform(1.5, 2.1), 0.5, "lip")
# stalactites on the roof, stalagmites along the wall foot
for _ in range(60):
    a, row = random.uniform(0, math.tau), random.randint(4, 9)
    p = shell_point(a, row, -1.2)
    if any((p.x - sx) ** 2 + (p.y - sy) ** 2 < (sr + 1.5) ** 2 for sx, sy, sr in SKY):
        continue
    h = random.uniform(2.2, 5.5) if random.random() < 0.88 else random.uniform(6, 8.5)
    place(random.choice(SPIKES), (p.x, p.y, p.z + 0.3), (h * 0.22, h * 0.22, h), (math.pi, 0, random.uniform(0, 6.3)), "stalactite")
for _ in range(60):
    a = random.uniform(0, math.tau)
    if mouth(a, 0.16):
        continue
    r = rim(a) * random.uniform(0.86, 0.94)
    h = random.uniform(0.9, 3.4)
    place(random.choice(SPIKES), (math.cos(a) * r, math.sin(a) * r, -0.1), (h * 0.3, h * 0.3, h), (0, 0, a), "stalagmite")
# glowing crystal clusters set into the walls
keys = list(ORES)
for i in range(18):
    a = math.radians(22 + i * 18.6)
    if mouth(a, 0.2):
        continue
    key = keys[i % 3]
    glow = mat(key + "W", ORES[key][0], 3.0)
    z = random.choice((3.5, 7.5, 11.0, 17.0))
    r = rim(a) * (0.985 if z < 15 else 0.93) - 1.6
    base = Vector((math.cos(a) * r, math.sin(a) * r, z))
    inward = Vector((-math.cos(a), -math.sin(a), 0.25))
    for k in range(5):
        d = inward + Vector((random.uniform(-0.8, 0.8), random.uniform(-0.8, 0.8), random.uniform(-0.5, 0.9)))
        shard(glow, base + Vector((random.uniform(-0.8, 0.8), random.uniform(-0.8, 0.8), random.uniform(-0.5, 0.5))), d,
              random.uniform(0.25, 0.55), random.uniform(1.1, 2.8))
    if i % 2 == 0:
        lamp(base + inward * 2.5, ORES[key][0], 700, 1.0)
# support frames, lanterns, 24 ore nodes and a few props so the scale reads
for a in (50, 130, 230, 310):
    ra = math.radians(a)
    r = rim(ra) * 0.84
    lantern_post((math.cos(ra) * r, math.sin(ra) * r, 0))
    lamp((math.cos(ra) * r, math.sin(ra) * r, 3.2), "FFC766", 500, 0.5)
spots = [(-27, -22), (-27, -7), (-27, 8), (-27, 23), (-15, -27), (-15, -14), (-20, 2), (-15, 17), (-15, 28), (-2, -22), (-9, -21), (-8, 21),
         (-2, 23), (11, -27), (11, -13), (11, 12), (11, 27), (23, -21), (23, -10), (23, 11), (23, 22), (-21, -8), (4, 15), (4, -28)]
for i, (x, y) in enumerate(spots):
    key = keys[i % 3]
    ore_node(x, y, ORES[key][0], ORES[key][1], key=key)
cart((17, -7.5, 0))
exec(open(os.path.join(_here, "mine_camp.py"), encoding="utf-8").read(), globals())
crate((29, -14, 0.7), 1.4, 0.3)
crate((29, -12.4, 0.5), 1.0, -0.2)
barrel((28.5, 14, 0), 0.65, 1.5)
rubble((-30, 0, 0))
dummy(30, 2.5)
dummy(3.2, 2.2)

box(FLOOR, (0, 0, -0.5), (HALF * 2, HALF * 2, 1.0), bevel=0.0)
box(WOOD, (HALF + 16, 0, -0.45), (30, 8.0, 0.5), bevel=0.05)     # stand-in for the bridge
world = bpy.data.worlds.new("cave_world")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = lin("6A6482")
bg.inputs["Strength"].default_value = 0.75
scene.world = world
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 2.4
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(38), math.radians(32), 0)
scene.collection.objects.link(so)
for sx, sy, sr in SKY:
    lamp((sx, sy, 24), "CFE4FF", sr * 900, 3.0)


def camera(name, pos, target, lens=35, ortho=None):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    co = bpy.data.objects.new(name, cam)
    co.location = pos
    co.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    return co


for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
scene.view_settings.view_transform = "Standard"
cams = {"outside": camera("cam_outside", (128, -62, 58), (0, 0, 8), 42),
        "inside": camera("cam_inside", (33, -5, 7.5), (-14, 3, 8), 19),
        "plan": camera("cam_plan", (0, 0, 120), (0, 0.001, 0), ortho=96),
        "camp": camera("cam_camp", (23, -13, 15), (-0.5, 0, 0.6), 38),
        "gate": camera("cam_gate", (HALF + 36, -17, 11), (HALF + 3, 0, 7.5), 38)}
scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
for name in ("outside", "inside", "plan", "camp", "gate"):
    hide = name == "plan"
    parts["roof"].hide_render = hide
    for o in scene.collection.objects:
        if o.name.startswith(("stalactite", "crag", "lip")):
            o.hide_render = hide
    scene.camera = cams[name]
    scene.render.filepath = os.path.join(OUT, "cave_" + name + ".png")
    bpy.ops.render.render(write_still=True)
parts["roof"].hide_render = False
for o in scene.collection.objects:
    if o.name.startswith(("stalactite", "crag", "lip")):
        o.hide_render = False
scene.camera = cams["inside"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "MineCave.blend"), copy=True)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scene.collection.objects if o.type == "MESH")
from collections import Counter
c = Counter(o.name.split(".")[0] for o in scene.collection.objects)
print("CAVE OK roof", {k: c[k] for k in ("stalactite", "crag", "lip")}, "wall", {k: c[k] for k in ("boulder", "stalagmite", "jaw", "lintel", "moss")}, "tris", tris)
