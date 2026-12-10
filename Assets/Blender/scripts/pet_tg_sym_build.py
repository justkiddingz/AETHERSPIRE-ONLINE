"""
Symmetric version of the TripoSG cat (user 2026-12-10: "left and right halves must have equal proportions; one flat colour so the proportions can be judged").
Measured on the Taubin-smoothed mesh: head = 0 deg yaw, mirror plane x = -0.11; body = yawed 26 deg (plane x = -0.05 after rotating) -> the body is twisted straight
(rotation about Z, blended from the body (Z<0.45) to the head (Z>0.62)), the mesh is moved so the mirror plane is x = 0, the half WITHOUT the tail is kept and mirrored
(Mirror modifier, merge), then Decimate (collapse, symmetry X) in two stages to TARGET tris, and a new centred tail tube is added. Flat shading, ONE flat colour.
Source data: scratchpad tg_smooth.npy (smoothed 50k-vertex positions of TG_Orig in metres) + the faces of TG_Orig. Result: TG_LowPoly (x = 9.5). Set TARGET before exec.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector

TARGET = globals().get("TARGET", 1500)
SMOOTH_ITERS = globals().get("SMOOTH_ITERS", 120)
OUTNAME = globals().get("OUTNAME", "TG_LowPoly")      # result object name (an existing object of that name is replaced)
OUTX = globals().get("OUTX", 9.512)
FLAT_ALL = globals().get("FLAT_ALL", False)            # True = every face flat shaded (true low-poly look) + light clay colour
SMOOTH_NPY = r"C:\Users\taego\AppData\Local\Temp\claude\s\936300204069\scratchpad\tg_smooth.npy"
sc = bpy.context.scene
src = bpy.data.objects["TG_Orig"]
co = np.load(SMOOTH_NPY).copy()
zmin = co[:, 2].min()
Z = co[:, 2] - zmin

# ---- 1. straighten the yawed body (twist about Z, blended along the neck) and centre the mirror plane on x = 0
YAW, SHIFT, PLANE = math.radians(26.0), -0.06, -0.11
w = np.clip((0.62 - Z) / (0.62 - 0.45), 0.0, 1.0); w = w * w * (3 - 2 * w)
c, s = np.cos(YAW * w), np.sin(YAW * w)
x, y = co[:, 0].copy(), co[:, 1].copy()
co[:, 0] = c * x - s * y + SHIFT * w - PLANE
co[:, 1] = s * x + c * y

# ---- 2. new object with the same faces
for nm in (OUTNAME, "TG_Tail"):
    if nm in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
if "TG_Rig" in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects["TG_Rig"], do_unlink=True)
me = src.data.copy(); me.name = OUTNAME
me.vertices.foreach_set("co", co.ravel()); me.update()
ob = bpy.data.objects.new(OUTNAME, me); sc.collection.objects.link(ob)
ob.location = (OUTX, -0.01, 0.508)
bpy.context.view_layer.objects.active = ob
for o in bpy.context.selected_objects:
    o.select_set(False)
ob.select_set(True)

# ---- 3. keep the half without the tail, mirror it
tail_side = np.sign(co[(co[:, 1] > 0.22) & (Z > 0.55), 0].mean())
bm = bmesh.new(); bm.from_mesh(me)
no = Vector((-tail_side, 0, 0))                                  # keep x on the side OPPOSITE to the tail
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector((0, 0, 0)), plane_no=no, clear_outer=False, clear_inner=True) if False else None
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector((0, 0, 0)), plane_no=Vector((tail_side, 0, 0)), clear_outer=True)
for v in bm.verts:
    if abs(v.co.x) < 1e-6:
        v.co.x = 0.0
bm.to_mesh(me); bm.free()
md = ob.modifiers.new("Mirror", "MIRROR"); md.use_axis[0] = True; md.use_mirror_merge = True; md.merge_threshold = 0.002; md.use_clip = True
bpy.ops.object.modifier_apply(modifier="Mirror")
print("tail side", tail_side, "| after mirror: verts", len(me.vertices), "tris", sum(len(p.vertices) - 2 for p in me.polygons))

# ---- 4. close small holes left by the cut, then decimate (symmetry X) in two stages
bm = bmesh.new(); bm.from_mesh(me)
bnd = [e for e in bm.edges if e.is_boundary]
print("boundary edges after mirror:", len(bnd))
if bnd:
    bmesh.ops.holes_fill(bm, edges=bnd, sides=400)
bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free()
# ---- 4b. smooth the skin everywhere EXCEPT the fur (cheek ruff, chest/neck ruff); the sculpted collar band is smoothed away (collar is modelled separately)
nv = len(me.vertices)
P = np.empty(nv * 3); me.vertices.foreach_get("co", P); P = P.reshape(nv, 3)
ZZ = P[:, 2] - zmin
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
deg = np.maximum(np.bincount(ed.ravel(), minlength=nv).astype(np.float64), 1)
def lap(c):
    t = np.zeros_like(c)
    np.add.at(t, ed[:, 0], c[ed[:, 1]]); np.add.at(t, ed[:, 1], c[ed[:, 0]])
    return t / (deg[:, None] if c.ndim > 1 else deg) - c
ax = np.abs(P[:, 0])
fur = (((ax > 0.19) & (ZZ > 0.50) & (ZZ < 0.78) & (P[:, 1] < 0.0))                     # cheek ruff
       | ((P[:, 1] < -0.20) & (ZZ > 0.28) & (ZZ < 0.45) & (ax < 0.17)))              # chest / neck ruff
fw = fur.astype(np.float64)
for _ in range(3):
    fw = np.maximum(fw, 0.7 * (fw + lap(fw)))                                          # soft edge around the fur
fw = np.clip(fw, 0, 1)
wt = np.where(ZZ > 0.80, 0.45, np.where(ZZ > 0.52, 0.6, 1.0)) * (1.0 - fw)             # ears gentler, head gentler, body full
for i in range(SMOOTH_ITERS):
    P += 0.55 * wt[:, None] * lap(P); P += -0.58 * wt[:, None] * lap(P)
me.vertices.foreach_set("co", P.ravel()); me.update()
vg = ob.vertex_groups.new(name="Fur")
for i in np.nonzero(fw > 0.02)[0]:
    vg.add([int(i)], float(0.55 + 0.45 * fw[i]), "REPLACE")
others = np.nonzero(fw <= 0.02)[0]
vg.add([int(i) for i in others], 0.55, "REPLACE")
print("fur verts", int(fur.sum()), "of", nv)
for to in (12000, TARGET):
    cur = sum(len(p.vertices) - 2 for p in me.polygons)
    m = ob.modifiers.new("Decim", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.ratio = min(1.0, to / cur); m.use_collapse_triangulate = True
    m.use_symmetry = True; m.symmetry_axis = "X"; m.vertex_group = "Fur"; m.vertex_group_factor = 1.0
    bpy.ops.object.modifier_apply(modifier="Decim")
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
ob.vertex_groups.remove(ob.vertex_groups["Fur"])

# ---- 5. centred tail tube (6 sides, tapering, curling up), joined into the mesh
tp = [(0.0, 0.30, 0.40), (0.0, 0.40, 0.50), (0.0, 0.45, 0.66), (0.0, 0.44, 0.82), (0.0, 0.38, 0.95), (0.0, 0.31, 1.00)]
tr = [0.090, 0.082, 0.072, 0.064, 0.054, 0.03]
bm = bmesh.new(); rings = []
for i, (px, py, pz) in enumerate(tp):
    a_ = Vector(tp[min(i + 1, len(tp) - 1)]) - Vector(tp[max(i - 1, 0)]); t = a_.normalized()
    b1 = Vector((1, 0, 0)); b2 = t.cross(b1).normalized()
    rings.append([bm.verts.new(Vector((px, py, pz + zmin)) + (b1 * math.cos(2 * math.pi * k / 6) + b2 * math.sin(2 * math.pi * k / 6)) * tr[i]) for k in range(6)])
for i in range(len(rings) - 1):
    for k in range(6):
        bm.faces.new((rings[i][k], rings[i][(k + 1) % 6], rings[i + 1][(k + 1) % 6], rings[i + 1][k]))
bm.faces.new(rings[0][::-1])
bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
tm = bpy.data.meshes.new("TG_Tail"); bm.to_mesh(tm); bm.free()
to = bpy.data.objects.new("TG_Tail", tm); sc.collection.objects.link(to); to.location = ob.location
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True); to.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.join()
me = ob.data
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
for p in me.polygons:
    c_ = p.center; zc = c_.z - zmin
    isfur = ((abs(c_.x) > 0.19) and (0.50 < zc < 0.78) and (c_.y < 0.0)) or ((c_.y < -0.20) and (0.28 < zc < 0.45) and (abs(c_.x) < 0.17))
    p.use_smooth = (not isfur) and not FLAT_ALL

# ---- 6. glossy black (shape check; user 2026-12-10)
if "Col" in me.color_attributes:
    me.color_attributes.remove(me.color_attributes["Col"])
mat = bpy.data.materials.get("LP_Light" if FLAT_ALL else "LP_Black") or bpy.data.materials.new("LP_Light" if FLAT_ALL else "LP_Black")
mat.use_nodes = True
bs = next(nn for nn in mat.node_tree.nodes if nn.type == "BSDF_PRINCIPLED")
if FLAT_ALL:
    bs.inputs["Base Color"].default_value = (0.78, 0.72, 0.64, 1); bs.inputs["Roughness"].default_value = 0.75
else:
    bs.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1); bs.inputs["Roughness"].default_value = 0.12
for k in ("Specular IOR Level", "Specular"):
    if k in bs.inputs and not FLAT_ALL: bs.inputs[k].default_value = 0.9
me.materials.clear(); me.materials.append(mat)

# ---- numbers: symmetry error (mean distance between each vertex and its mirror image) + size
P = np.array([v.co[:] for v in me.vertices]); M = P * np.array([-1, 1, 1])
rng = np.random.default_rng(2); idx = rng.choice(len(P), min(1500, len(P)), replace=False)
d = np.sqrt(((M[idx][:, None, :] - P[None, :, :]) ** 2).sum(2)).min(1)
print("tris", sum(len(p.vertices) - 2 for p in me.polygons), "| dims", [round(v, 3) for v in ob.dimensions], "| mirror error mean %.4f max %.4f" % (d.mean(), d.max()))
