"""SWORD & SHIELD re-theme "HEAVENLY JUDGE" (user 2026-12-08: white silver + deep navy; "คิดท่าใหม่มาเลย ให้มีหลายจังหวะ
แต่ไม่ใช่ทุกท่า"). All 11 skills + the 3-hit basic, new animation and new effects. Preview only: nothing goes to the game.

HERO = THE ARBITER, a giant knight spirit in a heavy mantle, and the great Judgment Sword. NO sword wings anywhere
(user 2026-12-08: "ไม่เอาปีกดาบ").
VERB = to pass sentence: swords fall from above, seals close, the verdict lands. Light runs along edges, no flashes / pillars.

Beats (ids / damage / MP / cooldown stay; only the beats are new):
  basic  cut down .30 | rising cut .32 | overhead verdict .40
  1 Vanguard Charge        2 beats  .46 .74          (dash: shield seal, then a cross cut)
  2 Falling Judgment     1 beat   .78              (the great sword is called down)
  3 Aegis Verdict        1 beat   .62              (two giant seals crush the target)
  4 Halo Reaping         3 beats  .42 .66 1.04     (a crown of swords turns with you, then flies out)
  5 Sword Court          5 beats  .50 .66 .82 .98 1.32 (rows of swords march down the fan)
  6 Heaven's Tribunal    3 beats  .92 1.18 1.44    (the Arbiter drives its sword into the world)
  7 Aegis Formation / 8 Blade Oath / 9 Chalice of Mercy   (buffs: nothing shoots out)
 10 Sanctuary            (the Arbiter kneels behind its great shield)   11 Rampart Step (hop back, a rampart of shields slams down)

    exec(open(r"<repo>/Assets/Blender/scripts/sws_judge_all.py", encoding="utf-8").read())
Scene "Idle_SwsJudge", side panel "SwsJudge" (N). Env SWJ_ONLY="Charge,Smite" builds only those effects.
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
# 1: the blade falls from high over the right shoulder to low left
cock = KG(0.17, "out", ((0.10, -0.30, 0.30), (0, -52, 0)), (-6, -32, 0), RF, BACK, ((0.60, 1.05, 0.10), (0.25, 0.85, 0.55), (-1, -0.8, -0.2)), neck=(0, 34, 0))
cut = KG(0.30, "in", ((-0.08, -0.80, -0.55), (18, 22, 0)), (-12, 16, 0), PUSH, STEP, ((-0.20, -0.30, -1.05), (-0.60, -0.60, -0.70), (-1, -0.7, -0.2)), neck=(6, -10, 0))
move("SwsSlash1", [0.30], [IDLE, cock, hold(cock, 0.23), cut,
                           KG(0.48, "out", ((-0.08, -0.84, -0.50), (17, 30, 0)), (-11, 20, 0), PUSH, STEP, ((-0.55, -0.45, -0.60), (-0.95, -0.40, 0.05), (-0.5, -0.2, 1)), neck=(6, -16, 0)),
                           END(0.82)])
# 2: from the low left it climbs to high right, rising onto the toes
low = KG(0.18, "out", ((-0.06, -0.90, -0.15), (18, 34, 0)), (-10, 22, 0), PUSH, STEP, ((-0.50, -0.55, -0.50), (-0.85, -0.50, 0.15), (1, 0.8, -0.3)), neck=(6, -20, 0))
move("SwsSlash2", [0.32], [IDLE, low, hold(low, 0.25),
                           KG(0.32, "in", ((0.02, -0.25, -0.45), (-4, -16, 0)), (2, -12, 0), (0.55, 0.25, -35, 0), STEP, ((0.50, 0.55, -1.00), (0.30, 0.75, -0.60), (1, 1, 0)), neck=(-4, 8, 0)),
                           KG(0.50, "out", ((0.06, -0.15, -0.30), (-10, -40, 0)), (4, -26, 0), (0.55, 0.25, -35, 0), STEP, ((0.95, 1.15, -0.10), (0.55, 0.90, 0.35), (0.6, 0.6, 0.6)), neck=(-6, 24, 0)),
                           END(0.84)])
# 3: sink, then the sword goes straight up and comes straight down - the verdict
up = KG(0.24, "out", ((0.04, -0.20, 0.25), (-14, -22, 0)), (-8, -14, 0), (0.55, 0.60, -45, 0), (-0.50, -0.40, -5, 0), ((0.40, 1.55, 0.10), (-0.05, 0.90, 0.45), (0, -0.3, -1)), neck=(-12, 18, 0))
down = KG(0.40, "in", ((-0.05, -1.15, -0.80), (34, 6, 0)), (-16, 4, 0), LUNGE_R, LUNGE_L, ((0.20, -0.45, -1.30), (0.0, -0.80, -1.0), (0, -1, 0)), neck=(12, -2, 0))
move("SwsBash", [0.40], [IDLE, up, hold(up, 0.33, "inout"), down, hold(down, 0.60), END(0.98)])

# ---------------------------------------------------------------- 1 Vanguard Charge
coil = K(0.14, "out", ((0.12, -1.15, 0.35), (24, -55, 0)), (-8, -30, 0), (0.70, 0.95, -55, 0), (-0.55, -0.85, 0, 0),
         ((1.0, -0.20, 0.55), (0.25, 0.10, 1.0), (0, -1, 0)), SH(-0.85, 0.0, -0.70), neck=(8, 30, 0))
run1 = K(0.25, "linear", ((0.0, -0.95, -0.50), (50, -14, 0)), (-14, -6, 0), (0.30, -1.0, 0, 0.0), (-0.30, 0.8, 0, 0.35),
         ((1.05, 0.15, 0.75), (0.15, 0.10, 1.0), (0, -1, 0)), SH(-0.75, 0.05, -1.05), neck=(-30, 0, 0))
run2 = K(0.35, "linear", ((0.0, -0.95, -0.55), (50, 2, 0)), (-14, 4, 0), (0.30, 0.8, 0, 0.35), (-0.30, -1.0, 0, 0.0),
         ((1.05, 0.15, 0.75), (0.15, 0.10, 1.0), (0, -1, 0)), SH(-0.80, -0.02, -0.80), neck=(-30, 0, 0))
slam = K(0.46, "in", ((-0.08, -0.95, -1.00), (24, -36, 0)), (-12, -22, 0), (0.65, 0.55, -40, 0), (-0.55, -1.70, 8, 0),
         ((1.05, 0.25, 0.30), (0.35, 0.60, 0.70), (0, -1, 0)), SH(-0.45, 0.30, -2.10, edge=(1, 0, 0.08)), neck=(8, 14, 0))
wind2 = K(0.62, "out", ((0.02, -0.65, -0.70), (4, -50, 0)), (-6, -30, 0), (0.65, 0.55, -40, 0), (-0.55, -1.60, 8, 0),
          ((0.80, 1.10, 0.05), (0.40, 0.85, 0.35), (-1, -0.7, -0.2)), SH(-0.95, 0.10, -0.90), neck=(0, 32, 0))
xcut = K(0.74, "in", ((-0.10, -1.00, -1.20), (26, 30, 0)), (-14, 20, 0), (0.55, -0.10, -30, 0), (-0.55, -1.80, 10, 0),
         ((-0.30, -0.35, -1.45), (-0.65, -0.50, -0.65), (-1, -0.7, -0.2)), SH(-1.10, -0.10, -0.35), neck=(8, -16, 0))
move("SwsCharge", [0.46, 0.74], [IDLE, coil, run1, run2, slam, hold(slam, 0.54), wind2, xcut, hold(xcut, 0.98), END(1.35)])

# ---------------------------------------------------------------- 2 Falling Judgment (one sentence, long held breath)
sky = K(0.30, "out", ((0.03, -0.20, 0.15), (-10, -14, 0)), (-6, -8, 0), (0.65, 0.45, -35, 0), (-0.60, -0.50, 0, 0),
        ((0.45, 1.80, -0.25), (0.0, 1.0, -0.05), (0, 0, -1)), SH(-0.85, -0.05, -0.75), neck=(-22, 10, 0))
sky2 = hold(K(0.62, "inout", ((0.03, -0.12, 0.20), (-14, -14, 0)), (-8, -8, 0), (0.65, 0.45, -35, 0), (-0.60, -0.50, 0, 0),
              ((0.45, 1.92, -0.15), (0.0, 1.0, 0.05), (0, 0, -1)), SH(-0.90, -0.05, -0.70), neck=(-26, 10, 0)), 0.62, "inout")
sentence = K(0.78, "in", ((-0.06, -0.90, -0.65), (22, 6, 0)), (-12, 6, 0), LUNGE_R, (-0.55, -1.40, 10, 0),
             ((0.30, 0.10, -1.60), (0.0, -0.35, -1.0), (0, -1, 0)), SH(-1.05, 0.05, -0.30), neck=(6, -4, 0))
move("SwsSmite", [0.78], [IDLE, sky, sky2, sentence, hold(sentence, 1.12), END(1.50)])

# ---------------------------------------------------------------- 3 Aegis Verdict (one enormous bash)
pull1 = K(0.30, "out", ((0.0, -0.95, 0.30), (10, 55, 0)), (-6, 30, 0), (0.55, -0.70, 20, 0), (-0.50, 0.55, 40, 0),
          ((0.80, 0.15, -1.10), (0.10, 0.40, -1.0), (0, -1, 0)), SH(-0.30, 0.0, 0.05, edge=(1, 0, -0.1)), neck=(4, -40, 0))
pull2 = K(0.50, "inout", ((0.0, -1.10, 0.36), (13, 60, 0)), (-6, 36, 0), (0.55, -0.75, 24, 0), (-0.50, 0.60, 44, 0),
          ((0.62, 0.10, -0.98), (0.10, 0.40, -1.0), (0, -1, 0)), SH(-0.25, -0.05, 0.15, edge=(1, 0, -0.1)), neck=(4, -46, 0))
bash = K(0.62, "in", ((-0.12, -0.95, -0.90), (24, -30, 0)), (-14, -18, 0), (0.55, 0.45, -45, 0), (-0.50, -1.45, 0, 0),
         ((0.95, 0.30, -0.05), (0.30, 0.90, -0.10), (0, -1, 0)), SH(-0.45, 0.45, -2.20, edge=(1, 0, 0.08)), neck=(6, 10, 0))
move("SwsShieldBash", [0.62], [IDLE, pull1, pull2, bash, hold(bash, 0.94), END(1.30)])

# ---------------------------------------------------------------- 4 Halo Reaping (two turns, then a rising cut; the turns are body motion)
reap0 = K(0.24, "out", ((0.10, -0.95, 0.25), (14, -62, 0)), (-8, -34, 0), (0.70, 0.60, -60, 0), (-0.60, -0.50, 0, 0),
          ((1.15, 0.0, 0.55), (0.90, 0.05, 0.50), (0, -1, 0)), SH(-0.75, 0.10, -1.0), neck=(4, 36, 0))
reap = K(0.42, "in", ((0.0, -0.95, 0.0), (8, -10, 0)), (-5, -6, 0), (0.80, 0.45, -50, 0), (-0.75, -0.45, 4, 0),
         ((1.55, 0.15, -0.30), (1.0, 0.02, -0.25), (0, 0, -1)), SH(-1.25, 0.10, -0.35, up=(-0.35, 1.0, 0.0)), neck=(2, 6, 0))
reap2 = K(0.86, "linear", ((0.0, -1.10, 0.05), (14, -58, 0)), (-8, -32, 0), (0.75, 0.55, -55, 0), (-0.65, -0.50, 0, 0),
          ((1.05, -0.45, 0.45), (0.75, -0.40, 0.55), (0, 1, -0.4)), SH(-0.80, 0.05, -0.95), neck=(4, 36, 0))
rise = K(1.04, "in", ((0.0, -0.32, -0.30), (-12, 26, 0)), (4, 18, 0), (0.55, 0.25, -35, 0), (-0.45, -0.75, 10, 0),
         ((0.10, 1.55, -0.75), (-0.20, 1.0, -0.25), (-0.4, 1, 0)), SH(-1.30, -0.10, -0.30, up=(-0.3, 1.0, 0.0)), neck=(-14, -10, 0))
move("SwsCleave", [0.42, 0.66, 1.04], [IDLE, reap0, reap, hold(reap, 0.74), reap2, rise, hold(rise, 1.22), END(1.55)])

# ---------------------------------------------------------------- 5 Sword Court (plant the sword, the rows march, rip it out)
lift_ = K(0.30, "out", ((0.06, -0.40, 0.25), (-18, -24, 0)), (-10, -16, 0), (0.55, 0.55, -42, 0), (-0.50, -0.40, -4, 0),
          ((0.45, 1.52, 0.05), (-0.10, 1.0, 0.25), (0, 0, -1)), SH(-0.80, 0.25, -0.85), neck=(-12, 20, 0))
plant = K(0.50, "in", ((-0.05, -1.30, -0.55), (30, 4, 0)), (-12, 4, 0), (0.65, 0.65, -35, 0), (-0.60, -0.95, 10, 0),
          ((0.30, -0.50, -1.04), (0.0, -1.0, -0.12), (1, 0, 0)), SH(-1.0, -0.20, -0.55), neck=(10, -2, 0))
kneel = K(1.12, "linear", ((-0.05, -1.36, -0.52), (32, 4, 0)), (-13, 4, 0), (0.65, 0.65, -35, 0), (-0.60, -0.95, 10, 0),
          ((0.30, -0.55, -1.02), (0.0, -1.0, -0.12), (1, 0, 0)), SH(-1.0, -0.24, -0.55), neck=(2, -2, 0))
rip = K(1.32, "in", ((0.02, -0.20, -0.20), (-16, -18, 0)), (-2, -12, 0), (0.60, 0.55, -40, 0), (-0.55, -0.80, 4, 0),
        ((0.70, 1.60, -0.80), (0.20, 1.0, -0.45), (0, 1, 0)), SH(-1.15, 0.05, -0.45), neck=(-16, 14, 0))
move("SwsConsecrate", [0.50, 0.66, 0.82, 0.98, 1.32], [IDLE, lift_, plant, kneel, rip, hold(rip, 1.46), END(1.80)])

# ---------------------------------------------------------------- 6 Heaven's Tribunal (leap, the sentence, aftershocks)
crouch = K(0.30, "out", ((0.0, -1.25, 0.30), (28, -24, 0)), (-10, -14, 0), (0.70, 0.70, -45, 0), (-0.65, -0.50, 0, 0),
           ((0.90, -0.45, 0.35), (0.20, 0.10, 1.0), (0, -1, 0)), SH(-0.85, -0.25, -1.0), neck=(4, 14, 0))
apex = K(0.60, "out", ((0.0, 0.50, 0.05), (-12, -12, 0)), (-6, -8, 0), (0.50, 0.50, -40, 1.0), (-0.50, -0.30, -4, 0.8),
         ((0.45, 1.85, 0.15), (0.0, 0.85, 0.50), (0, -0.4, -1)), SH(-0.90, 0.55, -0.80), neck=(-12, 8, 0))
apex2 = hold(apex, 0.76)
crash = K(0.92, "in", ((-0.05, -1.35, -0.75), (38, 0, 0)), (-16, 0, 0), (0.70, 0.55, -35, 0), (-0.65, -1.05, 10, 0),
          ((0.20, -0.75, -1.15), (0.0, -1.0, -0.30), (0, -1, 0)), SH(-0.80, -0.65, -1.05), neck=(10, 0, 0))
look_up = K(1.44, "inout", ((-0.03, -1.15, -0.60), (18, -6, 0)), (-6, -4, 0), (0.70, 0.55, -35, 0), (-0.65, -1.05, 10, 0),
            ((0.20, -0.70, -1.12), (0.0, -1.0, -0.28), (0, -1, 0)), SH(-0.90, -0.35, -0.90), neck=(-10, 2, 0))
move("SwsBastion", [0.92, 1.18, 1.44], [IDLE, crouch, apex, apex2, crash, hold(crash, 1.14), look_up, END(1.90)])

# ---------------------------------------------------------------- 7 Aegis Formation (stamp, shield forward)
step_up = K(0.24, "out", ((0.04, -0.50, 0.10), (2, -10, 0)), (-2, -8, 0), (0.70, 0.55, -35, 0), (-0.60, -0.40, -4, 0.45),
            ((0.60, 0.05, -0.80), (0.10, 0.50, -1.0), (0, -1, 0)), SH(-0.80, 0.50, -1.15), neck=(2, 8, 0))
stamp = K(0.45, "in", ((0.0, -0.90, 0.0), (8, -18, 0)), (-5, 0, 0), (0.95, 0.35, -30, 0), (-0.95, -0.60, 15, 0),
          ((0.45, 0.10, -0.80), (-0.85, 0.30, -0.45), (0, -1, 0)), SH(-0.55, 0.65, -1.30, up=(0.0, 1.0, -0.05), edge=(1, 0, 0)), neck=(4, 0, 0))
move("SwsBulwark", [0.45], [IDLE, step_up, stamp, hold(stamp, 0.80), END(1.10)])

# ---------------------------------------------------------------- 8 Blade Oath (two clangs on the shield, then the salute)
back1 = K(0.22, "out", ((0.05, -0.35, 0.20), (-8, -30, 0)), (-6, -20, 0), RF, LF,
          ((1.05, 0.85, -0.10), (0.50, 0.85, 0.15), (-1, -0.3, -0.3)), SH(-0.40, 0.35, -1.05), neck=(-4, 22, 0))
clang = K(0.40, "in", ((0.0, -0.75, -0.20), (16, 4, 0)), (-8, 4, 0), (0.60, 0.40, -35, 0), (-0.55, -0.90, 6, 0),
          ((0.40, 0.40, -0.85), (-1.0, 0.10, -0.25), (-1, 0, -0.2)), SH(-0.35, 0.35, -1.10), neck=(8, 0, 0))
back2 = hold(back1, 0.54, "out")
clang2 = hold(clang, 0.68, "in")
salute = K(0.95, "inout", ((0.02, -0.30, 0.0), (-4, -6, 0)), (-2, -4, 0), (0.60, 0.45, -35, 0), (-0.55, -0.60, 0, 0),
           ((0.18, 0.55, -0.75), (0.0, 1.0, -0.02), (0, 0, -1)), SH(-0.95, -0.10, -0.75), neck=(2, 4, 0))
move("SwsZeal", [0.40, 0.68], [IDLE, back1, clang, back2, clang2, salute, hold(salute, 1.12), END(1.45)])

# ---------------------------------------------------------------- 9 Chalice of Mercy (bow the head, then open the arms)
bow_ = K(0.40, "out", ((0.0, -0.85, 0.15), (20, -8, 0)), (-10, -4, 0), (0.60, 0.50, -38, 0), (-0.55, -0.45, -2, 0),
         ((0.48, 0.15, -0.80), (0.0, 1.0, -0.02), (0, 0, -1)), SH(-0.65, -0.15, -0.85), neck=(18, 4, 0))
open_ = K(0.70, "out", ((0.0, -0.18, 0.0), (-10, 0, 0)), (6, -2, 0), (0.50, 0.50, -35, 0), (-0.50, -0.45, 0, 0),
          ((1.35, 0.70, -0.20), (0.75, 0.65, 0.0), (0, 0, -1)), SH(-1.35, 0.75, -0.35, up=(-0.45, 1.0, -0.10)), neck=(-22, 0, 0))
move("SwsWind", [0.70], [IDLE, bow_, hold(bow_, 0.54), open_, hold(open_, 1.05), END(1.50)])

# ---------------------------------------------------------------- 10 Sanctuary (kneel behind the shield; held in game for 8 s)
brace0 = K(0.16, "out", ((0.02, -0.65, 0.10), (6, -8, 0)), (-3, -6, 0), (0.70, 0.45, -30, 0), (-0.70, -0.50, 4, 0.40),
           ((0.60, 0.05, -0.85), (0.10, 0.30, -1.0), (0, -1, 0)), SH(-0.80, 0.30, -1.20), neck=(4, 6, 0))
brace = K(0.30, "in", ((0.0, -1.20, 0.0), (14, 0, 0)), (-6, 0, 0), (0.95, 0.35, -20, 0), (-0.95, -0.90, 10, 0),
          ((0.70, -0.40, -0.65), (0.0, -1.0, -0.15), (0, 0, -1)), SH(-0.48, 0.08, -1.04, up=(0.0, 1.0, -0.05), edge=(1, 0, 0)), neck=(6, 0, 0))
move("SwsFortress", [0.30], [IDLE, brace0, brace, hold(brace, 2.60), END(2.90)])

# ---------------------------------------------------------------- 11 Rampart Step
hop0 = K(0.12, "out", ((0.06, -1.0, 0.20), (6, -20, 0)), (-6, -12, 0), (0.60, 0.55, -40, 0), (-0.55, -0.35, -4, 0),
         ((0.95, -0.10, -0.40), (0.30, 0.20, -1.0), (0, -1, 0)), SH(-0.80, 0.40, -1.10), neck=(4, 18, 0))
fly = K(0.30, "out", ((0.05, -0.10, 0.60), (-24, -12, 0)), (-8, -8, 0), (0.55, 0.75, -40, 0.7), (-0.50, -0.30, -4, 0.6),
        ((1.25, 0.35, 0.10), (0.85, 0.35, 0.30), (0, 0, 1)), SH(-0.75, 0.65, -1.25), neck=(2, 14, 0))
land_ = K(0.52, "in", ((0.04, -0.95, 0.30), (10, -14, 0)), (-6, -8, 0), (0.60, 0.50, -38, 0), (-0.55, -0.45, -4, 0),
          ((0.80, -0.10, -0.55), (0.10, 0.40, -1.0), (0, -1, 0)), SH(-0.80, 0.30, -1.05), neck=(4, 14, 0))
move("SwsBackstep", [0.20], [IDLE, hop0, fly, land_, END(0.80)])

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
    ("Charge", "SwsCharge", "1 Vanguard Charge", 2.4), ("Smite", "SwsSmite", "2 Falling Judgment", 2.8), ("Bash", "SwsShieldBash", "3 Aegis Verdict", 2.6),
    ("Cleave", "SwsCleave", "4 Halo Reaping", 2.6), ("Court", "SwsConsecrate", "5 Sword Court", 2.9), ("Tribunal", "SwsBastion", "6 Heaven's Tribunal", 3.2),
    ("Formation", "SwsBulwark", "7 Aegis Formation", 3.0), ("Oath", "SwsZeal", "8 Blade Oath", 3.0), ("Grace", "SwsWind", "9 Chalice of Mercy", 3.2),
    ("Sanctuary", "SwsFortress", "10 Sanctuary", 3.2), ("Wingstep", "SwsBackstep", "11 Rampart Step", 2.0), ("Basic", None, "Basic attack x3", 3.4)]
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


def body_at(t):  # the movement that lives in game code (dash, turns, leap, hop)
    for sid, (a, dur) in START.items():
        if a <= t < a + dur:
            u = t - a
            if sid == "Charge":
                return T(0, 0, -5.8 * sm0((u - 0.16) / 0.30) - 0.4 * sm0((u - 0.62) / 0.12))
            if sid == "Cleave":
                return Matrix.Rotation(math.tau * 2 * sm0((u - 0.30) / 0.46), 4, "Y")
            if sid == "Tribunal" and 0.32 < u < 0.92:
                return T(0, 4.6 * math.sin(math.pi * (u - 0.32) / 0.60) ** 0.7, 0)
            if sid == "Wingstep":
                lift = 1.5 * math.sin(math.pi * (u - 0.12) / 0.40) if 0.12 < u < 0.52 else 0.0
                return T(0, lift, 6.0 * sm0((u - 0.12) / 0.40))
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


def put(o, M, sx=1.0, sy=None, sz=None):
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
    o.matrix_world = to_bl(M @ Matrix.Diagonal((sx, sy, sz, 1.0)))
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


SWORD_LEN = 6.4


def mantle_mesh():  # ONE piece of cloth: shoulders at y 0, hem at y -1, folds in and out (no separate strips = no blade look)
    cols = [(-1.0, 0.0), (-0.66, 0.13), (-0.33, -0.02), (0.0, 0.15), (0.33, -0.02), (0.66, 0.13), (1.0, 0.0)]

    def pt(i, v):  # v 0 = shoulders, 1 = hem
        x, z = cols[i]
        drop = -v * (1.0 - 0.05 * (i % 2))
        return (x * (0.55 + 0.45 * v), drop, z * (0.25 + 0.75 * v))

    parts = []
    for i in range(len(cols) - 1):
        for v0, v1, m in ((0.0, 0.86, NAVY), (0.86, 0.9, SILVER), (0.9, 0.96, ROYAL), (0.96, 1.0, SILVER)):
            q = [pt(i, v0), pt(i + 1, v0), pt(i + 1, v1), pt(i, v1)]
            parts.append((m, [(x, y, z + d) for x, y, z in q for d in (-0.012, 0.012)]))
    def line(a, c, w, m):  # trim lying on the outer face of the cloth
        d = (c[1] - a[1], a[0] - c[0])
        k = w / 2 / (math.hypot(*d) or 1.0)
        q = [(a[0] + d[0] * k, a[1] + d[1] * k, a[2]), (a[0] - d[0] * k, a[1] - d[1] * k, a[2]),
             (c[0] - d[0] * k, c[1] - d[1] * k, c[2]), (c[0] + d[0] * k, c[1] + d[1] * k, c[2])]
        parts.append((m, [(x, y, z + e) for x, y, z in q for e in (0.012, 0.032)]))

    last = len(cols) - 1
    line(pt(0, 0.0), pt(0, 0.96), 0.07, SILVER)
    line(pt(last, 0.0), pt(last, 0.96), 0.07, SILVER)
    for i in range(1, last):  # the folds catch the light
        if i % 2:
            line(pt(i, 0.1), pt(i, 0.84), 0.035, ROYAL)
    line((0.0, -0.2, 0.17), (0.0, -0.66, 0.2), 0.1, WHITE)  # the judge's cross on the back
    line((-0.28, -0.32, 0.17), (0.28, -0.32, 0.17), 0.07, WHITE)
    return multi(parts)


class Arbiter:
    """the judge. M = where its shoulders are (faces -Z). raise_ = sword arm angle (0 down, pi/2 forward, pi straight up)"""

    def __init__(self, shield=False):
        self.body = [helm_mesh(), chest_mesh(), pauldron_mesh(-1), pauldron_mesh(1)]
        self.arms = [arm_mesh(), arm_mesh()]
        self.halo = [ring(0.06, SILVER, False), ring(0.04, WHITE, True)]
        self.sword = sword_mesh()
        self.shield = seal_mesh(True) if shield else None
        self.cape = [mantle_mesh()]

    def play(self, M, vis=1.0, flow=0.0, raise_=0.3, swing_roll=0.0, scale=1.0, shield_at=None, sword_free=None):
        S = M @ Matrix.Scale(scale, 4)
        for o in self.cape:  # a heavy mantle hanging from the shoulders
            sway = 0.04 * math.sin(C.frame / FPS * 3.2)
            put(o, M @ T(0, 0.2 * scale, 0.65 * scale) @ rx(-0.18 - 0.4 * flow + sway), (2.3 + 0.3 * flow) * vis * scale, 5.4 * vis * scale, 2.6 * vis * scale)
        v = vis
        R = M.to_3x3()
        K_ = Matrix.Scale(scale, 4)
        put(self.body[0], S @ T(0, 1.35, -0.1), v)
        put(self.body[1], S, v)
        put(self.body[2], S @ T(-1.65, 0.05, 0), v)
        put(self.body[3], S @ T(1.65, 0.05, 0), v)
        for i, o in enumerate(self.halo):
            r = (1.35 - 0.3 * i) * v
            put(o, S @ T(0, 1.9, 0.55) @ rx(math.pi / 2) @ yaw(C.frame / FPS * (0.9 - 1.8 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        # sword arm (right) and off arm
        shR = S @ V((2.1, -0.15, 0))
        AR = Matrix.Translation(shR) @ R.to_4x4() @ rz(swing_roll) @ rx(raise_) @ K_
        put(self.arms[0], AR, v)
        hand = AR @ V((0, -2.5, 0))
        if sword_free is None:
            d = AR.to_3x3() @ V((0, -0.35, -1.0))
            put(self.sword, frame(hand, d, R @ V((1, 0, 0))), SWORD_LEN * v * scale)
        else:
            sword_free(self.sword, v)
        shL = S @ V((-2.1, -0.15, 0))
        AL = Matrix.Translation(shL) @ R.to_4x4() @ rz(-0.25) @ rx(1.15 if self.shield else 0.35) @ K_
        put(self.arms[1], AL, v)
        if self.shield is not None:
            sp = shield_at if shield_at is not None else AL @ V((0, -2.9, 0))
            put(self.shield, Matrix.Translation(sp) @ R.to_4x4(), 3.4 * v * scale)


class Cut:
    """a silver-and-blue crescent that sweeps and thins"""

    def __init__(self, span=2.2, width=0.34):
        self.o = crescent_mesh(span, width)

    def play(self, t, t0, M, radius, turn=0.9, life=0.28):
        on = t0 - 0.05 <= t < t0 + life
        k = ramp(t, t0 - 0.05, t0 + 0.07)
        s = radius * (0.8 + 0.2 * k) * (1 - 0.3 * ramp(t, t0 + life * 0.55, t0 + life)) if on else 0.0
        put(self.o, M @ rz(turn * (0.5 - k)), s, s * (1 - 0.6 * ramp(t, t0 + life * 0.6, t0 + life)), s)


class Falling:
    """a sword that drops from the sky and stays in the ground"""

    def __init__(self, length):
        self.o = sword_mesh()
        self.rim = ring(0.1, SILVER)
        self.len = length

    def play(self, t, hit, p, life=0.8, height=12.0, tilt=0.0, spin=0.0):
        a = hit - 0.16
        on = a <= t < hit + life
        k = ramp(t, a, hit)
        k = k * k
        v = ramp(t, a, a + 0.05) * (1 - ramp(t, hit + life - 0.2, hit + life)) if on else 0.0
        d = V((math.sin(tilt), -math.cos(tilt), 0))
        tip = p - d * height * (1 - k) + d * self.len * 0.12
        put(self.o, frame(tip - d * self.len, d, V((math.sin(spin), 0, math.cos(spin)))), self.len * v, self.len * v, self.len * v)
        r = self.len * (0.1 + 0.36 * ramp(t, hit, hit + 0.2)) * (1 - ramp(t, hit + 0.15, hit + 0.35)) if t >= hit else 0.0
        put(self.rim, at(p + V((0, 0.12, 0))), r, 1.0 if r > 0 else 0.0, r)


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
    elif symbol == "oath":  # two crossed swords
        for a, m, d in ((0.62, SILVER, 0.09), (-0.62, WHITE, 0.13)):
            parts.append(flat([turned(blade_, a), turned(guard_, a), turned(grip_, a)], m, d))
    else:  # mercy: the chalice
        parts.append(flat([[(-0.95, 0.62), (0.95, 0.62), (0.74, 0.02), (0.34, -0.34), (-0.34, -0.34), (-0.74, 0.02)],
                           [(-0.16, -0.34), (0.16, -0.34), (0.16, -0.92), (-0.16, -0.92)],
                           [(-0.7, -1.2), (0.7, -1.2), (0.42, -0.9), (-0.42, -0.9)]], SILVER, 0.08))
        parts.append(flat([[(-0.95, 0.62), (0.95, 0.62), (0.9, 0.82), (-0.9, 0.82)]], WHITE, 0.13))
        parts.append(flat([[(-0.09, -0.22), (0.09, -0.22), (0.09, 0.46), (-0.09, 0.46)], [(-0.34, 0.1), (0.34, 0.1), (0.34, 0.28), (-0.34, 0.28)]], ROYAL, 0.13))
        parts.append(flat([[(0.0, 1.55), (0.2, 1.2), (0.0, 0.95), (-0.2, 1.2)]], AZURE, 0.13))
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


# ============================================================================================ BASIC
def fx_basic():
    show = dummies((0, -NEAR))
    hp = V((0, GY + 3.2, -NEAR + 0.9))
    cuts = [Cut(2.3), Cut(2.3), Cut(1.7, 0.4)]
    trail = Trail()
    sh = [Shards(8, 0.7), Shards(10, 0.8), Shards(16, 1.0)]
    rise = sword_mesh()
    verdict = Falling(6.0)
    seal = seal_mesh(False)
    wave = Wave()

    def step(t):
        show(t)
        for i, off in enumerate(BASIC_AT):
            u = t - off
            S = (0.30, 0.32, 0.40)[i]
            trail_on = S - 0.1 <= u <= S + 0.1
            if trail_on:
                trail.play("Basic", t, off + S - 0.1, off + S + 0.1)
        if not any(off + (0.30, 0.32, 0.40)[i] - 0.1 <= t <= off + (0.30, 0.32, 0.40)[i] + 0.1 for i, off in enumerate(BASIC_AT)):
            trail.play("Basic", t, 99, 99)
        c = V((0, GY + 3.2, -NEAR + 2.2))
        cuts[0].play(t - BASIC_AT[0], 0.30, at(c) @ rz(0.85), 4.4)
        cuts[1].play(t - BASIC_AT[1], 0.32, at(c) @ rz(-2.25), 4.4, -0.9)
        cuts[2].play(t - BASIC_AT[2], 0.40, at(c) @ yaw(math.pi / 2) @ rz(-0.7), 5.8, 1.2, 0.34)
        for i, off in enumerate(BASIC_AT):
            sh[i].play(t - off, (0.30, 0.32, 0.40)[i], hp, 0.7 if i < 2 else 1.1)
        u = t - BASIC_AT[1]
        v = window(u, 0.30, 0.68, 0.05, 0.18)
        put(rise, frame(V((0, GY + 0.8 + 6.5 * ramp(u, 0.30, 0.55), -NEAR)), UP), 3.2 * v)
        u = t - BASIC_AT[2]
        verdict.play(u, 0.46, V((0, GY + 0.1, -NEAR - 0.4)), 0.5, 11.0)
        v = window(u, 0.40, 0.72, 0.04, 0.16)
        put(seal, at(hp + V((0, 0.3, 0.3))), (1.2 + 1.2 * ramp(u, 0.40, 0.55)) * v)
        wave.play(u, 0.46, V((0, GY + 0.2, -NEAR)), 0.5, 4.0)

    return step


# ============================================================================================ 1 Vanguard Charge
def fx_charge():
    S1, S2 = 0.46, 0.74
    show = dummies((0, -8.4))
    tp = V((0, GY + 3.2, -8.4))
    prow = [seal_mesh(True), seal_mesh(True), seal_mesh(True)]
    big = seal_mesh(True)
    cuts = [Cut(2.4), Cut(2.4)]
    sh1, sh2 = Shards(18, 1.1), Shards(18, 1.0)
    waves = [Wave(SILVER), Wave(AZURE, 0.12), Wave(WHITE, 0.05)]
    drop = [Falling(5.0), Falling(5.0)]
    lines = [(rod(0.05, AZURE if i % 2 else SILVER, 4), rng.uniform(-2.6, 2.6), rng.uniform(0.6, 5.4), rng.random()) for i in range(12)]
    land = feet_seal(4.0)

    def step(t):
        show(t)
        b = forward_body("Charge", t)
        v = window(t, 0.1, S1, 0.07, 0.03)
        form = ramp(t, 0.1, 0.3)
        for i, o in enumerate(prow):  # three shields lock into a wedge ahead of the runner
            k = i - 1
            p = b + V((k * (1.9 + 2.6 * (1 - form)), GY + 3.0, -3.0 + 0.9 * abs(k)))
            put(o, at(p) @ yaw(-k * 0.65), (2.6 if k == 0 else 1.9) * v)
        for o, x, h, born in lines:
            a = 0.18 + born * 0.2
            s = window(t, a, a + 0.22, 0.03, 0.12)
            put(o, along(V((x, GY + h, b.z + 2.0 + 3 * born)), V((0, 0, 1))), s, 3.5 * s, s)
        v = window(t, S1 - 0.02, S1 + 0.34, 0.03, 0.18)
        put(big, at(tp + V((0, 0.2, 0.9 - 1.6 * ramp(t, S1, S1 + 0.2)))), (1.8 + 1.4 * ramp(t, S1, S1 + 0.14)) * v)
        sh1.play(t, S1, tp, 1.0)
        waves[0].play(t, S1, V((0, GY + 0.2, -8.4)), 0.6, 4.5)
        c = tp + V((0, 0, 1.2))
        cuts[0].play(t, S2, at(c) @ rz(0.8), 4.4)
        cuts[1].play(t, S2 + 0.07, at(c) @ rz(-0.8), 4.4, -0.9)
        for i, f in enumerate(drop):  # two swords fall and cross in the target
            side_ = -1 if i == 0 else 1
            f.play(t, S2 + 0.1 + 0.03 * i, V((side_ * 0.35, GY + 0.3, -8.4)), 0.65, 10.0, -side_ * 0.5)
        sh2.play(t, S2 + 0.1, tp, 1.1)
        waves[1].play(t, S2 + 0.1, V((0, GY + 0.24, -8.4)), 0.8, 5.5)
        waves[2].play(t, S2 + 0.16, V((0, GY + 0.28, -8.4)), 0.8, 6.5)
        land(t, S2, 1.6, V((0, GY + 0.14, -8.4)))

    return step


# ============================================================================================ 2 Falling Judgment
def fx_smite():
    S = 0.78
    show = dummies((0, -8.0))
    base = V((0, GY + 0.15, -8.0))
    tp = V((0, GY + 3.0, -8.0))
    great = sword_mesh()
    halos = [ring(0.05, SILVER, False), ring(0.09, AZURE, True), ring(0.03, WHITE, True)]
    orbit = [sword_mesh() for _ in range(6)]
    mark = feet_seal(5.5)
    crown = sigil_mesh()
    waves = [Wave(WHITE, 0.05), Wave(SILVER), Wave(AZURE, 0.14)]
    sh = Shards(30, 1.4)
    cracks = [(rod(0.09, SILVER if i % 2 else AZURE, 4), i / 10 * TAU + rng.uniform(-0.2, 0.2), rng.uniform(3.5, 7)) for i in range(10)]
    trail = Trail()
    L = 11.0

    def step(t):
        show(t)
        trail.play("Smite", t, 0.62, 0.86)
        form = ramp(t, 0.12, 0.55)
        drop = ramp(t, S - 0.13, S)
        drop = drop ** 2
        hang = V((0, GY + 15.0, -8.0))
        tip = hang.lerp(base + V((0, -1.0, 0)), drop)
        v = window(t, 0.12, S + 1.5, 0.06, 0.35)
        grow = L * (0.35 + 0.65 * form) * v
        d = V((0, -1, 0))
        put(great, frame(tip - d * grow, d, V((0, 0, 1))) @ yaw((1 - form) * 6.0), grow, grow, grow)
        mark(t, 0.15, S + 1.2, base)
        cv = window(t, 0.2, S + 0.1, 0.12, 0.1)
        put(crown, at(V((0, GY + 17.0, -8.0))) @ yaw(-t * 1.3), 5.5 * cv, 5.5 * cv, 5.5 * cv)
        for i, o in enumerate(halos):
            r = (3.4 - 0.8 * i) * window(t, 0.22 + 0.06 * i, S, 0.1, 0.06)
            put(o, at(V((0, GY + 13.0 - 2.6 * i, -8.0))) @ yaw(t * (2.5 - 2.2 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        for i, o in enumerate(orbit):
            a = i / 6 * TAU + t * 3.4
            r = 3.0 + 0.6 * bell(t, S, 0.2)
            v2 = window(t, 0.28 + 0.03 * i, S + 0.18, 0.07, 0.1)
            p = V((math.cos(a) * r, GY + 12.2 - 8.0 * ramp(t, S - 0.1, S + 0.05), -8.0 + math.sin(a) * r))
            put(o, frame(p - V((0, 1.1, 0)), V((0, -1, 0)), V((math.cos(a), 0, math.sin(a)))), 2.0 * v2)
        sh.play(t, S, base + V((0, 1.0, 0)), 1.5, 0.75)
        waves[0].play(t, S, base, 0.6, 5.0, 0.35)
        waves[1].play(t, S + 0.05, base + V((0, 0.05, 0)), 0.6, 8.0, 0.45)
        waves[2].play(t, S + 0.12, base + V((0, 0.1, 0)), 0.6, 9.0, 0.5)
        for o, a, ln in cracks:
            k = ramp(t, S, S + 0.12)
            s = window(t, S, S + 0.9, 0.03, 0.35)
            put(o, along(base, V((math.cos(a), 0.03, math.sin(a)))), s, max(0.01, ln * k) * (1 if s > 0 else 0), s)

    return step


# ============================================================================================ 3 Aegis Verdict
def fx_bash():
    S = 0.62
    show = dummies((0, -7.0))
    tp = V((0, GY + 3.2, -7.0))
    front, back = seal_mesh(True), seal_mesh(True)
    ghost = seal_mesh(False)
    hold_ = [sword_mesh() for _ in range(3)]
    halo = ring(0.07, SILVER, True)
    chev = [seal_mesh(False) for _ in range(3)]
    sh = Shards(28, 1.3)
    waves = [Wave(SILVER), Wave(AZURE, 0.14)]
    plates = [(multi([(NAVY, slab([(-0.5, -0.4), (0.5, -0.25), (0.15, 0.55), (-0.35, 0.3)], -0.06, 0.06)),
                      (SILVER, seg((-0.5, -0.4), (0.5, -0.25), 0.09, -0.08, 0.08))]), i / 8 * TAU, rng.uniform(3, 6)) for i in range(8)]
    mark = feet_seal(4.5)

    def step(t):
        show(t)
        for i, o in enumerate(chev):  # the charge: seals stack up on your shield
            v = window(t, 0.14 + 0.1 * i, S, 0.08, 0.05)
            m = mount("Bash", min(t, S), "MountL")
            put(o, at(m.translation + V((0, 0, -0.5 - 0.5 * i))), (0.9 + 0.55 * i) * v)
        k = ramp(t, S - 0.16, S) ** 2
        v = window(t, S - 0.2, S + 0.3, 0.06, 0.12)
        put(front, at(tp + V((0, 0.3, 6.0 - 5.2 * k))), 3.8 * v)
        put(back, at(tp + V((0, 0.3, -6.0 + 5.2 * k))) @ yaw(math.pi), 3.8 * v)
        v = window(t, S, S + 0.4, 0.02, 0.25)
        put(ghost, at(tp + V((0, 0.3, 0.9))), (4.0 + 3.0 * ramp(t, S, S + 0.3)) * v)
        sh.play(t, S, tp, 1.4, 0.65)
        waves[0].play(t, S, V((0, GY + 0.2, -7.0)), 0.8, 5.5)
        waves[1].play(t, S + 0.08, V((0, GY + 0.25, -7.0)), 0.8, 7.0, 0.5)
        for o, a, r in plates:
            u = (t - (S + 0.22)) / 0.5
            s = 1 - ramp(u, 0.5, 1.0) if 0 <= u <= 1 else 0.0
            d = V((math.cos(a), math.sin(a) * 0.7, rng.random() * 0))
            put(o, at(tp + d * r * 0.7 * sm(u) + V((0, -3 * u * u, 0))) @ rz(a + 4 * u), 1.5 * s)
        # stunned: a halo and three swords hang over the target
        v = window(t, S + 0.15, 2.5, 0.12, 0.3)
        put(halo, at(tp + V((0, 3.7, 0))) @ yaw(t * 2.0), 1.7 * v, 1.0 if v > 0.02 else 0.0, 1.7 * v)
        for i, o in enumerate(hold_):
            a = i / 3 * TAU + t * 2.0
            p = tp + V((math.cos(a) * 1.7, 5.4, math.sin(a) * 1.7))
            put(o, frame(p, V((0, -1, 0)), V((math.cos(a), 0, math.sin(a)))), 1.8 * v)
        mark(t, S, 2.4, V((0, GY + 0.14, -7.0)))

    return step


# ============================================================================================ 4 Halo Reaping
def fx_cleave():
    S1, S2, S3 = 0.42, 0.66, 1.04
    show = dummies((0, -7.0), (7.0, 2.0), (-6.5, 3.5))
    crown = [sword_mesh() for _ in range(10)]
    cuts = [Cut(4.4, 0.2), Cut(4.4, 0.2), Cut(3.0, 0.3), Cut(3.0, 0.3)]
    waves = [Wave(SILVER), Wave(AZURE, 0.12), Wave(WHITE, 0.05)]
    seal = feet_seal(11.0)
    stuck = [Wave(SILVER, 0.14) for _ in range(10)]
    sh = Shards(30, 1.2)
    trail = Trail()

    def step(t):
        show(t)
        trail.play("Cleave", t, 0.3, 1.12)
        spin = math.tau * 2 * sm0((t - 0.30) / 0.46)
        c = FEET + V((0, 2.9, 0))
        for i, o in enumerate(crown):
            a = i / 10 * TAU + spin * 0.8 + t * 2.0
            born = 0.16 + 0.015 * i
            out = ramp(t, S3 - 0.02, S3 + 0.18)
            r = 2.6 + 1.4 * ramp(t, S1, S1 + 0.12) + 1.4 * ramp(t, S2, S2 + 0.12) + 5.2 * out
            v = window(t, born, S3 + 0.85, 0.08, 0.3)
            radial = V((math.cos(a), 0, math.sin(a)))
            tangent = V((-math.sin(a), 0, math.cos(a)))
            dive = ramp(t, S3 + 0.12, S3 + 0.3)
            d = tangent.lerp(radial, ramp(t, S3 - 0.1, S3 + 0.05)).lerp(V((0, -1, 0)), dive).normalized()
            h = 2.9 + 0.35 * math.sin(a * 2) * (1 - out) + 2.2 * math.sin(math.pi * min(1.0, out)) * 0.9 - 1.1 * dive
            p = FEET + radial * r + V((0, h, 0))
            put(o, frame(p - d * 1.6, d, UP if abs(d.y) < 0.7 else radial), 3.5 * v)
            stuck[i].play(t, S3 + 0.28, FEET + radial * r, 0.3, 2.2, 0.4)
        flat_ = rx(-math.pi / 2)
        cuts[0].play(t, S1, at(c) @ flat_ @ rz(0.0), 5.4, 5.0, 0.26)
        cuts[1].play(t, S1 + 0.05, at(c + V((0, -0.5, 0))) @ flat_ @ rz(math.pi), 5.0, 5.0, 0.24)
        cuts[2].play(t, S2, at(c + V((0, 0.4, 0))) @ flat_ @ rz(1.8), 7.4, -5.0, 0.28)
        cuts[3].play(t, S2 + 0.05, at(c) @ flat_ @ rz(-1.4), 7.0, -5.0, 0.26)
        waves[0].play(t, S1, FEET, 1.0, 5.5)
        waves[1].play(t, S2, FEET + V((0, 0.05, 0)), 1.5, 8.0)
        waves[2].play(t, S3, FEET + V((0, 0.1, 0)), 2.0, 11.0, 0.5)
        sh.play(t, S3, FEET + V((0, 3.0, 0)), 2.0, 0.6)
        seal(t, S3, 2.2)

    return step


# ============================================================================================ 5 Sword Court
def fx_court():
    beats = [0.50, 0.66, 0.82, 0.98]
    FIN = 1.32
    show = dummies((0, -6.0), (-4.5, -9.0), (4.8, -10.0))
    rows = []
    for r_i, (r, n, length) in enumerate(((4.0, 3, 3.6), (7.0, 4, 4.2), (10.0, 5, 4.8), (13.0, 6, 5.4))):
        for j in range(n):
            a = math.radians(-42 + 84 * (j / (n - 1)))
            p = V((math.sin(a) * r, GY + 0.12, -math.cos(a) * r))
            rows.append((beats[r_i] + 0.012 * j, Falling(length), p, math.sin(a) * 0.12, a))
    arcs = []
    for r in (4.0, 7.0, 10.0, 13.0):
        arcs.append([(rod(0.07, SILVER, 4), r, j) for j in range(8)])
    rays = [(rod(0.08, AZURE, 4), math.radians(a)) for a in (-45, -22.5, 0, 22.5, 45)]
    judge = Falling(9.0)
    seal = feet_seal(4.0)
    waves = [Wave(SILVER) for _ in range(3)]
    sh = [Shards(12, 1.0) for _ in range(4)]
    trail = Trail()

    def arc_pt(r, a):
        return V((math.sin(a) * r, GY + 0.16, -math.cos(a) * r))

    def step(t):
        show(t)
        trail.play("Court", t, 1.2, 1.42)
        seal(t, beats[0], 2.4, V((0, GY + 0.14, -2.4)))
        for born, f, p, tilt, a in rows:
            f.play(t, born, p, (FIN + 0.55) - born, 11.0, tilt, a)
        for i, row in enumerate(arcs):
            for o, r, j in row:
                a0, a1 = math.radians(-45 + 90 * j / 8), math.radians(-45 + 90 * (j + 1) / 8)
                p0, p1 = arc_pt(r, a0), arc_pt(r, a1)
                s = window(t, beats[i] + 0.012 * j, FIN + 0.6, 0.04, 0.25)
                put(o, along(p0, p1 - p0), s, (p1 - p0).length if s > 0 else 0.0, s)
        for o, a in rays:
            k = ramp(t, beats[0], beats[3] + 0.05)
            s = window(t, beats[0], FIN + 0.6, 0.04, 0.25) * (1 + 1.6 * bell(t, FIN, 0.09))
            put(o, along(arc_pt(1.5, a), arc_pt(13.5, a) - arc_pt(1.5, a)), s, 12.0 * k if s > 0 else 0.0, s)
        for i in range(4):
            sh[i].play(t, beats[i], arc_pt((4, 7, 10, 13)[i], 0.0) + V((0, 1.0, 0)), 1.1)
        judge.play(t, FIN, V((0, GY + 0.1, -9.0)), 0.85, 16.0)
        waves[0].play(t, FIN, V((0, GY + 0.2, -9.0)), 1.0, 8.0, 0.5)
        waves[1].play(t, FIN + 0.07, V((0, GY + 0.22, -9.0)), 1.0, 11.0, 0.55)
        waves[2].play(t, beats[0], V((0, GY + 0.2, -2.4)), 0.5, 3.5)

    return step


# ============================================================================================ 6 Heaven's Tribunal
def fx_tribunal():
    S1, S2, S3 = 0.92, 1.18, 1.44
    show = dummies((0, -7.5), (7.5, -3.0), (-7.0, -4.5), (4.5, 6.0))
    judge = Arbiter()
    outer = [Falling(5.2) for _ in range(8)]
    inner = [Falling(3.8) for _ in range(5)]
    seal = feet_seal(11.0)
    seal2 = feet_seal(5.5)
    waves = [Wave(WHITE, 0.04), Wave(SILVER), Wave(AZURE, 0.12), Wave(SILVER)]
    sh = Shards(36, 1.6)
    cracks = [(rod(0.11, SILVER if i % 2 else AZURE, 4), i / 14 * TAU + rng.uniform(-0.15, 0.15), rng.uniform(5, 10.5)) for i in range(14)]
    point = V((0, GY + 0.1, -3.6))

    def step(t):
        show(t)
        rise = ramp(t, 0.12, 0.55)
        vis = window(t, 0.12, 2.75, 0.2, 0.5)
        M = at(V((0, GY + 10.8 + 2.8 * rise - 4.4 * (1 - rise), 5.0)))
        raise_ = 0.3 + 2.75 * ramp(t, 0.3, 0.72) - 2.55 * ramp(t, S1 - 0.14, S1) + 0.35 * ramp(t, 1.7, 2.4)
        lean = rx(-0.28 * bell(t, S1 + 0.1, 0.3) * 1.0)

        def free(sw, v):
            if t < S1 - 0.14:
                shR = M @ V((2.7, -0.2, 0))
                AR = Matrix.Translation(shR) @ rx(raise_) @ Matrix.Scale(1.3, 4)
                hand = AR @ V((0, -2.5, 0))
                d = AR.to_3x3() @ V((0, -0.35, -1.0))
                put(sw, frame(hand, d, V((1, 0, 0))), SWORD_LEN * v * 1.5, SWORD_LEN * v * 1.5, SWORD_LEN * v)
            else:  # the sentence: the sword leaves the hand and drives into the ground
                k = ramp(t, S1 - 0.14, S1) ** 1.5
                start = M @ V((1.2, 4.0, -1.0))
                end = point + V((0, -1.0, 0))
                tip = start.lerp(end, k)
                d = V((0, -1, 0))
                ln = 12.5 * v
                put(sw, frame(tip - d * ln, d, V((0, 0, 1))), ln, ln, ln)

        judge.play(M @ lean, vis, 0.9 * bell(t, S1 + 0.06, 0.18) + 0.5 * (1 - rise), raise_, 0.0, 1.3, None, free)
        seal(t, S1, 2.7)
        seal2(t, 0.3, S1 + 0.1, point)
        waves[0].play(t, S1, FEET, 1.0, 6.0, 0.35)
        waves[1].play(t, S1 + 0.05, FEET + V((0, 0.05, 0)), 1.0, 11.0, 0.5)
        waves[2].play(t, S2, FEET + V((0, 0.1, 0)), 3.0, 11.0, 0.5)
        waves[3].play(t, S3, FEET + V((0, 0.15, 0)), 1.0, 7.0, 0.45)
        sh.play(t, S1, point + V((0, 1.0, 0)), 2.0, 0.8)
        for i, f in enumerate(outer):
            a = i / 8 * TAU + TAU / 16
            f.play(t, S2 + 0.012 * i, V((math.cos(a) * 9.0, GY + 0.12, math.sin(a) * 9.0)), 1.1, 13.0, math.cos(a) * 0.14, a)
        for i, f in enumerate(inner):
            a = i / 5 * TAU
            f.play(t, S3 + 0.014 * i, V((math.cos(a) * 5.0, GY + 0.12, math.sin(a) * 5.0)), 0.85, 11.0, math.cos(a) * 0.14, a)
        for o, a, ln in cracks:
            k = ramp(t, S1, S1 + 0.16)
            s = window(t, S1, S1 + 1.3, 0.03, 0.4) * (1 + 0.9 * bell(t, S2, 0.07) + 0.9 * bell(t, S3, 0.07))
            put(o, along(FEET, V((math.cos(a), 0.01, math.sin(a)))), s, ln * k if s > 0 else 0.0, s)

    return step


# ============================================================================================ 7 Aegis Formation (buff)
def fx_formation():
    S = 0.45
    plates = [seal_mesh(True) for _ in range(6)]
    seal = feet_seal(4.4)
    wave = Wave(SILVER)
    em = emblem("shield")

    def step(t):
        for i, o in enumerate(plates):
            born = 0.14 + 0.04 * i
            a = i / 6 * TAU + 1.6 * t + (1 - ramp(t, born, S)) * 2.0
            r = 5.4 - 2.2 * ramp(t, born, S)
            v = window(t, born, 2.7, 0.1, 0.35)
            h = 0.4 + 2.5 * ramp(t, born, S) + 0.12 * math.sin(t * 4 + i)
            p = FEET + V((math.cos(a) * r, h, math.sin(a) * r))
            put(o, at(p) @ yaw(math.pi / 2 - a), 1.55 * v * (1 + 0.25 * bell(t, S, 0.08)))
        seal(t, S, 2.6)
        wave.play(t, S, FEET + V((0, 0.05, 0)), 1.0, 6.0, 0.45)
        em(t, S, 2.8)

    return step


# ============================================================================================ 8 Blade Oath (buff)
def fx_oath():
    S1, S2 = 0.40, 0.68
    sh1, sh2 = Shards(10, 0.6), Shards(14, 0.7)
    clang = [seal_mesh(False), seal_mesh(False)]
    guard = [Falling(4.2) for _ in range(4)]
    halo = [ring(0.06, SILVER, False), ring(0.1, AZURE, True)]
    seal = feet_seal(3.8)
    waves = [Wave(SILVER), Wave(WHITE, 0.05)]
    em = emblem("oath")

    def step(t):
        for i, (S, sh) in enumerate(((S1, sh1), (S2, sh2))):
            p = mount("Oath", S, "MountL").translation + V((0, 0.4, -0.3))
            sh.play(t, S, p, 0.6, 0.4)
            v = window(t, S, S + 0.24, 0.02, 0.16)
            put(clang[i], at(p + V((0, 0, -0.4))), (0.8 + (1.2 + 0.6 * i) * ramp(t, S, S + 0.2)) * v)
        waves[0].play(t, S1, FEET, 0.6, 3.5)
        waves[1].play(t, S2, FEET + V((0, 0.05, 0)), 0.8, 5.0)
        for i, f in enumerate(guard):
            a = i / 4 * TAU + TAU / 8
            f.play(t, S2 + 0.12 + 0.05 * i, V((math.cos(a) * 3.8, GY + 0.12, math.sin(a) * 3.8)), 1.9, 9.0, 0.0, a)
        v = window(t, S2 + 0.3, 2.7, 0.14, 0.35)
        for i, o in enumerate(halo):  # the oath ring ties the four swords together
            r = (3.8 - 0.5 * i) * v
            put(o, at(FEET + V((0, 0.5 + 0.5 * i, 0))) @ yaw(t * (1.1 - 2.4 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        seal(t, S2, 2.7)
        em(t, S2, 2.85)

    return step


# ============================================================================================ 9 Chalice of Mercy (heal buff)
def fx_grace():
    S = 0.70
    crown = [ring(0.08, SILVER, False), ring(0.05, WHITE, True)]
    jewels = [diamond(0.2, 0.9, 0.12, WHITE if i % 2 else AZURE) for i in range(8)]
    pours = [(rod(0.05, AZURE if i % 2 else WHITE, 4), i / 10 * TAU + rng.uniform(-0.2, 0.2), rng.uniform(1.4, 2.4), rng.random()) for i in range(10)]
    crosses = [(multi([(WHITE if i % 2 else AZURE, seg((-0.3, 0.0), (0.3, 0.0), 0.15, -0.03, 0.03)),
                       (WHITE if i % 2 else AZURE, seg((0.0, -0.3), (0.0, 0.3), 0.15, -0.03, 0.03))]),
                rng.random() * TAU, rng.uniform(1.3, 3.4), rng.random()) for i in range(14)]
    climb = [ring(0.05, AZURE if i % 2 else SILVER, True) for i in range(3)]
    seal = feet_seal(5.0)
    wave = Wave(SILVER)
    em = emblem("mercy")

    def step(t):
        down = ramp(t, 0.16, S) ** 1.6
        h = 8.6 - 8.3 * down
        v = window(t, 0.12, S + 0.2, 0.12, 0.16)
        for i, o in enumerate(crown):
            r = (2.5 - 0.35 * i) * v
            put(o, at(FEET + V((0, h + 0.15 * i, 0))) @ yaw(t * (1.8 - 3.6 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        for i, o in enumerate(jewels):
            a = i / 8 * TAU + 1.8 * t
            put(o, at(FEET + V((math.cos(a) * 2.5 * v, h + 0.45, math.sin(a) * 2.5 * v))), v)
        for o, a, r, born in pours:  # light poured down along the body
            a0 = 0.3 + born * 0.35
            u = (t - a0) / 0.45
            k = math.sin(math.pi * u) if 0 <= u <= 1 else 0.0
            put(o, along(FEET + V((math.cos(a) * r, 6.8 - 5.4 * max(0.0, min(1.0, u)), math.sin(a) * r)), UP), k, 1.8 * k, k)
        for i, o in enumerate(climb):  # rings climbing the body = healing
            u = (t - S - 0.24 * i) / 0.8
            r = 2.4 * math.sin(math.pi * u) ** 0.4 if 0 <= u <= 1 else 0.0
            put(o, at(FEET + V((0, 0.2 + 6.0 * max(0.0, min(1.0, u)), 0))), r, 1.0 if r > 0.02 else 0.0, r)
        for o, a, r, born in crosses:
            a0 = S + born * 1.4
            u = (t - a0) / 0.9
            k = math.sin(math.pi * u) if 0 <= u <= 1 else 0.0
            put(o, at(FEET + V((math.cos(a) * r, 0.4 + 4.6 * max(0.0, u), math.sin(a) * r))), k)
        seal(t, S, 2.8)
        wave.play(t, S, FEET + V((0, 0.05, 0)), 1.0, 7.5, 0.6)
        em(t, S + 0.1, 2.95)

    return step


# ============================================================================================ 10 Sanctuary
def fx_sanctuary():
    S = 0.30
    judge = Arbiter(shield=True)
    dome = [seal_mesh(False) for _ in range(6)]
    seal = feet_seal(6.0)
    waves = [Wave(SILVER), Wave(AZURE, 0.12)]
    rings = [ring(0.035, AZURE, True)]
    sh = Shards(16, 0.9)
    plant = Falling(5.0)
    glintw = [Wave(WHITE, 0.03) for _ in range(3)]

    def step(t):
        rise = ramp(t, 0.1, 0.34)
        vis = window(t, 0.1, 2.95, 0.12, 0.35)
        M = at(V((0, GY + 5.6 + 3.0 * rise, 3.6)))
        shield_at = V((0, GY + 3.9 - 3.0 * (1 - rise), -3.4))

        def free(sw, v):  # the sword stands point-down behind the shield
            ln = 7.0 * v
            put(sw, frame(V((3.4, GY + ln - 0.8, 0.2)), V((0, -1, 0)), V((0, 0, 1))), ln, ln, ln)

        judge.play(M @ rx(-0.16), vis, 0.6 * (1 - rise), 0.9, 0.35, 1.15, shield_at, free)
        for i, o in enumerate(dome):
            a = i / 6 * TAU + 0.5 * t
            born = S + 0.03 * i
            v = window(t, born, 2.9, 0.1, 0.3)
            h = 2.4 + 0.2 * math.sin(t * 2.5 + i)
            p = FEET + V((math.cos(a) * 5.6, h, math.sin(a) * 5.6))
            put(o, at(p) @ yaw(math.pi / 2 - a) @ rx(-0.12), 1.9 * v * (1 + 0.3 * bell(t, born + 0.08, 0.07)))
        for i, o in enumerate(rings):
            r = 5.6 * window(t, S, 2.9, 0.15, 0.3)
            put(o, at(FEET + V((0, 4.4, 0))) @ yaw(t * (0.8 - 1.6 * i)), r, 1.0 if r > 0.02 else 0.0, r)
        seal(t, S, 2.9)
        waves[0].play(t, S, FEET + V((0, 0.05, 0)), 1.0, 7.0)
        waves[1].play(t, S + 0.1, FEET + V((0, 0.1, 0)), 1.0, 8.0, 0.55)
        for i, w in enumerate(glintw):
            w.play(t, 0.9 + 0.65 * i, FEET + V((0, 0.2, 0)), 1.0, 5.8, 0.6)
        sh.play(t, S, V((0, GY + 0.5, -3.4)), 1.0)

    return step


# ============================================================================================ 11 Rampart Step
def fx_wingstep():
    wall = [seal_mesh(True) for _ in range(3)]
    mark = feet_seal(3.4)
    waves = [Wave(SILVER), Wave(AZURE, 0.12)]
    lines = [(rod(0.05, AZURE if i % 2 else SILVER, 4), rng.uniform(-2.2, 2.2), rng.uniform(0.5, 4.6), rng.random()) for i in range(9)]
    puffs = [Shards(8, 0.7), Shards(8, 0.7), Shards(8, 0.7)]
    land = Shards(10, 0.8)

    def step(t):
        for i, o in enumerate(wall):
            k = (0, -1, 1)[i]
            hit = 0.18 + 0.045 * i
            drop = ramp(t, hit - 0.12, hit) ** 2
            v = window(t, hit - 0.12, 1.45, 0.05, 0.3)
            size = (3.3 if k == 0 else 2.7)
            p = V((k * 3.7, GY + size * 0.92 + 7.0 * (1 - drop), -0.9 + 0.9 * abs(k)))
            put(o, at(p) @ yaw(-k * 0.5), size * v * (1 + 0.15 * bell(t, hit + 0.04, 0.05)))
            puffs[i].play(t, hit, V((p.x, GY + 0.3, p.z)), 0.7, 0.4)
        mark(t, 0.18, 1.3, FEET)
        waves[0].play(t, 0.18, FEET + V((0, 0.05, 0)), 0.8, 6.0)
        waves[1].play(t, 0.52, V((0, GY + 0.2, 6.0)), 0.6, 4.0)
        land.play(t, 0.52, V((0, GY + 0.4, 6.0)), 0.8)
        for o, x, h, born in lines:  # the path of the hop
            a = 0.12 + born * 0.2
            k = window(t, a, a + 0.3, 0.03, 0.18)
            put(o, along(V((x, GY + h, 0.6 + 4.0 * born)), V((0, 0, 1))), k, 2.8 * k, k)

    return step


# ============================================================================================ build
FX = {"Charge": fx_charge, "Smite": fx_smite, "Bash": fx_bash, "Cleave": fx_cleave, "Court": fx_court, "Tribunal": fx_tribunal,
      "Formation": fx_formation, "Oath": fx_oath, "Grace": fx_grace, "Sanctuary": fx_sanctuary, "Wingstep": fx_wingstep, "Basic": fx_basic}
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
    bl_label = "Sword + shield: Heavenly Judge"
    bl_idname = "SWJ_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SwsJudge"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Charge", "Formation", "Sanctuary"):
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
