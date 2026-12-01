"""Power Slash v2 - "triple spin" (Ember Greatsword skill 1): author -> preview in Blender -> export to Roblox.

Run inside Blender:
    import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
    exec(open(r"<repo>/Assets/Blender/scripts/power_slash_v2.py").read())

Reuses the rig, IK and playback helpers of sword_combo.py (same R15 measurements, same Roblox character space:
+X right, +Y up, -Z forward, 1 unit = 1 stud). Poses are authored as sword grip / tip / edge + planted feet.

The 3 spins are a BODY YAW curve (the whole character turns, like SkillFXClient.spinBody turning the
HumanoidRootPart). Positive yaw = turning left (counter-clockwise seen from above), so the blade held out on
the right leads the spin. Joint keys are relative to the turning body.

Outputs:
  - Blender scene "PowerSlashV2": mannequin + Ember Greatsword, 60 fps, markers for each hit, blade-tip trail.
  - Assets/Blender/SwordCombo/power_slash_v2_move.lua: the SwordMoves entry (Keys, Strikes, Spin curve).
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SC_NO_RUN = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sword_combo.py"), encoding="utf-8").read())

import bpy  # noqa: E402  (already imported by sword_combo, kept for linters)

OUT_FILE = os.path.join(REPO, "Assets", "Blender", "SwordCombo", "power_slash_v2_move.lua")
MOVE_NAME = "PowerSlashTriple"

# ---------------------------------------------------------------- timing (seconds)
WIND = 0.18  # crouch + twist the sword back to the right
SPIN_START = 0.24
SPIN_ENDS = (0.56, 0.82, 1.10)  # end of turn 1 / 2 / 3 (0.32 s -> 0.26 s -> 0.28 s: the 3rd turn is a jump)
STRIKES = (0.50, 0.77, 1.06)  # damage moments (AoE all around, so any point of a turn works)
HOP_PEAK = 0.95  # top of the jump during the 3rd turn
FINISH = 1.18  # big finishing cut through the front after landing
END = 1.56  # back in guard

# left arm (FK, overrides the left-guard pose): spread out wide for balance while spinning
LEFT_SPREAD = {"LeftShoulder": A(15, 0, -85), "LeftElbow": A(20, 0, 0)}
LEFT_HOP = {"LeftShoulder": A(40, 0, -100), "LeftElbow": A(35, 0, 0)}  # flung higher in the jump
LEFT_WIND = {"LeftShoulder": A(55, -20, -30), "LeftElbow": A(70, 0, 0)}  # reaching forward as a counterweight

# body yaw keys (degrees, cumulative). Linear inside each turn = steady whirl; turns get faster.
SPIN = [(0.0, 0), (SPIN_START, 0), (SPIN_ENDS[0], 360), (SPIN_ENDS[1], 720), (SPIN_ENDS[2], 1080), (END, 1080)]

# blade held straight out on the right, flat, edge leading the counter-clockwise turn
OUT_GRIP, OUT_TIP, OUT_EDGE = (1.25, -0.05, -0.25), (1.0, 0.06, -0.12), (-0.12, 0.0, -1.0)
SPIN_POSE = {"root": ((0, -0.38, 0.0), (-8, 0, 0)), "waist": (-6, 4, 0),
             "rf": (0.45, 0.05, 0, 0), "lf": (-0.45, 0.0, 0, 0),
             "grip": OUT_GRIP, "tip": OUT_TIP, "edge": OUT_EDGE, "twoHand": 0, "left": LEFT_SPREAD}
# 3rd turn: a real jump - body up ~1.5 studs, knees tucked, blade raised to shoulder height
HOP_POSE = dict(SPIN_POSE, root=((0, 1.5, 0.0), (-6, 0, 0)), waist=(-4, 4, 0),
                rf=(0.4, 0.25, 0, 1.75), lf=(-0.4, 0.2, 0, 1.85),
                grip=(1.2, 1.9, -0.2), tip=(1.0, 0.22, -0.1), left=LEFT_HOP)
# just before touching down: legs reach for the ground, blade levels again
LAND_POSE = dict(SPIN_POSE, root=((0, -0.2, 0.0), (-8, 0, 0)), rf=(0.45, 0.1, 0, 0.15), lf=(-0.45, 0.05, 0, 0.2))

MOVE_SRC = {"Strike": STRIKES[0], "Keys": [
    {"t": 0.0, "fk": STANCE_KEY},
    # wind-up: sink low, twist right, sword cocked back and UP over the right shoulder (clearly visible)
    {"t": WIND, "ease": "out", "root": ((0.05, -0.5, 0.1), (4, -32, 0)), "waist": (4, -26, 0),
     "rf": (0.5, 0.25, -20, 0), "lf": (-0.45, -0.25, 10, 0),
     "grip": (1.05, 0.25, 0.35), "tip": (0.65, 0.45, 0.6), "edge": (0.6, 0.0, -0.8), "twoHand": 0,
     "left": LEFT_WIND},
    # whip the blade out to the side as the spin starts
    {"t": SPIN_START + 0.06, "ease": "in", **SPIN_POSE},
    {"t": SPIN_ENDS[1], "ease": "linear", **SPIN_POSE},
    # 3rd turn: jump
    {"t": HOP_PEAK, "ease": "out", **HOP_POSE},
    {"t": SPIN_ENDS[2] - 0.04, "ease": "in", **LAND_POSE},
    {"t": SPIN_ENDS[2], "ease": "out", **SPIN_POSE},
    # finisher: two-handed cut down through the front, deep lunge, blade ends low on the left
    {"t": FINISH, "ease": "out", "root": ((-0.1, -0.55, -0.35), (-16, 30, 0)), "waist": (-12, 24, 0),
     "rf": (0.42, 0.35, -25, 0), "lf": (-0.5, -0.85, 10, 0),
     "grip": (-0.7, -1.0, -1.6), "tip": (-0.6, -0.6, 0.5), "edge": (-0.3, 0.0, 0.95)},
    {"t": FINISH + 0.14, "ease": "linear", "root": ((-0.1, -0.52, -0.33), (-15, 29, 0)), "waist": (-10, 23, 0),
     "rf": (0.42, 0.35, -25, 0), "lf": (-0.5, -0.85, 10, 0),
     "grip": (-0.66, -0.96, -1.56), "tip": (-0.6, -0.6, 0.5), "edge": (-0.3, 0.0, 0.95)},
    {"t": END, "ease": "inout", "fk": STANCE_KEY},
]}


def yaw_at(t):
    for (t0, a0), (t1, a1) in zip(SPIN, SPIN[1:]):
        if t <= t1:
            return a0 if t1 <= t0 else a0 + (a1 - a0) * (t - t0) / (t1 - t0)
    return SPIN[-1][1]


def build_move():
    warnings.clear()
    keys = []
    for i, k in enumerate(MOVE_SRC["Keys"]):
        pose = solve_key(k, f"{MOVE_NAME}[{i}]")
        pose.update({j: m.copy() for j, m in k.get("left", {}).items()})  # free left arm (one-handed keys)
        keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": k.get("twoHand", 1), "pose": pose})
    return {"Strike": MOVE_SRC["Strike"], "Keys": keys}


def export_move(move):
    lines = [f"\t-- ===== generated by Assets/Blender/scripts/power_slash_v2.py (Power Slash: 3 spins + finisher) ====="]
    lines.append(f"\t{MOVE_NAME} = {{")
    lines.append(f"\t\tStrike = {STRIKES[0]},")
    lines.append("\t\tStrikes = { " + ", ".join(str(s) for s in STRIKES) + " }, -- one hit per turn (damage split in 3)")
    lines.append("\t\tSpin = { " + ", ".join(f"{{ t = {t}, deg = {d} }}" for t, d in SPIN) + " }, -- body yaw, + = turn left")
    lines.append("\t\tKeys = {")
    for k, ks in zip(move["Keys"], MOVE_SRC["Keys"]):
        head = f"\t\t\t{{ t = {round(k['t'], 3)}"
        if k["ease"]:
            head += f", ease = \"{k['ease']}\""
        if ks.get("twoHand", 1) == 0:
            head += ", twoHand = 0"
        if "fk" in ks:
            lines.append(head + ", pose = STANCE_LEGS },")
            continue
        body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in JOINT_ORDER if j in k["pose"])
        lines.append(head + ", pose = { " + body + " } },")
    lines.append("\t\t},")
    lines.append("\t},")
    return "\n".join(lines) + "\n"


def build_preview(move):
    scn = bpy.data.scenes.get("PowerSlashV2")
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new("PowerSlashV2")
    bpy.context.window.scene = scn
    scn.render.fps = FPS
    coll = scn.collection

    skin = make_mat("SC_Skin", (0.95, 0.78, 0.6))
    shirt = make_mat("SC_Shirt", (0.2, 0.35, 0.7))
    pants = make_mat("SC_Pants", (0.2, 0.2, 0.25))
    mats = {"Head": skin, "UpperTorso": shirt, "LowerTorso": pants}
    parts = {}
    for p, size in SIZES.items():
        if p == "HRP":
            continue
        m = mats.get(p) or (skin if "Hand" in p else shirt if "Arm" in p else pants)
        parts[p] = make_box("PS_" + p, size, m, coll)
    sword_objs = [make_box("PS_Sword" + nm, size, make_mat("SC_" + nm, rgb), coll, offset=(0, 0, y))
                  for nm, size, y, rgb in SWORD_PARTS]

    me = bpy.data.meshes.new("PS_Ground")
    s = 10
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(make_mat("SC_Grass", (0.3, 0.5, 0.25)))
    coll.objects.link(bpy.data.objects.new("PS_Ground", me))
    # "front" marker: where the character faces at the start (roblox -Z = blender +Y)
    arrow = make_box("PS_FrontMarker", (0.3, 0.05, 2.0), make_mat("PS_Front", (1, 0.85, 0.1)), coll)
    arrow.matrix_world = to_bl(T(0, GROUND_Y + 0.03, -3.0))
    sun = bpy.data.objects.new("PS_Sun", bpy.data.lights.new("PS_Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new("PS_World")

    nframes = int(round(END * FPS))
    trail = []
    for f in range(nframes + 1):
        t = f / FPS
        W = world_at(move, t)
        body = Ry(yaw_at(t))  # the whole character turns (HumanoidRootPart yaw)
        for p, ob in parts.items():
            ob.matrix_world = to_bl(body @ W[p])
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        sw = body @ W["Sword"]
        for ob in sword_objs:
            ob.matrix_world = to_bl(sw)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        if t >= WIND:
            trail.append(to_bl(sw @ T(0, BLADE_TIP, 0)).translation.copy())
    scn.timeline_markers.clear()
    scn.timeline_markers.new("WINDUP", frame=int(round(WIND * FPS)))
    for i, st in enumerate(STRIKES):
        scn.timeline_markers.new(f"HIT{i + 1}", frame=int(round(st * FPS)))
    scn.timeline_markers.new("FINISH", frame=int(round(FINISH * FPS)))

    cu = bpy.data.curves.new("PS_TipTrail", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.03
    sp = cu.splines.new("POLY")
    sp.points.add(len(trail) - 1)
    for p, v in zip(sp.points, trail):
        p.co = (*v, 1)
    cu.materials.append(make_mat("PS_TrailMat", (1, 0.35, 0.05)))
    coll.objects.link(bpy.data.objects.new("PS_TipTrail", cu))

    cam = bpy.data.objects.new("PS_Camera", bpy.data.cameras.new("PS_Camera"))
    coll.objects.link(cam)
    cam.location = (7.5, -7.5, 5.5)
    cam.rotation_euler = (math.radians(62), 0, math.radians(45))
    scn.camera = cam
    scn.frame_start, scn.frame_end = 0, nframes
    scn.frame_set(0)
    return scn


def run():
    move = build_move()
    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as fh:
        fh.write(export_move(move))
    build_preview(move)
    print("warnings:", warnings or "none")
    for i, st in enumerate(STRIKES):
        W = world_at(move, st)
        tip = (Ry(yaw_at(st)) @ W["Sword"] @ T(0, BLADE_TIP, 0)).translation
        print(f"HIT{i + 1} t={st}: tip (roblox) {tuple(round(v, 2) for v in tip)}  radius {math.hypot(tip.x, tip.z):.2f}")


run()
