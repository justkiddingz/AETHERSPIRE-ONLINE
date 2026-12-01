"""
Export one fountain guardian statue for Roblox (user 2026-12-02 chose G2 Aether Stag, faceted "GuardianAngular" version).
Joins the chosen prefix's objects (minus the preview plinth) into one mesh per material, moves it to the origin
(plinth top), scales by GUARD_SCALE and exports Assets/Blender/FountainV2/<OUT_NAME>.glb + _parts.json.
Usage (inside Blender, after guardian_statues.py with GUARDIAN_STYLE = "angular"):
    GUARD = dict(scene="GuardianAngular", prefix="G2_", x=3.0, scale=1.3, out="GuardianStag")
    exec(open(r"<repo>/Assets/Blender/scripts/export_guardian.py", encoding="utf-8").read())
"""
import os
import bpy
from mathutils import Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
G = globals().get("GUARD") or dict(scene="GuardianAngular", prefix="G2_", x=3.0, scale=1.3, out="GuardianStag")
src_scn = bpy.data.scenes[G["scene"]]
bpy.context.window.scene = src_scn
KEYS = {"ST_Stone": "stone", "ST_Gold": "gold", "ST_Aether": "aether", "ST_Dark": "dark", "ST_Marble": "stone", "ST_Bronze": "stone",
        "ST_LushStone": "stone", "ST_LushCarve": "carve", "ST_LushLeaf": "leaf", "ST_LushLeaf2": "leafLight", "ST_LushVine": "vine",
        "ST_LushPetal": "petal", "ST_LushPollen": "pollen"}
cname = G["out"] + "_Export"
old = bpy.data.collections.get(cname)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(cname)
src_scn.collection.children.link(coll)
M = Matrix.Scale(G["scale"], 4) @ Matrix.Translation((-G["x"], 0, 0))
groups = {}
for ob in src_scn.collection.objects:
    if ob.type != "MESH" or not ob.name.startswith(G["prefix"]) or "Plinth" in ob.name:
        continue
    mname = ob.data.materials[0].name if ob.data.materials else "ST_Stone"
    me = ob.data.copy()
    me.transform(M @ ob.matrix_world)
    key = KEYS.get(mname, "stone")
    for part, k in G.get("split", {}).items():  # pieces that need their own MeshPart (e.g. a glowing collar)
        if part in ob.name:
            key = k
    groups.setdefault(key, []).append(me)
for key, meshes in groups.items():
    obs = []
    for me in meshes:
        o = bpy.data.objects.new("tmp", me)
        coll.objects.link(o)
        obs.append(o)
    if len(obs) > 1:
        with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs):
            bpy.ops.object.join()
    j = obs[0]
    j.name = j.data.name = G["out"] + "_" + key
    for p in j.data.polygons:
        p.use_smooth = False
    j["dh_origin"] = (0.0, 0.0, 0.0)
    j.data.calc_loop_triangles()
    print("[GUARD]", j.name, len(j.data.loop_triangles), "tris")
EXPORT = [(cname, os.path.join(REPO, "Assets", "Blender", "FountainV2", G["out"] + ".glb"))]
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "export_building_glb.py"), encoding="utf-8").read())
coll.hide_viewport = True
coll.hide_render = True
