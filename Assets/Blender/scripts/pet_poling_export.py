"""
Export the Peach Poling for Roblox (user 2026-12-10): run AFTER pet_poling_anim.py in the same Blender session (scene "Poling_Anim").
  Assets/Blender/Pet/Poling.glb          one object per part, origin at its bounding-box centre, rest pose (frame 1), named "Poling__<Part>"
  Assets/Blender/Pet/poling_parts.json   per part: centre c / size s (Blender metres, relative to Poling_Root), colour [r,g,b] sRGB 0-1, glow flag,
                                         group g = sq | leaf | chm | bag | eye, plus the pivots of the leaf / bag / charm nodes
The in-game pet (PetFollowClient) rebuilds the model from this and plays poling_clips.json as code-driven transforms.
Blender (x, y, z) -> Roblox (-x, z, y).
"""
import bpy, json, os
from mathutils import Matrix, Vector

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet"
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
sc.frame_set(1)
bpy.context.view_layer.update()
R = bpy.data.objects["Poling_Root"]
RI = R.matrix_world.inverted()


def rel(o):
    return RI @ o.matrix_world


def group_of(o):
    p = o.parent
    while p is not None:
        if p.name == "Leaf_Node":
            return "leaf"
        if p.name == "CharmSwing":
            return "chm"
        if p.name == "BagSwing":
            return "bag"
        p = p.parent
    return "eye" if o.name.startswith("Eye") else "sq"


def srgb(x):
    return round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4)


meshes = []


def walk(o):
    for c in o.children:
        if c.type == "MESH":
            meshes.append(c)
        walk(c)


walk(R)
meta, objs = {}, []
tmp = bpy.data.collections.new("Poling_Export")
sc.collection.children.link(tmp)
for o in meshes:
    me = o.data.copy()
    me.transform(rel(o))
    vs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (lo + hi) / 2
    me.transform(Matrix.Translation(-c))
    name = o.name.replace(".", "_")
    me.name = f"Poling__{name}"
    ob = bpy.data.objects.new(f"Poling__{name}", me)
    ob.location = c
    tmp.objects.link(ob)
    objs.append(ob)
    col, glow = [0.8, 0.8, 0.8], False
    if o.material_slots and o.material_slots[0].material and o.material_slots[0].material.node_tree:
        b = next((n for n in o.material_slots[0].material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            col = [srgb(x) for x in b.inputs["Base Color"].default_value[:3]]
            try:
                glow = b.inputs["Emission Strength"].default_value > 0.5
            except KeyError:
                pass
    meta[name] = {"c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)], "col": col, "glow": glow, "g": group_of(o),
                  "tris": sum(len(p.vertices) - 2 for p in me.polygons)}

piv = {}
for key, nm in (("leaf", "Leaf_Node"), ("bag", "BagFrame"), ("chm", "CharmSwing")):
    m = rel(bpy.data.objects[nm])
    piv[key] = {"p": [round(x, 4) for x in m.translation], "q": [round(x, 5) for x in m.to_quaternion()]}  # (w, x, y, z)

for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    o.select_set(True)
glb = os.path.join(OUT, "Poling.glb")
_gl = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True, export_animations=False, export_yup=True)
try:
    bpy.ops.export_scene.gltf(**_gl, export_vertex_color="NONE")
except TypeError:
    bpy.ops.export_scene.gltf(**_gl, export_colors=False)
with open(os.path.join(OUT, "poling_parts.json"), "w") as f:
    json.dump({"parts": meta, "pivots": piv}, f, indent=1)
for o in objs:
    me = o.data
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print("[EXPORT Poling]", glb, len(meta), "parts", sum(m["tris"] for m in meta.values()), "tris", {g: sum(1 for m in meta.values() if m["g"] == g) for g in ("sq", "leaf", "chm", "bag", "eye")})
