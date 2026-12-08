"""
Aetherspire Online - mine kit (2026-12-07), preview for approval: 3 ore nodes (sky blue / violet / amber), the red "being hit"
state, mining pickaxe and a few mine props. Props only; ores are not tied to any item. 1 unit = 1 m = 2.85 studs.
Run in background Blender:  blender -b --factory-startup --python mine_kit.py
Output: Assets/Blender/Mine/MineKit.blend + mine_ores.png + mine_props.png
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

_here = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts"
OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Mine"
os.makedirs(OUT, exist_ok=True)
_src = open(os.path.join(_here, "portal_concepts.py"), encoding="utf-8").read().split("def design_a(x):")[0]
_src = _src.replace('NAME = "PortalConcepts"', 'NAME = "Scene"' if bpy.app.background else 'NAME = "MineKit"')
if bpy.app.background:
    _src = _src.replace("bpy.context.window.scene = scene", "pass")
exec(_src, globals())
for _o in list(scene.collection.objects):
    bpy.data.objects.remove(_o, do_unlink=True)
random.seed(21)

ROCK = mat("rock", "7A6E66")
ROCK_D = mat("rockDark", "544A46")
WOOD = mat("wood", "6B4429")
WOOD_L = mat("woodLight", "A8703F")
IRON_L = mat("ironLight", "8E93A6", rough=0.4, metal=0.7)
LEATHER = mat("leather", "4A2F26")
LAMP = mat("lamp", "FFC766", 4.0)
HIT_ROCK = mat("hitRock", "E0524A", 0.9)
HIT_CRY = mat("hitCrystal", "FF8A7A", 2.2)
ORES = {"sky": ("6FD8FF", "2C8FC4"), "violet": ("C07BFF", "6B33B0"), "amber": ("FFB638", "C26A12")}
RY = lambda a: Matrix.Rotation(a, 4, "Y")
RX = lambda a: Matrix.Rotation(a, 4, "X")
RZ = lambda a: Matrix.Rotation(a, 4, "Z")


def rock(m, c, sx, sy, sz, jit=0.28, sub=2, seed=0):
    rr = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + rr.uniform(-jit, jit)
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
        v.co.z = max(v.co.z, -c[2])   # flat on the ground
    return obj("rock", bm, m, c)


def shard(m, base, direction, r, h):
    """hexagonal crystal prism with a pointed tip, growing from `base` along `direction`"""
    bm = bmesh.new()
    a = [bm.verts.new((math.cos(i * math.tau / 6) * r, math.sin(i * math.tau / 6) * r, 0)) for i in range(6)]
    b = [bm.verts.new((v.co.x * 1.12, v.co.y * 1.12, h * 0.68)) for v in a]
    tip = bm.verts.new((r * 0.2, 0, h))
    for i in range(6):
        bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]))
        bm.faces.new((b[i], b[(i + 1) % 6], tip))
    bm.faces.new(a[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.transform(Vector(direction).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4())
    return obj("shard", bm, m, base)


def ore_node(x, y, bright, deep, hit=False, key="ore"):
    glow = HIT_CRY if hit else mat(key + "B", bright, 1.7, rough=0.25)
    dark = HIT_CRY if hit else mat(key + "D", deep, 0.5, rough=0.3)
    body = HIT_ROCK if hit else ROCK
    side = HIT_ROCK if hit else ROCK_D
    o = Vector((x, y, 0))
    rock(body, o + Vector((0, 0, 0.55)), 0.95, 0.85, 0.82, 0.22, 2, 3)
    rock(side, o + Vector((-0.75, 0.15, 0.28)), 0.55, 0.5, 0.45, 0.25, 1, 5)
    rock(side, o + Vector((0.72, -0.1, 0.25)), 0.48, 0.52, 0.4, 0.25, 1, 8)
    rock(body, o + Vector((0.25, 0.62, 0.35)), 0.55, 0.45, 0.55, 0.25, 1, 9)
    clusters = (((0.0, -0.1, 1.15), (0.05, -0.15, 1), 0.2, 0.95), ((-0.38, -0.25, 1.0), (-0.65, -0.35, 0.8), 0.15, 0.7),
                ((0.4, -0.2, 1.0), (0.7, -0.3, 0.75), 0.14, 0.62), ((0.18, 0.2, 1.12), (0.3, 0.35, 1), 0.13, 0.6),
                ((-0.55, -0.55, 0.45), (-0.5, -1, 0.35), 0.13, 0.48), ((0.5, -0.62, 0.55), (0.45, -1, 0.5), 0.11, 0.42),
                ((-0.95, 0.05, 0.5), (-1, -0.2, 0.6), 0.11, 0.45), ((0.9, 0.15, 0.4), (1, 0.1, 0.55), 0.1, 0.38))
    for i, (p, d, r, h) in enumerate(clusters):
        shard(glow if i % 3 != 2 else dark, o + Vector(p), d, r, h)
        if i < 4:
            shard(dark, o + Vector(p) + Vector((0.12, -0.08, -0.08)), (d[0] + 0.4, d[1] - 0.3, d[2]), r * 0.6, h * 0.55)
    for i in range(7):  # chips on the ground
        a = i * 0.9 + 0.4
        shard(dark, o + Vector((math.cos(a) * 1.25, math.sin(a) * 1.05 - 0.1, 0.02)), (math.cos(a), math.sin(a), 0.6), 0.05, 0.2)


def extrude(m, pts, t, c, rot=None, bevel=0.015):
    """polygon in XZ extruded along Y"""
    bm = bmesh.new()
    a = [bm.verts.new((px, -t / 2, pz)) for px, pz in pts]
    b = [bm.verts.new((px, t / 2, pz)) for px, pz in pts]
    n = len(pts)
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(n):
        bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if rot:
        bm.transform(rot)
    return obj("ext", bm, m, c, bevel)


def pickaxe(c, tilt=0.0, k=1.0):
    c = Vector(c)
    R = RY(tilt)
    P = lambda x, y, z: c + R @ Vector((x * k, y * k, z * k))
    prism(WOOD_L, P(0, 0, 0.6), 0.05 * k, 1.2 * k, 8, 0.062 * k, rot=R, bevel=0.01)
    for i in range(5):
        prism(LEATHER, P(0, 0, 0.1 + i * 0.075), 0.066 * k, 0.055 * k, 8, rot=R, bevel=0.008)
    prism(IRON_L, P(0, 0, -0.03), 0.075 * k, 0.09 * k, 8, rot=R, bevel=0.012)
    S = Matrix.Scale(k, 4)
    head = [(-0.6, 0.9), (-0.42, 1.08), (-0.18, 1.2), (0.0, 1.24), (0.18, 1.2), (0.38, 1.1), (0.5, 0.98),
            (0.36, 0.97), (0.14, 1.04), (0.0, 1.05), (-0.18, 1.03), (-0.4, 0.97)]
    extrude(IRON_L, head, 0.11, c, R @ S)
    extrude(IRON, [(-0.1, 1.0), (0.1, 1.0), (0.11, 1.27), (-0.11, 1.27)], 0.15, c, R @ S)
    extrude(GOLD, [(-0.075, 1.09), (0.0, 1.17), (0.075, 1.09), (0.0, 1.02)], 0.17, c, R @ S, 0.008)


def crate(c, s, rz=0.0):
    c = Vector(c)
    box(WOOD_L, c, (s, s, s), RZ(rz), 0.03)
    for sz in (-1, 1):
        box(WOOD, c + Vector((0, 0, sz * s * 0.43)), (s * 1.05, s * 1.05, s * 0.14), RZ(rz), 0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(WOOD, c + RZ(rz) @ Vector((sx * s * 0.46, sy * s * 0.46, 0)), (s * 0.14, s * 0.14, s * 0.98), RZ(rz), 0.02)


def barrel(c, r=0.42, h=0.95):
    c = Vector(c)
    prism(WOOD_L, c + Vector((0, 0, h * 0.25)), r * 0.86, h * 0.5, 12, r)
    prism(WOOD_L, c + Vector((0, 0, h * 0.75)), r, h * 0.5, 12, r * 0.86)
    for z, rr in ((0.12, 0.92), (0.5, 1.03), (0.88, 0.92)):
        prism(IRON, c + Vector((0, 0, h * z)), r * rr, 0.07, 12, bevel=0.01)


def cart(c):
    c = Vector(c)
    for sx in (-1, 1):                                   # rails + sleepers
        box(IRON_L, c + Vector((sx * 0.5, 0, 0.12)), (0.09, 3.6, 0.09), bevel=0.01)
    for i in range(7):
        box(WOOD, c + Vector((0, -1.5 + i * 0.5, 0.04)), (1.55, 0.2, 0.09), bevel=0.015, jitter=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = c + Vector((sx * 0.52, sy * 0.45, 0.38))
            prism(IRON, p, 0.22, 0.1, 12, rot=RY(math.pi / 2), bevel=0.015)
            prism(IRON_L, p + Vector((sx * 0.07, 0, 0)), 0.07, 0.05, 8, rot=RY(math.pi / 2), bevel=0.008)
    box(IRON, c + Vector((0, 0, 0.52)), (0.95, 1.25, 0.14))
    for sx in (-1, 1):                                   # sloped tub
        box(WOOD_L, c + Vector((sx * 0.55, 0, 0.98)), (0.1, 1.4, 0.8), RY(sx * 0.2), 0.02)
        box(IRON, c + Vector((sx * 0.64, 0, 1.38)), (0.13, 1.56, 0.11), bevel=0.02)
        for sy in (-1, 1):
            box(IRON, c + Vector((sx * 0.57, sy * 0.52, 0.98)), (0.1, 0.12, 0.84), RY(sx * 0.2), 0.015)
    for sy in (-1, 1):
        extrude(WOOD_L, [(-0.47, 0.6), (0.47, 0.6), (0.63, 1.36), (-0.63, 1.36)], 0.1, c + Vector((0, sy * 0.7, 0)))
        box(IRON, c + Vector((0, sy * 0.72, 1.38)), (1.4, 0.13, 0.11), bevel=0.02)
    cols = list(ORES.values())
    for i in range(14):                                  # heap of ore
        p = c + Vector((random.uniform(-0.38, 0.38), random.uniform(-0.5, 0.5), 1.25 + random.uniform(0, 0.18)))
        rock(ROCK_D if i % 3 else ROCK, p, 0.2, 0.2, 0.17, 0.3, 1, 40 + i)
        if i % 2 == 0:
            b, _ = cols[i % 3]
            shard(mat(list(ORES)[i % 3] + "B", b, 1.7), p, (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), 1), 0.07, 0.3)


def lantern(c, face=1):
    c = Vector(c)
    box(IRON, c + Vector((0, 0, 0.2)), (0.3, 0.3, 0.06))
    box(LAMP, c, (0.2, 0.2, 0.3), bevel=0.02)
    box(IRON, c - Vector((0, 0, 0.19)), (0.27, 0.27, 0.06))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(IRON, c + Vector((sx * 0.11, sy * 0.11, 0)), (0.03, 0.03, 0.34), bevel=0.004)
    prism(IRON, c + Vector((0, 0, 0.31)), 0.2, 0.17, 4, 0.0, bevel=0.01)


def lantern_post(c):
    c = Vector(c)
    rock(ROCK_D, c + Vector((0, 0, 0.1)), 0.34, 0.34, 0.2, 0.25, 1, 60)
    box(WOOD, c + Vector((0, 0, 1.25)), (0.2, 0.2, 2.4), bevel=0.03, jitter=0.012)
    box(WOOD, c + Vector((0.3, 0, 2.3)), (0.75, 0.13, 0.13), bevel=0.02)
    box(WOOD, c + Vector((0.2, 0, 2.08)), (0.09, 0.09, 0.55), RY(0.8), 0.015)
    box(IRON, c + Vector((0.58, 0, 2.14)), (0.04, 0.04, 0.22), bevel=0.005)
    lantern(c + Vector((0.58, 0, 1.72)))
    lamp(c + Vector((0.58, -0.3, 1.72)), "FFC766", 30, 0.2)


def entrance(c):
    """timber mine-mouth frame in a rock face"""
    c = Vector(c)
    box(mat("void", "17131A"), c + Vector((0, 0.75, 1.35)), (2.5, 0.5, 2.7), bevel=0.02)
    for i, (px, pz, sx, sz) in enumerate(((-2.0, 0.7, 1.05, 1.0), (-1.85, 2.0, 0.9, 0.95), (-1.45, 3.05, 0.95, 0.75), (-0.3, 3.5, 1.15, 0.65),
                                          (0.95, 3.35, 1.0, 0.75), (1.75, 2.45, 0.95, 0.95), (2.05, 0.95, 1.05, 1.2))):
        rock(ROCK if i % 2 else ROCK_D, c + Vector((px, 0.85, pz)), sx, 0.85, sz, 0.2, 2, 70 + i)
    for sx in (-1, 1):
        box(WOOD, c + Vector((sx * 1.25, 0, 1.35)), (0.34, 0.4, 2.7), RY(-sx * 0.05), 0.05, 0.02)
        box(WOOD_L, c + Vector((sx * 0.92, 0, 2.4)), (0.17, 0.22, 0.85), RY(-sx * 0.75), 0.02)
        box(IRON, c + Vector((sx * 1.22, -0.21, 2.62)), (0.42, 0.06, 0.2), bevel=0.02)
    box(WOOD, c + Vector((0, 0, 2.82)), (3.35, 0.46, 0.36), bevel=0.05, jitter=0.02)
    box(WOOD_L, c + Vector((0, -0.08, 3.12)), (2.9, 0.3, 0.2), bevel=0.03, jitter=0.02)
    pickaxe(c + Vector((-0.22, -0.3, 2.5)), math.radians(50), 0.62)
    pickaxe(c + Vector((0.22, -0.33, 2.5)), math.radians(-50), 0.62)
    lantern(c + Vector((-0.8, -0.18, 2.32)))
    lamp(c + Vector((-0.8, -0.6, 2.2)), "FFC766", 45, 0.2)


def rubble(c):
    c = Vector(c)
    for i, (px, py, s) in enumerate(((0, 0, 0.55), (-0.6, -0.15, 0.36), (0.55, -0.2, 0.4), (0.2, 0.45, 0.42), (-0.35, -0.55, 0.24),
                                     (0.75, 0.3, 0.2), (-0.85, 0.3, 0.18), (0.25, -0.65, 0.17))):
        rock(ROCK if i % 2 else ROCK_D, c + Vector((px, py, s * 0.55)), s, s * 0.9, s * 0.75, 0.3, 1, 90 + i)


def label(text, p, size=0.42):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = text
    cu.size = size
    cu.align_x = "CENTER"
    cu.materials.append(mat("label", "FFFFFF", 2.0))
    o = bpy.data.objects.new("label", cu)
    o.location = p
    scene.collection.objects.link(o)


# ---- row of ores (front), the red hit state beside them
for i, (key, (b, d)) in enumerate(ORES.items()):
    ore_node(-6.0 + i * 3.4, 0, b, d, key=key)
    label("ABC"[i], (-6.0 + i * 3.4, -2.0, 0.02))
ore_node(5.2, 0, "000000", "000000", hit=True, key="hit")
label("HIT", (5.2, -2.0, 0.02))
dummy(-8.3, -0.3)
# ---- props (a second area far behind so each camera only sees its own)
Y = 40
entrance((-5.6, Y + 0.8, 0))
cart((-0.9, Y, 0))
lantern_post((1.6, Y + 0.3, 0))
crate((3.4, Y + 0.3, 0.45), 0.9, 0.2)
crate((3.5, Y + 0.25, 1.18), 0.56, -0.35)
barrel((4.55, Y - 0.15, 0))
rubble((6.6, Y, 0))
dummy(-2.9, Y - 1.4)
pickaxe((8.7, Y - 0.2, 0.55), math.radians(22), 1.6)
label("PICKAXE", (8.7, Y - 1.9, 0.02), 0.36)

for yy in (0, Y):
    box(mat("floor", "71675F"), (0, yy + 2, -0.3), (30, 16, 0.5), bevel=0.0)
world = bpy.data.worlds.get("PC_world") or bpy.data.worlds.new("PC_world")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = lin("2A3048")
bg.inputs["Strength"].default_value = 0.9
scene.world = world
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 2.7
sun.color = (1.0, 0.95, 0.87)
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(46), math.radians(-34), 0)
scene.collection.objects.link(so)


def camera(name, target, offset, lens):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    co = bpy.data.objects.new(name, cam)
    co.location = Vector(target) + Vector(offset)
    co.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    return co


for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
scene.view_settings.view_transform = "Standard"
cams = {"ores": camera("cam_ores", (-1.3, 0, 0.7), (0, -24, 9.5), 58), "props": camera("cam_props", (1.4, Y, 1.4), (0, -30, 11), 56)}
for name, size in (("ores", (1900, 700)), ("props", (1900, 760))):
    scene.camera = cams[name]
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(OUT, "mine_" + name + ".png")
    bpy.ops.render.render(write_still=True)
scene.camera = cams["ores"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "MineKit.blend"), copy=True)
print("MINE KIT OK", len(scene.collection.objects))
