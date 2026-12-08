"""Greatsword BASIC 3-hit, ONE-HANDED (user 2026-12-08: the two-hand grip puts hands through the back).
The character's arms are short and very thick (0.7 x 0.86), so two hands meeting in front of the chest always sink into the body.
The right hand swings the sword on its own side; the left arm is posed on the BODY (joint space) held out for balance, so it can never cross it.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_basic_onehand.py", encoding="utf-8").read())
Scene "Idle_GsBasic", side panel "Basic". Writes Assets/Blender/GreatswordSkills/greatsword_basic_rework.lua
"""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "gs_basic_preview.py"), encoding="utf-8").read()
src = src.replace('    G["build_gs"] and None\n', '')
a = '''    MOVES = G["build_gs"]()
    G["regrip"](MOVES, BASIC)'''
assert a in src
src = src.replace(a, '''    exec(ONEHAND, G)
    MOVES = G["build_gs"]()
    G["regrip"](MOVES, BASIC)
    G["offhand"](MOVES, BASIC)''')

ONEHAND = r'''
_k0 = axe_pose(0)
_REF = fk({"Root": T(*_k0["root"][0]) @ A(*_k0["root"][1]), "Waist": A(*_k0["waist"])})["UpperTorso"]


def ONE(t, ease, root, waist, rf, lf, grip, head, edge, neck=(2, 16, 0)):
    """a one-hand key; grip / head / edge are authored on the CHEST (they turn with the torso), converted to character space here"""
    F = fk({"Root": T(*root[0]) @ A(*root[1]), "Waist": A(*waist)})["UpperTorso"] @ _REF.inverted()
    g = (F @ Vector((*grip, 1.0))).to_3d()
    h = F.to_3x3() @ Vector(head).normalized()
    e = F.to_3x3() @ Vector(edge).normalized()
    return {"t": t, "ease": ease, "root": root, "waist": waist, "neck": neck, "rf": rf, "lf": lf,
            "Rhold": (tuple(g), tuple(h), tuple(e)), "rpole": (1, -0.6, 0.3), "Lfree": ((-1.4, -0.2, -0.3), (-0.4, -1.0, -0.2), (-1.0, 0.0, 0.0))}


def _end(t):
    return {"t": t, "ease": "inout", "idle": True}


F_R, F_L = (0.65, 0.32, -30, 0), (-0.65, -0.45, 14, 0)
MOVES_SRC["GreatswordChop1"] = {"Strike": 0.36, "Keys": [
    {"t": 0.0, "idle": True},
    ONE(0.14, "out", ((0.08, -0.55, 0.15), (5, -24, 0)), (5, -16, 0), F_R, F_L, (1.20, 0.55, -0.45), (0.35, 0.85, 0.40), (0.0, 0.5, -0.9)),
    ONE(0.26, "out", ((0.10, -0.60, 0.18), (6, -28, 0)), (6, -18, 0), F_R, F_L, (1.20, 0.75, -0.30), (0.40, 0.70, 0.60), (0.0, 0.7, -0.7)),
    ONE(0.31, "in", ((0.00, -0.65, -0.12), (-2, -8, 0)), (-3, -4, 0), F_R, F_L, (0.95, 0.55, -1.05), (0.05, 0.65, -0.75), (0.3, 0.7, 0.65)),
    ONE(0.36, "in", ((-0.06, -0.78, -0.42), (-12, 12, 0)), (-10, 12, 0), F_R, F_L, (0.45, -0.15, -1.30), (-0.50, -0.40, -0.75), (0.5, 0.75, -0.4)),
    ONE(0.52, "out", ((-0.08, -0.80, -0.44), (-13, 20, 0)), (-10, 18, 0), F_R, F_L, (0.20, -0.40, -1.15), (-0.80, -0.45, -0.40), (0.4, 0.8, -0.4)),
    ONE(0.75, "linear", ((-0.08, -0.78, -0.42), (-12, 18, 0)), (-9, 17, 0), F_R, F_L, (0.22, -0.38, -1.14), (-0.80, -0.42, -0.42), (0.4, 0.8, -0.4)),
    _end(1.0)]}
MOVES_SRC["GreatswordSweep2"] = {"Strike": 0.34, "Keys": [
    {"t": 0.0, "idle": True},
    ONE(0.14, "out", ((-0.02, -0.62, 0.10), (4, 18, 0)), (4, 14, 0), F_R, F_L, (0.35, 0.05, -1.15), (-0.95, 0.15, -0.15), (0.0, 0.2, 1.0)),
    ONE(0.26, "out", ((-0.02, -0.66, 0.14), (5, 26, 0)), (5, 18, 0), F_R, F_L, (0.25, 0.10, -1.05), (-1.0, 0.15, 0.10), (0.0, 0.2, 1.0)),
    ONE(0.30, "in", ((0.00, -0.62, -0.12), (-3, 6, 0)), (-3, 4, 0), F_R, F_L, (0.60, 0.02, -1.35), (-0.55, 0.06, -0.85), (-0.85, 0.0, 0.55)),
    ONE(0.34, "in", ((-0.04, -0.62, -0.30), (-8, -14, 0)), (-6, -14, 0), F_R, F_L, (1.00, 0.00, -1.35), (0.20, 0.05, -1.0), (-1.0, 0.0, -0.2)),
    ONE(0.50, "out", ((-0.06, -0.60, -0.28), (-7, -30, 0)), (-6, -24, 0), F_R, F_L, (1.55, 0.00, -0.70), (1.0, 0.08, -0.10), (-0.1, 0.0, -1.0)),
    ONE(0.68, "linear", ((-0.06, -0.58, -0.28), (-6, -28, 0)), (-5, -23, 0), F_R, F_L, (1.53, 0.00, -0.68), (1.0, 0.09, -0.06), (-0.06, 0.0, -1.0)),
    _end(0.95)]}
MOVES_SRC["GreatswordSlam3"] = {"Strike": 0.52, "Keys": [
    {"t": 0.0, "idle": True},
    ONE(0.20, "out", ((0.04, -0.32, 0.20), (-5, -10, 0)), (-5, -8, 0), F_R, F_L, (1.15, 0.95, -0.50), (0.25, 0.95, 0.15), (0.0, 0.15, -1.0), neck=(-8, 12, 0)),
    ONE(0.38, "inout", ((0.05, -0.22, 0.28), (-12, -12, 0)), (-12, -10, 0), F_R, F_L, (1.15, 1.15, -0.25), (0.25, 0.70, 0.68), (0.0, 0.7, -0.7),
        neck=(-12, 14, 0)),
    ONE(0.46, "in", ((0.00, -0.60, -0.12), (-4, -4, 0)), (-6, -2, 0), F_R, F_L, (0.85, 0.80, -1.10), (0.0, 0.55, -0.85), (0.0, 0.85, 0.55)),
    ONE(0.52, "in", ((-0.04, -1.00, -0.70), (-16, 6, 0)), (-14, 4, 0), (0.55, 0.30, -22, 0), (-0.55, -1.30, 8, 0),
        (0.80, -0.05, -1.38), (-0.08, -0.26, -0.96), (0.0, 0.96, -0.26), neck=(8, 2, 0)),
    ONE(0.78, "linear", ((-0.04, -0.98, -0.68), (-15, 6, 0)), (-13, 4, 0), (0.55, 0.30, -22, 0), (-0.55, -1.30, 8, 0),
        (0.80, -0.06, -1.35), (-0.08, -0.27, -0.96), (0.0, 0.96, -0.27), neck=(8, 2, 0)),
    ONE(1.02, "out", ((0.00, -0.55, -0.20), (-4, -10, 0)), (-4, -8, 0), F_R, F_L, (0.95, 0.05, -1.10), (0.1, 0.8, -0.6), (0.0, 0.6, 0.8)),
    _end(1.3)]}

# the left arm: posed on the body, held out to the side and a little forward
OFF = {"LeftShoulder": A(18, 0, -38), "LeftElbow": A(35, 0, 0), "LeftWrist": A(0, 0, 0)}


def offhand(moves, names):
    for name in names:
        for src_, built in zip(MOVES_SRC[name]["Keys"], moves[name]["Keys"]):
            if not src_.get("idle"):
                pose = dict(built["pose"])
                pose.update({j: m.copy() for j, m in OFF.items()})
                built["pose"] = pose
'''
exec(src)
