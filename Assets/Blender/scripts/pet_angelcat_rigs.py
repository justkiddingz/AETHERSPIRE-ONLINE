"""
Angel Cat idle comparison (2026-12-10): makes TWO animated copies of the finished TripoSG cat (object Tripo2Body + the P2_ accessories) and stands them beside the untouched original.
  A  (x +1.3)  ONE skinned mesh: the cat keeps a single body mesh; vertex weights are computed per bone from distance to the bone (envelope falloff) -> armature modifier.
  B  (x +2.6)  SPLIT rigid parts: the body mesh is cut into parts by the same weights (head, body, ears, wings, tail x3, legs), every part watertight (holes filled)
               and bone-parented = the way the game animates monsters (per-part clips).
Both use the same armature (+ a Halo bone); the animation comes from pet_angelcat_idle_set.py (Poling pet standard: Idle + IdleB clips).
Run in Blender via MCP: exec(open(path).read()).  Original objects are only read (copied), never changed.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith(("IA_", "IB_")):
        bpy.data.objects.remove(o, do_unlink=True)
src = bpy.data.objects["Tripo2Body"]
acc = [o for o in bpy.data.objects if o.name.startswith("P2_") and o.name != "P2_BowSet"]
S = 1.10 / 1.846
me0 = src.data
V = [v.co.copy() for v in me0.vertices]


def is_wing(p):
    return (abs(p.x) > 0.58 and -0.42 < p.z < 0.45) or (abs(p.x) > 0.40 and p.y > -0.12 and -0.42 < p.z < 0.40)


# ------------------------------------------------------------------ landmarks measured from the mesh itself
head_v = [p for p in V if p.z > 0.05 and p.y < -0.2 and not is_wing(p)]
hc = sum(head_v, Vector()) / len(head_v)
ztop = max(p.z for p in V)
tail_v = sorted([p for p in V if p.y > 0.40 and p.z < -0.3], key=lambda p: p.y)
tq = [sum(tail_v[int(len(tail_v) * a):int(len(tail_v) * b)], Vector()) / max(1, len(tail_v[int(len(tail_v) * a):int(len(tail_v) * b)])) for a, b in ((0, .25), (.25, .5), (.5, .75), (.75, 1))]
wing_v = {s_: [p for p in V if is_wing(p) and (p.x > 0) == (s_ > 0)] for s_ in (-1, 1)}
paws = [p for p in V if p.z < -0.80 and p.y < 0.4]
fpaw = {s_: [p for p in paws if p.y < -0.2 and (p.x > hc.x) == (s_ > 0)] for s_ in (-1, 1)}
bpaw = {s_: [p for p in paws if p.y > 0.0 and (p.x > 0.0) == (s_ > 0)] for s_ in (-1, 1)}
mean = lambda L: sum(L, Vector()) / len(L)
print("head centre", [round(x, 2) for x in hc], "tail pts", [[round(x, 2) for x in q] for q in tq])

BONES = {}          # name -> (head, tail, parent, sigma)


def bonedef():
    B = {}
    B["Root"] = (Vector((0, 0.1, -0.936)), Vector((0, 0.1, -0.70)), None, 0.0)      # head on the floor: squash pivots at the feet
    B["Body"] = (Vector((0, 0.35, -0.42)), Vector((0, -0.40, -0.25)), "Root", 0.42)
    B["Head"] = (Vector((hc.x, hc.y + 0.03, -0.02)), Vector((hc.x, hc.y, hc.z + 0.22)), "Body", 0.34)
    for s_, n in ((-1, "L"), (1, "R")):
        B["Ear_" + n] = (Vector((s_ * 0.30, hc.y + 0.12, ztop - 0.32)), Vector((s_ * 0.40, hc.y + 0.12, ztop - 0.03)), "Head", 0.13)
        wv = wing_v[s_]
        root = Vector((s_ * 0.45, mean([p for p in wv if abs(p.x) < 0.65]).y, mean(wv).z))
        tip = Vector((s_ * 0.95, mean([p for p in wv if abs(p.x) > 0.8]).y, mean([p for p in wv if abs(p.x) > 0.8]).z))
        B["Wing_" + n] = (root, tip, "Body", 0.30)
        fp, bp = mean(fpaw[s_]), mean(bpaw[s_])
        B["Leg_F_" + n] = (Vector((fp.x, fp.y, -0.30)), Vector((fp.x, fp.y, -0.90)), "Body", 0.13)
        B["Leg_B_" + n] = (Vector((bp.x, bp.y + 0.04, -0.30)), Vector((bp.x, bp.y, -0.90)), "Body", 0.14)
    hs = bpy.data.objects.get("P2_HaloStar")
    hpos = hs.location.copy() if hs else Vector((hc.x, hc.y, ztop + 0.3))
    B["Halo"] = (Vector((hpos.x, hpos.y, hpos.z - 0.05)), Vector((hpos.x, hpos.y, hpos.z + 0.1)), "Head", 0.0)
    B["Tail1"] = (Vector((tq[0].x * 0.4, tq[0].y - 0.12, tq[0].z + 0.1)), tq[1], "Body", 0.15)
    B["Tail2"] = (tq[1], tq[2], "Tail1", 0.13)
    B["Tail3"] = (tq[2], tq[3] + (tq[3] - tq[2]) * 0.6, "Tail2", 0.14)
    return B


BONES = bonedef()
WBONES = [n for n in BONES if n not in ("Root", "Halo")]


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.dot(ab))))
    return (p - (a + ab * t)).length


def weights_for(p):
    w = {}
    for n in WBONES:
        a, b, par, sg = BONES[n]
        d = seg_dist(p, a, b)
        w[n] = math.exp(-(d / sg) ** 2 * (1.0 if n != "Body" else 0.6))
    if is_wing(p):                                          # wings belong to the wing bones even next to the body
        for n in w:
            if not n.startswith("Wing_"):
                w[n] *= 0.15
    tot = sum(w.values()) or 1.0
    top = sorted(w.items(), key=lambda kv: -kv[1])[:3]
    s2 = sum(v for _, v in top)
    return {k: v / s2 for k, v in top if v / s2 > 0.03}


W = [weights_for(p) for p in V]

# ------------------------------------------------------------------ build one animated copy
FRAMES = 72


def new_rig(tag, offx):
    root = bpy.data.objects.new(tag + "_Root", None); sc.collection.objects.link(root)
    root.scale = (S, S, S); root.location = (offx, 0, 0.936 * S)
    ad = bpy.data.armatures.new(tag + "_Rig"); arm = bpy.data.objects.new(tag + "_Rig", ad); sc.collection.objects.link(arm); arm.parent = root
    bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (h, t, par, sg) in BONES.items():
        eb = ad.edit_bones.new(n); eb.head, eb.tail = h, t
        if (eb.tail - eb.head).length < 0.05:
            eb.tail = eb.head + Vector((0, 0, 0.1))
    for n, (h, t, par, sg) in BONES.items():
        if par:
            ad.edit_bones[n].parent = ad.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    ad.display_type = "OCTAHEDRAL"; arm.show_in_front = False
    return root, arm


def accessory_bone(o):
    n = o.name
    if "Halo" in n:
        return "Halo"
    if any(k in n for k in ("FaceDecal", "Whisker")):
        return "Head"
    if any(k in n for k in ("Collar", "Gem", "Pendant")):
        return "Body"
    if "TailStar" in n:
        return "Tail1"
    if "ToeGap" in n:
        c = sum((Vector(b) for b in o.bound_box), Vector()) / 8
        return ("Leg_F_" if c.y < 0 else "Leg_B_") + ("L" if c.x < 0 else "R")
    return "Root"


def bone_parent(ob, arm, bone):
    ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = bone
    ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    P = ob.matrix_world @ ob.matrix_basis.inverted()                  # parent's own matrix (object may carry its own location)
    ob.matrix_parent_inverse = P.inverted() @ arm.matrix_world


def copy_accessories(tag, arm):
    for o in acc:
        c = o.copy()
        if o.data:
            c.data = o.data.copy()
        c.name = tag + "_" + o.name[3:]
        sc.collection.objects.link(c)
        c.parent = None; c.matrix_world = Matrix.Identity(4)
        c.matrix_basis = o.matrix_basis.copy()
        bone_parent(c, arm, accessory_bone(o))


# ------------------------------------------------------------------ A: ONE skinned mesh
rootA, armA = new_rig("IA", 1.30)
mA = src.data.copy(); obA = bpy.data.objects.new("IA_Body", mA); sc.collection.objects.link(obA)
obA.parent = armA
for n in WBONES + ["Root"]:
    obA.vertex_groups.new(name=n)
for i, wd in enumerate(W):
    for n, w in wd.items():
        obA.vertex_groups[n].add([i], w, "REPLACE")
md = obA.modifiers.new("Armature", "ARMATURE"); md.object = armA
copy_accessories("IA", armA)

# ------------------------------------------------------------------ B: split rigid parts (watertight), each bone-parented
rootB, armB = new_rig("IB", 2.60)
bm_all = bmesh.new(); bm_all.from_mesh(me0); bm_all.faces.ensure_lookup_table()
face_bone = []
for f in bm_all.faces:
    acc_w = {}
    for v in f.verts:
        for n, w in W[v.index].items():
            acc_w[n] = acc_w.get(n, 0.0) + w
    bn = max(acc_w.items(), key=lambda kv: kv[1])[0]
    cen = sum((v.co for v in f.verts), Vector()) / len(f.verts)
    if bn in ("Body", "Head") and cen.z > -0.07 and cen.y < -0.2 and not is_wing(cen):
        bn = "Head"                      # one clean horizontal cut at the neck: the cut line never crosses the face
    face_bone.append(bn)
parts = {}
for n in WBONES:
    bm = bm_all.copy(); bm.faces.ensure_lookup_table()
    kill = [bm.faces[i] for i, b in enumerate(face_bone) if b != n]
    if len(kill) == len(face_bone):
        bm.free(); continue
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    try:
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=48)
    except Exception as ex:
        print("fill failed", n, ex)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("IB_" + n); bm.to_mesh(me); bm.free()
    for mat in me0.materials:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("IB_" + n, me); sc.collection.objects.link(ob)
    bone_parent(ob, armB, n)
    parts[n] = len(me.polygons)
bm_all.free()
print("B parts (faces):", parts)
copy_accessories("IB", armB)

# ------------------------------------------------------------------ viewport: look at all three
from mathutils import Euler
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces[0]; sp.shading.type = "MATERIAL"
        r3 = sp.region_3d; r3.view_perspective = "PERSP"; r3.view_location = (1.3, 0.1, 0.55); r3.view_distance = 6.0
        r3.view_rotation = Euler((math.radians(80), 0, math.radians(-20)), "XYZ").to_quaternion()
print("idle copies ready: A skinned at x=1.3, B split at x=2.6 (frames 1-72)")
