"""DAGGER REWORK game meshes (approved preview dagger_rework_all.py, user 2026-12-08 "เอาเข้าเกมได้เลย").
Same mapping as staff_rw_kit.py: authored with loc3(roblox) -> blender (-x, z, y), so a mesh's local coords in game = the numbers here.
Needle = unit sliver (half width 1, length 1 on Y). Blade* = the ghost Nightfang blade (grip end at y 0, tip y 1, flat in XY).
Rings are unit radius in XZ. Emblem pieces are in XY with +Z toward the viewer.
Export: Assets/Blender/DaggerRework/DaggerReworkKit.glb -> Studio ReplicatedStorage.Assets.FX.DaggerReworkFX
"""
import os, math
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_staff = open(os.path.join(REPO, "Assets", "Blender", "scripts", "staff_rw_kit.py"), encoding="utf-8").read()
_staff = _staff.replace("StaffReworkKit", "DaggerReworkKit").replace('"StaffRework"', '"DaggerRework"')
exec(compile(_staff.split('ring("Ring", 0.035)')[0], "kit_a", "exec"))
exec(compile(_staff.split("# ---------------- buff emblem pieces")[1].split('flat("EmDisc"')[0].split("\n", 1)[1], "kit_b", "exec"))


def slab(name, poly, depth):
    global bm
    bm = bmesh.new()
    prism(bm, [(x, y, 0.0) for x, y in poly], depth * 2)
    finish(name, bm)


def needle():
    global bm
    bm = bmesh.new()
    lo, hi = V(0, -0.5, 0), V(0, 0.5, 0)
    mid = [V(*p) for p in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1))]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new([lo, mid[j], mid[k]])
        bm.faces.new([mid[k], mid[j], hi])
    finish("Needle", bm)


needle()
slab("BladeBody", [(0.05, 0.28), (0.12, 0.55), (0.09, 0.78), (-0.04, 1.0), (-0.075, 0.74), (-0.06, 0.48), (-0.075, 0.28)], 0.024)
slab("BladeEdge", [(0.12, 0.55), (0.09, 0.78), (-0.04, 1.0), (0.14, 0.82), (0.185, 0.54), (0.09, 0.27), (0.05, 0.28)], 0.012)
slab("BladeSpine", [(-0.012, 0.34), (0.022, 0.56), (-0.015, 0.82), (-0.03, 0.55)], 0.03)
slab("BladeGuard", [(0.17, 0.30), (0.0, 0.255), (-0.17, 0.30), (-0.02, 0.215), (0.02, 0.215)], 0.045)
slab("BladeGrip", [(0.035, 0.24), (0.03, 0.04), (0.0, 0.0), (-0.03, 0.04), (-0.035, 0.24)], 0.03)
ring("Ring", 0.035)
ring("RingThin", 0.016)
ring("RingFat", 0.075, n=32)
ring("RingGap", 0.016, 6)
ring("RingGap4", 0.03, 4, 32)
crystal("Shard", 0.18)
crystal("Drop", 0.7, sides=5)


def rot(poly, a):
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in poly]


DAGGER = [(0.0, 1.35), (0.24, 0.7), (0.16, -0.35), (0.5, -0.42), (0.5, -0.58), (0.1, -0.6), (0.1, -1.05), (-0.1, -1.05),
          (-0.1, -0.6), (-0.5, -0.58), (-0.5, -0.42), (-0.16, -0.35), (-0.24, 0.7)]
flat("EmDisc", [[(math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75) for i in range(32)]], -0.12)
flat("EmRing", arc(1.82, 1.96, 0, math.tau, 56), 0.0)
flat("EmArcA", arc(1.52, 1.66, 0.4, 3.0), 0.03)
flat("EmArcB", arc(1.52, 1.66, 3.6, 5.6), 0.04)
flat("SymEdgeDag", [rot(DAGGER, -0.7)], 0.08)
flat("SymEdgeCut", [bar(-0.55, -0.62, 0.62, 0.72, 0.05)], 0.12)
flat("SymGlint", [[((0.55 if k % 2 == 0 else 0.1) * math.cos(math.pi / 2 + k * math.pi / 4) + 0.55,
                    (0.55 if k % 2 == 0 else 0.1) * math.sin(math.pi / 2 + k * math.pi / 4) + 0.65) for k in range(8)]], 0.16)
_chev = []
for x in (-0.85, -0.1, 0.65):
    _chev += [bar(x - 0.2, 0.65, x + 0.35, 0.0, 0.14), bar(x + 0.35, 0.0, x - 0.2, -0.65, 0.14)]
flat("SymChev", _chev, 0.08)
flat("SymLine", [bar(-1.4, 0.0, 0.7, 0.0, 0.06)], 0.14)
flat("SymDagL", [rot(DAGGER, -0.75)], 0.08)
flat("SymDagR", [rot(DAGGER, 0.75)], 0.11)
flat("SymCres", arc(1.08, 1.2, math.radians(200), math.radians(340), 20), 0.14)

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
print("[DAGGER KIT]", len(made), "meshes", [o.name for o in made], OUT, os.path.getsize(OUT))
