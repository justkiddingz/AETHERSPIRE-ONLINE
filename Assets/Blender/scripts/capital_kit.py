"""
Aetherspire Online - CAPITAL KIT (user 2026-12-07: make it piece by piece, lay all pieces out, check the surfaces,
keep performance).

Every unique piece of the capital concept (capital_concept.py / capital_npc.py / city_trees.py) as a game-ready mesh:
  * ONE solid mesh per piece, coloured by a shared PALETTE TEXTURE (Assets/Blender/Capital/Kit/palette_*.png)
    + at most a few small glow meshes (Neon parts in game)
  * trees = 3 shapes only; the 4 colours are 4 textures on the SAME mesh; leaf cards are single sided
    (set MeshPart.DoubleSided in game)
  * surface pass: degenerate faces removed, inside-out shells flipped, coplanar overlaps (z-fighting) pushed apart,
    faces nobody can see deleted
Ground, canals, plaza and plateau are NOT here: they are built with Studio parts.
Run inside Blender -> scene "CapitalKit"; render() -> Assets/Blender/Capital/kit_*.png
"""
import ast
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "Capital", "Kit")
os.makedirs(OUT, exist_ok=True)


def _read(name):
    return open(os.path.join(SCR, name), encoding="utf-8").read()


# ---------------------------------------------------------------- load the concept's builders (functions only)
C = {"__name__": "capital_kit_src"}
_src = _read("capital_concept.py")
exec(_src[:_src.index("# ---------------------------------------------------------------- scene")], C)
_WANT = ("gable_roof", "window", "townhouse", "round_tower", "banner_post", "guild_hall", "aether_spire", "bridge",
         "gate_arch", "wall_piece", "water_gate", "planter", "lamp_post", "bed")
for node in ast.parse(_src).body:
    if isinstance(node, ast.FunctionDef) and node.name in _WANT:
        exec(ast.get_source_segment(_src, node), C)
exec(_read("capital_npc.py"), C)

L = {"LUSH_KIT_ONLY": True, "__name__": "lush_kit"}
exec(_read("lush_kit.py"), L)
exec(_read("city_trees.py"), L)


def _card_single(acc, col, c, normal, size, twist=0.0, shape="broad", cup=0.25, along=None):
    """one sided leaf card (half the triangles); the game part is DoubleSided"""
    x, y, n = L["frame"](normal)
    if along is not None:
        y = (Vector(along) - n * Vector(along).dot(n)).normalized()
        x = y.cross(n)
    else:
        rot = Matrix.Rotation(twist, 3, n)
        x, y = rot @ x, rot @ y
    bm = acc.acc.setdefault(col, bmesh.new())
    bm.faces.new([bm.verts.new(Vector(c) + (x * u + y * v) * size + n * (abs(u) * size * cup)) for u, v in L["SHAPES"][shape]])


_foliage = L["foliage"]


def _foliage_light(acc, rng, centre, radius, count, size, ramp, zlo, zhi, shape="broad", squash=0.85, twig_col="barkDark",
                   twigs=4, along_out=False):
    """same crown, fewer but bigger cards"""
    _foliage(acc, rng, centre, radius, int(count * 0.6), size * 1.24, ramp, zlo, zhi, shape, squash, twig_col,
             min(twigs, 1), along_out)


L["card"] = _card_single
L["foliage"] = _foliage_light

# ---------------------------------------------------------------- palettes
TREE_SLOTS = ("leaf0", "leaf1", "leaf2", "leaf3", "leaf4", "barkCity", "barkDark")
GLOWS = ("lamp", "aether", "lava")
BUILD_COLOURS = [n for n in C["PAL"] if n not in GLOWS and n not in ("lbl", "cloud")]
PLANT_COLOURS = ["leafDeep", "leafDark", "leaf", "leafLight", "leafSun", "flowerPink", "flowerWhite", "flowerYellow",
                 "flowerCenter", "barkDark"]


def _hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def palette_image(name, colours):
    """colours = [(slot, (r, g, b))] -> a small swatch texture; returns (image, {slot: (u, v)})"""
    cols = 8
    rows = max(1, math.ceil(len(colours) / cols))
    cell = 16
    W, H = cols * cell, rows * cell
    img = bpy.data.images.get(name)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(name, W, H, alpha=True)
    px = [0.0] * (W * H * 4)
    uv = {}
    for i, (slot, rgb) in enumerate(colours):
        cx, cy = i % cols, i // cols
        uv[slot] = ((cx + 0.5) / cols, (cy + 0.5) / rows)
        for y in range(cy * cell, (cy + 1) * cell):
            for x in range(cx * cell, (cx + 1) * cell):
                px[(y * W + x) * 4:(y * W + x) * 4 + 4] = [rgb[0], rgb[1], rgb[2], 1.0]
    img.pixels = px
    img.filepath_raw = os.path.join(OUT, name + ".png")
    img.file_format = "PNG"
    img.save()
    return img, uv


def tex_material(name, img):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation = img, "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    nt.nodes.active = tex
    return m


BUILD_IMG, BUILD_UV = palette_image("palette_city", [(n, _hex_rgb(C["PAL"][n])) for n in BUILD_COLOURS])
BUILD_MAT = tex_material("KIT_City", BUILD_IMG)
PLANT_IMG, PLANT_UV = palette_image("palette_plants", [(n, L["PAL"][n]) for n in PLANT_COLOURS])
PLANT_MAT = tex_material("KIT_Plants", PLANT_IMG)
TREE_MATS, TREE_UV = {}, None
for colour, ramp in L["CITY_RAMPS"].items():
    slots = [("leaf%d" % i, L["PAL"][ramp[i]]) for i in range(5)] + [(n, L["PAL"][n]) for n in ("barkCity", "barkDark")]
    img, TREE_UV = palette_image("palette_tree_" + colour.lower(), slots)
    TREE_MATS[colour] = tex_material("KIT_Tree" + colour, img)


# ---------------------------------------------------------------- surface pass
def islands(bm):
    seen, out = set(), []
    bm.faces.index_update()
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, grp = [f], []
        seen.add(f.index)
        while stack:
            a = stack.pop()
            grp.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b.index not in seen:
                        seen.add(b.index)
                        stack.append(b)
        out.append(grp)
    return out


def fix_inside_out(bm):
    n = 0
    for grp in islands(bm):
        if any(len(e.link_faces) != 2 for f in grp for e in f.edges):
            continue                                    # open shell: no volume to test
        vol = 0.0
        for f in grp:
            v = [lv.co for lv in f.verts]
            for i in range(1, len(v) - 1):
                vol += v[0].dot(v[i].cross(v[i + 1])) / 6
        if vol < -1e-7:
            bmesh.ops.reverse_faces(bm, faces=grp)
            n += 1
    return n


def _inside(p, poly):
    hit = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def coplanar_pairs(bm):
    """faces of DIFFERENT shells and colours lying in the same plane, facing the same way, overlapping = z-fighting"""
    isl = {}
    for i, grp in enumerate(islands(bm)):
        for f in grp:
            isl[f] = i
    bins = {}
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        d = n.dot(f.verts[0].co)
        bins.setdefault((round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d / 0.006)), []).append(f)
    pairs = []
    for key, fs in bins.items():
        other = bins.get((key[0], key[1], key[2], key[3] + 1), [])
        for i, a in enumerate(fs):
            for b in fs[i + 1:] + other:
                if isl[a] == isl[b] or a.material_index == b.material_index or a.normal.dot(b.normal) < 0.999:
                    continue
                if abs(a.normal.dot(b.verts[0].co - a.verts[0].co)) > 0.006:
                    continue
                n = a.normal
                ax = n.orthogonal().normalized()
                ay = n.cross(ax)
                small, big = (a, b) if a.calc_area() <= b.calc_area() else (b, a)
                poly = [(v.co.dot(ax), v.co.dot(ay)) for v in big.verts]
                c = small.calc_center_median()
                pts = [c] + [c.lerp(v.co, 0.7) for v in small.verts]
                if any(_inside((p.dot(ax), p.dot(ay)), poly) for p in pts):
                    pairs.append((small, big))
    return pairs, isl


def fix_zfight(bm, step=0.014):
    first = None
    for it in range(12):
        pairs, isl = coplanar_pairs(bm)
        if first is None:
            first = len(pairs)
        if not pairs:
            return first, 0
        groups = islands(bm)
        move = {}
        for small, big in pairs:
            move[isl[small]] = small.normal.copy()
        for i, n in move.items():
            bmesh.ops.translate(bm, vec=n * step * (1.0 if it < 5 else 0.55), verts=list({v for f in groups[i] for v in f.verts}))
    return first, len(coplanar_pairs(bm)[0])


_DIRS = []
for i in range(64):
    z = 1 - 2 * (i + 0.5) / 64
    r = math.sqrt(1 - z * z)
    _DIRS.append(Vector((r * math.cos(i * 2.39996), r * math.sin(i * 2.39996), z)))


def _samples(f, step=0.14):
    """points spread over the WHOLE face (a big wall can be covered at its corners and centre yet seen elsewhere)"""
    v = [lv.co for lv in f.verts]
    c = f.calc_center_median()
    yield c
    for i in range(len(v)):
        a, b = v[i], v[(i + 1) % len(v)]
        n = max(2, min(48, int(math.ceil(max((a - c).length, (b - c).length, (b - a).length) / step))))
        for u in range(n):
            for w in range(n - u):
                s, t = (u + 0.33) / n, (w + 0.33) / n
                yield c + (a - c) * s + (b - c) * t


def seen_from_outside(bm, tree, rays=120000):
    bm.faces.index_update()
    xs = [v.co for v in bm.verts]
    lo = Vector([min(v[i] for v in xs) for i in range(3)])
    hi = Vector([max(v[i] for v in xs) for i in range(3)])
    rad = (hi - lo).length
    rnd = random.Random(9)
    seen = set()
    for _ in range(rays):
        a, el = rnd.uniform(0, math.tau), math.radians(rnd.uniform(0, 80))
        tgt = Vector([rnd.uniform(lo[j], hi[j]) for j in range(3)])
        d = -Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        hit = tree.ray_cast(tgt - d * rad * 1.5, d)
        if hit[0] is not None and hit[1].dot(d) < 0:
            seen.add(hit[2])
    return seen


def strip_hidden(bm):
    """delete faces no ray can leave from, and the undersides sitting on the ground"""
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    dead = []
    for f in bm.faces:
        n = f.normal
        if n.z < -0.95 and f.calc_center_median().z < 0.05:
            dead.append(f)
            continue
        dirs = [n] + [d for d in _DIRS if d.dot(n) > 0.04]
        if not any(tree.ray_cast(p + n * 0.003, d)[0] is None for p in _samples(f) for d in dirs):
            dead.append(f)
    seen = seen_from_outside(bm, tree)                  # safety net: anything a viewer ray lands on stays
    dead = [f for f in dead if f.index not in seen or (f.normal.z < -0.95 and f.calc_center_median().z < 0.05)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    return len(dead)


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


# ---------------------------------------------------------------- turning builder output into game meshes
def combine(acc):
    """{colour: bmesh} -> one bmesh with material_index = colour slot, + the slot names"""
    names = list(acc.keys())
    out = bmesh.new()
    for i, col in enumerate(names):
        bm = acc[col]
        for f in bm.faces:
            f.material_index = i
        me = bpy.data.meshes.new("kit_tmp")
        bm.to_mesh(me)
        bm.free()
        out.from_mesh(me)
        bpy.data.meshes.remove(me)
    return out, names


def finish_mesh(name, bm, names, uv_map, material, slot_of=lambda n: n):
    layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        uv = uv_map[slot_of(names[f.material_index])]
        for lp in f.loops:
            lp[layer].uv = uv
        f.material_index = 0
        f.smooth = False
    old = bpy.data.meshes.get(name)
    if old:
        bpy.data.meshes.remove(old)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    return me


def glow_material(col):
    return C["mat"](col)


REPORT = {}
RINGS = {}


def city_piece(name, fn, *args):
    k = C["Kit"]()
    C["R"].seed(11)
    fn(k, *args)
    glows = {g: k.acc.pop(g) for g in GLOWS if g in k.acc}
    bm, names = combine(k.acc)
    raw = sum(len(f.verts) - 2 for f in bm.faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-6], context="FACES")
    flipped = fix_inside_out(bm)
    zf, left = fix_zfight(bm)
    hidden = strip_hidden(bm)
    meshes = [finish_mesh("KIT_" + name, bm, names, BUILD_UV, BUILD_MAT)]
    for g, gbm in glows.items():
        me = bpy.data.meshes.new("KIT_%s_Glow_%s" % (name, g))
        gbm.to_mesh(me)
        gbm.free()
        me.materials.append(glow_material(g))
        meshes.append(me)
    tris = sum(tri_count(m) for m in meshes)
    REPORT[name] = {"tris": tris, "raw": raw, "parts": len(meshes), "flipped": flipped, "zfight_found": zf,
                    "zfight_left": left, "hidden_removed": hidden, "biggest_mesh": max(tri_count(m) for m in meshes)}
    return meshes


def spire_pieces():
    """spire = body + the floating rings (their own part so the game can spin them)"""
    k = C["Kit"]()
    C["aether_spire"](k)
    ring_acc = {}
    for col in list(k.acc):
        if col in GLOWS:
            continue
        bm = k.acc[col]
        for grp in islands(bm):
            vs = {v for f in grp for v in f.verts}
            if min(v.co.z for v in vs) > 40 and max(math.hypot(v.co.x, v.co.y) for v in vs) > 5.5:
                dst = ring_acc.setdefault(col, bmesh.new())
                for f in grp:
                    dst.faces.new([dst.verts.new(v.co) for v in f.verts])
                bmesh.ops.delete(bm, geom=grp, context="FACES")

    def body(kk):
        kk.acc = k.acc

    def rings(kk):
        kk.acc = ring_acc

    return city_piece("Spire", body), city_piece("SpireRings", rings)


def tree_piece(shape, seed):
    name = "Tree" + shape
    L["random"].seed(seed)
    acc = L["Acc"](name)
    L["CITY_SHAPES"][shape](acc, random.Random(seed), ("leaf0", "leaf1", "leaf2", "leaf3", "leaf4"))
    bm, names = combine(acc.acc)
    me = finish_mesh("KIT_" + name, bm, names, TREE_UV, TREE_MATS["Green"])
    REPORT[name] = {"tris": tri_count(me), "parts": 1, "biggest_mesh": tri_count(me), "double_sided": True}
    return [me]


def plant_piece(name, fn, *args):
    L["random"].seed(7)
    acc = L["Acc"](name)
    fn(acc, random.Random(7), *args)
    bm, names = combine(acc.acc)
    me = finish_mesh("KIT_" + name, bm, names, PLANT_UV, PLANT_MAT)
    REPORT[name] = {"tris": tri_count(me), "parts": 1, "biggest_mesh": tri_count(me), "double_sided": True}
    return [me]


def bush_piece():
    """one bush mesh on the tree palette, so it comes in the four city colours"""
    L["random"].seed(400)
    acc = L["Acc"]("Bush")
    L["city_bush"](acc, random.Random(400), ("leaf0", "leaf1", "leaf2", "leaf3", "leaf4"))
    bm, names = combine(acc.acc)
    me = finish_mesh("KIT_Bush", bm, names, TREE_UV, TREE_MATS["Green"])
    REPORT["Bush"] = {"tris": tri_count(me), "parts": 1, "biggest_mesh": tri_count(me), "double_sided": True}
    return [me]


def build_all():
    P = {}
    houses = (("HouseA", (7.0, 6.0, 2)), ("HouseB", (8.5, 6.5, 3)), ("HouseC", (6.0, 5.5, 3, "roof2", "roof")),
              ("HouseRed", (9.0, 6.0, 2, "roofRed", "roofRed")), ("HouseShopTeal", (8.0, 6.0, 2, "roof", "roof2", "teal")),
              ("HouseShopRed", (7.5, 6.0, 2, "roof2", "roof", "red")))
    for name, args in houses:
        P[name] = city_piece(name, C["townhouse"], *args)
    for name, fn in (("Smithy", "smithy"), ("Shop", "shop"), ("Boutique", "boutique"), ("Vault", "vault"),
                     ("WorldMarket", "worldmarket"), ("GuildHall", "guild_hall")):
        P[name] = city_piece(name, C[fn])
    P["Gate"] = city_piece("Gate", C["gate_arch"])
    P["Wall8m"] = city_piece("Wall8m", C["wall_piece"], 8.0)
    P["Tower"] = city_piece("Tower", C["round_tower"])
    P["WaterGate"] = city_piece("WaterGate", C["water_gate"])
    P["Spire"], P["SpireRings"] = spire_pieces()
    P["Bridge"] = city_piece("Bridge", C["bridge"])
    P["Lamp"] = city_piece("Lamp", C["lamp_post"])
    P["BannerBlue"] = city_piece("BannerBlue", C["banner_post"])
    P["BannerRed"] = city_piece("BannerRed", C["banner_post"], "red")
    P["Planter"] = city_piece("Planter", C["planter"])
    P["TreeBed"] = city_piece("TreeBed", C["bed"])
    for i, shape in enumerate(("Round", "Tall", "Tier")):
        P["Tree" + shape] = tree_piece(shape, 300 + i * 10)
    P["Bush"] = bush_piece()
    P["FlowersPink"] = plant_piece("FlowersPink", L["flower_patch"], ("flowerPink", "flowerWhite"))
    P["FlowersYellow"] = plant_piece("FlowersYellow", L["flower_patch"], ("flowerYellow", "flowerWhite"))
    P["GrassClump"] = plant_piece("GrassClump", L["grass"])
    P["Fern"] = plant_piece("Fern", L["fern"])
    return P


# ---------------------------------------------------------------- showroom
ROWS = (("homes", ("HouseA", "HouseB", "HouseC", "HouseRed", "HouseShopTeal", "HouseShopRed")),
        ("npc", ("Smithy", "Shop", "Boutique", "Vault", "WorldMarket", "GuildHall")),
        ("walls", ("Gate", "Wall8m", "Tower", "WaterGate", "Bridge", "Spire", "SpireRings")),
        ("street", ("Lamp", "BannerBlue", "BannerRed", "Planter", "TreeBed", "Bush", "FlowersPink", "FlowersYellow",
                    "GrassClump", "Fern")),
        ("trees", ("TreeRound", "TreeTall", "TreeTier")))
ROW_Y = {"homes": 0.0, "npc": -30.0, "walls": 34.0, "street": -54.0, "trees": -70.0}
ROW_VIEW = {}


def layout(P):
    scn = bpy.data.scenes.get("CapitalKit") or bpy.data.scenes.new("CapitalKit")
    for ob in list(scn.collection.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.window.scene = scn

    def put(meshes, name, at, material=None, rz=0.0):
        for me in meshes:
            ob = bpy.data.objects.new(me.name[4:], me)
            ob.location, ob.rotation_euler.z, ob["piece"] = at, rz, name
            scn.collection.objects.link(ob)
            if material:
                ob.material_slots[0].link = "OBJECT"
                ob.material_slots[0].material = material
        return ob

    def label(text, x, y, size):
        cu = bpy.data.curves.new("kitlbl", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = text, size, "CENTER", "TOP"
        cu.materials.append(C["mat"]("iron"))
        ob = bpy.data.objects.new("lbl", cu)
        ob.location, ob.rotation_euler.x = (x, y, size * 2.3), math.radians(90)
        scn.collection.objects.link(ob)

    def width(name):
        xs = [v.co.x for me in P[name] for v in me.vertices]
        ys = [v.co.y for me in P[name] for v in me.vertices]
        return min(xs), max(xs), min(ys)

    for row, names in ROWS:
        gap = {"homes": 3.5, "npc": 4.0, "walls": 5.0, "street": 2.2, "trees": 1.6}[row]
        items = []
        for n in names:
            x0, x1, y0 = width(n)
            if row == "trees":
                items += [(n, c, x1 - x0, x0, y0) for c in L["CITY_RAMPS"]]
            else:
                items.append((n, None, x1 - x0, x0, y0))
        total = sum(max(w, 3.0 if row == "street" else w) + gap for _, _, w, _, _ in items) - gap
        x = -total / 2
        y = ROW_Y[row]
        front = min(i[4] for i in items)
        for n, colour, w, x0, y0 in items:
            cell = max(w, 3.0 if row == "street" else w)
            cx = x + cell / 2
            low = min(v.co.z for me in P[n] for v in me.vertices)
            put(P[n], n, (cx - (x0 + w / 2), y, -low + 1.0 if n == "SpireRings" else 0), TREE_MATS[colour] if colour else None)
            text = "%s %s\n%s tris" % (n, colour or "", format(REPORT[n]["tris"], ","))
            label(text, cx, y + front - 0.7, {"homes": 0.95, "npc": 0.95, "walls": 1.3, "street": 0.45, "trees": 0.5}[row])
            x += cell + gap
        ROW_VIEW[row] = (total, y)
    me = bpy.data.meshes.new("KIT_floor")
    me.from_pydata([(-140, -100, -0.02), (140, -100, -0.02), (140, 70, -0.02), (-140, 70, -0.02)], [], [(0, 1, 2, 3)])
    me.materials.append(C["mat"]("paving"))
    scn.collection.objects.link(bpy.data.objects.new("floor", me))
    world = bpy.data.worlds.get("CAP_World")
    if world:
        scn.world = world
    for nm, rot, e, col in (("sun", (46, 0, -35), 3.0, (1.0, 0.9, 0.74)), ("fill", (62, 0, 130), 0.6, (0.72, 0.78, 1.0))):
        lt = bpy.data.lights.get("KIT_" + nm) or bpy.data.lights.new("KIT_" + nm, "SUN")
        lt.energy, lt.color = e, col
        ob = bpy.data.objects.new("KIT_" + nm, lt)
        ob.rotation_euler = tuple(math.radians(v) for v in rot)
        scn.collection.objects.link(ob)
    cam = bpy.data.objects.new("KIT_cam", bpy.data.cameras.new("KIT_cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    try:
        scn.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scn.render.engine = "BLENDER_EEVEE_NEXT"
    scn.view_settings.view_transform = "Standard"
    return scn


def render(scn, rows=None):
    cam = scn.camera
    out = []
    for row in rows or [r for r, _ in ROWS]:
        total, y = ROW_VIEW[row]
        tall = {"homes": 6.0, "npc": 5.0, "walls": 30.0, "street": 2.0, "trees": 2.5}[row]
        aim = Vector((0, y - (0 if row != "walls" else 2), tall))
        pitch = math.radians({"walls": 17, "street": 30, "trees": 18}.get(row, 24))
        cam.data.lens = 70
        dist = total * 70 / 36 * 1.08
        if row == "walls":
            dist *= 1.15
        cam.location = aim + Vector((0, -math.cos(pitch), math.sin(pitch))) * dist
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.clip_end = 2000
        scn.render.resolution_x = 2200
        scn.render.resolution_y = {"homes": 800, "npc": 800, "walls": 1400, "street": 650, "trees": 700}[row]
        hidden = []
        for ob in scn.collection.objects:           # only this row in front of the camera
            if (ob.type == "FONT" or ob.get("piece")) and abs(ob.location.y - y) > 9:
                ob.hide_render = True
                hidden.append(ob)
        scn.render.filepath = os.path.join(OUT, "kit_%s.png" % row)
        bpy.ops.render.render(write_still=True)
        for ob in hidden:
            ob.hide_render = False
        out.append(scn.render.filepath)
    return out


def save(scn):
    json.dump(REPORT, open(os.path.join(OUT, "kit_report.json"), "w"), indent=1)
    bpy.data.libraries.write(os.path.join(OUT, "CapitalKit.blend"), {scn}, fake_user=True)
