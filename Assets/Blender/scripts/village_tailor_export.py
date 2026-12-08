"""
Export the first town's tailor + shop props for Roblox (user 2026-12-07). Same format as town_npcs_export.py:
  Assets/Blender/VillageV2/Tailor/village_tailor.glb   "Tailor__<Part>__<n>" (Part "Static" = props) + Anchor__Tailor
  Assets/Blender/VillageV2/Tailor/studio_data.lua      compact colour table + idle keys (pasted into Studio)
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/village_tailor_export.py", encoding="utf-8").read())
"""
import os

import bpy

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
NS = {"__name__": "village_tailor", "REST_POSE": True}
exec(open(os.path.join(SCR, "village_tailor.py"), encoding="utf-8").read(), NS)
src, GROUND, OUT, A_ = NS["SC"], NS["N"]["GROUND"], NS["TOUT"], NS["A_"]


def srgb(c):
    return [int(round(255 * ((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x))) for x in c[:3]]


ex = bpy.data.scenes.get("DawnTailor_Export") or bpy.data.scenes.new("DawnTailor_Export")
for ob in list(ex.collection.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
mats, count = {}, {}
for ob in list(src.collection.all_objects):
    if ob.type != "MESH":
        continue
    part = ob.get("npc_part") or ("Static" if ob.name.startswith("TailorProps") else None)
    if not part:
        continue
    m = ob.data.materials[0]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    em = next((i for i in b.inputs if i.name in ("Emission Color", "Emission")), None)
    glow = b.inputs["Emission Strength"].default_value if em and max(em.default_value[:3]) > 0.01 else 0.0
    count[part] = count.get(part, 0) + 1
    name = "Tailor__%s__%d" % (part, count[part])
    cp = ob.copy()
    cp.data = ob.data.copy()
    cp.animation_data_clear()
    cp.name = name
    cp.data.name = name
    cp.data.materials.clear()
    plain = bpy.data.materials.get("EXP_plain") or bpy.data.materials.new("EXP_plain")
    cp.data.materials.append(plain)
    ex.collection.objects.link(cp)
    flags = (1 if glow >= 0.8 else 0) + (2 if b.inputs["Metallic"].default_value > 0.5 else 0) + (4 if "Tailorskin" in m.name else 0)
    key = tuple(srgb(b.inputs["Base Color"].default_value)) + (flags,)
    mats.setdefault(key, {}).setdefault(part, []).append(count[part])
me = bpy.data.meshes.new("Anchor__Tailor")
v = [(x, y, z) for x in (-0.1, 0.1) for y in (-0.1, 0.1) for z in (-0.1, 0.1)]
me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
a = bpy.data.objects.new("Anchor__Tailor", me)
a.location = (0, 0, GROUND)
ex.collection.objects.link(a)
path = os.path.join(OUT, "village_tailor.glb")
with bpy.context.temp_override(scene=ex, view_layer=ex.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_cameras=False, export_lights=False,
                              export_materials="NONE")


def _num(v, d):
    s = f"{v:.{d}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def ranges(ns):
    return " ".join(str(n) for n in ns)


lines = []
for (r, g, b, flags), parts in mats.items():
    lines.append("%d,%d,%d,%d;%s" % (r, g, b, flags, ";".join("%s %s" % (p, ranges(n)) for p, n in parts.items())))
keys = NS["MOVE"]["Keys"]
idle = []
for k in keys[::2] + ([keys[-1]] if len(keys) % 2 == 0 else []):
    parts = []
    for j in A_["IDLE_JOINTS"]:
        m = k["pose"].get(j, A_["I4"])
        s = ",".join(_num(v, 0) for v in A_["to_angles"](m))
        if j == "Root":
            t = m.translation
            s = ",".join(_num(v, 2) for v in (t.x, t.y, t.z)) + "," + s
        parts.append(s)
    idle.append("|".join(parts))
with open(os.path.join(OUT, "studio_data.lua"), "w", encoding="utf-8") as fh:
    fh.write("COLOURS=[[\n%s\n]]\nLENGTH=%s\nIDLE=[[\n%s\n]]\n" % ("\n".join(lines), NS["SPEC"].length, "\n".join(idle)))
print("exported", len(ex.collection.objects), "objects", os.path.getsize(path) // 1024, "KB", "keys", len(keys), "->", len(idle),
      "data", os.path.getsize(os.path.join(OUT, "studio_data.lua")), "bytes")
