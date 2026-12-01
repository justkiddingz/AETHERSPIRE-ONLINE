"""
Aetherspire Online - Floor 1 (Verdant Glade) environment kit. Chunky stylized low-poly, same kit/palette as inn_v2.py.
Every prop is its own child collection of "F1Kit" (objects "<Prop>_<colour>", origin = ground centre at world 0),
so the layout script can drop collection instances and the exporter can ship one GLB for Roblox.

Zones / props:
  Meadow   : TreeMeadowA/B/C, TreeBlossom, BushA/B, FlowersPink/Yellow/Mixed, GrassClump, RockS/M/L, LogFallen, Stump,
             Signpost, FenceRail, StoneBridge
  Mosswood : TreeOakA/B, TreePineA/B, MossRockA/B/C, Fern, MossLog
  Hollow   : ShroomGiantA/B/C, ShroomCluster, TwistedTree, SporeRock, SporePod
  Ruins    : RuinPillar, RuinPillarBroken, RuinArch, RuinWall, RootArch, CrystalCluster, StatueHead, RuinStairs
  Edges    : CliffA/B
Glow colour keys (Neon in Roblox): sporeGlow, aether, lampglow.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

DH_KIT_ONLY = True
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), globals())

PAL.update({
    "leafLight": hexc("8CC152"), "leaf": hexc("5E9E45"), "leafDark": hexc("3F7A3A"), "pine": hexc("2F6E4F"), "pineDark": hexc("24563F"),
    "blossom": hexc("F2A7C3"), "blossomDark": hexc("D9799F"), "bark": hexc("6B4A33"), "barkDark": hexc("4A3426"), "moss": hexc("6FA34A"),
    "capRed": hexc("D9573E"), "capTeal": hexc("3FA7B5"), "capPurple": hexc("8A5BC2"), "stem": hexc("EDE2CC"), "gill": hexc("B9A98F"),
    "sporeGlow": hexc("8BFFE0"), "twisted": hexc("6E6A7C"), "sporeLeaf": hexc("7A6BA8"), "flowerWhite": hexc("F7F3EA"),
    "flowerBlue": hexc("7FA8F0"), "clothCream": hexc("F4ECD8"),
})
GLOW.update({"sporeGlow"})
ROOT = "F1Kit"
rng = random.Random(1234)


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def blob(k, col, c, r, segs=7, rings=5, j=0.12, flat_bottom=None):
    """Faceted, slightly irregular blob (canopies, rocks, bushes)."""
    t = bmesh.new()
    bmesh.ops.create_uvsphere(t, u_segments=segs, v_segments=rings, radius=1.0)
    for v in t.verts:
        n = v.co.copy()
        v.co = Vector((n.x * r[0], n.y * r[1], n.z * r[2])) * (1 + rng.uniform(-j, j))
        if flat_bottom is not None and v.co.z < -flat_bottom * r[2]:
            v.co.z = -flat_bottom * r[2]
    k.merge(col, t, Matrix.Translation(Vector(c)))


def seg(k, col, p0, p1, t0, t1=None, sides=6):
    """Tapered limb between two points (branches, roots, stems)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    z = d.normalized()
    x = z.cross(Vector((0, 0, 1)))
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    t1 = t0 if t1 is None else t1
    b = bmesh.new()
    rings = []
    for zz, rr in ((0, t0), (d.length, t1)):
        rings.append([b.verts.new((rr * math.cos(i * 2 * math.pi / sides), rr * math.sin(i * 2 * math.pi / sides), zz)) for i in range(sides)])
    a, c = rings
    for i in range(sides):
        b.faces.new((a[i], a[(i + 1) % sides], c[(i + 1) % sides], c[i]))
    b.faces.new(list(reversed(a)))
    b.faces.new(c)
    k.merge(col, b, basisM(x, y, z, p0))


def trunk(k, h, r0, r1, col="bark", roots=4, lean=(0, 0)):
    top = Vector((lean[0], lean[1], h))
    seg(k, col, (0, 0, -0.1), top, r0, r1, sides=7)
    for i in range(roots):
        a = i * 2 * math.pi / roots + rng.uniform(-0.3, 0.3)
        seg(k, col, (0, 0, 0.35), (math.cos(a) * r0 * 2.2, math.sin(a) * r0 * 2.2, -0.05), r0 * 0.45, r0 * 0.2, sides=5)
    return top


def canopy(k, c, r, cols=("leaf", "leafDark"), n=4, squash=0.8):
    c = Vector(c)
    blob(k, cols[0], c, (r, r, r * squash))
    for i in range(n):
        a = i * 2 * math.pi / n + rng.uniform(-0.4, 0.4)
        off = Vector((math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, rng.uniform(-0.25, 0.2) * r))
        s = r * rng.uniform(0.5, 0.68)
        blob(k, cols[(i + 1) % len(cols)], c + off, (s, s, s * squash))
    blob(k, cols[0], c + Vector((0, 0, r * 0.55)), (r * 0.55, r * 0.55, r * 0.45))


def flowers(k, n, rad, cols):
    for i in range(n):
        a, d = rng.uniform(0, 2 * math.pi), rad * math.sqrt(rng.random())
        x, y = math.cos(a) * d, math.sin(a) * d
        h = rng.uniform(0.25, 0.45)
        k.box("leaf", (x, y, h / 2), (0.04, 0.04, h))
        k.gem(cols[i % len(cols)], (x, y, h + 0.04), (0.09, 0.09, 0.06), segs=5, rings=3)
    for i in range(max(2, n // 4)):
        a, d = rng.uniform(0, 2 * math.pi), rad * 0.7 * math.sqrt(rng.random())
        blob(k, "leaf", (math.cos(a) * d, math.sin(a) * d, 0.08), (0.22, 0.22, 0.14), segs=6, rings=3)


def grass_blades(k, n, rad, cols=("leafLight", "leaf")):
    for i in range(n):
        a, d = rng.uniform(0, 2 * math.pi), rad * math.sqrt(rng.random())
        h = rng.uniform(0.35, 0.7)
        t = bmesh.new()
        w = 0.07
        v = [t.verts.new((-w, 0, 0)), t.verts.new((w, 0, 0)), t.verts.new((0, 0.02, h))]
        t.faces.new(v)
        M = Matrix.Translation(Vector((math.cos(a) * d, math.sin(a) * d, 0))) @ rz(rng.uniform(0, 360)) @ Matrix.Rotation(math.radians(rng.uniform(-18, 18)), 4, "X")
        k.merge(cols[i % 2], t, M)


def rock(k, r, cols=("stone", "stoneDark"), pieces=2):
    blob(k, cols[0], (0, 0, r * 0.45), (r, r * 0.85, r * 0.75), segs=6, rings=4, j=0.18, flat_bottom=0.55)
    for i in range(pieces):
        a = rng.uniform(0, 2 * math.pi)
        s = r * rng.uniform(0.3, 0.45)
        blob(k, cols[1], (math.cos(a) * r * 0.95, math.sin(a) * r * 0.95, s * 0.35), (s, s * 0.9, s * 0.7), segs=5, rings=4, j=0.2, flat_bottom=0.5)


def log(k, L, r, col="bark", moss=False, yaw=0):
    M = rz(yaw)
    seg(k, col, M @ Vector((-L / 2, 0, r)), M @ Vector((L / 2, 0, r)), r, r * 0.92, sides=7)
    for s in (-1, 1):
        k.box("woodLight", M @ Vector((s * (L / 2 + 0.01), 0, r)), (0.05, r * 1.5, r * 1.5), M)
    seg(k, col, M @ Vector((L * 0.15, 0, r * 1.6)), M @ Vector((L * 0.25, 0.1, r * 2.6)), r * 0.25, r * 0.12, sides=5)
    if moss:
        for i in range(4):
            x = rng.uniform(-L / 2.5, L / 2.5)
            blob(k, "moss", M @ Vector((x, 0, r * 1.85)), (rng.uniform(0.25, 0.45), r * 0.7, 0.12), segs=6, rings=3)


def mushroom(k, h, r, cap, bend=0.0, glow=True, spots=5):
    mid = Vector((bend * 0.5, 0, h * 0.5))
    top = Vector((bend, 0, h))
    seg(k, "stem", (0, 0, 0), mid, r * 0.28, r * 0.24, sides=7)
    seg(k, "stem", mid, top, r * 0.24, r * 0.2, sides=7)
    k.cyl("gill", top + Vector((0, 0, -0.05)), r * 0.92, 0.12, segs=9, r_top=r * 0.98)
    blob(k, cap, top + Vector((0, 0, r * 0.18)), (r, r, r * 0.48), segs=9, rings=5, j=0.05, flat_bottom=0.25)
    if glow:
        for i in range(spots):
            a = i * 2 * math.pi / spots + rng.uniform(-0.3, 0.3)
            d = r * rng.uniform(0.35, 0.7)
            k.gem("sporeGlow", top + Vector((math.cos(a) * d, math.sin(a) * d, r * 0.5 - d * 0.25)), (r * 0.11, r * 0.11, r * 0.06), segs=5, rings=3)


# ---------------- prop builders (local origin = ground centre) ----------------
def P_tree_meadow(k, v):
    hh, rr = [(1.8, 1.45), (2.3, 1.75), (1.5, 1.25)][v]
    top = trunk(k, hh, 0.2, 0.15, lean=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15)))
    canopy(k, top + Vector((0, 0, rr * 0.6)), rr, cols=("leafLight", "leaf") if v != 1 else ("leaf", "leafLight"))


def P_tree_blossom(k):
    top = trunk(k, 1.9, 0.2, 0.14, lean=(0.2, 0))
    seg(k, "bark", top, top + Vector((0.6, 0.3, 0.5)), 0.12, 0.07)
    canopy(k, top + Vector((0.2, 0.1, 0.95)), 1.45, cols=("blossom", "blossomDark"))


def P_bush(k, v):
    r = 0.75 if v == 0 else 1.0
    blob(k, "leaf", (0, 0, r * 0.55), (r, r * 0.9, r * 0.7), flat_bottom=0.6)
    blob(k, "leafLight", (r * 0.5, r * 0.2, r * 0.5), (r * 0.6, r * 0.55, r * 0.5), flat_bottom=0.6)
    if v == 1:
        blob(k, "leafDark", (-r * 0.5, -r * 0.1, r * 0.45), (r * 0.55, r * 0.5, r * 0.45), flat_bottom=0.6)
    for i in range(5 if v else 3):
        a = rng.uniform(0, 2 * math.pi)
        k.gem("flowerPink" if i % 2 else "flowerWhite", (math.cos(a) * r * 0.7, math.sin(a) * r * 0.6, r * 0.9), (0.08, 0.08, 0.06), segs=5, rings=3)


def P_flowers(k, cols):
    flowers(k, 16, 1.1, cols)


def P_grass(k):
    grass_blades(k, 14, 0.55)


def P_rock(k, r):
    rock(k, r, pieces=1 if r < 0.6 else 2)


def P_log(k):
    log(k, 2.6, 0.32)


def P_stump(k):
    seg(k, "bark", (0, 0, -0.05), (0, 0, 0.55), 0.38, 0.34, sides=8)
    k.cyl("woodLight", (0, 0, 0.55), 0.33, 0.04, segs=8)
    k.ring("bark", (0, 0, 0.56), 0.22, 0.18, 0.02, segs=8)
    for i in range(4):
        a = i * math.pi / 2 + 0.3
        seg(k, "bark", (0, 0, 0.2), (math.cos(a) * 0.65, math.sin(a) * 0.65, -0.05), 0.15, 0.06, sides=5)
    mushroom(k, 0.22, 0.12, "capRed", glow=False)


def P_signpost(k):
    k.box("wood", (0, 0, 1.0), (0.16, 0.16, 2.0), bevel=0.02)
    k.gem("woodLight", (0, 0, 2.05), (0.11, 0.11, 0.1), segs=6, rings=3)
    for z, yaw, col in ((1.65, 20, "woodLight"), (1.25, -150, "woodLight")):
        M = rz(yaw)
        k.box(col, M @ Vector((0.55, 0, z)), (1.0, 0.07, 0.26), M, bevel=0.02)
        k.prism(col, [(0, 0.13), (0.25, 0), (0, -0.13)], 0.07, M @ basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (1.05, 0, z)))
    k.box("stone", (0, 0, 0.12), (0.45, 0.45, 0.24), bevel=0.04, jitter=0.02)


def P_fence(k):
    for x in (-1.5, 0, 1.5):
        k.box("wood", (x, 0, 0.55), (0.14, 0.14, 1.1), bevel=0.02)
    for z in (0.45, 0.85):
        k.box("woodLight", (0, 0, z), (3.2, 0.08, 0.13), rz(rng.uniform(-2, 2)), bevel=0.01)


def P_stone_bridge(k):
    L, W = 5.0, 2.4
    n = 9
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        for s in (-1, 1):
            x0, z0 = -math.cos(a0) * L / 2, math.sin(a0) * 0.9
            x1, z1 = -math.cos(a1) * L / 2, math.sin(a1) * 0.9
            k.box("stone" if (i + (s > 0)) % 2 else "stoneDark", ((x0 + x1) / 2, s * W / 2, (z0 + z1) / 2 + 0.15),
                  (math.hypot(x1 - x0, z1 - z0) + 0.05, 0.4, 0.5), Matrix.Rotation(-math.atan2(z1 - z0, x1 - x0), 4, "Y"), bevel=0.04)
        dx0, dz0 = -math.cos(a0) * L / 2, math.sin(a0) * 0.9
        dx1, dz1 = -math.cos(a1) * L / 2, math.sin(a1) * 0.9
        k.box("stone", ((dx0 + dx1) / 2, 0, (dz0 + dz1) / 2 + 0.05), (math.hypot(dx1 - dx0, dz1 - dz0) + 0.1, W - 0.2, 0.18),
              Matrix.Rotation(-math.atan2(dz1 - dz0, dx1 - dx0), 4, "Y"))   # deck
    for s in (-1, 1):
        k.box("stoneDark", (s * (L / 2 + 0.3), 0, 0.2), (0.8, W + 0.4, 0.4), bevel=0.05, jitter=0.03)


def P_tree_oak(k, v):
    h = 3.0 if v == 0 else 3.6
    top = trunk(k, h, 0.5, 0.36, roots=5)
    for i in range(3):
        a = i * 2.1 + v
        e = top + Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.7))
        seg(k, "bark", top - Vector((0, 0, 0.5)), e, 0.22, 0.12)
        canopy(k, e + Vector((0, 0, 0.6)), 1.5 + 0.2 * v, cols=("leafDark", "leaf"), n=3)
    canopy(k, top + Vector((0, 0, 1.4)), 2.0 + 0.2 * v, cols=("leaf", "leafDark"), n=4)
    for i in range(3):
        a = rng.uniform(0, 2 * math.pi)
        blob(k, "moss", (math.cos(a) * 0.48, math.sin(a) * 0.48, rng.uniform(0.3, 1.2)), (0.25, 0.2, 0.3), segs=6, rings=3)


def P_tree_pine(k, v):
    h = 1.0
    seg(k, "barkDark", (0, 0, -0.1), (0, 0, h + 0.5), 0.2, 0.15, sides=6)
    tiers = 4 if v == 0 else 5
    z = h
    for i in range(tiers):
        r = (1.6 if v == 0 else 1.9) * (1 - i / (tiers + 0.6))
        hh = 1.3 - i * 0.08
        k.cyl("pine" if i % 2 == 0 else "pineDark", (0, 0, z), r, hh, segs=7, r_top=r * 0.15, rot=rng.uniform(0, 1))
        z += hh * 0.62
    k.pyramid("pineDark", (0, 0, z), 0.25, 0.6)


def P_moss_rock(k, v):
    r = [0.6, 1.0, 1.5][v]
    rock(k, r, pieces=2)
    blob(k, "moss", (0, 0, r * 0.95), (r * 0.8, r * 0.7, r * 0.25), segs=7, rings=3, j=0.15)
    if v == 2:
        grass_blades(k, 6, 0.4, cols=("moss", "leaf"))


def P_fern(k):
    for i in range(7):
        a = i * 2 * math.pi / 7 + rng.uniform(-0.2, 0.2)
        L = rng.uniform(0.7, 1.0)
        t = bmesh.new()
        pts = [(0, 0), (0.12, L * 0.3), (0.06, L * 0.75), (0, L), (-0.06, L * 0.75), (-0.12, L * 0.3)]
        vs = [t.verts.new((x, y, 0)) for x, y in pts]
        t.faces.new(vs)
        M = rz(math.degrees(a) - 90) @ Matrix.Rotation(math.radians(55), 4, "X")
        k.merge("leaf" if i % 2 else "leafDark", t, Matrix.Translation(Vector((0, 0, 0.05))) @ M)


def P_moss_log(k):
    log(k, 3.6, 0.48, moss=True)
    mushroom(k, 0.2, 0.12, "capRed", glow=False)


def P_shroom_giant(k, v):
    h, r, cap = [(2.4, 1.3, "capTeal"), (3.4, 1.8, "capPurple"), (1.6, 0.95, "capTeal")][v]
    mushroom(k, h, r, cap, bend=rng.uniform(-0.3, 0.3), spots=7)
    for i in range(3):
        a = rng.uniform(0, 2 * math.pi)
        k.gem("sporeGlow", (math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, 0.06), (0.08, 0.08, 0.05), segs=5, rings=3)


def P_shroom_cluster(k):
    for i in range(6):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0, 0.55)
        h, r = rng.uniform(0.25, 0.6), rng.uniform(0.12, 0.25)
        top = Vector((math.cos(a) * d, math.sin(a) * d, h))
        seg(k, "stem", top - Vector((0, 0, h)), top, r * 0.3, r * 0.24, sides=6)
        blob(k, "capPurple" if i % 2 else "capTeal", top + Vector((0, 0, r * 0.15)), (r, r, r * 0.5), segs=7, rings=4, j=0.05, flat_bottom=0.25)
        k.gem("sporeGlow", top + Vector((0, 0, r * 0.55)), (r * 0.25, r * 0.25, r * 0.1), segs=5, rings=3)


def P_twisted_tree(k):
    pts = [Vector((0, 0, -0.1)), Vector((0.3, 0.1, 1.0)), Vector((-0.2, 0.0, 2.0)), Vector((0.25, -0.15, 2.8))]
    for i in range(3):
        seg(k, "twisted", pts[i], pts[i + 1], 0.32 - i * 0.07, 0.25 - i * 0.06, sides=6)
    for i in range(4):
        a = i * 1.6
        e = pts[3] + Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, rng.uniform(0.2, 0.8)))
        seg(k, "twisted", pts[2 + (i % 2)], e, 0.12, 0.05, sides=5)
        blob(k, "sporeLeaf", e, (0.55, 0.55, 0.4), segs=6, rings=4)
        k.gem("sporeGlow", e + Vector((0, 0, 0.3)), (0.07, 0.07, 0.05), segs=5, rings=3)
    for i in range(3):
        a = i * 2.1
        seg(k, "twisted", (0, 0, 0.3), (math.cos(a) * 0.8, math.sin(a) * 0.8, -0.05), 0.16, 0.06, sides=5)


def P_spore_rock(k):
    rock(k, 0.9, cols=("stoneDark", "twisted"))
    for i in range(6):
        a = rng.uniform(0, 2 * math.pi)
        k.gem("sporeGlow", (math.cos(a) * 0.6, math.sin(a) * 0.5, rng.uniform(0.3, 0.75)), (0.08, 0.08, 0.06), segs=5, rings=3)


def P_spore_pod(k):
    seg(k, "sporeLeaf", (0, 0, 0), (0.1, 0, 0.6), 0.08, 0.05, sides=5)
    blob(k, "capPurple", (0.1, 0, 0.85), (0.28, 0.28, 0.32), segs=7, rings=5, j=0.04)
    k.gem("sporeGlow", (0.1, 0, 1.15), (0.1, 0.1, 0.1), segs=6, rings=4)
    for i in range(3):
        a = i * 2.1
        blob(k, "sporeLeaf", (math.cos(a) * 0.25, math.sin(a) * 0.25, 0.05), (0.25, 0.1, 0.06), segs=5, rings=3)


def mossy_top(k, c, r):
    blob(k, "moss", c, (r, r * 0.9, 0.12), segs=7, rings=3, j=0.15)


def P_ruin_pillar(k):
    k.box("stoneDark", (0, 0, 0.25), (1.2, 1.2, 0.5), bevel=0.05, jitter=0.03)
    for i in range(4):
        k.cyl("stone" if i % 2 == 0 else "stoneDark", (0, 0, 0.5 + i * 0.85), 0.42 - i * 0.01, 0.82, segs=8, rot=rng.uniform(-0.1, 0.1))
    k.box("stoneDark", (0, 0, 3.95), (1.1, 1.1, 0.35), rz(8), bevel=0.05, jitter=0.03)
    mossy_top(k, (0, 0, 4.15), 0.5)
    seg(k, "leaf", (0.45, 0, 4.0), (0.5, 0.1, 1.5), 0.06, 0.04)   # hanging vine
    seg(k, "leaf", (-0.2, 0.45, 4.0), (-0.25, 0.5, 2.3), 0.05, 0.03)


def P_ruin_pillar_broken(k):
    k.box("stoneDark", (0, 0, 0.25), (1.2, 1.2, 0.5), bevel=0.05, jitter=0.03)
    k.cyl("stone", (0, 0, 0.5), 0.42, 0.85, segs=8)
    k.cyl("stoneDark", (0, 0, 1.35), 0.41, 0.6, segs=8, r_top=0.3)
    mossy_top(k, (0, 0, 1.95), 0.32)
    seg(k, "stone", (0.9, 0.3, 0.38), (2.5, 1.2, 0.36), 0.38, 0.36, sides=8)  # fallen drum
    k.box("stone", (2.9, -0.4, 0.2), (0.6, 0.5, 0.4), rz(30), bevel=0.05, jitter=0.05)


def P_ruin_arch(k):
    for s in (-1, 1):
        k.box("stoneDark", (s * 1.6, 0, 0.25), (1.0, 1.0, 0.5), bevel=0.05, jitter=0.03)
        for i in range(3):
            k.box("stone" if i % 2 == 0 else "stoneDark", (s * 1.6, 0, 0.5 + i * 0.75 + 0.37), (0.75, 0.8, 0.72), rz(rng.uniform(-4, 4)), bevel=0.05, jitter=0.03)
    n = 7
    for i in range(n):
        if i >= 5:
            continue   # broken: the right end of the arch is missing
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        k.box("stone" if i % 2 else "stoneDark", (-math.cos(am) * 1.6, 0, 2.75 + math.sin(am) * 1.6), (0.75, 0.8, 0.55),
              Matrix.Rotation(-(math.pi / 2 - am), 4, "Y"), bevel=0.05, jitter=0.03)
    k.box("stone", (2.4, 0.6, 0.25), (0.7, 0.6, 0.5), rz(25), bevel=0.05, jitter=0.05)
    mossy_top(k, (-1.6, 0, 3.1), 0.35)
    seg(k, "leaf", (-1.2, 0.35, 4.2), (-1.1, 0.45, 2.4), 0.05, 0.03)


def P_ruin_wall(k):
    for row in range(4):
        n = 5 - (row // 2)
        for i in range(n):
            if row == 3 and i in (1, 2):
                continue
            x = -1.8 + i * 0.9 + (0.45 if row % 2 else 0)
            k.box("stone" if rng.random() < 0.7 else "stoneDark", (x, 0, 0.3 + row * 0.6), (0.86, 0.7, 0.56), rz(rng.uniform(-3, 3)), bevel=0.05, jitter=0.03)
    mossy_top(k, (-1.2, 0, 2.15), 0.5)
    for i in range(3):
        k.box("stone", (rng.uniform(-1.5, 1.5), rng.uniform(0.7, 1.2), 0.18), (0.5, 0.45, 0.36), rz(rng.uniform(0, 90)), bevel=0.04, jitter=0.04)


def P_root_arch(k):
    pts = []
    for i in range(9):
        t = i / 8
        pts.append(Vector((-3 + 6 * t, math.sin(t * math.pi * 1.2) * 0.4, math.sin(t * math.pi) * 2.6 - 0.1)))
    for i in range(8):
        r0 = 0.55 - abs(i - 3.5) * 0.04
        seg(k, "bark" if i % 3 else "barkDark", pts[i], pts[i + 1], r0, r0 - 0.03, sides=7)
    for p in (pts[2], pts[5]):
        blob(k, "moss", p + Vector((0, 0, 0.45)), (0.55, 0.45, 0.2), segs=6, rings=3)
    for e in (pts[0], pts[-1]):
        for i in range(3):
            a = rng.uniform(0, 2 * math.pi)
            seg(k, "bark", e, e + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, -0.1)), 0.25, 0.08, sides=5)


def P_crystal(k):
    rock(k, 0.7, cols=("stoneDark", "stone"))
    for i, (a, tilt, h, r) in enumerate(((0, 0, 1.6, 0.28), (2.0, 25, 1.1, 0.2), (4.1, -22, 1.2, 0.22), (1.0, 35, 0.8, 0.15), (3.0, -35, 0.7, 0.14))):
        base = Vector((math.cos(a) * 0.25 * (i > 0), math.sin(a) * 0.25 * (i > 0), 0.5))
        M = Matrix.Translation(base) @ rz(math.degrees(a)) @ Matrix.Rotation(math.radians(tilt), 4, "X")
        t = bmesh.new()
        lo = [t.verts.new((r * math.cos(j * math.pi / 3), r * math.sin(j * math.pi / 3), 0)) for j in range(6)]
        hi = [t.verts.new((r * math.cos(j * math.pi / 3), r * math.sin(j * math.pi / 3), h)) for j in range(6)]
        apex = t.verts.new((0, 0, h + r * 1.6))
        for j in range(6):
            t.faces.new((lo[j], lo[(j + 1) % 6], hi[(j + 1) % 6], hi[j]))
            t.faces.new((hi[j], hi[(j + 1) % 6], apex))
        t.faces.new(list(reversed(lo)))
        k.merge("aether", t, M)


def P_statue_head(k):
    blob(k, "stone", (0, 0, 0.9), (1.0, 1.1, 1.0), segs=8, rings=6, j=0.04, flat_bottom=0.75)
    k.box("stoneDark", (0, -0.95, 0.95), (1.2, 0.25, 0.28), bevel=0.05)         # visor slit band
    k.box("stone", (0, 0.1, 1.95), (0.25, 1.3, 0.5), bevel=0.05)                  # crest
    k.box("stoneDark", (0, -1.05, 0.95), (0.9, 0.08, 0.1))
    mossy_top(k, (0.2, 0.2, 1.85), 0.7)
    k.box("stone", (1.3, 0.4, 0.2), (0.6, 0.5, 0.4), rz(20), bevel=0.05, jitter=0.05)
    grass_blades(k, 6, 0.9, cols=("moss", "leaf"))


def P_ruin_stairs(k):
    for i in range(4):
        k.box("stone" if i % 2 == 0 else "stoneDark", (0, i * 0.55, 0.16 + i * 0.3), (2.4 - i * 0.1, 0.6, 0.32 + i * 0.6), bevel=0.05, jitter=0.03)
    mossy_top(k, (0.7, 1.6, 2.1), 0.4)


def P_cliff(k, v):
    n = 4 if v == 0 else 6
    for i in range(n):
        x = (i - n / 2) * 1.3 + rng.uniform(-0.3, 0.3)
        h = rng.uniform(2.0, 4.0) if v == 0 else rng.uniform(3.0, 5.5)
        w = rng.uniform(1.2, 1.8)
        blob(k, "stone" if i % 2 else "stoneDark", (x, rng.uniform(-0.3, 0.3), h / 2), (w * 0.6, w * 0.55, h / 2), segs=6, rings=4, j=0.12, flat_bottom=0.9)
        mossy_top(k, (x, 0, h - 0.05), w * 0.45)
    for i in range(3):
        blob(k, "leaf", (rng.uniform(-2, 2), -1.0, 0.4), (0.7, 0.5, 0.45), segs=6, rings=4, flat_bottom=0.6)


PROPS = [
    ("TreeMeadowA", lambda k: P_tree_meadow(k, 0)), ("TreeMeadowB", lambda k: P_tree_meadow(k, 1)), ("TreeMeadowC", lambda k: P_tree_meadow(k, 2)),
    ("TreeBlossom", P_tree_blossom), ("BushA", lambda k: P_bush(k, 0)), ("BushB", lambda k: P_bush(k, 1)),
    ("FlowersPink", lambda k: P_flowers(k, ("flowerPink", "flowerWhite"))), ("FlowersYellow", lambda k: P_flowers(k, ("flowerYellow", "flowerWhite"))),
    ("FlowersMixed", lambda k: P_flowers(k, ("flowerPink", "flowerYellow", "flowerBlue", "flowerWhite"))), ("GrassClump", P_grass),
    ("RockS", lambda k: P_rock(k, 0.45)), ("RockM", lambda k: P_rock(k, 0.8)), ("RockL", lambda k: P_rock(k, 1.3)),
    ("LogFallen", P_log), ("Stump", P_stump), ("Signpost", P_signpost), ("FenceRail", P_fence), ("StoneBridge", P_stone_bridge),
    ("TreeOakA", lambda k: P_tree_oak(k, 0)), ("TreeOakB", lambda k: P_tree_oak(k, 1)), ("TreePineA", lambda k: P_tree_pine(k, 0)),
    ("TreePineB", lambda k: P_tree_pine(k, 1)), ("MossRockA", lambda k: P_moss_rock(k, 0)), ("MossRockB", lambda k: P_moss_rock(k, 1)),
    ("MossRockC", lambda k: P_moss_rock(k, 2)), ("Fern", P_fern), ("MossLog", P_moss_log),
    ("ShroomGiantA", lambda k: P_shroom_giant(k, 0)), ("ShroomGiantB", lambda k: P_shroom_giant(k, 1)), ("ShroomGiantC", lambda k: P_shroom_giant(k, 2)),
    ("ShroomCluster", P_shroom_cluster), ("TwistedTree", P_twisted_tree), ("SporeRock", P_spore_rock), ("SporePod", P_spore_pod),
    ("RuinPillar", P_ruin_pillar), ("RuinPillarBroken", P_ruin_pillar_broken), ("RuinArch", P_ruin_arch), ("RuinWall", P_ruin_wall),
    ("RootArch", P_root_arch), ("CrystalCluster", P_crystal), ("StatueHead", P_statue_head), ("RuinStairs", P_ruin_stairs),
    ("CliffA", lambda k: P_cliff(k, 0)), ("CliffB", lambda k: P_cliff(k, 1)),
]


def build_kit(show_grid=True):
    """Each prop -> child collection of ROOT, objects at world origin. Returns {name: collection}."""
    global coll
    root = bpy.data.collections.get(ROOT)
    if root:
        for ch in list(root.children):
            for ob in list(ch.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(ch)
        for ob in list(root.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        root = bpy.data.collections.new(ROOT)
        bpy.context.scene.collection.children.link(root)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    out = {}
    tris = 0
    for name, fn in PROPS:
        coll = bpy.data.collections.new("F1_" + name)
        root.children.link(coll)
        k = Kit(name)
        fn(k)
        objs = k.finish()
        for o in objs:
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
        out[name] = coll
    print("[F1KIT]", len(PROPS), "props, tris total", tris)
    return out


if not globals().get("F1_KIT_ONLY"):
    kit = build_kit()
    # showroom: instances of every prop in a grid (for review)
    show = reset_collection("F1Kit_Showroom")
    for i, (name, _) in enumerate(PROPS):
        e = bpy.data.objects.new("Show_" + name, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = kit[name]
        e.location = ((i % 9) * 8.0, -(i // 9) * 8.0, 0)
        show.objects.link(e)
    bpy.context.view_layer.layer_collection.children[ROOT].exclude = True
