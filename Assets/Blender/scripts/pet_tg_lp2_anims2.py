"""
More animations for the rigged cat TG_Rig (user 2026-12-10): "idle ครบอีก 1 ท่า = กระโดดแล้วกระพือปีกไวๆ, อีก 1 ท่า = เลียอุ้งเท้าขวา, และท่าวิ่งเปลี่ยนเป็นกระพือปีกบิน".
Creates  TG_Pickup (56 f: notices, bends down grabbing with the mouth, hops up happy flapping),
         TG_Jump (40 f: crouch -> launch -> hang in the air flapping the wings fast -> land -> settle),
         TG_Lick (96 f: lifts the RIGHT front paw (cat's right = -x, bones .R), bows the head, 3 licks, lowers it),
         TG_Fly  (24 f loop: hovering flight, wings beating 3x, legs tucked, body bobbing) and DELETES the old TG_Run (replaced by TG_Fly).
TG_Idle is not touched. Same bone/axis conventions as pet_tg_lp2_anims.py (rotation about +X by +theta swings a down-pointing bone backward; forward = -X; the cat's right = -Z yaw).
All colour variants (TG_Rig_White / TG_Rig_Orange) use the same actions: assign by name.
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
WING_SCALE = globals().get("WING_SCALE", 1.35)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

def rot(bn, axis, deg):
    R = Quaternion(Vector(axis), math.radians(deg)).to_matrix()
    return (rest[bn].inverted() @ R @ rest[bn]).to_quaternion()

def loc(bn, v):
    return rest[bn].inverted() @ Vector(v)

def bump(t, c, w):
    d = (t - c + 0.5) % 1.0 - 0.5
    return math.exp(-(d / w) ** 2)

def sstep(a, b, t):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)

def pulse(t, a0, a1, b0, b1):
    """0 -> 1 between a0..a1, stays 1, 1 -> 0 between b0..b1"""
    return sstep(a0, a1, t) * (1 - sstep(b0, b1, t))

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
        for r in bpy.data.objects:
            if r.type == "ARMATURE" and r.animation_data and r.animation_data.action == old:
                r.animation_data.action = None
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

def wings(P, up, amp, ph, sweep=8.0, twist=6.0):
    """both wings: raised by `up` deg on average, beating +-amp around it (left tip up = -Y, right = +Y)"""
    s = math.sin(ph)
    P.r("Wing.L", Y, -(up + amp * s)); P.r("Wing.R", Y, up + amp * s)
    P.r("Wing.L", X, sweep * math.cos(ph)); P.r("Wing.R", X, sweep * math.cos(ph))
    P.r("Wing.L", Z, twist * math.cos(ph)); P.r("Wing.R", Z, -twist * math.cos(ph))
    P.scale("Wing.L", WING_SCALE); P.scale("Wing.R", WING_SCALE)

# ------------------------------------------------------------------ JUMP (40 frames)
def jump(t):
    P = Pose()
    crouch = pulse(t, 0.00, 0.20, 0.22, 0.30) + pulse(t, 0.80, 0.88, 0.90, 1.0)      # squat before the jump and after landing
    air = pulse(t, 0.26, 0.40, 0.76, 0.84)                                           # 1 while off the ground
    h = max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - 0.28) / (0.80 - 0.28))))) ** 0.9   # height arc 0..1
    P.move("Root", (0, 0, 0.36 * h - 0.065 * min(1.0, crouch)))
    c = min(1.0, crouch)
    # body: squat (spine hunches, legs fold), stretch in the air, nose up on take-off
    P.r("Spine", X, 8.0 * c - 5.0 * air); P.r("Chest", X, 6.0 * c - 8.0 * air); P.r("Pelvis", X, -6.0 * c + 4.0 * air)
    P.r("Neck", X, -4.0 * c + 6.0 * air); P.r("Head", X, -3.0 * c + 4.0 * air)
    for side in (".L", ".R"):
        # front legs: fold under the chest while crouching, reach forward-up then tuck in the air
        P.r("FrontUpper" + side, X, -30.0 * c - 38.0 * air); P.r("FrontLower" + side, X, 55.0 * c + 62.0 * air)
        P.r("FrontPaw" + side, X, -20.0 * c - 18.0 * air)
        # hind legs: deep fold when crouching, pushed back straight in the air
        P.r("Thigh" + side, X, -38.0 * c + 30.0 * air); P.r("Shin" + side, X, 68.0 * c - 8.0 * air)
        P.r("HindPaw" + side, X, -30.0 * c - 20.0 * air)
    P.r("Ear.L", X, -16.0 * air + 4.0 * c); P.r("Ear.R", X, -16.0 * air + 4.0 * c)
    for i, (up, lag) in enumerate(((10, 0.0), (14, 0.5), (16, 1.0), (14, 1.5)), start=1):
        P.r(f"Tail{i}", X, -up * air + 4.0 * c); P.r(f"Tail{i}", Z, 8.0 * air * math.sin(2 * math.pi * 3 * t - lag))
    # wings: folded-ish while crouching, FAST flap (6 beats) while airborne
    ph = 2 * math.pi * 6.0 * (t - 0.26)
    wings(P, 22.0 * air + 4.0, 42.0 * air + 4.0 * (1 - air), ph if air > 0.02 else 0.0, sweep=12.0 * air + 2.0, twist=9.0 * air)
    return P

# ------------------------------------------------------------------ LICK RIGHT PAW (96 frames)
def lick(t):
    ph = 2 * math.pi * t
    P = Pose()
    raise_ = pulse(t, 0.04, 0.22, 0.86, 0.98)                  # right front leg up
    licking = pulse(t, 0.22, 0.30, 0.78, 0.86)                 # head bobbing
    lk = math.sin(2 * math.pi * 3.5 * (t - 0.22)) * licking     # 3 licks
    # support: weight shifts onto the left side a little, spine bends toward the paw
    P.move("Root", (0.012 * raise_, 0, -0.012 * raise_))
    P.r("Pelvis", Z, 3.0 * raise_); P.r("Spine", Z, -4.0 * raise_); P.r("Chest", Z, -5.0 * raise_); P.r("Chest", X, 4.0 * raise_)
    # right front leg (cat's right = bones ".R"): upper forward, forearm raised, paw cupped towards the mouth
    P.r("FrontUpper.R", X, -62.0 * raise_); P.r("FrontLower.R", X, -52.0 * raise_); P.r("FrontPaw.R", X, -30.0 * raise_ + 6.0 * lk)
    P.r("FrontUpper.R", Y, 10.0 * raise_)
    # left front + hind legs take the weight (slight bend)
    P.r("FrontUpper.L", X, 6.0 * raise_); P.r("FrontLower.L", X, -4.0 * raise_)
    for side in (".L", ".R"):
        P.r("Thigh" + side, X, -4.0 * raise_); P.r("Shin" + side, X, 7.0 * raise_)
    # head: bows down and turns to the right paw, small lick bobs
    P.r("Neck", X, 12.0 * raise_ + 2.0 * lk); P.r("Neck", Z, -10.0 * raise_)
    P.r("Head", X, 22.0 * raise_ + 6.0 * lk); P.r("Head", Z, -14.0 * raise_ + 2.0 * lk); P.r("Head", Y, -6.0 * raise_)
    # ears relaxed, tail slow sway, wings tucked with a tiny shiver
    P.r("Ear.L", X, 4.0 * raise_); P.r("Ear.R", X, 4.0 * raise_)
    for i, (amp, lag) in enumerate(((4, 0.0), (7, 0.6), (10, 1.2), (12, 1.8)), start=1):
        P.r(f"Tail{i}", Z, amp * math.sin(ph - lag))
    wings(P, 4.0, 2.5, 2 * ph, sweep=2.0, twist=1.5)
    return P

# ------------------------------------------------------------------ FLY (24 frames loop; replaces TG_Run)
def fly(t):
    ph = 2 * math.pi * 3.0 * t                                   # 3 flaps per loop
    s = math.sin(ph); c = math.cos(ph)
    P = Pose()
    P.move("Root", (0, 0, 0.30 + 0.035 * math.sin(ph - 0.9)))    # hovering above the ground, bobbing with the beat
    P.r("Spine", X, -4.0 + 2.0 * s); P.r("Chest", X, -6.0 + 3.0 * s); P.r("Pelvis", X, 4.0 - 2.0 * s)   # slightly nose-up
    P.r("Neck", X, 5.0 - 2.0 * s); P.r("Head", X, -4.0 + 2.0 * s)
    for side in (".L", ".R"):
        P.r("FrontUpper" + side, X, -26.0 + 5.0 * s); P.r("FrontLower" + side, X, 58.0 - 6.0 * s); P.r("FrontPaw" + side, X, -22.0)
        P.r("Thigh" + side, X, 22.0 - 5.0 * s); P.r("Shin" + side, X, 28.0 + 8.0 * s); P.r("HindPaw" + side, X, -22.0)
    P.r("Ear.L", X, -12.0 + 3.0 * s); P.r("Ear.R", X, -12.0 + 3.0 * s)
    for i, (base, amp, lag) in enumerate(((-16, 5, 0.0), (-14, 8, 0.7), (-12, 10, 1.4), (-10, 12, 2.1)), start=1):
        P.r(f"Tail{i}", X, base + 5.0 * math.sin(ph - lag)); P.r(f"Tail{i}", Z, amp * math.sin(0.5 * ph - lag))
    # big wing beat: wide up-down arc, sweeping forward on the down-stroke, twisting
    wings(P, 14.0, 52.0, ph, sweep=16.0, twist=10.0)
    return P

# ------------------------------------------------------------------ PICKUP (56 frames, one move): notice -> bend down and grab with the mouth -> hop up happy
def pickup(t):
    P = Pose()
    notice = pulse(t, 0.00, 0.10, 0.12, 0.20)
    down = pulse(t, 0.14, 0.38, 0.50, 0.62)                      # 1 = head on the ground grabbing
    snap = bump(t, 0.44, 0.03)                                   # quick extra dip at the grab
    hop_t = (t - 0.52) / 0.24
    hop = math.sin(math.pi * hop_t) if 0.0 <= hop_t <= 1.0 else 0.0
    joy = pulse(t, 0.52, 0.60, 0.80, 0.92)                       # happy after the grab
    ph = 2 * math.pi * t
    P.move("Root", (0, -0.07 * down, 0.14 * hop - 0.035 * down))
    P.r("Spine", X, 6.0 * down - 4.0 * hop); P.r("Chest", X, 12.0 * down - 6.0 * hop); P.r("Pelvis", X, -5.0 * down)
    P.r("Neck", X, 30.0 * down + 6.0 * snap - 8.0 * notice - 6.0 * joy); P.r("Head", X, 34.0 * down + 10.0 * snap - 6.0 * notice - 10.0 * joy)
    P.r("Head", Z, 4.0 * math.sin(ph * 2) * joy)
    for side in (".L", ".R"):
        P.r("FrontUpper" + side, X, -22.0 * down - 30.0 * hop); P.r("FrontLower" + side, X, 34.0 * down + 52.0 * hop); P.r("FrontPaw" + side, X, -12.0 * down - 14.0 * hop)
        P.r("Thigh" + side, X, -10.0 * down + 20.0 * hop); P.r("Shin" + side, X, 18.0 * down - 6.0 * hop); P.r("HindPaw" + side, X, -8.0 * down - 12.0 * hop)
    P.r("Ear.L", X, 10.0 * notice - 8.0 * down + 6.0 * joy); P.r("Ear.R", X, 10.0 * notice - 8.0 * down + 6.0 * joy)
    for i, (amp, lag) in enumerate(((6, 0.0), (10, 0.5), (14, 1.0), (18, 1.5)), start=1):
        P.r(f"Tail{i}", Z, (amp * 0.4 + amp * joy) * math.sin(2 * math.pi * 3 * t - lag)); P.r(f"Tail{i}", X, -5.0 * hop - 3.0 * down)
    # wings: small shiver while bending, two fast beats during the happy hop
    fl = math.sin(2 * math.pi * 2.0 * (t - 0.52))
    wings(P, 6.0 + 16.0 * hop, 3.0 + 30.0 * hop, (2 * math.pi * 2.0 * (t - 0.52)) if hop > 0 else ph, sweep=3.0 + 8.0 * hop, twist=2.0 + 6.0 * hop)
    return P

ONLY = globals().get("ONLY")                                 # e.g. ONLY = ("TG_Pickup",) bakes just that action
def want(n):
    return ONLY is None or n in ONLY
if want("TG_Jump"):
    bake("TG_Jump", jump, list(range(1, 42)), 40)
if want("TG_Lick"):
    bake("TG_Lick", lick, list(range(1, 98, 2)), 96)
if want("TG_Fly"):
    bake("TG_Fly", fly, list(range(1, 26)), 24)
if want("TG_Pickup"):
    bake("TG_Pickup", pickup, list(range(1, 58)), 56)
if "TG_Run" in bpy.data.actions:                                  # replaced by TG_Fly (user 2026-12-10)
    old = bpy.data.actions["TG_Run"]
    for r in bpy.data.objects:
        if r.type == "ARMATURE" and r.animation_data and r.animation_data.action == old:
            r.animation_data.action = None
    bpy.data.actions.remove(old)
rig.animation_data.action = bpy.data.actions.get("TG_Idle")
bpy.ops.object.mode_set(mode="OBJECT")
sc.frame_set(1)
print("actions:", [(a.name, round(a.frame_range[0]), round(a.frame_range[1])) for a in bpy.data.actions if a.name.startswith("TG_")])
