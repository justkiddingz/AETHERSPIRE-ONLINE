"""
Aetherspire - ROBUX SHOP icons (user 2026-12-09: "ทำ menu robux shop ... สินค้าสองชิ้นแรก เพิ่มขนาดกระเป๋า และ เพิ่มขนาดคลังเก็บของ
... เริ่มจากทำ icon ที่สื่อความหมายก่อน"). Same look as the approved craft orbs / enhance stones: cel bands from a fixed top-left
light + navy ink outline (craft_stones_anime.py helpers via temper_stones_anime.py lib).
  bag_expand    adventurer's leather backpack (gold buckles, navy bedroll on top) + gold "+" medallion
  vault_expand  navy storage chest with gold bands / corners / lock plate + gold "+" medallion
SHOP_MODE "show" -> docs/asset_art/robux_shop_icons.png (both, labelled) · "icons" -> Assets/Icons/Shop/<key>.png (256 px)
Run: REPO = r"<repo>"; SHOP_MODE = "show"; exec(open(REPO + r"/Assets/Blender/scripts/robux_shop_icons.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
_shop_mode = globals().get("SHOP_MODE", "show")
MODE = "lib"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "temper_stones_anime.py"), encoding="utf-8").read())
SHOP_MODE = _shop_mode
SHOP_ONLY = globals().get("SHOP_ONLY")  # list of item keys to build (None = all)
YAW_OFF = 0.0  # degrees added to every item's turn (SHOP_MODE "sway" animates it)

LEATHER, LEATHER_D = lin((116, 66, 34)), lin((78, 42, 22))
STITCH = lin((232, 200, 150))
NAVY, NAVY_D = lin((43, 58, 102)), lin((24, 32, 62))
GOLD, GOLD_D = lin((246, 205, 120)), lin((185, 138, 62))
KEYHOLE = lin((14, 16, 30))


def rbox(name, size, loc, m, root, bev=0.02, seg=2, ink=0.007, rot=None):
    """rounded box (bevelled edges, flat cel shading)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bev:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=seg, affect="EDGES")
    if rot:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=rot)
    ob = to_obj(name, bm, m, root, smooth=False, loc=loc)
    if ink:
        outline(ob, ink)
    return ob


def cyl(name, r, depth, loc, m, root, axis="X", seg=20, ink=0.007, half=False):
    """cylinder along an axis; half=True keeps only the top half (z >= 0) of an X-axis cylinder (chest lid)"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    rot = {"X": Matrix.Rotation(math.pi / 2, 3, "Y"), "Y": Matrix.Rotation(math.pi / 2, 3, "X"), "Z": Matrix.Identity(3)}[axis]
    if half:
        rot = Matrix.Rotation(math.pi / 2, 3, "Y")
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=rot)
    if half:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    ob = to_obj(name, bm, m, root, smooth=False, loc=loc)
    if ink:
        outline(ob, ink)
    return ob


def plus_badge(key, root, loc, r=0.09):
    """gold-rimmed navy medallion with a raised gold plus, facing the camera"""
    b = bpy.data.objects.new(key + "_badge", None)
    COLL.objects.link(b)
    b.parent = root
    b.location = loc
    # face the camera with the plus upright on screen (undo the parent's turn)
    b.rotation_euler = (root.rotation_euler.to_quaternion().inverted() @ CAM_DIR.to_track_quat("Z", "Y")).to_euler()
    gold, navy = cel("sh_gold", GOLD), cel("sh_navy", NAVY)
    cyl(key + "_rim", r, 0.035, (0, 0, 0), gold, b, axis="Z", seg=28, ink=0.008)
    cyl(key + "_disc", r * 0.8, 0.04, (0, 0, 0.004), flat("sh_navy_flat", NAVY_D), b, axis="Z", seg=28, ink=0)
    arm, th = r * 1.05, r * 0.3
    rbox(key + "_p1", (arm, th, 0.04), (0, 0, 0.03), gold, b, bev=0.008, ink=0.006)
    rbox(key + "_p2", (th, arm, 0.04), (0, 0, 0.03), gold, b, bev=0.008, ink=0.006)
    # small white glint top-left on the rim
    rbox(key + "_gl", (0.022, 0.01, 0.01), (-r * 0.55, r * 0.6, 0.03), flat("sh_white", (1, 1, 1)), b, bev=0.003, ink=0,
         rot=Matrix.Rotation(math.radians(-40), 3, "Z"))
    return b


def stitches(key, root, x0, x1, y, z, m):
    n = 7
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        rbox("%s_s%d" % (key, i), (0.018, 0.004, 0.006), (x, y, z), m, root, bev=0, ink=0)


def backpack(key, loc):
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(-30 + YAW_OFF))
    lea, dark, gold = cel("sh_lea", LEATHER), cel("sh_lea_d", LEATHER_D), cel("sh_gold", GOLD)
    st = flat("sh_stitch", STITCH)
    W, D, H = 0.34, 0.22, 0.38
    rbox(key + "_body", (W, D, H), (0, 0, H / 2), lea, root, bev=0.05, seg=3)
    # front pocket
    rbox(key + "_pocket", (W * 0.74, 0.07, H * 0.36), (0, -D / 2 - 0.02, H * 0.26), lea, root, bev=0.025)
    stitches(key + "_ps", root, -W * 0.3, W * 0.3, -D / 2 - 0.057, H * 0.42, st)
    # top flap over the front
    rbox(key + "_flap", (W * 1.04, D * 1.06, 0.07), (0, -0.005, H + 0.005), dark, root, bev=0.03)
    rbox(key + "_flapf", (W * 0.86, 0.045, H * 0.34), (0, -D / 2 - 0.012, H * 0.8), dark, root, bev=0.022)
    stitches(key + "_fs", root, -W * 0.36, W * 0.36, -D / 2 - 0.037, H * 0.66, st)
    # two straps + gold buckles
    for i, sx in enumerate((-0.075, 0.075)):
        rbox("%s_st%d" % (key, i), (0.035, 0.012, H * 0.5), (sx, -D / 2 - 0.05, H * 0.5), dark, root, bev=0.004, ink=0.005)
        rbox("%s_bk%d" % (key, i), (0.055, 0.02, 0.045), (sx, -D / 2 - 0.06, H * 0.46), gold, root, bev=0.008, ink=0.006)
        rbox("%s_bh%d" % (key, i), (0.026, 0.024, 0.016), (sx, -D / 2 - 0.065, H * 0.46), dark, root, bev=0.003, ink=0)
    # navy bedroll on top + its straps
    cyl(key + "_roll", 0.07, W * 1.15, (0, 0.01, H + 0.1), cel("sh_navy", NAVY), root, axis="X", seg=18)
    for i, sx in enumerate((-0.11, 0.11)):
        cyl("%s_rs%d" % (key, i), 0.074, 0.03, (sx, 0.01, H + 0.1), dark, root, axis="X", seg=18, ink=0.005)
    plus_badge(key, root, (0.16, -0.2, 0.08))
    return root


def chest(key, loc):
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(-30 + YAW_OFF))
    navy, gold, goldd = cel("sh_navy", NAVY), cel("sh_gold", GOLD), cel("sh_gold_d", GOLD_D)
    W, D, H = 0.46, 0.28, 0.2
    rbox(key + "_base", (W, D, H), (0, 0, H / 2), navy, root, bev=0.018)
    # plank lines on the front
    for i, z in enumerate((H * 0.36, H * 0.68)):
        rbox("%s_pl%d" % (key, i), (W * 0.9, 0.004, 0.006), (0, -D / 2 - 0.002, z), cel("sh_navy_d", NAVY_D), root, bev=0, ink=0)
    # rounded lid
    cyl(key + "_lid", D / 2, W, (0, 0, H), navy, root, half=True, seg=20)
    # gold bands over base + lid
    for i, sx in enumerate((-W * 0.36, W * 0.36)):
        rbox("%s_bb%d" % (key, i), (0.045, D + 0.012, H + 0.004), (sx, 0, H / 2), gold, root, bev=0.006, ink=0.006)
        cyl("%s_lb%d" % (key, i), D / 2 + 0.008, 0.045, (sx, 0, H), gold, root, half=True, seg=20, ink=0.006)
    # rim between base and lid
    rbox(key + "_rim", (W + 0.012, D + 0.012, 0.03), (0, 0, H), goldd, root, bev=0.006, ink=0.006)
    # lock plate + keyhole
    rbox(key + "_lock", (0.09, 0.025, 0.11), (0, -D / 2 - 0.012, H * 0.92), gold, root, bev=0.012, ink=0.007)
    kh = flat("sh_keyhole", KEYHOLE)
    cyl(key + "_kh1", 0.013, 0.01, (0, -D / 2 - 0.026, H * 0.95), kh, root, axis="Y", seg=12, ink=0)
    rbox(key + "_kh2", (0.01, 0.01, 0.026), (0, -D / 2 - 0.026, H * 0.86), kh, root, bev=0, ink=0)
    # feet
    for i, (fx, fy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        rbox("%s_ft%d" % (key, i), (0.05, 0.05, 0.03), (fx * (W / 2 - 0.03), fy * (D / 2 - 0.03), -0.012), goldd, root, bev=0.008, ink=0.005)
    plus_badge(key, root, (0.2, -0.22, 0.06))
    return root


def shop_gem(key, loc):
    """top-bar button for the Robux shop: a faceted hexagon gem (ice-blue / white) in a gold setting"""
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(-30 + YAW_OFF))
    ice, ice_d = cel("sh_ice", lin((150, 215, 255))), cel("sh_ice_d", lin((70, 140, 230)))
    gold = cel("sh_gold", GOLD)
    # gold setting: hexagon ring
    cyl(key + "_set", 0.2, 0.04, (0, 0, 0.07), gold, root, axis="Z", seg=6, ink=0.008)
    # gem: hex crown (top table + bevelled sides) built as a 6-sided cone, and a pavilion under it
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.18, radius2=0.09, depth=0.12)
    ob = to_obj(key + "_crown", bm, ice, root, smooth=False, loc=(0, 0, 0.13))
    # facets read as a gem: table white-ice, the six sides alternate light / deep blue
    ob.data.materials.append(cel("sh_ice_w", lin((225, 245, 255))))
    ob.data.materials.append(ice_d)
    k = 0
    for f in ob.data.polygons:
        if f.normal.z > 0.9:
            f.material_index = 1
        elif abs(f.normal.z) < 0.9 and f.normal.z > -0.9:
            f.material_index = 2 if k % 2 else 0
            k += 1
    outline(ob, 0.008)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0, radius2=0.18, depth=0.14)
    ob = to_obj(key + "_pav", bm, ice_d, root, smooth=False, loc=(0, 0, 0.0))
    outline(ob, 0.008)
    # white facet glints on the table
    white = flat("sh_white", (1, 1, 1))
    rbox(key + "_g1", (0.045, 0.012, 0.004), (-0.025, -0.015, 0.192), white, root, bev=0, ink=0, rot=Matrix.Rotation(math.radians(35), 3, "Z"))
    rbox(key + "_g2", (0.018, 0.018, 0.004), (0.03, -0.035, 0.192), white, root, bev=0, ink=0)
    root.rotation_euler = (math.radians(24), 0, math.radians(-14))
    return root


def mult_badge(key, root, loc, text, ring, r=0.13):
    """round badge with a raised number (x2 / x3) facing the camera; ring colour tells the tier"""
    b = bpy.data.objects.new(key + "_mb", None)
    COLL.objects.link(b)
    b.parent = root
    b.location = loc
    b.rotation_euler = (root.rotation_euler.to_quaternion().inverted() @ CAM_DIR.to_track_quat("Z", "Y")).to_euler()
    gold = cel("sh_gold", GOLD)
    cyl(key + "_mrim", r, 0.035, (0, 0, 0), gold, b, axis="Z", seg=32, ink=0.008)
    cyl(key + "_mring", r * 0.86, 0.04, (0, 0, 0.003), cel(key + "_ringc", ring), b, axis="Z", seg=32, ink=0)
    cyl(key + "_mdisc", r * 0.7, 0.045, (0, 0, 0.006), flat("sh_navy_flat", NAVY_D), b, axis="Z", seg=32, ink=0)
    cu = bpy.data.curves.new(key + "_txt", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = text, r * {1: 1.1, 2: 1.05, 3: 0.8, 4: 0.66}.get(len(text), 0.62), "CENTER", "CENTER"
    cu.extrude = 0.012
    try:
        cu.font = bpy.data.fonts.load(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "arialbd.ttf"), check_existing=True)
    except Exception:
        pass
    t = bpy.data.objects.new(key + "_txt", cu)
    t.data.materials.append(cel("sh_gold_hi", lin((255, 226, 140))))
    COLL.objects.link(t)
    t.parent = b
    t.location = (0, -r * 0.04, 0.04)
    rbox(key + "_mgl", (0.026, 0.01, 0.01), (-r * 0.55, r * 0.62, 0.03), flat("sh_white", (1, 1, 1)), b, bev=0.003, ink=0,
         rot=Matrix.Rotation(math.radians(-40), 3, "Z"))
    return b


def exp_hourglass(key, loc, text, ring, sand):
    """EXP boost (user 2026-12-09: shop EXP +100% / +200% for 30 min, ADDED to the base like the bottles - not a multiplier): gold-framed hourglass of glowing EXP sand + a tier badge"""
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(-30 + YAW_OFF))
    gold, goldd, navy = cel("sh_gold", GOLD), cel("sh_gold_d", GOLD_D), cel("sh_navy", NAVY)
    H = 0.44
    # top + bottom plates (navy with gold trim)
    for i, z in enumerate((0.0, H)):
        cyl("%s_pl%d" % (key, i), 0.17, 0.045, (0, 0, z), navy, root, axis="Z", seg=6, ink=0.008)
        cyl("%s_pt%d" % (key, i), 0.178, 0.014, (0, 0, z + (0.026 if i == 0 else -0.026)), gold, root, axis="Z", seg=6, ink=0.006)
    # three gold posts
    for k in range(3):
        a = math.radians(90 + k * 120)
        cyl("%s_post%d" % (key, k), 0.016, H - 0.04, (0.13 * math.cos(a), 0.13 * math.sin(a), H / 2), goldd, root, axis="Z", seg=10, ink=0.006)
    # glass: two cones tip to tip, see-through pale
    glass = cel("sh_glass_" + key, lin((215, 235, 255)), alpha=0.16)
    for i, (r1, r2, z) in enumerate(((0.115, 0.012, H * 0.28), (0.012, 0.115, H * 0.72))):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r1, radius2=r2, depth=H * 0.44)
        ob = to_obj("%s_gl%d" % (key, i), bm, glass, root, smooth=True, loc=(0, 0, z))
        outline(ob, 0.006)
    # glowing sand: a heap at the bottom, a smaller heap on top, a thin stream between
    sm = cel("sh_sand_" + key, sand)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.1, radius2=0.03, depth=0.1)
    to_obj(key + "_sb", bm, sm, root, smooth=True, loc=(0, 0, 0.085))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.012, radius2=0.07, depth=0.07)
    to_obj(key + "_st", bm, sm, root, smooth=True, loc=(0, 0, H * 0.66))
    cyl(key + "_stream", 0.006, H * 0.36, (0, 0, H * 0.4), flat("sh_sandf_" + key, sand), root, axis="Z", seg=8, ink=0)
    mult_badge(key, root, (0.17, -0.2, 0.08), text, ring)
    exp_word(key, root, (-0.1, -0.24, H * 0.78), sand)
    return root


def exp_word(key, root, loc, glow, word="EXP", size=0.15):
    """(user 2026-12-09) a floating "EXP" word in front of the hourglass: chunky gold letters, navy ink edge, a soft glow plate behind"""
    b = bpy.data.objects.new(key + "_ew", None)
    COLL.objects.link(b)
    b.parent = root
    b.location = loc
    b.rotation_euler = (root.rotation_euler.to_quaternion().inverted() @ CAM_DIR.to_track_quat("Z", "Y")
                        @ Matrix.Rotation(math.radians(8), 4, "Z").to_quaternion()).to_euler()
    font = bpy.data.fonts.load(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "arialbd.ttf"), check_existing=True)
    for i, (name, ext, off, mat) in enumerate((("_ewink", 0.02, -0.012, flat("sh_ink_txt", NAVY_D)),
                                              ("_ewtxt", 0.016, 0.0, cel("sh_gold_hi", lin((255, 226, 140)))))):
        cu = bpy.data.curves.new(key + name, "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = word, size, "CENTER", "CENTER"
        cu.font = font
        cu.extrude = ext
        if i == 0:
            cu.offset = 0.011  # fattened copy behind = ink outline
        t = bpy.data.objects.new(key + name, cu)
        t.data.materials.append(mat)
        COLL.objects.link(t)
        t.parent = b
        t.location = (0, 0, off)
    # little white shine on the E
    rbox(key + "_ewgl", (0.02, 0.008, 0.006), (-size * 0.57 * len(word) / 3, size * 0.23, 0.02), flat("sh_white", (1, 1, 1)), b, bev=0.002, ink=0,
         rot=Matrix.Rotation(math.radians(-40), 3, "Z"))
    return b


SACK, SACK_D = lin((184, 132, 78)), lin((122, 82, 46))
COIN_ROWS = {  # (user 2026-12-09) gold packs: the pile grows with the amount
    1: [(0.2, -0.12, 0.0, 30, 10)],
    2: [(0.2, -0.12, 0.0, 30, 10), (-0.19, -0.1, 0.0, -20, 8), (0.12, -0.2, 0.0, 70, 15)],
    3: [(0.2, -0.12, 0.0, 30, 10), (-0.19, -0.1, 0.0, -20, 8), (0.12, -0.2, 0.0, 70, 15), (-0.08, -0.22, 0.0, 10, 20),
        (0.21, -0.1, 0.022, 50, 12), (-0.2, -0.08, 0.022, 0, 10), (0.02, -0.24, 0.0, 40, 6)],
}


def coin(name, root, loc, yaw, tilt, r=0.055):
    c = bpy.data.objects.new(name, None)
    COLL.objects.link(c)
    c.parent = root
    c.location = loc
    c.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
    cyl(name + "_e", r, 0.016, (0, 0, 0.008), cel("sh_gold_d", GOLD_D), c, axis="Z", seg=24, ink=0.006)
    cyl(name + "_f", r * 0.92, 0.018, (0, 0, 0.009), cel("sh_gold", GOLD), c, axis="Z", seg=24, ink=0)
    cyl(name + "_i", r * 0.62, 0.02, (0, 0, 0.009), cel("sh_gold_hi", lin((255, 226, 140))), c, axis="Z", seg=24, ink=0)
    return c


def sack(key, root, off, k, open_top=False):
    """one cloth money sack tied with gold rope, a coin stamp on the front; off = (x, y), k = size"""
    cloth, clothd, gold = cel("sh_sack", SACK), cel("sh_sack_d", SACK_D), cel("sh_gold", GOLD)
    ox, oy = off
    R = 0.17 * k
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=R)
    for v in bm.verts:
        v.co.z *= 0.92
        if v.co.z < -R * 0.6:
            v.co.z = -R * 0.6
    outline(to_obj(key + "_body", bm, cloth, root, smooth=True, loc=(ox, oy, R * 0.6)), 0.008)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=R * 0.55, radius2=R * 0.32, depth=R * 0.35)
    outline(to_obj(key + "_neck", bm, cloth, root, smooth=True, loc=(ox, oy, R * 1.62)), 0.007)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=R * 0.3, radius2=R * 0.62, depth=R * 0.42)
    outline(to_obj(key + "_top", bm, clothd, root, smooth=False, loc=(ox, oy, R * 1.98)), 0.007)
    bpy.ops.mesh.primitive_torus_add(major_radius=R * 0.5, minor_radius=R * 0.085, major_segments=24, minor_segments=8)
    t = bpy.context.active_object
    t.name = key + "_rope"
    t.data.materials.append(gold)
    t.parent = root
    t.location = (ox, oy, R * 1.76)
    outline(t, 0.006)
    cyl(key + "_stamp", R * 0.36, 0.02, (ox, oy - R * 0.93, R * 0.62), gold, root, axis="Y", seg=24, ink=0.006)
    cyl(key + "_stamp2", R * 0.22, 0.024, (ox, oy - R * 0.95, R * 0.62), cel("sh_gold_d", GOLD_D), root, axis="Y", seg=24, ink=0)
    if open_top:  # coins heaped in the open mouth
        for i, (x, y, yaw, tilt) in enumerate(((0.0, 0.0, 20, 35), (0.04, -0.02, 80, -30), (-0.04, 0.01, -40, 25))):
            coin("%s_top%d" % (key, i), root, (ox + x * k, oy + y * k, R * 2.2), yaw, tilt, r=0.04 * k)
    return R


# (user 2026-12-09: "เพิ่มจำนวนถุงตามจำนวนเงิน") 1K = 1 sack, 10K = 2, 100K = 3, 1M = 4 + spilled coins; (x, y, size)
SACK_LAYOUT = {
    1: [(0.0, 0.0, 1.1)],
    2: [(-0.13, 0.07, 0.9), (0.1, -0.05, 0.98)],
    3: [(-0.17, 0.1, 0.8), (0.16, 0.1, 0.8), (-0.01, -0.07, 0.92)],
    4: [(-0.18, 0.12, 0.76), (0.17, 0.12, 0.76), (-0.12, -0.08, 0.82), (0.11, -0.1, 0.86)],
}


def gold_sack(key, loc, tier, label, ring):
    """Gold pack (user 2026-12-09): more sacks for more gold, coins around, floating GOLD word + amount badge"""
    root = bpy.data.objects.new(key, None)
    COLL.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(-30 + YAW_OFF))
    top = 0
    for i, (x, y, k) in enumerate(SACK_LAYOUT[tier]):
        top = max(top, sack("%s_s%d" % (key, i), root, (x, y), k, open_top=(tier >= 3 and i == len(SACK_LAYOUT[tier]) - 1)) * 2.1)
    for i, (x, y, z, yaw, tilt) in enumerate(COIN_ROWS[min(tier, 3)]):
        coin("%s_c%d" % (key, i), root, (x * 1.25, y * 1.1, z), yaw, tilt)
    if tier >= 4:
        for i, (x, y, z, yaw, tilt) in enumerate(((0.3, 0.0, 0.0, 10, 5), (0.29, -0.02, 0.02, 60, 8), (-0.3, 0.0, 0.0, 30, 6), (-0.28, -0.04, 0.02, 70, 9))):
            coin("%s_x%d" % (key, i), root, (x, y, z), yaw, tilt)
    mult_badge(key, root, (0.26, -0.24, 0.05), label, ring, r=0.1)
    exp_word(key, root, (-0.15, -0.28, top * 0.95), GOLD, word="GOLD", size=0.12)
    return root


GOLD_PACKS = [("gold_1k", 1, "1K", lin((70, 170, 255))), ("gold_10k", 2, "10K", lin((160, 100, 255))),
              ("gold_100k", 3, "100K", lin((255, 150, 60))), ("gold_1m", 4, "1M", lin((235, 60, 80)))]


ITEMS = [("bag_expand", "Bag +40 slots", backpack), ("vault_expand", "Storage +40 slots", chest), ("shop_button", "Shop button", shop_gem),
         ("exp_x2", "EXP +100% 30 min", lambda k, l: exp_hourglass(k, l, "+100%", lin((70, 170, 255)), lin((255, 214, 90)))),
         ("exp_x3", "EXP +200% 30 min", lambda k, l: exp_hourglass(k, l, "+200%", lin((235, 80, 120)), lin((255, 150, 70))))]
ITEMS += [(k, "Gold " + lb, (lambda t, lb, rc: (lambda kk, ll: gold_sack(kk, ll, t, lb, rc)))(t, lb, rc)) for k, t, lb, rc in GOLD_PACKS]
if SHOP_ONLY:
    ITEMS = [it for it in ITEMS if it[0] in SHOP_ONLY]

for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

if SHOP_MODE == "sway":
    # (user 2026-12-09: "เปลี่ยนจาก 2D เป็น 3D ลอยขึ้นลงช้าๆ") 16 frames of a gentle yaw sway (+-16 deg) per shop item -> Assets/Icons/Shop/sway/<key>_NN.png;
    # tools/icons/shop_icons_crop.py packs them into one sprite sheet per item, the game plays it + a slow float (RobuxShopClient)
    OUTW = os.path.join(REPO, "Assets", "Icons", "Shop", "sway")
    os.makedirs(OUTW, exist_ok=True)
    setup_render(256, 256)
    for key, name, fn in ITEMS[:2]:
        for f in range(16):
            for ob in list(sc.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            YAW_OFF = 16.0 * math.sin(2 * math.pi * f / 16)
            fn(key, (0, 0, 0))
            camera((0, 0, 0.2), 0.9)
            sc.render.filepath = os.path.join(OUTW, "%s_%02d.png" % (key, f))
            bpy.ops.render.render(write_still=True, scene=sc.name)
    YAW_OFF = 0.0
    print("sway ok")
elif SHOP_MODE == "icons":
    OUTS = os.path.join(REPO, "Assets", "Icons", "Shop")
    os.makedirs(OUTS, exist_ok=True)
    setup_render(256, 256)
    for key, name, fn in ITEMS:
        for ob in list(sc.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        fn(key, (0, 0, 0))
        camera((0, 0, 0.2), 0.78)
        sc.render.filepath = os.path.join(OUTS, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", key)
else:
    lab = flat("label", (0.9, 0.9, 0.95))
    for i, (key, name, fn) in enumerate(ITEMS):
        fn(key, (i * 0.9, 0, 0))
        cu = bpy.data.curves.new("lbl_" + key, "FONT")
        cu.body, cu.size, cu.align_x = name, 0.065, "CENTER"
        lb = bpy.data.objects.new("lbl_" + key, cu)
        lb.location = (i * 0.9, 0, -0.22)
        lb.rotation_euler = (math.radians(90), 0, 0)
        lb.data.materials.append(lab)
        COLL.objects.link(lb)
    setup_render(1600, 640)
    sc.render.film_transparent = False
    camera((0.9, 0, 0.12), 2.6)
    sc.render.filepath = os.path.join(REPO, "docs", "asset_art", "robux_shop_icons.png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("show ok")
