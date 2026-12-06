"""BERSERKER GREATSWORD - all moves, authored fresh (user 2026-12-05: "new animations in Blender for EVERY move, show me first").
3 basic-combo moves + 11 skills, roster = docs/claude-memory/project-greatsword-skill-roster.md (config key is still "Axe").
Reuses the idle framework of axe_combo.py (real R15 character, real Greatsword mesh, character-space items, IK), exec'd below with its own
combo run skipped. Every move STARTS and ENDS on the Greatsword idle key 0.
Conventions (character space, +X right, +Y up, -Z forward): Rhold = (grip, head dir = item +Y, back-edge dir = item +X); the CUTTING edge is
item -X, so the back edge points AGAINST the travel of the blade (rise_edge / sweep_edge). Lon = left hand slide along the hilt (negative
toward the pommel). Left hand free: Lfree = (wrist, finger, palm-back up).
Movement that is NOT in the pose keys (dash / jump / hold) is applied to the BODY in the Blender preview only (BODY below) and exported as
comments, exactly like sws_skills.py: the game does it in code (SwordMoves.Moves[name]).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/greatsword_skills.py", encoding="utf-8").read())
Output: scene "Idle_GsSkills" (every move one after another, a timeline marker at the start of each), Assets/Blender/GreatswordSkills/greatsword_moves.lua
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "axe_combo.py"), encoding="utf-8").read()
_src = _src.replace("AC_SPEC, AC_SEQ, AC_MOVES = run()", "")
exec(_src)

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "GreatswordSkills")
MOVES_SRC.clear()
GAP = 0.5  # idle gap between two moves in the preview

# ---------------------------------------------------------------- helpers
RF0 = (0.65, 0.30, -30, 0)  # idle feet
LF0 = (-0.75, -0.40, 14, 0)


def E(h, to):
    """back edge for a cut whose blade head goes from direction h toward direction `to`."""
    return rise_edge(norm(h), norm(to))


def CUT(t, ease, root, waist, rf, lf, grip, head, to, lon=-0.4, neck=(2, 20, 0), **kw):
    h = norm(head)
    return K(t, ease, root, waist, rf, lf, grip, h, E(h, to), lon=lon, neck=neck, **kw)


def THR(t, ease, root, waist, rf, lf, grip, head, lon=-0.4, neck=(2, 10, 0), **kw):
    """thrust / static pose: edge up."""
    return K(t, ease, root, waist, rf, lf, grip, norm(head), (0.0, 1.0, 0.0), lon=lon, neck=neck, **kw)


def LR(t, ease, root, waist, rf, lf, grip, head, direction, lon=-0.4, neck=(2, 20, 0), **kw):
    """flat horizontal sweep: direction -1 = right-to-left, +1 = left-to-right."""
    h = norm(head)
    e = sweep_edge(h)
    if direction > 0:
        e = tuple(-c for c in e)
    return K(t, ease, root, waist, rf, lf, grip, h, e, lon=lon, neck=neck, **kw)


def FREE(k, wrist, finger, up=(0.0, 0.0, -1.0)):
    """swap the left hand from 'grips the hilt' to a free hand."""
    k.pop("Lon", None)
    k["Lfree"] = (wrist, finger, up)
    return k


RUN_A = (RF0[0], RF0[1], RF0[2], RF0[3])


def idle_key():
    return {"t": 0.0, "idle": True}


def end_key(t):
    return {"t": t, "ease": "inout", "idle": True}


# ---------------------------------------------------------------- the moves
MOVES_SRC.update({
    # ===== BASIC COMBO ======================================================================================================
    # B1 diagonal chop 1.0 s: blade cocked over the right shoulder (hold), then a stepping cut from high-right down to the low left. Strike 0.36
    "GsBasic1": {"Strike": 0.36, "Keys": [
        idle_key(),
        CUT(0.14, "out", ((0.10, -0.70, 0.20), (8, -40, 0)), (8, -30, 0), (0.65, 0.32, -34, 0), (-0.65, -0.20, 14, 0),
            (0.62, 0.55, 0.05), (0.55, 0.85, 0.45), (0.10, 0.75, -0.65), neck=(4, 30, 0)),
        CUT(0.26, "out", ((0.12, -0.76, 0.24), (9, -44, 0)), (9, -32, 0), (0.65, 0.35, -38, 0), (-0.60, -0.15, 16, 0),
            (0.50, 0.68, 0.18), (0.50, 0.80, 0.60), (0.10, 0.75, -0.65), neck=(4, 38, 0)),
        CUT(0.31, "in", ((0.00, -0.72, -0.12), (0, -20, 0)), (0, -12, 0), (0.58, 0.25, -30, 0), (-0.58, -0.45, 14, 0),
            (0.35, 0.80, -0.35), (0.10, 0.75, -0.65), (-0.45, -0.55, -0.70), neck=(0, 14, 0)),
        CUT(0.36, "in", ((-0.08, -0.80, -0.45), (-14, 16, 0)), (-12, 18, 0), (0.52, 0.40, -22, 0), (-0.55, -0.85, 12, 0),
            (0.00, -0.10, -1.55), (-0.45, -0.55, -0.70), (-1.0, -1.85, -0.75), neck=(-4, -6, 0)),
        CUT(0.52, "out", ((-0.10, -0.85, -0.45), (-16, 30, 0)), (-12, 26, 0), (0.52, 0.40, -22, 0), (-0.55, -0.85, 12, 0),
            (-0.45, -0.02, -1.40), (-0.70, -0.45, -0.55), (-0.70, -0.50, -0.50), neck=(-2, -14, 0)),
        CUT(0.75, "linear", ((-0.10, -0.82, -0.42), (-14, 28, 0)), (-10, 24, 0), (0.52, 0.40, -22, 0), (-0.55, -0.85, 12, 0),
            (-0.43, 0.00, -1.38), (-0.70, -0.45, -0.55), (-0.70, -0.50, -0.50), neck=(-2, -12, 0)),
        end_key(1.0),
    ]},
    # B2 backhand sweep 0.95 s: the blade is whipped far to the LEFT (coil), then a flat sweep left -> right through the front. Strike 0.34
    "GsBasic2": {"Strike": 0.34, "Keys": [
        idle_key(),
        LR(0.14, "out", ((-0.02, -0.66, 0.12), (5, 34, 0)), (5, 26, 0), (0.62, 0.30, -26, 0), (-0.70, -0.30, 14, 0),
           (-0.15, -0.20, -0.55), (-0.95, 0.10, -0.25), +1, neck=(4, -22, 0)),
        LR(0.26, "out", ((-0.02, -0.70, 0.18), (6, 46, 0)), (6, 32, 0), (0.62, 0.30, -26, 0), (-0.72, -0.28, 16, 0),
           (-0.40, -0.18, -0.35), (-1.0, 0.08, 0.05), +1, neck=(4, -30, 0)),
        LR(0.30, "in", ((0.00, -0.64, -0.12), (-2, 12, 0)), (-2, 8, 0), (0.58, 0.20, -28, 0), (-0.62, -0.50, 16, 0),
           (-0.05, -0.05, -1.10), (-0.55, 0.06, -0.85), +1, neck=(0, -8, 0)),
        LR(0.34, "in", ((-0.05, -0.62, -0.32), (-8, -26, 0)), (-6, -26, 0), (0.52, 0.40, -22, 0), (-0.55, -0.75, 20, 0),
           (0.30, -0.08, -1.40), (0.30, 0.05, -0.95), +1, neck=(-2, 14, 0)),
        LR(0.50, "out", ((-0.08, -0.62, -0.30), (-8, -52, 0)), (-6, -44, 0), (0.52, 0.40, -22, 0), (-0.55, -0.75, 20, 0),
           (0.88, -0.10, -0.95), (0.95, 0.06, -0.15), +1, neck=(-2, 24, 0)),
        LR(0.68, "linear", ((-0.08, -0.58, -0.30), (-6, -48, 0)), (-5, -42, 0), (0.52, 0.40, -22, 0), (-0.55, -0.75, 20, 0),
           (0.86, -0.10, -0.93), (0.95, 0.07, -0.12), +1, neck=(-2, 22, 0)),
        end_key(0.95),
    ]},
    # B3 overhead slam (finisher) 1.3 s: rise tall, blade tilted back behind the head, a held breath, then drop forward in a deep step.
    # Strike 0.52 - the blade ends pointing down-forward into the ground
    "GsBasic3": {"Strike": 0.52, "Keys": [
        idle_key(),
        CUT(0.20, "out", ((0.04, -0.32, 0.22), (-6, -14, 0)), (-6, -10, 0), (0.62, 0.30, -28, 0), (-0.62, -0.25, 12, 0),
            (0.62, 1.10, 0.05), (0.55, 0.85, 0.25), (0.0, 0.5, 0.9), neck=(-8, 18, 0)),
        CUT(0.38, "inout", ((0.06, -0.20, 0.30), (-14, -16, 0)), (-14, -12, 0), (0.62, 0.34, -28, 0), (-0.62, -0.25, 12, 0),
            (0.78, 1.20, 0.10), (0.78, 0.62, 0.30), (0.0, 0.5, 0.9), neck=(-12, 20, 0)),
        CUT(0.46, "in", ((0.00, -0.60, -0.12), (-4, -4, 0)), (-6, -2, 0), (0.58, 0.28, -24, 0), (-0.58, -0.70, 10, 0),
            (0.28, 0.70, -0.65), (0.05, 0.55, -0.85), (0.02, -0.60, -0.8), neck=(2, 6, 0)),
        CUT(0.52, "in", ((-0.04, -1.05, -0.80), (-16, 6, 0)), (-14, 4, 0), (0.55, 0.30, -22, 0), (-0.55, -1.40, 8, 0),
            (0.20, -0.55, -1.50), (0.02, -0.78, -0.62), (0.0, -0.9, -0.4), neck=(8, 2, 0)),
        CUT(0.78, "linear", ((-0.04, -1.02, -0.76), (-15, 6, 0)), (-13, 4, 0), (0.55, 0.30, -22, 0), (-0.55, -1.40, 8, 0),
            (0.20, -0.55, -1.46), (0.02, -0.78, -0.62), (0.0, -0.9, -0.4), neck=(8, 2, 0)),
        CUT(1.02, "out", ((0.00, -0.55, -0.20), (-4, -10, 0)), (-4, -8, 0), (0.60, 0.30, -26, 0), (-0.64, -0.50, 12, 0),
            (0.40, 0.10, -1.0), (0.1, 0.8, -0.6), (0.1, 1.0, -0.2), neck=(2, 12, 0)),
        end_key(1.3),
    ]},

    # ===== SKILLS ===========================================================================================================
    # S1 CINDER CLEAVE (single, dash-to-target, 3 hits 0.28 / 0.50 / 0.78) 1.0 s: deep crouch with the blade dragged low behind (0.10), cartoon
    # sprint (0.17 / 0.22, Travel in code), rising diagonal cut (0.28), blade carried over the shoulder, turning cut down (0.50), pull the sword to
    # the hip (0.62), two-hand THRUST through the target with a deep lunge (0.78, the heaviest)
    "GsCinderCleave": {"Strike": 0.28, "Strikes": (0.28, 0.50, 0.78), "Keys": [
        idle_key(),
        CUT(0.10, "out", ((0.10, -0.95, 0.30), (-6, -42, 0)), (-4, -30, 0), (0.70, 0.50, -35, 0), (-0.70, -0.55, 12, 0),
            (0.62, -0.72, 0.45), (0.32, -0.22, 0.92), (0.1, 0.0, 1.0), neck=(4, 32, 0)),
        CUT(0.17, "linear", ((0.00, -0.90, -0.10), (-14, -22, 0)), (-10, -14, 0), (0.45, -0.85, -8, 0.30), (-0.50, 0.75, 6, 0),
            (0.58, -0.70, 0.30), (0.30, -0.22, 0.92), (0.1, 0.0, 1.0), neck=(-6, 20, 0)),
        CUT(0.22, "linear", ((0.00, -0.90, -0.18), (-14, -10, 0)), (-10, -6, 0), (0.45, 0.75, -8, 0), (-0.45, -0.85, 6, 0.30),
            (0.45, -0.62, -0.20), (0.15, -0.35, -0.90), (0.0, 0.1, -1.0), neck=(-6, 8, 0)),
        CUT(0.28, "in", ((0.00, -0.75, -0.50), (-8, -15, 0)), (-6, -15, 0), (0.45, -0.50, -10, 0), (-0.40, 0.10, 10, 0),
            (0.30, 0.05, -1.25), (0.15, 0.25, -0.95), (0.60, 0.95, -0.20), neck=(-2, 6, 0)),
        CUT(0.38, "out", ((0.00, -0.65, -0.35), (-2, -30, 0)), (2, -25, 0), (0.45, -0.50, -10, 0), (-0.40, 0.10, 10, 0.10),
            (0.60, 1.15, -0.10), (0.30, 0.60, 0.75), (0.10, 0.75, -0.65), neck=(2, 24, 0)),
        CUT(0.50, "in", ((-0.05, -0.80, -0.55), (-15, 15, 0)), (-14, 15, 0), (0.45, 0.20, -20, 0), (-0.50, -0.90, 10, 0),
            (-0.10, -0.35, -1.85), (-0.55, -0.40, -0.75), (-1.0, -1.2, -0.60), neck=(-4, -8, 0)),
        THR(0.62, "out", ((0.00, -0.80, -0.10), (-2, -30, 0)), (0, -25, 0), (0.50, 0.40, -25, 0), (-0.40, -0.50, 10, 0),
            (0.65, -0.15, 0.30), (0.05, 0.05, -1.0), neck=(2, 18, 0)),
        THR(0.78, "in", ((0.00, -1.10, -1.00), (-18, -5, 0)), (-14, -5, 0), (0.50, 0.25, -25, 0), (-0.45, -1.45, 5, 0),
            (0.20, -0.10, -2.30), (0.0, 0.02, -1.0), neck=(8, 2, 0)),
        THR(0.88, "linear", ((0.00, -1.08, -0.98), (-17, -5, 0)), (-13, -5, 0), (0.50, 0.25, -25, 0), (-0.45, -1.45, 5, 0),
            (0.20, -0.08, -2.25), (0.0, 0.02, -1.0), neck=(8, 2, 0)),
        end_key(1.1),
    ]},
    # S2 SEARING UPPERCUT (single + DoT) 0.9 s: step in with the blade low and forward (0.12), then a vertical uppercut that stretches the whole body
    # up onto the toes (strike 0.22), a hold at the top, return
    "GsUppercut": {"Strike": 0.22, "Keys": [
        idle_key(),
        CUT(0.12, "out", ((0.05, -0.82, 0.05), (4, -34, 0)), (2, -26, 0), (0.65, 0.12, -30, 0), (-0.75, -0.95, 14, 0),
            (0.35, -0.78, -0.55), (0.10, -0.38, -0.90), (0.10, 0.2, -0.95), neck=(4, 26, 0)),
        CUT(0.18, "linear", ((0.02, -0.65, -0.12), (0, -22, 0)), (0, -16, 0), (0.62, 0.15, -26, 0.06), (-0.62, -0.95, 12, 0),
            (0.30, -0.30, -0.95), (0.02, 0.10, -0.95), (0.0, 0.9, -0.3), neck=(0, 14, 0)),
        CUT(0.22, "in", ((0.00, -0.30, -0.25), (6, -14, 0)), (4, -10, 0), (0.60, 0.20, -20, 0.18), (-0.55, -0.90, 10, 0),
            (0.40, 0.85, -1.00), (0.30, 0.90, -0.30), (0.0, 0.8, 0.5), neck=(-6, 8, 0)),
        CUT(0.36, "out", ((0.00, -0.18, -0.20), (-6, -12, 0)), (-6, -8, 0), (0.60, 0.22, -20, 0.22), (-0.55, -0.90, 10, 0),
            (0.50, 1.20, -0.60), (0.40, 0.90, 0.20), (0.0, 0.6, 0.8), neck=(-14, 6, 0)),
        CUT(0.56, "inout", ((0.02, -0.55, -0.12), (0, -22, 0)), (0, -16, 0), (0.62, 0.20, -26, 0), (-0.62, -0.60, 12, 0),
            (0.30, 0.25, -0.85), (-0.15, 0.90, -0.50), (-0.1, 0.8, -0.6), neck=(0, 14, 0)),
        end_key(0.9),
    ]},
    # S3 MAGMA CRUSHER (single, long stun) 1.25 s: sword raised vertical overhead with a half step (0.45), then it is turned over so the POMMEL
    # leads and is smashed into the chest of the target (strike 0.60), a hold while the target is down, return
    "GsMagmaCrusher": {"Strike": 0.60, "Keys": [
        idle_key(),
        THR(0.22, "out", ((0.05, -0.32, 0.16), (-4, -30, 0)), (-4, -22, 0), (0.64, 0.34, -30, 0), (-0.65, -0.30, 14, 0),
            (0.62, 1.00, -0.20), (0.50, 0.85, 0.30), neck=(-6, 22, 0)),
        THR(0.46, "inout", ((0.08, -0.15, 0.24), (-14, -28, 0)), (-14, -20, 0), (0.64, 0.34, -30, 0), (-0.68, -0.20, 14, 0.12),
            (0.78, 1.20, -0.05), (0.78, 0.62, 0.30), neck=(-12, 24, 0)),
        THR(0.55, "in", ((0.00, -0.55, -0.25), (-4, -14, 0)), (-6, -8, 0), (0.60, 0.28, -24, 0), (-0.60, -1.0, 10, 0),
            (0.22, 0.65, -0.95), (0.05, 0.45, 0.85), neck=(2, 10, 0)),
        THR(0.60, "in", ((-0.05, -0.85, -0.70), (-14, 10, 0)), (-12, 10, 0), (0.55, 0.30, -22, 0), (-0.55, -1.45, 8, 0),
            (0.15, 0.25, -1.55), (0.05, 0.12, 0.98), neck=(8, 0, 0)),
        THR(0.95, "linear", ((-0.05, -0.83, -0.68), (-13, 10, 0)), (-11, 10, 0), (0.55, 0.30, -22, 0), (-0.55, -1.45, 8, 0),
            (0.15, 0.25, -1.50), (0.05, 0.12, 0.98), neck=(8, 0, 0)),
        THR(1.08, "out", ((0.00, -0.55, -0.20), (-4, -14, 0)), (-4, -10, 0), (0.60, 0.30, -26, 0), (-0.62, -0.50, 12, 0),
            (0.35, 0.10, -0.95), (0.05, 0.3, 0.9), neck=(2, 12, 0)),
        end_key(1.25),
    ]},
    # S4 POWER SLASH (AoE r11, 3 rounds of LEFT sweep then RIGHT sweep, hits 0.70 / 1.10 / 1.50) 1.8 s: stands in place, the blade draws back to the
    # right (0.30), then whips left - right - left - right ...; the body only TWISTS (no spin); each round ends on the right with the hit
    "GsPowerSlash": {"Strike": 0.70, "Strikes": (0.70, 1.10, 1.50), "Keys": [
        idle_key(),
        LR(0.30, "out", ((0.04, -0.62, 0.20), (6, -52, 0)), (6, -40, 0), (0.65, 0.35, -40, 0), (-0.60, -0.25, 18, 0),
           (0.92, 0.20, 0.40), (0.90, 0.12, 0.45), -1, lon=-0.4, neck=(2, 38, 0)),
    ] + [k for r in range(3) for k in (
        LR(0.40 + 0.40 * r, "linear", ((0.0, -0.58, -0.10), (-4, 0, 0)), (-2, 0, 0), (0.58, 0.25, -30, 0), (-0.58, -0.55, 18, 0),
           (0.05, 0.05, -1.45), (0.0, 0.08, -1.0), -1, neck=(0, 0, 0)),
        LR(0.50 + 0.40 * r, "out", ((-0.08, -0.62, -0.30), (-8, 50, 0)), (-6, 44, 0), (0.52, 0.40, -22, 0), (-0.55, -0.75, 20, 0),
           (-0.90, -0.12, -1.00), (-0.95, 0.05, -0.15), -1, neck=(-2, -26, 0)),
        LR(0.60 + 0.40 * r, "linear", ((0.0, -0.58, -0.10), (-4, 0, 0)), (-2, 0, 0), (0.58, 0.25, -30, 0), (-0.58, -0.55, 18, 0),
           (0.05, 0.05, -1.45), (0.0, 0.08, -1.0), +1, neck=(0, 0, 0)),
        LR(0.70 + 0.40 * r, "out", ((0.04, -0.62, 0.20), (6, -52, 0)), (6, -40, 0), (0.65, 0.35, -40, 0), (-0.60, -0.25, 18, 0),
           (0.92, 0.20, 0.40), (0.90, 0.12, 0.45), +1, neck=(2, 38, 0)),
    )] + [
        end_key(1.8),
    ]},
    # S5 FLAME WAVE (AoE line + DoT) 0.8 s: raise the blade over the head (0.20), then one downward chop that drives it into the ground ahead
    # (strike 0.35); the wave runs on from there
    "GsFlameWave": {"Strike": 0.35, "Keys": [
        idle_key(),
        CUT(0.20, "out", ((0.04, -0.30, 0.20), (-6, -16, 0)), (-6, -12, 0), (0.62, 0.30, -28, 0), (-0.62, -0.25, 12, 0),
            (0.62, 1.10, 0.05), (0.55, 0.85, 0.25), (0.0, 0.5, 0.9), neck=(-8, 18, 0)),
        CUT(0.30, "in", ((0.00, -0.65, -0.12), (-4, -4, 0)), (-6, -2, 0), (0.58, 0.28, -24, 0), (-0.58, -0.60, 10, 0),
            (0.28, 0.70, -0.65), (0.05, 0.55, -0.85), (0.02, -0.60, -0.8), neck=(2, 6, 0)),
        CUT(0.35, "in", ((-0.04, -0.95, -0.55), (-12, 4, 0)), (-10, 4, 0), (0.55, 0.30, -22, 0), (-0.55, -1.20, 8, 0),
            (0.18, -0.35, -1.45), (0.04, -0.78, -0.62), (0.0, -0.9, -0.4), neck=(6, 2, 0)),
        CUT(0.55, "linear", ((-0.04, -0.93, -0.52), (-11, 4, 0)), (-9, 4, 0), (0.55, 0.30, -22, 0), (-0.55, -1.20, 8, 0),
            (0.18, -0.35, -1.42), (0.04, -0.78, -0.62), (0.0, -0.9, -0.4), neck=(6, 2, 0)),
        end_key(0.8),
    ]},
    # S6 LEAP SLAM (AoE r11 + stun) 1.6 s: deep crouch with the blade dragged behind (0.30), jump straight up (apex 0.62, Lift in code, legs tucked,
    # blade overhead), crash down into a wide landing with the blade driven into the ground (strike 0.80), a held crouch, rise
    "GsLeapSlam": {"Strike": 0.80, "Keys": [
        idle_key(),
        CUT(0.30, "out", ((0.00, -1.10, 0.25), (-10, -30, 0)), (-8, -22, 0), (0.70, 0.45, -28, 0), (-0.75, -0.30, 14, 0),
            (0.55, -0.40, 0.25), (0.35, 0.40, 0.85), (0.2, 0.9, 0.3), neck=(6, 22, 0)),
        CUT(0.62, "out", ((0.00, 0.10, 0.05), (-6, -10, 0)), (-4, -8, 0), (0.55, 0.35, -26, 0.9), (-0.55, -0.25, 12, 0.7),
            (0.62, 1.25, 0.0), (0.55, 0.85, 0.2), (0.0, 0.8, 0.6), neck=(-10, 8, 0)),
        CUT(0.72, "linear", ((0.00, 0.00, 0.00), (-6, -6, 0)), (-4, -4, 0), (0.55, 0.35, -26, 0.9), (-0.55, -0.25, 12, 0.7),
            (0.60, 1.15, -0.25), (0.45, 0.85, -0.2), (0.0, 0.4, -0.9), neck=(-8, 6, 0)),
        CUT(0.80, "in", ((-0.02, -1.15, -0.60), (-22, 0, 0)), (-18, 0, 0), (0.70, 0.30, -20, 0), (-0.70, -0.90, 10, 0),
            (0.18, -0.65, -1.35), (0.0, -0.85, -0.50), (0.0, -0.9, -0.4), neck=(10, 2, 0)),
        CUT(1.15, "linear", ((-0.02, -1.12, -0.56), (-20, 0, 0)), (-16, 0, 0), (0.70, 0.30, -20, 0), (-0.70, -0.90, 10, 0),
            (0.18, -0.62, -1.30), (0.0, -0.85, -0.50), (0.0, -0.9, -0.4), neck=(10, 2, 0)),
        CUT(1.38, "out", ((0.00, -0.55, -0.15), (-4, -12, 0)), (-4, -8, 0), (0.62, 0.30, -26, 0), (-0.64, -0.55, 12, 0),
            (0.40, 0.10, -0.95), (0.1, 0.8, -0.6), (0.1, 1.0, -0.2), neck=(2, 12, 0)),
        end_key(1.6),
    ]},
    # B1 BLAZING BLADE (buff) 1.0 s: the sword rises upright in front, the free LEFT hand slides along the flat of the blade from the guard to the
    # tip (the embers climb the blade, effect at 0.50), hold, lower
    "GsBlazingBlade": {"Strike": 0.50, "Keys": [
        idle_key(),
        THR(0.18, "out", ((0.04, -0.50, 0.04), (0, -22, 0)), (0, -16, 0), (0.62, 0.28, -28, 0), (-0.62, -0.35, 12, 0),
            (0.38, 0.15, -0.90), (-0.08, 0.96, -0.30), neck=(4, 10, 0)),
        FREE(THR(0.30, "linear", ((0.04, -0.50, 0.02), (0, -22, 0)), (0, -16, 0), (0.62, 0.28, -28, 0), (-0.62, -0.35, 12, 0),
                 (0.38, 0.15, -0.90), (-0.08, 0.96, -0.30), neck=(6, 6, 0)),
             (-0.28, 0.20, -0.95), (0.0, 1.0, -0.2), (-1, 0, 0)),
        FREE(THR(0.52, "inout", ((0.04, -0.50, 0.02), (0, -22, 0)), (0, -16, 0), (0.62, 0.28, -28, 0), (-0.62, -0.35, 12, 0),
                 (0.38, 0.15, -0.90), (-0.08, 0.96, -0.30), neck=(-6, 8, 0)),
             (-0.30, 1.35, -1.05), (0.0, 1.0, -0.2), (-1, 0, 0)),
        FREE(THR(0.72, "linear", ((0.04, -0.50, 0.02), (0, -22, 0)), (0, -16, 0), (0.62, 0.28, -28, 0), (-0.62, -0.35, 12, 0),
                 (0.38, 0.15, -0.90), (-0.08, 0.96, -0.30), neck=(-4, 8, 0)),
             (-0.30, 1.30, -1.02), (0.0, 1.0, -0.2), (-1, 0, 0)),
        end_key(1.0),
    ]},
    # B2 BLOODFIRE RAGE (buff) 1.1 s: drop onto ONE knee, the sword planted point-down in front with both hands, head bowed (0.30); the embers
    # gather (effect 0.55); then rise with a roar, sword raised high in one hand, head thrown back (0.85)
    "GsBloodfireRage": {"Strike": 0.55, "Keys": [
        idle_key(),
        THR(0.30, "out", ((0.02, -1.60, 0.0), (-6, -20, 0)), (-6, -14, 0), (0.60, 1.05, -18, 0.30), (-0.65, -0.80, 10, 0),
            (0.20, 0.30, -1.05), (0.0, -1.0, -0.10), lon=-0.45, neck=(26, 10, 0)),
        THR(0.55, "linear", ((0.02, -1.60, 0.0), (-8, -20, 0)), (-8, -14, 0), (0.60, 1.05, -18, 0.30), (-0.65, -0.80, 10, 0),
            (0.20, 0.30, -1.05), (0.0, -1.0, -0.10), lon=-0.45, neck=(30, 10, 0)),
        THR(0.70, "out", ((0.02, -0.55, 0.05), (0, -18, 0)), (0, -12, 0), (0.62, 0.30, -28, 0), (-0.66, -0.40, 12, 0),
            (0.45, 0.30, -0.80), (0.0, 0.50, -0.85), lon=-0.45, neck=(0, 12, 0)),
        FREE(THR(0.85, "out", ((0.02, -0.18, 0.12), (-14, -14, 0)), (-14, -10, 0), (0.62, 0.30, -28, 0), (-0.66, -0.40, 12, 0),
                 (0.62, 1.05, -0.20), (0.18, 1.0, -0.05), neck=(-28, 6, 0)),
             (-0.75, 0.30, -0.50), (0.0, 0.5, -1.0), (1, 0, 0)),
        FREE(THR(0.95, "linear", ((0.02, -0.20, 0.10), (-12, -14, 0)), (-12, -10, 0), (0.62, 0.30, -28, 0), (-0.66, -0.40, 12, 0),
                 (0.62, 1.02, -0.20), (0.18, 1.0, -0.05), neck=(-24, 6, 0)),
             (-0.75, 0.32, -0.50), (0.0, 0.5, -1.0), (1, 0, 0)),
        end_key(1.1),
    ]},
    # B3 EMBER HEART (buff, party) 0.9 s: the sword hangs low in the right hand, the LEFT fist is drawn out wide and driven into the chest (effect 0.30),
    # head bowed while the embers flow in, then the chest swells out with a roar
    "GsEmberHeart": {"Strike": 0.30, "Keys": [
        idle_key(),
        FREE(THR(0.16, "out", ((0.02, -0.45, 0.10), (2, -10, 0)), (2, -8, 0), (0.62, 0.30, -28, 0), (-0.66, -0.40, 12, 0),
                 (0.75, -0.45, 0.20), (0.15, -0.95, 0.15), neck=(2, 14, 0)),
             (-1.05, 0.55, -0.40), (0.1, 0.4, -0.6), (0, 0, -1)),
        FREE(THR(0.30, "in", ((0.02, -0.55, 0.05), (6, -12, 0)), (6, -10, 0), (0.62, 0.30, -28, 0), (-0.66, -0.40, 12, 0),
                 (0.75, -0.45, 0.20), (0.15, -0.95, 0.15), neck=(14, 10, 0)),
             (-0.12, 0.45, -0.52), (0.5, 0.2, -0.6), (0, 0, -1)),
        FREE(THR(0.50, "linear", ((0.02, -0.55, 0.05), (8, -12, 0)), (8, -10, 0), (0.62, 0.30, -28, 0), (-0.66, -0.40, 12, 0),
                 (0.75, -0.45, 0.20), (0.15, -0.95, 0.15), neck=(22, 10, 0)),
             (-0.12, 0.45, -0.52), (0.5, 0.2, -0.6), (0, 0, -1)),
        FREE(THR(0.66, "out", ((0.02, -0.30, 0.10), (-12, -12, 0)), (-12, -10, 0), (0.62, 0.30, -28, 0), (-0.66, -0.40, 12, 0),
                 (0.80, -0.30, 0.10), (0.15, -0.95, 0.10), neck=(-24, 8, 0)),
             (-0.95, 0.35, -0.20), (0.0, 0.2, -1.0), (0, 0, -1)),
        end_key(0.9),
    ]},
    # D1 PARRY (defense, hold 2 s) 0.7 s to the guard: the blade stands upright across the front, weight sunk back and wide; the pose at t = 0.50 is
    # HELD in code for 2 s waiting for a hit
    "GsParry": {"Strike": 0.50, "Keys": [
        idle_key(),
        THR(0.20, "out", ((0.03, -0.60, 0.10), (2, -20, 0)), (2, -14, 0), (0.70, 0.40, -30, 0), (-0.70, -0.50, 12, 0),
            (0.30, 0.20, -0.85), (-0.15, 0.95, -0.35), neck=(2, 12, 0)),
        THR(0.50, "inout", ((0.03, -0.78, 0.18), (5, -16, 0)), (5, -10, 0), (0.78, 0.45, -24, 0), (-0.78, -0.55, 12, 0),
            (0.26, 0.28, -0.80), (-0.22, 0.95, -0.28), neck=(4, 10, 0)),
        THR(0.62, "linear", ((0.03, -0.78, 0.18), (5, -16, 0)), (5, -10, 0), (0.78, 0.45, -24, 0), (-0.78, -0.55, 12, 0),
            (0.26, 0.28, -0.80), (-0.22, 0.95, -0.28), neck=(4, 10, 0)),
        end_key(0.7),
    ]},
    # D1b PARRY COUNTER (2 beats, dashes to the attacker, Travel in code) 1.0 s: the guard breaks into a cut down-left (0.22), the blade rebounds up
    # (0.32) and cuts back across to the right (0.50)
    "GsParryCounter": {"Strike": 0.22, "Strikes": (0.22, 0.50), "Keys": [
        {"t": 0.0, "ease": None, "fromKey": "GsParry"},
        CUT(0.10, "out", ((0.04, -0.72, 0.10), (6, -34, 0)), (6, -26, 0), (0.68, 0.40, -32, 0), (-0.70, -0.30, 14, 0),
            (0.60, 0.65, 0.10), (0.45, 0.80, 0.45), (0.1, 0.8, -0.6), neck=(2, 26, 0)),
        CUT(0.22, "in", ((-0.06, -0.80, -0.50), (-14, 14, 0)), (-12, 14, 0), (0.52, 0.30, -22, 0), (-0.55, -1.0, 12, 0),
            (0.0, -0.10, -1.55), (-0.45, -0.55, -0.70), (-1.0, -1.5, -0.7), neck=(-4, -6, 0)),
        CUT(0.34, "out", ((-0.06, -0.72, -0.30), (-6, 30, 0)), (-4, 24, 0), (0.55, 0.35, -22, 0), (-0.55, -0.80, 12, 0),
            (-0.55, 0.05, -1.10), (-0.90, 0.10, -0.40), (0.0, 0.1, -1.0), neck=(0, -18, 0)),
        LR(0.50, "in", ((-0.04, -0.70, -0.40), (-8, -34, 0)), (-6, -28, 0), (0.55, 0.30, -22, 0), (-0.55, -0.85, 14, 0),
           (0.55, -0.05, -1.30), (0.55, 0.06, -0.85), +1, neck=(-2, 20, 0)),
        LR(0.66, "linear", ((-0.05, -0.70, -0.40), (-8, -46, 0)), (-6, -38, 0), (0.55, 0.30, -22, 0), (-0.55, -0.85, 14, 0),
           (0.85, -0.10, -0.95), (0.95, 0.06, -0.15), +1, neck=(-2, 24, 0)),
        end_key(1.0),
    ]},
    # D2 SANGUINE BULWARK (defense, no damage 2.5 s, heals 50 % of what it blocks) 3.0 s: the sword is dragged across the body, blade level at chest
    # height and the left hand braced on the flat, feet wide and low (0.50); the pose at t = 0.50 is HELD in code for 2.5 s
    "GsBulwark": {"Strike": 0.50, "Keys": [
        idle_key(),
        THR(0.22, "out", ((0.03, -0.62, 0.10), (2, -22, 0)), (2, -16, 0), (0.72, 0.38, -30, 0), (-0.72, -0.45, 12, 0),
            (0.48, 0.10, -0.80), (-0.85, 0.30, -0.35), lon=0.30, neck=(2, 12, 0)),
        THR(0.50, "inout", ((0.02, -0.92, 0.12), (6, -14, 0)), (6, -8, 0), (0.92, 0.35, -26, 0), (-0.92, -0.60, 10, 0),
            (0.55, 0.38, -0.88), (-1.0, 0.08, -0.12), lon=0.45, neck=(4, 8, 0)),
        THR(0.80, "linear", ((0.02, -0.92, 0.12), (6, -14, 0)), (6, -8, 0), (0.92, 0.35, -26, 0), (-0.92, -0.60, 10, 0),
            (0.55, 0.38, -0.88), (-1.0, 0.08, -0.12), lon=0.45, neck=(4, 8, 0)),
        end_key(1.1),
    ]},
})
ORDER = ["GsBasic1", "GsBasic2", "GsBasic3", "GsCinderCleave", "GsUppercut", "GsMagmaCrusher", "GsPowerSlash", "GsFlameWave",
         "GsLeapSlam", "GsBlazingBlade", "GsBloodfireRage", "GsEmberHeart", "GsParry", "GsParryCounter", "GsBulwark"]

# body movement that is NOT in the pose keys: (t, value) curves in the move's own time. Preview only; the game does it in code.
# dash 30 and walk-in 8 are shown SHORTER here (7 / 3) so the camera still sees the character
BODY = {
    "GsCinderCleave": {"travel": [(0.0, 0), (0.10, 0), (0.28, 3.4), (0.50, 3.4), (0.78, 4.2), (1.1, 4.2)]},
    "GsUppercut": {"travel": [(0.0, 0), (0.12, 1.2), (0.22, 1.5), (0.9, 1.5)]},
    "GsMagmaCrusher": {"travel": [(0.0, 0), (0.46, 0), (0.60, 0.8), (1.25, 0.8)]},
    "GsLeapSlam": {"lift": [(0.0, 0), (0.30, 0), (0.46, 2.3), (0.62, 3.6), (0.72, 3.4), (0.80, 0), (1.6, 0)]},
    "GsParryCounter": {"travel": [(0.0, 0), (0.10, 0), (0.22, 2.2), (0.66, 2.2), (1.0, 2.2)]},
}
DUMMY = {  # target dummy distance in front of the caster at the start of the move (preview)
    "GsBasic1": 5.5, "GsBasic2": 5.5, "GsBasic3": 5.5, "GsCinderCleave": 9.0, "GsUppercut": 6.6, "GsMagmaCrusher": 6.4,
    "GsFlameWave": 8.0, "GsParryCounter": 7.0,
}


def _rise_dir_fix():
    pass


# ---------------------------------------------------------------- build / sequence / export
GS_START = {}  # move -> absolute start time in the preview
FIT_LOG = []


def solve_fit(k, label):
    """solve a key; while a hand is out of reach pull the HILT toward the shoulders (the arms are short: ~0.75 stud) in small steps, keeping the
    blade direction. The adjusted grip is written back into the key so the export matches. Logs every adjustment."""
    g0 = tuple(k["Rhold"][0])
    for it in range(60):
        n0 = len(warnings)
        tr = solve_idle_key(k, _idle_spec, label)
        if len(warnings) == n0:
            if it:
                gd = (Vector(k["Rhold"][0]) - Vector(g0)).length
                FIT_LOG.append((label, round(gd, 2)))
            return tr
        del warnings[n0:]
        W = fk(tr)
        sh_r = (W["UpperTorso"] @ T(0.7, 0.507, 0)).translation
        sh_l = (W["UpperTorso"] @ T(-0.7, 0.507, 0)).translation
        mid = (sh_r + sh_l) * 0.5
        g, h, e = k["Rhold"]
        gv = Vector(g)
        gv = gv + (mid - gv) * 0.06
        k["Rhold"] = ((gv.x, gv.y, gv.z), h, e)
        if "Lfree" in k:
            w, f, u = k["Lfree"]
            wv = Vector(w) + (sh_l - Vector(w)) * 0.06
            k["Lfree"] = ((wv.x, wv.y, wv.z), f, u)
    tr = solve_idle_key(k, _idle_spec, label + " (UNFIXED)")
    return tr


def build_gs():
    warnings.clear()
    _idle_spec.ref_torso = None
    out = {}
    for name in ORDER:
        src = MOVES_SRC[name]
        keys = []
        for i, k in enumerate(src["Keys"]):
            if k.get("idle"):
                pose = {j: m.copy() for j, m in IDLE0.items()}
            elif k.get("fromKey"):  # starts on the hold pose of another move (its key at t = Strike)
                ref = out[k["fromKey"]]
                pose = {j: m.copy() for j, m in [kk for kk in ref["Keys"] if abs(kk["t"] - MOVES_SRC[k["fromKey"]]["Strike"]) < 1e-6][0]["pose"].items()}
            else:
                pose = solve_fit(k, f"{name}[{i}] t={k['t']}")
            keys.append({"t": k["t"], "ease": k.get("ease"), "twoHand": 0, "pose": pose})
        out[name] = {"Strike": src["Strike"], "Strikes": src.get("Strikes"), "Keys": keys}
    return out


def sequence_gs(moves):
    keys = []
    t0 = 0.0
    for name in ORDER:
        GS_START[name] = t0
        first = True
        for k in moves[name]["Keys"]:
            kk = dict(k)
            kk["t"] = round(k["t"] + t0, 4)
            if first and keys:
                kk["ease"] = "linear"
            first = False
            keys.append(kk)
        t0 += moves[name]["Keys"][-1]["t"] + GAP
        # a short idle plateau between moves (the last key of a move IS idle key 0)
        idle = {"t": round(t0, 4), "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE0.items()}}
        keys.append(idle)
    return {"Strike": 0, "Keys": keys}, t0


def curve_v(c, t):
    return curve_at(c, t) if c else 0.0


def body_xf(t):
    for name in ORDER:
        t0 = GS_START[name]
        dur = MOVES_SRC[name]["Keys"][-1]["t"]
        if t0 <= t <= t0 + dur:
            b = BODY.get(name)
            if not b:
                return T(0, 0, 0)
            lt = t - t0
            return T(0, curve_v(b.get("lift"), lt), -curve_v(b.get("travel"), lt)) @ Ry(curve_v(b.get("yaw"), lt))
    return T(0, 0, 0)


_orig_iwa = idle_world_at


def idle_world_at(spec, move, t):  # noqa: F811  (the preview helper calls the global name)
    W = _orig_iwa(spec, move, t)
    B = body_xf(t)
    return {k: B @ v for k, v in W.items()}


def export_gs(moves):
    lines = ["\t-- ===== generated by Assets/Blender/scripts/greatsword_skills.py (Berserker greatsword: 3 basics + 11 skills; start/end = Axe idle key 0) ====="]
    for name in ORDER:
        mv = moves[name]
        lines.append(f"\t{name} = {{")
        lines.append(f"\t\tStrike = {mv['Strike']},")
        if mv["Strikes"]:
            lines.append("\t\tStrikes = { " + ", ".join(str(s) for s in mv["Strikes"]) + " },")
        b = BODY.get(name)
        if b:
            for key, v in b.items():
                lines.append(f"\t\t-- code movement ({key}, preview values): " + str(v))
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


def run_gs():
    moves = build_gs()
    seq, total = sequence_gs(moves)
    spec = IdleSpec("GsSkills", "Berserker greatsword moves", total, 1, axe_pose, holdR=HOLD_R, meshesR=("Greatsword",),
                    camera=((-9.0, -11.5, 4.4), (0.0, -1.5, 2.2), 34))
    spec.ref_torso = None
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "greatsword_moves.lua"), "w", encoding="utf-8") as fh:
        fh.write(export_gs(moves))
    build_idle_preview(spec, seq)
    scn = bpy.context.window.scene
    # timeline markers + target dummies
    scn.timeline_markers.clear()
    for name in ORDER:
        scn.timeline_markers.new(name, frame=int(round(GS_START[name] * FPS)))
        for si, st in enumerate(moves[name]["Strikes"] or (moves[name]["Strike"],)):
            scn.timeline_markers.new(f"  hit{si + 1}", frame=int(round((GS_START[name] + st) * FPS)))
    dm = make_mat("LS_Straw", (0.85, 0.7, 0.35))
    dummy = make_box("GS_TargetDummy", (2, 5, 1.2), dm, scn.collection)
    nframes = int(round(total * FPS))
    for f in range(nframes + 1):
        t = f / FPS
        pos = None
        for name in ORDER:
            t0 = GS_START[name]
            if t0 <= t <= t0 + MOVES_SRC[name]["Keys"][-1]["t"] and name in DUMMY:
                pos = DUMMY[name]
        if pos is None:
            m = T(0, GROUND_Y + 2.5, 40)  # parked far away
        else:
            m = T(0, GROUND_Y + 2.5, -pos)
        dummy.matrix_world = to_bl(m)
        dummy.keyframe_insert("location", frame=f)
        dummy.keyframe_insert("rotation_quaternion", frame=f)
    print("[GS] warnings:", warnings or "none", " total", round(total, 2), "s")
    print("[GS] hilt pulled toward the shoulders (label, studs):", sorted(FIT_LOG, key=lambda x: -x[1]))
    for name in ORDER:
        print(f"  {name:16s} start frame {int(round(GS_START[name] * FPS)):5d}  strikes {moves[name]['Strikes'] or moves[name]['Strike']}")
    return spec, seq, moves


GS_SPEC, GS_SEQ, GS_MOVES = run_gs()
