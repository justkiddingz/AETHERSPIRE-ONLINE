"""BOW REWORK game meshes (approved preview bow_rework_all.py, user 2026-12-08 "นำสกิลธนูเข้าเกมได้เลย").
Authored with loc3(roblox) -> blender (-x, z, y), the inverse of the importer, so a mesh's local coords in game = the numbers here.
REF = tiny cube at the origin, AXIS = tiny cube at roblox (1, 2, 3) (to verify the mapping after import).
Export: Assets/Blender/BowRework/BowReworkKit.glb  ->  Studio ReplicatedStorage.Assets.FX.BowReworkFX
"""
import bpy, bmesh, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "BowRework", "BowReworkKit.glb")

prev = bpy.context.window.scene
SC = bpy.data.scenes.get("BowReworkKit") or bpy.data.scenes.new("BowReworkKit")
bpy.context.window.scene = SC
for o in list(SC.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
made = []


def loc3(x, y, z):
    return (-x, z, y)


def finish(name, bm):
    old = bpy.data.meshes.get(name)
    if old:
        old.name = name + "_old"
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.name = name
    SC.collection.objects.link(o)
    made.append(o)
    return o


def prism(bm, pts, thick):
    """pts = roblox (x, y, z) outline in one plane; extruded `thick` along that plane's normal"""
    pts = [Vector(p) for p in pts]
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        n += pts[i].cross(pts[(i + 1) % len(pts)])
    n = n.normalized() if n.length > 1e-6 else Vector((0, 0, 1))
    a = [bm.verts.new(loc3(*(p - n * thick / 2))) for p in pts]
    b = [bm.verts.new(loc3(*(p + n * thick / 2))) for p in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([a[i], a[j], b[j], b[i]])


def tube(bm, pts, radii, sides=5):
    pts = [Vector(p) for p in pts]
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        rings.append([bm.verts.new(loc3(*(p + (u * math.cos(k / sides * math.tau) + w * math.sin(k / sides * math.tau)) * max(r, 0.01)))) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])


# ---------------- great bow limbs (rest / drawn, upper / lower, toothed / smooth, 3 colour layers)
def limb_outline(L, bend, layer, teeth):
    n = 9
    front, back = [], []
    for i in range(n + 1):
        u = i / n
        side_y = 0.55 + (L - 0.6 * bend * L / 6.4) * u
        z = (1.0 + 2.3 * bend) * u ** 2 - 0.75 * max(0.0, u - 0.8) ** 2 / 0.04
        w = 1.15 * (1 - u) + 0.28
        if layer == "body":
            front.append((side_y, z - w * 0.5))
            if i < n:
                um = (i + 0.35) / n
                ym = 0.55 + (L - 0.6 * bend * L / 6.4) * um
                zm = (1.0 + 2.3 * bend) * um ** 2
                front.append((ym, zm - w * 0.5 - teeth * (1 - um * 0.6)))
            back.append((side_y, z + w * 0.5))
        elif layer == "edge":
            front.append((side_y, z + w * 0.5 - 0.02))
            back.append((side_y, z + w * 0.5 + 0.2))
        else:
            front.append((side_y, z - 0.07))
            back.append((side_y, z + 0.07))
    return front + back[::-1]


for tname, teeth in (("T", 0.62), ("S", 0.12)):
    for side, sname in ((1, "Up"), (-1, "Dn")):
        L = 6.4 if side > 0 else 4.3
        for bend, bname in ((0, "Rest"), (1, "Drawn")):
            for layer, th in (("body", 0.6), ("edge", 0.72), ("core", 0.84)):
                pts = [(side * y, z) for y, z in limb_outline(L, bend, layer, teeth)]
                bm = bmesh.new()
                a = [bm.verts.new(loc3(-th / 2, y, z)) for y, z in pts]
                b = [bm.verts.new(loc3(th / 2, y, z)) for y, z in pts]
                bm.faces.new(a)
                bm.faces.new(b[::-1])
                for i in range(len(pts)):
                    j = (i + 1) % len(pts)
                    bm.faces.new([a[i], a[j], b[j], b[i]])
                for v in bm.verts:  # the S sweep sideways, so the bow reads from behind
                    v.co.x += side * 1.5 * math.sin(math.pi * min(1.0, abs(v.co.z) / (L + 0.55)))
                finish(f"Limb{tname}{sname}{bname}_{layer}", bm)


def diamond(name, rx, ry, rz):
    bm = bmesh.new()
    v = [bm.verts.new(loc3(*p)) for p in ((rx, 0, 0), (-rx, 0, 0), (0, ry, 0), (0, -ry, 0), (0, 0, rz), (0, 0, -rz))]
    for a in (0, 1):
        for b in (2, 3):
            for c in (4, 5):
                bm.faces.new([v[a], v[b], v[c]])
    finish(name, bm)


diamond("Dia", 0.5, 0.5, 0.5)

# ---------------- arrow heads (tail at the origin, flying -Z) and fletching
OUTLINES = {
    "saw": [(0.0, -13.2), (0.5, -11.4), (1.7, -9.7), (0.55, -10.35), (1.55, -8.4), (0.42, -9.3), (1.25, -7.4), (0.18, -8.7)],
    "lance": [(0.0, -11.0), (0.45, -9.4), (0.95, -8.0), (0.5, -8.2), (1.5, -6.2), (0.16, -7.6)],
    "heavy": [(0.0, -10.0), (1.25, -8.3), (1.15, -7.2), (0.5, -7.6), (0.95, -6.2), (0.22, -7.0)],
    "mini": [(0.0, -4.2), (0.42, -3.25), (0.1, -3.45)],
    "barb": [(0.0, -4.4), (0.45, -3.3), (0.16, -3.45), (0.5, -2.75), (0.08, -3.0)],
}
for style, outline in OUTLINES.items():
    pts = outline + [(-y, z) for y, z in reversed(outline[1:])]
    t = 0.18 if outline[0][1] < -6 else 0.08
    bm = bmesh.new()
    prism(bm, [(0, y, z) for y, z in pts], t)
    prism(bm, [(y, 0, z) for y, z in pts], t)
    finish("Head_" + style, bm)
bm = bmesh.new()
for k in range(3):
    a = k / 3 * math.tau
    prism(bm, [(math.cos(a) * rr, math.sin(a) * rr, z) for rr, z in ((0.15, -1.9), (1.15, -0.2), (1.0, 0.55), (0.62, -0.1), (0.15, 0.1))], 0.07)
finish("Fin", bm)


# ---------------- rings (XY plane, radius 1)
def ring(name, width, teeth=0, gaps=True):
    bm = bmesh.new()
    n = 48
    for i in range(n):
        if gaps and i % 12 in (10, 11):
            continue
        quad = []
        for j, outer in ((i, False), ((i + 1) % n, False), ((i + 1) % n, True), (i, True)):
            a = j / n * math.tau
            r = 1.0
            if outer:
                r += width * 2.4 if teeth and j % (n // teeth) == 0 else width
            quad.append((math.cos(a) * r, math.sin(a) * r, 0))
        prism(bm, quad, max(0.02, width * 0.35))
    finish(name, bm)


ring("RingThin", 0.045)
ring("RingTeeth", 0.1, 8)
ring("RingTeeth4", 0.14, 4)
ring("RingSolid", 0.14, 0, False)


# ---------------- star burst, crescent, spike, recoil wing (XY plane unless noted)
def burst(name, n, r0, r1):
    bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau
        rr = r1 if i % 2 == 0 else r1 * 0.55
        prism(bm, [(math.cos(a - 0.14) * r0, math.sin(a - 0.14) * r0, 0), (math.cos(a) * rr, math.sin(a) * rr, 0),
                   (math.cos(a + 0.14) * r0, math.sin(a + 0.14) * r0, 0)], 0.03)
    finish(name, bm)


burst("Burst", 14, 0.2, 1.0)


def arc(name, sweep, wfrac):  # radius 1, centred on +Y
    bm = bmesh.new()
    n = 16
    def row(i):
        u = i / n
        a = math.radians(90 - sweep / 2 + sweep * u)
        w = wfrac * max(0.05, math.sin(math.pi * u))
        return (math.cos(a), math.sin(a), 0), (math.cos(a) * (1 - w), math.sin(a) * (1 - w), 0)
    for i in range(n):
        o0, i0 = row(i)
        o1, i1 = row(i + 1)
        prism(bm, [o0, o1, i1, i0], 0.04)
    finish(name, bm)


arc("ArcWide", 150, 0.3)
arc("ArcThin", 100, 0.18)

bm = bmesh.new()
base = [bm.verts.new(loc3(math.cos(k / 4 * math.tau) * 0.22, 0, math.sin(k / 4 * math.tau) * 0.22)) for k in range(4)]
top = bm.verts.new(loc3(0, 1.0, 0))
for k in range(4):
    bm.faces.new([base[k], base[(k + 1) % 4], top])
bm.faces.new(base[::-1])
finish("Spike", bm)

for side, name in ((-1, "WingL"), (1, "WingR")):
    bm = bmesh.new()
    prism(bm, [(side * x, x * 0.18, z) for x, z in ((0.6, 0.0), (3.0, 0.7), (5.4, 2.6), (3.2, 1.9), (4.0, 3.6), (2.0, 2.2), (0.8, 1.2))], 0.08)
    finish(name, bm)

# ---------------- emblem symbols (XY plane, seen from -Z = the viewer's side after the screen turn)
bm = bmesh.new()
prism(bm, [(x, y, 0) for x, y in ((-1.25, 0), (-0.6, 0.55), (0, 0.72), (0.6, 0.55), (1.25, 0), (0.6, -0.55), (0, -0.72), (-0.6, -0.55))], 0.08)
finish("SymEye", bm)
bm = bmesh.new()
prism(bm, [(x, y, 0) for x, y in ((0, 1.05), (0.46, 0.38), (0.14, 0.45), (0.14, -0.55), (0.4, -0.95), (0, -0.74), (-0.4, -0.95),
                                  (-0.14, -0.55), (-0.14, 0.45), (-0.46, 0.38))], 0.08)
finish("SymArrowUp", bm)
bm = bmesh.new()
for i in range(4):
    a = i * math.pi / 2
    prism(bm, [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), 0) for x, y in ((-0.1, 0.45), (0.1, 0.45), (0.2, 1.25), (-0.2, 1.25))], 0.08)
finish("SymSights", bm)

# ---------------- vine cage (3 strands round a monster, height 4.2, base at the origin)
bm = bmesh.new()
for k in range(3):
    pts = []
    for i in range(24):
        u = i / 23
        a = k / 3 * math.tau + u * math.tau * 1.3
        r = 1.9 - 0.6 * u
        pts.append((math.cos(a) * r, u * 4.2, math.sin(a) * r))
    tube(bm, pts, [0.28 * (1 - i / 26) for i in range(24)])
finish("Vine", bm)

for name, p in (("REF", (0, 0, 0)), ("AXIS", (1, 2, 3))):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.1)
    for v in bm.verts:
        v.co += Vector(loc3(*p))
    finish(name, bm)

for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
bpy.context.window.scene = prev
print("[BOW KIT]", len(made), "meshes", sum(len(o.data.polygons) for o in made), "faces ->", OUT, os.path.getsize(OUT))
print([o.name for o in made])
