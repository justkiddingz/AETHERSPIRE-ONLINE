"""
Export scene "PortalA" (portal_a.py) to Assets/Blender/Portal/PortalA.glb + PortalA_parts.json.
One mesh per (group, material). Groups: Body (static), SwirlFront, SwirlBack (spin in game), Float0..4 (bob in game).
Vertices baked to studs (x 2.85); each mesh centred on its bbox. The preview dummies / floor are skipped.
"""
import bpy, bmesh, json, os
from mathutils import Vector

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Portal"
K = 2.85
SKIP = {"PC_floor", "PC_dummy", "PC_blue", "PC_iron"}
sc = bpy.data.scenes["PortalA"]
bpy.context.window.scene = sc
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def srgb(c):
    return [round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)) for x in c[:3]]


def float_group(o):
    p = o.location
    if p.z > 9.8:
        return "Float0"
    if abs(p.x) > 4.7 and p.z > 2.5:
        return "Float%d" % (1 + (0 if p.x < 0 else 1) + (0 if p.z > 5 else 2))
    return None


groups, colours = {}, {}
for o in list(sc.collection.objects):  # snapshot: iterating all_objects live crashes Blender 5.3
    if o.type != "MESH" or not o.data.materials or o.data.materials[0].name in SKIP:
        continue
    m = o.data.materials[0]
    ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    me.transform(o.matrix_world)
    ys = sum(v.co.y for v in me.vertices) / len(me.vertices)
    short = m.name[3:]
    g = float_group(o)
    if not g and (short.startswith("sw") or short == "mote"):
        g = "SwirlFront" if ys < 0 else "SwirlBack"
    g = g or "Body"
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    if short.startswith("sw"):  # flat ribbons: face outward and get a little thickness
        side = -1 if ys < 0 else 1
        bm.normal_update()
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.y * side < 0])
        bm.normal_update()
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.012)
    dst = groups.setdefault((g, short), bmesh.new())
    tmp = bpy.data.meshes.new("_t")
    bm.to_mesh(tmp)
    bm.free()
    dst.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    colours[short] = (srgb(b.inputs["Base Color"].default_value), b.inputs["Emission Strength"].default_value)

tmpc = bpy.data.collections.new("_export_tmp")
sc.collection.children.link(tmpc)
parts, copies, tris = {}, [], 0
for (g, short), bm in groups.items():
    for v in bm.verts:
        v.co *= K
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    c = (lo + hi) / 2
    for v in bm.verts:
        v.co -= c
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    name = "%s__%s" % (g, short)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    tris += len(me.polygons)
    parts[name] = {"group": g, "center": [round(x, 3) for x in c], "size": [round(x, 3) for x in (hi - lo)],
                   "color": colours[short][0], "glow": round(colours[short][1], 2), "tris": len(me.polygons)}
    bm.free()
    mt = bpy.data.materials.get("PC_" + short)
    me.materials.append(mt)
    o = bpy.data.objects.new(name, me)
    o.location = c
    tmpc.objects.link(o)
    copies.append(o)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in copies:
    o.select_set(True)
glb = os.path.join(OUT, "PortalA.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
json.dump(parts, open(os.path.join(OUT, "PortalA_parts.json"), "w"), separators=(",", ":"))
for o in copies:
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmpc)
print(len(parts), "parts", tris, "tris", os.path.getsize(glb), "bytes", "max", max(p["tris"] for p in parts.values()))
