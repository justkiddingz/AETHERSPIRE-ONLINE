"""
Export the Mirage Ruins v3 set (scene MirageRuins3: Ziggurat, ColossusSeated, PylonGate, ColumnRow, ColumnsBroken, ObeliskTall, SunStele,
FriezeWall, ColossusHead, Brazier) for Roblox, same format as export_desert_glb.py: one mesh per colour (names without the .001 suffix),
vertices baked to STUDS (x 2.85) relative to each prop's handle, every mesh re-centred on its own bbox.
Writes Assets/Blender/Floor3Desert/MirageV3.glb + MirageV3_parts.json + MirageV3_palette.json  (+ prints triangles per mesh).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/export_mirage_v3_glb.py", encoding="utf-8").read())
"""
import bpy, json, os, re
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Desert")
PROPS = ["Ziggurat", "ColossusSeated", "PylonGate", "ColumnRow", "ColumnsBroken", "ObeliskTall", "SunStele", "FriezeWall", "ColossusHead", "Brazier"]


def to_srgb(c):
    return [round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * (x ** (1 / 2.4)) - 0.055)) for x in c[:3]]


sc = bpy.data.scenes["MirageRuins3"]
bpy.context.window.scene = sc
tmp = bpy.data.collections.new("_export_tmp")
sc.collection.children.link(tmp)
parts, pal, copies, tris = {}, {}, [], {}
for prop in PROPS:
    coll = bpy.data.collections["DK3_" + prop]
    for ob in coll.objects:
        if ob.type != "MESH":
            continue
        key = re.sub(r"\.\d+$", "", ob.name)
        me = ob.data.copy()
        org = ob.parent.matrix_world.translation if ob.parent else Vector((0, 0, 0))
        me.transform(ob.matrix_world)
        for v in me.vertices:
            v.co = (v.co - org) * K
        vs = [v.co for v in me.vertices]
        if not vs:
            bpy.data.meshes.remove(me)
            continue
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        for v in me.vertices:
            v.co -= c
        cp = bpy.data.objects.new(key + "_x", me)
        cp.location = c
        tmp.objects.link(cp)
        copies.append((cp, key))
        parts[key] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                      "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
        tris[key] = sum(len(p.vertices) - 2 for p in me.polygons)
        m = ob.data.materials[0] if ob.data.materials else None
        glow = 0
        col = [200, 200, 200]
        if m:
            col = to_srgb(m.diffuse_color)
            if m.use_nodes:
                b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if b is not None and "Emission Strength" in b.inputs and b.inputs["Emission Strength"].default_value > 0.01:
                    glow = 1
        pal[key] = col + [glow]
for cp, key in copies:
    cp.name = key + "_E"
    cp.data.name = key
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for cp, _ in copies:
    cp.select_set(True)
glb = os.path.join(OUT, "MirageV3.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
base = os.path.splitext(glb)[0]
json.dump(parts, open(base + "_parts.json", "w"), indent=1)
json.dump(pal, open(base + "_palette.json", "w"), indent=1)
for cp, _ in copies:
    me = cp.data
    bpy.data.objects.remove(cp, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print("[EXPORT]", glb, len(parts), "meshes", round(os.path.getsize(glb) / 1e6, 2), "MB; max tris", max(tris.values()), max(tris, key=tris.get))
print(json.dumps({k: v for k, v in parts.items() if k.startswith("Ziggurat") or k.startswith("Pylon")}))
