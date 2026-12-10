"""
Export the blocky SimpleCat (SimpleCat collection, SC_Rig, grey colouring) as the in-game Aether Cat (replaces the TG_LP2 winged cat, user 2026-12-10).
Same format as pet_tg_lp2_export.py (PetFollowClient "bones" pets): rigid mesh parts moved by baked bone transforms.
  Pet/SimpleCat/Game/Cat.glb              one object per part, origin at its bbox centre, rest pose, named "Cat__<Part>"
  Pet/SimpleCat/Game/cat_parts.json       per part: c / s (Blender metres, rig space, FLOOR at z = 0), slot (colour slot), fixed colour / glow, bone g
  Pet/SimpleCat/Game/cat_clips_<Clip>.lua baked clips (Idle, IdleB = Lick, IdleC = Jump, Walk = Fly, Pickup) in ROBLOX axes, metres
Colour slots (Config.RobuxShop.Cat.Colors[].Slots): Tone (head + body), Ears, EarIn (inner-ear triangle, a thin flush triangle), Tail, Legs, Paws, Brow.
Everything else (eyes, nose, mouth, whiskers, collar, wings, halo) is a fixed colour from its SCC_* material. Roblox ignores vertex colours, so the
grey / white / orange gradients become flat slot colours and the wing feathers become a few flat colour bands.
Run in Blender (scene Poling_Anim):  exec(open(r"<repo>/Assets/Blender/scripts/pet_simple_cat_export.py", encoding="utf-8").read())
"""
import bpy, bmesh, json, os, math
import numpy as np
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Pet", "SimpleCat", "Game")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
rig = bpy.data.objects["SC_Rig"]
col = bpy.data.collections["SimpleCat"]
meshes = [o for o in col.objects if o.type == "MESH"]
SKIRT = globals().get("CAT_SKIRT", (0.008,))
PAW_Z = 0.066                               # world z below which a leg face is paw colour (= the ramp's paw band)
GLOW = ("SCC_Shine", "SCC_Gem", "SCC_Halo")

# ---------------------------------------------------------------- reference pose (no action, identity pose)
act0 = rig.animation_data.action
slot0 = getattr(rig.animation_data, "action_slot", None)
nla_mute0 = [(t, t.mute) for t in rig.animation_data.nla_tracks]
for t in rig.animation_data.nla_tracks:
    t.mute = True
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
A = rig.matrix_world.inverted()
leg_z = [(A @ o.matrix_world @ v.co).z for o in meshes if o.name.startswith("SC_Leg") for v in o.data.vertices]
zmin = min(leg_z)
cx = rig.pose.bones["Root"].head.x                   # the cat is built at x = CX (21) in rig space: centre it, else bone rotations (about the origin) throw the parts metres away
T = Matrix.Translation((-cx, 0, -zmin))
M0 = T @ A
Mref = {pb.name: pb.matrix.copy() for pb in rig.pose.bones}

def srgb(x):
    return round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4)
def mat_colour(m):
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None
    c = [float(x) for x in b.inputs["Base Color"].default_value[:3]] if b else [1, 1, 1]
    return [srgb(x) for x in c]

pieces = {}      # (bone, slot, matkey) -> list of polygons (list of model-space Vectors)
fixed = {}       # matkey -> (sRGB colour, glow)

def dominant(vgmap, me, p):
    acc = {}
    for vi in p.vertices:
        for g in me.vertices[vi].groups:
            n = vgmap[g.group]
            acc[n] = acc.get(n, 0.0) + g.weight
    return max(acc, key=acc.get) if acc else "Spine"

for o in meshes:
    me = o.data
    MW = M0 @ o.matrix_world
    N3 = MW.to_3x3()
    vgmap = {g.index: g.name for g in o.vertex_groups}
    nm = o.name
    mname = me.materials[0].name if me.materials and me.materials[0] else "none"
    base_slot = None; key = None
    if nm.startswith("SC_Head") or nm.startswith("SC_Body"): base_slot = "Tone"
    elif nm.startswith("SC_Ear"): base_slot = "Ears"
    elif nm.startswith("SC_Tail"): base_slot = "Tail"
    elif nm.startswith("SC_Leg"): base_slot = "Legs"
    elif mname == "SCC_Brow": base_slot = "Brow"
    ca = me.color_attributes.get("Col") if mname == "SCC_Wing" else None
    if base_slot is None:                                           # fixed colour part
        key = mname
        if nm.startswith("SCX_Collar"):                             # the collar is a vertex-colour gold gradient: flat mid gold in game
            key = "SCC_Collar"; fixed[key] = ([0.816, 0.624, 0.263], False)
        else:
            fixed[key] = (mat_colour(me.materials[0]), mname in GLOW)
    info = []
    for p in me.polygons:
        bone = dominant(vgmap, me, p)
        vs = [MW @ me.vertices[vi].co for vi in p.vertices]
        slot, k = base_slot, key
        if base_slot == "Legs":
            cz = sum(v.z for v in vs) / len(vs) + zmin          # model z -> rig z (undo the floor shift)
            slot = "Paws" if cz < PAW_Z + 0.0 else "Legs"
        if ca is not None:                                          # wing feathers: flat colour bands (white -> cyan)
            c = [sum(ca.data[li].color[i] for li in p.loop_indices) / len(p.loop_indices) for i in range(3)]
            k = "Wing_%02x%02x%02x" % tuple(int(round(srgb(x) * 255)) for x in c)
            fixed[k] = ([srgb(x) for x in c], False)
            slot = "Fixed"
        elif base_slot is None:
            slot = "Fixed"
        info.append((bone, slot, k, vs, (N3 @ p.normal).normalized()))
        pieces.setdefault((bone, slot, k), []).append(vs)
    if nm.startswith("SC_Tail"):                                    # skirts: neighbour faces pushed just under the surface so bent joints do not open gaps
        v2p = {}
        for pi_, p in enumerate(me.polygons):
            for vi in p.vertices:
                v2p.setdefault(vi, []).append(pi_)
        by_bone = {}
        for pi_, inf in enumerate(info):
            by_bone.setdefault(inf[0], set()).add(pi_)
        for bone, own in by_bone.items():
            seen, frontier = set(own), own
            for off in SKIRT:
                ring = set()
                for pi_ in frontier:
                    for vi in me.polygons[pi_].vertices:
                        for q in v2p[vi]:
                            if q not in seen:
                                ring.add(q)
                for q in ring:
                    b2, sl2, k2, vs, nrm = info[q]
                    pieces.setdefault((bone, sl2, k2), []).append([v - nrm * off for v in vs])
                seen |= ring; frontier = ring
    if nm.startswith("SC_Ear"):                                     # inner-ear triangle = thin flush triangle in the EarIn colour slot (the Blender cat paints it)
        sx = 1 if "EarL" in nm else -1
        fr = [p for p in me.polygons if (N3 @ p.normal).y < -0.95]
        pts = [MW @ me.vertices[vi].co for p in fr for vi in p.vertices]
        xmin, xmax = min(v.x for v in pts), max(v.x for v in pts)
        zmn, zmx = min(v.z for v in pts), max(v.z for v in pts)
        yf = min(v.y for v in pts) - 0.006
        tipv = max(pts, key=lambda v: v.z)
        tipu = (tipv.x - xmin) / (xmax - xmin)
        cu = (0.5 + tipu) / 2
        W_, H_, B_ = 0.30, 0.86, -0.06
        Aa, Bb, Tt = (cu - W_, B_), (cu + W_, B_), (cu + (tipu - 0.5) * 0.35, B_ + H_)
        def at0(P, Q):                                              # point of edge P->Q at v = 0
            f = (0 - P[1]) / (Q[1] - P[1]); return (P[0] + f * (Q[0] - P[0]), 0.0)
        poly_uv = [at0(Aa, Tt), at0(Bb, Tt), Tt]
        poly = [Vector((xmin + u * (xmax - xmin), yf, zmn + v * (zmx - zmn))) for u, v in poly_uv]
        if ((poly[1] - poly[0]).cross(poly[2] - poly[0])).y > 0:
            poly.reverse()
        bone = "EarL" if sx == 1 else "EarR"
        pieces.setdefault((bone, "EarIn", None), []).append(poly)

# ---------------------------------------------------------------- build part meshes (origin at bbox centre), GLB export
tmp = bpy.data.collections.new("Cat_Export"); sc.collection.children.link(tmp)
meta, objs = {}, []
def short(bone, slot, mname):
    if mname:
        return mname.replace("SCC_", "") + "_" + bone
    return slot + "_" + bone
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
    me2 = bpy.data.meshes.new("Cat__" + name)
    me2.from_pydata([v - c for v in verts], [], faces)
    me2.update()
    for pl in me2.polygons:
        pl.use_smooth = False
    ob = bpy.data.objects.new("Cat__" + name, me2)
    ob.location = c
    tmp.objects.link(ob); objs.append(ob)
    d = {"c": [round(x, 4) for x in c], "s": [round(max(x, 0.0005), 4) for x in (hi - lo)], "g": bone, "slot": slot, "tris": sum(len(f) - 2 for f in faces)}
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
top = max(m["c"][2] + m["s"][2] / 2 for m in meta.values() if m["g"] in ("Head", "EarL", "EarR", "Spine"))
with open(os.path.join(OUT, "cat_parts.json"), "w") as f:
    json.dump({"parts": meta, "height": round(top, 4), "variants": {}}, f, indent=1)
for o in objs:
    me2 = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me2)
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
def enc12(v, lo, hi):
    q = int(round((min(max(v, lo), hi) - lo) / (hi - lo) * 4095))
    return B64[q >> 6] + B64[q & 63]
def enc_key(k):
    return "".join(enc12(k[i], -2.0, 2.0) for i in range(3)) + "".join(enc12(k[i], -1.0, 1.0) for i in range(3, 6))

def assign(act):                                        # slotted actions: bind the action to the rig's slot
    rig.animation_data.action = act
    try:
        if act.slots:
            rig.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
CLIPS = [("Idle", "SC_Idle", 72, True, 2, None), ("IdleB", "SC_Lick", 96, True, 2, None), ("IdleC", "SC_Jump", 40, True, 2, None),
         ("Walk", "SC_Fly", 24, True, 1, None), ("Pickup", "SC_Pickup", 56, False, 1, 32)]
sizes = {}
for cname, aname, n, loop, step, newlen in CLIPS:
    act = bpy.data.actions[aname]
    assign(act)
    length = newlen or n
    times = list(range(0, length + 1, step if not newlen else 1))
    rows = {g: [] for g in groups}
    for t in times:
        src = 1.0 + (t / length) * n
        sc.frame_set(int(math.floor(src)), subframe=src - math.floor(src))
        bpy.context.view_layer.update()
        for g in groups:
            D = T @ (rig.pose.bones[g].matrix @ Mref[g].inverted()) @ Tinv
            rows[g].append(to_rbx(D))
    L = [f"-- generated (pet_simple_cat_export.py): clip {cname} from {aname}. Per group, per key: 6 values x 12 bit (x,y,z in -2..2 m, qx,qy,qz in -1..1; qw = +sqrt(1-...)), 2 base64 chars each = 12 chars/key, Roblox axes. Times in frames (24 fps). Static identity groups are omitted.",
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
# restore the rig: NLA chain back on, no direct action
rig.animation_data.action = None
for t, m in nla_mute0:
    t.mute = m
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
sc.frame_set(1)
print("[EXPORT SimpleCat]", glb, len(meta), "parts", sum(m["tris"] for m in meta.values()), "tris | groups", groups, "| clips", sizes, "| height", round(top, 3), "| floor shift", round(zmin, 4))
