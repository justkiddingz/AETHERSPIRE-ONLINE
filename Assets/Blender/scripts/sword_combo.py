"""Sword basic combo (3 heavy hits): author -> preview in Blender -> export to Roblox SwordMoves.

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sword_combo.py").read())

Everything is authored in ROBLOX character space (HumanoidRootPart frame: +X right, +Y up, -Z forward,
1 unit = 1 stud) using the real R15 joint attachments measured from the player character in Studio.
Each key describes the body (Root offset/rotation, Waist), the feet (planted on the ground) and the SWORD
(grip point, tip direction, edge direction). Legs and the right arm are solved with IK into joint angles,
and the left hand is placed on the handle with the same IK SwordMoves runs in game, so the preview plays
exactly like the exported table does in ReplicatedStorage.Shared.SwordMoves.

Outputs:
  - Blender scene "SwordCombo": blocky R15 mannequin + Ember Greatsword, 60 fps, markers per hit,
    tip trails per hit.
  - Assets/Blender/SwordCombo/sword_combo_moves.lua: the Moves entries to paste into SwordMoves.
"""
import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "SwordCombo")
FPS = 60
I4 = Matrix.Identity(4)


# ---------------------------------------------------------------- Roblox CFrame helpers
def T(x, y, z):
    return Matrix.Translation((x, y, z))


def Rx(d):
    return Matrix.Rotation(math.radians(d), 4, "X")


def Ry(d):
    return Matrix.Rotation(math.radians(d), 4, "Y")


def Rz(d):
    return Matrix.Rotation(math.radians(d), 4, "Z")


def A(x, y, z):  # CFrame.Angles(rx, ry, rz) = Rx * Ry * Rz
    return Rx(x) @ Ry(y) @ Rz(z)


def rot_only(m):
    return m.to_3x3().normalized().to_4x4()


def to_angles(m):  # inverse of A(): CFrame:ToEulerAnglesXYZ()
    e = m.to_3x3().normalized().to_euler("ZYX")  # Blender 'ZYX' == matrix Rx*Ry*Rz
    return tuple(math.degrees(v) for v in (e.x, e.y, e.z))


def lerp_cf(a, b, t):  # CFrame:Lerp
    pa, pb = a.translation, b.translation
    qa, qb = a.to_quaternion(), b.to_quaternion()
    if qa.dot(qb) < 0:  # shortest path, like CFrame:Lerp
        qb.negate()
    q = qa.slerp(qb, t)
    m = q.to_matrix().to_4x4()
    m.translation = pa.lerp(pb, t)
    return m


_chk = A(23, -41, 67)
assert all(abs(u - v) < 1e-3 for u, v in zip(to_angles(_chk), (23, -41, 67)))

# ---------------------------------------------------------------- R15 rig (measured in Studio)
SIZES = {
    "HRP": (1.4, 1.8, 0.85), "LowerTorso": (1.4, 0.36, 0.85), "UpperTorso": (1.4, 1.44, 0.85),
    "Head": (1.216, 1.216, 1.214),
    "RightUpperArm": (0.7, 1.052, 0.85), "RightLowerArm": (0.7, 0.947, 0.85), "RightHand": (0.7, 0.27, 0.85),
    "LeftUpperArm": (0.7, 1.052, 0.85), "LeftLowerArm": (0.7, 0.947, 0.85), "LeftHand": (0.7, 0.27, 0.85),
    "RightUpperLeg": (0.7, 1.095, 0.85), "RightLowerLeg": (0.7, 1.074, 0.85), "RightFoot": (0.7, 0.27, 0.85),
    "LeftUpperLeg": (0.7, 1.095, 0.85), "LeftLowerLeg": (0.7, 1.074, 0.85), "LeftFoot": (0.7, 0.27, 0.85),
}
# joint, parent part, child part, Attachment0 (in parent), Attachment1 (in child)  -- parents first
JOINTS = [
    ("Root", "HRP", "LowerTorso", (0, -0.9, 0), (0, -0.18, 0)),
    ("Waist", "LowerTorso", "UpperTorso", (0, 0.18, 0), (0, -0.72, 0)),
    ("Neck", "UpperTorso", "Head", (0, 0.72, 0), (0, -0.5, 0)),
    ("RightShoulder", "UpperTorso", "RightUpperArm", (0.7, 0.507, 0), (-0.35, 0.355, 0)),
    ("RightElbow", "RightUpperArm", "RightLowerArm", (0, -0.301, 0), (0, 0.233, 0)),
    ("RightWrist", "RightLowerArm", "RightHand", (0, -0.451, 0), (0, 0.113, 0)),
    ("LeftShoulder", "UpperTorso", "LeftUpperArm", (-0.7, 0.507, 0), (0.35, 0.355, 0)),
    ("LeftElbow", "LeftUpperArm", "LeftLowerArm", (0, -0.301, 0), (0, 0.233, 0)),
    ("LeftWrist", "LeftLowerArm", "LeftHand", (0, -0.451, 0), (0, 0.113, 0)),
    ("RightHip", "LowerTorso", "RightUpperLeg", (0.35, -0.18, 0), (0, 0.379, 0)),
    ("RightKnee", "RightUpperLeg", "RightLowerLeg", (0, -0.361, 0), (0, 0.341, 0)),
    ("RightAnkle", "RightLowerLeg", "RightFoot", (0, -0.492, 0), (0, 0.092, 0)),
    ("LeftHip", "LowerTorso", "LeftUpperLeg", (-0.35, -0.18, 0), (0, 0.379, 0)),
    ("LeftKnee", "LeftUpperLeg", "LeftLowerLeg", (0, -0.361, 0), (0, 0.341, 0)),
    ("LeftAnkle", "LeftLowerLeg", "LeftFoot", (0, -0.492, 0), (0, 0.092, 0)),
]
GROUND_Y = -2.7  # HipHeight 1.8 + HRP half height 0.9
FOOT_HALF = 0.135


def fk(tr):
    W = {"HRP": I4.copy()}
    for name, p, c, a0, a1 in JOINTS:
        W[c] = W[p] @ T(*a0) @ tr.get(name, I4) @ T(*a1).inverted()
    return W


# ---------------------------------------------------------------- Ember Greatsword (Assets.Weapons.Sword)
GRIP_OFFSET = T(0, -0.45, 0) @ Rx(-90)  # RightHand -> sword pivot (CombatService.mountWeapon)
SWORD_PARTS = [  # name, size, y offset along the blade, colour
    ("Blade", (1.015, 3.933, 0.182), 2.451, (0.78, 0.8, 0.85)),
    ("Ember", (0.137, 2.48, 0.19), 2.579, (1.0, 0.25, 0.05)),
    ("Guard", (2.145, 0.676, 0.296), 0.637, (0.75, 0.55, 0.15)),
    ("Langet", (0.615, 0.555, 0.251), 0.876, (0.75, 0.55, 0.15)),
    ("Gem", (0.188, 0.285, 0.331), 0.826, (1.0, 0.2, 0.05)),
    ("Handle", (0.2, 1.282, 0.2), -0.299, (0.25, 0.15, 0.1)),
    ("Pommel", (0.346, 0.456, 0.399), -1.083, (0.75, 0.55, 0.15)),
]
BLADE_TIP = 4.42


def sword_frame(grip, tip, edge):
    y = Vector(tip).normalized()
    x = Vector(edge)
    x = (x - y * x.dot(y)).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(grip)
    return m


# ---------------------------------------------------------------- IK
def solve_chain(parent_w, a0u, a1u, a0l, a1l, end_off, target, pole, bend):
    """Two-bone IK in the joint frame: returns (upper Transform, lower Transform, reached)."""
    Jm = parent_w @ T(*a0u)
    inv = Jm.inverted()
    vt = inv @ Vector(target)
    dist = vt.length

    def endvec(th):
        return (T(*a1u).inverted() @ T(*a0l) @ Rx(bend * th) @ T(*a1l).inverted() @ T(*end_off)).translation

    reached = True
    lo, hi = 0.0, 150.0
    if endvec(lo).length <= dist:
        th = lo
        reached = endvec(lo).length >= dist - 0.02
    elif endvec(hi).length >= dist:
        th = hi
    else:
        for _ in range(30):
            mid = (lo + hi) / 2
            if endvec(mid).length > dist:
                lo = mid
            else:
                hi = mid
        th = (lo + hi) / 2
    v0 = endvec(th)
    S = v0.rotation_difference(vt).to_matrix().to_4x4()
    # twist about the root->target axis so the middle joint points toward the pole
    axis = vt.normalized()
    m0 = (S @ T(*a1u).inverted() @ T(*a0l)).translation
    pl = inv.to_3x3() @ Vector(pole)
    mp = m0 - axis * m0.dot(axis)
    pp = pl - axis * pl.dot(axis)
    if mp.length > 1e-4 and pp.length > 1e-4:
        ang = math.atan2(axis.dot(mp.cross(pp)), mp.dot(pp))
        S = Matrix.Rotation(ang, 4, axis) @ S
    return S, Rx(bend * th), reached, dist


LEFT_GUARD = {"LeftShoulder": A(28, 8, -18), "LeftElbow": A(55, 0, 0)}
STANCE = {
    "Waist": A(-6, -20, 0), "RightShoulder": A(10, 45, -30), "RightElbow": A(120, 0, 0),
    "RightWrist": A(-95, 0, 0), "LeftShoulder": A(28, 8, -18), "LeftElbow": A(55, 0, 0),
}
LEGS_REST = {"Root": A(0, -10, 0)}  # SwordMoves ROOT_TWIST while standing in guard
for _j in ("RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"):
    LEGS_REST[_j] = I4.copy()
STANCE_KEY = dict(STANCE, **LEGS_REST)

warnings = []


def solve_key(k, label):
    if "fk" in k:
        return dict(k["fk"])
    tr = {}
    rp, rr = k["root"]
    tr["Root"] = T(*rp) @ A(*rr)
    tr["Waist"] = A(*k["waist"])
    W = fk(tr)
    for side, sx, key in (("Right", 1, "rf"), ("Left", -1, "lf")):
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
    piv = sword_frame(k["grip"], k["tip"], k["edge"])
    hand = piv @ GRIP_OFFSET.inverted()
    target = (hand @ T(0, 0.113, 0)).translation
    S, E, ok, d = solve_chain(W["UpperTorso"], (0.7, 0.507, 0), (-0.35, 0.355, 0), (0, -0.301, 0),
                              (0, 0.233, 0), (0, -0.451, 0), target, k.get("pole", (0.6, -1, 0.3)), 1)
    if not ok:
        warnings.append(f"{label}: sword grip out of reach ({d:.2f})")
    tr["RightShoulder"], tr["RightElbow"] = S, E
    W = fk(tr)
    tr["RightWrist"] = rot_only((W["RightLowerArm"] @ T(0, -0.451, 0)).inverted() @ hand @ T(0, 0.113, 0))
    tr.update({j: m.copy() for j, m in LEFT_GUARD.items()})
    return tr


# ---------------------------------------------------------------- the moves
# feet: (x, z, yaw, lift)  sword: grip point, tip direction, edge direction (edge = cutting direction)
RF0, LF0 = (0.35, 0.0, 0, 0), (-0.35, 0.0, 0, 0)
MOVES_SRC = {
    # 1) heavy diagonal cut: sword cocked over the right shoulder -> step in with the left foot ->
    #    cut down through the front from high right to low left
    "HeavySlash1": {"Strike": 0.32, "VfxRoll": -40, "Keys": [
        {"t": 0.0, "fk": STANCE_KEY},
        {"t": 0.20, "ease": "out", "root": ((0.1, -0.15, 0.15), (6, -35, 0)), "waist": (6, -25, 0),
         "rf": (0.38, 0.1, -20, 0), "lf": (-0.3, -0.25, 0, 0.18),
         "grip": (0.6, 1.35, 0.6), "tip": (-0.3, 0.55, 0.8), "edge": (0.3, -0.4, 0.85)},
        {"t": 0.27, "ease": "in", "root": ((0.0, -0.3, -0.15), (-6, -15, 0)), "waist": (-6, -10, 0),
         "rf": (0.4, 0.2, -20, 0), "lf": (-0.45, -0.6, 10, 0.08),
         "grip": (0.7, 0.75, -0.95), "tip": (0.35, 0.6, -0.75), "edge": (-0.6, -0.7, -0.2)},
        {"t": 0.32, "ease": "linear", "root": ((-0.05, -0.42, -0.35), (-15, 10, 0)), "waist": (-14, 12, 0),
         "rf": (0.42, 0.35, -25, 0), "lf": (-0.5, -0.85, 10, 0),
         "grip": (0.0, -0.35, -2.0), "tip": (-0.55, -0.4, -0.75), "edge": (-0.7, -0.7, 0.1)},
        {"t": 0.44, "ease": "out", "root": ((-0.1, -0.48, -0.35), (-18, 35, 0)), "waist": (-12, 28, 0),
         "rf": (0.42, 0.35, -25, 0), "lf": (-0.5, -0.85, 10, 0),
         "grip": (-0.7, -1.0, -1.6), "tip": (-0.6, -0.6, 0.5), "edge": (-0.3, 0.0, 0.95)},
        {"t": 0.56, "ease": "linear", "root": ((-0.1, -0.45, -0.32), (-16, 33, 0)), "waist": (-10, 26, 0),
         "rf": (0.42, 0.35, -25, 0), "lf": (-0.5, -0.85, 10, 0),
         "grip": (-0.65, -0.95, -1.55), "tip": (-0.6, -0.6, 0.5), "edge": (-0.3, 0.0, 0.95)},
        {"t": 0.70, "ease": "inout", "root": ((0, -0.25, -0.1), (-8, 5, 0)), "waist": (-8, -5, 0),
         "rf": (0.38, 0.15, -10, 0), "lf": (-0.4, -0.35, 5, 0.12),
         "grip": (0.3, -0.2, -1.0), "tip": (-0.05, 0.42, -0.9), "edge": (0.87, -0.43, -0.25)},
        {"t": 0.82, "ease": "inout", "fk": STANCE_KEY},
    ]},
    # 2) heavy reverse horizontal cut: sword drawn back low on the left -> step in with the right foot ->
    #    sweep across the front from left to right at waist/chest height
    "HeavySlash2": {"Strike": 0.30, "VfxRoll": 180, "Keys": [
        {"t": 0.0, "fk": STANCE_KEY},
        {"t": 0.20, "ease": "out", "root": ((0, -0.3, -0.05), (-5, 40, 0)), "waist": (-5, 30, 0),
         "rf": (0.4, 0.15, 0, 0.18), "lf": (-0.4, -0.15, 15, 0),
         "grip": (-0.6, -0.05, -0.6), "tip": (-0.55, 0.15, 0.82), "edge": (0.5, 0, -0.85)},
        {"t": 0.26, "ease": "in", "root": ((0, -0.38, -0.2), (-8, 20, 0)), "waist": (-8, 10, 0),
         "rf": (0.45, -0.4, -5, 0.1), "lf": (-0.4, -0.1, 15, 0),
         "grip": (-0.45, -0.05, -1.0), "tip": (-0.8, 0.08, -0.6), "edge": (0.6, 0, -0.8)},
        {"t": 0.30, "ease": "linear", "root": ((0, -0.45, -0.35), (-12, -5, 0)), "waist": (-10, -15, 0),
         "rf": (0.5, -0.8, -15, 0), "lf": (-0.4, 0.2, 20, 0),
         "grip": (0.3, 0.0, -1.55), "tip": (0.3, 0.05, -0.95), "edge": (0.95, 0, 0.3)},
        {"t": 0.42, "ease": "out", "root": ((0, -0.48, -0.35), (-12, -35, 0)), "waist": (-8, -30, 0),
         "rf": (0.5, -0.8, -15, 0), "lf": (-0.4, 0.2, 20, 0),
         "grip": (1.25, 0.0, -0.85), "tip": (0.85, 0.12, 0.5), "edge": (0.2, 0, 1)},
        {"t": 0.54, "ease": "linear", "root": ((0, -0.45, -0.32), (-10, -33, 0)), "waist": (-7, -28, 0),
         "rf": (0.5, -0.8, -15, 0), "lf": (-0.4, 0.2, 20, 0),
         "grip": (1.2, 0.0, -0.85), "tip": (0.85, 0.15, 0.5), "edge": (0.2, 0, 1)},
        {"t": 0.68, "ease": "inout", "root": ((0, -0.25, -0.1), (-6, -20, 0)), "waist": (-6, -20, 0),
         "rf": (0.4, -0.35, -5, 0.12), "lf": (-0.38, 0.05, 10, 0),
         "grip": (0.3, -0.15, -0.95), "tip": (-0.05, 0.42, -0.9), "edge": (0.87, -0.43, -0.25)},
        {"t": 0.80, "ease": "inout", "fk": STANCE_KEY},
    ]},
    # 3) finisher: crouch -> hop up with the sword raised overhead -> slam it down into the ground in front
    "HeavySlam": {"Strike": 0.44, "VfxRoll": 90, "Keys": [
        {"t": 0.0, "fk": STANCE_KEY},
        {"t": 0.12, "ease": "out", "root": ((0, -0.4, 0.05), (-5, -10, 0)), "waist": (0, -10, 0),
         "rf": (0.45, 0.1, -10, 0), "lf": (-0.45, -0.1, 10, 0),
         "grip": (0.45, -0.45, -0.75), "tip": (0.1, 0.25, -1), "edge": (0, -1, -0.2)},
        {"t": 0.26, "ease": "out", "root": ((0, 0.45, -0.2), (10, -12, 0)), "waist": (12, -8, 0),
         "rf": (0.4, 0.15, -10, 0.55), "lf": (-0.4, -0.3, 10, 0.6),
         "grip": (0.2, 2.0, 0.05), "tip": (0, 0.35, 0.95), "edge": (0, 0.95, -0.3)},
        {"t": 0.34, "ease": "linear", "root": ((0, 0.5, -0.35), (6, -10, 0)), "waist": (8, -8, 0),
         "rf": (0.42, 0.1, -10, 0.55), "lf": (-0.42, -0.45, 10, 0.55),
         "grip": (0.15, 2.05, -0.15), "tip": (0, 0.6, 0.8), "edge": (0, 0.8, -0.6)},
        {"t": 0.39, "ease": "in", "root": ((0, 0.05, -0.55), (-8, -8, 0)), "waist": (-6, -8, 0),
         "rf": (0.45, 0.25, -15, 0.38), "lf": (-0.5, -0.6, 12, 0.38),
         "grip": (0.1, 1.25, -1.25), "tip": (0, 0.7, -0.7), "edge": (0, -0.7, -0.7)},
        {"t": 0.44, "ease": "in", "root": ((0, -0.75, -0.55), (-25, -6, 0)), "waist": (-20, -10, 0),
         "rf": (0.5, 0.45, -20, 0), "lf": (-0.55, -0.6, 15, 0),
         "grip": (0.1, -1.0, -2.15), "tip": (0, -0.39, -0.92), "edge": (0, -0.92, 0.39)},
        {"t": 0.62, "ease": "linear", "root": ((0, -0.72, -0.52), (-23, -6, 0)), "waist": (-18, -10, 0),
         "rf": (0.5, 0.45, -20, 0), "lf": (-0.55, -0.6, 15, 0),
         "grip": (0.1, -0.97, -2.12), "tip": (0, -0.39, -0.92), "edge": (0, -0.92, 0.39)},
        {"t": 0.74, "ease": "inout", "root": ((0, -0.35, -0.2), (-10, -8, 0)), "waist": (-8, -14, 0),
         "rf": (0.42, 0.2, -10, 0), "lf": (-0.42, -0.25, 8, 0.12),
         "grip": (0.3, -0.3, -1.0), "tip": (-0.05, 0.42, -0.9), "edge": (0.87, -0.43, -0.25)},
        {"t": 0.85, "ease": "inout", "fk": STANCE_KEY},
    ]},
}
COMBO = ["HeavySlash1", "HeavySlash2", "HeavySlam"]
INTERVAL = 0.85  # Config.Weapons.Sword.AttackInterval


def build_moves():
    warnings.clear()
    moves = {}
    for name, src in MOVES_SRC.items():
        keys = []
        for i, k in enumerate(src["Keys"]):
            keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": k.get("twoHand", 1),
                         "pose": solve_key(k, f"{name}[{i}]")})
        moves[name] = {"Strike": src["Strike"], "Keys": keys}
    return moves


# ---------------------------------------------------------------- playback (same as SwordMoves.lua)
def ease(a, mode):
    if mode == "out":
        return 1 - (1 - a) ** 3
    if mode == "in":
        return a * a
    if mode == "inout":
        return 4 * a ** 3 if a < 0.5 else 1 - (-2 * a + 2) ** 3 / 2
    return a


def pose_at(move, t):
    keys = move["Keys"]
    if t >= keys[-1]["t"]:
        return dict(keys[-1]["pose"]), keys[-1]["twoHand"]
    for a, b in zip(keys, keys[1:]):
        if t <= b["t"]:
            lin = (t - a["t"]) / (b["t"] - a["t"])
            al = ease(lin, b["ease"])
            out = {}
            for j in set(a["pose"]) | set(b["pose"]):
                out[j] = lerp_cf(a["pose"].get(j, I4), b["pose"].get(j, I4), al)
            return out, a["twoHand"] + (b["twoHand"] - a["twoHand"]) * lin
    return dict(keys[0]["pose"]), 1


def apply_two_hand(tr, weight):
    if weight <= 0.01:
        return
    W = fk(tr)
    g = W["RightHand"] @ GRIP_OFFSET
    target = g.translation - g.to_3x3().col[1] * 0.4
    Jm = W["UpperTorso"] @ T(-0.7, 0.507, 0)
    vt = Jm.inverted() @ target
    dist = vt.length
    tail = T(0.35, 0.355, 0).inverted() @ T(0, -0.301, 0)

    def hv(th):
        return (tail @ Rx(th) @ T(0, 0.233, 0).inverted() @ T(0, -0.451, 0) @ T(0, 0.113, 0).inverted()).translation

    max_reach = hv(0).length
    if dist > max_reach:
        weight *= max(0.0, min(1.0, 1 - (dist - max_reach) / 0.5))
        if weight <= 0.01:
            return
    lo, hi = 0.0, 150.0
    if hv(lo).length <= dist:
        th = lo
    elif hv(hi).length >= dist:
        th = hi
    else:
        for _ in range(14):
            mid = (lo + hi) / 2
            if hv(mid).length > dist:
                lo = mid
            else:
                hi = mid
        th = (lo + hi) / 2
    v0 = hv(th)
    sh = v0.normalized().rotation_difference(vt.normalized()).to_matrix().to_4x4()
    tr["LeftShoulder"] = lerp_cf(tr.get("LeftShoulder", I4), sh, weight)
    tr["LeftElbow"] = lerp_cf(tr.get("LeftElbow", I4), Rx(th), weight)
    tr["LeftWrist"] = lerp_cf(tr.get("LeftWrist", I4), I4, weight)


def world_at(move, t):
    tr, w = pose_at(move, t)
    apply_two_hand(tr, w)
    W = fk(tr)
    W["Sword"] = W["RightHand"] @ GRIP_OFFSET
    return W


# ---------------------------------------------------------------- Lua export
def lua_cf(m):
    x, y, z = to_angles(m)
    p = m.translation
    a = f"A({x:.1f}, {y:.1f}, {z:.1f})".replace("-0.0", "0.0")
    if p.length > 1e-3:
        return f"CFrame.new({p.x:.3f}, {p.y:.3f}, {p.z:.3f}) * {a}"
    return a


JOINT_ORDER = ["Root", "Waist", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow",
               "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"]


def export_lua(moves):
    lines = ["\t-- ===== generated by Assets/Blender/scripts/sword_combo.py (heavy 3-hit combo) ====="]
    for name in COMBO:
        mv, src = moves[name], MOVES_SRC[name]
        lines.append(f"\t{name} = {{")
        lines.append(f"\t\tStrike = {mv['Strike']},")
        lines.append("\t\tKeys = {")
        for k, ks in zip(mv["Keys"], src["Keys"]):
            head = f"\t\t\t{{ t = {k['t']}"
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


# ---------------------------------------------------------------- Blender preview
PB = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # roblox -> blender axes
LIFT = Matrix.Translation((0, 0, -GROUND_Y))


def to_bl(m):
    return LIFT @ PB @ m @ PB


def make_mat(name, rgb):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = 0.6
    mat.diffuse_color = (*rgb, 1)
    return mat


def make_box(name, size, mat, coll, offset=None):
    sx, sy, sz = size
    hx, hy, hz = sx / 2, sz / 2, sy / 2  # blender local dims = (x, z, y) of roblox
    oy = 0
    verts = [(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
    if offset:
        verts = [(v[0] + offset[0], v[1] + offset[1], v[2] + offset[2]) for v in verts]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.rotation_mode = "QUATERNION"
    coll.objects.link(ob)
    return ob


def build_scene(moves):
    scn = bpy.data.scenes.get("SwordCombo")
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new("SwordCombo")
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
        parts[p] = make_box("SC_" + p, size, m, coll)
    sword_objs = []
    for nm, size, y, rgb in SWORD_PARTS:
        ob = make_box("SC_Sword" + nm, size, make_mat("SC_" + nm, rgb), coll, offset=(0, 0, y))
        sword_objs.append(ob)

    # ground + light
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "SC_Ground"
    g.data.materials.append(make_mat("SC_Grass", (0.3, 0.5, 0.25)))
    if g.name not in coll.objects:
        coll.objects.link(g)
    sun = bpy.data.objects.new("SC_Sun", bpy.data.lights.new("SC_Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    coll.objects.link(sun)
    if not scn.world:
        scn.world = bpy.data.worlds.new("SC_World")

    # bake the combo: each hit starts INTERVAL seconds after the previous one
    scn.timeline_markers.clear()
    trails = {}
    total = len(COMBO) * INTERVAL
    nframes = int(round(total * FPS))
    for f in range(nframes + 1):
        t = f / FPS
        idx = min(int(t / INTERVAL), len(COMBO) - 1)
        name = COMBO[idx]
        W = world_at(moves[name], t - idx * INTERVAL)
        for p, ob in parts.items():
            ob.matrix_world = to_bl(W[p])
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        for ob in sword_objs:
            ob.matrix_world = to_bl(W["Sword"])
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        tipw = to_bl(W["Sword"] @ T(0, BLADE_TIP, 0)).translation
        trails.setdefault(name, []).append(tipw.copy())
    for i, name in enumerate(COMBO):
        scn.timeline_markers.new(f"{i + 1}_{name}", frame=int(round(i * INTERVAL * FPS)))
        strike = int(round((i * INTERVAL + moves[name]["Strike"]) * FPS))
        scn.timeline_markers.new(f"{i + 1}_HIT", frame=strike)
    # tip trails
    cols = [(1, 0.3, 0.1), (1, 0.8, 0.1), (0.9, 0.1, 0.1)]
    for i, name in enumerate(COMBO):
        cu = bpy.data.curves.new("SC_Trail_" + name, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.03
        sp = cu.splines.new("POLY")
        pts = trails[name]
        sp.points.add(len(pts) - 1)
        for p, v in zip(sp.points, pts):
            p.co = (*v, 1)
        ob = bpy.data.objects.new("SC_Trail_" + name, cu)
        cu.materials.append(make_mat("SC_TrailMat%d" % i, cols[i]))
        coll.objects.link(ob)
    scn.frame_start, scn.frame_end = 0, nframes
    scn.frame_set(0)
    for ob in scn.objects:
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    return scn


def run():
    moves = build_moves()
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "sword_combo_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_lua(moves))
    build_scene(moves)
    print("warnings:", warnings or "none")
    for name in COMBO:
        W = world_at(moves[name], moves[name]["Strike"])
        tip = (W["Sword"] @ T(0, BLADE_TIP, 0)).translation
        print(f"{name}: strike tip (roblox) {tuple(round(v, 2) for v in tip)}  ground y {GROUND_Y}")


if not globals().get("SC_NO_RUN"):
    run()
