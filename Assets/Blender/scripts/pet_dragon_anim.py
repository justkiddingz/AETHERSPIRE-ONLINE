"""
Animations for the baby dragon rigs DR_Rig / DR_Rig_Red / DR_Rig_Green (run after pet_dragon_rig.py). 24 fps, one key per frame, every clip loops.
THE DRAGON ALWAYS FLIES (user 2026-12-10): no walking, even the idle hovers; legs stay tucked; wings flap in every clip.
  DR_Idle    (48 f)  hover in place: slow bob, gentle wing beats, tail sway, head looks around        -> game "Idle"
  DR_Walk    (24 f)  fly forward (what a follower does): nose down, fast wing beats, tail streaming      -> game "Walk" (= follow)
  DR_Pickup  (48 f)  swoop down, reach forward with the front claws, bite / grab, climb back up          -> game "Pickup"
  DR_IdleB   (96 f)  fly a lazy circle (r = 0.55), banking into the turn, returns to the start            -> game "IdleB" (second idle)
Poses are authored as rotations about WORLD axes of the parent's frame and converted to each bone's local basis (rest frame conjugation), so the bone axes don't matter.
Wing flap: + = wing tip DOWN (left wing rotates about +Y, right wing about -Y).
Also builds an NLA track "DR_Clips" (all clips in a row) + timeline markers and a sidebar panel (N > Dragon) with one Play button per clip.
Run: exec(open(r"<repo>/Assets/Blender/scripts/pet_dragon_anim.py", encoding="utf-8").read())
"""
import bpy, math
from mathutils import Matrix, Vector, Quaternion

scene = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = scene
FPS = 24
VARS = (("DR_Rig", ""), ("DR_Rig_Red", "_Red"), ("DR_Rig_Green", "_Green"))
R = math.radians
AX, AY, AZ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
TAU = 2 * math.pi
def S(t, k, off=0.0): return math.sin(TAU * (k * t + off))
def C(t, k, off=0.0): return math.cos(TAU * (k * t + off))

# ---------------------------------------------------------------- clip definitions: f(t) -> {bone: [(axis, radians), ...]}, root offset (world vector)
def wings(t, k, base, amp, sweep=8.0, lag=0.0):
    """left/right wing rotation lists. base/amp in degrees, + = down. The right wing mirrors (-Y)."""
    d = R(base + amp * S(t, k, lag))
    sw = R(sweep * C(t, k, lag))
    return {"WingL": [(AY, d), (AZ, sw)], "WingR": [(AY, -d), (AZ, -sw)]}

def clip_idle(t):
    p = {}
    p["Spine"] = [(AX, R(-7 + 2.0 * C(t, 1)))]                                      # nose slightly up
    p.update(wings(t, 3, 6, 24, 7))
    p["LegFL"] = p["LegFR"] = [(AX, R(9 + 3 * S(t, 1, 0.1)))]                      # front legs hang almost straight (user: do not fold them much)
    p["LegHL"] = p["LegHR"] = [(AX, R(8 + 3 * S(t, 1, 0.3)))]                # hind legs hang almost straight too
    p["Tail1"] = [(AZ, R(5 * S(t, 1))), (AX, R(4))]
    p["Tail2"] = [(AZ, R(8 * S(t, 1, -0.12))), (AX, R(6 * S(t, 2, 0.1)))]
    p["Tail3"] = [(AZ, R(11 * S(t, 1, -0.24))), (AX, R(6 * S(t, 2, 0.0))) ]
    p["Head"] = [(AZ, R(8 * S(t, 1, 0.15))), (AX, R(3 * S(t, 2)))]
    p["EarL"] = [(AY, R(7 * S(t, 3, 0.2)))]; p["EarR"] = [(AY, R(-7 * S(t, 3, 0.2)))]
    root = Vector((0.012 * S(t, 1, 0.25), 0.0, 0.30 + 0.028 * S(t, 1)))
    return p, root, [(AZ, R(4 * S(t, 1, 0.1)))]

def clip_walk(t):
    p = {}
    p["Spine"] = [(AX, R(13 + 2.5 * C(t, 2)))]                                      # nose down, flying forward
    p.update(wings(t, 2, 12, 38, 12))
    p["LegFL"] = p["LegFR"] = [(AX, R(16))]
    p["LegHL"] = p["LegHR"] = [(AX, R(14 + 3 * S(t, 2, 0.2)))]
    p["Tail1"] = [(AX, R(16 + 5 * S(t, 2, 0.15))), (AZ, R(3 * S(t, 1)))]            # tail streams behind, rippling
    p["Tail2"] = [(AX, R(12 + 8 * S(t, 2, 0.0))), (AZ, R(5 * S(t, 1, -0.1)))]
    p["Tail3"] = [(AX, R(8 + 10 * S(t, 2, -0.15))), (AZ, R(7 * S(t, 1, -0.2)))]
    p["Head"] = [(AX, R(-11 + 2 * C(t, 2)))]                                         # keeps looking ahead
    p["EarL"] = [(AX, R(24)), (AY, R(-6 * S(t, 2)))]; p["EarR"] = [(AX, R(24)), (AY, R(6 * S(t, 2)))]
    root = Vector((0.0, 0.0, 0.36 + 0.032 * S(t, 2, 0.3)))
    return p, root, []

def clip_pickup(t):
    d = math.sin(math.pi * t) ** 1.25                                               # 0 -> 1 (grab, t = .5) -> 0
    bite = math.exp(-((t - 0.52) / 0.045) ** 2)                                     # quick head dip + snap at the grab
    p = {}
    p["Spine"] = [(AX, R(-4 + 40 * d))]
    p.update(wings(t, 3, 10 + 6 * d, 26 + 8 * d, 9))
    p["LegFL"] = p["LegFR"] = [(AX, R(9 - 62 * d))]                                # front legs swing forward to reach / grab
    p["LegHL"] = p["LegHR"] = [(AX, R(8 - 6 * d))]
    p["Tail1"] = [(AX, R(5 + 20 * d))]; p["Tail2"] = [(AX, R(8 + 20 * d))]; p["Tail3"] = [(AX, R(8 + 16 * d))]
    p["Head"] = [(AX, R(-18 * d + 16 * bite))]
    p["EarL"] = [(AX, R(14 * d))]; p["EarR"] = [(AX, R(14 * d))]
    root = Vector((0.0, -0.20 * d, 0.30 - 0.20 * d + 0.02 * S(t, 1)))     # hover 0.30 -> dips to 0.10 at the grab
    return p, root, []

def clip_circle(t):
    ph = TAU * t                                                                    # angle travelled on the circle
    r = 0.55
    p = {}
    p["Spine"] = [(AX, R(-3 + 2 * C(t, 6))), (AY, R(18))]                           # bank into the turn (left wing down)
    p.update(wings(t, 6, 14, 26, 8))
    p["LegFL"] = p["LegFR"] = [(AX, R(10 + 3 * S(t, 6, 0.1)))]
    p["LegHL"] = p["LegHR"] = [(AX, R(10 + 3 * S(t, 6, 0.3)))]
    p["Tail1"] = [(AZ, R(-8 + 2 * S(t, 6)))]; p["Tail2"] = [(AZ, R(-14 + 3 * S(t, 6, -0.1)))]; p["Tail3"] = [(AZ, R(-20 + 4 * S(t, 6, -0.2)))]
    p["Head"] = [(AZ, R(12)), (AX, R(2 * S(t, 6)))]                                 # looks into the turn
    p["EarL"] = [(AX, R(16))]; p["EarR"] = [(AX, R(16))]
    root = Vector((r * (1 - math.cos(ph)), -r * math.sin(ph), 0.34 + 0.03 * S(t, 3)))
    return p, root, [(AZ, ph)]                                                      # yaw = heading along the circle (CCW)

CLIPS = (("Idle", 48, clip_idle), ("Walk", 24, clip_walk), ("Pickup", 48, clip_pickup), ("IdleB", 96, clip_circle))

# ---------------------------------------------------------------- bake
def rot_q(lst):
    q = Quaternion((1, 0, 0, 0))
    for ax, ang in lst:                                  # applied in order: first listed is applied first
        q = Quaternion(ax, ang) @ q
    return q

for a in [a for a in bpy.data.actions if a.name.startswith("DR_")]:
    a.use_fake_user = False
    bpy.data.actions.remove(a)

report = {}
for rig_name, suf in VARS:
    rig = bpy.data.objects.get(rig_name)
    if rig is None:
        continue
    scb = rig.data.bones
    Rr = {n: scb[n].matrix_local.to_3x3() for n in scb.keys()}
    if rig.animation_data is None:
        rig.animation_data_create()
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    for cname, N, fn in CLIPS:
        act = bpy.data.actions.new("DR_" + cname + suf)
        act.use_fake_user = True
        rig.animation_data.action = act
        prev = {}
        for k in range(N + 1):
            t = k / N
            f = 1 + k
            pose, root, root_rot = fn(t)
            for n in scb.keys():
                lst = pose.get(n, []) if n != "Root" else root_rot
                Rw = rot_q(lst).to_matrix() if lst else Matrix.Identity(3)
                q = (Rr[n].inverted() @ Rw @ Rr[n]).to_quaternion()
                if n in prev:
                    q.make_compatible(prev[n])
                prev[n] = q.copy()
                pb = rig.pose.bones[n]
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
            rb = rig.pose.bones["Root"]
            rb.location = Rr["Root"].inverted() @ root              # root = displacement from the rest pose (z = hover height above the ground)
            rb.keyframe_insert("location", frame=f, group="Root")
        report[cname] = (1, N + 1)
        for pb in rig.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- NLA sequence + markers (one strip per clip, all rigs)
for rig_name, suf in VARS:
    rig = bpy.data.objects.get(rig_name)
    if rig is None:
        continue
    ad = rig.animation_data
    for tr in [t for t in ad.nla_tracks if t.name == "DR_Clips"]:
        ad.nla_tracks.remove(tr)
    ad.action = None
    trk = ad.nla_tracks.new(); trk.name = "DR_Clips"
    start = 1
    for cname, N, fn in CLIPS:
        act = bpy.data.actions["DR_" + cname + suf]
        strip = trk.strips.new("DR_" + cname, start, act)
        try:
            sl = list(act.slots)
            if sl: strip.action_slot = sl[0]
        except Exception as e:
            print("strip slot note:", e)
        start = int(strip.frame_end) + 1
for m in [m for m in scene.timeline_markers if m.name.startswith("DR_")]:
    scene.timeline_markers.remove(m)
_s = 1
SPANS = {}
for cname, N, fn in CLIPS:
    scene.timeline_markers.new("DR_" + cname, frame=_s)
    SPANS[cname] = (_s, _s + N)
    _s += N + 1
scene.frame_start, scene.frame_end = 1, _s - 1
scene.render.fps = FPS
scene.frame_set(1)
print("[DragonAnim] baked", report, "NLA frames 1 ->", scene.frame_end, SPANS)

# ---------------------------------------------------------------- sidebar panel: one Play button per clip (N > Dragon)
class DRAGON_OT_play(bpy.types.Operator):
    bl_idname = "dragon.play"
    bl_label = "Play dragon clip"
    clip: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        sc_ = bpy.data.scenes["Poling_Anim"]
        context.window.scene = sc_
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        if self.clip == "All":
            a, b = 1, sc_.frame_end
            for rig_name, suf in VARS:
                r_ = bpy.data.objects.get(rig_name)
                if r_ is None: continue
                r_.animation_data.action = None
                for tr in r_.animation_data.nla_tracks: tr.mute = False
        else:
            a, b = SPANS[self.clip]
            for rig_name, suf in VARS:
                r_ = bpy.data.objects.get(rig_name)
                if r_ is None: continue
                for tr in r_.animation_data.nla_tracks: tr.mute = True       # the NLA strips sit at their own frames; here we loop the raw action from frame 1
                act = bpy.data.actions["DR_" + self.clip + suf]
                r_.animation_data.action = act
                try:
                    sl = list(act.slots)
                    if sl: r_.animation_data.action_slot = sl[0]
                except Exception:
                    pass
            n_ = b - a
            a, b = 1, 1 + n_
        sc_.frame_start, sc_.frame_end = a, b
        sc_.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}

class DRAGON_PT_panel(bpy.types.Panel):
    bl_label = "Dragon: flying clips"
    bl_idname = "DRAGON_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Dragon"

    def draw(self, context):
        c = self.layout.column(align=True)
        c.scale_y = 1.3
        for label, clip in (("Idle (hover)", "Idle"), ("Walk (fly forward)", "Walk"), ("Pickup (swoop + grab)", "Pickup"), ("Idle B (fly a circle)", "IdleB")):
            c.operator("dragon.play", text=label, icon="PLAY").clip = clip
        c.separator()
        c.operator("dragon.play", text="Play all", icon="PLAY").clip = "All"
        self.layout.label(text="Space = pause")

for old_name in ("DRAGON_PT_panel", "DRAGON_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (DRAGON_OT_play, DRAGON_PT_panel):
    bpy.utils.register_class(cls)
