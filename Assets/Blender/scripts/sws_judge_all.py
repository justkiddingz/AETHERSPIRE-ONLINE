"""SWORD & SHIELD re-theme "HEAVENLY JUDGE" v2 (user 2026-12-08: white silver + deep navy; "ออกแบบท่าใหม่ให้หมดเลย ไม่จำเป็นต้อง
เป็นท่าแบบเดิม"; no sword wings). All 11 skills + the 3-hit basic. Preview only: nothing goes to the game.

IDEA = the REAL sword and shield are the actors (surf on the shield, throw it, the blade grows) plus the judge's tools
(gavel, scales, chains, bell, portcullis). v1 (swords from the sky + giant knight) is kept in sws_judge_v1_swordfall.py.

Beats (ids / damage / MP / cooldown stay; only the beats are new):
  basic  flat sweep .30 | shield rim hook .32 | hop and cross cut .40
  1 Aegis Surf          2 beats  .55 .90          (ride the shield, ram, slash up)
  2 Sentence Blade      1 beat   .85              (the sword grows to a colossus, one chop, the split burns)
  3 Gavel of Law        1 beat   .70              (a giant mallet falls with the swing; stun marks)
  4 Orbit Aegis         3 beats  .45 .70 1.10     (the shield flies a full circle and comes home)
  5 Chains of Verdict   3 beats  .50 .85 1.25     (chains shoot, wrap, wrench)
  6 Scales of Judgment  3 beats  1.00 1.30 1.70   (left pan, right pan, the beam falls)
  7 Iron Mantle / 8 King's Oath / 9 Dawn Bell (3 tolls)   (buffs: nothing shoots out)
 10 Holy Portcullis     (four gates drop round you)        11 Knight's Echo (a stone knight takes your place)

    exec(open(r"<repo>/Assets/Blender/scripts/sws_judge_all.py", encoding="utf-8").read())
Scene "Idle_SwsJudge", side panel "SwsJudge" (N). Env SWJ_ONLY="Surf,Gavel" builds only those effects.
Also writes Assets/Blender/SwsJudge/basic_moves.lua + skill_moves.lua for the later port.
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "SwsJudge")
os.makedirs(OUT, exist_ok=True)

_old = bpy.data.scenes.get("Idle_SwsJudge")
if _old and len(bpy.data.scenes) > 1:
    bpy.data.scenes.remove(_old)
for _coll in (bpy.data.meshes, bpy.data.curves, bpy.data.actions):
    for _d in [d for d in _coll if d.users == 0]:
        _coll.remove(_d)

# ============================================================================================ rig + real sword and shield
src = open(os.path.join(SCR, "sws_skills.py"), encoding="utf-8").read()
src = src.replace("SW_SPEC, SW_SEQ, SW_MOVES = run()", "").replace('"SwsCombo", "SwsSkills"', '"SwsCombo", "SwsJudge"')
G = {"__name__": "swsjudge"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
K, KG, T = G["K"], G["KG"], G["T"]
BACK, STEP, PUSH, SH_UP, SH_EDGE = G["BACK"], G["STEP"], G["PUSH"], G["SH_UP"], G["SH_EDGE"]
IDLE = {"t": 0.0, "idle": True}


def END(t):
    return {"t": t, "ease": "inout", "idle": True}


def hold(key, t, ease="linear"):
    return dict(key, t=t, ease=ease)


# sword (grip, blade direction, travel) and shield (grip, up, edge)
def SH(x, y, z, up=SH_UP, edge=SH_EDGE):
    return ((x, y, z), up, edge)


RF, LF = (0.55, 0.55, -42, 0), (-0.50, -0.45, -2, 0)
WIDE_R, WIDE_L = (0.85, 0.40, -35, 0), (-0.85, -0.65, 12, 0)
LUNGE_R, LUNGE_L = (0.60, 0.50, -32, 0), (-0.55, -1.55, 10, 0)

MOVES = {}


def move(name, strikes, keys):
    MOVES[name] = {"Strike": strikes[0], "Strikes": strikes, "Keys": keys}


# ---------------------------------------------------------------- basic (same strike times as the live combo)
# 1: a long flat sweep from right to left
b1a = KG(0.17, "out", ((0.10, -0.55, 0.20), (6, -55, 0)), (-4, -34, 0), RF, BACK, ((1.10, 0.35, 0.35), (0.85, 0.15, 0.50), (-1, 0, -0.5)), neck=(0, 38, 0))
b1b = KG(0.30, "in", ((-0.06, -0.75, -0.45), (12, 20, 0)), (-8, 14, 0), PUSH, STEP, ((-0.15, 0.10, -1.15), (-0.75, 0.0, -0.65), (-1, 0, 0.2)), neck=(4, -10, 0))
move("SwsSlash1", [0.30], [IDLE, b1a, hold(b1a, 0.22), b1b,
                           KG(0.48, "out", ((-0.08, -0.78, -0.42), (13, 42, 0)), (-8, 26, 0), PUSH, STEP, ((-0.65, 0.05, -0.50), (-0.80, 0.05, 0.60), (-0.4, 0, 1)), neck=(4, -24, 0)),
                           END(0.82)])
# 2: the rim of the shield hooks upward
b2a = K(0.19, "out", ((-0.05, -1.05, 0.10), (18, 44, 0)), (-10, 24, 0), PUSH, STEP,
        ((0.80, -0.20, -0.20), (0.40, -0.30, 0.85), (0, 0, 1)), SH(-0.78, -0.32, -0.12), neck=(4, -30, 0))
b2b = K(0.32, "in", ((0.02, -0.25, -0.60), (-8, -30, 0)), (2, -18, 0), (0.55, 0.30, -35, 0), STEP,
        ((1.05, 0.10, 0.20), (0.30, -0.10, 0.95), (0, 0, 1)), SH(-0.45, 0.85, -1.30, edge=(1, 0, 0.1)), neck=(-8, 16, 0))
move("SwsSlash2", [0.32], [IDLE, b2a, hold(b2a, 0.24), b2b, hold(b2b, 0.50), END(0.84)])
# 3: hop and bring everything down
b3a = KG(0.24, "out", ((0.02, 0.20, 0.10), (-14, -20, 0)), (-8, -14, 0), (0.55, 0.55, -40, 0.7), (-0.50, -0.30, -4, 0.5), ((0.40, 1.55, 0.10), (-0.05, 0.90, 0.45), (0, -0.3, -1)), neck=(-10, 16, 0))
b3b = KG(0.40, "in", ((-0.05, -1.20, -0.80), (34, 6, 0)), (-16, 4, 0), LUNGE_R, LUNGE_L, ((0.20, -0.45, -1.30), (0.0, -0.80, -1.0), (0, -1, 0)), neck=(12, -2, 0))
move("SwsBash", [0.40], [IDLE, b3a, hold(b3a, 0.32, "inout"), b3b, hold(b3b, 0.60), END(0.98)])

# ---------------------------------------------------------------- 1 Aegis Surf: throw the shield down, ride it, slash up
toss = K(0.14, "out", ((0.04, -0.70, 0.15), (12, 20, 0)), (-6, 14, 0), (0.55, 0.45, -35, 0), (-0.55, -0.55, 5, 0),
         ((0.95, 0.0, 0.40), (0.30, 0.10, 1.0), (0, -1, 0)), SH(-0.82, -0.18, -0.70), neck=(10, -8, 0))
ride = K(0.28, "out", ((0.0, -1.05, 0.0), (14, -62, 0)), (-6, -14, 0), (0.15, 0.85, -75, 0), (-0.15, -0.85, -75, 0),
         ((1.20, -0.05, 0.55), (0.55, -0.10, 0.85), (0, -1, 0)), SH(-1.15, 0.30, -0.55), neck=(0, 52, 0))
ride2 = K(0.52, "linear", ((0.0, -1.20, -0.10), (22, -58, 0)), (-10, -12, 0), (0.15, 0.85, -75, 0), (-0.15, -0.85, -75, 0),
          ((1.20, -0.15, 0.60), (0.55, -0.15, 0.85), (0, -1, 0)), SH(-1.05, 0.10, -0.75), neck=(-2, 50, 0))
kick = K(0.70, "out", ((0.05, -1.10, -0.30), (20, -40, 0)), (-8, -22, 0), (0.60, 0.60, -40, 0), (-0.55, -1.10, 8, 0),
         ((0.90, -0.55, 0.25), (0.45, -0.60, 0.65), (0, 1, -0.5)), SH(-0.85, 0.20, -0.90), neck=(2, 26, 0))
upcut = K(0.90, "in", ((0.0, -0.15, -0.70), (-12, 22, 0)), (4, 16, 0), (0.55, -0.10, -35, 0), (-0.50, -1.00, 10, 0),
          ((0.20, 1.55, -0.65), (-0.15, 1.0, -0.15), (-0.4, 1, 0)), SH(-1.15, 0.0, -0.45), neck=(-14, -10, 0))
move("SwsCharge", [0.55, 0.90], [IDLE, toss, ride, ride2, kick, upcut, hold(upcut, 1.08), END(1.45)])

# ---------------------------------------------------------------- 2 Sentence Blade: the sword grows to a colossus, one chop
lift = K(0.34, "out", ((0.05, -0.45, 0.30), (-12, -28, 0)), (-8, -18, 0), (0.65, 0.60, -40, 0), (-0.60, -0.55, 0, 0),
         ((0.50, 1.55, 0.05), (0.05, 0.92, 0.40), (0, -0.3, -1)), SH(-0.80, 0.20, -0.90), neck=(-14, 20, 0))
strain = K(0.68, "inout", ((0.05, -0.65, 0.40), (-18, -34, 0)), (-10, -22, 0), (0.70, 0.70, -42, 0), (-0.60, -0.60, 0, 0),
           ((0.55, 1.45, 0.35), (0.10, 0.65, 0.75), (0, -0.4, -1)), SH(-0.85, 0.15, -0.90), neck=(-16, 26, 0))
chop = K(0.85, "in", ((-0.05, -1.20, -0.75), (34, 4, 0)), (-16, 4, 0), LUNGE_R, LUNGE_L,
         ((0.30, -0.35, -1.30), (0.0, -0.45, -1.0), (0, -1, 0)), SH(-1.05, -0.30, -0.35), neck=(10, -4, 0))
move("SwsSmite", [0.85], [IDLE, lift, strain, chop, hold(chop, 1.25), END(1.65)])

# ---------------------------------------------------------------- 3 Gavel of Law: both arms up, slam the verdict
g0 = K(0.30, "out", ((0.0, -0.45, 0.25), (-14, -10, 0)), (-8, -6, 0), (0.70, 0.50, -35, 0), (-0.65, -0.55, 0, 0),
       ((0.60, 1.50, 0.10), (0.05, 0.85, 0.55), (0, -0.3, -1)), SH(-0.65, 1.30, -0.40), neck=(-18, 8, 0))
g1 = K(0.54, "inout", ((0.0, -0.30, 0.38), (-22, -10, 0)), (-12, -6, 0), (0.70, 0.55, -35, 0), (-0.65, -0.55, 0, 0),
       ((0.60, 1.50, 0.35), (0.05, 0.60, 0.80), (0, -0.4, -1)), SH(-0.70, 1.22, -0.30), neck=(-24, 8, 0))
g2 = K(0.70, "in", ((-0.03, -1.30, -0.50), (36, -6, 0)), (-16, -4, 0), (0.80, 0.45, -35, 0), (-0.75, -0.95, 8, 0),
       ((0.65, -0.50, -0.95), (0.05, -0.55, -1.0), (0, -1, 0)), SH(-0.55, -0.45, -1.30, edge=(1, 0, 0.05)), neck=(8, 4, 0))
move("SwsShieldBash", [0.70], [IDLE, g0, g1, g2, hold(g2, 1.05), END(1.45)])

# ---------------------------------------------------------------- 4 Orbit Aegis: discus throw, point, catch
wind = K(0.22, "out", ((0.0, -0.85, 0.20), (10, 62, 0)), (-6, 36, 0), (0.55, -0.60, 20, 0), (-0.55, 0.50, 40, 0),
         ((0.90, -0.10, -0.80), (0.20, 0.10, -1.0), (0, -1, 0)), SH(-0.35, 0.10, 0.20, edge=(1, 0, -0.1)), neck=(2, -48, 0))
fling = K(0.38, "in", ((-0.05, -0.80, -0.40), (14, -44, 0)), (-8, -28, 0), (0.60, 0.50, -42, 0), (-0.55, -1.05, 6, 0),
          ((1.15, -0.15, 0.35), (0.70, -0.20, 0.65), (0, -1, 0)), SH(-0.90, 0.35, -1.40), neck=(2, 26, 0))
watch = K(0.60, "inout", ((0.0, -0.60, -0.10), (2, 16, 0)), (-3, 10, 0), (0.65, 0.45, -35, 0), (-0.60, -0.55, 0, 0),
          ((0.80, 1.00, -0.40), (0.45, 0.80, -0.35), (0, 0, -1)), SH(-1.25, 0.35, -0.50, up=(-0.35, 1.0, 0.0)), neck=(-4, -12, 0))
reach_ = K(0.95, "inout", ((0.02, -0.75, 0.05), (6, 40, 0)), (-4, 24, 0), (0.60, 0.45, -30, 0), (-0.60, -0.55, 10, 0),
           ((0.95, -0.05, -0.55), (0.40, 0.15, -0.90), (0, -1, 0)), SH(-1.05, 0.35, -0.35), neck=(0, -34, 0))
catch = K(1.10, "in", ((0.0, -1.05, 0.15), (18, -20, 0)), (-8, -12, 0), (0.80, 0.55, -40, 0), (-0.70, -0.65, 6, 0),
          ((1.15, -0.20, 0.30), (0.65, -0.40, 0.65), (0, -1, 0)), SH(-0.55, 0.30, -1.20, edge=(1, 0, 0.05)), neck=(4, 14, 0))
move("SwsCleave", [0.45, 0.70, 1.10], [IDLE, wind, fling, watch, reach_, catch, hold(catch, 1.30), END(1.65)])

# ---------------------------------------------------------------- 5 Chains of Verdict: stab, bind, wrench free
lift_ = K(0.30, "out", ((0.06, -0.40, 0.25), (-18, -24, 0)), (-10, -16, 0), (0.55, 0.55, -42, 0), (-0.50, -0.40, -4, 0),
          ((0.45, 1.52, 0.05), (-0.10, 1.0, 0.25), (0, 0, -1)), SH(-0.80, 0.25, -0.85), neck=(-12, 20, 0))
plant = K(0.46, "in", ((-0.05, -1.30, -0.55), (30, 4, 0)), (-12, 4, 0), (0.65, 0.65, -35, 0), (-0.60, -0.95, 10, 0),
          ((0.30, -0.50, -1.04), (0.0, -1.0, -0.12), (1, 0, 0)), SH(-1.0, -0.20, -0.55), neck=(10, -2, 0))
twist = K(0.85, "inout", ((-0.05, -1.38, -0.52), (30, -10, 0)), (-12, -8, 0), (0.65, 0.65, -35, 0), (-0.60, -0.95, 10, 0),
          ((0.40, -0.40, -0.90), (0.0, -1.0, -0.12), (0, 0, 1)), SH(-1.0, -0.24, -0.55), neck=(4, 22, 0))
heave = K(1.08, "out", ((0.02, -1.40, -0.35), (36, -14, 0)), (-14, -10, 0), (0.70, 0.70, -40, 0), (-0.60, -0.95, 10, 0),
          ((0.66, -0.34, -0.62), (0.0, -1.0, -0.20), (0, 1, 0)), SH(-0.95, -0.25, -0.70), neck=(0, 28, 0))
yank = K(1.25, "in", ((0.02, -0.25, 0.35), (-20, -20, 0)), (-6, -14, 0), (0.60, 0.80, -40, 0), (-0.55, -0.60, 4, 0),
         ((0.75, 1.50, 0.10), (0.20, 1.0, 0.25), (0, 1, 0.3)), SH(-1.15, 0.05, -0.55), neck=(-12, 16, 0))
move("SwsConsecrate", [0.50, 0.85, 1.25], [IDLE, lift_, plant, twist, heave, yank, hold(yank, 1.42), END(1.75)])

# ---------------------------------------------------------------- 6 Scales of Judgment: the judge conducts the scale
raise6 = K(0.50, "out", ((0.0, -0.35, 0.10), (-10, -8, 0)), (-6, -4, 0), (0.65, 0.45, -35, 0), (-0.60, -0.55, 0, 0),
           ((0.50, 1.65, -0.20), (0.0, 1.0, 0.0), (0, 0, -1)), SH(-0.75, 0.30, -1.0), neck=(-20, 6, 0))
tipL = K(1.00, "in", ((-0.30, -0.95, -0.10), (14, 30, 8)), (-8, 18, 6), (0.70, 0.45, -30, 0), (-0.70, -0.55, 15, 0),
         ((0.05, 0.30, -1.05), (-0.85, -0.25, -0.45), (-1, -0.5, 0)), SH(-1.25, -0.20, -0.45), neck=(6, -20, 0))
tipR = K(1.30, "in", ((0.30, -0.95, -0.10), (14, -34, -8)), (-8, -20, -6), (0.85, 0.50, -40, 0), (-0.60, -0.65, 0, 0),
         ((1.22, 0.15, -0.10), (0.90, -0.30, -0.35), (1, -0.5, 0)), SH(-0.80, 0.30, -0.90), neck=(6, 22, 0))
both = K(1.52, "out", ((0.0, -0.40, 0.05), (-16, -6, 0)), (-8, -4, 0), (0.65, 0.45, -35, 0), (-0.60, -0.55, 0, 0),
         ((0.62, 1.48, 0.0), (0.0, 0.95, 0.30), (0, 0, -1)), SH(-0.65, 1.20, -0.60), neck=(-22, 4, 0))
gavel6 = K(1.70, "in", ((-0.03, -1.35, -0.60), (38, 0, 0)), (-16, 0, 0), (0.75, 0.50, -35, 0), (-0.70, -1.00, 10, 0),
           ((0.30, -0.60, -1.10), (0.0, -1.0, -0.35), (0, -1, 0)), SH(-0.85, -0.55, -1.0), neck=(10, 0, 0))
move("SwsBastion", [1.00, 1.30, 1.70], [IDLE, raise6, hold(raise6, 0.78), tipL, tipR, both, gavel6, hold(gavel6, 1.98), END(2.40)])

# ---------------------------------------------------------------- 7 Iron Mantle: open up to receive the armour, lock it in
openA = K(0.26, "out", ((0.0, -0.45, 0.05), (-10, -6, 0)), (4, -4, 0), (0.65, 0.45, -35, 0), (-0.60, -0.50, 0, 0),
          ((1.35, 0.20, -0.20), (0.80, -0.55, 0.0), (0, 0, -1)), SH(-1.35, 0.30, -0.30, up=(-0.4, 1.0, -0.1)), neck=(-14, 0, 0))
lock = K(0.50, "in", ((0.0, -0.95, 0.0), (10, -14, 0)), (-6, -6, 0), (0.90, 0.40, -30, 0), (-0.90, -0.60, 15, 0),
         ((0.50, 0.20, -0.75), (-0.90, 0.35, -0.25), (-1, 0, 0)), SH(-0.40, 0.40, -1.05, up=(0.0, 1.0, -0.05), edge=(1, 0, 0)), neck=(6, 0, 0))
move("SwsBulwark", [0.50], [IDLE, openA, hold(openA, 0.38), lock, hold(lock, 0.85), END(1.15)])

# ---------------------------------------------------------------- 8 King's Oath: down on one knee, sword before the face
kneel_ = K(0.40, "in", ((0.02, -1.35, 0.05), (10, -10, 0)), (-4, -6, 0), (0.60, 0.75, -30, 0), (-0.60, -0.75, 5, 0),
           ((0.60, 0.15, -0.65), (0.0, 1.0, -0.02), (0, 0, -1)), SH(-0.95, -0.20, -0.65), neck=(18, 4, 0))
crowned = K(0.70, "out", ((0.02, -1.30, 0.05), (2, -8, 0)), (0, -4, 0), (0.60, 0.75, -30, 0), (-0.60, -0.75, 5, 0),
            ((0.60, 0.35, -0.65), (0.0, 1.0, -0.02), (0, 0, -1)), SH(-0.95, -0.15, -0.65), neck=(-8, 4, 0))
risen = K(1.15, "inout", ((0.0, -0.25, 0.0), (-6, -6, 0)), (2, -4, 0), (0.55, 0.45, -35, 0), (-0.55, -0.45, 0, 0),
          ((0.60, 1.60, -0.30), (0.0, 1.0, -0.05), (0, 0, -1)), SH(-1.10, 0.0, -0.55), neck=(-16, 6, 0))
move("SwsZeal", [0.70], [IDLE, kneel_, crowned, hold(crowned, 0.85), risen, hold(risen, 1.30), END(1.65)])

# ---------------------------------------------------------------- 9 Dawn Bell: ring the bell - sword on shield, three times
r0 = K(0.40, "out", ((0.04, -0.40, 0.10), (-6, -28, 0)), (-6, -18, 0), RF, LF,
       ((1.05, 0.85, -0.10), (0.50, 0.85, 0.15), (-1, -0.3, -0.3)), SH(-0.40, 0.40, -1.05), neck=(-6, 20, 0))
r1 = K(0.60, "in", ((0.0, -0.65, -0.10), (10, 4, 0)), (-6, 4, 0), (0.60, 0.40, -35, 0), (-0.55, -0.75, 6, 0),
       ((0.40, 0.40, -0.85), (-1.0, 0.10, -0.25), (-1, 0, -0.2)), SH(-0.35, 0.40, -1.10), neck=(6, 0, 0))
pray = K(1.75, "inout", ((0.0, -0.20, 0.0), (-10, 0, 0)), (6, -2, 0), (0.50, 0.50, -35, 0), (-0.50, -0.45, 0, 0),
         ((1.30, 0.55, -0.30), (0.75, 0.65, 0.0), (0, 0, -1)), SH(-1.30, 0.55, -0.40, up=(-0.45, 1.0, -0.10)), neck=(-22, 0, 0))
move("SwsWind", [0.60, 0.95, 1.30], [IDLE, r0, r1, hold(r0, 0.80, "out"), hold(r1, 0.95, "in"), hold(r0, 1.15, "out"), hold(r1, 1.30, "in"), pray, hold(pray, 2.05), END(2.45)])

# ---------------------------------------------------------------- 10 Holy Portcullis: drive the shield into the ground, stand fast
brace0 = K(0.18, "out", ((0.02, -0.35, 0.15), (-8, -8, 0)), (-3, -6, 0), (0.70, 0.45, -30, 0), (-0.70, -0.50, 4, 0.30),
           ((0.60, 0.05, -0.85), (0.10, 0.30, -1.0), (0, -1, 0)), SH(-0.60, 1.20, -0.80), neck=(-6, 6, 0))
brace = K(0.35, "in", ((0.0, -1.20, 0.0), (14, 0, 0)), (-6, 0, 0), (0.95, 0.35, -20, 0), (-0.95, -0.90, 10, 0),
          ((0.70, -0.40, -0.65), (0.0, -1.0, -0.15), (0, 0, -1)), SH(-0.48, 0.08, -1.04, up=(0.0, 1.0, -0.05), edge=(1, 0, 0)), neck=(6, 0, 0))
move("SwsFortress", [0.35], [IDLE, brace0, brace, hold(brace, 2.60), END(2.90)])

# ---------------------------------------------------------------- 11 Knight's Echo: leave a stone knight, flip away
hop0 = K(0.12, "out", ((0.06, -1.0, 0.0), (14, -10, 0)), (-6, -6, 0), (0.60, 0.50, -40, 0), (-0.55, -0.45, -4, 0),
         ((0.95, -0.10, -0.40), (0.30, 0.20, -1.0), (0, -1, 0)), SH(-0.80, 0.40, -1.10), neck=(6, 8, 0))
tuck = K(0.32, "out", ((0.0, -0.40, 0.20), (10, -8, 0)), (-14, -4, 0), (0.50, 0.30, -30, 1.1), (-0.50, -0.30, 0, 1.1),
         ((0.95, -0.15, -0.65), (0.30, -0.30, -0.90), (0, -1, 0)), SH(-0.75, 0.0, -0.95), neck=(14, 6, 0))
land_ = K(0.58, "in", ((0.04, -1.10, 0.20), (16, -14, 0)), (-6, -8, 0), (0.65, 0.60, -38, 0), (-0.60, -0.55, -4, 0),
          ((0.95, -0.30, 0.20), (0.50, -0.40, 0.75), (0, -1, 0)), SH(-0.80, 0.30, -1.05), neck=(0, 14, 0))
move("SwsBackstep", [0.20], [IDLE, hop0, tuck, land_, hold(land_, 0.68), END(0.95)])

G["MOVES_SRC"].clear()
G["MOVES_SRC"].update({n: {"Strike": m["Strike"], "Keys": m["Keys"]} for n, m in MOVES.items()})
with contextlib.redirect_stdout(io.StringIO()):
    BUILT = G["build_moves"]()
WARN = list(G["warnings"])
BASIC = ["SwsSlash1", "SwsSlash2", "SwsBash"]
SKILL_MOVES = ["SwsCharge", "SwsSmite", "SwsShieldBash", "SwsCleave", "SwsConsecrate", "SwsBastion", "SwsBulwark", "SwsZeal", "SwsWind",
               "SwsFortress", "SwsBackstep"]
for fname, names in (("basic_moves.lua", BASIC), ("skill_moves.lua", SKILL_MOVES)):
    G["COMBO"] = names
    with open(os.path.join(OUT, fname), "w", encoding="utf-8") as fh:
        fh.write(G["export_moves"](BUILT))

# ============================================================================================ timeline
FPS = G["FPS"]
SKILLS = [  # id, move, label, block seconds
    ("Surf", "SwsCharge", "1 Aegis Surf", 2.4), ("Sentence", "SwsSmite", "2 Sentence Blade", 2.8), ("Gavel", "SwsShieldBash", "3 Gavel of Law", 2.8),
    ("Orbit", "SwsCleave", "4 Orbit Aegis", 2.6), ("Chains", "SwsConsecrate", "5 Chains of Verdict", 2.7), ("Scales", "SwsBastion", "6 Scales of Judgment", 3.3),
    ("Mantle", "SwsBulwark", "7 Iron Mantle", 3.0), ("Oath", "SwsZeal", "8 King's Oath", 3.0), ("Bell", "SwsWind", "9 Dawn Bell", 3.3),
    ("Gate", "SwsFortress", "10 Holy Portcullis", 3.2), ("Echo", "SwsBackstep", "11 Knight's Echo", 2.2), ("Basic", None, "Basic attack x3", 3.4)]
START, t0 = {}, 0.0
for sid, _, _, dur in SKILLS:
    START[sid] = (t0, dur)
    t0 += dur
TOTAL = t0
BASIC_AT = [0.0, 0.95, 1.95]
keys = []
for sid, move_, _, _ in SKILLS:
    for m, off in (list(zip(BASIC, BASIC_AT)) if sid == "Basic" else [(move_, 0.0)]):
        for k in BUILT[m]["Keys"]:
            kk = dict(k)
            kk["t"] = round(START[sid][0] + off + k["t"], 4)
            if k["t"] == 0.0 and keys:
                kk["ease"] = "linear"
            keys.append(kk)
SEQ = {"Strike": 0, "Keys": keys}


def sm0(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def body_at(t):  # the movement that lives in game code (dash, ride, flip)
    for sid, (a, dur) in START.items():
        if a <= t < a + dur:
            u = t - a
            if sid == "Surf":
                lift = 0.75 * sm0((u - 0.14) / 0.12) * (1 - sm0((u - 0.58) / 0.12)) + 1.1 * math.sin(math.pi * max(0.0, min(1.0, (u - 0.12) / 0.16)))
                return T(0, lift, -5.8 * sm0((u - 0.22) / 0.36) - 0.4 * sm0((u - 0.74) / 0.16))
            if sid == "Echo":
                k = max(0.0, min(1.0, (u - 0.12) / 0.46))
                flip = Matrix.Rotation(math.tau * sm0(k), 4, "X")
                lift = 2.6 * math.sin(math.pi * k)
                return T(0, lift, 6.0 * sm0(k)) @ flip
    return Matrix.Identity(4)


_orig_world = G["idle_world_at"]


def world(spec_, seq_, t):
    B = body_at(t)
    return {k: B @ m for k, m in _orig_world(spec_, seq_, t).items()}


G["idle_world_at"] = world
spec = G["IdleSpec"]("SwsJudge", "Sword + shield heavenly judge", TOTAL, 1, G["sws_pose"],
                     holdR=dict(G["_idle_spec"].holdR), holdL=dict(G["_idle_spec"].holdL),
                     meshesR=("Sword",), meshesL=("Shield",), camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
spec.ref_torso = None
with contextlib.redirect_stdout(io.StringIO()):
    G["build_idle_preview"](spec, SEQ)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, GY = G["PB"], G["to_bl"], G["GROUND_Y"]
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)

# ============================================================================================ effect kit
helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
exec(helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")])
VIS = {}


def put(o, M, sx=1.0, sy=None, sz=None, rel=None):
    """a part that stays hidden writes nothing (keeps the build fast)"""
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    hide = min(sx, sy, sz) < 0.02
    f = C.frame
    was = VIS.get(o.name)
    if was is None and C.start > 0:
        o.hide_viewport = o.hide_render = True
        o.keyframe_insert("hide_viewport", frame=0)
        o.keyframe_insert("hide_render", frame=0)
        was = False
    if was is None or was == hide:
        o.hide_viewport = o.hide_render = hide
        o.keyframe_insert("hide_viewport", frame=f)
        o.keyframe_insert("hide_render", frame=f)
    VIS[o.name] = not hide
    if hide:
        return
    o.matrix_world = to_bl(M @ Matrix.Diagonal((sx, sy, sz, 1.0))) @ (rel or Matrix.Identity(4))
    for path in ("location", "rotation_quaternion", "scale"):
        o.keyframe_insert(path, frame=f)


NAVY = mat("SWJ_Navy", (0.004, 0.010, 0.055), 1.0)
ROYAL = mat("SWJ_Royal", (0.012, 0.075, 0.50), 1.2)
AZURE = mat("SWJ_Azure", (0.10, 0.38, 1.0), 1.8)
SILVER = mat("SWJ_Silver", (0.50, 0.60, 0.80), 1.4)
WHITE = mat("SWJ_White", (0.86, 0.93, 1.0), 2.8)
DEEP, GREEN, MINT = NAVY, ROYAL, AZURE
rng = random.Random(23)
UP = V((0, 1, 0))
FW = V((0, 0, -1))
FEET = V((0.0, GY + 0.12, 0.0))
NEAR, FAR = 6.0, 16.0
TAU = math.tau


def bell(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def rx(a):
    return Matrix.Rotation(a, 4, "X")


def rz(a):
    return Matrix.Rotation(a, 4, "Z")


def frame(p, d, face=None):  # +Y along d, +Z as close to `face` (default: toward +Z, the viewer behind) as possible
    y = d.normalized()
    f = face or V((0, 0, 1))
    z = f - y * f.dot(y)
    if z.length < 1e-3:
        z = UP - y * UP.dot(y)
    z.normalize()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = p
    return M


def multi(parts):
    """one object from several convex hulls, each with its own colour: [(material, [points]), ...]"""
    mats = []
    big = bmesh.new()
    for m, pts in parts:
        if m not in mats:
            mats.append(m)
        part = bmesh.new()
        for p in pts:
            part.verts.new(p)
        bmesh.ops.convex_hull(part, input=part.verts)
        verts = {v: big.verts.new(PB @ v.co) for v in part.verts if v.link_faces}
        for f in part.faces:
            try:
                nf = big.faces.new([verts[v] for v in f.verts])
                nf.material_index = mats.index(m)
            except ValueError:
                pass
        part.free()
    bmesh.ops.recalc_face_normals(big, faces=big.faces)
    _n[0] += 1
    me = bpy.data.meshes.new("SWJ_%d" % _n[0])
    big.to_mesh(me)
    big.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    coll.objects.link(o)
    o.rotation_mode = "QUATERNION"
    o["born"] = False
    return o


def slab(poly, z0, z1):  # convex XY polygon -> hull points of a slab
    return [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]


def seg(a, b, w, z0, z1):  # a flat bar from a to b in XY
    ax, ay = a
    bx, by = b
    d = math.hypot(bx - ax, by - ay) or 1.0
    nx, ny = -(by - ay) / d * w / 2, (bx - ax) / d * w / 2
    return slab([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)], z0, z1)


# ------------------------------------------------------------------------------------------ shapes (flat side = XY, facing +-Z)
def sword_mesh():  # guard at y 0, tip at y 1, grip below
    parts = [(NAVY, slab([(-0.085, 0.02), (0.085, 0.02), (0.06, 0.78), (0.0, 1.0), (-0.06, 0.78)], -0.012, 0.012))]
    for s in (-1, 1):  # silver edges
        parts.append((SILVER, slab([(s * 0.085, 0.02), (s * 0.112, 0.02), (s * 0.078, 0.79), (s * 0.058, 0.78)], -0.008, 0.008)))
        parts.append((SILVER, slab([(s * 0.078, 0.79), (s * 0.058, 0.78), (0.0, 0.995), (0.0, 1.04)], -0.008, 0.008)))
        parts.append((SILVER, [(s * 0.02, -0.01, 0.025), (s * 0.02, 0.045, 0.02), (s * 0.27, 0.035, 0.0), (s * 0.25, -0.015, 0.0), (s * 0.02, -0.01, -0.025), (s * 0.02, 0.045, -0.02)]))
        parts.append((WHITE, [(s * 0.2, 0.0, 0.015), (s * 0.27, 0.035, 0.0), (s * 0.34, 0.11, 0.0), (s * 0.2, 0.0, -0.015)]))  # up-swept guard tips
    parts += [(WHITE, slab([(-0.014, 0.07), (0.014, 0.07), (0.006, 0.76), (-0.006, 0.76)], -0.019, 0.019)),
              (AZURE, [(0.05, 0.01, 0.0), (-0.05, 0.01, 0.0), (0.0, 0.075, 0.0), (0.0, -0.055, 0.0), (0.0, 0.01, 0.04), (0.0, 0.01, -0.04)]),
              (NAVY, [(x, y, z) for x in (-0.024, 0.024) for y in (-0.2, -0.02) for z in (-0.02, 0.02)]),
              (SILVER, [(0.045, -0.23, 0.0), (-0.045, -0.23, 0.0), (0.0, -0.19, 0.0), (0.0, -0.28, 0.0), (0.0, -0.23, 0.03), (0.0, -0.23, -0.03)])]
    return multi(parts)


HEATER = [(0.0, -1.0), (0.62, -0.52), (0.82, 0.15), (0.82, 0.80), (0.0, 0.62), (-0.82, 0.80), (-0.82, 0.15), (-0.62, -0.52)]


def seal_mesh(fill=True):  # a heraldic shield seal, about 2 tall
    parts = []
    n = len(HEATER)
    for i in range(n):
        a, b = HEATER[i], HEATER[(i + 1) % n]
        parts.append((SILVER, seg(a, b, 0.085, -0.03, 0.03)))
        parts.append((AZURE, seg((a[0] * 0.80, a[1] * 0.80), (b[0] * 0.80, b[1] * 0.80), 0.035, -0.02, 0.02)))
    parts += [(WHITE, seg((0.0, -0.58), (0.0, 0.50), 0.09, -0.04, 0.04)), (WHITE, seg((-0.44, 0.16), (0.44, 0.16), 0.09, -0.04, 0.04))]
    if fill:
        for i in range(n):
            a, b = HEATER[i], HEATER[(i + 1) % n]
            parts.append((NAVY, slab([(0, 0), (a[0] * 0.97, a[1] * 0.97), (b[0] * 0.97, b[1] * 0.97)], -0.012, 0.0)))
    return multi(parts)


def crescent_mesh(span=2.2, width=0.34):  # radius 1 in XY, bulging toward +Y
    parts = []
    n = 14
    for i in range(n):
        for m, r0, r1, z in ((WHITE, 0.0, 0.09, 0.03), (AZURE, 0.09, 0.45, 0.02), (ROYAL, 0.45, 1.0, 0.012)):
            quad = []
            for j in (i, i + 1):
                u = j / n
                a = math.pi / 2 - span / 2 + span * u
                w = width * math.sin(math.pi * min(0.97, max(0.03, u)))
                for r in (1 - w * r0, 1 - w * r1):
                    quad.append((math.cos(a) * r, math.sin(a) * r))
            parts.append((m, [(x, y, s * z) for x, y in quad for s in (-1, 1)]))
    return multi(parts)


def sigil_mesh():  # ground seal, radius 1 in XZ (normal Y)
    parts = []

    def bar(a, b, w, m, h=0.006):
        p = seg(a, b, w, -h, h)
        parts.append((m, [(x, z, y) for x, y, z in p]))

    n = 36
    for i in range(n):
        a, b = i / n * TAU, (i + 1) / n * TAU
        bar((math.cos(a), math.sin(a)), (math.cos(b), math.sin(b)), 0.035, SILVER)
        if i % 4 != 3:
            bar((math.cos(a) * 0.82, math.sin(a) * 0.82), (math.cos(b) * 0.82, math.sin(b) * 0.82), 0.015, AZURE)
    for i in range(8):  # eight sword rays
        a = i / 8 * TAU
        c, s = math.cos(a), math.sin(a)
        long = i % 2 == 0
        r0, r1 = 0.22, 0.80 if long else 0.62
        bar((c * r0, s * r0), (c * r1, s * r1), 0.03, WHITE if long else SILVER)
        bar((c * 0.36 - s * 0.07, s * 0.36 + c * 0.07), (c * 0.36 + s * 0.07, s * 0.36 - c * 0.07), 0.024, SILVER)
    pts = [(0, 0.2), (0.17, 0), (0, -0.2), (-0.17, 0)]
    for i in range(4):
        bar(pts[i], pts[(i + 1) % 4], 0.03, WHITE)
    return multi(parts)


def helm_mesh():  # the Arbiter's helm, centre 0, faces -Z
    parts = [(NAVY, [(x * s, y, z) for x, y, z in ((0.55, -0.55, -0.35), (0.62, 0.35, -0.4), (0.4, 0.8, -0.15), (0.45, -0.65, 0.3), (0.55, 0.5, 0.45), (0.25, 0.85, 0.2)) for s in (-1, 1)]),
             (SILVER, [(0.09, -0.75, -0.5), (-0.09, -0.75, -0.5), (0.0, -0.95, -0.35), (0.07, 0.7, -0.5), (-0.07, 0.7, -0.5), (0.0, 0.95, -0.2)]),
             (WHITE, seg((-0.5, 0.12), (-0.08, 0.0), 0.09, -0.56, -0.44)), (WHITE, seg((0.5, 0.12), (0.08, 0.0), 0.09, -0.56, -0.44))]
    for s in (-1, 1):
        parts.append((SILVER, [(s * 0.55, 0.25, -0.3), (s * 0.6, 0.45, 0.1), (s * 1.15, 1.15, 0.25), (s * 0.5, 0.65, -0.1)]))
        parts.append((SILVER, [(s * 0.5, -0.55, -0.4), (s * 0.62, -0.2, -0.4), (s * 0.75, -0.9, -0.1), (s * 0.45, -0.6, -0.1)]))
    return multi(parts)


def chest_mesh():  # shoulders at y 0, tapering down into nothing
    parts = [(NAVY, [(x * s, y, z) for x, y, z in ((1.7, 0.1, -0.35), (1.5, 0.25, 0.55), (0.85, -1.7, -0.45), (0.7, -1.6, 0.35), (0.5, 0.35, -0.2)) for s in (-1, 1)]),
             (SILVER, seg((-1.7, 0.1), (0.0, -0.95), 0.14, -0.55, -0.4)), (SILVER, seg((1.7, 0.1), (0.0, -0.95), 0.14, -0.55, -0.4)),
             (SILVER, seg((0.0, -0.95), (0.0, -2.1), 0.14, -0.52, -0.4)),
             (AZURE, [(0.34, -0.4, -0.55), (-0.34, -0.4, -0.55), (0.0, 0.05, -0.55), (0.0, -0.85, -0.55), (0.0, -0.4, -0.75)]),
             (WHITE, [(0.13, -0.4, -0.72), (-0.13, -0.4, -0.72), (0.0, -0.2, -0.72), (0.0, -0.6, -0.72), (0.0, -0.4, -0.84)])]
    for i, (y, w) in enumerate(((-1.85, 0.75), (-2.3, 0.55), (-2.75, 0.36))):  # tabard plates
        parts.append((ROYAL, slab([(-w, y), (w, y), (w * 0.55, y - 0.38), (-w * 0.55, y - 0.38)], -0.28 + 0.05 * i, 0.1)))
        parts.append((SILVER, seg((-w, y), (w, y), 0.07, -0.34 + 0.05 * i, -0.26 + 0.05 * i)))
    return multi(parts)


def pauldron_mesh(s):
    return multi([(NAVY, [(0.0, 0.35, -0.55), (s * 0.95, 0.15, -0.45), (s * 1.05, -0.35, 0.1), (s * 0.1, -0.45, -0.5), (0.0, 0.55, 0.25), (s * 0.8, 0.45, 0.4), (s * 0.3, -0.35, 0.5)]),
                  (SILVER, seg((0.0, 0.5), (s * 1.0, 0.2), 0.16, -0.6, -0.3)),
                  (SILVER, [(s * 0.7, 0.35, -0.2), (s * 0.95, 0.15, 0.2), (s * 1.75, 0.95, 0.0), (s * 0.55, 0.45, 0.1)]),
                  (WHITE, seg((s * 0.1, -0.42), (s * 1.0, -0.32), 0.07, -0.57, -0.45))])


def arm_mesh():  # shoulder at 0, hand at y -2.6
    return multi([(NAVY, [(x, y, z) for x in (-0.3, 0.3) for y, z in ((0.0, -0.3), (0.0, 0.3), (-1.15, -0.26), (-1.15, 0.26))]),
                  (SILVER, [(0.42, -1.2, 0.0), (-0.42, -1.2, 0.0), (0.0, -0.95, -0.4), (0.0, -1.45, -0.4), (0.0, -1.2, 0.42)]),
                  (ROYAL, [(x, y, z) for x, y, z in ((0.34, -1.35, -0.34), (-0.34, -1.35, -0.34), (0.34, -1.35, 0.34), (-0.34, -1.35, 0.34), (0.24, -2.3, -0.24), (-0.24, -2.3, -0.24), (0.24, -2.3, 0.24), (-0.24, -2.3, 0.24))]),
                  (SILVER, [(x, y, z) for x in (-0.3, 0.3) for y in (-2.32, -2.75) for z in (-0.3, 0.3)])])


class Cut:
    """a silver-and-blue crescent that sweeps and thins"""

    def __init__(self, span=2.2, width=0.34):
        self.o = crescent_mesh(span, width)

    def play(self, t, t0, M, radius, turn=0.9, life=0.28):
        on = t0 - 0.05 <= t < t0 + life
        k = ramp(t, t0 - 0.05, t0 + 0.07)
        s = radius * (0.8 + 0.2 * k) * (1 - 0.3 * ramp(t, t0 + life * 0.55, t0 + life)) if on else 0.0
        put(self.o, M @ rz(turn * (0.5 - k)), s, s * (1 - 0.6 * ramp(t, t0 + life * 0.6, t0 + life)), s)


class Shards:
    def __init__(self, n, size=1.0):
        self.list = [(diamond(0.09 * size, 0.5 * size, 0.05 * size, WHITE if i % 3 == 0 else (SILVER if i % 3 == 1 else AZURE)),
                      rng.random() * TAU, rng.uniform(3, 9), rng.uniform(1, 7)) for i in range(n)]

    def play(self, t, t0, p, k=1.0, life=0.55):
        for o, a, r, h in self.list:
            u = (t - t0) / life
            s = 1 - ramp(u, 0.55, 1.0) if 0 <= u <= 1 else 0.0
            d = V((math.cos(a), 0, math.sin(a)))
            pos = p + d * r * 0.6 * k * sm(u) + UP * (h * 0.75 * u - 4.5 * u * u) * k
            put(o, along(pos, d + UP * 0.7), s)


class Wave:
    def __init__(self, m=None, width=0.07):
        self.o = ring(width, m or SILVER)

    def play(self, t, t0, p, r0, r1, life=0.4):
        r = r0 + (r1 - r0) * ramp(t, t0, t0 + life * 0.7) if t0 <= t < t0 + life else 0.0
        r *= 1 - ramp(t, t0 + life * 0.7, t0 + life)
        put(self.o, at(p), r, 1.0 if r > 0.02 else 0.0, r)


def dummy(x, z):
    o = multi([(mat("SWJ_Straw", (0.34, 0.24, 0.08), 1.0), [(sx, sy, sz) for sx in (-0.8, 0.8) for sy in (-2.5, 2.2) for sz in (-0.5, 0.5)]),
               (mat("SWJ_Straw", (0.34, 0.24, 0.08), 1.0), [(sx, sy, sz) for sx in (-1.7, 1.7) for sy in (0.5, 1.0) for sz in (-0.25, 0.25)])])
    return o, V((x, GY + 2.5, z))


def dummies(*spots):
    ds = [dummy(x, z) for x, z in spots]

    def play(t):
        for o, p in ds:
            put(o, at(p), 1.0)

    return play


def mount(sid, t, which="MountR"):
    return world(spec, SEQ, START[sid][0] + t)[which]


def blade_tip(sid, t):
    M = mount(sid, t)
    return (M @ T(0, 2.7, 0)).translation


class Trail:
    """a ribbon behind the sword tip"""

    def __init__(self, n=8):
        self.q = [rod(1.0, m, 4) for m in [WHITE] * 2 + [AZURE] * 3 + [ROYAL] * (n - 5)]

    def play(self, sid, t, a, b):
        for i, o in enumerate(self.q):
            t1, t0 = t - i * 0.016, t - (i + 1) * 0.016
            if t0 < a or t1 > b:
                put(o, at(FEET), 0)
                continue
            p1, p0 = blade_tip(sid, t1), blade_tip(sid, t0)
            d = p1 - p0
            if d.length < 0.05:
                put(o, at(FEET), 0)
                continue
            w = 0.16 * (1 - i / len(self.q)) + 0.02
            put(o, along(p0, d), w, d.length, w * 0.35)


EMBLEMS = []


def emblem(symbol):
    pivot = bpy.data.objects.new("SWJ_Emblem_%d" % len(EMBLEMS), None)
    coll.objects.link(pivot)
    pivot.location = to_bl(T(0, GY + 10.6, 0)).translation
    con = pivot.constraints.new("COPY_ROTATION")
    EMBLEMS.append((pivot, con))

    def flat(polys, m, depth, spin=0.0):
        bm = bmesh.new()
        for poly in polys:
            a = [bm.verts.new((x, y, 0.0)) for x, y in poly]
            b = [bm.verts.new((x, y, 0.04)) for x, y in poly]
            bm.faces.new(a[::-1])
            bm.faces.new(b)
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                bm.faces.new([a[i], a[j], b[j], b[i]])
        _n[0] += 1
        me = bpy.data.meshes.new("SWJ_E%d" % _n[0])
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        o = bpy.data.objects.new(me.name, me)
        coll.objects.link(o)
        o.parent = pivot
        o.location = (0, 0, depth)
        return o, spin

    def arc(r0, r1, a0, a1, n=24):
        return [[(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0), (math.cos(b) * r1, math.sin(b) * r1),
                 (math.cos(a) * r1, math.sin(a) * r1)] for a, b in ((a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n) for i in range(n))]

    disc = [[(0, 0), (math.cos(i / 8 * TAU + TAU / 16) * 1.85, math.sin(i / 8 * TAU + TAU / 16) * 1.85),
             (math.cos((i + 1) / 8 * TAU + TAU / 16) * 1.85, math.sin((i + 1) / 8 * TAU + TAU / 16) * 1.85)] for i in range(8)]
    rays = [[(math.cos(a - 0.07) * 1.95, math.sin(a - 0.07) * 1.95), (math.cos(a) * 2.5, math.sin(a) * 2.5), (math.cos(a + 0.07) * 1.95, math.sin(a + 0.07) * 1.95)]
            for a in (i / 8 * TAU for i in range(8))]
    parts = [flat(disc, NAVY, -0.12), flat(arc(1.82, 1.98, 0, TAU, 56) + rays, SILVER, 0.0, 0.5),
             flat(arc(1.5, 1.62, 0.4, 2.6), WHITE, 0.03, -1.8), flat(arc(1.5, 1.62, 3.5, 5.7), AZURE, 0.04, -1.8)]
    heater = [(x * 1.15, y * 1.15) for x, y in HEATER]
    blade_ = [(-0.17, -0.55), (0.17, -0.55), (0.13, 0.95), (0.0, 1.35), (-0.13, 0.95)]
    guard_ = [(-0.62, -0.72), (0.62, -0.72), (0.5, -0.52), (-0.5, -0.52)]
    grip_ = [(-0.1, -1.25), (0.1, -1.25), (0.1, -0.72), (-0.1, -0.72)]

    def turned(poly, a, dx=0.0):
        c, s = math.cos(a), math.sin(a)
        return [(x * c - y * s + dx, x * s + y * c) for x, y in poly]

    if symbol == "shield":
        parts += [flat([heater], SILVER, 0.08), flat([[(x * 0.78, y * 0.78) for x, y in heater]], ROYAL, 0.12),
                  flat([[(-0.13, -0.6), (0.13, -0.6), (0.13, 0.58), (-0.13, 0.58)], [(-0.5, 0.08), (0.5, 0.08), (0.5, 0.34), (-0.5, 0.34)]], WHITE, 0.17)]
    elif symbol == "crown":
        parts.append(flat([[(-1.05, -0.7), (1.05, -0.7), (1.05, -0.35), (-1.05, -0.35)], [(-1.05, -0.3), (-0.62, -0.3), (-1.2, 0.8)],
                           [(-0.62, -0.3), (0.0, -0.3), (-0.45, 0.45)], [(-0.4, -0.3), (0.4, -0.3), (0.0, 1.15)],
                           [(0.0, -0.3), (0.62, -0.3), (0.45, 0.45)], [(0.62, -0.3), (1.05, -0.3), (1.2, 0.8)]], SILVER, 0.08))
        parts.append(flat([[(-1.05, -0.98), (1.05, -0.98), (1.05, -0.82), (-1.05, -0.82)]], WHITE, 0.13))
        parts.append(flat([[(x - 0.14, -0.52), (x, -0.38), (x + 0.14, -0.52), (x, -0.66)] for x in (-0.6, 0.0, 0.6)], ROYAL, 0.13))
    else:  # bell
        parts.append(flat([[(-0.22, 0.95), (0.22, 0.95), (0.55, 0.62), (-0.55, 0.62)], [(-0.55, 0.62), (0.55, 0.62), (0.7, -0.38), (-0.7, -0.38)],
                           [(-0.7, -0.38), (0.7, -0.38), (1.08, -0.78), (-1.08, -0.78)]], SILVER, 0.08))
        parts.append(flat([[(-1.08, -0.84), (1.08, -0.84), (1.08, -0.98), (-1.08, -0.98)], [(-0.14, 0.97), (0.14, 0.97), (0.1, 1.2), (-0.1, 1.2)]], WHITE, 0.13))
        parts.append(flat([[(-0.24, -1.02), (0.24, -1.02), (0.0, -1.34)]], AZURE, 0.13))
        parts.append(flat([[(-0.09, -0.4), (0.09, -0.4), (0.09, 0.5), (-0.09, 0.5)], [(-0.34, 0.12), (0.34, 0.12), (0.34, 0.3), (-0.34, 0.3)]], ROYAL, 0.13))
    born = [False]

    def play(t, t0, t1):
        f = C.frame
        if not born[0]:
            born[0] = True
            if C.start > 0:
                for o, _ in parts:
                    o.hide_viewport = o.hide_render = True
                    o.keyframe_insert("hide_viewport", frame=0)
                    o.keyframe_insert("hide_render", frame=0)
        v = window(t, t0, t1, 0.12, 0.25) * (1 + 0.45 * bell(t, t0 + 0.12, 0.08))
        for o, spin in parts:
            o.hide_viewport = o.hide_render = v < 0.02
            o.keyframe_insert("hide_viewport", frame=f)
            o.keyframe_insert("hide_render", frame=f)
            o.scale = (v * 0.82, v * 0.82, 1)
            o.rotation_euler = (0, 0, spin * t)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    return play


def feet_seal(size=3.6):
    o = sigil_mesh()

    def play(t, t0, t1, p=None):
        r = size * (0.5 + 0.5 * ramp(t, t0, t0 + 0.25)) * window(t, t0, t1, 0.08, 0.3)
        put(o, at(p if p is not None else FEET) @ yaw(t * 0.7), r, r, r)

    return play


def forward_body(sid, t):
    return body_at(START[sid][0] + t) @ V((0, 0, 0))


# ============================================================================================ v2 shapes
def octa(r, y, n=8, sx=1.0):
    return [(math.cos((i + 0.5) / n * TAU) * r * sx, y, math.sin((i + 0.5) / n * TAU) * r) for i in range(n)]


def link_mesh():  # one chain link, 1 long (along Y), in the XY plane
    pts = [(0.0, 0.0), (0.3, 0.2), (0.3, 0.8), (0.0, 1.0), (-0.3, 0.8), (-0.3, 0.2)]
    return multi([(SILVER if i % 3 else WHITE, seg(pts[i], pts[(i + 1) % 6], 0.15, -0.07, 0.07)) for i in range(6)])


def disc_mesh():  # a scale pan, radius 1, flat in XZ
    parts = [(NAVY, octa(0.93, -0.05) + octa(0.62, -0.22))]
    outer, inner = octa(1.06, 0.0), octa(0.9, 0.0)
    for i in range(8):
        j = (i + 1) % 8
        q = [outer[i], outer[j], inner[j], inner[i]]
        parts.append((SILVER, [(x, y + h, z) for x, y, z in q for h in (-0.08, 0.06)]))
    return multi(parts)


def gavel_head():  # a judge's mallet head: axis along Z, length 1, radius ~0.34
    def barrel(r, z0, z1):
        return [(math.cos((i + 0.5) / 8 * TAU) * r, math.sin((i + 0.5) / 8 * TAU) * r, z) for i in range(8) for z in (z0, z1)]
    return multi([(NAVY, barrel(0.34, -0.42, 0.42)), (SILVER, barrel(0.39, -0.5, -0.4)), (SILVER, barrel(0.39, 0.4, 0.5)),
                  (WHITE, barrel(0.37, -0.06, 0.06)), (AZURE, barrel(0.355, -0.27, -0.23)), (AZURE, barrel(0.355, 0.23, 0.27))])


def bell_mesh():  # hangs from y 0 down to y -1, lip radius 0.62
    prof = [(0.12, 0.0, SILVER), (0.30, -0.12, SILVER), (0.34, -0.42, NAVY), (0.38, -0.50, SILVER), (0.42, -0.74, SILVER), (0.52, -0.90, WHITE), (0.62, -1.0, WHITE)]
    parts = [(m1, octa(r0, y0, 10) + octa(r1, y1, 10)) for (r0, y0, m1), (r1, y1, _) in zip(prof, prof[1:])]
    parts += [(SILVER, octa(0.06, 0.12, 6) + octa(0.1, 0.0, 6)), (AZURE, octa(0.04, -0.95, 6) + octa(0.12, -1.12, 6) + octa(0.03, -1.24, 6))]
    return multi(parts)


def gate_mesh():  # a portcullis panel, 1 wide x 1 tall, bottom at y 0, see-through
    parts = []
    for i in range(4):
        x = -0.39 + 0.26 * i
        parts.append((SILVER, seg((x, 0.07), (x, 0.96), 0.024, -0.01, 0.01)))
        parts.append((WHITE, [(x - 0.035, 0.08, 0.0), (x + 0.035, 0.08, 0.0), (x, -0.02, 0.0), (x, 0.08, 0.025), (x, 0.08, -0.025)]))
    for y, m in ((0.26, AZURE), (0.96, WHITE)):
        parts.append((m, seg((-0.5, y), (0.5, y), 0.03, -0.02, 0.02)))
    return multi(parts)


class Prop:
    """a loose copy of the held sword or shield; `hide` takes the one in the hand away for that time"""

    def __init__(self, pref, mount_name):
        self.src = [o for o in coll.objects if o.name.startswith(pref)]
        scn.frame_set(0)
        inv = to_bl(world(spec, SEQ, 0.0)[mount_name]).inverted()
        self.parts = []
        for o in self.src:
            c = o.copy()
            c.animation_data_clear()
            c.name = "SWJ_P_" + o.name
            coll.objects.link(c)
            self.parts.append((c, inv @ o.matrix_world))

    def play(self, M, s):
        for c, rel in self.parts:
            put(c, M if M is not None else at(FEET), s if M is not None else 0.0, rel=rel)

    def hide(self, t0, t1):
        for o in self.src:
            for f, h in ((0, False), (C.start + int(t0 * FPS), True), (C.start + int(t1 * FPS), False)):
                o.hide_viewport = o.hide_render = h
                o.keyframe_insert("hide_viewport", frame=f)
                o.keyframe_insert("hide_render", frame=f)


def lay_chain(links, a, b, size, sag=0.0, grow=1.0, wob=0.0, phase=0.0):
    """links from a toward b; sag bows it upward"""
    n = len(links)
    pts = []
    for i in range(n + 1):
        u = i / n * max(0.001, grow)
        p = a.lerp(b, u) + UP * (sag * math.sin(math.pi * u))
        p += V((math.cos(phase + u * 9.0), 0, math.sin(phase + u * 7.0))) * wob * math.sin(math.pi * u)
        pts.append(p)
    for i, o in enumerate(links):
        d = pts[i + 1] - pts[i]
        if d.length < 0.05 or size < 0.02:
            put(o, at(FEET), 0)
            continue
        face = UP if i % 2 else d.cross(UP)
        put(o, frame(pts[i] - d * 0.12, d, face if face.length > 0.01 else None), size, d.length * 1.3, size)


def window0(t, a, b):
    return window(t, a, b, 0.08, 0.25)


# ============================================================================================ BASIC
def fx_basic():
    show = dummies((0, -NEAR))
    hp = V((0, GY + 3.2, -NEAR + 0.9))
    cuts = [Cut(2.6, 0.3), Cut(1.8, 0.42), Cut(2.2, 0.4), Cut(2.2, 0.4)]
    trail = Trail()
    sh = [Shards(8, 0.7), Shards(10, 0.8), Shards(18, 1.0)]
    print_ = seal_mesh(False)
    cross = [rod(0.22, WHITE, 4), rod(0.22, AZURE, 4)]
    wave = Wave()
    strikes = (0.30, 0.32, 0.40)

    def step(t):
        show(t)
        live = False
        for i, off in enumerate(BASIC_AT):
            if off + strikes[i] - 0.1 <= t <= off + strikes[i] + 0.1:
                trail.play("Basic", t, off + strikes[i] - 0.1, off + strikes[i] + 0.1)
                live = True
        if not live:
            trail.play("Basic", t, 99, 99)
        c = V((0, GY + 3.2, -NEAR + 2.4))
        cuts[0].play(t - BASIC_AT[0], 0.30, at(c) @ rx(-1.35) @ rz(0.25), 5.0, 1.2)
        u = t - BASIC_AT[1]
        cuts[1].play(u, 0.32, at(c + V((0, 0.4, -0.6))) @ yaw(math.pi / 2) @ rz(0.2), 3.6, -1.4)
        v = window(u, 0.32, 0.64, 0.03, 0.18)
        put(print_, at(hp + V((0, 0.5 + 1.2 * ramp(u, 0.32, 0.6), 0.4))), (1.0 + 1.0 * ramp(u, 0.32, 0.46)) * v)
        u = t - BASIC_AT[2]
        cuts[2].play(u, 0.40, at(c) @ rz(0.7), 4.6, 1.0)
        cuts[3].play(u, 0.43, at(c) @ rz(-0.7), 4.6, -1.0)
        k = ramp(u, 0.40, 0.50)
        w = window(u, 0.40, 0.85, 0.02, 0.25)
        for j, o in enumerate(cross):
            a = math.pi / 4 + j * math.pi / 2
            d = V((math.cos(a), 0, math.sin(a)))
            put(o, along(V((0, GY + 0.2, -NEAR)) - d * 3.6 * k, d), w, 7.2 * k if w > 0 else 0.0, w * 0.3)
        wave.play(u, 0.42, V((0, GY + 0.24, -NEAR)), 0.5, 4.6)
        for i, off in enumerate(BASIC_AT):
            sh[i].play(t - off, strikes[i], hp, 0.7 if i < 2 else 1.1)

    return step


# ============================================================================================ 1 Aegis Surf
def fx_surf():
    S1, S2 = 0.55, 0.90
    show = dummies((0, -8.4))
    tp = V((0, GY + 3.2, -8.4))
    board = Prop("SwsJ_L_Shield", "MountL")
    board.hide(0.14, 0.82)
    rails = [(rod(0.12, m, 4), x) for x, m in ((-1.0, AZURE), (1.0, AZURE), (-0.45, WHITE), (0.45, WHITE))]
    sparks = [Shards(8, 0.6) for _ in range(4)]
    big = seal_mesh(True)
    rise = Cut(2.8, 0.45)
    rise2 = Cut(2.4, 0.3)
    sh1, sh2 = Shards(22, 1.2), Shards(18, 1.1)
    waves = [Wave(SILVER), Wave(AZURE, 0.12)]
    flat = rx(math.pi / 2)  # shield lies face-up, point forward

    def step(t):
        show(t)
        b = forward_body("Surf", t)
        under = at(V((0, GY + 0.45, b.z - 0.2))) @ flat
        if t < 0.14:
            board.play(None, 0)
        elif t < 0.24:  # thrown down in front of the feet
            u = ramp(t, 0.14, 0.24)
            a = mount("Surf", 0.14, "MountL").translation
            board.play(at(a.lerp(under.translation, u)) @ rx(math.pi / 2 * u), 1.0 + 0.9 * u)
        elif t < 0.64:
            tilt = 0.12 * math.sin(t * 22) * (1 - ramp(t, 0.5, 0.64))
            board.play(under @ rz(tilt), 1.9)
        elif t < 0.82:  # kicked up, spins back onto the arm
            u = ramp(t, 0.64, 0.82)
            a = V((0, GY + 0.45, b.z - 0.2))
            e = mount("Surf", 0.82, "MountL").translation
            p = a.lerp(e, u) + UP * 3.0 * math.sin(math.pi * u)
            board.play(at(p) @ yaw(u * TAU * 2) @ rx(math.pi / 2 * (1 - u)), 1.9 - 0.9 * u)
        else:
            board.play(None, 0)
        for o, x in rails:
            k = window(t, 0.26, 0.75, 0.05, 0.2)
            z0 = b.z + 1.2
            put(o, along(V((x, GY + 0.12, z0)), V((0, 0, 1))), k, min(5.5, -b.z + 0.5) if k > 0 else 0.0, k * 0.4)
        for i, s in enumerate(sparks):
            a = 0.28 + 0.07 * i
            s.play(t, a, V((0, GY + 0.3, forward_body("Surf", a).z + 1.4)), 0.7, 0.35)
        v = window(t, S1 - 0.02, S1 + 0.32, 0.03, 0.18)
        put(big, at(tp + V((0, 0.2, 0.9 - 1.8 * ramp(t, S1, S1 + 0.2)))), (2.0 + 1.6 * ramp(t, S1, S1 + 0.14)) * v)
        sh1.play(t, S1, tp, 1.1)
        waves[0].play(t, S1, V((0, GY + 0.2, -8.4)), 0.6, 5.0)
        rise.play(t, S2, at(tp + V((0, 0.6, 1.2))) @ yaw(math.pi / 2) @ rz(0.35), 5.6, -1.6, 0.4)
        rise2.play(t, S2 + 0.06, at(tp + V((0, 1.0, 1.0))) @ rz(-0.6), 4.8, -1.0, 0.34)
        sh2.play(t, S2, tp + V((0, 1.0, 0)), 1.1)
        waves[1].play(t, S2, V((0, GY + 0.24, -8.4)), 0.8, 6.0)

    return step


# ============================================================================================ 2 Sentence Blade
def fx_sentence():
    S = 0.85
    show = dummies((0, -NEAR))
    giant = sword_mesh()
    halo = [ring(0.09, SILVER, False), ring(0.06, WHITE, True), ring(0.1, AZURE, True)]
    gather = [(diamond(0.1, 0.8, 0.06, WHITE if i % 2 else AZURE), rng.random() * TAU, rng.uniform(1.8, 3.4), rng.random()) for i in range(18)]
    cut = Cut(2.1, 0.22)
    split = [rod(0.28, WHITE, 4), rod(0.2, AZURE, 4), rod(0.2, AZURE, 4)]
    flames = [(diamond(0.28, 1.4, 0.1, AZURE if i % 3 else WHITE), 2.0 + 0.62 * i, rng.uniform(-0.5, 0.5), rng.random()) for i in range(18)]
    sh = Shards(30, 1.4)
    wave = Wave(SILVER)

    def step(t):
        show(t)
        M = mount("Sentence", t)
        hand = M.translation
        d = (M.to_3x3() @ UP).normalized()
        d = d.lerp(V((0, -0.04, -1)), ramp(t, S - 0.09, S)).normalized()  # lands along the ground, not through it
        grow = ramp(t, 0.30, 0.72)
        v = window(t, 0.28, 1.35, 0.06, 0.3)
        ln = (2.9 + 10.5 * grow) * v
        put(giant, frame(hand + d * 0.1, d, M.to_3x3() @ V((0, 0, 1))), ln * 1.25, ln, ln * 1.25)
        for i, o in enumerate(halo):  # rings that slide up the growing blade
            h = hand + d * (2.0 + (3.2 * i) * grow)
            r = (2.2 - 0.45 * i) * window(t, 0.34 + 0.08 * i, S - 0.08, 0.1, 0.08)
            put(o, frame(h, d) @ yaw(t * (3.0 - 2.5 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        for o, a, r, born in gather:
            a0 = 0.18 + born * 0.4
            u = (t - a0) / 0.28
            k = math.sin(math.pi * u) if 0 <= u <= 1 else 0.0
            c = hand + d * 3.0
            p = c + V((math.cos(a) * r, 0.6 * math.sin(a * 2), math.sin(a) * r)) * (1 - max(0.0, min(1.0, u)))
            put(o, along(p, c - p), k)
        cut.play(t, S, at(V((0, GY + 4.0, -1.2))) @ yaw(math.pi / 2) @ rz(-0.2), 9.0, 1.5, 0.34)
        k = ramp(t, S, S + 0.14)
        w = window(t, S, S + 1.1, 0.02, 0.4)
        for i, o in enumerate(split):
            x = (0.0, -0.65, 0.65)[i]
            put(o, along(V((x, GY + 0.14, -1.6)), V((x * 0.06, 0, -1))), w, 13.0 * k if w > 0 else 0.0, w * 0.35)
        for o, z, x, born in flames:  # the sentence keeps burning along the split
            a0 = S + 0.05 + 0.02 * z + born * 0.25
            u = (t - a0) / 0.7
            s = math.sin(math.pi * u) if 0 <= u <= 1 else 0.0
            put(o, along(V((x, GY + 0.3 + 1.6 * max(0.0, u), -z)), UP), s)
        sh.play(t, S, V((0, GY + 1.0, -NEAR)), 1.6)
        wave.play(t, S, V((0, GY + 0.2, -NEAR)), 1.0, 6.0, 0.4)

    return step


# ============================================================================================ 3 Gavel of Law
def fx_gavel():
    S = 0.70
    show = dummies((0, -NEAR))
    head = gavel_head()
    handle = rod(0.28, SILVER, 6)
    grip = rod(0.36, NAVY, 6)
    block = disc_mesh()
    waves = [Wave(WHITE, 0.05), Wave(SILVER), Wave(AZURE, 0.12)]
    sh = Shards(28, 1.3)
    stars = [multi([(WHITE, seg((-0.5, 0.0), (0.5, 0.0), 0.16, -0.04, 0.04)), (AZURE, seg((0.0, -0.5), (0.0, 0.5), 0.16, -0.04, 0.04))]) for _ in range(4)]
    daze = ring(0.06, SILVER, True)
    ghost = Cut(1.6, 0.3)
    top = V((0, GY + 5.0, -NEAR))

    def step(t):
        show(t)
        v = window(t, 0.14, 1.25, 0.12, 0.25)
        a = -0.45 * ramp(t, 0.2, 0.54) + (math.pi / 2 + 0.45) * ramp(t, S - 0.13, S) ** 1.8 - 0.35 * bell(t, S + 0.13, 0.08)
        pivot = V((0, GY + 7.4, 1.0))
        d = V((0, math.cos(a), -math.sin(a)))
        end = pivot + d * 7.0
        put(handle, along(pivot, d), v, 6.4 * v, v)
        put(grip, along(pivot - d * 0.4, d), v, 1.8 * v, v)
        put(head, at(end) @ rx(-a), 4.6 * v)
        k = window(t, 0.2, 1.4, 0.15, 0.3)
        put(block, at(V((0, GY + 0.2, -NEAR))) @ yaw(t * 0.5), (2.4 + 0.5 * bell(t, S + 0.04, 0.06)) * k, k, (2.4 + 0.5 * bell(t, S + 0.04, 0.06)) * k)
        ghost.play(t, S, at(V((0, GY + 6.4, -2.4))) @ yaw(math.pi / 2) @ rz(-0.35), 5.0, 1.4, 0.24)
        waves[0].play(t, S, top, 0.8, 4.0, 0.3)
        waves[1].play(t, S + 0.04, top + V((0, -1.6, 0)), 0.8, 4.8, 0.4)
        waves[2].play(t, S + 0.09, V((0, GY + 0.4, -NEAR)), 1.0, 7.0, 0.45)
        sh.play(t, S, top, 1.2)
        s = window(t, S + 0.25, 2.3, 0.15, 0.3)
        for i, o in enumerate(stars):  # stun marks circling the head
            b = i / 4 * TAU + t * 5.0
            put(o, at(top + V((math.cos(b) * 1.9, 0.9 + 0.15 * math.sin(t * 8 + i), math.sin(b) * 1.9))) @ rz(t * 4 + i), s)
        r = 1.9 * s
        put(daze, at(top + V((0, 0.9, 0))) @ yaw(-t * 2), r, 1.0 if r > 0.02 else 0.0, r)

    return step


# ============================================================================================ 4 Orbit Aegis
def fx_orbit():
    S1, S2, S3 = 0.45, 0.70, 1.10
    show = dummies((6.4, -5.2), (-7.6, -2.6), (0, -8.5))
    disc = Prop("SwsJ_L_Shield", "MountL")
    disc.hide(0.34, S3 - 0.02)
    arcs = [rod(0.5, m, 4) for m in [WHITE] * 3 + [AZURE] * 7 + [ROYAL] * 6]
    rim = [ring(0.07, SILVER, True), ring(0.1, AZURE, True)]
    hits = [(Shards(16, 1.0), Wave(SILVER), Cut(2.0, 0.3)) for _ in range(3)]
    catch_w = [Wave(WHITE, 0.05), Wave(SILVER), Wave(AZURE, 0.12)]
    catch_s = Shards(20, 1.0)
    seal = feet_seal(5.0)
    R = 8.2
    T0, T1 = 0.38, S3

    def orbit(u):  # from the hand, a full circle round the player, back to the hand
        u = max(0.0, min(1.0, u))
        a = math.radians(-60) + u * TAU
        r = R * math.sin(math.pi * u) ** 0.35 if 0 < u < 1 else 0.0
        r = max(r, 1.2)
        return V((math.sin(a) * r, GY + 3.0 + 0.5 * math.sin(u * TAU), -math.cos(a) * r))

    def prog(t):
        return ramp(t, T0, T1) * 0.35 + 0.65 * max(0.0, min(1.0, (t - T0) / (T1 - T0)))

    def step(t):
        show(t)
        if T0 - 0.04 <= t < T1 - 0.02:
            p = orbit(prog(t))
            k = min(ramp(t, T0 - 0.04, T0 + 0.12), 1 - ramp(t, T1 - 0.16, T1 - 0.02))
            disc.play(at(p) @ yaw(t * 26) @ rx(math.pi / 2 - 0.25), 1.0 + 1.9 * k)
            for i, o in enumerate(rim):
                r = (3.2 + 0.6 * i) * k
                put(o, at(p) @ yaw(-t * (18 - 30 * i)) @ rx(0.25), r, 1.0 if r > 0.02 else 0.0, r)
        else:
            disc.play(None, 0)
            for o in rim:
                put(o, at(FEET), 0)
        for i, o in enumerate(arcs):
            t1, t0 = t - i * 0.022, t - (i + 1) * 0.022
            if t0 < T0 or t1 > T1:
                put(o, at(FEET), 0)
                continue
            a, b = orbit(prog(t0)), orbit(prog(t1))
            w = 1.4 * (1 - i / len(arcs)) + 0.1
            d = b - a
            if d.length < 0.05:
                put(o, at(FEET), 0)
                continue
            put(o, along(a, d), w, d.length * 1.15, w * 0.2)
        for i, (S, spot) in enumerate(((S1, V((6.4, GY + 3.0, -5.2))), (S2, V((0, GY + 3.0, -8.5))), (S2 + 0.17, V((-7.6, GY + 3.0, -2.6))))):
            sh, wv, c = hits[i]
            sh.play(t, S, spot, 0.9)
            wv.play(t, S, V((spot.x, GY + 0.2, spot.z)), 0.5, 4.0)
            c.play(t, S, at(spot) @ yaw(-i * 1.8) @ rz(0.6 - 0.6 * i), 3.8, 1.2, 0.3)
        seal(t, S3, 1.8)
        catch_w[0].play(t, S3, FEET + V((0, 3.0, 0)), 1.0, 4.5, 0.3)
        catch_w[1].play(t, S3 + 0.03, FEET, 1.0, 8.0, 0.45)
        catch_w[2].play(t, S3 + 0.1, FEET + V((0, 0.05, 0)), 1.0, 11.0, 0.5)
        catch_s.play(t, S3, V((-0.6, GY + 3.2, -1.6)), 1.0)

    return step


# ============================================================================================ 5 Chains of Verdict
def fx_chains():
    S1, S2, S3 = 0.50, 0.85, 1.25
    spots = [(0.0, -10.0), (-6.0, -8.0), (6.0, -8.0)]
    show = dummies(*spots)
    src_ = V((0.2, GY + 0.35, -2.4))
    ground = [[link_mesh() for _ in range(15)] for _ in range(5)]
    coils = [[link_mesh() for _ in range(14)] for _ in range(3)]
    posts = [seal_mesh(True) for _ in range(3)]
    bars = [(rod(0.4, WHITE, 4), rod(0.4, AZURE, 4)) for _ in range(3)]
    bursts = [Shards(18, 1.1) for _ in range(3)]
    waves = [Wave(SILVER) for _ in range(3)]
    seal = feet_seal(3.4)
    w0 = Wave(AZURE, 0.12)

    def step(t):
        show(t)
        seal(t, 0.46, 1.5, V((0.2, GY + 0.14, -2.4)))
        w0.play(t, 0.46, V((0.2, GY + 0.2, -2.4)), 0.6, 4.0)
        shoot = ramp(t, 0.46, S1 + 0.1)
        alive = window(t, 0.46, S3 + 0.12, 0.02, 0.1)
        for i, links in enumerate(ground):
            a = math.radians(-42 + 21 * i)
            end = V((math.sin(a) * 13.0, GY + 0.35, -math.cos(a) * 13.0 - 0.6))
            lay_chain(links, src_, end, 1.1 * alive, 1.2 * bell(t, S3, 0.1), shoot, 0.5 * (1 - ramp(t, S1, S2)), t * 30 + i)
        for j, (x, z) in enumerate(spots):  # the chains climb and wrap each one
            wrap = ramp(t, S1 + 0.1, S2)
            tight = 1 - 0.35 * ramp(t, S2, S2 + 0.1) - 0.2 * ramp(t, S3 - 0.12, S3)
            k = window(t, S1 + 0.1, S3 + 0.04, 0.03, 0.06)
            links = coils[j]
            n = len(links)
            for i, o in enumerate(links):
                u0, u1 = i / n, (i + 1) / n

                def hel(u):
                    a = u * TAU * 2.2 + t * 2.5 + j
                    return V((x + math.cos(a) * 2.0 * tight, GY + 0.4 + 4.2 * u, z + math.sin(a) * 2.0 * tight))

                if k < 0.02 or u0 > wrap:
                    put(o, at(FEET), 0)
                    continue
                p, q = hel(u0), hel(u1)
                put(o, frame(p, q - p, UP if i % 2 else (q - p).cross(UP)), 1.0 * k, (q - p).length * 1.25, 1.0 * k)
            v = window(t, S2, S3 + 0.25, 0.04, 0.2)
            put(posts[j], at(V((x, GY + 6.4 - 1.2 * ramp(t, S2, S2 + 0.08), z))), (1.5 + 0.5 * bell(t, S2 + 0.05, 0.06)) * v)
            c = V((x, GY + 3.2, z))
            k2 = ramp(t, S3, S3 + 0.07)
            w = window(t, S3, S3 + 0.5, 0.01, 0.25)
            put(bars[j][0], along(c - V((0, 4.5, 0)) * k2, UP), w, 9.0 * k2 if w > 0 else 0.0, w * 0.3)
            put(bars[j][1], along(c - V((3.2, -0.8, 0)) * k2, V((1, 0, 0))), w, 6.4 * k2 if w > 0 else 0.0, w * 0.3)
            bursts[j].play(t, S3, c, 1.2)
            waves[j].play(t, S3, V((x, GY + 0.2, z)), 0.6, 4.5)

    return step


# ============================================================================================ 6 Scales of Judgment
def fx_scales():
    S1, S2, S3 = 1.00, 1.30, 1.70
    show = dummies((-7.0, -4.5), (7.0, -4.5), (0, -7.5), (4.5, 6.0))
    CZ, H = -4.5, 13.0
    beam = rod(0.45, SILVER, 6)
    beam2 = rod(0.28, NAVY, 6)
    hub = seal_mesh(True)
    stem = rod(0.3, SILVER, 6)
    needle = sword_mesh()
    pans = [disc_mesh(), disc_mesh()]
    chains = [[[link_mesh() for _ in range(9)] for _ in range(3)] for _ in range(2)]
    halo = [ring(0.05, WHITE, True), ring(0.08, SILVER, False)]
    slam_w = [(Wave(WHITE, 0.05), Wave(SILVER), Shards(22, 1.3)) for _ in range(2)]
    seals = [feet_seal(4.4), feet_seal(4.4)]
    big = feet_seal(11.0)
    waves = [Wave(WHITE, 0.04), Wave(SILVER), Wave(AZURE, 0.12)]
    sh = Shards(40, 1.7)
    cracks = [(rod(0.12, SILVER if i % 2 else AZURE, 4), i / 14 * TAU + rng.uniform(-0.15, 0.15), rng.uniform(6, 10.5)) for i in range(14)]
    mid_ = V((0, GY + 0.12, CZ))

    def step(t):
        v = window(t, 0.24, 2.55, 0.25, 0.4)
        appear = ramp(t, 0.24, 0.62)
        show(t)
        # tilt: + = the left pan goes down
        tilt = 0.48 * ramp(t, S1 - 0.18, S1) - 0.96 * ramp(t, S2 - 0.16, S2) + 0.48 * ramp(t, S2 + 0.1, S2 + 0.3) + 0.07 * math.sin(t * 5) * (1 - ramp(t, 0.7, 0.9))
        drop = ramp(t, S3 - 0.12, S3) ** 2
        c = V((0, GY + H + 3.0 * (1 - appear) - 4.0 * drop, CZ))
        d = V((math.cos(tilt), math.sin(tilt), 0))
        half = 7.0 * (0.3 + 0.7 * appear)
        put(beam, along(c - d * half, d), v, 2 * half * v, v)
        put(beam2, along(c - d * half * 0.5 + V((0, 0.55, 0)), d), v, half * v, v)
        put(hub, at(c + V((0, 0.2, 0.5))), 1.7 * v * (1 + 0.4 * bell(t, S3, 0.1)))
        put(stem, along(c, UP), v, 2.6 * v, v)
        ln = 6.5 * v
        put(needle, frame(c + V((0, -0.5, 0)), -UP, V((0, 0, 1))), ln, ln * (1 + 0.35 * drop), ln)
        for i, o in enumerate(halo):
            r = (2.5 + 0.5 * i) * v
            put(o, at(c + V((0, 0, 0.3))) @ rx(math.pi / 2) @ yaw(t * (1.4 - 2.6 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        for s in (0, 1):
            side_ = -1 if s == 0 else 1
            end = c + d * half * side_
            hit_t = (S1, S2)[s]
            slam = ramp(t, hit_t - 0.14, hit_t) ** 2 * (1 - ramp(t, hit_t + 0.16, hit_t + 0.4))
            hang = end.y - 6.0
            y = hang + (GY + 0.9 - hang) * slam
            y += (GY + 0.9 - y) * drop
            p = V((end.x, y, CZ))
            put(pans[s], at(p), 3.0 * v, 3.0 * v, 3.0 * v)
            for j, links in enumerate(chains[s]):
                a = j / 3 * TAU + 0.5
                rim = p + V((math.cos(a) * 2.8 * v, 0.1, math.sin(a) * 2.8 * v))
                lay_chain(links, end, rim, 0.75 * v)
            wa, wb, sp = slam_w[s]
            floor = V((side_ * half, GY + 0.2, CZ))
            wa.play(t, hit_t, floor, 1.0, 5.0, 0.35)
            wb.play(t, hit_t + 0.05, floor, 1.5, 7.0, 0.45)
            sp.play(t, hit_t, floor + V((0, 0.6, 0)), 1.4)
            seals[s](t, hit_t, 2.2, floor)
        big(t, S3, 2.7, mid_)
        waves[0].play(t, S3, mid_, 1.0, 7.0, 0.35)
        waves[1].play(t, S3 + 0.05, mid_ + V((0, 0.05, 0)), 1.0, 12.0, 0.5)
        waves[2].play(t, S3 + 0.12, mid_ + V((0, 0.1, 0)), 3.0, 13.0, 0.55)
        sh.play(t, S3, mid_ + V((0, 1.0, 0)), 2.0, 0.8)
        for o, a, ln_ in cracks:
            k = ramp(t, S3, S3 + 0.16)
            s = window(t, S3, S3 + 0.9, 0.03, 0.4)
            put(o, along(mid_, V((math.cos(a), 0.01, math.sin(a)))), s, ln_ * k if s > 0 else 0.0, s)

    return step


# ============================================================================================ 7 Iron Mantle (buff)
def fx_mantle():
    S = 0.50
    # (mesh, where it locks on, where it comes from, size)
    plates = [(pauldron_mesh(1), V((1.35, 4.4, 0)), V((7.0, 7.0, 1.0)), 1.6), (pauldron_mesh(-1), V((-1.35, 4.4, 0)), V((-7.0, 7.0, 1.0)), 1.6),
              (seal_mesh(True), V((0, 3.3, -1.0)), V((0, 5.0, -7.5)), 1.35), (seal_mesh(True), V((0, 3.3, 1.0)), V((0, 5.0, 7.5)), 1.35),
              (seal_mesh(True), V((1.5, 1.7, 0)), V((7.5, 0.8, -2.0)), 0.95), (seal_mesh(True), V((-1.5, 1.7, 0)), V((-7.5, 0.8, -2.0)), 0.95)]
    bands = [ring(0.07, SILVER, False), ring(0.08, AZURE, True)]
    seal = feet_seal(4.4)
    wave = Wave(SILVER)
    sh = Shards(14, 0.7)
    em = emblem("shield")

    def step(t):
        for i, (o, to, fr, size) in enumerate(plates):
            born = 0.12 + 0.045 * i
            u = ramp(t, born, S) ** 1.6
            p = V((0, GY, 0)) + fr.lerp(to, u)
            v = window(t, born, 2.6, 0.08, 0.4)
            face = yaw(math.pi / 2) if i >= 4 else Matrix.Identity(4)
            breathe = V((to.x, 0, to.z)) * (0.06 * math.sin(t * 3.0)) * ramp(t, S, S + 0.3)
            put(o, at(p + breathe) @ face @ yaw((1 - u) * 4.0), size * v * (1 + 0.3 * bell(t, S, 0.07)))
        for i, o in enumerate(bands):
            r = (2.3 + 0.3 * i) * window(t, S, 2.5, 0.1, 0.4)
            put(o, at(FEET + V((0, 1.2 + 2.2 * i, 0))) @ yaw(t * (1.5 - 3.0 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        seal(t, S, 2.6)
        wave.play(t, S, FEET + V((0, 0.05, 0)), 1.0, 6.5, 0.45)
        sh.play(t, S, V((0, GY + 3.2, -1.0)), 0.7, 0.4)
        em(t, S, 2.8)

    return step


# ============================================================================================ 8 King's Oath (buff)
def fx_oath():
    S = 0.70
    band = [ring(0.1, SILVER, False), ring(0.05, WHITE, False), ring(0.05, AZURE, True)]
    spikes = [diamond(0.28, 1.1, 0.14, WHITE if i % 2 == 0 else SILVER) for i in range(8)]
    gems = [diamond(0.14, 0.32, 0.12, AZURE) for _ in range(8)]
    runes = [seal_mesh(False) for _ in range(6)]
    seal = feet_seal(4.2)
    waves = [Wave(SILVER), Wave(WHITE, 0.05)]
    sh = Shards(16, 0.7)
    em = emblem("crown")

    def step(t):
        down = ramp(t, 0.3, S) ** 1.4
        v = window(t, 0.28, 2.6, 0.2, 0.4)
        h = 9.0 - 4.3 * down + 1.3 * ramp(t, 0.85, 1.15)  # lifts as the knight rises
        c = FEET + V((0, h, 0))
        for i, o in enumerate(band[:2]):
            r = 1.35 * v
            put(o, at(c + V((0, 0.32 * i, 0))) @ yaw(t), r, 1.0 if r > 0.02 else 0.0, r)
        for i, (o, g) in enumerate(zip(spikes, gems)):
            a = i / 8 * TAU + t
            p = c + V((math.cos(a) * 1.35 * v, 0.75, math.sin(a) * 1.35 * v))
            put(o, at(p), v, v * (1.0 if i % 2 == 0 else 0.65), v)
            put(g, at(c + V((math.cos(a) * 1.42 * v, 0.16, math.sin(a) * 1.42 * v))), v)
        for i, o in enumerate(runes):  # the oath circles the knight
            a = i / 6 * TAU - 1.8 * t
            k = window(t, 0.4 + 0.05 * i, 2.5, 0.12, 0.35)
            put(o, at(FEET + V((math.cos(a) * 3.2, 2.2 + 0.15 * math.sin(t * 4 + i), math.sin(a) * 3.2))) @ yaw(math.pi / 2 - a), 0.95 * k * (1 + 0.4 * bell(t, S, 0.07)))
        r = 3.2 * window(t, 0.4, 2.5, 0.15, 0.35)
        put(band[2], at(FEET + V((0, 2.2, 0))) @ yaw(t * 1.6), r, 1.0 if r > 0.02 else 0.0, r)
        seal(t, S, 2.6)
        waves[0].play(t, 0.40, FEET, 0.6, 4.5)
        waves[1].play(t, S, FEET + V((0, 0.05, 0)), 0.8, 6.0)
        sh.play(t, S, FEET + V((0, 4.8, 0)), 0.7, 0.4)
        em(t, S + 0.05, 2.75)

    return step


# ============================================================================================ 9 Dawn Bell (heal buff)
def fx_bell():
    tolls = (0.60, 0.95, 1.30)
    body = bell_mesh()
    yoke = rod(0.16, SILVER, 6)
    halo = [ring(0.05, SILVER, True), ring(0.04, WHITE, True)]
    sound = [ring(0.07, WHITE if i == 0 else (SILVER if i == 1 else AZURE), False) for i in range(3)]
    climb = [ring(0.06, AZURE if i % 2 else SILVER, True) for i in range(3)]
    crosses = [(multi([(WHITE if i % 2 else AZURE, seg((-0.3, 0.0), (0.3, 0.0), 0.15, -0.03, 0.03)),
                       (WHITE if i % 2 else AZURE, seg((0.0, -0.3), (0.0, 0.3), 0.15, -0.03, 0.03))]),
                rng.random() * TAU, rng.uniform(1.3, 3.4), rng.random()) for i in range(16)]
    seal = feet_seal(5.0)
    waves = [Wave(SILVER) for _ in range(3)]
    em = emblem("bell")

    def step(t):
        v = window(t, 0.12, 2.05, 0.25, 0.4)
        swing = 0.0
        for i, s in enumerate(tolls):
            swing += 0.5 * (1 if i % 2 == 0 else -1) * math.sin(max(0.0, t - s) * 11) * math.exp(-max(0.0, t - s) * 3.5)
        swing -= 0.4 * ramp(t, 0.3, 0.5) * (1 - ramp(t, 0.5, tolls[0]))
        top = FEET + V((0, 12.6 - 1.2 * ramp(t, 0.12, 0.45), 0))
        put(body, at(top) @ rz(swing), 3.6 * v)
        put(yoke, along(top + V((-2.2, 0.45, 0)), V((1, 0, 0))), v, 4.4 * v, v)
        for i, o in enumerate(halo):
            r = (2.9 + 0.4 * i) * v
            put(o, at(top + V((0, 0.5, 0))) @ yaw(t * (0.9 - 1.8 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        for i, (s, ob) in enumerate(zip(tolls, sound)):  # each toll drops a ring of sound over the knight
            u = (t - s) / 0.55
            on = 0 <= u <= 1
            r = 1.8 + 2.4 * sm(u) if on else 0.0
            r *= 1 - ramp(u, 0.8, 1.0)
            put(ob, at(FEET + V((0, 8.0 - 7.6 * sm(u) if on else 0.0, 0))), r, 1.0 if r > 0.02 else 0.0, r)
            waves[i].play(t, s + 0.45, FEET + V((0, 0.05 * i, 0)), 1.0, 5.0 + i, 0.4)
        for i, o in enumerate(climb):
            u = (t - 1.45 - 0.2 * i) / 0.8
            r = 2.4 * math.sin(math.pi * u) ** 0.4 if 0 <= u <= 1 else 0.0
            put(o, at(FEET + V((0, 0.2 + 5.8 * max(0.0, min(1.0, u)), 0))), r, 1.0 if r > 0.02 else 0.0, r)
        for o, a, r, born in crosses:
            a0 = tolls[0] + 0.3 + born * 1.4
            u = (t - a0) / 0.9
            k = math.sin(math.pi * u) if 0 <= u <= 1 else 0.0
            put(o, at(FEET + V((math.cos(a) * r, 0.4 + 4.6 * max(0.0, u), math.sin(a) * r))), k)
        seal(t, tolls[0], 2.8)
        em(t, tolls[2] + 0.2, 3.1)

    return step


# ============================================================================================ 10 Holy Portcullis (shield, rooted)
def fx_gate():
    S = 0.35
    gates = [gate_mesh() for _ in range(4)]
    posts = [(rod(0.28, NAVY, 6), diamond(0.36, 1.0, 0.36, WHITE)) for _ in range(4)]
    lockseal = seal_mesh(True)
    seal = feet_seal(5.6)
    waves = [Wave(SILVER), Wave(AZURE, 0.12)]
    puffs = [Shards(8, 0.8) for _ in range(4)]
    glint = [Wave(WHITE, 0.03) for _ in range(3)]
    R = 4.2

    def step(t):
        for i, o in enumerate(gates):
            a = i * math.pi / 2
            hit = S + 0.06 * i
            u = ramp(t, hit - 0.16, hit) ** 2
            v = window(t, hit - 0.16, 2.95, 0.04, 0.3)
            p = V((math.sin(a) * R, GY + 9.0 * (1 - u) + 0.35 * bell(t, hit + 0.05, 0.04), -math.cos(a) * R))
            put(o, at(p) @ yaw(-a), 7.4 * v, 4.4 * v, 7.4 * v)
            puffs[i].play(t, hit, V((p.x, GY + 0.3, p.z)), 0.8, 0.4)
        for i, (post, tip) in enumerate(posts):
            a = i * math.pi / 2 + math.pi / 4
            k = ramp(t, S + 0.15, S + 0.4)
            v = window(t, S + 0.15, 2.95, 0.05, 0.3)
            p = V((math.sin(a) * R * 1.4, GY, -math.cos(a) * R * 1.4))
            put(post, along(p, UP), v, 5.0 * k * v, v)
            put(tip, at(p + V((0, 5.0 * k + 0.5, 0))), v)
        v = window(t, S + 0.28, 2.95, 0.08, 0.3)
        put(lockseal, at(V((0, GY + 5.6, -R))), 1.5 * v * (1 + 0.5 * bell(t, S + 0.34, 0.06)))
        seal(t, S, 2.9)
        waves[0].play(t, S, FEET + V((0, 0.05, 0)), 1.0, 7.0)
        waves[1].play(t, S + 0.12, FEET + V((0, 0.1, 0)), 1.0, 8.0, 0.55)
        for i, w in enumerate(glint):
            w.play(t, 0.95 + 0.65 * i, FEET + V((0, 0.2, 0)), 1.0, 5.8, 0.6)

    return step


# ============================================================================================ 11 Knight's Echo (hop back, a stone knight takes your place)
def fx_echo():
    helm, chest = helm_mesh(), chest_mesh()
    pads = [pauldron_mesh(-1), pauldron_mesh(1)]
    legs = [multi([(NAVY, octa(0.34, 0.0, 6) + octa(0.26, 1.9, 6)), (SILVER, octa(0.42, 0.0, 6) + octa(0.36, 0.35, 6))]) for _ in range(2)]
    big = seal_mesh(True)
    blade = sword_mesh()
    mark = feet_seal(3.6)
    waves = [Wave(SILVER), Wave(AZURE, 0.12), Wave(WHITE, 0.05)]
    sh = Shards(30, 1.2)
    land = Shards(10, 0.8)
    lines = [(rod(0.05, AZURE if i % 2 else SILVER, 4), rng.uniform(-1.8, 1.8), rng.uniform(0.8, 4.6), rng.random()) for i in range(9)]
    BOOM = 1.45

    def step(t):
        k = ramp(t, 0.10, 0.2)
        v = window(t, 0.10, BOOM, 0.05, 0.02)
        s = 0.95 * v
        base = V((0, GY - 1.2 * (1 - k), -0.4))
        for i, o in enumerate(legs):
            put(o, at(base + V((-0.55 + 1.1 * i, 0, 0))), s)
        top = base + V((0, 4.0, 0))
        put(chest, at(top), s * 0.85, s * 0.8, s * 0.85)
        put(helm, at(top + V((0, 1.15, 0))), s * 0.9)
        for i, o in enumerate(pads):
            put(o, at(top + V(((-1.35 if i == 0 else 1.35), 0.05, 0))), s * 0.85)
        put(big, at(base + V((0, 2.6, -1.5))), 2.3 * v)
        put(blade, frame(base + V((1.9, 3.7, -0.2)), -UP, V((0, 0, 1))), 3.9 * v)
        mark(t, 0.14, BOOM + 0.1, FEET)
        waves[0].play(t, 0.18, FEET + V((0, 0.05, 0)), 0.8, 5.0)
        waves[1].play(t, 0.58, V((0, GY + 0.2, 6.0)), 0.6, 4.0)
        waves[2].play(t, BOOM, V((0, GY + 0.3, -0.4)), 1.0, 6.5)
        sh.play(t, BOOM, V((0, GY + 2.6, -0.4)), 1.2)
        land.play(t, 0.58, V((0, GY + 0.4, 6.0)), 0.8)
        for o, x, h, born in lines:
            a = 0.14 + born * 0.22
            q = window(t, a, a + 0.3, 0.03, 0.18)
            put(o, along(V((x, GY + h, 0.8 + 4.0 * born)), V((0, 0, 1))), q, 2.8 * q, q)

    return step


# ============================================================================================ build
FX = {"Surf": fx_surf, "Sentence": fx_sentence, "Gavel": fx_gavel, "Orbit": fx_orbit, "Chains": fx_chains, "Scales": fx_scales,
      "Mantle": fx_mantle, "Oath": fx_oath, "Bell": fx_bell, "Gate": fx_gate, "Echo": fx_echo, "Basic": fx_basic}
ONLY = [s for s in os.environ.get("SWJ_ONLY", "").split(",") if s]
SPANS = {}
for sid, _, _, dur in SKILLS:
    a = int(round(START[sid][0] * FPS))
    b = int(round((START[sid][0] + dur) * FPS))
    SPANS[sid] = (a, b - 1)
    if ONLY and sid not in ONLY:
        continue
    C.start = a
    before = set(o.name for o in coll.objects)
    step = FX[sid]()
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH" and VIS.get(o.name, True):
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)
scn.timeline_markers.clear()
for sid, _, label, _ in SKILLS:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])

me = bpy.data.meshes.new("SWJ_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-24, 0, 18), (24, 0, 18), (24, 0, -32), (-24, 0, -32))], [], [(0, 1, 2, 3)])
me.materials.append(mat("SWJ_Ground", (0.05, 0.05, 0.065), 1.0))
floor_ob = bpy.data.objects.new("SWJ_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))

p0 = to_bl(T(0, GY, 0)).translation
fwd = (to_bl(T(0, GY, -NEAR)).translation - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up_ = V((0, 0, 1))


def camera(name, loc, look_, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (look_ - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


mid = p0 + fwd * 3.0
CAMS = (camera("SWJ_Side", mid + side * 36 + up_ * 14, mid + up_ * 5.2, 40),
        camera("SWJ_Game", p0 - fwd * 26 + side * 24 + up_ * 21, p0 + fwd * 3.0 + up_ * 6.2, 36))


def face_emblems(cam):
    for _, con in EMBLEMS:
        con.target = cam


scn.camera = CAMS[1]
face_emblems(CAMS[1])
scn.sync_mode = "FRAME_DROP"
scn.display.shading.light = "FLAT"
scn.display.shading.color_type = "MATERIAL"
LIST = [(sid, label) for sid, _, label, _ in SKILLS]
LIST = [LIST[-1]] + LIST[:-1]  # basic first


class SWJ_OT_play(bpy.types.Operator):
    bl_idname = "swsjudge.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_SwsJudge"]
        context.window.scene = s
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
            face_emblems(s.camera)
            return {"FINISHED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        if self.sid == "all":
            s.frame_start, s.frame_end = 0, max(b for _, b in SPANS.values())
        else:
            s.frame_start, s.frame_end = SPANS[self.sid]
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class SWJ_PT_panel(bpy.types.Panel):
    bl_label = "Sword + shield: Heavenly Judge v2"
    bl_idname = "SWJ_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SwsJudge"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Surf", "Mantle", "Gate"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("swsjudge.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("swsjudge.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        op = col.operator("swsjudge.play", text="Play all", icon="PLAY")
        op.sid, op.slow, op.cam = "all", False, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "SWJ_Side"), ("Game view", "SWJ_Game")):
            op = row.operator("swsjudge.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


for name in ("SWJ_PT_panel", "SWJ_OT_play"):
    old = getattr(bpy.types, name, None)
    if old:
        try:
            bpy.utils.unregister_class(old)
        except RuntimeError:
            pass
bpy.utils.register_class(SWJ_OT_play)
bpy.utils.register_class(SWJ_PT_panel)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.light = "FLAT"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.03, 0.032, 0.045)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.region_3d.view_camera_zoom = 28
        sp.region_3d.view_camera_offset = (0.0, 0.0)
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "SwsJudge"
                except (AttributeError, TypeError):
                    pass
        area.tag_redraw()
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])
print("[SWS JUDGE] objects", len(coll.objects), "| IK warnings:", WARN or "none")
print("[SWS JUDGE] spans", SPANS)
