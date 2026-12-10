"""
Floor 5 monsters -> ONE GLB for Roblox (same method as Floor 1, user 2026-12-09: only the EYES glow).
Mesh name:  F2<Monster>__<Part>_<RRGGBB>[_N];  F2<Monster>__Origin marks the ground centre.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f3_rework_export.py", encoding="utf-8").read())
"""
import bpy, bmesh, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
NO_RENDER = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "f5_rework_concepts.py"), encoding="utf-8").read())
_an = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f5_rework_anim.py"), encoding="utf-8").read()
import math
S = math.sin
RIGS = {n: {} for n in ("Kilnback", "Sparkwright", "LadleKnight", "FurnaceLantern", "Tongwalker", "SmelterSaint")}
exec(_an[_an.index("FXDEF = {"):_an.index("def _fxadd")])                       # adds the Fx0.. particle meshes (rest position)
sc = bpy.data.scenes["F5Rework"]
OUT = os.path.join(REPO, "Assets", "Blender", "Floor5Rework")

EXPORT = {n: n for n in ("Kilnback", "Sparkwright", "LadleKnight", "FurnaceLantern", "Tongwalker", "SmelterSaint")}
DROP_PARTS = {"Ground"}                                                     # puddles / reeds that would walk along
MERGE_DIST = 0.09                                                           # colours this close become one


def srgb(m):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin_ = b.inputs["Base Color"].default_value
    rgb = tuple((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x for x in lin_[:3])
    return rgb, b.inputs["Emission Strength"].default_value, b.inputs["Alpha"].default_value


export_objs, report = [], []
col = bpy.data.collections.new("F5_Export")
sc.collection.children.link(col)
for gx, (out_name, root_name) in enumerate(EXPORT.items()):
    root = sc.objects[root_name]
    items = []                                     # (part, rgb, neon, mesh object, tris)
    for o in root.children:
        if o.type != "MESH":
            continue
        part = o["part"]
        rgb, emit, alpha = srgb(o.data.materials[0])
        if part in DROP_PARTS:
            continue
        neon = emit > 0.5
        items.append([part, rgb, neon, o, sum(len(p.vertices) - 2 for p in o.data.polygons)])
    # palette: biggest colours first, near ones fold into them
    area = {}
    for it in items:
        area[(it[1], it[2])] = area.get((it[1], it[2]), 0) + it[4]
    palette = []
    remap = {}
    for (rgb, neon), _n in sorted(area.items(), key=lambda kv: -kv[1]):
        hit = next((p for p in palette if p[1] == neon and (Vector(p[0]) - Vector(rgb)).length < MERGE_DIST), None)
        if hit is None:
            palette.append((rgb, neon))
            hit = (rgb, neon)
        remap[(rgb, neon)] = hit
    buckets = {}
    for part, rgb, neon, o, _t in items:
        c, n = remap[(rgb, neon)]
        hexc = "".join("%02X" % max(0, min(255, round(v * 255))) for v in c)
        buckets.setdefault((part, hexc, n), []).append(o)
    off = Vector((gx * 12.0, 0, 0))
    tris = 0
    for (part, hexc, neon), objs in buckets.items():
        bm = bmesh.new()
        for o in objs:
            me = o.data.copy()
            me.transform(Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4())
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        tris += len(bm.faces)
        co = [v.co for v in bm.verts]
        centre = Vector(tuple((min(v[i] for v in co) + max(v[i] for v in co)) / 2 for i in range(3)))
        bmesh.ops.translate(bm, verts=bm.verts, vec=-centre)
        for f in bm.faces:
            f.smooth = False
            f.material_index = 0
        name = "F5%s__%s_%s%s" % (out_name, part, hexc, "_N" if neon else "")
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        ob.location = centre + off
        col.objects.link(ob)
        export_objs.append(ob)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.1)
    me = bpy.data.meshes.new("F5%s__Origin" % out_name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("F5%s__Origin" % out_name, me)
    ob.location = off
    col.objects.link(ob)
    export_objs.append(ob)
    zs = [(it[3].matrix_basis @ v.co).z for it in items for v in it[3].data.vertices]
    report.append((out_name, len(buckets), tris, round(max(zs), 3)))

bpy.context.view_layer.update()
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in export_objs:
    o.select_set(True)
glb = os.path.join(OUT, "F5Monsters.glb")
kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True,
          export_animations=False, export_yup=True, export_materials="NONE")
try:
    bpy.ops.export_scene.gltf(**kw, export_vertex_color="NONE")
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
names = [o.name for o in export_objs]
for o in export_objs:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.collections.remove(col)
print("GLB", glb, os.path.getsize(glb), "bytes")
for r in report:
    print("  %-11s parts %3d  tris %6d  body top %.2f m" % r)
for k in EXPORT:
    cols = {}
    for n in names:
        if n.startswith("F5%s__" % k) and not n.endswith("Origin"):
            h = n.split("__")[1].split("_")[1]
            cols[h] = cols.get(h, 0) + 1
    print(k, sorted(cols.items(), key=lambda kv: -kv[1]))
