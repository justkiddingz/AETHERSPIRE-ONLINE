"""Export the Aurelion town props (scene AurelionProps, built by aurelion_props.py) for Roblox.
One GLB per prop in Assets/Blender/AurelionProps/glb/<Prop>.glb (units = STUDS: metres x 2.85, prop origin = its base centre)
+ <Prop>.json: part name -> centre (studs, Blender xyz), size (studs, Blender xyz), rgb (sRGB 0-1), metal, rough, glow.
Every material of a prop becomes ONE mesh object "<Prop>__<material>" centred on its own bounding box (same method as export_building_glb.py).
Run inside Blender with the AurelionProps scene present:  exec(open(this, encoding="utf-8").read())
"""
import json
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

S = 2.85
OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AurelionProps\glb"
os.makedirs(OUT, exist_ok=True)
src = bpy.data.scenes["AurelionProps"]
PROPS = ["Stall_Fruit", "Stall_Cloth", "Handcart", "Wagon", "Cargo", "Bench", "Planter", "BannerPole", "NoticeBoard",
         "AetherMonument", "BuntingString", "LanternString", "Balloon_A_Aurelion", "Balloon_B_Skyward"]


def srgb(c):
    return [round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4) for x in c[:3]]


def mat_info(m):
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    col = srgb(b.inputs["Base Color"].default_value)
    emit = 0.0
    if "Emission Strength" in b.inputs:
        e = b.inputs["Emission Color"].default_value if "Emission Color" in b.inputs else (0, 0, 0, 1)
        emit = b.inputs["Emission Strength"].default_value if (e[0] + e[1] + e[2]) > 0.01 else 0.0
    return {"rgb": col, "metal": round(b.inputs["Metallic"].default_value, 3), "rough": round(b.inputs["Roughness"].default_value, 3),
            "glow": round(emit, 2)}


def descendants(ob):
    for c in ob.children:
        yield c
        yield from descendants(c)


ex = bpy.data.scenes.get("AP_Export") or bpy.data.scenes.new("AP_Export")
for o in list(ex.objects):
    bpy.data.objects.remove(o, do_unlink=True)
report = {}
for name in PROPS:
    root = next(o for o in src.objects if o.name.split(".")[0] == name and o.type == "EMPTY" and o.parent is None)
    inv = root.matrix_world.inverted()
    acc = {}   # material name -> (bmesh, info)
    for ob in descendants(root):
        if ob.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(Matrix.Scale(S, 4) @ inv @ ob.matrix_world)
        for f in bm.faces:
            idx = min(f.material_index, len(ob.data.materials) - 1)
            m = ob.data.materials[idx]
            if m is None:
                continue
            key = m.name.replace("AP_", "").replace("AB_", "")
            tgt = acc.setdefault(key, (bmesh.new(), mat_info(m)))[0]
            vs = [tgt.verts.new(v.co) for v in f.verts]
            try:
                tgt.faces.new(vs)
            except ValueError:
                pass
        bm.free()
    parts = {}
    objs = []
    for key, (bm, info) in acc.items():
        pts = [v.co.copy() for v in bm.verts]
        if not pts:
            continue
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        for v in bm.verts:
            v.co -= c
        bm.normal_update()
        me = bpy.data.meshes.new(name + "__" + key)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name + "__" + key, me)
        ob.location = c
        ex.collection.objects.link(ob)
        objs.append(ob)
        d = dict(info)
        d["center"] = [round(c.x, 4), round(c.y, 4), round(c.z, 4)]
        d["size"] = [round(hi.x - lo.x, 4), round(hi.y - lo.y, 4), round(hi.z - lo.z, 4)]
        parts[ob.name] = d
    bpy.context.window.scene = ex
    path = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False, export_apply=True, export_cameras=False,
                              export_lights=False, use_active_scene=True)
    json.dump(parts, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    report[name] = len(parts)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
bpy.context.window.scene = src
print("EXPORTED", report)
