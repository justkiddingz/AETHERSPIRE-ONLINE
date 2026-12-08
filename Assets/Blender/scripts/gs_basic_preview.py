"""Greatsword BASIC 3-hit with the natural grip (gs_grip_solver.py): export + preview.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_basic_preview.py", encoding="utf-8").read())
Scene "Idle_GsBasic", side panel "Basic" (N). Writes Assets/Blender/GreatswordSkills/greatsword_basic_rework.lua
"""
import bpy, math, os, io, contextlib
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
src = open(os.path.join(SCR, "greatsword_skills_v2.py"), encoding="utf-8").read()
src = src[:src.rindex("GS_SPEC, GS_SEQ, GS_MOVES = run_gs()")]
SWORD_SCALE = 1.4  # (user 2026-12-08 "make the sword bigger, a real GREAT sword") grows from the grip
G = {"__name__": "gsbasic", "SWORD_SCALE": SWORD_SCALE}
BASIC = ["GreatswordChop1", "GreatswordSweep2", "GreatswordSlam3"]
OFFS = [0.0, 1.5, 3.0]
TOTAL = 4.8
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
    for new, old in zip(BASIC, ("GsBasic1", "GsBasic2", "GsBasic3")):
        G["MOVES_SRC"][new] = G["MOVES_SRC"][old]
    G["ORDER"] = BASIC
    G["BODY"] = {}
    exec(open(os.path.join(SCR, "gs_grip_solver.py"), encoding="utf-8").read(), G)
    MOVES = G["build_gs"]()
    G["regrip"](MOVES, BASIC)
    with open(os.path.join(REPO, "Assets", "Blender", "GreatswordSkills", "greatsword_basic_rework.lua"), "w", encoding="utf-8") as fh:
        fh.write(G["export_gs"](MOVES))
WARN = list(G["warnings"])
T, IDLE0 = G["T"], G["IDLE0"]
keys = []
for name, off in zip(BASIC, OFFS):
    for k in MOVES[name]["Keys"]:
        kk = dict(k)
        kk["t"] = round(off + k["t"], 4)
        if k["t"] == 0.0 and keys:
            kk["ease"] = "linear"
            if kk["t"] - keys[-1]["t"] < 1e-3:
                keys.pop()
        keys.append(kk)
keys.append({"t": TOTAL - 0.02, "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE0.items()}})
SEQ = {"Strike": 0, "Keys": keys}
G["idle_world_at"] = G["_orig_iwa"]
spec = G["IdleSpec"]("GsBasic", "Greatsword basic", TOTAL, 1, G["axe_pose"], holdR=G["HOLD_R"], meshesR=("Greatsword",),
                     camera=((-6.5, -9.5, 4.2), (0.0, -0.8, 2.4), 40))
spec.ref_torso = None
with contextlib.redirect_stdout(io.StringIO()):
    G["build_idle_preview"](spec, SEQ)
scn = bpy.context.window.scene
for o in scn.collection.all_objects:
    if o.type == "MESH" and "_Greatsword_" in o.name:
        o.data = o.data.copy()
        ys = [v.co.length for v in o.data.vertices]
        for v in o.data.vertices:
            v.co *= SWORD_SCALE
        print("sword part", o.name, "far end", round(max(ys), 2), "->", round(max(ys) * SWORD_SCALE, 2), "near", round(min(ys), 2))
FPS = G["FPS"]
scn.sync_mode = "FRAME_DROP"
SPANS = [(int(o * FPS), int((o + (1.5 if i < 2 else 1.8)) * FPS) - 1) for i, o in enumerate(OFFS)]
SPANS.append((0, int(TOTAL * FPS) - 1))


class GSB_OT_play(bpy.types.Operator):
    bl_idname = "gsbasic.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=0)
    slow: bpy.props.BoolProperty(default=False)

    def execute(self, context):
        s = bpy.data.scenes["Idle_GsBasic"]
        context.window.scene = s
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        s.frame_start, s.frame_end = SPANS[self.idx]
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GSB_PT_panel(bpy.types.Panel):
    bl_label = "Greatsword basic"
    bl_idname = "GSB_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Basic"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.4
        for i, label in enumerate(("1 Chop", "2 Sweep", "3 Slam", "All three")):
            row = col.row(align=True)
            op = row.operator("gsbasic.play", text=label, icon="PLAY")
            op.idx, op.slow = i, False
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("gsbasic.play", text="1/3")
            op.idx, op.slow = i, True
        self.layout.label(text="Space = pause")


for cls in (GSB_OT_play, GSB_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.show_region_ui = True
        sp.region_3d.view_perspective = "CAMERA"
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Basic"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = SPANS[3]
scn.frame_set(0)

# report: wrists, and the blade tip every 0.03 s to catch flips
tips, jumps = [], []
for name, off in zip(BASIC, OFFS):
    prev = None
    for i in range(int(MOVES[name]["Keys"][-1]["t"] / 0.03) + 1):
        t = off + i * 0.03
        p = (G["idle_world_at"](spec, SEQ, t)["MountR"] @ T(0, 4.7 * SWORD_SCALE, 0)).translation
        if prev is not None and (p - prev).length > 2.2:
            jumps.append((name, round(i * 0.03, 2), round((p - prev).length, 1)))
        prev = p.copy()
print("[GS BASIC] IK warnings:", WARN or "none")
print("[GS BASIC] (move, t, right wrist, left wrist, roll)", G["GRIP_LOG"])
print("[GS BASIC] tip jumps > 2.2 studs in 0.03 s:", jumps)
worst = {}
for i in range(int(TOTAL * 60)):
    W = G["idle_world_at"](spec, SEQ, i / 60)
    inv = G["_solids"](W)
    for side in ("Right", "Left"):
        d = G["_arm_hit"](W, side, inv)
        name = BASIC[min(2, int(i / 60 / 1.5))]
        if not 0.13 <= i / 60 - OFFS[BASIC.index(name)] <= MOVES[name]["Keys"][-2]["t"]:
            continue  # the idle pose and the blend out of it are not part of the attack
        if d > worst.get((name, side), (0, 0))[0]:
            worst[(name, side)] = (round(d, 2), round(i / 60 - OFFS[BASIC.index(name)], 2))
    d = G["_blade_hit"](W["MountR"], inv)
    if d > worst.get(("blade", ""), (0, 0))[0]:
        worst[("blade", "")] = (round(d, 2), round(i / 60, 2))
print("[GS BASIC] worst hand+forearm depth in the body while attacking (back counts x3), time:", worst)
low = min(((G["idle_world_at"](spec, SEQ, i / 60)["MountR"] @ T(0, 4.7 * SWORD_SCALE, 0)).translation.y, round(i / 60, 2)) for i in range(int(TOTAL * 60)))
print("[GS BASIC] lowest sword tip vs ground (stud, time):", round(low[0] - G["GROUND_Y"], 2), low[1])
