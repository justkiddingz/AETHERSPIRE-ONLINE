"""
Rig + idle for the symmetric low-poly cat TG_LP2 (user 2026-12-10: "ใส่กระดูก ... ข้อต่อตามสัดส่วนแมวจริง ยกเว้นหางตามความโค้งไม่ต้องเยอะ", then "ทำท่า idle").
Bone coordinates are TG_LP2-local metres: x = left/right (+x = the cat's LEFT, bones ".L"), y = front(-)/back(+), z = Zr (height above the floor) - 0.505.
Joint layout follows a real cat: pelvis -> spine -> chest -> neck -> head, ears, shoulder/elbow/wrist/paw in front, hip/knee/hock/paw behind (hind leg is the Z-shape),
tail = 4 bones following the curve (not many). Wings get one bone each (parts parented to them). Face/halo/collar parts are parented to Head / Neck.
Body weights: head/neck/ear by height rule, legs/spine by Gaussian falloff around each bone segment, tail island weighted to the tail bones only; max 4 per vertex, symmetric.
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/pet_tg_lp2_rig.py", encoding="utf-8").read())
Re-running deletes and rebuilds TG_Rig + the vertex groups + action "TG_Idle".
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Quaternion, Matrix

sc = bpy.context.scene
body = bpy.data.objects["TG_LP2"]
ZF = -0.505
P = lambda x, y, zr: Vector((x, y, zr + ZF))

# ------------------------------------------------------------------ clean previous build
for o in [o for o in bpy.data.objects if o.name.startswith("TGP_") and o.parent and o.parent.name == "TG_Rig"]:
    W0 = o.matrix_world.copy(); basis = o.matrix_basis.copy()
    o.parent = body; o.parent_type = "OBJECT"; o.parent_bone = ""
    o.matrix_parent_inverse = Matrix.Identity(4); bpy.context.view_layer.update()
    o.matrix_parent_inverse = (o.matrix_world @ basis.inverted()).inverted() @ W0 @ basis.inverted()
for o in [o for o in bpy.data.objects if o.name == "TG_Rig"]:
    bpy.data.objects.remove(o, do_unlink=True)
for a in [a for a in bpy.data.armatures if a.name == "TG_Rig"]:
    bpy.data.armatures.remove(a)
body.vertex_groups.clear()
for m in [m for m in body.modifiers if m.type == "ARMATURE"]:
    body.modifiers.remove(m)

# ------------------------------------------------------------------ bone table: name -> (head, tail, parent, connect, deform)
B = {}
def bone(name, head, tail, parent=None, connect=False, deform=True):
    B[name] = (head, tail, parent, connect, deform)

bone("Root", P(0, 0.04, 0.0), P(0, 0.04, 0.10), None, False, False)
bone("Pelvis", P(0, 0.30, 0.38), P(0, 0.18, 0.40), "Root")
bone("Spine", P(0, 0.18, 0.40), P(0, 0.02, 0.42), "Pelvis", True)
bone("Chest", P(0, 0.02, 0.42), P(0, -0.14, 0.44), "Spine", True)
bone("Neck", P(0, -0.14, 0.44), P(0, -0.17, 0.60), "Chest", True)
bone("Head", P(0, -0.17, 0.60), P(0, -0.22, 0.90), "Neck", True)
for s, sx in ((".L", 1), (".R", -1)):
    bone("Ear" + s, P(sx * 0.13, -0.20, 0.88), P(sx * 0.235, -0.227, 0.995), "Head")
    # front leg: shoulder -> elbow -> wrist -> paw
    bone("FrontUpper" + s, P(sx * 0.11, -0.17, 0.40), P(sx * 0.11, -0.17, 0.22), "Chest")
    bone("FrontLower" + s, P(sx * 0.11, -0.17, 0.22), P(sx * 0.11, -0.175, 0.09), "FrontUpper" + s, True)
    bone("FrontPaw" + s, P(sx * 0.11, -0.175, 0.09), P(sx * 0.10, -0.225, 0.015), "FrontLower" + s, True)
    # hind leg: hip -> knee -> hock -> paw (Z-shape)
    bone("Thigh" + s, P(sx * 0.14, 0.27, 0.40), P(sx * 0.14, 0.24, 0.26), "Pelvis")
    bone("Shin" + s, P(sx * 0.14, 0.24, 0.26), P(sx * 0.14, 0.30, 0.12), "Thigh" + s, True)
    bone("HindPaw" + s, P(sx * 0.14, 0.30, 0.12), P(sx * 0.14, 0.26, 0.015), "Shin" + s, True)
    bone("Wing" + s, P(sx * 0.095, 0.115, 0.555), P(sx * 0.30, 0.24, 0.72), "Chest", False, False)
bone("Tail1", P(0, 0.30, 0.40), P(0, 0.40, 0.50), "Pelvis")
bone("Tail2", P(0, 0.40, 0.50), P(0, 0.45, 0.66), "Tail1", True)
bone("Tail3", P(0, 0.45, 0.66), P(0, 0.38, 0.95), "Tail2", True)
bone("Tail4", P(0, 0.38, 0.95), P(0, 0.31, 1.00), "Tail3", True)

arm_data = bpy.data.armatures.new("TG_Rig")
rig = bpy.data.objects.new("TG_Rig", arm_data)
col = bpy.data.collections.get("COL_TG_Parts")
(col or sc.collection).objects.link(rig)
rig.location = body.location
rig.show_in_front = True
arm_data.display_type = "OCTAHEDRAL"
bpy.context.view_layer.objects.active = rig
for o in bpy.context.view_layer.objects:
    o.select_set(False)
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
order = list(B.keys())
for n in order:
    h, t, par, con, dfm = B[n]
    b = eb.new(n)
    b.head, b.tail, b.roll = h, t, 0.0
    b.use_deform = dfm
for n in order:
    h, t, par, con, dfm = B[n]
    if par:
        eb[n].parent = eb[par]
        eb[n].use_connect = con
bpy.ops.object.mode_set(mode="OBJECT")

# ------------------------------------------------------------------ vertex weights
me = body.data
N = len(me.vertices)
co = np.empty(N * 3); me.vertices.foreach_get("co", co); co = co.reshape(N, 3)
Zr = co[:, 2] - ZF
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
island = -np.ones(N, int); k = 0
for v0 in bm.verts:
    if island[v0.index] >= 0:
        continue
    st = [v0]; island[v0.index] = k
    while st:
        v = st.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if island[w.index] < 0:
                island[w.index] = k; st.append(w)
    k += 1
sizes = np.bincount(island)
tail_isl = int(island[np.argmax(Zr)])
print("islands", k, "sizes", sizes[:6], "| tail island verts", int(sizes[tail_isl]))
bm.free()

def seg_dist(pts, a, b):
    ab = b - a
    t = np.clip(((pts - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(pts - (a + t[:, None] * ab), axis=1)

R_ = {"Pelvis": 0.20, "Spine": 0.19, "Chest": 0.21, "Neck": 0.12,
      "FrontUpper": 0.085, "FrontLower": 0.065, "FrontPaw": 0.065, "Thigh": 0.095, "Shin": 0.075, "HindPaw": 0.065,
      "Tail1": 0.10, "Tail2": 0.10, "Tail3": 0.10, "Tail4": 0.10, "Head": 0.28, "Ear": 0.10}
names = [n for n in order if B[n][4]]
Wd = np.zeros((N, len(names)))
for j, n in enumerate(names):
    base = n.split(".")[0]
    d = seg_dist(co, np.array(B[n][0]), np.array(B[n][1]))
    Wd[:, j] = np.exp(-(d / R_[base]) ** 2)
    if n.endswith(".L"): Wd[co[:, 0] < -0.03, j] = 0       # no cross-side leakage
    if n.endswith(".R"): Wd[co[:, 0] > 0.03, j] = 0
idx = {n: i for i, n in enumerate(names)}
is_tail = island == tail_isl
Wf = np.zeros_like(Wd)
smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
for i in range(N):
    x, y, z = co[i]; zr = Zr[i]
    row = np.zeros(len(names))
    if is_tail[i]:
        for n in ("Tail1", "Tail2", "Tail3", "Tail4"):
            row[idx[n]] = Wd[i, idx[n]]
    elif y < 0.10 and (zr > 0.50 or (y < -0.26 and zr > 0.48)):   # HEAD = ONE RIGID BLOCK (user 2026-12-10): 100% Head incl. muzzle; narrow neck blend only at the throat
        muzzle = (y < -0.26 and zr > 0.48)
        s = 1.0 if (muzzle or zr >= 0.56) else smooth(0.50, 0.56, zr)
        row[idx["Head"]] = s
        row[idx["Neck"]] = (1 - s) * 0.8
        row[idx["Chest"]] = (1 - s) * 0.2
        if zr > 0.88 and abs(x) > 0.12:                  # only the ear tips follow the ear bone
            e = smooth(0.88, 0.97, zr) * smooth(0.12, 0.17, abs(x))
            en = "Ear.L" if x > 0 else "Ear.R"
            row[idx[en]] = e
            row[idx["Head"]] *= (1 - e)
    else:
        row = Wd[i].copy()
        row[idx["Head"]] = 0; row[idx["Ear.L"]] = 0; row[idx["Ear.R"]] = 0
        for n in ("Tail1", "Tail2", "Tail3", "Tail4"):
            row[idx[n]] = 0
        if zr > 0.46 and y < 0.05:                       # collar zone: neck + chest
            row[idx["Neck"]] += 0.6 * smooth(0.46, 0.58, zr)
    # keep top 4, normalise
    if row.sum() < 1e-6:
        row[idx["Spine"]] = 1.0
    top = np.argsort(-row)[:4]
    r2 = np.zeros_like(row); r2[top] = row[top]
    Wf[i] = r2 / r2.sum()
for n in names:
    body.vertex_groups.new(name=n)
for i in range(N):
    for j in np.flatnonzero(Wf[i] > 0.005):
        body.vertex_groups[names[j]].add([i], float(Wf[i, j]), "REPLACE")
md = body.modifiers.new("Armature", "ARMATURE"); md.object = rig
body.parent = rig
body.parent_type = "OBJECT"
body.matrix_parent_inverse = rig.matrix_world.inverted()
bpy.context.view_layer.update()

# ------------------------------------------------------------------ parent accessories to bones (keep world transform)
def to_bone(ob, bname):
    W0 = ob.matrix_world.copy()
    basis = ob.matrix_basis.copy()
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bname
    ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    Pm = ob.matrix_world @ basis.inverted()
    ob.matrix_parent_inverse = Pm.inverted() @ W0 @ basis.inverted()
    bpy.context.view_layer.update()

hist = {}
for o in [o for o in bpy.data.objects if o.name.startswith("TGP_") and o.parent == body]:
    nm = o.name.split("_")[1]
    tail = o.name.split("_")[-1]
    if nm in ("Collar", "Gem", "GemBezel"):
        b = "Neck"
    elif nm in ("Halo", "Sclera", "Iris", "Pupil", "Shine", "Shine2", "Lid", "Mouth", "MouthLine", "Nose"):
        b = "Head"
    elif nm.startswith("Wing"):
        sgn = None
        if nm in ("WingR", "WingL"):
            sgn = 1 if nm == "WingR" else -1
        else:
            sgn = 1 if tail == "R" else -1
        b = "Wing.L" if sgn > 0 else "Wing.R"                # script label R = +x = the cat's left
    else:
        b = "Chest"
    to_bone(o, b)
    hist[b] = hist.get(b, 0) + 1
print("parts parented:", hist)

# ------------------------------------------------------------------ idle animation (loop, 72 frames @ 24 fps)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
pb = rig.pose.bones
for b in pb:
    b.rotation_mode = "QUATERNION"
rest = {b.name: b.bone.matrix_local.to_3x3() for b in pb}

def rot(bname, axis, deg):
    R = Quaternion(Vector(axis), math.radians(deg)).to_matrix()
    return (rest[bname].inverted() @ R @ rest[bname]).to_quaternion()

def bump(t, c, w):
    d = (t - c + 0.5) % 1.0 - 0.5
    return math.exp(-(d / w) ** 2)

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def pose_at(t):
    ph = 2 * math.pi * t
    out = {}
    def add(bn, q):
        out[bn] = q if bn not in out else out[bn] @ q
    add("Chest", rot("Chest", X, 1.0 * math.sin(ph)))                        # breathing
    add("Spine", rot("Spine", X, 0.5 * math.sin(ph - 0.3)))
    add("Neck", rot("Neck", X, -1.0 * math.sin(ph - 0.7)))
    add("Neck", rot("Neck", Z, 3.0 * math.sin(ph - 0.3)))
    add("Head", rot("Head", X, 2.0 * math.sin(ph - 1.0) - 1.0))              # slight nod
    add("Head", rot("Head", Z, 6.0 * math.sin(ph)))                          # slow look left / right
    add("Head", rot("Head", Y, 2.0 * math.sin(ph + 1.0)))                    # head tilt
    add("Ear.L", rot("Ear.L", Y, -7.0 * bump(t, 0.40, 0.025) + 1.0 * math.sin(ph)))      # ear flicks
    add("Ear.R", rot("Ear.R", Y, 7.0 * bump(t, 0.72, 0.025) - 1.0 * math.sin(ph)))
    for i, (amp, lag) in enumerate(((5, 0.0), (8, 0.7), (11, 1.4), (14, 2.1)), start=1):   # tail wave
        add(f"Tail{i}", rot(f"Tail{i}", Z, amp * math.sin(ph - lag)))
        add(f"Tail{i}", rot(f"Tail{i}", X, 2.5 * math.sin(2 * ph - lag * 0.7)))
    add("Wing.L", rot("Wing.L", Y, -4.0 * math.sin(2 * ph - 0.6)))            # soft wing flutter
    add("Wing.R", rot("Wing.R", Y, 4.0 * math.sin(2 * ph - 0.6)))
    return out

if "TG_Idle" in bpy.data.actions:
    bpy.data.actions.remove(bpy.data.actions["TG_Idle"])
act = bpy.data.actions.new("TG_Idle")
rig.animation_data_create(); rig.animation_data.action = act
for b in pb:
    b.rotation_quaternion = Quaternion((1, 0, 0, 0))
F0, F1, STEP = 1, 73, 4                                   # frame 73 == frame 1 (seamless loop; scene range is 1-72)
for f in range(F0, F1 + 1, STEP):
    t = ((f - F0) % 72) / 72.0
    pz = pose_at(t)
    for b in pb:
        b.rotation_quaternion = pz.get(b.name, Quaternion((1, 0, 0, 0)))
        b.keyframe_insert("rotation_quaternion", frame=f)
def all_fcurves(a):                                       # Blender 5 layered actions
    if hasattr(a, "fcurves"):
        return list(a.fcurves)
    return [fc for ly in a.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
for fc in all_fcurves(act):
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    fc.modifiers.new("CYCLES")
bpy.ops.object.mode_set(mode="OBJECT")
sc.frame_start, sc.frame_end = 1, 72
sc.frame_set(1)
print("rig done: bones", len(rig.data.bones), "| deform groups", len(body.vertex_groups), "| idle keys", F0, "..", F1)
