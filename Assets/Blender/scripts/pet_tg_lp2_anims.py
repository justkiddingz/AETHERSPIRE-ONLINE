"""
Animations for the rigged cat TG_Rig (user 2026-12-10: "idle ขยับปีกให้มากกว่านี้ + ทำท่าวิ่ง").
Replaces action TG_Idle (wings flap much more: +-16 deg slow beat + faster flutter) and creates TG_Run (bounding gallop, 16-frame loop, in place).
Both actions have a fake user and Cycles modifiers. Assign one in the Action editor (or: rig.animation_data.action = bpy.data.actions["TG_Run"]).
Scene frame range is set to the idle (1-72); run is 1-16 (action.frame_start/end set).
Axis notes (armature space, cat faces -y, +x = cat's left): rotation about +X by +theta swings a down-pointing bone BACKWARD (+y) and an up-pointing bone FORWARD;
about +Y by +theta drops the tip of a +x pointing bone (left wing) - the right wing uses the opposite sign.
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/pet_tg_lp2_anims.py", encoding="utf-8").read())
"""
import bpy, math
from mathutils import Vector, Quaternion

sc = bpy.context.scene
rig = bpy.data.objects["TG_Rig"]
pb = rig.pose.bones
bpy.context.view_layer.objects.active = rig
if bpy.context.object.mode != "POSE":
    bpy.ops.object.mode_set(mode="POSE")
for b in pb:
    b.rotation_mode = "QUATERNION"
rest = {b.name: b.bone.matrix_local.to_3x3() for b in pb}
IDQ = Quaternion((1, 0, 0, 0))
WING_SCALE = globals().get("WING_SCALE", 1.35)    # uniform scale of the wing bones about the wing root (parts follow, bone-parented)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

def rot(bn, axis, deg):
    R = Quaternion(Vector(axis), math.radians(deg)).to_matrix()
    return (rest[bn].inverted() @ R @ rest[bn]).to_quaternion()

def loc(bn, v):
    return rest[bn].inverted() @ Vector(v)

def bump(t, c, w):
    d = (t - c + 0.5) % 1.0 - 0.5
    return math.exp(-(d / w) ** 2)

class Pose:
    def __init__(self):
        self.q = {}; self.l = {}; self.s = {}
    def r(self, bn, axis, deg):
        q = rot(bn, axis, deg)
        self.q[bn] = q if bn not in self.q else self.q[bn] @ q
    def scale(self, bn, k):
        self.s[bn] = Vector((k, k, k))
    def move(self, bn, v):
        self.l[bn] = loc(bn, v)

def all_fcurves(a):
    if hasattr(a, "fcurves"):
        return list(a.fcurves)
    return [fc for ly in a.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]

def bake(name, pose_fn, frames, loop_frames):
    if name in bpy.data.actions:
        old = bpy.data.actions[name]
        if rig.animation_data and rig.animation_data.action == old:
            rig.animation_data.action = None
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    for b in pb:
        b.rotation_quaternion = IDQ; b.location = (0, 0, 0); b.scale = (1, 1, 1)
    for f in frames:
        t = ((f - frames[0]) % loop_frames) / loop_frames
        P = pose_fn(t)
        for b in pb:
            b.rotation_quaternion = P.q.get(b.name, IDQ)
            b.location = P.l.get(b.name, Vector((0, 0, 0)))
            b.scale = P.s.get(b.name, Vector((1, 1, 1)))
            b.keyframe_insert("rotation_quaternion", frame=f)
            if b.name in P.s:
                b.keyframe_insert("scale", frame=f)
            if b.name in P.l or b.name == "Root":
                b.keyframe_insert("location", frame=f)
    for fc in all_fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.modifiers.new("CYCLES")
    act.use_frame_range = True
    act.frame_start, act.frame_end = frames[0], frames[0] + loop_frames
    return act

# ------------------------------------------------------------------ IDLE (72 frames)
def idle(t):
    ph = 2 * math.pi * t
    P = Pose()
    P.r("Chest", X, 1.0 * math.sin(ph)); P.r("Spine", X, 0.5 * math.sin(ph - 0.3))              # breathing
    P.r("Neck", X, -1.0 * math.sin(ph - 0.7)); P.r("Neck", Z, 3.0 * math.sin(ph - 0.3))
    P.r("Head", X, 2.0 * math.sin(ph - 1.0) - 1.0); P.r("Head", Z, 6.0 * math.sin(ph)); P.r("Head", Y, 2.0 * math.sin(ph + 1.0))
    P.r("Ear.L", Y, -7.0 * bump(t, 0.40, 0.025) + 1.0 * math.sin(ph)); P.r("Ear.R", Y, 7.0 * bump(t, 0.72, 0.025) - 1.0 * math.sin(ph))
    for i, (amp, lag) in enumerate(((5, 0.0), (8, 0.7), (11, 1.4), (14, 2.1)), start=1):
        P.r(f"Tail{i}", Z, amp * math.sin(ph - lag)); P.r(f"Tail{i}", X, 2.5 * math.sin(2 * ph - lag * 0.7))
    # wings: big slow beat (up and down) + folding twist + quick flutter on top
    beat = math.sin(ph - 0.4)
    flut = math.sin(3 * ph)
    P.r("Wing.L", Y, -16.0 * beat - 5.0 * flut - 6.0)
    P.r("Wing.R", Y, 16.0 * beat + 5.0 * flut + 6.0)
    P.r("Wing.L", X, 8.0 * math.sin(ph - 1.2)); P.r("Wing.R", X, 8.0 * math.sin(ph - 1.2))   # sweep forward / back
    P.r("Wing.L", Z, 5.0 * math.sin(ph - 0.9)); P.r("Wing.R", Z, -5.0 * math.sin(ph - 0.9))
    P.scale("Wing.L", WING_SCALE); P.scale("Wing.R", WING_SCALE)
    return P

# ------------------------------------------------------------------ RUN (16 frames, bounding gallop, in place)
def run(t):
    ph = 2 * math.pi * t
    P = Pose()
    s = math.sin(ph)
    # legs: front pair together, hind pair together and a bit behind in phase (a bound)
    for side in (".L", ".R"):
        fu = -38.0 * math.cos(ph)                                # swing: -38 (forward) .. +38 (back)
        fl = 60.0 * max(0.0, -s) ** 0.8                          # elbow folds while the leg comes forward
        P.r("FrontUpper" + side, X, fu); P.r("FrontLower" + side, X, fl)
        P.r("FrontPaw" + side, X, -0.55 * (fu + fl) + 8.0 * max(0.0, -s))
        ph2 = ph - 2 * math.pi * 0.42
        s2 = math.sin(ph2)
        hu = -40.0 * math.cos(ph2); hl = 58.0 * max(0.0, -s2) ** 0.8
        P.r("Thigh" + side, X, hu); P.r("Shin" + side, X, hl)
        P.r("HindPaw" + side, X, -0.6 * (hu + hl) + 10.0 * max(0.0, -s2))
    # body: arches when the legs gather, stretches when they reach out; bobs up in the gather
    lift = 0.032 * (0.5 - 0.5 * s)
    P.move("Root", (0, 0, lift))
    P.r("Spine", X, -7.0 * (-s)); P.r("Chest", X, -4.0 * (-s)); P.r("Pelvis", X, 5.0 * (-s))
    P.r("Neck", X, 4.0 * s); P.r("Head", X, -5.0 * (-s) - 2.0)                                # head stays level-ish, nose a little up
    P.r("Head", Z, 3.0 * math.sin(ph * 0.5 if False else ph + 0.5))
    # ears back, tail streaming back with a wave
    P.r("Ear.L", X, -14.0); P.r("Ear.R", X, -14.0)
    P.r("Ear.L", Y, -3.0 * s); P.r("Ear.R", Y, 3.0 * s)
    for i, (base, amp, lag) in enumerate(((-38, 6, 0.0), (-22, 9, 0.8), (-14, 12, 1.6), (-8, 14, 2.4)), start=1):
        P.r(f"Tail{i}", X, base + 6.0 * math.sin(ph - lag)); P.r(f"Tail{i}", Z, amp * math.sin(ph - lag + 1.2))
    # wings: swept back (-X), fast beat once per stride
    wb = math.sin(ph - 0.5)
    P.r("Wing.L", Y, -22.0 * wb - 8.0); P.r("Wing.R", Y, 22.0 * wb + 8.0)
    P.r("Wing.L", X, -34.0); P.r("Wing.R", X, -34.0)   # -X leans an up-pointing bone BACK
    P.r("Wing.L", Z, 8.0 * wb); P.r("Wing.R", Z, -8.0 * wb)
    P.scale("Wing.L", WING_SCALE); P.scale("Wing.R", WING_SCALE)
    return P

a_idle = bake("TG_Idle", idle, list(range(1, 74, 4)), 72)
a_run = bake("TG_Run", run, list(range(1, 18)), 16)
rig.animation_data.action = a_idle
bpy.ops.object.mode_set(mode="OBJECT")
sc.frame_start, sc.frame_end = 1, 72
sc.frame_set(1)
print("actions:", [(a.name, round(a.frame_range[0]), round(a.frame_range[1])) for a in (a_idle, a_run)])
