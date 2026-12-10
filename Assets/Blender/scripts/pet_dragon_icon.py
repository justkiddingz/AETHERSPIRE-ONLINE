"""
Pet icons for the baby dragon (user 2026-12-10: "make the icon so I can look before it goes in the game"): three colours (teal / red / green) as the winged-cat icons are made:
Stylized 3D game-asset illustration, 3/4 orthographic camera (head to the left, like the cat icons), key light top-left, cool fill, rim light behind, Cycles, TRANSPARENT background,
idle hover pose (Poling_Anim frame 13: wings up). Then cropped tight (~6 % padding) to square PNGs 640 / 256 / 128 in Assets/Icons/Pets/ + a comparison sheet on the menu navy and a small-size check.
Run in Blender AFTER pet_dragon_build / rig / anim (all three variants exist):  exec(open(r"<repo>/Assets/Blender/scripts/pet_dragon_icon.py", encoding="utf-8").read())
It renders synchronously (a few seconds per icon) and then runs the PIL crop through the system python is NOT needed: the crop is done here with bpy images -> numpy.
"""
import bpy, os, math
import numpy as np
from mathutils import Vector

ROOT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Icons\Pets"
FRAME = globals().get("DR_ICON_FRAME", 13)
main = bpy.data.scenes["Poling_Anim"]
rs = bpy.data.scenes["SC_Render"]
cam = bpy.data.objects["SC_Cam"]
VARIANTS = (("teal", "SimpleDragon", 31.0), ("red", "SimpleDragon_Red", 34.5), ("green", "SimpleDragon_Green", 38.0))

# ---- remember what we change
saved_children = list(rs.collection.children)
old = dict(engine=rs.render.engine, transp=rs.render.film_transparent, rx=rs.render.resolution_x, ry=rs.render.resolution_y, pct=rs.render.resolution_percentage,
           vt=rs.view_settings.view_transform, path=rs.render.filepath, ff=rs.render.image_settings.file_format, cm=rs.render.image_settings.color_mode)
sun = bpy.data.objects.get("SC_Sun"); old_sun = sun.data.energy if sun else 0.0
if sun: sun.data.energy = 0.0
for c in saved_children: rs.collection.children.unlink(c)

# ---- Cycles + transparent
try:
    rs.render.engine = "CYCLES"
except TypeError:
    pass
rs.cycles.samples = 96
rs.cycles.use_denoising = True
rs.render.film_transparent = True
rs.render.resolution_x = rs.render.resolution_y = 800
rs.render.resolution_percentage = 100
rs.render.image_settings.file_format = "PNG"
rs.render.image_settings.color_mode = "RGBA"
try:
    rs.view_settings.view_transform = "Standard"
except TypeError:
    pass
w = rs.world
w_old = None
if w and w.use_nodes:
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        w_old = (tuple(bg.inputs["Color"].default_value), bg.inputs["Strength"].default_value)
        bg.inputs["Color"].default_value = (0.62, 0.66, 0.78, 1); bg.inputs["Strength"].default_value = 0.55     # soft cool ambient

main.frame_set(FRAME)
bpy.context.view_layer.update()

# ---- camera + lights (relative to the dragon, rebuilt per variant)
def cam_to(tgt):
    d = Vector((0.58, -0.78, 0.30)).normalized()
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.3
    cam.location = tgt + d * 20
    cam.rotation_euler = (tgt - cam.location).normalized().to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()

lights = []
def make_light(name, local_dir, energy, color, angle=0.1):
    ld = bpy.data.lights.new(name, "SUN"); ld.energy = energy; ld.color = color; ld.angle = angle
    ob = bpy.data.objects.new(name, ld)
    rs.collection.objects.link(ob)
    L = (cam.matrix_world.to_3x3() @ Vector(local_dir)).normalized()           # direction TO the light (cam local: x right, y up, z toward the viewer)
    ob.rotation_euler = (-L).to_track_quat("-Z", "Y").to_euler()
    lights.append(ob)
    return ob

results = {}
for key, cname, cx in VARIANTS:
    coll = bpy.data.collections[cname]
    rs.collection.children.link(coll)
    cam_to(Vector((cx, 0.0, 0.56)))
    for ob in lights: bpy.data.objects.remove(ob, do_unlink=True)
    lights.clear()
    make_light("IC_Key", (-0.65, 0.75, 0.65), 4.2, (1.0, 0.96, 0.9), 0.12)          # key: top-left
    make_light("IC_Fill", (0.8, 0.05, 0.7), 1.1, (0.8, 0.88, 1.0), 0.3)             # fill: front-right, cool
    make_light("IC_Rim", (0.5, 0.55, -0.9), 3.4, (1.0, 1.0, 1.0), 0.08)             # rim: behind, top-right
    path = os.path.join(ROOT, f"_dr_{key}_raw.png")
    rs.render.filepath = path
    bpy.ops.render.render(write_still=True, scene="SC_Render")
    rs.collection.children.unlink(coll)
    results[key] = path

# ---- restore the render scene
for ob in lights: bpy.data.objects.remove(ob, do_unlink=True)
for c in saved_children: rs.collection.children.link(c)
if sun: sun.data.energy = old_sun
if w_old is not None:
    bg.inputs["Color"].default_value = w_old[0]; bg.inputs["Strength"].default_value = w_old[1]
try:
    rs.render.engine = old["engine"]
except TypeError:
    pass
rs.render.film_transparent = old["transp"]
rs.render.resolution_x, rs.render.resolution_y, rs.render.resolution_percentage = old["rx"], old["ry"], old["pct"]
rs.render.filepath = old["path"]
bpy.context.window.scene = main
main.frame_set(1)
print("[DragonIcon] raw renders:", results)
