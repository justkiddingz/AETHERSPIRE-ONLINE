"""HEAVENLY JUDGE sword + shield game meshes, built from the SAME shape code as the approved preview sws_judge_all.py (v2).
One mesh per (shape, game colour): <Shape>_K navy, _R royal, _A azure, _S silver, _W white. Rings and the diamond are one
neutral mesh (colour set in game). Authored in roblox coords, exported through loc3 -> blender (-x, z, y).
Export: Assets/Blender/SwsJudge/SwsJudgeKit.glb -> Studio ReplicatedStorage.Assets.FX.SwsJudgeFX
"""
import os, math, textwrap
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "SwsJudge", "SwsJudgeKit.glb")
SRC = open(os.path.join(SCR, "sws_judge_all.py"), encoding="utf-8").read()
V = Vector
TAU = math.tau
NAVY, ROYAL, AZURE, SILVER, WHITE = "K", "R", "A", "S", "W"

prev = bpy.context.window.scene
SC = bpy.data.scenes.get("SwsJudgeKit") or bpy.data.scenes.new("SwsJudgeKit")
for o in list(SC.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.context.window.scene = SC
made = []


def loc3(x, y, z):
    return (-x, z, y)


def finish(name, bm):
    for v in bm.verts:
        v.co = Vector(loc3(*v.co))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old = bpy.data.meshes.get(name)
    if old and old.users == 0:
        bpy.data.meshes.remove(old)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.name = name
    o = bpy.data.objects.new(name, me)
    o.name = name
    SC.collection.objects.link(o)
    made.append(o)


def hull_into(big, pts):
    part = bmesh.new()
    for p in pts:
        part.verts.new(p)
    bmesh.ops.convex_hull(part, input=part.verts)
    verts = {v: big.verts.new(v.co) for v in part.verts if v.link_faces}
    for f in part.faces:
        try:
            big.faces.new([verts[v] for v in f.verts])
        except ValueError:
            pass
    part.free()


def emit(name, parts):
    groups = {}
    for m, pts in parts:
        groups.setdefault(m, []).append(pts)
    for m, hulls in groups.items():
        big = bmesh.new()
        for pts in hulls:
            hull_into(big, pts)
        finish(f"{name}_{m}", big)


def multi(parts):
    return parts


# ------------------------------------------------------------------ the preview's own shapes
exec(SRC[SRC.index("def slab(poly, z0, z1):"):SRC.index("# ------------------------------------------------------------------------------------------ shapes")])
exec(SRC[SRC.index("def sword_mesh():"):SRC.index("class Cut:")])
exec(SRC[SRC.index("def octa(r, y"):SRC.index("class Prop:")])
emit("Sword", sword_mesh())
emit("Seal", seal_mesh(True))
emit("SealOpen", seal_mesh(False))
for name, span, width in (("CresA", 2.6, 0.3), ("CresB", 1.8, 0.42), ("CresC", 2.2, 0.4), ("CresD", 2.8, 0.45), ("CresE", 2.4, 0.3),
                          ("CresF", 2.1, 0.22), ("CresG", 1.6, 0.3), ("CresH", 2.0, 0.3)):
    emit(name, crescent_mesh(span, width))
emit("Sigil", sigil_mesh())
emit("Helm", helm_mesh())
emit("Chest", chest_mesh())
emit("PadL", pauldron_mesh(-1))
emit("PadR", pauldron_mesh(1))
emit("Leg", [("K", octa(0.34, 0.0, 6) + octa(0.26, 1.9, 6)), ("S", octa(0.42, 0.0, 6) + octa(0.36, 0.35, 6))])
emit("Link", link_mesh())
emit("Pan", disc_mesh())
emit("Gavel", gavel_head())
emit("Bell", bell_mesh())
emit("Gate", gate_mesh())


# ------------------------------------------------------------------ rings (radius 1 in XZ) and the diamond
def ring_mesh(name, width, gaps):
    big = bmesh.new()
    n = 48
    for i in range(n):
        if gaps and i % 12 in (10, 11):
            continue
        q = [(math.cos(j / n * TAU) * r, math.sin(j / n * TAU) * r) for j, r in ((i, 1), (i + 1, 1), (i + 1, 1 + width), (i, 1 + width))]
        hull_into(big, [(x, -0.02, z) for x, z in q] + [(x, 0.02, z) for x, z in q])
    finish(name, big)


for w in (3, 4, 5, 6, 7, 8, 9, 10, 12):
    ring_mesh("RingG%d" % w, w / 100, True)
    ring_mesh("RingS%d" % w, w / 100, False)
dia = bmesh.new()
hull_into(dia, [(0.5, 0, 0), (-0.5, 0, 0), (0, 0.5, 0), (0, -0.5, 0), (0, 0, 0.5), (0, 0, -0.5)])
finish("Dia", dia)


# ------------------------------------------------------------------ buff emblem pieces (XY, +Z toward the viewer)
def flat_mesh(name, polys, depth):
    big = bmesh.new()
    for poly in polys:
        a = [big.verts.new((x, y, depth)) for x, y in poly]
        b = [big.verts.new((x, y, depth + 0.04)) for x, y in poly]
        big.faces.new(a[::-1])
        big.faces.new(b)
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            big.faces.new([a[i], a[j], b[j], b[i]])
    finish(name, big)


HEATER = [(0.0, -1.0), (0.62, -0.52), (0.82, 0.15), (0.82, 0.80), (0.0, 0.62), (-0.82, 0.80), (-0.82, 0.15), (-0.62, -0.52)]
body = textwrap.dedent(SRC[SRC.index("    def arc(r0, r1, a0, a1"):SRC.index("    born = [False]\n\n    def play(t, t0, t1):")])
EMBLEM_INFO = []
for symbol in ("shield", "crown", "bell"):
    index = [0]

    def flat(polys, m, depth, spin=0.0):
        i = index[0]
        index[0] += 1
        shared = i < 4  # disc, ring, two arcs: the same on every emblem
        name = ("EmBase%d" % i) if shared else ("Em_%s%d" % (symbol, i - 3))
        if not shared or symbol == "shield":
            flat_mesh(f"{name}_{m}", polys, depth)
            EMBLEM_INFO.append((f"{name}_{m}", spin))
        return None, spin

    exec(body, {"math": math, "TAU": TAU, "flat": flat, "symbol": symbol, "HEATER": HEATER,
                "NAVY": NAVY, "ROYAL": ROYAL, "AZURE": AZURE, "SILVER": SILVER, "WHITE": WHITE})

for name, pt in (("REF", (0, 0, 0)), ("AXIS", (1, 2, 3))):
    big = bmesh.new()
    bmesh.ops.create_cube(big, size=0.1)
    for v in big.verts:
        v.co += Vector(pt)
    finish(name, big)

for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
bpy.context.window.scene = prev
print("[SWS JUDGE KIT]", len(made), "meshes", OUT, os.path.getsize(OUT))
print("emblems", EMBLEM_INFO)
bad = [o.name for o in made if "." in o.name]
print("renamed", bad)
