"""Nightfang DUAL DAGGER skill moves (user 2026-12-03: all old skills deleted, redesigned; Daggers first).
Design source of truth = the Excalidraw board topic 11 (tools/design/skills_data.py). Timing standard (every weapon alike):
  prep = 50 % of the cast time, release = 10 %, recovery = 40 %; Strike = end of prep (damage / stun / buff start).
  S1 0.8 s | A1 1.2 s | D1 0.5 s | B1 0.8 s | S2 1.0 s | A2 1.4 s | B2 1.0 s | D2 0.5 s | S3 1.2 s | A3 1.6 s | B3 1.2 s
Every move STARTS and ENDS on the Daggers idle key 0 (class_idles.py dag_pose(0)); hands never cross (user rule).
Reuses the whole rig / IK / export of dagger_combo.py (exec'd below), only the move table differs.

Run inside Blender (class_weapons.py first):
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_skills.py", encoding="utf-8").read())
Output: scene "Idle_DaggerCombo" (preview), Assets/Blender/DaggerSkills/dagger_skills_moves.lua
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "dagger_combo.py"), encoding="utf-8").read())

OUT_DIR = os.path.join(REPO, "Assets", "Blender", "DaggerSkills")
INTERVAL = 1.3

# forward-grip stab: blade points forward (-Z), the grip hand is flipped from the idle reverse grip during the prep
STAB_HEAD_R = (0.06, -0.12, -1.0)
STAB_HEAD_L = (-0.06, -0.12, -1.0)

MOVES_SRC = {
    # S1 Shadow Stab - single target, pure damage, 0.8 s: prep 0.40 | release 0.08 (stab R at 0.40, stab L at 0.48) | recovery 0.32
    "DaggerStab": {"Strike": 0.28, "Keys": [
        {"t": 0.0, "idle": True},
        # quick crouch-start (0.07): sink and lean in, ready to burst
        K(0.07, "out", ((0.08, -0.85, 0.10), (28, -20, 0)), (-8, -14, 0), (0.55, 0.60, -50, 0), (-0.55, -0.30, 22, 0),
          ((0.85, -0.20, 0.50), (0.15, -0.45, 0.9), (-1, 0, 0.3)),
          ((-0.85, -0.20, 0.50), (-0.15, -0.45, 0.9), (1, 0, 0.3)), neck=(8, 20, 0)),
        # NARUTO RUN A (0.14): torso thrown far forward, both arms straight back with the blades trailing, right leg reaching forward
        K(0.14, "linear", ((0.0, -0.95, -0.55), (58, 0, 0)), (-14, 0, 0), (0.30, -1.00, 0, 0.0), (-0.30, 0.85, 0, 0.45),
          ((0.45, 0.10, 0.85), (0.10, -0.15, 1.0), (-1, 0, 0.5)),
          ((-0.45, 0.10, 0.85), (-0.10, -0.15, 1.0), (1, 0, 0.5)), neck=(-30, 0, 0)),
        # NARUTO RUN B (0.21): stride swapped - left leg forward, right leg kicking back
        K(0.21, "linear", ((0.0, -0.95, -0.60), (58, 0, 0)), (-14, 0, 0), (0.30, 0.85, 0, 0.45), (-0.30, -1.00, 0, 0.0),
          ((0.45, 0.10, 0.85), (0.10, -0.15, 1.0), (-1, 0, 0.5)),
          ((-0.45, 0.10, 0.85), (-0.10, -0.15, 1.0), (1, 0, 0.5)), neck=(-30, 0, 0)),
        # strike 1 (0.28): lunge lands, right dagger thrusts straight forward
        K(0.28, "in", ((-0.02, -0.82, -0.40), (16, -6, 0)), (-10, -2, 0), (0.55, 0.25, -30, 0), (-0.55, -0.75, 18, 0),
          ((0.50, 0.05, -1.45), STAB_HEAD_R, (-1, 0, 0)),
          ((-1.00, -0.10, -0.40), (-0.2, -0.9, -0.6), (1, 0, 0.3)), neck=(8, 6, 0)),
        # strike 2 (0.36): the left dagger follows through, the right one snaps back
        K(0.36, "in", ((0.02, -0.86, -0.50), (18, 10, 0)), (-12, 12, 0), (0.55, 0.20, -30, 0), (-0.55, -0.80, 15, 0),
          ((0.80, -0.10, -0.55), (0.1, -0.5, -1.0), (-1, 0, 0)),
          ((-0.50, 0.05, -1.45), STAB_HEAD_L, (1, 0, 0)), neck=(8, -4, 0)),
        K(0.46, "out", ((0.02, -0.86, -0.50), (18, 10, 0)), (-12, 12, 0), (0.55, 0.20, -30, 0), (-0.55, -0.80, 15, 0),
          ((0.80, -0.10, -0.55), (0.1, -0.5, -1.0), (-1, 0, 0)),
          ((-0.55, 0.00, -1.40), STAB_HEAD_L, (1, 0, 0)), neck=(8, -4, 0)),
        {"t": 0.70, "ease": "inout", "idle": True},
    ]},
}
import math as _m


def _rv(v, deg):
    """rotate a vector about the vertical axis like Blender Matrix.Rotation(deg,'Y'): + turns LEFT (right shoulder forward)."""
    c, sn = _m.cos(_m.radians(deg)), _m.sin(_m.radians(deg))
    return (round(v[0] * c + v[2] * sn, 3), v[1], round(-v[0] * sn + v[2] * c, 3))


def BK(t, ease, yaw, y, rx, waist, R, L, lift=(0, 0), stance=1.0, rz=0, neck=(6, 0, 0), ground=0.0):
    """Body-LOCAL key (everything is given as if the body faced -Z and is turned by `yaw`): used by the spinning moves so the
    hands turn with the body. R / L = (grip, head, travel) in body-local space."""
    rf = _rv((0.55 * stance, 0.62, 0), yaw + 21)
    lf = _rv((-0.55 * stance, -0.55, 0), yaw + 21)
    rfoot = (rf[0], rf[2], -50 + (yaw + 21) + 0, lift[0])
    lfoot = (lf[0], lf[2], 25 + (yaw + 21) + 0, lift[1])
    r = tuple(_rv(v, yaw) for v in R)
    l = tuple(_rv(v, yaw) for v in L)
    return K(t, ease, (_rv((0.0, 0, 0.1), yaw)[0:1] + (y,) + _rv((0.0, 0, 0.1), yaw)[2:], (rx, yaw, rz)), waist, rfoot, lfoot,
             r, l, neck=neck)


H_R = (0.5, -0.7, -0.5)      # blade head while the arms are thrown wide (outward, down, a little forward)
H_L = (-0.5, -0.7, -0.5)
TR_R = (0, 0, -1)            # right hand travels forward when the body turns left
TR_L = (0, 0, 1)
WIDE_R = ((1.20, 0.15, -0.10), H_R, TR_R)
WIDE_L = ((-1.20, 0.15, -0.10), H_L, TR_L)
LOW_R = ((0.85, -0.35, -0.30), (0.2, -0.9, -0.3), TR_R)
LOW_L = ((-0.85, -0.35, -0.30), (-0.2, -0.9, -0.3), TR_L)
IDLE_NECK = (6, 26, 0)
SPIN_R = ((1.00, 0.25, -0.20), (0.50, -0.55, -0.60), TR_R)   # arms out to the side, about 80 % of fully spread, blades angled out and down
SPIN_L = ((-1.00, 0.25, -0.20), (-0.50, -0.55, -0.60), TR_L)

MOVES_SRC.update({
    # A1 Dancing Blades - AoE around, 1.2 s: prep 0.60 (deep crouch, arms spread, wind up to the right) | release 0.12 (one full
    # left turn, blades sweeping at waist height) | recovery
    "DaggerWhirl": {"Strike": 0.60, "Keys": [
        {"t": 0.0, "idle": True},
        BK(0.30, "out", -35, -0.85, 8, (-8, 0, 0), LOW_R, LOW_L),
        # arms stay OUT (moderately - not fully spread) while the body spins; the spin itself is done in code (Config SpinCurve), so the yaw is held here
        BK(0.60, "inout", -65, -0.98, 8, (-6, 0, 0), SPIN_R, SPIN_L, stance=1.2),
        BK(0.78, "linear", -65, -0.98, 8, (-6, 0, 0), SPIN_R, SPIN_L, stance=1.2),
        BK(0.95, "inout", -35, -0.74, 10, (-9, 0, 0), LOW_R, LOW_L),
        {"t": 1.2, "ease": "inout", "idle": True},
    ]},
    # D1 Fade Step - dodge, 0.5 s: lean away and slide one step to the left; prep 0.25 | release 0.05 | recovery 0.20
    "DaggerFade": {"Keys": [
        {"t": 0.0, "idle": True},
        K(0.12, "out", ((0.10, -0.78, 0.14), (12, -26, 5)), (-9, -14, 0), (0.55, 0.65, -50, 0), (-0.55, -0.55, 25, 0),
          ((0.75, -0.10, -0.10), (0.13, -0.9, -0.7), (-1, 0, -0.3)),
          ((-0.80, -0.25, -0.30), (-0.19, -0.95, -0.7), (1, 0, 0.3)), neck=(6, 26, 0)),
        K(0.25, "in", ((-0.30, -0.84, 0.05), (14, -8, -12)), (-8, 8, 0), (0.30, 0.55, -45, 0), (-0.85, -0.45, 20, 0),
          ((0.40, -0.05, 0.00), (0.13, -0.9, -0.7), (-1, 0, -0.3)),
          ((-1.15, -0.20, -0.25), (-0.19, -0.95, -0.7), (1, 0, 0.3)), neck=(6, 8, 0)),
        K(0.30, "out", ((-0.32, -0.84, 0.05), (14, -8, -12)), (-8, 8, 0), (0.30, 0.55, -45, 0), (-0.85, -0.45, 20, 0),
          ((0.40, -0.05, 0.00), (0.13, -0.9, -0.7), (-1, 0, -0.3)),
          ((-1.15, -0.20, -0.25), (-0.19, -0.95, -0.7), (1, 0, 0.3)), neck=(6, 8, 0)),
        {"t": 0.50, "ease": "inout", "idle": True},
    ]},
    # B1 Shadow Edge - buff, 0.8 s: both blades rise in front of the chest, blades up, rotate to flash the edge; prep 0.40 | release 0.08
    "DaggerEdge": {"Keys": [
        {"t": 0.0, "idle": True},
        K(0.20, "out", ((0.04, -0.66, 0.10), (8, -14, 0)), (-6, -8, 0), (0.55, 0.65, -45, 0), (-0.55, -0.55, 22, 0),
          ((0.55, 0.45, -0.95), (0.1, 1.0, -0.2), (-1, 0, 0)),
          ((-0.55, 0.45, -0.95), (-0.1, 1.0, -0.2), (1, 0, 0)), neck=(4, 10, 0)),
        K(0.40, "inout", ((0.02, -0.62, 0.05), (6, -6, 0)), (-4, -2, 0), (0.55, 0.65, -45, 0), (-0.55, -0.55, 22, 0),
          ((0.40, 0.75, -0.95), (0.45, 1.0, -0.35), (-1, 0, 0)),
          ((-0.40, 0.75, -0.95), (-0.45, 1.0, -0.35), (1, 0, 0)), neck=(2, 4, 0)),
        K(0.48, "in", ((0.02, -0.60, 0.05), (6, -6, 0)), (-4, -2, 0), (0.55, 0.65, -45, 0), (-0.55, -0.55, 22, 0),
          ((0.55, 0.75, -0.95), (-0.35, 1.0, -0.35), (-1, 0, 0)),
          ((-0.55, 0.75, -0.95), (0.35, 1.0, -0.35), (1, 0, 0)), neck=(2, 4, 0)),
        K(0.58, "out", ((0.02, -0.60, 0.05), (6, -6, 0)), (-4, -2, 0), (0.55, 0.65, -45, 0), (-0.55, -0.55, 22, 0),
          ((0.55, 0.75, -0.95), (-0.35, 1.0, -0.35), (-1, 0, 0)),
          ((-0.55, 0.75, -0.95), (0.35, 1.0, -0.35), (1, 0, 0)), neck=(2, 4, 0)),
        {"t": 0.80, "ease": "inout", "idle": True},
    ]},
    # S2 Nerve Strike - single target + stun, 1.0 s: coil low and back, then lunge and drive the right blade into the target's neck
    "DaggerNerve": {"Strike": 0.50, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.25, "out", ((0.18, -0.95, 0.36), (14, -52, 0)), (-8, -30, 0), (0.60, 0.80, -60, 0), (-0.60, -0.40, 20, 0),
          ((1.10, -0.35, 0.35), (0.15, -0.45, -0.9), (-1, 0, -0.3)),
          ((-0.95, -0.25, -0.20), (-0.2, -0.9, -0.6), (1, 0, 0.3)), neck=(6, 40, 0)),
        K(0.38, "inout", ((0.20, -0.98, 0.40), (14, -58, 0)), (-8, -34, 0), (0.60, 0.80, -60, 0), (-0.60, -0.40, 20, 0),
          ((1.15, -0.30, 0.40), (0.1, -0.35, -1.0), (-1, 0, -0.3)),
          ((-0.95, -0.25, -0.20), (-0.2, -0.9, -0.6), (1, 0, 0.3)), neck=(6, 44, 0)),
        K(0.50, "in", ((0.0, -0.96, -0.66), (24, -8, 0)), (-14, -2, 0), (0.55, 0.05, -30, 0), (-0.60, -0.95, 14, 0),
          ((0.50, 0.15, -1.28), (0.05, -0.55, -1.0), (-1, 0, 0)),
          ((-0.85, 0.10, -1.05), (-0.2, -0.8, -0.6), (1, 0, 0)), neck=(10, 4, 0)),
        K(0.66, "linear", ((0.0, -0.96, -0.64), (22, -8, 0)), (-13, -2, 0), (0.55, 0.05, -30, 0), (-0.60, -0.95, 14, 0),
          ((0.50, 0.15, -1.26), (0.05, -0.55, -1.0), (-1, 0, 0)),
          ((-0.85, 0.10, -1.05), (-0.2, -0.8, -0.6), (1, 0, 0)), neck=(10, 4, 0)),
        {"t": 1.0, "ease": "inout", "idle": True},
    ]},
    # A2 Venom Cyclone - AoE + DoT, 1.4 s (user 2026-12-03: too many spins -> NO spin here): crouch and draw vials from the belt
    # (prep 0.70), then throw them outward one hand after the other with a body twist, ending with both arms flung wide
    "DaggerCyclone": {"Strike": 0.70, "Keys": [
        {"t": 0.0, "idle": True},
        BK(0.30, "out", -30, -0.88, 10, (-9, 0, 0), ((1.00, -0.45, 0.00), (0.2, -0.9, -0.3), TR_R), ((-1.00, -0.45, 0.00), (-0.2, -0.9, -0.3), TR_L)),
        BK(0.55, "inout", -45, -0.96, 10, (-9, 0, 0), ((1.00, -0.30, -0.05), (0.4, 0.2, -0.9), TR_R), ((-1.00, -0.30, -0.05), (-0.4, 0.2, -0.9), TR_L), stance=1.2),
        BK(0.70, "inout", -50, -0.98, 8, (-8, 0, 0), ((1.10, -0.15, 0.45), (0.3, 0.3, -0.9), TR_R), ((-1.00, -0.10, -0.85), (-0.3, 0.2, -0.9), TR_L), stance=1.25),
        BK(0.77, "in", 28, -0.98, 8, (-8, 0, 0), ((1.10, 0.20, -1.00), (0.4, 0.0, -1.0), TR_R), ((-1.00, -0.30, 0.05), (-0.3, -0.7, -0.5), TR_L), stance=1.25),
        BK(0.86, "in", -22, -0.98, 8, (-8, 0, 0), ((1.00, -0.30, 0.05), (0.3, -0.7, -0.5), TR_R), ((-1.10, 0.20, -1.00), (-0.4, 0.0, -1.0), TR_L), stance=1.25),
        BK(0.97, "out", 8, -0.96, 8, (-8, 0, 0), ((1.20, 0.05, -0.80), (0.5, -0.4, -0.8), TR_R), ((-1.20, 0.05, -0.80), (-0.5, -0.4, -0.8), TR_L), stance=1.25),
        BK(1.12, "inout", -18, -0.76, 10, (-9, 0, 0), LOW_R, LOW_L),
        {"t": 1.4, "ease": "inout", "idle": True},
    ]},
    # B2 Phantom Tempo - buff, 1.0 s: two light bounces on the spot, the second one rises tall with the arms loose; prep 0.50
    "DaggerTempo": {"Keys": [
        {"t": 0.0, "idle": True},
        K(0.14, "out", ((0.03, -0.86, 0.12), (12, -21, 0)), (-10, -11, 0), (0.55, 0.65, -50, 0), (-0.55, -0.55, 25, 0),
          ((0.85, -0.05, -0.20), (0.135, -0.9, -0.7), (-1, 0, -0.3)),
          ((-0.85, -0.20, -0.35), (-0.19, -0.95, -0.7), (1, 0, 0.3))),
        K(0.28, "inout", ((0.03, -0.42, 0.10), (6, -21, 0)), (-6, -11, 0), (0.55, 0.65, -50, 0.18), (-0.55, -0.55, 25, 0.18),
          ((0.95, 0.15, -0.35), (0.2, -0.9, -0.6), (-1, 0, -0.3)),
          ((-0.95, 0.00, -0.45), (-0.2, -0.9, -0.6), (1, 0, 0.3))),
        K(0.40, "in", ((0.03, -0.90, 0.12), (14, -21, 0)), (-12, -11, 0), (0.55, 0.65, -50, 0), (-0.55, -0.55, 25, 0),
          ((0.85, -0.10, -0.20), (0.135, -0.9, -0.7), (-1, 0, -0.3)),
          ((-0.85, -0.25, -0.35), (-0.19, -0.95, -0.7), (1, 0, 0.3))),
        K(0.50, "out", ((0.03, -0.34, 0.08), (2, -18, 0)), (-3, -9, 0), (0.55, 0.65, -50, 0.22), (-0.55, -0.55, 25, 0.22),
          ((1.05, 0.30, -0.35), (0.35, -0.85, -0.5), (-1, 0, -0.3)),
          ((-1.05, 0.20, -0.45), (-0.35, -0.85, -0.5), (1, 0, 0.3)), neck=(2, 20, 0)),
        K(0.62, "inout", ((0.03, -0.62, 0.08), (6, -18, 0)), (-6, -9, 0), (0.55, 0.65, -50, 0), (-0.55, -0.55, 25, 0),
          ((0.95, 0.10, -0.35), (0.3, -0.9, -0.5), (-1, 0, -0.3)),
          ((-0.95, 0.00, -0.45), (-0.3, -0.9, -0.5), (1, 0, 0.3))),
        {"t": 1.0, "ease": "inout", "idle": True},
    ]},
    # D2 Smoke Veil - defence, 0.5 s: raise the right dagger, slam the pommel into the ground (smoke bomb) and hop back; prep 0.25
    "DaggerSmoke": {"Keys": [
        {"t": 0.0, "idle": True},
        K(0.14, "out", ((0.04, -0.70, 0.10), (8, -21, 0)), (-8, -11, 0), (0.55, 0.65, -50, 0), (-0.55, -0.55, 25, 0),
          ((0.85, 0.65, -0.35), (0.1, 0.9, -0.3), (-1, 0, 0)),
          ((-0.85, -0.20, -0.40), (-0.19, -0.95, -0.7), (1, 0, 0.3)), neck=(4, 24, 0)),
        K(0.25, "in", ((0.0, -0.95, -0.15), (20, -12, 0)), (-14, -4, 0), (0.60, 0.50, -40, 0), (-0.60, -0.50, 20, 0),
          ((0.55, -0.80, -0.90), (0.1, -0.95, -0.4), (-1, 0, 0)),
          ((-0.90, -0.25, -0.50), (-0.19, -0.95, -0.7), (1, 0, 0.3)), neck=(10, 10, 0)),
        K(0.34, "out", ((0.05, -0.50, 0.55), (6, -21, 0)), (-6, -11, 0), (0.55, 0.95, -50, 0.25), (-0.55, 0.05, 25, 0.25),
          ((1.05, 0.05, 0.10), (0.25, -0.9, -0.5), (-1, 0, -0.3)),
          ((-1.05, -0.05, 0.00), (-0.25, -0.9, -0.5), (1, 0, 0.3))),
        {"t": 0.50, "ease": "inout", "idle": True},
    ]},
    # S3 Hemorrhage - single target + DoT, 1.2 s (user 2026-12-03: JUMP-STAB): crouch, leap with the blades raised (apex 0.38), plunge and cut an X on landing (strike 0.60), then a second X rising
    "DaggerHemo": {"Strike": 0.60, "Keys": [
        {"t": 0.0, "idle": True},
        # crouch (0.16): deep sink, both blades drawn back, ready to spring
        K(0.16, "out", ((0.0, -0.95, 0.24), (10, -20, 0)), (-6, -14, 0), (0.60, 0.80, -45, 0), (-0.60, -0.30, 15, 0),
          ((1.12, 0.30, 0.25), (0.3, -0.9, 0.2), (-1, -0.2, -0.3)),
          ((-1.12, 0.25, 0.15), (-0.3, -0.9, 0.2), (1, -0.2, -0.3)), neck=(6, 18, 0)),
        # LEAP apex (0.38): legs tucked, both blades raised overhead and crossed, ready to plunge
        K(0.38, "out", ((0.0, -0.60, 0.05), (-4, -10, 0)), (-2, -6, 0), (0.60, 0.50, -45, 0.55), (-0.60, -0.30, 15, 0.45),
          ((0.85, 1.05, 0.00), (0.2, -0.9, -0.2), (0, -0.3, -1)),
          ((-0.85, 1.00, -0.05), (-0.2, -0.9, -0.2), (0, -0.3, -1)), neck=(-4, 10, 0)),
        K(0.60, "in", ((0.0, -0.92, -0.58), (22, -4, 0)), (-14, 0, 0), (0.55, 0.20, -30, 0), (-0.60, -0.80, 10, 0),
          ((0.50, -0.28, -1.40), (0.30, -0.6, -0.8), (-1, -0.5, -0.2)),
          ((-0.50, -0.28, -1.40), (-0.30, -0.6, -0.8), (1, -0.5, -0.2)), neck=(10, 4, 0)),
        K(0.70, "inout", ((0.0, -0.96, -0.50), (22, -4, 0)), (-14, 0, 0), (0.55, 0.20, -30, 0), (-0.60, -0.80, 10, 0),
          ((0.95, -0.55, -1.00), (0.25, -0.3, -0.9), (-1, 0.2, -0.2)),
          ((-0.95, -0.55, -1.00), (-0.25, -0.3, -0.9), (1, 0.2, -0.2)), neck=(10, 4, 0)),
        K(0.80, "in", ((0.0, -0.88, -0.58), (18, -4, 0)), (-12, 0, 0), (0.55, 0.20, -30, 0), (-0.60, -0.80, 10, 0),
          ((0.50, 0.55, -1.30), (0.30, -0.2, -1.0), (-1, 0.5, -0.2)),
          ((-0.50, 0.55, -1.30), (-0.30, -0.2, -1.0), (1, 0.5, -0.2)), neck=(10, 4, 0)),
        K(0.92, "out", ((0.0, -0.88, -0.56), (18, -4, 0)), (-12, 0, 0), (0.55, 0.20, -30, 0), (-0.60, -0.80, 10, 0),
          ((0.55, 0.50, -1.28), (0.30, -0.2, -1.0), (-1, 0.5, -0.2)),
          ((-0.55, 0.50, -1.28), (-0.30, -0.2, -1.0), (1, 0.5, -0.2)), neck=(10, 4, 0)),
        {"t": 1.2, "ease": "inout", "idle": True},
    ]},
    # A3 Umbral Flash - AoE + short stun, 1.6 s (user 2026-12-03: no spin): sink, leap straight up with the blades raised, flung wide
    # at the apex (= strike 0.80), then both blades come down and drive into the ground as it lands in a crouch
    "DaggerUmbral": {"Strike": 0.80, "Keys": [
        {"t": 0.0, "idle": True},
        BK(0.30, "out", -25, -0.98, 10, (-9, 0, 0), ((1.05, -0.35, -0.30), (0.2, -0.9, -0.3), TR_R), ((-1.05, -0.35, -0.30), (-0.2, -0.9, -0.3), TR_L), stance=1.2),
        BK(0.50, "out", -22, -0.30, 4, (-4, 0, 0), ((1.10, 0.40, -0.30), (0.3, 0.8, -0.5), TR_R), ((-1.10, 0.40, -0.30), (-0.3, 0.8, -0.5), TR_L), lift=(0.30, 0.30)),
        BK(0.65, "linear", -20, -0.10, 2, (-3, 0, 0), ((1.05, 0.75, -0.45), (0.25, 0.9, -0.4), TR_R), ((-1.05, 0.75, -0.45), (-0.25, 0.9, -0.4), TR_L), lift=(0.55, 0.55)),
        BK(0.80, "out", -20, -0.05, 2, (-3, 0, 0), ((1.35, 0.35, -0.25), H_R, TR_R), ((-1.35, 0.35, -0.25), H_L, TR_L), lift=(0.60, 0.60)),
        BK(0.92, "in", -20, -0.30, 6, (-6, 0, 0), ((0.60, 0.30, -1.00), (0.2, -0.6, -0.8), TR_R), ((-0.60, 0.30, -1.00), (-0.2, -0.6, -0.8), TR_L), lift=(0.35, 0.35)),
        BK(1.05, "in", -22, -0.98, 16, (-14, 0, 0), ((0.55, -0.45, -1.10), (0.15, -0.7, -0.9), TR_R), ((-0.55, -0.45, -1.10), (-0.15, -0.7, -0.9), TR_L), stance=1.2),
        BK(1.22, "out", -22, -0.92, 14, (-12, 0, 0), ((0.58, -0.45, -1.05), (0.15, -0.7, -0.9), TR_R), ((-0.58, -0.45, -1.05), (-0.15, -0.7, -0.9), TR_L), stance=1.2),
        {"t": 1.6, "ease": "inout", "idle": True},
    ]},
    # B3 Shadow Dance - buff, 1.2 s: rise tall with both blades up front (prep 0.60), fling them wide, two quick sway steps
    "DaggerDance": {"Strike": 0.60, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.30, "out", ((0.0, -0.36, 0.05), (4, -15, 0)), (-3, -10, 0), (0.50, 0.55, -40, 0), (-0.50, -0.50, 20, 0),
          ((0.55, 0.45, -1.00), (0.1, 0.9, -0.3), (-1, 0, 0)),
          ((-0.55, 0.45, -1.00), (-0.1, 0.9, -0.3), (1, 0, 0)), neck=(2, 15, 0)),
        K(0.60, "inout", ((0.0, -0.30, 0.0), (2, -35, 0)), (-2, -10, 0), (0.55, 0.60, -55, 0), (-0.55, -0.55, 30, 0),
          ((1.30, 0.20, -0.40), (0.5, -0.2, -0.8), (-1, 0, -0.2)),
          ((-1.30, 0.20, -0.40), (-0.5, -0.2, -0.8), (1, 0, -0.2)), neck=(2, 30, 0)),
        K(0.74, "inout", ((-0.28, -0.40, 0.0), (6, 12, -8)), (-4, 8, 0), (0.30, 0.55, -40, 0), (-0.85, -0.50, 25, 0),
          ((1.10, 0.25, -0.50), (0.4, -0.5, -0.8), (-1, 0, -0.2)),
          ((-1.30, 0.10, -0.30), (-0.5, -0.4, -0.8), (1, 0, -0.2)), neck=(4, -8, 0)),
        K(0.88, "inout", ((0.28, -0.40, 0.0), (6, -32, 8)), (-4, -14, 0), (0.90, 0.60, -55, 0), (-0.30, -0.55, 25, 0),
          ((1.30, 0.10, -0.30), (0.5, -0.4, -0.8), (-1, 0, -0.2)),
          ((-1.10, 0.25, -0.50), (-0.4, -0.5, -0.8), (1, 0, -0.2)), neck=(4, 30, 0)),
        K(0.98, "out", ((0.0, -0.45, 0.04), (5, -20, 0)), (-3, -10, 0), (0.55, 0.62, -50, 0), (-0.55, -0.55, 25, 0),
          ((1.00, 0.20, -0.45), (0.3, -0.6, -0.7), (-1, 0, -0.2)),
          ((-1.00, 0.20, -0.45), (-0.3, -0.6, -0.7), (1, 0, -0.2)), neck=(4, 20, 0)),
        {"t": 1.2, "ease": "inout", "idle": True},
    ]},
})
COMBO = ["DaggerStab", "DaggerWhirl", "DaggerFade", "DaggerEdge", "DaggerNerve", "DaggerCyclone", "DaggerTempo",
         "DaggerSmoke", "DaggerHemo", "DaggerUmbral", "DaggerDance"]   # = board order S1 A1 D1 B1 S2 A2 B2 D2 S3 A3 B3
INTERVAL = 1.8
# moves without an explicit strike: Strike = end of prep (50 % of the cast time)
_CAST = {"DaggerFade": 0.5, "DaggerEdge": 0.8, "DaggerTempo": 1.0, "DaggerSmoke": 0.5, "DaggerDance": 1.2}
for _n, _c in _CAST.items():
    MOVES_SRC[_n].setdefault("Strike", round(_c * 0.5, 3))


def _export_skills():
    spec, seq, moves = run()
    src = os.path.join(OUT_DIR, "dagger_combo_moves.lua")
    dst = os.path.join(OUT_DIR, "dagger_skills_moves.lua")
    txt = open(src, encoding="utf-8").read().replace("dagger_combo.py (Nightfang dual dagger 3-hit combo",
                                                      "dagger_skills.py (Nightfang dual dagger SKILLS")
    open(dst, "w", encoding="utf-8").write(txt)
    os.remove(src)
    return spec, seq, moves


spec, seq, moves = _export_skills()
