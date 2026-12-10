"""
Angel Cat NEW (from scratch) - step 2 in Blender: imports the SDF base body (pet_angelcat_new_base.py -> AngelCat/new/cat_base.obj), then builds everything else fresh:
fur colours + soft ambient-occlusion shading, face decal (angelcat_face2.png), cat ears, swept feather wings with gold crescent, halo, neck collar + gem, fluffy tail tuft + star,
whiskers, chest / cheek fur, toe creases, sparkles. Every number comes from measuring ref/pets/image_b8820553.jpeg (cat = 1.10 m to the ear tips, 333.6 px/m):
eyes +-0.117 m, eye z 0.725, nose z 0.665, collar z ~0.52, gem z 0.425, halo centre z 1.14 (+-0.15 wide), ears from x +-0.08..0.30 (base z 0.88) to tips (+-0.25, 1.10),
wings span +-0.45 m, top edge z 0.59, swept back / up. Nothing of the older cats is reused. All new objects are prefixed "N_" under the empty "N_Root" (x offset OFFX).
Run in Blender via MCP: exec(open(path).read()).  Units metres, Z up, faces -Y.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

D = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat\new"
FACE = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat\angelcat_face2.png"
OFFX = globals().get("OFFX", 1.25)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith("N_"):
        bpy.data.objects.remove(o, do_unlink=True)
rnd = random.Random(3)
root = bpy.data.objects.new("N_Root", None); sc.collection.objects.link(root); root.location = (OFFX, 0, 0)


def lin(c):
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


CREAM, BELLY, BLUSH, PINK = (0.93, 0.87, 0.88), (0.96, 0.92, 0.93), (1.0, 0.80, 0.84), (1.0, 0.62, 0.70)
WHITE_B, SKY, BLUE, GOLD = (0.90, 0.94, 1.0), (0.66, 0.79, 1.0), (0.40, 0.58, 0.97), (1.0, 0.78, 0.28)
SHADE = (0.60, 0.56, 0.72)


def pbr(col, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new("Nm"); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(col), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(col), 1); b.inputs["Emission Strength"].default_value = emit
    return m


def vcmat():
    m = bpy.data.materials.new("NFur"); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    vc = m.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    m.node_tree.links.new(vc.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.75
    for k, v in (("Subsurface Weight", 0.12), ("Sheen Weight", 0.35)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    return m


M_FUR, M_GOLD, M_GEM, M_PINK, M_WH, M_TOE = vcmat(), pbr(GOLD, 0.28, 1.0), pbr((0.35, 0.62, 1.0), 0.1, 0.0, 0.6), pbr(PINK, 0.6), pbr((0.95, 0.93, 0.98), 0.5), pbr((0.50, 0.44, 0.62), 0.9)


def add(ob, mat=None, smooth=True):
    ob.name = "N_" + ob.name
    sc.collection.objects.link(ob); ob.parent = root
    if mat:
        ob.data.materials.append(mat)
    if smooth and ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def vcol(ob, cols):
    ca = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(cols):
        ca.data[i].color = (*lin(c), 1.0)


def mesh_from(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return bpy.data.objects.new(name, me)


# ============================================================== 1. body from the SDF base
before = set(bpy.data.objects)
bpy.ops.wm.obj_import(filepath=os.path.join(D, "cat_base.obj"))
src = next(o for o in bpy.data.objects if o not in before)
dm = src.modifiers.new("Dec", "DECIMATE"); dm.ratio = 0.16
bpy.context.view_layer.update()
me = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(src, do_unlink=True)
body = add(bpy.data.objects.new("Body", me), M_FUR)
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()) if False else None
bmb = bmesh.new(); bmb.from_mesh(me); bvh = BVHTree.FromBMesh(bmb)
tail_path = [Vector(p) for p in __import__("numpy").load(os.path.join(D, "tail_path.npy")).tolist()]


def region_color(p, n):
    x, y, z = p
    if y > 0.34 and z < 0.50 and (abs(x) > 0.05 or y > 0.45):                                   # tail: cream -> sky blue tip
        k = min(range(len(tail_path)), key=lambda i: (tail_path[i] - Vector(p)).length)
        return mix(mix(CREAM, WHITE_B, k / 12 * 1.2), SKY, (k / 12 - 0.55) * 2.0)
    if z < 0.06 and n.z < -0.2:
        return mix(CREAM, BLUSH, 0.7)                                                          # paw pads
    if z > 0.54 and y < 0.0:                                                                     # head
        return mix(CREAM, BLUSH, 0.35 if (abs(x) > 0.2 and z < 0.68 and y < -0.2) else 0.0)
    if y < -0.10 and z < 0.52:
        return BELLY                                                                              # chest / front legs
    return mix(CREAM, (0.92, 0.85, 0.87), 0.5 if y > 0.1 else 0.0)


def ao(p, n, rays=14, dist=0.14):
    n = n.normalized(); hit = 0
    t1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized(); t2 = n.cross(t1)
    for _ in range(rays):
        u, w = rnd.random(), rnd.random() * 2 * math.pi; r_ = math.sqrt(u)
        d = (t1 * math.cos(w) * r_ + t2 * math.sin(w) * r_ + n * math.sqrt(1 - u)).normalized()
        if bvh.ray_cast(p + n * 0.006, d, dist)[0] is not None:
            hit += 1
    return (1.0 - hit / rays) ** 0.8


cols = []
for v in me.vertices:
    c = region_color(tuple(v.co), v.normal)
    f = ao(v.co, v.normal) * (0.88 + 0.12 * max(0.0, min(1.0, v.co.z / 0.9)))
    cols.append(tuple(c[i] * (SHADE[i] + (1 - SHADE[i]) * f) * 0.92 for i in range(3)))
vcol(body, cols)

# ============================================================== 2. face decal (measured: eyes +-0.117, eye z 0.725)
FX, FZ, FW = 0.0, 0.704, 0.535
FH = FW * 820 / 1024
nx, nz = 72, 58
b = bmesh.new(); grid = []
for j in range(nz + 1):
    row = []
    for i in range(nx + 1):
        x, z = FX + (i / nx - 0.5) * FW, FZ + (0.5 - j / nz) * FH
        h = bvh.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
        p, nrm = (h[0], h[1]) if h[0] is not None else (Vector((x, -0.45, z)), Vector((0, -1, 0)))
        row.append(b.verts.new(p + nrm * 0.0035))
    grid.append(row)
for j in range(nz):
    for i in range(nx):
        b.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
b.verts.index_update()
uvl = b.loops.layers.uv.new("UV"); uvm = {v.index: (i / nx, 1 - j / nz) for j, rw in enumerate(grid) for i, v in enumerate(rw)}
for f_ in b.faces:
    for lp in f_.loops:
        lp[uvl].uv = uvm[lp.vert.index]
bmesh.ops.recalc_face_normals(b, faces=b.faces)
fm = bpy.data.materials.new("NFace"); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tex = fm.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(FACE, check_existing=True)
fm.node_tree.links.new(tex.outputs["Color"], fb.inputs["Base Color"]); fm.node_tree.links.new(tex.outputs["Alpha"], fb.inputs["Alpha"]); fb.inputs["Roughness"].default_value = 0.4
try:
    fm.blend_method = "BLEND"
except Exception:
    pass
add(mesh_from(b, "FaceDecal"), fm)


def curve(name, pts, radius, mat, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", radius, 4, 12
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for q, c in zip(sp.points, pts):
        q.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    return add(bpy.data.objects.new(name, cu), mat, smooth=False)


# whiskers out of the cheek pads
for sx in (-1, 1):
    for dz in (0.025, 0.0, -0.025):
        h = bvh.ray_cast(Vector((sx * 0.17, -3.0, 0.655 + dz)), Vector((0, 1, 0)))
        if h[0] is not None:
            a = h[0] + Vector((0, -0.005, 0))
            curve("Whisker", [a, a + Vector((sx * 0.08, -0.04, dz * 0.4)), a + Vector((sx * 0.17, -0.04, dz * 1.2 - 0.01)), a + Vector((sx * 0.28, -0.025, dz * 2.2 - 0.03))], 0.0014, M_WH)


# ============================================================== 3. ears (cat: wide base, pointed, leaning out a little)
def ear(name, sx, A, B, T, cup, thick, mat, vcols=None):
    b = bmesh.new()
    pa, pb, pt = Vector(A), Vector(B), Vector(T)
    N = 8; vs = {}
    for i in range(N + 1):
        for j in range(N + 1 - i):
            u, w = i / N, j / N
            p = pa * (1 - u - w) + pb * u + pt * w
            p.y -= cup * (1 - (2 * u - 1) ** 2 * 0.0) * (1 - w) ** 0.5 * 0.0
            vs[(i, j)] = b.verts.new(p + Vector((0, -cup * math.sin(math.pi * u) * (1 - w) * 0.6, 0)))
    for i in range(N):
        for j in range(N - i):
            b.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i, j + 1)]))
            if j < N - i - 1:
                b.faces.new((vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
    bmesh.ops.solidify(b, geom=list(b.faces), thickness=thick)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    ob = mesh_from(b, name); add(ob, mat)
    md = ob.modifiers.new("S", "SUBSURF"); md.levels = 1
    if vcols:
        vcol(ob, [vcols(v.co) for v in ob.data.vertices])
    return ob


for sx in (-1, 1):
    A, B, T = (sx * 0.07, -0.20, 0.87), (sx * 0.31, -0.18, 0.84), (sx * 0.255, -0.21, 1.10)
    ear("Ear", sx, A, B, T, 0.035, 0.022, M_FUR, vcols=lambda p: mix(CREAM, (0.97, 0.9, 0.91), (p.z - 0.85) / 0.25))
    Ai, Bi, Ti = (sx * 0.105, -0.245, 0.885), (sx * 0.285, -0.235, 0.86), (sx * 0.250, -0.25, 1.065)
    ear("EarIn", sx, Ai, Bi, Ti, 0.03, 0.008, M_FUR, vcols=lambda p: mix(PINK, (1.0, 0.82, 0.86), (p.z - 0.88) / 0.2))
    for k in range(3):                                                                                           # inner ear fur tufts
        base = Vector((sx * (0.12 + 0.025 * k), -0.255, 0.89 + 0.02 * k))
        curve("EarFur", [base, base + Vector((-sx * 0.015, -0.03, 0.03)), base + Vector((-sx * 0.03, -0.045, 0.045))], 0.006, M_WH)


# ============================================================== 4. wings: swept back + up, 3 rows of leaf feathers, gold crescent on the top edge
def feather(name, base, d, n, L, W, curl, c0, c1, row_t0):
    d = d.normalized(); n = (n - d * n.dot(d)).normalized(); w = n.cross(d).normalized()
    b = bmesh.new(); rows = []
    for i in range(9):
        t = i / 8; c = base + d * (L * t) + n * (curl * L * t * t)
        hw = W * math.sin(math.pi * min(1.0, t * 0.92 + 0.08)) ** 0.7 * (1 - 0.25 * t)
        rows.append([b.verts.new(c - w * hw), b.verts.new(c + n * 0.004), b.verts.new(c + w * hw)])
    for a_, b_ in zip(rows, rows[1:]):
        b.faces.new((a_[0], a_[1], b_[1], b_[0])); b.faces.new((a_[1], a_[2], b_[2], b_[1]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    ob = mesh_from(b, name); add(ob, M_FUR)
    vcol(ob, [mix(c0, c1, (i // 3) / 8 * 1.1 - row_t0) for i in range(len(ob.data.vertices))])
    return ob


for sx in (-1, 1):
    R = Vector((sx * 0.17, -0.02, 0.55))
    Dt = Vector((sx * 0.30, 0.80, 0.52)).normalized(); Dm = Vector((sx * 0.72, 0.55, 0.05)).normalized(); Db = Vector((sx * 0.95, 0.15, -0.32)).normalized()
    nfan = ((Dt - Dm).cross(Db - Dm)).normalized()
    if nfan.y > 0:
        nfan = -nfan
    rows = ((7, 0.42, 0.27, 0.062, 0.0, "prim", 0.20), (7, 0.30, 0.20, 0.056, 0.014, "sec", 0.30), (7, 0.20, 0.13, 0.046, 0.028, "cov", 0.55))
    for cnt, l0, l1, wd, off, rn, t0 in rows:
        for i in range(cnt):
            u = i / (cnt - 1)
            d = (Dt * (1 - u) + Db * u) if u < 0.5 else (Dm * (2 - 2 * u) + Db * (2 * u - 1))
            d = (Dt * (1 - 2 * u) + Dm * 2 * u).normalized() if u < 0.5 else (Dm * (2 - 2 * u) + Db * (2 * u - 1)).normalized()
            L = l0 + (l1 - l0) * abs(u - 0.4) * 1.2
            feather("Feather" + rn, R + d * 0.03 + nfan * off, d, nfan, L, wd, 0.10, (0.96, 0.92, 0.94), SKY if rn != "cov" else WHITE_B, t0)
    arc = [R + ((Dt * (1 - k / 14) + Dm * (k / 14)).normalized() * (0.05 + 0.30 * k / 14)) + nfan * (-0.02) for k in range(15)]
    curve("WingGold", arc, 0.0085, M_GOLD)
    for k in range(3):                                                                                                  # gold shoulder plumes
        d = (Dt * (0.9 - 0.25 * k) + Dm * 0.1 * k + Vector((0, 0, 0.2))).normalized()
        feather("ShoulderGold", R + Vector((sx * 0.01, -0.02 - 0.02 * k, 0.04)), d, nfan, 0.13 - 0.02 * k, 0.026, 0.1, GOLD, GOLD, 0.0)
    b = bmesh.new()
    top, bot = b.verts.new((0, 0, 0.045)), b.verts.new((0, 0, -0.045))
    mid = [b.verts.new((0.025 * math.cos(a), 0.007 * math.sin(a), 0.004)) for a in [k * math.pi / 2 for k in range(4)]]
    for i in range(4):
        b.faces.new((top, mid[i], mid[(i + 1) % 4])); b.faces.new((bot, mid[(i + 1) % 4], mid[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    g = add(mesh_from(b, "ShoulderGem"), M_GEM, smooth=False); g.location = R + Vector((sx * 0.02, -0.07, 0.03))

# ============================================================== 5. halo, collar + gem, stars
hp = Vector((0, -0.20, 1.15))
ring = lambda rx, ry, tilt, n=72: [Vector((rx * math.cos(a), ry * math.sin(a) * math.cos(tilt), ry * math.sin(a) * math.sin(tilt))) for a in [i * 2 * math.pi / n for i in range(n)]]
curve("Halo", [hp + q for q in ring(0.15, 0.13, math.radians(-14))], 0.012, M_GOLD, True)
curve("Halo2", [hp + Vector((0, 0, 0.025)) + q for q in ring(0.12, 0.105, math.radians(-22))], 0.008, M_GOLD, True)


def star(name, c, size, mat=None, depth=0.34):
    b = bmesh.new()
    tips = [b.verts.new((size * math.cos(a), 0, size * math.sin(a))) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    inn = [b.verts.new((size * 0.36 * math.cos(a), 0, size * 0.36 * math.sin(a))) for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
    r8 = [tips[0], inn[0], tips[1], inn[1], tips[2], inn[2], tips[3], inn[3]]
    f_, bk = b.verts.new((0, -size * depth, 0)), b.verts.new((0, size * depth, 0))
    for i in range(8):
        b.faces.new((r8[i], r8[(i + 1) % 8], f_)); b.faces.new((r8[(i + 1) % 8], r8[i], bk))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    ob = add(mesh_from(b, name), mat or M_GOLD, smooth=False); ob.location = c
    return ob


star("HaloStar", hp + Vector((0, -0.005, 0.005)), 0.10)
star("HaloStar2", hp + Vector((0.20, -0.01, 0.05)), 0.035)
ring_pts = []
for i in range(72):
    a = 2 * math.pi * i / 72
    ring_pts.append(Vector((0.185 * math.sin(a), -0.20 + 0.165 * math.cos(a), 0.50 + 0.025 * math.cos(a))))
curve("Collar", ring_pts, 0.015, M_GOLD, True)
gh = bvh.ray_cast(Vector((0, -3.0, 0.425)), Vector((0, 1, 0)))
gc = (gh[0] if gh[0] else Vector((0, -0.36, 0.425))) + Vector((0, -0.02, 0))
for nm, w, h, mt, dy in (("PendantPlate", 0.085, 0.140, M_GOLD, 0.006), ("Gem", 0.058, 0.098, M_GEM, -0.012)):
    b = bmesh.new()
    top, bot = b.verts.new((0, 0, h / 2)), b.verts.new((0, 0, -h / 2))
    mid = [b.verts.new((w / 2 * math.cos(a), w * 0.2 * math.sin(a), h * 0.06)) for a in [k * math.pi / 2 for k in range(4)]]
    for i in range(4):
        b.faces.new((top, mid[i], mid[(i + 1) % 4])); b.faces.new((bot, mid[(i + 1) % 4], mid[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    add(mesh_from(b, nm), mt, smooth=False).location = gc + Vector((0, dy, 0))


# ============================================================== 6. fur: tufts on the chest, cheeks and the tail
def tuft(name, p, d, L, W, T, side, bend, c0, c1, N=7, seg=7):
    d = d.normalized(); b = bmesh.new(); rings = []
    for i in range(N + 1):
        t = i / N; c = p + d * (L * t) + bend * (L * t * t)
        tg = (d + bend * 2 * t).normalized(); wv = side - tg * side.dot(tg)
        wv = wv.normalized() if wv.length > 1e-5 else tg.cross(Vector((0, 0, 1))).normalized(); tv = tg.cross(wv).normalized()
        pr = math.sqrt(max(0.0, 1 - t ** 2.6)) * min(1.0, (t + 0.2) / 0.38)
        rings.append([b.verts.new(c + wv * (math.cos(a) * max(1e-4, W * pr)) + tv * (math.sin(a) * max(1e-4, T * pr ** 0.8))) for a in [k * 2 * math.pi / seg for k in range(seg)]])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg):
            b.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    ob = mesh_from(b, name); add(ob, M_FUR)
    vcol(ob, [mix(c0, c1, ((i // seg) / N)) for i in range(len(ob.data.vertices))])
    return ob


for fx in (-0.12, -0.06, 0.0, 0.06, 0.12):                                                                              # chest ruff under the collar
    for zz in (0.38, 0.30):
        h = bvh.ray_cast(Vector((fx, -3.0, zz)), Vector((0, 1, 0)))
        if h[0] is not None:
            tuft("ChestFur", h[0], Vector((fx * 2.2, -0.25, -1.0)), 0.11, 0.045, 0.010, Vector((1, 0, 0)), Vector((0, -0.08, -0.04)), BELLY, CREAM)
for sx in (-1, 1):                                                                                                      # cheek ruff: pointed tufts out and down at the cheeks
    for k, zz in enumerate((0.69, 0.645, 0.60)):
        h = bvh.ray_cast(Vector((sx * 2.0, -0.22, zz)), Vector((-sx, 0, 0)))
        if h[0] is not None:
            tuft("CheekFur", h[0] - Vector((sx * 0.02, 0, 0)), Vector((sx * 0.9, -0.12, -0.45 - 0.12 * k)), 0.09 + 0.015 * k, 0.04, 0.025, Vector((0, 1, 0.3)), Vector((sx * 0.04, 0.15, -0.15)), CREAM, BELLY)
for i in range(3, 13, 2):                                                                                               # tail fluff + blue tip
    t = i / 12; tg = (tail_path[min(i + 1, 12)] - tail_path[max(i - 1, 0)]).normalized()
    for k in range(2):
        a_ = k * math.pi + i * 0.9; rad = Vector((math.cos(a_), 0, math.sin(a_))); rad = (rad - tg * rad.dot(tg)).normalized()
        tuft("TailFur", tail_path[i] + rad * 0.06, (rad * 0.8 + tg * 0.7).normalized(), 0.06 + 0.05 * t, 0.045 + 0.015 * t, 0.03, tg.cross(rad), tg * 0.08 - Vector((0, 0, 0.04)),
             mix(mix(CREAM, WHITE_B, t), SKY, t * 0.4), mix(WHITE_B, SKY, 0.4 + 0.5 * t))
tip, tgd = tail_path[-1], (tail_path[-1] - tail_path[-3]).normalized()
for k in range(7):
    a_ = k * 2 * math.pi / 7; sd = Vector((math.cos(a_), 0, math.sin(a_))); sd = (sd - tgd * sd.dot(tgd)).normalized()
    tuft("TailTip", tip, (tgd * 0.8 + sd * 0.55).normalized(), 0.12, 0.045, 0.03, tgd.cross(sd), tgd * 0.08, WHITE_B, SKY)
star("TailStar", Vector((0.04, 0.49, 0.19)), 0.065)

# ============================================================== 7. toe creases + sparkles
pp = [v.co.copy() for v in me.vertices if v.co.z < 0.07]
cl = []
for q in pp:
    for c in cl:
        if (c[0] - q).xy.length < 0.15:
            c.append(q); break
    else:
        cl.append([q])
for c in cl:
    if len(c) < 12:
        continue
    cx = sum(q.x for q in c) / len(c); ymin = min(q.y for q in c); zmin = min(q.z for q in c)
    for dx in (-0.03, 0.03):
        pts = []
        for k in range(6):
            zz = zmin + 0.012 + 0.06 * k / 5
            h = bvh.ray_cast(Vector((cx + dx * (1 + 0.25 * k / 5), ymin - 0.25, zz)), Vector((0, 1, 0)), 0.6)
            if h[0] is not None:
                pts.append(h[0] + h[1] * 0.004)
        if len(pts) >= 3:
            curve("ToeGap", pts, 0.0055, M_TOE)
for k in range(9):
    a = rnd.uniform(0, 6.28)
    star("Spark", Vector((0.7 * math.cos(a), 0.55 * math.sin(a) + 0.1, rnd.uniform(0.25, 1.25))), rnd.uniform(0.02, 0.04))

for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces[0]
        sp.shading.type = "MATERIAL"
print("new cat built: objects", len([o for o in bpy.data.objects if o.name.startswith("N_")]), "body verts", len(me.vertices))
