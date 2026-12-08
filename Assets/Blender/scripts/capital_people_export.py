"""
Export the five capital shopkeepers (with their hand props) for Roblox (user 2026-12-07: "put them in the game").
Same format as town_npcs_export.py: scene CapitalPeople in the REST pose ->
  Assets/Blender/Capital/NPC/capital_people.glb         one object per figure + body part + colour, plus HRP anchors
  Assets/Blender/Capital/NPC/capital_people_parts.json  name -> {npc, part, rgb (sRGB 0-1), metal, rough, glow}
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/capital_people_export.py", encoding="utf-8").read())
"""
import json
import os

import bpy

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "Capital", "NPC")
NS = {"__name__": "capital_people", "REST_POSE": True}
exec(open(os.path.join(SCR, "capital_people.py"), encoding="utf-8").read(), NS)
src = NS["SC"]
GROUND = NS["N"]["GROUND"]


def srgb(c):
    return [round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4) for x in c[:3]]


ex = bpy.data.scenes.get("CapitalPeople_Export") or bpy.data.scenes.new("CapitalPeople_Export")
for ob in list(ex.collection.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
TAGS = [f[0] for f in NS["FIGS"]]
info, count, big = {}, {}, []
for ob in list(src.collection.all_objects):
    if ob.type != "MESH" or "fig" not in ob:
        continue
    tag = TAGS[ob["fig"]]
    part = ob["npc_part"]
    m = ob.data.materials[0]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    em = next((i for i in b.inputs if i.name in ("Emission Color", "Emission")), None)
    glow = b.inputs["Emission Strength"].default_value if em and max(em.default_value[:3]) > 0.01 else 0.0
    k = count.get((tag, part), 0) + 1
    count[(tag, part)] = k
    name = "%s__%s__%d" % (tag, part, k)
    cp = ob.copy()
    cp.data = ob.data.copy()
    cp.animation_data_clear()
    cp.name = name
    cp.data.name = name
    cp.data.materials.clear()
    plain = bpy.data.materials.get("EXP_plain") or bpy.data.materials.new("EXP_plain")
    cp.data.materials.append(plain)
    ex.collection.objects.link(cp)
    tris = sum(len(p.vertices) - 2 for p in cp.data.polygons)
    if tris > 10000:
        big.append((name, tris))
    info[name] = {"npc": tag, "part": part, "rgb": srgb(b.inputs["Base Color"].default_value),
                  "metal": round(b.inputs["Metallic"].default_value, 2), "rough": round(b.inputs["Roughness"].default_value, 2),
                  "glow": round(glow, 2), "src": m.name}
for i, tag in enumerate(TAGS):
    me = bpy.data.meshes.new("Anchor__" + tag)
    s = 0.1
    v = [(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    a = bpy.data.objects.new("Anchor__" + tag, me)
    a.location = (i * NS["GAP"], 0, GROUND)
    ex.collection.objects.link(a)
    info["Anchor__" + tag] = {"npc": tag, "part": "Anchor"}
path = os.path.join(OUT, "capital_people.glb")
with bpy.context.temp_override(scene=ex, view_layer=ex.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_cameras=False, export_lights=False,
                              export_materials="NONE")
with open(os.path.join(OUT, "capital_people_parts.json"), "w", encoding="utf-8") as fh:
    json.dump(info, fh, separators=(",", ":"))
print("exported", len(info), "objects", os.path.getsize(path) // 1024, "KB", "GROUND", GROUND, "big", big)
