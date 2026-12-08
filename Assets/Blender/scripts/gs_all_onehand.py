"""EVERY greatsword move, one-handed, for the bigger sword (x1.4) - user 2026-12-08 "fit the other moves to the big sword, show me all".
Idle = sword carried on the right shoulder. All moves: right hand swings on its own side, left arm posed on the body (never crosses it).
Strike times unchanged. Pose preview only (no effects).
  exec(open(r"<repo>/Assets/Blender/scripts/gs_all_onehand.py", encoding="utf-8").read())
Scene "Idle_GsAll", side panel "Moves" (N): one Play button per move + 1/3 slow + play all.
Writes Assets/Blender/GreatswordSkills/greatsword_onehand_moves.lua
"""
import bpy, math, os, io, contextlib
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
SWORD_SCALE = 1.4
src = open(os.path.join(SCR, "greatsword_skills_v2.py"), encoding="utf-8").read()
src = src[:src.rindex("GS_SPEC, GS_SEQ, GS_MOVES = run_gs()")]
G = {"__name__": "gsall1", "SWORD_SCALE": SWORD_SCALE, "TIP_ALLOW": {"GsPowerSlash": 1.7, "GsBulwark": 2.5, "GsEmberHeart": 1.3, "GsBloodfireRage": 1.6}}
BASIC = ["GreatswordChop1", "GreatswordSweep2", "GreatswordSlam3"]
SKILLS = ["GsCinderCleave", "GsUppercut", "GsMagmaCrusher", "GsPowerSlash", "GsFlameWave", "GsLeapSlam", "GsBlazingBlade",
          "GsBloodfireRage", "GsEmberHeart", "GsParry", "GsParryCounter", "GsBulwark"]
LABELS = ["1 Cinder Cleave", "2 Molten Twist", "3 Magma Crusher", "4 Volcanic Plunge", "5 Flame Wave", "6 Leap Slam", "7 Blazing Blade",
          "8 Bloodfire Rage", "9 Ember Heart", "10 Parry", "10b Parry counter", "11 Sanguine Bulwark"]

with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
    T, A = G["T"], G["A"]
    _old_pose = G["axe_pose"]

    def carry_pose(ph):  # new idle: the great sword rides on the right shoulder
        p = _old_pose(ph)
        b = math.sin(ph * math.tau)
        # (user 2026-12-08 "no turned body in the idle") square to the front, feet level
        p["root"] = ((0.0, -0.14 + 0.03 * b, 0.0), (b, 0, 0))
        p["waist"] = (-b, 0, 0)
        p["neck"] = (0, 0, 0)
        p["rf"] = (0.68, 0.0, -8, 0)
        p["lf"] = (-0.68, 0.0, 8, 0)
        # (user 2026-12-08, ref/berserker_idle.png) the blade lies ACROSS the back of the shoulders behind the neck, almost flat; hilt in the
        # right hand beside the right shoulder (mirrored from the picture: the sword lives in the right hand); left hand raised like a claw
        p["Rhold"] = ((1.50, 0.75 + 0.03 * b, -0.25), (-0.756, 0.252, 0.605), (-0.197, -0.968, 0.157))
        p.pop("Lon", None)
        p["Lfree"] = ((-1.3, -0.5, -0.1), (-0.1, -1.0, -0.1), (-1.0, 0.0, 0.0))
        p["rpole"] = (1, -0.8, 0.2)
        return p

    G["axe_pose"] = carry_pose
    G["_idle_spec"].pose_fn = carry_pose
    G["_idle_spec"].ref_torso = None
    idle_pose = G["build_idle"](G["_idle_spec"])["Keys"][0]["pose"]
    exec(open(os.path.join(SCR, "gs_grip_solver.py"), encoding="utf-8").read(), G)
    # the carried sword is placed EXACTLY on the shoulder (no free search: it would slide the blade off); only the elbow side is chosen
    k0 = carry_pose(0.0)
    G["_idle_spec"].ref_torso = None
    _base = G["solve_idle_key"](k0, G["_idle_spec"], "carry")
    _grip, _head, _edge = k0["Rhold"]
    _piv = G["item_frame"](_grip, _head, _edge)
    IDLE = dict(G["_try"]("Right", _base, G["hold_hand"](_piv, **G["_idle_spec"].holdR), (0.3, -1, 0.6))[0])
    IDLE.update({"LeftShoulder": A(25, 0, -35), "LeftElbow": A(95, 0, 0), "LeftWrist": A(25, 0, 0)})
    G["IDLE0"] = IDLE
    exec(open(os.path.join(SCR, "gs_moves_v3.py"), encoding="utf-8").read(), G)  # the redesigned moves
    G["ORDER"] = BASIC + SKILLS
    G["BODY"] = {}
    MOVES = G["build_gs"]()
    G["regrip"](MOVES, BASIC + SKILLS)
    G["offhand"](MOVES, BASIC + SKILLS)
    with open(os.path.join(REPO, "Assets", "Blender", "GreatswordSkills", "greatsword_onehand_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(G["export_gs"](MOVES))
WARN = list(G["warnings"])

# ---------------------------------------------------------------- timeline: idle, basic x3, then each skill
GAP = 0.45
SEGMENTS = [("0 Idle (carry)", []), ("Basic x3", BASIC)] + [(lab, [n]) for lab, n in zip(LABELS, SKILLS)]
keys, SPAN_T, start, t = [], [], {}, 0.0
for label, names in SEGMENTS:
    a = t
    if not names:
        keys.append({"t": t, "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE.items()}})
        t += 1.2
    for n, name in enumerate(names):
        mk = MOVES[name]["Keys"]
        chained_in, chained_out = n > 0, n < len(names) - 1
        if chained_in:
            mk = mk[1:]
            t = keys[-1]["t"] + 0.13 - mk[0]["t"]
        if chained_out:
            mk = mk[:-1] if name != "GreatswordSlam3" else mk
        start[name] = t
        for k in mk:
            kk = dict(k)
            kk["t"] = round(t + k["t"], 4)
            if k["t"] == 0.0:
                kk["ease"] = "linear"
            if keys and k["t"] == 0.0 and kk["t"] - keys[-1]["t"] < 1e-3:
                keys.pop()
            keys.append(kk)
        t += mk[-1]["t"]
    t += GAP
    keys.append({"t": round(t - 0.02, 4), "ease": "linear", "twoHand": 0, "pose": keys[-1]["pose"]})
    SPAN_T.append((label, a, t))
TOTAL = t
SEQ = {"Strike": 0, "Keys": keys}


def curve(c, u):
    if u <= c[0][0]:
        return c[0][1]
    for (a, va), (b, vb) in zip(c, c[1:]):
        if a <= u <= b:
            return va + (vb - va) * (u - a) / (b - a)
    return c[-1][1]


TRAVEL = {"GsCinderCleave": [(0.0, 0), (0.10, 0), (0.28, 3.4), (0.50, 3.4), (0.78, 4.2)],
          "GsUppercut": [(0.0, 0), (0.14, 0), (0.30, 1.3)], "GsMagmaCrusher": [(0.0, 0), (0.46, 0), (0.60, 0.8)],
          "GsParryCounter": [(0.0, 0), (0.10, 0), (0.22, 2.2)]}
LIFT = [(0.0, 0), (0.30, 0), (0.46, 2.3), (0.62, 3.6), (0.72, 3.4), (0.80, 0), (3.0, 0)]
_base_world = G["_orig_iwa"]


def world(spec_, seq_, u):
    W = _base_world(spec_, seq_, u)
    for label, names in SEGMENTS:
        pass
    for name, a in start.items():
        if a <= u < a + MOVES[name]["Keys"][-1]["t"]:
            B = None
            if name in TRAVEL:
                B = T(0, 0, -curve(TRAVEL[name], u - a))
            elif name == "GsLeapSlam":
                B = T(0, curve(LIFT, u - a), 0)
            if B is not None:
                return {k: B @ m for k, m in W.items()}
    return W


G["idle_world_at"] = world
spec = G["IdleSpec"]("GsAll", "Greatsword all moves", TOTAL, 1, G["axe_pose"], holdR=G["HOLD_R"], meshesR=("Greatsword",),
                     camera=((-9.5, -14.0, 6.0), (0.0, -1.2, 3.5), 31))
spec.ref_torso = None
with contextlib.redirect_stdout(io.StringIO()):
    G["build_idle_preview"](spec, SEQ)
scn = bpy.context.window.scene
for o in scn.collection.all_objects:
    if o.type == "MESH" and "_Greatsword_" in o.name:
        o.data = o.data.copy()
        for v in o.data.vertices:
            v.co *= SWORD_SCALE
FPS = G["FPS"]
scn.sync_mode = "FRAME_DROP"
# a training dummy that gets knocked back, and a camera kick, on every hit
DUMMY = {"GreatswordChop1": 5.6, "GreatswordSweep2": 5.6, "GreatswordSlam3": 5.8, "GsCinderCleave": 9.4, "GsUppercut": 6.6,
         "GsMagmaCrusher": 6.6, "GsPowerSlash": 3.8, "GsFlameWave": 6.4, "GsLeapSlam": 5.8, "GsParryCounter": 7.6}
HITS = []
for name, a in start.items():
    if name in DUMMY:
        for st in MOVES[name]["Strikes"] or (MOVES[name]["Strike"],):
            HITS.append((a + st, 1.7 if name in ("GreatswordSlam3", "GsLeapSlam", "GsMagmaCrusher") else 1.0))
dummy = G["make_box"]("GsAl_Dummy", (0.55, 4.6, 0.55), G["make_mat"]("GsAl_Straw", (0.80, 0.62, 0.25)), scn.collection)
cam = scn.camera
cam_home = cam.location.copy()
for f in range(int(TOTAL * FPS) + 1):
    u = f / FPS
    dist = next((DUMMY[n] for n, a in start.items() if n in DUMMY and a - 0.05 <= u < a + MOVES[n]["Keys"][-1]["t"]), None)
    kick, shake = 0.0, 0.0
    for h, power in HITS:
        d = u - h
        if 0 <= d < 0.45:
            kick = max(kick, power * 22 * (1 - d / 0.45) ** 2)
        if 0 <= d < 0.16:
            shake = max(shake, power * 0.16 * (1 - d / 0.16))
    m = T(0, G["GROUND_Y"], -dist if dist else 60) @ G["A"](kick, 0, 0) @ T(0, 2.3, 0)
    dummy.matrix_world = G["to_bl"](m)
    dummy.keyframe_insert("location", frame=f)
    dummy.keyframe_insert("rotation_quaternion" if dummy.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
    cam.location = cam_home + Vector((shake * (1 if f % 2 else -1) * 0.6, 0, shake * (1 if (f // 2) % 2 else -1)))
    cam.keyframe_insert("location", frame=f)
SPANS = [(label, int(a * FPS), int(b * FPS) - 1) for label, a, b in SPAN_T]


class GSA_OT_play(bpy.types.Operator):
    bl_idname = "gsall1.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=0)
    slow: bpy.props.BoolProperty(default=False)

    def execute(self, context):
        s = bpy.data.scenes["Idle_GsAll"]
        context.window.scene = s
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        s.frame_start, s.frame_end = (SPANS[self.idx][1], SPANS[self.idx][2]) if self.idx >= 0 else (0, SPANS[-1][2])
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GSA_PT_panel(bpy.types.Panel):
    bl_label = "All greatsword moves"
    bl_idname = "GSA_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Moves"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.3
        for i, (label, _, _) in enumerate(SPANS):
            row = col.row(align=True)
            op = row.operator("gsall1.play", text=label, icon="PLAY")
            op.idx, op.slow = i, False
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("gsall1.play", text="1/3")
            op.idx, op.slow = i, True
        col.separator()
        op = col.operator("gsall1.play", text="Play all", icon="PLAY")
        op.idx, op.slow = -1, False
        self.layout.label(text="Space = pause")


for cls in (GSA_OT_play, GSA_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.region_3d.view_camera_zoom = 24
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Moves"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = 0, SPANS[-1][2]
scn.frame_set(0)

# ---------------------------------------------------------------- measured, not eyeballed
print("[GS ALL1] IK warnings:", WARN or "none")
for label, names in SEGMENTS:
    for name in names or [None]:
        a = start.get(name, 0.0)
        dur = MOVES[name]["Keys"][-1]["t"] if name else 1.0
        arm, blade, low = 0.0, 0.0, 99.0
        for i in range(int(dur * 30)):
            W = world(spec, SEQ, a + i / 30)
            inv = G["_solids"](W)
            arm = max(arm, G["_arm_hit"](W, "Right", inv), G["_arm_hit"](W, "Left", inv))
            blade = max(blade, G["_blade_hit"](W["MountR"], inv))
            low = min(low, (W["MountR"] @ T(0, 4.7 * SWORD_SCALE, 0)).translation.y - G["GROUND_Y"])
        wr = max([max(g[2], 0) for g in G["GRIP_LOG"] if g[0] == name] or [0])
        print(f"{name or 'idle':18s} arm-in-body {arm:.2f}  blade-in-body {blade:.2f}  tip lowest {low:+.2f}  max wrist {wr}")
