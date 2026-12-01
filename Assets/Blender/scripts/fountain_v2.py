"""
Aetherspire Online - Dawnhollow plaza fountain v2 (village landmark). Three stone tiers with waterfalls and a heroic
marble warrior statue on top: sword raised to the sky (glowing aether blade), kite shield on the left arm, red cape.
A small aether crystal hovers above the sword tip (spins in game: "Fountain_aetherTop").
Chunky kit + palette from inn_v2.py. Origin = ground centre, statue faces local -Y (toward the spawn / south).
Run inside Blender -> collection "FountainV2" (+ "FountainV2_Preview"). Writes FountainV2/fountain_v2_meta.json.
"""
import bpy, math, random, json, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
# FOUNTAIN_NO_FIGURE = True before exec(): plinth only; the figure is the separate knight statue (knight_statues.py K2)

DH_KIT_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), globals())

random.seed(5)
PAL.update({"marble": hexc("E8E2D6"), "marbleShade": hexc("C2B9AA"), "water": hexc("5BB8F0"),
            "clothRed": hexc("D9463E"), "aetherTop": hexc("73E5FF"), "aetherBlade": hexc("8BEBFF")})
GLOW.update({"aetherTop", "aetherBlade"})
COLL, PREVIEW = "FountainV2", "FountainV2_Preview"
KNIGHT_SCALE = 1.4  # the knight statue (metres) is scaled 1.4x on the plinth


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def block_ring(k, r, z0, h, thick, n, col="stone", cap="stoneDark"):
    for i in range(n):
        a = (i + 0.5) * 2 * math.pi / n
        L = 2 * (r + thick / 2) * math.sin(math.pi / n) * 0.98
        k.box(col, (math.cos(a) * r, math.sin(a) * r, z0 + h / 2), (thick, L, h + random.uniform(0, 0.04)), rz(math.degrees(a)), bevel=0.05, jitter=0.02)
        if cap:
            k.box(cap, (math.cos(a) * r, math.sin(a) * r, z0 + h + 0.06), (thick + 0.12, L + 0.03, 0.12), rz(math.degrees(a)), bevel=0.03)


def bowl(k, r, z, depth, col="stone"):
    """Stone bowl: tapered underside + block rim + water surface."""
    k.cyl(col, (0, 0, z - depth), r * 0.45, depth, segs=12, r_top=r)
    block_ring(k, r - 0.12, z, 0.3, 0.26, 14, col="stone", cap="stoneDark")
    k.cyl("water", (0, 0, z), r - 0.2, 0.22, segs=12)


def waterfalls(k, r, z_top, z_bot, n, w, rot=0.0):
    for i in range(n):
        a = i * 2 * math.pi / n + rot
        h = z_top - z_bot
        k.box("water", (math.cos(a) * (r + 0.06), math.sin(a) * (r + 0.06), z_bot + h / 2), (0.07, w, h), rz(math.degrees(a)))
        k.box("water", (math.cos(a) * (r + 0.15), math.sin(a) * (r + 0.15), z_bot + 0.05), (0.3, w + 0.2, 0.1), rz(math.degrees(a)))


def limb(k, col, p0, p1, t0, t1=None):
    """Chunky tapered limb between two points (box with a square section)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    z = d.normalized()
    x = z.cross(Vector((0, 1, 0)))
    if x.length < 1e-4:
        x = z.cross(Vector((1, 0, 0)))
    x.normalize()
    y = z.cross(x)
    t1 = t0 if t1 is None else t1
    t = bmesh.new()
    rings = []
    for zz, tt in ((0, t0), (L, t1)):
        rings.append([t.verts.new((sx * tt / 2, sy * tt / 2, zz)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    a, b = rings
    for i in range(4):
        t.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    t.faces.new(list(reversed(a)))
    t.faces.new(b)
    k.merge(col, t, basisM(x, y, z, p0))


def statue(k, z0):
    M, MS = "marble", "marbleShade"
    # plinth
    k.cyl("stoneDark", (0, 0, z0 - 0.55), 0.72, 0.55, segs=8, r_top=0.6)
    k.ring("gold", (0, 0, z0 - 0.32), 0.66, 0.6, 0.09, segs=8)
    k.cyl("stone", (0, 0, z0 - 0.05), 0.7, 0.08, segs=8)
    if globals().get("FOUNTAIN_NO_FIGURE"):
        return None
    # boots + legs (left foot forward)
    for s, fy in ((-1, -0.14), (1, 0.06)):
        x = s * 0.19
        k.box(MS, (x, fy - 0.04, z0 + 0.13), (0.26, 0.42, 0.26), bevel=0.04)
        limb(k, M, (x, fy, z0 + 0.22), (x * 0.9, 0.0, z0 + 0.98), 0.25, 0.3)
    # armoured skirt, belt, torso
    k.cyl(MS, (0, 0, z0 + 0.88), 0.36, 0.36, segs=8, r_top=0.42)
    k.cyl("gold", (0, 0, z0 + 1.22), 0.4, 0.1, segs=8)
    k.box(M, (0, 0, z0 + 1.6), (0.74, 0.44, 0.72), bevel=0.06)
    k.box(MS, (0, -0.2, z0 + 1.62), (0.52, 0.12, 0.52), bevel=0.05)
    k.box("gold", (0, -0.27, z0 + 1.66), (0.18, 0.05, 0.18), Matrix.Rotation(math.pi / 4, 4, "Y"))
    # pauldrons + neck + helmeted head with crest
    for s in (-1, 1):
        k.gem(MS, (s * 0.46, 0, z0 + 1.95), (0.27, 0.27, 0.2), segs=8, rings=4)
    k.box(M, (0, 0, z0 + 2.04), (0.18, 0.18, 0.16))
    k.box(M, (0, -0.02, z0 + 2.27), (0.32, 0.34, 0.36), bevel=0.05)
    k.box(MS, (0, 0.02, z0 + 2.4), (0.38, 0.4, 0.2), bevel=0.05)
    k.box(MS, (0, -0.2, z0 + 2.27), (0.3, 0.05, 0.08))
    k.box("gold", (0, 0.06, z0 + 2.58), (0.07, 0.48, 0.2), bevel=0.02)
    for i in range(3):
        k.box("clothRed", (0, 0.24 + i * 0.09, z0 + 2.5 - i * 0.1), (0.06, 0.12, 0.14))
    # right arm raised with the sword
    sh_r = Vector((0.5, 0, z0 + 1.92))
    el_r = Vector((0.62, -0.05, z0 + 2.38))
    hd_r = Vector((0.6, -0.08, z0 + 2.88))
    limb(k, M, sh_r, el_r, 0.22, 0.19)
    limb(k, M, el_r, hd_r, 0.19, 0.17)
    k.box(MS, hd_r, (0.2, 0.2, 0.18), bevel=0.03)
    # sword: pommel, grip, guard, glowing aether blade, tip
    k.gem("gold", hd_r - Vector((0, 0, 0.2)), (0.07, 0.07, 0.07), segs=6, rings=4)
    k.box("wood", hd_r + Vector((0, 0, 0.05)), (0.06, 0.06, 0.32))
    k.box("gold", hd_r + Vector((0, 0, 0.22)), (0.5, 0.1, 0.09), bevel=0.02)
    k.gem("gold", hd_r + Vector((0, 0, 0.22)), (0.07, 0.07, 0.07), segs=6, rings=4)
    blade_c = hd_r + Vector((0, 0, 1.05))
    k.box("aetherBlade", blade_c, (0.15, 0.05, 1.55))
    k.pyramid("aetherBlade", hd_r + Vector((0, 0, 1.82)), 0.075, 0.28, 0.025)
    # left arm forward with the kite shield
    sh_l = Vector((-0.5, 0, z0 + 1.92))
    el_l = Vector((-0.66, -0.25, z0 + 1.55))
    hd_l = Vector((-0.56, -0.5, z0 + 1.5))
    limb(k, M, sh_l, el_l, 0.22, 0.19)
    limb(k, M, el_l, hd_l, 0.19, 0.17)
    sc = Vector((-0.6, -0.62, z0 + 1.45))
    kite = [(-0.4, 0.42), (0.4, 0.42), (0.36, -0.1), (0, -0.62), (-0.36, -0.1)]
    big = [(x * 1.13, y * 1.1) for x, y in kite]
    B = basisM(Vector((1, 0, 0)), UP, Vector((0, -1, 0)), sc)
    k.prism("gold", big, 0.1, B)
    k.prism("accentBlue", kite, 0.14, B)
    k.box("gold", sc + Vector((0, -0.08, 0.02)), (0.07, 0.03, 0.75))
    k.box("gold", sc + Vector((0, -0.08, 0.15)), (0.6, 0.03, 0.07))
    k.box("aetherBlade", sc + Vector((0, -0.1, 0.15)), (0.16, 0.03, 0.16), Matrix.Rotation(math.pi / 4, 4, "Y"))
    # cape flowing behind
    cape = [(-0.42, 0), (0.42, 0), (0.55, -1.75), (0.15, -1.62), (-0.2, -1.78), (-0.55, -1.65)]
    Bc = basisM(Vector((1, 0, 0)), UP, Vector((0, 1, 0)), (0, 0.27, z0 + 1.98)) @ Matrix.Rotation(math.radians(-12), 4, "X")
    k.prism("clothRed", cape, 0.07, Bc)
    return hd_r + Vector((0, 0, 2.7))   # where the hovering crystal goes


def build_fountain():
    k = Kit("Fountain")
    k.colliders, k.anchors = [], {}
    # base platform + steps
    k.cyl("stone", (0, 0, 0), 4.05, 0.14, segs=16)
    block_ring(k, 3.92, 0.0, 0.16, 0.36, 24, col="stoneDark", cap=None)
    # tier 1: big lower pool
    k.cyl("stoneDark", (0, 0, 0.14), 3.4, 0.12, segs=16)
    block_ring(k, 3.5, 0.14, 0.62, 0.46, 20)
    k.cyl("water", (0, 0, 0.26), 3.3, 0.38, segs=16)
    # central column with gold band and lion-ish spout blocks
    k.cyl("stone", (0, 0, 0.5), 0.95, 1.0, segs=8, r_top=0.78)
    k.ring("gold", (0, 0, 1.08), 0.92, 0.84, 0.1, segs=8)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        k.box("stoneDark", (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.9), (0.3, 0.34, 0.3), rz(math.degrees(a)), bevel=0.04)
        k.box("water", (math.cos(a) * 1.25, math.sin(a) * 1.25, 0.72), (0.7, 0.16, 0.08), rz(math.degrees(a)) @ Matrix.Rotation(math.radians(-20), 4, "Y"))
    # tier 2: middle bowl + 8 waterfalls into the pool
    bowl(k, 2.15, 1.85, 0.5)
    waterfalls(k, 2.15, 2.05, 0.6, 8, 0.78, rot=math.pi / 8)
    # column 2
    k.cyl("stoneDark", (0, 0, 2.0), 0.55, 0.95, segs=8, r_top=0.45)
    k.ring("gold", (0, 0, 2.55), 0.52, 0.46, 0.08, segs=8)
    # tier 3: top bowl + 4 waterfalls into tier 2
    bowl(k, 1.15, 3.2, 0.35)
    waterfalls(k, 1.15, 3.4, 1.95, 6, 0.55)
    # statue on its plinth
    crystal = statue(k, 3.95)
    if crystal is None:  # knight statue v3: its crystal floats above the head
        crystal = Vector((0, 0.1, 3.95 + 2.45 * KNIGHT_SCALE))
    else:
        k.gem("aetherTop", crystal, (0.2, 0.2, 0.36), segs=6, rings=4)
    # the statue faces -Y, so its own right hand is +X: mirror everything in X (the fountain itself is symmetric)
    for bm in k.acc.values():
        bmesh.ops.scale(bm, vec=Vector((-1, 1, 1)), verts=bm.verts)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    crystal = Vector((-crystal.x, crystal.y, crystal.z))
    k.anchors["Fountain_Crystal"] = list(crystal)
    k.anchors["Fountain_Spray"] = [0, 0, 3.45]
    k.anchors["Fountain_Splash"] = [0, 0, 0.6]
    k.colliders.append(([0, 0, 0.45], [7.3, 7.3, 0.9]))      # lower pool rim (cylinder)
    k.colliders.append(([0, 0, 2.4], [2.0, 2.0, 4.8]))       # central column (cylinder)
    return k


coll = reset_collection(COLL)
k = build_fountain()
objs = k.finish()
out = os.path.join(REPO, "Assets", "Blender", "FountainV2")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "fountain_v2_meta.json"), "w") as f:
    json.dump({"colliders": k.colliders, "anchors": {a: [round(v, 3) for v in p] for a, p in k.anchors.items()}}, f, indent=1)
preview_ground(PREVIEW, size=16, center=(0, 0))
report("FOUNTAIN_V2", objs)
