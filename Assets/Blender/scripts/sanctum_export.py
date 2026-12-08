"""
Aetherspire Online - Floor 7 "Aether Sanctum" + Boss 7 arena -> GAME (user 2026-12-07: "OK, put it in the game").
Runs the approved layout (sanctum_floor.py, no renders), then writes Floor7Sanctum/Game/sanctum_kit.glb and
sanctum_layout.rbxmx. Same format as storm_export.py. Blender (x, y, z) -> Roblox (-x, z, y), 1 m = 2.85 studs.
"""
import bpy, bmesh, json, math, os
from mathutils import Matrix, Vector

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
NS = {"__name__": "sx", "FLOOR_VIEWS": ()}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sanctum_floor.py"), encoding="utf-8").read(), NS)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor7Sanctum", "Game")
os.makedirs(OUT, exist_ok=True)
S = 2.85
LAYOUT, FLATS, BEDPOS, ONEOFF, PROTO = NS["LAYOUT"], NS["FLATS"], NS["BEDPOS"], NS["ONEOFF"], NS["PROTO"]
Acc, box = NS["Acc"], NS["box"]

# a flower bed's marble kerb as one piece
bed = Acc("bed")
for cx, cy, sx, sy in ((0, -1.75, 3.8, 0.3), (0, 1.75, 3.8, 0.3), (-1.75, 0, 0.3, 3.2), (1.75, 0, 0.3, 3.2)):
    box(bed, "marbleP", (cx, cy, 0.04), (sx, sy, 0.1))
box(bed, "lawn2", (0, 0, 0.0), (3.2, 3.2, 0.03))
bed_coll = bpy.data.collections.new("SA_B_FlowerBed")
bpy.context.scene.collection.children.link(bed_coll)
bed.finish(bed_coll)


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


def gather(objects, local):
    """{material name: [corner lists in piece space (studs)]}; local = one-off pieces keep their own mesh coordinates"""
    meshes = [o for o in objects if o.type == "MESH"]
    origin = Vector() if local else meshes[0].location.copy()
    faces = {}
    for o in meshes:
        me = o.data
        mw = Matrix() if local else Matrix.Translation(o.location)
        for p in me.polygons:
            m = me.materials[p.material_index]
            pts = [(mw @ me.vertices[i].co - origin) * S for i in p.vertices]
            faces.setdefault(m.name, []).append(pts)
    return faces


USED = sorted({e["prop"] for e in LAYOUT if e["prop"] != "MonsterPack"})
ALL = {p: gather(PROTO[p].objects, False) for p in USED}
for name, coll, loc, rot in ONEOFF:
    ALL[name] = gather(bpy.data.collections[coll].objects, True)
ALL["FlowerBed"] = gather(bed_coll.objects, True)

names = sorted({n for f in ALL.values() for n in f})
INFO = {n: mat_info(bpy.data.materials[n]) for n in names}
solid = [n for n in names if not INFO[n][1]]

COLS, CELL = 8, 16
rows = max(1, math.ceil(len(solid) / COLS))
W, H = COLS * CELL, rows * CELL
old = bpy.data.images.get("palette_sanctum")
if old:
    bpy.data.images.remove(old)
img = bpy.data.images.new("palette_sanctum", W, H, alpha=True)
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
img.filepath_raw = os.path.join(OUT, "palette_sanctum.png")
img.file_format = "PNG"
img.save()
mat = bpy.data.materials.get("SanctumPalette") or bpy.data.materials.new("SanctumPalette")
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
tex.image, tex.interpolation = img, "Closest"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

exp = bpy.data.scenes.get("SanctumExport") or bpy.data.scenes.new("SanctumExport")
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


def chunked(polys, uvs):
    """Roblox mesh limit: keep every mesh under 18k triangles"""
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
for piece, faces in ALL.items():
    PIECES[piece] = []
    polys, uvs = [], []
    for n, fl in faces.items():
        if not INFO[n][1]:
            polys += fl
            uvs += [UV[n]] * len(fl)
    for i, (p, uv) in enumerate(chunked(polys, uvs)):
        name = f"KA_{piece}_{i}"
        make(name, p, mat, uv)
        PIECES[piece].append({"n": name})
    for n, fl in faces.items():
        if INFO[n][1]:
            key = n.replace("LK_", "").replace("DH2_", "")
            rgb = INFO[n][0]
            for i, (p, _) in enumerate(chunked(fl, [None] * len(fl))):
                name = f"KA_{piece}_G{key}{i if i else ''}"
                make(name, p, bpy.data.materials.new(name))
                PIECES[piece].append({"n": name, "glow": "%02X%02X%02X" % tuple(int(min(1, max(0, v)) * 255) for v in rgb), "k": key})
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
me = bpy.data.meshes.new("KA_Origin")
bm.to_mesh(me)
bm.free()
exp.collection.objects.link(bpy.data.objects.new("KA_Origin", me))

path = os.path.join(OUT, "sanctum_kit.glb")
with bpy.context.temp_override(scene=exp, view_layer=exp.view_layers[0]):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, use_selection=False,
                              export_apply=True, export_animations=False, export_materials="EXPORT")

# ---------------------------------------------------------------- placement data (x/z/y = Roblox offsets in studs)
r1 = lambda v: round(v, 2)
pnames = list(ALL)
props = [[pnames.index(e["prop"]), r1(e["x"]), r1(e["z"]), r1(e["y"]), round(e["scale"], 3), round(e["yaw"], 1)]
         for e in LAYOUT if e["prop"] != "MonsterPack"]
for name, coll, loc, rot in ONEOFF:
    props.append([pnames.index(name), r1(-loc[0] * S), r1(loc[1] * S), r1(loc[2] * S), 1, r1(math.degrees(rot))])
for x, y in BEDPOS:
    props.append([pnames.index("FlowerBed"), r1(-x * S), r1(y * S), 0, 1, 0])
HL = 572 / S / 2
spawns, patches, pack = [], [], 0
for e in LAYOUT:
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
# flat ground pieces: [colour key, centre x, centre z, size x, size z, height]
flats = [[col, r1(-(x0 + x1) / 2 * S), r1((y0 + y1) / 2 * S), r1((x1 - x0) * S), r1((y1 - y0) * S), round(z, 3)]
         for col, x0, y0, x1, y1, z in FLATS if col not in ("outer", "lawn")]

# anti-climb walls (standard): footprint of everything between knee and head height, as rectangles
NO_WALL = ("WhiteTree", "GoldTree", "LilacTree", "BlushTree", "Cliff", "Camp", "Grass", "Flowers", "BlushFlowers", "SunLilies",
           "PearlMushrooms", "Bush", "Seal", "ArenaFloor", "Island", "WorldTree", "GreatHalo", "FlowerBed")
CELL_M = 0.4


def footprint(faces):
    cells, top = set(), 0.0
    for fl in faces.values():
        for pts in fl:
            v = [p / S for p in pts]
            lo, hi = min(p.z for p in v), max(p.z for p in v)
            top = max(top, hi)
            if hi < 0.9 or lo > 2.4:
                continue
            for i in range(1, len(v) - 1):
                a, b, c = v[0], v[i], v[i + 1]
                n = int(max((b - a).length, (c - a).length, (c - b).length) / (CELL_M * 0.5)) + 1
                for u in range(n + 1):
                    for w in range(n + 1 - u):
                        q = a + (b - a) * (u / n) + (c - a) * (w / n)
                        if 0.5 <= q.z <= 2.4:
                            cells.add((math.floor(q.x / CELL_M), math.floor(q.y / CELL_M)))
    if not cells:
        return [], top
    x0, x1 = min(c[0] for c in cells) - 1, max(c[0] for c in cells) + 1
    y0, y1 = min(c[1] for c in cells) - 1, max(c[1] for c in cells) + 1
    out, todo = set(), [(x0, y0)]
    while todo:
        c = todo.pop()
        if c in out or c in cells or not (x0 <= c[0] <= x1 and y0 <= c[1] <= y1):
            continue
        out.add(c)
        todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
    left = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if (x, y) not in out}
    rects = []
    while left:
        x, y = min(left, key=lambda c: (c[1], c[0]))
        w = 1
        while (x + w, y) in left:
            w += 1
        h = 1
        while all((x + i, y + h) in left for i in range(w)):
            h += 1
        for i in range(w):
            for j in range(h):
                left.discard((x + i, y + j))
        rects.append([round((x + w / 2) * CELL_M, 2), round((y + h / 2) * CELL_M, 2), round(w * CELL_M, 2), round(h * CELL_M, 2)])
    return rects, top


WALLS = {}
for piece, faces in ALL.items():
    if not piece.startswith(NO_WALL):
        rects, top = footprint(faces)
        WALLS[piece] = {"top": round(top, 2), "rects": rects}
print("wall rects:", {k: len(v["rects"]) for k, v in WALLS.items()})
data = {"names": pnames, "pieces": PIECES, "props": props, "spawns": spawns, "patches": patches, "flats": flats, "walls": WALLS}
text = json.dumps(data, separators=(",", ":"))
xml = ('<roblox version="4"><Item class="StringValue" referent="R0"><Properties><string name="Name">SanctumLayout</string>'
       '<string name="Value">%s</string></Properties></Item></roblox>') % text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
open(os.path.join(OUT, "sanctum_layout.rbxmx"), "w", encoding="utf-8").write(xml)
tris = sum(sum(len(p) - 2 for fl in f.values() for p in fl) for f in ALL.values())
print("pieces", len(PIECES), "meshes", sum(len(v) for v in PIECES.values()), "unique tris", tris, "palette", len(solid), "props", len(props),
      "spawns", len(spawns), "flats", len(flats), "glb", os.path.getsize(path), "json", len(text))
print("parts in game", sum(len(PIECES[pnames[p[0]]]) for p in props))
