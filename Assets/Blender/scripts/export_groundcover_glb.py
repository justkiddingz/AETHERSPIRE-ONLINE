"""
Export the GroundCover kit (groundcover_kit.py, scene "GroundCover") for Roblox.
Every piece object is baked with its piece's row offset removed (piece origin = ground centre at 0,0,0),
origin at its own bounding-box centre, named "GC_<Piece>_<key>" -> GroundCover.glb + groundcover_parts.json
(centre/size in Blender metres, colour key). Studio: part CFrame = CFrame.new(-x, z, y) * StudsPerMetre.
"""
import bpy, json, os
from mathutils import Matrix, Vector

OUT = r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\GroundCover"
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes["GroundCover"]
bpy.context.window.scene = sc
root = next(c for c in sc.collection.children if c.name.startswith("GCKit"))
tmp = bpy.data.collections.new("GC_Export")
sc.collection.children.link(tmp)
meta, objs = {}, []
for pc in root.children:
    piece = pc.name.split(".")[0]
    for o in pc.objects:
        key = o["col"]
        me = o.data.copy()
        me.transform(Matrix.Translation(Vector((0, 0, 0))) @ o.matrix_basis.to_3x3().to_4x4())  # rotation/scale only
        vs = [v.co for v in me.vertices]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        me.transform(Matrix.Translation(-c))
        name = f"GC_{piece}_{key}"
        me.name = name
        ob = bpy.data.objects.new(name, me)
        ob.location = c
        tmp.objects.link(ob)
        objs.append(ob)
        meta.setdefault(piece, {})[key] = {"c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)],
                                          "tris": sum(len(p.vertices) - 2 for p in me.polygons)}
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    o.select_set(True)
glb = os.path.join(OUT, "GroundCover.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, use_active_scene=True,
                          export_apply=True, export_animations=False, export_yup=True)
with open(os.path.join(OUT, "groundcover_parts.json"), "w") as f:
    json.dump(meta, f, indent=1)
for o in objs:
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print("[GC-EXPORT]", glb, {k: sum(v["tris"] for v in d.values()) for k, d in meta.items()})
print(json.dumps(meta))
