"""
Re-export ONLY the desert boulder meshes whose faces were flipped (user 2026-12-06: "you can see through the rocks at some angles").
Cause: in RockBoulderL / RockBoulderM two triangles of the pale band (rockPale) faced INWARD -> back-face culled in Roblox -> a hole.
Fixed in the DesertKit2 scene (normal_flip of those faces); this script exports just those objects in the same format / same origin
rule as export_desert_glb.py (bake to studs x 2.85 relative to the prop's G_ handle, re-centre on own bbox), so the bbox / Size of the
Studio MeshParts stays identical and only their MeshId has to be swapped.
Run inside Blender (scene DesertKit2 loaded):  exec(open(r"<repo>/Assets/Blender/scripts/export_rockfix_glb.py", encoding="utf-8").read())
"""
import bpy, json, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Desert")
NAMES = ["RockBoulderL_rockPale", "RockBoulderM_rockPale"]

sc = bpy.data.scenes["DesertKit2"]
bpy.context.window.scene = sc
objs = [bpy.data.objects[n] for n in NAMES]
tmp = bpy.data.collections.new("_export_tmp")
sc.collection.children.link(tmp)
parts, copies = {}, []
for ob in objs:
    me = ob.data.copy()
    org = ob.parent.matrix_world.translation if ob.parent else Vector((0, 0, 0))
    me.transform(ob.matrix_world)
    for v in me.vertices:
        v.co = (v.co - org) * K
    vs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (lo + hi) / 2
    for v in me.vertices:
        v.co -= c
    cp = bpy.data.objects.new(ob.name + "_x", me)
    cp.location = c
    tmp.objects.link(cp)
    copies.append((cp, ob.name))
    parts[ob.name] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                      "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
for cp, name in copies:
    cp.name = name + "_E"
    cp.data.name = name
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for cp, _ in copies:
    cp.select_set(True)
glb = os.path.join(OUT, "RockFix.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
with open(os.path.splitext(glb)[0] + "_parts.json", "w") as f:
    json.dump(parts, f, indent=1)
for cp, _ in copies:
    me = cp.data
    bpy.data.objects.remove(cp, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print("[EXPORT]", glb, json.dumps(parts))
