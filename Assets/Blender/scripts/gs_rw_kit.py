"""GREATSWORD REWORK game meshes, "eruption and raging fire" (approved preview gs_rework_all.py, user 2026-12-08 "เอาเข้าเกมได้เลย").
Same mapping as the other *_rw_kit.py: authored with loc3(roblox) -> blender (-x, z, y), so local coords in game = the numbers here.
Export: Assets/Blender/GreatswordRework/GsReworkKit.glb -> Studio ReplicatedStorage.Assets.FX.GsReworkFX
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(compile(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_rw_kit.py"), encoding="utf-8").read()
             .split("# ---------------- great bow limbs")[0]
             .replace('"BowReworkKit"', '"GsReworkKit"'), "kit_head", "exec"))
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordRework", "GsReworkKit.glb")


def flat(name, polys, th):
    bm = bmesh.new()
    for poly in polys:
        prism(bm, [(x, y, 0) for x, y in poly], th)
    finish(name, bm)


def R(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------------- basalt column (height 4, base radius 0.7) and its two lava seams
def column(name, w0, w1, h, off=0.0):
    bm = bmesh.new()
    a = [bm.verts.new(loc3(math.cos(k / 5 * math.tau) * w0, 0, math.sin(k / 5 * math.tau) * w0 + off)) for k in range(5)]
    b = [bm.verts.new(loc3(math.cos(k / 5 * math.tau) * w1, h * (1 + 0.12 * (k % 2)), math.sin(k / 5 * math.tau) * w1 + off)) for k in range(5)]
    for k in range(5):
        bm.faces.new([a[k], a[(k + 1) % 5], b[(k + 1) % 5], b[k]])
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    finish(name, bm)


column("Rock", 0.7, 0.38, 4.0)
column("SeamF", 0.17, 0.05, 3.6, 0.55)
column("SeamB", 0.17, 0.05, 2.8, -0.55)


# ---------------- flame (height 4, width 2, two crossed plates), leaning either way
def flame(name, lean):
    pts = [(0, 0), (0.5, 0.14), (0.42, 0.4), (0.16, 0.62), (0.34, 0.82), (lean, 1.0), (0.02, 0.8), (-0.18, 0.6), (-0.34, 0.74), (-0.5, 0.4), (-0.38, 0.14)]
    bm = bmesh.new()
    prism(bm, [(x * 2.0, y * 4.0, 0) for x, y in pts], 0.1)
    prism(bm, [(0, y * 4.0, x * 1.1) for x, y in pts], 0.08)
    finish(name, bm)


flame("FlameA", 0.4)
flame("FlameB", -0.4)


# ---------------- ragged fire slash (radius 1, XY plane, bulging +Y): wide, middle, edge
def jag(name, thick, depth, span=2.6):
    n = 22
    outer, inner = [], []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - span / 2 + span * u
        tooth = 1.16 if i % 3 == 1 else 1.0
        outer.append((math.cos(a) * tooth, math.sin(a) * tooth))
        w = thick * math.sin(math.pi * u) + 0.01
        inner.append((math.cos(a) * (1 - w), math.sin(a) * (1 - w)))
    flat(name, [[outer[i], outer[i + 1], inner[i + 1], inner[i]] for i in range(n)], depth)


jag("JagWide", 0.46, 0.05)
jag("JagMid", 0.26, 0.09)
jag("JagEdge", 0.08, 0.13)

# ---------------- cracks in the floor (XY plane, radius ~5) and a lava line (length 1 along +y)
r = random.Random(11)
CRACKS = []
for i in range(9):
    a = i / 9 * math.tau + r.uniform(-0.2, 0.2)
    p, pts = Vector((0, 0, 0)), [(0.0, 0.0)]
    for _ in range(4):
        a2 = a + r.uniform(-0.5, 0.5)
        p = p + Vector((math.cos(a2), math.sin(a2), 0)) * 1.25 * r.uniform(0.8, 1.15)
        pts.append((round(p.x, 2), round(p.y, 2)))
    CRACKS.append(pts)
polys = []
for path in CRACKS:
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        d = Vector((x1 - x0, y1 - y0, 0))
        n = Vector((-d.y, d.x, 0)).normalized() * 0.13
        polys.append([(x0 + n.x, y0 + n.y), (x1 + n.x * 0.7, y1 + n.y * 0.7), (x1 - n.x * 0.7, y1 - n.y * 0.7), (x0 - n.x, y0 - n.y)])
flat("Cracks", polys, 0.05)
SEAM = [(0, 0), (0.45, 0.2), (-0.3, 0.42), (0.35, 0.66), (-0.12, 0.84), (0, 1.0)]
for name, w, th in (("Fissure", 0.34, 0.05), ("FissureHot", 0.12, 0.09)):
    flat(name, [[(x0 - w, y0), (x0 + w, y0), (x1 + w, y1), (x1 - w, y1)] for (x0, y0), (x1, y1) in zip(SEAM, SEAM[1:])], th)

# ---------------- broken stone
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.6)
rr = random.Random(5)
for v in bm.verts:
    v.co *= rr.uniform(0.7, 1.25)
finish("Chunk", bm)


# ---------------- spirals (flat ribbon wound round +Y)
def helix(name, r0, r1, height, turns, width, n=40):
    bm = bmesh.new()
    prevrow = None
    for i in range(n + 1):
        u = i / n
        a = u * turns * math.tau
        rad_ = r0 + (r1 - r0) * u
        w = width * max(0.04, math.sin(math.pi * u))
        c = (math.cos(a) * rad_, u * height, math.sin(a) * rad_)
        row = [bm.verts.new(loc3(c[0], c[1] + w, c[2])), bm.verts.new(loc3(c[0], c[1] - w, c[2]))]
        if prevrow:
            bm.faces.new([prevrow[0], row[0], row[1], prevrow[1]])
            bm.faces.new([bm.verts.new(v.co) for v in (prevrow[1], row[1], row[0], prevrow[0])])  # both sides in game
        prevrow = row
    finish(name, bm)


helix("Coil", 2.1, 1.5, 1.9, 1.15, 0.34, 36)
helix("Spiral", 1.3, 3.0, 7.5, 1.7, 0.5, 48)
helix("Snake", 1.7, 0.9, 5.0, 1.6, 0.22, 44)


# ---------------- rings / stars (XZ plane, radius 1), diamond
def ring(name, width, gaps=True):
    bm = bmesh.new()
    for i in range(48):
        if gaps and i % 12 in (10, 11):
            continue
        prism(bm, [(math.cos(j / 48 * math.tau) * rad_, 0, math.sin(j / 48 * math.tau) * rad_) for j, rad_ in ((i, 1), (i + 1, 1), (i + 1, 1 + width), (i, 1 + width))], 0.04)
    finish(name, bm)


ring("RingGap", 0.13)
ring("RingThin", 0.07, False)


def star(name, n):
    bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau
        rad_ = 1.0 if i % 2 == 0 else 0.55
        prism(bm, [(math.cos(a - 0.15) * 0.2, 0, math.sin(a - 0.15) * 0.2), (math.cos(a) * rad_, 0, math.sin(a) * rad_),
                   (math.cos(a + 0.15) * 0.2, 0, math.sin(a + 0.15) * 0.2)], 0.05)
    finish(name, bm)


star("Burst", 12)
star("Burst16", 16)

bm = bmesh.new()
v = [bm.verts.new(loc3(*p)) for p in ((0.5, 0, 0), (-0.5, 0, 0), (0, 0.5, 0), (0, -0.5, 0), (0, 0, 0.5), (0, 0, -0.5))]
for a in (0, 1):
    for b in (2, 3):
        for cc in (4, 5):
            bm.faces.new([v[a], v[b], v[cc]])
finish("Dia", bm)


# ---------------- buff emblems (XY plane, turned to face the screen in game)
def arc(r0, r1, a0, a1, n=24):
    out = []
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        out.append([(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0),
                    (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)])
    return out


flat("EmDisc", [[(math.cos(i / 8 * math.tau + math.pi / 8) * 1.9, math.sin(i / 8 * math.tau + math.pi / 8) * 1.9) for i in range(8)]], 0.05)
teeth = []
for i in range(8):
    a = i / 8 * math.tau
    pts = [(1.98, -0.34), (2.3, -0.1), (2.72, 0.42), (2.24, 0.24), (1.98, 0.3)]
    teeth.append([(math.cos(a) * rad_ - math.sin(a) * w, math.sin(a) * rad_ + math.cos(a) * w) for rad_, w in pts])
flat("EmRing", arc(1.78, 2.02, 0, math.tau, 48) + teeth, 0.05)
flat("EmArcA", arc(1.46, 1.66, 0.3, 2.9), 0.05)
flat("EmArcB", arc(1.5, 1.6, 3.5, 5.6), 0.05)
flat("SymBlade", [[(-0.28, -0.5), (0.28, -0.5), (0.24, 0.85), (0, 1.4), (-0.24, 0.85)], R(-0.75, -0.74, 0.75, -0.5), R(-0.14, -1.3, 0.14, -0.74)], 0.08)
flat("SymBladeFire", [[(s * x, y) for x, y in ((0.42, -0.35), (1.15, 0.05), (1.0, 0.55), (1.22, 1.05), (0.62, 0.62), (0.7, 0.2))] for s in (-1, 1)], 0.08)
flat("SymFang", [[(s * x, y) for x, y in ((0.2, 1.0), (1.05, 1.1), (0.62, -0.55))] for s in (-1, 1)], 0.08)
flat("SymFangLow", [[(s * x, y) for x, y in ((0.0, -1.2), (0.62, -1.05), (0.24, -0.05))] for s in (-1, 1)], 0.08)
flat("SymHeart", [[(0, -1.2), (0.95, -0.25), (1.15, 0.45), (0.85, 0.95), (0.4, 0.95), (0, 0.5), (-0.4, 0.95), (-0.85, 0.95), (-1.15, 0.45), (-0.95, -0.25)]], 0.08)
flat("SymHeartCrack", [[(-0.18, -0.6), (0.38, -0.12), (0.2, 0.18), (0.34, 0.55), (0, 0.22), (-0.3, 0.3), (-0.36, -0.2)]], 0.08)

for name, pt in (("REF", (0, 0, 0)), ("AXIS", (1, 2, 3))):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.1)
    for vv in bm.verts:
        vv.co += Vector(loc3(*pt))
    finish(name, bm)

for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
bpy.context.window.scene = prev
print("[GS KIT]", len(made), "meshes", sum(len(o.data.polygons) for o in made), "faces ->", os.path.getsize(OUT))
print("CRACKS", CRACKS)
