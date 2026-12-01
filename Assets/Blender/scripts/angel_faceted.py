"""
Aetherspire Online - fountain angel, MONSTER-STYLE variant (user 2026-12-02: "like the monsters on our map" = the
low-poly FACETED style of bear_lowpoly.py / hornhare_lowpoly.py): same sculpt as angel_lush.py, then every piece goes
through the monsters' lowpoly() pass - collapse-decimate to a face budget, planar-dissolve (7 deg) into broad flat
facets, triangulate, flat shading. Placed beside the Lush angel (x + 1.9) in scene "AngelLush" for comparison;
objects are prefixed "ALF_".
Run AFTER angel_lush.py:  exec(open(r"<repo>/Assets/Blender/scripts/angel_faceted.py", encoding="utf-8").read())
"""
import math
import bpy
from mathutils import Matrix

scn = bpy.data.scenes["AngelLush"]
bpy.context.window.scene = scn
OFF = 1.9
for ob in [o for o in scn.objects if o.name.startswith("ALF_")]:
    bpy.data.objects.remove(ob, do_unlink=True)


def apply_mods(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def lowpoly(ob, faces, planar_deg=7.0):
    """the monster pipeline (hornhare_lowpoly.lowpoly)"""
    n = len(ob.data.polygons)
    if n > faces:
        m = ob.modifiers.new("Dec", "DECIMATE")
        m.decimate_type = "COLLAPSE"
        m.ratio = faces / n
        apply_mods(ob)
    if planar_deg:
        m = ob.modifiers.new("Planar", "DECIMATE")
        m.decimate_type = "DISSOLVE"
        m.angle_limit = math.radians(planar_deg)
        ob.modifiers.new("Tri", "TRIANGULATE")
        apply_mods(ob)
    for p in ob.data.polygons:
        p.use_smooth = False


def budget(name, dims):
    big = max(dims)
    if any(k in name for k in ("Lid", "Brow", "Lash", "Mouth", "HairLine")):
        return 12
    if any(k in name for k in ("_L", "_F", "_P", "_C")) and big < 0.12:
        return 10           # ivy leaves / flower petals
    if "Body" in name:
        return 520
    if any(k in name for k in ("Robe", "Hood", "Overskirt", "Hair", "Sash")):
        return 230
    if "Wing" in name and "Rim" not in name:
        return 60
    if "Plinth" in name:
        return 160
    return 48


src = [o for o in scn.objects if o.type == "MESH" and o.name.startswith("AL_")]
for o in src:
    c = o.copy()
    c.data = o.data.copy()
    c.name = "ALF_" + o.name[3:]
    c.matrix_world = Matrix.Translation((OFF, 0, 0)) @ o.matrix_world
    scn.collection.objects.link(c)
    lowpoly(c, budget(c.name, o.dimensions))
tris = 0
for o in scn.objects:
    if o.type == "MESH" and o.name.startswith("ALF_") and "Plinth" not in o.name:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
cam = scn.camera
cam.location = (0.95 + 1.2, -6.4, 2.1)
cam.rotation_euler = ((cam.location * 0).copy() + __import__("mathutils").Vector((0.95, 0, 1.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
scn.render.resolution_x, scn.render.resolution_y = 1800, 1300
print("[ANGEL FACETED] copies", len(src), "tris", tris)
