"""
Export the Floor 2 (Mistfen Marsh) kit for Roblox: SwampKit props (collections SK_*) + CampMarsh camp.
Every mesh object -> one MeshPart. Vertices are baked to STUDS (x 2.85) relative to the prop origin (ground centre),
each mesh is re-centred on its own bounding box (Roblox MeshParts are centred) and its centre/size (in studs, Blender axes
x, y, z) goes to <glb>_parts.json keyed by object name.  In Studio: part.Position = pivot + (-cx, cz, cy).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/export_swamp_glb.py", encoding="utf-8").read())
"""
import bpy, json, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85


def export(objs, origin_of, glb_path, scene):
    tmp = bpy.data.collections.new("_export_tmp")
    scene.collection.children.link(tmp)
    parts, copies = {}, []
    for ob in objs:
        if ob.type != "MESH":
            continue
        me = ob.data.copy()
        org = origin_of(ob)
        me.transform(ob.matrix_world)
        for v in me.vertices:
            v.co = (v.co - org) * K
        vs = [v.co for v in me.vertices]
        if not vs:
            bpy.data.meshes.remove(me)
            continue
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        for v in me.vertices:
            v.co -= c
        cp = bpy.data.objects.new(ob.name + "_x", me)
        cp.location = c
        tmp.objects.link(cp)
        copies.append((cp, ob.name))
        parts[ob.name] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                          "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
    for cp, name in copies:
        cp.name = name + "_E"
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
    print("[EXPORT]", glb_path, len(parts), "parts", round(os.path.getsize(glb_path) / 1e6, 2), "MB")


# 1) SwampKit props: origin = the G_<Prop> empty (ground centre of the prop)
sc = bpy.data.scenes["SwampKit"]
bpy.context.window.scene = sc
objs = []
for c in bpy.data.collections:
    if c.name.startswith("SK_") and c.name != "SK_Ground":
        objs += [o for o in c.objects if o.type == "MESH"]
export(objs, lambda ob: ob.parent.matrix_world.translation if ob.parent else Vector((0, 0, 0)),
       os.path.join(REPO, "Assets", "Blender", "SwampKit", "SwampProps.glb"), sc)

# 2) Camp: origin = world origin
sc2 = bpy.data.scenes["CampMarsh"]
bpy.context.window.scene = sc2
export([o for o in bpy.data.collections["CampMarsh"].objects if o.type == "MESH"], lambda ob: Vector((0, 0, 0)),
       os.path.join(REPO, "Assets", "Blender", "CampMarsh", "CampMarsh.glb"), sc2)
