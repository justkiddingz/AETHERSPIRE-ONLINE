"""BERSERKER GREATSWORD - REDONE moves (user 2026-12-06): POWER SLASH + SEARING UPPERCUT, shown in Blender first, nothing in game yet.
Reuses everything of greatsword_skills.py (real R15 character, real Greatsword, IK) but overrides these two moves and writes to
Assets/Blender/GreatswordSkillsV2/greatsword_moves.lua (the original file is NOT touched).

  GsPowerSlash   (3 hits at 0.70 / 1.10 / 1.50): the sword is raised overhead, then DRIVEN STRAIGHT DOWN into the ground in front of the feet,
                 three times, each plant DEEPER than the last (hands lower, knees bent more, body weight on it). Lava spike rings come out
                 of each plant in game (r 4 / 7.5 / 11).
  GsUppercut     (Searing Uppercut, strike 0.30): a diagonal cut from the RIGHT SHOULDER down across the body that stops with the blade driven
                 forward into the target, then the wrist twists the blade back and forth TWICE (4 quarter turns, like wringing a wrist) - lava
                 on the blade is a game VFX.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/greatsword_skills_v2.py", encoding="utf-8").read())
"""
import os
import math

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_s = open(os.path.join(REPO, "Assets", "Blender", "scripts", "greatsword_skills.py"), encoding="utf-8").read()
_s = _s.replace("GS_SPEC, GS_SEQ, GS_MOVES = run_gs()", "")
exec(_s)

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "GreatswordSkillsV2")
GS_START.clear()
FIT_LOG.clear()


def twist(edge, axis, deg):
    """rotate the back-edge direction round the blade axis (the wrist twist)"""
    a = Vector(norm(axis))
    v = Vector(edge)
    r = v.rotated(__import__("mathutils").Quaternion(a, math.radians(deg)).to_euler()) if False else None
    q = __import__("mathutils").Quaternion(a, math.radians(deg))
    r = q @ v
    return (r.x, r.y, r.z)


# ---------------------------------------------------------------- POWER SLASH: raise, then plant the blade deeper each time
def raise_key(t, ease="out", crouch=0.0):
    return CUT(t, ease, ((0.04, -0.30 - crouch * 0.2, 0.22), (-6, -14, 0)), (-6, -10, 0), (0.62, 0.30, -28, 0), (-0.62, -0.25, 12, 0),
               (0.62, 1.20, 0.05), (0.55, 0.85, 0.25), (0.0, 0.5, 0.9), neck=(-8, 18, 0))


def plant_key(t, ease, depth):
    """blade stays IN the ground in front of the feet; depth = how far it has been pressed down (hands lower, knees deeper, weight on it).
    negative depth = hands eased up a little (the rebound before the next press)"""
    y = -0.05 - 0.30 * depth
    return THR(t, ease, ((-0.03, -0.88 - 0.16 * depth, -0.42 - 0.04 * depth), (-9 - 1.5 * depth, 4, 0)), (-7 - 1.5 * depth, 4, 0),
               (0.58, 0.30, -22, 0), (-0.58, -1.00 - 0.18 * depth, 8, 0),
               (0.14, y + 0.10, -1.22), (0.03, -0.96, -0.28), lon=-0.35, neck=(8, 2, 0))


# the blade is stabbed ONCE (0.45), then PRESSED deeper on the beat: 0.70 / 1.10 / 1.50 (each press: ease the hands up a little, then push down hard)
MOVES_SRC["GsPowerSlash"] = {"Strike": 0.70, "Strikes": (0.70, 1.10, 1.50), "Keys": [
    idle_key(),
    raise_key(0.26),
    THR(0.38, "in", ((0.00, -0.60, -0.15), (-6, -4, 0)), (-6, -2, 0), (0.58, 0.28, -24, 0), (-0.58, -0.70, 10, 0),
        (0.26, 0.75, -0.75), (0.05, -0.55, -0.80), lon=-0.35, neck=(2, 6, 0)),
    plant_key(0.46, "in", 0.0),         # the stab: blade point in the ground
    plant_key(0.58, "out", -0.45),      # ease up
    plant_key(0.70, "in", 1.0),         # PRESS 1
    plant_key(0.84, "linear", 1.0),
    plant_key(0.98, "out", 0.45),
    plant_key(1.10, "in", 2.0),         # PRESS 2
    plant_key(1.24, "linear", 2.0),
    plant_key(1.38, "out", 1.4),
    plant_key(1.50, "in", 3.0),         # PRESS 3 (deepest)
    plant_key(1.95, "linear", 3.0),
    plant_key(2.20, "out", 0.0),        # pull the blade out
    end_key(2.6),
]}

# ---------------------------------------------------------------- SEARING UPPERCUT: shoulder-to-hip diagonal, blade driven in, wrist twisted twice
_HEAD_IN = norm((-0.30, -0.12, -0.94))          # blade driven forward into the target
_E0 = E(_HEAD_IN, (-0.55, -0.45, -0.70))         # edge orientation at the end of the cut
_TW = []
for i, a in enumerate((70, -70, 70, -70)):       # two full back-and-forth wrist twists
    _TW.append(twist(_E0, _HEAD_IN, a))


def stick_key(t, ease, edge, jiggle=0.0, root_z=-0.42):
    return K(t, ease, ((-0.04 + 0.02 * jiggle, -0.74, root_z), (-6, 14, 0)), (-6, 12, 0), (0.55, 0.38, -22, 0), (-0.55, -0.80, 12, 0),
             (-0.06, 0.06, -1.26), _HEAD_IN, edge, lon=-0.4, neck=(0, -4, 0))


MOVES_SRC["GsUppercut"] = {"Strike": 0.30, "Keys": [
    idle_key(),
    # cock the blade over the RIGHT shoulder, hilt high and back
    CUT(0.14, "out", ((0.10, -0.70, 0.20), (8, -40, 0)), (8, -30, 0), (0.65, 0.32, -34, 0), (-0.65, -0.20, 14, 0),
        (0.66, 0.62, 0.08), (0.52, 0.88, 0.40), (0.10, 0.75, -0.65), neck=(4, 30, 0)),
    CUT(0.24, "linear", ((0.02, -0.74, -0.10), (2, -14, 0)), (0, -10, 0), (0.58, 0.30, -28, 0), (-0.58, -0.60, 14, 0),
        (0.30, 0.45, -0.70), (0.10, 0.45, -0.90), (-0.5, -0.3, -0.8), neck=(2, 12, 0)),
    # the cut finishes with the blade driven forward into the target at mid height (strike)
    K(0.30, "in", ((-0.04, -0.74, -0.42), (-6, 14, 0)), (-6, 12, 0), (0.55, 0.38, -22, 0), (-0.55, -0.80, 12, 0),
      (-0.06, 0.06, -1.26), _HEAD_IN, _E0, lon=-0.4, neck=(0, -4, 0)),
    # the wrist twists the blade back and forth twice: every quarter turn 0.14 s
    stick_key(0.46, "inout", _TW[0], 1),
    stick_key(0.62, "inout", _TW[1], -1),
    stick_key(0.78, "inout", _TW[2], 1),
    stick_key(0.94, "inout", _TW[3], -1),
    stick_key(1.06, "inout", _E0, 0),
    # pull the blade out and recover
    CUT(1.26, "out", ((0.02, -0.55, -0.12), (0, -22, 0)), (0, -16, 0), (0.62, 0.20, -26, 0), (-0.62, -0.60, 12, 0),
        (0.30, 0.25, -0.85), (-0.15, 0.90, -0.50), (-0.1, 0.8, -0.6), neck=(0, 14, 0)),
    end_key(1.5),
]}

ORDER = ["GsUppercut", "GsPowerSlash"]
BODY = {"GsUppercut": {"travel": [(0.0, 0), (0.14, 0), (0.30, 1.3), (1.06, 1.3), (1.5, 1.3)]}}
DUMMY = {"GsUppercut": 4.6, "GsPowerSlash": 6.0}
GS_SPEC, GS_SEQ, GS_MOVES = run_gs()
