"""Soul Grimoire rework - IN GAME meshes (user 2026-12-09: put the approved preview in the game).
1) the six shadows of grim_shadow_concepts_v2.py, one mesh per (shadow, moving part, material): "S_<kind>_<part>_<mat>"
2) the unit effect shapes of grim_rework_all.py (crystal / torus / crescent / star / rod / pool / hand): "F_<name>"
Exports Assets/Blender/GrimRework/GrimKit2.glb and GrimKit2.lua (size + centre of every mesh, pivot of every shadow part, in
ROBLOX axes: Blender (x, y, z) -> Roblox (-x, z, y)). Shadows are in concept METRES (game scale x2.85), shapes in studs.
    exec(open(r"<repo>/Assets/Blender/scripts/grim_game_kit2.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "GrimRework")
V = Vector


def read(name):
    return open(os.path.join(SCR, name), encoding="utf-8").read()


old = bpy.data.scenes.get("GrimKit2")
if old:
    for o in list(old.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    SC = old
else:
    SC = bpy.data.scenes.new("GrimKit2")
bpy.context.window.scene = SC

_v1 = read("grim_shadow_concepts.py")
_base = _v1.split("# ---------------------------------------------------------------- HUNTERS")[0]
_base = _base[_base.index("def lin(h)"):]
_pool = _v1[_v1.index("def pool("):_v1.index("def big_arm(")]
H = {"bpy": bpy, "bmesh": bmesh, "math": math, "random": random, "os": os, "Vector": Vector, "V": Vector, "SC": SC}
exec(_base + _pool, H)
_v2 = read("grim_shadow_concepts_v2.py").split("# ---------------------------------------------------------------- stage")[0]
exec(_v2[_v2.index('PLATE = mat("plate"'):], H)

FNS = {"A1": "h_reaper", "A2": "h_oni", "A3": "h_wing", "B1": "g_lord", "B2": "g_knight", "B3": "g_titan"}
ATTACH = {"scythe": "armR", "swordL": "armL", "swordR": "armR", "sword": "armR"}
PIVOT = {"wingL": (-0.25, 0.3, 2.25), "wingR": (0.25, 0.3, 2.25), "halo": (0.0, 0.8, 3.3)}
made, INFO, PIVS = [], {}, {}


def rb(v):
    return (round(-v[0], 4), round(v[2], 4), round(v[1], 4))


def finish(name, me):
    o = bpy.data.objects.new(name, me)
    assert o.name == name, (o.name, name)
    SC.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = False
    made.append(o)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    c = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)
    INFO[name] = ((round(max(xs) - min(xs), 4), round(max(zs) - min(zs), 4), round(max(ys) - min(ys), 4)), rb(c))


def tree_meshes(e):
    for c in list(e.children):
        if c.type == "MESH":
            yield c
        yield from tree_meshes(c)


# ---------------------------------------------------------------- shadows
for kind, fn in FNS.items():
    root = H["empty"]("tmp_" + kind)
    keep = H["pool"]
    H["pool"] = lambda *a, **k: None
    H[fn](root)
    H["pool"] = keep
    H["motes"](H["empty"]("motes", root), random.Random(5), (0, 0.1, 1.6), (1.6 if kind[0] == "B" else 0.9, 0.5, 1.2), 14, 0.04)
    bpy.context.view_layer.update()
    parts = {c.name.split(".")[0]: c for c in root.children}
    inv = root.matrix_world.inverted()
    groups = {}
    for name, e in parts.items():
        host = ATTACH.get(name, name)
        for m in tree_meshes(e):
            mat = m.data.materials[0].name.replace("GS_", "")
            groups.setdefault((host, mat), []).append(m)
        if name not in ATTACH:
            piv = PIVOT.get(name, tuple(e.location) if name in ("head", "armL", "armR", "armL2", "armR2") else (0, 0, 0))
            PIVS[kind + "." + name] = rb(piv)
    for (host, mat), objs in groups.items():
        bm = bmesh.new()
        for o in objs:
            tmp = o.data.copy()
            tmp.transform(inv @ o.matrix_world)
            bm.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("S_%s_%s_%s" % (kind, host, mat))
        bm.to_mesh(me)
        bm.free()
        me.materials.append(objs[0].data.materials[0])
        finish(me.name, me)

    def kill(o):
        for c in list(o.children):
            kill(c)
        bpy.data.objects.remove(o, do_unlink=True)

    kill(root)

# ---------------------------------------------------------------- effect shapes (authored in Roblox axes: x, y up, z)
MAT = H["mat"]("kit", "8A5BE0", 0.5)


def B(x, y, z):
    return (-x, z, y)


def shape(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("F_" + name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MAT)
    finish(me.name, me)


def loft(bm, rows, closed=False, skip=None):
    n = len(rows)
    for i in range(n if closed else n - 1):
        if skip and skip(i):
            continue
        a, b = rows[i], rows[(i + 1) % n]
        k = len(a)
        for j in range(k):
            bm.faces.new([a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]])


for sides, base in ((4, 0.15), (4, 0.35), (4, 0.5), (5, 0.12), (5, 0.4), (5, 0.6), (6, 0.1), (6, 0.18), (6, 0.65)):
    bm = bmesh.new()
    rings = [[bm.verts.new(B(math.cos(k / sides * math.tau) * r, y, math.sin(k / sides * math.tau) * r)) for k in range(sides)]
             for y, r in ((base, 1.0), (0.68, 0.82))]
    lo, hi = bm.verts.new(B(0, 0, 0)), bm.verts.new(B(0, 1, 0))
    for k in range(sides):
        j = (k + 1) % sides
        bm.faces.new([lo, rings[0][j], rings[0][k]])
        bm.faces.new([rings[0][k], rings[0][j], rings[1][j], rings[1][k]])
        bm.faces.new([rings[1][k], rings[1][j], hi])
    shape("cry_%d_%d" % (sides, round(base * 100)), bm)

for ratio in (0.012, 0.03, 0.055, 0.09, 0.15, 0.25):
    for gaps in (0, 4, 5, 6, 7):
        n = 48 if gaps in (0, 4, 6) else 45 if gaps == 5 else 49
        bm = bmesh.new()
        rows = []
        for i in range(n):
            a = i / n * math.tau
            rows.append([bm.verts.new(B(math.cos(a) * (1 + dx), dy, math.sin(a) * (1 + dx))) for dx, dy in ((ratio, 0), (0, ratio), (-ratio, 0), (0, -ratio))])
        loft(bm, rows, True, (lambda i, g=gaps: i % g == g - 1) if gaps else None)
        shape("tor_%d_%d" % (round(ratio * 1000), gaps), bm)

for sweep in (115, 145, 170, 195):
    for width in (0.1, 0.18, 0.3):
        bm = bmesh.new()
        rows = []
        for i in range(25):
            u = i / 24
            a = math.radians(90 - sweep / 2 + sweep * u)
            w = width * max(0.03, math.sin(math.pi * u) ** 0.8)
            mid, c, s = 1 - w / 2, math.cos(a), math.sin(a)
            rows.append([bm.verts.new(B(c, 0, s)), bm.verts.new(B(c * mid, 0.035, s * mid)),
                         bm.verts.new(B(c * (1 - w), 0, s * (1 - w))), bm.verts.new(B(c * mid, -0.035, s * mid))])
        loft(bm, rows)
        shape("arc_%d_%d" % (sweep, round(width * 100)), bm)

for points, skip in ((5, 2), (6, 2), (7, 3), (8, 3), (9, 4)):
    bm = bmesh.new()
    tube = 0.012
    pts = [V((math.cos(i / points * math.tau), 0, math.sin(i / points * math.tau))) for i in range(points)]
    for i in range(points):
        p, q = pts[i], pts[(i + skip) % points]
        side = (q - p).cross(V((0, 1, 0))).normalized() * tube
        up = V((0, tube, 0))
        a = [bm.verts.new(B(*(p + side))), bm.verts.new(B(*(p + up))), bm.verts.new(B(*(p - side))), bm.verts.new(B(*(p - up)))]
        b = [bm.verts.new(B(*(q + side))), bm.verts.new(B(*(q + up))), bm.verts.new(B(*(q - side))), bm.verts.new(B(*(q - up)))]
        loft(bm, [a, b])
    shape("star_%d_%d" % (points, skip), bm)

bm = bmesh.new()
ends = [[bm.verts.new(B(math.cos(k / 6 * math.tau), y, math.sin(k / 6 * math.tau))) for k in range(6)] for y in (0, 1)]
loft(bm, ends)
bm.faces.new(ends[0][::-1])
bm.faces.new(ends[1])
shape("rod", bm)

bm = bmesh.new()
rng = random.Random(115)
top, bot = [], []
for i in range(34):
    a = i / 34 * math.tau
    r = rng.uniform(0.8, 0.9) if i % 2 else rng.uniform(0.98, 1.16)
    top.append(bm.verts.new(B(math.cos(a) * r, 0.006, math.sin(a) * r)))
    bot.append(bm.verts.new(B(math.cos(a) * r, -0.006, math.sin(a) * r)))
bm.faces.new(top)
bm.faces.new(bot[::-1])
loft(bm, [top, bot]) if False else None
for i in range(34):
    j = (i + 1) % 34
    bm.faces.new([top[i], bot[i], bot[j], top[j]])
shape("pool", bm)

bm = bmesh.new()
HH, TH = 3.4, 0.45
rings = []
for (x, y, z), r in zip([(0, 0, 0), (0.25, HH * 0.45, 0), (-0.1, HH * 0.75, -0.15), (0, HH, -0.3)], [TH * 1.2, TH * 0.8, TH * 0.62, TH * 0.95]):
    rings.append([bm.verts.new(B(x + math.cos(k / 6 * math.tau) * r, y, z + math.sin(k / 6 * math.tau) * r)) for k in range(6)])
loft(bm, rings)
bm.faces.new(rings[-1])
shape("hand", bm)

# ---------------------------------------------------------------- export
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=0.1)
me = bpy.data.meshes.new("REF")
bm.to_mesh(me)
bm.free()
me.materials.append(MAT)
finish("REF", me)
for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(OUT, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "GrimKit2.glb"), export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)


def v3(t):
    return "Vector3.new(%g, %g, %g)" % t


lines = ["-- generated by Assets/Blender/scripts/grim_game_kit2.py: size + centre of every mesh, pivot of every shadow part", "local M = {}"]
lines += ['M["%s"] = { %s, %s }' % (n, v3(s), v3(c)) for n, (s, c) in sorted(INFO.items())]
lines.append("local P = {}")
lines += ['P["%s"] = %s' % (n, v3(p)) for n, p in sorted(PIVS.items())]
lines.append("return { Mesh = M, Pivot = P }")
open(os.path.join(OUT, "GrimKit2.lua"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in made}
print("[KIT2]", len(made), "meshes,", sum(tris.values()), "tris, biggest", max(tris.items(), key=lambda kv: kv[1]))
print("pivots", sorted(PIVS))
