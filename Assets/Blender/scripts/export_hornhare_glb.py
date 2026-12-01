"""
Export the Hornhare (Brown variant, rest pose) for Roblox. Run after hornhare_lowpoly.py in the same Blender.
Each part is baked to world space at rest (hidden expression parts at full scale, no animation), origin at its
bounding-box centre, object names "HH_<Part>" (strip the prefix in Studio), no parents -> Hornhare.glb + hornhare_parts.json (centre/size in Blender metres + sRGB colour
per part and variant). In Studio: part CFrame = CFrame.new(-x, z, y) * StudsPerMetre, Color from the JSON.
"""
import bpy, json, os
from mathutils import Matrix, Vector

OUT = r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\Hornhare"
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes["Hornhare"]
bpy.context.window.scene = sc
sc.frame_set(1)
src = [o for o in bpy.data.collections["Hornhare_Brown"].objects if o.type == "MESH"]


def rest_world(o):
    """World matrix with every scale forced to 1 (EyeX parts are keyed to scale 0)."""
    basis = Matrix.LocRotScale(o.location, o.rotation_euler.to_quaternion() if o.rotation_mode != "QUATERNION"
                               else o.rotation_quaternion, Vector((1, 1, 1)))
    if o.parent is None:
        return basis
    return rest_world(o.parent) @ o.matrix_parent_inverse @ basis


tmp = bpy.data.collections.new("HH_Export")
sc.collection.children.link(tmp)
meta = {}
objs = []
for o in src:
    name = o.name.split("_", 1)[1]  # Brown_Body -> Body
    me = o.data.copy()
    me.transform(rest_world(o))
    vs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (lo + hi) / 2
    me.transform(Matrix.Translation(-c))
    me.name = "HH_" + name
    ob = bpy.data.objects.new("HH_" + name, me)  # prefix: names must not clash with other scenes
    ob.location = c
    tmp.objects.link(ob)
    objs.append(ob)
    col = o.get("col") or o.data.materials[0].name.rsplit("_", 1)[-1]
    meta[name] = {"c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)],
                  "col": col, "tris": sum(len(p.vertices) - 2 for p in me.polygons)}

# colours per variant (sRGB), straight from the build script's palette
cols = {}
for V in ("Brown", "Grey", "White"):
    cols[V] = {}
    for m in bpy.data.materials:
        if m.name.startswith(f"Hornhare_{V}_"):
            key = m.name[len(f"Hornhare_{V}_"):]
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            lin = bsdf.inputs["Base Color"].default_value
            s = [round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4) for x in lin[:3]]
            cols[V][key] = s

for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    o.select_set(True)
glb = os.path.join(OUT, "Hornhare.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          use_active_scene=True, export_animations=False, export_yup=True)
with open(os.path.join(OUT, "hornhare_parts.json"), "w") as f:
    json.dump({"parts": meta, "colors": cols}, f, indent=1)
for o in objs:
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print("[HH-EXPORT]", glb, len(meta), "parts", sum(m["tris"] for m in meta.values()), "tris",
      "max part tris", max(m["tris"] for m in meta.values()))
