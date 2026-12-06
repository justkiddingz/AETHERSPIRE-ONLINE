"""
Re-export ONLY the desert prop meshes that had faces pointing INWARD (user 2026-12-06: "many props look like the skin is not complete on all sides").
Found by welding each prop across its colour parts and recalculating normals on every closed island (30 objects, 968 faces fixed in scene DesertKit2).
This script exports just those objects in the same format / same origin
rule as export_desert_glb.py (bake to studs x 2.85 relative to the prop's G_ handle, re-centre on own bbox), so the bbox / Size of the
Studio MeshParts stays identical and only their MeshId has to be swapped.
Run inside Blender (scene DesertKit2 loaded):  exec(open(r"<repo>/Assets/Blender/scripts/export_rockfix_glb.py", encoding="utf-8").read())
"""
import bpy, json, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Desert")
NAMES = ["AmberCrystals_amberDeep.001","AmberCrystals_rock.001","AmberCrystals_rockPale.001","BonePile_sandLight","BuriedStairs_sandLight","ButteSmall_red2","ButteSmall_red3","ButteSmall_red4","ColossusSeated_lime","CrackedClay_clay1","CrackedClay_clay2","CrackedClay_clay3","FriezeWall_sandLight","HoodooCluster_red2","HoodooCluster_red5","MesaL_red2","MesaL_red3","MesaM_red2","MesaM_red3","ObeliskTall_lime","RibcageGiant_bone","RibcageGiant_boneDark","RibcageGiant_rockPale","RibcageGiant_sand","RibcageGiant_sandLight","SpineArc_bone","SpineArc_boneDark","SpineArc_sandLight","WagonWreck_rockPale","Ziggurat_lime"]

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
    parts[__import__("re").sub(r"\.\d+$", "", ob.name)] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                      "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
for cp, name in copies:
    import re as _re
    clean = _re.sub(r"\.\d+$", "", name)
    cp.name = clean + "_E"
    cp.data.name = clean
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for cp, _ in copies:
    cp.select_set(True)
glb = os.path.join(OUT, "FaceFix.glb")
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
