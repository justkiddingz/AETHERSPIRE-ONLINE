"""
Render a silhouette / colour check of one cat from the SAME camera as ref/pets/new.jpg (front, orthographic, 768x768, 660 px = 1 m, x origin = face centre px 392, floor y = 720 px).
Set before exec: CHK_PREFIX (object-name prefix, e.g. "LP_"), CHK_X (root x in metres), CHK_OUT (png path). Other objects are hidden for the render only (restored afterwards).
Then compare with LowPolyCat/lp_check.py (IoU + overlay).
"""
import bpy, os
from mathutils import Vector
sc = bpy.context.scene
K = 1.0 / 660.0
prefix, rx, out = CHK_PREFIX, CHK_X, CHK_OUT
hid = []
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE", "EMPTY", "ARMATURE") and not o.name.startswith(prefix):
        hid.append((o, o.hide_render)); o.hide_render = True
cd = bpy.data.cameras.new("CHKCam"); cd.type = "ORTHO"; cd.ortho_scale = 768 * K
cam = bpy.data.objects.new("CHKCam", cd); sc.collection.objects.link(cam)
cam.location = (rx + (384 - globals().get("CHK_OX", 392.0)) * K, -10, (720 - 384) * K)
cam.rotation_euler = (1.5707963, 0, 0)
prev = sc.camera; sc.camera = cam
r = sc.render
old = (r.resolution_x, r.resolution_y, r.resolution_percentage, r.film_transparent, r.filepath)
r.resolution_x = r.resolution_y = 768; r.resolution_percentage = 100; r.film_transparent = True
sc.view_settings.view_transform = "Standard"
r.filepath = out
bpy.ops.render.render(write_still=True)
r.resolution_x, r.resolution_y, r.resolution_percentage, r.film_transparent, r.filepath = old
sc.camera = prev
bpy.data.objects.remove(cam, do_unlink=True)
for o, h in hid:
    o.hide_render = h
tris = sum(len(o.data.polygons) and sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.name.startswith(prefix) and o.type == "MESH")
print("rendered", out, "| tris", tris)
