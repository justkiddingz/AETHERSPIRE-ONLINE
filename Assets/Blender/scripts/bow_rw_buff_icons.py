"""HUD buff icons of the reworked BOW buffs = renders of their overhead emblems (run bow_rw_kit.py first). -> Assets/Icons/Buffs/BowRework/"""
import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Buffs", "BowRework")
os.makedirs(OUT, exist_ok=True)
RES = 256
SRC = bpy.data.scenes["BowReworkKit"].collection

sc = bpy.data.scenes.get("BowBuffIconsRW") or bpy.data.scenes.new("BowBuffIconsRW")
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


gold = emis("BWI_gold", GOLD, 1.6)
pale = emis("BWI_pale", PALE, 1.8)
navy = emis("BWI_navy", NAVY, 1.0)

roots = {}
for i, (key, fname) in enumerate((("Eye", "HawkEye"), ("Arrows", "RapidNock"), ("Sights", "SnipersFocus"))):
    root = bpy.data.objects.new("BWI_root_" + key, None)
    sc.collection.objects.link(root)
    root.location = (i * 8, 0, 0)
    bm = bmesh.new()  # dark backing disc
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.95)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"))
    me = bpy.data.meshes.new("BWI_disc")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(navy)
    disc = bpy.data.objects.new("BWI_disc", me)
    sc.collection.objects.link(disc)
    disc.parent = root
    disc.location = (0, 0.2, 0)
    # y grows AWAY from the camera (camera sits at -Y)
    put(root, "RingTeeth", gold, 0.0, scale=2.0)
    put(root, "ArcWide", pale, -0.02, scale=1.75, roll=0.6)
    put(root, "ArcThin", gold, -0.04, scale=1.5, roll=math.pi + 0.4)
    if key == "Eye":
        put(root, "SymEye", gold, -0.1, scale=1.05)
        put(root, "RingSolid", pale, -0.22, scale=0.32)
        put(root, "Dia", navy, -0.34, scale=0.26, sz=1.0)
    elif key == "Arrows":
        put(root, "SymArrowUp", pale, -0.1, x=-0.55, scale=1.1)
        put(root, "SymArrowUp", pale, -0.1, x=0.55, z=0.14, scale=1.1)
    else:
        put(root, "SymSights", pale, -0.1, scale=1.05)
        put(root, "RingSolid", gold, -0.14, scale=0.7)
        put(root, "Dia", gold, -0.2, scale=0.5)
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
    cam_data.ortho_scale = 2.1 * 2 * 1.08
    key_l.location = c + Vector((-2.5, -3.0, 3.0))
    aim(key_l, c)
    rim.location = c + Vector((2.0, 2.5, 1.5))
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, fname + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", fname)
print("[BowReworkBuffIcons] done ->", OUT)
