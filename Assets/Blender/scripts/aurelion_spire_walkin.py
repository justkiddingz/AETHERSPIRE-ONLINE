"""Aurelion Aether Spire - WALK-IN version (user 2026-12-10: "make the tower enterable, take the old model and edit it; put a glowing blue
orb pedestal in the middle inside"). PREVIEW ONLY: nothing goes to Studio until the user approves.

The old tower body is capital_concept.py aether_spire(k). Here its solid 8-sided base (the white2 cylinder, radius 7 m, 9 m tall) is replaced
by a hollow shell: 8 walls (apothem 5.5 inside / 6.47 outside), two doorways (north + south = on the bridge axis, 2.8 m x 4.6 m) with an
arched trim and an aether tympanum. The outside decoration is kept; the inside gets pilasters, a gold band, glowing window panes, an inlaid
floor, a faceted dome ceiling and the centre piece: a stepped pedestal holding a floating glowing blue orb with two gold rings.
Everything above the base (3 tiers, crown, crystal, rings) is untouched.

Scenes built: "SpireWalkIn" (full tower) and "SpireSection" (hall cut open: half the walls and everything above removed, so the layout shows).
Renders -> Assets/Blender/AurelionProps/spire_*.png.  Run in Blender: exec(open(this, encoding="utf-8").read())
"""
import ast
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
OUT = os.path.join(REPO, "Assets", "Blender", "AurelionProps")
SRC = open(os.path.join(REPO, "Assets", "Blender", "scripts", "capital_concept.py"), encoding="utf-8").read()

NS = {"__name__": "spire_walkin", "SECTION": False}
exec(SRC[:SRC.index("# ---------------------------------------------------------------- scene")], NS)   # PAL, mat, Kit (no scene side effects)
NS["PAL"]["aether"] = "4FC8FF"      # a clearer glowing blue for the orb / panes
_m = bpy.data.materials.get("CAP_aether")
if _m:   # the capital scene may already have made it with the old colour
    _col = (*NS["lin"]("4FC8FF"), 1)
    _bs = next(n for n in _m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    _bs.inputs["Base Color"].default_value = _col
    _bs.inputs["Emission Color"].default_value = _col
_fn = next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "aether_spire")
FSRC = ast.get_source_segment(SRC, _fn)

# ---------------------------------------------------------------- patches on the old function
A = '    k.cyl("white2", (0, 0, z), 7.0, 9.0, 8)\n'
B = ('        k.box("aether" if i % 2 == 0 else "glass", (6.5 * c, 6.5 * s, z + 2.6), (2.1, 0.3, 4.6), rz=rz)\n'
     '        k.arch("white", (6.65 * c, 6.65 * s, z + 4.9), 1.25, 0.55, 0.6, rz=rz)\n')
C = '    z += 9.0\n'
assert FSRC.count(A) == 1 and FSRC.count(B) == 1 and FSRC.count(C) == 1
FSRC = FSRC.replace(A, '    walkin_shell(k, z)\n    walkin_interior(k, z)\n')
FSRC = FSRC.replace(B, ('        if i in DOORS:\n'
                        '            door_trim(k, a, z)\n'
                        '        elif not (SECTION and i in CUT):\n'
                        '            k.box("aether" if i % 2 == 0 else "glass", (6.5 * c, 6.5 * s, z + 2.6), (2.1, 0.3, 4.6), rz=rz)\n'
                        '            k.arch("white", (6.65 * c, 6.65 * s, z + 4.9), 1.25, 0.55, 0.6, rz=rz)\n'))
FSRC = FSRC.replace(C, '    if SECTION:\n        return\n' + C)

M8 = Matrix.Rotation(math.pi / 8, 4, "Z")
AO, AI = 6.47, 5.5                     # outer / inner apothem of the hall wall
WO, WI = 2 * AO * math.tan(math.pi / 8), 2 * AI * math.tan(math.pi / 8)
DOORS = tuple(range(8))                # user 2026-12-10: every window became a doorway (all 8 sides)
CUT = (3, 4, 5)                        # sides removed in the section view
DW, DH = 3.6, 6.4                      # doorway width / height (m): tall, so the orb is seen from the street (user 2026-12-10)
HALL_H = 9.0


def plan_prism(k, col, pts, z0, z1, a):
    """extrude a plan polygon given in a wall's local (u along the wall, v radial) between heights z0..z1"""
    M = Matrix.Translation((0, 0, (z0 + z1) / 2)) @ Matrix.Rotation(a - math.pi / 2, 4, "Z")
    k.poly(col, pts, z1 - z0, M)


def walkin_shell(k, z):
    for i in range(8):
        a = i * math.tau / 8
        if NS["SECTION"] and i in CUT:
            continue
        if i in DOORS:
            h = DW / 2
            plan_prism(k, "white2", [(-WO / 2, AO), (-h, AO), (-h, AI), (-WI / 2, AI)], z, z + HALL_H, a)
            plan_prism(k, "white2", [(h, AO), (WO / 2, AO), (WI / 2, AI), (h, AI)], z, z + HALL_H, a)
            plan_prism(k, "white2", [(-h, AO), (h, AO), (h, AI), (-h, AI)], z + DH, z + HALL_H, a)
        else:
            plan_prism(k, "white2", [(-WO / 2, AO), (WO / 2, AO), (WI / 2, AI), (-WI / 2, AI)], z, z + HALL_H, a)


def door_trim(k, a, z):
    if NS["SECTION"] and round(a / (math.tau / 8)) % 8 in CUT:
        return
    rz = a + math.pi / 2
    c, s = math.cos(a), math.sin(a)
    t = Vector((-s, c, 0))            # along the wall
    r = Vector((c, s, 0))
    for sx in (-1, 1):                # gold jambs + stone posts
        p = r * (AO + 0.05) + t * (sx * (DW / 2 + 0.2))
        k.box("gold", (p.x, p.y, z + DH / 2), (0.22, 0.34, DH), rz=rz)
        p2 = r * (AO + 0.25) + t * (sx * (DW / 2 + 0.75))
        k.box("white", (p2.x, p2.y, z + (DH + 0.6) / 2), (0.7, 0.8, DH + 0.6), rz=rz, bevel=0.08)
    # arched head: stone arch + glowing tympanum
    pc = r * (AO + 0.12)
    k.arch("white", (pc.x, pc.y, z + DH), DW / 2 + 0.28, 0.5, 0.7, rz=rz)
    k.poly("aether", [((DW / 2 - 0.05) * math.cos(math.pi * j / 8), (DW / 2 - 0.05) * math.sin(math.pi * j / 8)) for j in range(9)], 0.12,
           Matrix.Translation((pc.x, pc.y, z + DH)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))
    # threshold + two steps outside
    for n, (d, w) in enumerate(((AO + 0.5, DW + 1.6), (AO + 1.1, DW + 2.4))):
        p = r * d
        k.box("stone", (p.x, p.y, z - 0.1 - n * 0.25 + 0.15 - 0.2), (w, 0.8, 0.3), rz=rz)


def walkin_interior(k, z):
    z0 = z + 0.03
    # floor inlay: gold octagon, glowing blue ring, 8 spokes
    k.ring("gold", (0, 0, z0), 5.35, 5.1, 0.04, 8, M8)
    k.ring("aether", (0, 0, z0), 4.5, 4.3, 0.05, 8, M8)
    k.ring("gold", (0, 0, z0), 3.1, 3.0, 0.04, 8, M8)
    for i in range(8):
        a = i * math.tau / 8 + math.pi / 8
        k.box("stoneDark", (3.9 * math.cos(a), 3.9 * math.sin(a), z0 + 0.01), (2.0, 0.16, 0.04), rz=a)
    # pilasters in the corners + gold band + glowing panes between
    for i in range(8):
        b = i * math.tau / 8 + math.pi / 8
        if NS["SECTION"] and (i in CUT or (i - 1) % 8 in CUT):
            continue
        k.box("white", (5.55 * math.cos(b), 5.55 * math.sin(b), z + 3.9), (0.55, 0.6, 7.8), rz=b + math.pi / 2, bevel=0.08)
        k.box("gold", (5.48 * math.cos(b), 5.48 * math.sin(b), z + 7.9), (0.7, 0.72, 0.25), rz=b + math.pi / 2)
    for i in range(8):
        if i in DOORS or (NS["SECTION"] and i in CUT):
            continue
        a = i * math.tau / 8
        c, s = math.cos(a), math.sin(a)
        rz = a + math.pi / 2
        k.box("aether", ((AI - 0.04) * c, (AI - 0.04) * s, z + 3.4), (2.0, 0.1, 4.0), rz=rz)
        k.arch("gold", ((AI - 0.04) * c, (AI - 0.04) * s, z + 5.4), 1.1, 0.22, 0.25, rz=rz)
    if not NS["SECTION"]:
        k.ring("gold", (0, 0, z + 4.4), 6.0, 5.72, 0.3, 8, M8)
        k.ring("gold", (0, 0, z + 8.0), 6.0, 5.6, 0.4, 8, M8)
        # faceted dome ceiling with a glowing eye
        k.cyl("white", (0, 0, z + 7.0), 5.95, 2.0, 8, r2=1.4)
        k.ring("aether", (0, 0, z + 8.93), 1.5, 1.0, 0.06, 8, M8)
        k.cyl("gold", (0, 0, z + 8.9), 1.0, 0.1, 8)
    # ---- centre piece: pedestal + floating orb
    k.cyl("stone", (0, 0, z0), 2.2, 0.35, 8)
    k.cyl("white2", (0, 0, z0 + 0.35), 1.75, 0.35, 8)
    k.ring("gold", (0, 0, z0 + 0.7), 1.8, 1.6, 0.12, 8, M8)
    k.cyl("white", (0, 0, z0 + 0.7), 1.0, 1.0, 8, r2=0.6)
    k.cyl("gold", (0, 0, z0 + 1.7), 0.85, 0.16, 8)
    for i in range(4):                                         # four curved prongs cradling the orb
        a = i * math.tau / 4 + math.pi / 4
        k.poly("gold", [(0.4, 0), (0.8, 0), (1.15, 0.9), (0.95, 1.75), (0.72, 1.78), (0.8, 0.95)], 0.14,
               Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0, z0 + 1.85)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    ok = NS.get("ORBK") or k            # the export puts the floating orb in its own piece (it spins + bobs in game)
    oz = z0 + 3.55
    ok.ball("aether", (0, 0, oz), (0.95, 0.95, 0.95), sub=2)
    ok.ring("gold", (0, 0, oz), 1.45, 1.38, 0.07, 16, Matrix.Rotation(math.radians(70), 4, "X"))
    ok.ring("gold", (0, 0, oz), 1.7, 1.63, 0.07, 16, Matrix.Rotation(math.radians(70), 4, "X") @ Matrix.Rotation(math.radians(60), 4, "Z"))
    for i in range(6):                                         # little aether motes drifting round the orb
        a = i * math.tau / 6
        ok.ball("aether", (1.9 * math.cos(a), 1.9 * math.sin(a), oz + 0.5 * math.sin(i * 1.7)), (0.09, 0.09, 0.09))


NS.update(dict(walkin_shell=walkin_shell, walkin_interior=walkin_interior, door_trim=door_trim, DOORS=DOORS, CUT=CUT, math=math,
               Matrix=Matrix, Vector=Vector, bmesh=bmesh))
exec(FSRC, NS)


# ---------------------------------------------------------------- scenes + render
def lin_mat(name):
    return NS["mat"](name)


def build_scene(name, section):
    for sc in list(bpy.data.scenes):
        if sc.name == name:
            bpy.data.scenes.remove(sc)
    sc = bpy.data.scenes.new(name)
    bpy.context.window.scene = sc
    NS["SECTION"] = section
    k = NS["Kit"]()
    NS["aether_spire"](k)
    k.cyl("paving", (0, 0, -0.06), 30.0, 0.06, 32)
    k.ring("water", (0, 0, -0.02), 30.0, 22.0, 0.04, 48) if False else None
    for me in k.meshes("spire"):
        ob = bpy.data.objects.new(me.name, me)
        sc.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = False
    return sc


def setup_render(sc, interior):
    w = bpy.data.worlds.new("SW_" + sc.name)
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.47, 0.73, 0.96, 1) if not interior else (0.35, 0.45, 0.62, 1)
    bg.inputs["Strength"].default_value = 0.8 if not interior else 0.5
    sc.world = w
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    sun = bpy.data.lights.new("Sun_" + sc.name, "SUN")
    sun.energy = 2.4
    so = bpy.data.objects.new("Sun_" + sc.name, sun)
    so.rotation_euler = (math.radians(50), math.radians(8), math.radians(-35))
    sc.collection.objects.link(so)
    # blue glow of the orb lights the hall (in game: a PointLight in the orb)
    pl = bpy.data.lights.new("Orb_" + sc.name, "POINT")
    pl.energy, pl.color, pl.shadow_soft_size = 2600, (0.4, 0.8, 1.0), 0.6
    po = bpy.data.objects.new("Orb_" + sc.name, pl)
    po.location = (0, 0, 1.68 + 3.55)
    sc.collection.objects.link(po)
    fl = bpy.data.lights.new("Fill_" + sc.name, "POINT")
    fl.energy, fl.color = 4200, (1.0, 0.93, 0.82)
    fo = bpy.data.objects.new("Fill_" + sc.name, fl)
    fo.location = (0, 0, 1.68 + 7.0)
    sc.collection.objects.link(fo)
    r = sc.render
    r.resolution_x, r.resolution_y = 1600, 900
    try:
        r.engine = "BLENDER_EEVEE"
    except TypeError:
        r.engine = "BLENDER_EEVEE_NEXT"
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    r.image_settings.file_format = "PNG"


def shot(sc, name, loc, aim, lens):
    cam = bpy.data.cameras.new("Cam_" + name)
    cam.lens = lens
    cam.clip_start = 0.05
    co = bpy.data.objects.new("Cam_" + name, cam)
    sc.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.context.window.scene = sc
    bpy.ops.render.render(write_still=True)


FZ = 1.65
sc1 = build_scene("SpireWalkIn", False)
setup_render(sc1, True)
shot(sc1, "spire_outside_door", (0, -34, FZ + 2.6), (0, 0, FZ + 5.0), 30)
shot(sc1, "spire_inside_orb", (0, -5.3, FZ + 1.8), (0, 0, FZ + 3.0), 13)
shot(sc1, "spire_inside_corner", (3.9, -3.7, FZ + 1.7), (-0.8, 1.0, FZ + 4.0), 15)
shot(sc1, "spire_inside_dome", (0, -3.2, FZ + 1.7), (0, 0.5, FZ + 8.0), 16)
shot(sc1, "spire_full", (46, -58, 24), (0, 0, 22), 32)
sc2 = build_scene("SpireSection", True)
setup_render(sc2, False)
shot(sc2, "spire_section", (-24, -3, 15), (0, 0, FZ + 3.0), 30)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "aurelion_spire_walkin.blend"), copy=True)
print("done")
