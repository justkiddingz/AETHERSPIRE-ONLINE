"""
Aetherspire Online - Floor 4 boss MOON QUEEN IDOL: export for Roblox (baked-clip pipeline of MonsterVisualClient, same as the sphinx).
Run AFTER boss4_moonqueen_anims.py (scene "Boss4MoonQueenAnims"; the FX preview objects FX3_* are skipped). Writes to Boss4Rework/Export/:
  MoonQueenIdol.glb, moonqueen_parts.json, moonqueen_clips.lua (pack with pack_clips_rle.py), lua_tables.txt (PARTS / VARS for BakedMonsterBuilder)
Export timeline (client hard-codes Idle 1-48, Walk 60-84, Attack 100 -> hit 118, Death 150-200, Run 210-234):
  Walk / Run = the Float loop (she hovers). Attack = Claw Rake: 100-118 wind-up to the rake, 118-148 the rest at 1.5x (stab at Attack_stab).
  Skills from 300 with markers <Name>, <Name>_go (= strike), <Name>_end. The halo is HIDDEN (Visibility) while it flies in Halo Reaping.
Hands use quaternions (rotation_mode QUATERNION): the transforms are read from matrix_basis, never rotation_euler.
"""
import bpy, bmesh, json, os, math
from mathutils import Matrix, Vector, Euler

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SC, NAME = "Boss4MoonQueenAnims", "MoonQueenIdol"
OUT = os.path.join(REPO, "Assets", "Blender", "Boss4Rework", "Export")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes[SC]
bpy.context.window.scene = sc
root = next(o for o in sc.objects if o.name.split(".")[0] == "Q4_Root")
meshes = [o for o in root.children_recursive if o.type == "MESH" and o.name.startswith("Q4_")]
STEP = 2
MERGE_DIST = 0.08
clips = json.load(open(os.path.join(REPO, "Assets", "Blender", "Boss4Rework", "moonqueen_clips.json")))
B = {k: v["beats"] for k, v in clips.items()}
CL = {k: (v["start"], v["end"]) for k, v in clips.items()}
rk = B["ClawRake"]
FL = CL["Float"]
SEGS = [  # name, e0, e1, mapping(e) -> source frame
    ("Idle", 1, 49, lambda e: CL["Idle"][0] + (e - 1) * (CL["Idle"][1] - CL["Idle"][0]) / 48),
    ("Walk", 60, 84, lambda e: FL[0] + (e - 60) * (FL[1] - FL[0]) / 24),
    ("Attack", 100, 148, lambda e: (rk["start"] + (e - 100) * (rk["hit1"] - rk["start"]) / 18) if e <= 118
        else rk["hit1"] + (e - 118) * (rk["end"] - rk["hit1"]) / 30),
    ("Death", 150, 200, lambda e: CL["Death"][0] + (e - 150) * (CL["Death"][1] - CL["Death"][0]) / 50),
    ("Run", 210, 234, lambda e: FL[0] + (e - 210) * (FL[1] - FL[0]) / 24),
]
STAB = 118 + round((rk["hit2"] - rk["hit1"]) * 30 / (rk["end"] - rk["hit1"]))
MARKERS = dict(Idle=1, Idle_end=48, Walk=60, Walk_end=84, Attack=100, Attack_hit=118, Attack_stab=STAB, Attack_end=148, Death=150, Death_end=200,
               Run=210, Run_end=234)
cr, gt, ms, le, fd, hr = B["CrescentRend"], B["GlacialTalons"], B["MoonfallShove"], B["LunarEclipse"], B["FrozenDecree"], B["HaloReaping"]
SKILLS = [  # name, src start, src strike, src end
    ("CrescentRend", cr["start"], cr["hit"], cr["end"]),
    ("GlacialTalons", gt["start"], gt["hit"], gt["end"]),
    ("MoonfallShove", ms["start"], ms["hit"], ms["end"]),
    ("LunarEclipse", le["start"], le["hit"], le["end"]),
    ("FrozenDecree", fd["start"], fd["mark"], fd["f1"]),
    ("HaloReaping", hr["start"], hr["go"], hr["end"]),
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
    loc, rot, _s = o.matrix_basis.decompose()
    return Matrix.LocRotScale(loc, rot, Vector((1, 1, 1)))


def world_noscale(o):
    if o.parent is None:
        return local_basis(o)
    return world_noscale(o.parent) @ o.matrix_parent_inverse @ local_basis(o)


def root_strip():
    """root transform the game does NOT do itself: height + tilt (no ground position, no yaw)"""
    rx, ry, _rz = root.matrix_basis.to_euler()
    return Matrix.Translation((0, 0, root.matrix_basis.translation.z)) @ Euler((rx, ry, 0)).to_matrix().to_4x4()


SHIFT = Matrix.Identity(4)


def rel(o):
    return SHIFT @ root_strip() @ world_noscale(root).inverted() @ world_noscale(o)


part = lambda o: o.name.split(".")[0][3:]
groups = {part(o): o for o in meshes}


def srgb(mat):
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin_ = b.inputs["Base Color"].default_value
    rgb = tuple((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x for x in lin_[:3])
    return rgb, b.inputs["Emission Strength"].default_value


# body centred on the hitbox: shift by the rest-pose XY centre of everything
set_frame(1)
_pts = [rel(o) @ v.co for o in meshes for v in o.data.vertices]
_cx = (min(p.x for p in _pts) + max(p.x for p in _pts)) / 2
_cy = (min(p.y for p in _pts) + max(p.y for p in _pts)) / 2
SHIFT = Matrix.Translation((-_cx, -_cy, 0))
print("[EXPORT] shift", round(-_cx, 3), round(-_cy, 3), "height", round(max(p.z for p in _pts), 2))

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
hid = {n: [] for n in groups}
for e in FRAMES:
    set_frame(e)
    for n, o in groups.items():
        keys[n].append(to_rbx(rel(o) @ rest_g[n].inverted()))
        shown = min(o.matrix_world.to_scale()) > 0.2
        if not hid[n] or hid[n][-1][1] != shown:
            hid[n].append((e, shown))
set_frame(1)
VIS = {}
for name, mm in meta.items():
    h = hid[mm["g"]]
    if len(h) > 1:
        VIS[name] = h


def fmt(k):
    return ",".join(f"{round(v, 4) + 0:g}" for v in k)


L = [f"-- generated (boss4_moonqueen_export.py, compact): key = x,y,z,qx,qy,qz (qw = +sqrt(1-...)), Roblox axes, metres; baked frames = Frames list",
     "return {", f"\tName = \"{NAME}\", Step = {STEP}, Frames = {{ {', '.join(str(f) for f in FRAMES)} }},",
     "\tMarkers = { " + ", ".join(f"{k} = {v}" for k, v in sorted(MARKERS.items(), key=lambda kv: kv[1])) + " },",
     "\tParts = { " + ", ".join(f"[\"{n}\"] = \"{mm['g']}\"" for n, mm in meta.items()) + " },",
     "\tVisibility = {" + ", ".join(f"[\"{n}\"] = {{ " + ", ".join(f"{{ {f}, {str(v).lower()} }}" for f, v in h) + " }" for n, h in VIS.items()) + "},",
     "\tGroups = {"]
for n, ks in keys.items():
    L.append(f"\t\t[\"{n}\"] = \"" + "|".join(fmt(k) for k in ks) + "\",")
L.append("\t},")
L.append("}")
open(os.path.join(OUT, "moonqueen_clips.lua"), "w", encoding="utf-8").write("\n".join(L) + "\n")
json.dump({"parts": meta, "colors": colors, "groups": list(groups), "markers": MARKERS}, open(os.path.join(OUT, "moonqueen_parts.json"), "w"), indent=1)
print("[EXPORT]", glb, os.path.getsize(glb), "bytes |", len(meta), "pieces,", sum(mm["tris"] for mm in meta.values()), "tris |", len(groups), "groups",
      "| frames", len(FRAMES), "| markers", MARKERS)

# PARTS / VARS for BakedMonsterBuilder
parts_l = ",".join(f'["{n}"]={{{mm["c"][0]},{mm["c"][1]},{mm["c"][2]},"{n}"}}' for n, mm in meta.items())
vars_l = ",".join(f'["{n}"]={{{c[0]},{c[1]},{c[2]},{"true" if c[3] else "false"}}}' for n, c in colors.items())
open(os.path.join(OUT, "lua_tables.txt"), "w").write("local PARTS={" + parts_l + "}\nlocal VARS={{\"Queen\",{" + vars_l + "}}}\n")
