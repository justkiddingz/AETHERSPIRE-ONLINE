# Runs INSIDE Blender. "Clean topology" pass (what Tripo calls retopology / smart low poly), done locally.
# Makes <NAME>_Low from <NAME> and hides the full-detail source. Part borders (material slots) are kept.
#   NAME = "Bear"
#   MODE = "planar"  -> blocky / voxel / low-poly styles: decimate, then merge every flat block side into ONE face
#                       (Limited Dissolve). Fewest lines; looks like a hand-made low-poly wireframe.
#          "quad"    -> smooth / organic characters that will be rigged: QuadriFlow all-quad remesh with even edge loops.
#                       Note: QuadriFlow smooths away small sharp bits (fangs, toe gaps) and ignores part borders.
#   TRIS = 4500   (planar: triangle budget before merging)   ANGLE = 12   (planar: degrees treated as "flat")
#   QUADS = 3000  (quad: target face count)
import bpy, bmesh, math
g = globals(); NAME = g["NAME"]; MODE = g.get("MODE", "planar")
TRIS = g.get("TRIS", 4500); ANGLE = g.get("ANGLE", 12.0); QUADS = g.get("QUADS", 3000)
src = bpy.data.objects[NAME]
old = bpy.data.objects.get(NAME + "_Low")
if old: bpy.data.objects.remove(old, do_unlink=True)
lo = src.copy(); lo.data = src.data.copy(); lo.name = lo.data.name = NAME + "_Low"
for c in src.users_collection: c.objects.link(lo)
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
if MODE == "quad":
    mats = list(lo.data.materials)
    bpy.ops.object.quadriflow_remesh(target_faces=QUADS, use_preserve_sharp=True, use_preserve_boundary=True,
                                     use_mesh_symmetry=False, smooth_normals=False, mode="FACES", seed=0)
    if mats:   # QuadriFlow drops material indices: copy each new face's part from the nearest source face
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromObject(src, bpy.context.evaluated_depsgraph_get())
        lo.data.materials.clear()
        for m in mats: lo.data.materials.append(m)
        for p in lo.data.polygons:
            hit = bvh.find_nearest(p.center)
            if hit[2] is not None: p.material_index = src.data.polygons[hit[2]].material_index
else:
    n = sum(len(p.vertices) - 2 for p in lo.data.polygons)
    if n > TRIS:
        d = lo.modifiers.new("dec", "DECIMATE"); d.ratio = TRIS / n; d.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=d.name)
    bm = bmesh.new(); bm.from_mesh(lo.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ANGLE), use_dissolve_boundaries=False,
                             verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    bm.to_mesh(lo.data); bm.free()
for p in lo.data.polygons: p.use_smooth = False   # flat shading = crisp block faces
src.hide_set(True); src.hide_render = True
me = lo.data
print(f"{lo.name}: {len(me.polygons)} faces, {len(me.edges)} edges, {sum(len(p.vertices) - 2 for p in me.polygons)} tris "
      f"(was {sum(len(p.vertices) - 2 for p in src.data.polygons)})")
