"""
Aetherspire - the new Shinobi Tanto daggers for all 7 floors (user 2026-12-09: "sculpt all 7 floors and show me first").
Same floor palettes and ornament ladder as weapon_floors.py (Dex line), new blade from ninja_dagger_lib.py.
Preview only: scene "DaggerNinjaFloors", render Assets/Blender/DaggerNinja/ninja_floors.png. Nothing goes in game.
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/dagger_ninja_floors.py", encoding="utf-8").read())
"""
import os, math, bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "DaggerNinja")

# palettes, ornaments and the ornament-adding Weapon class of the floor builder (without building anything)
src = open(os.path.join(SCRIPTS, "weapon_floors.py"), encoding="utf-8").read()
WF = {"__name__": "weapon_floors_lib"}
exec(src[:src.index("# ------------------------------------------------------------------ the Bow (module-level")], WF)
CW, CUR = WF["CW"], WF["CUR"]
NL = {"__name__": "ninja_dagger_lib"}
exec(open(os.path.join(SCRIPTS, "ninja_dagger_lib.py"), encoding="utf-8").read(), NL)
for k in ("DaggerR", "DaggerL"):  # the guard of the new blade sits higher
    WF["ANCHORS"][k] = dict(c=(0.0, 0.215), span=0.11, s=0.33, faces=(-0.022, 0.022))
ROLES = {"flat": "navy", "edge": "steel", "spine": "o_dark", "fit": "gold", "wrap": "iron", "cross": "leather", "venom": "ember"}

SC = bpy.data.scenes.get("DaggerNinjaFloors") or bpy.data.scenes.new("DaggerNinjaFloors")
bpy.context.window.scene = SC
for o in list(SC.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    if c.name.startswith("NF"):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)

GAP = 0.66
for f in range(1, 8):
    set_name, pal = WF["SETS7"][f]["DEX"]
    CUR["pal"], CUR["L"], CUR["prefix"] = WF["weapon_palette"](pal), f, "NF%d_" % f
    x = (f - 4) * GAP
    for kind, sgn, dx in (("DaggerR", 1, -0.15), ("DaggerL", -1, 0.15)):
        NL["ninja_geometry"](CW["Weapon"](kind, 0.0), -sgn, ROLES, CW["octa"])
        coll = bpy.data.collections["NF%d_%s" % (f, kind)]
        root = bpy.data.objects.new("NF%d_%s_root" % (f, kind), None)
        SC.collection.objects.link(root)
        root.location = (x + dx, 0, 0)
        root.rotation_euler = (0, 0, math.radians(18 * sgn))
        for o in coll.objects:
            for old in list(o.users_collection):
                old.objects.unlink(o)
            SC.collection.objects.link(o)
            o.parent = root


def text(body, loc, size, col):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.align_x, cu.size = body, "CENTER", size
    o = bpy.data.objects.new("t", cu)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)
    m = bpy.data.materials.new("NFtxt")
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (0, 0, 0, 1)
    n.inputs["Emission Color"].default_value = (*col, 1)
    n.inputs["Emission Strength"].default_value = 1.0
    cu.materials.append(m)


for f in range(1, 8):
    x = (f - 4) * GAP
    text("FLOOR %d" % f, (x, 0, -0.42), 0.075, (0.9, 0.9, 0.9))
    text(WF["SETS7"][f]["DEX"][0], (x, 0, -0.50), 0.058, (0.55, 0.62, 0.68))

cam = bpy.data.objects.new("nfCam", bpy.data.cameras.new("nfCam"))
SC.collection.objects.link(cam)
cam.data.type, cam.data.ortho_scale = "ORTHO", 4.75
cam.location, cam.rotation_euler = (0, -5, 0.14), (math.radians(90), 0, 0)
SC.camera = cam
for name, energy, rot in (("key", 3.2, (50, 0, -35)), ("rim", 2.5, (60, 0, 140)), ("fill", 1.0, (80, 0, 40))):
    l = bpy.data.objects.new("nf" + name, bpy.data.lights.new("nf" + name, "SUN"))
    l.data.energy = energy
    l.rotation_euler = tuple(math.radians(a) for a in rot)
    SC.collection.objects.link(l)
wd = bpy.data.worlds.get("NFworld") or bpy.data.worlds.new("NFworld")
wd.use_nodes = True
bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.075, 0.09, 0.11, 1)
bg.inputs["Strength"].default_value = 1.0
SC.world = wd
SC.view_settings.view_transform = "Standard"
SC.render.resolution_x, SC.render.resolution_y = 2200, 900
SC.render.filepath = os.path.join(OUT, "ninja_floors.png")
bpy.ops.render.render(write_still=True)
for a in bpy.context.window.screen.areas:
    if a.type == "VIEW_3D":
        a.spaces.active.region_3d.view_perspective = "CAMERA"
        a.spaces.active.region_3d.view_camera_zoom = 30
        a.spaces.active.shading.type = "MATERIAL"
print("[NF] done")
