"""Renders the SimpleDragon from the reference's 4 views (front, left side (faces left), back, three-quarter) into Pet/SimpleDragon/dv_*.png (EEVEE, scene SC_Render)."""
import bpy, os
from mathutils import Vector
CX = globals().get("DR_CX", 31.0)
scene = bpy.data.scenes["Poling_Anim"]; rs = bpy.data.scenes["SC_Render"]
cam = bpy.data.objects["SC_Cam"]
OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet\SimpleDragon"
saved = list(rs.collection.children)
for c in saved: rs.collection.children.unlink(c)
rs.collection.children.link(bpy.data.collections["SimpleDragon"])
rs.render.resolution_x = 700; rs.render.resolution_y = 700; rs.render.film_transparent = False
tgt = Vector((CX, 0.12, 0.45))
views = {"front": Vector((0, -1, 0.05)), "side": Vector((1, 0, 0.05)), "back": Vector((0, 1, 0.05)), "q34": Vector((0.62, -0.78, 0.28))}
for k, d in views.items():
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.5 if k == "side" else 1.4
    d = d.normalized(); cam.location = tgt + d * 10
    cam.rotation_euler = (tgt - cam.location).normalized().to_track_quat("-Z", "Y").to_euler()
    rs.render.filepath = os.path.join(OUT, f"dv_{k}.png")
    bpy.ops.render.render(write_still=True, scene="SC_Render")
rs.collection.children.unlink(bpy.data.collections["SimpleDragon"])
for c in saved: rs.collection.children.link(c)
bpy.context.window.scene = scene
print("[dragon render] ok")
