"""Galewind Spear: guard stance (idle) + basic 3-hit combo.  Author -> preview in Blender -> export to SwordMoves.

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/spear_combo.py", encoding="utf-8").read())
Outputs: scene "SpearCombo" (stance -> hit 1 -> hit 2 -> hit 3 back to back, tip trails, HIT markers)
         Assets/Blender/SpearMoves/spear_combo_moves.lua (SPEAR_STANCE + SpearThrust1/2/3 for SwordMoves)

Keys: "spear": (right-hand grip point, head direction, blade-width direction) in character space, feet "rf"/"lf"
= (x, z, yaw, lift), "root" = ((x,y,z),(rx,ry,rz)), "waist" = (rx,ry,rz).  Y + = turn left, X - = lean forward.
  Stance : bladed low guard - left side forward, spear level at the hip pointing ahead, head slightly up
  Hit 1  : quick straight thrust from the guard (short step with the left foot)
  Hit 2  : pull back + twisting thrust that crosses from the right (step through with the right foot)
  Hit 3  : finisher - sink low and draw the spear far back, then a long lunge thrust (lean only, no travel)
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "spear_anim_common.py"), encoding="utf-8").read())

FWD = (-0.08, 0.10, -1.0)
EDGE = (1, 0, 0)
GUARD = {"root": ((0, 0, 0), (0, -10, 0)), "waist": (-4, -28, 0),
         "spear": ((0.62, -0.38, 0.05), (-0.18, 0.16, -1.0), EDGE)}

warnings.clear()
STANCE_SOLVED = solve_spear_key(dict(GUARD, t=0), "Stance")
SPEAR_STANCE_KEY = dict(STANCE_SOLVED)
for _j, _m in SPEAR_LEGS_REST.items():
    SPEAR_STANCE_KEY[_j] = _m.copy()
ST = {"t": 0.0, "fk": SPEAR_STANCE_KEY}

HIT1 = MoveSpec(
    name="SpearThrust1", scene="SpearCombo", end=0.55, strikes=(0.22,), title="spear_combo.py - hit 1: quick thrust",
    keys=[
        ST,
        {"t": 0.11, "ease": "out", "root": ((0.05, -0.12, 0.12), (2, -30, 0)), "waist": (0, -22, 0),
         "rf": (0.42, 0.25, -25, 0), "lf": (-0.32, -0.35, 0, 0.12),
         "spear": ((0.85, -0.25, 0.95), (-0.16, 0.12, -1.0), EDGE), "slide": 1.45},
        {"t": 0.22, "ease": "in", "root": ((0, -0.3, -0.35), (-8, -38, 0)), "waist": (-8, -22, 0),
         "rf": (0.42, 0.3, -30, 0), "lf": (-0.32, -0.85, 0, 0),
         "spear": ((0.32, -0.02, -1.2), (-0.04, 0.06, -1.0), EDGE), "slide": 0.7},
        {"t": 0.32, "ease": "out", "root": ((0, -0.3, -0.35), (-8, -38, 0)), "waist": (-8, -22, 0),
         "rf": (0.42, 0.3, -30, 0), "lf": (-0.32, -0.85, 0, 0),
         "spear": ((0.3, -0.01, -1.25), (-0.04, 0.06, -1.0), EDGE), "slide": 0.7},
        {"t": 0.55, "ease": "inout", "fk": SPEAR_STANCE_KEY},
    ])

HIT2 = MoveSpec(
    name="SpearThrust2", scene="SpearCombo", end=0.6, strikes=(0.26,), title="spear_combo.py - hit 2: twisting thrust",
    keys=[
        ST,
        {"t": 0.13, "ease": "out", "root": ((0.05, -0.2, 0.1), (0, -55, 0)), "waist": (2, -30, 0),
         "rf": (0.45, 0.35, -40, 0), "lf": (-0.35, -0.3, -10, 0),
         "spear": ((0.85, -0.15, 0.55), (-0.3, 0.2, -1.0), (0.95, 0.3, 0))},
        # in-between: spear already level and pointing ahead while the body turns through (no flip)
        {"t": 0.2, "ease": "in", "root": ((0.02, -0.26, -0.15), (-5, -32, 0)), "waist": (-4, -14, 0),
         "rf": (0.4, -0.2, -25, 0.15), "lf": (-0.38, -0.1, 0, 0),
         "spear": ((0.55, -0.05, -0.2), (-0.12, 0.12, -1.0), (0.85, 0.5, 0)), "slide": 1.1},
        {"t": 0.26, "ease": "in", "root": ((0, -0.32, -0.45), (-10, -5, 0)), "waist": (-10, 5, 0),
         "rf": (0.35, -0.75, -10, 0), "lf": (-0.4, 0.05, 10, 0),
         "spear": ((0.15, 0.05, -1.05), (-0.02, 0.08, -1.0), (0.7, 0.7, 0)), "slide": 0.9},
        {"t": 0.36, "ease": "out", "root": ((0, -0.32, -0.45), (-10, -5, 0)), "waist": (-10, 5, 0),
         "rf": (0.35, -0.75, -10, 0), "lf": (-0.4, 0.05, 10, 0),
         "spear": ((0.14, 0.06, -1.1), (-0.02, 0.08, -1.0), (0.7, 0.7, 0)), "slide": 0.9},
        {"t": 0.6, "ease": "inout", "fk": SPEAR_STANCE_KEY},
    ])

HIT3 = MoveSpec(
    name="SpearThrust3", scene="SpearCombo", end=0.9, strikes=(0.42,), title="spear_combo.py - hit 3: lunge thrust",
    # (user 2026-12-01: no real travel - the lunge is only a lean / long step, the body stays in place)
    keys=[
        ST,
        # sink low, spear drawn far back (anticipation)
        {"t": 0.28, "ease": "out", "root": ((0.1, -0.55, 0.35), (4, -45, 0)), "waist": (4, -25, 0),
         "rf": (0.5, 0.55, -40, 0), "lf": (-0.4, -0.45, -5, 0),
         "spear": ((0.95, -0.35, 1.0), (-0.2, 0.05, -1.0), EDGE), "rpole": (1, -0.5, 0.6)},
        # explosive lunge: long front step, body low and forward, both arms drive the spear out
        {"t": 0.42, "ease": "in", "root": ((0, -0.75, -0.6), (-14, -40, 0)), "waist": (-10, -20, 0),
         "rf": (0.5, 0.9, -40, 0), "lf": (-0.35, -1.35, 0, 0),
         "spear": ((0.3, -0.25, -1.05), (-0.03, 0.02, -1.0), EDGE)},
        {"t": 0.6, "ease": "out", "root": ((0, -0.75, -0.6), (-14, -40, 0)), "waist": (-10, -20, 0),
         "rf": (0.5, 0.9, -40, 0), "lf": (-0.35, -1.35, 0, 0),
         "spear": ((0.3, -0.25, -1.1), (-0.03, 0.02, -1.0), EDGE)},
        {"t": 0.9, "ease": "inout", "fk": SPEAR_STANCE_KEY},
    ])

STANCE_SPEC = MoveSpec(name="SpearStance", scene="SpearCombo", end=0.6, title="stance",
                       keys=[ST, dict(ST, t=0.6)])

warnings_all = list(warnings)
seq, t0, moves = [], 0.0, {}
for spec in (STANCE_SPEC, HIT1, HIT2, HIT3):
    warnings.clear()
    mv = build_spear_move(spec)
    warnings_all += warnings
    moves[spec.name] = mv
    seq.append((spec, mv, t0))
    t0 += spec.end + (0.05 if spec is not STANCE_SPEC else 0)

os.makedirs(SPEAR_OUT_DIR, exist_ok=True)
with open(os.path.join(SPEAR_OUT_DIR, "spear_combo_moves.lua"), "w", encoding="utf-8") as fh:
    fh.write(export_stance(STANCE_SOLVED))
    for spec in (HIT1, HIT2, HIT3):
        fh.write(export_spear_move(spec, moves[spec.name]))
build_spear_preview("SpearCombo", seq, camera=((9.0, 2.0, 4.5), (0.0, -2.5, 2.0), 30), target_dist=7.0)
print("[SPEAR COMBO] warnings:", warnings_all or "none")
