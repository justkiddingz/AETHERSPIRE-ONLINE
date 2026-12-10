"""Workbench renders of the SimpleCat collection: front / side / top (ortho) + 3/4 -> Assets/Blender/Pet/SimpleCat/*.png (separate scene SC_Render so other cats don't show)."""
import bpy, os
from mathutils import Vector
OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet\SimpleCat"
os.makedirs(OUT, exist_ok=True)
rs = bpy.data.scenes.get("SC_Render") or bpy.data.scenes.new("SC_Render")
for c in list(rs.collection.children):
    rs.collection.children.unlink(c)
rs.collection.children.link(bpy.data.collections["SimpleCat"])
rs.render.engine = "BLENDER_WORKBENCH"
rs.display.shading.light = "STUDIO"
rs.display.shading.color_type = "MATERIAL"
rs.display.shading.show_shadows = False
rs.view_settings.view_transform = "Standard"
rs.render.resolution_x = 900
rs.render.resolution_y = 900
w = bpy.data.worlds.get("SC_W") or bpy.data.worlds.new("SC_W")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = SC_BG if "SC_BG" in globals() else (0.25, 0.25, 0.28, 1)
rs.world = w
cam = bpy.data.objects.get("SC_Cam") or bpy.data.objects.new("SC_Cam", bpy.data.cameras.new("SC_Cam"))
if cam.name not in rs.collection.objects:
    rs.collection.objects.link(cam)
rs.camera = cam
CX = globals().get("SC_CX", 15.5)
ctr = Vector((CX, 0.1, 0.48))
def shot(name, loc, ortho=True, scale=1.25, lens=50):
    cam.data.type = "ORTHO" if ortho else "PERSP"
    cam.data.ortho_scale = scale
    cam.data.lens = lens
    cam.location = loc
    d = (ctr - Vector(loc)).normalized()
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    rs.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene="SC_Render")
shot("front", (CX, -20, 0.48))
shot("side", (CX + 20, 0.1, 0.48))
shot("top", (CX, 0.1, 20))
shot("q34", (CX - 1.25, -1.6, 0.95), ortho=False, lens=50)
