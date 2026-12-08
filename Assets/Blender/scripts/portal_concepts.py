"""
Aetherspire Online - dimensional portal concepts for the warp plazas (2026-12-07). Preview only.
Scene "PortalConcepts": A = Rune Ring (aether cyan), B = Void Rift (violet), C = Celestial Arch (gold).
1 unit = 1 m = 2.85 studs. The painted warp circle in game is radius 15 studs = 5.3 m.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

random.seed(7)
NAME = "PortalConcepts"
old = bpy.data.scenes.get(NAME)
if old:
    for o in list(old.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = old
else:
    scene = bpy.data.scenes.new(NAME)
bpy.context.window.scene = scene


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def mat(name, col, glow=0.0, rough=0.75, metal=0.0):
    m = bpy.data.materials.get("PC_" + name) or bpy.data.materials.new("PC_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = lin(col)
    b.inputs["Emission Strength"].default_value = glow
    return m


STONE = mat("stone", "9A96A8")
STONE_D = mat("stoneDark", "5C586C")
STONE_V = mat("stoneVoid", "36304A")
STONE_W = mat("stoneWhite", "DCD6C8")
GOLD = mat("gold", "E3AE45", rough=0.35, metal=0.7)
IRON = mat("iron", "35313B", rough=0.5, metal=0.5)
BLUE = mat("blue", "3C4F9E")
SKIN = mat("dummy", "C9A184")


def obj(name, bm, m, loc=(0, 0, 0), bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location = loc
    scene.collection.objects.link(o)
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = bevel
        md.segments = 1
    return o


def box(m, c, s, rot=None, bevel=0.07, jitter=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
        if jitter:
            v.co += Vector((random.uniform(-jitter, jitter), random.uniform(-jitter, jitter), random.uniform(-jitter, jitter)))
    if rot:
        bm.transform(rot)
    return obj("box", bm, m, c, bevel)


def prism(m, c, r, h, segs=16, r2=None, rot=None, bevel=0.06):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if rot:
        bm.transform(rot)
    return obj("prism", bm, m, c, bevel)


def crystal(m, c, r, h, rot=None):
    bm = bmesh.new()
    top, bot = bm.verts.new((0, 0, h * 0.6)), bm.verts.new((0, 0, -h * 0.4))
    ring = [bm.verts.new((math.cos(i * math.tau / 6) * r * random.uniform(0.8, 1.15),
                          math.sin(i * math.tau / 6) * r * random.uniform(0.8, 1.15), 0)) for i in range(6)]
    for i in range(6):
        bm.faces.new((ring[i], ring[(i + 1) % 6], top))
        bm.faces.new((ring[(i + 1) % 6], ring[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if rot:
        bm.transform(rot)
    return obj("crystal", bm, m, c)


def arc_block(m, centre, r0, r1, a0, a1, depth, bevel=0.07, n=3):
    """wedge of a vertical ring in the XZ plane"""
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        d = Vector((math.cos(a), 0, math.sin(a)))
        rows.append([bm.verts.new(d * r + Vector((0, y, 0))) for r, y in ((r0, -depth / 2), (r1, -depth / 2), (r1, depth / 2), (r0, depth / 2))])
    for i in range(n):
        for j in range(4):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % 4], rows[i + 1][(j + 1) % 4], rows[i + 1][j]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[n][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj("arc", bm, m, centre, bevel)


def vortex(prefix, centre, rx, rz, deep, mid, hot, edge=None):
    """flat swirl: dark disc + spiral arms + bright core, facing -Y. edge(a) = radius factor (torn shapes)"""
    edge = edge or (lambda a: 1.0)
    cx = Vector(centre)

    def P(r, a, y):
        k = edge(a)
        return Vector((math.cos(a) * r * rx * k, y, math.sin(a) * r * rz * k))

    bm = bmesh.new()
    vs = [bm.verts.new(P(1, i * math.tau / 64, 0.05)) for i in range(64)]
    bm.faces.new(vs)
    obj("disc", bm, mat(prefix + "deep", deep, 0.9), cx)
    for col, glow, arms, width, y, r_in, turn, off in ((mid, 2.2, 5, 0.55, 0.0, 0.12, 3.4, 0.0), (hot, 4.0, 5, 0.16, -0.04, 0.08, 3.8, 0.35),
                                                       (hot, 3.0, 3, 0.07, -0.08, 0.3, 2.6, 1.3)):
        m = mat(prefix + col + str(arms) + str(width), col, glow)
        for k in range(arms):
            bm = bmesh.new()
            prev = None
            for i in range(25):
                t = i / 24
                r = r_in + (0.96 - r_in) * t
                a = k * math.tau / arms + off + turn * t
                w = width * math.sin(math.pi * t) ** 0.8 + 0.01
                pair = (bm.verts.new(P(r, a - w / 2, y)), bm.verts.new(P(r, a + w / 2, y)))
                if prev:
                    bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
                prev = pair
            obj("arm", bm, m, cx)
    prism(mat(prefix + "core", "FFFFFF", 5.0), cx + Vector((0, -0.12, 0)), min(rx, rz) * 0.11, 0.04, 20,
          rot=Matrix.Rotation(math.pi / 2, 4, "X"), bevel=0)
    for _ in range(46):  # motes drawn into the gate
        a, r = random.uniform(0, math.tau), random.uniform(0.35, 1.18)
        crystal(mat(prefix + "mote", hot, 5.0), cx + P(r, a, random.uniform(-1.1, -0.2)), 0.035, random.uniform(0.1, 0.26),
                Matrix.Rotation(-a, 4, "Y"))


def lamp(c, col, power, radius=0.6):
    l = bpy.data.lights.new("l", "POINT")
    l.color = lin(col)[:3]
    l.energy = power
    l.shadow_soft_size = radius
    o = bpy.data.objects.new("l", l)
    o.location = c
    scene.collection.objects.link(o)


def dais(x, stone, trim, glow, r=5.1):
    prism(stone, (x, 0, 0.15), r, 0.3, 24, bevel=0.1)
    prism(trim, (x, 0, 0.42), r * 0.8, 0.26, 24, bevel=0.08)
    for i in range(24):
        a = i * math.tau / 24
        box(glow, (x + math.cos(a) * r * 0.9, math.sin(a) * r * 0.9, 0.31), (0.42, 0.12, 0.05), Matrix.Rotation(a + math.pi / 2, 4, "Z"), 0.01)
    for i in range(3):  # front steps
        box(stone, (x, -r * 0.8 - 0.35 - i * 0.42, 0.42 - i * 0.14), (3.4 + i * 0.4, 0.46, 0.2), bevel=0.05, jitter=0.02)


def dummy(x, y, z=0.0):
    for sx in (-1, 1):
        box(IRON, (x + sx * 0.17, y, z + 0.4), (0.28, 0.3, 0.8))
        box(SKIN, (x + sx * 0.51, y, z + 1.15), (0.24, 0.28, 0.72))
    box(BLUE, (x, y, z + 1.17), (0.72, 0.36, 0.76))
    box(SKIN, (x, y, z + 1.8), (0.46, 0.44, 0.46), bevel=0.13)


def design_a(x):
    glow = mat("aGlow", "73E5FF", 3.5)
    dais(x, STONE_D, STONE, glow)
    c = Vector((x, 0, 5.0))
    n = 14
    for i in range(n):
        a0 = i * math.tau / n + math.pi / 2 - math.pi / n
        a1 = a0 + math.tau / n - 0.035
        key = i % 2 == 0
        arc_block(STONE if key else STONE_D, c, 3.35, 4.25 if key else 4.05, a0, a1, 1.15 if key else 0.9, 0.09)
        am = (a0 + a1) / 2
        if key:
            d = Vector((math.cos(am), 0, math.sin(am)))
            box(glow, c + d * 3.8 + Vector((0, -0.6, 0)), (0.36, 0.08, 0.36), Matrix.Rotation(-am + math.pi / 4, 4, "Y"), 0.02)
    for i in range(28):
        a0 = i * math.tau / 28
        arc_block(GOLD, c + Vector((0, -0.45, 0)), 3.22, 3.42, a0, a0 + math.tau / 28 - 0.02, 0.22, 0.03)
    for sx in (-1, 1):  # clamps holding the ring
        box(STONE_D, (x + sx * 2.9, 0, 1.15), (1.5, 1.8, 1.3), Matrix.Rotation(sx * 0.5, 4, "Y"), 0.12, 0.05)
        box(GOLD, (x + sx * 2.85, -0.95, 1.3), (0.9, 0.14, 0.3), Matrix.Rotation(sx * 0.5, 4, "Y"), 0.03)
    crystal(glow, (x, 0, 9.85), 0.42, 1.3)
    for sx, z, s in ((-1, 6.6, 1.0), (1, 7.4, 0.8), (-1, 3.4, 0.7), (1, 3.9, 0.95)):
        crystal(glow, (x + sx * 4.85, -0.2, z), 0.24 * s, 1.0 * s, Matrix.Rotation(sx * 0.25, 4, "Y"))
    vortex("a", c, 3.28, 3.28, "0B3A66", "1FA8E0", "9FF4FF")
    lamp((x, -2.2, 4.6), "73E5FF", 500, 1.5)


def design_b(x):
    glow = mat("bGlow", "B96BFF", 3.5)
    dais(x, STONE_V, STONE_D, glow)
    c = Vector((x, 0, 5.0))
    jag = [random.uniform(0.82, 1.12) for _ in range(18)]

    def edge(a):
        t = (a % math.tau) / math.tau * 18
        i = int(t)
        return jag[i % 18] + (jag[(i + 1) % 18] - jag[i % 18]) * (t - i)

    vortex("b", c, 2.6, 4.2, "1C0838", "7A2FD0", "E0A8FF", edge)
    for i in range(26):  # shards orbiting the tear
        a = i * math.tau / 26 + random.uniform(-0.08, 0.08)
        k = edge(a) * random.uniform(1.1, 1.28)
        p = c + Vector((math.cos(a) * 2.6 * k, random.uniform(-0.3, 0.3), math.sin(a) * 4.2 * k))
        if p.z < 1.0:
            continue
        crystal(STONE_V if i % 3 else glow, p, random.uniform(0.22, 0.45), random.uniform(0.9, 1.9),
                Matrix.Rotation(math.pi / 2 - a, 4, "Y"))
    for sx in (-1, 1):  # broken horns rising from the dais
        px, pz = x + sx * 4.0, 0.9
        for j in range(5):
            s = 1.0 - j * 0.15
            px -= sx * j * 0.09
            box(STONE_V, (px, 0, pz), (1.2 * s, 1.2 * s, 1.05), Matrix.Rotation(-sx * j * 0.11, 4, "Y"), 0.1, 0.09)
            box(glow, (px, -0.63 * s, pz), (0.12, 0.05, 0.55 * s), Matrix.Rotation(-sx * j * 0.11, 4, "Y"), 0.01)
            pz += 1.02
        crystal(glow, (px - sx * 0.5, 0, pz + 0.5), 0.28, 1.3, Matrix.Rotation(-sx * 0.55, 4, "Y"))
    lamp((x, -2.2, 4.6), "B96BFF", 550, 1.5)


def design_c(x):
    glow = mat("cGlow", "FFD873", 3.0)
    dais(x, STONE, STONE_W, glow)
    spring = 5.3
    for sx in (-1, 1):
        px = x + sx * 3.45
        box(STONE, (px, 0, 0.85), (1.8, 1.8, 0.75), bevel=0.12)
        for j in range(5):
            box(STONE_W, (px, 0, 1.6 + j * 0.76), (1.2, 1.2, 0.73), bevel=0.08, jitter=0.025)
        box(GOLD, (px, 0, spring - 0.02), (1.55, 1.55, 0.3), bevel=0.06)
        box(BLUE, (px, -0.66, 3.5), (0.75, 0.1, 2.5), bevel=0.03)
        box(GOLD, (px, -0.73, 3.8), (0.36, 0.06, 0.36), Matrix.Rotation(math.pi / 4, 4, "Y"), 0.02)
        # outer pinnacles
        ox = x + sx * 4.75
        box(STONE, (ox, 0.2, 2.1), (0.8, 0.8, 3.4), bevel=0.08, jitter=0.03)
        prism(GOLD, (ox, 0.2, 4.25), 0.55, 0.9, 4, 0.0, bevel=0.03)
        crystal(glow, (ox, 0.2, 5.4), 0.22, 0.95)
    c = Vector((x, 0, spring))
    n = 11
    for i in range(n):
        a0 = i * math.pi / n
        a1 = a0 + math.pi / n - 0.025
        arc_block(STONE_W if i % 2 else STONE, c, 2.88, 4.1 if i == n // 2 else 3.95, a0, a1, 1.4 if i == n // 2 else 1.1)
    for i in range(18):
        a0 = i * math.pi / 18
        arc_block(GOLD, c + Vector((0, -0.55, 0)), 2.78, 3.02, a0, a0 + math.pi / 18 - 0.015, 0.2, 0.03)
    for i in range(36):  # halo behind the keystone
        a0 = i * math.tau / 36
        arc_block(GOLD if i % 3 else glow, Vector((x, 0.35, 9.5)), 1.15, 1.35, a0, a0 + math.tau / 36 - 0.04, 0.16, 0.03)
    for i in range(8):
        a = i * math.tau / 8
        d = Vector((math.cos(a), 0, math.sin(a)))
        crystal(GOLD, Vector((x, 0.35, 9.5)) + d * 1.65, 0.1, 0.75, Matrix.Rotation(math.pi / 2 - a, 4, "Y"))
    crystal(glow, (x, -0.2, 9.5), 0.4, 1.2)

    def edge(a):  # arch-shaped surface: round top, straight sides
        s, co = math.sin(a), math.cos(a)
        if s >= 0:
            return 1.0
        return min(1 / max(abs(co), 1e-3), (spring - 0.6) / 2.85 / max(abs(s), 1e-3))

    vortex("c", c, 2.85, 2.85, "5A3208", "E0962A", "FFF0B8", edge)
    lamp((x, -2.2, 4.4), "FFD873", 420, 1.5)


for fn, x in ((design_a, -13.0), (design_b, 0.0), (design_c, 13.0)):
    fn(x)
    dummy(x - 2.6, -5.6)

box(mat("floor", "6E6A78"), (0, 2, -0.3), (46, 22, 0.5), bevel=0.0)
for x, t in ((-13, "A"), (0, "B"), (13, "C")):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = t
    cu.size = 1.5
    cu.align_x = "CENTER"
    cu.materials.append(mat("label", "FFFFFF", 2.0))
    o = bpy.data.objects.new("label", cu)
    o.location = (x, -7.6, 0.02)
    scene.collection.objects.link(o)

world = bpy.data.worlds.get("PC_world") or bpy.data.worlds.new("PC_world")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = lin("2A3048")
bg.inputs["Strength"].default_value = 0.9
scene.world = world
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 2.6
sun.color = (1.0, 0.95, 0.88)
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(48), math.radians(-32), 0)
scene.collection.objects.link(so)
cam = bpy.data.cameras.new("cam")
cam.lens = 55
co = bpy.data.objects.new("cam", cam)
co.location = (0, -62, 17)
co.rotation_euler = (Vector((0, 0, 4.4)) - co.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(co)
scene.camera = co
scene.render.resolution_x, scene.render.resolution_y = 1920, 820
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
scene.view_settings.view_transform = "Standard"
print("built", len(scene.collection.objects))
