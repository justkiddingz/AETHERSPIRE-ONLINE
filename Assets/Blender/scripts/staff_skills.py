"""Aether STAFF skill moves (Mage, arcane / frost cyan). Roster = docs/claude-memory/project-staff-skill-roster.md.
Reuses the whole rig / IK / preview of staff_combo.py (exec'd below, its combo run is skipped); only the move table differs.
Run inside Blender (class_weapons.py first):
    exec(open(r"<repo>/Assets/Blender/scripts/staff_skills.py", encoding="utf-8").read())
Output: scene "Idle_StaffSkills" (preview, one move every INTERVAL s), Assets/Blender/StaffSkills/staff_skills_moves.lua

STRUCTURE (user 2026-12-05): a cast = CAST LOOP (3 styles: attack / buff / defense; plays while the cast bar fills, keys 0.25 .. 1.15 loop,
code repeats that range and speeds it up with Cast Speed) + a RELEASE move when the cast succeeds. Every release starts on its style's READY
pose (= the loop's first loop key) and ends on the Staff idle, so loop -> release chains without a pop. Mages WARP, no dash (warp / blink = code).
  Cast loops : StfCastAtk (staff raised at the right, tip sweeping) | StfCastBuff (staff upright in two hands, slow sway) | StfCastDef (staff across the chest, guard crouch)
  Releases   : StfOrb 0.30 | StfNeedle 0.24 | StfShackle 0.28 | StfComet 0.30 | StfBlizzard 0.62 | StfSlam 0.40 (after the warp)
               StfIntellect 0.35 | StfFlow 0.45 | StfSurge 0.35 | StfBarrier 0.34 | StfBlink 0.25 (warp back in code)
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "staff_combo.py"), encoding="utf-8").read()
_src = _src.replace("SC_SPEC, SC_SEQ, SC_MOVES = run()", "")
_src = _src.replace("StaffCombo", "StaffSkills").replace("staff_combo_moves.lua", "staff_skills_moves.lua")
exec(_src)

MOVES_SRC.clear()
INTERVAL = 2.0
FREE_FWD = ("free", (-0.6, -0.1, -0.7), (-0.1, 0.3, -1.0), UP)


def RA(t, ease="out", head=(0.2, 1.0, -0.2), grip=(0.85, 0.55, -0.35)):
    """ATTACK ready: right hand raises the staff beside the head, left hand reaches forward"""
    return K(t, ease, ((0.04, -0.14, 0.06), (-3, -14, 0)), (-2, -10, 0), (0.45, 0.10, -18, 0), (-0.45, -0.10, 14, 0),
             (grip, head, (1, 0, 0)), FREE_FWD, neck=(-4, 10, 0))


def RB(t, ease="out", head=(0.0, 1.0, 0.05), grip=(0.32, 0.60, -0.75), slide=-0.8):
    """BUFF ready: staff upright in front of the chest, both hands"""
    return K(t, ease, ((0.0, -0.10, 0.05), (-4, 0, 0)), (-2, 0, 0), (0.46, 0.12, -14, 0), (-0.46, 0.0, 14, 0),
             (grip, head, (1, 0, 0)), ("on", slide), neck=(-6, 0, 0))


def RD(t, ease="out", head=(-1.0, 0.12, -0.10), grip=(0.80, 0.20, -0.75)):
    """DEFENSE ready: guard crouch, staff held crosswise in front of the chest"""
    return K(t, ease, ((0.04, -0.45, 0.18), (10, -14, 0)), (-4, -8, 0), (0.55, 0.0, -20, 0), (-0.50, -0.20, 10, 0),
             (grip, head, (1, 0, 0)), ("on", 1.2), neck=(6, 8, 0))


IDLE_KEY = {"t": 0.0, "idle": True}


def end(t):
    return {"t": t, "ease": "inout", "idle": True}


MOVES_SRC.update({
    # ---------------------------------------------------------------- cast loops (loop range 0.25 .. 1.15)
    "StfCastAtk": {"Strike": 0.25, "Keys": [
        IDLE_KEY, RA(0.25),
        RA(0.55, "inout", head=(0.55, 1.0, -0.05), grip=(0.90, 0.60, -0.30)),
        RA(0.85, "inout", head=(-0.10, 1.0, -0.45), grip=(0.80, 0.50, -0.40)),
        RA(1.15, "inout"), end(1.40)]},
    "StfCastBuff": {"Strike": 0.25, "Keys": [
        IDLE_KEY, RB(0.25),
        RB(0.65, "inout", head=(0.10, 1.0, 0.0), grip=(0.34, 0.66, -0.74)),
        RB(1.15, "inout"), end(1.40)]},
    "StfCastDef": {"Strike": 0.25, "Keys": [
        IDLE_KEY, RD(0.25),
        RD(0.70, "inout", head=(-1.0, 0.25, -0.10), grip=(0.80, 0.24, -0.75)),
        RD(1.15, "inout"), end(1.40)]},

    # ---------------------------------------------------------------- ATTACK releases
    # 1 AETHER ORB: both hands haul the staff overhead (charge), then drive the crystal forward - the big orb leaves (strike 0.30)
    "StfOrb": {"Strike": 0.30, "Keys": [
        RA(0.0, "linear"),
        K(0.14, "out", ((0.0, -0.16, 0.06), (-4, -10, 0)), (3, -8, 0), (0.48, 0.20, -22, 0), (-0.48, 0.10, 22, 0),
          ((0.55, 0.95, -0.35), (0.05, 1.0, 0.1), (1, 0, 0)), ("on", -0.8), neck=(-8, 10, 0)),
        K(0.30, "in", ((0.0, -0.26, -0.28), (8, 4, 0)), (-10, 4, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.52, 0.25, -1.05), (0.0, 0.40, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        K(0.50, "linear", ((0.0, -0.26, -0.26), (7, 4, 0)), (-9, 4, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.55, 0.22, -1.0), (0.0, 0.45, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        end(0.85)]},
    # 2 RIME NEEDLE: a light one-handed flick, the crystal snaps to the target (strike 0.24)
    "StfNeedle": {"Strike": 0.24, "Keys": [
        RA(0.0, "linear"),
        K(0.12, "out", ((0.04, -0.14, 0.10), (5, -26, 0)), (-4, -22, 0), (0.42, 0.05, -20, 0), (-0.42, -0.1, 14, 0),
          ((0.95, -0.25, 0.05), (0.15, 0.85, 0.55), (1, 0, 0)), FREE_FWD, neck=(-2, 22, 0)),
        K(0.24, "in", ((0.0, -0.10, -0.12), (3, 6, 0)), (-6, 8, 0), (0.42, 0.05, -12, 0), (-0.42, -0.1, 14, 0),
          ((0.72, 0.05, -0.95), (-0.1, 0.45, -1.0), (1, 0, 0)), ("free", (-0.65, -0.2, -0.6), (-0.3, 0.2, -1.0), UP), neck=(-3, 4, 0)),
        K(0.38, "out", ((0.0, -0.10, -0.10), (3, 4, 0)), (-5, 6, 0), (0.42, 0.05, -12, 0), (-0.42, -0.1, 14, 0),
          ((0.74, 0.0, -0.90), (-0.1, 0.5, -1.0), (1, 0, 0)), ("free", (-0.65, -0.2, -0.6), (-0.3, 0.2, -1.0), UP), neck=(-3, 6, 0)),
        end(0.70)]},
    # 3 ICE SHACKLE: point at the target, then a twist of the wrist presses the crystal down - a lock (strike 0.28)
    "StfShackle": {"Strike": 0.28, "Keys": [
        RA(0.0, "linear"),
        K(0.16, "out", ((0.02, -0.14, 0.04), (3, -10, 0)), (-2, -8, 0), (0.45, 0.10, -16, 0), (-0.45, -0.1, 14, 0),
          ((0.80, 0.30, -0.70), (0.05, 0.50, -1.0), (1, 0, 0)), FREE_FWD, neck=(-2, 6, 0)),
        K(0.28, "in", ((0.0, -0.22, -0.16), (6, 2, 0)), (-6, 4, 0), (0.45, 0.05, -14, 0), (-0.45, -0.05, 14, 0),
          ((0.70, 0.05, -1.00), (0.0, -0.45, -1.0), (1, 0, 0)), ("free", (-0.65, -0.2, -0.65), (-0.3, 0.2, -1.0), UP), neck=(2, 2, 0)),
        K(0.55, "linear", ((0.0, -0.22, -0.14), (6, 2, 0)), (-6, 4, 0), (0.45, 0.05, -14, 0), (-0.45, -0.05, 14, 0),
          ((0.70, 0.05, -0.98), (0.0, -0.45, -1.0), (1, 0, 0)), ("free", (-0.65, -0.2, -0.65), (-0.3, 0.2, -1.0), UP), neck=(2, 2, 0)),
        end(0.85)]},
    # 4 ARCANE COMET: staff lifted overhead with both hands, then brought down to point at the target spot (strike 0.30)
    "StfComet": {"Strike": 0.30, "Keys": [
        RA(0.0, "linear"),
        K(0.15, "out", ((0.0, -0.18, 0.08), (-8, -6, 0)), (4, -4, 0), (0.48, 0.25, -22, 0), (-0.48, 0.15, 22, 0),
          ((0.55, 1.05, -0.30), (0.05, 1.0, 0.20), (1, 0, 0)), ("on", -0.8), neck=(-10, 6, 0)),
        K(0.30, "in", ((0.0, -0.30, -0.22), (10, 2, 0)), (-8, 2, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.52, 0.30, -1.00), (0.0, -0.25, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        K(0.55, "linear", ((0.0, -0.30, -0.20), (9, 2, 0)), (-8, 2, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.52, 0.30, -0.98), (0.0, -0.25, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        end(0.95)]},
    # 5 BLIZZARD: overhead, the crystal draws one small circle, then points down at the target spot (strike 0.62)
    "StfBlizzard": {"Strike": 0.62, "Keys": [
        RA(0.0, "linear"),
        K(0.16, "out", ((0.0, -0.18, 0.06), (-6, -6, 0)), (3, -4, 0), (0.48, 0.25, -22, 0), (-0.48, 0.15, 22, 0),
          ((0.55, 1.02, -0.30), (0.45, 1.0, 0.0), (1, 0, 0)), ("on", -0.8), neck=(-10, 6, 0)),
        K(0.30, "inout", ((0.0, -0.18, 0.06), (-6, -2, 0)), (3, 0, 0), (0.48, 0.25, -22, 0), (-0.48, 0.15, 22, 0),
          ((0.55, 1.02, -0.30), (0.0, 1.0, -0.45), (1, 0, 0)), ("on", -0.8), neck=(-10, 0, 0)),
        K(0.44, "inout", ((0.0, -0.18, 0.06), (-6, 4, 0)), (3, 4, 0), (0.48, 0.25, -22, 0), (-0.48, 0.15, 22, 0),
          ((0.30, 1.02, -0.30), (-0.45, 1.0, 0.0), (1, 0, 0)), ("on", -0.3), neck=(-10, -4, 0)),
        K(0.62, "in", ((0.0, -0.30, -0.22), (10, 2, 0)), (-8, 2, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.52, 0.30, -1.00), (0.0, -0.25, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        K(0.85, "linear", ((0.0, -0.30, -0.20), (9, 2, 0)), (-8, 2, 0), (0.45, 0.10, -14, 0), (-0.45, 0.05, 14, 0),
          ((0.52, 0.30, -0.98), (0.0, -0.25, -1.0), (1, 0, 0)), ("on", -0.8), neck=(4, 2, 0)),
        end(1.20)]},
    # 6 GLACIAL SLAM (after the warp, code): staff hauled overhead, both hands crash the crystal into the ground, held crouch (strike 0.40)
    "StfSlam": {"Strike": 0.40, "Keys": [
        RA(0.0, "linear"),
        K(0.18, "out", ((0.0, -0.20, -0.05), (-8, -4, 0)), (4, -2, 0), (0.48, 0.30, -20, 0), (-0.48, 0.20, 20, 0),
          ((0.52, 1.10, -0.20), (0.05, 1.0, 0.25), (1, 0, 0)), ("on", -0.8), neck=(-12, 4, 0)),
        K(0.40, "in", ((0.0, -0.75, -0.20), (14, 2, 0)), (-6, 4, 0), (0.46, 0.0, -10, 0), (-0.46, -0.05, 16, 0),
          ((0.15, 0.05, -0.85), (0.0, -0.75, -0.66), (1, 0, 0)), ("on", -0.25), neck=(10, 2, 0)),
        K(0.80, "linear", ((0.0, -0.75, -0.18), (14, 2, 0)), (-6, 4, 0), (0.46, 0.0, -10, 0), (-0.46, -0.05, 16, 0),
          ((0.15, 0.03, -0.83), (0.0, -0.75, -0.66), (1, 0, 0)), ("on", -0.25), neck=(10, 2, 0)),
        end(1.15)]},

    # ---------------------------------------------------------------- BUFF releases (start on the buff ready pose)
    # 7 ARCANE INTELLECT: the staff lowers a touch, then rises tall overhead - the crystal flares (strike 0.35)
    "StfIntellect": {"Strike": 0.35, "Keys": [
        RB(0.0, "linear"),
        RB(0.15, "out", head=(0.0, 1.0, 0.1), grip=(0.34, 0.30, -0.78), slide=-0.4),
        K(0.35, "out", ((0.0, -0.10, 0.0), (-8, 0, 0)), (4, 0, 0), (0.46, 0.20, -12, 0), (-0.46, 0.15, 12, 0),
          ((0.40, 1.10, -0.20), (0.0, 1.0, 0.05), (1, 0, 0)), ("on", -0.8), neck=(-14, 0, 0)),
        K(0.60, "linear", ((0.0, -0.10, 0.0), (-8, 0, 0)), (4, 0, 0), (0.46, 0.20, -12, 0), (-0.46, 0.15, 12, 0),
          ((0.40, 1.08, -0.20), (0.0, 1.0, 0.05), (1, 0, 0)), ("on", -0.8), neck=(-14, 0, 0)),
        end(1.00)]},
    # 8 TEMPORAL FLOW: the staff whirls once in a vertical circle at the side (time spins), then snaps upright (strike 0.45)
    "StfFlow": {"Strike": 0.45, "Keys": [
        RB(0.0, "linear"),
        K(0.12, "out", ((0.04, -0.12, 0.05), (-2, -16, 0)), (-2, -10, 0), (0.46, 0.12, -14, 0), (-0.46, 0.0, 14, 0),
          ((0.90, 0.35, -0.55), (0.90, 0.40, -0.10), (1, 0, 0)), FREE_FWD, neck=(-4, 12, 0)),
        K(0.24, "linear", ((0.04, -0.12, 0.05), (-2, -16, 0)), (-2, -10, 0), (0.46, 0.12, -14, 0), (-0.46, 0.0, 14, 0),
          ((0.90, 0.35, -0.55), (0.0, -0.90, -0.40), (1, 0, 0)), FREE_FWD, neck=(-4, 12, 0)),
        K(0.34, "linear", ((0.04, -0.12, 0.05), (-2, -16, 0)), (-2, -10, 0), (0.46, 0.12, -14, 0), (-0.46, 0.0, 14, 0),
          ((0.90, 0.35, -0.55), (-0.90, 0.30, -0.20), (1, 0, 0)), FREE_FWD, neck=(-4, 12, 0)),
        K(0.45, "in", ((0.0, -0.10, 0.0), (-6, 0, 0)), (3, 0, 0), (0.46, 0.18, -12, 0), (-0.46, 0.10, 12, 0),
          ((0.45, 0.95, -0.55), (0.0, 1.0, 0.05), (1, 0, 0)), ("on", -0.8), neck=(-10, 0, 0)),
        K(0.70, "linear", ((0.0, -0.10, 0.0), (-6, 0, 0)), (3, 0, 0), (0.46, 0.18, -12, 0), (-0.46, 0.10, 12, 0),
          ((0.45, 0.95, -0.55), (0.0, 1.0, 0.05), (1, 0, 0)), ("on", -0.8), neck=(-10, 0, 0)),
        end(1.05)]},
    # 9 MANA SURGE: the staff is set down and planted, both hands resting on it while the power wells up (strike 0.35)
    "StfSurge": {"Strike": 0.35, "Keys": [
        RB(0.0, "linear"),
        K(0.20, "out", ((0.0, -0.40, 0.10), (6, 0, 0)), (-3, 0, 0), (0.50, 0.05, -14, 0), (-0.50, -0.10, 14, 0),
          ((0.15, 0.30, -0.80), (0.0, 1.0, 0.0), (1, 0, 0)), ("on", 0.35), neck=(6, 0, 0)),
        K(0.35, "in", ((0.0, -0.70, 0.05), (10, 0, 0)), (-4, 0, 0), (0.52, 0.0, -14, 0), (-0.52, -0.15, 14, 0),
          ((0.15, 0.20, -0.85), (0.0, 1.0, 0.0), (1, 0, 0)), ("on", 0.35), neck=(8, 0, 0)),
        K(0.65, "linear", ((0.0, -0.70, 0.05), (10, 0, 0)), (-4, 0, 0), (0.52, 0.0, -14, 0), (-0.52, -0.15, 14, 0),
          ((0.15, 0.20, -0.85), (0.0, 1.0, 0.0), (1, 0, 0)), ("on", 0.35), neck=(8, 0, 0)),
        end(1.00)]},

    # ---------------------------------------------------------------- DEFENSE releases (start on the defense ready pose)
    # 10 FROST BARRIER: crystal end slammed down in front, then both arms push outward as the ward rises (strike 0.34)
    "StfBarrier": {"Strike": 0.34, "Keys": [
        RD(0.0, "linear"),
        RD(0.16, "out", head=(-0.9, 0.5, -0.1), grip=(0.75, 0.55, -0.75)),
        K(0.34, "in", ((0.0, -0.70, -0.20), (14, 0, 0)), (-6, 0, 0), (0.52, 0.0, -14, 0), (-0.52, -0.10, 14, 0),
          ((0.15, 0.15, -0.85), (0.0, -0.71, -0.71), (1, 0, 0)), ("on", -0.25), neck=(6, 0, 0)),
        K(0.60, "linear", ((0.0, -0.70, -0.18), (14, 0, 0)), (-6, 0, 0), (0.52, 0.0, -14, 0), (-0.52, -0.10, 14, 0),
          ((0.15, 0.13, -0.83), (0.0, -0.71, -0.71), (1, 0, 0)), ("on", -0.25), neck=(6, 0, 0)),
        end(0.95)]},
    # 11 BLINK AWAY: the staff snaps tight to the chest, the body folds, then the arms open as it vanishes (warp back in code) (strike 0.25)
    "StfBlink": {"Strike": 0.25, "Keys": [
        RD(0.0, "linear"),
        K(0.12, "out", ((0.04, -0.70, 0.30), (14, -14, 0)), (-4, -10, 0), (0.55, 0.0, -20, 0), (-0.50, -0.20, 10, 0),
          ((0.60, 0.25, -0.60), (-0.9, 0.5, -0.1), (1, 0, 0)), ("on", 1.2), neck=(8, 8, 0)),
        K(0.25, "out", ((0.04, -0.15, 0.55), (-18, -10, 0)), (-8, -6, 0), (0.50, 0.30, -30, 0.5), (-0.50, 0.10, 20, 0.4),
          ((0.80, 0.50, -0.50), (0.30, 1.0, 0.0), (1, 0, 0)), FREE_FWD, neck=(-4, 8, 0)),
        K(0.45, "out", ((0.04, -0.70, 0.30), (8, -14, 0)), (-5, -8, 0), (0.55, 0.0, -20, 0), (-0.50, -0.20, 10, 0),
          ((0.80, 0.20, -0.75), (-1.0, 0.15, -0.1), (1, 0, 0)), ("on", 1.2), neck=(6, 8, 0)),
        end(0.75)]},
})
COMBO = ["StfCastAtk", "StfCastBuff", "StfCastDef", "StfOrb", "StfNeedle", "StfShackle", "StfComet", "StfBlizzard", "StfSlam",
         "StfIntellect", "StfFlow", "StfSurge", "StfBarrier", "StfBlink"]
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "StaffSkills")

SC_SPEC, SC_SEQ, SC_MOVES = run()
