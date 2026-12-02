"""Berserker GREATSWORD basic combo (3 hits) - user 2026-12-03: change Berserker to a greatsword; new idle and a whole new moveset.
(File keeps its old name axe_combo.py; the weapon type key is still "Axe", the moves are still AxeChop1/AxeSweep2/AxeSlam3 so Config/FX keep working.)
Author -> preview in Blender (REAL R15 character + the real Greatsword mesh) -> export Lua moves for ReplicatedStorage.Shared.AxeMoves.

Run inside Blender (class_weapons.py must have been run first, the preview copies its meshes):
    exec(open(r"<repo>/Assets/Blender/scripts/axe_combo.py", encoding="utf-8").read())
Output: scene "Idle_AxeCombo" (60 fps, 3 hits INTERVAL apart), Assets/Blender/AxeCombo/axe_combo_moves.lua

DESIGN BRIEF (anim-vfx-standard)
  Verb     : CLEAVE - one huge two-handed blade, wide arcs, the cutting edge always leads, weight from the whole body.
  Hit 1    : horizontal sweep. Coil right with the blade drawn back behind the hip -> unwind -> flat sweep right to left (strike 0.36 s).
  Hit 2    : rising reverse slash. Blade swung low to the left, the body turns, a stepping cut from low-left up to high-right (strike 0.34 s).
  Hit 3    : finisher (user 2026-12-03). Deep coil with the blade cocked over the RIGHT shoulder -> stepping diagonal cut from the right shoulder to the low left (strike 0.52 s).
  Hierarchy: 1 and 2 are quick and wide, 3 is a slow big overhead with a long hold on the impact.
  Idle     : every move STARTS and ENDS on the first key of the Axe (greatsword) idle (class_idles.py axe_pose(0)).
Conventions: items authored in CHARACTER space (+X right, -Z forward, 1 stud). Rhold = (grip point, head direction = item +Y, back-edge
  direction = item +X). The Greatsword CUTTING edge is item -X (the toothed back is +X), so the cutting direction is -edge. The left hand
  grips the same hilt `Lon` studs along +Y (negative = toward the pommel).
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
IDLE_ONLY = "__none__"  # load the idle definitions without building their scenes
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "class_idles.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "AxeCombo")
INTERVAL = 1.6  # preview spacing so hits do not overlap (game: Config.Weapons.Axe.Interval)
AXE_BLADE = (-0.25, 3.0, 0.0)  # point on the cutting edge in item space (studs)
AXE_HEAD_TOP = (0.0, 3.7, 0.0)

# ---------------------------------------------------------------- the idle pose every move starts / ends on
_idle_spec = IDLES["Axe"]
_idle_move = build_idle(_idle_spec)
IDLE0 = _idle_move["Keys"][0]["pose"]
HOLD_R = dict(_idle_spec.holdR)

LF_STEP = (-0.7, -0.35, 12, 0)
RF_IDLE = (0.62, 0.25, -28, 0)

# key helper: all poses share one structure
def K(t, ease, root, waist, rf, lf, grip, head, edge, lon=-0.9, neck=(4, 14, 0), rpole=(1, -0.6, 0.3), lpole=(-1, -0.6, 0.2)):
    return {"t": t, "ease": ease, "root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
            "Rhold": (grip, head, edge), "Lon": lon, "rpole": rpole, "lpole": lpole}


# ---------------------------------------------------------------- the moves  (grip, head, edge = authored in character space)
def norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)


def sweep_edge(h):
    """back edge (item +X) for a flat right-to-left sweep: the cutting edge (-X) faces the travel direction."""
    hx, hy, hz = norm(h)
    return norm((-hz, 0.0, hx))


def rise_edge(h, h_next):
    """back edge for a cut where the tip travels from h toward h_next: minus the travel component perpendicular to h."""
    h = norm(h)
    d = [h_next[i] - h[i] for i in range(3)]
    dot = sum(d[i] * h[i] for i in range(3))
    t = [d[i] - dot * h[i] for i in range(3)]
    return norm(tuple(-c for c in t))


def SW(t, ease, root, waist, rf, lf, grip, head, lon=-0.4, neck=(2, 20, 0), **kw):
    return K(t, ease, root, waist, rf, lf, grip, norm(head), sweep_edge(head), lon=lon, neck=neck, **kw)


MOVES_SRC = {
    # 1) horizontal sweep right -> left, flat at chest height
    "AxeChop1": {"Strike": 0.36, "Keys": [
        {"t": 0.0, "idle": True},
        SW(0.14, "out", ((0.05, -0.58, 0.16), (6, -34, 0)), (6, -24, 0), (0.65, 0.32, -34, 0), (-0.70, -0.30, 14, 0),
           (0.70, 0.30, 0.20), (0.80, 0.15, 0.60), neck=(2, 30, 0)),
        SW(0.26, "out", ((0.06, -0.55, 0.22), (4, -52, 0)), (4, -40, 0), (0.65, 0.35, -40, 0), (-0.60, -0.25, 18, 0),
           (0.92, 0.20, 0.40), (0.90, 0.12, 0.45), neck=(2, 38, 0)),
        SW(0.32, "in", ((0.00, -0.55, -0.10), (-4, -16, 0)), (-2, -12, 0), (0.58, 0.20, -30, 0), (-0.58, -0.55, 18, 0),
           (0.62, -0.05, -0.55), (0.55, 0.10, -0.85), neck=(0, 14, 0)),
        SW(0.36, "in", ((-0.05, -0.62, -0.32), (-8, 24, 0)), (-6, 28, 0), (0.52, 0.40, -22, 0), (-0.55, -0.75, 20, 0),
           (-0.25, -0.10, -1.35), (-0.55, 0.05, -0.84), neck=(-2, -12, 0)),
        SW(0.50, "out", ((-0.08, -0.62, -0.32), (-8, 50, 0)), (-6, 44, 0), (0.52, 0.40, -22, 0), (-0.55, -0.75, 20, 0),
           (-0.90, -0.12, -1.00), (-0.95, 0.05, -0.15), neck=(-2, -26, 0)),
        SW(0.68, "linear", ((-0.08, -0.58, -0.30), (-6, 46, 0)), (-5, 40, 0), (0.52, 0.40, -22, 0), (-0.55, -0.75, 20, 0),
           (-0.88, -0.12, -0.98), (-0.95, 0.07, -0.12), neck=(-2, -24, 0)),
        {"t": 1.05, "ease": "inout", "idle": True},
    ]},
    # 2) rising reverse slash, low left -> high right, with a stepping body turn
    "AxeSweep2": {"Strike": 0.34, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.16, "out", ((0.00, -0.64, 0.10), (6, 26, 0)), (6, 20, 0), (0.62, 0.30, -26, 0), (-0.70, -0.30, 14, 0),
          (-0.15, -0.55, -0.45), norm((-0.75, -0.55, -0.35)), rise_edge((-0.75, -0.55, -0.35), (-0.30, -0.10, -0.95)), lon=-0.4, neck=(4, -18, 0)),
        K(0.26, "out", ((0.00, -0.66, 0.14), (7, 34, 0)), (7, 26, 0), (0.62, 0.30, -26, 0), (-0.70, -0.30, 14, 0),
          (-0.20, -0.60, -0.40), norm((-0.85, -0.50, -0.20)), rise_edge((-0.85, -0.50, -0.20), (-0.30, -0.10, -0.95)), lon=-0.4, neck=(4, -24, 0)),
        K(0.34, "in", ((0.02, -0.62, -0.36), (-8, -20, 0)), (-6, -12, 0), (0.50, 0.50, -12, 0), (-0.60, -0.80, 14, 0),
          (0.30, 0.10, -1.20), norm((0.05, 0.60, -0.80)), rise_edge((0.05, 0.60, -0.80), (0.75, 0.75, -0.25)), lon=-0.4, neck=(-2, 10, 0)),
        K(0.50, "out", ((0.02, -0.60, -0.30), (-6, -44, 0)), (-4, -34, 0), (0.50, 0.50, -12, 0), (-0.60, -0.80, 14, 0),
          (0.62, 0.45, -0.80), norm((0.75, 0.75, -0.25)), rise_edge((0.60, 0.70, -0.45), (0.85, 0.65, 0.05)), lon=-0.4, neck=(-2, 28, 0)),
        K(0.70, "linear", ((0.02, -0.58, -0.28), (-5, -40, 0)), (-3, -30, 0), (0.50, 0.50, -12, 0), (-0.60, -0.80, 14, 0),
          (0.60, 0.43, -0.78), norm((0.78, 0.70, -0.20)), rise_edge((0.60, 0.70, -0.45), (0.85, 0.65, 0.05)), lon=-0.4, neck=(-2, 26, 0)),
        {"t": 1.02, "ease": "inout", "idle": True},
    ]},
    # 3) finisher: coil low with the blade cocked over the RIGHT shoulder, then a stepping diagonal cut from the right shoulder down to the low left
    "AxeSlam3": {"Strike": 0.52, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.20, "out", ((0.10, -0.72, 0.22), (8, -44, 0)), (8, -32, 0), (0.65, 0.32, -34, 0), (-0.65, -0.20, 14, 0),
          (0.62, 0.55, 0.05), norm((0.55, 0.85, 0.45)), rise_edge((0.55, 0.85, 0.45), (0.10, 0.75, -0.65)), lon=-0.4, neck=(4, 32, 0)),
        K(0.36, "out", ((0.12, -0.78, 0.24), (8, -44, 0)), (8, -30, 0), (0.65, 0.35, -38, 0), (-0.60, -0.15, 16, 0),
          (0.48, 0.68, 0.18), norm((0.50, 0.80, 0.60)), rise_edge((0.50, 0.80, 0.60), (0.10, 0.75, -0.65)), lon=-0.4, neck=(4, 38, 0)),
        K(0.45, "in", ((0.00, -0.72, -0.15), (0, -20, 0)), (0, -12, 0), (0.58, 0.25, -30, 0), (-0.58, -0.45, 14, 0),
          (0.35, 0.80, -0.35), norm((0.10, 0.75, -0.65)), rise_edge((0.10, 0.75, -0.65), (-0.45, -0.55, -0.70)), lon=-0.4, neck=(0, 14, 0)),
        K(0.52, "in", ((-0.08, -0.80, -0.45), (-14, 16, 0)), (-12, 18, 0), (0.52, 0.40, -22, 0), (-0.55, -0.85, 12, 0),
          (0.00, -0.10, -1.55), norm((-0.45, -0.55, -0.70)), rise_edge((-0.45, -0.55, -0.70), (-1.0, -1.85, -0.75)), lon=-0.4, neck=(-4, -6, 0)),
        K(0.68, "out", ((-0.10, -0.85, -0.45), (-16, 30, 0)), (-12, 26, 0), (0.52, 0.40, -22, 0), (-0.55, -0.85, 12, 0),
          (-0.45, -0.02, -1.40), norm((-0.70, -0.45, -0.55)), rise_edge((-0.45, -0.55, -0.70), (-0.70, -0.50, -0.50)), lon=-0.4, neck=(-2, -14, 0)),
        K(1.00, "linear", ((-0.10, -0.82, -0.42), (-14, 28, 0)), (-10, 24, 0), (0.52, 0.40, -22, 0), (-0.55, -0.85, 12, 0),
          (-0.43, 0.00, -1.38), norm((-0.70, -0.45, -0.55)), rise_edge((-0.45, -0.55, -0.70), (-0.70, -0.50, -0.50)), lon=-0.4, neck=(-2, -12, 0)),
        {"t": 1.30, "ease": "inout", "idle": True},
    ]},
}
COMBO = ["AxeChop1", "AxeSweep2", "AxeSlam3"]


def build_moves():
    warnings.clear()
    _idle_spec.ref_torso = None  # character-space items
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
    """the 3 hits one after another, INTERVAL apart, as ONE move (for the preview)."""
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


def tip_world(spec, seq, t, p=AXE_BLADE):
    W = idle_world_at(spec, seq, t)
    return (W["MountR"] @ T(*p)).translation


JOINT_ORDER = IDLE_JOINTS


def export_moves(moves):
    lines = ["\t-- ===== generated by Assets/Blender/scripts/axe_combo.py (Greatsword 3-hit combo; start/end = Axe idle key 0) ====="]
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
    spec = IdleSpec("AxeCombo", "Berserker greatsword 3-hit combo", total, 1, axe_pose, holdR=HOLD_R, meshesR=("Greatsword",),
                    camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
    spec.ref_torso = None
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "axe_combo_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_moves(moves))
    # the preview helper rebuilds ref_torso only in build_idle(); idle_world_at does not need it
    build_idle_preview(spec, seq)
    print("[AXE COMBO] warnings:", warnings or "none", " total", total, "s")
    for i, name in enumerate(COMBO):
        st = i * INTERVAL + moves[name]["Strike"]
        p = tip_world(spec, seq, st)
        W0 = idle_world_at(spec, seq, st)
        W1 = idle_world_at(spec, seq, st - 0.03)
        face = -(W0["MountR"].to_3x3() @ Vector((1, 0, 0)))  # item -X = the blade side (character space)
        vel = (W0["MountR"] @ T(*AXE_BLADE)).translation - (W1["MountR"] @ T(*AXE_BLADE)).translation
        print(f"   blade faces {tuple(round(v,2) for v in face)}  cos(facing, travel) = {face.normalized().dot(vel.normalized()):.2f}")
        low = min(tip_world(spec, seq, st + d / 60.0, q).y for d in range(-12, 13) for q in (AXE_BLADE, AXE_HEAD_TOP, (0.0, 3.7, 0), (-0.25, 1.5, 0)))
        print(f"   lowest blade y within +-0.2 s: {low:.2f}")
        print(f"{name}: strike blade (roblox) {tuple(round(v, 2) for v in p)}   ground y {GROUND_Y}")
    return spec, seq, moves


AC_SPEC, AC_SEQ, AC_MOVES = run()
