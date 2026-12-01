"""
Export one Dawnhollow v2 building collection to GLB for Roblox + a parts JSON.
Each object is exported from a temporary copy whose origin is its bounding-box centre (Roblox MeshParts are
centred), and the JSON maps object name -> centre in METRES, Blender coords (x, y, z).
In Studio: Size *= 2.85 and place at building pivot * CFrame.new(-x, z, y) * 2.85.

Usage (inside Blender):  EXPORT = [("InnV2", r"...\\InnV2\\Inn.glb")]; exec(open(this).read())
"""
import bpy, json, os
from mathutils import Vector

for coll_name, glb_path in EXPORT:
    src = bpy.data.collections[coll_name]
    tmp = bpy.data.collections.new("_export_tmp")
    bpy.context.scene.collection.children.link(tmp)
    parts = {}
    copies = []
    for ob in src.all_objects:     # includes child collections (e.g. the F1Kit prop collections)
        if ob.type != "MESH":
            continue
        me = ob.data.copy()
        vs = [ob.matrix_world @ v.co for v in me.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        me.transform(ob.matrix_world)
        for v in me.vertices:
            v.co -= c
        cp =bpy.data.objects.new(ob.name + "_x", me)
        cp.location = c
        tmp.objects.link(cp)
        copies.append((cp, ob.name))
        rel = c - Vector(ob.get("dh_origin", (0, 0, 0)))   # centre relative to the building origin
        parts[ob.name] = {"center": [round(rel.x, 4), round(rel.y, 4), round(rel.z, 4)],
                          "size": [round(hi.x - lo.x, 4), round(hi.y - lo.y, 4), round(hi.z - lo.z, 4)]}
    # exported mesh names must match the original names
    for ob in src.all_objects:
        ob.name = ob.name + "_src"
    for cp, name in copies:
        cp.name = name
        cp.data.name = name
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for cp, _ in copies:
        cp.select_set(True)
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, use_active_scene=True)
    with open(os.path.splitext(glb_path)[0] + "_parts.json", "w") as f:
        json.dump(parts, f, indent=1)
    for cp, _ in copies:
        me = cp.data
        bpy.data.objects.remove(cp, do_unlink=True)
        bpy.data.meshes.remove(me)
    bpy.data.collections.remove(tmp)
    for ob in src.all_objects:
        if ob.name.endswith("_src"):
            ob.name = ob.name[:-4]
    print("[EXPORT]", coll_name, "->", glb_path, len(parts), "parts")
