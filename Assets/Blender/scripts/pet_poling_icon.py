"""
Peach Poling shop / menu picture (user 2026-12-10): the pet on a TRANSPARENT background, 3/4 view, Cycles, key light top-left + rim.
Run inside the live Blender scene made by pet_poling_anim.py (the rig is at frame 1 = idle pose).
Output: Assets/Blender/Pet/poling_shop.png (512x512) - cropped + resized by the caller (tools/icons/pet_icon_crop.py).
"""
import bpy, os, math
from mathutils import Vector

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet"
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
sc.frame_set(1)
for n in ("Floor", "PickupCoin"):
    ob = bpy.data.objects.get(n)
    if ob:
        ob.hide_render = True
cam = bpy.data.objects["Cam"]
cam.data.ortho_scale = 2.25
az = math.radians(26)
cam.location = (10.0 * math.sin(az), -10.0 * math.cos(az), 3.6)
cam.rotation_euler = (Vector((0, 0, 0.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 512
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = os.path.join(OUT, "poling_shop.png")
if os.path.exists(sc.render.filepath):
    os.remove(sc.render.filepath)


def _go():
    bpy.ops.render.render(write_still=True)
    return None


bpy.app.timers.register(_go, first_interval=1.0)
print("icon render queued")
