"""Dawnguard SWORD & SHIELD skill moves (user 2026-12-05: "start the animation of every skill in Blender, finish all, I will review").
Roster = docs/claude-memory/project-swordshield-skill-roster.md. Reuses the whole rig / IK / preview of sws_combo.py (exec'd below, its
combo run is skipped); only the move table differs. Every move STARTS and ENDS on the SwordShield idle key 0.
Timing standard (same as the dagger set): prep 50 % | release 10 % | recovery 40 %, Strike = end of prep.
  Charge 0.8 | Smite 1.0 | Shield Bash 1.2 | Cleave 1.2 | Consecration 1.4 | Bastion Slam 1.6 | Bulwark 0.8 | Zeal 1.0 | Second Wind 1.2
  | Fortress 0.5 | Backstep 0.5
Movement that is NOT in the pose keys (done in code via SwordMoves.Moves[name], exported as comments in the lua):
  SwsCharge  Travel ~ dash to target (range 30)   | SwsBastion Lift ~ 3.5 studs, lands on the spot | SwsCleave Spin 360 (SpinCurve)
  SwsBackstep Backward 7.5 studs (half of the bow's 15), Lift 1.2 | SwsFortress: rooted, pose key t = 0.25 is HELD for 8 s
Run inside Blender (class_weapons.py first):
    exec(open(r"<repo>/Assets/Blender/scripts/sws_skills.py", encoding="utf-8").read())
Output: scene "Idle_SwsSkills" (preview, one move every INTERVAL s), Assets/Blender/SwsSkills/sws_skills_moves.lua
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "sws_combo.py"), encoding="utf-8").read()
_src = _src.replace("SW_SPEC, SW_SEQ, SW_MOVES = run()", "")
_src = _src.replace("SwsCombo", "SwsSkills").replace("sws_combo_moves.lua", "sws_skills_moves.lua")
exec(_src)

MOVES_SRC.clear()
INTERVAL = 2.0

SH_UP = (0.05, 1.0, 0.0)
SH_EDGE = (1, 0, 0.12)
IDLE_R = ((0.70, -0.16, -0.72), (0.12, 0.46, -1.0), (0, -1, 0))   # sword in the idle hold (blade forward + up)
F_IDLE_R = (0.5, 0.45, -35, 0)
F_IDLE_L = (-0.45, -0.55, 0, 0)

MOVES_SRC.update({
    # S1 SHIELD CHARGE (dash-to-target, single) 0.8 s: DEEP crouch turned shield-shoulder first, sword trailing behind (prep 0.14), cartoon
    # sprint far forward (0.24 / 0.32), huge stepping shield slam at 0.40, hold. Travel curve in code.
    "SwsCharge": {"Strike": 0.40, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.14, "out", ((0.12, -1.15, 0.35), (24, -55, 0)), (-8, -30, 0), (0.70, 0.95, -55, 0), (-0.55, -0.85, 0, 0),
          ((1.0, -0.20, 0.55), (0.25, 0.10, 1.0), (0, -1, 0)), ((-0.85, 0.0, -0.70), SH_UP, SH_EDGE), neck=(8, 30, 0)),
        K(0.24, "linear", ((0.0, -0.95, -0.50), (52, -12, 0)), (-14, -6, 0), (0.30, -1.0, 0, 0.0), (-0.30, 0.8, 0, 0.35),
          ((1.0, 0.15, 0.75), (0.10, 0.05, 1.0), (0, -1, 0)), ((-0.80, 0.05, -1.0), SH_UP, SH_EDGE), neck=(-30, 0, 0)),
        K(0.32, "linear", ((0.0, -0.95, -0.55), (52, 4, 0)), (-14, 6, 0), (0.30, 0.8, 0, 0.35), (-0.30, -1.0, 0, 0.0),
          ((1.0, 0.15, 0.75), (0.10, 0.05, 1.0), (0, -1, 0)), ((-0.85, -0.05, -0.75), SH_UP, SH_EDGE), neck=(-30, 0, 0)),
        K(0.40, "in", ((-0.08, -1.00, -1.05), (28, -30, 0)), (-12, -22, 0), (0.65, 0.55, -40, 0), (-0.55, -1.75, 8, 0),
          ((1.05, 0.0, 0.45), (0.20, 0.20, 1.0), (0, -1, 0)), ((-0.50, 0.25, -2.10), SH_UP, (1, 0, 0.08)), neck=(10, 10, 0)),
        K(0.58, "linear", ((-0.08, -1.00, -1.00), (27, -30, 0)), (-11, -22, 0), (0.65, 0.55, -40, 0), (-0.55, -1.75, 8, 0),
          ((1.05, 0.0, 0.45), (0.20, 0.20, 1.0), (0, -1, 0)), ((-0.50, 0.25, -2.05), SH_UP, (1, 0, 0.08)), neck=(10, 10, 0)),
        {"t": 0.80, "ease": "inout", "idle": True},
    ]},
    # S2 RADIANT SMITE (single + DoT) 1.0 s: rise tall and arch back with the sword high over the head (prep 0.50, a held breath),
    # then a huge lunging overhead chop that drives the blade into the ground in front
    "SwsSmite": {"Strike": 0.50, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.22, "out", ((0.05, -0.15, 0.30), (-16, -25, 0)), (-8, -16, 0), (0.55, 0.55, -40, 0), (-0.50, -0.40, -4, 0),
          ((0.50, 1.20, 0.05), (0.05, 1.0, 0.10), (0, 0, -1)), ((-0.80, 0.20, -0.90), SH_UP, SH_EDGE), neck=(-8, 18, 0)),
        K(0.40, "inout", ((0.10, -0.12, 0.40), (-22, -30, 0)), (-10, -20, 0), (0.55, 0.55, -42, 0), (-0.50, -0.40, -4, 0),
          ((0.45, 1.65, 0.20), (-0.10, 1.0, 0.25), (0, 0, -1)), ((-0.80, 0.25, -0.85), SH_UP, SH_EDGE), neck=(-12, 22, 0)),
        K(0.50, "in", ((-0.05, -1.15, -0.95), (38, 8, 0)), (-18, 8, 0), (0.60, 0.50, -30, 0), (-0.55, -1.60, 10, 0),
          ((0.20, -0.55, -1.35), (0.0, -0.85, -1.0), (1, 0, 0)), ((-1.0, 0.15, -0.30), SH_UP, SH_EDGE), neck=(12, -2, 0)),
        K(0.70, "out", ((-0.05, -1.15, -0.90), (37, 8, 0)), (-17, 8, 0), (0.60, 0.50, -30, 0), (-0.55, -1.60, 10, 0),
          ((0.20, -0.58, -1.32), (0.0, -0.85, -1.0), (1, 0, 0)), ((-1.0, 0.15, -0.30), SH_UP, SH_EDGE), neck=(12, -2, 0)),
        {"t": 1.00, "ease": "inout", "idle": True},
    ]},
    # S3 SHIELD BASH (single + long stun 4 s) 1.2 s: body turned HARD left so the shield arm is pulled far back at the hip (prep 0.60),
    # sword forward as a counterweight, then the whole body unwinds (-85 degrees) in a huge step and drives the shield at head height
    "SwsShieldBash": {"Strike": 0.60, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.30, "out", ((0.0, -0.95, 0.30), (10, 55, 0)), (-6, 30, 0), (0.55, -0.70, 20, 0), (-0.50, 0.55, 40, 0),
          ((0.80, 0.15, -1.10), (0.10, 0.40, -1.0), (0, -1, 0)), ((-0.30, 0.0, 0.05), SH_UP, (1, 0, -0.1)), neck=(4, -40, 0)),
        K(0.50, "inout", ((0.0, -1.05, 0.38), (12, 62, 0)), (-6, 34, 0), (0.55, -0.75, 24, 0), (-0.50, 0.60, 44, 0),
          ((0.70, 0.15, -0.85), (0.10, 0.40, -1.0), (0, -1, 0)), ((-0.25, -0.05, 0.10), SH_UP, (1, 0, -0.1)), neck=(4, -44, 0)),
        K(0.60, "in", ((-0.12, -0.95, -0.85), (22, -28, 0)), (-14, -18, 0), (0.55, 0.45, -45, 0), (-0.50, -1.40, 0, 0),
          ((0.95, 0.30, -0.05), (0.30, 0.90, -0.10), (0, -1, 0)), ((-0.45, 0.45, -2.15), SH_UP, (1, 0, 0.08)), neck=(6, 10, 0)),
        K(0.90, "linear", ((-0.12, -0.95, -0.80), (21, -28, 0)), (-13, -18, 0), (0.55, 0.45, -45, 0), (-0.50, -1.40, 0, 0),
          ((0.95, 0.30, -0.05), (0.30, 0.90, -0.10), (0, -1, 0)), ((-0.45, 0.45, -2.05), SH_UP, (1, 0, 0.08)), neck=(6, 10, 0)),
        {"t": 1.20, "ease": "inout", "idle": True},
    ]},
    # A1 SANCTIFIED CLEAVE (AoE spin, small radius) 1.2 s: low wide crouch with the sword drawn far back right (prep 0.60), then arms
    # flung wide in a flat horizontal sweep (the 360 turn is done in code, SpinCurve)
    "SwsCleave": {"Strike": 0.60, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.30, "out", ((0.10, -0.95, 0.25), (14, -62, 0)), (-8, -34, 0), (0.70, 0.60, -60, 0), (-0.60, -0.50, 0, 0),
          ((1.15, 0.0, 0.55), (0.90, 0.05, 0.50), (0, -1, 0)), ((-0.75, 0.10, -1.0), SH_UP, SH_EDGE), neck=(4, 36, 0)),
        K(0.60, "inout", ((0.0, -1.10, 0.0), (10, -72, 0)), (-6, -42, 0), (0.75, 0.50, -60, 0), (-0.70, -0.30, 0, 0),
          ((0.80, 0.10, 0.10), (1.0, 0.0, -0.30), (0, -1, 0)), ((-0.85, 0.10, -0.50), (-0.4, 1.0, 0.0), SH_EDGE), neck=(4, 44, 0)),
        K(0.78, "linear", ((0.0, -1.10, 0.0), (10, -72, 0)), (-6, -42, 0), (0.75, 0.50, -60, 0), (-0.70, -0.30, 0, 0),
          ((0.80, 0.10, 0.10), (1.0, 0.0, -0.30), (0, -1, 0)), ((-0.85, 0.10, -0.50), (-0.4, 1.0, 0.0), SH_EDGE), neck=(4, 44, 0)),
        K(0.95, "inout", ((0.04, -0.70, 0.10), (6, -30, 0)), (-4, -20, 0), (0.55, 0.55, -42, 0), (-0.50, -0.45, -2, 0),
          ((0.85, 0.0, -0.55), (0.45, 0.30, -1.0), (0, -1, 0)), ((-0.80, 0.10, -1.0), SH_UP, SH_EDGE), neck=(4, 20, 0)),
        {"t": 1.20, "ease": "inout", "idle": True},
    ]},
    # A2 CONSECRATION (AoE 45-degree forward fan + DoT) 1.4 s: arch back with the sword held high (prep 0.70), then a deep lunge that
    # plants the blade into the ground ahead; held crouch while the light spreads, then rise
    "SwsConsecrate": {"Strike": 0.70, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.28, "out", ((0.06, -0.50, 0.20), (-6, -24, 0)), (-4, -16, 0), (0.55, 0.55, -40, 0), (-0.50, -0.40, -4, 0),
          ((0.60, 1.10, 0.10), (0.10, 1.0, 0.10), (0, 0, -1)), ((-0.80, 0.20, -0.90), SH_UP, SH_EDGE), neck=(-6, 18, 0)),
        K(0.55, "inout", ((0.10, -0.12, 0.45), (-24, -28, 0)), (-12, -20, 0), (0.55, 0.55, -42, 0), (-0.50, -0.40, -4, 0),
          ((0.45, 1.70, 0.25), (-0.10, 1.0, 0.25), (0, 0, -1)), ((-0.80, 0.25, -0.85), SH_UP, SH_EDGE), neck=(-14, 22, 0)),
        K(0.70, "in", ((-0.05, -1.15, -0.80), (40, 6, 0)), (-18, 6, 0), (0.60, 0.45, -30, 0), (-0.55, -1.45, 10, 0),
          ((0.25, -0.75, -1.30), (-0.02, -1.0, -0.20), (1, 0, 0)), ((-1.0, 0.0, -0.40), SH_UP, SH_EDGE), neck=(12, -2, 0)),
        K(1.05, "linear", ((-0.05, -1.15, -0.76), (39, 6, 0)), (-17, 6, 0), (0.60, 0.45, -30, 0), (-0.55, -1.45, 10, 0),
          ((0.25, -0.77, -1.28), (-0.02, -1.0, -0.20), (1, 0, 0)), ((-1.0, 0.0, -0.40), SH_UP, SH_EDGE), neck=(12, -2, 0)),
        K(1.22, "out", ((0.02, -0.65, 0.0), (8, -14, 0)), (-4, -8, 0), (0.55, 0.50, -38, 0), (-0.50, -0.60, -2, 0),
          ((0.55, 0.10, -0.80), (0.12, 0.30, -1.0), (1, 0, 0)), ((-0.80, 0.10, -1.0), SH_UP, SH_EDGE)),
        {"t": 1.40, "ease": "inout", "idle": True},
    ]},
    # A3 BASTION SLAM (AoE circle + short stun) 1.6 s: very deep crouch (prep 0.30), huge leap with the shield held overhead and the legs
    # tucked (apex 0.55-0.70, Lift in code), then a crashing slam of the shield into the ground at 0.80, held crouch, rise
    "SwsBastion": {"Strike": 0.80, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.30, "out", ((0.0, -1.20, 0.30), (26, -30, 0)), (-10, -16, 0), (0.70, 0.70, -45, 0), (-0.65, -0.50, 0, 0),
          ((0.90, -0.40, 0.20), (0.20, 0.20, 1.0), (0, -1, 0)), ((-0.85, -0.20, -1.0), SH_UP, SH_EDGE), neck=(6, 18, 0)),
        K(0.55, "out", ((0.0, 0.55, 0.05), (-8, -12, 0)), (-4, -8, 0), (0.50, 0.50, -40, 1.0), (-0.50, -0.30, -4, 0.8),
          ((1.10, 0.50, -0.20), (0.50, 0.80, -0.20), (0, -1, 0)), ((-0.40, 1.75, -0.40), (0.0, 0.90, -0.45), SH_EDGE), neck=(-10, 8, 0)),
        K(0.70, "linear", ((0.0, 0.40, 0.0), (-4, -10, 0)), (-3, -6, 0), (0.50, 0.50, -40, 1.0), (-0.50, -0.30, -4, 0.8),
          ((1.10, 0.50, -0.20), (0.50, 0.80, -0.20), (0, -1, 0)), ((-0.40, 1.85, -0.40), (0.0, 0.90, -0.45), SH_EDGE), neck=(-10, 8, 0)),
        K(0.80, "in", ((-0.05, -1.25, -0.90), (38, -8, 0)), (-16, -4, 0), (0.60, 0.40, -35, 0), (-0.60, -1.10, 8, 0),
          ((1.05, -0.30, 0.0), (0.40, 0.10, 1.0), (0, -1, 0)), ((-0.35, -0.95, -1.65), (0.0, 0.50, -0.85), (1, 0, 0)), neck=(12, 4, 0)),
        K(1.15, "linear", ((-0.05, -1.25, -0.86), (37, -8, 0)), (-15, -4, 0), (0.60, 0.40, -35, 0), (-0.60, -1.10, 8, 0),
          ((1.05, -0.30, 0.0), (0.40, 0.10, 1.0), (0, -1, 0)), ((-0.35, -0.95, -1.62), (0.0, 0.50, -0.85), (1, 0, 0)), neck=(12, 4, 0)),
        K(1.35, "out", ((0.0, -0.65, 0.0), (8, -14, 0)), (-5, -8, 0), (0.55, 0.50, -38, 0), (-0.50, -0.50, -2, 0),
          ((0.80, -0.10, -0.60), (0.15, 0.40, -1.0), (0, -1, 0)), ((-0.85, 0.05, -1.10), SH_UP, SH_EDGE)),
        {"t": 1.60, "ease": "inout", "idle": True},
    ]},
    # B1 BULWARK STANCE (armor up) 0.8 s: stamp into a very wide low stance (left foot lifted 0.4 then slammed down), shield raised high and
    # big in front, sword laid across behind it
    "SwsBulwark": {"Strike": 0.40, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.20, "out", ((0.04, -0.50, 0.10), (2, -10, 0)), (-2, -8, 0), (0.70, 0.55, -35, 0), (-0.60, -0.40, -4, 0.45),
          ((0.60, 0.05, -0.80), (0.10, 0.50, -1.0), (0, -1, 0)), ((-0.80, 0.50, -1.15), SH_UP, SH_EDGE), neck=(2, 8, 0)),
        K(0.40, "in", ((0.0, -0.90, 0.0), (8, -18, 0)), (-5, 0, 0), (0.95, 0.35, -30, 0), (-0.95, -0.60, 15, 0),
          ((0.40, 0.10, -0.85), (-0.85, 0.25, -0.50), (0, -1, 0)), ((-0.55, 0.65, -1.25), (0.0, 1.0, -0.05), (1, 0, 0)), neck=(4, 0, 0)),
        K(0.58, "linear", ((0.0, -0.90, 0.0), (8, -18, 0)), (-5, 0, 0), (0.95, 0.35, -30, 0), (-0.95, -0.60, 15, 0),
          ((0.40, 0.10, -0.85), (-0.85, 0.25, -0.50), (0, -1, 0)), ((-0.55, 0.65, -1.25), (0.0, 1.0, -0.05), (1, 0, 0)), neck=(4, 0, 0)),
        {"t": 0.80, "ease": "inout", "idle": True},
    ]},
    # B2 ZEAL / stun resist 1.0 s: arch back with the sword thrown up and out (prep 0.50), then slam it down onto the top edge of the
    # shield with a crouch - a CLANG
    "SwsZeal": {"Strike": 0.50, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.26, "out", ((0.05, -0.20, 0.25), (-14, -20, 0)), (-8, -12, 0), (0.55, 0.55, -40, 0), (-0.50, -0.45, -3, 0),
          ((1.0, 1.20, -0.10), (0.40, 1.0, 0.0), (0, 0, -1)), ((-0.70, 0.30, -1.0), SH_UP, SH_EDGE), neck=(-12, 16, 0)),
        K(0.50, "in", ((0.0, -0.90, -0.30), (22, -8, 0)), (-10, -6, 0), (0.60, 0.40, -35, 0), (-0.55, -1.00, 6, 0),
          ((0.45, 0.40, -0.75), (-1.0, 0.10, -0.25), (0, -1, 0)), ((-0.35, 0.35, -1.0), SH_UP, SH_EDGE), neck=(10, 0, 0)),
        K(0.72, "linear", ((0.0, -0.90, -0.28), (22, -8, 0)), (-10, -6, 0), (0.60, 0.40, -35, 0), (-0.55, -1.00, 6, 0),
          ((0.45, 0.40, -0.75), (-1.0, 0.10, -0.25), (0, -1, 0)), ((-0.35, 0.35, -1.0), SH_UP, SH_EDGE), neck=(10, 0, 0)),
        {"t": 1.00, "ease": "inout", "idle": True},
    ]},
    # B3 SECOND WIND (heal + max HP; later a party buff) 1.2 s: deep crouch with the arms hanging, an in-breath (prep 0.60), then explode up
    # onto the toes with the chest out and sword + shield thrown high and wide, head back
    "SwsWind": {"Strike": 0.60, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.30, "out", ((0.0, -1.10, 0.20), (28, -10, 0)), (-12, -6, 0), (0.60, 0.50, -38, 0), (-0.55, -0.45, -2, 0),
          ((0.95, -0.70, 0.0), (0.10, -1.0, 0.20), (0, 0, -1)), ((-1.0, -0.60, -0.20), (0.0, -1.0, 0.1), SH_EDGE), neck=(10, 8, 0)),
        K(0.60, "out", ((0.0, -0.18, 0.0), (-10, 0, 0)), (6, -2, 0), (0.50, 0.50, -35, 0), (-0.50, -0.45, 0, 0),
          ((1.35, 0.95, -0.10), (0.60, 1.0, 0.0), (0, 0, -1)), ((-1.35, 1.0, -0.30), (-0.50, 1.0, -0.10), SH_EDGE), neck=(-22, 0, 0)),
        K(0.80, "linear", ((0.0, -0.18, 0.0), (-9, 0, 0)), (5, -2, 0), (0.50, 0.50, -35, 0), (-0.50, -0.45, 0, 0),
          ((1.30, 0.90, -0.15), (0.55, 1.0, 0.0), (0, 0, -1)), ((-1.30, 0.95, -0.30), (-0.45, 1.0, -0.10), SH_EDGE), neck=(-18, 0, 0)),
        {"t": 1.20, "ease": "inout", "idle": True},
    ]},
    # D1 FORTRESS (shield value 90 %, rooted 8 s) 0.5 s: stamp down into a very low wide stance and plant the shield like a wall; the pose at
    # t = 0.25 is HELD in code for the whole 8 s; the move ends back on idle for chaining
    "SwsFortress": {"Strike": 0.25, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.14, "out", ((0.02, -0.65, 0.10), (6, -8, 0)), (-3, -6, 0), (0.70, 0.45, -30, 0), (-0.70, -0.50, 4, 0.40),
          ((0.60, 0.05, -0.85), (0.10, 0.30, -1.0), (0, -1, 0)), ((-0.80, 0.30, -1.20), SH_UP, SH_EDGE), neck=(4, 6, 0)),
        K(0.25, "in", ((0.0, -1.05, 0.0), (14, 0, 0)), (-6, 0, 0), (0.95, 0.20, -20, 0), (-0.95, -0.90, 10, 0),
          ((0.50, -0.10, -0.95), (-0.45, 0.15, -1.0), (0, -1, 0)), ((-0.45, 0.15, -1.10), (0.0, 1.0, -0.05), (1, 0, 0)), neck=(6, 0, 0)),
        K(0.38, "linear", ((0.0, -1.05, 0.0), (14, 0, 0)), (-6, 0, 0), (0.95, 0.20, -20, 0), (-0.95, -0.90, 10, 0),
          ((0.50, -0.10, -0.95), (-0.45, 0.15, -1.0), (0, -1, 0)), ((-0.45, 0.15, -1.10), (0.0, 1.0, -0.05), (1, 0, 0)), neck=(6, 0, 0)),
        {"t": 0.50, "ease": "inout", "idle": True},
    ]},
    # D2 BACKSTEP GUARD (shield value 30 % + short hop back) 0.5 s: crouch with the shield jerked up, spring backward leaning away with the
    # feet off the ground (apex 0.25), land guarded in a crouch
    "SwsBackstep": {"Strike": 0.25, "Keys": [
        {"t": 0.0, "idle": True},
        K(0.12, "out", ((0.06, -1.0, 0.20), (6, -20, 0)), (-6, -12, 0), (0.60, 0.55, -40, 0), (-0.55, -0.35, -4, 0),
          ((0.75, -0.10, -0.55), (0.10, 0.40, -1.0), (0, -1, 0)), ((-0.80, 0.40, -1.10), SH_UP, SH_EDGE), neck=(4, 18, 0)),
        K(0.25, "out", ((0.05, -0.10, 0.75), (-22, -12, 0)), (-8, -8, 0), (0.55, 0.75, -40, 0.7), (-0.50, -0.30, -4, 0.6),
          ((0.70, 0.0, -0.70), (0.10, 0.40, -1.0), (0, -1, 0)), ((-0.75, 0.65, -1.25), SH_UP, SH_EDGE), neck=(2, 14, 0)),
        K(0.34, "in", ((0.04, -0.90, 0.35), (8, -14, 0)), (-6, -8, 0), (0.60, 0.50, -38, 0), (-0.55, -0.45, -4, 0),
          ((0.70, -0.10, -0.55), (0.10, 0.40, -1.0), (0, -1, 0)), ((-0.80, 0.40, -1.05), SH_UP, SH_EDGE), neck=(4, 14, 0)),
        {"t": 0.50, "ease": "inout", "idle": True},
    ]},
})
COMBO = ["SwsCharge", "SwsSmite", "SwsShieldBash", "SwsCleave", "SwsConsecrate", "SwsBastion", "SwsBulwark", "SwsZeal",
         "SwsWind", "SwsFortress", "SwsBackstep"]
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "SwsSkills")

SW_SPEC, SW_SEQ, SW_MOVES = run()
