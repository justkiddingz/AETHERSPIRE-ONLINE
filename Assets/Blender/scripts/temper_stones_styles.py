"""
Aetherspire - ENHANCE stones: 3 MORE looks to compare with v2 "cracked stone" (user 2026-12-09: "มีแบบอื่นอีกไหม ... ลองทำมาให้ดูสัก 3 แนว").
All dark and cool (no cute tone), whetstone shape, tier colours green / blue / purple, same cel + ink technique.
  A  RUNE      dark slate bar with carved glowing runes (1 / 2 / 3 rune marks) + iron end caps from tier 2
  B  WRAPPED   warrior's whetstone: leather straps + a metal clasp, the glow leaks from the edges; tier 3 = bone-white tusk caps
  C  PRISM     a dark crystal bar (hex prism) with a glowing core line inside; tier 2 iron collar, tier 3 gold-black crown cap
Rows = A / B / C, columns = Stone / Crystal / Heart. Render -> docs/asset_art/temper_stones_styles.png
Run: REPO = r"<repo>"; exec(open(REPO + r"/Assets/Blender/scripts/temper_stones_styles.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
MODE = "lib"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "temper_stones_anime.py"), encoding="utf-8").read())

# ONE tone for all 3 tiers (user 2026-12-09: "เอาเป็นโทนเดียวกัน 3 ก้อน ขอธีมสีดำแดงขาว"); tiers differ by detail, not colour
BLACK, BLACK2 = lin((26, 24, 28)), lin((46, 42, 48))
RED, DRED = lin((235, 35, 45)), lin((110, 12, 22))
WHITE, SILVER = lin((236, 232, 226)), lin((175, 178, 188))
TIERS = [(k, n, BLACK, BLACK2, RED) for k, n in (("temper_stone", "Tier 1  (+1..+4)"), ("temper_crystal", "Tier 2  (+5..+7)"), ("temper_heart", "Tier 3  (+8..+10)"))]
IRON = lin((62, 60, 68))
LEATHER = lin((52, 22, 24))  # dark red-brown leather
BONE = WHITE
DGOLD = SILVER


def box(name, size, loc, m, root, bev=0.006, ink=0.006, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bev:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=1, affect="EDGES")
    if rot:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=rot)
    ob = to_obj(name, bm, m, root, smooth=False, loc=loc)
    if ink:
        outline(ob, ink)
    return ob


def details(key, tier, root, top_z, half_l, half_w, front_y=None):
    """more detail on every style: whetstone grit scratches on the top, a white painted edge highlight, chipped corners
    (dark wedges), and red embers - all scaled by tier"""
    import random
    rnd = random.Random(hash(key) & 0xFFFF)
    grit = flat("grit", lin((14, 12, 16)))
    for i in range(4 + tier * 2):  # grit = fine diagonal scratches from sharpening
        x0 = rnd.uniform(-half_l * 0.8, half_l * 0.7)
        y0 = rnd.uniform(-half_w * 0.6, half_w * 0.6)
        ln = rnd.uniform(0.04, 0.09)
        crack(key + "_gr%d" % i, [(x0, y0, top_z + 0.003), (x0 + ln, y0 + ln * 0.35, top_z + 0.003)], 0.0025, grit, root)
    fy = front_y if front_y is not None else -half_w - 0.005
    hl = flat("edge_w", WHITE)
    crack(key + "_ehl", [(-half_l * 0.75, fy, top_z - 0.004), (half_l * 0.15, fy, top_z - 0.004)], 0.005, hl, root)
    crack(key + "_ehl2", [(half_l * 0.3, fy, top_z - 0.004), (half_l * 0.45, fy, top_z - 0.004)], 0.004, hl, root)
    for i in range(tier + 1):  # embers rising
        eb = bmesh.new()
        bmesh.ops.create_icosphere(eb, subdivisions=1, radius=rnd.uniform(0.008, 0.014))
        to_obj(key + "_emb%d" % i, eb, flat("ember_r", RED), root, smooth=False,
               loc=(rnd.uniform(-half_l, half_l), rnd.uniform(-0.05, 0.02), top_z + rnd.uniform(0.08, 0.2)))


def rune(key, i, cx, y, cz, s, gm, root, face="front"):
    """one angular rune made of 3 strokes; face front (-Y) or top (+Z)"""
    shapes = [  # strokes in (u, v) units
        [((0, -1), (0, 1)), ((0, 0.4), (0.6, 1)), ((0, -0.2), (0.6, 0.4))],
        [((0, -1), (0, 1)), ((-0.6, 0.6), (0.6, -0.6)), ((-0.6, -0.6), (0, -1))],
        [((-0.5, -1), (0, 1)), ((0, 1), (0.5, -1)), ((-0.3, -0.2), (0.3, -0.2))],
    ]
    for k, (a, b) in enumerate(shapes[i % 3]):
        if face == "front":
            pa, pb = (cx + a[0] * s, y, cz + a[1] * s), (cx + b[0] * s, y, cz + b[1] * s)
        else:
            pa, pb = (cx + a[0] * s, y + a[1] * s, cz), (cx + b[0] * s, y + b[1] * s, cz)
        crack("%s_rn%d_%d" % (key, i, k), [pa, pb], s * 0.22, gm, root)


def style_rune(key, dark, mid, glow, tier, loc):
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    slab(key + "_body", L, W, H1 + H2, (H1 + H2) / 2, cel(key + "_b", mid), root, seed=tier, jitter=0.006)
    gm = flat(key + "_glow", glow)
    yf = -W / 2 - 0.006
    for i in range(tier):
        rune(key, i, (i - (tier - 1) / 2) * 0.12, yf, (H1 + H2) / 2, 0.045, gm, root)
    rune(key, tier, 0, 0, H1 + H2 + 0.005, 0.05, gm, root, face="top")
    if tier >= 2:
        iron = cel("tiron", IRON)
        for sx in (-1, 1):
            box(key + "_cap%d" % sx, (0.07, W * 1.08, (H1 + H2) * 1.1), (sx * (L / 2 - 0.02), 0, (H1 + H2) / 2), iron, root)
    if tier == 3:
        g = to_obj(key + "_gem", gem_bm(0.035), cel(key + "_gemc", DRED), root, smooth=False,
                   loc=(L / 2 - 0.02, -W * 0.58, (H1 + H2) / 2))
        outline(g, 0.005)
        g2 = to_obj(key + "_gem2", gem_bm(0.035), cel(key + "_gemc", DRED), root, smooth=False,
                    loc=(-L / 2 + 0.02, -W * 0.58, (H1 + H2) / 2))
        outline(g2, 0.005)
    details(key, tier, root, H1 + H2, L / 2, W / 2)
    root.rotation_euler = (math.radians(24), math.radians(-12), math.radians(-24))
    return root


def style_wrapped(key, dark, mid, glow, tier, loc):
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    slab(key + "_body", L, W, H1 + H2, (H1 + H2) / 2, cel(key + "_b", dark), root, seed=tier + 10, jitter=0.01)
    gm = flat(key + "_glow", glow)
    # glow leaking along the top edges
    zt = H1 + H2 + 0.003
    crack(key + "_e0", [(-L / 2 + 0.03, -W / 2 + 0.02, zt), (L / 2 - 0.03, -W / 2 + 0.02, zt)], 0.007, gm, root)
    lea = cel("tleather", LEATHER)
    straps = [0.0] if tier == 1 else ([-0.1, 0.1] if tier == 2 else [-0.14, 0.0, 0.14])
    for i, sx in enumerate(straps):
        box(key + "_st%d" % i, (0.05, W * 1.08, (H1 + H2) * 1.1), (sx, 0, (H1 + H2) / 2), lea, root, bev=0.004)
        # red line running ALL the way round each strap (user 2026-12-09: "ให้เส้นวนรอบๆเลยจะได้เห็นชัดๆ")
        hh, yo, lw = (H1 + H2) * 1.1, W * 0.54 + 0.003, 0.016
        z0, z1 = (H1 + H2) / 2 - hh / 2 - 0.003, (H1 + H2) / 2 + hh / 2 + 0.003
        for nm, size, c in (("f", (lw, 0.004, hh + 0.006), (sx, -yo, (H1 + H2) / 2)), ("k", (lw, 0.004, hh + 0.006), (sx, yo, (H1 + H2) / 2)),
                            ("t", (lw, yo * 2 + 0.004, 0.004), (sx, 0, z1)), ("u", (lw, yo * 2 + 0.004, 0.004), (sx, 0, z0))):
            box("%s_sx%d%s" % (key, i, nm), size, c, gm, root, bev=0, ink=0)
    if tier >= 2:
        clasp = cel("tiron", IRON)
        box(key + "_clasp", (0.06, 0.03, 0.06), (straps[-1], -W * 0.57, (H1 + H2) / 2), clasp, root)
    # (user 2026-12-09) no white tusk caps on tier 3
    details(key, tier, root, H1 + H2, L / 2, W / 2)
    root.rotation_euler = (math.radians(24), math.radians(-12), math.radians(-24))
    return root


def style_prism(key, dark, mid, glow, tier, loc):
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    # hex prism lying along X
    bm = bmesh.new()
    r = 0.11
    ends = []
    for sx in (-1, 1):
        ends.append([bm.verts.new((sx * L / 2 * (0.92 if sx > 0 else 1), math.cos(a) * r, math.sin(a) * r + r))
                     for a in [math.pi * 2 * i / 6 + math.pi / 6 for i in range(6)]])
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((ends[0][i], ends[0][j], ends[1][j], ends[1][i]))
    tipL = bm.verts.new((-L / 2 - 0.07, 0, r))
    tipR = bm.verts.new((L / 2 + 0.05, 0, r))
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((ends[0][j], ends[0][i], tipL))
        bm.faces.new((ends[1][i], ends[1][j], tipR))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    body = to_obj(key + "_prism", bm, cel(key + "_pc", lin((40, 30, 36))), root, smooth=False)
    outline(body, 0.008)
    gm = flat(key + "_glow", glow)
    # facet edge lines (light catching the crystal) + a core line
    crack(key + "_f0", [(-L / 2, -r * 0.87 - 0.004, r + r * 0.5), (L / 2 * 0.92, -r * 0.87 - 0.004, r + r * 0.5)], 0.006, gm, root)
    crack(key + "_f1", [(-L / 2 + 0.05, -r * 0.87 - 0.004, r - r * 0.2), (L / 2 * 0.6, -r * 0.87 - 0.004, r - r * 0.2)], 0.004, flat("pr_w", (0.85, 0.9, 1)), root)
    if tier >= 2:
        iron = cel("tiron", IRON)
        for sx in ([0.0] if tier == 2 else [-0.12, 0.12]):
            cb = bmesh.new()
            bmesh.ops.create_cone(cb, cap_ends=True, segments=6, radius1=r * 1.15, radius2=r * 1.15, depth=0.05)
            bmesh.ops.rotate(cb, verts=cb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y") @ Matrix.Rotation(math.pi / 6, 3, "Z"))
            ob = to_obj(key + "_col%s" % sx, cb, iron if tier == 2 else cel("tsilver", SILVER), root, smooth=False, loc=(sx, 0, r))
            outline(ob, 0.006)
    if tier == 3:
        g = to_obj(key + "_gem", gem_bm(0.035), cel(key + "_gemc", DRED), root, smooth=False, loc=(0, -r * 1.05, r))
        outline(g, 0.005)
    details(key, tier, root, r * 2, L / 2, r * 0.87)
    root.rotation_euler = (math.radians(24), math.radians(-12), math.radians(-24))
    return root


def style_cracked(key, dark, mid, glow, tier, loc):
    """D: the v2 two-layer stone, black with molten red cracks; tier 2 dark-red crystals, tier 3 iron band + red gem"""
    root = stone(key, dark, mid, glow, tier, loc)
    details(key, tier, root, H1 + H2, L / 2, W / 2)
    return root


def style_sealed(key, dark, mid, glow, tier, loc):
    """E: a black whetstone held in a white-silver frame like a sword fitting; the red core shows through a slit"""
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    h = H1 + H2
    slab(key + "_body", L * 0.92, W * 0.9, h * 0.92, h / 2, cel(key + "_b", dark), root, seed=tier + 20, jitter=0.004)
    white = cel("twhite", WHITE)
    silver = cel("tsilver", SILVER)
    gm = flat(key + "_glow", glow)
    for sx in (-1, 1):  # end caps (all tiers)
        box(key + "_cap%d" % sx, (0.06, W * 1.02, h * 1.04), (sx * (L * 0.46), 0, h / 2), white if tier == 3 else silver, root)
        if tier == 3:  # pointed tips past the caps
            tb = bmesh.new()
            bmesh.ops.create_cone(tb, cap_ends=True, segments=4, radius1=0.045, radius2=0.0, depth=0.09)
            bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(sx * math.pi / 2, 3, "Y"))
            ob = to_obj(key + "_tip%d" % sx, tb, white, root, smooth=False, loc=(sx * (L * 0.46 + 0.07), 0, h / 2))
            outline(ob, 0.005)
    yf = -W * 0.45 - 0.006
    # red core slit along the front (tier 1 short, tier 2+ full length)
    ln = 0.12 if tier == 1 else 0.36
    box(key + "_slitbg", (ln + 0.02, 0.01, 0.034), (0, yf + 0.003, h / 2), flat("slit_k", lin((8, 4, 6))), root, bev=0, ink=0)
    crack(key + "_core", [(-ln / 2, yf - 0.003, h / 2), (ln / 2, yf - 0.003, h / 2)], 0.012, gm, root)
    if tier >= 2:  # rails along the top front and bottom front edges
        for z in (h * 0.94, h * 0.06):
            box(key + "_rail%.2f" % z, (L * 0.86, 0.02, 0.02), (0, -W * 0.46, z), silver, root, bev=0.004, ink=0.004)
    if tier == 3:  # emblem: white diamond plate + red gem
        pl = bmesh.new()
        bmesh.ops.create_circle(pl, cap_ends=True, segments=4, radius=0.07,
                                matrix=Matrix.Translation((0, yf - 0.008, h / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        bmesh.ops.extrude_face_region(pl, geom=list(pl.faces))
        ob = to_obj(key + "_plate", pl, white, root, smooth=False)
        outline(ob, 0.005)
        g = to_obj(key + "_gem", gem_bm(0.03), cel(key + "_gemc", DRED), root, smooth=False, loc=(0, yf - 0.03, h / 2))
        outline(g, 0.005)
    details(key, tier, root, h * 0.92, L * 0.4, W * 0.45)
    root.rotation_euler = (math.radians(24), math.radians(-12), math.radians(-24))
    return root


STYLE_MODE = globals().get("STYLE_MODE", "all")
NAMES = ["Enhance Stone", "Greater Enhance Stone", "Superior Enhance Stone"]  # user 2026-12-09: plain names
if STYLE_MODE == "b_icons":
    OUTB = os.path.join(REPO, "Assets", "Icons", "Items", "TemperStones", "B")
    os.makedirs(OUTB, exist_ok=True)
    setup_render(256, 256)
    for i, (key, name, dark, mid, glow) in enumerate(TIERS):
        for ob in list(sc.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        style_wrapped(["enhance_stone_1", "enhance_stone_2", "enhance_stone_3"][i], dark, mid, glow, i + 1, (0, 0, 0))
        camera((0, 0, 0.12), 0.85)
        sc.render.filepath = os.path.join(OUTB, "enhance_stone_%d.png" % (i + 1))
        bpy.ops.render.render(write_still=True, scene=sc.name)
    raise SystemExit
if STYLE_MODE == "b_show":
    for ob in list(sc.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    lab = flat("label", (0.9, 0.9, 0.95))
    for i, (key, name, dark, mid, glow) in enumerate(TIERS):
        style_wrapped("b_%d" % i, dark, mid, glow, i + 1, (i * 0.95, 0, 0))
        cu = bpy.data.curves.new("bl%d" % i, "FONT")
        cu.body, cu.size, cu.align_x = NAMES[i] + " / " + ["+1 ~ +4", "+5 ~ +7", "+8 ~ +10"][i], 0.065, "CENTER"
        lb = bpy.data.objects.new("bl%d" % i, cu)
        lb.location = (i * 0.95, 0, -0.32)
        lb.rotation_euler = (math.radians(90), 0, 0)
        lb.data.materials.append(lab)
        COLL.objects.link(lb)
    setup_render(1440, 620)
    sc.render.film_transparent = False
    camera((0.95, 0, 0.0), 3.0)
    sc.render.filepath = os.path.join(REPO, "docs", "asset_art", "enhance_stones_B.png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    raise SystemExit

for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
lab = flat("label", (0.9, 0.9, 0.95))
STYLES = [("A  RUNE", style_rune), ("B  WRAPPED", style_wrapped), ("C  PRISM", style_prism), ("D  CRACKED", style_cracked), ("E  SEALED", style_sealed)]
for r_, (title, fn) in enumerate(STYLES):
    z = -r_ * 0.75
    for c_, (key, name, dark, mid, glow) in enumerate(TIERS):
        if r_ == 0:
            cu2 = bpy.data.curves.new("tl%d" % c_, "FONT")
            cu2.body, cu2.size, cu2.align_x = name, 0.07, "CENTER"
            t2 = bpy.data.objects.new("tl%d" % c_, cu2)
            t2.location = (c_ * 0.95, 0, 0.5)
            t2.rotation_euler = (math.radians(90), 0, 0)
            t2.data.materials.append(lab)
            COLL.objects.link(t2)
        fn("%s_%d" % (key, r_), dark, mid, glow, c_ + 1, (c_ * 0.95, 0, z))
    cu = bpy.data.curves.new("lbl%d" % r_, "FONT")
    cu.body, cu.size, cu.align_x = title, 0.08, "RIGHT"
    lb = bpy.data.objects.new("lbl%d" % r_, cu)
    lb.location = (-0.5, 0, z + 0.05)
    lb.rotation_euler = (math.radians(90), 0, 0)
    lb.data.materials.append(lab)
    COLL.objects.link(lb)
setup_render(1400, 1750)
camera((0.75, 0, -1.4), 4.0)
sc.render.filepath = os.path.join(REPO, "docs", "asset_art", "temper_stones_styles.png")
print("styles ok")
