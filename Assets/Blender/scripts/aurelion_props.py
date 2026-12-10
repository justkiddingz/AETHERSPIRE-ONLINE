"""Aurelion town dressing kit (user 2026-12-10): every prop proposed for the "too empty" capital, modelled + coloured + laid out in rows.
    Row 1 STREET   : market stall (fruit), market stall (cloth), handcart, wagon, cargo (barrels / crates / sacks)
    Row 2 PLAZA    : bench, flower planter, banner pole, notice board, aether monument
    Row 3 SKY+LIFE : balloon A, balloon B (linked from aurelion_balloons.blend), bunting string, lantern string,
                     pigeons, butterflies, drifting petals
Palette = the town: navy roofs, cream walls, gold trim, pale blue-grey stone, teal accents.
Run through the Blender MCP:  exec(open(r"<this file>").read())   (run aurelion_balloons.py first: row 3 links its balloons)
Builds a NEW scene "AurelionProps"; renders 3 previews to Assets/Blender/AurelionProps/. 1 Blender unit = 1 m.
"""
import math
import os
import random
import bmesh
import bpy
from mathutils import Vector

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AurelionProps"
BALLOON_BLEND = os.path.join(OUT, "aurelion_balloons.blend")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

for sc in list(bpy.data.scenes):
    if sc.name == "AurelionProps":
        bpy.data.scenes.remove(sc)
scene = bpy.data.scenes.new("AurelionProps")
bpy.context.window.scene = scene


def rgb(r, g, b):
    return (r / 255.0, g / 255.0, b / 255.0, 1.0)


_mats = {}


def mat(name, color, rough=0.6, emit=0.0, metal=0.0):
    key = "AP_" + name
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0:
        for k in ("Emission Color", "Emission"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = color
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit
    _mats[key] = m
    return m


NAVY = mat("navy", rgb(18, 30, 92))
NAVY2 = mat("navy2", rgb(40, 62, 130))
GOLD = mat("gold", rgb(255, 172, 24), 0.4)
CREAM = mat("cream", rgb(250, 240, 214))
TEAL = mat("teal", rgb(22, 150, 170))
TEAL2 = mat("teal2", rgb(84, 196, 196))
RED = mat("red", rgb(214, 70, 70))
WICKER = mat("wicker", rgb(160, 108, 58), 0.85)
WOOD = mat("wood", rgb(150, 98, 54), 0.8)
WOOD_L = mat("wood_l", rgb(196, 140, 84), 0.8)
WOOD_D = mat("wood_d", rgb(96, 62, 36), 0.85)
ROPE = mat("rope", rgb(86, 62, 40), 0.9)
METAL = mat("metal", rgb(70, 74, 88), 0.35, metal=0.8)
STONE = mat("stone", rgb(186, 192, 214), 0.85)
STONE_D = mat("stone_d", rgb(140, 148, 176), 0.85)
GROUND = mat("ground", rgb(122, 126, 152), 0.95)
SAND = mat("sand", rgb(214, 196, 150), 0.9)
GREEN = mat("green", rgb(70, 160, 80), 0.8)
LEAF = mat("leaf", rgb(46, 120, 66), 0.8)
PINK = mat("pink", rgb(244, 130, 170), 0.7)
YELLOW = mat("yellow", rgb(255, 214, 70), 0.7)
WHITE = mat("white", rgb(255, 255, 255), 0.7)
ORANGE = mat("orange", rgb(240, 130, 40), 0.7)
APPLE = mat("apple", rgb(190, 40, 48), 0.5)
PEAR = mat("pear", rgb(170, 205, 70), 0.6)
PURPLE = mat("purple", rgb(150, 90, 200), 0.7)
SOIL = mat("soil", rgb(88, 62, 44), 0.95)
PAPER = mat("paper", rgb(248, 236, 200), 0.9)
PIGEON = mat("pigeon", rgb(128, 136, 158), 0.8)
PIGEON_D = mat("pigeon_d", rgb(84, 92, 116), 0.8)
BEAK = mat("beak", rgb(240, 150, 60), 0.6)
LANT_R = mat("lant_r", rgb(255, 96, 52), 0.4, emit=1.3)
LANT_Y = mat("lant_y", rgb(255, 196, 70), 0.4, emit=1.3)
LANT_T = mat("lant_t", rgb(70, 215, 225), 0.4, emit=1.2)
CRYSTAL = mat("crystal", rgb(60, 200, 245), 0.2, emit=1.4)
LABEL = mat("label", rgb(18, 30, 92), 0.9)


def new_obj(name, bm, mats_list, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats_list:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    scene.collection.objects.link(e)
    if parent:
        e.parent = parent
    return e


def box(name, parent, size, loc, m, taper=1.0, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
        if v.co.z > 0:
            v.co.x *= taper
            v.co.y *= taper
    ob = new_obj(name, bm, [m], parent, loc)
    ob.rotation_euler = rot
    return ob


def cyl(name, parent, a, b, radius, m, verts=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=radius, radius2=radius, depth=d.length)
    ob = new_obj(name, bm, [m], parent, (a + b) / 2)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    return ob


def cone(name, parent, loc, r1, r2, depth, m, verts=8, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r1, radius2=r2, depth=depth)
    ob = new_obj(name, bm, [m], parent, loc)
    ob.rotation_euler = rot
    return ob


def sphere(name, parent, loc, r, m, scale=(1, 1, 1), sub=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    return new_obj(name, bm, [m], parent, loc)


def ring(name, parent, z, r, h, m, seg=12, loc_xy=(0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=seg, radius1=r, radius2=r, depth=h)
    ob = new_obj(name, bm, [m], parent, (loc_xy[0], loc_xy[1], z))
    ob.rotation_euler[2] = math.pi / seg
    return ob


def torus(name, parent, loc, major, minor, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=16, minor_segments=5, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(m)
    ob.parent = parent
    return ob


def tri(name, parent, pts, m, loc=(0, 0, 0), double=True):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in pts]
    bm.faces.new(v)
    if double:
        v2 = [bm.verts.new((p[0], p[1] + 0.01, p[2])) for p in pts]
        bm.faces.new(v2[::-1])
    return new_obj(name, bm, [m], parent, loc)


def diamond(name, parent, loc, w, h, m, t=0.04):
    bm = bmesh.new()
    pts = [(0, h), (w, 0), (0, -h), (-w, 0)]
    f = [bm.verts.new((x, -t, z)) for x, z in pts]
    b = [bm.verts.new((x, t, z)) for x, z in pts]
    bm.faces.new(f[::-1])
    bm.faces.new(b)
    for i in range(4):
        bm.faces.new((f[i], f[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    return new_obj(name, bm, [m], parent, loc)


def wheel(parent, loc, r, thick, m=WOOD_D, hub=GOLD):
    root = empty("Wheel", loc, parent)
    root.rotation_euler = (math.pi / 2, 0, 0)
    cyl("Rim", root, (0, 0, -thick / 2), (0, 0, thick / 2), r, m, 12)
    cyl("RimHole", root, (0, 0, -thick / 2 - 0.005), (0, 0, thick / 2 + 0.005), r * 0.72, WOOD, 12)
    for k in range(3):
        box("Spoke", root, (r * 1.7, 0.07, thick * 0.7), (0, 0, 0), m, rot=(0, 0, k * math.pi / 3))
    cyl("Hub", root, (0, 0, -thick * 0.7), (0, 0, thick * 0.7), r * 0.18, hub, 8)
    return root


def label(text, loc):
    cu = bpy.data.curves.new("lbl", "FONT")
    cu.body = text
    cu.size = 0.42
    cu.align_x = "CENTER"
    cu.extrude = 0.02
    ob = bpy.data.objects.new("LBL_" + text, cu)
    ob.location = loc
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.data.materials.append(LABEL)
    scene.collection.objects.link(ob)
    return ob


def catenary(p0, p1, sag, n):
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t)
        p.z -= sag * (1 - (2 * t - 1) ** 2)
        pts.append(p)
    return pts


def pole(parent, loc, h, top=GOLD):
    cyl("Pole", parent, (loc[0], loc[1], loc[2]), (loc[0], loc[1], loc[2] + h), 0.09, METAL, 6)
    sphere("PoleTop", parent, (loc[0], loc[1], loc[2] + h + 0.1), 0.15, top)
    box("PoleBase", parent, (0.5, 0.5, 0.18), (loc[0], loc[1], loc[2] + 0.09), STONE_D)


# ====================================================================== ROW 1 : STREET
def awning(parent, y_back, y_front, z_back, z_front, width, n, ma, mb):
    bm = bmesh.new()
    w = width / n
    for k in range(n):
        x0, x1 = -width / 2 + k * w, -width / 2 + (k + 1) * w
        xm = (x0 + x1) / 2
        f = bm.faces.new([bm.verts.new(p) for p in ((x0, y_back, z_back), (x0, y_front, z_front), (x1, y_front, z_front), (x1, y_back, z_back))])
        f.material_index = k % 2
        t = bm.faces.new([bm.verts.new(p) for p in ((x0, y_front, z_front), (x0, y_front - 0.02, z_front - 0.02), (xm, y_front - 0.18, z_front - 0.34), (x1, y_front - 0.02, z_front - 0.02), (x1, y_front, z_front))])
        t.material_index = k % 2
    return new_obj("Awning", bm, [ma, mb], parent)


def stall(name, ma, mb, kind):
    root = empty(name)
    box("Counter", root, (2.8, 1.2, 0.9), (0, 0, 0.45), WOOD)
    box("CounterTop", root, (3.0, 1.4, 0.1), (0, 0, 0.95), WOOD_L)
    box("CounterTrim", root, (2.9, 0.06, 0.16), (0, -0.62, 0.65), WOOD_D)
    for sx in (-1.4, 1.4):
        cyl("PostF", root, (sx, -0.7, 0), (sx, -0.7, 2.35), 0.07, WOOD_D)
        cyl("PostB", root, (sx, 0.75, 0), (sx, 0.75, 2.75), 0.07, WOOD_D)
    box("Shelf", root, (2.7, 0.3, 0.07), (0, 0.72, 1.55), WOOD_L)
    box("BackBoard", root, (2.8, 0.06, 1.0), (0, 0.78, 1.15), WOOD_D)
    awning(root, 0.9, -1.05, 2.78, 2.34, 3.3, 6, ma, mb)
    box("Sign", root, (1.3, 0.07, 0.42), (0, -1.0, 2.0), GOLD)
    for sx in (-0.5, 0.5):
        cyl("SignRope", root, (sx, -0.98, 2.3), (sx, -1.0, 2.2), 0.012, ROPE, 4)
    if kind == "fruit":
        for k, x in enumerate((-0.95, 0, 0.95)):
            box("Crate", root, (0.8, 0.6, 0.26), (x, -0.1, 1.13), WOOD_D)
            fm = (APPLE, ORANGE, PEAR)[k]
            for i in range(2):
                for j in range(3):
                    sphere("Fruit", root, (x - 0.24 + j * 0.24, -0.25 + i * 0.3, 1.34), 0.12, fm)
        for k, x in enumerate((-1.0, 1.0)):
            sphere("Melon", root, (x, 0.6, 1.72), 0.22, GREEN, (1, 1, 0.9))
    else:
        cols = (TEAL, RED, NAVY2, CREAM, GOLD, TEAL2)
        for k, m in enumerate(cols):
            cyl("Bolt", root, (-1.1 + k * 0.44, -0.1, 1.0), (-1.1 + k * 0.44, -0.1, 1.55), 0.15, m, 8)
        for k, m in enumerate((RED, TEAL, NAVY2)):
            box("Folded", root, (0.5, 0.4, 0.12), (-0.85 + k * 0.85, 0.65, 1.62 + 0.0), m)
            box("Folded", root, (0.46, 0.38, 0.1), (-0.85 + k * 0.85, 0.65, 1.74), CREAM)
    return root


def handcart():
    root = empty("Handcart")
    box("Bed", root, (1.7, 1.0, 0.12), (0, 0, 0.62), WOOD)
    for sy in (-0.5, 0.5):
        box("Rail", root, (1.7, 0.07, 0.34), (0, sy, 0.82), WOOD_D)
    box("RailB", root, (0.07, 1.0, 0.34), (-0.85, 0, 0.82), WOOD_D)
    box("RailF", root, (0.07, 1.0, 0.2), (0.85, 0, 0.76), WOOD_D)
    cyl("Axle", root, (0, -0.65, 0.42), (0, 0.65, 0.42), 0.05, METAL)
    for sy in (-0.62, 0.62):
        wheel(root, (0, sy, 0.42), 0.42, 0.1)
    for sy in (-0.32, 0.32):
        cyl("Handle", root, (0.8, sy, 0.66), (2.0, sy, 0.98), 0.05, WOOD_L)
    cyl("Prop", root, (1.8, -0.32, 0.93), (1.9, -0.32, 0.0), 0.04, WOOD_D)
    for k, (x, y) in enumerate(((-0.35, -0.2), (0.25, 0.15), (-0.2, 0.28))):
        sphere("Sack", root, (x, y, 0.95), 0.32, CREAM, (1, 0.9, 1.0))
        cone("SackTie", root, (x, y, 1.28), 0.09, 0.02, 0.14, GOLD, 6)
    box("Crate", root, (0.5, 0.5, 0.32), (0.45, -0.15, 0.88), WOOD_L, rot=(0, 0, 0.3))
    return root


def wagon():
    root = empty("Wagon")
    box("Bed", root, (3.2, 1.5, 0.15), (0, 0, 0.95), WOOD)
    for sy in (-0.75, 0.75):
        box("Side", root, (3.2, 0.08, 0.5), (0, sy, 1.25), WOOD_D)
    box("Back", root, (0.08, 1.5, 0.5), (-1.6, 0, 1.25), WOOD_D)
    box("Seat", root, (0.5, 1.3, 0.1), (1.35, 0, 1.55), WOOD_L)
    box("SeatBack", root, (0.08, 1.3, 0.4), (1.1, 0, 1.75), WOOD_L)
    for ax in (-0.95, 1.0):
        cyl("Axle", root, (ax, -0.95, 0.55), (ax, 0.95, 0.55), 0.06, METAL)
        for sy in (-0.92, 0.92):
            wheel(root, (ax, sy, 0.55), 0.58 if ax < 0 else 0.5, 0.14)
    box("Tongue", root, (1.9, 0.12, 0.1), (2.55, 0, 0.62), WOOD_D)
    box("Yoke", root, (0.1, 0.9, 0.1), (3.5, 0, 0.66), WOOD_D)
    # canvas hood: half-barrel over the bed, cream with navy stripes + gold ribs
    bm = bmesh.new()
    n = 10
    x0, x1 = -1.5, 0.95
    ring_pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        ring_pts.append((math.cos(a) * 0.72, 1.05 + math.sin(a) * 0.85))
    for i in range(n):
        f = bm.faces.new([bm.verts.new(p) for p in ((x0, ring_pts[i][0], ring_pts[i][1]), (x1, ring_pts[i][0], ring_pts[i][1]),
                                                    (x1, ring_pts[i + 1][0], ring_pts[i + 1][1]), (x0, ring_pts[i + 1][0], ring_pts[i + 1][1]))])
        f.material_index = 1 if i in (3, 4, 5, 6) and i % 2 == 1 else 0
    hood = new_obj("Hood", bm, [CREAM, NAVY], root)
    for k, x in enumerate((-1.45, -0.55, 0.9)):
        for i in range(n):
            cyl("Rib", root, (x, ring_pts[i][0], ring_pts[i][1]), (x, ring_pts[i + 1][0], ring_pts[i + 1][1]), 0.035, GOLD, 4)
    for k, y in enumerate((-0.35, 0.3)):
        sphere("Sack", root, (-1.2, y, 1.25), 0.3, SAND, (1, 0.9, 0.9))
    return root


def cargo():
    root = empty("Cargo")
    for k, (x, y) in enumerate(((-1.2, 0.0), (-0.3, 0.45))):
        b = cyl("Barrel", root, (x, y, 0), (x, y, 0.95), 0.42, WOOD, 12)
        for z in (0.2, 0.75):
            ring("Hoop", root, z, 0.45, 0.07, GOLD, 12, (x, y))
        ring("Lid", root, 0.95, 0.4, 0.05, WOOD_D, 12, (x, y))
    box("Crate1", root, (0.9, 0.9, 0.7), (0.9, 0.0, 0.35), WOOD_L, rot=(0, 0, 0.1))
    box("Crate2", root, (0.8, 0.8, 0.65), (0.95, 0.05, 1.02), WOOD, rot=(0, 0, -0.25))
    box("Crate3", root, (0.7, 0.7, 0.55), (1.9, 0.3, 0.28), WOOD_L, rot=(0, 0, 0.5))
    for k, (x, y, s) in enumerate(((-0.1, -0.6, 1.0), (0.5, -0.7, 0.85), (-0.7, -0.8, 0.9))):
        sphere("Sack", root, (x, y, 0.3 * s), 0.38 * s, CREAM if k != 1 else SAND, (1, 0.95, 0.9))
        cone("Tie", root, (x, y, 0.66 * s), 0.1, 0.02, 0.15, GOLD, 6)
    return root


# ====================================================================== ROW 2 : PLAZA
def bench():
    root = empty("Bench")
    box("Seat", root, (2.0, 0.55, 0.1), (0, 0, 0.55), WOOD_L)
    for k in range(3):
        box("Slat", root, (2.0, 0.12, 0.05), (0, -0.2 + k * 0.2, 0.62), WOOD)
    box("Back", root, (2.0, 0.08, 0.42), (0, 0.27, 0.9), WOOD_L, rot=(math.radians(-8), 0, 0))
    box("BackTop", root, (2.06, 0.1, 0.07), (0, 0.3, 1.12), GOLD, rot=(math.radians(-8), 0, 0))
    for sx in (-0.88, 0.88):
        box("Side", root, (0.14, 0.62, 0.55), (sx, 0.02, 0.27), STONE)
        box("SideCap", root, (0.18, 0.66, 0.08), (sx, 0.02, 0.58), GOLD)
        box("Arm", root, (0.1, 0.5, 0.08), (sx, 0.0, 0.88), STONE_D)
        box("ArmPost", root, (0.1, 0.1, 0.3), (sx, -0.2, 0.74), STONE_D)
    return root


def planter():
    root = empty("Planter")
    box("Box", root, (1.7, 0.7, 0.55), (0, 0, 0.28), STONE)
    box("Trim", root, (1.8, 0.8, 0.1), (0, 0, 0.58), GOLD)
    box("TrimN", root, (1.74, 0.74, 0.06), (0, 0, 0.1), STONE_D)
    box("Soil", root, (1.6, 0.6, 0.08), (0, 0, 0.64), SOIL)
    for k in range(7):
        x = -0.65 + k * 0.22
        sphere("Bush", root, (x, random.uniform(-0.12, 0.12), 0.78), 0.2, LEAF if k % 2 else GREEN, (1, 1, 0.8))
    for k in range(11):
        x = -0.7 + k * 0.14
        y = random.uniform(-0.2, 0.2)
        z = random.uniform(0.92, 1.12)
        cyl("Stem", root, (x, y, 0.72), (x, y, z - 0.04), 0.012, LEAF, 4)
        sphere("Flower", root, (x, y, z), 0.085, (PINK, YELLOW, WHITE, PURPLE)[k % 4])
    return root


def banner():
    root = empty("BannerPole")
    box("Base", root, (0.8, 0.8, 0.3), (0, 0, 0.15), STONE)
    box("BaseTop", root, (0.6, 0.6, 0.12), (0, 0, 0.36), STONE_D)
    cyl("Pole", root, (0, 0, 0.3), (0, 0, 5.0), 0.07, METAL, 6)
    sphere("Finial", root, (0, 0, 5.12), 0.15, GOLD)
    cyl("Cross", root, (-0.75, 0, 4.55), (0.75, 0, 4.55), 0.045, GOLD, 6)
    sphere("CrossEnd", root, (-0.78, 0, 4.55), 0.07, GOLD)
    sphere("CrossEnd", root, (0.78, 0, 4.55), 0.07, GOLD)
    box("Cloth", root, (1.2, 0.04, 2.5), (0, 0.05, 3.25), NAVY)
    box("Hem", root, (1.2, 0.05, 0.1), (0, 0.05, 4.48), GOLD)
    diamond("Crest", root, (0, 0.0, 3.5), 0.38, 0.62, GOLD, 0.03)
    diamond("CrestCore", root, (0, -0.02, 3.5), 0.17, 0.28, CREAM, 0.03)
    for k in range(3):
        tri("Fringe", root, [(-0.6 + k * 0.4, 0.0, 2.0), (-0.2 + k * 0.4, 0.0, 2.0), (-0.4 + k * 0.4, 0.0, 1.6)], GOLD)
    return root


def noticeboard():
    root = empty("NoticeBoard")
    for sx in (-0.85, 0.85):
        box("Post", root, (0.12, 0.12, 2.1), (sx, 0, 1.05), WOOD_D)
    box("Board", root, (1.9, 0.1, 1.2), (0, -0.04, 1.35), WOOD)
    box("Frame", root, (2.0, 0.07, 0.1), (0, -0.1, 1.98), WOOD_D)
    box("FrameB", root, (2.0, 0.07, 0.1), (0, -0.1, 0.72), WOOD_D)
    box("RoofL", root, (1.25, 0.9, 0.07), (-0.55, 0.0, 2.3), NAVY, rot=(0, math.radians(-24), 0))
    box("RoofR", root, (1.25, 0.9, 0.07), (0.55, 0.0, 2.3), NAVY, rot=(0, math.radians(24), 0))
    box("Ridge", root, (0.14, 0.95, 0.1), (0, 0.0, 2.5), GOLD)
    for k, (x, z, w, h, r) in enumerate(((-0.55, 1.5, 0.5, 0.65, 0.05), (0.05, 1.55, 0.55, 0.5, -0.04), (0.6, 1.4, 0.45, 0.7, 0.07), (-0.25, 1.0, 0.45, 0.32, -0.06), (0.4, 0.98, 0.5, 0.34, 0.04))):
        box("Paper", root, (w, 0.02, h), (x, -0.11, z), PAPER, rot=(0, r, 0))
        sphere("Pin", root, (x, -0.13, z + h * 0.38), 0.035, RED if k % 2 == 0 else GOLD)
    return root


def monument():
    root = empty("AetherMonument")
    for k, (r, h, m) in enumerate(((1.7, 0.28, STONE), (1.35, 0.28, STONE_D), (1.0, 0.28, STONE))):
        cyl("Step", root, (0, 0, k * 0.28), (0, 0, (k + 1) * 0.28), r, m, 12)
    ring("StepTrim", root, 0.84, 1.02, 0.06, GOLD, 12)
    cone("Pillar", root, (0, 0, 2.3), 0.55, 0.38, 2.9, STONE, 4, rot=(0, 0, math.pi / 4))
    cone("Inlay", root, (0, 0, 2.3), 0.5, 0.4, 0.5, NAVY, 4, rot=(0, 0, math.pi / 4))
    ring("PillarRing", root, 3.75, 0.47, 0.12, GOLD, 8)
    cone("Cap", root, (0, 0, 3.9), 0.5, 0.3, 0.2, STONE_D, 8)
    # floating aether crystal + two gold rings, like the tower's
    cone("CrystalUp", root, (0, 0, 4.85), 0.45, 0.0, 0.85, CRYSTAL, 6)
    cone("CrystalDown", root, (0, 0, 4.1), 0.0, 0.45, 0.65, CRYSTAL, 6)
    torus("Ring1", root, (0, 0, 4.45), 0.85, 0.035, GOLD, (math.radians(70), 0, 0))
    torus("Ring2", root, (0, 0, 4.45), 0.7, 0.03, GOLD, (math.radians(70), 0, math.radians(60)))
    return root


# ====================================================================== ROW 3 : SKY + LIFE
def string_poles(root, x0, x1, h):
    pole(root, (x0, 0, 0), h)
    pole(root, (x1, 0, 0), h)


def bunting(length=10.0):
    root = empty("BuntingString")
    h = 4.6
    string_poles(root, 0, length, h)
    pts = catenary((0, 0, h + 0.1), (length, 0, h + 0.1), 0.9, 24)
    for i in range(len(pts) - 1):
        cyl("Line", root, pts[i], pts[i + 1], 0.018, ROPE, 4)
    cols = (NAVY, GOLD, CREAM, TEAL, RED)
    for i in range(2, len(pts) - 2):
        p = pts[i]
        c = cols[i % len(cols)]
        tri("Flag", root, [(p.x - 0.22, 0, p.z), (p.x + 0.22, 0, p.z), (p.x, 0, p.z - 0.55)], c)
    return root


def lanterns(length=10.0):
    root = empty("LanternString")
    h = 4.6
    string_poles(root, 0, length, h)
    pts = catenary((0, 0, h + 0.1), (length, 0, h + 0.1), 0.9, 20)
    for i in range(len(pts) - 1):
        cyl("Line", root, pts[i], pts[i + 1], 0.018, ROPE, 4)
    ms = (LANT_R, LANT_Y, LANT_T)
    for i in range(2, len(pts) - 2, 2):
        p = pts[i]
        cyl("Drop", root, (p.x, 0, p.z), (p.x, 0, p.z - 0.2), 0.01, ROPE, 4)
        sphere("Lantern", root, (p.x, 0, p.z - 0.5), 0.3, ms[(i // 2) % 3], (1, 1, 1.25), 1)
        cone("Cap", root, (p.x, 0, p.z - 0.24), 0.14, 0.09, 0.07, GOLD, 8)
        cone("Foot", root, (p.x, 0, p.z - 0.81), 0.09, 0.14, 0.07, GOLD, 8)
        tri("Tassel", root, [(p.x - 0.05, 0, p.z - 0.84), (p.x + 0.05, 0, p.z - 0.84), (p.x, 0, p.z - 1.15)], GOLD)
    return root


def pigeon(name, loc, rot=0.0, s=1.0, pose="stand"):
    root = empty(name, loc)
    root.rotation_euler[2] = rot
    root.scale = (s, s, s)
    sphere("Body", root, (0, 0, 0.3), 0.22, PIGEON, (1.35, 0.85, 0.85))
    sphere("Chest", root, (0.2, 0, 0.3), 0.15, PIGEON, (1, 1, 1))
    sphere("Neck", root, (0.3, 0, 0.42), 0.09, TEAL, (1, 1, 1))
    sphere("Head", root, (0.38, 0, 0.5), 0.1, PIGEON_D)
    cone("Beak", root, (0.5, 0, 0.49), 0.035, 0.0, 0.12, BEAK, 4, rot=(0, math.pi / 2, 0))
    sphere("Eye", root, (0.43, 0.07, 0.53), 0.018, mat("black", rgb(10, 10, 20)))
    sphere("Eye2", root, (0.43, -0.07, 0.53), 0.018, mat("black", rgb(10, 10, 20)))
    cone("Tail", root, (-0.38, 0, 0.3), 0.01, 0.12, 0.3, PIGEON_D, 4, rot=(0, math.pi / 2, 0))
    for sy in (-1, 1):
        if pose == "stand":
            box("Wing", root, (0.36, 0.05, 0.2), (-0.03, sy * 0.17, 0.31), PIGEON_D, rot=(sy * 0.15, -0.05, 0))
            cyl("Leg", root, (0.02, sy * 0.07, 0.0), (0.02, sy * 0.07, 0.14), 0.014, BEAK, 4)
        else:
            box("Wing", root, (0.36, 0.5, 0.03), (-0.05, sy * 0.38, 0.5), PIGEON_D, rot=(sy * 0.45, 0, 0))
    return root


def butterfly(name, loc, ma, mb, rot=0.0, s=1.0):
    root = empty(name, loc)
    root.rotation_euler[2] = rot
    root.scale = (s, s, s)
    cyl("Body", root, (0, -0.16, 0), (0, 0.16, 0), 0.025, mat("black", rgb(10, 10, 20)), 5)
    for sx in (-1, 1):
        up = [(0, 0.02, 0), (sx * 0.34, 0.2, 0.06), (sx * 0.5, 0.02, 0.2), (sx * 0.18, -0.04, 0.08)]
        lo = [(0, -0.02, 0), (sx * 0.2, -0.04, 0.06), (sx * 0.34, -0.2, 0.12), (sx * 0.08, -0.14, 0.02)]
        for pts, m in ((up, ma), (lo, mb)):
            bm = bmesh.new()
            vs = [bm.verts.new(p) for p in pts]
            bm.faces.new(vs)
            vs2 = [bm.verts.new((p[0], p[1], p[2] + 0.005)) for p in pts]
            bm.faces.new(vs2[::-1])
            new_obj("Wing", bm, [m], root)
    return root


def petals(center, n=14):
    root = empty("Petals", center)
    for k in range(n):
        a = k * 0.8
        r = 0.2 + k * 0.1
        p = (math.cos(a) * r, math.sin(a) * r * 0.6, k * 0.12 + random.uniform(0, 0.12))
        d = diamond("Petal", root, p, 0.07, 0.12, PINK if k % 3 else WHITE, 0.004)
        d.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
    return root


def link_balloons():
    """Copy ONLY the two balloons (+ their parts) from aurelion_balloons.blend. That file was saved from a long Blender session, so it
    also holds other scenes' objects and lights: those must never be linked (they blew the render out and brought monsters along)."""
    with bpy.data.libraries.load(BALLOON_BLEND, link=False) as (src, dst):
        dst.objects = list(src.objects)
    roots = {o for o in dst.objects if o and o.name.split(".")[0] in ("Balloon_A_Aurelion", "Balloon_B_Skyward")}
    out = {}
    for ob in dst.objects:
        if ob is None:
            continue
        top = ob
        while top.parent is not None:
            top = top.parent
        if top in roots:
            scene.collection.objects.link(ob)
            if ob in roots:
                out[ob.name.split(".")[0]] = ob
    return out


# ====================================================================== LAYOUT
ROWS = {"street": 0.0, "plaza": 150.0, "sky": 300.0}  # far apart: a row never shows up behind another in the previews


def ground(name, y, x0, x1):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    for v in bm.verts:
        v.co.x = (x0 + x1) / 2 + v.co.x * (x1 - x0) / 2
        v.co.y = y + v.co.y * 7
    new_obj(name, bm, [GROUND])


def place(ob, x, y, z=0.0, rot=0.0):
    ob.location = (x, y, z)
    ob.rotation_euler[2] = math.radians(rot)
    return ob


# Row 1 - street dressing
ground("G1", ROWS["street"], -17, 17)
place(stall("Stall_Fruit", NAVY, CREAM, "fruit"), -13.5, 0, rot=-8)
place(stall("Stall_Cloth", TEAL, CREAM, "cloth"), -7.0, 0, rot=6)
place(handcart(), -1.2, 0, rot=20)
place(wagon(), 5.0, 0.2, rot=-12)
place(cargo(), 12.5, 0, rot=10)
for t, x in (("Market stall - fruit", -13.5), ("Market stall - cloth", -7.0), ("Handcart", -0.5), ("Wagon", 6.0), ("Barrels, crates, sacks", 12.5)):
    label(t, (x, ROWS["street"] - 4.4, 0.05))

# Row 2 - plaza dressing
ground("G2", ROWS["plaza"], -14, 17)
place(bench(), -10.5, ROWS["plaza"], rot=-6)
place(planter(), -5.0, ROWS["plaza"], rot=4)
place(banner(), 0.5, ROWS["plaza"])
place(noticeboard(), 5.5, ROWS["plaza"], rot=-8)
place(monument(), 12.0, ROWS["plaza"])
for t, x in (("Bench", -10.5), ("Flower planter", -5.0), ("Banner pole", 0.5), ("Notice board", 5.5), ("Aether monument", 12.0)):
    label(t, (x, ROWS["plaza"] - 4.4, 0.05))

# Row 3 - sky + life
ground("G3", ROWS["sky"], -30, 34)
bal = link_balloons()
place(bal["Balloon_A_Aurelion"], -22, ROWS["sky"], 3.5, -15)
place(bal["Balloon_B_Skyward"], -8, ROWS["sky"], 3.5, -14)
place(bunting(10.0), 0.0, ROWS["sky"] + 0.0, 0.0)
place(lanterns(10.0), 13.0, ROWS["sky"] + 0.0, 0.0)
place(petals((0, 0, 0)), 24.0, ROWS["sky"] + 1.5, 1.0)  # (birds / butterflies dropped: user 2026-12-10)
for t, x in (("Balloon A - Aurelion", -22), ("Balloon B - Skyward", -8), ("Bunting string", 5.0), ("Lantern string", 18.0), ("Drifting petals", 24.0)):
    label(t, (x, ROWS["sky"] - 4.4, 0.05))

for ob in scene.objects:
    if ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = False

# ====================================================================== world / light / render
world = bpy.data.worlds.new("AP_World")
world.use_nodes = True
nt = world.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputWorld")
mix = nt.nodes.new("ShaderNodeMixShader")
lp = nt.nodes.new("ShaderNodeLightPath")
sky = nt.nodes.new("ShaderNodeBackground")
fill = nt.nodes.new("ShaderNodeBackground")
sky.inputs["Color"].default_value = rgb(120, 186, 245)
sky.inputs["Strength"].default_value = 1.0
fill.inputs["Color"].default_value = (1.0, 0.98, 0.94, 1.0)
fill.inputs["Strength"].default_value = 0.55
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
nt.links.new(fill.outputs["Background"], mix.inputs[1])
nt.links.new(sky.outputs["Background"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
scene.world = world
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 2.2
sun_ob = bpy.data.objects.new("Sun", sun)
sun_ob.rotation_euler = (math.radians(50), math.radians(8), math.radians(-35))
scene.collection.objects.link(sun_ob)
rim = bpy.data.lights.new("Rim", "SUN")
rim.energy = 0.8
rim.color = (0.7, 0.8, 1.0)
rim_ob = bpy.data.objects.new("Rim", rim)
rim_ob.rotation_euler = (math.radians(70), 0, math.radians(150))
scene.collection.objects.link(rim_ob)

cam = bpy.data.cameras.new("Cam")
cam.lens = 38
cam_ob = bpy.data.objects.new("Cam", cam)
scene.collection.objects.link(cam_ob)
scene.camera = cam_ob
r = scene.render
r.resolution_x, r.resolution_y = 1900, 760
try:
    r.engine = "BLENDER_EEVEE"
except TypeError:
    try:
        r.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        r.engine = "CYCLES"
r.image_settings.file_format = "PNG"
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass

SHOTS = {"row1_street": (ROWS["street"], -0.5, 2.0, 46), "row2_plaza": (ROWS["plaza"], -0.5, 2.6, 42), "row3_sky": (ROWS["sky"], 2.0, 6.0, 78)}
for name, (y, cx, cz, dist) in SHOTS.items():
    cam_ob.location = (cx, y - dist, cz + 3)
    aim = Vector((cx, y, cz))
    cam_ob.rotation_euler = (aim - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
    r.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "aurelion_props.blend"), copy=True)
