"""
Low-poly blue sitting cat built from ref/pets/new.jpg (user 2026-12-10), our usual faceted "poly" style, one flat-shaded piece per body part (no idle yet).
Coordinates are read off the reference in PIXELS (768x768 image, 660 px = 1.0 m from paw bottom y=720 to ear tip y=60, x origin = face centre px 392),
so the model is fitted to the picture, then checked with an IoU overlay (pet_lowpoly_cat_check.py + LowPolyCat/lp_check.py).
Cat faces -Y, up = +Z, feet on z = 0, root at x = 3.9 (far right of the three cats). All objects are named LP_*.
Run in Blender: exec(open(path).read()).
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT_X = globals().get("ROOT_X", 3.9)
PFX = globals().get("PFX", "LP_")                 # object-name prefix (other builds reuse these helpers)
COLL = globals().get("COLL", None)               # optional collection to link into
K = 1.0 / 660.0
OX, OZ = globals().get("OX", 392.0), 720.0


def P(px, py, y=0.0):
    """reference pixel -> cat-local metres (depth y given)"""
    return Vector(((px - OX) * K, y, (OZ - py) * K))


sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.name.startswith(PFX)]:
    bpy.data.objects.remove(o, do_unlink=True)

root = bpy.data.objects.new(PFX + "Root", None); (COLL or sc.collection).objects.link(root); root.location = (ROOT_X, 0, 0)

# ------------------------------------------------------------------ palette (sRGB, converted to linear for the colour attribute)
def lin(c):
    return [((x / 255.0) ** 2.2) for x in c]


COL = dict(body=(72, 142, 214), belly=(86, 154, 222), dark=(52, 112, 190), ear=(76, 150, 222), earin=(188, 64, 36), paw=(70, 140, 212),
           sclera=(250, 246, 240), irisTop=(120, 52, 14), irisBot=(240, 150, 30), pupil=(16, 12, 20), hi=(255, 255, 255), nose=(232, 104, 52), mouth=(30, 50, 100),
           tail=(80, 150, 220), spike=(96, 164, 228))

mat = bpy.data.materials.get("LP_Mat")
if not mat:
    mat = bpy.data.materials.new("LP_Mat"); mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    vc = mat.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    mat.node_tree.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55


def finish(name, bm, colfn, flat=True, jit=0.05, seed=1, parent=None):
    """bmesh -> object LP_name with per-face-corner colours colfn(co)->(r,g,b) sRGB, + per-face lightness jitter (faceted look)"""
    me = bpy.data.meshes.new(PFX + name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(PFX + name, me)
    (COLL or sc.collection).objects.link(ob); ob.parent = parent or root
    me.materials.append(mat)
    rnd = random.Random(seed)
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for p in me.polygons:
        p.use_smooth = not flat
        f = 1.0 + (rnd.random() - 0.5) * 2 * jit
        cen = sum((me.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
        c0 = colfn(cen)
        for li in p.loop_indices:
            c = colfn(me.vertices[me.loops[li].vertex_index].co) if not flat else c0
            l = lin(c)
            ca.data[li].color = (min(1, l[0] * f), min(1, l[1] * f), min(1, l[2] * f), 1.0)
    return ob


def blob(name, c, rx, ry, rz_up, rz_dn=None, sub=2, p=0.8, jitter=0.0, seed=1, colfn=None, jit=0.05, taper=None):
    """faceted superellipsoid (icosphere), one asymmetric height, centre c (cat-local metres)"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    rnd = random.Random(seed)
    rz_dn = rz_dn if rz_dn is not None else rz_up
    for v in bm.verts:
        n = v.co.normalized()
        q = Vector([math.copysign(abs(t) ** p, t) for t in n])
        z = q.z * (rz_up if q.z > 0 else rz_dn)
        x, y = q.x * rx, q.y * ry
        if taper:
            x, y = taper(q.z, x, y)
        v.co = Vector((x, y, z)) + c + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jitter
    return finish(name, bm, colfn or (lambda co: COL["body"]), jit=jit, seed=seed)


def tube(name, pts, radii, depth_k=1.0, sides=6, colfn=None, seed=2, jit=0.05, cap_start=True, cap_end=True):
    bm = bmesh.new(); rings = []
    for i, c in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        b1 = Vector((0, 1, 0)); b2 = t.cross(b1).normalized(); b1 = b2.cross(t).normalized()
        r = radii[i]
        ring = [bm.verts.new(c + (b1 * math.cos(a) * depth_k + b2 * math.sin(a)) * r) for a in [2 * math.pi * k / sides + 0.3 for k in range(sides)]]
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(sides):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))
    if cap_start and radii[0] > 1e-4:
        bm.faces.new(rings[0][::-1])
    if cap_end and radii[-1] > 1e-4:
        bm.faces.new(rings[-1])
    return finish(name, bm, colfn or (lambda co: COL["body"]), jit=jit, seed=seed)


def spike(name, base, tip, r, col=None, seed=3):
    a = tip - base; a_n = a.normalized()
    u = a_n.cross(Vector((0, 0, 1)))
    if u.length < 0.1:
        u = a_n.cross(Vector((1, 0, 0)))
    u.normalize(); w = a_n.cross(u).normalized()
    bm = bmesh.new()
    bv = [bm.verts.new(base + d * r) for d in (u, w, -u, -w)]
    t = bm.verts.new(tip)
    for k in range(4):
        bm.faces.new((bv[k], bv[(k + 1) % 4], t))
    bm.faces.new(bv[::-1])
    return finish(name, bm, lambda co: col or COL["spike"], jit=0.04, seed=seed)


def hull(name, pts, col, seed=4):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    return finish(name, bm, lambda co: col, jit=0.05, seed=seed)


# ==== END OF HELPERS ====
# ------------------------------------------------------------------ HEAD (px: top 118, chin 447, cheeks x 205..578, centre (392,300))
hc = P(392, 300, -0.02)
head = blob("Head", hc, 187 * K, 0.235, 182 * K, 147 * K, sub=2, p=0.72, jitter=0.006, seed=11,
            colfn=lambda co: tuple(min(255, int(c * (0.92 + 0.30 * max(0.0, co.z - 0.30)))) for c in COL["body"]), jit=0.045)
bm_h = bmesh.new(); bm_h.from_mesh(head.data)
head_bvh = BVHTree.FromBMesh(bm_h)
bm_h.free()

# ears: blue wedge (hull) + red inner triangle on its front face (+ small spike at the base)
EARS = {
    "L": dict(tip=(178, 65), a=(212, 250), b=(322, 150)),
    "R": dict(tip=(590, 66), a=(548, 262), b=(455, 150)),
}
for s, e in EARS.items():
    tip, a, b = e["tip"], e["a"], e["b"]
    pts = [P(*tip, -0.045), P(tip[0] + (3 if s == "L" else -3), tip[1] + 4, -0.005),
           P(*a, -0.15), P(*b, -0.15), P(a[0] + (6 if s == "L" else -6), a[1], 0.05), P(*b, 0.05)]
    hull("Ear" + s, pts, COL["ear"], seed=21 if s == "L" else 22)
    F = [pts[0], pts[2], pts[3]]
    cen = sum(F, Vector()) / 3
    nrm = (F[1] - F[0]).cross(F[2] - F[0]).normalized()
    if nrm.y > 0:
        nrm = -nrm
    # shift the inner triangle toward the outer edge a bit (as in the ref) and pull it forward off the face
    R = [cen + (v - cen) * 0.70 + nrm * 0.004 for v in F]
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in R]; bm.faces.new(vs)
    finish("EarIn" + s, bm, lambda co: COL["earin"], jit=0.0, seed=5)

# head spikes
spike("SpikeTop", P(388, 132, -0.02), P(386, 100, -0.02), 0.028, seed=31)
for s, (b1, t1, b2, t2, b3, t3) in {"L": ((218, 322), (160, 312), (222, 360), (170, 378), (240, 222), (232, 192)),
                                    "R": ((568, 322), (606, 312), (562, 360), (600, 376), (545, 222), (545, 190))}.items():
    spike("CheekA" + s, P(*b1, -0.05), P(*t1, -0.03), 0.024, seed=32)
    spike("CheekB" + s, P(*b2, -0.05), P(*t2, -0.03), 0.022, seed=33)
    spike("EarBase" + s, P(*b3, -0.07), P(*t3, -0.07), 0.020, seed=34)


# ------------------------------------------------------------------ FACE: layers conform to the head surface (ray from the front)
def on_head(px, py):
    o = P(px, py, -1.0)
    hit = head_bvh.ray_cast(o, Vector((0, 1, 0)))
    return (hit[0], hit[1]) if hit[0] is not None else (P(px, py, -0.25), Vector((0, -1, 0)))


def layer(name, cx, cy, rx, ry, col_fn, off, n=28, rings=3, rot=0.0):
    bm = bmesh.new(); grid = []
    c0, nrm0 = on_head(cx, cy)
    centre = bm.verts.new(c0 + nrm0 * off)
    for r in range(1, rings + 1):
        row = []
        for k in range(n):
            a = 2 * math.pi * k / n
            x = cx + math.cos(a + rot) * rx * r / rings
            y = cy + math.sin(a + rot) * ry * r / rings
            p, nn = on_head(x, y)
            row.append(bm.verts.new(p + nn * off))
        grid.append(row)
    for k in range(n):
        bm.faces.new((centre, grid[0][k], grid[0][(k + 1) % n]))
    for r in range(rings - 1):
        for k in range(n):
            bm.faces.new((grid[r][k], grid[r + 1][k], grid[r + 1][(k + 1) % n], grid[r][(k + 1) % n]))
    return finish(name, bm, col_fn, flat=False, jit=0.0, seed=6)


def eye(s, cx, cy, pu, pv, hi_u, hi_v):
    layer("Sclera" + s, cx, cy, 44, 55, lambda co: COL["sclera"], 0.004)
    zc = P(0, cy)[2]
    def iris(co):
        t = max(0.0, min(1.0, (co.z - (zc - 46 * K)) / (92 * K)))
        return tuple(int(COL["irisBot"][i] * (1 - t) + COL["irisTop"][i] * t) for i in range(3))
    layer("Iris" + s, cx + 2, cy + 1, 37, 47, iris, 0.0075)
    layer("Pupil" + s, cx + pu, cy + pv, 20, 33, lambda co: COL["pupil"], 0.0105)
    layer("HiA" + s, cx + hi_u, cy + hi_v, 10, 11, lambda co: COL["hi"], 0.0135, n=14, rings=1)
    layer("HiB" + s, cx + hi_u - 3, cy + 54 - 24 + 8, 5, 5, lambda co: COL["hi"], 0.0135, n=12, rings=1)


eye("L", 295, 325, 8, -3, 10, -26)
eye("R", 483, 325, -4, -4, 14, -28)
# nose + mouth
layer("Nose", 392, 374, 17, 11, lambda co: COL["nose"], 0.006, n=3, rings=1, rot=math.pi / 2)


def curve_on_head(name, pts_px, r=0.0032):
    pts = []
    for (x, y) in pts_px:
        p, nn = on_head(x, y)
        pts.append(p + nn * 0.005)
    tube(name, pts, [r] * len(pts), sides=4, colfn=lambda co: COL["mouth"], jit=0.0)


curve_on_head("MouthL", [(392, 388), (392, 404), (372, 412), (350, 411), (330, 402)])
curve_on_head("MouthR", [(392, 404), (412, 412), (434, 412), (456, 404)])

# ------------------------------------------------------------------ BODY, legs, haunches, paws
torso_col = lambda co: tuple(int(c * (1.0 + 0.10 * (co.z - 0.2))) for c in COL["body"])
blob("Torso", P(392, 585, 0.05), 90 * K, 0.135, 150 * K, 140 * K, sub=2, p=0.8, jitter=0.004, seed=41, colfn=torso_col)
for s, x in (("L", 346), ("R", 438)):
    tube("FrontLeg" + s, [P(x, 520, -0.09), P(x, 610, -0.10), P(x, 684, -0.11)], [34 * K, 31 * K, 29 * K], depth_k=1.1, sides=6, seed=51 if s == "L" else 52,
         colfn=lambda co: COL["body"])
blob("HaunchL", P(262, 612, 0.08), 46 * K, 0.135, 85 * K, 78 * K, sub=2, p=0.8, jitter=0.004, seed=61)
blob("HaunchR", P(482, 596, 0.07), 24 * K, 0.11, 60 * K, 60 * K, sub=1, p=0.8, jitter=0.004, seed=62)


def paw(name, cx, cy, rx, ry, depth_y, seed):
    blob(name, P(cx, cy, depth_y), rx * K, 0.062, ry * K, ry * K * 0.6, sub=1, p=0.75, jitter=0.002, seed=seed, colfn=lambda co: COL["paw"])
    for k in range(4):
        tx = cx + (k - 1.5) * rx * 0.46
        blob(name + "Toe%d" % k, P(tx, cy + ry * 0.55, depth_y - 0.045), rx * 0.24 * K, 0.026, ry * 0.45 * K, ry * 0.45 * K * 0.7, sub=1, p=0.8, seed=seed + k + 1,
             colfn=lambda co: COL["paw"])


paw("PawFL", 355, 697, 47, 24, -0.12, 70)
paw("PawFR", 448, 696, 47, 24, -0.12, 80)
paw("PawHL", 273, 690, 38, 24, 0.0, 90)
paw("PawHR", 492, 680, 22, 18, 0.0, 100)

# ------------------------------------------------------------------ TAIL (big, faceted, curling up on the left)
tp = [P(238, 628, 0.20), P(196, 612, 0.20), P(162, 565, 0.20), P(150, 505, 0.20), P(158, 450, 0.20), P(168, 408, 0.20)]
tr = [0.040, 0.075, 0.092, 0.098, 0.075, 0.0]
tube("Tail", tp, tr, depth_k=0.85, sides=7, seed=111, colfn=lambda co: tuple(int(c * (1.0 + 0.12 * (co.z - 0.2))) for c in COL["tail"]), jit=0.05)

print("LP cat built:", len([o for o in bpy.data.objects if o.name.startswith(PFX)]), "objects")
