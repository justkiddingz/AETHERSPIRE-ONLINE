"""New BASIC ATTACK moves for Bow and Soul Grimoire (user 2026-12-08), to match the reworked skills.
Same names and strike times as before (Config.Animations unchanged), only the poses are new.
  Bow     1 step draw (strike 0.22) | 2 low canted snap (0.20) | 3 sky draw: bow raised high, pulled down into a deep lunge (0.50)
  Grimoire 1 shadow throw (0.24)    | 2 backhand beckon (0.24) | 3 both hands overhead, hammered down (0.46)
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/basic_rework.py", encoding="utf-8").read())
Output: scenes "Idle_BowBasic" / "Idle_GrimoireBasic", Assets/Blender/BowRework/bow_basic_moves.lua,
Assets/Blender/GrimoireSkills/grimoire_basic_moves.lua
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# ============================================================================================================== BOW
B = {"__name__": "bowbasic", "BOW_SKILLS_MODE": True}
src = open(os.path.join(SCR, "bow_combo.py"), encoding="utf-8").read()
src = src.replace('"BowCombo", "Ranger bow 3-shot combo"', '"BowBasic", "Ranger bow basic (rework)"')
src = src.replace('"bow_combo_moves.lua"', '"bow_basic_moves.lua"').replace('"Assets", "Blender", "BowCombo")', '"Assets", "Blender", "BowRework")')
exec(src, B)
K, E, UP = B["K"], B["E"], B["UP"]


def S(t, ease, rp, ry, waist, bow, head, hand, finger=(0.0, 0.1, -1.0), neck=(2, 52, 0), rf=(0.55, 0.38, -40, 0), lf=(-0.45, -0.38, 15, 0)):
    return K(t, ease, (rp, ry), waist, rf, lf, (bow, head, E), (hand, finger, UP), neck=neck)


IDLE = {"t": 0.0, "idle": True}
B["MOVES_SRC"].clear()
B["MOVES_SRC"].update({
    "BowShot1": {"Strike": 0.22, "Keys": [
        IDLE,
        S(0.09, "out", (0.02, -0.18, -0.04), (-2, -42, 0), (0, -10, 0), (-0.42, 0.78, -1.62), (0.34, 1.0, 0.12), (0.0, 0.72, -0.85), neck=(-2, 44, 0)),
        S(0.17, "out", (0.03, -0.42, 0.14), (3, -58, 0), (-4, -17, 0), (-0.48, 0.45, -1.86), (0.12, 1.0, -0.10), (0.34, 0.54, -0.28), neck=(3, 58, 0)),
        S(0.22, "in", (0.03, -0.42, 0.20), (3, -62, 0), (-5, -19, 0), (-0.50, 0.42, -1.92), (0.14, 1.0, -0.34), (0.78, 0.48, 0.30), (0.5, 0.1, -0.85), neck=(3, 60, 0)),
        S(0.36, "out", (0.03, -0.40, 0.18), (3, -58, 0), (-4, -17, 0), (-0.48, 0.30, -1.80), (0.10, 0.72, -0.70), (0.72, 0.30, 0.20), (0.5, -0.1, -0.85), neck=(4, 56, 0)),
        {"t": 0.62, "ease": "inout", "idle": True},
    ]},
    "BowShot2": {"Strike": 0.20, "Keys": [
        IDLE,
        S(0.08, "out", (0.10, -0.40, 0.0), (6, -24, 0), (-4, 6, 0), (-0.20, 0.20, -1.55), (0.80, 0.60, 0.0), (0.05, 0.30, -0.90), neck=(2, 26, 0),
          rf=(0.62, 0.30, -35, 0), lf=(-0.52, -0.30, 10, 0)),
        S(0.15, "out", (0.10, -0.72, 0.06), (10, -48, 0), (-8, -14, 0), (-0.42, 0.02, -1.80), (1.0, 0.36, -0.04), (0.40, 0.14, -0.35), neck=(4, 46, 0),
          rf=(0.68, 0.45, -45, 0), lf=(-0.55, -0.45, 12, 0)),
        S(0.20, "in", (0.10, -0.74, 0.10), (10, -54, 0), (-8, -18, 0), (-0.46, 0.04, -1.84), (1.0, 0.30, -0.18), (0.82, 0.0, 0.20), (0.6, -0.1, -0.8),
          neck=(4, 50, 0), rf=(0.68, 0.45, -45, 0), lf=(-0.55, -0.45, 12, 0)),
        S(0.34, "out", (0.09, -0.68, 0.08), (9, -50, 0), (-7, -15, 0), (-0.40, 0.08, -1.76), (0.88, 0.55, -0.12), (0.74, -0.10, 0.14), (0.6, -0.2, -0.78),
          neck=(4, 48, 0), rf=(0.68, 0.45, -45, 0), lf=(-0.55, -0.45, 12, 0)),
        {"t": 0.60, "ease": "inout", "idle": True},
    ]},
    "BowShot3": {"Strike": 0.50, "Keys": [
        IDLE,
        S(0.18, "out", (0.0, -0.10, 0.0), (-10, -46, 0), (8, -12, 0), (-0.40, 1.55, -1.30), (0.10, 0.70, 0.62), (-0.05, 1.45, -0.90), neck=(-18, 46, 0),
          rf=(0.55, 0.30, -35, 0), lf=(-0.45, -0.30, 12, 0)),
        S(0.38, "inout", (0.04, -0.68, 0.16), (8, -62, 0), (-8, -18, 0), (-0.52, 0.55, -1.86), (0.10, 1.0, -0.08), (0.34, 0.60, -0.24), neck=(4, 64, 0),
          rf=(0.62, 0.55, -48, 0), lf=(-0.50, -0.60, 20, 0)),
        S(0.44, "inout", (0.04, -0.70, 0.19), (9, -64, 0), (-9, -19, 0), (-0.53, 0.58, -1.88), (0.10, 1.0, -0.09), (0.44, 0.62, -0.16), neck=(4, 66, 0),
          rf=(0.62, 0.55, -48, 0), lf=(-0.50, -0.60, 20, 0)),
        S(0.50, "in", (0.06, -0.62, 0.46), (-4, -66, 0), (4, -22, 0), (-0.56, 0.80, -1.62), (0.16, 1.0, 0.30), (0.92, 0.62, 0.45), (0.55, 0.2, -0.8),
          neck=(-2, 64, 0), rf=(0.62, 0.55, -48, 0), lf=(-0.50, -0.60, 20, 0)),
        S(0.68, "out", (0.05, -0.60, 0.40), (2, -60, 0), (-2, -18, 0), (-0.50, 0.36, -1.74), (0.08, 0.60, -0.80), (0.80, 0.30, 0.30), (0.55, 0.0, -0.8),
          neck=(4, 58, 0), rf=(0.62, 0.55, -48, 0), lf=(-0.50, -0.60, 20, 0)),
        {"t": 0.98, "ease": "inout", "idle": True},
    ]},
})


def fit_bow():
    """pull a hand / bow target the arm cannot reach back toward the chest until the IK is clean"""
    import re
    for _ in range(40):
        B["build_moves"]()
        if not B["warnings"]:
            return
        for w in list(B["warnings"]):
            m = re.match(r"(\w+)\[(\d+)\]: (Right|Left)", w)
            if not m:
                continue
            key = B["MOVES_SRC"][m[1]]["Keys"][int(m[2])]
            name = "Rfree" if m[3] == "Right" else "Lhold"
            a, b, c = key[name]
            chest = ((0.4 if m[3] == "Right" else -0.4), 0.45 + key["root"][0][1], -0.4 + key["root"][0][2])
            key[name] = (tuple(x + (y - x) * 0.06 for x, y in zip(a, chest)), b, c)


fit_bow()
BB_SPEC, BB_SEQ, BB_MOVES = B["run"]()
bow_warnings = list(B["warnings"])

# ============================================================================================================== GRIMOIRE
G = {"__name__": "grimbasic"}
full = open(os.path.join(SCR, "grimoire_skills.py"), encoding="utf-8").read()
head = full[:full.index("MOVES_SRC.update({")].replace("GrimoireSkills", "GrimoireBasic").replace("grimoire_skills_moves.lua", "grimoire_basic_moves.lua")
fit = full[full.index("def fit_reach():"):full.index("\nfit_reach()\n")]
exec(head, G)
GK, P, FWD, end = G["K"], G["P"], G["FWD"], G["end"]
IDLEK = {"t": 0.0, "idle": True}
RF2, LF2 = (0.50, 0.20, -16, 0), (-0.50, -0.35, 10, 0)
G["MOVES_SRC"].update({
    "GrimCast1": {"Strike": 0.24, "Keys": [
        IDLEK,
        GK(0.13, "out", ((0.06, -0.26, 0.22), (-8, -30, 0)), (5, -24, 0), (0.55, 0.30, -30, 0), (-0.45, -0.20, 8, 0),
           P((1.05, 0.75, 0.05), (0.4, 0.7, -0.3), (0, 0, -1)), P((-0.65, 0.35, -1.10), FWD), neck=(0, 26, 0)),
        GK(0.24, "in", ((-0.03, -0.36, -0.34), (14, 18, 0)), (-8, 16, 0), (0.45, 0.35, -6, 0), (-0.45, -0.65, 10, 0),
           P((0.30, 0.45, -1.52), FWD, (0, -1, 0)), P((-0.90, 0.15, -0.80), FWD), neck=(0, -10, 0)),
        GK(0.40, "out", ((-0.03, -0.35, -0.30), (13, 16, 0)), (-7, 14, 0), (0.45, 0.35, -6, 0), (-0.45, -0.65, 10, 0),
           P((0.32, 0.38, -1.44), FWD, (0, -1, 0)), P((-0.88, 0.16, -0.80), FWD), neck=(0, -8, 0)),
        end(0.68)]},
    "GrimCast2": {"Strike": 0.24, "Keys": [
        IDLEK,
        GK(0.13, "out", ((-0.04, -0.30, 0.02), (8, 26, 0)), (-4, 22, 0), (0.46, 0.12, -8, 0), (-0.50, -0.10, 18, 0),
           P((-0.55, 0.60, -0.90), (-1.0, 0.2, -0.2), (0, 0, 1)), P((-0.95, 0.40, -0.75), FWD), neck=(4, -20, 0)),
        GK(0.24, "in", ((0.05, -0.30, -0.10), (4, -26, 0)), (-2, -22, 0), (0.55, 0.15, -32, 0), (-0.48, -0.30, 10, 0),
           P((1.25, 0.60, -1.05), (0.7, 0.15, -0.7), (0, -1, 0)), P((-0.60, 0.35, -1.15), FWD), neck=(-2, 18, 0)),
        GK(0.40, "out", ((0.05, -0.28, -0.06), (2, -30, 0)), (-1, -25, 0), (0.55, 0.15, -32, 0), (-0.48, -0.30, 10, 0),
           P((1.50, 0.70, -0.55), (1.0, 0.25, -0.3), (0, -1, 0)), P((-0.58, 0.36, -1.14), FWD), neck=(-4, 20, 0)),
        end(0.68)]},
    "GrimCast3": {"Strike": 0.46, "Keys": [
        IDLEK,
        GK(0.22, "out", ((0.0, -0.08, 0.16), (-14, 0, 0)), (8, 0, 0), RF2, (-0.50, 0.05, 18, 0),
           P((0.90, 1.85, -0.05), (0.1, 1.0, 0.1), (0, 0, -1)), P((-0.85, 1.75, -0.15), (0.0, 1.0, -0.2)), neck=(-16, 0, 0)),
        GK(0.36, "inout", ((0.0, -0.06, 0.22), (-17, 0, 0)), (10, 0, 0), RF2, (-0.50, 0.05, 18, 0),
           P((0.86, 1.95, 0.10), (0.1, 1.0, 0.2), (0, 0, -1)), P((-0.80, 1.85, 0.0), (0.0, 1.0, -0.1)), neck=(-18, 0, 0)),
        GK(0.46, "in", ((0.0, -0.72, -0.30), (20, 4, 0)), (-10, 4, 0), (0.55, 0.20, -14, 0), (-0.55, -0.65, 14, 0),
           P((0.45, 0.10, -1.40), (0.0, -0.4, -0.9), (0, -1, 0)), P((-0.55, 0.15, -1.30), FWD), neck=(6, 0, 0)),
        GK(0.66, "linear", ((0.0, -0.72, -0.28), (20, 4, 0)), (-10, 4, 0), (0.55, 0.20, -14, 0), (-0.55, -0.65, 14, 0),
           P((0.46, 0.09, -1.37), (0.0, -0.4, -0.9), (0, -1, 0)), P((-0.56, 0.15, -1.27), FWD), neck=(6, 0, 0)),
        end(0.98)]},
})
G["COMBO"] = ["GrimCast1", "GrimCast2", "GrimCast3"]
G["INTERVAL"] = 1.1
G["OUT_DIR"] = os.path.join(REPO, "Assets", "Blender", "GrimoireSkills")
exec(fit, G)
G["fit_reach"]()
GB_SPEC, GB_SEQ, GB_MOVES = G["run"]()
print("[BASIC REWORK] bow warnings:", bow_warnings or "none", "| grimoire warnings:", list(G["warnings"]) or "none")
