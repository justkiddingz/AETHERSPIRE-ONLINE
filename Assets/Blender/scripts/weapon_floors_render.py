"""
Contact-sheet renders of the floor weapons (weapon_floors.py must have been run).
Run inside Blender with WFR_FLOORS = [1, 2, ...] and optional WFR_VIEW = "front" | "three" before exec.
Writes docs/asset_art/weapons_F<n>_<view>.png (one image per floor, 8 weapon columns).
"""
import os, math, bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "docs", "asset_art")
os.makedirs(OUT, exist_ok=True)
SC = bpy.data.scenes["WeaponFloors"]
bpy.context.window.scene = SC
view = globals().get("WFR_VIEW", "front")
floors = globals().get("WFR_FLOORS", [1])
ROW = 3.2

eng = SC.render
for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        eng.engine = e
        break
    except TypeError:
        pass
eng.resolution_x, eng.resolution_y = 2400, 700
eng.film_transparent = False

w = bpy.data.worlds.get("WF_World") or bpy.data.worlds.new("WF_World")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.30, 0.32, 0.36, 1)
bg.inputs[1].default_value = 1.0
SC.world = w

for nm in ("WF_Key", "WF_Fill", "WF_Rim"):
    o = bpy.data.objects.get(nm)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
for nm, rot, en, col in (("WF_Key", (math.radians(50), 0, math.radians(-35)), 4.0, (1, 0.97, 0.9)),
                         ("WF_Fill", (math.radians(70), 0, math.radians(50)), 1.6, (0.8, 0.88, 1.0)),
                         ("WF_Rim", (math.radians(110), 0, math.radians(160)), 2.4, (1, 1, 1))):
    ld = bpy.data.lights.new(nm, "SUN")
    ld.energy = en
    ld.color = col
    lo = bpy.data.objects.new(nm, ld)
    lo.rotation_euler = rot
    SC.collection.objects.link(lo)

cam = bpy.data.objects.get("WF_Cam")
if not cam:
    cam = bpy.data.objects.new("WF_Cam", bpy.data.cameras.new("WF_Cam"))
    SC.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.clip_end = 200
SC.camera = cam

for fl in floors:
    oy = -(fl - 1) * ROW
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = not o.name.startswith(f"F{fl}")
            o.hide_viewport = o.hide_render
    cx, cz = 4.7, 0.45  # 9 columns now (the spear at x 9.0)
    if view == "front":
        cam.location = (cx, oy - 12, cz)
        cam.rotation_euler = (math.radians(90), 0, 0)
    else:
        cam.location = Vector((cx + 9, oy - 9, cz + 3.0))  # side-on enough to see the bow's plane (YZ) and the guards' shape
        cam.rotation_euler = (Vector((cx, oy, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 12.6
    eng.filepath = os.path.join(OUT, f"weapons_F{fl}_{view}.png")
    bpy.ops.render.render(write_still=True)
    print("[WFR] wrote", eng.filepath)
