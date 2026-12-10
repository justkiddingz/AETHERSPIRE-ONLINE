"""
Angel Cat v5 - body from TripoSG (image->shape, MIT, run locally in C:\\Users\\taego\\TripoSG_work from the reference crop of ref/pets/pets_1.png),
then cleaned and finished in Blender: pick the clean shell, normalise (1.1 m tall, feet on Z=0, faces -Y), subdivide, paint colours by region
(cream body, blue-tipped wings / tail, pink inner ears), painted anime face decal (pet_angelcat_face_tex.py), clean gold halo, collar + gem, bow + ribbons, stars.
Run in Blender via MCP: exec(open(path).read()).  Renders to Assets/Blender/AngelCat/*.png (EEVEE).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

GLB = r"C:\Users\taego\TripoSG_work\TripoSG\output_cat.glb"
OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat"
FACE = os.path.join(OUT, "angelcat_face.png")
YAW = 35.0
sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for blk in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images):
    for it in list(blk):
        if it.users == 0:
            blk.remove(it)


def lin(c):
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(len(a)))


CREAM = (1.0, 0.95, 0.955)
BLUE_L = (0.66, 0.79, 1.0)
BLUE = (0.40, 0.58, 0.97)
PINK = (1.0, 0.64, 0.72)
GOLD_C = (1.0, 0.78, 0.28)

# ---------------------------------------------------------------- 1. body from the TripoSG glb
bpy.ops.import_scene.gltf(filepath=GLB)
src = [o for o in bpy.data.objects if o.type == "MESH"][0]
bm = bmesh.new(); bm.from_mesh(src.data); bm.verts.ensure_lookup_table()
seen, comps = set(), []
for v in bm.verts:
    if v.index in seen:
        continue
    st, cur = [v], []
    seen.add(v.index)
    while st:
        a = st.pop(); cur.append(a)
        for e in a.link_edges:
            o = e.other_vert(a)
            if o.index not in seen:
                seen.add(o.index); st.append(o)
    comps.append(cur)
comps.sort(key=len, reverse=True)
keep = {v.index for v in comps[1]}            # the clean smooth shell (0 = noisy twin, 2/3 = broken halo bits)
bmesh.ops.delete(bm, geom=[bm.verts[j] for j in range(len(bm.verts)) if j not in keep], context="VERTS")
bm.transform(src.matrix_world)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
H = max(v.co.z for v in bm.verts) - min(v.co.z for v in bm.verts)
bm.transform(Matrix.Scale(1.10 / H, 4))
bm.transform(Matrix.Rotation(math.radians(YAW), 4, "Z"))
zmin = min(v.co.z for v in bm.verts); xs = [v.co.x for v in bm.verts]
bm.transform(Matrix.Translation((-(max(xs) + min(xs)) / 2, 0, -zmin)))
me0 = bpy.data.meshes.new("b0"); bm.to_mesh(me0); bm.free()
bpy.data.objects.remove(src, do_unlink=True)
tmp = bpy.data.objects.new("tmp", me0); sc.collection.objects.link(tmp)
tmp.modifiers.new("S", "SUBSURF").levels = 1
bpy.context.view_layer.update()
me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(tmp, do_unlink=True)
me.name = "CatBody"
root = bpy.data.objects.new("AngelCat", None); sc.collection.objects.link(root)
body = bpy.data.objects.new("CatBody", me); sc.collection.objects.link(body); body.parent = root
for p in me.polygons:
    p.use_smooth = True

# ---------------------------------------------------------------- 2. colours by region (detailed paint map)
REGION_MAP = globals().get("REGION_MAP", False)
HX = -0.03                                    # head centre line (the head is tilted a little)
CREAM = (1.0, 0.94, 0.94)
BELLY = (1.0, 0.975, 0.975)
BACKC = (0.985, 0.90, 0.915)
BLUSH = (1.0, 0.82, 0.86)
BLUE_W = (0.86, 0.92, 1.0)
GOLD_W = (1.0, 0.80, 0.34)
DEBUG = {"head": (0.95, 0.85, 0.55), "face": (1.0, 0.55, 0.55), "cheek": (1.0, 0.7, 0.9), "ear": (1.0, 0.3, 0.6), "neck": (0.6, 0.9, 0.6),
         "chest": (0.4, 0.8, 1.0), "foreleg": (0.3, 0.5, 1.0), "paw": (0.2, 0.2, 0.9), "body": (0.85, 0.85, 0.85), "haunch": (0.8, 0.6, 0.3),
         "hindpaw": (0.6, 0.4, 0.1), "tail": (0.6, 0.3, 0.9), "wing_cov": (0.7, 1.0, 0.7), "wing_mid": (0.3, 0.9, 0.5), "wing_tip": (0.0, 0.6, 0.2),
         "wing_gold": (1.0, 0.85, 0.0), "shoulder": (0.9, 0.6, 0.0)}


def classify(p, n, wing_zmax):
    x, y, z = p.x, p.y, p.z
    sh = Vector((0.16 if x > 0 else -0.16, 0.10, 0.58))
    # --- wings: sheets out to the sides at shoulder height, behind the chest
    if abs(x) > 0.20 and 0.38 < z < 0.82 and y > -0.10:
        d = (Vector((abs(x), y, z)) - Vector((0.16, 0.10, 0.58))).length
        key = (1 if x > 0 else -1, int(d / 0.05))
        if d < 0.14:
            return "shoulder", d
        if z >= wing_zmax.get(key, 9) - 0.028 and 0.14 < d < 0.46:
            return "wing_gold", d
        return ("wing_cov" if d < 0.26 else "wing_mid" if d < 0.40 else "wing_tip"), d
    # --- tail: far behind the body
    if y > 0.14 and z < 0.55:
        return "tail", (y - 0.14) / 0.2
    # --- head and its parts
    if z > 0.58:
        if z > 0.80 and abs(x - HX) > 0.09 and n.y < 0.2 and z > 0.80 + 0.35 * max(0.0, 0.14 - abs(x - HX)) * 0 :
            return "ear", z
        if z < 0.68 and abs(x - HX) > 0.17:
            return "cheek", 0
        if y < -0.17 and z < 0.74 and abs(x - HX) < 0.17:
            return "face", 0
        if z < 0.56 + 0.06:
            return "neck", 0
        return "head", 0
    if z > 0.50:
        return "neck", 0
    # --- body
    if z < 0.065 and y < 0.0:
        return "paw", 0
    if z < 0.06 and y >= 0.0:
        return "hindpaw", 0
    if y < -0.06 and abs(x) < 0.21 and z < 0.50:
        if abs(x - HX) < 0.11 and z > 0.27:
            return "chest", 0
        return "foreleg", 0
    if abs(x) > 0.17 and z < 0.36 and y > -0.10:
        return "haunch", 0
    return "body", 0


def paint(reg, d, p, n):
    if reg == "head":
        return lerp(CREAM, BLUSH, 0.25 if (z_ := p.z) > 0.86 and abs(p.x - HX) < 0.05 else 0.0)
    if reg == "face":
        return BELLY
    if reg == "cheek":
        return lerp(CREAM, BLUSH, 0.35)
    if reg == "ear":
        return lerp(PINK, CREAM, (p.z - 0.92) / 0.2)
    if reg == "neck":
        return BELLY
    if reg == "chest":
        return BELLY
    if reg == "foreleg":
        return lerp(CREAM, BELLY, 0.5)
    if reg == "paw":
        return lerp(CREAM, BLUSH, 0.6 if n.y < -0.4 and p.z < 0.035 else 0.15)
    if reg == "hindpaw":
        return CREAM
    if reg == "haunch":
        return CREAM
    if reg == "tail":
        return lerp(lerp(CREAM, BLUE_W, d * 1.2), BLUE_L, (d - 0.45) * 1.8)
    if reg == "shoulder":
        return lerp(GOLD_W, CREAM, d / 0.14)
    if reg == "wing_gold":
        return lerp(GOLD_W, lerp(GOLD_W, BLUE_W, 0.5), (d - 0.14) / 0.32)
    if reg.startswith("wing_") and reg != "wing_gold":
        th = math.degrees(math.atan2(p.z - 0.58, abs(p.x) - 0.16))
        band = 0.06 if int((th + 90) / 9) % 2 else -0.03          # alternating feather bands
        if reg == "wing_cov":
            c = lerp(CREAM, BLUE_W, (d - 0.14) / 0.12)
        elif reg == "wing_mid":
            c = lerp(BLUE_W, BLUE_L, (d - 0.26) / 0.14)
        else:
            c = lerp(BLUE_L, BLUE, (d - 0.40) / 0.22)
        return lerp(c, BLUE_L if reg != "wing_cov" else BLUE_W, max(0.0, band))
    return lerp(CREAM, BACKC, 0.5 if p.y > 0.0 else 0.0)


# wing leading edge: highest z per (side, distance band)
wing_zmax = {}
for v in me.vertices:
    p = v.co
    if abs(p.x) > 0.20 and 0.38 < p.z < 0.82 and p.y > -0.10:
        d = (Vector((abs(p.x), p.y, p.z)) - Vector((0.16, 0.10, 0.58))).length
        k = (1 if p.x > 0 else -1, int(d / 0.05))
        wing_zmax[k] = max(wing_zmax.get(k, -9), p.z)
ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
counts = {}
gold_pts = {1: [], -1: []}
tail_pts_all = []
for v in me.vertices:
    reg, d = classify(v.co, v.normal, wing_zmax)
    counts[reg] = counts.get(reg, 0) + 1
    if reg == "wing_gold":
        gold_pts[1 if v.co.x > 0 else -1].append(v.co.copy())
    if reg == "tail":
        tail_pts_all.append(v.co.copy())
    c = DEBUG[reg] if REGION_MAP else paint(reg, d, v.co, v.normal)
    ca.data[v.index].color = (*lin(c), 1.0)
print("regions", counts)


def mat_fur():
    m = bpy.data.materials.new("Fur"); m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    for k, val in (("Subsurface Weight", 0.15), ("Sheen Weight", 0.4)):
        if k in b.inputs:
            b.inputs[k].default_value = val
    return m


def mat(col, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(col), 1); b.inputs["Emission Strength"].default_value = emit
    return m


M_FUR, M_GOLD, M_GEM, M_BLUE = mat_fur(), mat(GOLD_C, 0.28, 1.0), mat((0.35, 0.62, 1.0), 0.1, 0.0, 0.6), mat(BLUE, 0.5)
body.data.materials.append(M_FUR)

bmb = bmesh.new(); bmb.from_mesh(me)
bvh = BVHTree.FromBMesh(bmb)


def surf_front(x, z, y0=-3.0):
    h = bvh.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))
    return (h[0], h[1]) if h[0] is not None else (None, None)


def link(ob, m=None, smooth=True):
    sc.collection.objects.link(ob)
    ob.parent = root
    if m:
        ob.data.materials.append(m)
    if smooth and ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def curve_tube(name, pts, radius, m, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", radius, 4, 12
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for q, c in zip(sp.points, pts):
        q.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu); sc.collection.objects.link(ob)
    ob.data.materials.append(m); ob.parent = root
    return ob


def star3d(name, c, size, m=None):
    b = bmesh.new()
    tips = [b.verts.new((size * math.cos(a), 0, size * math.sin(a))) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    inn = [b.verts.new((size * 0.36 * math.cos(a), 0, size * 0.36 * math.sin(a))) for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
    r8 = [tips[0], inn[0], tips[1], inn[1], tips[2], inn[2], tips[3], inn[3]]
    f_, bk = b.verts.new((0, -size * 0.34, 0)), b.verts.new((0, size * 0.34, 0))
    for i in range(8):
        b.faces.new((r8[i], r8[(i + 1) % 8], f_)); b.faces.new((r8[(i + 1) % 8], r8[i], bk))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mm = bpy.data.meshes.new(name); b.to_mesh(mm); b.free()
    ob = bpy.data.objects.new(name, mm); link(ob, m or M_GOLD, smooth=False); ob.location = c
    return ob


def diamond(name, c, w, h, m):
    b = bmesh.new()
    top, bot = b.verts.new((0, 0, h / 2)), b.verts.new((0, 0, -h / 2))
    mid = [b.verts.new((w / 2 * math.cos(a), w * 0.2 * math.sin(a), h * 0.06)) for a in [k * math.pi / 2 for k in range(4)]]
    for i in range(4):
        b.faces.new((top, mid[i], mid[(i + 1) % 4])); b.faces.new((bot, mid[(i + 1) % 4], mid[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mm = bpy.data.meshes.new(name); b.to_mesh(mm); b.free()
    ob = bpy.data.objects.new(name, mm); link(ob, m, smooth=False); ob.location = c
    return ob


def ribbon(name, pts, hw, side, m, taper=0.5):
    b = bmesh.new(); prev = None; n = len(pts)
    for i, q in enumerate(pts):
        t = i / (n - 1); w = hw * (1 - taper * t * t); sd = side(t)
        a_, b_ = b.verts.new(q - sd * w), b.verts.new(q + sd * w)
        if prev:
            b.faces.new((prev[0], prev[1], b_, a_))
        prev = (a_, b_)
    bmesh.ops.solidify(b, geom=list(b.faces), thickness=0.006)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mm = bpy.data.meshes.new(name); b.to_mesh(mm); b.free()
    return link(bpy.data.objects.new(name, mm), m)


# ---------------------------------------------------------------- 3. face decal (grid raycast onto the head, tilted with the head)
FX, FZ, FW, FH, TILT = -0.02, 0.69, 0.50, 0.40, -15.0
nx, nz = 60, 48
b = bmesh.new(); grid = []
ca_, sa_ = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
for j in range(nz + 1):
    row = []
    for i in range(nx + 1):
        u, w = (i / nx - 0.5) * FW, (0.5 - j / nz) * FH
        x, z = FX + u * ca_ - w * sa_, FZ + u * sa_ + w * ca_
        p, nrm = surf_front(x, z)
        if p is None:
            p, nrm = Vector((x, -0.3, z)), Vector((0, -1, 0))
        row.append(b.verts.new(p + nrm * 0.003))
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
mf = bpy.data.meshes.new("FaceDecal"); b.to_mesh(mf); b.free()
fm = bpy.data.materials.new("FaceM"); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tex = fm.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(FACE)
fm.node_tree.links.new(tex.outputs["Color"], fb.inputs["Base Color"]); fm.node_tree.links.new(tex.outputs["Alpha"], fb.inputs["Alpha"])
fm.node_tree.links.new(tex.outputs["Color"], fb.inputs["Emission Color"]); fb.inputs["Emission Strength"].default_value = 0.35
fb.inputs["Roughness"].default_value = 0.4
try:
    fm.blend_method = "BLEND"
except Exception:
    pass
link(bpy.data.objects.new("FaceDecal", mf), fm)

for sx in (-1, 1):
    for dz in (0.03, 0.0, -0.03):
        p_, n_ = surf_front(FX + sx * 0.17, 0.64 + dz)
        if p_ is None:
            continue
        a = p_ + Vector((0, -0.006, 0))
        curve_tube("Whisker", [a, a + Vector((sx * 0.1, -0.05, dz * 0.4)), a + Vector((sx * 0.22, -0.05, dz * 1.2 - 0.01)), a + Vector((sx * 0.34, -0.03, dz * 2.2 - 0.03))], 0.0016, mat((0.95, 0.93, 0.98), 0.5))

# ---------------------------------------------------------------- 4. halo, collar, gem, bow, tail star
head_top = bvh.ray_cast(Vector((FX, -0.02, 3.0)), Vector((0, 0, -1)))
hz = (head_top[0].z if head_top[0] else 1.0) + 0.10
hp = Vector((FX, -0.02, max(hz, 1.13)))
ring = lambda rx, ry, tilt, n=72: [Vector((rx * math.cos(a), ry * math.sin(a) * math.cos(tilt), ry * math.sin(a) * math.sin(tilt))) for a in [i * 2 * math.pi / n for i in range(n)]]
curve_tube("Halo", [hp + q for q in ring(0.17, 0.15, math.radians(-14))], 0.014, M_GOLD, True)
curve_tube("Halo2", [hp + Vector((0, 0, 0.03)) + q for q in ring(0.14, 0.125, math.radians(-22))], 0.009, M_GOLD, True)
star3d("HaloStar", hp + Vector((0, -0.01, 0.01)), 0.11)
star3d("HaloStar2", hp + Vector((0.21, -0.02, 0.06)), 0.04)


def ring_on_body(z, off, n=72):
    c = Vector((0, 0.02, z))
    rad, dirs = [], []
    for i in range(n):
        a_ = 2 * math.pi * i / n
        dv = Vector((math.sin(a_), math.cos(a_), 0))
        h = bvh.ray_cast(c + dv * 2.0, -dv)
        rad.append((h[0] - c).length if h[0] is not None else 0.2)
        dirs.append(dv)
    srt = sorted(rad); med = srt[len(srt) // 2]
    rad = [min(r, med * 1.1) for r in rad]
    k = 6
    sm = [sum(rad[(i + j) % n] for j in range(-k, k + 1)) / (2 * k + 1) for i in range(n)]
    return [c + dirs[i] * (sm[i] + off) for i in range(n)]


curve_tube("Collar", ring_on_body(0.49, 0.045), 0.017, M_GOLD, True)
pp, pn = surf_front(0.0, 0.43)
gc = (pp if pp else Vector((0, -0.25, 0.43))) + Vector((0, -0.02, 0))
diamond("PendantPlate", gc + Vector((0, 0.006, 0)), 0.15, 0.19, M_GOLD)
diamond("Gem", gc + Vector((0, -0.012, 0)), 0.10, 0.13, M_GEM)
hb = bvh.ray_cast(Vector((0, 3.0, 0.46)), Vector((0, -1, 0)))
bow = (hb[0] if hb[0] else Vector((0, 0.3, 0.46))) + Vector((0, 0.012, 0))
for sx in (-1, 1):
    pts = [bow + Vector((sx * (0.02 + 0.10 * t), 0.02 * t, 0.045 * math.sin(math.pi * t))) for t in [k / 6 for k in range(7)]]
    ribbon("BowLoop", pts, 0.035, lambda t: Vector((0, 0, 1)), M_BLUE, 0.2)
    rp = [bow + Vector((sx * (0.03 + 0.10 * t + 0.03 * math.sin(t * 5)), 0.01 + 0.12 * t, -0.02 - 0.46 * t)) for t in [k / 12 for k in range(13)]]
    ribbon("BackRibbon", rp, 0.032, lambda t: Vector((1.0, 0.25 + 0.4 * math.sin(t * 5), 0)).normalized(), M_BLUE, 0.5)
star3d("BowStar", bow + Vector((0, 0.03, 0.0)), 0.06)
tail_pts = [v.co for v in me.vertices if v.co.y > 0.30 and v.co.z < 0.45]
if tail_pts:
    tp = max(tail_pts, key=lambda q: q.y)
    star3d("TailStar", Vector((tp.x, tp.y - 0.05, tp.z + 0.08)), 0.09)
rnd = random.Random(4)
for k in range(8):
    a = rnd.uniform(0, 6.28)
    star3d("Spark", Vector((0.75 * math.cos(a), 0.6 * math.sin(a), rnd.uniform(0.3, 1.3))), rnd.uniform(0.02, 0.04))


# ---------------------------------------------------------------- 4b. extra detail: fluffy tufts, gold wing trim, long ribbons
def prof_fur(t):
    return math.sqrt(max(0.0, 1 - t ** 2.6)) * min(1.0, (t + 0.2) / 0.38)


def tuft(name, p, d, L, W, T, side, bend, colfn=None, N=8, seg=8, m=None):
    d = d.normalized()
    b = bmesh.new(); rings, cols = [], []
    for i in range(N + 1):
        t = i / N
        c = p + d * (L * t) + bend * (L * t * t)
        tg = (d + bend * (2 * t)).normalized()
        wv = side - tg * side.dot(tg)
        wv = wv.normalized() if wv.length > 1e-5 else tg.cross(Vector((0, 0, 1))).normalized()
        tv = tg.cross(wv).normalized()
        pr = prof_fur(t)
        rx, ry = max(1e-4, W * pr), max(1e-4, T * (pr ** 0.8))
        rings.append([b.verts.new(c + wv * (math.cos(a) * rx) + tv * (math.sin(a) * ry)) for a in [k * 2 * math.pi / seg for k in range(seg)]])
        cols += [colfn(t) if colfn else CREAM] * seg
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg):
            b.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mm = bpy.data.meshes.new(name); b.to_mesh(mm); b.free()
    ob = link(bpy.data.objects.new(name, mm), m or M_FUR)
    if m is None:
        cat_ = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for i in range(len(ob.data.vertices)):
            cat_.data[i].color = (*lin(cols[min(i, len(cols) - 1)]), 1.0)
    return ob


# --- fluffy tail plume along the tail's own path
if tail_pts_all:
    ymin_, ymax_ = 0.14, max(q.y for q in tail_pts_all)
    path = []
    for i in range(8):
        lo, hi = ymin_ + (ymax_ - ymin_) * i / 8, ymin_ + (ymax_ - ymin_) * (i + 1) / 8
        sl = [q for q in tail_pts_all if lo <= q.y <= hi]
        if sl:
            path.append(sum(sl, Vector()) / len(sl))
    for i, c in enumerate(path):
        t = i / max(1, len(path) - 1)
        tg = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() if len(path) > 1 else Vector((0, 1, 0))
        for k in range(5):
            a_ = k * 2 * math.pi / 5 + i * 0.7
            rad = (Vector((math.cos(a_), 0, math.sin(a_))))
            rad = (rad - tg * rad.dot(tg)).normalized()
            tuft("TailFluff", c + rad * 0.045, (rad * 0.8 + tg * 0.7).normalized(), 0.12 + 0.07 * t, 0.06 + 0.02 * t, 0.045, tg.cross(rad), tg * 0.1 - Vector((0, 0, 0.05)),
                 colfn=lambda tt, t0=t: lerp(lerp(CREAM, BLUE_W, t0), BLUE_L, tt * 0.6 * t0))
    tipc = path[-1]
    tgt = (path[-1] - path[-3]).normalized() if len(path) > 2 else Vector((0, 1, 0))
    for k in range(10):
        a_ = k * 2 * math.pi / 10
        sd = Vector((math.cos(a_), 0, math.sin(a_)))
        sd = (sd - tgt * sd.dot(tgt)).normalized()
        tuft("TailTip", tipc, (tgt * 0.8 + sd * 0.55).normalized(), 0.20, 0.07, 0.05, tgt.cross(sd), tgt * 0.1, colfn=lambda tt: lerp(BLUE_W, BLUE_L, 0.3 + 0.6 * tt))

# --- chest bib + cheek ruff + ear tufts
for k, fx in enumerate((-0.12, -0.06, 0.0, 0.06, 0.12)):
    for row, zz in enumerate((0.47, 0.40)):
        p_, n_ = surf_front(fx + 0.01 * row, zz)
        if p_ is not None:
            tuft("Bib", p_, Vector((fx * 1.5, -0.35, -1.0)), 0.085, 0.032, 0.02, Vector((1, 0, 0)), Vector((0, -0.1, -0.05)), colfn=lambda tt: lerp(BELLY, CREAM, tt))
for sx in (-1, 1):
    for k, zz in enumerate((0.74, 0.67, 0.61)):
        h = bvh.ray_cast(Vector((sx * 2.0 + HX, -0.04, zz)), Vector((-sx, 0, 0)))
        if h[0] is not None:
            tuft("Ruff", h[0], Vector((sx * 0.8, -0.2, -0.45 - 0.1 * k)), 0.10 + 0.02 * k, 0.045, 0.025, Vector((0, 1, 0.3)), Vector((sx * 0.05, 0.2, -0.2)))
for (ex, ez) in ((-0.17, 0.90), (0.20, 0.86)):
    p_, n_ = surf_front(ex, ez)
    if p_ is not None:
        for k in range(3):
            tuft("EarTuft", p_ + Vector((0, 0.01, 0.02 * k)), Vector((math.copysign(0.4, ex), -0.6, 0.5 - 0.3 * k)), 0.07, 0.025, 0.02, Vector((0, 1, 0)), Vector((0, 0, -0.1)))

# --- gold trim along both wings' leading edge + shoulder plates
for sx in (-1, 1):
    pts_ = gold_pts[sx]
    if len(pts_) > 6:
        sh_ = Vector((sx * 0.16, 0.10, 0.58))
        bins = {}
        for q in pts_:
            th = math.atan2(q.z - sh_.z, abs(q.x) - 0.16)
            kk = int(math.degrees(th) / 6)
            if kk not in bins or q.z > bins[kk].z:
                bins[kk] = q
        keys = sorted(bins, key=lambda k_: (bins[k_] - sh_).length)
        line = [bins[k_] + Vector((0, 0, 0.006)) for k_ in keys]
        if len(line) > 3:
            curve_tube("WingGold", line, 0.0085, M_GOLD)
    for k in range(3):
        tuft("ShoulderGold", Vector((sx * 0.17, 0.05 - 0.03 * k, 0.62)), Vector((sx * 0.7, 0.3, 0.4 - 0.25 * k)), 0.14 - 0.02 * k, 0.04, 0.015, Vector((0, 1, 0)), Vector((0, 0.05, -0.1)), m=M_GOLD)
diamond("ShoulderGemL", Vector((-0.20, 0.0, 0.60)), 0.045, 0.08, M_GEM)
diamond("ShoulderGemR", Vector((0.20, 0.0, 0.60)), 0.045, 0.08, M_GEM)

# ---------------------------------------------------------------- 5. stage + EEVEE renders
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.001))
gr = bpy.context.object; gr.name = "Ground"; gr.data.materials.append(mat((0.42, 0.44, 0.54), 0.9))
w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bgn.inputs["Color"].default_value = (*lin((0.66, 0.65, 0.72)), 1); bgn.inputs["Strength"].default_value = 1.1


def area(name, loc, energy, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy, ld.size, ld.color = energy, size, col
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area("Key", (-5.0, -6.0, 7.5), 620, 5.0, (1.0, 0.94, 0.88)); area("Fill", (6.0, -5.0, 3.0), 260, 6.0, (1.0, 0.92, 0.96)); area("Rim", (3.0, 6.5, 4.5), 500, 3.0, (0.9, 0.93, 1.0))
cd = bpy.data.cameras.new("Cam"); cd.type = "ORTHO"; cd.ortho_scale = 1.55
cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x = sc.render.resolution_y = 840
sc.view_settings.view_transform = "Standard"
RENDER = globals().get("RENDER", False)
if RENDER:
    for nm, loc, rz in (("front", (0, -10, 4.0), 0), ("q34", (-6.5, -7.5, 4.0), 0), ("side", (10, 0, 4.0), 0), ("back", (0, 10, 4.0), 0)):
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, ("region_" if REGION_MAP else "") + nm + ".png")
        bpy.ops.render.render(write_still=True)
else:
    from mathutils import Euler
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                sp = area.spaces.active
                sp.shading.type = "MATERIAL"
                r3 = sp.region_3d
                r3.view_perspective = "PERSP"
                r3.view_location = (0.0, 0.0, 0.6)
                r3.view_distance = 3.3
                r3.view_rotation = Euler((math.radians(80), 0, math.radians(-38)), "XYZ").to_quaternion()
print("done", sc.render.engine, "regions", counts)
