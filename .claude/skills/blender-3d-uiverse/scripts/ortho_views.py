# Runs INSIDE Blender. Orthographic close-up renders + a JSON of how pixels map to Blender coordinates,
# so grid_overlay.py can draw a labelled coordinate grid. Use it to read the boxes for PARTS (eyes, teeth, nose...).
#   NAME = "Bear"   OUT = r"...\renders"   CENTER = (0, -2.6, 4.0)   SIZE = 3.2 (width of the view in studs)
#   VIEWS = ["front", "side", "top", "bottom"]  (front looks along +Y at the -Y face; side looks from +X)
import bpy, math, json, os
g = globals(); NAME = g["NAME"]; OUT = g["OUT"]; CX, CY, CZ = g.get("CENTER", (0, 0, 3)); SIZE = g.get("SIZE", 4.0)
VIEWS = g.get("VIEWS", ["front", "side"]); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; ob = bpy.data.objects[NAME]
hidden = {o.name: o.hide_render for o in sc.objects}
for o in sc.objects: o.hide_render = o is not ob
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (0.8, 0.75, 0.7); sh.show_cavity = True
sc.render.resolution_x = sc.render.resolution_y = 1000
cam = bpy.data.objects.get("OrthoCam") or bpy.data.objects.new("OrthoCam", bpy.data.cameras.new("OrthoCam"))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
old_cam = sc.camera; sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = SIZE
# per view: location, rotation, (horizontal axis, its centre), (vertical axis, its centre, +1 = up)
spec = {"front":  ((CX, CY - 50, CZ), (math.pi / 2, 0, 0), ("x", CX), ("z", CZ, 1)),
        "side":   ((CX + 50, CY, CZ), (math.pi / 2, 0, math.pi / 2), ("y", CY), ("z", CZ, 1)),
        "top":    ((CX, CY, CZ + 50), (0, 0, 0), ("x", CX), ("y", CY, 1)),
        "bottom": ((CX, CY, CZ - 50), (math.pi, 0, 0), ("x", CX), ("y", CY, -1))}
jp = os.path.join(OUT, "ortho_views.json")
meta = json.load(open(jp)) if os.path.exists(jp) else {}   # several calls (e.g. head + feet) add up
for v in VIEWS:
    loc, rot, hz, vt = spec[v]
    cam.location = loc; cam.rotation_euler = rot
    path = os.path.join(OUT, f"ortho_{v}.png"); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    meta[v] = {"png": path, "size": SIZE, "h_axis": hz[0], "h_centre": hz[1], "v_axis": vt[0], "v_centre": vt[1], "v_sign": vt[2]}
json.dump(meta, open(jp, "w"), indent=1)
for o in sc.objects: o.hide_render = hidden.get(o.name, False)
sc.camera = old_cam
print("ortho views:", list(meta), "->", OUT)
