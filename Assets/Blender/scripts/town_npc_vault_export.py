"""
VAULT KEEPER export (same method as town_npcs_export.py) -> Assets/Blender/TownNPC/vault/town_npc_vault.glb + _parts.json.
Export the town NPCs + their props for Roblox (user 2026-12-03: "put them in the game").
Builds scene TownNPC in the REST pose (town_npcs.py without idles), then writes
  Assets/Blender/TownNPC/town_npc_vault.glb        every NPC piece (one object per body part + colour) + props + anchors
  Assets/Blender/TownNPC/town_npc_vault_parts.json name -> {npc, part, rgb (sRGB 0-1), metal, rough, glow}
Object names: "<Tag>__<Part>__<n>"  (Part = R15 part name for NPC pieces, "Static" for props)
Anchors "Anchor__Smith" / "Anchor__Merchant" = 0.2 stud cubes at each NPC's HumanoidRootPart (rest pose).
The game rebuilds every part's CFrame from the anchor: part world = HRP * FK(pose)[Part] * (rest part -> mesh offset).
Ground pads + labels are NOT exported (the NPCs stand on the town's own ground).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/town_npcs_export.py", encoding="utf-8").read())
"""
import os, json, bpy

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "TownNPC", "vault")
os.makedirs(OUT, exist_ok=True)
NS = {"NPC_MOVES": {}, "VAULT_OFF": (0.0, 0.0, 0.0)}
exec(open(os.path.join(SCR, "town_npc_vault.py"), encoding="utf-8").read(), NS)
src = bpy.data.scenes["TownNPC"]
OFFS = {"Vault": NS["VAULT_OFF"]}


def srgb(c):
    return [round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4) for x in c[:3]]


ex = bpy.data.scenes.get("TownNPC_Export") or bpy.data.scenes.new("TownNPC_Export")
for ob in list(ex.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
info = {}
count = {}
for ob in list(src.objects):
    if ob.type != "MESH":
        continue
    tag = ob.name.split("_")[0]
    if tag not in ("Vault", "VaultProps"):
        continue
    npc = tag.replace("Props", "")
    part = ob.get("npc_part") or "Static"
    m = ob.data.materials[0]
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
    tex = any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes) if m.use_nodes else False
    if tex:   # hair: base colour = the preview tint (multiply node), exported plain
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
    cp = ob.copy()
    cp.data = ob.data.copy()
    cp.animation_data_clear()
    cp.name = name
    cp.data.materials.clear()
    plain = bpy.data.materials.get("EXP_plain") or bpy.data.materials.new("EXP_plain")
    cp.data.materials.append(plain)
    ex.collection.objects.link(cp)
    info[name] = {"npc": npc, "part": part, "rgb": rgb, "metal": round(metal, 2), "rough": round(rough, 2),
                  "glow": round(glow, 2), "src": ob.name}
for tag, off in OFFS.items():
    me = bpy.data.meshes.new("Anchor__" + tag)
    s = 0.1
    v = [(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f)
    a = bpy.data.objects.new("Anchor__" + tag, me)
    a.location = (off[0], off[1], off[2] + NS["GROUND"])   # Blender (x, y, z) of the HRP = roblox (-x, z, y) + GROUND
    ex.collection.objects.link(a)
    info["Anchor__" + tag] = {"npc": tag, "part": "Anchor"}
path = os.path.join(OUT, "town_npc_vault.glb")
with bpy.context.temp_override(scene=ex, view_layer=ex.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_cameras=False, export_lights=False,
                              export_materials="NONE")
with open(os.path.join(OUT, "town_npc_vault_parts.json"), "w", encoding="utf-8") as fh:
    json.dump(info, fh, indent=0)
print("exported", path, len(info), "objects", os.path.getsize(path) // 1024, "KB")
