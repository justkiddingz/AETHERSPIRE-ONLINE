"""HUD buff icons for the BOW buffs, rendered from the REAL overhead buff emblems (user 2026-12-04: "icon buff ของธนู
เอาที่เป็นบนหัวมาทำเป็น icon เลย"). Centre shape = hawk_emblem.py / rapid_emblem.py, frame = the buff-emblem standard
(feedback-buff-emblem-height: outer full ring SKY r1.75 + half rings WHITE r1.52 / BLUE r1.32 turning opposite ways).
docs/ASSET_ART_DIRECTION.md: Cycles, ortho, slight 3/4 (flat emblem, so mostly frontal), key top-left, rim behind,
transparent, 256 px. -> Assets/Icons/Buffs/Bow/<Key>.png  (crop: tools/icons/buff_icons_crop.py)
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.environ.get("AETHERSPIRE_ICON_OUT") or os.path.join(REPO, "Assets", "Icons", "Buffs", "Bow")
os.makedirs(OUT, exist_ok=True)
RES = 256
SKY = (0.43, 0.67, 1.0)
WHITE = (0.92, 0.96, 1.0)
BLUE = (0.11, 0.24, 0.69)

sc = bpy.data.scenes.get("BuffIcons") or bpy.data.scenes.new("BuffIcons")
for o in list(sc.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(sc.collection.children):
    sc.collection.children.unlink(c)
win = bpy.context.window
prev = win.scene
win.scene = sc                      # the emblem builders link into the window's scene


def mat(name, rgb, emit):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = 0.35
    return m


def ring(name, r, w, depth, a0, a1, m, parent):
    """flat ring arc in the X/Z plane (normal Y), a0..a1 in radians, w = band width, depth = thickness."""
    bm = bmesh.new()
    segs = max(8, int(64 * (a1 - a0) / (2 * math.pi)))
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    n = segs if full else segs + 1
    rows = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / segs
        c, s = math.cos(a), math.sin(a)
        rows.append([bm.verts.new((c * rr, y, s * rr)) for rr, y in
                     ((r - w / 2, -depth / 2), (r + w / 2, -depth / 2), (r + w / 2, depth / 2), (r - w / 2, depth / 2))])
    for i in range(n if full else n - 1):
        A, B = rows[i], rows[(i + 1) % n]
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    if not full:
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(m)
    sc.collection.objects.link(ob)
    ob.parent = parent
    return ob


def haze_mat():
    """deep-blue misty glow (the emblem's haze): emission fading out radially to transparent."""
    m = bpy.data.materials.get("BI_Haze") or bpy.data.materials.new("BI_Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5)       # disc radius 2 -> gradient 0..1 at the rim
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.12, 0.3, 0.95, 1)
    em.inputs["Strength"].default_value = 1.6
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
    # 0 at the centre -> mostly glow; the ramp makes it fade to transparent toward the rim
    ramp.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass
    return m


def haze(parent):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=2.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "X"))
    me = bpy.data.meshes.new("BI_haze")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("BI_haze", me)
    me.materials.append(haze_mat())
    sc.collection.objects.link(ob)
    ob.parent = parent
    ob.location = (0, 0.25, 0)        # behind the emblem (the front faces -Y)
    return ob


def frame(parent, spin=None):
    """the ONE bow buff frame (user 2026-12-05: every bow buff / defence icon has the SAME frame, only the centre differs):
    outer full ring SKY r1.75, white half ring r1.52 (25..205 deg), blue half ring r1.32 (-55..125 deg) - same angles as bow_defense_icons_3d."""
    haze(parent)
    ring("Rg_outer", 1.75, 0.09, 0.08, 0, 2 * math.pi, mat("BI_Sky", SKY, 3.0), parent)
    ring("Rg_white", 1.52, 0.07, 0.08, math.radians(25), math.radians(205), mat("BI_White", WHITE, 4.0), parent)
    ring("Rg_blue", 1.32, 0.08, 0.08, math.radians(-55), math.radians(125), mat("BI_Blue", BLUE, 2.5), parent)


roots = {}
for key, script, root_name in (("HawkEye", "hawk_emblem.py", "HawkEmblemRoot"), ("RapidNock", "rapid_emblem.py", "RapidEmblemRoot"),
                                ("SnipersFocus", "sniper_emblem.py", "SniperEmblemRoot")):
    exec(open(os.path.join(SCRIPTS, script), encoding="utf-8").read(), {"__name__": "__main__"})
    root = bpy.data.objects.get(root_name) or next(o for o in sc.objects if o.type == "EMPTY" and o.name.endswith("Root"))
    root.animation_data_clear()
    for ch in list(root.children):            # sniper_emblem.py builds its own preview rings -> the icon uses frame() below
        if "_Ring" in ch.name:
            bpy.data.objects.remove(ch, do_unlink=True)
    root.scale = (1, 1, 1)
    root.location = (len(roots) * 8, 0, 0)
    roots[key] = root
    frame(root)
win.scene = prev

# ---------------------------------------------------------------- render setup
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
    sc.world = bpy.data.worlds.new("BI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("BI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("BI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key_l = light("BI_key", 80, (1.0, 0.96, 0.9), 3.0)
rim = light("BI_rim", 60, (0.75, 0.85, 1.0), 1.5)


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


vl = sc.view_layers[0]
for name, rt in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not rt
    vl.update()
    c = rt.matrix_world.translation.copy()
    # mostly frontal (the emblem faces -Y), a little from the left and above so the plate thickness shows
    cam.location = c + Vector((-0.22, -1.0, 0.16)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = 1.75 * 2 * 1.08
    key_l.location = c + Vector((-2.5, -3.0, 3.0))
    aim(key_l, c)
    rim.location = c + Vector((2.0, 2.5, 1.5))
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name)
print("[BowBuffIcons] done ->", OUT)
