"""GREATSWORD living-jaw game meshes (the Jaw class of gs_jaw_all.py). Local coords in game = preview coords (x width, y along the blade).
Export: Assets/Blender/GreatswordRework2/GsJawKit.glb -> Studio ReplicatedStorage.Assets.FX.GsReworkFX (added next to the older pieces).
"""
import os, math
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(compile(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bow_rw_kit.py"), encoding="utf-8").read()
             .split("# ---------------- great bow limbs")[0]
             .replace('"BowReworkKit"', '"GsJawKit"'), "kit_head", "exec"))
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordRework2", "GsJawKit.glb")
JB = 0.42
SEAM = [(0.0, JB)] + [(0.065 * (1 if i % 2 else -1), JB + (2.12 - JB) * i / 9) for i in range(1, 9)] + [(0.0, 2.12), (0.02, 2.22)]
OUTER = [(0.13, JB), (0.2, JB + 0.1), (0.23, 1.0), (0.38, 1.55), (0.47, 1.95), (0.45, 2.24), (0.30, 2.47), (0.13, 2.50), (0.12, 2.33)]


def flat_(bm, pts, t):
    prism(bm, [(x, y - JB, 0) for x, y in pts], t)


def tooth_(bm, a, b, tip, t):
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - JB)
    v = [bm.verts.new(loc3(*p)) for p in ((a[0], a[1] - JB, 0), (b[0], b[1] - JB, 0), (tip[0], tip[1] - JB, 0), (mid[0], mid[1], -t), (mid[0], mid[1], t))]
    for f in ((0, 3, 2), (3, 1, 2), (0, 2, 4), (4, 2, 1), (0, 4, 3), (3, 4, 1)):
        bm.faces.new([v[i] for i in f])


for side, tag in ((1, "R"), (-1, "L")):
    bm = bmesh.new()
    flat_(bm, [(side * x, z) for x, z in OUTER] + [(side * 0.008 + x, z) for x, z in reversed(SEAM)], 0.16)
    finish("JawBody" + tag, bm)
    bm = bmesh.new()
    rim = [(side * x, z) for x, z in OUTER]
    flat_(bm, rim + [(x - side * 0.045, z) for x, z in reversed(rim)], 0.19)
    finish("JawRim" + tag, bm)
    bm = bmesh.new()
    for k, i in enumerate(range(2, 9)):
        x, z = SEAM[i]
        size = 0.27 if (k + (side > 0)) % 2 else 0.17
        zz = z + (0.05 if side > 0 else -0.05)
        tooth_(bm, (x + side * 0.05, zz - size * 0.42), (x + side * 0.05, zz + size * 0.42), (x - side * size, zz + size * 0.12), 0.075)
    finish("JawTeeth" + tag, bm)
    bm = bmesh.new()
    for x, z in ((0.29, 1.3), (0.40, 1.68), (0.45, 2.05)):
        tooth_(bm, (side * x, z - 0.1), (side * x, z + 0.07), (side * (x + 0.2), z - 0.2), 0.05)
    finish("JawSpines" + tag, bm)
for name, rx, ry, t in (("JawEyeRim", 0.23, 0.19, 0.20), ("JawEye", 0.16, 0.13, 0.24), ("JawPupil", 0.035, 0.12, 0.27)):
    bm = bmesh.new()
    flat_(bm, [(math.cos(i / 10 * math.tau) * rx, JB + 0.06 + math.sin(i / 10 * math.tau) * ry) for i in range(10)], t)
    finish(name, bm)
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
for o in list(SC.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.scenes.remove(SC)
print("[GS JAW KIT]", len(made), "meshes ->", os.path.getsize(OUT))
