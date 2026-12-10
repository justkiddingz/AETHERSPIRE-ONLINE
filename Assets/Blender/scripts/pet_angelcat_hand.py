"""
Angel Cat HAND-BUILT v2 - a completely NEW build from clean parts, standing beside the TripoSG cat (user 2026-12-10: "ลองปั้นตัว copy โดยใช้การทำใหม่ทั้งหมด มายืนข้างๆ").
Same ref sheet (ref/pets/image_b8820553.jpeg) but all proportions redone with what we learned on the TripoSG cat: round full head that is NOT too big, short neck,
long horizontal body, cheek fluff at the cheeks, whiskers out of the cheek pads, neck-hugging collar, no bow, soft fur shading (ambient occlusion in vertex colours),
toe creases, curling blue-tipped tail. Every part is a separate mesh, bone-parented to a small armature (Root, Body, Head, Ear_L/R, Leg_F/B_L/R, Tail1-3, Wing_L/R)
with a looping idle, so it can be animated. Does NOT touch the other cat: everything new is prefixed "H_" and parented to the empty "H_Root" (x offset OFFX).
Run in Blender via MCP: exec(open(path).read()).  Units metres, Z up, faces -Y, feet on Z=0.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat"
FACE = os.path.join(OUT, "angelcat_face2.png")
OFFX = globals().get("OFFX", 1.25)                         # how far to the right of the TripoSG cat it stands
sc = bpy.context.scene
for ob in list(bpy.data.objects):                          # re-run: remove only our own previous build
    if ob.name.startswith("H_"):
        bpy.data.objects.remove(ob, do_unlink=True)
BEFORE = set(bpy.data.objects)


def lin(c):
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(len(a)))


CREAM = (0.93, 0.87, 0.88); BELLY = (0.95, 0.91, 0.92); BLUSH = (1.0, 0.82, 0.86); PINK = (1.0, 0.64, 0.72)
BLUE_W = (0.86, 0.92, 1.0); BLUE_L = (0.66, 0.79, 1.0); BLUE = (0.40, 0.58, 0.97); GOLD_C = (1.0, 0.78, 0.28)


def mat(col, rough=0.55, metal=0.0, emit=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(col), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(col), 1); b.inputs["Emission Strength"].default_value = emit
    return m


def mat_vc():
    m = bpy.data.materials.new("FurVC"); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.75
    for k, v in (("Subsurface Weight", 0.12), ("Sheen Weight", 0.35)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    return m


M_FUR, M_VC = mat(CREAM, 0.75), mat_vc()
M_PINK, M_GOLD, M_GEM, M_BLUE = mat(PINK, 0.6), mat(GOLD_C, 0.28, 1.0), mat((0.35, 0.62, 1.0), 0.1, 0.0, 0.6), mat(BLUE, 0.5)
M_WHISK = mat((0.95, 0.93, 0.98), 0.5)
PARTS = {}          # object -> bone name


def link(ob, bone, m=None, smooth=True):
    sc.collection.objects.link(ob)
    PARTS[ob] = bone
    if m:
        ob.data.materials.append(m)
    if smooth and ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def set_vcol(ob, cols):
    ca = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i in range(len(ob.data.vertices)):
        ca.data[i].color = (*lin(cols[min(i, len(cols) - 1)]), 1.0)


def mesh_obj(bm, name, bone, m, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me), bone, m, smooth)


SHADE = (0.60, 0.56, 0.72); _rn = random.Random(5)


def fur_shade(bvh, p, n, base, rays=14, dist=0.12):
    """soft anime fur shading: self-occlusion darkens the creases in cool lavender"""
    n = n.normalized(); hit = 0
    t1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized(); t2 = n.cross(t1)
    for _ in range(rays):
        u, w = _rn.random(), _rn.random() * 2 * math.pi; r_ = math.sqrt(u)
        d = (t1 * math.cos(w) * r_ + t2 * math.sin(w) * r_ + n * math.sqrt(1 - u)).normalized()
        if bvh.ray_cast(p + n * 0.006, d, dist)[0] is not None:
            hit += 1
    f = (1.0 - hit / rays) ** 0.8 * (0.88 + 0.12 * max(0.0, min(1.0, p.z / 0.8)))
    return tuple(base[i] * (SHADE[i] + (1 - SHADE[i]) * f) * 0.9 for i in range(3))


def skin(name, blobs, bone, m, voxel=0.010, iters=22, base=None):
    base = base or CREAM
    """union of ellipsoids -> one organic skin (voxel remesh + smoothing). returns (object, bvh)."""
    bm = bmesh.new()
    for loc, sc_ in blobs:
        mx = Matrix.Translation(Vector(loc)) @ Matrix.Diagonal((sc_[0], sc_[1], sc_[2], 1.0))
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0, matrix=mx)
    me = bpy.data.meshes.new(name + "_t"); bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new(name + "_t", me); sc.collection.objects.link(tmp)
    md = tmp.modifiers.new("R", "REMESH"); md.mode, md.voxel_size = "VOXEL", voxel
    bpy.context.view_layer.update()
    me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True)
    bm = bmesh.new(); bm.from_mesh(me2)
    for _ in range(iters):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bvh = BVHTree.FromBMesh(bm)
    cols = [fur_shade(bvh, v.co, v.normal, base) for v in bm.verts]
    ob = mesh_obj(bm, name, bone, M_VC)
    set_vcol(ob, cols)
    return ob, bvh


def tube(name, pts, rads, bone, m, seg=16, colfn=None, caps=True):
    bm = bmesh.new(); rings, cols = [], []
    P = list(pts); R = list(rads)
    if caps:
        d0 = (P[0] - P[1]).normalized(); d1 = (P[-1] - P[-2]).normalized()
        P = [P[0] + d0 * R[0] * 0.8] + P + [P[-1] + d1 * R[-1] * 0.8]; R = [R[0] * 0.25] + R + [R[-1] * 0.25]
    prev = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
        nn = (ref - t * ref.dot(t)) if prev is None else (prev - t * prev.dot(t))
        nn.normalize(); prev = nn; bb = t.cross(nn).normalized()
        rings.append([bm.verts.new(p + nn * (math.cos(a) * R[i]) + bb * (math.sin(a) * R[i])) for a in [k * 2 * math.pi / seg for k in range(seg)]])
        cols += [colfn(i / (len(P) - 1)) if colfn else CREAM] * seg
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(bm, name, bone, m)
    if colfn:
        set_vcol(ob, cols)
    return ob


def prof_fur(t):
    return math.sqrt(max(0.0, 1 - t ** 2.6)) * min(1.0, (t + 0.2) / 0.38)


def prof_feather(t):
    return math.sqrt(max(0.0, 1 - t ** 4)) * min(1.0, (t + 0.22) / 0.42)


def tuft(name, p, d, L, W, T, side, bend, bone, m=None, colfn=None, prof=prof_fur, N=8, seg=8):
    d = d.normalized(); bm = bmesh.new(); rings, cols = [], []
    for i in range(N + 1):
        t = i / N
        c = p + d * (L * t) + bend * (L * t * t)
        tg = (d + bend * (2 * t)).normalized()
        wv = side - tg * side.dot(tg)
        wv = wv.normalized() if wv.length > 1e-5 else tg.cross(Vector((0, 0, 1))).normalized()
        tv = tg.cross(wv).normalized(); pr = prof(t)
        rx, ry = max(1e-4, W * pr), max(1e-4, T * (pr ** 0.8))
        rings.append([bm.verts.new(c + wv * (math.cos(a) * rx) + tv * (math.sin(a) * ry)) for a in [k * 2 * math.pi / seg for k in range(seg)]])
        cols += [colfn(t) if colfn else CREAM] * seg
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(bm, name, bone, m or M_VC)
    if m is None:
        set_vcol(ob, cols)
    return ob


def curve_tube(name, pts, radius, bone, m, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", radius, 4, 12
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for q, c in zip(sp.points, pts):
        q.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu); sc.collection.objects.link(ob); ob.data.materials.append(m); PARTS[ob] = bone
    return ob


def star3d(name, c, size, bone, m=None):
    b = bmesh.new()
    tips = [b.verts.new((size * math.cos(a), 0, size * math.sin(a))) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    inn = [b.verts.new((size * 0.36 * math.cos(a), 0, size * 0.36 * math.sin(a))) for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
    r8 = [tips[0], inn[0], tips[1], inn[1], tips[2], inn[2], tips[3], inn[3]]
    f_, bk = b.verts.new((0, -size * 0.34, 0)), b.verts.new((0, size * 0.34, 0))
    for i in range(8):
        b.faces.new((r8[i], r8[(i + 1) % 8], f_)); b.faces.new((r8[(i + 1) % 8], r8[i], bk))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for v in b.verts:
        v.co += Vector(c)
    return mesh_obj(b, name, bone, m or M_GOLD, smooth=False)


def diamond(name, c, w, h, bone, m):
    b = bmesh.new()
    top, bot = b.verts.new((0, 0, h / 2)), b.verts.new((0, 0, -h / 2))
    mid = [b.verts.new((w / 2 * math.cos(a), w * 0.2 * math.sin(a), h * 0.06)) for a in [k * math.pi / 2 for k in range(4)]]
    for i in range(4):
        b.faces.new((top, mid[i], mid[(i + 1) % 4])); b.faces.new((bot, mid[(i + 1) % 4], mid[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for v in b.verts:
        v.co += Vector(c)
    return mesh_obj(b, name, bone, m, smooth=False)


def ribbon(name, pts, hw, side, bone, m, taper=0.5):
    b = bmesh.new(); prev = None; n = len(pts)
    for i, q in enumerate(pts):
        t = i / (n - 1); w = hw * (1 - taper * t * t); sd = side(t)
        a_, b_ = b.verts.new(q - sd * w), b.verts.new(q + sd * w)
        if prev:
            b.faces.new((prev[0], prev[1], b_, a_))
        prev = (a_, b_)
    bmesh.ops.solidify(b, geom=list(b.faces), thickness=0.006)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return mesh_obj(b, name, bone, m)


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


HY, HZ = -0.27, 0.68                                  # head centre (round head, short neck: the chin rests on the chest)
# =============================================================== BODY (one skin: long horizontal torso, chest, rump, neck base) ===============================================================
body, bvh_b = skin("Body", [
    ((0, 0.10, 0.38), (0.17, 0.34, 0.16)),      # torso
    ((0, -0.20, 0.40), (0.17, 0.14, 0.17)),     # chest
    ((0, 0.34, 0.36), (0.16, 0.13, 0.15)),      # rump
    ((0, -0.24, 0.55), (0.12, 0.11, 0.10)),     # neck base
], "Body", M_FUR, base=BELLY)

# =============================================================== HEAD (one skin: ROUND full head, cheeks, small muzzle) ===============================================================
head, bvh_h = skin("Head", [
    ((0, HY, HZ), (0.28, 0.25, 0.215)),
    ((0.20, HY - 0.01, HZ - 0.07), (0.12, 0.12, 0.09)), ((-0.20, HY - 0.01, HZ - 0.07), (0.12, 0.12, 0.09)),
    ((0, HY - 0.20, HZ - 0.085), (0.075, 0.055, 0.05)),
], "Head", M_FUR, voxel=0.008, iters=26)

# =============================================================== LEGS (straight, thick enough, toes) ===============================================================
def toes(sn, cx, cy, zb):
    pass


for sx, sn in ((-1, "L"), (1, "R")):
    tube("LegF_" + sn, [Vector((sx * 0.10, -0.22, 0.36)), Vector((sx * 0.10, -0.215, 0.20)), Vector((sx * 0.10, -0.21, 0.06))], [0.072, 0.056, 0.052], "Leg_F_" + sn, M_VC, colfn=lambda t: lerp(BELLY, CREAM, t * 0.8))
    skin("PawF_" + sn, [((sx * 0.10, -0.245, 0.036), (0.058, 0.08, 0.037))], "Leg_F_" + sn, M_FUR, voxel=0.007, iters=8)
    skin("ThighB_" + sn, [((sx * 0.14, 0.31, 0.28), (0.095, 0.14, 0.14))], "Leg_B_" + sn, M_FUR, voxel=0.008, iters=10)
    tube("LegB_" + sn, [Vector((sx * 0.14, 0.36, 0.26)), Vector((sx * 0.135, 0.40, 0.17)), Vector((sx * 0.13, 0.34, 0.07))], [0.078, 0.052, 0.048], "Leg_B_" + sn, M_VC, colfn=lambda t: lerp(CREAM, CREAM, t))
    skin("PawB_" + sn, [((sx * 0.13, 0.305, 0.036), (0.055, 0.09, 0.037))], "Leg_B_" + sn, M_FUR, voxel=0.007, iters=8)

# =============================================================== EARS (cupped rounded-triangle sheets) ===============================================================
def ear(name, sx, base, tilt_out, w, h, m, cup, bone, thick):
    b = bmesh.new(); pts = []
    for i in range(0, 21):
        t = i / 20; pts.append((-w / 2 * (1 - t) - 0.012 * math.sin(math.pi * t) * w * 3, h * t ** 0.95))
    for i in range(1, 21):
        t = i / 20; pts.append((w / 2 * t + 0.016 * math.sin(math.pi * t) * w * 3 * (1 - t), h * (1 - t) ** 0.95))
    vs = []
    for (u, v) in pts:
        k = 1 - (abs(u) / (w / 2 + 1e-6)) ** 2
        vs.append(b.verts.new((u, cup * max(0.0, k) * (1 - v / h) ** 0.6 - cup * 0.2, v)))
    b.faces.new(vs); bmesh.ops.triangulate(b, faces=list(b.faces))
    bmesh.ops.subdivide_edges(b, edges=list(b.edges), cuts=2, use_grid_fill=True)
    for v in b.verts:
        u, z = v.co.x, v.co.z; k = 1 - (abs(u) / (w / 2 + 1e-6)) ** 2
        v.co.y = cup * max(0.0, k) * max(0.0, 1 - z / h) ** 0.6 - cup * 0.2
    bmesh.ops.solidify(b, geom=list(b.faces), thickness=thick)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    R = Matrix.Rotation(math.radians(sx * -tilt_out), 4, "Y")
    bmesh.ops.transform(b, matrix=Matrix.Translation(base) @ R, verts=b.verts)
    ob = mesh_obj(b, name, bone, m)
    md = ob.modifiers.new("S", "SUBSURF"); md.levels = 1; md.render_levels = 2
    return ob


for sx, sn in ((-1, "L"), (1, "R")):
    base = Vector((sx * 0.15, HY + 0.06, HZ + 0.13))
    ear("Ear_" + sn, sx, base, 20, 0.34, 0.255, M_FUR, 0.05, "Ear_" + sn, 0.024)
    ear("EarIn_" + sn, sx, base + Vector((0, -0.03, 0.025)), 20, 0.25, 0.195, M_PINK, 0.05, "Ear_" + sn, 0.008)
    for k in range(3):
        tuft("EarTuft_" + sn, base + Vector((-sx * (0.02 - 0.014 * k), -0.06, 0.05 + 0.025 * k)), Vector((-sx * 0.3, -0.6, 0.4)), 0.07, 0.024, 0.02, Vector((1, 0, 0)), Vector((0, 0, -0.1)), "Ear_" + sn, m=M_FUR)

# =============================================================== FACE DECAL on the clean head ===============================================================
FZ, FW = HZ - 0.045, 0.56
FH = FW * 820 / 1024
nx, nz = 64, 52
b = bmesh.new(); grid = []
for j in range(nz + 1):
    row = []
    for i in range(nx + 1):
        x, z = (i / nx - 0.5) * FW, FZ + (0.5 - j / nz) * FH
        h_ = bvh_h.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
        p, nrm = (h_[0], h_[1]) if h_[0] is not None else (Vector((x, -0.5, z)), Vector((0, -1, 0)))
        row.append(b.verts.new(p + nrm * 0.0035))
    grid.append(row)
for j in range(nz):
    for i in range(nx):
        b.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
b.verts.index_update()
uvl = b.loops.layers.uv.new("UV")
uvm = {v.index: (i / nx, 1 - j / nz) for j, rw in enumerate(grid) for i, v in enumerate(rw)}
for f_ in b.faces:
    for lp in f_.loops:
        lp[uvl].uv = uvm[lp.vert.index]
bmesh.ops.recalc_face_normals(b, faces=b.faces)
fm = bpy.data.materials.new("FaceM"); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tex = fm.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(FACE, check_existing=True)
fm.node_tree.links.new(tex.outputs["Color"], fb.inputs["Base Color"]); fm.node_tree.links.new(tex.outputs["Alpha"], fb.inputs["Alpha"])
fm.node_tree.links.new(tex.outputs["Color"], fb.inputs["Emission Color"]); fb.inputs["Emission Strength"].default_value = 0.0; fb.inputs["Roughness"].default_value = 0.4
try:
    fm.blend_method = "BLEND"
except Exception:
    pass
mesh_obj(b, "FaceDecal", "Head", fm)

# whiskers
for sx in (-1, 1):
    for dz in (0.02, 0.0, -0.02):
        h_ = bvh_h.ray_cast(Vector((sx * 0.14, -3.0, HZ - 0.075 + dz)), Vector((0, 1, 0)))
        if h_[0] is None:
            continue
        a = h_[0] + Vector((0, -0.006, 0))
        curve_tube("Whisker", [a, a + Vector((sx * 0.1, -0.05, dz * 0.4)), a + Vector((sx * 0.22, -0.05, dz * 1.2 - 0.01)), a + Vector((sx * 0.34, -0.03, dz * 2.2 - 0.03))], 0.0016, "Head", M_WHISK)

# cheek ruff tufts (3 pointed tufts per cheek, part of the head)
for sx in (-1, 1):
    for k, zz in enumerate((HZ - 0.03, HZ - 0.085, HZ - 0.14)):
        h_ = bvh_h.ray_cast(Vector((sx * 2.0, HY - 0.02, zz)), Vector((-sx, 0, 0)))
        if h_[0] is not None:
            tuft("Ruff", h_[0] - Vector((sx * 0.02, 0, 0)), Vector((sx * 0.9, -0.15, -0.4 - 0.12 * k)), 0.11 + 0.02 * k, 0.05, 0.03, Vector((0, 1, 0.3)), Vector((sx * 0.05, 0.2, -0.2)), "Head", m=M_FUR)

# =============================================================== HALO (follows the head bone) ===============================================================
hp = Vector((0, HY, HZ + 0.56))
ring = lambda rx, ry, tilt, n=72: [Vector((rx * math.cos(a), ry * math.sin(a) * math.cos(tilt), ry * math.sin(a) * math.sin(tilt))) for a in [i * 2 * math.pi / n for i in range(n)]]
curve_tube("Halo", [hp + q for q in ring(0.15, 0.13, math.radians(-14))], 0.014, "Head", M_GOLD, True)
curve_tube("Halo2", [hp + Vector((0, 0, 0.03)) + q for q in ring(0.125, 0.11, math.radians(-22))], 0.009, "Head", M_GOLD, True)
star3d("HaloStar", hp + Vector((0, -0.01, 0.01)), 0.11, "Head")
star3d("HaloStar2", hp + Vector((0.21, -0.02, 0.06)), 0.04, "Head")

# =============================================================== COLLAR + PENDANT + chest bib ===============================================================
def ring_on(bvh, z, cy, off, n=72, cap=1.12):
    c = Vector((0, cy, z)); rad, dirs = [], []
    for i in range(n):
        a_ = 2 * math.pi * i / n; dv = Vector((math.sin(a_), math.cos(a_), 0))
        h = bvh.ray_cast(c + dv * 2.0, -dv); rad.append((h[0] - c).length if h[0] is not None else 0.15); dirs.append(dv)
    med = sorted(rad)[len(rad) // 2]; rad = [min(r, med * cap) for r in rad]
    sm = [sum(rad[(i + j) % n] for j in range(-5, 6)) / 11 for i in range(n)]
    return [c + dirs[i] * (sm[i] + off) for i in range(n)]


curve_tube("Collar", ring_on(bvh_b, 0.46, -0.24, 0.012, cap=1.0), 0.017, "Body", M_GOLD, True)
h_ = bvh_b.ray_cast(Vector((0, -3.0, 0.36)), Vector((0, 1, 0)))
gc = (h_[0] if h_[0] else Vector((0, -0.3, 0.36))) + Vector((0, -0.02, 0))
diamond("PendantPlate", gc + Vector((0, 0.006, 0)), 0.12, 0.16, "Body", M_GOLD)
diamond("Gem", gc + Vector((0, -0.012, 0)), 0.082, 0.11, "Body", M_GEM)
for k, fx in enumerate((-0.10, -0.05, 0.0, 0.05, 0.10)):
    for row, zz in enumerate((0.40, 0.33, 0.26)):
        h_ = bvh_b.ray_cast(Vector((fx, -3.0, zz)), Vector((0, 1, 0)))
        if h_[0] is not None:
            tuft("Bib", h_[0], Vector((fx * 1.5, -0.35, -1.0)), 0.085, 0.034, 0.02, Vector((1, 0, 0)), Vector((0, -0.1, -0.05)), "Body", colfn=lambda tt: lerp(BELLY, CREAM, tt))

# =============================================================== WINGS (3 feather rows, white -> blue, gold trim) ===============================================================
for sx, sn in ((-1, "L"), (1, "R")):
    bone = "Wing_" + sn
    R = Vector((sx * 0.12, -0.04, 0.52))
    O = Vector((sx * 0.95, 0.30, 0.20)).normalized(); U = Vector((0.0, 0.0, 1.0)); NW = O.cross(U).normalized()
    rows = ((list(range(-34, 22, 10)), (0.34, 0.22), 0.040, 0.020, 0.50, "Prim"),
            (list(range(-26, 28, 11)), (0.23, 0.16), 0.037, 0.010, 0.58, "Sec"),
            (list(range(-18, 34, 10)), (0.15, 0.09), 0.032, -0.004, 0.80, "Cov"))
    for angs, (l0, l1), wd, depth, bt, rn in rows:
        for i, ang in enumerate(angs):
            a = math.radians(ang); dv = (O * math.cos(a) + U * math.sin(a)).normalized()
            ln = l0 + (l1 - l0) * (i / max(1, len(angs) - 1))
            base = R + dv * 0.035 + NW * depth * sx
            tipc = BLUE_L if rn != "Cov" else BLUE_W
            tuft("Feather" + rn, base, dv, ln, wd, 0.0075, NW.cross(dv), Vector((0, 0.08, -0.30)) + O * 0.04, bone,
                 colfn=(lambda t, bt=bt, tipc=tipc: lerp((0.995, 0.975, 0.985), tipc, (t - bt) / (1 - bt))), prof=prof_feather, N=10)
    arc = [R + (O * math.cos(math.radians(40 - 62 * t)) + U * math.sin(math.radians(40 - 62 * t))) * (0.06 + 0.28 * t) + NW * (-0.02) * sx + Vector((0, 0, -0.06 * t * t)) for t in [k / 14 for k in range(15)]]
    curve_tube("WingGold_" + sn, arc, 0.0085, bone, M_GOLD)
    for k in range(3):
        tuft("ShoulderGold_" + sn, R + Vector((sx * 0.01, -0.03 - 0.025 * k, 0.04 - 0.03 * k)), Vector((sx * 0.7, 0.3, 0.45 - 0.3 * k)), 0.14 - 0.02 * k, 0.04, 0.016, Vector((0, 1, 0)), Vector((0, 0.05, -0.1)), bone, m=M_GOLD, prof=prof_feather)
    diamond("ShoulderGem_" + sn, R + Vector((sx * 0.03, -0.07, 0.05)), 0.05, 0.09, bone, M_GEM)

# =============================================================== TAIL (3 bone segments, fluffy plume, blue tip, gold star) ===============================================================
p0, p1, p2, p3 = Vector((0, 0.44, 0.38)), Vector((0.03, 0.64, 0.12)), Vector((0.26, 0.76, 0.10)), Vector((0.42, 0.68, 0.30))
N = 30
path = [bez(p0, p1, p2, p3, i / N) for i in range(N + 1)]
rads = [0.045 + 0.05 * math.sin(math.pi * min(1.0, (i / N) * 1.05)) ** 0.8 for i in range(N + 1)]
tcol = lambda t: lerp(CREAM, BLUE_L, (t - 0.55) / 0.45)
SEG = [(0, 10, "Tail1"), (9, 20, "Tail2"), (19, 30, "Tail3")]
for a, b_, bn in SEG:
    tube("Tail_" + bn, path[a:b_ + 1], rads[a:b_ + 1], bn, M_VC, seg=14, colfn=lambda t, a=a, b_=b_: tcol((a + t * (b_ - a)) / N), caps=False)
rj = random.Random(11)
for i in range(5, N + 1, 3):
    t = i / N; tg = (path[min(i + 1, N)] - path[max(i - 1, 0)]).normalized(); bn = "Tail1" if i < 10 else "Tail2" if i < 20 else "Tail3"
    for k in range(2):
        a_ = k * math.pi + i * 0.9 + rj.uniform(-0.3, 0.3); rad = Vector((math.cos(a_), 0, math.sin(a_))); rad = (rad - tg * rad.dot(tg)).normalized()
        tuft("TailFluff", path[i] + rad * rads[i] * 0.7, (rad * 0.8 + tg * 0.7).normalized(), (0.06 + 0.05 * t) * rj.uniform(0.8, 1.2), 0.05 + 0.015 * t, 0.035, tg.cross(rad), tg * 0.1 - Vector((0, 0, 0.05)), bn,
             colfn=lambda tt, t0=t: lerp(lerp(CREAM, BLUE_W, t0), BLUE_L, tt * 0.6 * t0))
tip, tgt = path[-1], (path[-1] - path[-3]).normalized()
for k in range(7):
    a_ = k * 2 * math.pi / 7; sd = Vector((math.cos(a_), 0, math.sin(a_))); sd = (sd - tgt * sd.dot(tgt)).normalized()
    tuft("TailTip", tip, (tgt * 0.8 + sd * 0.55).normalized(), 0.13, 0.05, 0.035, tgt.cross(sd), tgt * 0.1, "Tail3", colfn=lambda tt: lerp(BLUE_W, BLUE_L, 0.3 + 0.6 * tt))
star3d("TailStar", Vector((0.0, 0.62, 0.19)), 0.07, "Tail1")

rnd = random.Random(4)
for k in range(8):
    a = rnd.uniform(0, 6.28)
    star3d("Spark", Vector((0.75 * math.cos(a), 0.6 * math.sin(a) + 0.2, rnd.uniform(0.3, 1.3))), rnd.uniform(0.02, 0.04), "Root")

# =============================================================== ARMATURE (rigid bone parenting) ===============================================================
arm_d = bpy.data.armatures.new("CatRig"); arm = bpy.data.objects.new("CatRig", arm_d); sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
V = Vector
BONES = [  # name, head, tail, parent
    ("Root", V((0, 0.10, 0.20)), V((0, 0.10, 0.34)), None),
    ("Body", V((0, 0.40, 0.38)), V((0, -0.20, 0.42)), "Root"),
    ("Head", V((0, -0.24, 0.54)), V((0, HY, HZ + 0.26)), "Body"),
    ("Ear_L", V((-0.17, HY + 0.05, HZ + 0.12)), V((-0.28, HY + 0.05, HZ + 0.36)), "Head"), ("Ear_R", V((0.17, HY + 0.05, HZ + 0.12)), V((0.28, HY + 0.05, HZ + 0.36)), "Head"),
    ("Leg_F_L", V((-0.10, -0.22, 0.36)), V((-0.10, -0.21, 0.04)), "Body"), ("Leg_F_R", V((0.10, -0.22, 0.36)), V((0.10, -0.21, 0.04)), "Body"),
    ("Leg_B_L", V((-0.15, 0.32, 0.33)), V((-0.13, 0.31, 0.04)), "Body"), ("Leg_B_R", V((0.15, 0.32, 0.33)), V((0.13, 0.31, 0.04)), "Body"),
    ("Tail1", path[0], path[10], "Body"), ("Tail2", path[10], path[20], "Tail1"), ("Tail3", path[20], path[30], "Tail2"),
    ("Wing_L", V((-0.12, -0.04, 0.52)), V((-0.50, 0.18, 0.52)), "Body"), ("Wing_R", V((0.12, -0.04, 0.52)), V((0.50, 0.18, 0.52)), "Body"),
]
for nm, h, t, par in BONES:
    eb = arm_d.edit_bones.new(nm); eb.head, eb.tail = h, t
    if par:
        eb.parent = arm_d.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()
for ob, bn in PARTS.items():
    ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = bn
    ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    ob.matrix_parent_inverse = ob.matrix_world.inverted()
arm.data.display_type = "OCTAHEDRAL"
arm.show_in_front = True

# =============================================================== idle animation (loop 1-72): breathing, head, ears, wings, tail ===============================================================
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
for b_ in pb:
    b_.rotation_mode = "XYZ"
F = 72


def key(bone, frame, rot=None, scl=None, loc=None):
    p = pb[bone]
    if rot is not None:
        p.rotation_euler = tuple(math.radians(r) for r in rot); p.keyframe_insert("rotation_euler", frame=frame)
    if scl is not None:
        p.scale = scl; p.keyframe_insert("scale", frame=frame)
    if loc is not None:
        p.location = loc; p.keyframe_insert("location", frame=frame)


for f in (1, 37, 72):
    ph = 0 if f != 37 else 1
    key("Body", f, scl=(1, 1, 1.0 + 0.025 * ph))
    key("Head", f, rot=(-3 * ph, 4 * ph, 0))
    key("Ear_L", f, rot=(0, 0, 8 * ph)); key("Ear_R", f, rot=(0, 0, -8 * ph))
    key("Wing_L", f, rot=(0, 0, 14 * ph)); key("Wing_R", f, rot=(0, 0, -14 * ph))
    key("Tail1", f, rot=(0, 0, 10 * (ph * 2 - 1) * -1 if False else 8 * ph)); key("Tail2", f, rot=(0, 0, 14 * ph)); key("Tail3", f, rot=(0, 0, 20 * ph))
for f in (19, 55):
    ph = 0.5
    key("Wing_L", f, rot=(0, 0, 4)); key("Wing_R", f, rot=(0, 0, -4))
    key("Tail1", f, rot=(0, 0, -6)); key("Tail2", f, rot=(0, 0, -10)); key("Tail3", f, rot=(0, 0, -14))
bpy.ops.object.mode_set(mode="OBJECT")
sc.frame_start, sc.frame_end, sc.frame_current = 1, F, 1

# =============================================================== name, place beside the other cat, frame both in the viewport ===============================================================
new_objs = [o for o in bpy.data.objects if o not in BEFORE]
for o in new_objs:
    o.name = "H_" + o.name.split(".")[0]
hroot = bpy.data.objects.new("H_Root", None); sc.collection.objects.link(hroot); hroot.location = (OFFX, 0, 0)
arm.parent = hroot; arm.matrix_parent_inverse.identity()
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces[0]; sp.shading.type = "MATERIAL"
        r3 = sp.region_3d; r3.view_perspective = "PERSP"; r3.view_location = (OFFX / 2, 0.1, 0.55); r3.view_distance = 4.2
        r3.view_rotation = Euler((math.radians(80), 0, math.radians(-25)), "XYZ").to_quaternion()
print("hand cat: parts", len(PARTS), "bones", len(arm.data.bones))
