"""Soul Grimoire basic combo (3 casts, RANGED) - user 2026-12-02: "สมุด ... โทนสีม่วง" (bright amethyst / orchid-magenta), ranged spirit shots.
Author -> preview in Blender (REAL R15 character + the real Soul Grimoire) -> export Lua moves for ReplicatedStorage.Shared.GrimoireMoves.

Run inside Blender (class_weapons.py must have been run first, the preview copies its meshes):
    exec(open(r"<repo>/Assets/Blender/scripts/grimoire_combo.py", encoding="utf-8").read())
Output: scene "Idle_GrimoireCombo" (60 fps, 3 casts INTERVAL apart), Assets/Blender/GrimoireCombo/grimoire_combo_moves.lua

DESIGN BRIEF (anim-vfx-standard)
  Verb     : SUMMON / COMMAND - the book hovers above the left palm the whole time; the right hand conducts, and spirits answer.
  Cast 1   : right hand lifts palm-up beside the book, then pushes flat forward at the target (strike 0.24 s).
  Cast 2   : right hand sweeps out to the right and across to the front-left like drawing a line of power (strike 0.24 s); the spirit curves.
  Cast 3   : finisher - both hands: the left palm lifts the book up and tips it toward the target, the right hand gathers overhead-front,
             a charge, then both drive forward and the book spits the biggest spirit (strike 0.46 s).
  Hierarchy: 1 and 2 are light and quick, 3 charges and holds.
  Idle     : every move STARTS and ENDS on the first key of the Grimoire idle (class_idles.py gri_pose(0)).
Conventions: character space (+X right, -Z forward). Lpalm / Rpalm = (wrist, finger, palm) of the OPEN hand. The book floats at a
  fixed offset above the left HAND (class_idles.py gri_float_world), so lifting the left hand lifts the book.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
IDLE_ONLY = "__none__"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_idles.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "GrimoireCombo")
INTERVAL = 1.1
BOOK_C = (0.0, 0.0, 0.0)

_idle_spec = IDLES["Grimoire"]
_idle_move = build_idle(_idle_spec)
IDLE0 = _idle_move["Keys"][0]["pose"]


def K(t, ease, root, waist, rf, lf, Rp, Lp, neck=(5, -2, 0), rpole=(1, -0.7, 0.4), lpole=(-1, -0.7, 0.1)):
    return {"t": t, "ease": ease, "root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
            "Rpalm": Rp, "Lpalm": Lp, "rpole": rpole, "lpole": lpole}


RF = (0.45, 0.0, -10, 0)
LF = (-0.45, -0.1, 8, 0)
L_IDLE = ((-0.75, 0.0, -1.0), (0.0, 0.05, -1.0), (0, 1, 0))

MOVES_SRC = {
    # 1) hand raised beside the shoulder (palm up), then driven flat at the target with a forward lean
    "GrimCast1": {"Strike": 0.24, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.13, "out", ((0.04, -0.18, 0.16), (-2, -12, 0)), (2, -12, 0), RF, LF,
          ((0.95, 0.75, -0.10), (0.30, 0.70, -0.50), (0, 1, -0.2)), ((-0.75, 0.12, -0.92), (0.0, 0.05, -1.0), (0, 1, 0)),
          neck=(3, 10, 0)),
        K(0.24, "in", ((0.0, -0.22, -0.28), (6, 14, 0)), (-6, 14, 0), (0.45, 0.10, -10, 0), (-0.45, -0.45, 8, 0),
          ((0.30, 0.50, -1.50), (-0.10, 0.10, -1.0), (0, 0.2, -1.0)), ((-0.70, 0.16, -1.12), (0.0, 0.05, -1.0), (0, 1, 0)),
          neck=(5, -4, 0)),
        K(0.38, "out", ((0.0, -0.21, -0.24), (5, 12, 0)), (-5, 12, 0), (0.45, 0.10, -10, 0), (-0.45, -0.45, 8, 0),
          ((0.34, 0.48, -1.42), (-0.10, 0.10, -1.0), (0, 0.2, -1.0)), ((-0.72, 0.12, -1.06), (0.0, 0.05, -1.0), (0, 1, 0)),
          neck=(5, -2, 0)),
        {"t": 0.68, "ease": "inout", "idle": True},
    ]},
    # 2) hand flung wide to the right, then swept across to the front-left
    "GrimCast2": {"Strike": 0.24, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.13, "out", ((0.06, -0.18, 0.10), (2, -26, 0)), (2, -22, 0), (0.55, 0.10, -25, 0), LF,
          ((1.10, 0.45, -0.35), (0.90, 0.20, -0.40), (-0.5, 0.3, -0.8)), ((-0.75, 0.10, -0.92), (0.0, 0.05, -1.0), (0, 1, 0)),
          neck=(3, 14, 0)),
        K(0.24, "in", ((-0.04, -0.22, -0.24), (6, 20, 0)), (-5, 18, 0), (0.45, 0.10, 0, 0), (-0.45, -0.45, 14, 0),
          ((-0.10, 0.50, -1.45), (-0.70, 0.10, -1.0), (-0.3, 0.2, -1.0)), ((-0.70, 0.14, -1.10), (0.0, 0.05, -1.0), (0, 1, 0)),
          neck=(5, -8, 0)),
        K(0.38, "out", ((-0.04, -0.21, -0.20), (5, 18, 0)), (-4, 16, 0), (0.45, 0.10, 0, 0), (-0.45, -0.45, 14, 0),
          ((-0.18, 0.48, -1.38), (-0.75, 0.10, -1.0), (-0.3, 0.2, -1.0)), ((-0.72, 0.12, -1.05), (0.0, 0.05, -1.0), (0, 1, 0)),
          neck=(5, -6, 0)),
        {"t": 0.68, "ease": "inout", "idle": True},
    ]},
    # 3) finisher: lean back, both hands raised with the book, charge, then both drive forward in a deep lunge
    "GrimCast3": {"Strike": 0.46, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.22, "out", ((0.0, -0.24, 0.20), (-8, -6, 0)), (6, -6, 0), RF, LF,
          ((0.70, 1.00, -0.35), (0.20, 0.80, -0.55), (0, 0.5, -1.0)), ((-0.58, 0.95, -0.55), (0.10, 0.60, -0.80), (0, 1, 0)),
          neck=(-6, 6, 0)),
        K(0.38, "inout", ((0.0, -0.28, 0.24), (-10, -4, 0)), (8, -4, 0), RF, LF,
          ((0.66, 1.06, -0.30), (0.20, 0.85, -0.50), (0, 0.5, -1.0)), ((-0.56, 1.02, -0.50), (0.10, 0.65, -0.75), (0, 1, 0)),
          neck=(-8, 4, 0)),
        K(0.46, "in", ((0.0, -0.40, -0.40), (14, 6, 0)), (-10, 6, 0), (0.45, 0.20, -10, 0), (-0.45, -0.80, 8, 0),
          ((0.34, 0.40, -1.52), (0.0, 0.05, -1.0), (0, 0.1, -1.0)), ((-0.50, 0.30, -1.38), (0.10, 0.10, -1.0), (0.1, 1, -0.3)),
          neck=(8, 0, 0)),
        K(0.64, "linear", ((0.0, -0.40, -0.38), (13, 6, 0)), (-9, 6, 0), (0.45, 0.20, -10, 0), (-0.45, -0.80, 8, 0),
          ((0.36, 0.38, -1.46), (0.0, 0.05, -1.0), (0, 0.1, -1.0)), ((-0.52, 0.30, -1.32), (0.10, 0.10, -1.0), (0.1, 1, -0.3)),
          neck=(8, 0, 0)),
        {"t": 0.98, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["GrimCast1", "GrimCast2", "GrimCast3"]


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
    lines = ["\t-- ===== generated by Assets/Blender/scripts/grimoire_combo.py (Soul Grimoire 3-cast combo; start/end = Grimoire idle key 0) ====="]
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
    spec = IdleSpec("GrimoireCombo", "Summoner grimoire 3-cast combo", total, 1, gri_pose,
                    meshesL=("GrimoireBack", "GrimoireFront"), floatLW=gri_float_world,
                    camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
    spec.ref_torso = None
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "grimoire_combo_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_moves(moves))
    build_idle_preview(spec, seq)
    print("[GRIMOIRE COMBO] warnings:", warnings or "none", " total", total, "s")
    for i, name in enumerate(COMBO):
        st = i * INTERVAL + moves[name]["Strike"]
        W0 = idle_world_at(spec, seq, st)
        W1 = idle_world_at(spec, seq, st - 0.1)
        print(f"{name}: right hand {tuple(round(v,2) for v in W0['RightHand'].translation)} (0.1s earlier {tuple(round(v,2) for v in W1['RightHand'].translation)})"
              f"  book {tuple(round(v,2) for v in W0['MountL'].translation)}")
    return spec, seq, moves


GC_SPEC, GC_SEQ, GC_MOVES = run()
