"""Shared helpers for the Stormcaller Bow skill animations (preview in Blender + export to SwordMoves).

Usage inside a move script (run in Blender):
    exec(open(os.path.join(REPO, "Assets/Blender/scripts/bow_anim_common.py"), encoding="utf-8").read())
    run_bow_move(MoveSpec(...))

Same rig / FK / playback as the greatsword scripts (sword_combo.py via skill_anim_common.py), but:
  - the bow is held in the LEFT hand: bow pivot = LeftHand * T(0,-0.45,0) * Rx(-90) (CombatService.mountWeapon,
    Assets.Weapons.Bow has no GripOffset attribute). Bow local: +Y = upper limb, -Z = aim (string at +Z 0.83).
  - a key places the bow by "bow": (grip point, aim direction, up direction) -> left arm IK + wrist,
    and the drawing hand by "draw": point (right hand IK, roblox character space), optional "rpole"/"lpole".
    "left"/"right" FK dicts still override.  {"t", "fk": BOW_STANCE_KEY} = rest stance.
Roblox character space: +X right, +Y up, -Z forward, 1 unit = 1 stud. Shoulders at y ~0.69, head ~1.4.
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "skill_anim_common.py"), encoding="utf-8").read())

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

BOW_OUT_DIR = os.path.join(REPO, "Assets", "Blender", "BowSkills")
BOW_GRIP = T(0, -0.45, 0) @ Rx(-90)  # LeftHand -> bow pivot
STRING_Z = 0.828
# Assets.Weapons.Bow (measured in Studio): limbs 4.9 tall, curving back from the handle (z 0) to the tips at the
# string (z 0.83); string straight at z 0.83. The preview builds the curved limbs from short segments.
BOW_PARTS = [("Handle", (0.17, 0.5, 0.18), T(0, 0, 0), (0.3, 0.18, 0.12)),
             ("Crystal", (0.14, 0.28, 0.19), T(0, 0.345, -0.138), (0.45, 0.9, 1.0)),
             ("String", (0.03, 4.2, 0.03), T(0, 0, STRING_Z), (0.85, 0.95, 1.0))]
_N = 6
for _side in (1, -1):
    for _i in range(_N):
        _y0, _y1 = 0.25 + 2.2 * _i / _N, 0.25 + 2.2 * (_i + 1) / _N
        _z0, _z1 = STRING_Z * (_y0 / 2.45) ** 2, STRING_Z * (_y1 / 2.45) ** 2
        _ang = math.degrees(math.atan2(_z1 - _z0, _y1 - _y0))
        BOW_PARTS.append((f"Limb{_side}_{_i}", (0.22, math.hypot(_y1 - _y0, _z1 - _z0) + 0.04, 0.16),
                          T(0, _side * (_y0 + _y1) / 2, (_z0 + _z1) / 2) @ Rx(_side * _ang), (0.2, 0.3, 0.6)))

BOW_STANCE = {  # = SwordMoves BOW_STANCE (relaxed: bow low in front)
    "Waist": A(0, -10, 0),
    "LeftShoulder": A(38, 0, -6), "LeftElbow": A(28, 0, 0), "LeftWrist": I4.copy(),
    "RightShoulder": A(14, 0, 8), "RightElbow": A(18, 0, 0), "RightWrist": I4.copy(),
}
BOW_LEGS_REST = {j: I4.copy() for j in ("Root", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee",
                                         "LeftAnkle")}
BOW_STANCE_KEY = dict(BOW_STANCE, **BOW_LEGS_REST)


def bow_frame(grip, aim, up):
    z = -Vector(aim).normalized()
    y = Vector(up)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(grip)
    return m


def solve_bow_key(k, label):
    if "fk" in k:
        return dict(k["fk"])
    tr = {}
    rp, rr = k["root"]
    tr["Root"] = T(*rp) @ A(*rr)
    tr["Waist"] = A(*k["waist"])
    W = fk(tr)
    # legs: same foot IK as the sword moves (keys without "rf"/"lf" give the leg joints in FK via "left")
    for side, sx, key in (("Right", 1, "rf"), ("Left", -1, "lf")):
        if key not in k:
            continue
        fx, fz, yaw, lift = k[key]
        foot = T(fx, GROUND_Y + FOOT_HALF + lift, fz) @ Ry(yaw)
        target = (foot @ T(0, 0.092, 0)).translation
        pole = Ry(yaw).to_3x3() @ Vector((0, 0, -1))
        S, K, ok, d = solve_chain(W["LowerTorso"], (sx * 0.35, -0.18, 0), (0, 0.379, 0), (0, -0.361, 0),
                                  (0, 0.341, 0), (0, -0.492, 0), target, pole, -1)
        if not ok:
            warnings.append(f"{label}: {side} foot out of reach ({d:.2f})")
        tr[side + "Hip"], tr[side + "Knee"] = S, K
        W = fk(tr)
        tr[side + "Ankle"] = rot_only((W[side + "LowerLeg"] @ T(0, -0.492, 0)).inverted() @ foot @ T(0, 0.092, 0))
    # bow arm (left): hand placed so the bow sits at grip, aiming along aim, upper limb toward up
    if "bow" in k:
        grip, aim, up = k["bow"]
        piv = bow_frame(grip, aim, up)
        hand = piv @ BOW_GRIP.inverted()
        target = (hand @ T(0, 0.113, 0)).translation
        S, E, ok, d = solve_chain(W["UpperTorso"], (-0.7, 0.507, 0), (0.35, 0.355, 0), (0, -0.301, 0),
                                  (0, 0.233, 0), (0, -0.451, 0), target, k.get("lpole", (-0.6, -1, 0.3)), 1)
        if not ok:
            warnings.append(f"{label}: bow hand out of reach ({d:.2f})")
        tr["LeftShoulder"], tr["LeftElbow"] = S, E
        W = fk(tr)
        tr["LeftWrist"] = rot_only((W["LeftLowerArm"] @ T(0, -0.451, 0)).inverted() @ hand @ T(0, 0.113, 0))
    # drawing arm (right): hand centre at the draw point
    if "draw" in k:
        target = Vector(k["draw"])
        S, E, ok, d = solve_chain(W["UpperTorso"], (0.7, 0.507, 0), (-0.35, 0.355, 0), (0, -0.301, 0),
                                  (0, 0.233, 0), (0, -0.451 - 0.113, 0), target, k.get("rpole", (1, 0, 0.6)), 1)
        if not ok:
            warnings.append(f"{label}: draw hand out of reach ({d:.2f})")
        tr["RightShoulder"], tr["RightElbow"] = S, E
        tr["RightWrist"] = I4.copy()
    for j, m in k.get("left", {}).items():
        tr[j] = m.copy()
    for j, m in k.get("right", {}).items():
        tr[j] = m.copy()
    for j, m in BOW_STANCE.items():
        tr.setdefault(j, m.copy())
    for j, m in BOW_LEGS_REST.items():
        tr.setdefault(j, m.copy())
    return tr


def head_of(k):
    """Head matrix (character space) for a key's body (root / waist / Neck in k["left"]) - arms ignored.
    NOTE signs: root / waist X rotation + = lean BACK, - = lean forward; Neck X + = look UP."""
    tr = {"Root": T(*k["root"][0]) @ A(*k["root"][1]), "Waist": A(*k["waist"])}
    if "Neck" in k.get("left", {}):
        tr["Neck"] = k["left"]["Neck"]
    return fk(tr)["Head"]


def chin_of(k):
    return (head_of(k) @ T(0, -0.3, -0.5)).translation


def check_draw(spec, move):
    """at every key with a bow + draw: how far the drawing hand is from the bow string (should be < ~0.4)"""
    for i, (k, mk) in enumerate(zip(spec.keys, move["Keys"])):
        if "bow" not in k or "draw" not in k:
            continue
        W = fk(mk["pose"])
        bw = W["LeftHand"] @ BOW_GRIP
        s = (bw @ T(0, 0, STRING_Z)).translation
        hand = W["RightHand"].translation
        aim = -(bw.to_3x3().col[2])
        behind = (hand - s).dot(aim)  # < 0 = behind the string (drawn back), along the arrow line
        lateral = ((hand - s) - aim * behind).length
        print(f"  key {i} t={k['t']}: hand {behind:+.2f} along arrow, {lateral:.2f} off the arrow line")


def build_bow_move(spec):
    warnings.clear()
    keys = []
    for i, k in enumerate(spec.keys):
        keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": 0, "pose": solve_bow_key(k, f"{spec.name}[{i}]")})
    return {"Strike": spec.strikes[0] if spec.strikes else 0, "Keys": keys}


def bow_world_at(move, t):
    tr, _ = pose_at(move, t)
    W = fk(tr)
    W["Bow"] = W["LeftHand"] @ BOW_GRIP
    return W


BOW_JOINTS = ["Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow",
              "LeftWrist", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"]


def export_bow_move(spec, move):
    lines = [f"\t-- ===== generated by Assets/Blender/scripts/ ({spec.title}) ====="]
    lines.append(f"\t{spec.name} = {{")
    lines.append(f"\t\tStrike = {spec.strikes[0] if spec.strikes else 0},")
    if len(spec.strikes) > 1:
        lines.append("\t\tStrikes = { " + ", ".join(str(s) for s in spec.strikes) + " },")
    if spec.travel:
        lines.append(f"\t\tTravel = {lua_curve(spec.travel)}, -- studs forward")
    if spec.lift:
        lines.append(f"\t\tLift = {lua_curve(spec.lift)}, -- studs up")
    if spec.yaw:
        lines.append(f"\t\tSpin = {lua_curve(spec.yaw, 'deg')}, -- body yaw, + = turn left")
    for extra in spec.extra_lua:
        lines.append("\t\t" + extra)
    lines.append("\t\tKeys = {")
    for k in move["Keys"]:
        head = f"\t\t\t{{ t = {round(k['t'], 3)}"
        if k["ease"]:
            head += f", ease = \"{k['ease']}\""
        head += ", twoHand = 0"
        body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in BOW_JOINTS if j in k["pose"])
        lines.append(head + ", pose = { " + body + " } },")
    lines.append("\t\t},")
    lines.append("\t},")
    return "\n".join(lines) + "\n"


def build_bow_preview(spec, move, shots=()):
    """shots: list of (t, fn(body, W) -> list of (origin, dir)) arrows drawn as thin lines at release moments"""
    scn = bpy.data.scenes.get(spec.scene)
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new(spec.scene)
    bpy.context.window.scene = scn
    scn.render.fps = FPS
    coll = scn.collection
    pre = spec.scene[:3] + "_"

    skin = make_mat("SC_Skin", (0.95, 0.78, 0.6))
    shirt = make_mat("BW_Shirt", (0.15, 0.45, 0.3))
    pants = make_mat("SC_Pants", (0.2, 0.2, 0.25))
    mats = {"Head": skin, "UpperTorso": shirt, "LowerTorso": pants}
    parts = {}
    for p, size in SIZES.items():
        if p == "HRP":
            continue
        m = mats.get(p) or (skin if "Hand" in p else shirt if "Arm" in p else pants)
        parts[p] = make_box(pre + p, size, m, coll)
    bow_objs = []
    for nm, size, off, rgb in BOW_PARTS:
        ob = make_box(pre + "Bow" + nm, size, make_mat("BW_" + nm, rgb), coll)
        bow_objs.append((ob, off))
    arrow = make_box(pre + "Arrow", (0.08, 0.08, 2.6), make_mat("BW_Arrow", (0.55, 0.9, 1.0)), coll)

    me = bpy.data.meshes.new(pre + "Ground")
    me.from_pydata([(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(make_mat("SC_Grass", (0.3, 0.5, 0.25)))
    coll.objects.link(bpy.data.objects.new(pre + "Ground", me))
    front = make_box(pre + "FrontMarker", (0.3, 0.05, 2.0), make_mat("PS_Front", (1, 0.85, 0.1)), coll)
    front.matrix_world = to_bl(T(0, GROUND_Y + 0.03, -3.0))

    sun = bpy.data.objects.new(pre + "Sun", bpy.data.lights.new(pre + "Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new(pre + "World")

    nframes = int(round(spec.preview_end * FPS))
    for f in range(nframes + 1):
        t = f / FPS
        tm = min(t, spec.end)
        W = bow_world_at(move, tm)
        body = body_at(spec, tm)
        for p, ob in parts.items():
            _anim(ob, body @ W[p], f)
        bw = body @ W["Bow"]
        for ob, off in bow_objs:
            _anim(ob, bw @ off, f)
        # nocked arrow: from the drawing hand to the bow, hidden far below when the right hand is away
        hand = (body @ W["RightHand"]).translation
        nock = bw @ T(0, 0, STRING_Z)
        aimv = -(bw.to_3x3().col[2])
        d_hand = (hand - nock.translation).length
        if d_hand < 1.0 or (hand - bw.translation).dot(aimv) < -0.4:
            back = hand if d_hand < 1.6 else nock.translation
            mid = back + aimv * 1.2
            m = bow_frame(mid, aimv, bw.to_3x3().col[1])
            _anim(arrow, m, f)
        else:
            _anim(arrow, T(0, -50, 0), f)

    # arrows fired at the release moments (static lines so the spread can be judged)
    for i, (ts, fn) in enumerate(shots):
        W = bow_world_at(move, ts)
        body = body_at(spec, ts)
        for j, (o, dvec) in enumerate(fn(body, W)):
            m = bow_frame(o + dvec * 4, dvec, (0, 1, 0) if abs(dvec.y) < 0.9 else (0, 0, 1))
            ob = make_box(f"{pre}Shot{i}_{j}", (0.06, 0.06, 7.0), make_mat("BW_Shot", (0.3, 0.75, 1.0)), coll)
            ob.matrix_world = to_bl(m)

    scn.timeline_markers.clear()
    for i, st in enumerate(spec.strikes):
        scn.timeline_markers.new(f"SHOT{i + 1}" if len(spec.strikes) > 1 else "SHOT", frame=int(round(st * FPS)))
    for name, t in spec.markers:
        scn.timeline_markers.new(name, frame=int(round(t * FPS)))

    loc, look, lens = spec.camera
    cam = bpy.data.objects.new(pre + "Camera", bpy.data.cameras.new(pre + "Camera"))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scn.camera = cam
    scn.frame_start, scn.frame_end = 0, nframes
    scn.frame_set(0)
    return scn


def run_bow_move(spec, shots=()):
    move = build_bow_move(spec)
    os.makedirs(BOW_OUT_DIR, exist_ok=True)
    out = os.path.join(BOW_OUT_DIR, spec.name[0].lower() + spec.name[1:] + "_move.lua")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(export_bow_move(spec, move))
    build_bow_preview(spec, move, shots)
    print(spec.name, "warnings:", warnings or "none")
    check_draw(spec, move)
    return move
