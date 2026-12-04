"""Export the shared status marks (status_orbits.py, user approved 2026-12-04) as ONE GLB for Roblox.
Every piece is built at the origin (big size, ICON scale baked in), parts of the same piece + colour are merged into one
mesh named "<Status>__<colour>" (Roblox: MeshPart name; colours arrive grey -> StatusMarks code paints them from
COLOURS printed here). Pieces face -Y (Roblox -Z after import), +Z up (Roblox +Y).
Writes Assets/Blender/StatusMarks/status_marks.glb + status_colours.json
"""
import bpy
import bmesh
import json
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCRIPTS = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "StatusMarks")

ns = {"__name__": "status_orbits"}
exec(open(os.path.join(SCRIPTS, "status_orbits.py"), encoding="utf-8").read(), ns)
ICON = ns["ICON"]
src_scene = bpy.data.scenes["StatusOrbits"]

exp = bpy.data.scenes.get("StatusExport") or bpy.data.scenes.new("StatusExport")
for o in list(exp.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)

pieces = [(key, build) for key, _, build, _ in ns["STATUSES"]]
pieces += [("RegenHP", lambda n, i: ns["cross"](n, 1.0)), ("RegenMP", lambda n, i: ns["mana_bubble"](n, 1.0))]
colours = {}
for key, build in pieces:
    root = build(f"EXP_{key}", 0)
    root.location, root.rotation_euler, root.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    src_scene.view_layers[0].update()
    tree = [root] + list(root.children_recursive)
    merged = {}
    for o in tree:
        if o.type != "MESH":
            continue
        m = o.data.materials[0]
        cname = m.name[3:] if m.name.startswith("St_") else m.name
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        col = tuple(b.inputs["Base Color"].default_value)[:3]
        glow = m.get("base_emit", b.inputs["Emission Strength"].default_value) > 1.2
        colours[f"{key}__{cname}"] = {"rgb": [round(c, 3) for c in col], "neon": bool(glow)}
        bm = merged.setdefault(cname, bmesh.new())
        tmp = o.data.copy()
        s = 1.0 if key.startswith("Regen") else ICON
        tmp.transform(o.matrix_world)
        tmp.transform(__import__("mathutils").Matrix.Scale(s, 4))
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    for cname, bm in merged.items():
        me = bpy.data.meshes.new(f"{key}__{cname}")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(f"{key}__{cname}", me)
        exp.collection.objects.link(ob)
    for o in tree:
        bpy.data.objects.remove(o, do_unlink=True)

os.makedirs(OUT_DIR, exist_ok=True)
win = bpy.context.window
prev = win.scene
win.scene = exp
for o in exp.objects:
    o.select_set(True)
path = os.path.join(OUT_DIR, "status_marks.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_animations=False)
win.scene = prev
json.dump(colours, open(os.path.join(OUT_DIR, "status_colours.json"), "w"), indent=1)
print("[STATUS EXPORT]", path, len(exp.objects), "meshes")
