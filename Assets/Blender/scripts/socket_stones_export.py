"""Export the two socket stones as FLOOR-DROP 3D models for Roblox (user 2026-12-10: the stones drop from bosses -> real 3D model).
Same recipe as aurelion_props_export.py / the mat_* loot models: one GLB per stone in Assets/Blender/SocketStones/glb/<id>.glb
(units = studs: metres-ish x S, base on y=0, centred on x/z) + <id>.json (part -> centre/size/rgb/metal/rough/glow).
Every material becomes ONE mesh object "<id>__<material>". Floating sparks are left out.
Run in Blender:  SOCK_NORENDER = True ; exec(socket_icons.py) (catch SystemExit) ; then exec(this)."""
import json
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

S = 0.55
OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\SocketStones\glb"
os.makedirs(OUT, exist_ok=True)
STONES = [("socket_drill_stone", b_stone_drill), ("socket_boss_stone", b_stone_boss)]


def srgb(c):
    return [round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4) for x in c[:3]]


def mat_info(m):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    emit = 0.0
    if "Emission Strength" in b.inputs and "Emission Color" in b.inputs:
        e = b.inputs["Emission Color"].default_value
        emit = b.inputs["Emission Strength"].default_value if (e[0] + e[1] + e[2]) > 0.01 else 0.0
    base = b.inputs["Base Color"].default_value
    if emit > 0.5:   # glow parts: show their glow colour
        base = b.inputs["Emission Color"].default_value
    return {"rgb": srgb(base), "metal": round(b.inputs["Metallic"].default_value, 3), "rough": round(b.inputs["Roughness"].default_value, 3), "glow": round(emit, 2)}


def walk(ob):
    yield ob
    for c in ob.children:
        yield from walk(c)


ex = bpy.data.scenes.get("SS_Export") or bpy.data.scenes.new("SS_Export")
report = {}
for sid, fn in STONES:
    clear()
    objs = fn()
    meshes = []
    for o in objs:
        for d in walk(o):
            if d.type == "MESH" and d.name.split(".")[0] != "spark":
                meshes.append(d)
    acc = {}
    for ob in meshes:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(Matrix.Scale(S, 4) @ ob.matrix_world)
        for f in bm.faces:
            idx = min(f.material_index, len(ob.data.materials) - 1)
            m = ob.data.materials[idx]
            key = m.name
            tgt = acc.setdefault(key, (bmesh.new(), mat_info(m)))[0]
            vs = [tgt.verts.new(v.co) for v in f.verts]
            try:
                tgt.faces.new(vs)
            except ValueError:
                pass
        bm.free()
    allp = [v.co for bm_, _ in acc.values() for v in bm_.verts]
    lo = Vector((min(p.x for p in allp), min(p.y for p in allp), min(p.z for p in allp)))
    hi = Vector((max(p.x for p in allp), max(p.y for p in allp), max(p.z for p in allp)))
    shift = Vector(((lo.x + hi.x) / -2, (lo.y + hi.y) / -2, -lo.z))
    for o in list(ex.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    parts, made = {}, []
    for key, (bm, info) in acc.items():
        for v in bm.verts:
            v.co += shift
        pts = [v.co.copy() for v in bm.verts]
        l2 = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        h2 = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (l2 + h2) / 2
        for v in bm.verts:
            v.co -= c
        bm.normal_update()
        nm = sid + "__" + key.replace("rock_", "rock").replace(" ", "_")
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nm, me)
        ob.location = c
        ex.collection.objects.link(ob)
        made.append(ob)
        d = dict(info)
        d["center"] = [round(c.x, 4), round(c.y, 4), round(c.z, 4)]
        d["size"] = [round(h2.x - l2.x, 4), round(h2.y - l2.y, 4), round(h2.z - l2.z, 4)]
        parts[nm] = d
    bpy.context.window.scene = ex
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, sid + ".glb"), export_format="GLB", use_selection=False, export_apply=True,
                              export_cameras=False, export_lights=False, use_active_scene=True)
    json.dump(parts, open(os.path.join(OUT, sid + ".json"), "w"), indent=1)
    report[sid] = {"parts": len(parts), "size_studs": [round(hi.x - lo.x, 2), round(hi.z - lo.z, 2), round(hi.y - lo.y, 2)]}
    bpy.context.window.scene = sc
    for o in made:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
print("STONES EXPORTED", report)
