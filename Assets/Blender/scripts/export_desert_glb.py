"""
Export the Floor 3 (Sunscar Dunes) kit for Roblox: DesertKit2 props (collections DK2_*) + CampDesert camp.
Same format as export_swamp_glb.py: every mesh object -> one MeshPart, vertices baked to STUDS (x 2.85) relative to the prop
origin (G_<Prop> empty = ground centre), each mesh re-centred on its own bounding box; centre/size (studs, Blender axes) go to
<glb>_parts.json keyed by object name.  Also writes <glb>_palette.json: {"<Prop>_<colour>": [r, g, b, glow(0/1)]} read from the
Blender materials (the GLB arrives grey in Roblox; Studio sets Color / Neon from this table).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/export_desert_glb.py", encoding="utf-8").read())
"""
import bpy, json, os, re
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Desert")


def to_srgb(c):
    return [round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * (x ** (1 / 2.4)) - 0.055)) for x in c[:3]]


def palette_of(objs):
    pal = {}
    for ob in objs:
        if ob.type != "MESH" or not ob.data.materials:
            continue
        m = ob.data.materials[0]
        key = re.sub(r"\.\d+$", "", ob.name)
        glow = 0
        if m.use_nodes:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is not None:
                s = b.inputs["Emission Strength"].default_value if "Emission Strength" in b.inputs else 0
                glow = 1 if s > 0.01 else 0
        pal[key] = to_srgb(m.diffuse_color) + [glow]
    return pal


def export(objs, origin_of, glb_path, scene):
    tmp = bpy.data.collections.new("_export_tmp")
    scene.collection.children.link(tmp)
    parts, copies = {}, []
    for ob in objs:
        if ob.type != "MESH":
            continue
        me = ob.data.copy()
        org = origin_of(ob)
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
        cp = bpy.data.objects.new(ob.name + "_x", me)
        cp.location = c
        tmp.objects.link(cp)
        copies.append((cp, ob.name))
        parts[ob.name] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                          "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
    for cp, name in copies:
        cp.name = name + "_E"
        cp.data.name = name
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for cp, _ in copies:
        cp.select_set(True)
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, use_active_scene=True)
    base = os.path.splitext(glb_path)[0]
    with open(base + "_parts.json", "w") as f:
        json.dump(parts, f, indent=1)
    with open(base + "_palette.json", "w") as f:
        json.dump(palette_of(objs), f, indent=1)
    for cp, _ in copies:
        me = cp.data
        bpy.data.objects.remove(cp, do_unlink=True)
        bpy.data.meshes.remove(me)
    bpy.data.collections.remove(tmp)
    print("[EXPORT]", glb_path, len(parts), "parts", round(os.path.getsize(glb_path) / 1e6, 2), "MB")


# 1) DesertKit2 props: origin = the G_<Prop> empty (ground centre of the prop)
sc = bpy.data.scenes["DesertKit2"]
bpy.context.window.scene = sc
objs = []
for c in bpy.data.collections["DesertKit2"].children:
    objs += [o for o in c.objects if o.type == "MESH"]
export(objs, lambda ob: ob.parent.matrix_world.translation if ob.parent else Vector((0, 0, 0)), os.path.join(OUT, "DesertProps.glb"), sc)

# 2) Camp: origin = world origin
sc2 = bpy.data.scenes["CampDesert"]
bpy.context.window.scene = sc2
export([o for o in bpy.data.collections["CampDesert"].objects if o.type == "MESH"], lambda ob: Vector((0, 0, 0)), os.path.join(OUT, "CampDesert.glb"), sc2)
