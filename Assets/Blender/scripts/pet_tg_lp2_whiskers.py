"""
Whiskers for TG_LP2 (user 2026-12-10: "เพิ่มหนวดสามเส้นสีขาว ซ้ายและขวาตรงแก้มล่างของตา"): 3 white whiskers per side, rooted on the cheek below the eye,
fanning outward (upper one tilts up, lower one tilts down), thin tapered straight tubes with a slight droop at the tip. Parented to bone Head, symmetric.
Globals: WH_LEN (0.19), WH_X (root |x|, 0.088), WH_H (list of root heights above the floor, default [0.608, 0.594, 0.580]).
Runs with the rig in rest pose / no action (done below, action restored afterwards).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

body = bpy.data.objects["TG_LP2"]; rig = bpy.data.objects["TG_Rig"]
ZF = -0.505
LEN = globals().get("WH_LEN", 0.19); RX = globals().get("WH_X", 0.088)
HS = globals().get("WH_H", [0.608, 0.594, 0.580])
TILT = [12.0, 0.0, -13.0]                       # degrees up(+)/down(-) per whisker, top to bottom

_act = rig.animation_data.action if rig.animation_data else None
if rig.animation_data:
    rig.animation_data.action = None
for pbn in rig.pose.bones:
    pbn.rotation_quaternion = (1, 0, 0, 0); pbn.location = (0, 0, 0); pbn.scale = (1, 1, 1)
bpy.context.view_layer.update()

for o in [o for o in bpy.data.objects if o.name.startswith("TGP_Whisker")]:
    bpy.data.objects.remove(o, do_unlink=True)
mat = bpy.data.materials.get("TGP_Whisker") or bpy.data.materials.new("TGP_Whisker")
mat.use_nodes = True
b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = 0.4
col = bpy.data.collections.get("COL_TG_Parts") or bpy.context.scene.collection


def tube(name, pts, radii, sides=4):
    bm = bmesh.new(); vs = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        b1 = Vector((0, 0, 1)).cross(t)
        if b1.length < 1e-4:
            b1 = Vector((1, 0, 0))
        b1.normalize(); b2 = t.cross(b1).normalized()
        r = radii[i]
        vs.append([bm.verts.new(p + b1 * (r * math.cos(2 * math.pi * k / sides + math.pi / 4)) + b2 * (r * math.sin(2 * math.pi * k / sides + math.pi / 4))) for k in range(sides)])
    for i in range(len(vs) - 1):
        for k in range(sides):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % sides], vs[i + 1][(k + 1) % sides], vs[i + 1][k]))
    bm.faces.new(vs[0][::-1])
    last = vs[-1]
    if radii[-1] > 1e-5:
        bm.faces.new(last)
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


made = []
for sx, side in ((-1, "L"), (1, "R")):
    for i, (h, tilt) in enumerate(zip(HS, TILT)):
        z = h + ZF
        hit = body.ray_cast(Vector((sx * RX, -1.0, z)), Vector((0, 1, 0)), distance=2.0)
        root = hit[1] + Vector((0, -0.002, 0)) if hit[0] else Vector((sx * RX, -0.40, z))
        phi = math.radians(14.0)                                   # slightly forward of straight sideways
        t = math.radians(tilt)
        d1 = Vector((sx * math.cos(phi) * math.cos(t), -math.sin(phi) * math.cos(t), math.sin(t))).normalized()
        d2 = Vector((sx * math.cos(phi) * math.cos(t - 0.10), -math.sin(phi) * math.cos(t - 0.10), math.sin(t - 0.10))).normalized()   # tip droops a little
        p0 = root; p1 = p0 + d1 * (LEN * 0.55); p2 = p1 + d2 * (LEN * 0.45)
        made.append(tube(f"TGP_Whisker_{side}{i}", [p0, p1, p2], [0.0040, 0.0028, 0.0004]))

for ob in made:
    ob.matrix_world = body.matrix_world.copy()
    bpy.context.view_layer.update()
    W0 = ob.matrix_world.copy(); basis = ob.matrix_basis.copy()
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = "Head"
    ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    Pm = ob.matrix_world @ basis.inverted()
    ob.matrix_parent_inverse = Pm.inverted() @ W0 @ basis.inverted()
bpy.context.view_layer.update()
if rig.animation_data:
    rig.animation_data.action = _act
bpy.context.scene.frame_set(bpy.context.scene.frame_current)
print("whiskers:", [o.name for o in made])
