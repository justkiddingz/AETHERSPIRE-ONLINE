"""HUD buff icons for the SWORD & SHIELD buffs = renders of their overhead emblems (HUD icon = render of the SAME emblem, like the dagger / bow).
Emblem meshes come from sws_buff_emblems.py (run it first: the collection "SwsBuffEmblems" must exist); layers are stacked as in game
(dark outline, aura, core, detail, bar, 3 frame layers) with a warm gold haze behind, same camera / lights / render settings as
dagger_buff_icons_3d.py.  -> Assets/Icons/Buffs/SwordShield/<SkillId>.png   (crop: python tools/icons/buff_icons_crop.py SwordShield)
"""
import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Buffs", "SwordShield")
os.makedirs(OUT, exist_ok=True)
RES = 256
SRC = bpy.data.collections["SwsBuffEmblems"]

# key -> (skill id file name, main colour, light, deep)
SETS = {
    "Bulwark": ("BulwarkStance", (1.0, 0.72, 0.22), (1.0, 0.9, 0.55), (0.45, 0.22, 0.03)),
    "Oath": ("SteadfastOath", (1.0, 0.55, 0.12), (1.0, 0.82, 0.45), (0.45, 0.17, 0.02)),
    "Wind": ("SecondWind", (1.0, 0.72, 0.22), (1.0, 0.9, 0.6), (0.5, 0.2, 0.05)),
}

sc = bpy.data.scenes.get("SwsBuffIcons") or bpy.data.scenes.new("SwsBuffIcons")
for o in list(sc.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)


def emis(name, rgb, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def matte(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.6
    return m


def haze_mat(rgb):
    m = bpy.data.materials.get("SBI_Haze") or bpy.data.materials.new("SBI_Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5)
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = 1.4
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    L = nt.links
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], gr.inputs["Vector"])
    L.new(gr.outputs["Color"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], mix.inputs["Fac"])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def put(root, src_name, mat, y, scale=1.0):
    src = SRC.objects.get(src_name)
    if not src:
        return None
    me = src.data.copy()
    ob = bpy.data.objects.new("SBI_" + src_name, me)
    me.materials.clear()
    me.materials.append(mat)
    sc.collection.objects.link(ob)
    ob.parent = root
    ob.location = (0, y, 0)
    ob.scale = (scale, 1.0, scale)
    return ob


roots = {}
for i, (key, (fname, main, light, deep)) in enumerate(SETS.items()):
    root = bpy.data.objects.new("SBI_root_" + key, None)
    sc.collection.objects.link(root)
    root.location = (i * 8, 0, 0)
    # y grows AWAY from the camera (camera sits at -Y): back layers get +y
    put(root, "Frame_Outer", emis("SBI_main" + key, main, 2.2), 0.00)
    put(root, "Frame_HalfA", emis("SBI_light" + key, light, 2.4), -0.02)
    put(root, "Frame_HalfB", emis("SBI_deep" + key, tuple(min(1, c * 1.7) for c in deep), 2.0), -0.04)
    put(root, key + "_Core", matte("SBI_dark" + key, deep), 0.12, 1.14)
    put(root, key + "_Aura", emis("SBI_aura" + key, main, 1.0), 0.06)
    put(root, key + "_Core", emis("SBI_core" + key, tuple(m * 0.6 + d * 0.4 for m, d in zip(main, deep)), 2.0), 0.0)
    put(root, key + "_Detail", emis("SBI_detail" + key, (1.0, 0.96, 0.8), 3.0), -0.06)
    put(root, key + "_Detail2", matte("SBI_bar" + key, (0.42, 0.12, 0.05)), -0.10)
    # warm haze behind
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=2.1)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"))
    hm = bpy.data.meshes.new("SBI_haze_" + key)
    bm.to_mesh(hm)
    bm.free()
    h = bpy.data.objects.new("SBI_haze_" + key, hm)
    hm.materials.append(haze_mat((0.95, 0.55, 0.12)))
    sc.collection.objects.link(h)
    h.parent = root
    h.location = (0, 0.25, 0)
    roots[key] = (root, fname)

try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 64
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
except Exception:
    pass
if not sc.world:
    sc.world = bpy.data.worlds.new("SBI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.45, 0.4, 0.3, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("SBI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("SBI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key_l = light("SBI_key", 80, (1.0, 0.96, 0.9), 3.0)
rim = light("SBI_rim", 60, (1.0, 0.88, 0.6), 1.5)


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


for key, (rt, fname) in roots.items():
    for k2, (other, _) in roots.items():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not rt
    sc.view_layers[0].update()
    c = rt.matrix_world.translation.copy()
    cam.location = c + Vector((-0.22, -1.0, 0.16)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = 2.1 * 2 * 1.08
    key_l.location = c + Vector((-2.5, -3.0, 3.0))
    aim(key_l, c)
    rim.location = c + Vector((2.0, 2.5, 1.5))
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, fname + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", fname)
print("[SwsBuffIcons] done ->", OUT)
