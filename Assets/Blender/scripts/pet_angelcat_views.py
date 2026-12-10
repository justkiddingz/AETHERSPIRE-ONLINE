"""Render the 4 reference views (front, left side, back, 3/4) of the current Angel Cat scene with EEVEE -> Assets/Blender/AngelCat/v_*.png (ortho, same framing)."""
import bpy, math, os
from mathutils import Vector
sc = bpy.context.scene
OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat"
os.makedirs(OUT, exist_ok=True)
for n in ("Key", "Fill", "Rim", "VCam"):
    if n in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)


def area(name, loc, energy, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy, ld.size, ld.color = energy, size, col
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.55)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area("Key", (-5, -6, 7.5), 620, 5, (1, 0.94, 0.88)); area("Fill", (6, -5, 3), 300, 6, (1, 0.92, 0.96)); area("Rim", (3, 6.5, 4.5), 500, 3, (0.9, 0.93, 1))
g = bpy.data.objects.get("Ground")
if g:
    g.hide_render = False
cd = bpy.data.cameras.new("VCam"); cd.type = "ORTHO"; cd.ortho_scale = 1.75
cam = bpy.data.objects.new("VCam", cd); sc.collection.objects.link(cam)
prev = sc.camera; sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 560
sc.view_settings.view_transform = "Standard"
for nm, loc in (("front", (0, -10, 0.55)), ("side", (10, 0, 0.55)), ("back", (0, 10, 0.55)), ("q34", (-6.5, -7.5, 3.4))):
    cam.location = loc
    cam.rotation_euler = (Vector((0.0, 0.1, 0.52)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, "v_" + nm + ".png")
    bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(cam, do_unlink=True)
sc.camera = prev
if g:
    g.hide_render = False
print("views ok")
