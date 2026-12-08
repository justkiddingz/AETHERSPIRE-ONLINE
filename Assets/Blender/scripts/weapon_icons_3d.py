"""
Aetherspire - WEAPON ICONS per floor (user 2026-12-03: "make icons from the floor weapons and put them in the game").
Renders the 42 floor weapons built by weapon_floors.py (scene "WeaponFloors") as Stylized 3D Game Asset Illustrations
(docs/ASSET_ART_DIRECTION.md: Cycles, transparent film, ortho 3/4 camera from front-left-above, key top-left, fill front-right, rim behind,
shadow catcher). Same render set-up as item_icons_3d.py.
Icons per floor: Axe (Greatsword), SwordShield (sword + shield), Daggers (pair), Staff, Bow, Grimoire (open book), Spear.
Output: Assets/Icons/Items/Weapons/F<floor>_<WeaponKey>.png (256 px);  tools/icons/weapon_icons_crop.py makes the 128 px game crops + compare sheet.
Run in Blender (weapon_floors.py must have been run first):
  WI_FLOORS = [1,2,...]  WI_ONLY = ["Bow"] (optional)   then exec(open(r"<repo>/Assets/Blender/scripts/weapon_icons_3d.py", encoding="utf-8").read())
"""
import os, math, bpy
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "Weapons")
os.makedirs(OUT, exist_ok=True)
RES = 256
floors = globals().get("WI_FLOORS", [1, 2, 3, 4, 5, 6, 7])
only = globals().get("WI_ONLY")

sc = bpy.data.scenes["WeaponFloors"]
bpy.context.window.scene = sc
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
for nm in ("WF_Key", "WF_Fill", "WF_Rim", "WF_Cam"):  # the contact-sheet rig is not used here
    o = bpy.data.objects.get(nm)
    if o:
        o.hide_render = True
w = bpy.data.worlds.get("WI_World") or bpy.data.worlds.new("WI_World")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6
sc.world = w

for nm in ("WI_cam", "WI_key", "WI_rim", "WI_fill", "WI_shadow"):
    o = bpy.data.objects.get(nm)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
cam_data = bpy.data.cameras.new("WI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("WI_cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    return ob


key = light("WI_key", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("WI_rim", 240, (0.75, 0.85, 1.0), 1.5)
fill = light("WI_fill", 60, (0.8, 0.85, 1.0), 3.0)
bpy.ops.mesh.primitive_plane_add(size=6)
catcher = bpy.context.active_object
for c in catcher.users_collection:
    c.objects.unlink(catcher)
sc.collection.objects.link(catcher)
catcher.name = "WI_shadow"
catcher.is_shadow_catcher = True


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


def objs(prefix):
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(prefix)]


def centre(obs):
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


VIEW = Vector((-0.55, -1.0, 0.42)).normalized()  # camera direction (same as the camera placement below)


def pose(obs, euler, about=None, shift=(0, 0, 0)):
    """rotate (and shift) a group of objects about a point (default its own centre); returns nothing, caller restores"""
    lo, hi = centre(obs)
    c = about if about is not None else (lo + hi) / 2
    if len(euler) == 2:  # ("view", angle): roll about the camera view axis = tilt inside the picture
        if euler[0] == "wide":
            rot = Matrix.Diagonal((euler[1], 1.4, 1.0, 1.0))
        else:
            rot = Matrix.Scale(euler[1], 4) if euler[0] == "scale" else Matrix.Rotation(euler[1], 4, VIEW)
    else:
        rot = Matrix.Rotation(euler[2], 4, "Z") @ Matrix.Rotation(euler[1], 4, "Y") @ Matrix.Rotation(euler[0], 4, "X")
    R = Matrix.Translation(c) @ rot @ Matrix.Translation(-c)
    for o in obs:
        o.matrix_world = Matrix.Translation(shift) @ R @ o.matrix_world


# icon compositions per weapon key: list of groups (name suffix, euler, shift relative); first group sets the frame
def compose(fl, key):
    S, D, I = f"F{fl}S_", f"F{fl}D_", f"F{fl}I_"
    if key == "Axe":
        g = objs(S + "Greatsword_")
        return [(g, (0, 0.75, 0), None, (0, 0, 0))]
    if key == "SwordShield":
        sw, sh = objs(S + "Sword_"), objs(S + "Shield_")
        lo, hi = centre(sh)
        slo, shi = centre(sw)
        # sword behind the shield, rolled so the blade leans one way; the shield faces the camera and leans the other way -> a clear X
        move = Vector(((lo.x + hi.x) / 2 - (slo.x + shi.x) / 2, 0.35, (lo.z + hi.z) / 2 - (slo.z + shi.z) / 2 + 0.12))
        return [(sw, ("scale", 1.45), None, (0, 0, 0)), (sw, ("view", 0.80), None, tuple(move)), (sh, ("view", -0.28), None, (-0.03, -0.1, -0.12))]
    if key == "Daggers":
        r, l = objs(D + "DaggerR_"), objs(D + "DaggerL_")
        # the tanto is slim: widen it for the icon only so it still reads in a bag slot
        return [(r, ("wide", 2.1), None, (0, 0, 0)), (l, ("wide", 2.1), None, (0, 0, 0)),
                (r, (0, 0.72, 0), None, (0.09, 0, 0)), (l, (0, -0.72, 0), None, (-0.09, 0.05, 0))]
    if key == "Staff":
        return [(objs(I + "Staff_"), (0, 0.75, 0), None, (0, 0, 0))]
    if key == "Spear":
        return [(objs(D + "Spear_"), (0, 0.75, 0.0), None, (0, 0, 0))]
    if key == "Bow":
        b = objs(D + "Bow_")
        return [(b, (0.0, 0.0, 1.07), None, (0, 0, 0)), (b, ("view", 0.62), None, (0, 0, 0))]
    if key == "Grimoire":
        return [(objs(I + "GrimoireBack_") + objs(I + "GrimoireFront_"), (0.0, 0.18, 0.45), None, (0, 0, 0))]


KEYS = ["Axe", "SwordShield", "Daggers", "Staff", "Bow", "Grimoire", "Spear"]
for fl in floors:
    for wk in KEYS:
        if only and wk not in only:
            continue
        groups = compose(fl, wk)
        allobs = list(dict.fromkeys(o for g, *_ in groups for o in g))
        orig = {o: o.matrix_world.copy() for o in allobs}
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.hide_render = o not in orig
        for g, eul, about, shift in groups:
            pose(g, eul, about, shift)
            bpy.context.view_layer.update()
        bpy.context.view_layer.update()
        lo, hi = centre(allobs)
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
        sc.render.filepath = os.path.join(OUT, f"F{fl}_{wk}.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        for o, m in orig.items():
            o.matrix_world = m
        print("rendered", fl, wk)
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_render = False
