"""
Brows for TG_LP2 (user 2026-12-10: "คิ้วเอาออก แต่เอาสีดำๆมาทำเป็นคิ้วเป็นกลมๆสีดำ"): removes the thin lid/brow lines TGP_Lid_L/R and puts one ROUND BLACK dot above each eye,
sitting on the head surface (ray-cast + surface normal), parented to bone Head. Symmetric about x=0.
Run with the rig in REST pose and no action (see pet_tg_lp2_face_fix.py note): the caller below does it itself.
Globals: BROW_R (dot radius, default 0.026), BROW_H (height above floor, default 0.775), BROW_X (|x|, default 0.108).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

body = bpy.data.objects["TG_LP2"]; rig = bpy.data.objects["TG_Rig"]
ZF = -0.505
R = globals().get("BROW_R", 0.026); H = globals().get("BROW_H", 0.775); BX = globals().get("BROW_X", 0.108)

# rest pose, no action (restore afterwards)
_act = rig.animation_data.action if rig.animation_data else None
if rig.animation_data:
    rig.animation_data.action = None
for pbn in rig.pose.bones:
    pbn.rotation_quaternion = (1, 0, 0, 0); pbn.location = (0, 0, 0); pbn.scale = (1, 1, 1)
bpy.context.view_layer.update()

for o in [o for o in bpy.data.objects if o.name in ("TGP_Lid_L", "TGP_Lid_R") or o.name.startswith("TGP_Brow")]:
    bpy.data.objects.remove(o, do_unlink=True)

mat = bpy.data.materials.get("TGP_Brow") or bpy.data.materials.new("TGP_Brow")
mat.use_nodes = True
b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (0.012, 0.012, 0.018, 1); b.inputs["Roughness"].default_value = 0.6
col = bpy.data.collections.get("COL_TG_Parts") or bpy.context.scene.collection

made = []
for sx, nm in ((-1, "L"), (1, "R")):
    x, z = sx * BX, H + ZF
    hit = body.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)), distance=2.0)
    if not hit[0]:
        print("no surface at", x, z); continue
    p, n = hit[1], hit[2].normalized()
    Rm = Vector((0, -1, 0)).rotation_difference(n).to_matrix()                       # dot faces along the surface normal
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        q = Vector((v.co.x * R, v.co.y * 0.009, v.co.z * R))
        v.co = p + Rm @ q + n * 0.0015
    me = bpy.data.meshes.new("TGP_Brow_" + nm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for pl in me.polygons:
        pl.use_smooth = False
    me.materials.append(mat)
    ob = bpy.data.objects.new("TGP_Brow_" + nm, me)
    col.objects.link(ob)
    ob.matrix_world = body.matrix_world.copy()
    bpy.context.view_layer.update()
    W0 = ob.matrix_world.copy(); basis = ob.matrix_basis.copy()
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = "Head"
    ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    Pm = ob.matrix_world @ basis.inverted()
    ob.matrix_parent_inverse = Pm.inverted() @ W0 @ basis.inverted()
    made.append(ob.name)
bpy.context.view_layer.update()
if rig.animation_data:
    rig.animation_data.action = _act
bpy.context.scene.frame_set(bpy.context.scene.frame_current)
print("brows:", made)
