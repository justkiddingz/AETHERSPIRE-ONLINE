"""
Simple blocky low-poly cat (user 2026-12-10, ref/pets/simple.png, grey = no colours yet).
Cube head + 2 pointed ears, box torso, 4 box legs with paw step, bent tail, eyes / nose / mouth as small raised blocks.
Every part is its OWN mesh object (easy rig / weights), origin on its joint, flat shaded, one grey material.
Scene Poling_Anim, collection "SimpleCat", centred at X = CX.  Front = -Y, up = +Z, floor z = 0, height ~0.96 m (ref side view: 1 px = 0.00286 m).
Run: exec(open(r"<repo>/Assets/Blender/scripts/pet_simple_cat_build.py", encoding="utf-8").read())
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

CX = globals().get("SC_CX", 15.5)
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc

# ---- clean old
old = bpy.data.collections.get("SimpleCat")
if old:
    for o in list(old.objects):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            (bpy.data.meshes if isinstance(me, bpy.types.Mesh) else bpy.data.armatures).remove(me)
    bpy.data.collections.remove(old)
col = bpy.data.collections.new("SimpleCat")
sc.collection.children.link(col)

mat = bpy.data.materials.get("SC_Grey") or bpy.data.materials.new("SC_Grey")
mat.use_nodes = True
b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (0.58, 0.58, 0.62, 1)
b.inputs["Roughness"].default_value = 0.9
mat.diffuse_color = (0.58, 0.58, 0.62, 1)

def finish(name, bm, origin):
    """bm in model space (cat centred at x=0); origin = joint (model space). Creates the object at X=CX."""
    me = bpy.data.meshes.new(name)
    bmesh.ops.translate(bm, vec=-Vector(origin), verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = (CX + origin[0], origin[1], origin[2])
    col.objects.link(ob)
    return ob

def box(c, s, bevel=0.012, taper=None):
    """beveled box centred c, size s=(x,y,z). taper = (top_scale_x, top_scale_y) shrinks the top (z+) verts around the centre."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
        if taper and v.co.z > 0:
            v.co.x *= taper[0]; v.co.y *= taper[1]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES")
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return bm

def mirror_x(bm):
    out = bm.copy()
    for v in out.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(out, faces=list(out.faces))
    return out

def prism_tri(pts2d, depth, yc):
    """vertical triangle (x,z) pts extruded along Y by depth, centred yc."""
    bm = bmesh.new()
    vs = []
    for (x, z) in pts2d:
        vs.append((bm.verts.new((x, yc - depth / 2, z)), bm.verts.new((x, yc + depth / 2, z))))
    n = len(vs)
    bm.faces.new([v[0] for v in vs][::-1])
    bm.faces.new([v[1] for v in vs])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vs[i][0], vs[j][0], vs[j][1], vs[i][1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm

# ---------------------------------------------------------------- dimensions (metres)
HEAD_W, HEAD_D, HEAD_H = 0.60, 0.44, 0.33
HB = 0.44                                         # head bottom (chin) z
HEAD_C = (0.0, -0.17, HB + HEAD_H / 2)            # head centre
HEAD_FRONT = HEAD_C[1] - HEAD_D / 2               # -0.39
TORSO = dict(c=(0.0, 0.08, 0.355), s=(0.40, 0.56, 0.27))
LEG_W, LEG_D, LEG_H = 0.155, 0.18, 0.23
FX, FY, HY = 0.1125, -0.135, 0.27                  # front leg x / y, hind leg y

parts = {}

# head: chunky cube, top edges chamfered a bit more (ref: facetted top)
bm = box(HEAD_C, (HEAD_W, HEAD_D, HEAD_H), bevel=0.03, taper=(0.94, 0.94))
parts["Head"] = finish("SC_Head", bm, (0.0, -0.10, HB + 0.02))      # origin: neck

# ears: pointed triangular prisms on the top corners, leaning slightly outward
top = HEAD_C[2] + HEAD_H / 2
for sx, nm in ((1, "EarL"), (-1, "EarR")):
    x0 = sx * 0.16
    bm = prism_tri([(x0 - sx * 0.115, top - 0.02), (x0 + sx * 0.115, top - 0.02), (x0 + sx * 0.06, top + 0.18)], 0.14, HEAD_C[1] + 0.02)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.006, segments=1, affect="EDGES")
    parts[nm] = finish("SC_" + nm, bm, (x0, HEAD_C[1] + 0.02, top - 0.02))

# torso
bm = box(TORSO["c"], TORSO["s"], bevel=0.02, taper=(0.97, 0.94))
parts["Body"] = finish("SC_Body", bm, (0.0, 0.08, 0.355))

# legs: block + wider paw step at the bottom (single mesh each); origin = hip (top of the leg)
def leg(name, x, y, haunch=False):
    w = LEG_W + (0.015 if haunch else 0)
    d = LEG_D + (0.02 if haunch else 0)
    bm = box((x, y, 0.115), (w, d, 0.23), bevel=0.012, taper=(0.94, 0.94))
    paw = box((x, y - 0.012, 0.032), (w + 0.012, d + 0.03, 0.064), bevel=0.01)
    bmesh.ops.translate(paw, vec=(0, 0, 0), verts=paw.verts)
    # merge paw into the leg mesh
    me_tmp = bpy.data.meshes.new("tmp")
    paw.to_mesh(me_tmp)
    paw.free()
    bm.from_mesh(me_tmp)
    bpy.data.meshes.remove(me_tmp)
    parts[name] = finish("SC_" + name, bm, (x, y, 0.23))
leg("LegFL", FX, FY)
leg("LegFR", -FX, FY)
leg("LegHL", FX, HY, True)
leg("LegHR", -FX, HY, True)

# tail: 3 chunky segments rising from the rump, bending up (ref: S-less, angled up then upright)
path = [(0.0, 0.32, 0.36, 0.15), (0.0, 0.41, 0.46, 0.13), (0.0, 0.46, 0.62, 0.115), (0.0, 0.46, 0.79, 0.11)]
bm = bmesh.new()
rings = []
for (x, y, z, w) in path:
    h = w / 2
    rings.append([bm.verts.new((x - h, y - h, z)), bm.verts.new((x + h, y - h, z)), bm.verts.new((x + h, y + h, z)), bm.verts.new((x - h, y + h, z))])
bm.faces.new(rings[0][::-1])
bm.faces.new(rings[-1])
for i in range(len(rings) - 1):
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
parts["Tail"] = finish("SC_Tail", bm, (0.0, 0.32, 0.36))

# face: big simple eyes (+ a small highlight block), small nose, small mouth, all raised blocks on the front of the head
fy = HEAD_FRONT - 0.004
for sx, nm in ((1, "EyeL"), (-1, "EyeR")):
    ez = HB + 0.143
    bm = box((sx * 0.135, fy, ez), (0.125, 0.016, 0.150), bevel=0.004)
    parts[nm] = finish("SC_" + nm, bm, (sx * 0.135, HEAD_FRONT, ez))
    bm = box((sx * 0.135 + sx * 0.026, fy - 0.010, ez + 0.036), (0.036, 0.012, 0.046), bevel=0.002)
    parts[nm + "Shine"] = finish("SC_" + nm + "Shine", bm, (sx * 0.135, HEAD_FRONT, ez))
nose = bmesh.new()
nz = HB + 0.11
a = nose.verts.new((-0.032, HEAD_FRONT - 0.016, nz)); b_ = nose.verts.new((0.032, HEAD_FRONT - 0.016, nz))
c_ = nose.verts.new((0.0, HEAD_FRONT - 0.016, nz - 0.04))
a2 = nose.verts.new((-0.032, HEAD_FRONT + 0.004, nz)); b2 = nose.verts.new((0.032, HEAD_FRONT + 0.004, nz)); c2 = nose.verts.new((0.0, HEAD_FRONT + 0.004, nz - 0.04))
nose.faces.new((a, c_, b_)); nose.faces.new((a2, b2, c2))
nose.faces.new((a, b_, b2, a2)); nose.faces.new((b_, c_, c2, b2)); nose.faces.new((c_, a, a2, c2))
bmesh.ops.recalc_face_normals(nose, faces=list(nose.faces))
parts["Nose"] = finish("SC_Nose", nose, (0.0, HEAD_FRONT, HB + 0.09))
# mouth: two short slanted bars (a small "w")
bm = bmesh.new()
for sx in (1, -1):
    mz = HB + 0.05
    m = box((sx * 0.028, HEAD_FRONT - 0.003, mz), (0.05, 0.010, 0.014), bevel=0.001)
    for v in m.verts:
        v.co = Matrix.Rotation(sx * math.radians(-22), 3, "Y") @ (v.co - Vector((sx * 0.028, 0, mz))) + Vector((sx * 0.028, 0, mz))
    me_tmp = bpy.data.meshes.new("tmp"); m.to_mesh(me_tmp); m.free(); bm.from_mesh(me_tmp); bpy.data.meshes.remove(me_tmp)
v_ = box((0.0, HEAD_FRONT - 0.003, HB + 0.075), (0.012, 0.010, 0.04), bevel=0.001)
me_tmp = bpy.data.meshes.new("tmp"); v_.to_mesh(me_tmp); v_.free(); bm.from_mesh(me_tmp); bpy.data.meshes.remove(me_tmp)
parts["Mouth"] = finish("SC_Mouth", bm, (0.0, HEAD_FRONT, HB + 0.05))

bpy.context.view_layer.update()
# parenting (for easy rigging): head children on Head, torso is the root
root = parts["Body"]
for nm in ("Head", "LegFL", "LegFR", "LegHL", "LegHR", "Tail"):
    parts[nm].parent = root
    parts[nm].matrix_parent_inverse = root.matrix_world.inverted()
for nm in ("EarL", "EarR", "EyeL", "EyeR", "EyeLShine", "EyeRShine", "Nose", "Mouth"):
    parts[nm].parent = parts["Head"]
    parts[nm].matrix_parent_inverse = parts["Head"].matrix_world.inverted()

tris = sum(len(p.data.polygons) for p in parts.values())
print("[SimpleCat]", len(parts), "parts,", tris, "faces (n-gons), CX =", CX)
