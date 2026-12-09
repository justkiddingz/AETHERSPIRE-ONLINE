"""
Aetherspire - ENHANCE (+) stones v1 (user 2026-12-09: "หินลับมีดทั้ง 3 ขั้น", colours green / blue / purple).
v2 (user 2026-12-09: "เอาเท่ๆกว่านี้ โทนมืดๆ เหมือนหินเท่ๆ ไม่เอาโทนน่ารัก"): dark chipped stone, glowing cracks in the tier colour,
blue = dark crystal shards, purple = iron band + cut gem. Same cel / ink technique as the craft orbs (craft_stones_anime.py: cel bands, navy ink outline, painted white highlights,
4-point sparkles) but a different SHAPE so the two systems never mix up: a two-layer whetstone (coarse top, fine bottom).
  Temper Stone   (+1..+4)  green   plain whetstone + a small sparkle
  Temper Crystal (+5..+7)  blue    whetstone with crystal shards growing from the top + a glowing seam
  Temper Heart   (+8..+10) purple  whetstone with a gold band and a heart gem on it
Scene "TemperStones". MODE "show" = the 3 side by side (camera "TS_Cam") · MODE "icons" = 256 px -> Assets/Icons/Items/TemperStones/v1/
Run: REPO = r"<repo>"; MODE = "show"; exec(open(REPO + r"/Assets/Blender/scripts/temper_stones_anime.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
_ts_mode = globals().get("MODE", "show")
MODE = "lib"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "craft_stones_anime.py"), encoding="utf-8").read())
MODE = _ts_mode
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "TemperStones", "v1")
os.makedirs(OUT, exist_ok=True)

sc = bpy.data.scenes.get("TemperStones") or bpy.data.scenes.new("TemperStones")
bpy.context.window.scene = sc
COLL = sc.collection
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

TIERS = [  # key, name, stone dark, stone mid, glow (user 2026-12-09: dark, cool, stone-like, not cute)
    ("temper_stone", "Temper Stone", lin((34, 40, 38)), lin((58, 68, 62)), lin((70, 230, 120))),
    ("temper_crystal", "Temper Crystal", lin((30, 34, 46)), lin((52, 60, 80)), lin((60, 150, 255))),
    ("temper_heart", "Temper Heart", lin((34, 28, 44)), lin((60, 50, 78)), lin((175, 80, 255))),
]
L, W, H1, H2 = 0.5, 0.26, 0.1, 0.085  # bar length / width, top layer, bottom layer heights (chunky, reads at 48 px)
IRON = lin((70, 74, 84))


def slab(name, w, d, h, z, m, root, bev=0.018, seed=0, jitter=0.012):
    """a chipped stone block: hard chamfer + every corner nudged so it reads as rock, not a toy brick"""
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=1, affect="EDGES")
    for v in bm.verts:
        v.co += Vector((rnd.uniform(-1, 1) * jitter, rnd.uniform(-1, 1) * jitter * 0.6, rnd.uniform(-1, 1) * jitter * 0.7))
    ob = to_obj(name, bm, m, root, smooth=False, loc=(0, 0, z))
    outline(ob, 0.008)
    return ob


def shard(name, length, rad, m, root, loc, tilt):
    """a hexagonal crystal point"""
    bm = bmesh.new()
    ring_lo, ring_hi = [], []
    for i in range(6):
        a = math.pi * 2 * i / 6
        ring_lo.append(bm.verts.new((math.cos(a) * rad, math.sin(a) * rad, 0)))
        ring_hi.append(bm.verts.new((math.cos(a) * rad, math.sin(a) * rad, length * 0.7)))
    tip = bm.verts.new((0, 0, length))
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((ring_lo[i], ring_lo[j], ring_hi[j], ring_hi[i]))
        bm.faces.new((ring_hi[i], ring_hi[j], tip))
    bm.faces.new(list(reversed(ring_lo)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(tilt[0], 3, "X") @ Matrix.Rotation(tilt[1], 3, "Y"))
    ob = to_obj(name, bm, m, root, smooth=False, loc=loc)
    outline(ob, 0.006)
    return ob


def crack(name, pts, w, m, root):
    """a glowing crack: a jagged ribbon through 3D points, lifted a hair off the surface"""
    bm = bmesh.new()
    prev = None
    for i, p in enumerate(pts):
        p = Vector(p)
        q = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])
        n = q.cross(Vector((0, -1, 0)) if abs(q.y) < 0.9 * q.length else Vector((0, 0, 1))).normalized() * w * (0.5 + 0.5 * math.sin(math.pi * (i + 0.5) / len(pts)))
        pair = (bm.verts.new(p + n), bm.verts.new(p - n))
        if prev:
            bm.faces.new((prev[0], pair[0], pair[1], prev[1]))
        prev = pair
    return to_obj(name, bm, m, root, smooth=False)


def gem_bm(r):
    """a cut gem (octahedron stretched tall), facing -Y"""
    bm = bmesh.new()
    top, bot = bm.verts.new((0, -0.01, r * 1.35)), bm.verts.new((0, -0.01, -r * 1.35))
    ring = [bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.55, 0)) for a in [math.pi * 2 * i / 6 for i in range(6)]]
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((ring[i], ring[j], top))
        bm.faces.new((ring[j], ring[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def stone(key, dark, mid, glow, tier, loc):
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    slab(key + "_bottom", L, W, H2, H2 / 2, cel(key + "_b", dark), root, seed=tier * 7)
    slab(key + "_top", L * 0.96, W * 0.95, H1, H2 + H1 / 2 - 0.004, cel(key + "_t", mid), root, seed=tier * 7 + 3)
    gm = flat(key + "_glow", glow)
    ztop, yf = H2 + H1 + 0.004, -W * 0.5 - 0.006
    # glowing cracks: across the top face and down the front, more with each tier
    crack(key + "_ck0", [(-0.2, -0.02, ztop), (-0.12, 0.03, ztop), (-0.05, -0.03, ztop), (0.04, 0.02, ztop), (0.12, -0.04, ztop), (0.2, 0.01, ztop)], 0.011, gm, root)
    crack(key + "_ck1", [(0.04, yf, H2 + H1 - 0.01), (0.02, yf, H2 + 0.05), (0.06, yf, H2 + 0.02), (0.03, yf, 0.05), (0.07, yf, 0.015)], 0.009, gm, root)
    if tier >= 2:
        crack(key + "_ck2", [(-0.17, yf, H2 + H1 - 0.01), (-0.14, yf, H2 + 0.04), (-0.19, yf, H2 - 0.01), (-0.15, yf, 0.03)], 0.008, gm, root)
        # glowing seam between the layers
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(L * 0.97, W * 0.96, 0.01), verts=bm.verts)
        to_obj(key + "_seam", bm, gm, root, loc=(0, 0, H2 - 0.002))
    if tier == 2:
        cm = cel(key + "_cr", tuple(x * 0.55 for x in glow))
        for i, (x, y, ln, r, tl) in enumerate(((0.07, 0.0, 0.24, 0.045, (0.1, 0.25)), (-0.06, 0.03, 0.18, 0.038, (-0.25, -0.35)),
                                               (0.17, -0.02, 0.13, 0.03, (0.2, 0.55)))):
            sh = shard(key + "_shard%d" % i, ln, r, cm, root, (x, y, H2 + H1 - 0.03), tl)
        # light edge line on each shard = the glow
        for i, (x, y, ln, tl) in enumerate(((0.07, 0.0, 0.24, (0.1, 0.25)), (-0.06, 0.03, 0.18, (-0.25, -0.35)))):
            rot = Matrix.Rotation(tl[0], 3, "X") @ Matrix.Rotation(tl[1], 3, "Y")
            a, b = rot @ Vector((0, -0.04, 0.02)), rot @ Vector((0, -0.035, ln * 0.85))
            crack(key + "_sl%d" % i, [tuple(Vector((x, y, H2 + H1 - 0.03)) + a), tuple(Vector((x, y, H2 + H1 - 0.03)) + b)], 0.006, gm, root)
    if tier == 3:
        iron = cel("tiron", IRON)
        slab(key + "_band", 0.11, W * 1.1, (H1 + H2) * 1.12, (H1 + H2) / 2, iron, root, bev=0.01, seed=31, jitter=0.002)
        for sx in (-0.045, 0.045):  # rivets
            for sz in (0.03, H1 + H2 - 0.03):
                rb = bmesh.new()
                bmesh.ops.create_uvsphere(rb, u_segments=8, v_segments=6, radius=0.012)
                to_obj(key + "_rv", rb, cel("tiron_hi", lin((120, 124, 136))), root, loc=(sx, -W * 0.56, sz))
        g = to_obj(key + "_gem", gem_bm(0.05), cel(key + "_gemc", tuple(x * 0.8 for x in glow)), root, smooth=False,
                   loc=(0, -W * 0.6, (H1 + H2) / 2))
        outline(g, 0.006)
        crack(key + "_gl", [(-0.012, -W * 0.6 - 0.035, (H1 + H2) / 2 + 0.035), (0.0, -W * 0.6 - 0.035, (H1 + H2) / 2 + 0.06)], 0.007, flat("gem_w", (1, 1, 1)), root)
    # tiny glowing embers above the stone (1 / 2 / 3), not cute sparkles
    for i in range(tier):
        p = [(0.24, -0.05, 0.27), (-0.26, -0.05, 0.24), (0.05, -0.08, 0.34)][i]
        eb = bmesh.new()
        bmesh.ops.create_icosphere(eb, subdivisions=1, radius=0.013 - i * 0.002)
        to_obj(key + "_em%d" % i, eb, gm, root, smooth=False, loc=p)
    # 3/4 view, the bar on a slight diagonal
    root.rotation_euler = (math.radians(24), math.radians(-12), math.radians(-24))
    return root


def camera(target, scale):
    cd = bpy.data.cameras.get("TS_Cam") or bpy.data.cameras.new("TS_Cam")
    cd.type, cd.ortho_scale = "ORTHO", scale
    cam = bpy.data.objects.new("TS_Cam", cd)
    COLL.objects.link(cam)
    cam.location = Vector(target) + CAM_DIR * 10
    cam.rotation_euler = (-(CAM_DIR)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam


if MODE == "lib":
    pass  # temper_stones_styles.py reuses the helpers
elif MODE == "show":
    lab = flat("label", (0.9, 0.9, 0.95))
    for i, (key, name, top, bottom, acc) in enumerate(TIERS):
        x = i * 0.95
        stone(key, top, bottom, acc, i + 1, (x, 0, 0))
        cu = bpy.data.curves.new("lbl_" + key, "FONT")
        cu.body, cu.size, cu.align_x = name, 0.08, "CENTER"
        lb = bpy.data.objects.new("lbl_" + key, cu)
        lb.location = (x, 0, -0.3)
        lb.rotation_euler = (math.radians(90), 0, 0)
        lb.data.materials.append(lab)
        COLL.objects.link(lb)
    setup_render(1440, 600)
    camera((0.95, 0, 0.05), 3.0)
    print("show ok")
else:
    setup_render(256, 256)
    for i, (key, name, top, bottom, acc) in enumerate(TIERS):
        for ob in list(sc.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        stone(key, top, bottom, acc, i + 1, (0, 0, 0))
        camera((0, 0, 0.12), 0.9)
        sc.render.filepath = os.path.join(OUT, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", key)
