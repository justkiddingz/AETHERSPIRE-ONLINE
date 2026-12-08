"""HUD buff icons of the THUNDER-DRAGON spear buffs (user 2026-12-08 "อย่าลืม icon buff") = 3D renders of their overhead
emblems, black iron + gold. Run spear_dragon_kit.py first. -> Assets/Icons/Buffs/SpearDragon/
Then: python tools/icons/buff_icons_crop.py SpearDragon
"""
import os
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Buffs", "SpearDragon")
os.makedirs(OUT, exist_ok=True)
SRC = bpy.data.scenes["SpearDragonKit"].collection

sc = bpy.data.scenes.get("SpearDragonIcons") or bpy.data.scenes.new("SpearDragonIcons")
for o in list(sc.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)


def mat(name, base, metallic, rough, glow=(0, 0, 0), strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = (*glow, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


iron = mat("SDI_iron", (0.025, 0.019, 0.012), 0.7, 0.38)
gold = mat("SDI_gold", (1.0, 0.55, 0.06), 0.85, 0.27, (1.0, 0.45, 0.0), 0.35)
pale = mat("SDI_pale", (1.0, 0.85, 0.4), 0.2, 0.3, (1.0, 0.76, 0.2), 1.4)


def put(root, name, m, depth, thick, scale=1.0):
    """kit mesh: width on -X, height on Z, the viewer is at +Y"""
    source = next(o for o in SRC.objects if o.name.split(".")[0] == name)
    me = source.data.copy()
    me.materials.clear()
    me.materials.append(m)
    ob = bpy.data.objects.new("SDI_" + name, me)
    sc.collection.objects.link(ob)
    ob.parent = root
    low = min(v.co.y for v in me.vertices)
    ob.location = (0, depth - low * thick, 0)
    ob.scale = (scale, thick, scale)
    bev = ob.modifiers.new("bevel", "BEVEL")
    bev.width, bev.segments, bev.limit_method = 0.025, 2, "ANGLE"
    return ob


ICONS = {"KeenPoint": ("SymMark_G", "SymMarkCore_P"), "Tailwind": ("SymBanner_G", "SymBannerCore_P"),
         "StormAvatar": ("SymStorm_G", "SymStormEyes_P", "SymStormCore_G")}
roots = {}
for i, (fname, syms) in enumerate(ICONS.items()):
    root = bpy.data.objects.new("SDI_root_" + fname, None)
    sc.collection.objects.link(root)
    root.location = (i * 8, 0, 0)
    put(root, "EmDisc_K", iron, 0.0, 4)
    put(root, "EmRing_G", gold, 0.1, 7)
    put(root, "EmArcA_G", gold, 0.17, 3)
    put(root, "EmArcB_G", gold, 0.17, 3)
    put(root, syms[0], gold, 0.22, 7)
    put(root, syms[1], pale, 0.52, 3)
    if len(syms) > 2:
        put(root, syms[2], pale, 0.56, 3)
    roots[fname] = root

try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 64
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 256
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
if not sc.world:
    sc.world = bpy.data.worlds.new("SDI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.35, 0.3, 0.22, 1)
bg.inputs[1].default_value = 0.8

cam_data = bpy.data.cameras.new("SDI_cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 4.4
cam = bpy.data.objects.new("SDI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key = light("SDI_key", 150, (1.0, 0.95, 0.86), 2.5)
rim = light("SDI_rim", 220, (1.0, 0.72, 0.25), 1.2)


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


for fname, root in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not root
    sc.view_layers[0].update()
    c = root.matrix_world.translation.copy()
    cam.location = c + Vector((0.22, 1.0, 0.14)).normalized() * 9  # seen from the front, a little from the left
    aim(cam, c)
    key.location = c + Vector((2.6, 3.0, 3.0))  # screen top-left
    aim(key, c)
    rim.location = c + Vector((-3.0, 0.9, -1.6))  # screen lower-right edge
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, fname + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", fname)
print("[SPEAR DRAGON BUFF ICONS] done ->", OUT)
