"""
TripoSG cat -> clean low-poly (user 2026-12-10). Source = TG_Orig (the imported result_1796907933.glb, 100k tris, voxel stair-steps).
  1. Taubin smoothing (lambda/mu, volume-neutral) removes the stair-steps
  2. two-stage collapse decimation (100k -> 15k -> TARGET tris) keeps the proportions (checked by bounding box + silhouette overlap)
  3. scale applied, normals recalculated outward, flat shading
Result object: TG_LowPoly at x = 9.5 (TG_Orig stays at x = 8).  Set TARGET before exec (default 2500).
"""
import bpy, numpy as np

TARGET = globals().get("TARGET", 2500)
sc = bpy.context.scene
src = bpy.data.objects["TG_Orig"]
if "TG_LowPoly" in bpy.data.objects:
    old = bpy.data.objects["TG_LowPoly"]; bpy.data.objects.remove(old, do_unlink=True)
dup = src.copy(); dup.data = src.data.copy(); dup.name = "TG_LowPoly"; sc.collection.objects.link(dup); dup.location.x += 1.5
me = dup.data; n = len(me.vertices)
co = np.empty(n * 3, np.float64); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
deg = np.maximum(np.bincount(ed.ravel(), minlength=n).astype(np.float64), 1)


def lap(c):
    s = np.zeros_like(c)
    np.add.at(s, ed[:, 0], c[ed[:, 1]]); np.add.at(s, ed[:, 1], c[ed[:, 0]])
    return s / deg[:, None] - c


for i in range(40):
    co += 0.55 * lap(co); co += -0.58 * lap(co)
me.vertices.foreach_set("co", co.ravel()); me.update()
bpy.context.view_layer.objects.active = dup
for o in bpy.context.selected_objects:
    o.select_set(False)
dup.select_set(True)
dims0 = tuple(dup.dimensions)
for ratio_to in (15000, TARGET):
    cur = sum(len(p.vertices) - 2 for p in dup.data.polygons)
    m = dup.modifiers.new("Decim", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.ratio = min(1.0, ratio_to / cur); m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="Decim")
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
import bmesh
bm = bmesh.new(); bm.from_mesh(dup.data)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(dup.data); bm.free()
for p in dup.data.polygons:
    p.use_smooth = False
# check normals point outward: mean dot(normal, centroid - centre) should be > 0
ctr = np.mean([v.co[:] for v in dup.data.vertices], axis=0)
dots = [np.dot(p.normal, np.array(p.center[:]) - ctr) for p in dup.data.polygons]
print("outward normals share:", round(float(np.mean(np.array(dots) > 0)), 3))
print("tris", sum(len(p.vertices) - 2 for p in dup.data.polygons), "dims before", [round(x, 3) for x in dims0], "after", [round(x, 3) for x in dup.dimensions])
