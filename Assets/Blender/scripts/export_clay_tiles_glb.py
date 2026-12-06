"""
Cracked-clay patch -> SEPARATE TILES (user 2026-12-06: "split the stone slabs into pieces by their 3 colours, then lay them one by one on the ground so they sit flush").
Every connected island of CrackedClay_clay1/2/3 (the slabs) and CrackedClay_strawLight/strawDark (the tufts between them) becomes its OWN mesh, baked to studs
(x 2.85) relative to the prop's G_ handle and re-centred on its own bbox, so Studio can place each tile separately on the dunes.
Names: <colour>_<nn> (clay1_00, clay1_01 ... strawLight_00 ...). Writes Assets/Blender/Floor3Desert/ClayTiles.glb + ClayTiles_parts.json.
Run inside Blender (scene DesertKit2):  exec(open(r"<repo>/Assets/Blender/scripts/export_clay_tiles_glb.py", encoding="utf-8").read())
"""
import bpy, bmesh, json, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
K = 2.85
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Desert")
sc = bpy.data.scenes["DesertKit2"]
bpy.context.window.scene = sc
handle = bpy.data.objects["G_CrackedClay"]
inv = handle.matrix_world.inverted()
tmp = bpy.data.collections.new("_export_tmp")
sc.collection.children.link(tmp)
parts, copies = {}, []
for col in ("clay1", "clay2", "clay3", "strawLight", "strawDark"):
    ob = bpy.data.objects.get("CrackedClay_" + col)
    if not ob:
        continue
    me = ob.data
    m = inv @ ob.matrix_world
    parent = list(range(len(me.vertices)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for p in me.polygons:
        vs = list(p.vertices)
        for v in vs[1:]:
            ra, rb = find(vs[0]), find(v)
            if ra != rb:
                parent[ra] = rb
    groups = {}
    for i in range(len(me.vertices)):
        groups.setdefault(find(i), []).append(i)
    polys = {}
    for p in me.polygons:
        polys.setdefault(find(p.vertices[0]), []).append(p)
    for n, (root, vis) in enumerate(sorted(groups.items(), key=lambda kv: kv[0])):
        bm = bmesh.new()
        vmap = {}
        for vi in vis:
            vmap[vi] = bm.verts.new((m @ me.vertices[vi].co) * K)
        for p in polys.get(root, []):
            try:
                bm.faces.new([vmap[v] for v in p.vertices])
            except ValueError:
                pass
        vs = [v.co for v in bm.verts]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (lo + hi) / 2
        for v in bm.verts:
            v.co -= c
        name = f"{col}_{n:02d}"
        nm = bpy.data.meshes.new(name)
        bm.to_mesh(nm)
        bm.free()
        cp = bpy.data.objects.new(name, nm)
        cp.location = c
        tmp.objects.link(cp)
        copies.append(cp)
        parts[name] = {"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                       "size": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)]}
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for cp in copies:
    cp.select_set(True)
glb = os.path.join(OUT, "ClayTiles.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
with open(os.path.splitext(glb)[0] + "_parts.json", "w") as f:
    json.dump(parts, f, indent=1)
for cp in copies:
    me = cp.data
    bpy.data.objects.remove(cp, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)
print("[EXPORT]", glb, len(parts), "tiles", round(os.path.getsize(glb) / 1e6, 3), "MB")
