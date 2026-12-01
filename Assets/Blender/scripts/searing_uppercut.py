"""Searing Uppercut (Ember Greatsword single-target control): author -> preview in Blender -> export to Roblox.

Run inside Blender:
    import os; os.environ["AETHERSPIRE_REPO"] = r"<repo>"
    exec(open(r"<repo>/Assets/Blender/scripts/searing_uppercut.py").read())

Crouch all the way down with the blade tip low in front, then explode straight UP: a vertical rising cut that
lifts the player off the ground with it and launches the target into the air (stun 1.2 s).
Different from Cinder Cleave's diagonal rising cut: this one is vertical, starts from a deep crouch and
carries the whole body up.

The preview also shows the VICTIM reaction (user 2026-12-01: hit reactions are needed): the straw target
flies up spinning, drops back, bounces and wobbles while stunned. In game this becomes the generic "Launched"
reaction in MonsterVisualClient (LAUNCH_* values below).

Reuses the rig, IK and playback helpers of sword_combo.py (Roblox character space: +X right, +Y up, -Z forward).

Outputs:
  - Blender scene "SearingUppercut": mannequin + greatsword, launched target dummy, STRIKE marker, tip trail.
  - Assets/Blender/SwordCombo/searing_uppercut_move.lua: the SwordMoves entry (+ Lift curve + Launch values).
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SC_NO_RUN = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "sword_combo.py"), encoding="utf-8").read())

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

OUT_FILE = os.path.join(REPO, "Assets", "Blender", "SwordCombo", "searing_uppercut_move.lua")
MOVE_NAME = "SearingUppercut"
STRIKE = 0.22  # blade hits the target on the way up -> launch + stun
END = 0.85
PREVIEW_END = 1.8  # keep playing to show the victim landing and the stun
TARGET_DIST = 4.5

# player's HumanoidRootPart height (studs): carried up with the cut
LIFT_CURVE = [(0.0, 0.0), (0.18, 0.0), (0.26, 1.0), (0.34, 1.6), (0.42, 1.0), (0.50, 0.0), (END, 0.0)]

# victim reaction ("Launched"): height curve + spin, then stunned wobble until STUN_END
LAUNCH_HEIGHT = 5.0  # studs
LAUNCH_UP = 0.38  # seconds rising
LAUNCH_DOWN = 0.30  # seconds falling
LAUNCH_SPINS = 1.0  # backward flips while airborne
STUN = 1.2  # seconds of stun from the hit (Config StunDuration)

MOVE_SRC = {"Strike": STRIKE, "Keys": [
    {"t": 0.0, "fk": STANCE_KEY},
    # 1) deep crouch, blade low in front, tip just above the ground, edge facing up
    {"t": 0.12, "ease": "out", "root": ((0, -0.85, 0.1), (-15, -5, 0)), "waist": (-15, -5, 0),
     "rf": (0.5, 0.3, -15, 0), "lf": (-0.5, -0.4, 10, 0),
     "grip": (0.2, -0.6, -1.0), "tip": (0.0, -0.45, -0.89), "edge": (0.0, 0.89, -0.45)},
    # 2) STRIKE: explode up, the blade rises vertically through the target
    {"t": STRIKE, "ease": "in", "root": ((0, 0.1, -0.3), (4, -5, 0)), "waist": (6, -5, 0),
     "rf": (0.45, 0.15, -10, 0.25), "lf": (-0.45, -0.3, 10, 0.3),
     "grip": (0.3, 1.0, -0.75), "tip": (0.0, 0.95, -0.3), "edge": (0.0, 0.3, 0.95)},
    # 3) apex: carried off the ground, sword straight up overhead, legs trailing
    {"t": 0.34, "ease": "out", "root": ((0, 0.25, -0.15), (10, -5, 0)), "waist": (10, -5, 0),
     "rf": (0.4, 0.25, 0, 0.55), "lf": (-0.4, -0.15, 0, 0.45),
     "grip": (0.35, 1.75, 0.0), "tip": (0.0, 1.0, 0.1), "edge": (0.0, -0.1, 1.0)},
    # 4) land: knees bend, sword brought down to rest over the right shoulder
    {"t": 0.52, "ease": "in", "root": ((0, -0.5, -0.1), (-6, -12, 0)), "waist": (-6, -12, 0),
     "rf": (0.45, 0.2, -10, 0), "lf": (-0.45, -0.3, 10, 0),
     "grip": (0.45, 0.55, -0.7), "tip": (0.2, 0.9, 0.35), "edge": (0.0, 0.35, -0.9)},
    {"t": END, "ease": "inout", "fk": STANCE_KEY},
]}


def curve_at(curve, t):
    for (t0, a0), (t1, a1) in zip(curve, curve[1:]):
        if t <= t1:
            return a0 if t1 <= t0 else a0 + (a1 - a0) * (t - t0) / (t1 - t0)
    return curve[-1][1]


def victim_at(t):
    """Target dummy CENTRE transform (relative to its base on the ground) for the Launched reaction.
    It flips around its own middle (2.5 studs up), not around its feet."""
    if t < STRIKE:
        return T(0, 2.5, 0)
    a = t - STRIKE
    air = LAUNCH_UP + LAUNCH_DOWN
    if a <= LAUNCH_UP:  # rising, slowing down
        u = a / LAUNCH_UP
        h = LAUNCH_HEIGHT * (1 - (1 - u) ** 2)
    elif a <= air:  # falling, speeding up
        u = (a - LAUNCH_UP) / LAUNCH_DOWN
        h = LAUNCH_HEIGHT * (1 - u * u)
    else:  # small bounce, then stunned wobble
        b = a - air
        h = max(0.0, 0.6 * math.sin(math.pi * min(b / 0.18, 1.0))) if b < 0.18 else 0.0
    spin = -360 * LAUNCH_SPINS * min(a / air, 1.0)  # flips backward (away from the player)
    wobble = 0.0
    if a > air + 0.18 and a < STUN:
        wobble = 8 * math.sin((a - air) * 18)  # dizzy sway
    # pushed back a little while airborne
    back = -1.5 * min(a / air, 1.0)
    return T(0, h + 2.5, back) @ Rx(spin) @ Rz(wobble)


def build_move():
    warnings.clear()
    keys = []
    for i, k in enumerate(MOVE_SRC["Keys"]):
        pose = solve_key(k, f"{MOVE_NAME}[{i}]")
        keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": k.get("twoHand", 1), "pose": pose})
    return {"Strike": STRIKE, "Keys": keys}


def export_move(move):
    fmt = lambda c: "{ " + ", ".join(f"{{ t = {t}, v = {round(v, 2)} }}" for t, v in c) + " }"  # noqa: E731
    lines = ["\t-- ===== generated by Assets/Blender/scripts/searing_uppercut.py (vertical rising cut, launch) ====="]
    lines.append(f"\t{MOVE_NAME} = {{")
    lines.append(f"\t\tStrike = {STRIKE},")
    lines.append(f"\t\tLift = {fmt(LIFT_CURVE)}, -- player rises with the cut (studs)")
    lines.append(f"\t\tLaunch = {{ Height = {LAUNCH_HEIGHT}, Up = {LAUNCH_UP}, Down = {LAUNCH_DOWN}, "
                 f"Spins = {LAUNCH_SPINS}, Stun = {STUN} }}, -- victim reaction")
    lines.append("\t\tKeys = {")
    for k, ks in zip(move["Keys"], MOVE_SRC["Keys"]):
        head = f"\t\t\t{{ t = {round(k['t'], 3)}"
        if k["ease"]:
            head += f", ease = \"{k['ease']}\""
        if "fk" in ks:
            lines.append(head + ", pose = STANCE_LEGS },")
            continue
        body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in JOINT_ORDER if j in k["pose"])
        lines.append(head + ", pose = { " + body + " } },")
    lines.append("\t\t},")
    lines.append("\t},")
    return "\n".join(lines) + "\n"


def build_preview(move):
    scn = bpy.data.scenes.get("SearingUppercut")
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new("SearingUppercut")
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
        parts[p] = make_box("SU_" + p, size, m, coll)
    sword_objs = [make_box("SU_Sword" + nm, size, make_mat("SC_" + nm, rgb), coll, offset=(0, 0, y))
                  for nm, size, y, rgb in SWORD_PARTS]

    me = bpy.data.meshes.new("SU_Ground")
    me.from_pydata([(-8, -14, 0), (8, -14, 0), (8, 6, 0), (-8, 6, 0)], [], [(0, 1, 2, 3)])  # front = -Y
    me.materials.append(make_mat("SC_Grass", (0.3, 0.5, 0.25)))
    coll.objects.link(bpy.data.objects.new("SU_Ground", me))
    # straw target: pivot at its feet so it flips around its middle via the offset
    dummy = make_box("SU_TargetDummy", (2, 5, 1.2), make_mat("LS_Straw", (0.85, 0.7, 0.35)), coll)
    # stun stars (small yellow box) over the dummy's head while stunned
    star = make_box("SU_StunStars", (0.9, 0.25, 0.9), make_mat("SU_Star", (1, 0.9, 0.1)), coll)

    sun = bpy.data.objects.new("SU_Sun", bpy.data.lights.new("SU_Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new("SU_World")

    nframes = int(round(PREVIEW_END * FPS))
    trail = []
    base = T(0, GROUND_Y, -TARGET_DIST)
    for f in range(nframes + 1):
        t = f / FPS
        tm = min(t, END)
        W = world_at(move, tm)
        body = T(0, curve_at(LIFT_CURVE, tm), 0)
        for p, ob in parts.items():
            ob.matrix_world = to_bl(body @ W[p])
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        sw = body @ W["Sword"]
        for ob in sword_objs:
            ob.matrix_world = to_bl(sw)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        if t <= END:
            trail.append(to_bl(sw @ T(0, BLADE_TIP, 0)).translation.copy())
        v = base @ victim_at(t)
        dummy.matrix_world = to_bl(v)
        dummy.keyframe_insert("location", frame=f)
        dummy.keyframe_insert("rotation_quaternion", frame=f)
        stunned = STRIKE + LAUNCH_UP + LAUNCH_DOWN + 0.18 <= t <= STRIKE + STUN + 0.3
        st = base @ T(0, 5.6, 0) @ Ry(t * 400) if stunned else T(0, -20, 0)
        star.matrix_world = to_bl(st)
        star.keyframe_insert("location", frame=f)
        star.keyframe_insert("rotation_quaternion", frame=f)

    scn.timeline_markers.clear()
    scn.timeline_markers.new("STRIKE", frame=int(round(STRIKE * FPS)))
    scn.timeline_markers.new("TARGET_LANDS", frame=int(round((STRIKE + LAUNCH_UP + LAUNCH_DOWN) * FPS)))
    scn.timeline_markers.new("STUN_ENDS", frame=int(round((STRIKE + STUN) * FPS)))
    cu = bpy.data.curves.new("SU_TipTrail", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.03
    sp = cu.splines.new("POLY")
    sp.points.add(len(trail) - 1)
    for p, vv in zip(sp.points, trail):
        p.co = (*vv, 1)
    cu.materials.append(make_mat("PS_TrailMat", (1, 0.35, 0.05)))
    coll.objects.link(bpy.data.objects.new("SU_TipTrail", cu))

    cam = bpy.data.objects.new("SU_Camera", bpy.data.cameras.new("SU_Camera"))
    coll.objects.link(cam)
    cam.location = (11.0, 1.5, 6.0)
    cam.rotation_euler = (Vector((0, -2.5, 3.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28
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
    for t in (0.12, STRIKE):
        W = world_at(move, t)
        tip = (W["Sword"] @ T(0, BLADE_TIP, 0)).translation
        print(f"t={t}: tip {tuple(round(v, 2) for v in tip)}  above ground {tip.y - GROUND_Y:.2f}")


run()
