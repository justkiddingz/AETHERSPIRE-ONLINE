"""
Retargets ALL the winged TG cat's animations (TG_Idle, TG_Lick, TG_Jump, TG_Fly, TG_Pickup) onto the blocky SimpleCat rig (SC_Rig) as new actions
SC_Idle, SC_Lick, SC_Jump, SC_Fly, SC_Pickup (same frame ranges, 24 fps, one key per frame).

Method (world-space rotation deltas, so different bone axes don't matter): for every mapped bone
    delta = R_pose_arm(TG bone) * R_rest_arm(TG bone)^-1        (rotation the TG bone has moved by, in armature space)
    SC target arm rotation = delta * R_rest_arm(SC bone)
    local basis rotation   = (R_arm(parent target) * rest_rel)^-1 * target          (walk the SC chain parent-first)
Root gets the TG root's translation (armature space) * SCALE.
Mapping: TG Root>Root, Spine>Spine, Head>Head, Ear.x>Ear?, FrontUpper.x>LegF?, Thigh.x>LegH?, Wing.x>Wing?, Tail2/3/4>Tail1/2/3.
Left/right is matched by the bone's X side, not by name (TG ".L" is on -X, the blocky cat's "L" is on +X).
Run after pet_simple_cat_rig.py. Leaves SC_Rig with SC_Idle active at frame 1 and the TG rig exactly as it was (action + frame).
"""
import bpy
from mathutils import Matrix, Vector, Quaternion

SCALE = globals().get("SC_ANIM_SCALE", 0.95)
IDLE_GAIN = globals().get("SC_IDLE_GAIN", 2.4)       # idle rotation amplification (blocky body needs a bigger idle to read)
tg = bpy.data.objects["TG_Rig"]
sc = bpy.data.objects["SC_Rig"]
scene = bpy.context.scene
orig_action = tg.animation_data.action if tg.animation_data else None
orig_slot = getattr(tg.animation_data, "action_slot", None) if tg.animation_data else None
orig_frame = scene.frame_current
orig_pose_pos = tg.data.pose_position
tg.data.pose_position = "POSE"

# ---------------------------------------------------------------- bone map  (SC name -> TG name)
def side(b): return "L" if b.head_local.x > 0 else "R"
tgb, scb = tg.data.bones, sc.data.bones
def by_x(prefix, tgsuffix_names):
    out = {}
    for n in tgsuffix_names:
        b = tgb[n]
        out[n] = side(b)
    return out
MAP = {"Root": "Root", "Spine": "Spine", "Head": "Head", "Tail1": "Tail2", "Tail2": "Tail3", "Tail3": "Tail4"}
for tgprefix, scprefix in (("Ear", "Ear"), ("FrontUpper", "LegF"), ("Thigh", "LegH"), ("Wing", "Wing")):
    for sfx in (".L", ".R"):
        n = tgprefix + sfx
        if n in tgb:
            MAP[scprefix + side(tgb[n])] = n
ORDER = [b.name for b in sc.data.bones]        # armature order is parent-first (Root, Spine, Head, ...)
# make parent-first order explicit
ORDER = sorted(ORDER, key=lambda n: len(scb[n].parent_recursive))
print("[SimpleCatAnim] map:", {k: v for k, v in MAP.items()})

R_rest_tg = {n: tgb[n].matrix_local.to_3x3() for n in MAP.values()}
R_rest_sc = {n: scb[n].matrix_local.to_3x3() for n in scb.keys()}
rel_sc = {}
for n in scb.keys():
    b = scb[n]
    rel_sc[n] = (b.parent.matrix_local.inverted() @ b.matrix_local).to_3x3() if b.parent else None
tg_root_rest_t = tgb["Root"].matrix_local.translation.copy()

# ---------------------------------------------------------------- clean old
for a in [a for a in bpy.data.actions if a.name.startswith("SC_")]:
    a.use_fake_user = False
    bpy.data.actions.remove(a)
if sc.animation_data is None:
    sc.animation_data_create()
for pb in sc.pose.bones:
    pb.rotation_mode = "QUATERNION"
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)

CLIPS = [("TG_Idle", "SC_Idle"), ("TG_Lick", "SC_Lick"), ("TG_Jump", "SC_Jump"), ("TG_Fly", "SC_Fly"), ("TG_Pickup", "SC_Pickup")]
report = {}
for src_name, dst_name in CLIPS:
    src = bpy.data.actions[src_name]
    tg.animation_data.action = src
    try:                                           # Blender 4.4+/5 slotted actions: pick the slot that belongs to the TG rig
        slots = list(src.slots)
        if slots:
            tg.animation_data.action_slot = next((s for s in slots if s.identifier.endswith(tg.name) or s.name_display == tg.name), slots[0])
    except Exception as e:
        print("slot note:", e)
    f0, f1 = int(src.frame_range[0]), int(src.frame_range[1])
    dst = bpy.data.actions.new(dst_name)
    dst.use_fake_user = True
    sc.animation_data.action = dst
    prev_q = {}
    for f in range(f0, f1 + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        tgt_arm = {}
        for n in ORDER:
            if n not in MAP:
                continue
            tp = tg.pose.bones[MAP[n]]
            Rd = tp.matrix.to_3x3() @ R_rest_tg[MAP[n]].inverted()
            target = Rd @ R_rest_sc[n]
            tgt_arm[n] = target
            parent = scb[n].parent
            if parent is None:
                basis = R_rest_sc[n].inverted() @ target
            else:
                Rp = tgt_arm.get(parent.name, R_rest_sc[parent.name])
                basis = (Rp @ rel_sc[n]).inverted() @ target
            q = basis.to_quaternion()
            if dst_name == "SC_Idle" and not n.startswith("Wing"):
                # the winged cat's idle is very subtle (head moves 3 cm, body 0.3 cm); a rigid block cat needs more to READ: amplify the rotations
                ax, ang = q.to_axis_angle(); q = Quaternion(ax, ang * IDLE_GAIN)      # slerp can't extrapolate: scale the angle
            if n in prev_q:
                q.make_compatible(prev_q[n])
            prev_q[n] = q.copy()
            pb = sc.pose.bones[n]
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
        # root travel (hop / bob)
        tr = tg.pose.bones["Root"].matrix.translation - tg_root_rest_t
        loc = R_rest_sc["Root"].inverted() @ (tr * SCALE)
        if dst_name == "SC_Idle":                        # breathing bob (blocky body would otherwise stay dead still)
            import math
            bob = 0.014 * math.sin(2 * math.pi * (f - f0) / max(1, (f1 - f0)))
            loc = loc + R_rest_sc["Root"].inverted() @ Vector((0, 0, bob))
        sc.pose.bones["Root"].location = loc
        sc.pose.bones["Root"].keyframe_insert("location", frame=f, group="Root")
    report[dst_name] = (f0, f1)
    # linear-free: keep default interpolation (bezier); 1 key/frame so it equals the source

# ---------------------------------------------------------------- restore TG exactly
if orig_action:
    tg.animation_data.action = orig_action
    if orig_slot is not None:
        try: tg.animation_data.action_slot = orig_slot
        except Exception: pass
tg.data.pose_position = orig_pose_pos
scene.frame_set(orig_frame)
# SC: Idle active at its first frame
sc.animation_data.action = bpy.data.actions["SC_Idle"]
try:
    sl = list(bpy.data.actions["SC_Idle"].slots)
    if sl: sc.animation_data.action_slot = sl[0]
except Exception:
    pass
print("[SimpleCatAnim] baked", report)

# ---------------------------------------------------------------- play ALL clips in order (NLA track "SC_Clips") + timeline markers
# Idle > Lick > Jump > Fly > Pickup, 1 frame apart. Game names: Idle = Idle, Lick = IdleB, Jump = IdleC, Fly = Walk/follow, Pickup = Pickup.
ad = sc.animation_data
for t in [t for t in ad.nla_tracks if t.name == "SC_Clips"]:
    ad.nla_tracks.remove(t)
for m in [m for m in scene.timeline_markers if m.name.startswith("SC_")]:
    scene.timeline_markers.remove(m)
ad.action = None
trk = ad.nla_tracks.new(); trk.name = "SC_Clips"
start = 1
for clip in ("Idle", "Lick", "Jump", "Fly", "Pickup"):
    act = bpy.data.actions["SC_" + clip]
    strip = trk.strips.new("SC_" + clip, start, act)
    try:
        sl = list(act.slots)
        if sl: strip.action_slot = sl[0]
    except Exception as e:
        print("strip slot note:", e)
    scene.timeline_markers.new("SC_" + clip, frame=start)
    start = int(strip.frame_end) + 1
scene.frame_start = 1
scene.frame_end = start - 1
scene.use_preview_range = False
scene.frame_set(1)
print("[SimpleCatAnim] NLA sequence 1 ->", scene.frame_end, "markers:", [(m.name, m.frame) for m in scene.timeline_markers if m.name.startswith("SC_")])
