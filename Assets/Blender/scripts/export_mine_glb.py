"""
Export the whole mine (cave + porch + camp + props, built by mine_cave.py) plus the ore node and pickaxe prototypes.
Run in background Blender. Output: Assets/Blender/Mine/MineKit.glb + MineKit_parts.json
Roblox mapping used by the JSON: positions relative to the mine floor centre = (x, z, -y) * 2.85 (mouth faces +X).
Imported meshes arrive as (-x, z, y), so a part's rotation is Q = B * R * A^T.
"""
import bpy, bmesh, json, os
from mathutils import Vector, Matrix

_here = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts"
OUTDIR = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Mine"
K = 2.85

src = open(os.path.join(_here, "mine_cave.py"), encoding="utf-8").read().split("def camera(")[0]
for old, new in (("    ore_node(x, y, ORES[key][0], ORES[key][1], key=key)", "    pass"),
                 ("dummy(30, 2.5)\ndummy(3.2, 2.2)", ""),
                 ("box(FLOOR, (0, 0, -0.5), (HALF * 2, HALF * 2, 1.0), bevel=0.0)", ""),
                 ("box(WOOD, (HALF + 16, 0, -0.45), (30, 8.0, 0.5), bevel=0.05)     # stand-in for the bridge", "")):
    assert src.count(old) == 1, old
    src = src.replace(old, new)
g = {"__name__": "minecave"}
exec(src, g)
sc = g["scene"]

A = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
B = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
proto = {me.name: key for key, me in zip(("rockA", "rockB", "rockC", "rockD", "rockM"), g["ROCKS"])}
proto.update({me.name: key for key, me in zip(("spikeA", "spikeB", "spikeC"), g["SPIKES"])})


def srgb(c):
    return [round(255 * min(1, 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)) for x in c[:3]]


def look(m):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    return srgb(b.inputs["Base Color"].default_value), round(b.inputs["Emission Strength"].default_value, 2)


def world_mesh(o, dg):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.transform(o.matrix_world)
    return me


def collect(objects, key_of):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    groups, colours = {}, {}
    for o in objects:
        m = o.data.materials[0]
        me = world_mesh(o, dg)
        key = key_of(o, me, m)
        groups.setdefault(key, bmesh.new()).from_mesh(me)
        colours[key] = look(m)
        bpy.data.meshes.remove(me)
    return groups, colours


def region_key(o, me, m):
    n = o.name.split(".")[0]
    if n in ("cave_wall", "cave_roof"):
        return "Shell__" + n[5:]
    c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    if c.x > g["HALF"] - 1.5 and abs(c.y) < 12:
        region = "Porch"
    elif (c.x ** 2 + c.y ** 2) ** 0.5 < 11.8:
        region = "Camp"
    else:
        region = "Props"
    return region + "__" + m.name.split("_", 1)[1]


meshes = [o for o in list(sc.collection.all_objects) if o.type == "MESH" and o.data.materials]
instances_src = [o for o in meshes if o.data.name in proto]
static = [o for o in meshes if o.data.name not in proto]
groups, colours = collect(static, region_key)

for o in list(sc.collection.all_objects):
    if o.type == "MESH" and o.data.name not in proto:
        pass
before = set(sc.collection.objects)
g["ore_node"](0, 0, g["ORES"]["sky"][0], g["ORES"]["sky"][1], key="sky")
ore = [o for o in set(sc.collection.objects) - before if o.type == "MESH"]
short = {"skyB": "bright", "skyD": "deep"}
og, oc = collect(ore, lambda o, me, m: "Ore__" + short.get(m.name[3:], m.name[3:]))
groups.update(og)
colours.update(oc)
before = set(sc.collection.objects)
g["pickaxe"]((0, 0, 0), 0.0, 1.0)
pk = [o for o in set(sc.collection.objects) - before if o.type == "MESH"]
pg, pc = collect(pk, lambda o, me, m: "Pick__" + m.name[3:])
groups.update(pg)
colours.update(pc)

tmpc = bpy.data.collections.new("_export_tmp")
sc.collection.children.link(tmpc)
parts, copies = {}, []


def emit(name, bm, colour, mat):
    for v in bm.verts:
        v.co *= K
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    c = (lo + hi) / 2
    for v in bm.verts:
        v.co -= c
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.material_index = 0
        p.use_smooth = False
    parts[name] = {"center": c, "size": hi - lo, "color": colour[0], "glow": colour[1], "tris": len(me.polygons)}
    o = bpy.data.objects.new(name, me)
    tmpc.objects.link(o)
    copies.append(o)


plain = bpy.data.materials.new("export_plain")
for key, bm in groups.items():
    emit(key, bm, colours[key], plain)
for mesh_name, key in proto.items():
    me = bpy.data.meshes[mesh_name]
    bm = bmesh.new()
    bm.from_mesh(me)
    emit("Inst__" + key, bm, look(me.materials[0]), plain)

# transforms (studs, relative to the mine floor centre)
out = {"meshes": {}, "static": [], "inst": [], "ore": [], "pick": []}
for name, p in parts.items():
    out["meshes"][name] = {"color": p["color"], "glow": p["glow"], "size": [round(x, 3) for x in (p["size"].x, p["size"].z, p["size"].y)],
                           "tris": p["tris"]}
    c = p["center"]      # studs, Blender axes
    rec = [name, round(c.x, 3), round(c.z, 3), round(-c.y, 3)]
    if name.startswith("Ore__"):
        out["ore"].append(rec)
    elif name.startswith("Pick__"):
        out["pick"].append(rec)
    elif not name.startswith("Inst__"):
        out["static"].append(rec)
bpy.context.view_layer.update()
for o in instances_src:
    key = "Inst__" + proto[o.data.name]
    R = o.rotation_euler.to_matrix()
    S = Matrix.Diagonal(o.scale)
    c = parts[key]["center"] / K
    pos = B @ (Vector(o.location) + R @ S @ c) * K
    Q = B @ R @ A.transposed()
    base = parts[key]["size"]
    size = (base.x * o.scale.x, base.z * o.scale.z, base.y * o.scale.y)
    out["inst"].append([key, o.name.split(".")[0]] + [round(x, 3) for x in pos] + [round(Q[i][j], 5) for i in range(3) for j in range(3)]
                       + [round(x, 3) for x in size])

for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in copies:
    o.location = parts[o.name]["center"]
    o.select_set(True)
glb = os.path.join(OUTDIR, "MineKit.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
json.dump(out, open(os.path.join(OUTDIR, "MineKit_parts.json"), "w"), separators=(",", ":"))
print("MINE EXPORT meshes", len(parts), "inst", len(out["inst"]), "static", len(out["static"]), "tris",
      sum(p["tris"] for p in parts.values()), "max", max(p["tris"] for p in parts.values()), "glb", os.path.getsize(glb),
      "json", os.path.getsize(os.path.join(OUTDIR, "MineKit_parts.json")))
print("SPOTS", [(round(x * K, 1), round(-y * K, 1)) for x, y in g["spots"]])
