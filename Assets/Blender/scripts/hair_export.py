"""
Export the 13 approved hairstyles (hair_set.py) for the game: Assets/Blender/Hair/HairKit.glb + HairKit_parts.json.
Two meshes per style: "main" (tint Hair) and "dark" (the lock undersides, tint HairDark), each centred on its bbox.
Imported mesh data comes out in Roblox head-local axes, so a part's Offset = CFrame.new(centre) with NO rotation.
Run inside Blender.
"""
import json
import os

import bmesh
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
S = {"HSET_NO_RUN": True, "__name__": "hair_set"}
exec(open(os.path.join(SCR, "hair_set.py"), encoding="utf-8").read(), S)
HS, OUT = S["HS"], S["OUT"]

scn = bpy.data.scenes.get("HairExport") or bpy.data.scenes.new("HairExport")
for ob in list(scn.collection.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
coll = scn.collection
grey = HS["mat"]("HX_grey", (200, 200, 200))
info = {}
for name, fn, _ in S["STYLES"]:
    hair = fn()
    full = HS["obj"]("full_" + name, hair.v, hair.f, [grey, grey], coll, Vector(), hair.m)  # normals + sharp ridges
    info[name] = {}
    for idx, part in ((0, "main"), (1, "dark")):
        bm = bmesh.new()
        bm.from_mesh(full.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != idx], context="FACES")
        if not bm.faces:
            bm.free()
            continue
        lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
        hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
        c = (lo + hi) / 2
        bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        me = bpy.data.meshes.new("H__%s__%s" % (name, part))
        bm.to_mesh(me)
        info[name][part] = {"c": [round(-c.x, 4), round(c.z, 4), round(c.y, 4)], "tris": len(bm.faces),
                            "size": [round(hi.x - lo.x, 3), round(hi.z - lo.z, 3), round(hi.y - lo.y, 3)]}
        bm.free()
        me.materials.clear()
        me.materials.append(grey)
        for p in me.polygons:
            p.material_index = 0
        ob = bpy.data.objects.new(me.name, me)
        ob.location = c
        coll.objects.link(ob)
    bpy.data.objects.remove(full, do_unlink=True)

glb = os.path.join(OUT, "HairKit.glb")
with bpy.context.temp_override(scene=scn, view_layer=scn.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_cameras=False, export_lights=False)
json.dump(info, open(os.path.join(OUT, "HairKit_parts.json"), "w"), separators=(",", ":"))
bpy.data.scenes.remove(scn)
print("HAIR EXPORT", os.path.getsize(glb), "bytes")
print("PARTS " + json.dumps(info, separators=(",", ":")))
