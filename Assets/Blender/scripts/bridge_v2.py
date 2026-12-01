"""
Aetherspire Online - floor-to-floor bridge v2 (used on every floor link). Chunky kit + palette from inn_v2.py.
Same footprint as the old graybox bridge: 41 studs long (14.4 m, along local Y), 14 studs wide walkway (4.9 m).
Origin = centre of the deck TOP surface (place it on top of the old bridge part, which stays as the walk collider).
  - stone gate pillars at both ends with hanging lanterns + blue banners
  - staggered plank deck on two heavy stringers, rails with posts + rope swags
  - timber arch truss and diagonal braces underneath (it spans the void between floors)
Run inside Blender -> collection "BridgeV2" (+ "BridgeV2_Preview").
"""
import bpy, math, random
from mathutils import Vector, Matrix

DH_KIT_ONLY = True
exec(open(r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\scripts\inn_v2.py", encoding="utf-8").read(), globals())
PAL.update({"clothCream": hexc("F4ECD8")})
random.seed(9)
L, W = 14.4, 4.9          # deck length (Y) and width (X), metres
DECK_T = 0.22


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def seg3(k, col, p0, p1, t):
    p0, p1 = Vector(p0), Vector(p1)
    z = (p1 - p0).normalized()
    x = z.cross(Vector((0, 0, 1)))
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    k.box(col, (p0 + p1) / 2, (t, t, (p1 - p0).length), basisM(x, y, z))


def pillar(k, x, y, h=2.4):
    z = -0.6
    k.box("stoneDark", (x, y, z + 0.2), (1.05, 1.05, 0.4), bevel=0.05, jitter=0.03)
    z += 0.4
    i = 0
    while z < h - 0.3:
        bh = 0.55
        s = 0.82 - i * 0.03 + random.uniform(-0.03, 0.03)
        k.box("stone" if i % 2 == 0 else "stoneDark", (x, y, z + bh / 2), (s, s, bh - 0.03), rz(random.uniform(-5, 5)), bevel=0.05, jitter=0.03)
        z += bh
        i += 1
    k.box("stoneDark", (x, y, z + 0.1), (0.98, 0.98, 0.2), bevel=0.04)
    k.pyramid("roofRed", (x, y, z + 0.2), 0.55, 0.45)
    k.gem("gold", (x, y, z + 0.72), (0.08, 0.08, 0.1), segs=6, rings=4)
    return z


def hanging_lantern(k, x, y, z, out):
    """iron arm off the pillar toward `out` (unit Vector), lantern hanging from it"""
    o = Vector(out)
    k.box("iron", Vector((x, y, z)) + o * 0.45, (0.06, 0.06, 0.06))
    seg3(k, "iron", (x, y, z), Vector((x, y, z)) + o * 0.7, 0.07)
    c = Vector((x, y, z - 0.35)) + o * 0.7
    k.box("iron", c + Vector((0, 0, 0.2)), (0.3, 0.3, 0.06))
    k.box("iron", c - Vector((0, 0, 0.18)), (0.26, 0.26, 0.05))
    k.box("lampglow", c, (0.2, 0.2, 0.28))
    k.pyramid("iron", c + Vector((0, 0, 0.22)), 0.18, 0.16)
    seg3(k, "iron", Vector((x, y, z)) + o * 0.7, c + Vector((0, 0, 0.3)), 0.03)


def banner(k, x, y, z, face_y):
    k.box("iron", (x, y + face_y * 0.46, z + 0.02), (0.75, 0.06, 0.06))
    pts = [(-0.3, 0), (-0.3, -1.1), (0, -0.85), (0.3, -1.1), (0.3, 0)]
    k.prism("accentBlue", pts, 0.05, basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (x, y + face_y * 0.47, z)))
    k.box("gold", (x, y + face_y * 0.5, z - 0.05), (0.62, 0.04, 0.08))
    k.box("gold", (x, y + face_y * 0.5, z - 0.5), (0.18, 0.04, 0.18), Matrix.Rotation(math.pi / 4, 4, "Y"))
    k.box("aether", (x, y + face_y * 0.52, z - 0.5), (0.09, 0.04, 0.09), Matrix.Rotation(math.pi / 4, 4, "Y"))


def build_bridge():
    k = Kit("Bridge")
    # stringers (heavy side beams) + deck planks across
    for s in (-1, 1):
        k.box("wood", (s * (W / 2 - 0.15), 0, -DECK_T - 0.2), (0.34, L + 0.2, 0.45), bevel=0.04)
    n = int(L / 0.5)
    for i in range(n):
        y = -L / 2 + (i + 0.5) * L / n
        k.box("woodLight" if i % 3 else "wood", (random.uniform(-0.06, 0.06), y, -DECK_T / 2 + random.uniform(-0.02, 0.02)),
              (W - 0.1 + random.uniform(-0.2, 0.1), L / n - 0.05, DECK_T), rz(random.uniform(-1.5, 1.5)), bevel=0.02)
        if i % 4 == 0:
            for s in (-1, 1):
                k.box("iron", (s * (W / 2 - 0.35), y, 0.005), (0.08, 0.08, 0.02))   # nail heads
    # rails: posts + top / mid rail + rope swags
    posts = 8
    for s in (-1, 1):
        x = s * (W / 2 - 0.12)
        for i in range(posts + 1):
            y = -L / 2 + 1.0 + i * (L - 2.0) / posts
            k.box("wood", (x, y, 0.55), (0.18, 0.18, 1.1), bevel=0.02)
            k.gem("woodLight", (x, y, 1.15), (0.11, 0.11, 0.08), segs=6, rings=3)
            if i < posts:
                y2 = y + (L - 2.0) / posts
                mid = (y + y2) / 2
                for j in range(3):  # rope swag (3 segments)
                    t0, t1 = j / 3, (j + 1) / 3
                    sag = lambda t: 0.82 - 0.22 * math.sin(t * math.pi)
                    seg3(k, "clothCream", (x, y + (y2 - y) * t0, sag(t0)), (x, y + (y2 - y) * t1, sag(t1)), 0.05)
        k.box("woodLight", (x, 0, 1.08), (0.14, L - 1.8, 0.12), bevel=0.02)
        k.box("wood", (x, 0, 0.42), (0.1, L - 1.8, 0.09))
    # underneath: timber arch truss + braces + cross beams
    for s in (-1, 1):
        x = s * (W / 2 - 0.25)
        m = 10
        pts = [Vector((x, -L / 2 + 0.3 + (L - 0.6) * t / m, -0.5 - 1.6 * math.sin(math.pi * t / m))) for t in range(m + 1)]
        for i in range(m):
            seg3(k, "wood", pts[i], pts[i + 1], 0.3)
        for i in range(1, m, 2):
            seg3(k, "woodLight", pts[i], Vector((x, pts[i].y, -DECK_T - 0.3)), 0.16)
    for i in range(5):
        y = -L / 2 + 1.5 + i * (L - 3.0) / 4
        k.box("wood", (0, y, -DECK_T - 0.42), (W - 0.2, 0.22, 0.2), bevel=0.02)
    for sy in (-1, 1):
        seg3(k, "wood", (-W / 2 + 0.4, sy * 2.0, -DECK_T - 0.45), (W / 2 - 0.4, sy * 4.5, -DECK_T - 0.45), 0.14)
    # end gates: stone pillars with lanterns + banners, stone sill
    for sy in (-1, 1):
        y = sy * (L / 2 - 0.35)
        k.box("stone", (0, sy * (L / 2 + 0.05), -0.12), (W + 0.6, 0.7, 0.3), bevel=0.05, jitter=0.03)
        for sx in (-1, 1):
            x = sx * (W / 2 + 0.25)
            top = pillar(k, x, y)
            hanging_lantern(k, x, y, top - 0.3, (0, sy, 0))   # arm points outward along the path
            banner(k, x, y, top - 0.35, -sy)
    return k


coll = reset_collection("BridgeV2")
objs = build_bridge().finish()
preview_ground("BridgeV2_Preview", size=24, center=(0, 0))
for o in bpy.data.collections["BridgeV2_Preview"].objects:
    if o.type == "MESH":
        o.location.z = -2.6   # ground well below (bridges span a gap)
report("BRIDGE_V2", objs)
