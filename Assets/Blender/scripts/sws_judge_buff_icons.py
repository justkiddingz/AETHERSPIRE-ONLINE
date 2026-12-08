"""HUD buff icons of the HEAVENLY JUDGE sword + shield buffs = renders of their overhead emblems (run sws_judge_kit.py first).
-> Assets/Icons/Buffs/SwsJudge/ (then tools/icons/buff_icons_crop.py)"""
import bpy
import os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Buffs", "SwsJudge")
os.makedirs(OUT, exist_ok=True)
SRC = bpy.data.scenes["SwsJudgeKit"].collection

sc = bpy.data.scenes.get("SwsJudgeBuffIcons") or bpy.data.scenes.new("SwsJudgeBuffIcons")
for o in list(sc.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)


def lin(c):
    return tuple((v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c)


def mat(name, rgb, glow, metal, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(rgb), 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = (*lin(rgb), 1)
    b.inputs["Emission Strength"].default_value = glow
    return m


# the game's five judge colours (SwsJudgeClient COLOR)
MATS = {
    "K": mat("SJI_navy", (10, 16, 44), 0.15, 0.6, 0.35),
    "R": mat("SJI_royal", (20, 48, 150), 0.35, 0.5, 0.3),
    "A": mat("SJI_azure", (30, 110, 225), 0.8, 0.3, 0.3),
    "S": mat("SJI_silver", (196, 214, 245), 0.55, 0.8, 0.22),
    "W": mat("SJI_white", (215, 232, 255), 1.0, 0.2, 0.3),
}

roots = {}
for i, (symbol, fname) in enumerate((("shield", "BulwarkStance"), ("crown", "SteadfastOath"), ("bell", "SecondWind"))):
    root = bpy.data.objects.new("SJI_root_" + symbol, None)
    sc.collection.objects.link(root)
    root.location = (i * 9, 0, 0)
    for source in SRC.objects:
        base = source.name.split(".")[0]
        if not (base.startswith("EmBase") or base.startswith("Em_" + symbol)):
            continue
        me = source.data.copy()
        me.materials.clear()
        me.materials.append(MATS[base.rsplit("_", 1)[1]])
        ob = bpy.data.objects.new("SJI_" + base, me)
        sc.collection.objects.link(ob)
        ob.parent = root
        k = 1.28 if base.startswith("Em_") else 1.0  # the symbol bigger than in game: it must read at 24 px
        ob.scale = (k, 3.0, k)  # thicker than in game, so the bevel light reads
        bev = ob.modifiers.new("bev", "BEVEL")
        bev.width, bev.segments = 0.025, 2
    roots[fname] = root

try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 96
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 256
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
if not sc.world:
    sc.world = bpy.data.worlds.new("SJI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.2, 0.3, 0.5, 1)
bg.inputs[1].default_value = 0.5

cam_data = bpy.data.cameras.new("SJI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("SJI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key = light("SJI_key", 130, (1.0, 0.97, 0.94), 2.5)
rim = light("SJI_rim", 200, (0.45, 0.7, 1.0), 1.2)


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


for fname, root in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not root
    sc.view_layers[0].update()
    pts = [ob.matrix_world @ Vector(c) for ob in root.children for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    cam_data.ortho_scale = max(hi.x - lo.x, hi.z - lo.z) * 1.1
    cam.location = c + Vector((0.2, 1.0, 0.14)).normalized() * 9
    aim(cam, c)
    key.location = c + Vector((2.6, 3.0, 3.0))  # screen top-left
    aim(key, c)
    rim.location = c + Vector((-3.0, 0.9, -1.6))  # screen lower-right edge
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, fname + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", fname)
print("[SWS JUDGE BUFF ICONS] done ->", OUT)
