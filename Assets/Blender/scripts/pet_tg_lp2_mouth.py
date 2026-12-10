"""
Cartoon open smile for TG_LP2 (user 2026-12-10: "ปากทำเป็นแมวยิ้มแบบกาตูน มีเขี้ยว มีลิ้น"). Supersedes the zig-zag mouth of pet_tg_lp2_face_fix.py.
Parts (all snapped to the muzzle surface by ray-cast, layered outward so nothing z-fights, parented to bone Head, symmetric about x=0):
  TGP_MouthOpen  dark opening with a "w" upper lip and a smiling lower lip
  TGP_Tongue     pink tongue inside the lower half
  TGP_Fang_L/R   two small white fangs hanging from the upper lip
  TGP_MouthLine  short dark line from the nose to the middle of the upper lip
Coordinates below are (x, height above floor). Run with the rig in rest pose / no action: this script does that itself and restores the action.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

body = bpy.data.objects["TG_LP2"]; rig = bpy.data.objects["TG_Rig"]
ZF = -0.505
Zr = lambda h: h + ZF

_act = rig.animation_data.action if rig.animation_data else None
if rig.animation_data:
    rig.animation_data.action = None
for pbn in rig.pose.bones:
    pbn.rotation_quaternion = (1, 0, 0, 0); pbn.location = (0, 0, 0); pbn.scale = (1, 1, 1)
bpy.context.view_layer.update()

for o in [o for o in bpy.data.objects if o.name in ("TGP_MouthOpen", "TGP_Tongue", "TGP_Fang_L", "TGP_Fang_R", "TGP_MouthLine", "TGP_Mouth_L", "TGP_Mouth_R")]:
    bpy.data.objects.remove(o, do_unlink=True)


def mat(name, rgb, rough=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m


M_OPEN = mat("TGP_MouthOpen", (0.16, 0.02, 0.05), 0.55)
M_TONGUE = mat("TGP_Tongue", (0.97, 0.40, 0.52), 0.5)
M_FANG = mat("TGP_Fang", (0.98, 0.98, 1.0), 0.35)
col = bpy.data.collections.get("COL_TG_Parts") or bpy.context.scene.collection


def snap(x, h, out):
    z = Zr(h)
    hit = body.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)), distance=2.0)
    y = hit[1].y if hit[0] else -0.44
    return Vector((x, y - out, z))


def finish(name, bm, m):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def flat_poly(name, outline, out, m, rings=2):
    """filled polygon (ring of quads towards the centre + centre fan), every vertex snapped to the surface, lifted `out` metres."""
    n = len(outline)
    cx = sum(p[0] for p in outline) / n; ch = sum(p[1] for p in outline) / n
    bm = bmesh.new()
    levels = []
    for r in range(rings):
        s = 1.0 - r / rings
        levels.append([bm.verts.new(snap(cx + (x - cx) * s, ch + (h - ch) * s, out)) for x, h in outline])
    centre = bm.verts.new(snap(cx, ch, out))
    for r in range(rings - 1):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((levels[r][k], levels[r][j], levels[r + 1][j], levels[r + 1][k]))
    last = levels[-1]
    for k in range(n):
        bm.faces.new((last[k], last[(k + 1) % n], centre))
    return finish(name, bm, m)


def fang(name, x, m, out):
    top_h, tip_h, w = 0.5765, 0.5575, 0.0065                  # hangs from the upper lip
    bm = bmesh.new()
    f = [bm.verts.new(snap(x - w, top_h, out + 0.0035)), bm.verts.new(snap(x + w, top_h, out + 0.0035)), bm.verts.new(snap(x, tip_h, out + 0.0035))]
    bk = [bm.verts.new(snap(x - w, top_h, out)), bm.verts.new(snap(x + w, top_h, out)), bm.verts.new(snap(x, tip_h, out))]
    bm.faces.new(f); bm.faces.new(bk[::-1])
    for k in range(3):
        j = (k + 1) % 3
        bm.faces.new((f[k], f[j], bk[j], bk[k]))
    return finish(name, bm, m)


def line(name, pts, r, m, sides=4):
    bm = bmesh.new(); vs = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        b1 = Vector((0, -1, 0)).cross(t)
        if b1.length < 1e-4:
            b1 = Vector((0, 0, 1))
        b1.normalize(); b2 = t.cross(b1).normalized()
        vs.append([bm.verts.new(p + b1 * (r * math.cos(2 * math.pi * k / sides)) + b2 * (r * math.sin(2 * math.pi * k / sides))) for k in range(sides)])
    for i in range(len(vs) - 1):
        for k in range(sides):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % sides], vs[i + 1][(k + 1) % sides], vs[i + 1][k]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    return finish(name, bm, m)


UPPER = [(-0.064, 0.586), (-0.048, 0.578), (-0.030, 0.573), (-0.014, 0.577), (0.0, 0.583), (0.014, 0.577), (0.030, 0.573), (0.048, 0.578), (0.064, 0.586)]
LOWER = [(0.058, 0.572), (0.046, 0.557), (0.030, 0.545), (0.012, 0.538), (0.0, 0.536), (-0.012, 0.538), (-0.030, 0.545), (-0.046, 0.557), (-0.058, 0.572)]
TONGUE = [(-0.026, 0.554), (-0.010, 0.558), (0.010, 0.558), (0.026, 0.554), (0.024, 0.549), (0.014, 0.5445), (0.0, 0.5425), (-0.014, 0.5445), (-0.024, 0.549)]

made = [
    flat_poly("TGP_MouthOpen", UPPER + LOWER, 0.0015, M_OPEN),
    flat_poly("TGP_Tongue", TONGUE, 0.0030, M_TONGUE),
    fang("TGP_Fang_L", -0.040, M_FANG, 0.0015),
    fang("TGP_Fang_R", 0.040, M_FANG, 0.0015),
    line("TGP_MouthLine", [snap(0, h, -0.0005) for h in (0.606, 0.595, 0.585)], 0.0045, M_OPEN),
]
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
cx0 = body.location.x
for ob in made:
    xs = [(ob.matrix_world @ v.co).x - cx0 for v in ob.data.vertices]
print("mouth parts:", [o.name for o in made], "| open-mouth x centre", round((min((made[0].matrix_world @ v.co).x for v in made[0].data.vertices) + max((made[0].matrix_world @ v.co).x for v in made[0].data.vertices)) / 2 - cx0, 4))
