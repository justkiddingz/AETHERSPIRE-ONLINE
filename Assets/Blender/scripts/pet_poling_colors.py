"""
Peach Poling colour variants (user 2026-12-10): ONE purchase = 3 colours the owner can switch between (Peach / Lilac / Sky).
Same shape, only the main colour (Body) + the cheek blush change; the green sprout on top stays green (it glows a little at night in game).
Run inside the live Blender scene made by pet_poling_anim.py. Renders the 3 menu / shop pictures (transparent, 512 px) to
Assets/Blender/Pet/poling_color_<id>.png, then DONE marker. The in-game colours are the same sRGB values (PetColors in Config.RobuxShop).
"""
import bpy, os, math
from mathutils import Vector

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet"
# id -> (body sRGB, blush sRGB)
VARIANTS = {
    "peach": ((255, 168, 193), (255, 107, 140)),
    "lilac": ((205, 176, 245), (232, 128, 214)),
    "sky": ((158, 206, 255), (255, 150, 188)),
}


def lin(c):
    f = lambda v: (v / 255.0) ** 2.2
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def set_col(obj_names, rgb):
    for n in obj_names:
        ob = bpy.data.objects.get(n)
        if not ob:
            continue
        for m in ob.data.materials:
            b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = lin(rgb)
            for k in ("Subsurface Color",):
                if k in b.inputs:
                    b.inputs[k].default_value = lin(rgb)


sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
sc.frame_set(1)
for n in ("Floor", "PickupCoin", "Heart0", "Heart1", "Heart2", "Heart3"):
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
done_mark = os.path.join(OUT, "colors.DONE")
if os.path.exists(done_mark):
    os.remove(done_mark)
_queue = list(VARIANTS.items())


def _tick():
    if not _queue:
        for n in ("Heart0", "Heart1", "Heart2", "Heart3"):
            ob = bpy.data.objects.get(n)
            if ob:
                ob.hide_render = False
        set_col(("Body",), VARIANTS["peach"][0])
        set_col(("Blush", "Blush_001"), VARIANTS["peach"][1])
        open(done_mark, "w").write("ok")
        return None
    vid, (body, blush) = _queue.pop(0)
    set_col(("Body",), body)
    set_col(("Blush", "Blush_001"), blush)
    sc.render.filepath = os.path.join(OUT, f"poling_color_{vid}.png")
    bpy.ops.render.render(write_still=True)
    return 0.5


bpy.app.timers.register(_tick, first_interval=1.0)
print("colour renders queued")
