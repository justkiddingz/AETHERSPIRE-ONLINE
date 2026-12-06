"""HUD buff icons for the GREATSWORD buffs = renders of their overhead emblems (greatsword_buff_emblems.py), same method as the spear /
dagger / bow (user 2026-12-06: "make the buff icon from the over-head one, in Blender first, show me before it goes in").
EMBER RED family, same frame as every class (outer ring + two half rings), warm red haze behind, same camera / lights as spear_buff_icons_3d.py.
Blazing Blade = upright greatsword + two flames, Bloodfire Rage = flame + blood drop + two arrows, Ember Heart = heart + flame + three embers.
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/greatsword_buff_icons_3d.py", encoding="utf-8").read())
-> Assets/Icons/Buffs/Greatsword/<SkillId>.png (256 px, transparent; crop later with tools/icons/buff_icons_crop.py after the user's OK)
"""
import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Icons", "Buffs", "Greatsword")
os.makedirs(OUT, exist_ok=True)
RES = 256

_win_scene = bpy.context.window.scene
if "GsBuffEmblems" not in bpy.data.collections:
    exec(open(os.path.join(SCRIPTS, "greatsword_buff_emblems.py"), encoding="utf-8").read(), {"__name__": "__main__"})
SRC = bpy.data.collections["GsBuffEmblems"]

# key -> (skill id file name, main colour, light, deep)
SETS = {
    "Blade": ("BlazingBlade", (1.0, 0.30, 0.06), (1.0, 0.70, 0.35), (0.45, 0.05, 0.02)),
    "Rage": ("BloodfireRage", (0.92, 0.10, 0.05), (1.0, 0.62, 0.30), (0.40, 0.02, 0.02)),
    "Heart": ("EmberHeart", (1.0, 0.22, 0.10), (1.0, 0.68, 0.38), (0.45, 0.04, 0.03)),
}

sc = bpy.data.scenes.get("GsBuffIcons") or bpy.data.scenes.new("GsBuffIcons")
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


def haze_mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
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
    src = SRC.objects.get(src_name) or next((o for o in SRC.objects if o.name.startswith(src_name + ".")), None)
    if not src:
        return None
    me = src.data.copy()
    ob = bpy.data.objects.new("GBI_" + src_name, me)
    me.materials.clear()
    me.materials.append(mat)
    sc.collection.objects.link(ob)
    ob.parent = root
    ob.location = (0, y, 0)
    ob.scale = (scale, 1.0, scale)
    return ob


roots = {}
for i, (key, (fname, main, light, deep)) in enumerate(SETS.items()):
    root = bpy.data.objects.new("GBI_root_" + key, None)
    sc.collection.objects.link(root)
    root.location = (i * 8, 0, 0)
    # y grows AWAY from the camera (camera sits at -Y): back layers get +y
    put(root, "Frame_Outer", emis("GBI_main" + key, main, 1.5), 0.00)
    put(root, "Frame_HalfA", emis("GBI_light" + key, light, 1.7), -0.02)
    put(root, "Frame_HalfB", emis("GBI_deep" + key, tuple(min(1, c * 1.7) for c in deep), 2.0), -0.04)
    put(root, key + "_Core", matte("GBI_dark" + key, deep), 0.12, 1.14)
    put(root, key + "_Aura", emis("GBI_aura" + key, main, 0.7), 0.06)
    put(root, key + "_Core", emis("GBI_core" + key, tuple(m * 0.8 + d * 0.2 for m, d in zip(main, deep)), 1.2), 0.0)
    put(root, key + "_Detail", emis("GBI_detail" + key, (1.0, 0.78, 0.30), 1.8), -0.06)
    put(root, key + "_Detail2", emis("GBI_detail2" + key, (1.0, 0.62, 0.15), 1.8), -0.10)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=2.1)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"))
    hm = bpy.data.meshes.new("GBI_haze_" + key)
    bm.to_mesh(hm)
    bm.free()
    h = bpy.data.objects.new("GBI_haze_" + key, hm)
    hm.materials.append(haze_mat("GBI_Haze" + key, (0.95, 0.25, 0.08)))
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
    sc.world = bpy.data.worlds.new("GBI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.4, 0.34, 0.32, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("GBI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("GBI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light_ob(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key_l = light_ob("GBI_key", 80, (1.0, 0.96, 0.9), 3.0)
rim = light_ob("GBI_rim", 60, (1.0, 0.82, 0.7), 1.5)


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
bpy.context.window.scene = _win_scene
print("[GreatswordBuffIcons] done ->", OUT)
