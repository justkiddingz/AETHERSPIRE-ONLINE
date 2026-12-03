"""
Aetherspire - MONSTER icons as STYLIZED 3D RENDERS of the REAL in-game models (user 2026-12-03: for the monster index page
and the AUTO hunt target filter). Same camera / light / shadow setup as damage_icons_3d.py + mat_icons_3d.py
(docs/ASSET_ART_DIRECTION.md): 3/4 ortho camera from the front-left and a little above, key light top-left, cool rim,
contact shadow, transparent background.
Needs the 8 monster build scripts to have been run first (each builds its collections, default colour used here):
  Hornhare_Brown, Slime_Blue (= Puff Slime), Sproutling_Spring, ThornbackBear_Brown, Capshroom_Crimson,
  Rotboar_v3_Umber, Mossguard_Granite, Thornwolf_v3_Grey   (the Config.Monsters first colour of each)
Scene "MonIcons3D"; renders -> Assets/Icons/Monsters/<name>.png (256 px). Crop: python tools/icons/mon_icons_crop.py
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/mon_icons_3d.py", encoding="utf-8").read())
Globals before exec: ONLY = ["mon_bear", ...] renders just those.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Monsters")
os.makedirs(OUT, exist_ok=True)
RES = 256
ONLY = globals().get("ONLY")

# icon file -> (collection of the default colour, frame to show). Frame 1 = Idle pose.
MONSTERS = {
    "mon_hornhare": "Hornhare_Brown",
    "mon_puffslime": "Slime_Blue",
    "mon_sproutling": "Sproutling_Spring",
    "mon_bear": "ThornbackBear_Brown",
    "mon_capshroom": "Capshroom_Crimson",
    "mon_rotboar": "Rotboar_v3_Umber",
    "mon_mossguard": "Mossguard_Granite",
    "mon_thornwolf": "Thornwolf_v3_Grey",
}
if ONLY:
    MONSTERS = {k: v for k, v in MONSTERS.items() if k in ONLY}

sc = bpy.data.scenes.get("MonIcons3D") or bpy.data.scenes.new("MonIcons3D")
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for c in list(sc.collection.children):
    sc.collection.children.unlink(c)
bpy.context.window.scene = sc
COLL = sc.collection
sc.frame_set(1)


def mat(name, base, rough=0.5):
    m = bpy.data.materials.get("MO_" + name) or bpy.data.materials.new("MO_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    return m


try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 96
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
    sc.world = bpy.data.worlds.new("MO_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("MO_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("MO_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, kind, energy, color, size=1.0):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key = light("MO_key", "AREA", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("MO_rim", "AREA", 220, (0.75, 0.85, 1.0), 1.5)
fill = light("MO_fill", "AREA", 50, (0.8, 0.85, 1.0), 3.0)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3)
me = bpy.data.meshes.new("MO_shadow")
bm.to_mesh(me)
bm.free()
me.materials.append(mat("catch", (1, 1, 1)))
catcher = bpy.data.objects.new("MO_shadow", me)
COLL.objects.link(catcher)
catcher.is_shadow_catcher = True


def aim(ob, target):
    d = (target - ob.location).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


for name, cname in MONSTERS.items():
    coll = bpy.data.collections[cname]
    COLL.children.link(coll)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    objs = [o for o in coll.all_objects if o.type == "MESH" and not o.hide_render]
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box if max(o.scale) > 0.01 or o.parent]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    size = max(hi - lo)
    cam.location = c + Vector((-0.55, -1.0, 0.42)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = size * 1.1
    key.location = c + Vector((-2.4, -2.0, 5.2))
    aim(key, c)
    rim.location = c + Vector((2.6, 2.6, 1.2))
    aim(rim, c)
    fill.location = c + Vector((2.5, -3.0, -0.5))
    aim(fill, c)
    catcher.location = (c.x, c.y, lo.z - 0.01)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name, "size", tuple(round(v, 2) for v in (hi - lo)))
    COLL.children.unlink(coll)
print("[MonIcons3D] done ->", OUT)
