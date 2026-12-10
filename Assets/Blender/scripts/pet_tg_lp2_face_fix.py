"""
Face fix for TG_LP2 (user 2026-12-10: "ปากลอย / หน้าแบนๆ"): the head front was a flat vertical plane, so the mouth tube floated on it.
1) Push a muzzle forward on the body mesh (symmetric: depends on |x|): muzzle bulge, two whisker pads, small chin.
2) Rebuild nose + mouth so they sit ON the new surface (ray-cast, tube half sunk in) and parent them to bone Head.
Run in Blender after pet_tg_lp2_parts.py + pet_tg_lp2_rig.py. Backup mesh of the first run: TG_LP2_mesh_before_muzzle.
Globals: MUZZLE (push in metres, default 0.040), SKIP_DEFORM (True to only rebuild nose/mouth).
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix

body = bpy.data.objects["TG_LP2"]
rig = bpy.data.objects["TG_Rig"]
me = body.data
ZF = -0.505
PUSH = globals().get("MUZZLE", 0.040)

if not globals().get("SKIP_DEFORM", False):
    if "TG_LP2_mesh_before_muzzle" not in bpy.data.meshes:
        b = me.copy(); b.name = "TG_LP2_mesh_before_muzzle"; b.use_fake_user = True
    n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    Zr = co[:, 2] - ZF
    front = (co[:, 1] < -0.28) & (Zr > 0.46) & (Zr < 0.72)
    ax = np.abs(co[:, 0])
    g_muz = np.exp(-((ax / 0.105) ** 2 + ((Zr - 0.585) / 0.085) ** 2))
    g_pad = np.exp(-(((ax - 0.062) / 0.040) ** 2 + ((Zr - 0.562) / 0.040) ** 2))
    g_chin = np.exp(-((ax / 0.06) ** 2 + ((Zr - 0.505) / 0.035) ** 2))
    dy = -(PUSH * g_muz + 0.45 * PUSH * g_pad + 0.30 * PUSH * g_chin)
    co[front, 1] += dy[front]
    me.vertices.foreach_set("co", co.ravel()); me.update()
    print("muzzle pushed on", int(front.sum()), "verts; max push", round(float(-dy[front].min()), 4))

# ---------------------------------------------------------------- nose + mouth
for o in [o for o in bpy.data.objects if o.name in ("TGP_Mouth_L", "TGP_Mouth_R", "TGP_MouthLine", "TGP_Nose")]:
    bpy.data.objects.remove(o, do_unlink=True)
col = bpy.data.collections.get("COL_TG_Parts")
mouth_m = bpy.data.materials.get("TGP_Mouth")
nose_m = bpy.data.materials.get("TGP_Nose")
mouth_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.07, 0.10, 1)


def surf_y(x, z):
    hit = body.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)), distance=2.0)
    return hit[1].y if hit[0] else -0.44


def finish(name, bm, mat):
    m = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(m); bm.free()
    for p in m.polygons:
        p.use_smooth = False
    m.materials.append(mat)
    ob = bpy.data.objects.new(name, m)
    (col or bpy.context.scene.collection).objects.link(ob)
    return ob


def tube(name, pts, r, mat, sides=5):
    bm = bmesh.new(); vs = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        b1 = Vector((0, -1, 0)).cross(t)
        if b1.length < 1e-4:
            b1 = Vector((0, 0, 1))
        b1.normalize(); b2 = t.cross(b1).normalized()
        rr = r * (0.6 + 0.4 * math.sin(math.pi * i / max(1, len(pts) - 1)))
        vs.append([bm.verts.new(p + b1 * (rr * math.cos(2 * math.pi * k / sides)) + b2 * (rr * math.sin(2 * math.pi * k / sides))) for k in range(sides)])
    for i in range(len(vs) - 1):
        for k in range(sides):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % sides], vs[i + 1][(k + 1) % sides], vs[i + 1][k]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    return finish(name, bm, mat)


Zr = lambda h: h + ZF
made = []
# philtrum + two curves ("w"), sunk into the surface so it reads as a line on the muzzle
z0, z1 = Zr(0.606), Zr(0.588)
mid = (z0 + z1) / 2
made.append(tube("TGP_MouthLine", [Vector((0, surf_y(0, z) + 0.0005, z)) for z in (z0, mid, z1)], 0.0048, mouth_m))
# straight, jagged ("zig-zag") mouth: 3 straight segments per side, no curve (user 2026-12-10)
ZIG = [(0.000, 0.588), (0.022, 0.576), (0.044, 0.588), (0.066, 0.576)]      # (x, height above floor)
def zig_points(sx, sub=3):
    pts = []
    for (x0, h0), (x1, h1) in zip(ZIG[:-1], ZIG[1:]):
        for k in range(sub):
            u = k / sub
            x = sx * (x0 + (x1 - x0) * u); z = Zr(h0 + (h1 - h0) * u)
            pts.append(Vector((x, surf_y(x, z) + 0.0005, z)))
    x, z = sx * ZIG[-1][0], Zr(ZIG[-1][1])
    pts.append(Vector((x, surf_y(x, z) + 0.0005, z)))
    return pts
for sx in (-1, 1):
    made.append(tube("TGP_Mouth_" + ("L" if sx < 0 else "R"), zig_points(sx), 0.0050, mouth_m))
# nose: symmetric inverted-triangle pad (front face smaller and proud, back face full size) - exactly mirror-symmetric about x=0
nz = Zr(0.617); ny = surf_y(0, nz)
bm = bmesh.new()
def tri(w, h_top, h_bot, y):
    return [bm.verts.new((-w, y, nz + h_top)), bm.verts.new((w, y, nz + h_top)), bm.verts.new((0.0, y, nz - h_bot))]
back = tri(0.036, 0.014, 0.019, ny + 0.006)
front = tri(0.027, 0.010, 0.014, ny - 0.007)
bm.faces.new(front)
bm.faces.new(back[::-1])
for k in range(3):
    j = (k + 1) % 3
    bm.faces.new((front[k], front[j], back[j], back[k]))
made.append(finish("TGP_Nose", bm, nose_m))

# parent to bone Head, world transform kept
for ob in made:
    ob.matrix_world = body.matrix_world.copy()           # vertices above are in TG_LP2-local metres
    bpy.context.view_layer.update()
    W0 = ob.matrix_world.copy(); basis = ob.matrix_basis.copy()
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = "Head"
    ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    Pm = ob.matrix_world @ basis.inverted()
    ob.matrix_parent_inverse = Pm.inverted() @ W0 @ basis.inverted()
    bpy.context.view_layer.update()
print("nose/mouth rebuilt:", [o.name for o in made])
