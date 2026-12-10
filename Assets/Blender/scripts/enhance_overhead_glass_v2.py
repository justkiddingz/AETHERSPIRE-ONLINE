"""Enhance (+) effect OVER THE PLAYER'S HEAD (user 2026-12-09): a small anvil floats above the character, a hammer hits the
item twice (~2 s), then SUCCESS (green) or FAIL (red). Everyone nearby sees it, so they know this player is enhancing.
Preview: two R15-sized characters side by side, left = SUCCESS, right = FAIL, both playing frames 1..48 (24 fps).

Run:  exec(open(r"C:/Users/taego/Desktop/AETHERSPIRE ONLINE/Assets/Blender/scripts/enhance_overhead.py").read())
Units = studs (R15 character about 5 studs tall). The mini anvil group is scaled 0.34 and sits about 1.2 studs over the head.
"""
import bpy, math, random
from mathutils import Vector

FPS = 24
MINI = 0.75
MINI_Z = 6.5
OUT_DIR = r"C:/Users/taego/Desktop/AETHERSPIRE ONLINE/Assets/Blender/EnhanceAnvil"

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)
sc = bpy.context.scene
sc.render.fps = FPS


def make_mat(name, color, metallic=0.0, rough=0.5, emit=None, es=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def glass_mat(name, deep, rim, rough=0.12, rim_strength=1.6, coat=1.0):
    """glossy 'marble' look: deep colour body, clear-coat, and a fresnel rim glow (like the UI Arcane Orb)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*deep, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    for k in ("Coat Weight", "Clearcoat"):
        if k in b.inputs:
            b.inputs[k].default_value = coat
    for k in ("Coat Roughness", "Clearcoat Roughness"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.03
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (*rim, 1)
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    # Facing is 1 at the centre: invert so the rim glows
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    nt.links.new(inv.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = rim_strength
    return m


M = {
    "iron": glass_mat("AnvilGlass", (0.008, 0.025, 0.12), (0.25, 0.45, 1.0), 0.07, 0.3),
    "top": glass_mat("AnvilTop", (0.03, 0.08, 0.32), (0.5, 0.72, 1.0), 0.05, 0.35),
    "wood": glass_mat("HandleGlass", (0.6, 0.64, 0.8), (0.9, 0.95, 1.0), 0.15, 0.3),
    "steel": glass_mat("HammerGlass", (0.008, 0.025, 0.12), (0.25, 0.45, 1.0), 0.06, 0.3),
    "blade": make_mat("Blade", (0.92, 0.96, 1.0), 0.2, 0.2, (0.85, 0.92, 1.0), 0.6),
    "gold": make_mat("Gold", (1.0, 0.72, 0.18), 1.0, 0.22, (1.0, 0.6, 0.1), 0.35),
    "leather": make_mat("GripGold", (0.9, 0.62, 0.15), 1.0, 0.3),
    "spark": make_mat("Spark", (1, 0.8, 0.35), 0.0, 0.4, (1, 0.7, 0.2), 14.0),
    "green": make_mat("Green", (0.05, 0.8, 0.2), 0.0, 0.4, (0.05, 0.95, 0.25), 1.6),
    "red": make_mat("Red", (0.8, 0.04, 0.06), 0.0, 0.4, (1.0, 0.05, 0.08), 1.6),
    "flash_gold": make_mat("FlashGold", (1, 0.8, 0.3), 0.0, 0.5, (1.0, 0.7, 0.15), 2.2, 0.55),
    "flash_g": make_mat("FlashG", (0.3, 1, 0.5), 0.0, 0.5, (0.3, 1.0, 0.5), 4.0, 0.5),
    "flash_r": make_mat("FlashR", (1, 0.25, 0.25), 0.0, 0.5, (1.0, 0.2, 0.2), 4.0, 0.5),
    "skin": make_mat("Skin", (0.92, 0.72, 0.58), 0.0, 0.6),
    "shirt": make_mat("Shirt", (0.08, 0.1, 0.2), 0.0, 0.7),
    "pants": make_mat("Pants", (0.05, 0.05, 0.08), 0.0, 0.8),
    "hair": make_mat("Hair", (0.93, 0.94, 0.98), 0.0, 0.5),
    "ground": make_mat("Ground", (0.06, 0.08, 0.16), 0.0, 0.9),
}


def box(name, size, loc, mat, parent, bevel=0.03, rot=(0, 0, 0)):
    bevel = max(bevel * 2.2, 0.06) if bevel else 0
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width, md.segments, md.limit_method = bevel, 4, "ANGLE"
    o.data.materials.append(mat)
    o.parent = parent
    return o


def cyl(name, r, depth, loc, rot, mat, parent, verts=20):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    o.parent = parent
    return o


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    sc.collection.objects.link(e)
    if parent:
        e.parent = parent
    return e


# ----------------------------------------------------------------------------- R15-sized character (blocky stand-in)
def build_character(rig):
    # legs + feet, torso, arms, head (R15: about 5 studs tall)
    box("LegL", (0.95, 0.95, 2.0), (-0.5, 0, 1.0), M["pants"], rig, 0.06)
    box("LegR", (0.95, 0.95, 2.0), (0.5, 0, 1.0), M["pants"], rig, 0.06)
    box("Torso", (2.0, 1.0, 2.0), (0, 0, 3.0), M["shirt"], rig, 0.07)
    box("Belt", (2.02, 1.02, 0.18), (0, 0, 2.15), M["leather"], rig, 0.03)
    box("ArmL", (0.95, 0.95, 2.0), (-1.5, 0, 3.0), M["shirt"], rig, 0.06)
    box("ArmR", (0.95, 0.95, 2.0), (1.5, 0, 3.0), M["shirt"], rig, 0.06)
    box("HandL", (0.9, 0.9, 0.5), (-1.5, 0, 1.95), M["skin"], rig, 0.05)
    box("HandR", (0.9, 0.9, 0.5), (1.5, 0, 1.95), M["skin"], rig, 0.05)
    box("Head", (1.2, 1.2, 1.2), (0, 0, 4.6), M["skin"], rig, 0.1)
    box("Hair", (1.28, 1.28, 0.55), (0, 0.04, 5.05), M["hair"], rig, 0.1)
    box("HairBack", (1.28, 0.5, 1.0), (0, 0.55, 4.75), M["hair"], rig, 0.08)
    # eyes (the character faces -Y, toward the camera)
    for sx in (-0.28, 0.28):
        box("Eye", (0.18, 0.05, 0.22), (sx, -0.62, 4.62), make_mat("Eye", (0.9, 0.1, 0.2), 0, 0.4, (0.9, 0.1, 0.2), 1.0), rig, 0.0)


# ----------------------------------------------------------------------------- the mini anvil + hammer + item (local units of the group)
H_POS = Vector((1.6, 0, 2.33))
L = 1.61
STRIKE, UP, WIND = -25.5, 62.0, 72.0
HIT = Vector((0.2, 0, 1.25))


def profile_solid(name, pts, depth, mat, parent, bevel=0.07, subsurf=2, z0=0.0):
    """ONE smooth piece: a side profile (x, z) extruded along Y, bevelled + subdivided, so it reads as one glossy body."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((x, -depth / 2, z + z0)) for x, z in pts]
    bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    res = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    moved = [v for v in res["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=moved)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new("Bevel", "BEVEL")
    md.width, md.segments, md.limit_method = bevel, 4, "NONE"
    if subsurf:
        sd = o.modifiers.new("Sub", "SUBSURF")
        sd.levels = sd.render_levels = subsurf
    o.data.materials.append(mat)
    o.parent = parent
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth()
    return o


def build_anvil(mini):
    # side view, no horn: foot -> waist -> broad face, soft rounded nose on the left
    pts = [(-0.88, 0.0), (0.88, 0.0), (0.9, 0.1), (0.5, 0.22), (0.34, 0.42), (0.34, 0.52), (1.0, 0.6), (1.12, 0.72),
           (1.0, 0.84), (-1.05, 0.84), (-1.18, 0.72), (-1.05, 0.6), (-0.34, 0.52), (-0.34, 0.42), (-0.5, 0.22), (-0.9, 0.1)]
    profile_solid("AnvilBody", pts, 0.9, M["iron"], mini, bevel=0.06, subsurf=2)
    # a lighter glassy plate on the face
    profile_solid("AnvilFace", [(-1.0, 0.0), (1.0, 0.0), (1.0, 0.07), (-1.0, 0.07)], 0.8, M["top"], mini, bevel=0.025, subsurf=1, z0=0.82)
    # gold trim: a ring round the waist, a thin edge line on the base and the face
    for z0, zh, x in ((0.4, 0.05, 0.36), (0.0, 0.05, 0.9)):
        profile_solid("Trim", [(-x, 0), (x, 0), (x, zh), (-x, zh)], 0.94, M["gold"], mini, bevel=0.015, subsurf=0, z0=z0)
    profile_solid("TrimTop", [(-1.08, 0), (1.08, 0), (1.08, 0.04), (-1.08, 0.04)], 0.95, M["gold"], mini, bevel=0.012, subsurf=0, z0=0.62)


def build_item(mini):
    item = empty("Item", (0.05, 0, 0.93), mini)
    box("Blade", (1.25, 0.2, 0.05), (0.2, 0, 0.03), M["blade"], item, 0.012)
    box("Tip", (0.28, 0.14, 0.04), (0.9, 0, 0.03), M["blade"], item, 0.01)
    box("Guard", (0.1, 0.55, 0.07), (-0.46, 0, 0.04), M["gold"], item, 0.02)
    cyl("Grip", 0.045, 0.34, (-0.7, 0, 0.04), (0, math.radians(90), 0), M["leather"], item, 16)
    return item


def build_hammer(mini):
    # BIG hammer in the same glass + gold family: white-silver handle, navy glass barrel head with gold bands
    hm = empty("Hammer", H_POS, mini)
    cyl("Handle", 0.1, L - 0.1, (-(L - 0.1) / 2, 0, 0), (0, math.radians(90), 0), M["wood"], hm, 24)
    cyl("Cap", 0.14, 0.12, (0.0, 0, 0), (0, math.radians(90), 0), M["gold"], hm, 24)
    cyl("Grip1", 0.125, 0.07, (-0.25, 0, 0), (0, math.radians(90), 0), M["gold"], hm, 24)
    cyl("Grip2", 0.125, 0.07, (-0.5, 0, 0), (0, math.radians(90), 0), M["gold"], hm, 24)
    cyl("Head", 0.3, 0.98, (-L, 0, 0), (0, 0, 0), M["steel"], hm, 40)
    for dz in (-0.33, 0.33):
        cyl("Band", 0.315, 0.07, (-L, 0, dz), (0, 0, 0), M["gold"], hm, 40)
    for dz in (-0.5, 0.5):
        cyl("Cap2", 0.27, 0.05, (-L, 0, dz), (0, 0, 0), M["top"], hm, 40)
    return hm


def text_obj(name, body, mat, loc, parent):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.align_x, cu.size, cu.extrude, cu.bevel_depth = body, "CENTER", 0.7, 0.08, 0.025
    o = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(o)
    o.data.materials.append(mat)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)  # faces the camera (-Y)
    o.parent = parent
    return o


def keyed_scale(o, pairs):
    for f, v in pairs:
        o.scale = (v, v, v) if not isinstance(v, tuple) else v
        o.keyframe_insert("scale", frame=f)


rng = random.Random(5)


def spark_burst(mini, f0, n, power):
    for _ in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.04 + rng.random() * 0.03, subdivisions=1, location=HIT)
        s = bpy.context.active_object
        s.name = "Spark"
        s.data.materials.append(M["spark"])
        s.parent = mini
        ang = rng.random() * math.tau
        spd = (0.9 + rng.random() * 1.6) * power
        vx, vy, vz = math.cos(ang) * spd, math.sin(ang) * spd * 0.6, 1.6 + rng.random() * 1.6
        s.scale = (0, 0, 0)
        s.keyframe_insert("scale", frame=f0 - 1)
        s.keyframe_insert("location", frame=f0 - 1)
        for k in range(1, 9):
            t = k / FPS
            s.location = (HIT.x + vx * t, HIT.y + vy * t, HIT.z + vz * t - 6.0 * t * t)
            sz = max(0.0, 1.0 - k / 8.5)
            s.scale = (sz, sz, sz)
            s.keyframe_insert("location", frame=f0 - 1 + k)
            s.keyframe_insert("scale", frame=f0 - 1 + k)


def star(mini, f0, size):
    import math as m
    pts = []
    for i in range(16):
        r = 1.0 if i % 2 == 0 else 0.5
        a = i * m.pi / 8
        pts.append((m.cos(a) * r, 0, m.sin(a) * r))
    me = bpy.data.meshes.new("StarMesh")
    verts = [(0, 0, 0)] + pts
    faces = [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)]
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("Star", me)
    sc.collection.objects.link(o)
    o.data.materials.append(M["flash_gold"])
    o.location = (0.15, -0.6, 1.25)
    o.parent = mini
    keyed_scale(o, [(f0 - 1, 0.0), (f0, (size, size, size)), (f0 + 5, (size * 1.5, size * 1.5, size * 1.5)), (f0 + 9, 0.0)])
    o.rotation_euler = (0, 0, 0)


def flash(mini, f0, mat, size):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0.05, 0, 1.0), segments=20, ring_count=12)
    o = bpy.context.active_object
    o.name = "Flash"
    o.data.materials.append(mat)
    o.parent = mini
    keyed_scale(o, [(f0 - 1, 0.0), (f0 + 2, (size, size * 0.7, size * 0.35)), (f0 + 8, (size * 1.8, size * 1.3, size * 0.6)), (f0 + 11, 0.0)])


def build_rig(name, xoff, success):
    rig = empty("Rig_" + name, (xoff, 0, 0))
    build_character(rig)
    mini = empty("Mini_" + name, (0, 0, MINI_Z), rig)
    mini.scale = (MINI, MINI, MINI)
    root = empty('AnvilRoot', (0, 0, 0), mini)
    build_anvil(root)
    item = build_item(root)
    hammer = build_hammer(mini)
    f1 = 1
    seq = [(0, 38), (6, WIND), (11, STRIKE), (13, 8), (19, UP + 4), (26, STRIKE), (28, 14), (36, 6), (47, 4)]
    for df, ang in seq:
        hammer.rotation_euler = (0, math.radians(ang), 0)
        hammer.keyframe_insert("rotation_euler", frame=f1 + df)
    for df, dx, dz in ((0, 0, 0), (28, 0, 0), (38, 1.0, -0.4), (47, 1.9, -0.8)):  # the hammer slides away after hit 2
        hammer.location = (H_POS.x + dx, H_POS.y, H_POS.z + dz)
        hammer.keyframe_insert("location", frame=f1 + df)
    base = item.location.copy()
    for df, dz in ((0, 0), (10, 0), (11, -0.025), (13, 0.02), (15, 0), (25, 0), (26, -0.04), (28, 0.035), (31, 0), (47, 0)):
        item.location = (base.x, base.y, base.z + dz)
        item.keyframe_insert("location", frame=f1 + df)
    # cartoon squash and stretch: the anvil squashes on every hit, the hammer head stretches
    for df, sz in ((0, 1.0), (10, 1.0), (11, 0.82), (14, 1.08), (17, 1.0), (25, 1.0), (26, 0.74), (29, 1.12), (33, 1.0)):
        root.scale = (1.0 + (1.0 - sz) * 0.5, 1.0, 1.3 * sz)
        root.keyframe_insert("scale", frame=f1 + df)
    for df, st in ((0, 1.0), (10, 1.0), (11, 0.8), (13, 1.1), (16, 1.0), (25, 1.0), (26, 0.75), (28, 1.15), (32, 1.0)):
        hammer.scale = (1.0, 1.0, st if st < 1 else 1.0 / st * 1.0)
        hammer.scale = (1.0 + (1.0 - st) * 0.4, 1.0, 1.0)
        hammer.keyframe_insert("scale", frame=f1 + df)
    star(mini, f1 + 11, 0.28)
    star(mini, f1 + 26, 0.5)
    spark_burst(mini, f1 + 11, 8, 0.8)
    spark_burst(mini, f1 + 26, 14, 1.15)
    # the hit moments flash GOLD (metal on metal); only the word is green / red (user 2026-12-09)
    word = "SUCCESS" if success else "FAIL"
    t = text_obj(word, word, M["green"] if success else M["red"], (0.0, 0, 2.7), mini)
    keyed_scale(t, [(1, 0.0), (f1 + 28, 0.0), (f1 + 31, 1.35), (f1 + 34, 0.92), (f1 + 37, 1.0)])
    if not success:  # the red word shakes once
        for df, dx in ((41, 0.0), (42, 0.12), (43, -0.12), (44, 0.08), (45, -0.06), (46, 0)):
            t.location = (dx, 0, 2.7)
            t.keyframe_insert("location", frame=f1 + df)
    return rig


build_rig("SUCCESS", -3.4, True)
build_rig("FAIL", 3.4, False)

# ----------------------------------------------------------------------------- world, lights, camera
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.025, 0.04, 0.1, 1)
bg.inputs["Strength"].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=22, location=(0, 0, -0.02))
g = bpy.context.active_object
g.name = "Ground"
g.data.materials.append(M["ground"])


def area(name, loc, energy, color, size, aim=(0, 0, 4.5)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area("Key", (-8, -12, 14), 1300, (1.0, 0.95, 0.85), 5)
area("Fill", (10, -10, 5), 350, (0.7, 0.8, 1.0), 6)
area("Dome", (0, -4, 18), 900, (0.9, 0.95, 1.0), 12, aim=(0, 0, 4.5))
area("Rim", (3, 10, 10), 800, (0.6, 0.75, 1.0), 4)

cd = bpy.data.cameras.new("Cam")
cd.type, cd.ortho_scale = "ORTHO", 15.0
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
cam.location = (0.0, -20.0, 5.6)
cam.rotation_euler = (Vector((0, 0, 5.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.view_settings.view_transform = "Standard"
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue
sc.render.use_freestyle = False
sc.frame_start, sc.frame_end, sc.frame_current = 1, 48, 1


class ENH_OT_overhead(bpy.types.Operator):
    bl_idname = "enhance.overhead_play"
    bl_label = "Play"

    def execute(self, context):
        s = context.scene
        s.frame_start, s.frame_end, s.frame_current = 1, 48, 1
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class ENH_PT_overhead(bpy.types.Panel):
    bl_label = "Enhance over the head"
    bl_idname = "ENH_PT_overhead"
    bl_space_type, bl_region_type, bl_category = "VIEW_3D", "UI", "Enhance"

    def draw(self, context):
        c = self.layout.column()
        c.scale_y = 1.8
        c.operator("enhance.overhead_play", text="Play  (left SUCCESS, right FAIL)")


for cls in (ENH_PT_overhead, ENH_OT_overhead):
    try:
        bpy.utils.unregister_class(cls)
    except Exception:
        pass
    bpy.utils.register_class(cls)
# colour viewport (Material Preview) so the user sees real colours, not grey solid mode
try:
    for area_ in bpy.context.screen.areas:
        if area_.type == "VIEW_3D":
            area_.spaces[0].shading.type = "MATERIAL"
            area_.spaces[0].region_3d.view_perspective = "CAMERA"
except Exception as e:
    print("viewport:", e)
print("enhance_overhead ready")
