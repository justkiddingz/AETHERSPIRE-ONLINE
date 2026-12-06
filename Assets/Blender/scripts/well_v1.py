"""
Aetherspire Online - camp water well (user 2026-12-05: "บ่อตักน้ำ", draw in Blender first, show before it goes in game).
Same chunky kit + palette as camp_v2.py / inn_v2.py. Origin = well centre on the ground, +Z up, 1 unit = 1 m (x2.85 studs).
  - Round stone curb (octagon of blocks) with a dark inside wall and a water disc below the rim (colour key "water")
  - Two wooden posts + crossbeam, small pitched shingle roof, crank winch with handle, rope and a wooden bucket
  - Second bucket + a small puddle beside it
Run inside Blender -> collection "WellV1" (+ "WellV1_Preview").
"""
import bpy, math, random
from mathutils import Vector, Matrix

DH_KIT_ONLY = True
exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\inn_v2.py", encoding="utf-8").read(), globals())

random.seed(23)
PAL.update({"water": hexc("4FB8E8"), "waterDeep": hexc("2F7FC0"), "rope": hexc("C9A66B")})
COLL, PREVIEW = "WellV1", "WellV1_Preview"


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def build_well():
    k = Kit("Well")
    k.colliders, k.anchors = [], {}
    R = 0.95          # curb radius (centre of blocks)
    H = 0.85          # curb height
    N = 10
    # stone curb: ring of blocks, alternating tone, a little jitter
    for i in range(N):
        a = i * 2 * math.pi / N
        L = 2 * R * math.sin(math.pi / N) * 1.04
        col = "stoneDark" if i % 3 == 0 else "stone"
        k.box(col, (math.cos(a) * R, math.sin(a) * R, H / 2), (0.34, L, H), rz(math.degrees(a)), bevel=0.05, jitter=0.02)
    # rim cap stones (slightly wider, flat)
    for i in range(N):
        a = (i + 0.5) * 2 * math.pi / N
        L = 2 * R * math.sin(math.pi / N) * 0.98
        k.box("stone", (math.cos(a) * R, math.sin(a) * R, H + 0.05), (0.42, L, 0.1), rz(math.degrees(a)), bevel=0.03, jitter=0.01)
    # dark inside wall + water
    k.cyl("stoneDark", (0, 0, 0.02), R - 0.2, 0.5, segs=16)                         # shaft floor (top 0.52)
    k.cyl("waterDeep", (0, 0, 0.52), R - 0.22, 0.04, segs=16)
    k.cyl("water", (0, 0, 0.55), R - 0.24, 0.04, segs=16)                           # water surface at 0.59, rim at 0.9
    # base apron stones
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.2
        k.box("stoneDark" if i % 2 else "stone", (math.cos(a) * (R + 0.55), math.sin(a) * (R + 0.55), 0.05),
              (0.5 + random.uniform(0, 0.15), 0.4, 0.1), rz(math.degrees(a) + random.uniform(-15, 15)), bevel=0.03, jitter=0.02)
    # two posts (along X), crossbeam, crank winch
    PX = R - 0.05
    for s in (-1, 1):
        k.box("wood", (s * PX, 0, 1.15), (0.16, 0.16, 2.3), bevel=0.02)
        k.box("woodLight", (s * PX, 0, 0.18), (0.26, 0.26, 0.36), bevel=0.03)          # post foot block
        k.box("wood", (s * (PX - 0.28), 0, 1.78), (0.1, 0.1, 0.6), Matrix.Rotation(math.radians(-35 * s), 4, "Y"))  # brace
    k.box("woodLight", (0, 0, 1.55), (2 * PX + 0.1, 0.11, 0.11), bevel=0.02)      # winch axle (along X)
    k.cyl("wood", (0, -0.0, 1.55), 0.1, 0.0001, segs=6)                           # dummy keeps cylinder import alive
    drum = k.cyl("woodLight", (0, 0, 1.5), 0.13, 0.1, segs=8)
    # crank handle on the +X side
    k.box("iron", (PX + 0.22, 0, 1.55), (0.18, 0.05, 0.05))
    k.box("iron", (PX + 0.3, 0, 1.4), (0.05, 0.05, 0.3))
    k.box("wood", (PX + 0.3, 0, 1.22), (0.07, 0.16, 0.07))
    # roof: two sloped planks with a ridge, overhang along the axle direction
    ang = math.radians(32)
    for s in (-1, 1):
        M = Matrix.Translation((0, s * 0.40, 2.60)) @ Matrix.Rotation(-s * ang, 4, "X")
        k.box("roofRed" if "roofRed" in PAL else "woodLight", (0, 0, 0), (2 * PX + 0.7, 0.95, 0.07), M, bevel=0.02)
    k.box("wood", (0, 0, 2.86), (2 * PX + 0.74, 0.12, 0.1), bevel=0.02)             # ridge beam
    # rope + bucket hanging from the drum, over the water
    k.box("rope", (0, 0.03, 1.12), (0.03, 0.03, 0.78))
    bz = 0.66
    k.cyl("woodLight", (0, 0.03, bz), 0.15, 0.26, segs=8, r_top=0.19)
    for z in (bz + 0.06, bz + 0.2):
        k.ring("iron", (0, 0.03, z), 0.2, 0.17, 0.03, segs=8)
    k.ring("iron", (0, 0.03, bz + 0.28), 0.17, 0.15, 0.02, segs=8)
    # second bucket + puddle beside the well
    k.cyl("woodLight", (1.55, -0.7, 0.0), 0.16, 0.28, segs=8, r_top=0.2)
    for z in (0.07, 0.2):
        k.ring("iron", (1.55, -0.7, z), 0.21, 0.18, 0.03, segs=8)
    k.cyl("water", (1.55, -0.7, 0.24), 0.17, 0.02, segs=8)
    k.cyl("waterDeep", (1.2, -0.95, 0.0), 0.34, 0.015, segs=10)
    k.colliders.append(((0, 0, 0.55), (2.2, 2.2, 1.1)))
    k.anchors.update({"Well": [0, 0, 0.5]})
    return k


coll = reset_collection(COLL)
k = build_well()
objs = k.finish()
preview_ground(PREVIEW, size=8, center=(0, 0))
report("WELL_V1", objs)
