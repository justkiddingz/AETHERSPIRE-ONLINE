"""
Export the baby dragon (collection SimpleDragon + rig DR_Rig, teal) as the in-game pet "Dragon" (user 2026-12-10: "put it in the game, same price as the cat").
Same format as pet_simple_cat_export.py (PetFollowClient "bones" pets): rigid mesh parts moved by baked bone transforms.
  Pet/SimpleDragon/Game/Dragon.glb           one object per part, origin at its bbox centre, rest pose, named "Dragon__<Part>"
  Pet/SimpleDragon/Game/dragon_parts.json    per part: c / s (Blender metres, FLOOR at z = 0), slot, fixed colour / glow, bone g; + "variants": slot colours per colour (teal / red / green)
  Pet/SimpleDragon/Game/dragon_clips_<Clip>.lua  baked clips (Idle, IdleB = circle flight, Walk = fly forward, Pickup) in ROBLOX axes
Colour slots (Config.RobuxShop.Dragon.Colors[].Slots): Tone (head, body, ears, wing arms), Legs, Tail, Belly, Membrane, WingGlow*, Flame*, FlameCore* (* = Neon), EarIn.
Everything else (eyes, nose, brows, horns, spikes, claws, collar, crystal) is a fixed colour. Roblox ignores vertex colours, so the vertex-colour gradients become the AVERAGE colour of the part.
Run in Blender (scene Poling_Anim) AFTER pet_dragon_build / rig / anim:  exec(open(r"<repo>/Assets/Blender/scripts/pet_dragon_export.py", encoding="utf-8").read())
"""
import bpy, bmesh, json, os, math
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Pet", "SimpleDragon", "Game")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc
rig = bpy.data.objects["DR_Rig"]
col = bpy.data.collections["SimpleDragon"]
meshes = [o for o in col.objects if o.type == "MESH"]
SKIRT = globals().get("DR_SKIRT", (0.008,))
GLOW = ("DR_Shine", "DR_Crystal")                                   # fixed parts drawn Neon (the slot parts WingGlow / Flame / FlameCore are Neon too)
NEON_SLOTS = ("WingGlow", "Flame", "FlameCore")

# ---------------------------------------------------------------- reference pose (no action, identity pose)
nla_mute0 = [(t, t.mute) for t in rig.animation_data.nla_tracks]
for t in rig.animation_data.nla_tracks:
    t.mute = True
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
A = rig.matrix_world.inverted()
leg_z = [(A @ o.matrix_world @ v.co).z for o in meshes if o.name.startswith("DR_Leg") for v in o.data.vertices]
zmin = min(leg_z)
cx = rig.pose.bones["Root"].head.x
T = Matrix.Translation((-cx, 0, -zmin))
M0 = T @ A
Mref = {pb.name: pb.matrix.copy() for pb in rig.pose.bones}

def srgb(x):
    return round((1.055 * x ** (1 / 2.4) - 0.055) if x > 0.0031308 else 12.92 * x, 4)
def mat_base(m):
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None
    return [float(x) for x in b.inputs["Base Color"].default_value[:3]] if b else [1, 1, 1]
def part_colour(o):                                                 # flat colour of a part: average of its vertex colours (linear) else the material base colour -> sRGB
    me = o.data
    ca = me.color_attributes.get("Col")
    if ca is not None and len(ca.data):
        n = len(ca.data)
        c = [sum(ca.data[i].color[k] for i in range(n)) / n for k in range(3)]
    else:
        c = mat_base(me.materials[0] if me.materials else None)
    return [srgb(x) for x in c]

def slot_of(nm):
    if nm in ("DR_Body", "DR_Head") or nm.startswith(("DR_EarL", "DR_EarR")) or nm in ("DR_WingL", "DR_WingR"): return "Tone"
    if nm.startswith("DR_Leg"): return "Legs"
    if nm == "DR_Tail": return "Tail"
    if nm == "DR_Belly": return "Belly"
    if nm.startswith("DR_Membrane"): return "Membrane"
    if nm.startswith("DR_WingGlow"): return "WingGlow"
    if nm == "DR_TailFlame": return "Flame"
    if nm == "DR_TailFlameCore": return "FlameCore"
    if nm.startswith("DR_EarIn"): return "EarIn"
    return None

# ---------------------------------------------------------------- slot colours for every variant (average of the matching parts)
VARS = {"teal": "", "red": "_Red", "green": "_Green"}
variants = {}
for vk, suf in VARS.items():
    vc = bpy.data.collections["SimpleDragon" + suf]
    acc = {}
    for o in vc.objects:
        if o.type != "MESH": continue
        s = slot_of(o.name[:-len(suf)] if suf else o.name)
        if not s: continue
        if s in NEON_SLOTS:
            c = [srgb(x) for x in mat_base(o.data.materials[0])]
        else:
            c = part_colour(o)
        acc.setdefault(s, []).append(c)
    variants[vk] = {s: [round(sum(c[i] for c in cs) / len(cs), 4) for i in range(3)] for s, cs in acc.items()}

pieces = {}      # (bone, slot, matkey) -> list of polygons (model-space Vectors)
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
    base_slot = slot_of(nm)
    key = None
    if base_slot is None:
        key = mname
        fixed[key] = (part_colour(o), mname in GLOW)
    info = []
    for p in me.polygons:
        bone = dominant(vgmap, me, p)
        vs = [MW @ me.vertices[vi].co for vi in p.vertices]
        slot = base_slot if base_slot else "Fixed"
        info.append((bone, slot, key, vs, (N3 @ p.normal).normalized()))
        pieces.setdefault((bone, slot, key), []).append(vs)
    if nm == "DR_Tail":                                             # skirts: neighbour faces pushed just under the surface so bent joints do not open gaps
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

# ---------------------------------------------------------------- build part meshes (origin at bbox centre), GLB export
tmp = bpy.data.collections.new("Dragon_Export"); sc.collection.children.link(tmp)
meta, objs = {}, []
def short(bone, slot, mname):
    if mname:
        return mname.replace("DR_", "") + "_" + bone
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
    me2 = bpy.data.meshes.new("Dragon__" + name)
    me2.from_pydata([v - c for v in verts], [], faces)
    me2.update()
    for pl in me2.polygons:
        pl.use_smooth = False
    ob = bpy.data.objects.new("Dragon__" + name, me2)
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
glb = os.path.join(OUT, "Dragon.glb")
_gl = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, use_active_scene=True, export_animations=False, export_yup=True)
try:
    bpy.ops.export_scene.gltf(**_gl, export_vertex_color="NONE")
except TypeError:
    bpy.ops.export_scene.gltf(**_gl, export_colors=False)
top = max(m["c"][2] + m["s"][2] / 2 for m in meta.values() if m["g"] in ("Head", "EarL", "EarR", "Spine"))
with open(os.path.join(OUT, "dragon_parts.json"), "w") as f:
    json.dump({"parts": meta, "height": round(top, 4), "variants": variants}, f, indent=1)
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
# (game clip, action, frames, loop, key step, shortened length)
CLIPS = [("Idle", "DR_Idle", 48, True, 2, None), ("IdleB", "DR_IdleB", 96, True, 2, None),
         ("Walk", "DR_Walk", 24, True, 1, None), ("Pickup", "DR_Pickup", 48, False, 1, 32)]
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
    L = [f"-- generated (pet_dragon_export.py): clip {cname} from {aname}. Per group, per key: 6 values x 12 bit (x,y,z in -2..2 m, qx,qy,qz in -1..1; qw = +sqrt(1-...)), 2 base64 chars each = 12 chars/key, Roblox axes. Times in frames (24 fps). Static identity groups are omitted.",
         "return {", f"\tLength = {length}, Loop = {'true' if loop else 'false'}, Times = {{ {', '.join(str(t) for t in times)} }},", "\tGroups = {"]
    for g in groups:
        ks = rows[g]
        if all(max(abs(x) for x in k) < 1e-4 for k in ks):
            continue
        L.append(f"\t\t[\"{g}\"] = \"" + "".join(enc_key(k) for k in ks) + "\",")
    L += ["\t},", "}"]
    path = os.path.join(OUT, f"dragon_clips_{cname}.lua")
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
print("[EXPORT Dragon]", glb, len(meta), "parts", sum(m["tris"] for m in meta.values()), "tris | groups", groups, "| clips", sizes, "| height", round(top, 3), "| floor shift", round(zmin, 4), "| cx", round(cx, 3))
print(variants)
