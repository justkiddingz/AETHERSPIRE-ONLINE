# Runs INSIDE Blender. Renders check images of the objects named <NAME> / <NAME>_* (or SHOW) in part colours.
#   NAME = "Bear"   OUT = r"...\renders"   TAG = "parts"   WIRE = True (draw the edges, to judge topology)
#   SHOW = None (auto) or a list of object names.   Views: 3/4, side, front, back + head and feet close-ups.
import bpy, math, mathutils, os
g = globals(); NAME = g["NAME"]; OUT = g["OUT"]; TAG = g.get("TAG", "check"); WIRE = g.get("WIRE", False)
os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene
SHOW = g.get("SHOW") or [o.name for o in sc.objects if o.type == "MESH" and (o.name == NAME or o.name.startswith(NAME + "_"))
                         and not o.hide_get()]
for o in [o for o in bpy.data.objects if o.name.startswith("WIRE__")]: bpy.data.objects.remove(o, do_unlink=True)
show = list(SHOW)
if WIRE:
    wm = bpy.data.materials.get("WIRE__mat") or bpy.data.materials.new("WIRE__mat"); wm.diffuse_color = (0.02, 0.02, 0.03, 1)
    for n in SHOW:
        s = bpy.data.objects[n]; w = s.copy(); w.data = s.data.copy(); w.name = "WIRE__" + n
        s.users_collection[0].objects.link(w); w.data.materials.clear(); w.data.materials.append(wm)
        md = w.modifiers.new("w", "WIREFRAME"); md.use_even_offset = True; show.append(w.name)
hidden = {o.name: o.hide_render for o in sc.objects}
for o in sc.objects: o.hide_render = o.name not in show
obs = [bpy.data.objects[n] for n in SHOW]
pts = [o.matrix_world @ mathutils.Vector(c) for o in obs for c in o.bound_box]
mn = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
size = max(mx - mn); ctr = (mn + mx) / 2
for o in sc.objects:
    if o.name.startswith("WIRE__"): o.modifiers["w"].thickness = size * 0.0025
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = False; sh.show_shadows = False
sc.render.resolution_x = 900; sc.render.resolution_y = 700
cam = bpy.data.objects.get("CheckCam") or bpy.data.objects.new("CheckCam", bpy.data.cameras.new("CheckCam"))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
old_cam = sc.camera; sc.camera = cam; cam.data.type = "PERSP"; cam.data.lens = 50
head = mathutils.Vector((ctr.x, mn.y + 0.18 * (mx.y - mn.y), mn.z + 0.72 * (mx.z - mn.z)))
feet = mathutils.Vector((ctr.x, mn.y + 0.3 * (mx.y - mn.y), mn.z + 0.1 * (mx.z - mn.z)))
views = {"34": (-50, 12, ctr, 2.1), "side": (-90, 5, ctr, 2.1), "front": (0, 5, ctr, 2.1), "back": (180, 15, ctr, 2.1),
         "head": (-30, 5, head, 0.95), "feet": (-20, 18, feet, 1.3)}
files = []
for v, (az, el, cc, rr) in views.items():
    a = math.radians(az - 90); e = math.radians(el)
    cam.location = cc + mathutils.Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * rr * size
    cam.rotation_euler = (cc - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, f"{TAG}_{v}.png"); bpy.ops.render.render(write_still=True); files.append(sc.render.filepath)
for o in [o for o in bpy.data.objects if o.name.startswith("WIRE__")]: bpy.data.objects.remove(o, do_unlink=True)
for o in sc.objects: o.hide_render = hidden.get(o.name, o.hide_render)
sc.camera = old_cam
print("rendered", files)
