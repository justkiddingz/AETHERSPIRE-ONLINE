"""Galewind SPEAR skill moves (user 2026-12-05: "start the animation of every skill in Blender", roster = docs/claude-memory/project-spear-skill-roster.md).
Reuses the rig / IK / preview of spear_anim_common.py (the basic combo's stance GUARD is re-solved here). Every move STARTS and ENDS on the guard stance.
Timing standard (same as the dagger / S&S sets): prep ~50 % | release ~10 % | recovery ~40 %, Strike = end of prep. Multi-hit moves list every hit in `strikes`.
  1 SpearLunge   0.8 | 2 SpearCyclone 1.5 | 3 SpearPin 1.5 | 4 SpearGale 1.3 | 5 SpearFlurry 1.6 | 6 SpearSkyfall 1.8
  7 SpearKeen 1.2 | 8 SpearTailwind 1.0 | 9 SpearStorm 1.5 | 10 SpearVault 0.9 | 11 SpearWall 1.4
Movement that is NOT in the pose keys is exported as curves (Travel / Lift / Spin) and finished in code (SwordMoves):
  SpearLunge  Travel ~ dash to the target (range 30, nominal 5.5 = the preview dummy's distance) | SpearSkyfall Travel + Lift = leap at the target (range 30)
  SpearCyclone = spear twirl over the head (no body spin) | SpearVault Lift 2.2, direction = the WASD key held (15 studs in code) | SpearWall: pose key t = 0.3 .. 1.0 spins, HELD 4 s in code
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/spear_skills.py", encoding="utf-8").read())
Output: scene "SpearSkills" (every move back to back, tip trails, HIT markers), Assets/Blender/SpearSkills/spear_skills_moves.lua
"""
import math
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "spear_anim_common.py"), encoding="utf-8").read())

EDGE = (1, 0, 0)
SIDE_EDGE = (0, 1, 0)
GUARD = {"root": ((0, 0, 0), (0, -10, 0)), "waist": (-4, -28, 0),
         "spear": ((0.62, -0.38, 0.05), (-0.18, 0.16, -1.0), EDGE)}
warnings.clear()
STANCE_SOLVED = solve_spear_key(dict(GUARD, t=0), "Stance")
SPEAR_STANCE_KEY = dict(STANCE_SOLVED)
for _j, _m in SPEAR_LEGS_REST.items():
    SPEAR_STANCE_KEY[_j] = _m.copy()
ST = {"t": 0.0, "fk": SPEAR_STANCE_KEY}


def END(t):
    return {"t": t, "ease": "inout", "fk": SPEAR_STANCE_KEY}


def SK(t, ease, rp, rr, wa, rf, lf, grip, head, edge=EDGE, slide=None, rpole=None, lpole=None):
    d = {"t": t, "ease": ease, "root": (rp, rr), "waist": wa, "rf": rf, "lf": lf, "spear": (grip, head, edge)}
    if slide is not None:
        d["slide"] = slide
    if rpole:
        d["rpole"] = rpole
    if lpole:
        d["lpole"] = lpole
    return d


# reusable body poses (character space, bladed guard: left side forward)
RF_W, LF_W = (0.5, 0.55, -40, 0), (-0.4, -0.45, -5, 0)       # wide crouch feet
RF_L, LF_L = (0.5, 0.9, -40, 0), (-0.35, -1.35, 0, 0)        # long lunge feet
DRAW = ((0.95, -0.35, 1.0), (-0.2, 0.05, -1.0))               # spear drawn far back at the hip
LUNGE = ((0.3, -0.25, -1.05), (-0.03, 0.02, -1.0))            # spear driven out

SPECS = {}


def add(spec):
    SPECS[spec.name] = spec


# ---------------------------------------------------------------------------------------------------------------- 1 GALE LUNGE
# v2 (user 2026-12-05: "dash faster, copy the dagger's speed"): same dash curve as DaggerStab: starts at 0.04, full reach at 0.28, strike 0.28
add(MoveSpec(
    name="SpearLunge", scene="SpearSkills", end=0.7, strikes=(0.28,), title="spear_skills.py - S1 Gale Lunge (fast dash, single)",
    travel=[(0.0, 0), (0.04, 0.6), (0.28, 5.5), (0.7, 5.5)],
    keys=[ST,
          SK(0.04, "out", (0.1, -0.6, 0.3), (4, -45, 0), (4, -25, 0), RF_W, LF_W, DRAW[0], DRAW[1], rpole=(1, -0.5, 0.6)),
          SK(0.16, "linear", (0.0, -0.85, -0.25), (-20, -38, 0), (-6, -22, 0), (0.45, 0.55, -35, 0.55), (-0.35, -0.95, 0, 0.0),
             (0.7, -0.3, 0.2), (-0.1, 0.08, -1.0)),
          SK(0.28, "in", (0, -0.75, -0.6), (-14, -40, 0), (-10, -20, 0), RF_L, LF_L, LUNGE[0], LUNGE[1]),
          SK(0.46, "out", (0, -0.75, -0.6), (-14, -40, 0), (-10, -20, 0), RF_L, LF_L, (0.3, -0.25, -1.1), LUNGE[1]),
          END(0.7)]))

# ---------------------------------------------------------------------------------------------------------------- 2 CYCLONE SWEEP
# v2 (user 2026-12-05: "no body spin - twirl the spear over the head instead"): the body stays planted, the spear is raised flat above the head
# and spun like a rotor 3 times (one turn = one hit). Both hands stay close together on the shaft so they stay within reach while it turns.
import math as _m
_RF_T, _LF_T = (0.36, 0.0, -20, 0), (-0.36, -0.1, -5, 0)       # standing tall, feet a little apart (hands as high as the arms reach)
_cy = [ST,
       SK(0.25, "out", (0.0, 0.0, 0.05), (6, -30, 0), (12, -18, 0), _RF_T, _LF_T, (0.2, 1.8, 0.15), (1.0, 0.4, 0.0), SIDE_EDGE, slide=0.3)]
_N = 24                       # 3 turns x 8 keys, t 0.5 .. 1.1
for _i in range(_N + 1):
    _a = _i / _N * 3 * 2 * _m.pi
    _cy.append(SK(0.5 + _i * 0.6 / _N, "linear", (0.0, 0.0, 0.05), (6, -30, 0), (12, -18, 0), _RF_T, _LF_T,
                  (0.2, 1.8, 0.15), (_m.cos(_a), 0.4, -_m.sin(_a)), SIDE_EDGE, slide=0.3))
_cy.append(END(1.5))
add(MoveSpec(
    name="SpearCyclone", scene="SpearSkills", end=1.5, strikes=(0.7, 0.9, 1.1), title="spear_skills.py - A1 Cyclone Sweep (spear twirled over the head, 3 turns)",
    keys=_cy))

# ---------------------------------------------------------------------------------------------------------------- 3 PINNING THRUST (several stabs)
_STAB = ((0.3, 0.35, -1.0), (0.0, -0.22, -1.0))   # v2 (user: stabs were too low): chest height, spear almost level
_UP = ((0.45, 0.8, -0.55), (0.0, -0.3, -1.0))
_pin = [ST,
        SK(0.25, "out", (0.05, -0.15, 0.3), (8, -30, 0), (4, -20, 0), RF_W, LF_W,
           (0.55, 1.15, -0.1), (0.0, -0.8, -1.0), slide=0.9)]
for i, (ts, tu) in enumerate(((0.5, 0.59), (0.68, 0.77), (0.86, 0.95))):
    _pin.append(SK(ts, "in", (0, -0.9, -0.5), (-24, -30, 0), (-12, -18, 0), (0.5, 0.7, -40, 0), (-0.35, -1.1, 0, 0), _STAB[0], _STAB[1], slide=0.8))
    _pin.append(SK(tu, "out", (0.03, -0.45, -0.1), (-12, -30, 0), (-8, -20, 0), RF_W, LF_W, (0.5, 0.95, -0.3), (0.0, -0.3, -1.0), slide=0.9))
_pin += [SK(1.08, "in", (0, -1.0, -0.7), (-30, -26, 0), (-14, -14, 0), (0.5, 0.8, -40, 0), (-0.35, -1.3, 0, 0), (0.28, -0.45, -1.15), (0.0, -0.95, -0.55), slide=0.7),
         SK(1.25, "out", (0, -1.0, -0.7), (-30, -26, 0), (-14, -14, 0), (0.5, 0.8, -40, 0), (-0.35, -1.3, 0, 0), (0.28, -0.48, -1.12), (0.0, -0.95, -0.55), slide=0.7),
         END(1.5)]
add(MoveSpec(name="SpearPin", scene="SpearSkills", end=1.5, strikes=(0.5, 0.68, 0.86, 1.08), title="spear_skills.py - S2 Pinning Thrust (4 stabs)", keys=_pin))

# ---------------------------------------------------------------------------------------------------------------- 4 RAZOR GALE (rapid jabs, spear shadows)
_g = [ST, SK(0.5, "out", (0.1, -0.6, 0.4), (4, -48, 0), (6, -26, 0), RF_W, LF_W, DRAW[0], DRAW[1], rpole=(1, -0.5, 0.6))]
_gs = []
for i in range(6):
    t_out = 0.58 + i * 0.1
    ext = i % 2 == 0
    _g.append(SK(t_out, "in", (0, -0.7, -0.45 - 0.03 * i), (-10, -40 + (4 if ext else -4), 0), (-8, -20 + (6 if ext else -6), 0), RF_L, LF_L,
                 (0.3 + (0.05 if ext else -0.05), -0.2 + (0.05 if ext else -0.04), -1.05 - 0.02 * i), LUNGE[1]))
    _gs.append(round(t_out, 3))
    if i < 5:
        _g.append(SK(t_out + 0.05, "out", (0.02, -0.55, -0.1), (-4, -44, 0), (0, -24, 0), RF_W, LF_W, (0.65, -0.3, -0.25), (-0.15, 0.1, -1.0)))
_g += [SK(1.18, "out", (0, -0.75, -0.6), (-14, -40, 0), (-10, -20, 0), RF_L, LF_L, (0.3, -0.25, -1.12), LUNGE[1]), END(1.5)]
add(MoveSpec(name="SpearGale", scene="SpearSkills", end=1.5, strikes=tuple(_gs), title="spear_skills.py - A2 Razor Gale (6 rapid jabs)", keys=_g))

# ---------------------------------------------------------------------------------------------------------------- 5 RENDING FLURRY (6 stabs, last heavy)
_f = [ST, SK(0.3, "out", (0.08, -1.0, 0.25), (8, -40, 0), (6, -24, 0), (0.55, 0.5, -38, 0), (-0.45, -0.5, -4, 0), (0.8, -0.55, 0.5), (-0.15, 0.05, -1.0), rpole=(1, -0.5, 0.6))]
_fs = []
for i in range(5):
    t_s = 0.5 + i * 0.12
    _f.append(SK(t_s, "in", (0, -1.0, -0.45), (-6, -38, 0), (-6, -22, 0), (0.5, 0.7, -40, 0), (-0.38, -1.0, 0, 0),
                 (0.28 + 0.03 * (i % 2), -0.5, -1.0), (-0.02, 0.02, -1.0)))
    _fs.append(round(t_s, 3))
    _f.append(SK(t_s + 0.06, "out", (0.02, -1.0, -0.15), (-2, -42, 0), (-2, -24, 0), (0.5, 0.6, -40, 0), (-0.4, -0.7, -2, 0),
                 (0.6, -0.5, -0.3), (-0.1, 0.05, -1.0)))
_f += [SK(1.1, "out", (0.1, -1.1, 0.35), (6, -46, 0), (6, -26, 0), (0.55, 0.5, -38, 0), (-0.45, -0.45, -4, 0), (0.95, -0.55, 0.9), (-0.2, 0.05, -1.0)),
       SK(1.22, "in", (0, -1.0, -0.7), (-16, -40, 0), (-12, -20, 0), (0.5, 0.8, -40, 0), (-0.35, -1.3, 0, 0), (0.3, -0.4, -1.15), (-0.02, 0.0, -1.0)),
       SK(1.4, "out", (0, -1.0, -0.7), (-16, -40, 0), (-12, -20, 0), (0.5, 0.8, -40, 0), (-0.35, -1.3, 0, 0), (0.3, -0.42, -1.12), (-0.02, 0.0, -1.0)),
       END(1.6)]
_fs.append(1.22)
add(MoveSpec(name="SpearFlurry", scene="SpearSkills", end=1.6, strikes=tuple(_fs), title="spear_skills.py - S3 Rending Flurry (5 + heavy)", keys=_f))

# ---------------------------------------------------------------------------------------------------------------- 6 SKYFALL (leap at the target, slam)
add(MoveSpec(
    name="SpearSkyfall", scene="SpearSkills", end=1.8, strikes=(0.9,), title="spear_skills.py - A3 Skyfall (leap + slam)",
    travel=[(0.0, 0), (0.3, 0), (0.9, 5.5), (1.8, 5.5)],
    lift=[(0.0, 0), (0.3, 0), (0.42, 0.4), (0.62, 4.4), (0.76, 3.4), (0.9, 0), (1.8, 0)],
    keys=[ST,
          SK(0.3, "out", (0.0, -1.1, 0.3), (22, -30, 0), (10, -16, 0), (0.7, 0.7, -45, 0), (-0.65, -0.5, 0, 0), (0.8, -0.55, 0.3), (0.0, 0.3, -1.0), slide=0.8),
          SK(0.5, "out", (0.0, 0.25, 0.05), (-8, -14, 0), (-4, -8, 0), (0.5, 0.5, -40, 0.9), (-0.5, -0.3, -4, 0.7), (0.6, 0.6, -0.2), (0.0, 0.8, -0.6), slide=0.6),
          SK(0.66, "inout", (0.0, 0.1, 0.0), (6, -12, 0), (4, -8, 0), (0.5, 0.5, -40, 1.0), (-0.5, -0.3, -4, 0.8), (0.55, 0.5, -0.55), (0.1, -0.5, -1.0), slide=0.5),
          SK(0.9, "in", (-0.05, -1.0, -0.8), (34, -10, 0), (14, -6, 0), (0.55, 0.4, -35, 0), (-0.5, -1.0, 8, 0), (0.3, -0.5, -1.2), (0.0, -0.9, -0.9), slide=0.5),
          SK(1.3, "linear", (-0.05, -1.0, -0.77), (33, -10, 0), (13, -6, 0), (0.55, 0.4, -35, 0), (-0.5, -1.0, 8, 0), (0.3, -0.52, -1.18), (0.0, -0.9, -0.9), slide=0.5),
          SK(1.5, "out", (0.0, -0.65, 0.0), (8, -14, 0), (-4, -8, 0), (0.55, 0.5, -38, 0), (-0.5, -0.5, -2, 0), (0.65, -0.3, -0.3), (-0.1, 0.3, -1.0)),
          END(1.8)]))

# ---------------------------------------------------------------------------------------------------------------- 7 KEEN POINT (buff: stroke up the shaft)
add(MoveSpec(
    name="SpearKeen", scene="SpearSkills", end=1.2, strikes=(0.6,), title="spear_skills.py - B1 Keen Point (stroke up the shaft)",
    keys=[ST,
          SK(0.25, "out", (0.04, -0.3, 0.1), (2, -22, 0), (-2, -16, 0), (0.5, 0.5, -35, 0), (-0.45, -0.5, -2, 0), (0.3, -0.1, -0.9), (-0.25, 0.9, -0.3), slide=0.2),
          SK(0.6, "inout", (0.04, -0.3, 0.1), (2, -22, 0), (-2, -16, 0), (0.5, 0.5, -35, 0), (-0.45, -0.5, -2, 0), (0.3, -0.1, -0.9), (-0.25, 0.9, -0.3), slide=1.1),
          SK(0.85, "linear", (0.04, -0.3, 0.1), (2, -22, 0), (-2, -16, 0), (0.5, 0.5, -35, 0), (-0.45, -0.5, -2, 0), (0.3, -0.1, -0.9), (-0.25, 0.9, -0.3), slide=1.1),
          END(1.2)]))

# ---------------------------------------------------------------------------------------------------------------- 8 TAILWIND (buff / party: stomp)
add(MoveSpec(
    name="SpearTailwind", scene="SpearSkills", end=1.0, strikes=(0.5,), title="spear_skills.py - B2 Tailwind (stomp, wind outward)",
    keys=[ST,
          SK(0.25, "out", (0.04, -0.85, 0.2), (4, -24, 0), (2, -16, 0), (0.5, 0.5, -35, 0), (-0.5, -0.4, -4, 0.5), (0.6, -0.7, -0.1), (-0.1, -0.3, -1.0), slide=0.6),
          SK(0.5, "in", (0.0, -0.95, 0.0), (6, -22, 0), (-2, -14, 0), (0.7, 0.45, -35, 0), (-0.7, -0.5, 6, 0), (0.55, -0.55, -0.2), (-0.5, 0.2, -1.0), slide=0.7),
          SK(0.7, "linear", (0.0, -0.95, 0.0), (6, -22, 0), (-2, -14, 0), (0.7, 0.45, -35, 0), (-0.7, -0.5, 6, 0), (0.55, -0.55, -0.2), (-0.5, 0.2, -1.0), slide=0.7),
          END(1.0)]))

# ---------------------------------------------------------------------------------------------------------------- 9 STORM AVATAR (top buff: spear to the sky)
add(MoveSpec(
    name="SpearStorm", scene="SpearSkills", end=1.5, strikes=(0.75,), title="spear_skills.py - B3 Storm Avatar (spear skyward)",
    keys=[ST,
          SK(0.35, "out", (0.04, -0.6, 0.1), (2, -14, 0), (0, -10, 0), (0.5, 0.5, -35, 0), (-0.45, -0.45, -2, 0), (0.45, -0.3, -0.2), (0.0, 1.0, 0.0), slide=0.5),
          SK(0.75, "inout", (0.0, -0.1, 0.1), (14, 0, 0), (6, 0, 0), (0.6, 0.4, -30, 0), (-0.6, -0.4, 10, 0), (0.45, 1.3, -0.15), (0.0, 1.0, 0.0), slide=-0.5),
          SK(1.1, "linear", (0.0, -0.1, 0.1), (14, 0, 0), (6, 0, 0), (0.6, 0.4, -30, 0), (-0.6, -0.4, 10, 0), (0.45, 1.35, -0.15), (0.0, 1.0, 0.0), slide=-0.5),
          END(1.5)]))

# ---------------------------------------------------------------------------------------------------------------- 10 WIND VAULT (defense: pole-vault, direction = WASD in code)
add(MoveSpec(
    name="SpearVault", scene="SpearSkills", end=0.9, strikes=(0.35,), title="spear_skills.py - D1 Wind Vault (pole vault)",
    lift=[(0.0, 0), (0.3, 0), (0.45, 2.2), (0.6, 2.2), (0.75, 0), (0.9, 0)],
    keys=[ST,
          SK(0.2, "out", (0.05, -0.7, 0.2), (4, -20, 0), (2, -14, 0), (0.55, 0.5, -35, 0), (-0.5, -0.45, -4, 0), (0.4, -0.55, -0.9), (0.0, 0.9, 0.6), slide=0.6),
          SK(0.35, "in", (0.04, -0.15, 0.1), (-10, -14, 0), (-4, -8, 0), (0.5, 0.4, -35, 0.8), (-0.5, -0.4, -4, 0.9), (0.4, 0.0, -0.8), (0.1, 0.8, -0.6), slide=0.5),
          SK(0.55, "linear", (0.04, -0.2, 0.1), (-8, -14, 0), (-4, -8, 0), (0.5, 0.4, -35, 1.0), (-0.5, -0.4, -4, 1.0), (0.45, 0.0, -0.7), (0.15, 0.7, -0.7), slide=0.5),
          SK(0.75, "in", (0.04, -0.9, 0.2), (8, -14, 0), (-6, -8, 0), (0.55, 0.5, -38, 0), (-0.55, -0.5, -4, 0), (0.65, -0.4, -0.5), (-0.05, 0.4, -1.0)),
          END(0.9)]))

# ---------------------------------------------------------------------------------------------------------------- 11 GALE WALL (defense: fast spin in front, held 4 s)
_w = [ST, SK(0.3, "out", (0.04, -0.7, 0.15), (2, -14, 0), (-2, -10, 0), (0.55, 0.5, -35, 0), (-0.5, -0.45, -4, 0), (0.15, -0.05, -0.15), (0.0, 0.9, -0.4), SIDE_EDGE, slide=0.4)]
for i in range(15):
    a = i * math.pi / 4
    _w.append(SK(0.35 + i * 0.05, "linear", (0.04, -0.7, 0.15), (2, -14, 0), (-2, -10, 0), (0.55, 0.5, -35, 0), (-0.5, -0.45, -4, 0),
                 (0.15, -0.05, -0.15), (math.sin(a) * 0.9, math.cos(a) * 0.9, -0.4), (0, 0, -1), slide=0.4))
_w += [END(1.4)]
add(MoveSpec(name="SpearWall", scene="SpearSkills", end=1.4, strikes=(0.3,), title="spear_skills.py - D2 Gale Wall (fast spin, held)", keys=_w))

ORDER = ["SpearLunge", "SpearCyclone", "SpearPin", "SpearGale", "SpearFlurry", "SpearSkyfall", "SpearKeen", "SpearTailwind",
         "SpearStorm", "SpearVault", "SpearWall"]


def export_skill(spec, move):
    lines = [f"\t-- ===== generated by Assets/Blender/scripts/spear_skills.py ({spec.title}) ====="]
    lines.append(f"\t{spec.name} = {{")
    lines.append(f"\t\tStrike = {spec.strikes[0] if spec.strikes else 0},")
    if len(spec.strikes) > 1:
        lines.append("\t\tStrikes = { " + ", ".join(str(s) for s in spec.strikes) + " },")
    if spec.travel:
        lines.append(f"\t\tTravel = {lua_curve(spec.travel)}, -- studs forward")
    if spec.lift:
        lines.append(f"\t\tLift = {lua_curve(spec.lift)}, -- studs up")
    if spec.yaw:
        lines.append(f"\t\tSpin = {lua_curve(spec.yaw, 'deg')}, -- body yaw, + = turn left")
    lines.append("\t\tKeys = {")
    for k, ks in zip(move["Keys"], spec.keys):
        head = f"\t\t\t{{ t = {round(k['t'], 3)}"
        if k["ease"]:
            head += f", ease = \"{k['ease']}\""
        head += ", twoHand = 0"
        if "fk" in ks:
            lines.append(head + ", pose = SPEAR_STANCE_LEGS },")
            continue
        body = ", ".join(f"{j} = {lua_cf(k['pose'][j])}" for j in SPEAR_JOINTS if j in k["pose"])
        lines.append(head + ", pose = { " + body + " } },")
    lines.append("\t\t},")
    lines.append("\t},")
    return "\n".join(lines) + "\n"


REACH = 1.22
FIXES = {}


def fit_key(name, i, k):
    """Move the grip (never the spear's direction) until BOTH hands are inside the arm reach, alternating projection onto the two shoulder spheres."""
    if "fk" in k:
        return
    tr = {}
    rp, rr = k["root"]
    tr["Root"] = T(*rp) @ A(*rr)
    tr["Waist"] = A(*k["waist"])
    W = fk(tr)
    rs = (W["UpperTorso"] @ T(0.7, 0.507, 0)).translation
    ls = (W["UpperTorso"] @ T(-0.7, 0.507, 0)).translation
    grip, head, edge = k["spear"]
    slide = k.get("slide", SLIDE)
    moved = 0.0
    for _ in range(60):
        piv = spear_frame(grip, head, edge)
        rt = ((piv @ SPEAR_GRIP.inverted()) @ T(0, 0.113, 0)).translation
        lt = ((piv @ T(0, slide, 0) @ SPEAR_GRIP.inverted()) @ T(0, 0.113, 0)).translation
        dr, dl = rt - rs, lt - ls
        if dr.length <= REACH and dl.length <= REACH:
            break
        sh = Vector((0, 0, 0))
        if dr.length > REACH:
            sh += -dr.normalized() * (dr.length - REACH) * 0.7
        if dl.length > REACH:
            sh += -dl.normalized() * (dl.length - REACH) * 0.7
        grip = (grip[0] + sh.x, grip[1] + sh.y, grip[2] + sh.z)
        moved += sh.length
    if moved > 0.02:
        FIXES[f"{name}[{i}]"] = round(moved, 2)
    k["spear"] = (grip, head, edge)


for _n in ORDER:
    for _i, _k in enumerate(SPECS[_n].keys):
        fit_key(_n, _i, _k)

warn_all = {}
seq, t0, moves = [], 0.0, {}
for name in ORDER:
    spec = SPECS[name]
    warnings.clear()
    mv = build_spear_move(spec)
    warn_all[name] = list(warnings)
    moves[name] = mv
    seq.append((spec, mv, t0))
    t0 += spec.end + 0.4

OUT = os.path.join(REPO, "Assets", "Blender", "SpearSkills")
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "spear_skills_moves.lua"), "w", encoding="utf-8") as fh:
    fh.write(export_stance(STANCE_SOLVED))
    for name in ORDER:
        fh.write(export_skill(SPECS[name], moves[name]))
SEQ_STARTS = {spec.name: st for spec, _, st in seq}
build_spear_preview("SpearSkills", seq, camera=((9.0, 2.0, 4.5), (0.0, -2.5, 2.0), 30), target_dist=7.0)
print("[SPEAR SKILLS] warnings:", {k: v for k, v in warn_all.items() if v} or "none")
print("[SPEAR SKILLS] auto-fitted keys:", FIXES or "none")
print("[SPEAR SKILLS] starts:", {k: round(v, 2) for k, v in SEQ_STARTS.items()})
