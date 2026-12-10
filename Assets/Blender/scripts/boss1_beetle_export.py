"""
Aetherspire Online - Floor 1 boss ANCIENT MOSSBACK: export for Roblox (baked-clip pipeline of MonsterVisualClient, like the old GwThorn).
Writes to Assets/Blender/Boss1Rework/Export/:
  AncientMossback.glb        one mesh per (motion group, colour), centred on its bounding box, named "AncientMossback__<piece>"
  mossback_parts.json        piece -> centre (Blender metres, rest pose relative to the root), group, colour key; palette
  mossback_clips.lua         baked clips (export frames below), compact "x,y,z,qx,qy,qz|..." per group, Roblox axes, metres
Export timeline (the client hard-codes Idle 1-48, Walk 60-84, Death 150-200 and Attack 100-136 hit 118; skills are found by markers):
  Idle 1-49 | Walk 60-84 | Attack 100-136 (hit 118) | Death 150-200 | Run 210-234
  SporeBreath 361-421 (go 382)  BloomBurst 523-579 (go 545)  ThornLines 652-716 (go 664)  Overgrowth 802-914 (go 888)
  = Spore Gust / Antler Slam / Charge Lines / Bloom Storm of boss1_beetle_anims.py (same keys, retimed only for Attack + Death).
Thin green hind wings are hidden while folded (the in-Blender scale 0.4 trick cannot be baked): Visibility tracks.
Run (after boss1_beetle_anims.py):  exec(open(r"<repo>/Assets/Blender/scripts/boss1_beetle_export.py", encoding="utf-8").read(), {})
"""
import bpy, bmesh, json, os, math
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SC, PRE, NAME = "Boss1BeetleFinal", "D2_", "AncientMossback"
OUT = os.path.join(REPO, "Assets", "Blender", "Boss1Rework", "Export")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes[SC]
bpy.context.window.scene = sc
root = bpy.data.objects[PRE + "Root"]
meshes = [o for o in sc.objects if o.name.startswith(PRE) and o.type == "MESH"]
STEP = 2
MERGE_DIST = 0.08

# ---- export frame -> source frame in the Blender scene
SEGS = [  # name, e0, e1, mapping(e) -> source frame
    ("Idle", 1, 49, lambda e: e),
    ("Walk", 60, 84, lambda e: e + 2),
    ("Attack", 100, 136, lambda e: 100 + (e - 100) * 11 / 18 if e <= 118 else 111 + (e - 118) * 15 / 18),
    ("Death", 150, 200, lambda e: 488 + (e - 150) * 72 / 50),
    ("Run", 210, 234, lambda e: 580 + (e - 210)),
    ("SporeBreath", 361, 421, lambda e: 140 + (e - 361)),
    ("BloomBurst", 523, 579, lambda e: 214 + (e - 523)),
    ("ThornLines", 652, 716, lambda e: 284 + (e - 652)),
    ("Overgrowth", 802, 914, lambda e: 362 + (e - 802)),
]
MARKERS = dict(Idle=1, Idle_end=48, Walk=60, Walk_end=84, Attack=100, Attack_hit=118, Attack_end=136, Death=150, Death_end=200, Run=210, Run_end=234,
               SporeBreath=361, SporeBreath_go=382, SporeBreath_end=421, BloomBurst=523, BloomBurst_go=545, BloomBurst_end=579,
               ThornLines=652, ThornLines_go=664, ThornLines_end=716, Overgrowth=802, Overgrowth_go=888, Overgrowth_end=914)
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
    q = o.rotation_euler.to_quaternion()
    return Matrix.LocRotScale(o.location, q, Vector((1, 1, 1)))


def world_noscale(o):
    if o.parent is None:
        return local_basis(o)
    return world_noscale(o.parent) @ o.matrix_parent_inverse @ local_basis(o)


set_frame(1)
R_INV = world_noscale(root).inverted()
rel = lambda o: R_INV @ world_noscale(o)

# ---- which objects animate
snap = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in sc.objects if o.name.startswith(PRE)}
animated = set()
for e in FRAMES[::3]:
    set_frame(e)
    for o in sc.objects:
        if o.name.startswith(PRE):
            l0, r0 = snap[o.name]
            if (o.location - l0).length > 1e-5 or (Vector(o.rotation_euler) - Vector(r0)).length > 1e-5:
                animated.add(o.name)
set_frame(1)


def group_of(o):
    while o is not None:
        if o.name in animated:
            return o
        o = o.parent
    return None


part = lambda o: o.name[len(PRE):]
groups = {}
for o in meshes:
    g = group_of(o)
    if g is not None:
        groups[part(g)] = g


def srgb(m):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin_ = b.inputs["Base Color"].default_value
    rgb = tuple((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x for x in lin_[:3])
    return rgb, b.inputs["Emission Strength"].default_value


# ---- pieces: (group, colour) buckets
items = []   # (group name, rgb, neon, bmesh-ready mesh copy transformed to the root space)
for o in meshes:
    g = group_of(o)
    gname = part(g) if g else "Static"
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
        items.append([gname, rgb, emit > 0.5, bm, len(bm.faces)])
area = {}
for it in items:
    area[(it[1], it[2])] = area.get((it[1], it[2]), 0) + it[4]
palette, remap = [], {}
for (rgb, neon), _n in sorted(area.items(), key=lambda kv: -kv[1]):
    hit = next((p for p in palette if p[1] == neon and (Vector(p[0]) - Vector(rgb)).length < MERGE_DIST), None)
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
    meta[name] = {"c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)], "g": None if gname == "Static" else gname, "col": name, "tris": tris}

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
rest_g = {n: rel(g) for n, g in groups.items()}
keys = {n: [] for n in groups}
wing_open = {}
for e in FRAMES:
    set_frame(e)
    for n, g in groups.items():
        keys[n].append(to_rbx(rel(g) @ rest_g[n].inverted()))
    for s_ in "LR":
        wi = bpy.data.objects[PRE + "HindWing" + s_ + "_Inner"]
        wing_open.setdefault(s_, []).append((e, abs(wi.rotation_euler.z) < math.radians(88.5)))
set_frame(1)
vis = {}
for name, m in meta.items():
    g = m["g"] or ""
    if g.startswith("HindWing"):
        s_ = g[len("HindWing")]
        track, last = [], None
        for e, v in wing_open[s_]:
            if v != last:
                track.append((e, v))
                last = v
        vis[name] = track


def fmt(k):
    return ",".join(f"{round(v, 4) + 0:g}" for v in k)


L = [f"-- generated (boss1_beetle_export.py, compact): key = x,y,z,qx,qy,qz (qw = +sqrt(1-...)), Roblox axes, metres; baked frames = Frames list",
     "return {", f"\tName = \"{NAME}\", Step = {STEP}, Frames = {{ {', '.join(str(f) for f in FRAMES)} }},",
     "\tMarkers = { " + ", ".join(f"{k} = {v}" for k, v in sorted(MARKERS.items(), key=lambda kv: kv[1])) + " },",
     "\tParts = { " + ", ".join(f"[\"{n}\"] = \"{m['g']}\"" for n, m in meta.items() if m["g"]) + " },",
     "\tVisibility = {"]
for n, tr in vis.items():
    L.append(f"\t\t[\"{n}\"] = {{ " + ", ".join(f"{{ {f_}, {'true' if v else 'false'} }}" for f_, v in tr) + " },")
L.append("\t},")
L.append("\tGroups = {")
for n, ks in keys.items():
    L.append(f"\t\t[\"{n}\"] = \"" + "|".join(fmt(k) for k in ks) + "\",")
L.append("\t},")
L.append("}")
open(os.path.join(OUT, "mossback_clips.lua"), "w", encoding="utf-8").write("\n".join(L) + "\n")
json.dump({"parts": meta, "colors": colors, "groups": list(groups)}, open(os.path.join(OUT, "mossback_parts.json"), "w"), indent=1)
print("[EXPORT]", glb, os.path.getsize(glb), "bytes |", len(meta), "pieces,", sum(m["tris"] for m in meta.values()), "tris |", len(groups), "groups:", list(groups),
      "| wings hidden-keyed", len(vis), "| frames", len(FRAMES))
print("max piece tris", max(m["tris"] for m in meta.values()), "| neon pieces", [n for n, c in colors.items() if c[3]])
