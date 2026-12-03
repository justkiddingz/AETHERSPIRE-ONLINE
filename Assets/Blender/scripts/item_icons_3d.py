"""
Aetherspire - ITEM ICONS per floor as stylized 3D renders of the REAL in-game models (user 2026-12-03:
"เริ่มทำไอคอนชั้น 1 ก่อน"; standard docs/ASSET_ART_DIRECTION.md + skill asset-art-direction).
  armour / jewellery = the in-game skin meshes (Assets/Blender/Skins/skins_F<floor>.glb, gear_skin_export.py)
      assembled at the R15 rest pose (outfit_gen REST), coloured from skins_meta.json, a dark inner-suit filler
      inside the hollow shells (= the plain black suit the game shows under gear)
  weapons = Assets/Blender/ClassWeapons/ClassWeapons.glb (+ the Stormcaller Bow)
Render: Cycles, transparent film, ortho 3/4 camera from front-left-above, key top-left / fill front-right / rim behind,
shadow catcher. Output Assets/Icons/Items/F<floor>/<icon>.png (256 px); tools/icons/item_icons_crop.py makes the
128 px game crops + the comparison sheet.
Run in Blender:  ONLY = ["F1S_Helmet", ...] (optional) then
  exec(open(r"<repo>/Assets/Blender/scripts/item_icons_3d.py", encoding="utf-8").read())
"""
import json
import os

import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
FLOOR = globals().get("FLOOR", 1)
ONLY = globals().get("ONLY")  # list of icon names to render (samples), None = all
OUT = os.path.join(REPO, "Assets", "Icons", "Items", f"F{FLOOR}")
os.makedirs(OUT, exist_ok=True)
RES = 256

REST = {  # outfit_gen.REST (roblox HumanoidRootPart space)
    "LowerTorso": (0, -0.72, 0), "UpperTorso": (0, 0.18, 0), "Head": (0, 1.486, 0),
    "RightUpperArm": (1.05, 0.332, 0), "RightLowerArm": (1.05, -0.202, 0), "RightHand": (1.05, -0.766, 0),
    "LeftUpperArm": (-1.05, 0.332, 0), "LeftLowerArm": (-1.05, -0.202, 0), "LeftHand": (-1.05, -0.766, 0),
    "RightUpperLeg": (0.35, -1.279, 0), "RightLowerLeg": (0.35, -1.981, 0), "RightFoot": (0.35, -2.565, 0),
    "LeftUpperLeg": (-0.35, -1.279, 0), "LeftLowerLeg": (-0.35, -1.981, 0), "LeftFoot": (-0.35, -2.565, 0),
}
SIZES = {"Head": (1.2, 1.2, 1.2), "UpperTorso": (1.4, 1.44, 0.85), "LowerTorso": (1.4, 0.36, 0.85),
         "RightUpperArm": (0.7, 1.052, 0.85), "RightLowerArm": (0.7, 0.947, 0.85), "RightHand": (0.7, 0.27, 0.85),
         "LeftUpperArm": (0.7, 1.052, 0.85), "LeftLowerArm": (0.7, 0.947, 0.85), "LeftHand": (0.7, 0.27, 0.85),
         "RightLowerLeg": (0.7, 1.074, 0.85), "RightFoot": (0.7, 0.27, 0.85),
         "LeftLowerLeg": (0.7, 1.074, 0.85), "LeftFoot": (0.7, 0.27, 0.85)}
# which body parts an icon shows (gloves: right hand only, boots: the pair)
SHOW = {"Helmet": None, "Armor": None, "Gloves": ("RightHand", "RightLowerArm"), "Boots": None,
        "Necklace": None, "Ring": None}
FILL = {"Helmet": ("Head",), "Armor": ("UpperTorso", "LowerTorso", "RightUpperArm", "LeftUpperArm"),
        "Gloves": ("RightHand",), "Boots": ("RightFoot", "LeftFoot", "RightLowerLeg", "LeftLowerLeg"),
        "Necklace": (), "Ring": ()}


def to_bl(v):  # roblox -> blender
    return Vector((-v[0], v[2], v[1]))


sc = bpy.data.scenes.get("ItemIcons_F%d" % FLOOR) or bpy.data.scenes.new("ItemIcons_F%d" % FLOOR)
bpy.context.window.scene = sc
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
COLL = sc.collection


# ---------------------------------------------------------------- materials (asset art direction section 3)
def mat(name, base, metal=0.0, rough=0.5, emit=0.0, sheen=0.0):
    m = bpy.data.materials.get("II_" + name) or bpy.data.materials.new("II_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k in ("Sheen Weight", "Sheen"):
        if k in b.inputs:
            b.inputs[k].default_value = sheen
            break
    if emit:
        b.inputs["Emission Color"].default_value = (*base, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def lin(c):  # sRGB 0-255 -> linear
    return tuple(((x / 255) / 12.92) if x / 255 <= 0.04045 else (((x / 255) + 0.055) / 1.055) ** 2.4 for x in c)


# per colour key: metal / roughness (normal gear never glows - g is a plain accent)
KEY_LOOK = {"m": (0.0, 0.55, 0.25), "c": (0.0, 0.7, 0.5), "d": (0.0, 0.62, 0.1), "t": (0.55, 0.38, 0.0),
            "g": (0.15, 0.32, 0.0), "k": (1.0, 0.27, 0.0)}
META = json.load(open(os.path.join(REPO, "Assets", "Blender", "Skins", "skins_meta.json"), encoding="utf-8"))["sets"]
# the body under the gear = a neutral grey mannequin (black read as part of the item at icon size)
SUIT = mat("suit", (0.09, 0.095, 0.11), rough=0.8)

# ---------------------------------------------------------------- armour / jewellery from the skin export
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, "Assets", "Blender", "Skins", f"skins_F{FLOOR}.glb"))
imported = [o for o in bpy.data.objects if o not in before]
for o in imported:
    for c in o.users_collection:
        c.objects.unlink(o)
    COLL.objects.link(o)
roots = {}  # icon name -> empty


def root(name):
    if name not in roots:
        e = bpy.data.objects.new(name, None)
        COLL.objects.link(e)
        roots[name] = e
    return roots[name]


for o in imported:
    if o.name.startswith("Anchor"):
        bpy.data.objects.remove(o, do_unlink=True)
        continue
    parts = o.name.split(".")[0].split("__")  # K, set, slot, bodypart, key
    if len(parts) != 5:
        continue
    _, st, slot, body, key = parts
    if slot == "Cape":  # the back cape is exported on its own (show / hide in game) but belongs to the armor icon
        slot = "Armor"
    show = SHOW.get(slot)
    if show and body not in show:
        bpy.data.objects.remove(o, do_unlink=True)
        continue
    o.location = to_bl(REST[body])
    col = META[st]["colors"][key if key in META[st]["colors"] else "m"]
    metal, rough, sheen = KEY_LOOK.get(key, (0, 0.5, 0))
    o.data.materials.clear()
    o.data.materials.append(mat(f"{st}_{key}", lin(col), metal, rough, sheen=sheen))
    for p in o.data.polygons:
        p.use_smooth = False
    o.parent = root(f"{st}_{slot}")

# RINGS = BRACELETS (user 2026-12-03: the ring became a wrist bracelet, "กำไลข้อมือ"): the icon shows the worn bracelet
# itself (gear_t1.ring_worn, same as the in-game piece but straight from the design, no export offsets), set colours
KIT_NS = {"GT1_SCENE": "II_kit_tmp", "GT1_NO_RUN": True}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "gear_t1.py"), encoding="utf-8").read(), KIT_NS)
bpy.context.window.scene = sc
for name in [n for n in roots if n.endswith("_Ring")]:
    rt = roots[name]
    st = name.split("_")[0]
    for ch in list(rt.children):
        bpy.data.objects.remove(ch, do_unlink=True)
    g = KIT_NS["ring_worn"](META[st]["stat"], Vector((0, 0, 0)))
    for i, (verts, faces, key) in enumerate(g.parts):
        me = bpy.data.meshes.new(f"{name}_{i}")
        me.from_pydata([to_bl(p) for p in verts], [], faces)
        me.update()
        ob = bpy.data.objects.new(f"{name}_{key}_{i}", me)
        COLL.objects.link(ob)
        col = META[st]["colors"].get(key, META[st]["colors"]["m"])
        metal, rough, sheen = KEY_LOOK.get(key, (0, 0.5, 0))
        ob.data.materials.append(mat(f"{st}_{key}", lin(col), metal, rough, sheen=sheen))
        ob.parent = rt
kit_sc = bpy.data.scenes.get("II_kit_tmp")
if kit_sc:
    bpy.data.scenes.remove(kit_sc)

# dark inner suit inside the hollow shells
for name, rt in list(roots.items()):
    slot = name.split("_")[1]
    for body in FILL.get(slot, ()):
        s = SIZES[body]
        bpy.ops.mesh.primitive_cube_add(size=1)
        cube = bpy.context.active_object
        for c in cube.users_collection:
            c.objects.unlink(cube)
        COLL.objects.link(cube)
        cube.scale = (s[0] * 0.97, s[2] * 0.97, s[1] * 0.97)
        cube.location = to_bl(REST[body])
        cube.data.materials.append(SUIT)
        cube.parent = rt
        cube.name = name + "_fill_" + body

# ---------------------------------------------------------------- weapons (floor 1 = the class weapons)
WEAPON_ICONS = {"W_Axe": "Greataxe_", "W_SwordShield": ("Sword_", "Shield_"), "W_Daggers": "DaggerR_",
                "W_Staff": "Staff_", "W_Grimoire": "GrimoireFront_"}
# user 2026-12-03: NO weapon icons yet - the class weapons are prototypes and will be redesigned. WEAPONS = True to try.
if globals().get("WEAPONS", False) and FLOOR == 1:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, "Assets", "Blender", "ClassWeapons", "ClassWeapons.glb"))
    wnew = [o for o in bpy.data.objects if o not in before]
    for o in wnew:
        for c in o.users_collection:
            c.objects.unlink(o)
        COLL.objects.link(o)
        nm = o.name.split(".")[0]
        for icon, pre in WEAPON_ICONS.items():
            pres = pre if isinstance(pre, tuple) else (pre,)
            if any(nm.startswith(p) for p in pres):
                o.parent = root(icon)
                break
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    # emissive weapon parts: keep them, but softer (normal gear rule: no strong glow)
    for m in bpy.data.materials:
        if m.name.startswith("CW_") and m.use_nodes:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b and b.inputs["Emission Strength"].default_value > 1.5:
                b.inputs["Emission Strength"].default_value = 1.2

# spread the roots apart (each is rendered alone)
for i, rt in enumerate(roots.values()):
    rt.location.x += i * 10

# ---------------------------------------------------------------- render setup (same as damage_icons_3d.py)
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
    sc.world = bpy.data.worlds.new("II_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.get("II_cam") or bpy.data.cameras.new("II_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("II_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key = light("II_key", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("II_rim", 240, (0.75, 0.85, 1.0), 1.5)
fill = light("II_fill", 60, (0.8, 0.85, 1.0), 3.0)
bpy.ops.mesh.primitive_plane_add(size=6)
catcher = bpy.context.active_object
for c in catcher.users_collection:
    c.objects.unlink(catcher)
COLL.objects.link(catcher)
catcher.name = "II_shadow"
catcher.is_shadow_catcher = True


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


# per-icon framing: weapons stand diagonally, rings are small
TILT = {"W_Axe": 0.75, "W_SwordShield": 0.0, "W_Daggers": 0.75, "W_Staff": 0.75, "W_Grimoire": 0.0}

names = [n for n in roots if (not ONLY or n in ONLY)]
for name in names:
    rt = roots[name]
    rt.rotation_euler = (0, TILT.get(name, 0.0), 0)
    if name.endswith("_Ring"):  # bracelet: tipped toward the camera and turned so the gem side faces it
        rt.rotation_euler = (0.35, 0, 1.07)
    for other in roots.values():
        hide = other is not rt
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = hide
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in rt.children_recursive if ob.type == "MESH" for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    size = max(hi - lo)
    cam.location = c + Vector((-0.55, -1.0, 0.42)).normalized() * (size * 4 + 4)
    cam.data.clip_end = size * 10 + 20
    aim(cam, c)
    cam_data.ortho_scale = size * 1.15
    key.location = c + Vector((-2.4, -2.0, 5.2)) * max(1, size / 2)
    aim(key, c)
    rim.location = c + Vector((2.6, 2.6, 1.2)) * max(1, size / 2)
    aim(rim, c)
    fill.location = c + Vector((2.5, -3.0, -0.5)) * max(1, size / 2)
    aim(fill, c)
    catcher.location = (c.x, c.y, lo.z - 0.01)
    catcher.scale = (max(1, size), max(1, size), 1)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name)
for rt in roots.values():
    for ob in [rt] + list(rt.children_recursive):
        ob.hide_render = False
print("[ItemIcons] roots:", sorted(roots))
