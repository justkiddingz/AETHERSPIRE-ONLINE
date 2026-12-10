"""
Angel Cat v7 - paints the 2nd TripoSG shape (object "Tripo2Body", already cleaned: clean shell only, faces -Y, ~1.85 units tall, centred on the origin)
with vertex colours by region, then adds the face decal (angelcat_face2.png from pet_angelcat_face_tex2.py), halo, gold collar + blue gem, bow with
ribbons, tail star and sparkles. Everything is parented to the empty "AngelCat2" scaled to 1.1 m tall (feet on Z=0).
Run in Blender via MCP: exec(open(path).read()).  Set REGION_MAP = True before running for the debug colour map.
Work units: raw TripoSG units (z from -0.94 to 0.91).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat"
FACE = os.path.join(OUT, "angelcat_face2.png")
REGION_MAP = globals().get("REGION_MAP", False)
sc = bpy.context.scene
for n in list(bpy.data.objects):
    if n.name.startswith(("P2_", "AngelCat2")):
        bpy.data.objects.remove(n, do_unlink=True)
body = bpy.data.objects["Tripo2Body"]
me = body.data
body.hide_viewport = False; body.hide_render = False
S = 1.10 / 1.846

# ------------------------------------------------------------------ chubbier head (re-runnable: always starts from the untouched copy "Tripo2Body_orig")
CHEEK_DROP = globals().get("CHEEK_DROP", 0.0)        # how far the cheek ruff moves down (raw units)
HEAD_WIDTH = globals().get("HEAD_WIDTH", 0.90)       # < 1 narrows the flared face / cheek ruff
HEAD_SCALE = globals().get("HEAD_SCALE", 0.88)       # overall head size vs the body (head was too big)
HPY, HPZ = -0.58, -0.08                            # pivot of the head shrink (the neck)
HEAD_DROP = globals().get("HEAD_DROP", 0.09)         # lowers the head onto the shoulders (shorter neck)
HEAD_ROUND = globals().get("HEAD_ROUND", 1.0)       # front-to-back fullness (the first head was too flat from the side)
HEAD_FAT = globals().get("HEAD_FAT", 1.14)          # vertical stretch of the head (1.0 = original flat head)
if "Tripo2Body_orig" not in bpy.data.meshes:
    me.copy().name = "Tripo2Body_orig"
orig = bpy.data.meshes["Tripo2Body_orig"]
_ss = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, t)))
HFX, HFY, HZ0 = -0.02, -0.52, -0.02
for v, ov in zip(me.vertices, orig.vertices):
    x, y, z = ov.co
    if y < -0.30:                                              # cheek fur: slide the side ruff down from eye level to the cheeks (under the eyes, beside the mouth)
        z -= CHEEK_DROP * _ss((-y - 0.30) / 0.14) * _ss((abs(x) - 0.36) / 0.14) * _ss((z + 0.05) / 0.20) * (1.0 - _ss((z - 0.33) / 0.12))
    w = _ss((z + 0.10) / 0.25) * (1.0 - _ss((abs(x) - 0.50) / 0.15) if z < 0.45 else 1.0)       # head weight: 0 at the chest, 1 on the head, 0 on the wings
    f = HEAD_FAT - 1.0
    u = max(0.0, min(1.0, (y + 0.88) / 0.68))             # 0 at the face, 1 at the back of the head
    v.co = (HFX + (x - HFX) * (1 + w * (0.45 * f + HEAD_ROUND * 0.12 * u)) * (1.0 - (1.0 - HEAD_WIDTH) * w), -0.88 + (y + 0.88) * (1 + w * HEAD_ROUND * 0.26), HZ0 + (z - HZ0) * (1 + f * w) - HEAD_DROP * w)
    k = 1.0 - (1.0 - HEAD_SCALE) * w                  # whole head smaller, shrunk toward the neck so it stays seated on the shoulders
    v.co = (HFX + (v.co.x - HFX) * k, HPY + (v.co.y - HPY) * k, HPZ + (v.co.z - HPZ) * k)
me.update()
EYE_Z = HPZ + ((HZ0 + (0.31 - HZ0) * HEAD_FAT - HEAD_DROP) - HPZ) * HEAD_SCALE                # where the sculpted eyes end up


def lin(c):
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(len(a)))


CREAM = (1.0, 0.94, 0.94); BELLY = (1.0, 0.975, 0.975); BLUSH = (1.0, 0.82, 0.86); PINK = (1.0, 0.62, 0.70)
BLUE_W = (0.88, 0.93, 1.0); BLUE_L = (0.66, 0.79, 1.0); BLUE = (0.40, 0.58, 0.97); GOLD_W = (1.0, 0.80, 0.34); GOLD_C = (1.0, 0.78, 0.28)
DEBUG = {"head": (0.95, 0.85, 0.55), "ear": (1.0, 0.3, 0.6), "earin": (1, 0, 0), "ruff": (0.6, 0.9, 0.6), "chest": (0.4, 0.8, 1.0), "leg": (0.3, 0.5, 1.0),
         "paw": (0.2, 0.2, 0.9), "body": (0.85, 0.85, 0.85), "tail": (0.6, 0.3, 0.9), "wing": (0.3, 0.9, 0.5), "wing_gold": (1.0, 0.85, 0.0)}

# ------------------------------------------------------------------ regions
zmax = {}
for v in orig.vertices:                                   # wing top edge measured on the undeformed shape (regions are decided there)
    p = v.co
    if abs(p.x) > 0.45 and -0.4 < p.z < 0.45 and p.y > -0.2:
        k = (1 if p.x > 0 else -1, int(abs(p.x) / 0.06))
        zmax[k] = max(zmax.get(k, -9), p.z)


def is_wing(p):
    return (abs(p.x) > 0.58 and -0.42 < p.z < 0.45) or (abs(p.x) > 0.40 and p.y > -0.12 and -0.42 < p.z < 0.40)


def classify(p, n):
    if is_wing(p):
        k = (1 if p.x > 0 else -1, int(abs(p.x) / 0.06))
        if p.z > zmax.get(k, 9) - 0.07 and n.z > 0.15 and abs(p.x) > 0.45:
            return "wing_gold"
        return "wing"
    if p.y > 0.28 and p.z < -0.3:
        return "tail"
    if p.z > 0.63 and abs(p.x) > 0.22 and n.y < 0.0:
        return "earin"
    if p.z > 0.50:
        return "ear"
    if p.z > 0.0:
        return "head"
    if p.z > -0.36:
        return "chest" if (p.y < -0.1 and abs(p.x) < 0.42) else "ruff"
    if p.z < -0.86 and p.y < 0.2:
        return "paw"
    if p.y < -0.12 and abs(p.x) < 0.42:
        return "leg"
    return "body"


def paint(reg, p, n):
    if reg == "head":
        return lerp(CREAM, BLUSH, 0.3 if (p.y < -0.5 and abs(p.x) > 0.30 and p.z < 0.18) else 0.0)
    if reg == "ear":
        return CREAM
    if reg == "earin":
        return lerp(PINK, CREAM, (abs(p.x) - 0.25) / 0.30 * 0.9 + (p.z - 0.55) / 0.5 * 0.2)
    if reg in ("ruff", "chest"):
        return BELLY
    if reg == "leg":
        return lerp(CREAM, BELLY, 0.5)
    if reg == "paw":
        return lerp(CREAM, BLUSH, 0.6 if n.z < -0.4 else 0.1)
    if reg == "tail":
        t = (p.y - 0.28) / 0.65
        return lerp(lerp(CREAM, BLUE_W, t * 1.1), BLUE_L, (t - 0.5) * 1.6)
    if reg == "wing_gold":
        return GOLD_W
    if reg == "wing":
        t = (abs(p.x) - 0.40) / 0.52                          # root -> tip
        low = (0.30 - p.z) / 0.70                             # upper edge -> lower feathers
        c = lerp(CREAM, BLUE_L, max(t * 1.5, low * 1.1) - 0.1)
        c = lerp(c, BLUE, max(t - 0.55, low - 0.65) * 1.6)
        th = math.atan2(p.z - 0.15, abs(p.x) - 0.45)
        return lerp(c, BLUE, 0.15 if int((th + 3.2) / 0.16) % 2 else 0.0)
    return lerp(CREAM, (0.985, 0.90, 0.915), 0.5 if p.y > 0.0 else 0.0)


if "Col" in me.color_attributes:
    me.color_attributes.remove(me.color_attributes["Col"])
ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
counts = {}
# soft fur shading: ambient occlusion per vertex (hemisphere rays on the shape itself) + a gentle top-to-bottom gradient, tinted lavender in the shade
_b = bmesh.new(); _b.from_mesh(me); _bv = BVHTree.FromBMesh(_b)
_rnd = random.Random(7)
SHADE = (0.60, 0.56, 0.72)                    # colour multiplier in full shade (cool lavender, anime-style)
BRIGHT = 0.88                                 # overall brightness (was too bright)


def ao_at(p, n, rays=18, dist=0.30):
    n = n.normalized(); hit = 0
    t1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized(); t2 = n.cross(t1)
    for _ in range(rays):
        u, w = _rnd.random(), _rnd.random() * 2 * math.pi
        r_ = math.sqrt(u); d = (t1 * math.cos(w) * r_ + t2 * math.sin(w) * r_ + n * math.sqrt(1 - u)).normalized()
        if _bv.ray_cast(p + n * 0.012, d, dist)[0] is not None:
            hit += 1
    return 1.0 - hit / rays


for v in me.vertices:
    oc = orig.vertices[v.index].co                       # regions + colours are decided on the undeformed shape
    r = classify(oc, v.normal)
    counts[r] = counts.get(r, 0) + 1
    c = DEBUG[r] if REGION_MAP else paint(r, oc, v.normal)
    if not REGION_MAP:
        f = ao_at(v.co, v.normal) ** 0.8
        f = f * (0.86 + 0.14 * max(0.0, min(1.0, (v.co.z + 0.9) / 1.6)))          # lower body a touch darker
        sh = tuple(SHADE[i] + (1.0 - SHADE[i]) * f for i in range(3))
        c = tuple(c[i] * sh[i] * BRIGHT for i in range(3))
    ca.data[v.index].color = (*lin(c), 1.0)
print("regions", counts)


def mat(col, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new("P2m"); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(col), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(col), 1); b.inputs["Emission Strength"].default_value = emit
    return m


fur = bpy.data.materials.new("P2Fur"); fur.use_nodes = True
fb = next(n for n in fur.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
vc = fur.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
fur.node_tree.links.new(vc.outputs["Color"], fb.inputs["Base Color"]); fb.inputs["Roughness"].default_value = 0.75
for k, val in (("Subsurface Weight", 0.15), ("Sheen Weight", 0.4)):
    if k in fb.inputs:
        fb.inputs[k].default_value = val
me.materials.clear(); me.materials.append(fur)
M_GOLD, M_GEM, M_BLUE = mat(GOLD_C, 0.28, 1.0), mat((0.35, 0.62, 1.0), 0.1, 0.0, 0.6), mat(BLUE, 0.5)

root = bpy.data.objects.new("AngelCat2", None); sc.collection.objects.link(root)
root.scale = (S, S, S); root.location = (0, 0, 0.936 * S)
body.parent = root; body.matrix_parent_inverse.identity(); body.location = (0, 0, 0)
bmb = bmesh.new(); bmb.from_mesh(me); bvh = BVHTree.FromBMesh(bmb)


def link(ob, m=None, smooth=True):
    ob.name = "P2_" + ob.name.split(".")[0]
    sc.collection.objects.link(ob); ob.parent = root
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
    return link(bpy.data.objects.new(name, cu), m, smooth=False)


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
    ob = link(bpy.data.objects.new(name, mm), m or M_GOLD, smooth=False); ob.location = c
    return ob


def diamond(name, c, w, h, m):
    b = bmesh.new()
    top, bot = b.verts.new((0, 0, h / 2)), b.verts.new((0, 0, -h / 2))
    mid = [b.verts.new((w / 2 * math.cos(a), w * 0.2 * math.sin(a), h * 0.06)) for a in [k * math.pi / 2 for k in range(4)]]
    for i in range(4):
        b.faces.new((top, mid[i], mid[(i + 1) % 4])); b.faces.new((bot, mid[(i + 1) % 4], mid[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mm = bpy.data.meshes.new(name); b.to_mesh(mm); b.free()
    ob = link(bpy.data.objects.new(name, mm), m, smooth=False); ob.location = c
    return ob


def ribbon(name, pts, hw, side, m, taper=0.5):
    b = bmesh.new(); prev = None; n = len(pts)
    for i, q in enumerate(pts):
        t = i / (n - 1); w = hw * (1 - taper * t * t); sd = side(t)
        a_, b_ = b.verts.new(q - sd * w), b.verts.new(q + sd * w)
        if prev:
            b.faces.new((prev[0], prev[1], b_, a_))
        prev = (a_, b_)
    bmesh.ops.solidify(b, geom=list(b.faces), thickness=0.01)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mm = bpy.data.meshes.new(name); b.to_mesh(mm); b.free()
    return link(bpy.data.objects.new(name, mm), m)


def front(x, z, y0=-3.0):
    h = bvh.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))
    return (h[0], h[1]) if h[0] is not None else (None, None)


# ------------------------------------------------------------------ face decal (0.001 units per texture pixel, eyes z=0.31)
FX, FZ, FW, FH = -0.017, EYE_Z - 0.04 * HEAD_FAT * HEAD_SCALE, 1.024 * (1 + 0.45 * (HEAD_FAT - 1)) * HEAD_SCALE * HEAD_WIDTH, 0.82 * HEAD_FAT * HEAD_SCALE
nx, nz = 80, 64
b = bmesh.new(); grid = []
for j in range(nz + 1):
    row = []
    for i in range(nx + 1):
        x, z = FX + (i / nx - 0.5) * FW, FZ + (0.5 - j / nz) * FH
        p, nrm = front(x, z)
        if p is None:
            p, nrm = Vector((x, -0.8, z)), Vector((0, -1, 0))
        row.append(b.verts.new(p + nrm * 0.004))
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
fm = bpy.data.materials.new("P2Face"); fm.use_nodes = True
fbp = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tex = fm.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(FACE, check_existing=True)
fm.node_tree.links.new(tex.outputs["Color"], fbp.inputs["Base Color"]); fm.node_tree.links.new(tex.outputs["Alpha"], fbp.inputs["Alpha"])
fm.node_tree.links.new(tex.outputs["Color"], fbp.inputs["Emission Color"]); fbp.inputs["Emission Strength"].default_value = 0.0
fbp.inputs["Roughness"].default_value = 0.4
try:
    fm.blend_method = "BLEND"
except Exception:
    pass
link(bpy.data.objects.new("FaceDecal", mf), fm)

for sx in (-1, 1):
    for dz in (0.035, 0.0, -0.035):
        p_, n_ = front(FX + sx * 0.25, FZ - 0.075 * HEAD_FAT * HEAD_SCALE + dz)
        if p_ is None:
            continue
        a = p_ + Vector((0, -0.01, 0))
        curve_tube("Whisker", [a, a + Vector((sx * 0.18, -0.08, dz * 0.4)), a + Vector((sx * 0.38, -0.08, dz * 1.2 - 0.02)), a + Vector((sx * 0.6, -0.05, dz * 2.2 - 0.05))], 0.003, mat((0.95, 0.93, 0.98), 0.5))

# ------------------------------------------------------------------ toe gaps: thin dark-lavender creases (shadow between the toes) on the front of every paw
M_TOE = mat((0.50, 0.44, 0.62), 0.9)
_pp = [v.co.copy() for v in me.vertices if v.co.z < -0.80 and v.co.y < 0.4]
_cl = []
for q in _pp:
    for c in _cl:
        if (c[0] - q).xy.length < 0.22:
            c.append(q); break
    else:
        _cl.append([q])
for c in _cl:
    if len(c) < 15:
        continue
    cx_ = sum(q.x for q in c) / len(c); ymin = min(q.y for q in c); zmin = min(q.z for q in c)
    for dx in (-0.034, 0.034):
        pts_ = []
        for k in range(7):
            zz = zmin + 0.014 + 0.075 * k / 6
            xx = cx_ + dx * (1.0 + 0.25 * k / 6)                        # creases fan out a little going up
            h = bvh.ray_cast(Vector((xx, ymin - 0.25, zz)), Vector((0, 1, 0)), 0.6)
            if h[0] is not None:
                pts_.append(h[0] + h[1] * 0.004)
        if len(pts_) >= 3:
            curve_tube("ToeGap", pts_, 0.0065, M_TOE)

# ------------------------------------------------------------------ halo, collar, gem
top = bvh.ray_cast(Vector((FX, -0.52, 3.0)), Vector((0, 0, -1)))
hp = Vector((FX, -0.50, (top[0].z if top[0] else 0.64) + 0.24))
ring = lambda rx, ry, tilt, n=72: [Vector((rx * math.cos(a), ry * math.sin(a) * math.cos(tilt), ry * math.sin(a) * math.sin(tilt))) for a in [i * 2 * math.pi / n for i in range(n)]]
curve_tube("Halo", [hp + q for q in ring(0.30, 0.26, math.radians(-14))], 0.022, M_GOLD, True)
curve_tube("Halo2", [hp + Vector((0, 0, 0.05)) + q for q in ring(0.24, 0.21, math.radians(-22))], 0.014, M_GOLD, True)
star3d("HaloStar", hp + Vector((0, -0.02, 0.02)), 0.18)
star3d("HaloStar2", hp + Vector((0.38, -0.03, 0.10)), 0.07)


def neck_ring(n=72, rx=0.30, ry=0.27, cy=-0.47, zf=-0.10, tilt=0.12, off=0.025):
    """collar that really hugs the neck: a small ellipse (front low, back a touch higher) pushed onto the surface by rays from outside; never follows the wings / shoulders"""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        dx, dy = math.sin(a), math.cos(a)                  # a=0 -> +Y (back), a=pi -> -Y (front)
        nom = (rx * dx) ** 2 + (ry * dy) ** 2
        rnom = math.sqrt(nom)
        z = zf + tilt * ((cy + ry * dy) - (cy - ry)) / (2 * ry)
        c = Vector((FX, cy, z)); dv = Vector((dx, dy, 0)).normalized()
        h = bvh.ray_cast(c + dv * 1.5, -dv)
        rr = (h[0] - c).length if h[0] is not None else rnom
        rn = rnom
        rr = rn                                                        # a clean round ellipse: following the (edited) head surface made the ring wobbly
        pts.append((a, c, dv, rr))
    sm = []
    for i in range(n):
        v = sum(pts[(i + j) % n][3] for j in range(-3, 4)) / 7
        sm.append(pts[i][1] + pts[i][2] * (v + off))
    return sm


curve_tube("Collar", neck_ring(), 0.026, M_GOLD, True)
pp, _ = front(FX, -0.19)
gc = (pp if pp else Vector((FX, -0.6, -0.19))) + Vector((0, -0.035, 0))
diamond("PendantPlate", gc + Vector((0, 0.01, 0)), 0.24, 0.30, M_GOLD)
diamond("Gem", gc + Vector((0, -0.02, 0)), 0.16, 0.21, M_GEM)

# ------------------------------------------------------------------ bow, ribbons, tail star (on the back, between the wings)
def top_at(x, y, dflt):
    h = bvh.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
    return h[0].z if h[0] is not None else dflt


BY = -0.04                                         # bow sits on the withers, between the wing roots (the back's highest point), not on the rump
bow = Vector((FX, BY, top_at(FX, BY, -0.12) + 0.03))
bow_parts = []


def bow_loop(name, sx, scale, m, lift, y0):
    """one puffy teardrop loop of the bow in the X/Z plane (faces +Y = the viewer behind the cat); filled fan + subsurf = a soft cloth loop"""
    b = bmesh.new(); N = 28; ring = []
    for i in range(N):
        a = 2 * math.pi * i / N
        x = 0.17 + 0.16 * math.cos(a)
        zz = 0.105 * math.sin(a) * (0.30 + 0.70 * min(1.0, x / 0.30)) + 0.035 * x     # pinched at the knot, loop tilts up a little
        ring.append(b.verts.new((sx * x * scale, y0 + 0.012 * math.sin(a * 2), zz * scale)))
    cen = b.verts.new((sx * 0.17 * scale, y0 + lift, 0.03 * 0.17 * scale))
    for i in range(N):
        b.faces.new((ring[i], ring[(i + 1) % N], cen))
    bmesh.ops.solidify(b, geom=list(b.faces), thickness=0.014)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mm = bpy.data.meshes.new(name); b.to_mesh(mm); b.free()
    ob = link(bpy.data.objects.new(name, mm), m); ob.location = bow
    ob.modifiers.new("Sub", "SUBSURF").levels = 2
    bow_parts.append(ob)
    return ob


for sx in (-1, 1):
    bow_loop("BowLoop", sx, 1.0, M_BLUE, 0.055, 0.05)
    bow_loop("BowLoopIn", sx, 0.62, mat((0.62, 0.78, 1.0), 0.5), 0.07, 0.062)          # lighter inner fold
    rp, zl = [], bow.z
    for k in range(15):                           # ribbon tails run back along the spine, follow the surface, then hang off the rump toward the tail
        t = k / 14; y = BY + 0.07 + 0.93 * t; x = FX + sx * (0.04 + 0.08 * t + 0.03 * math.sin(t * 6))
        zl = max(top_at(x, y, zl - 0.05) + 0.04, zl - 0.12) if t < 0.65 else max(zl - 0.05, -0.50)
        rp.append(Vector((x, y, zl)))
    bow_parts.append(ribbon("BackRibbon", rp, 0.085, lambda t: Vector((1.0, 0.0, 0.25)).normalized(), M_BLUE, 0.4))
# knot: a small rounded block in the middle of the loops
kb = bmesh.new(); bmesh.ops.create_uvsphere(kb, u_segments=20, v_segments=12, radius=1.0)
for v_ in kb.verts:
    v_.co = Vector((v_.co.x * 0.075, v_.co.y * 0.06, v_.co.z * 0.065))
km = bpy.data.meshes.new("BowKnot"); kb.to_mesh(km); kb.free()
knot = link(bpy.data.objects.new("BowKnot", km), M_BLUE); knot.location = bow + Vector((0, 0.065, 0.0)); bow_parts.append(knot)
# star: separate gold 4-point star standing on the knot, facing the viewer behind the cat
bow_parts.append(star3d("BowStar", bow + Vector((0, 0.135, 0.015)), 0.115))
bow_set = bpy.data.objects.new("P2_BowSet", None); sc.collection.objects.link(bow_set); bow_set.parent = root
for o in bow_parts:
    o.parent = bow_set; o.matrix_parent_inverse.identity()
if not globals().get("SHOW_BOW", True):                  # SHOW_BOW = False before running -> no bow set (user asked to try without it)
    for o in bow_parts + [bow_set]:
        bpy.data.objects.remove(o, do_unlink=True)

tail_pts = [v.co for v in me.vertices if v.co.y > 0.45 and v.co.z < -0.3]
if tail_pts:
    tp = max(tail_pts, key=lambda q: q.y)
    star3d("TailStar", Vector((tp.x, tp.y - 0.08, tp.z + 0.12)), 0.14)
rnd = random.Random(4)
for k in range(8):
    a = rnd.uniform(0, 6.28)
    star3d("Spark", Vector((1.3 * math.cos(a), 1.0 * math.sin(a), rnd.uniform(-0.3, 1.0))), rnd.uniform(0.04, 0.07))

# ------------------------------------------------------------------ viewport: Material Preview so the user can look live
_eng = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = next((e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in _eng), sc.render.engine)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        for sp in area.spaces:
            if sp.type == "VIEW_3D":
                sp.shading.type = "MATERIAL"
print("paint2 ok")
