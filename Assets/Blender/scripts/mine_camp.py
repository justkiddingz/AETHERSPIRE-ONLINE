"""
Aetherspire Online - camp + warp stone in the middle of the mine (user 2026-12-07). NO quest board.
Same kit as the floor camps (camp_v2.py: campfire, tents, waystone), dressed for the mine: rope fence with 4 openings,
pickaxe rack, grindstone, ore crates. Exec'd by mine_cave.py (needs its globals: scene, pickaxe, lamp).
Origin = mine centre. 1 unit = 1 m = 2.85 studs. Camp radius R = 10 m (28 studs).
"""
import bpy, math, os
from mathutils import Vector, Matrix

CAMP_R = 10.0


def build_mine_camp():
    g = {"CAMP_KIT_ONLY": True, "__name__": "minecamp"}
    exec(open(os.path.join(_here, "camp_v2.py"), encoding="utf-8").read(), g)
    g["PAL"].update({"campSoil": g["hexc"]("8A7358"), "rope": g["hexc"]("C9A86A")})
    g["coll"] = g["reset_collection"]("MineCamp")
    k = g["Kit"]("MCamp")
    k.colliders, k.anchors = [], {}
    rz, seg3d = g["rz"], g["seg3d"]
    # trodden ground
    k.cyl("campSoil", (0, 0, 0), CAMP_R + 0.4, 0.07, segs=28)
    g["campfire"](k)
    for yaw in (25, 200, 295):
        a = math.radians(yaw)
        g["log"](k, (math.cos(a) * 2.3, math.sin(a) * 2.3, 0.28), 1.6, 0.24, yaw + 90)
    # warp stone
    crystal = g["waystone"](k, 0.0, 6.0)
    # tents, doors toward the fire
    for x, y, w, d, h, col, door in ((-5.6, -3.6, 3.4, 3.6, 2.6, "roofBlue", "clothCream"),
                                     (-5.8, 3.8, 2.4, 2.8, 1.9, "clothCream", "clothTeal"),
                                     (3.6, -5.9, 2.4, 2.8, 1.9, "clothTeal", "clothCream")):
        g["tent"](k, x, y, math.degrees(math.atan2(-x, y)), w, d, h, col, door)
    # supplies: barrels, crates, sacks
    for x, y in ((5.4, 6.2), (6.2, 5.5)):
        k.cyl("woodLight", (x, y, 0), 0.34, 0.86)
        for z in (0.14, 0.66):
            k.ring("iron", (x, y, z), 0.36, 0.32, 0.06)
    k.box("woodLight", (6.7, 3.6, 0.38), (0.76, 0.76, 0.76), rz(15), bevel=0.04)
    k.box("woodLight", (6.7, 3.6, 1.04), (0.54, 0.54, 0.54), rz(-12), bevel=0.04)
    for x, y in ((7.4, 2.6), (4.3, 7.0)):
        k.gem("clothCream", (x, y, 0.3), (0.34, 0.3, 0.34), segs=7, rings=4)
    # pickaxe rack
    for sx in (-1, 1):
        k.box("wood", (-1.6 + sx * 1.15, -8.0, 0.75), (0.16, 0.16, 1.5), bevel=0.02)
    for z in (0.5, 1.4):
        k.box("wood", (-1.6, -8.0, z), (2.5, 0.12, 0.12), bevel=0.02)
    # grindstone
    for sx in (-1, 1):
        k.box("wood", (1.5 + sx * 0.28, -8.2, 0.4), (0.12, 0.6, 0.8), bevel=0.02)
    wheel = Matrix.Rotation(math.pi / 2, 4, "Y")
    k.prism("stone", [(math.cos(i * math.tau / 10) * 0.5, math.sin(i * math.tau / 10) * 0.5) for i in range(10)], 0.22,
            Matrix.Translation(Vector((1.5, -8.2, 0.82))) @ wheel)
    k.box("iron", (1.5, -8.2, 0.82), (0.9, 0.09, 0.09))
    # rope fence, openings on all four sides (entrance side = +X)
    n, half = 32, 2.3
    posts = []
    for i in range(n):
        a = (i + 0.5) * math.tau / n
        x, y = math.cos(a) * CAMP_R, math.sin(a) * CAMP_R
        posts.append((x, y, min(abs(x), abs(y)) < half))
    for i, (x, y, gap) in enumerate(posts):
        if gap:
            continue
        k.box("wood", (x, y, 0.55), (0.2, 0.2, 1.1), rz(math.degrees(math.atan2(y, x))), bevel=0.03)
        k.pyramid("woodLight", (x, y, 1.1), 0.13, 0.18)
        nx, ny, ngap = posts[(i + 1) % n]
        if not ngap:
            for z in (0.95, 0.55):
                mid = ((x + nx) / 2, (y + ny) / 2, z - 0.14)
                seg3d(k, "rope", (x, y, z), mid, 0.07)
                seg3d(k, "rope", mid, (nx, ny, z), 0.07)
    # torches at the openings
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        f, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        for side in (-1, 1):
            p = f * (CAMP_R - 0.4) + s * (side * (half + 0.45))
            g["torch"](k, p.x, p.y)
    k.finish()
    # pickaxes hanging on the rack (the mining prop itself)
    for i in range(3):
        pickaxe((-2.45 + i * 0.85, -8.2, 0.45), 0.0, 0.8)
    lamp((0, 0, 1.6), "FF9A40", 900, 0.8)
    lamp((crystal.x, crystal.y - 0.9, crystal.z), "73E5FF", 350, 0.5)
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        lamp((math.cos(a) * (CAMP_R - 1.2), math.sin(a) * (CAMP_R - 1.2), 2.4), "FFB660", 180, 0.4)


build_mine_camp()
