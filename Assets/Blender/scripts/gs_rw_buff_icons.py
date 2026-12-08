"""HUD buff icons of the reworked GREATSWORD buffs = renders of their overhead emblems (run gs_rw_kit.py first). -> Assets/Icons/Buffs/GsRework/"""
import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Buffs", "GsRework")
os.makedirs(OUT, exist_ok=True)
RES = 256
SRC = bpy.data.scenes["GsReworkKit"].collection

sc = bpy.data.scenes.get("GsBuffIconsRW") or bpy.data.scenes.new("GsBuffIconsRW")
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


GOLD, PALE, NAVY = (1.0, 0.55, 0.06), (1.0, 0.82, 0.36), (0.012, 0.025, 0.12)


def put(root, name, mat, y=0.0, x=0.0, z=0.0, scale=1.0, sz=None, roll=0.0):
    source = next(o for o in SRC.objects if o.name.split(".")[0] == name)
    me = source.data.copy()
    me.materials.clear()
    me.materials.append(mat)
    ob = bpy.data.objects.new("BWI_" + name, me)
    sc.collection.objects.link(ob)
    ob.parent = root
    ob.location = (x, y, z)
    ob.scale = (scale, 1.0, sz or scale)
    ob.rotation_euler = (0, roll, 0)
    return ob


gold = emis("GWI_orange", (0.9, 0.16, 0.008), 1.1)
pale = emis("GWI_hot", (1.0, 0.62, 0.12), 1.3)
red = emis("GWI_red", (0.55, 0.018, 0.003), 1.2)
navy = emis("GWI_char", (0.045, 0.008, 0.003), 1.0)

roots = {}
SPECS = (("SymBlade", pale, "SymBladeFire", gold, "BlazingBlade"), ("SymFang", pale, "SymFangLow", red, "BloodfireRage"),
         ("SymHeart", red, "SymHeartCrack", pale, "EmberHeart"))
for i, (key, m1, key2, m2, fname) in enumerate(SPECS):
    root = bpy.data.objects.new("BWI_root_" + key, None)
    sc.collection.objects.link(root)
    root.location = (i * 8, 0, 0)

    def flat_(name, mat, y):
        o = put(root, name, mat, y)
        o.scale = (-1.0, 1.0, 1.0)  # the kit is seen from behind here: un-mirror it

    # y grows AWAY from the camera (camera sits at -Y)
    flat_("EmDisc", navy, 0.2)
    flat_("EmRing", gold, 0.0)
    flat_("EmArcA", pale, -0.04)
    flat_("EmArcB", red, -0.08)
    flat_(key, m1, -0.2)
    flat_(key2, m2, -0.32)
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
    sc.world = bpy.data.worlds.new("BWI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.3, 0.4, 0.5, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("BWI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("BWI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key_l = light("BWI_key", 80, (1.0, 0.96, 0.9), 3.0)
rim = light("BWI_rim", 60, (0.7, 0.92, 1.0), 1.5)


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
    cam_data.ortho_scale = 2.75 * 2 * 1.02
    key_l.location = c + Vector((-2.5, -3.0, 3.0))
    aim(key_l, c)
    rim.location = c + Vector((2.0, 2.5, 1.5))
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, fname + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", fname)
print("[GsReworkBuffIcons] done ->", OUT)
