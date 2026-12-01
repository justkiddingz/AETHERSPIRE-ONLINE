"""Buff / defense FX kit (2026-12-01): mesh pieces for the greatsword buff + block effects.

Run inside Blender:
    exec(open(r"<repo>/Assets/Blender/scripts/buff_fx_kit.py").read())

Units: 1 Blender unit = 1 Roblox stud (GLB import is 1 m = 1 stud); sizes are resized in Studio anyway.
Every piece is its own object with ONE material so it imports as its own MeshPart (colour / Neon / spin set in Studio):
  FX_CircleOuter / FX_CircleInner / FX_CircleRunes / FX_CircleStar  - magic circle (Battle Focus), flat on the ground
  FX_Heart                                                            - glowing heart on the chest (Ember Heart)
  FX_ShieldArc / FX_ShieldRim                                         - curved light shield in front (Bulwark block)
  FX_HexArmor                                                         - geodesic hex/tri lattice shell (Bulwark armor)
  FX_ReticleRing / FX_ReticleTicks                                    - crit target reticle (Battle Focus crits)
Outputs: scene "BuffFX", Assets/Blender/BuffFX/BuffFX.glb, preview Assets/Blender/BuffFX/preview.png
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "BuffFX")
SPACING = 9  # pieces laid out side by side in the preview (export resets nothing: Studio re-centres them)


def fresh_scene():
    scn = bpy.data.scenes.get("BuffFX")
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new("BuffFX")
    bpy.context.window.scene = scn
    return scn


def mat(name, rgb, emit=2.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def obj_from_bm(name, bm, material, coll, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    coll.objects.link(ob)
    return ob


def annulus(bm, r0, r1, thick, segs=96, z=0.0):
    """flat ring band (washer) in the XY plane"""
    rings = []
    for zz in (z, z + thick):
        inner = [bm.verts.new((r0 * math.cos(2 * math.pi * i / segs), r0 * math.sin(2 * math.pi * i / segs), zz)) for i in range(segs)]
        outer = [bm.verts.new((r1 * math.cos(2 * math.pi * i / segs), r1 * math.sin(2 * math.pi * i / segs), zz)) for i in range(segs)]
        rings.append((inner, outer))
    (bi, bo), (ti, to) = rings
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ti[i], to[i], to[j], ti[j]))  # top
        bm.faces.new((bi[j], bo[j], bo[i], bi[i]))  # bottom
        bm.faces.new((to[i], bo[i], bo[j], to[j]))  # outer wall
        bm.faces.new((bi[i], ti[i], ti[j], bi[j]))  # inner wall


def prism(bm, pts2d, thick, z=0.0):
    """extrude a convex/concave 2D polygon (list of (x, y)) into a thin slab"""
    bot = [bm.verts.new((x, y, z)) for x, y in pts2d]
    top = [bm.verts.new((x, y, z + thick)) for x, y in pts2d]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(pts2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))


def band_segment(bm, a, b, width, thick, z=0.0):
    """a straight flat bar from point a to point b (2D), used for star lines / runes"""
    a, b = Vector((a[0], a[1])), Vector((b[0], b[1]))
    d = (b - a).normalized()
    n = Vector((-d.y, d.x)) * (width / 2)
    prism(bm, [tuple(a + n), tuple(b + n), tuple(b - n), tuple(a - n)], thick, z)


def build(scn):
    coll = scn.collection
    gold = mat("FX_Gold", (1.0, 0.78, 0.25))
    gold_hot = mat("FX_GoldHot", (1.0, 0.95, 0.7))
    red = mat("FX_Red", (0.95, 0.12, 0.15))
    blue = mat("FX_Blue", (0.35, 0.7, 1.0))
    blue_hot = mat("FX_BlueHot", (0.8, 0.93, 1.0))

    # ---------------------------------------------------------------- magic circle (radius 3.2)
    x0 = 0
    bm = bmesh.new()
    annulus(bm, 3.0, 3.22, 0.04)
    annulus(bm, 2.72, 2.8, 0.04)  # thin double line
    obj_from_bm("FX_CircleOuter", bm, gold, coll, (x0, 0, 0))
    bm = bmesh.new()
    annulus(bm, 1.86, 1.98, 0.04)
    obj_from_bm("FX_CircleInner", bm, gold, coll, (x0, 0, 0))
    bm = bmesh.new()
    # runes: 12 little glyphs between the outer lines (a bar + a dot-diamond, alternating tilt)
    for i in range(12):
        a = 2 * math.pi * i / 12
        c, s = math.cos(a), math.sin(a)
        r = 2.47
        t = Vector((-s, c))
        mid = Vector((c * r, s * r))
        band_segment(bm, tuple(mid - t * 0.22 + Vector((c, s)) * 0.12), tuple(mid + t * 0.22 - Vector((c, s)) * 0.12), 0.07, 0.04)
        dpos = Vector((c, s)) * (r - 0.02) + t * (0.34 if i % 2 == 0 else -0.34)
        prism(bm, [tuple(dpos + Vector((0.09, 0))), tuple(dpos + Vector((0, 0.09))), tuple(dpos + Vector((-0.09, 0))), tuple(dpos + Vector((0, -0.09)))], 0.04)
    obj_from_bm("FX_CircleRunes", bm, gold_hot, coll, (x0, 0, 0))
    bm = bmesh.new()
    # hexagram: two triangles inscribed in the inner ring
    for off in (math.pi / 2, -math.pi / 2):
        pts = [(1.86 * math.cos(off + 2 * math.pi * k / 3), 1.86 * math.sin(off + 2 * math.pi * k / 3)) for k in range(3)]
        for k in range(3):
            band_segment(bm, pts[k], pts[(k + 1) % 3], 0.08, 0.04)
    obj_from_bm("FX_CircleStar", bm, gold_hot, coll, (x0, 0, 0))

    # ---------------------------------------------------------------- heart (~1.2 studs tall), standing up (XZ plane)
    x1 = SPACING
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((hx / 28, hy / 28))
    bm = bmesh.new()
    prism(bm, pts, 0.32)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "X"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0.16, 0))
    ob = obj_from_bm("FX_Heart", bm, red, coll, (x1, 0, 1.2))
    bev = ob.modifiers.new("bevel", "BEVEL")
    bev.width = 0.06
    bev.segments = 2

    # ---------------------------------------------------------------- shield arc: curved panel in front (faces -Y)
    x2 = SPACING * 2
    R, ANG, H = 3.0, math.radians(100), 4.0
    segs, rows = 20, 8
    bm = bmesh.new()
    grid = []
    for j in range(rows + 1):
        z = -H / 2 + H * j / rows
        # bulge: the panel is also curved vertically a little (lens shape)
        rr = R + 0.25 * math.cos(math.pi * (j / rows - 0.5))
        row = []
        for i in range(segs + 1):
            a = -ANG / 2 + ANG * i / segs
            row.append(bm.verts.new((rr * math.sin(a), -rr * math.cos(a) + R, z)))
        grid.append(row)
    for j in range(rows):
        for i in range(segs):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    ob = obj_from_bm("FX_ShieldArc", bm, blue, coll, (x2, 0, 2))
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.06
    # rim: thicker frame along the panel's edges
    bm = bmesh.new()
    for j in (0, rows):
        z = -H / 2 + H * j / rows
        rr = R + 0.25 * math.cos(math.pi * (j / rows - 0.5))
        for i in range(segs):
            a0 = -ANG / 2 + ANG * i / segs
            a1 = -ANG / 2 + ANG * (i + 1) / segs
            p0 = Vector((rr * math.sin(a0), -rr * math.cos(a0) + R, z))
            p1 = Vector((rr * math.sin(a1), -rr * math.cos(a1) + R, z))
            v = bmesh.ops.create_cube(bm, size=1)["verts"]
            mid = (p0 + p1) / 2
            ln = (p1 - p0).length
            d = (p1 - p0).normalized()
            rot = d.to_track_quat("X", "Z").to_matrix().to_4x4()
            bmesh.ops.scale(bm, vec=(ln * 1.05, 0.12, 0.12), verts=v)
            bmesh.ops.transform(bm, matrix=rot, verts=v)
            bmesh.ops.translate(bm, vec=mid, verts=v)
    for side in (-1, 1):
        a = side * ANG / 2
        for j in range(rows):
            z0 = -H / 2 + H * j / rows
            z1 = -H / 2 + H * (j + 1) / rows
            r0 = R + 0.25 * math.cos(math.pi * (j / rows - 0.5))
            r1 = R + 0.25 * math.cos(math.pi * ((j + 1) / rows - 0.5))
            p0 = Vector((r0 * math.sin(a), -r0 * math.cos(a) + R, z0))
            p1 = Vector((r1 * math.sin(a), -r1 * math.cos(a) + R, z1))
            v = bmesh.ops.create_cube(bm, size=1)["verts"]
            d = (p1 - p0).normalized()
            rot = d.to_track_quat("X", "Z").to_matrix().to_4x4()
            bmesh.ops.scale(bm, vec=((p1 - p0).length * 1.05, 0.12, 0.12), verts=v)
            bmesh.ops.transform(bm, matrix=rot, verts=v)
            bmesh.ops.translate(bm, vec=(p0 + p1) / 2, verts=v)
    obj_from_bm("FX_ShieldRim", bm, blue_hot, coll, (x2, 0, 2))

    # ---------------------------------------------------------------- hex armor shell (geodesic lattice, radius 2.8)
    x3 = SPACING * 3
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.8)
    ob = obj_from_bm("FX_HexArmor", bm, blue, coll, (x3, 0, 2.8))
    wf = ob.modifiers.new("wire", "WIREFRAME")
    wf.thickness = 0.07
    wf.use_replace = True

    # ---------------------------------------------------------------- crit reticle (flat, faces +Y = toward the camera)
    x4 = SPACING * 4
    bm = bmesh.new()
    annulus(bm, 1.1, 1.22, 0.04)
    annulus(bm, 0.18, 0.26, 0.04)  # centre dot ring
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "X"))
    obj_from_bm("FX_ReticleRing", bm, gold, coll, (x4, 0, 1.5))
    bm = bmesh.new()
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        tip = Vector((c * 0.55, s * 0.55))
        base = Vector((c * 1.0, s * 1.0))
        t = Vector((-s, c)) * 0.16
        prism(bm, [tuple(tip), tuple(base + t), tuple(base - t)], 0.04)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "X"))
    obj_from_bm("FX_ReticleTicks", bm, gold_hot, coll, (x4, 0, 1.5))

    # preview lighting + camera
    sun = bpy.data.objects.new("FX_Sun", bpy.data.lights.new("FX_Sun", "SUN"))
    sun.data.energy = 2
    sun.rotation_euler = (math.radians(55), 0, math.radians(25))
    coll.objects.link(sun)
    cam = bpy.data.objects.new("FX_Camera", bpy.data.cameras.new("FX_Camera"))
    coll.objects.link(cam)
    cam.location = (SPACING * 2, -26, 14)
    cam.rotation_euler = (Vector((SPACING * 2, 0, 1.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 30
    scn.camera = cam
    if not scn.world:
        scn.world = bpy.data.worlds.new("FX_World")


def export(scn):
    os.makedirs(OUT_DIR, exist_ok=True)
    for ob in scn.objects:
        ob.select_set(ob.type == "MESH")
    path = os.path.join(OUT_DIR, "BuffFX.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_animations=False)
    return path


scn = fresh_scene()
build(scn)
print("exported", export(scn))
print("objects:", sorted(o.name for o in scn.objects if o.type == "MESH"))
