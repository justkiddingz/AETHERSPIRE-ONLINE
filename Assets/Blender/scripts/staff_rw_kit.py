"""STAFF REWORK game meshes (approved preview staff_rework_all.py, user 2026-12-08 "เอาเข้าเกมได้").
Same mapping as bow_rw_kit.py: authored with loc3(roblox) -> blender (-x, z, y), so a mesh's local coords in game = the numbers here.
Rings / stars are unit radius in the XZ plane, crystals are radius 1 / height 1 (scaled r, h, r in game), emblem pieces are in
the XY plane with +Z toward the viewer.
Export: Assets/Blender/StaffRework/StaffReworkKit.glb -> Studio ReplicatedStorage.Assets.FX.StaffReworkFX
"""
import os, math
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(compile(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_rw_kit.py"), encoding="utf-8").read()
             .split("# ---------------- great bow limbs")[0]
             .replace('"BowReworkKit"', '"StaffReworkKit"'), "kit_head", "exec"))
OUT = os.path.join(REPO, "Assets", "Blender", "StaffRework", "StaffReworkKit.glb")


def V(*p):
    return bm.verts.new(loc3(*p))


def band(rows):
    """closed 4-sided tube through the rows of vertices"""
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])


def ring(name, tube, gaps=0, n=48):
    global bm
    bm = bmesh.new()
    rows = [[V(math.cos(a) * (1 + dx), dy, math.sin(a) * (1 + dx)) for dx, dy in ((tube, 0), (0, tube), (-tube, 0), (0, -tube))]
            for a in [i / n * math.tau for i in range(n)]]
    for i in range(n):
        if gaps and i % gaps == gaps - 1:
            continue
        band([rows[i], rows[(i + 1) % n]])
    finish(name, bm)


def star(name, points, skip, tube):
    global bm
    bm = bmesh.new()
    pts = [Vector((math.cos(i / points * math.tau), 0, math.sin(i / points * math.tau))) for i in range(points)]
    for i in range(points):
        p, q = pts[i], pts[(i + skip) % points]
        side = (q - p).cross(Vector((0, 1, 0))).normalized() * tube
        up = Vector((0, tube, 0))
        band([[V(*(o + d)) for d in (side, up, -side, -up)] for o in (p, q)])
    finish(name, bm)


def crystal(name, base, half=None, sides=6):
    """half = None: whole crystal; 0 / 1: every other column of faces (the two halves are coloured differently in game)"""
    global bm
    bm = bmesh.new()
    rows = [[V(math.cos(k / sides * math.tau) * r, y, math.sin(k / sides * math.tau) * r) for k in range(sides)]
            for y, r in ((base, 1.0), (0.68, 0.82))]
    lo, hi = V(0, 0, 0), V(0, 1, 0)
    for k in range(sides):
        if half is not None and k % 2 != half:
            continue
        j = (k + 1) % sides
        bm.faces.new([lo, rows[0][j], rows[0][k]])
        bm.faces.new([rows[0][k], rows[0][j], rows[1][j], rows[1][k]])
        bm.faces.new([rows[1][k], rows[1][j], hi])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    if half is None:
        finish(name, bm)
    else:
        # open surfaces: keep the winding as built (recalculating normals on half a shell can flip it)
        o = finish(name, bm)
        flip = [p for p in o.data.polygons if p.normal.dot(p.center - Vector((0, 0, p.center.z))) < 0]
        if flip:
            b2 = bmesh.new()
            b2.from_mesh(o.data)
            b2.faces.ensure_lookup_table()
            bmesh.ops.reverse_faces(b2, faces=[b2.faces[p.index] for p in flip])
            b2.to_mesh(o.data)
            b2.free()


def helix(name, r0, r1, height, turns, tube, n=48):
    global bm
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        u = i / n
        a = u * turns * math.tau
        r = r0 + (r1 - r0) * u
        c = Vector((math.cos(a) * r, u * height, math.sin(a) * r))
        out = Vector((math.cos(a), 0, math.sin(a))) * tube
        rows.append([V(*(c + d)) for d in (out, Vector((0, tube, 0)), -out, Vector((0, -tube, 0)))])
    band(rows)
    finish(name, bm)


ring("Ring", 0.035)
ring("RingThin", 0.016)
ring("RingHair", 0.0068)
ring("RingFat", 0.075, n=32)
ring("RingGap", 0.016, 6)
ring("RingGapHair", 0.0065, 6, 72)
ring("RingGap4", 0.03, 4, 32)
for nm, p, s, t in (("Star62", 6, 2, 0.018), ("Star83", 8, 3, 0.018), ("Star102", 10, 2, 0.018), ("Star52", 5, 2, 0.018),
                    ("Star63", 6, 3, 0.045), ("Star125", 12, 5, 0.0055)):
    star(nm, p, s, t)
for nm, base in (("Shard", 0.18), ("Gem", 0.45)):
    crystal(nm, base)
    crystal(nm + "A", base, 0)
    crystal(nm + "B", base, 1)
helix("Tail", 1.0, 0.033, 6.0, 1.3, 0.093)
helix("Gust", 1.0, 0.62, 0.35, 0.8, 0.011)


# ---------------- buff emblem pieces (XY plane, turned to face the screen in game)
def flat(name, polys, depth):
    global bm
    bm = bmesh.new()
    for poly in polys:
        prism(bm, [(x, y, depth + 0.02) for x, y in poly], 0.04)
    finish(name, bm)


def arc(r0, r1, a0, a1, n=24):
    out = []
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        out.append([(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0),
                    (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)])
    return out


def bar(x0, y0, x1, y1, w):
    d = Vector((x1 - x0, y1 - y0))
    nn = Vector((-d.y, d.x)).normalized() * w
    return [(x0 + nn.x, y0 + nn.y), (x1 + nn.x, y1 + nn.y), (x1 - nn.x, y1 - nn.y), (x0 - nn.x, y0 - nn.y)]


def chevron(cx, cy, s):
    return [bar(cx - s, cy - s * 0.6, cx, cy, 0.07), bar(cx, cy, cx + s, cy - s * 0.6, 0.07)]


def star4(cy, big, small):
    return [((big if k % 2 == 0 else small) * math.cos(math.pi / 2 + k * math.pi / 4),
             cy + (big if k % 2 == 0 else small) * math.sin(math.pi / 2 + k * math.pi / 4)) for k in range(8)]


flat("EmDisc", [[(math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75) for i in range(32)]], -0.12)
flat("EmRing", arc(1.82, 1.96, 0, math.tau, 56), 0.0)
flat("EmArcA", arc(1.52, 1.66, 0.4, 3.5), 0.03)
flat("EmArcB", arc(1.28, 1.4, -1.0, 2.1), 0.04)
flat("SymGem", [[(0, 1.2), (0.7, 0.3), (0.45, -0.65), (0, -1.15), (-0.45, -0.65), (-0.7, 0.3)]], 0.08)
flat("SymStarI", [star4(0.05, 0.62, 0.16)], 0.14)
flat("SymChev", chevron(-1.05, 0.35, 0.25) + chevron(-1.05, -0.05, 0.25) + chevron(1.05, 0.35, 0.25) + chevron(1.05, -0.05, 0.25), 0.12)
flat("SymClock", arc(0.78, 0.9, 0, math.tau, 40), 0.08)
flat("SymHands", [bar(0, 0, 0, 0.75, 0.08), bar(0, 0, 0.48, -0.28, 0.08)], 0.14)
flat("SymTurn", arc(1.02, 1.14, math.radians(-200), math.radians(70), 36) + [[(-0.9, -0.45), (-1.28, -0.2), (-0.84, -0.02)]], 0.12)
flat("SymDrop", [[(0, 1.15)] + [(0.7 * math.cos(math.radians(35 - k * 250 / 20)), -0.28 + 0.7 * math.sin(math.radians(35 - k * 250 / 20))) for k in range(21)]], 0.08)
flat("SymStarS", [star4(-0.3, 0.4, 0.1)], 0.14)
_ar = []
for x in (-1.1, 1.1):
    _ar += [bar(x, -0.45, x, 0.2, 0.08), [(x - 0.26, 0.15), (x + 0.26, 0.15), (x, 0.55)]]
flat("SymArrows", _ar, 0.12)

for name, pt in (("REF", (0, 0, 0)), ("AXIS", (1, 2, 3))):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.1)
    for v in bm.verts:
        v.co += Vector(loc3(*pt))
    finish(name, bm)

for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
bpy.context.window.scene = prev
print("[STAFF KIT]", len(made), "meshes", sum(len(o.data.polygons) for o in made), "faces ->", os.path.getsize(OUT))
