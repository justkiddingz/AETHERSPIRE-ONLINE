"""
Export the hay-ball tumbleweed (scene "Tumbleweed", built by tumbleweed_hay.py) for Roblox.
Same format as export_desert_glb.py: every Tumbleweed_<material> mesh -> one MeshPart, vertices baked to STUDS (x 2.85) relative to the
ground point under the ball, each mesh re-centred on its own bounding box; centre/size (studs, Blender axes) go to <glb>_parts.json,
the straw colours to <glb>_palette.json ({"Tumbleweed_<mat>": [r, g, b, glow]}; the GLB arrives grey, Studio sets Color from it).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/export_tumbleweed_glb.py", encoding="utf-8").read())
"""
import bpy, json, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85
OUT = os.path.join(REPO, "Assets", "Blender", "Tumbleweed")
GLB = os.path.join(OUT, "TumbleweedHay.glb")


def to_srgb(c):
    return [round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * (x ** (1 / 2.4)) - 0.055)) for x in c[:3]]


sc = bpy.data.scenes["Tumbleweed"]
bpy.context.window.scene = sc
objs = [o for o in sc.objects if o.type == "MESH" and o.name.startswith("Tumbleweed_")]
tmp = bpy.data.collections.new("_export_tmp")
sc.collection.children.link(tmp)
parts, copies, pal = {}, [], {}
for ob in objs:
    me = ob.data.copy()
    me.transform(ob.matrix_world)
    for v in me.vertices:
        v.co = v.co * K
    vs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (lo + hi) / 2
    for v in me.vertices:
        v.co -= c
    cp = bpy.data.objects.new(ob.name + "_x", me)
    cp.location = c
    tmp.objects.link(cp)
    copies.append((cp, ob.name))
    parts[ob.name] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                      "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
    m = ob.data.materials[0]
    pal[ob.name] = to_srgb(m.diffuse_color) + [0]
for cp, name in copies:
    cp.name = name + "_E"
    cp.data.name = name
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for cp, _ in copies:
    cp.select_set(True)
os.makedirs(OUT, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
base = os.path.splitext(GLB)[0]
with open(base + "_parts.json", "w") as f:
    json.dump(parts, f, indent=1)
with open(base + "_palette.json", "w") as f:
    json.dump(pal, f, indent=1)
for cp, _ in copies:
    me = cp.data
    bpy.data.objects.remove(cp, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print("[EXPORT]", GLB, len(parts), "parts", round(os.path.getsize(GLB) / 1e6, 2), "MB")
print(json.dumps(parts), json.dumps(pal))
