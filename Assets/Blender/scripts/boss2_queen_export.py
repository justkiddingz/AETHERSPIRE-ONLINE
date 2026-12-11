"""
Aetherspire Online - Floor 2 boss MIST WING QUEEN: export for Roblox (baked-clip pipeline of MonsterVisualClient, like the Ancient Mossback).
Run AFTER boss2_queen_anims.py (scene "Boss2QueenAnims"). Writes to Assets/Blender/Boss2Rework/Export/:
  MistWingQueen.glb        one mesh per (motion group, colour), centred on its bounding box, named "MistWingQueen__<piece>"
  queen_parts.json         piece -> centre (Blender metres, rest pose, model space), group, colour key; palette
  queen_clips.lua          baked clips, compact "x,y,z,qx,qy,qz|..." per group, Roblox axes, metres (pack with pack_clips_rle.py)
  queen_clips_carrier.rbxmx  the packed clip ModuleScript as a Roblox model file (upload as Model, LoadAsset in Studio)
Export timeline (the client hard-codes Idle 1-48, Walk 60-84, Attack 100-136 hit 118, Death 150-200, Run 210-234):
  Attack = Twin Scythe (hit 1 at 118, hit 2 ~0.3 s later); skills follow from 300 with markers <Name>, <Name>_go (= strike), <Name>_end.
  Multi-beat skills are split: GalePursuit + GalePursuit2, MirageGrid + MirageGrid2 (the server sends each beat).
The root's ground position and yaw are stripped (the game moves / turns the boss); its height and tilt stay in the clip (pounce arc, hover).
"""
import bpy, bmesh, json, os, math
from mathutils import Matrix, Vector, Euler

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SC, NAME = "Boss2QueenAnims", "MistWingQueen"
OUT = os.path.join(REPO, "Assets", "Blender", "Boss2Rework", "Export")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes[SC]
bpy.context.window.scene = sc
root = next(o for o in sc.objects if o.name.split(".")[0] == "Q2_Root")
meshes = [o for o in root.children_recursive if o.type == "MESH"]
STEP = 2
MERGE_DIST = 0.08
SHIFT = Matrix.Translation((0, -1.6, 0))      # model origin 1.6 m behind the waist: body centred on the hitbox
clips = json.load(open(os.path.join(REPO, "Assets", "Blender", "Boss2Rework", "queen_clips.json")))
B = {k: v["beats"] for k, v in clips.items()}
CL = {k: (v["start"], v["end"]) for k, v in clips.items()}

SEGS = [  # name, e0, e1, mapping(e) -> source frame
    ("Idle", 1, 49, lambda e: CL["Idle"][0] + (e - 1)),
    ("Walk", 60, 84, lambda e: CL["Walk"][0] + (e - 60)),
    ("Attack", 100, 136, lambda e: (CL["TwinScythe"][0] + (e - 100) * (B["TwinScythe"]["hit1"] - CL["TwinScythe"][0]) / 18) if e <= 118
        else B["TwinScythe"]["hit1"] + (e - 118) * 30 / 18),
    ("Death", 150, 200, lambda e: CL["Death"][0] + (e - 150) * (CL["Death"][1] - CL["Death"][0]) / 50),
    ("Run", 210, 234, lambda e: CL["Run"][0] + (e - 210) * 28 / 24),
]
MARKERS = dict(Idle=1, Idle_end=48, Walk=60, Walk_end=84, Attack=100, Attack_hit=118, Attack_end=136, Death=150, Death_end=200,
               Run=210, Run_end=234)
hit2 = 118 + (B["TwinScythe"]["hit2"] - B["TwinScythe"]["hit1"]) * 18 / 30
MARKERS["Attack_hit2"] = round(hit2)
g, p, m, d = B["GalePursuit"], B["LotusPounce"], B["MirageGrid"], B["MoonveilDrift"]
SKILLS = [  # name, src start, src strike, src end
    ("GalePursuit", g["start"], g["h1"], g["h1"] + 10),
    ("GalePursuit2", g["h1"] + 10, g["h2"], g["end"]),
    ("LotusPounce", p["start"], p["hit"], p["end"]),
    ("MirageGrid", m["start"], m["h1"], m["a2"]),
    ("MirageGrid2", m["a2"], m["h2"], m["end"]),
    ("MoonveilDrift", d["start"], d["hit"], d["end"]),
]
cur = 300
for nm, a, go, en in SKILLS:
    e0, e1 = cur, cur + (en - a)
    SEGS.append((nm, e0, e1, (lambda a_, e0_: (lambda e: a_ + (e - e0_)))(a, e0)))
    MARKERS[nm], MARKERS[nm + "_go"], MARKERS[nm + "_end"] = e0, e0 + (go - a), e1
    cur = (e1 // 10 + 3) * 10
FRAMES = set()
for _n, a, b, _f in SEGS:
    FRAMES.update(range(a, b + 1, STEP))
    FRAMES.add(b)
FRAMES.update(MARKERS.values())
FRAMES = sorted(FRAMES)


def src_of(e):
    for _n, a, b, f in SEGS:
        if a <= e <= b:
            return f(e)
    raise Exception(e)


def set_frame(e):
    s = src_of(e)
    sc.frame_set(int(math.floor(s)), subframe=s - math.floor(s))


def local_basis(o):
    return Matrix.LocRotScale(o.location, o.rotation_euler.to_quaternion(), Vector((1, 1, 1)))


def world_noscale(o):
    if o.parent is None:
        return local_basis(o)
    return world_noscale(o.parent) @ o.matrix_parent_inverse @ local_basis(o)


def root_strip():
    """root transform the game does NOT do itself: height + tilt (no ground position, no yaw)"""
    rx, ry, _rz = root.rotation_euler
    return Matrix.Translation((0, 0, root.location.z)) @ Euler((rx, ry, 0)).to_matrix().to_4x4()


def rel(o):
    return SHIFT @ root_strip() @ world_noscale(root).inverted() @ world_noscale(o)


part = lambda o: o.name.split(".")[0][3:]
groups = {part(o): o for o in meshes}


def srgb(mat):
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin_ = b.inputs["Base Color"].default_value
    rgb = tuple((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x for x in lin_[:3])
    return rgb, b.inputs["Emission Strength"].default_value


set_frame(1)
items = []
for o in meshes:
    M = rel(o)
    me_ = o.data
    for mi, mat in enumerate(me_.materials):
        if mat is None:
            continue
        rgb, emit = srgb(mat)
        bm = bmesh.new()
        bm.from_mesh(me_)
        bm.transform(M)
        kill = [f for f in bm.faces if f.material_index != mi]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        if not bm.faces:
            bm.free()
            continue
        items.append([part(o), rgb, emit > 0.5, bm, len(bm.faces)])
area = {}
for it in items:
    area[(it[1], it[2])] = area.get((it[1], it[2]), 0) + it[4]
palette, remap = [], {}
for (rgb, neon), _n in sorted(area.items(), key=lambda kv: -kv[1]):
    hit = next((q for q in palette if q[1] == neon and (Vector(q[0]) - Vector(rgb)).length < MERGE_DIST), None)
    if hit is None:
        hit = (rgb, neon)
        palette.append(hit)
    remap[(rgb, neon)] = hit
buckets = {}
for gname, rgb, neon, bm, _n in items:
    c, n = remap[(rgb, neon)]
    hexc = "".join("%02X" % max(0, min(255, round(v * 255))) for v in c)
    buckets.setdefault((gname, hexc, n), []).append(bm)

tmp = bpy.data.collections.new(NAME + "_Export")
sc.collection.children.link(tmp)
objs, meta, colors = [], {}, {}
for (gname, hexc, neon), bms in sorted(buckets.items()):
    bm = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new("t")
        b.to_mesh(me)
        b.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    co = [v.co for v in bm.verts]
    lo = Vector(tuple(min(v[i] for v in co) for i in range(3)))
    hi = Vector(tuple(max(v[i] for v in co) for i in range(3)))
    c = (lo + hi) / 2
    bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
    for f in bm.faces:
        f.smooth = False
        f.material_index = 0
    name = "%s_%s%s" % (gname, hexc, "N" if neon else "")
    me = bpy.data.meshes.new(f"{NAME}__{name}")
    tris = len(bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f"{NAME}__{name}", me)
    ob.location = c
    tmp.objects.link(ob)
    objs.append(ob)
    colors[name] = [int(hexc[0:2], 16), int(hexc[2:4], 16), int(hexc[4:6], 16), neon]
    meta[name] = {"c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)], "g": gname, "col": name, "tris": tris}

for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    o.select_set(True)
glb = os.path.join(OUT, NAME + ".glb")
kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True, export_animations=False, export_yup=True,
          export_materials="NONE")
try:
    bpy.ops.export_scene.gltf(**kw, export_vertex_color="NONE")
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
for o in objs:
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)

# ---- bake
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))


def to_rbx(D):
    t = D.to_translation()
    R = C @ D.to_3x3().normalized() @ C.transposed()
    q = R.to_quaternion()
    tr = C @ t
    if q.w < 0:
        q = -q
    return [tr.x, tr.y, tr.z, q.x, q.y, q.z]


set_frame(1)
rest_g = {n: rel(o) for n, o in groups.items()}
keys = {n: [] for n in groups}
for e in FRAMES:
    set_frame(e)
    for n, o in groups.items():
        keys[n].append(to_rbx(rel(o) @ rest_g[n].inverted()))
set_frame(1)


def fmt(k):
    return ",".join(f"{round(v, 4) + 0:g}" for v in k)


L = [f"-- generated (boss2_queen_export.py, compact): key = x,y,z,qx,qy,qz (qw = +sqrt(1-...)), Roblox axes, metres; baked frames = Frames list",
     "return {", f"\tName = \"{NAME}\", Step = {STEP}, Frames = {{ {', '.join(str(f) for f in FRAMES)} }},",
     "\tMarkers = { " + ", ".join(f"{k} = {v}" for k, v in sorted(MARKERS.items(), key=lambda kv: kv[1])) + " },",
     "\tParts = { " + ", ".join(f"[\"{n}\"] = \"{mm['g']}\"" for n, mm in meta.items()) + " },",
     "\tVisibility = {},",
     "\tGroups = {"]
for n, ks in keys.items():
    L.append(f"\t\t[\"{n}\"] = \"" + "|".join(fmt(k) for k in ks) + "\",")
L.append("\t},")
L.append("}")
open(os.path.join(OUT, "queen_clips.lua"), "w", encoding="utf-8").write("\n".join(L) + "\n")
json.dump({"parts": meta, "colors": colors, "groups": list(groups), "markers": MARKERS}, open(os.path.join(OUT, "queen_parts.json"), "w"), indent=1)
print("[EXPORT]", glb, os.path.getsize(glb), "bytes |", len(meta), "pieces,", sum(mm["tris"] for mm in meta.values()), "tris |", len(groups), "groups",
      "| frames", len(FRAMES), "| markers", MARKERS)
