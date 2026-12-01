"""Shared helpers for the Galewind Spear animations (preview in Blender + export to SwordMoves).

Usage inside a move script (run in Blender):
    exec(open(os.path.join(REPO, "Assets/Blender/scripts/spear_anim_common.py"), encoding="utf-8").read())

Same rig / FK / playback as the greatsword + bow scripts (sword_combo.py via skill_anim_common.py), but:
  - the spear is mounted in the RIGHT hand like the sword: spear pivot = RightHand * T(0,-0.45,0) * Rx(-90)
    (CombatService.mountWeapon). Spear local +Y = toward the head, +X = blade width (edge).
  - BOTH hands are solved here (twoHand = 0 in game): the left hand holds the shaft "slide" studs in front of the
    right hand (default SLIDE = 1.25 = the forward leather wrap of spear_lowpoly.py).
  - a key places the spear with "spear": (grip point, head direction, edge direction) in character space.
    "rpole"/"lpole" steer the elbows, "slide" overrides the left hand position. {"t", "fk": SPEAR_STANCE_KEY} = guard.
Roblox character space: +X right, +Y up, -Z forward, 1 unit = 1 stud. Shoulders y ~0.69, hips y ~-0.9, ground -2.7.
Signs: root / waist X + = lean BACK; Y + = turn LEFT.
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "skill_anim_common.py"), encoding="utf-8").read())

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

SPEAR_OUT_DIR = os.path.join(REPO, "Assets", "Blender", "SpearMoves")
SPEAR_GRIP = GRIP_OFFSET  # RightHand -> spear pivot (same mount as the sword)
SLIDE = 1.25  # studs from the right hand to the left hand along the shaft
S_M = 2.85  # studs per metre (spear_lowpoly.py is in metres)
SPEAR_TIP = 1.80 * S_M  # head tip, studs along +Y from the grip
SPEAR_BUTT = -0.68 * S_M
# preview boxes: name, size, centre along +Y, colour
SPEAR_PARTS = [
    ("Shaft", (0.19, 1.18 * S_M - SPEAR_BUTT, 0.19), (1.18 * S_M + SPEAR_BUTT) / 2, (0.3, 0.22, 0.16)),
    ("Head", (0.66, 0.62 * S_M, 0.16), (1.18 + 0.31) * S_M, (0.78, 0.8, 0.82)),
    ("Vein", (0.08, 0.5 * S_M, 0.2), (1.18 + 0.28) * S_M, (0.3, 1.0, 0.6)),
    ("Wings", (0.95, 0.25, 0.08), 1.16 * S_M, (0.78, 0.8, 0.82)),
    ("Socket", (0.28, 0.35, 0.28), 1.1 * S_M, (0.86, 0.66, 0.26)),
    ("WrapMain", (0.23, 0.62, 0.23), 0.0, (0.16, 0.36, 0.24)),
    ("WrapOff", (0.23, 0.57, 0.23), SLIDE, (0.16, 0.36, 0.24)),
]

SPEAR_LEGS_REST = {"Root": A(0, -10, 0)}  # = SwordMoves ROOT_TWIST while standing in guard
for _j in ("RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"):
    SPEAR_LEGS_REST[_j] = I4.copy()
SPEAR_STANCE_KEY = None  # filled by solve_stance()


def spear_frame(grip, head, edge):
    return sword_frame(grip, head, edge)


def solve_spear_key(k, label):
    if "fk" in k:
        return dict(k["fk"])
    tr = {}
    rp, rr = k["root"]
    tr["Root"] = T(*rp) @ A(*rr)
    tr["Waist"] = A(*k["waist"])
    W = fk(tr)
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
    grip, head, edge = k["spear"]
    piv = spear_frame(grip, head, edge)
    # right hand on the main grip
    hand = piv @ SPEAR_GRIP.inverted()
    target = (hand @ T(0, 0.113, 0)).translation
    S, E, ok, d = solve_chain(W["UpperTorso"], (0.7, 0.507, 0), (-0.35, 0.355, 0), (0, -0.301, 0),
                              (0, 0.233, 0), (0, -0.451, 0), target, k.get("rpole", (0.8, -1, 0.4)), 1)
    if not ok:
        warnings.append(f"{label}: right hand out of reach ({d:.2f})")
    tr["RightShoulder"], tr["RightElbow"] = S, E
    W = fk(tr)
    tr["RightWrist"] = rot_only((W["RightLowerArm"] @ T(0, -0.451, 0)).inverted() @ hand @ T(0, 0.113, 0))
    # left hand on the shaft further toward the head (same hand orientation, wrapped around the shaft)
    lhand = piv @ T(0, k.get("slide", SLIDE), 0) @ SPEAR_GRIP.inverted()
    target = (lhand @ T(0, 0.113, 0)).translation
    S, E, ok, d = solve_chain(W["UpperTorso"], (-0.7, 0.507, 0), (0.35, 0.355, 0), (0, -0.301, 0),
                              (0, 0.233, 0), (0, -0.451, 0), target, k.get("lpole", (-0.8, -1, 0.2)), 1)
    if not ok:
        warnings.append(f"{label}: left hand out of reach ({d:.2f})")
    tr["LeftShoulder"], tr["LeftElbow"] = S, E
    W = fk(tr)
    tr["LeftWrist"] = rot_only((W["LeftLowerArm"] @ T(0, -0.451, 0)).inverted() @ lhand @ T(0, 0.113, 0))
    for j, m in k.get("fk_override", {}).items():
        tr[j] = m.copy()
    for j, m in SPEAR_LEGS_REST.items():
        tr.setdefault(j, m.copy())
    return tr


def spear_world_at(move, t):
    tr, _ = pose_at(move, t)
    W = fk(tr)
    W["Spear"] = W["RightHand"] @ SPEAR_GRIP
    return W


SPEAR_JOINTS = ["Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow",
                "LeftWrist", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"]


def build_spear_move(spec):
    keys = []
    for i, k in enumerate(spec.keys):
        keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": 0, "pose": solve_spear_key(k, f"{spec.name}[{i}]")})
    return {"Strike": spec.strikes[0] if spec.strikes else 0, "Keys": keys}


def export_spear_move(spec, move):
    lines = [f"\t-- ===== generated by Assets/Blender/scripts/ ({spec.title}) ====="]
    lines.append(f"\t{spec.name} = {{")
    lines.append(f"\t\tStrike = {spec.strikes[0] if spec.strikes else 0},")
    if spec.travel:
        lines.append(f"\t\tTravel = {lua_curve(spec.travel)}, -- studs forward")
    for extra in spec.extra_lua:
        lines.append("\t\t" + extra)
    lines.append("\t\tKeys = {")
    for k, ks in zip(move["Keys"], spec.keys):
        head = f"\t\t\t{{ t = {round(k['t'], 3)}"
        if k["ease"]:
            head += f", ease = \"{k['ease']}\""
        head += ", twoHand = 0"
        if "fk" in ks:
            lines.append(head + ", pose = SPEAR_STANCE_LEGS },")
            continue
        body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in SPEAR_JOINTS if j in k["pose"])
        lines.append(head + ", pose = { " + body + " } },")
    lines.append("\t\t},")
    lines.append("\t},")
    return "\n".join(lines) + "\n"


def export_stance(stance):
    body = ", ".join(f"{j} = {lua_cf(stance[j])}" for j in
                     ("Waist", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist"))
    return "local SPEAR_STANCE = { " + body + " }\n"


def build_spear_preview(scene_name, seq, camera, target_dist=6.0):
    """seq: list of (spec, move, start_time). One scene, moves played back to back (markers per hit)."""
    scn = bpy.data.scenes.get(scene_name)
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new(scene_name)
    bpy.context.window.scene = scn
    scn.render.fps = FPS
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    coll = scn.collection
    pre = "SPC_"
    skin = make_mat("SC_Skin", (0.95, 0.78, 0.6))
    shirt = make_mat("SP_Shirt", (0.25, 0.55, 0.35))
    pants = make_mat("SC_Pants", (0.2, 0.2, 0.25))
    mats = {"Head": skin, "UpperTorso": shirt, "LowerTorso": pants}
    parts = {}
    for p, size in SIZES.items():
        if p == "HRP":
            continue
        m = mats.get(p) or (skin if "Hand" in p else shirt if "Arm" in p else pants)
        parts[p] = make_box(pre + p, size, m, coll)
    spear_objs = [make_box(pre + "Spear" + nm, size, make_mat("SPV_" + nm, rgb), coll, offset=(0, 0, y))
                  for nm, size, y, rgb in SPEAR_PARTS]
    me = bpy.data.meshes.new(pre + "Ground")
    me.from_pydata([(-12, -20, 0), (12, -20, 0), (12, 8, 0), (-12, 8, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(make_mat("SC_Grass", (0.3, 0.5, 0.25)))
    coll.objects.link(bpy.data.objects.new(pre + "Ground", me))
    dummy = make_box(pre + "TargetDummy", (2, 5, 1.2), make_mat("LS_Straw", (0.85, 0.7, 0.35)), coll)
    dummy.matrix_world = to_bl(T(0, GROUND_Y + 2.5, -target_dist))
    sun = bpy.data.objects.new(pre + "Sun", bpy.data.lights.new(pre + "Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new(pre + "World")
    end_all = max(st + spec.end for spec, _, st in seq) + 0.3
    nframes = int(round(end_all * FPS))
    scn.timeline_markers.clear()
    trails = []
    for spec, move, st in seq:
        scn.timeline_markers.new(spec.name, frame=int(round(st * FPS)))
        for s in spec.strikes:
            scn.timeline_markers.new("HIT", frame=int(round((st + s) * FPS)))
        trails.append([])
    for f in range(nframes + 1):
        t = f / FPS
        cur = None
        for i, (spec, move, st) in enumerate(seq):
            if t >= st:
                cur = (i, spec, move, st)
        i, spec, move, st = cur
        tm = min(t - st, spec.end)
        W = spear_world_at(move, tm)
        body = body_at(spec, tm)
        for p, ob in parts.items():
            _anim(ob, body @ W[p], f)
        sp = body @ W["Spear"]
        for ob in spear_objs:
            _anim(ob, sp, f)
        if t - st <= spec.end:
            trails[i].append(to_bl(sp @ T(0, SPEAR_TIP, 0)).translation.copy())
    for i, tr in enumerate(trails):
        if len(tr) < 2:
            continue
        cu = bpy.data.curves.new(f"{pre}TipTrail{i}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.03
        sp = cu.splines.new("POLY")
        sp.points.add(len(tr) - 1)
        for p, v in zip(sp.points, tr):
            p.co = (*v, 1)
        cu.materials.append(make_mat("SPV_Trail", (0.3, 1.0, 0.55)))
        coll.objects.link(bpy.data.objects.new(f"{pre}TipTrail{i}", cu))
    loc, look, lens = camera
    cam = bpy.data.objects.new(pre + "Camera", bpy.data.cameras.new(pre + "Camera"))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scn.camera = cam
    scn.frame_start, scn.frame_end = 0, nframes
    scn.frame_set(0)
    return scn
