"""
Aetherspire - MONSTER icons as STYLIZED 3D RENDERS of the REAL in-game models (user 2026-12-03: for the monster index page
and the AUTO hunt target filter). Same camera / light / shadow setup as damage_icons_3d.py + mat_icons_3d.py
(docs/ASSET_ART_DIRECTION.md): 3/4 ortho camera from the front-left and a little above, key light top-left, cool rim,
contact shadow, transparent background.
Needs scene "F1Rework" (run f1_rework_concepts.py first).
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

# icon file -> monster root in scene "F1Rework" (f1_rework_concepts.py, 2026-12-09 set; the colours are the first variant).
MONSTERS = {
    "mon_hornhare": "Hornhare",
    "mon_puffslime": "SlimeA_Wing",
    "mon_sproutling": "Sproutling",
    "mon_bear": "ThornbackBear",
    "mon_capshroom": "Capshroom",
    "mon_rotboar": "Rotboar",
    "mon_mossguard": "Mossguard",
    "mon_thornwolf": "Thornwolf",
    # Floor 2: scene "F2Rework" (f2_rework_concepts.py)
    "mon_bogtoad": "Bogtoad",
    "mon_mireleech": "MireLeech",
    "mon_mistwisp": "Mistwisp",
    "mon_swamplurker": "SwampLurker",
    "mon_bloatcap": "Bloatcap",
    "mon_marshstalker": "MarshStalker",
    "mon_boggolem": "BogGolem",
    "mon_voltgilleel": "VoltgillEel",
}
F2 = {"mon_bogtoad", "mon_mireleech", "mon_mistwisp", "mon_swamplurker", "mon_bloatcap", "mon_marshstalker",
      "mon_boggolem", "mon_voltgilleel"}
# floating dust / glow bits the game export drops as well
DROP_PARTS = {"Puddle", "Drops", "Motes", "Swirl", "Breath", "Orbs", "Ground"}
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


# dark bodies need more light to read on the navy UI (stops)
EXPOSURE = {"mon_thornwolf": 1.5, "mon_mossguard": 0.8, "mon_rotboar": 0.6, "mon_bear": 0.4, "mon_voltgilleel": 0.8,
            "mon_mireleech": 0.5, "mon_boggolem": 0.5, "mon_swamplurker": 0.4}
for name, rname in MONSTERS.items():
    root = bpy.data.scenes["F2Rework" if name in F2 else "F1Rework"].objects[rname]
    holder = bpy.data.collections.new("MO_" + rname)
    COLL.children.link(holder)
    objs = []
    for o in root.children:
        if o.type != "MESH" or o.get("part") in DROP_PARTS:
            continue
        d = o.copy()                       # same mesh, placed round the world origin (the root only offsets the line-up)
        d.parent = None
        d.matrix_world = o.matrix_basis.copy()
        d.hide_render = False
        holder.objects.link(d)
        objs.append(d)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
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
    sc.view_settings.exposure = EXPOSURE.get(name, 0.0)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name, "size", tuple(round(v, 2) for v in (hi - lo)))
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(holder)
print("[MonIcons3D] done ->", OUT)
