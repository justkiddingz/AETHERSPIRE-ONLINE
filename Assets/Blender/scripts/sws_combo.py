"""Dawnguard Sword + Shield basic combo (3 hits: slash, backhand slash, SHIELD BASH) - user 2026-12-02:
"ดาบโล่ (ฟันสองทีแล้วเอาโล่กระแทก) ... โทนสีเงิน".
Author -> preview in Blender (REAL R15 character + the real Dawnguard sword & shield) -> export Lua moves for ReplicatedStorage.Shared.SwsMoves.

Run inside Blender (class_weapons.py must have been run first, the preview copies its meshes):
    exec(open(r"<repo>/Assets/Blender/scripts/sws_combo.py", encoding="utf-8").read())
Output: scene "Idle_SwsCombo" (60 fps, 3 hits INTERVAL apart), Assets/Blender/SwsCombo/sws_combo_moves.lua

DESIGN BRIEF (anim-vfx-standard)
  Verb     : CUT, CUT, SMASH - disciplined, a soldier's rhythm. The shield never leaves the front guard until the finisher.
  Hit 1    : right-hand slash, high right -> low left (strike 0.20 s). Shield stays up and forward.
  Hit 2    : backhand return slash, low left -> high right (strike 0.20 s).
  Hit 3    : SHIELD BASH finisher - sword pulled back, body coils, then the left foot steps in and the shield drives straight forward
             at chest height with the shoulder behind it (strike 0.34 s), a hold, then recovery.
  Hierarchy: 1 and 2 are quick and light, 3 is slower, heavier, with a step and a hold.
  Idle     : every move STARTS and ENDS on the first key of the SwordShield idle (class_idles.py sws_pose(0)).
Conventions: items are authored in CHARACTER space (+X right, -Z forward, 1 stud). Sword: Rhold = (grip, head, travel) -> the
  blade's width (item X) is the cutting edge, so `edge` is the blade's travel direction. Shield: Lhold = (grip, head, edge); item +Y = top,
  front face = item -Z (so with edge ~ +X and head ~ +Y the shield faces forward).
  Turning LEFT (root/waist Y +) brings the right shoulder forward; turning RIGHT brings the left shoulder (the shield arm) forward.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
IDLE_ONLY = "__none__"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_idles.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "SwsCombo")
INTERVAL = 1.2
BLADE_TIP = (0.0, 2.7, 0.0)  # point on the blade in item space (sword is 0.95 m * 2.85 long from the grip)
SHIELD_C = (0.0, 0.0, -0.2)  # a point just in front of the shield face (item space)

_idle_spec = IDLES["SwordShield"]
_idle_move = build_idle(_idle_spec)
IDLE0 = _idle_move["Keys"][0]["pose"]


def _v(x):
    return Vector(x)


def cutedge(head, travel):
    """item X (the cutting edge) must point along the blade's travel (component perpendicular to the blade)."""
    h = _v(head).normalized()
    t = _v(travel)
    p = t - h * t.dot(h)
    if p.length < 1e-4:
        p = Vector((1, 0, 0))
    p.normalize()
    return (round(p.x, 3), round(p.y, 3), round(p.z, 3))


def K(t, ease, root, waist, rf, lf, R, L, neck=(2, 14, 0), rpole=(1, -0.7, 0.2), lpole=(-1, -0.5, 0.1)):
    """R = (grip, head, travel) sword; L = (grip, head, edge) shield."""
    r = (R[0], R[1], cutedge(R[1], R[2]))
    return {"t": t, "ease": ease, "root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
            "Rhold": r, "Lhold": L, "rpole": rpole, "lpole": lpole}


RF = (0.5, 0.45, -35, 0)
LF = (-0.45, -0.55, 0, 0)
SH_GUARD = ((-0.95, 0.0, -1.0), (0.05, 1.0, 0.0), (1, 0, 0.12))
IDLE_ROOT = (0.017, -0.200, 0.020)
IDLE_YAW = -14.9


def G(root, pull=0.0, lead=0.0):
    """Shield guard that FOLLOWS the body (user 2026-12-03: the whole body must move like the other classes' combos): the idle guard point
    is turned by the root yaw change and shifted by the root offset, so the shield arm never has to stretch while the body twists / lunges."""
    (rx, ry, rz), (px, yaw, rr) = root
    t = math.radians(yaw - IDLE_YAW)
    x0, z0 = SH_GUARD[0][0], SH_GUARD[0][2]
    x = x0 * math.cos(t) + z0 * math.sin(t)
    z = -x0 * math.sin(t) + z0 * math.cos(t)
    return ((round(x + (rx - IDLE_ROOT[0]), 3), round(0.0 + (ry - IDLE_ROOT[1]), 3), round(z + (rz - IDLE_ROOT[2]) + pull + lead, 3)), SH_GUARD[1], SH_GUARD[2])


def KG(t, ease, root, waist, rf, lf, R, neck=(2, 14, 0), pull=0.0, lead=0.0, rpole=(1, -0.7, 0.2), lpole=(-1, -0.5, 0.1)):
    return K(t, ease, root, waist, rf, lf, R, G(root, pull, lead), neck=neck, rpole=rpole, lpole=lpole)


# big body motion (user 2026-12-03: "much too little movement compared with the other attacks"): deep crouch + coil, a hold, then a
# lunging step with a full-body twist; the lead (left) foot steps forward on the strike, the back foot drives.
BACK = (-0.45, -0.40, 0, 0)  # lead foot drawn back while coiling
STEP = (-0.45, -1.05, 10, 0)  # lead foot stepped forward on the strike
PUSH = (0.55, 0.62, -40, 0)  # back foot braced behind

MOVES_SRC = {
    # 1) diagonal chop: coil back and low, sword cocked over the right shoulder (hold), then lunge and cut high right -> low left
    "SwsSlash1": {"Strike": 0.30, "Keys": [
        {"t": 0.0, "idle": True},
        KG(0.17, "out", ((0.10, -0.42, 0.30), (6, -48, 0)), (-6, -30, 0), (0.55, 0.55, -45, 0), BACK,
           ((0.66, 0.50, -0.05), (0.30, 0.95, 0.40), (-1, -0.7, -0.3)), neck=(2, 34, 0)),
        KG(0.24, "linear", ((0.14, -0.44, 0.34), (7, -47, 0)), (-7, -28, 0), (0.55, 0.55, -45, 0), BACK,
           ((0.66, 0.50, -0.02), (0.28, 0.95, 0.48), (-1, -0.7, -0.3)), neck=(2, 36, 0)),
        KG(0.30, "in", ((-0.05, -0.58, -0.48), (10, 16, 0)), (-8, 12, 0), PUSH, STEP,
           ((0.05, -0.05, -1.00), (-0.45, -0.55, -0.95), (-1, -0.6, -0.2)), neck=(2, -8, 0)),
        KG(0.48, "out", ((-0.05, -0.60, -0.44), (9, 20, 0)), (-7, 14, 0), PUSH, STEP,
           ((-0.15, -0.20, -0.95), (-0.55, -0.60, -0.85), (-1, -0.4, -0.2)), neck=(2, -6, 0)),
        {"t": 0.82, "ease": "inout", "idle": True},
    ]},
    # 2) second chop: same cocked wind-up but a different line - cuts down the middle with a stronger lunge
    "SwsSlash2": {"Strike": 0.32, "Keys": [
        {"t": 0.0, "idle": True},
        KG(0.18, "out", ((0.12, -0.40, 0.28), (6, -44, 0)), (-6, -26, 0), (0.55, 0.55, -45, 0), BACK,
           ((0.68, 0.40, -0.10), (0.38, 0.95, 0.30), (-0.6, -0.8, -0.3)), neck=(2, 30, 0)),
        KG(0.26, "linear", ((0.14, -0.44, 0.34), (7, -48, 0)), (-7, -28, 0), (0.55, 0.55, -45, 0), BACK,
           ((0.70, 0.46, -0.05), (0.35, 0.95, 0.38), (-0.6, -0.8, -0.3)), neck=(2, 32, 0)),
        KG(0.32, "in", ((-0.04, -0.60, -0.55), (11, 8, 0)), (-8, 6, 0), PUSH, (-0.45, -1.15, 10, 0),
           ((0.25, 0.00, -0.95), (-0.05, -0.50, -1.0), (-0.6, -0.7, -0.2)), neck=(4, -4, 0)),
        KG(0.50, "out", ((-0.04, -0.62, -0.50), (10, 10, 0)), (-7, 8, 0), PUSH, (-0.45, -1.15, 10, 0),
           ((0.18, -0.12, -0.92), (-0.12, -0.55, -0.95), (-0.6, -0.5, -0.2)), neck=(4, -2, 0)),
        {"t": 0.84, "ease": "inout", "idle": True},
    ]},
    # 3) shield bash finisher: sink low and coil (sword low behind, shield tucked close but still in front), big step + drive
    "SwsBash": {"Strike": 0.40, "Keys": [
        {"t": 0.0, "idle": True},
        KG(0.22, "out", ((0.12, -0.70, 0.34), (8, -40, 0)), (-6, -24, 0), (0.55, 0.60, -45, 0), (-0.50, -0.30, -5, 0),
           ((0.95, 0.10, -0.05), (0.30, 0.95, -0.30), (0, -1, 0)), neck=(4, 26, 0), pull=0.10),
        KG(0.34, "inout", ((0.14, -0.78, 0.40), (9, -44, 0)), (-7, -26, 0), (0.55, 0.60, -45, 0), (-0.50, -0.30, -5, 0),
           ((0.95, 0.05, -0.02), (0.30, 0.95, -0.30), (0, -1, 0)), neck=(4, 28, 0), pull=0.12),
        K(0.40, "in", ((-0.04, -0.74, -0.80), (14, -18, 0)), (-10, -14, 0), (0.55, 0.30, -25, 0), (-0.50, -1.30, 6, 0),
          ((0.95, -0.02, -0.20), (0.25, 0.95, -0.40), (0, -1, 0)), ((-0.55, 0.15, -1.95), (0.05, 1.0, 0.0), (1, 0, 0.08)), neck=(6, 4, 0)),
        K(0.58, "linear", ((-0.04, -0.74, -0.76), (13, -18, 0)), (-9, -14, 0), (0.55, 0.30, -25, 0), (-0.50, -1.30, 6, 0),
          ((0.95, -0.02, -0.20), (0.25, 0.95, -0.40), (0, -1, 0)), ((-0.55, 0.15, -1.90), (0.05, 1.0, 0.0), (1, 0, 0.08)), neck=(6, 4, 0)),
        {"t": 0.98, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["SwsSlash1", "SwsSlash2", "SwsBash"]


def build_moves():
    warnings.clear()
    _idle_spec.ref_torso = None
    out = {}
    for name, src in MOVES_SRC.items():
        keys = []
        for i, k in enumerate(src["Keys"]):
            if k.get("idle"):
                pose = {j: m.copy() for j, m in IDLE0.items()}
            else:
                pose = solve_idle_key(k, _idle_spec, f"{name}[{i}]")
            keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": 0, "pose": pose})
        out[name] = {"Strike": src["Strike"], "Keys": keys}
    return out


def sequence(moves):
    keys = []
    for i, name in enumerate(COMBO):
        off = i * INTERVAL
        for k in moves[name]["Keys"]:
            kk = dict(k)
            kk["t"] = round(k["t"] + off, 4)
            if i > 0 and k["t"] == 0.0:
                kk["ease"] = "linear"
            keys.append(kk)
    return {"Strike": 0, "Keys": keys}


JOINT_ORDER = IDLE_JOINTS


def export_moves(moves):
    lines = ["\t-- ===== generated by Assets/Blender/scripts/sws_combo.py (Dawnguard sword + shield 3-hit combo; start/end = SwordShield idle key 0) ====="]
    for name in COMBO:
        mv = moves[name]
        lines.append(f"\t{name} = {{")
        lines.append(f"\t\tStrike = {mv['Strike']},")
        lines.append("\t\tKeys = {")
        for k in mv["Keys"]:
            head = f"\t\t\t{{ t = {k['t']}"
            if k["ease"]:
                head += f", ease = \"{k['ease']}\""
            body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in JOINT_ORDER if j in k["pose"])
            lines.append(head + ", twoHand = 0, pose = { " + body + " } },")
        lines.append("\t\t},")
        lines.append("\t},")
    return "\n".join(lines) + "\n"


def run():
    moves = build_moves()
    seq = sequence(moves)
    total = round(INTERVAL * (len(COMBO) - 1) + moves[COMBO[-1]]["Keys"][-1]["t"], 3)
    spec = IdleSpec("SwsCombo", "Sword + shield 3-hit combo", total, 1, sws_pose,
                    holdR=dict(_idle_spec.holdR), holdL=dict(_idle_spec.holdL),
                    meshesR=("Sword",), meshesL=("Shield",),
                    camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
    spec.ref_torso = None
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "sws_combo_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_moves(moves))
    build_idle_preview(spec, seq)
    print("[SWS COMBO] warnings:", warnings or "none", " total", total, "s")
    for i, name in enumerate(COMBO):
        st = i * INTERVAL + moves[name]["Strike"]
        W0 = idle_world_at(spec, seq, st)
        W1 = idle_world_at(spec, seq, st - 0.05)
        tip0 = (W0["MountR"] @ T(*BLADE_TIP)).translation
        tip1 = (W1["MountR"] @ T(*BLADE_TIP)).translation
        sh0 = (W0["MountL"] @ T(*SHIELD_C)).translation
        sh1 = (W1["MountL"] @ T(*SHIELD_C)).translation
        low = min((idle_world_at(spec, seq, st + d / 60.0)["MountR"] @ T(*BLADE_TIP)).translation.y for d in range(-8, 9))
        print(f"{name}: blade tip {tuple(round(v,2) for v in tip0)} (0.05s earlier {tuple(round(v,2) for v in tip1)}) lowest y {low:.2f}"
              f" | shield front {tuple(round(v,2) for v in sh0)} (0.05s earlier {tuple(round(v,2) for v in sh1)})")
    return spec, seq, moves


SW_SPEC, SW_SEQ, SW_MOVES = run()
