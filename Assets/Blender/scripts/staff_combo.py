"""Aether Staff basic combo (3 casts, RANGED) - user 2026-12-02: "ทำท่าตีธรรมดา 3 ฮิตของ Staff ... ตีระยะไกลนะ ต้องทำเป็นลูกพลังเวทย์".
Author -> preview in Blender (REAL R15 character + the real Aether Staff) -> export Lua moves for ReplicatedStorage.Shared.StaffMoves.

Run inside Blender (class_weapons.py must have been run first, the preview copies its meshes):
    exec(open(r"<repo>/Assets/Blender/scripts/staff_combo.py", encoding="utf-8").read())
Output: scene "Idle_StaffCombo" (60 fps, 3 casts INTERVAL apart), Assets/Blender/StaffCombo/staff_combo_moves.lua

DESIGN BRIEF (anim-vfx-standard)
  Verb     : CAST / HURL - the mage never touches the target; the staff aims, an orb of arcane power leaves the crystal.
  Cast 1   : right hand only. Staff drawn back beside the hip, then a quick forward jab that stops with the crystal pointing at the
             target (strike = release, 0.26 s). Free hand flicks back for balance.
  Cast 2   : a sideways flick: crystal sweeps from the right across to the front-left (strike 0.26 s) - the orb leaves on a curve.
  Cast 3   : finisher - staff raised upright over the head with BOTH hands (left grips the shaft), a short charge, then both hands drive
             the crystal forward (strike 0.44 s). Bigger orb, longer hold.
  Hierarchy: 1 and 2 are light and quick, 3 charges and holds on the release.
  Idle     : every move STARTS and ENDS on the first key of the Staff idle (class_idles.py staff_pose(0)).
Conventions: items in CHARACTER space (+X right, -Z forward). Rhold = (grip, head, edge); head = item +Y = shaft toward the crystal.
  Lon = the left hand also grips the shaft `slide` further along +Y. Lfree = (wrist, finger, up) for the empty left hand.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
IDLE_ONLY = "__none__"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_idles.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "StaffCombo")
INTERVAL = 1.1
CRYSTAL = (0.0, 3.68, 0.0)  # orb origin in item space (studs along the shaft)

_idle_spec = IDLES["Staff"]
_idle_move = build_idle(_idle_spec)
IDLE0 = _idle_move["Keys"][0]["pose"]


def K(t, ease, root, waist, rf, lf, Rh, left, neck=(-3, 14, 0), rpole=(1, -1, 0.2), lpole=(-1, -0.6, -0.2)):
    """left = ("free", wrist, finger, up) or ("on", slide)"""
    k = {"t": t, "ease": ease, "root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
         "Rhold": Rh, "rpole": rpole, "lpole": lpole}
    if left[0] == "on":
        k["Lon"] = left[1]
    else:
        k["Lfree"] = (left[1], left[2], left[3])
    return k


UP = (0, -1, 0)
MOVES_SRC = {
    # 1) draw back beside the hip, jab forward and stop with the crystal on the target
    "StaffCast1": {"Strike": 0.26, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.14, "out", ((0.04, -0.14, 0.10), (5, -26, 0)), (-4, -22, 0), (0.42, 0.05, -20, 0), (-0.42, -0.1, 14, 0),
          ((0.95, -0.25, 0.05), (0.15, 0.85, 0.55), (1, 0, 0)),
          ("free", (-0.6, -0.1, -0.7), (-0.1, 0.3, -1.0), UP), neck=(-2, 22, 0)),
        K(0.26, "in", ((0.0, -0.10, -0.12), (3, 6, 0)), (-6, 8, 0), (0.42, 0.05, -12, 0), (-0.42, -0.1, 14, 0),
          ((0.72, 0.05, -0.95), (-0.1, 0.45, -1.0), (1, 0, 0)),
          ("free", (-0.65, -0.2, -0.6), (-0.3, 0.2, -1.0), UP), neck=(-3, 4, 0)),
        K(0.40, "out", ((0.0, -0.10, -0.10), (3, 4, 0)), (-5, 6, 0), (0.42, 0.05, -12, 0), (-0.42, -0.1, 14, 0),
          ((0.74, 0.0, -0.90), (-0.1, 0.5, -1.0), (1, 0, 0)),
          ("free", (-0.65, -0.2, -0.6), (-0.3, 0.2, -1.0), UP), neck=(-3, 6, 0)),
        {"t": 0.70, "ease": "inout", "idle": True},
    ]},
    # 2) staff swung out to the right, flicked across to the front-left; the orb leaves on a curve
    "StaffCast2": {"Strike": 0.26, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.14, "out", ((0.05, -0.14, 0.06), (4, -34, 0)), (-3, -28, 0), (0.45, 0.10, -28, 0), (-0.42, -0.1, 12, 0),
          ((1.10, -0.10, -0.45), (0.60, 0.80, -0.3), (1, 0, 0)),
          ("free", (-0.6, -0.15, -0.7), (-0.2, 0.3, -1.0), UP), neck=(-2, 28, 0)),
        K(0.26, "in", ((-0.02, -0.10, -0.10), (3, 16, 0)), (-5, 14, 0), (0.45, 0.10, -8, 0), (-0.42, -0.1, 12, 0),
          ((0.45, 0.05, -1.0), (-0.45, 0.5, -0.95), (1, 0, 0)),
          ("free", (-0.7, -0.1, -0.55), (-0.4, 0.2, -1.0), UP), neck=(-3, -4, 0)),
        K(0.40, "out", ((-0.02, -0.10, -0.08), (3, 12, 0)), (-4, 10, 0), (0.45, 0.10, -8, 0), (-0.42, -0.1, 12, 0),
          ((0.50, 0.05, -0.95), (-0.4, 0.55, -0.95), (1, 0, 0)),
          ("free", (-0.7, -0.1, -0.55), (-0.4, 0.2, -1.0), UP), neck=(-3, -2, 0)),
        {"t": 0.70, "ease": "inout", "idle": True},
    ]},
    # 3) finisher: staff upright overhead with both hands, charge, then both hands drive the crystal forward
    "StaffCast3": {"Strike": 0.44, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.20, "out", ((0.0, -0.16, 0.06), (-4, -10, 0)), (3, -8, 0), (0.48, 0.20, -22, 0), (-0.48, 0.10, 22, 0),
          ((0.55, 0.95, -0.35), (0.05, 1.0, 0.1), (1, 0, 0)), ("on", -0.8), neck=(-8, 10, 0)),
        K(0.32, "out", ((0.0, -0.20, 0.10), (-8, -4, 0)), (6, -2, 0), (0.48, 0.25, -22, 0), (-0.48, 0.15, 22, 0),
          ((0.52, 1.00, -0.30), (0.05, 1.0, 0.15), (1, 0, 0)), ("on", -0.8), neck=(-10, 6, 0)),
        K(0.44, "in", ((0.0, -0.26, -0.28), (8, 4, 0)), (-10, 4, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.52, 0.25, -1.05), (0.0, 0.40, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        K(0.62, "linear", ((0.0, -0.26, -0.26), (7, 4, 0)), (-9, 4, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.55, 0.22, -1.0), (0.0, 0.45, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        {"t": 0.95, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["StaffCast1", "StaffCast2", "StaffCast3"]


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
    lines = ["\t-- ===== generated by Assets/Blender/scripts/staff_combo.py (Aether Staff 3-cast combo; start/end = Staff idle key 0) ====="]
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
    spec = IdleSpec("StaffCombo", "Mage staff 3-cast combo", total, 1, staff_pose,
                    holdR=dict(_idle_spec.holdR), meshesR=("Staff",),
                    camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
    spec.ref_torso = None
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "staff_combo_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_moves(moves))
    build_idle_preview(spec, seq)
    print("[STAFF COMBO] warnings:", warnings or "none", " total", total, "s")
    for i, name in enumerate(COMBO):
        st = i * INTERVAL + moves[name]["Strike"]
        W0 = idle_world_at(spec, seq, st)
        p = (W0["MountR"] @ T(*CRYSTAL)).translation
        pb = (idle_world_at(spec, seq, st - 0.1)["MountR"] @ T(*CRYSTAL)).translation
        low = min((idle_world_at(spec, seq, st + d / 60.0)["MountR"] @ T(*CRYSTAL)).translation.y for d in range(-8, 9))
        print(f"{name}: crystal at strike {tuple(round(v,2) for v in p)}  (0.1s earlier {tuple(round(v,2) for v in pb)})  lowest y {low:.2f}")
    return spec, seq, moves


SC_SPEC, SC_SEQ, SC_MOVES = run()
