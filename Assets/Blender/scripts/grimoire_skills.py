"""Soul GRIMOIRE skill moves (Summoner) - the CHARACTER's animation for each skill (user 2026-12-07).
Roster = docs/claude-memory/project-grimoire-skill-roster.md. Reuses the rig / IK / preview of grimoire_combo.py (real R15 character +
the real Soul Grimoire floating over the left palm; its combo run is skipped), only the move table differs.
Run inside Blender (class_weapons.py first):
    exec(open(r"<repo>/Assets/Blender/scripts/grimoire_skills.py", encoding="utf-8").read())
Output: scene "Idle_GrimoireSkills" (one move every INTERVAL s, markers), Assets/Blender/GrimoireSkills/grimoire_skills_moves.lua

Same structure as the Staff (mage rule): a CAST LOOP while the cast bar fills (3 styles: attack / buff / defense, loop 0.25 .. 1.15)
then a RELEASE when the cast succeeds. The right hand commands the shadow, the left hand carries the book (raising it raises the book).
  Cast loops : GrmCastAtk (right hand draws circles beside the book) | GrmCastBuff (both palms open, book raised) | GrmCastDef (guard crouch)
  Releases   : GrmSwap 0.30 | GrmGnaw 0.18 (3 rakes) | GrmBind 0.28 | GrmFist 0.40 | GrmMire 0.38 | GrmClap 0.40
               GrmPact 0.35 | GrmTwin 0.30 | GrmHarvest 0.45 | GrmEmbrace 0.34 | GrmVeil 0.25
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "grimoire_combo.py"), encoding="utf-8").read()
_src = _src.replace("GC_SPEC, GC_SEQ, GC_MOVES = run()", "")
_src = _src.replace("GrimoireCombo", "GrimoireSkills").replace("grimoire_combo_moves.lua", "grimoire_skills_moves.lua")
_src = _src.replace("camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34)", "camera=((-9.8, -8.2, 4.6), (0.0, -0.4, 2.7), 46)")
exec(_src)

MOVES_SRC.clear()
_K = K


SHOULDER = {"R": (0.95, 0.50, 0.0), "L": (-0.95, 0.50, 0.0)}
BIG = 1.6  # the R15 arm is short: push every hand target away from its shoulder, fit_reach() then stops it at full stretch


def far(palm, side):
    wrist, finger, normal = palm
    return (tuple(o + (v - o) * BIG for o, v in zip(SHOULDER[side], wrist)), finger, normal)


def K(t, ease, root, waist, rf, lf, Rp, Lp, **kw):
    """keys below are written with + root X = lean FORWARD; the rig is the other way round (- = forward)"""
    pos, (rx, ry, rz) = root
    return _K(t, ease, (pos, (-rx, ry, rz)), (-waist[0], waist[1], waist[2]), rf, lf, far(Rp, "R"), far(Lp, "L"), **kw)


INTERVAL = 2.0
IDLE_KEY = {"t": 0.0, "idle": True}


def end(t):
    return {"t": t, "ease": "inout", "idle": True}


def P(w, f, p=(0, 1, 0)):
    return (w, f, p)


FWD = (0.0, 0.05, -1.0)


def RA(t, ease="out", r=(0.95, 0.60, -0.70), rf=(0.0, 0.60, -0.80), l=(-0.70, 0.30, -1.00)):
    """ATTACK ready: book lifted on the left, right hand up beside it, weight back"""
    return K(t, ease, ((0.02, -0.20, 0.12), (-3, -12, 0)), (2, -10, 0), (0.48, 0.12, -16, 0), (-0.48, -0.12, 10, 0),
             P(r, rf, (0, 0.2, -1.0)), P(l, FWD), neck=(2, 10, 0))


def RB(t, ease="out", r=(1.00, 0.55, -0.70), l=(-0.90, 0.60, -0.80)):
    """BUFF ready: both palms open upward, chest up, book raised"""
    return K(t, ease, ((0.0, -0.10, 0.04), (-5, 0, 0)), (3, 0, 0), (0.46, 0.12, -14, 0), (-0.46, 0.0, 14, 0),
             P(r, (0.35, 0.15, -1.0), (0, 1, 0)), P(l, (-0.35, 0.15, -1.0)), neck=(-10, 0, 0))


def RD(t, ease="out", r=(0.30, 0.40, -0.95), l=(-0.45, 0.20, -0.90)):
    """DEFENSE ready: guard crouch, right forearm across the front, book tucked in"""
    return K(t, ease, ((0.03, -0.48, 0.16), (10, -12, 0)), (-4, -8, 0), (0.55, 0.05, -20, 0), (-0.50, -0.20, 10, 0),
             P(r, (-1.0, 0.25, -0.25), (0, 0, -1)), P(l, FWD), neck=(6, 8, 0))


MOVES_SRC.update({
    # ---------------------------------------------------------------- cast loops (loop range 0.25 .. 1.15)
    "GrmCastAtk": {"Strike": 0.25, "Keys": [
        IDLE_KEY, RA(0.25),
        RA(0.47, "inout", r=(1.10, 0.80, -0.55)),
        RA(0.70, "inout", r=(0.70, 0.95, -0.65)),
        RA(0.92, "inout", r=(0.55, 0.55, -0.90)),
        RA(1.15, "inout"), end(1.40)]},
    "GrmCastBuff": {"Strike": 0.25, "Keys": [
        IDLE_KEY, RB(0.25),
        RB(0.70, "inout", r=(1.05, 0.72, -0.62), l=(-0.95, 0.76, -0.70)),
        RB(1.15, "inout"), end(1.40)]},
    "GrmCastDef": {"Strike": 0.25, "Keys": [
        IDLE_KEY, RD(0.25),
        RD(0.70, "inout", r=(0.30, 0.50, -0.95), l=(-0.45, 0.28, -0.90)),
        RD(1.15, "inout"), end(1.40)]},

    # ---------------------------------------------------------------- ATTACK releases
    # 1 SHADOW SWAP: hand cocked at the shoulder, thrown at the target (the shadow flies), the body follows and drops in (strike 0.30)
    "GrmSwap": {"Strike": 0.30, "Keys": [
        RA(0.0, "linear"),
        K(0.16, "out", ((0.06, -0.26, 0.22), (-6, -30, 0)), (4, -24, 0), (0.55, 0.30, -30, 0), (-0.45, -0.20, 8, 0),
          P((1.05, 0.55, 0.05), (0.4, 0.7, -0.3), (0, 0, -1)), P((-0.55, 0.30, -1.20), FWD), neck=(0, 26, 0)),
        K(0.30, "in", ((-0.04, -0.34, -0.42), (14, 20, 0)), (-8, 18, 0), (0.45, 0.35, -6, 0), (-0.45, -0.75, 10, 0),
          P((0.25, 0.45, -1.52), FWD, (0, -1, 0)), P((-0.95, 0.05, -0.75), FWD), neck=(0, -10, 0)),
        K(0.52, "linear", ((-0.04, -0.62, -0.40), (18, 18, 0)), (-8, 16, 0), (0.48, 0.40, -6, 0), (-0.48, -0.75, 10, 0),
          P((0.20, 0.10, -1.40), FWD, (0, -1, 0)), P((-0.95, -0.05, -0.75), FWD), neck=(0, -8, 0)),
        end(0.90)]},
    # 2 GNAWING SHADE: three clawing rakes of the right hand - down-left, down-right, then a long pull (strike 0.18)
    "GrmGnaw": {"Strike": 0.18, "Keys": [
        RA(0.0, "linear"),
        K(0.10, "out", ((0.04, -0.20, 0.08), (-3, -18, 0)), (2, -14, 0), (0.48, 0.12, -18, 0), (-0.48, -0.15, 10, 0),
          P((1.35, 1.70, -0.20), (0.2, 0.7, -0.6), (0, -0.5, -1.0)), P((-0.70, 0.30, -1.00), FWD), neck=(0, 14, 0)),
        K(0.18, "in", ((-0.02, -0.28, -0.12), (8, 14, 0)), (-5, 12, 0), (0.48, 0.12, -14, 0), (-0.48, -0.30, 10, 0),
          P((-0.05, 0.20, -1.35), (-0.5, -0.4, -0.75), (0, -1, 0)), P((-0.75, 0.30, -1.00), FWD), neck=(2, -6, 0)),
        K(0.28, "out", ((-0.02, -0.22, 0.02), (0, 22, 0)), (0, 18, 0), (0.48, 0.12, -14, 0), (-0.48, -0.30, 10, 0),
          P((-0.10, 0.90, -0.90), (-0.4, 0.5, -0.75), (0, -0.5, -1.0)), P((-0.75, 0.28, -1.00), FWD), neck=(0, -12, 0)),
        K(0.38, "in", ((0.04, -0.30, -0.12), (8, -16, 0)), (-5, -14, 0), (0.48, 0.12, -18, 0), (-0.48, -0.30, 10, 0),
          P((1.10, 0.15, -1.05), (0.6, -0.4, -0.7), (0, -1, 0)), P((-0.65, 0.30, -1.10), FWD), neck=(2, 10, 0)),
        K(0.52, "out", ((0.02, -0.22, 0.06), (-4, 4, 0)), (3, 4, 0), (0.48, 0.12, -14, 0), (-0.48, -0.30, 10, 0),
          P((0.45, 1.00, -0.80), (0.0, 0.5, -0.85), (0, -0.5, -1.0)), P((-0.72, 0.28, -1.00), FWD), neck=(-4, 0, 0)),
        K(0.66, "in", ((0.06, -0.45, 0.28), (14, -18, 0)), (-8, -12, 0), (0.55, 0.30, -24, 0), (-0.48, -0.45, 10, 0),
          P((0.75, 0.00, -0.45), (0.1, -0.5, -0.85), (0, -1, 0)), P((-0.65, 0.35, -1.15), FWD), neck=(4, 12, 0)),
        end(1.05)]},
    # 3 SHADOW BIND: palm pushed down toward the target, then the fist is wrenched back and up - the hands seize it (strike 0.28)
    "GrmBind": {"Strike": 0.28, "Keys": [
        RA(0.0, "linear"),
        K(0.15, "out", ((0.0, -0.42, -0.22), (14, 6, 0)), (-6, 6, 0), (0.50, 0.15, -12, 0), (-0.50, -0.45, 10, 0),
          P((0.40, 0.00, -1.45), FWD, (0, -1, 0)), P((-0.80, 0.25, -0.90), FWD), neck=(4, 0, 0)),
        K(0.28, "in", ((0.03, -0.36, 0.14), (-6, -16, 0)), (4, -14, 0), (0.52, 0.28, -24, 0), (-0.48, -0.30, 10, 0),
          P((0.65, 0.65, -0.55), (0.1, 1.0, -0.15), (0, 0, -1)), P((-0.70, 0.35, -1.10), FWD), neck=(-2, 14, 0)),
        K(0.62, "linear", ((0.03, -0.36, 0.15), (-7, -17, 0)), (4, -15, 0), (0.52, 0.28, -24, 0), (-0.48, -0.30, 10, 0),
          P((0.66, 0.68, -0.52), (0.1, 1.0, -0.12), (0, 0, -1)), P((-0.70, 0.36, -1.09), FWD), neck=(-2, 14, 0)),
        end(0.95)]},
    # 4 GIANT'S FIST: both arms heaved overhead with a rise onto the back foot, then hammered down into a deep crouch (strike 0.40)
    "GrmFist": {"Strike": 0.40, "Keys": [
        RA(0.0, "linear"),
        K(0.22, "out", ((0.0, -0.06, 0.14), (-14, 0, 0)), (8, 0, 0), (0.50, 0.15, -18, 0), (-0.50, 0.05, 18, 0),
          P((0.90, 1.90, -0.05), (0.1, 1.0, 0.1), (0, 0, -1)), P((-0.85, 1.85, -0.10), (0.0, 1.0, -0.2)), neck=(-16, 0, 0)),
        K(0.40, "in", ((0.0, -0.85, -0.20), (22, 0, 0)), (-10, 0, 0), (0.55, 0.15, -14, 0), (-0.55, -0.45, 14, 0),
          P((0.55, -0.30, -1.20), (0.0, -0.6, -0.8), (0, -1, 0)), P((-0.65, -0.15, -1.15), FWD), neck=(8, 0, 0)),
        K(0.72, "linear", ((0.0, -0.85, -0.18), (22, 0, 0)), (-10, 0, 0), (0.55, 0.15, -14, 0), (-0.55, -0.45, 14, 0),
          P((0.56, -0.32, -1.17), (0.0, -0.6, -0.8), (0, -1, 0)), P((-0.66, -0.16, -1.12), FWD), neck=(8, 0, 0)),
        end(1.15)]},
    # 5 DEVOURING MIRE: down on one knee, the open right hand pressed into the ground - the shadow spreads from it (strike 0.38)
    "GrmMire": {"Strike": 0.38, "Keys": [
        RA(0.0, "linear"),
        K(0.18, "out", ((0.0, -0.20, 0.08), (-8, -10, 0)), (4, -6, 0), (0.48, 0.20, -18, 0), (-0.48, -0.10, 14, 0),
          P((1.15, 1.80, -0.10), (0.1, 0.9, -0.2), (0, 0, -1)), P((-0.70, 0.55, -0.90), FWD), neck=(-8, 8, 0)),
        K(0.38, "in", ((0.05, -1.25, 0.0), (28, -8, 0)), (-6, -6, 0), (0.55, 0.65, -10, 0), (-0.50, -0.65, 10, 0),
          P((0.55, -1.35, -1.15), (0.0, -0.25, -1.0), (0, -1, 0)), P((-0.90, -0.30, -0.85), FWD), neck=(-6, 6, 0)),
        K(0.80, "linear", ((0.05, -1.25, 0.0), (28, -8, 0)), (-6, -6, 0), (0.55, 0.65, -10, 0), (-0.50, -0.65, 10, 0),
          P((0.55, -1.37, -1.14), (0.0, -0.25, -1.0), (0, -1, 0)), P((-0.90, -0.28, -0.85), FWD), neck=(-8, 6, 0)),
        end(1.25)]},
    # 6 NIGHT CLAP: arms flung wide open, then swept together in front of the chest - the clap (strike 0.40)
    "GrmClap": {"Strike": 0.40, "Keys": [
        RA(0.0, "linear"),
        K(0.22, "out", ((0.0, -0.20, 0.18), (-10, 0, 0)), (6, 0, 0), (0.55, 0.10, -22, 0), (-0.55, -0.05, 22, 0),
          P((1.50, 0.65, -0.25), (1.0, 0.2, -0.3), (0, 0, -1)), P((-1.50, 0.65, -0.25), (-1.0, 0.2, -0.3)), neck=(-8, 0, 0)),
        K(0.40, "in", ((0.0, -0.40, -0.26), (12, 0, 0)), (-6, 0, 0), (0.52, 0.15, -14, 0), (-0.52, -0.45, 14, 0),
          P((0.20, 0.45, -1.35), (-0.2, 0.15, -1.0), (-1, 0, 0)), P((-0.20, 0.40, -1.35), (0.2, 0.15, -1.0)), neck=(6, 0, 0)),
        K(0.66, "linear", ((0.0, -0.40, -0.24), (11, 0, 0)), (-6, 0, 0), (0.52, 0.15, -14, 0), (-0.52, -0.45, 14, 0),
          P((0.22, 0.45, -1.32), (-0.2, 0.15, -1.0), (-1, 0, 0)), P((-0.22, 0.40, -1.32), (0.2, 0.15, -1.0)), neck=(6, 0, 0)),
        end(1.05)]},

    # ---------------------------------------------------------------- BUFF releases
    # 7 DARK PACT: the hand reaches over the book, takes the power and drives it into the chest; chest thrown out (strike 0.35)
    "GrmPact": {"Strike": 0.35, "Keys": [
        RB(0.0, "linear"),
        K(0.18, "out", ((0.0, -0.30, -0.08), (10, 10, 0)), (-6, 10, 0), (0.46, 0.12, -14, 0), (-0.46, 0.0, 14, 0),
          P((-0.30, 0.90, -1.10), (-0.7, -0.2, -0.7), (0, -1, 0)), P((-0.70, 0.40, -1.10), FWD), neck=(8, -10, 0)),
        K(0.35, "in", ((0.0, -0.14, 0.12), (-12, -4, 0)), (8, -2, 0), (0.48, 0.18, -16, 0), (-0.48, 0.05, 16, 0),
          P((0.20, 0.45, -0.70), (-1.0, 0.3, 0.0), (0, 0, 1)), P((-1.15, 0.35, -0.60), (-0.4, 0.1, -0.9)), neck=(-16, 0, 0)),
        K(0.65, "linear", ((0.0, -0.14, 0.12), (-12, -4, 0)), (8, -2, 0), (0.48, 0.18, -16, 0), (-0.48, 0.05, 16, 0),
          P((0.20, 0.46, -0.70), (-1.0, 0.3, 0.0), (0, 0, 1)), P((-1.16, 0.37, -0.58), (-0.4, 0.1, -0.9)), neck=(-16, 0, 0)),
        end(1.00)]},
    # 8 TWIN SHADE: a sweeping beckon out to the right - the companion steps out beside the caster - and a nod to it (strike 0.30)
    "GrmTwin": {"Strike": 0.30, "Keys": [
        RB(0.0, "linear"),
        K(0.14, "out", ((-0.03, -0.22, 0.0), (6, 20, 0)), (-3, 18, 0), (0.46, 0.12, -10, 0), (-0.46, 0.0, 14, 0),
          P((-0.20, 0.10, -1.15), (-0.8, -0.3, -0.5), (0, -1, 0)), P((-0.85, 0.45, -0.85), FWD), neck=(8, -14, 0)),
        K(0.30, "in", ((0.05, -0.18, 0.02), (-4, -28, 0)), (2, -24, 0), (0.55, 0.15, -34, 0), (-0.46, 0.0, 10, 0),
          P((1.45, 0.55, -0.55), (1.0, 0.25, -0.3), (0, 1, 0)), P((-0.75, 0.40, -1.00), FWD), neck=(-4, -10, 0)),
        K(0.66, "linear", ((0.05, -0.20, 0.02), (-3, -28, 0)), (2, -24, 0), (0.55, 0.15, -34, 0), (-0.46, 0.0, 10, 0),
          P((1.44, 0.55, -0.55), (1.0, 0.25, -0.3), (0, 1, 0)), P((-0.75, 0.40, -1.00), FWD), neck=(10, -12, 0)),
        end(1.05)]},
    # 9 SOUL HARVEST (party): both hands opened high and wide to the whole group, then the souls are drawn down into the book (strike 0.45)
    "GrmHarvest": {"Strike": 0.45, "Keys": [
        RB(0.0, "linear"),
        K(0.24, "out", ((0.0, -0.06, 0.06), (-12, 0, 0)), (8, 0, 0), (0.50, 0.15, -18, 0), (-0.50, 0.05, 18, 0),
          P((1.80, 1.65, -0.15), (0.6, 0.8, -0.2), (0, 0, -1)), P((-1.75, 1.65, -0.20), (-0.5, 0.7, -0.5)), neck=(-18, 0, 0)),
        K(0.45, "in", ((0.0, -0.45, -0.06), (10, 0, 0)), (-4, 0, 0), (0.52, 0.10, -14, 0), (-0.52, -0.20, 14, 0),
          P((0.15, 0.55, -1.00), (-1.0, 0.1, -0.2), (0, -1, 0)), P((-0.45, 0.10, -1.05), FWD), neck=(10, 0, 0)),
        K(0.72, "linear", ((0.0, -0.45, -0.05), (10, 0, 0)), (-4, 0, 0), (0.52, 0.10, -14, 0), (-0.52, -0.20, 14, 0),
          P((0.16, 0.54, -0.99), (-1.0, 0.1, -0.2), (0, -1, 0)), P((-0.46, 0.10, -1.04), FWD), neck=(10, 0, 0)),
        end(1.15)]},

    # ---------------------------------------------------------------- DEFENSE releases
    # 10 GIANT'S EMBRACE: arms thrown out, then hugged in across the body as the great arms close round (strike 0.34)
    "GrmEmbrace": {"Strike": 0.34, "Keys": [
        RD(0.0, "linear"),
        K(0.16, "out", ((0.0, -0.25, 0.10), (-6, -4, 0)), (4, -2, 0), (0.55, 0.10, -20, 0), (-0.52, -0.10, 18, 0),
          P((1.45, 0.50, -0.40), (1.0, 0.1, -0.3), (0, 0, -1)), P((-1.40, 0.50, -0.50), (-0.9, 0.1, -0.4)), neck=(-6, 0, 0)),
        K(0.34, "in", ((0.0, -0.75, 0.05), (16, 0, 0)), (-6, 0, 0), (0.55, 0.10, -16, 0), (-0.55, -0.20, 14, 0),
          P((-0.35, 0.35, -0.85), (-1.0, 0.5, 0.1), (0, 0, 1)), P((-0.15, 0.00, -1.05), (0.6, 0.1, -0.8)), neck=(14, 0, 0)),
        K(0.66, "linear", ((0.0, -0.75, 0.05), (16, 0, 0)), (-6, 0, 0), (0.55, 0.10, -16, 0), (-0.55, -0.20, 14, 0),
          P((-0.36, 0.36, -0.84), (-1.0, 0.5, 0.1), (0, 0, 1)), P((-0.15, 0.00, -1.04), (0.6, 0.1, -0.8)), neck=(14, 0, 0)),
        end(1.05)]},
    # 11 UMBRAL VEIL: the arm drawn across the face like a cloak, then swept down and out as the body melts back (strike 0.25)
    "GrmVeil": {"Strike": 0.25, "Keys": [
        RD(0.0, "linear"),
        K(0.12, "out", ((0.0, -0.40, 0.10), (10, 26, 0)), (-4, 22, 0), (0.50, 0.15, -6, 0), (-0.50, -0.15, 18, 0),
          P((-0.45, 0.90, -0.80), (-1.0, 0.2, 0.0), (0, 0, 1)), P((-0.80, 0.10, -0.80), FWD), neck=(8, -20, 0)),
        K(0.25, "out", ((0.06, -0.62, 0.40), (6, -30, 0)), (-6, -24, 0), (0.60, 0.35, -30, 0), (-0.48, -0.35, 6, 0),
          P((1.35, 0.00, -0.35), (0.8, -0.5, -0.2), (0, -1, 0)), P((-0.55, 0.25, -1.10), FWD), neck=(6, 24, 0)),
        K(0.50, "linear", ((0.06, -0.64, 0.42), (6, -30, 0)), (-6, -24, 0), (0.60, 0.35, -30, 0), (-0.48, -0.35, 6, 0),
          P((1.34, -0.02, -0.34), (0.8, -0.5, -0.2), (0, -1, 0)), P((-0.55, 0.25, -1.08), FWD), neck=(6, 24, 0)),
        end(0.85)]},
})
COMBO = ["GrmCastAtk", "GrmCastBuff", "GrmCastDef", "GrmSwap", "GrmGnaw", "GrmBind", "GrmFist", "GrmMire", "GrmClap",
         "GrmPact", "GrmTwin", "GrmHarvest", "GrmEmbrace", "GrmVeil"]
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "GrimoireSkills")


def fit_reach():
    """pull any hand target the arm cannot reach back toward its shoulder until the IK is clean"""
    import re
    for _ in range(40):
        build_moves()
        if not warnings:
            return
        for w in list(warnings):
            m = re.match(r"(\w+)\[(\d+)\]: (Right|Left) hand out of reach", w)
            if not m:
                continue
            key = MOVES_SRC[m[1]]["Keys"][int(m[2])]
            name = "Rpalm" if m[3] == "Right" else "Lpalm"
            wrist, finger, palm = key[name]
            chest = ((0.55 if m[3] == "Right" else -0.55), 0.45 + key["root"][0][1], -0.3 + key["root"][0][2])
            key[name] = (tuple(a + (b - a) * 0.07 for a, b in zip(wrist, chest)), finger, palm)


fit_reach()

GS_SPEC, GS_SEQ, GS_MOVES = run()

# ---------------------------------------------------------------- viewing panel (N key > "Grimoire"): one button per skill
import bpy  # noqa: E402

LABELS = ["Cast: attack", "Cast: buff", "Cast: defense", "1 Shadow Swap", "2 Gnawing Shade", "3 Shadow Bind", "4 Giant's Fist",
          "5 Devouring Mire", "6 Night Clap", "7 Dark Pact", "8 Twin Shade", "9 Soul Harvest", "10 Giant's Embrace", "11 Umbral Veil"]
# an attack / buff / defense release is shown after its own cast loop, as it will play in game
CAST_OF = {i: (0 if i < 9 else 1 if i < 12 else 2) for i in range(3, 14)}
_scn = bpy.data.scenes["Idle_GrimoireSkills"]
_fps = _scn.render.fps
_spans = [(int(round(i * INTERVAL * _fps)), int(round((i * INTERVAL + GS_MOVES[n]["Keys"][-1]["t"] + 0.35) * _fps))) for i, n in enumerate(COMBO)]
_scn.timeline_markers.clear()
for label, (a, _) in zip(LABELS, _spans):
    _scn.timeline_markers.new(label, frame=a)


class GRIMC_OT_play(bpy.types.Operator):
    bl_idname = "grimc.play"
    bl_label = "Play move"
    index: bpy.props.IntProperty(default=0)

    def execute(self, context):
        scene = bpy.data.scenes["Idle_GrimoireSkills"]
        context.window.scene = scene
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        a, b = (0, _spans[-1][1]) if self.index < 0 else _spans[self.index]
        scene.frame_start, scene.frame_end = a, b
        scene.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GRIMC_PT_panel(bpy.types.Panel):
    bl_label = "Grimoire: character moves"
    bl_idname = "GRIMC_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Grimoire"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.25
        for i, name in enumerate(LABELS):
            if i in (3, 9, 12):
                col.separator()
            col.operator("grimc.play", text=name, icon="PLAY").index = i
        col.separator()
        col.operator("grimc.play", text="Play all", icon="PLAY").index = -1
        self.layout.label(text="Space = pause")


for old_name in ("GRIM_PT_panel", "GRIM_OT_play", "GRIMC_PT_panel", "GRIMC_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (GRIMC_OT_play, GRIMC_PT_panel):
    bpy.utils.register_class(cls)
# the effect scene's frame handler is not needed here
for h in [h for h in bpy.app.handlers.frame_change_pre if getattr(h, "__module__", "") == "gview"]:
    bpy.app.handlers.frame_change_pre.remove(h)

_scn.sync_mode = "FRAME_DROP"
_scn.frame_start, _scn.frame_end = _spans[0]
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.region_3d.view_perspective = "CAMERA"
        space.shading.type = "SOLID"
        space.shading.color_type = "MATERIAL"
        space.overlay.show_overlays = False
        space.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Grimoire"
                except (AttributeError, TypeError):
                    pass
print("[GRIMOIRE SKILLS] ready", len(COMBO), "moves, warnings:", warnings or "none")
