# Runs INSIDE Blender. Splits <SRC> by material into one mesh per part (<NAME>_<Part>) and exports them in one FBX.
# Every part keeps the same origin (floor centre), so they line up when imported into Roblox Studio.
#   NAME = "Bear"   SRC = "Bear_Low" (default)   OUT = r"...\export"
# The FBX is triangulated on export (Roblox does that anyway); the .blend keeps the clean faces.
import bpy, bmesh, os
g = globals(); NAME = g["NAME"]; SRC = g.get("SRC", NAME + "_Low"); OUT = g["OUT"]
src = bpy.data.objects[SRC]; col = src.users_collection[0]
for o in [o for o in col.objects if o.name.startswith(NAME + "_") and o is not src and o.name != NAME + "_Low"]:
    bpy.data.objects.remove(o, do_unlink=True)
parts = []
for i, mat in enumerate(src.data.materials):
    me = src.data.copy(); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me); bm.free()
    if not me.polygons: bpy.data.meshes.remove(me); continue
    part = mat.name[len(NAME) + 1:] if mat.name.startswith(NAME + "_") else mat.name
    me.materials.clear(); me.materials.append(mat); me.name = f"{NAME}_{part}"
    ob = bpy.data.objects.new(me.name, me); ob.matrix_world = src.matrix_world; col.objects.link(ob); parts.append(ob)
src.hide_set(True); src.hide_render = True
os.makedirs(OUT, exist_ok=True)
for o in bpy.context.view_layer.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
path = os.path.join(OUT, NAME + "_Parts.fbx")
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, global_scale=0.01, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                         object_types={"MESH"}, mesh_smooth_type="FACE", use_mesh_modifiers=True, add_leaf_bones=False,
                         use_triangles=True, path_mode="COPY", embed_textures=True)
for o in parts: print(f"  {o.name}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris")
print("total", sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts), "tris ->", path)
