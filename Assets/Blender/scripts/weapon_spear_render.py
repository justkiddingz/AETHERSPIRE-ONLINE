"""
Contact sheet of the 7 floor spears (weapon_floors.py must have been run). Writes docs/asset_art/spears_F<n>.png (one per floor, 3/4 view)
and docs/asset_art/spears_sheet.png (all 7 side by side). Run inside Blender.
"""
import os, math, bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "docs", "asset_art")
os.makedirs(OUT, exist_ok=True)
SC = bpy.data.scenes["WeaponFloors"]
bpy.context.window.scene = SC
eng = SC.render
for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        eng.engine = e
        break
    except TypeError:
        pass
eng.resolution_x, eng.resolution_y = 420, 1000
eng.film_transparent = False
w = bpy.data.worlds.get("WF_World") or bpy.data.worlds.new("WF_World")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.30, 0.32, 0.36, 1)
bg.inputs[1].default_value = 1.0
SC.world = w
cam = bpy.data.objects.get("WF_Cam")
if not cam:
    cam = bpy.data.objects.new("WF_Cam", bpy.data.cameras.new("WF_Cam"))
    SC.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.clip_end = 200
SC.camera = cam
ROW = 3.2
files = []
for fl in range(1, 8):
    oy = -(fl - 1) * ROW
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = not o.name.startswith(f"F{fl}D_Spear_")
            o.hide_viewport = o.hide_render
    c = Vector((9.0, oy, 0.55))
    cam.location = c + Vector((4.5, -9.0, 1.6))
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 3.2
    eng.filepath = os.path.join(OUT, f"spears_F{fl}.png")
    bpy.ops.render.render(write_still=True)
    files.append(eng.filepath)
print("[SPR]", files)
