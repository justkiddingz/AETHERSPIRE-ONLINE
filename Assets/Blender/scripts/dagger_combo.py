"""Nightfang Dual Dagger basic combo (3 hits) - user 2026-12-02: "ทำท่าโจมตีของ Dagger ต่อเลย basic 3 ฮิต".
Author -> preview in Blender (REAL R15 character + the real Nightfang daggers) -> export Lua moves for ReplicatedStorage.Shared.DaggerMoves.

Run inside Blender (class_weapons.py must have been run first, the preview copies its meshes):
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_combo.py", encoding="utf-8").read())
Output: scene "Idle_DaggerCombo" (60 fps, 3 hits INTERVAL apart), Assets/Blender/DaggerCombo/dagger_combo_moves.lua

DESIGN BRIEF (anim-vfx-standard)
  Verb     : SLASH / FLURRY - two short blades, speed instead of weight. Hands alternate, the body stays low and coiled.
  Hit 1    : right dagger, rising-to-falling diagonal slash, high right -> low left (strike 0.20 s). Left hand guards.
  Hit 2    : left dagger, mirrored slash high left -> low right (strike 0.20 s). Right hand pulls back for the next hit.
  Hit 3    : finisher - crouch, both daggers raised wide, a forward lunge with BOTH blades driving down and in (strike 0.34 s).
             Hands never cross each other (user rule from the axe: no crossed arms).
  Hierarchy: 1 and 2 are very quick, 3 is slower with a lunge and a hold on the impact.
  Idle     : every move STARTS and ENDS on the first key of the Daggers idle (class_idles.py dag_pose(0)).
Conventions: items are authored in CHARACTER space (+X right, -Z forward, 1 stud). Rhold/Lhold = (grip, head, edge).
  Head = item +Y = blade direction (idle: pointing down/forward = reverse grip). The right dagger's cutting edge is -edge
  (curve bows toward +X), the left dagger is mirrored: cutting edge is +edge. The `cut()` helper builds `edge` from the travel direction.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
IDLE_ONLY = "__none__"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_idles.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "DaggerCombo")
INTERVAL = 1.1
BLADE_R = (-0.14, 0.9, 0.0)  # point on the cutting edge in item space (right dagger; left is mirrored)
BLADE_L = (0.14, 0.9, 0.0)

_idle_spec = IDLES["Daggers"]
_idle_move = build_idle(_idle_spec)
IDLE0 = _idle_move["Keys"][0]["pose"]


def _v(x):
    return Vector(x)


def cut(head, travel, side):
    """edge vector for a dagger that must cut along `travel` (right: cutting edge = -edge, left: +edge)."""
    h = _v(head).normalized()
    t = _v(travel)
    p = t - h * t.dot(h)
    if p.length < 1e-4:
        p = Vector((1, 0, 0))
    p.normalize()
    e = -p if side == "R" else p
    return (round(e.x, 3), round(e.y, 3), round(e.z, 3))


def K(t, ease, root, waist, rf, lf, R, L, neck=(6, 26, 0), rpole=(1, -0.7, 0.2), lpole=(-1, -0.7, 0.2)):
    """R / L = (grip, head, travel) -> converted to (grip, head, edge)."""
    r = (R[0], R[1], cut(R[1], R[2], "R"))
    l = (L[0], L[1], cut(L[1], L[2], "L"))
    return {"t": t, "ease": ease, "root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
            "Rhold": r, "Lhold": l, "rpole": rpole, "lpole": lpole}


# idle references (dag_pose(0))
R_IDLE = ((0.8, -0.05, -0.25), (0.135, -0.9, -0.7), (1, 0, -0.2))
L_IDLE = ((-0.8, -0.2, -0.4), (-0.19, -0.95, -0.7), (1, 0, 0.2))
RF_IDLE = (0.55, 0.65, -50, 0)
LF_IDLE = (-0.55, -0.55, 25, 0)

MOVES_SRC = {
    # 1) right dagger: big coil back and up, then a fast diagonal from high right to low left
    "DaggerSlash1": {"Strike": 0.20, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.10, "out", ((0.10, -0.68, -0.05), (10, -32, 0)), (-8, -24, 0), (0.55, 0.70, -60, 0), (-0.55, -0.50, 22, 0),
          ((0.78, 0.30, -0.20), (0.25, -0.9, 0.3), (-1, -0.3, -0.5)),
          ((-1.00, -0.10, -0.50), (-0.2, -0.9, -0.6), (1, 0, 0.3)), neck=(6, 34, 0)),
        K(0.20, "in", ((-0.02, -0.74, -0.14), (14, 14, 0)), (-12, 18, 0), (0.55, 0.50, -35, 0), (-0.55, -0.55, 25, 0),
          ((-0.35, -0.25, -1.35), (-0.3, -0.6, -0.8), (-1, -0.5, -0.3)),
          ((-1.05, 0.00, -0.45), (-0.2, -0.9, -0.6), (1, 0, 0.3)), neck=(4, 6, 0)),
        K(0.34, "out", ((-0.04, -0.72, -0.12), (12, 18, 0)), (-10, 20, 0), (0.55, 0.50, -35, 0), (-0.55, -0.55, 25, 0),
          ((-0.55, -0.35, -1.25), (-0.4, -0.6, -0.7), (-1, -0.3, -0.2)),
          ((-1.05, 0.00, -0.45), (-0.2, -0.9, -0.6), (1, 0, 0.3)), neck=(4, 10, 0)),
        {"t": 0.62, "ease": "inout", "idle": True},
    ]},
    # 2) left dagger: mirrored, high left -> low right
    "DaggerSlash2": {"Strike": 0.20, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.10, "out", ((0.0, -0.68, 0.14), (10, -4, 0)), (-8, 8, 0), (0.55, 0.60, -45, 0), (-0.55, -0.55, 20, 0),
          ((1.00, -0.10, -0.50), (0.2, -0.9, -0.6), (-1, 0, -0.3)),
          ((-0.95, 0.50, 0.00), (-0.25, -0.9, 0.3), (1, -0.3, -0.5)), neck=(6, 6, 0)),
        K(0.20, "in", ((0.0, -0.74, -0.14), (14, -34, 0)), (-12, -26, 0), (0.55, 0.65, -55, 0), (-0.55, -0.50, 20, 0),
          ((1.05, 0.00, -0.45), (0.2, -0.9, -0.6), (-1, 0, -0.3)),
          ((0.35, -0.25, -1.35), (0.3, -0.6, -0.8), (1, -0.5, -0.3)), neck=(4, 34, 0)),
        K(0.34, "out", ((0.02, -0.72, -0.12), (12, -36, 0)), (-10, -28, 0), (0.55, 0.65, -55, 0), (-0.55, -0.50, 20, 0),
          ((1.05, 0.00, -0.45), (0.2, -0.9, -0.6), (-1, 0, -0.3)),
          ((0.55, -0.35, -1.25), (0.4, -0.6, -0.7), (1, -0.3, -0.2)), neck=(4, 34, 0)),
        {"t": 0.62, "ease": "inout", "idle": True},
    ]},
    # 3) finisher: sink, both blades raised wide, lunge forward driving both down and in
    "DaggerSlash3": {"Strike": 0.34, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.16, "out", ((0.0, -0.88, 0.18), (8, -20, 0)), (-6, -14, 0), (0.60, 0.80, -45, 0), (-0.60, -0.30, 15, 0),
          ((1.25, 0.55, 0.15), (0.3, -0.9, 0.2), (-1, -0.2, -0.3)),
          ((-1.25, 0.45, 0.05), (-0.3, -0.9, 0.2), (1, -0.2, -0.3)), neck=(6, 18, 0)),
        K(0.28, "out", ((0.0, -0.74, 0.08), (4, -10, 0)), (-2, -6, 0), (0.60, 0.80, -45, 0), (-0.60, -0.30, 15, 0),
          ((0.95, 0.85, 0.00), (0.2, -0.9, -0.2), (0, -0.3, -1)),
          ((-0.95, 0.80, -0.05), (-0.2, -0.9, -0.2), (0, -0.3, -1)), neck=(2, 10, 0)),
        K(0.34, "in", ((0.0, -0.92, -0.58), (22, -4, 0)), (-14, 0, 0), (0.55, 0.20, -30, 0), (-0.60, -0.80, 10, 0),
          ((0.52, -0.25, -1.38), (0.15, -0.5, -0.9), (-0.4, -0.5, -1)),
          ((-0.52, -0.25, -1.38), (-0.15, -0.5, -0.9), (0.4, -0.5, -1)), neck=(10, 4, 0)),
        K(0.52, "linear", ((0.0, -0.92, -0.55), (20, -4, 0)), (-12, 0, 0), (0.55, 0.20, -30, 0), (-0.60, -0.80, 10, 0),
          ((0.55, -0.28, -1.33), (0.15, -0.5, -0.9), (-0.4, -0.5, -1)),
          ((-0.55, -0.28, -1.33), (-0.15, -0.5, -0.9), (0.4, -0.5, -1)), neck=(10, 4, 0)),
        {"t": 0.86, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["DaggerSlash1", "DaggerSlash2", "DaggerSlash3"]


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


def tip_world(spec, seq, t, hand="R", p=None):
    W = idle_world_at(spec, seq, t)
    q = p or (BLADE_R if hand == "R" else BLADE_L)
    return (W["Mount" + hand] @ T(*q)).translation


JOINT_ORDER = IDLE_JOINTS


def export_moves(moves):
    lines = ["\t-- ===== generated by Assets/Blender/scripts/dagger_combo.py (Nightfang dual dagger 3-hit combo; start/end = Daggers idle key 0) ====="]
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
    spec = IdleSpec("DaggerCombo", "Shadow dual dagger 3-hit combo", total, 1, dag_pose,
                    holdR=dict(_idle_spec.holdR), holdL=dict(_idle_spec.holdL),
                    meshesR=("DaggerR",), meshesL=("DaggerL",),
                    camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
    spec.ref_torso = None
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "dagger_combo_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_moves(moves))
    build_idle_preview(spec, seq)
    print("[DAGGER COMBO] warnings:", warnings or "none", " total", total, "s")
    for i, name in enumerate(COMBO):
        st = i * INTERVAL + moves[name]["Strike"]
        for hand, sgn in (("R", -1), ("L", 1)):
            W0 = idle_world_at(spec, seq, st)
            W1 = idle_world_at(spec, seq, st - 0.03)
            q = BLADE_R if hand == "R" else BLADE_L
            face = sgn * (W0["Mount" + hand].to_3x3() @ Vector((1, 0, 0)))  # item cutting-edge side (character space)
            vel = (W0["Mount" + hand] @ T(*q)).translation - (W1["Mount" + hand] @ T(*q)).translation
            c = face.normalized().dot(vel.normalized()) if vel.length > 1e-5 else 0
            low = min(tip_world(spec, seq, st + d / 60.0, hand, qq).y for d in range(-8, 9) for qq in (q, (0, 1.3, 0)))
            p = tip_world(spec, seq, st, hand)
            print(f"{name} {hand}: edge faces travel cos={c:.2f}  speed={vel.length*60/3:.1f}  lowest y {low:.2f} (ground {GROUND_Y})  strike {tuple(round(v,2) for v in p)}")
    return spec, seq, moves


DC_SPEC, DC_SEQ, DC_MOVES = run()
