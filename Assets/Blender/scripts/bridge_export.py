"""
Aetherspire Online - themed bridges -> GAME (user approved 2026-12-07). Runs bridge_themes.py (no renders), builds each
variant at its in-game length and writes BridgeThemes/Game/bridges.glb + bridges.json (mesh names per variant).
Mesh names KB_<variant>_<i> (palette texture) / KB_<variant>_G<colour> (glow -> Neon), plus KB_Origin.
Blender (x, y, z) -> Roblox (-x, z, y), 1 m = 2.85 studs. Deck TOP is at z = 0 = the walk collider's top.
"""
import bpy, bmesh, json, math, os, random
from mathutils import Vector

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
NS = {"__name__": "bx", "BRIDGE_TAGS": ()}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "bridge_themes.py"), encoding="utf-8").read(), NS)
OUT = os.path.join(REPO, "Assets", "Blender", "BridgeThemes", "Game")
os.makedirs(OUT, exist_ok=True)
S = 2.85
# variant -> (theme, length in studs). Most spans are 85-93 studs: built at 89 and fitted in Studio.
VARIANTS = {"Verdant": ("Verdant", 89), "Mist": ("Mist", 89), "Dune": ("Dune", 89), "Frost": ("Frost", 89),
            "Cinder": ("Cinder", 89), "Storm": ("Storm", 89), "Capital": ("Capital", 89), "WarpShort": ("Warp", 46),
            "WarpLong": ("Warp", 168)}


def srgb(c):
    return tuple(12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in c)


def mat_info(m):
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
    if not b:
        return srgb(m.diffuse_color[:3]), False
    base = b.inputs["Base Color"]
    col = m.diffuse_color[:3] if base.is_linked else base.default_value[:3]
    em = b.inputs["Emission Color"].default_value[:3]
    if b.inputs["Emission Strength"].default_value > 0 and sum(em) > 0.01:
        return srgb(em), True
    return srgb(col), False


ALL = {}
for var, (theme, studs) in VARIANTS.items():
    fn = NS["BRIDGES"][theme][0]
    coll = bpy.data.collections.new("BX_" + var)
    bpy.context.scene.collection.children.link(coll)
    rng = random.Random(len(theme) * 31 + ord(theme[0]))
    random.seed(7)
    acc = NS["Acc"]("bx" + var)
    fn(acc, studs / S, rng)
    NS["seal"](acc, theme, studs / S)
    acc.finish(coll)
    faces = {}
    for o in coll.objects:
        if o.type != "MESH":
            continue
        me = o.data
        for p in me.polygons:
            m = me.materials[p.material_index]
            faces.setdefault(m.name, []).append([(o.location + me.vertices[i].co) * S for i in p.vertices])
    ALL[var] = faces
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(coll)

names = sorted({n for f in ALL.values() for n in f})
INFO = {n: mat_info(bpy.data.materials[n]) for n in names}
solid = [n for n in names if not INFO[n][1]]
COLS, CELL = 8, 16
rows = max(1, math.ceil(len(solid) / COLS))
W, H = COLS * CELL, rows * CELL
old = bpy.data.images.get("palette_bridges")
if old:
    bpy.data.images.remove(old)
img = bpy.data.images.new("palette_bridges", W, H, alpha=True)
px = [0.0] * (W * H * 4)
UV = {}
for i, n in enumerate(solid):
    cx, cy = i % COLS, i // COLS
    UV[n] = ((cx + 0.5) / COLS, (cy + 0.5) / rows)
    rgb = INFO[n][0]
    for y in range(cy * CELL, (cy + 1) * CELL):
        for x in range(cx * CELL, (cx + 1) * CELL):
            px[(y * W + x) * 4:(y * W + x) * 4 + 4] = [rgb[0], rgb[1], rgb[2], 1.0]
img.pixels = px
img.filepath_raw = os.path.join(OUT, "palette_bridges.png")
img.file_format = "PNG"
img.save()
mat = bpy.data.materials.get("BridgePalette") or bpy.data.materials.new("BridgePalette")
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
tex.image, tex.interpolation = img, "Closest"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

exp = bpy.data.scenes.get("BridgeExport") or bpy.data.scenes.new("BridgeExport")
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


def chunked(polys, uvs):
    out, cur, cur_uv, tris = [], [], [], 0
    for p, uv in zip(polys, uvs):
        if tris + len(p) - 2 > 18000:
            out.append((cur, cur_uv))
            cur, cur_uv, tris = [], [], 0
        cur.append(p)
        cur_uv.append(uv)
        tris += len(p) - 2
    if cur:
        out.append((cur, cur_uv))
    return out


PIECES = {}
for var, faces in ALL.items():
    PIECES[var] = []
    polys, uvs = [], []
    for n, fl in faces.items():
        if not INFO[n][1]:
            polys += fl
            uvs += [UV[n]] * len(fl)
    for i, (p, uv) in enumerate(chunked(polys, uvs)):
        name = f"KB_{var}_{i}"
        make(name, p, mat, uv)
        PIECES[var].append({"n": name})
    for n, fl in faces.items():
        if INFO[n][1]:
            key = n.replace("LK_", "").replace("DH2_", "")
            rgb = INFO[n][0]
            for i, (p, _) in enumerate(chunked(fl, [None] * len(fl))):
                name = f"KB_{var}_G{key}{i if i else ''}"
                make(name, p, bpy.data.materials.new(name))
                PIECES[var].append({"n": name, "glow": "%02X%02X%02X" % tuple(int(min(1, max(0, v)) * 255) for v in rgb), "k": key})
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
me = bpy.data.meshes.new("KB_Origin")
bm.to_mesh(me)
bm.free()
exp.collection.objects.link(bpy.data.objects.new("KB_Origin", me))
path = os.path.join(OUT, "bridges.glb")
with bpy.context.temp_override(scene=exp, view_layer=exp.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_materials="EXPORT")
data = {"pieces": PIECES, "lengths": {v: l for v, (t, l) in VARIANTS.items()}}
json.dump(data, open(os.path.join(OUT, "bridges.json"), "w"), separators=(",", ":"))
tris = {v: sum(len(p) - 2 for fl in f.values() for p in fl) for v, f in ALL.items()}
print("tris", tris, "total", sum(tris.values()), "glb", os.path.getsize(path), "meshes", sum(len(v) for v in PIECES.values()))
