"""
Aetherspire Online - Floor 4 "Frostveil Peaks" -> GAME (user 2026-12-07: "put it in the game").
Run inside the Blender session that holds scene "FrostKit" (Floor4_FrostFloor.blend), after frost_floor.py.
Writes Floor4Frost/Game/frost_kit.glb (each used prop ONCE, in studs: one palette-textured mesh + one mesh per glow colour)
and Floor4Frost/Game/frost_layout.rbxmx (a StringValue with the placement data as JSON, built from floor4_layout.json).
Blender (x, y, z) -> Roblox (-x, z, y), 1 m = 2.85 studs.
"""
import bpy, bmesh, json, math, os
from mathutils import Matrix, Vector

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
BASE = os.path.join(REPO, "Assets", "Blender", "Floor4Frost")
OUT = os.path.join(BASE, "Game")
os.makedirs(OUT, exist_ok=True)
S = 2.85
LAY = json.load(open(os.path.join(BASE, "floor4_layout.json"), encoding="utf-8"))
USED = sorted({e["prop"] for e in LAY["props"] if e["prop"] != "MonsterPack"})

scn = bpy.data.scenes["FrostKit"]
bpy.context.window.scene = scn
bpy.context.view_layer.update()


def srgb(c):
    return tuple(12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in c)


def mat_info(m):
    """-> (colour sRGB, is_glow)"""
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
    if not b:
        return srgb(m.diffuse_color[:3]), False
    base = b.inputs["Base Color"]
    col = m.diffuse_color[:3] if base.is_linked else base.default_value[:3]
    strength = b.inputs["Emission Strength"].default_value
    em = b.inputs["Emission Color"].default_value[:3]
    if strength > 0 and sum(em) > 0.01:
        return srgb(em), True
    return srgb(col), False


def gather(piece):
    """{material name: [triangle/quad corner lists in piece space (studs)]}"""
    coll = bpy.data.collections["FK_" + piece]
    meshes = [o for o in coll.objects if o.type == "MESH"]
    origin = meshes[0].location.copy()
    dg = bpy.context.evaluated_depsgraph_get()
    faces = {}
    for o in meshes:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        for p in me.polygons:
            m = me.materials[p.material_index]
            pts = [(mw @ me.vertices[i].co - origin) * S for i in p.vertices]
            faces.setdefault(m.name, []).append(pts)
        ev.to_mesh_clear()
    return faces


ALL = {p: gather(p) for p in USED}
names = sorted({n for f in ALL.values() for n in f})
INFO = {n: mat_info(bpy.data.materials[n]) for n in names}
solid = [n for n in names if not INFO[n][1]]

# palette texture shared by every solid mesh
COLS, CELL = 8, 16
rows = max(1, math.ceil(len(solid) / COLS))
W, H = COLS * CELL, rows * CELL
old = bpy.data.images.get("palette_frost")
if old:
    bpy.data.images.remove(old)
img = bpy.data.images.new("palette_frost", W, H, alpha=True)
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
img.filepath_raw = os.path.join(OUT, "palette_frost.png")
img.file_format = "PNG"
img.save()
mat = bpy.data.materials.get("FrostPalette") or bpy.data.materials.new("FrostPalette")
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
tex.image, tex.interpolation = img, "Closest"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

exp = bpy.data.scenes.get("FrostExport") or bpy.data.scenes.new("FrostExport")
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
    ob = bpy.data.objects.new(name, me)
    exp.collection.objects.link(ob)
    return ob


PIECES = {}
for piece, faces in ALL.items():
    PIECES[piece] = []
    polys, uvs = [], []
    for n, fl in faces.items():
        if not INFO[n][1]:
            polys += fl
            uvs += [UV[n]] * len(fl)
    chunks = []  # Roblox mesh limit: keep every mesh under 18k triangles
    cur, cur_uv, tris = [], [], 0
    for p, uv in zip(polys, uvs):
        if tris + len(p) - 2 > 18000:
            chunks.append((cur, cur_uv))
            cur, cur_uv, tris = [], [], 0
        cur.append(p)
        cur_uv.append(uv)
        tris += len(p) - 2
    if cur:
        chunks.append((cur, cur_uv))
    for i, (p, uv) in enumerate(chunks):
        name = f"KF_{piece}_{i}"
        make(name, p, mat, uv)
        PIECES[piece].append({"n": name})
    for n, fl in faces.items():
        if INFO[n][1]:
            name = f"KF_{piece}_G{n.replace('LK_', '').replace('DH2_', '')}"
            gm = bpy.data.materials.new(name)
            make(name, fl, gm)
            rgb = INFO[n][0]
            PIECES[piece].append({"n": name, "glow": "%02X%02X%02X" % tuple(int(min(1, max(0, v)) * 255) for v in rgb),
                                  "k": n.replace("LK_", "").replace("DH2_", "")})
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
me = bpy.data.meshes.new("KF_Origin")
bm.to_mesh(me)
bm.free()
exp.collection.objects.link(bpy.data.objects.new("KF_Origin", me))

path = os.path.join(OUT, "frost_kit.glb")
with bpy.context.temp_override(scene=exp, view_layer=exp.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_materials="EXPORT")

# placement data
r1 = lambda v: round(v, 1)
pnames = USED
props = [[pnames.index(e["prop"]), r1(e["x"]), r1(e["z"]), r1(e["y"]), round(e["scale"], 2), round(e["yaw"])]
         for e in LAY["props"] if e["prop"] != "MonsterPack"]
spawns, patches = [], []
HL = 572 / S / 2
pack = 0
for e in LAY["props"]:
    if e["prop"] != "MonsterPack":
        continue
    pack += 1
    px_, py_ = -e["x"] / S, e["z"] / S
    zone = 1 if py_ < -HL / 3 else (2 if py_ < HL / 3 else 3)
    rz = math.radians(e["yaw"])
    patches.append([e["x"], e["z"]])
    for u, v, role in ((-1.8, -1.2, 0), (1.8, -1.2, 0), (0.0, 2.2, 1)):
        X = px_ + u * math.cos(rz) - v * math.sin(rz)
        Y = py_ + u * math.sin(rz) + v * math.cos(rz)
        spawns.append([r1(-X * S), r1(Y * S), role, zone, pack])
data = {"names": pnames, "pieces": PIECES, "props": props, "spawns": spawns, "patches": patches, "trail": LAY["trail"]}
text = json.dumps(data, separators=(",", ":"))
xml = ('<roblox version="4"><Item class="StringValue" referent="R0"><Properties><string name="Name">FrostLayout</string>'
       '<string name="Value">%s</string></Properties></Item></roblox>') % text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
open(os.path.join(OUT, "frost_layout.rbxmx"), "w", encoding="utf-8").write(xml)
print("pieces", len(PIECES), "meshes", sum(len(v) for v in PIECES.values()), "palette", len(solid), "props", len(props),
      "spawns", len(spawns), "glb", os.path.getsize(path), "json", len(text))
print("parts in game", sum(len(PIECES[pnames[p[0]]]) for p in props))
