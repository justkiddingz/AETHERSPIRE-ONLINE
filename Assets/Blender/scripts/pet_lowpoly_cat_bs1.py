"""
"Blender Skills 1" low-poly cat (user 2026-12-10): same reference (ref/pets/new.jpg), built the way the installed skills ask
(blender-director reference workflow -> lowpoly-style rules -> creature-artist feline seated anatomy -> blender-modeler scene organisation):
  * written Reference Analysis + Production Brief (docs in Assets/Blender/LowPolyCat/BS1_brief.md)
  * collections COL_BS1 > COL_BS1_Geo, names SM_BS1_*, scale reference = 1 unit = 1 m (cat 1.0 m tall), floor z=0
  * NO subdivision, no bevel, flat shading, vertex colours, tri budget 500-3000
  * every body part is a LOFT of a few measured cross-sections (px rows measured on ref_mask.png), so the silhouette comes from numbers, not from stacked blobs
  * camera matched to the ref (pet_cat_check.py) and checked by IoU (LowPolyCat/lp_check.py)
Root at x = 5.2 (right of the first low-poly cat, which stands at x = 3.9). Run in Blender: exec(open(path).read()).
"""
import bpy, math, random
from mathutils import Vector

PFX, ROOT_X, OX = "SM_BS1_", 5.2, 384.0
_hdr = open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\pet_lowpoly_cat_build.py", encoding="utf-8").read().split("# ==== END OF HELPERS ====")[0]
for nm in ("COL_BS1", "COL_BS1_Geo"):
    c = bpy.data.collections.get(nm)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
col_main = bpy.data.collections.get("COL_BS1") or bpy.data.collections.new("COL_BS1")
if col_main.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(col_main)
col_geo = bpy.data.collections.get("COL_BS1_Geo") or bpy.data.collections.new("COL_BS1_Geo")
if col_geo.name not in col_main.children:
    col_main.children.link(col_geo)
COLL = col_geo
exec(_hdr)                                   # helpers: P(), finish(), tube(), spike(), hull(), palette COL, material

SEED = 7
HEAD_C = (88, 160, 230)          # pale blue head, darker body / legs (as in the ref)
BODY_C = (60, 126, 202)
COL["earin"] = (160, 52, 28)
COL["paw"] = (58, 120, 196)
TOE_C = (84, 154, 226)


def loft(name, secs, n=8, p=0.8, colfn=None, jit=0.06, seed=1, cap_top=True, cap_bot=True, wob=0.0):
    """secs = [(py, cx_px, half_width_px, half_depth_m, depth_centre_m)] top -> bottom; rings = superellipse with n sides (flat facets face front / back / sides)"""
    bm = bmesh.new(); rings = []
    rnd = random.Random(seed)
    for (py, cx, hw, hd, yc) in secs:
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            cx_, sy_ = math.cos(a), math.sin(a)
            x = math.copysign(abs(cx_) ** p, cx_) * hw * K
            y = math.copysign(abs(sy_) ** p, sy_) * hd
            v = P(cx, py, yc) + Vector((x, y, 0))
            v += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * wob
            ring.append(bm.verts.new(v))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(n):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]))
    if cap_top:
        bm.faces.new(rings[0][::-1])
    if cap_bot:
        bm.faces.new(rings[-1])
    return finish(name, bm, colfn or (lambda co: COL["body"]), jit=jit, seed=seed)


def lit(base, gain=0.16, z0=0.45):
    """lighter toward the top (top-left key light), like the ref's pale head top"""
    return lambda co: tuple(max(0, min(255, int(c * (1.0 + gain * (co.z - z0))))) for c in base)


# ------------------------------------------------------------------ HEAD (sections measured on the ref mask: cheeks 184 px half-width at y 318, jaw 148 at y 410)
head = loft("Head", [(150, 384, 70, 0.10, -0.02), (172, 384, 140, 0.17, -0.03), (205, 384, 178, 0.22, -0.03), (260, 384, 172, 0.235, -0.02),
                     (318, 384, 184, 0.24, -0.02), (372, 385, 172, 0.225, -0.03), (410, 385, 148, 0.20, -0.04), (438, 386, 100, 0.15, -0.03),
                     (452, 386, 58, 0.10, -0.01)], n=10, p=0.62, colfn=lit(HEAD_C, 0.55, 0.45), jit=0.10, seed=11, wob=0.011)
bm_h = bmesh.new(); bm_h.from_mesh(head.data)
head_bvh = BVHTree.FromBMesh(bm_h); bm_h.free()

# ears: outer edge vertical (x 168 / 597 in the ref), inner edge slanting to the dome; red inner = shrunk copy of the front triangle
EARS = {"L": dict(tip=(172, 64), a=(190, 246), b=(320, 148), sgn=1), "R": dict(tip=(595, 64), a=(576, 244), b=(452, 142), sgn=-1)}
for s, e in EARS.items():
    tip, a, b, sg = e["tip"], e["a"], e["b"], e["sgn"]
    pts = [P(*tip, -0.05), P(tip[0] + sg * 4, tip[1] + 5, -0.01), P(*a, -0.16), P(*b, -0.15), P(a[0] + sg * 8, a[1], 0.05), P(*b, 0.05)]
    hull("Ear" + s, pts, COL["ear"], seed=21 if s == "L" else 22)
    F = [pts[0], pts[2], pts[3]]
    cen = sum(F, Vector()) / 3
    nrm = (F[1] - F[0]).cross(F[2] - F[0]).normalized()
    if nrm.y > 0:
        nrm = -nrm
    R = [cen + (v - cen) * 0.66 + nrm * 0.004 for v in F]
    bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in R])
    finish("EarIn" + s, bm, lambda co: COL["earin"], jit=0.0, seed=5)

# spikes (tips read off the mask: cheeks at x 165 / 600, top spike tip y 103)
spike("SpikeTop", P(384, 142, -0.02), P(385, 102, -0.02), 0.03, seed=31)
for s, (b1, t1, b2, t2, b3, t3) in {"L": ((212, 322), (157, 320), (214, 362), (160, 362), (242, 226), (234, 194)),
                                    "R": ((560, 322), (608, 320), (556, 360), (606, 360), (540, 226), (546, 192))}.items():
    spike("CheekA" + s, P(*b1, -0.05), P(*t1, -0.03), 0.026, seed=32)
    spike("CheekB" + s, P(*b2, -0.05), P(*t2, -0.03), 0.024, seed=33)
    spike("EarBase" + s, P(*b3, -0.07), P(*t3, -0.07), 0.021, seed=34)


# ------------------------------------------------------------------ FACE (layers conform to the head surface)
def on_head(px, py):
    hit = head_bvh.ray_cast(P(px, py, -1.0), Vector((0, 1, 0)))
    return (hit[0], hit[1]) if hit[0] is not None else (P(px, py, -0.25), Vector((0, -1, 0)))


def layer(name, cx, cy, rx, ry, col_fn, off, n=28, rings=3, rot=0.0):
    bm = bmesh.new(); grid = []
    c0, nrm0 = on_head(cx, cy)
    centre = bm.verts.new(c0 + nrm0 * off)
    for r in range(1, rings + 1):
        row = []
        for k in range(n):
            a = 2 * math.pi * k / n
            p, nn = on_head(cx + math.cos(a + rot) * rx * r / rings, cy + math.sin(a + rot) * ry * r / rings)
            row.append(bm.verts.new(p + nn * off))
        grid.append(row)
    for k in range(n):
        bm.faces.new((centre, grid[0][k], grid[0][(k + 1) % n]))
    for r in range(rings - 1):
        for k in range(n):
            bm.faces.new((grid[r][k], grid[r + 1][k], grid[r + 1][(k + 1) % n], grid[r][(k + 1) % n]))
    return finish(name, bm, col_fn, flat=False, jit=0.0, seed=6)


def eye(s, cx, cy, pu, pv, hu, hv):
    layer("Sclera" + s, cx, cy, 44, 55, lambda co: COL["sclera"], 0.004)
    zc = P(0, cy)[2]
    def iris(co):
        t = max(0.0, min(1.0, (co.z - (zc - 46 * K)) / (92 * K)))
        return tuple(int(COL["irisBot"][i] * (1 - t) + COL["irisTop"][i] * t) for i in range(3))
    layer("Iris" + s, cx + 2, cy + 1, 37, 47, iris, 0.0075)
    layer("Pupil" + s, cx + pu, cy + pv, 20, 33, lambda co: COL["pupil"], 0.0105)
    layer("HiA" + s, cx + hu, cy + hv, 10, 11, lambda co: COL["hi"], 0.0135, n=14, rings=1)
    layer("HiB" + s, cx + hu - 3, cy + 38, 5, 5, lambda co: COL["hi"], 0.0135, n=12, rings=1)


eye("L", 295, 325, 8, -3, 10, -26)
eye("R", 483, 325, -4, -4, 14, -28)
layer("Nose", 392, 374, 17, 11, lambda co: COL["nose"], 0.006, n=3, rings=1, rot=math.pi / 2)


def curve_on_head(name, pts_px, r=0.0034):
    pts = []
    for (x, y) in pts_px:
        p, nn = on_head(x, y)
        pts.append(p + nn * 0.005)
    tube(name, pts, [r] * len(pts), sides=4, colfn=lambda co: COL["mouth"], jit=0.0)


curve_on_head("MouthL", [(392, 388), (392, 404), (372, 412), (350, 411), (330, 402)])
curve_on_head("MouthR", [(392, 404), (412, 412), (434, 412), (456, 404)])

# ------------------------------------------------------------------ BODY: torso, front legs, haunches (creature-artist: sitting feline, short neck, chest forward)
loft("Torso", [(436, 387, 72, 0.10, 0.02), (470, 384, 82, 0.12, 0.03), (520, 382, 94, 0.135, 0.04), (600, 382, 98, 0.15, 0.05), (670, 382, 94, 0.15, 0.05), (702, 382, 80, 0.12, 0.05)],
     n=8, p=0.8, colfn=lit(BODY_C, 0.3, 0.3), jit=0.10, seed=41, wob=0.007)
for s, x in (("L", 345), ("R", 438)):
    loft("FrontLeg" + s, [(525, x, 38, 0.08, -0.10), (610, x, 35, 0.08, -0.11), (690, x, 33, 0.08, -0.11)], n=6, p=0.9, colfn=lit(BODY_C, 0.25, 0.3), jit=0.10, seed=51 + len(s) + x % 7, wob=0.005)
loft("HaunchL", [(540, 285, 28, 0.09, 0.07), (570, 275, 38, 0.12, 0.08), (620, 268, 44, 0.135, 0.09), (670, 270, 40, 0.12, 0.08), (698, 275, 34, 0.09, 0.07)],
     n=8, p=0.85, colfn=lit(BODY_C, 0.25, 0.3), jit=0.10, seed=61, wob=0.006)
loft("HaunchR", [(560, 478, 16, 0.08, 0.06), (600, 480, 20, 0.10, 0.06), (660, 482, 19, 0.10, 0.06), (692, 488, 17, 0.08, 0.06)], n=6, p=0.9, jit=0.06, seed=62)


def paw(name, x, py_top, w, yc, seed):
    # rounded paw: narrow top, widest at 2/3, bottom ring a little narrower; 3 chunky toe bumps on the front (ref: soft rounded toes, not teeth)
    loft(name, [(py_top, x, w * 0.58, 0.05, yc), (py_top + 14, x, w * 0.90, 0.07, yc - 0.008), (py_top + 30, x, w, 0.078, yc - 0.012), (py_top + 40, x, w * 0.90, 0.07, yc - 0.012),
                (720, x, w * 0.70, 0.06, yc - 0.012)], n=10, p=0.7, colfn=lambda co: COL["paw"], jit=0.06, seed=seed)
    for k in range(3):
        tx = x + (k - 1) * (w * 0.62)
        yb = yc - 0.062
        pts = [P(tx - w * 0.27, 718, yb), P(tx + w * 0.27, 718, yb), P(tx + w * 0.27, 718, yb - 0.035), P(tx - w * 0.27, 718, yb - 0.035),
               P(tx - w * 0.22, 700, yb - 0.005), P(tx + w * 0.22, 700, yb - 0.005), P(tx - w * 0.14, 692, yb - 0.025), P(tx + w * 0.14, 692, yb - 0.025)]
        hull(name + "Toe%d" % k, pts, TOE_C, seed=seed + k)


paw("PawFL", 355, 676, 48, -0.135, 70)
paw("PawFR", 448, 676, 48, -0.135, 80)
paw("PawHL", 273, 672, 40, 0.0, 90)
paw("PawHR", 492, 668, 24, 0.03, 100)

# ------------------------------------------------------------------ TAIL (width per height measured on the mask: 57 px half-width at y 510, tip at (168,405))
tp = [P(240, 640, 0.18), P(205, 620, 0.18), P(175, 585, 0.18), P(165, 545, 0.18), P(165, 500, 0.18), P(165, 450, 0.18), P(168, 405, 0.18)]
tr = [20 * K, 28 * K, 42 * K, 50 * K, 57 * K, 38 * K, 0.0]
tube("Tail", tp, tr, depth_k=0.85, sides=7, seed=111, colfn=lit((74, 146, 222), 0.3, 0.3), jit=0.10)

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col_geo.objects if o.type == "MESH")
print("BS1 cat built:", len(col_geo.objects), "objects,", tris, "tris")
