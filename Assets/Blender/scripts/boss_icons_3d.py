"""
Aetherspire - BOSS icons (face in front of the big boss HP bar, user 2026-12-11). Same look as mon_icons_3d.py
(docs/ASSET_ART_DIRECTION.md): 3/4 ortho camera from the front-left and a little above, key light top-left, cool rim,
contact shadow, transparent background. The camera is framed on the head + front half so the face reads at ~40 px.
Needs scene "Boss1BeetleFinal" (run boss1_beetle_final.py first; frame 1 = idle, wings folded).
Scene "BossIcons3D"; renders -> Assets/Icons/Monsters/boss_<name>.png (256 px). Crop: python tools/icons/mon_icons_crop.py
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss_icons_3d.py", encoding="utf-8").read(), {})
"""
import os

import bmesh
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Monsters")
os.makedirs(OUT, exist_ok=True)
RES = 256

# icon file -> (source scene, root object, framing: share of the body length from the front that must fit, exposure)
BOSSES = {
    "mon_boss_ancientmossback": ("Boss1BeetleFinal", "D2_Root", 4.4, -0.2),
    "mon_boss_mistwingqueen": ("Boss2QueenFinal", "Q2_Root", 3.6, -0.2),       # 2026-12-11: icons for floors 2-4 too
    "mon_boss_eclipsesphinx": ("Boss3SphinxFinal", "X3_Root", 3.2, -0.1),
    "mon_boss_moonqueenidol": ("Boss4MoonQueenFinal", "Q4_Root", 2.9, -0.35),
}
# icon file -> head object to frame (with FACE the 3rd value = ortho scale in metres)
FACE = {"mon_boss_ancientmossback": "D2_Head", "mon_boss_mistwingqueen": "Q2_Head", "mon_boss_eclipsesphinx": "X3_Head",
        "mon_boss_moonqueenidol": "Q4_Mask"}
# icon file -> (offset from the head origin to the frame centre, camera direction); the beetle keeps its low near-front view
FACE_VIEW = {
    "mon_boss_ancientmossback": (Vector((0, -0.55, 0.3)), Vector((-0.28, -1.0, 0.12))),
    "mon_boss_mistwingqueen": (Vector((0, -0.7, 0.35)), Vector((-0.4, -1.0, 0.05))),
    "mon_boss_eclipsesphinx": (Vector((0, -0.6, 0.65)), Vector((-0.4, -1.0, 0.12))),   # jackal mask + ears, disc behind
    "mon_boss_moonqueenidol": (Vector((0, -0.4, 0.7)), Vector((-0.45, -1.0, 0.15))),
}

sc = bpy.data.scenes.get("BossIcons3D") or bpy.data.scenes.new("BossIcons3D")
for ob in list(sc.objects):
    sc.collection.objects.unlink(ob) if ob.name in sc.collection.objects else None
for c in list(sc.collection.children):
    sc.collection.children.unlink(c)
for ob in [o for o in bpy.data.objects if o.name.startswith("BI_")]:
    bpy.data.objects.remove(ob, do_unlink=True)
COLL = sc.collection


def mat(name, base, rough=0.5):
    m = bpy.data.materials.get("BI_" + name) or bpy.data.materials.new("BI_" + name)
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
sc.world = bpy.data.worlds.get("BI_World") or bpy.data.worlds.new("BI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("BI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("BI_cam", cam_data)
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


def aim(ob, target):
    d = (target - ob.location).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


key = light("BI_key", "AREA", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("BI_rim", "AREA", 220, (0.75, 0.85, 1.0), 1.5)
fill = light("BI_fill", "AREA", 50, (0.8, 0.85, 1.0), 3.0)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=20)
me = bpy.data.meshes.new("BI_shadow")
bm.to_mesh(me)
bm.free()
me.materials.append(mat("catch", (1, 1, 1)))
catcher = bpy.data.objects.new("BI_shadow", me)
COLL.objects.link(catcher)
catcher.is_shadow_catcher = True


def hierarchy(o):
    yield o
    for c in o.children:
        yield from hierarchy(c)


ONLY = globals().get("BI_ONLY")
for name, (scene_name, root_name, front_share, expo) in BOSSES.items():
    if ONLY and name not in ONLY:
        continue
    src = bpy.data.scenes[scene_name]
    src.frame_set(1)
    sc.frame_set(1)
    root = src.objects[root_name]
    holder = bpy.data.collections.new("BI_" + root_name)
    COLL.children.link(holder)
    objs = list(hierarchy(root))
    for o in objs:                      # link the same objects (keeps the rig + idle pose of frame 1)
        holder.objects.link(o)
    bpy.context.view_layer.update()
    meshes = [o for o in objs if o.type == "MESH" and not o.hide_render]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    # frame the FACE: the head object (antlers included) + a little of the shoulders; the model faces -Y
    head = src.objects.get(FACE.get(name, ""))
    view_dir = Vector((-0.55, -1.0, 0.42))
    if head:
        # the beetle carries its head low between the antlers: a near-front, low camera on the head origin shows eyes + antlers
        off, view_dir = FACE_VIEW[name]
        c = head.matrix_world.translation + off
        size = front_share
    else:
        y1 = lo.y + (hi.y - lo.y) * front_share
        c = Vector(((lo.x + hi.x) / 2, (lo.y + y1) / 2, lo.z + (hi.z - lo.z) * 0.55))
        size = max(hi.x - lo.x, y1 - lo.y, hi.z - lo.z)
    dist = max(hi - lo) * 3
    cam.location = c + view_dir.normalized() * dist
    cam_data.clip_end = dist * 4
    aim(cam, c)
    cam_data.ortho_scale = size * 1.0
    k = size / 2.5                       # lights scaled to the boss size (mon_icons_3d values are for ~2.5 m monsters)
    key.location = c + Vector((-2.4, -2.0, 5.2)) * k
    rim.location = c + Vector((2.6, 2.6, 1.2)) * k
    fill.location = c + Vector((2.5, -3.0, -0.5)) * k
    for L, base in ((key, 330), (rim, 220), (fill, 50)):
        aim(L, c)
        L.data.energy = base * k * k
        L.data.size = (3.5 if L is key else 1.5 if L is rim else 3.0) * k
    catcher.location = (c.x, c.y, lo.z - 0.01)
    catcher.hide_render = head is not None   # face close-up: the legs leave the frame, a floor shadow only greys the icon
    sc.view_settings.exposure = expo
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name, "size", tuple(round(v, 2) for v in (hi - lo)))
    for o in objs:
        holder.objects.unlink(o)
    bpy.data.collections.remove(holder)
print("[BossIcons3D] done ->", OUT)
