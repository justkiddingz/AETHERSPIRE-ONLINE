"""Angel Cat validation (Blender): flat white silhouettes of the whole scene (Ground hidden) from the reference sheet's own registration
(ref/pets/image_b8820553.jpeg: floor y=574, scale 333.6 px/m, front centre x=186, side axis x=510 -> y=0). Writes AngelCat/val/sil_front.png, sil_side.png.
Compare with pet_angelcat_iou.py."""
import bpy, os, math
D = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat"
S = 367 / 1.1
VIEWS = {"front": dict(box=(20, 150, 360, 580), c=186.0, loc="front"), "side": dict(box=(350, 150, 740, 580), c=510.0, loc="side")}
sc = bpy.context.scene
old = (sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.camera)
g = bpy.data.objects.get("Ground"); gh = g.hide_render if g else None
if g: g.hide_render = True
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "FLAT"; sc.display.shading.color_type = "SINGLE"; sc.display.shading.single_color = (1, 1, 1)
sc.world.color = (0, 0, 0); sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = False
for nm, v in VIEWS.items():
    x0, y0, x1, y1 = v["box"]; W, H = x1 - x0, y1 - y0
    cd = bpy.data.cameras.new("SilCam"); cd.type = "ORTHO"; cd.ortho_scale = max(W, H) / S
    cam = bpy.data.objects.new("SilCam", cd); sc.collection.objects.link(cam)
    uc = ((x0 + x1) / 2 - v["c"]) / S; zc = (574 - (y0 + y1) / 2) / S
    if nm == "front":
        cam.location = (uc, -10, zc); cam.rotation_euler = (math.radians(90), 0, 0)
    else:
        cam.location = (10, uc, zc); cam.rotation_euler = (math.radians(90), 0, math.radians(90))
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    sc.render.filepath = os.path.join(D, "val", "sil_%s.png" % nm)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.camera = old
if g: g.hide_render = gh
print("sil done")
