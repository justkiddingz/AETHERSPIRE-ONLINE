"""
Aetherspire Online - Dawnhollow Shrine v2 (stat reset). Open-air (NO roof) so the glowing Aether crystal is the hero,
readable from the isometric camera: tiered octagonal stone dais, glowing rune rings, a ring of chunky standing stones
topped with small aether gems (open toward the front), a floating crystal cluster with orbiting shards, stone lanterns
and flowers. Same chunky kit + palette as inn_v2.py.

Separate colour keys = separate objects so the game can animate them (WorldFXClient "Spin" tag):
  aetherCrystal (main crystal, spins + bobs), aetherShards (orbit, spin opposite), aetherRunes (floor rings, slow spin)
Run inside Blender -> collection "ShrineV2" (+ "ShrineV2_Preview"). Origin = ground centre, front = local -Y.
"""
import bpy, math, random
from mathutils import Vector, Matrix

DH_KIT_ONLY = True
exec(open(r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\scripts\inn_v2.py", encoding="utf-8").read(), globals())

random.seed(23)
for _k in ("aetherCrystal", "aetherShards", "aetherRunes"):
    PAL[_k] = PAL["aether"]
    GLOW.add(_k)

COLL = "ShrineV2"
PREVIEW = "ShrineV2_Preview"


def standing_stone(k, x, y, h, lean, face_ang):
    """Chunky stacked monolith with a stoneDark cap and a small glowing gem on top."""
    z = 0.95
    seg = 3
    R = Matrix.Rotation(face_ang, 4, "Z") @ Matrix.Rotation(lean, 4, "X")
    for i in range(seg):
        sh = h / seg
        w = 0.62 - i * 0.06 + random.uniform(-0.03, 0.03)
        off = R @ Vector((0, 0, z - 0.95 + sh / 2))
        k.box("stone" if i % 2 == 0 else "stoneDark", Vector((x, y, 0.95)) + off.to_3d(), (w, w * 0.8, sh - 0.03),
              R @ Matrix.Rotation(math.radians(random.uniform(-6, 6)), 4, "Z"), bevel=0.06, jitter=0.03)
        z += sh
    top = Vector((x, y, 0.95)) + (R @ Vector((0, 0, h + 0.08))).to_3d()
    k.box("stoneDark", top, (0.66, 0.56, 0.16), R, bevel=0.04)
    k.gem("aether", top + Vector((0, 0, 0.28)), (0.13, 0.13, 0.24), segs=4, rings=4)
    k.box("gold", Vector((x, y, 0.95)) + (R @ Vector((0, 0, h * 0.62))).to_3d(), (0.6, 0.5, 0.08), R)


def stone_lantern(k, x, y):
    k.box("stone", (x, y, 0.18), (0.6, 0.6, 0.36), bevel=0.05, jitter=0.02)
    k.cyl("stone", (x, y, 0.36), 0.16, 0.6, segs=6)
    k.box("stoneDark", (x, y, 1.0), (0.5, 0.5, 0.1), bevel=0.02)
    k.box("lampglow", (x, y, 1.2), (0.3, 0.3, 0.3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("stone", (x + sx * 0.19, y + sy * 0.19, 1.2), (0.09, 0.09, 0.32))
    k.pyramid("stoneDark", (x, y, 1.35), 0.36, 0.32)
    k.gem("stoneDark", (x, y, 1.72), (0.08, 0.08, 0.1), segs=4, rings=3)


def build_shrine():
    k = Kit("Shrine")
    # --- dais: three octagon tiers with chunky edge blocks
    tiers = [(3.3, 0.0, 0.35, "stone"), (2.65, 0.35, 0.3, "stoneDark"), (2.05, 0.65, 0.3, "stone")]
    for r, z0, h, col in tiers:
        k.cyl("stoneDark" if col == "stone" else "stone", (0, 0, z0), r - 0.12, h, segs=8)
        n = 16
        for i in range(n):
            a = (i + 0.5) * 2 * math.pi / n
            L = 2 * r * math.sin(math.pi / n) * 0.98
            c = (math.cos(a) * (r - 0.2), math.sin(a) * (r - 0.2), z0 + h / 2 + random.uniform(-0.01, 0.03))
            k.box(col, c, (0.42, L, h + random.uniform(0, 0.05)), Matrix.Rotation(a, 4, "Z"), bevel=0.05, jitter=0.03)
    # front steps
    for i, (yy, zz, w) in enumerate(((-3.55, 0.12, 2.6), (-3.05, 0.4, 2.2))):
        k.box("stone", (0, yy, zz / 2 + 0.06), (w, 0.6, zz + 0.12), bevel=0.05, jitter=0.02)
    # --- glowing rune rings on the top floor (spin slowly) + rune ticks
    k.ring("aetherRunes", (0, 0, 0.95), 1.82, 1.66, 0.04, segs=24)
    k.ring("aetherRunes", (0, 0, 0.95), 1.12, 1.0, 0.04, segs=16)
    for i in range(8):
        a = i * math.pi / 4
        k.box("aetherRunes", (math.cos(a) * 1.4, math.sin(a) * 1.4, 0.97), (0.34, 0.08, 0.04), Matrix.Rotation(a, 4, "Z"))
    # --- central pedestal + bowl
    k.cyl("stone", (0, 0, 0.95), 0.62, 0.3, segs=8)
    k.cyl("stoneDark", (0, 0, 1.25), 0.46, 0.75, segs=8, r_top=0.36)
    k.ring("gold", (0, 0, 1.55), 0.49, 0.4, 0.1, segs=8)
    k.ring("stone", (0, 0, 2.0), 0.72, 0.5, 0.22, segs=8)
    k.cyl("stoneDark", (0, 0, 1.98), 0.58, 0.08, segs=8)
    # --- the hero: floating Aether crystal cluster (one object so it spins as one)
    zc = 3.55
    k.gem("aetherCrystal", (0, 0, zc), (0.55, 0.55, 1.15), segs=6, rings=4)
    for a, r, h in ((0.3, 0.22, 0.55), (2.4, 0.2, 0.5), (4.3, 0.18, 0.42)):
        c =Vector((math.cos(a) * 0.38, math.sin(a) * 0.38, zc - 0.45))
        k.gem("aetherCrystal", c, (r, r, h), segs=6, rings=4)
    # orbiting shards (separate object, opposite spin)
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3
        k.gem("aetherShards", (math.cos(a) * 1.15, math.sin(a) * 1.15, zc - 0.3 + 0.35 * math.sin(i * 1.7)), (0.1, 0.1, 0.22), segs=4, rings=4)
    # --- ring of standing stones, open toward the front (-Y)
    for deg, h in ((-30, 1.0), (30, 1.35), (90, 1.6), (150, 1.35), (210, 1.0)):
        a = math.radians(deg)
        x, y = math.cos(a) * 2.45, math.sin(a) * 2.45
        standing_stone(k, x, y, h + random.uniform(-0.1, 0.1), math.radians(random.uniform(-6, 2)), a + math.pi / 2)
    # --- front: stone lanterns either side of the steps + offering bowls
    for s in (-1, 1):
        stone_lantern(k, s * 1.75, -3.55)
        k.cyl("gold", (s * 0.55, -1.55, 0.95), 0.18, 0.08, segs=8)
        k.gem("flowerPink" if s < 0 else "flowerYellow", (s * 0.55, -1.55, 1.07), (0.12, 0.12, 0.07), segs=6, rings=3)
    # --- flowers / leafy clumps around the dais (chunky, not cluttered)
    for deg in (-120, -60, 20, 70, 110, 160, 200, 250, 290):
        a = math.radians(deg + random.uniform(-8, 8))
        r = 3.55 + random.uniform(0, 0.3)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y < -2.6 and abs(x) < 2.3:
            continue
        k.gem("leaf", (x, y, 0.22), (0.42, 0.42, 0.32), segs=7, rings=4)
        for j in range(3):
            b = j * 2.1 + deg
            k.gem("flowerPink" if j % 2 else "flowerYellow", (x + math.cos(b) * 0.28, y + math.sin(b) * 0.28, 0.5), (0.1, 0.1, 0.07), segs=5, rings=3)
    return k.finish()


coll = reset_collection(COLL)
objs = build_shrine()
preview_ground(PREVIEW, size=14, center=(0, -0.5))
report("SHRINE_V2", objs)
