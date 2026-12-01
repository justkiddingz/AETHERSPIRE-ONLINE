"""
Export the chosen fountain statue (knight_statues.py K2 "Vigil") for Roblox (user 2026-12-01).
Joins the K2 objects (minus its preview plinth) into one mesh per material, scales by KNIGHT_SCALE, puts the origin
at the plinth top, decimates each mesh under the Roblox triangle cap, and exports
Assets/Blender/FountainV2/KnightStatue.glb + _parts.json (via export_building_glb.py).
The blade is switched to the aether glow material (the old statue's glowing sword).
Run knight_statues.py first, then:  exec(open(r"<repo>/Assets/Blender/scripts/export_knight_k2.py", encoding="utf-8").read())
"""
import os
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
KNIGHT_SCALE = 1.4
MAX_TRIS = 15000
src_scn = bpy.data.scenes["KnightStatues"]
GROUPS = {"ST_Stone": "stone", "ST_Gold": "gold", "ST_Aether": "aether", "ST_Dark": "dark"}

old = bpy.data.collections.get("KnightK2")
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new("KnightK2")
src_scn.collection.children.link(coll)
bpy.context.window.scene = src_scn

M = Matrix.Scale(KNIGHT_SCALE, 4) @ Matrix.Translation((-3.0, 0, 0))  # K2 stands at x = 3, plinth top z = 0
parts = {}
for ob in src_scn.collection.objects:
    # the crystal is not exported: in game the old spinning Fountain_aetherTop gem (+ light / sparkles) floats there
    if ob.type != "MESH" or not ob.name.startswith("K2_") or "Plinth" in ob.name or "Crystal" in ob.name:
        continue
    mname = ob.data.materials[0].name if ob.data.materials else "ST_Stone"
    if ob.name == "K2_Blade":
        mname = "ST_Aether"
    key = GROUPS.get(mname, "stone")
    me = ob.data.copy()
    me.transform(M @ ob.matrix_world)
    parts.setdefault(key, []).append(me)

for key, meshes in parts.items():
    obs = []
    for me in meshes:
        o = bpy.data.objects.new("tmp", me)
        coll.objects.link(o)
        obs.append(o)
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs):
        bpy.ops.object.join()
    j = obs[0]
    j.name = j.data.name = "Knight_" + key
    j.data.materials.clear()
    j.data.materials.append(bpy.data.materials["ST_" + {"stone": "Stone", "gold": "Gold", "aether": "Aether", "dark": "Dark"}[key]])
    j.data.calc_loop_triangles()
    n = len(j.data.loop_triangles)
    if n > MAX_TRIS:
        d = j.modifiers.new("Dec", "DECIMATE")
        d.ratio = MAX_TRIS / n * 0.97
        with bpy.context.temp_override(object=j, active_object=j):
            bpy.ops.object.modifier_apply(modifier="Dec")
    for p in j.data.polygons:
        p.use_smooth = True
    j["dh_origin"] = (0.0, 0.0, 0.0)
    j.data.calc_loop_triangles()
    print("[KNIGHT]", j.name, n, "->", len(j.data.loop_triangles), "tris")

EXPORT = [("KnightK2", os.path.join(REPO, "Assets", "Blender", "FountainV2", "KnightStatue.glb"))]
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "export_building_glb.py"), encoding="utf-8").read())
