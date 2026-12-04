"""Stormcaller Bow basic combo (3 shots, RANGED) - user 2026-12-02: "ต่อไปทำธนู" -> basic 3-hit + new VFX, amber/ember colour.
Author -> preview in Blender (REAL R15 character + the real Stormcaller Bow) -> export Lua moves for ReplicatedStorage.Shared.BowComboMoves.

Run inside Blender (class_weapons.py + bow idle meshes must exist, like the other combos):
    exec(open(r"<repo>/Assets/Blender/scripts/bow_combo.py", encoding="utf-8").read())
Output: scene "Idle_BowCombo" (60 fps, 3 shots INTERVAL apart), Assets/Blender/BowCombo/bow_combo_moves.lua

DESIGN BRIEF (anim-vfx-standard)
  Verb     : DRAW and LOOSE - precision and speed. The ranger stands side-on, bow arm out, string hand at the cheek.
  Shot 1   : quick aimed shot: smooth draw to the cheek, a breath of hold, release (strike 0.22 s).
  Shot 2   : snap shot: bow canted, lower stance, faster draw, the string hand flicks away (strike 0.20 s).
  Shot 3   : finisher - sink low, long deep draw (arm trembles a touch), hold, then a hard release with a big recoil (strike 0.50 s).
  Hierarchy: 1 and 2 are light and fast, 3 charges and holds, heavier recoil.
  Idle     : every move STARTS and ENDS on the first key of the Bow idle (class_idles.py bow_pose(0)).
Conventions: items in CHARACTER space (+X right, -Z forward), not chest space (ref_torso None) -> the body yaw is applied by hand:
  with root yaw -52 the left shoulder sits near (-0.42, 0.5, -0.6) and the right near (0.42, 0.5, 0.6).
  Lhold = (grip, head, edge) of the bow in the LEFT hand; Rfree = (wrist, finger, up) = the string hand.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
IDLE_ONLY = "__none__"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_idles.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "BowCombo")
INTERVAL = 1.1

_idle_spec = IDLES["Bow"]
_idle_move = build_idle(_idle_spec)
IDLE0 = _idle_move["Keys"][0]["pose"]


def K(t, ease, root, waist, rf, lf, Lh, Rf, neck=(2, 20, 0), rpole=(1, -0.7, 0.4), lpole=(-1, -0.6, 0.2)):
    return {"t": t, "ease": ease, "root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
            "Lhold": Lh, "Rfree": Rf, "rpole": rpole, "lpole": lpole}


E = (1, 0, 0)
UP = (0, 1, 0)
MOVES_SRC = {
    # 1) aimed shot
    "BowShot1": {"Strike": 0.22, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.16, "out", ((0.03, -0.30, 0.04), (3, -52, 0)), (-3, -14, 0), (0.55, 0.35, -40, 0), (-0.45, -0.35, 15, 0),
          ((-0.45, 0.40, -1.85), (0.12, 1.0, -0.06), E), ((0.22, 0.48, -0.50), (0.0, 0.1, -1.0), UP), neck=(2, 54, 0)),
        K(0.22, "in", ((0.03, -0.30, 0.08), (3, -54, 0)), (-3, -15, 0), (0.55, 0.35, -40, 0), (-0.45, -0.35, 15, 0),
          ((-0.45, 0.42, -1.78), (0.14, 1.0, 0.0), E), ((0.55, 0.40, -0.12), (0.2, 0.1, -1.0), UP), neck=(2, 54, 0)),
        K(0.36, "out", ((0.02, -0.30, 0.06), (3, -50, 0)), (-3, -14, 0), (0.55, 0.35, -40, 0), (-0.45, -0.35, 15, 0),
          ((-0.45, 0.40, -1.80), (0.12, 1.0, -0.04), E), ((0.45, 0.28, -0.20), (0.2, 0.0, -1.0), UP), neck=(2, 52, 0)),
        {"t": 0.62, "ease": "inout", "idle": True},
    ]},
    # 2) snap shot: bow canted, lower
    "BowShot2": {"Strike": 0.20, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.13, "out", ((0.04, -0.40, 0.02), (6, -44, 0)), (-6, -10, 0), (0.55, 0.30, -35, 0), (-0.45, -0.30, 10, 0),
          ((-0.40, 0.25, -1.80), (0.45, 1.0, -0.06), E), ((0.30, 0.40, -0.45), (0.0, 0.1, -1.0), UP), neck=(4, 46, 0)),
        K(0.20, "in", ((0.04, -0.40, 0.06), (6, -46, 0)), (-6, -11, 0), (0.55, 0.30, -35, 0), (-0.45, -0.30, 10, 0),
          ((-0.40, 0.27, -1.72), (0.47, 1.0, 0.0), E), ((0.62, 0.28, -0.05), (0.3, 0.0, -1.0), UP), neck=(4, 46, 0)),
        K(0.34, "out", ((0.04, -0.38, 0.04), (5, -42, 0)), (-5, -10, 0), (0.55, 0.30, -35, 0), (-0.45, -0.30, 10, 0),
          ((-0.40, 0.28, -1.76), (0.42, 1.0, -0.04), E), ((0.50, 0.15, -0.15), (0.3, -0.1, -1.0), UP), neck=(4, 44, 0)),
        {"t": 0.60, "ease": "inout", "idle": True},
    ]},
    # 3) finisher: sink, deep long draw, hold, hard release
    "BowShot3": {"Strike": 0.50, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.22, "out", ((0.04, -0.52, 0.10), (6, -58, 0)), (-6, -16, 0), (0.55, 0.40, -45, 0), (-0.45, -0.40, 18, 0),
          ((-0.50, 0.50, -1.82), (0.10, 1.0, -0.08), E), ((0.10, 0.52, -0.30), (0.0, 0.1, -1.0), UP), neck=(4, 60, 0)),
        K(0.42, "inout", ((0.04, -0.56, 0.12), (7, -60, 0)), (-7, -17, 0), (0.55, 0.40, -45, 0), (-0.45, -0.40, 18, 0),
          ((-0.50, 0.54, -1.84), (0.10, 1.0, -0.08), E), ((0.24, 0.55, -0.32), (0.0, 0.1, -1.0), UP), neck=(4, 62, 0)),
        K(0.50, "in", ((0.04, -0.54, 0.18), (7, -62, 0)), (-7, -17, 0), (0.55, 0.40, -45, 0), (-0.45, -0.40, 18, 0),
          ((-0.50, 0.58, -1.70), (0.14, 1.0, 0.04), E), ((0.52, 0.45, -0.10), (0.3, 0.1, -1.0), UP), neck=(4, 62, 0)),
        K(0.66, "out", ((0.04, -0.50, 0.14), (6, -56, 0)), (-6, -16, 0), (0.55, 0.40, -45, 0), (-0.45, -0.40, 18, 0),
          ((-0.50, 0.50, -1.76), (0.10, 1.0, -0.02), E), ((0.50, 0.20, -0.15), (0.3, 0.0, -1.0), UP), neck=(4, 58, 0)),
        {"t": 0.98, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["BowShot1", "BowShot2", "BowShot3"]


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
    lines = ["\t-- ===== generated by Assets/Blender/scripts/bow_combo.py (Stormcaller Bow 3-shot combo; start/end = Bow idle key 0) ====="]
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
    spec = IdleSpec("BowCombo", "Ranger bow 3-shot combo", total, 1, bow_pose,
                    holdL=dict(_idle_spec.holdL), meshesL=("Bow",),
                    camera=((-8.5, -11.5, 4.2), (0.0, 0.0, 2.8), 34))
    spec.ref_torso = None
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "bow_combo_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_moves(moves))
    build_idle_preview(spec, seq)
    print("[BOW COMBO] warnings:", warnings or "none", " total", total, "s")
    for i, name in enumerate(COMBO):
        st = i * INTERVAL + moves[name]["Strike"]
        W0 = idle_world_at(spec, seq, st)
        W1 = idle_world_at(spec, seq, st - 0.1)
        print(f"{name}: bow mount {tuple(round(v,2) for v in W0['MountL'].translation)}  right hand {tuple(round(v,2) for v in W0['RightHand'].translation)}"
              f"  (0.1s earlier {tuple(round(v,2) for v in W1['RightHand'].translation)})")
    return spec, seq, moves


if not globals().get("BOW_SKILLS_MODE"):
    BC_SPEC, BC_SEQ, BC_MOVES = run()
