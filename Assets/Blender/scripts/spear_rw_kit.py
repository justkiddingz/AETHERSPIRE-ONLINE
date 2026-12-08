"""SPEAR REWORK game meshes (approved preview spear_rework_all.py, user 2026-12-08 "เอาเข้าเกมได้เลย").
Same mapping as bow_rw_kit.py: authored with loc3(roblox) -> blender (-x, z, y), so a mesh's local coords in game = the numbers here.
Export: Assets/Blender/SpearRework/SpearReworkKit.glb -> Studio ReplicatedStorage.Assets.FX.SpearReworkFX
"""
import os, math
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(compile(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_rw_kit.py"), encoding="utf-8").read()
             .split("# ---------------- great bow limbs")[0]
             .replace('"BowReworkKit"', '"SpearReworkKit"'), "kit_head", "exec"))
OUT = os.path.join(REPO, "Assets", "Blender", "SpearRework", "SpearReworkKit.glb")


def shell(bm, rows, th=0.03):
    """rows = [(a, b)] roblox points of a ribbon; made as a thin closed band (Roblox meshes are single sided)"""
    quads = []
    for a, b, off in rows:
        quads.append([bm.verts.new(loc3(*(p + off * s))) for p, s in ((a, th), (b, th), (b, -th), (a, -th))])
    for p, q in zip(quads, quads[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new([p[i], q[i], q[j], p[j]])
    bm.faces.new(quads[0])
    bm.faces.new(quads[-1][::-1])


def helix(name, r0, r1, height, turns, width, n=36):
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        u = i / n
        a = u * turns * math.tau
        r = r0 + (r1 - r0) * u
        w = width * max(0.04, math.sin(math.pi * u))
        c = Vector((math.cos(a) * r, u * height, math.sin(a) * r))
        rows.append((c + Vector((0, w, 0)), c - Vector((0, w, 0)), Vector((math.cos(a), 0, math.sin(a)))))
    shell(bm, rows)
    finish(name, bm)


def arm(name, r0, r1, sweep, width, lift=0.0, n=32):
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        u = i / n
        a = u * sweep
        r = r0 + (r1 - r0) * u
        w = width * math.sin(math.pi * u) ** 0.7 + 0.03
        y = lift * u
        d = Vector((math.cos(a), 0, math.sin(a)))
        rows.append((d * (r + w) + Vector((0, y, 0)), d * (r - w) + Vector((0, y, 0)), Vector((0, 1, 0))))
    shell(bm, rows)
    finish(name, bm)


def crescent(name, width, span=2.2, n=24):  # radius 1, XY plane, bulging toward +Y
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - span / 2 + span * u
        w = width * math.sin(math.pi * u) + 0.012
        d = Vector((math.cos(a), math.sin(a), 0))
        rows.append((d, d * (1 - w), Vector((0, 0, 1))))
    shell(bm, rows, 0.02)
    finish(name, bm)


helix("Drill", 1.7, 0.05, 6.5, 1.6, 0.34)
helix("Wrap", 1.0, 0.2, 5.0, 2.2, 0.18)
helix("Funnel", 1.6, 3.4, 8.0, 2.4, 0.36)
helix("Column", 2.3, 2.3, 22.0, 3.6, 0.55, 90)
helix("Jet", 1.8, 0.55, 4.0, 1.5, 0.3)
helix("Armor", 2.2, 1.6, 6.6, 1.5, 0.28)
helix("Wall", 3.7, 3.7, 6.4, 1.15, 0.22)
helix("Coil", 1.95, 1.95, 0.55, 1.05, 0.16)
arm("Arm", 1.6, 10.5, 3.4, 0.75, 0.8)
arm("ArmThin", 2.4, 10.5, 3.4, 0.35, 0.8)
arm("Swirl", 1.0, 4.2, 4.4, 0.4)
arm("Legs", 1.7, 1.5, 3.6, 0.22, 0.5)
arm("Under", 0.5, 2.4, 3.8, 0.35, -0.9)
crescent("Cres", 0.39)
crescent("CresThin", 0.13)


def ring(name, width, gaps=True):  # radius 1, XZ plane
    bm = bmesh.new()
    for i in range(48):
        if gaps and i % 12 in (10, 11):
            continue
        prism(bm, [(math.cos(j / 48 * math.tau) * r, 0, math.sin(j / 48 * math.tau) * r) for j, r in ((i, 1), (i + 1, 1), (i + 1, 1 + width), (i, 1 + width))], 0.04)
    finish(name, bm)


ring("RingGap", 0.13)
ring("RingThin", 0.07)


def star(name, n):  # radius 1, XZ plane
    bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau
        r = 1.0 if i % 2 == 0 else 0.55
        prism(bm, [(math.cos(a - 0.15) * 0.2, 0, math.sin(a - 0.15) * 0.2), (math.cos(a) * r, 0, math.sin(a) * r),
                   (math.cos(a + 0.15) * 0.2, 0, math.sin(a + 0.15) * 0.2)], 0.05)
    finish(name, bm)


star("Burst", 12)
star("Burst16", 16)

# spear head: length 6 (y 0..6), width 1.5, two crossed plates
bm = bmesh.new()
out = [(0.0, 0.0), (0.32, 0.12), (0.5, 0.32), (0.27, 0.68), (0.0, 1.0)]
pts = [(w * 1.5, y * 6.0) for w, y in out] + [(-w * 1.5, y * 6.0) for w, y in reversed(out[1:-1])]
prism(bm, [(x, y, 0) for x, y in pts], 0.14)
prism(bm, [(0, y, x * 0.45) for x, y in pts], 0.11)
finish("Blade", bm)

# leaf
bm = bmesh.new()
P = [(0.11, 0, 0), (-0.11, 0, 0), (0, 0.32, 0), (0, -0.32, 0), (0, 0, 0.04), (0, 0, -0.04)]
v = [bm.verts.new(loc3(*p)) for p in P]
for a in (0, 1):
    for b in (2, 3):
        for c in (4, 5):
            bm.faces.new([v[a], v[b], v[c]])
finish("Leaf", bm)


# ---------------- buff emblem, XY plane (turned to face the screen in game)
def flat(name, polys, th=0.05):
    bm = bmesh.new()
    for poly in polys:
        prism(bm, [(x, y, 0) for x, y in poly], th)
    finish(name, bm)


def arc(r0, r1, a0, a1, n=24):
    out_ = []
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        out_.append([(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0),
                     (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)])
    return out_


flat("EmDisc", [[(math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75) for i in range(32)]])
teeth = [[(math.cos(a - 0.13) * 2.02, math.sin(a - 0.13) * 2.02), (math.cos(a + 0.13) * 2.02, math.sin(a + 0.13) * 2.02),
          (math.cos(a + 0.1) * 2.38, math.sin(a + 0.1) * 2.38)] for a in [i / 8 * math.tau for i in range(8)]]
flat("EmRing", arc(1.8, 2.05, 0, math.tau, 48) + teeth)
flat("EmArcA", arc(1.45, 1.68, 0.3, 2.9))
flat("EmArcB", arc(1.5, 1.62, 3.5, 5.6))
flat("SymNeedle", [[(0, 1.5), (0.42, 0.35), (0, 0.55), (-0.42, 0.35)], [(-0.1, 0.55), (0.1, 0.55), (0.1, -1.3), (-0.1, -1.3)],
                   [(-0.62, -0.2), (-0.1, -0.55), (-0.1, -0.85)], [(0.62, -0.2), (0.1, -0.55), (0.1, -0.85)]], 0.08)
chev = []
for y, x in ((0.65, -0.1), (-0.05, 0.2), (-0.75, -0.1)):
    chev += [[(x - 0.9, y + 0.1), (x + 0.35, y + 0.1), (x + 0.35, y - 0.1), (x - 0.9, y - 0.1)],
             [(x + 0.2, y + 0.42), (x + 1.0, y), (x + 0.5, y)], [(x + 0.5, y), (x + 1.0, y), (x + 0.2, y - 0.42)]]
flat("SymSwift", chev, 0.08)
sp = []
for k in range(3):
    for i in range(14):
        u, w = i / 14, (i + 1) / 14
        a, b = k * 2.09 + u * 3.4, k * 2.09 + w * 3.4
        ra, rb = 0.15 + 1.15 * u, 0.15 + 1.15 * w
        ha, hb = 0.22 * (1 - u) + 0.02, 0.22 * (1 - w) + 0.02
        sp.append([(math.cos(a) * (ra - ha), math.sin(a) * (ra - ha)), (math.cos(b) * (rb - hb), math.sin(b) * (rb - hb)),
                   (math.cos(b) * (rb + hb), math.sin(b) * (rb + hb)), (math.cos(a) * (ra + ha), math.sin(a) * (ra + ha))])
flat("SymStorm", sp, 0.08)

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
print("[SPEAR KIT]", len(made), "meshes", sum(len(o.data.polygons) for o in made), "faces ->", os.path.getsize(OUT))
