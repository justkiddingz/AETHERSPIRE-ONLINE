"""
Export the winged cat (TG_LP2 + TG_Rig + TGP_* parts, GREY cat) as an in-game pet for Roblox (user 2026-12-10: sell it in the PETS shop, 499 R$, +20% EXP / +20% Gold while worn).
Same idea as pet_poling_export.py / export_monster.py: the pet is rebuilt in game from RIGID mesh parts that are moved by baked bone transforms.
  Assets/Blender/Pet/Cat/Cat.glb           one object per part, origin at its bounding-box centre, rest pose, named "Cat__<Part>"
  Assets/Blender/Pet/Cat/cat_parts.json    per part: centre c / size s (Blender metres, rig space with the FLOOR at z = 0, origin = rig origin), slot (colour slot) and
                                           fixed colour / glow, motion group g (= bone), the 3 colour variants {slot -> sRGB} and the body height
  Assets/Blender/Pet/Cat/cat_clips_<Clip>.lua  baked clips: per bone a delta transform (x,y,z,qx,qy,qz) per key in ROBLOX axes (Blender (x,y,z) -> Roblox (-x,z,y)), metres
Body parts: faces split by dominant bone and by colour slot (Tone / Ears / Tail / Legs / Paws) so the three colour variants only change Part.Color.
Accessories (eyes, mouth, collar, wings...) are merged per (bone, material). Clips: Idle (TG_Idle), IdleB (TG_Lick), IdleC (TG_Jump), Walk (TG_Fly), Pickup (TG_Pickup resampled to 32 frames).
Run in Blender (scene Poling_Anim):  exec(open(r"<repo>/Assets/Blender/scripts/pet_tg_lp2_export.py", encoding="utf-8").read())
"""
import bpy, bmesh, json, os, math
import numpy as np
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Pet", "Cat")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
rig = bpy.data.objects["TG_Rig"]; body = bpy.data.objects["TG_LP2"]
WING_SCALE = 1.35
ZF = -0.505
VARIANTS = {k: v for k, v in globals().get("CAT_VARIANTS", {}).items()}

# ---------------------------------------------------------------- reference pose (no action, wings at their in-game scale)
act0 = rig.animation_data.action
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
for n in ("Wing.L", "Wing.R"):
    rig.pose.bones[n].scale = (WING_SCALE,) * 3
bpy.context.view_layer.update()
A = rig.matrix_world.inverted()
bme = body.data
zmin = min((A @ body.matrix_world @ v.co).z for v in bme.vertices)
T = Matrix.Translation((0, 0, -zmin))
M0 = T @ A                                           # world -> model space (rig space, floor at z = 0)
Mref = {pb.name: pb.matrix.copy() for pb in rig.pose.bones}

# ---------------------------------------------------------------- body: split by dominant bone and colour slot
vg = {g.index: g.name for g in body.vertex_groups}
def vw(v):
    d = {}
    for g in v.groups:
        d[vg[g.group]] = d.get(vg[g.group], 0.0) + g.weight
    return d
VW = [vw(v) for v in bme.vertices]

def ear_k(c):
    zr = c[2] - ZF
    if zr < 0.80 or abs(c[0]) < 0.105:
        return 0.0
    return float(np.clip((zr - 0.80) / 0.05, 0, 1) * np.clip((abs(c[0]) - 0.105) / 0.03, 0, 1))

def slot_of(bone, c):
    if ear_k(c) > 0.5:
        return "Ears"
    base = bone.split(".")[0]
    if base.startswith("Tail"):
        return "Tail"
    if base in ("FrontPaw", "HindPaw"):
        return "Paws"
    if base in ("FrontUpper", "FrontLower", "Thigh", "Shin"):
        return "Legs"
    return "Tone"

pieces = {}   # (group, slot, material-key) -> list of polygons (list of model-space Vectors)
MW = M0 @ body.matrix_world
N3 = MW.to_3x3()
pinfo = []    # per body polygon: (bone, slot, model-space verts, outward normal)
for p in bme.polygons:
    acc = {}
    for vi in p.vertices:
        for b, w in VW[vi].items():
            acc[b] = acc.get(b, 0.0) + w
    bone = max(acc, key=acc.get) if acc else "Chest"
    slot = slot_of(bone, p.center)
    vs = [MW @ bme.vertices[vi].co for vi in p.vertices]
    pinfo.append((bone, slot, vs, (N3 @ p.normal).normalized()))
    pieces.setdefault((bone, slot, None), []).append(vs)
# skirts (user 2026-12-10: "skin tears while animating"): rigid pieces open gaps at the joints. Every bone's piece also gets copies of the 2 rings of
# faces around it (they keep the neighbour own slot / colour), pushed 0.8 .. 2.3 cm BELOW the surface, so a bent joint shows overlapping skin instead of a hole.
SKIRT = globals().get("CAT_SKIRT", (0.008,))
v2p = {}
for pi_, p in enumerate(bme.polygons):
    for vi in p.vertices:
        v2p.setdefault(vi, []).append(pi_)
by_bone = {}
for pi_, info in enumerate(pinfo):
    by_bone.setdefault(info[0], set()).add(pi_)
for bone, own in by_bone.items():
    seen = set(own)
    frontier = own
    for off in SKIRT:
        ring = set()
        for pi_ in frontier:
            for vi in bme.polygons[pi_].vertices:
                for q in v2p[vi]:
                    if q not in seen:
                        ring.add(q)
        for q in ring:
            b2, sl2, vs, nrm = pinfo[q]
            pieces.setdefault((bone, sl2, None), []).append([v - nrm * off for v in vs])
        seen |= ring
        frontier = ring

# joint balls (user 2026-12-10: legs tore open when jumping; deeper skirts made jagged shards): every limb / tail bone also gets a low-poly ball sitting exactly on its
# joint (bone head), as wide as the limb, in the limb's own colour slot. A ball centred on the joint never opens a gap whatever the bend.
BALL_SKIP = ("Pelvis", "Spine", "Chest", "Head", "Ear.L", "Ear.R", "Wing.L", "Wing.R")
BALL_K = globals().get("CAT_BALL_K", 0.52)
for bone, own in by_bone.items():
    if bone in BALL_SKIP:
        continue
    vs_all = [v for pi_ in own for v in pinfo[pi_][2]]
    xs = [v.x for v in vs_all]; ys = [v.y for v in vs_all]
    r = BALL_K * min(max(xs) - min(xs), max(ys) - min(ys))
    h = T @ rig.pose.bones[bone].head
    slot_n = {}
    for pi_ in own:
        slot_n[pinfo[pi_][1]] = slot_n.get(pinfo[pi_][1], 0) + 1
    slot = max(slot_n, key=slot_n.get)
    bm_ = bmesh.new()
    bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=r)
    for f in bm_.faces:
        pieces.setdefault((bone, slot, None), []).append([Vector(v.co) + h for v in f.verts])
    bm_.free()

# ---------------------------------------------------------------- accessories: merge per (bone, material)
def mat_colour(o):
    m = o.data.materials[0] if o.data.materials else None
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None
    col = [1, 1, 1]
    if b:
        col = [float(x) for x in b.inputs["Base Color"].default_value[:3]]
    return m.name if m else "none", col

def srgb(x):
    return round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4)

fixed = {}   # material name -> (colour sRGB, glow)
GLOW = ("TGP_Shine", "TGP_Gem", "TGP_Halo")
for o in bpy.data.objects:
    if not o.name.startswith("TGP_") or o.name.endswith(("_White", "_Orange")) or o.type != "MESH":
        continue
    bone = o.parent_bone if o.parent_type == "BONE" else "Head"
    mname, lin = mat_colour(o)
    fixed[mname] = ([srgb(x) for x in lin], mname in GLOW)
    slot = "Brow" if mname == "TGP_Brow" else "Fixed"
    ca = o.data.color_attributes.get("Col") if mname == "TGP_Wing" else None   # wing feathers: a few flat colour bands (white -> cyan), Roblox ignores vertex colours
    for p in o.data.polygons:
        poly = [M0 @ o.matrix_world @ o.data.vertices[vi].co for vi in p.vertices]
        key = mname
        if ca is not None:
            c = [sum(ca.data[li].color[i] for li in p.loop_indices) / len(p.loop_indices) for i in range(3)]
            band = "Wing_%02x%02x%02x" % tuple(int(round(srgb(x) * 255)) for x in c)
            key = band
            fixed[key] = ([srgb(x) for x in c], False)
        pieces.setdefault((bone, slot, key), []).append(poly)

# ---------------------------------------------------------------- build part meshes (origin at bbox centre), GLB export
tmp = bpy.data.collections.new("Cat_Export"); sc.collection.children.link(tmp)
meta, objs = {}, []
def short(bone, slot, mname):
    if mname:
        return mname.replace("TGP_", "") + "_" + bone.replace(".", "")
    return slot + "_" + bone.replace(".", "")
for (bone, slot, mname), polys in sorted(pieces.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
    verts, faces = [], []
    for poly in polys:
        idx = []
        for c in poly:
            verts.append(c.copy()); idx.append(len(verts) - 1)
        faces.append(idx)
    xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
    lo = Vector((min(xs), min(ys), min(zs))); hi = Vector((max(xs), max(ys), max(zs)))
    c = (lo + hi) / 2
    name = short(bone, slot, mname)
    me = bpy.data.meshes.new("Cat__" + name)
    me.from_pydata([v - c for v in verts], [], faces)
    me.update()
    for pl in me.polygons:
        pl.use_smooth = False
    ob = bpy.data.objects.new("Cat__" + name, me)
    ob.location = c
    tmp.objects.link(ob); objs.append(ob)
    d = {"c": [round(x, 4) for x in c], "s": [round(x, 4) for x in (hi - lo)], "g": bone, "slot": slot, "tris": sum(len(f) - 2 for f in faces)}
    if mname:
        d["col"], d["glow"] = fixed[mname]
        d["mat"] = mname
    meta[name] = d
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    o.select_set(True)
glb = os.path.join(OUT, "Cat.glb")
_gl = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True, export_animations=False, export_yup=True)
try:
    bpy.ops.export_scene.gltf(**_gl, export_vertex_color="NONE")
except TypeError:
    bpy.ops.export_scene.gltf(**_gl, export_colors=False)
top = max(m["c"][2] + m["s"][2] / 2 for m in meta.values() if m["g"] in ("Head", "Ear.L", "Ear.R", "Neck", "Chest", "Pelvis"))
with open(os.path.join(OUT, "cat_parts.json"), "w") as f:
    json.dump({"parts": meta, "height": round(top, 4), "variants": VARIANTS}, f, indent=1)
for o in objs:
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.collections.remove(tmp)

# ---------------------------------------------------------------- bake clips
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))        # Blender -> Roblox axes (proper rotation)
Tinv = T.inverted()
groups = sorted({m["g"] for m in meta.values()})
def to_rbx(D):
    t = D.to_translation()
    R = C @ D.to_3x3().normalized() @ C.transposed()
    q = R.to_quaternion()
    if q.w < 0:
        q = -q
    tr = C @ t
    return (tr.x, tr.y, tr.z, q.x, q.y, q.z)

B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
def enc12(v, lo, hi):                                   # value -> 12-bit -> 2 base64 characters
    q = int(round((min(max(v, lo), hi) - lo) / (hi - lo) * 4095))
    return B64[q >> 6] + B64[q & 63]
def enc_key(k):                                         # x,y,z in [-2, 2] m ; quaternion x,y,z in [-1, 1] -> 12 chars
    return "".join(enc12(k[i], -2.0, 2.0) for i in range(3)) + "".join(enc12(k[i], -1.0, 1.0) for i in range(3, 6))

CLIPS = [("Idle", "TG_Idle", 72, True, 2, None), ("IdleB", "TG_Lick", 96, True, 2, None), ("IdleC", "TG_Jump", 40, True, 2, None),
         ("Walk", "TG_Fly", 24, True, 1, None), ("Pickup", "TG_Pickup", 56, False, 1, 32)]
sizes = {}
for cname, aname, n, loop, step, newlen in CLIPS:
    act = bpy.data.actions[aname]
    rig.animation_data.action = act
    length = newlen or n
    times = list(range(0, length + 1, step if not newlen else 1))
    rows = {g: [] for g in groups}
    for t in times:
        src = 1.0 + (t / length) * n                  # source frame (frame 1 = time 0)
        sc.frame_set(int(math.floor(src)), subframe=src - math.floor(src))
        bpy.context.view_layer.update()
        for g in groups:
            D = T @ (rig.pose.bones[g].matrix @ Mref[g].inverted()) @ Tinv
            rows[g].append(to_rbx(D))
    L = [f"-- generated (pet_tg_lp2_export.py): clip {cname} from {aname}. Per group, per key: 6 values x 12 bit (x,y,z in -2..2 m, qx,qy,qz in -1..1; qw = +sqrt(1-...)), 2 base64 chars each = 12 chars/key, Roblox axes. Times in frames (24 fps). Static identity groups are omitted.",
         "return {", f"\tLength = {length}, Loop = {'true' if loop else 'false'}, Times = {{ {', '.join(str(t) for t in times)} }},", "\tGroups = {"]
    for g in groups:
        ks = rows[g]
        if all(max(abs(x) for x in k) < 1e-4 for k in ks):
            continue
        L.append(f"\t\t[\"{g}\"] = \"" + "".join(enc_key(k) for k in ks) + "\",")
    L += ["\t},", "}"]
    path = os.path.join(OUT, f"cat_clips_{cname}.lua")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    sizes[cname] = (len(times), os.path.getsize(path))
rig.animation_data.action = act0
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
sc.frame_set(1)
print("[EXPORT Cat]", glb, len(meta), "parts", sum(m["tris"] for m in meta.values()), "tris | groups", len(groups), "| clips", sizes, "| height", round(top, 3), "| floor shift", round(zmin, 4))
