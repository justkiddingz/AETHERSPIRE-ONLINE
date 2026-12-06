"""
Export the kingdom soldiers (Verdant Glade Warden) for Roblox, same method as town_npcs_export.py.
Builds scene Soldiers in the REST pose, writes Assets/Blender/SoldierIdles/soldiers.glb + soldiers_parts.json
(object names "<Tag>__<Part>__<n>", anchors "Anchor__<Tag>") and SoldierIdles/soldier_idles_raw.lua (RAW entries for Shared.NpcIdles).
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/kingdom_soldiers_export.py", encoding="utf-8").read())
"""
import os, json, bpy
REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "SoldierIdles")
NS = {"SOLDIER_REST": True}
exec(open(os.path.join(SCR, "kingdom_soldiers_v1.py"), encoding="utf-8").read(), NS)
src = bpy.data.scenes["Soldiers"]
OFFS = NS["OFFS"]
AN = NS["AN"]


def srgb(c):
    return [round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4) for x in c[:3]]


ex = bpy.data.scenes.get("Soldiers_Export") or bpy.data.scenes.new("Soldiers_Export")
for ob in list(ex.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
info, count = {}, {}
for ob in list(src.objects):
    if ob.type != "MESH":
        continue
    tag = ob.name.split("_")[0]
    if tag not in OFFS:
        continue
    part = ob.get("npc_part") or "Static"
    m = ob.data.materials[0]
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
    tex = any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes) if m.use_nodes else False
    if tex:
        mix = next(n for n in m.node_tree.nodes if n.type in ("MIX", "MIX_RGB"))
        rgb = srgb([i for i in mix.inputs if i.type == "RGBA"][1].default_value)
        rough, metal, glow = 0.45, 0.0, 0.0
    else:
        rgb = srgb(b.inputs["Base Color"].default_value)
        rough, metal = b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value
        glow = b.inputs["Emission Strength"].default_value
    k = count.get((tag, part), 0) + 1
    count[(tag, part)] = k
    name = f"{tag}__{part}__{k}"
    cp = ob.copy(); cp.data = ob.data.copy(); cp.animation_data_clear(); cp.name = name
    cp.data.materials.clear()
    plain = bpy.data.materials.get("EXP_plain") or bpy.data.materials.new("EXP_plain")
    cp.data.materials.append(plain)
    ex.collection.objects.link(cp)
    info[name] = {"npc": tag, "part": part, "rgb": rgb, "metal": round(metal, 2), "rough": round(rough, 2), "glow": round(glow, 2), "src": ob.name}
for tag, off in OFFS.items():
    me = bpy.data.meshes.new("Anchor__" + tag)
    s = 0.1
    v = [(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f)
    a = bpy.data.objects.new("Anchor__" + tag, me)
    a.location = (off[0], off[1], off[2] + NS["GROUND"])
    ex.collection.objects.link(a)
    info["Anchor__" + tag] = {"npc": tag, "part": "Anchor"}
path = os.path.join(OUT, "soldiers.glb")
with bpy.context.temp_override(scene=ex, view_layer=ex.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_cameras=False, export_lights=False,
                              export_materials="NONE")
with open(os.path.join(OUT, "soldiers_parts.json"), "w", encoding="utf-8") as fh:
    json.dump(info, fh, indent=0)
print("exported", path, len(info), "objects", os.path.getsize(path) // 1024, "KB")

# ---- idle RAW entries for Shared.NpcIdles (same format as town_npc_idles.write_module)
def num(v, d):
    s = f"{v:.{d}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s
raw = []
for tag, (spec, mv) in NS["SPECS_OUT"].items():
    raw.append(f"\t{spec.name} = {{\n\t\tlength = {spec.length},\n\t\tkeys = [[")
    for k in mv["Keys"]:
        parts = []
        for j in AN["IDLE_JOINTS"]:
            m = k["pose"].get(j, AN["I4"])
            ang = AN["to_angles"](m)
            sx = ",".join(num(v, 1) for v in ang)
            if j == "Root":
                t = m.translation
                sx = ",".join(num(v, 3) for v in (t.x, t.y, t.z)) + "," + sx
            parts.append(sx)
        raw.append("|".join(parts))
    raw.append("]],\n\t},")
with open(os.path.join(OUT, "soldier_idles_raw.lua"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(raw))
print("raw idles", [spec.name for spec, _ in NS["SPECS_OUT"].values()])
