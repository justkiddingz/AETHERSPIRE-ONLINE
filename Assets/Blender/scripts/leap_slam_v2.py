"""Leap Slam v2 (Ember Greatsword skill 3): author -> preview in Blender -> export to Roblox.

Run inside Blender:
    import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
    exec(open(r"<repo>/Assets/Blender/scripts/leap_slam_v2.py").read())

User 2026-12-01: rush to the target first (up to 20 studs, tune later), then smash.
  1) crouch, lean in
  2) RUSH low along the ground, sword trailing behind on the right, left arm swept back
  3) short LEAP near the target, sword swung up over the head with both hands
  4) PLUNGE: the blade is driven tip-first into the ground in front, deep crouch -> lava erupts all around

The body travel (forward distance) and lift (height) are curves for the HumanoidRootPart, the same way the
game moves the character (client-side root velocity). Joint keys are relative to the moving body.
Reuses the rig, IK and playback helpers of sword_combo.py (Roblox character space: +X right, +Y up, -Z forward).

Outputs:
  - Blender scene "LeapSlamV2": mannequin + Ember Greatsword, 60 fps, markers, tip trail, target dummy at
    RUSH_DIST studs and a ring of radius SLAM_RADIUS around the impact.
  - Assets/Blender/SwordCombo/leap_slam_v2_move.lua: the SwordMoves entry (+ Travel / Lift curves).
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SC_NO_RUN = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sword_combo.py"), encoding="utf-8").read())

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

OUT_FILE = os.path.join(REPO, "Assets", "Blender", "SwordCombo", "leap_slam_v2_move.lua")
MOVE_NAME = "LeapSlamRush"

RUSH_DIST = 20  # studs (max; in game: distance to the target, capped)
SLAM_RADIUS = 8  # Config LeapSlam.Radius
STRIKE = 0.66  # blade hits the ground (= HitDelay)
END = 1.1

# HumanoidRootPart curves (seconds, studs). Travel = forward distance, Lift = height above the ground.
# user 2026-12-01: only a short ground slide (~5 studs), then a HIGH leap (~5 studs) over the rest of the way
TRAVEL = [(0.0, 0.0), (0.08, 0.0), (0.22, 5.0), (0.26, 6.0), (0.62, RUSH_DIST - 2.5), (END, RUSH_DIST - 2.5)]  # stops short of the target
LIFT_CURVE = [(0.0, 0.0), (0.24, 0.0), (0.30, 2.6), (0.36, 4.3), (0.43, 5.0), (0.50, 4.6), (0.56, 3.4),
              (0.62, 1.4), (0.66, 0.0), (END, 0.0)]

SWEPT_BACK = {"LeftShoulder": A(-50, 0, -20), "LeftElbow": A(15, 0, 0)}  # left arm thrown back in the rush
TRAIL_SWORD = {"grip": (0.85, -0.85, -0.25), "tip": (0.25, -0.15, 0.95), "edge": (0.0, 1.0, 0.0), "twoHand": 0}

MOVE_SRC = {"Strike": STRIKE, "Keys": [
    {"t": 0.0, "fk": STANCE_KEY},
    # 1) crouch and lean in, sword pulled back low on the right
    {"t": 0.08, "ease": "out", "root": ((0, -0.45, 0.1), (-15, -10, 0)), "waist": (-10, -10, 0),
     "rf": (0.45, 0.3, -10, 0), "lf": (-0.45, -0.3, 10, 0),
     "grip": (0.8, -0.6, 0.6), "tip": (0.35, -0.15, 0.92), "edge": (0.0, 1.0, 0.0), "twoHand": 0},
    # 2) short slide: legs together, strong forward lean (like the Q dash), sword trailing behind
    {"t": 0.13, "ease": "out", "root": ((0, -0.35, -0.2), (-28, 0, 0)), "waist": (-12, 0, 0),
     "rf": (0.3, 0.2, 0, 0.05), "lf": (-0.3, 0.1, 0, 0.05), "left": SWEPT_BACK, **TRAIL_SWORD},
    {"t": 0.21, "ease": "linear", "root": ((0, -0.4, -0.2), (-28, 0, 0)), "waist": (-12, 0, 0),
     "rf": (0.3, 0.2, 0, 0.05), "lf": (-0.3, 0.1, 0, 0.05), "left": SWEPT_BACK, **TRAIL_SWORD},
    # take-off: sink and spring, sword starts coming up
    {"t": 0.26, "ease": "in", "root": ((0, -0.5, -0.1), (-12, 0, 0)), "waist": (-4, 0, 0),
     "rf": (0.38, 0.35, 0, 0.1), "lf": (-0.38, 0.25, 0, 0.15),
     "grip": (0.6, 0.3, -0.6), "tip": (0.2, 0.75, 0.6), "edge": (0.0, 0.6, -0.8), "twoHand": 0.5},
    # 3) top of the leap: knees tucked, sword raised over the head with both hands (blade pointing back)
    {"t": 0.43, "ease": "out", "root": ((0, 0.1, -0.1), (10, 0, 0)), "waist": (10, 0, 0),
     "rf": (0.4, 0.3, 0, 0.75), "lf": (-0.4, -0.1, 0, 0.65),
     "grip": (0.15, 1.6, 0.1), "tip": (0.0, 0.5, 0.87), "edge": (0.0, 0.87, -0.5)},
    {"t": 0.52, "ease": "linear", "root": ((0, 0.12, -0.1), (12, 0, 0)), "waist": (12, 0, 0),
     "rf": (0.4, 0.3, 0, 0.75), "lf": (-0.4, -0.1, 0, 0.65),
     "grip": (0.15, 1.65, 0.2), "tip": (0.0, 0.42, 0.9), "edge": (0.0, 0.9, -0.42)},
    # coming down: blade swings over the top
    {"t": 0.60, "ease": "in", "root": ((0, -0.2, -0.2), (-8, 0, 0)), "waist": (-6, 0, 0),
     "rf": (0.45, 0.2, -10, 0.25), "lf": (-0.45, -0.4, 10, 0.2),
     "grip": (0.1, 0.9, -1.0), "tip": (0.0, 0.3, -0.95), "edge": (0.0, -0.95, -0.3)},
    # 4) STRIKE: blade plunged tip-first into the ground in front, wide deep crouch
    {"t": STRIKE, "ease": "in", "root": ((0, -0.9, -0.3), (-20, 0, 0)), "waist": (-15, 0, 0),
     "rf": (0.55, 0.3, -15, 0), "lf": (-0.55, -0.6, 15, 0),
     "grip": (0.05, 0.05, -1.45), "tip": (0.0, -0.97, -0.25), "edge": (0.0, -0.25, 0.97)},
    {"t": 0.86, "ease": "linear", "root": ((0, -0.88, -0.3), (-19, 0, 0)), "waist": (-14, 0, 0),
     "rf": (0.55, 0.3, -15, 0), "lf": (-0.55, -0.6, 15, 0),
     "grip": (0.05, 0.07, -1.43), "tip": (0.0, -0.97, -0.25), "edge": (0.0, -0.25, 0.97)},
    {"t": END, "ease": "inout", "fk": STANCE_KEY},
]}


def curve_at(curve, t):
    for (t0, a0), (t1, a1) in zip(curve, curve[1:]):
        if t <= t1:
            return a0 if t1 <= t0 else a0 + (a1 - a0) * (t - t0) / (t1 - t0)
    return curve[-1][1]


def build_move():
    warnings.clear()
    keys = []
    for i, k in enumerate(MOVE_SRC["Keys"]):
        pose = solve_key(k, f"{MOVE_NAME}[{i}]")
        pose.update({j: m.copy() for j, m in k.get("left", {}).items()})
        keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": k.get("twoHand", 1), "pose": pose})
    return {"Strike": STRIKE, "Keys": keys}


def export_move(move):
    fmt = lambda c: "{ " + ", ".join(f"{{ t = {t}, v = {round(v, 2)} }}" for t, v in c) + " }"  # noqa: E731
    lines = ["\t-- ===== generated by Assets/Blender/scripts/leap_slam_v2.py (Leap Slam: rush + leap + plunge) ====="]
    lines.append(f"\t{MOVE_NAME} = {{")
    lines.append(f"\t\tStrike = {STRIKE},")
    lines.append(f"\t\tTravel = {fmt(TRAVEL)}, -- studs forward (for {RUSH_DIST} studs; scale to the real distance)")
    lines.append(f"\t\tLift = {fmt(LIFT_CURVE)}, -- studs above the ground")
    lines.append("\t\tKeys = {")
    for k, ks in zip(move["Keys"], MOVE_SRC["Keys"]):
        head = f"\t\t\t{{ t = {round(k['t'], 3)}"
        if k["ease"]:
            head += f", ease = \"{k['ease']}\""
        th = ks.get("twoHand", 1)
        if th != 1:
            head += f", twoHand = {th}"
        if "fk" in ks:
            lines.append(head + ", pose = STANCE_LEGS },")
            continue
        body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in JOINT_ORDER if j in k["pose"])
        lines.append(head + ", pose = { " + body + " } },")
    lines.append("\t\t},")
    lines.append("\t},")
    return "\n".join(lines) + "\n"


def build_preview(move):
    scn = bpy.data.scenes.get("LeapSlamV2")
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new("LeapSlamV2")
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
        parts[p] = make_box("LS_" + p, size, m, coll)
    sword_objs = [make_box("LS_Sword" + nm, size, make_mat("SC_" + nm, rgb), coll, offset=(0, 0, y))
                  for nm, size, y, rgb in SWORD_PARTS]

    me = bpy.data.meshes.new("LS_Ground")
    me.from_pydata([(-12, -32, 0), (12, -32, 0), (12, 6, 0), (-12, 6, 0)], [], [(0, 1, 2, 3)])  # front = -Y
    me.materials.append(make_mat("SC_Grass", (0.3, 0.5, 0.25)))
    coll.objects.link(bpy.data.objects.new("LS_Ground", me))
    # target dummy (straw colour) standing where the rush ends
    dummy = make_box("LS_TargetDummy", (2, 5, 1.2), make_mat("LS_Straw", (0.85, 0.7, 0.35)), coll)
    dummy.matrix_world = to_bl(T(0, GROUND_Y + 2.5, -(RUSH_DIST + 1.5)))
    # impact ring (radius SLAM_RADIUS) around the landing spot
    impact_z = -(TRAVEL[-1][1] + 1.5)
    ring = bpy.data.curves.new("LS_ImpactRing", "CURVE")
    ring.dimensions = "3D"
    ring.bevel_depth = 0.06
    sp = ring.splines.new("POLY")
    n = 48
    sp.points.add(n)
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        v = to_bl(T(SLAM_RADIUS * math.cos(a), GROUND_Y + 0.05, impact_z + SLAM_RADIUS * math.sin(a))).translation
        sp.points[i].co = (*v, 1)
    ring.materials.append(make_mat("LS_RingMat", (1, 0.3, 0.05)))
    coll.objects.link(bpy.data.objects.new("LS_ImpactRing", ring))

    sun = bpy.data.objects.new("LS_Sun", bpy.data.lights.new("LS_Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new("LS_World")

    nframes = int(round(END * FPS))
    trail = []
    for f in range(nframes + 1):
        t = f / FPS
        W = world_at(move, t)
        body = T(0, curve_at(LIFT_CURVE, t), -curve_at(TRAVEL, t))
        for p, ob in parts.items():
            ob.matrix_world = to_bl(body @ W[p])
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        sw = body @ W["Sword"]
        for ob in sword_objs:
            ob.matrix_world = to_bl(sw)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        trail.append(to_bl(sw @ T(0, BLADE_TIP, 0)).translation.copy())
    scn.timeline_markers.clear()
    for name, t in (("SLIDE", 0.08), ("LEAP", 0.24), ("STRIKE", STRIKE)):
        scn.timeline_markers.new(name, frame=int(round(t * FPS)))
    cu = bpy.data.curves.new("LS_TipTrail", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.03
    sp = cu.splines.new("POLY")
    sp.points.add(len(trail) - 1)
    for p, v in zip(sp.points, trail):
        p.co = (*v, 1)
    cu.materials.append(make_mat("PS_TrailMat", (1, 0.35, 0.05)))
    coll.objects.link(bpy.data.objects.new("LS_TipTrail", cu))

    cam = bpy.data.objects.new("LS_Camera", bpy.data.cameras.new("LS_Camera"))
    coll.objects.link(cam)
    cam.location = (16.0, -2.0, 8.5)
    cam.rotation_euler = (Vector((0, -11.0, 3.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 26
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
    W = world_at(move, STRIKE)
    tip = (W["Sword"] @ T(0, BLADE_TIP, 0)).translation
    print(f"STRIKE t={STRIKE}: tip (body space) {tuple(round(v, 2) for v in tip)}  depth below ground "
          f"{GROUND_Y - tip.y:.2f}")


run()
