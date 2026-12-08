"""THUNDER-DRAGON SPEAR game meshes, built from the SAME shape code as the approved preview spear_dragon_all.py.
One mesh per (shape, game colour): <Shape>_K black, <Shape>_G gold, <Shape>_P pale. Authored in roblox coords,
exported through loc3 -> blender (-x, z, y), so a mesh's local coords in game = the preview's numbers.
Export: Assets/Blender/SpearDragon/SpearDragonKit.glb -> Studio ReplicatedStorage.Assets.FX.SpearDragonFX
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "SpearDragon", "SpearDragonKit.glb")
SRC = open(os.path.join(SCR, "spear_dragon_all.py"), encoding="utf-8").read()
V = Vector


def loc3(x, y, z):
    return (-x, z, y)


prev = bpy.context.window.scene
SC = bpy.data.scenes.get("SpearDragonKit") or bpy.data.scenes.new("SpearDragonKit")
for o in list(SC.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.context.window.scene = SC
made = []
BLACK, DARK, BRONZE, GOLD, BRIGHT, PALE = "K", "G", "G", "G", "G", "P"


def finish(name, bm):
    for v in bm.verts:
        v.co = Vector(loc3(*v.co))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.name = name
    o = bpy.data.objects.new(name, me)
    o.name = name
    SC.collection.objects.link(o)
    made.append(o)


def hull_into(big, pts):
    part = bmesh.new()
    for p in pts:
        part.verts.new(p)
    bmesh.ops.convex_hull(part, input=part.verts)
    verts = {v: big.verts.new(v.co) for v in part.verts if v.link_faces}
    for f in part.faces:
        try:
            big.faces.new([verts[v] for v in f.verts])
        except ValueError:
            pass
    part.free()


def emit(name, parts):
    groups = {}
    for m, pts in parts:
        groups.setdefault(m, []).append(pts)
    for m, hulls in groups.items():
        big = bmesh.new()
        for pts in hulls:
            hull_into(big, pts)
        finish(f"{name}_{m}", big)


PARTS = {}


def multi(parts):
    return parts


# ------------------------------------------------------------------ the preview's own dragon / bolt shapes
exec(SRC[SRC.index("def mirror(pts):"):SRC.index("class Dragon:")])
exec(SRC[SRC.index("def bolt_mesh(m, width, kinks, seed):"):SRC.index("class Bolt:")])
emit("Head", dragon_head())
emit("Jaw", dragon_jaw())
emit("Seg", dragon_segment(0))
emit("Seg2", dragon_segment(1))
emit("ClawL", dragon_claw(-1))
emit("ClawR", dragon_claw(1))
emit("Tail", dragon_tail())
for i, seed in enumerate((11, 23, 37)):
    emit("Bolt%d" % (i + 1), bolt_mesh("G", 0.05, 6, seed))
    emit("Bolt%d" % (i + 1), bolt_mesh("P", 0.022, 6, seed))

# slash needle (unit length)
emit("Fang", [("G", [(0, -0.5, 0), (0.06, 0, 0), (-0.06, 0, 0), (0, 0, 0.012), (0, 0.5, 0)]),
              ("P", [(0, -0.46, 0), (0.024, 0, 0), (-0.024, 0, 0), (0, 0, 0.018), (0, 0.46, 0)])])
# ribbon trail segment (length 1 on Y, width 1 on X)
emit("Trail", [("G", [(0.5, 0, 0), (-0.5, 0, 0), (0.5, 1, 0), (-0.5, 1, 0), (0, 0.5, 0.06)])])
# the great nail blade
emit("Nail", [("G", [(0.75, 1.6, 0), (-0.75, 1.6, 0), (0, 4.6, 0), (0, 0, 0), (0, 1.6, 0.18), (0, 1.6, -0.18)]),
              ("P", [(0.25, 1.6, 0.2), (-0.25, 1.6, 0.2), (0, 4.0, 0.12), (0, 0.4, 0.12), (0, 1.6, 0.28)])])


def prism_pts(poly, th):  # flat polygon in XZ -> slab
    return [(x, -th / 2, z) for x, z in poly] + [(x, th / 2, z) for x, z in poly]


def ring_mesh(name, width, gaps):
    big = bmesh.new()
    n = 48
    for i in range(n):
        if gaps and i % 12 in (10, 11):
            continue
        q = [(math.cos(j / n * math.tau) * r, math.sin(j / n * math.tau) * r) for j, r in ((i, 1), (i + 1, 1), (i + 1, 1 + width), (i, 1 + width))]
        hull_into(big, prism_pts(q, 0.04))
    finish(name, big)


ring_mesh("RingWide_G", 0.12, True)
ring_mesh("Ring_G", 0.055, True)
ring_mesh("RingThin_G", 0.035, True)


def burst_mesh(name, n):
    big = bmesh.new()
    for i in range(n):
        a = i / n * math.tau
        r = 1.0 if i % 2 == 0 else 0.55
        tri = [(math.cos(a - 0.15) * 0.2, math.sin(a - 0.15) * 0.2), (math.cos(a) * r, math.sin(a) * r), (math.cos(a + 0.15) * 0.2, math.sin(a + 0.15) * 0.2)]
        hull_into(big, prism_pts(tri, 0.05))
    finish(name, big)


burst_mesh("Burst_G", 16)
burst_mesh("Burst_P", 10)


# ---------------- buff emblem pieces (XY, +Z toward the viewer)
def flat(name, polys, depth):
    big = bmesh.new()
    for poly in polys:
        a = [big.verts.new((x, y, depth)) for x, y in poly]
        b = [big.verts.new((x, y, depth + 0.04)) for x, y in poly]
        big.faces.new(a[::-1])
        big.faces.new(b)
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            big.faces.new([a[i], a[j], b[j], b[i]])
    finish(name, big)


def arc(r0, r1, a0, a1, n=24):
    return [[(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0), (math.cos(b) * r1, math.sin(b) * r1),
             (math.cos(a) * r1, math.sin(a) * r1)] for a, b in ((a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n) for i in range(n))]


spear = [(0.0, 1.4), (0.38, 0.7), (0.12, 0.35), (0.55, 0.2), (0.5, 0.0), (0.11, 0.12), (0.11, -1.25), (-0.11, -1.25), (-0.11, 0.12),
         (-0.5, 0.0), (-0.55, 0.2), (-0.12, 0.35), (-0.38, 0.7)]
zig = [(0.25, 1.3), (-0.55, -0.05), (-0.05, -0.05), (-0.3, -1.35), (0.6, 0.2), (0.08, 0.2), (0.55, 1.3)]
head = [(0.0, -1.1), (0.34, -0.55), (0.55, 0.25), (1.15, 1.2), (0.42, 0.72), (0.0, 0.95), (-0.42, 0.72), (-1.15, 1.2), (-0.55, 0.25), (-0.34, -0.55)]
flat("EmDisc_K", [[(math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75) for i in range(32)]], -0.12)
flat("EmRing_G", arc(1.82, 1.98, 0, math.tau, 56), 0.0)
flat("EmArcA_G", arc(1.52, 1.66, 0.4, 2.6), 0.03)
flat("EmArcB_G", arc(1.52, 1.66, 3.5, 5.7), 0.04)
flat("SymMark_G", [spear], 0.08)
flat("SymMarkCore_P", [[(x * 0.4, y * 0.8 + 0.1) for x, y in spear]], 0.13)
flat("SymBanner_G", [[(-0.95, y - 0.35), (0.0, y + 0.3), (0.95, y - 0.35), (0.95, y - 0.05), (0.0, y + 0.62), (-0.95, y - 0.05)] for y in (-0.75, -0.05, 0.65)], 0.08)
flat("SymBannerCore_P", [[(x * 0.45, y * 0.45) for x, y in zig]], 0.14)
flat("SymStorm_G", [head], 0.08)
flat("SymStormEyes_P", [[(0.14, 0.1), (0.42, 0.38), (0.34, 0.06)], [(-0.14, 0.1), (-0.42, 0.38), (-0.34, 0.06)]], 0.14)
flat("SymStormCore_G", [[(x * 0.3, y * 0.42 - 0.35) for x, y in zig]], 0.16)

for name, pt in (("REF", (0, 0, 0)), ("AXIS", (1, 2, 3))):
    big = bmesh.new()
    bmesh.ops.create_cube(big, size=0.1)
    for v in big.verts:
        v.co += Vector(pt)
    finish(name, big)

for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
bpy.context.window.scene = prev
print("[SPEAR DRAGON KIT]", len(made), "meshes", [o.name for o in made], OUT, os.path.getsize(OUT))
