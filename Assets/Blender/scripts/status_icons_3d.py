"""HUD status icons (user 2026-12-04: "แคปภาพไปแสดงเป็น icon ซ้ายล่างจอ") rendered from the REAL status-mark models
(export_status_marks.py -> scene StatusExport). docs/ASSET_ART_DIRECTION.md: Cycles, 3/4 ortho camera, key top-left,
fill front-right, rim behind, shadow catcher, transparent, 256 px. Each icon = the big piece + its small twin above-right
(the in-game identity); Weaken = one shield; Regen MP = 3 bubbles. -> Assets/Icons/Status/<Key>.png
Run AFTER export_status_marks.py.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Status")
os.makedirs(OUT, exist_ok=True)
RES = 256

src = bpy.data.scenes["StatusExport"]
sc = bpy.data.scenes.get("StatusIcons") or bpy.data.scenes.new("StatusIcons")
for o in list(sc.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
COLL = sc.collection

groups = {}
for o in src.objects:
    key, cname = o.name.split("__")
    groups.setdefault(key, []).append((cname, o.data))


def material_for(cname):
    return bpy.data.materials.get("St_" + cname) or bpy.data.materials.get(cname)


def piece(root, key, scale, offset, tilt=0.0):
    for cname, me in groups[key]:
        ob = bpy.data.objects.new(f"I_{key}_{cname}_{scale}", me)
        m = material_for(cname)
        if m and len(me.materials) == 0:
            me.materials.append(m)          # the exported mesh (one per piece + colour) gets its colour back
        ob.scale = (scale, scale, scale)
        ob.location = offset
        ob.rotation_euler = (0, tilt, 0)
        ob.parent = root
        COLL.objects.link(ob)


roots = {}
for i, key in enumerate(sorted(groups)):
    root = bpy.data.objects.new(f"I_{key}", None)
    COLL.objects.link(root)
    root.location = (i * 8, 0, 0)
    if key == "Weaken":
        piece(root, key, 1.0, (0, 0, 0))
    elif key == "RegenMP":
        piece(root, key, 1.3, (0, 0, 0))
        piece(root, key, 0.8, (0.33, 0.05, 0.3))
        piece(root, key, 0.55, (-0.25, 0.08, 0.36))
    else:
        piece(root, key, 1.0, (0, 0, 0))
        piece(root, key, 0.55, (0.34, 0.06, 0.42), -0.25)
    roots[key] = root

# ---------------------------------------------------------------- render setup (same as damage_icons_3d.py)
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
    sc.world = bpy.data.worlds.new("SI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6
sc.frame_set(0)                     # blink keys: frame 0 = full emission

cam_data = bpy.data.cameras.new("SI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("SI_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key_l = light("SI_key", 60, (1.0, 0.96, 0.9), 2.0)
rim = light("SI_rim", 45, (0.75, 0.85, 1.0), 1.0)
fill = light("SI_fill", 12, (0.8, 0.85, 1.0), 2.0)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2)
me = bpy.data.meshes.new("SI_shadow")
bm.to_mesh(me)
catcher = bpy.data.objects.new("SI_shadow", me)
COLL.objects.link(catcher)
catcher.is_shadow_catcher = True


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


view_layer = sc.view_layers[0]
for name, rt in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not rt
    view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in rt.children_recursive if ob.type == "MESH" for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    size = max(hi - lo)
    cam.location = c + Vector((-0.45, -1.0, 0.38)).normalized() * 6
    aim(cam, c)
    cam_data.ortho_scale = size * 1.15
    key_l.location = c + Vector((-1.6, -1.4, 2.8))
    aim(key_l, c)
    rim.location = c + Vector((1.6, 1.8, 0.9))
    aim(rim, c)
    fill.location = c + Vector((1.8, -2.0, -0.3))
    aim(fill, c)
    catcher.location = (c.x, c.y, lo.z - 0.15)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name)
print("[StatusIcons] done ->", OUT)
