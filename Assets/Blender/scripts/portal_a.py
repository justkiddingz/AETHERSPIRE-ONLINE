"""
Aetherspire Online - dimensional portal A "Rune Ring" (user pick 2026-12-07): fully detailed on BOTH faces.
Scene "PortalA". Reuses the helpers of portal_concepts.py. 1 unit = 1 m = 2.85 studs.
"""
import os

_here = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts"
_src = open(os.path.join(_here, "portal_concepts.py"), encoding="utf-8").read()
exec(_src.split("def design_a(x):")[0].replace('NAME = "PortalConcepts"', 'NAME = "PortalA"'), globals())

random.seed(11)
GLOW = mat("aGlow", "73E5FF", 3.5)
GLOW_SOFT = mat("aGlowSoft", "3AA9D8", 1.6)
RY = lambda a: Matrix.Rotation(a, 4, "Y")
C = Vector((0, 0, 5.0))


def ydisc(m, c, r, h, segs=20, bevel=0.03):
    return prism(m, c, r, h, segs, rot=Matrix.Rotation(math.pi / 2, 4, "X"), bevel=bevel)


def rune(c, side, seed):
    """small carved glyph: a spine with 2-3 strokes"""
    rr = random.Random(seed)
    box(GLOW, c, (0.06, 0.05, 0.46), bevel=0.01)
    for k in range(rr.choice((2, 3))):
        z = rr.uniform(-0.17, 0.17)
        sx = rr.choice((-1, 1))
        box(GLOW, c + Vector((sx * 0.09, 0, z)), (0.2, 0.05, 0.055), RY(sx * rr.choice((-0.7, 0.0, 0.7))), 0.01)


def swirl(side):
    """one face of the vortex; side -1 = front, +1 = back"""
    def P(r, a, y):
        return C + Vector((-side * math.cos(a) * r * 3.28, side * y, math.sin(a) * r * 3.28))

    for col, glow, arms, width, y, r_in, turn, off in (("1FA8E0", 2.2, 5, 0.55, 0.07, 0.12, 3.4, 0.0), ("9FF4FF", 4.0, 5, 0.16, 0.11, 0.08, 3.8, 0.35),
                                                       ("9FF4FF", 3.0, 3, 0.07, 0.15, 0.3, 2.6, 1.3)):
        m = mat("sw" + col + str(arms), col, glow)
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
            obj("arm", bm, m)
    ydisc(mat("core", "FFFFFF", 5.0), C + Vector((0, side * 0.19, 0)), 0.36, 0.05, bevel=0)
    for _ in range(46):
        a, r = random.uniform(0, math.tau), random.uniform(0.3, 1.0)
        crystal(mat("mote", "9FF4FF", 5.0), P(r, a, random.uniform(0.2, 1.1)), 0.035, random.uniform(0.1, 0.26), RY(-a))


# ---- dais: two flights of steps, rune channels to both entrances
prism(STONE_D, (0, 0, 0.15), 5.1, 0.3, 24, bevel=0.1)
prism(STONE, (0, 0, 0.42), 4.1, 0.26, 24, bevel=0.08)
for i in range(24):
    a = i * math.tau / 24
    box(GLOW, (math.cos(a) * 4.6, math.sin(a) * 4.6, 0.31), (0.42, 0.12, 0.05), Matrix.Rotation(a + math.pi / 2, 4, "Z"), 0.01)
for i in range(40):
    a = i * math.tau / 40
    box(GOLD, (math.cos(a) * 4.02, math.sin(a) * 4.02, 0.55), (0.6, 0.16, 0.07), Matrix.Rotation(a + math.pi / 2, 4, "Z"), 0.01)
for s in (-1, 1):
    for i in range(3):
        box(STONE_D, (0, s * (4.43 + i * 0.42), 0.42 - i * 0.14), (3.4 + i * 0.4, 0.46, 0.2), bevel=0.05, jitter=0.02)
    for sx in (-1, 1):
        box(GLOW_SOFT, (sx * 0.75, s * 2.5, 0.57), (0.1, 2.3, 0.04), bevel=0.01)
        px, py = sx * 2.25, s * 4.3        # entrance lantern posts
        box(STONE_D, (px, py, 0.55), (0.6, 0.6, 0.5), bevel=0.07)
        box(STONE, (px, py, 1.25), (0.34, 0.34, 0.95), bevel=0.05)
        box(GOLD, (px, py, 1.78), (0.52, 0.52, 0.14), bevel=0.03)
        crystal(GLOW, (px, py, 2.15), 0.17, 0.6)

# ---- ring: alternating keystones with gems / runes on BOTH faces
n = 14
for i in range(n):
    a0 = i * math.tau / n + math.pi / 2 - math.pi / n
    a1 = a0 + math.tau / n - 0.035
    am = (a0 + a1) / 2
    d = Vector((math.cos(am), 0, math.sin(am)))
    key = i % 2 == 0
    depth = 1.15 if key else 0.9
    arc_block(STONE if key else STONE_D, C, 3.35, 4.25 if key else 4.05, a0, a1, depth, 0.09)
    for s in (-1, 1):
        face = s * (depth / 2 + 0.03)
        if key:
            p = C + d * 3.8 + Vector((0, face, 0))
            box(GOLD, p, (0.56, 0.08, 0.56), RY(-am + math.pi / 4), 0.02)
            box(GLOW, p + Vector((0, s * 0.06, 0)), (0.32, 0.08, 0.32), RY(-am + math.pi / 4), 0.02)
        else:
            rune(C + d * 3.7 + Vector((0, face, 0)), s, i)
    if key:  # gold cap on the outer rim, visible from both sides and the edge
        arc_block(GOLD, C, 4.22, 4.4, a0 + 0.07, a1 - 0.07, depth + 0.14, 0.03)
for s in (-1, 1):
    for i in range(28):
        a0 = i * math.tau / 28
        arc_block(GOLD, C + Vector((0, s * 0.45, 0)), 3.22, 3.42, a0, a0 + math.tau / 28 - 0.02, 0.22, 0.03)
    for i in range(42):
        a0 = i * math.tau / 42
        arc_block(GLOW_SOFT, C + Vector((0, s * 0.47, 0)), 3.5, 3.56, a0, a0 + math.tau / 42 - 0.055, 0.06, 0.0)

# ---- clamps holding the ring
for sx in (-1, 1):
    box(STONE_D, (sx * 2.9, 0, 1.15), (1.5, 1.8, 1.3), RY(sx * 0.5), 0.12, 0.05)
    box(STONE, (sx * 3.2, 0, 0.72), (1.75, 2.1, 0.42), bevel=0.08, jitter=0.03)
    for s in (-1, 1):
        p = Vector((sx * 2.85, s * 0.95, 1.3))
        box(GOLD, p, (0.9, 0.14, 0.3), RY(sx * 0.5), 0.03)
        box(GLOW, p + Vector((0, s * 0.08, 0)), (0.22, 0.06, 0.16), RY(sx * 0.5), 0.02)

# ---- floating crystals with gold collars
crystal(GLOW, (0, 0, 9.85), 0.42, 1.3)
arc_block(GOLD, Vector((0, 0, 9.85)), 0.62, 0.74, math.radians(200), math.radians(340), 0.16, 0.03, 8)
for sx, z, k in ((-1, 6.6, 1.0), (1, 7.4, 0.8), (-1, 3.4, 0.7), (1, 3.9, 0.95)):
    crystal(GLOW, (sx * 4.95, 0, z), 0.24 * k, 1.0 * k, RY(sx * 0.25))
    prism(GOLD, (sx * 4.95 - sx * 0.02, 0, z - 0.12 * k), 0.29 * k, 0.09, 6, rot=RY(sx * 0.25), bevel=0.02)

ydisc(mat("deep", "0B3A66", 0.9), C, 3.3, 0.08, 64, 0)
swirl(-1)
swirl(1)
for s in (-1, 1):
    lamp((0, s * 2.2, 4.6), "73E5FF", 500, 1.5)
dummy(-2.9, -5.4)
dummy(2.9, 5.4)

# ---- stage + two cameras
box(mat("floor", "6E6A78"), (0, 0, -0.3), (40, 40, 0.5), bevel=0.0)
world = bpy.data.worlds.get("PC_world")
scene.world = world
for s, rz in ((-1, 0), (1, 180)):
    sun = bpy.data.lights.new("sunA", "SUN")
    sun.energy = 1.8
    so = bpy.data.objects.new("sunA", sun)
    so.rotation_euler = (math.radians(48), math.radians(-32), math.radians(rz))
    scene.collection.objects.link(so)
cams = {}
for name, pos in (("front", (-11, -23, 9.5)), ("back", (11, 23, 9.5))):
    cam = bpy.data.cameras.new(name)
    cam.lens = 52
    co = bpy.data.objects.new("cam_" + name, cam)
    co.location = pos
    co.rotation_euler = (Vector((0, 0, 4.7)) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    cams[name] = co
scene.render.resolution_x, scene.render.resolution_y = 1000, 1000
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
scene.view_settings.view_transform = "Standard"

out = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Portal"
for name, co in cams.items():
    scene.camera = co
    scene.render.filepath = os.path.join(out, "portal_A_" + name + ".png")
    bpy.ops.render.render(write_still=True, scene=scene.name)
scene.camera = cams["front"]
print("PortalA built", len(scene.collection.objects))
