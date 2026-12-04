"""
Export the WorldTree arena (scene "WorldTree") for Roblox.  Run inside Blender:  exec(open(this).read())
Roblox MeshParts are limited (~20k triangles), so every source object is split by COLOUR (one material per piece, colours are set in
Studio) and then into chunks of <= MAX_TRIS triangles (vertical bands, sorted by angle).  Each chunk is centred on its bounding box.
Output (Assets/Blender/WorldTree/):  <Group>.glb  (Group = Wall / Outside / Inside; floor goes with Wall)  and  worldtree_parts.json
  parts: name -> {c: centre (Blender units = studs), s: size, col: colour key, tris}   colors: key -> [r,g,b] sRGB 0..1, glow flag
In Studio:  Roblox position = origin + (-cx, cz, cy)  (Blender (x, y, z) -> Roblox (-x, z, y)); 1 Blender unit = 1 stud.
"""
import bpy, bmesh, json, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "WorldTree")
os.makedirs(OUT, exist_ok=True)
MAX_TRIS = 15000
sc = bpy.data.scenes["WorldTree"]
bpy.context.window.scene = sc

GROUPS = {"Wall": ["TrunkWall"], "Outside": ["OutsideDetail"], "Inside": ["InsideDetail"]}


def srgb(x):
    return round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4)


colors = {}
for m in bpy.data.materials:
    if m.name.startswith("WorldTree_Day_"):
        key = m.name[len("WorldTree_Day_"):]
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        lin = bsdf.inputs["Base Color"].default_value
        colors[key] = [srgb(x) for x in lin[:3]]
        colors[key + "@glow"] = bsdf.inputs["Emission Strength"].default_value > 0.5

meta = {}
for group, names in GROUPS.items():
    tmp = bpy.data.collections.new("_wt_export_" + group)
    sc.collection.children.link(tmp)
    made = []
    for oname in names:
        ob = bpy.data.objects[oname]
        me = ob.data
        by_col = {}
        for p in me.polygons:
            slot = ob.material_slots[p.material_index].material.name if ob.material_slots else "bark"
            key = slot[len("WorldTree_Day_"):] if slot.startswith("WorldTree_Day_") else slot
            by_col.setdefault(key, []).append(p)
        for key, polys in by_col.items():
            def cen(p):
                c = Vector((0, 0, 0))
                for vi in p.vertices:
                    c += me.vertices[vi].co
                return c / len(p.vertices)
            keyed = []
            for p in polys:
                c = cen(p)
                keyed.append((int(max(c.z, 0) // 45), math.atan2(c.y, c.x), p))
            keyed.sort(key=lambda t: (t[0], t[1]))
            chunk, tris, idx = [], 0, 0
            def flush():
                global_idx = len(made)
                vmap, verts, faces = {}, [], []
                for p in chunk:
                    f = []
                    for vi in p.vertices:
                        if vi not in vmap:
                            vmap[vi] = len(verts)
                            verts.append(me.vertices[vi].co.copy())
                        f.append(vmap[vi])
                    faces.append(f)
                lo = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
                hi = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
                c = (lo + hi) / 2
                name = f"{oname}_{key}_{idx:02d}"
                nm = bpy.data.meshes.new(name)
                nm.from_pydata([v - c for v in verts], [], faces)
                nm.update()
                no = bpy.data.objects.new(name, nm)
                no.location = c
                tmp.objects.link(no)
                made.append(no)
                meta[name] = {"group": group, "c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)], "col": key,
                              "tris": sum(len(f) - 2 for f in faces)}
            for _, _, p in keyed:
                t = len(p.vertices) - 2
                if tris + t > MAX_TRIS and chunk:
                    flush()
                    idx += 1
                    chunk, tris = [], 0
                chunk.append(p)
                tris += t
            if chunk:
                flush()
    bpy.ops.object.select_all(action="DESELECT")
    for o_ in made:
        try:
            o_.select_set(True)
        except Exception as e_:
            print("select fail", o_.name if o_ else o_, e_)
    bpy.context.view_layer.objects.active = made[0]
    glb = os.path.join(OUT, f"WorldTree_{group}.glb")
    _gl = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=False, use_active_scene=True,
               export_animations=False, export_yup=True)
    try:
        bpy.ops.export_scene.gltf(**_gl, export_vertex_color="NONE")
    except TypeError:
        bpy.ops.export_scene.gltf(**_gl, export_colors=False)
    for o_ in made:
        me_ = o_.data
        bpy.data.objects.remove(o_, do_unlink=True)
        bpy.data.meshes.remove(me_)
    bpy.data.collections.remove(tmp)
    print("[EXPORT]", group, glb, len(made), "chunks", os.path.getsize(glb) // 1024, "KB")

with open(os.path.join(OUT, "worldtree_parts.json"), "w") as f:
    json.dump({"parts": meta, "colors": colors}, f, indent=1)
print("[EXPORT] total tris", sum(m["tris"] for m in meta.values()), "parts", len(meta), "max chunk", max(m["tris"] for m in meta.values()))
