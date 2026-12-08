"""NINJA dagger game meshes: kunai A + shuriken 3 "Venom Wheel" (approved preview dagger_ninja_skills.py, user 2026-12-09).
Same mapping as dagger_rw_kit.py: authored with loc3(roblox) -> blender (-x, z, y), so local coords in game = the numbers here.
Kunai*: grip end at y 0, tip y 1, flat in XY. Wheel*: flat in XZ (normal Y), outer radius 1.
Export: Assets/Blender/DaggerNinja/DaggerNinjaKit.glb -> added into Studio ReplicatedStorage.Assets.FX.DaggerReworkFX
"""
import os, math
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_staff = open(os.path.join(REPO, "Assets", "Blender", "scripts", "staff_rw_kit.py"), encoding="utf-8").read()
_staff = _staff.replace("StaffReworkKit", "DaggerNinjaKit").replace('"StaffRework"', '"DaggerNinja"')
exec(compile(_staff.split('ring("Ring", 0.035)')[0], "kit_a", "exec"))
OUT = os.path.join(REPO, "Assets", "Blender", "DaggerNinja", "DaggerNinjaKit.glb")


def plate(name, polys, depth, axis):
    """closed extruded polygons. axis 'z': polygon in XY; axis 'y': polygon in XZ"""
    global bm
    bm = bmesh.new()
    for poly in polys:
        if axis == "z":
            a = [V(x, y, -depth) for x, y in poly]
            b = [V(x, y, depth) for x, y in poly]
        else:
            a = [V(x, -depth, y) for x, y in poly]
            b = [V(x, depth, y) for x, y in poly]
        faces = [bm.faces.new(a), bm.faces.new(b[::-1])]
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            faces.append(bm.faces.new([a[i], b[i], b[j], a[j]]))
        bmesh.ops.recalc_face_normals(bm, faces=faces)
    finish(name, bm)


def star(r, inner, sweep, points=6):
    out = []
    for i in range(points):
        a = i / points * math.tau
        for da, rr in ((0.0, inner), (sweep + 0.5, r), (sweep + 0.72, inner * 1.12)):
            b = a + da * math.tau / points
            out.append((math.cos(b) * rr, math.sin(b) * rr))
    return out


plate("WheelPlate", [star(1.0, 0.46, 0.28)], 0.05, "y")
plate("WheelEdge", [star(1.12, 0.45, 0.30)], 0.02, "y")
plate("KunaiBody", [[(0.0, 1.0), (0.13, 0.62), (0.035, 0.42), (-0.035, 0.42), (-0.13, 0.62)]], 0.03, "z")
plate("KunaiEdge", [[(0.0, 1.06), (0.17, 0.62), (0.05, 0.40), (0.035, 0.42), (0.13, 0.62), (0.0, 1.0), (-0.13, 0.62),
                     (-0.035, 0.42), (-0.05, 0.40), (-0.17, 0.62)]], 0.012, "z")
plate("KunaiSpine", [[(0.0, 0.9), (0.025, 0.62), (0.0, 0.48), (-0.025, 0.62)]], 0.037, "z")
plate("KunaiGrip", [[(0.035, 0.42), (0.03, 0.16), (-0.03, 0.16), (-0.035, 0.42)]], 0.03, "z")
_ring = []
for i in range(8):
    a, b = i / 8 * math.tau, (i + 1) / 8 * math.tau
    _ring.append([(math.cos(a) * 0.1, 0.08 + math.sin(a) * 0.1), (math.cos(b) * 0.1, 0.08 + math.sin(b) * 0.1),
                  (math.cos(b) * 0.062, 0.08 + math.sin(b) * 0.062), (math.cos(a) * 0.062, 0.08 + math.sin(a) * 0.062)])
plate("KunaiRing", _ring, 0.022, "z")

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
print("[NINJA KIT]", len(made), "meshes", [o.name for o in made], OUT, os.path.getsize(OUT))
