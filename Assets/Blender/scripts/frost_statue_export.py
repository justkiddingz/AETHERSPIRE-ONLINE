"""
FrozenKing v2 "Throne of Ice" (user picked version 3 on 2026-12-07) -> Floor4Frost/Game/frost_king_v2.glb, in studs,
same format as frost_export.py: one palette-textured mesh + one mesh per glow colour + KF_Origin.
Writes Floor4Frost/Game/frost_king_v2.json = the piece list for ServerStorage.WorldGen.FrostLayout.pieces.FrozenKing.
"""
import bpy, bmesh, json, math, os, random

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
g = {"__name__": "kingexport"}
src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "frost_statues.py"), encoding="utf-8").read()
exec(src.replace("\r\n", "\n").rstrip().rsplit("\nbuild()", 1)[0], g)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Frost", "Game")
S = 2.85

random.seed(33)
acc = g["Acc"]("king")
g["statue_throne"](acc, random.Random(33))
PAL, GLOW = g["PAL"], g["GLOW"]


def srgb(c):
    return tuple(12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in c)


def info(col):
    m = g["material"](col)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if col in GLOW:
        return srgb(b.inputs["Emission Color"].default_value[:3]), True
    return srgb(b.inputs["Base Color"].default_value[:3]), False


solid = sorted(c for c in acc.acc if c not in GLOW)
COLS, CELL = 8, 16
rows = max(1, math.ceil(len(solid) / COLS))
W, H = COLS * CELL, rows * CELL
old = bpy.data.images.get("palette_king")
if old:
    bpy.data.images.remove(old)
img = bpy.data.images.new("palette_king", W, H, alpha=True)
px = [0.0] * (W * H * 4)
UV = {}
for i, n in enumerate(solid):
    cx, cy = i % COLS, i // COLS
    UV[n] = ((cx + 0.5) / COLS, (cy + 0.5) / rows)
    rgb = info(n)[0]
    for y in range(cy * CELL, (cy + 1) * CELL):
        for x in range(cx * CELL, (cx + 1) * CELL):
            px[(y * W + x) * 4:(y * W + x) * 4 + 4] = [rgb[0], rgb[1], rgb[2], 1.0]
img.pixels = px
img.filepath_raw = os.path.join(OUT, "palette_king.png")
img.file_format = "PNG"
img.save()
mat = bpy.data.materials.get("KingPalette") or bpy.data.materials.new("KingPalette")
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
tex.image, tex.interpolation = img, "Closest"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

exp = bpy.data.scenes.get("KingExport") or bpy.data.scenes.new("KingExport")
for o in list(exp.collection.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def make(name, polys, material, uvs=None):
    verts, faces = [], []
    for pts in polys:
        i = len(verts)
        verts += pts
        faces.append(list(range(i, i + len(pts))))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs:
        layer = me.uv_layers.new(name="UVMap")
        li = 0
        for p, uv in zip(me.polygons, uvs):
            for _ in p.loop_indices:
                layer.data[li].uv = uv
                li += 1
    me.materials.append(material)
    exp.collection.objects.link(bpy.data.objects.new(name, me))


pieces, polys, uvs = [], [], []
for col, (verts, faces) in acc.acc.items():
    fl = [[verts[i] * S for i in f] for f in faces]
    if col in GLOW:
        name = "KF_FrozenKing2_G" + col
        make(name, fl, bpy.data.materials.new(name))
        rgb = info(col)[0]
        pieces.append({"n": name, "glow": "%02X%02X%02X" % tuple(int(min(1, max(0, v)) * 255) for v in rgb), "k": col})
    else:
        polys += fl
        uvs += [UV[col]] * len(fl)
make("KF_FrozenKing2_0", polys, mat, uvs)
pieces.insert(0, {"n": "KF_FrozenKing2_0"})
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
me = bpy.data.meshes.new("KF_Origin")
bm.to_mesh(me)
bm.free()
exp.collection.objects.link(bpy.data.objects.new("KF_Origin", me))
# the export scene must hold exactly these names (Blender adds .001 when a name is taken)
bad = [o.name for o in exp.collection.objects if "." in o.name]
path = os.path.join(OUT, "frost_king_v2.glb")
with bpy.context.temp_override(scene=exp, view_layer=exp.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_materials="EXPORT")
json.dump(pieces, open(os.path.join(OUT, "frost_king_v2.json"), "w"), separators=(",", ":"))
zs = [v.z for verts, _ in acc.acc.values() for v in verts]
xs = [v.x for verts, _ in acc.acc.values() for v in verts]
ys = [v.y for verts, _ in acc.acc.values() for v in verts]
print(json.dumps(pieces))
print("studs: width %.1f depth %.1f height %.1f" % ((max(xs) - min(xs)) * S, (max(ys) - min(ys)) * S, max(zs) * S))
print("tris", sum(len(f) - 2 for _, faces in acc.acc.values() for f in faces), "bytes", os.path.getsize(path), "renamed", bad)
