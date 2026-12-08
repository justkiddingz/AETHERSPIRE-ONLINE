"""SWORD & SHIELD rework - all 11 skills + the new BASIC 3-hit, style B "fortress of light" (user 2026-12-08 "ทำเลย").
Every skill uses its own PIECE of the fortress. Preview only (nothing goes to the game from here).
  exec(open(r"<repo>/Assets/Blender/scripts/sws_rework_all.py", encoding="utf-8").read())
Scene "Idle_SwsRework", side panel "SwsRework" (N): one Play button per move + 1/3 slow + play all + 2 cameras.
Also writes Assets/Blender/SwsCombo/sws_basic_rework.lua (new SwsSlash1 / SwsSlash2 / SwsBash, same strike times).
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# ============================================================================================ character moves
src = open(os.path.join(SCR, "sws_skills.py"), encoding="utf-8").read()
src = src.replace("SW_SPEC, SW_SEQ, SW_MOVES = run()", "").replace('"SwsCombo", "SwsSkills"', '"SwsCombo", "SwsRework"')
G = {"__name__": "swsall"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
K, KG, T = G["K"], G["KG"], G["T"]
BACK, STEP, PUSH, SH_UP, SH_EDGE = G["BACK"], G["STEP"], G["PUSH"], G["SH_UP"], G["SH_EDGE"]
IDLE = {"t": 0.0, "idle": True}


def END(t):
    return {"t": t, "ease": "inout", "idle": True}


RF1, LF1 = (0.55, 0.55, -45, 0), BACK
G["MOVES_SRC"].update({
    # basic 1: flat sweep at chest height, right -> left
    "SwsSlash1": {"Strike": 0.30, "Keys": [
        IDLE,
        KG(0.17, "out", ((0.10, -0.45, 0.25), (6, -52, 0)), (-5, -32, 0), RF1, LF1, ((0.95, 0.20, 0.05), (0.80, 0.25, 0.55), (-0.6, 0, -1)), neck=(2, 36, 0)),
        KG(0.24, "linear", ((0.12, -0.47, 0.28), (6, -54, 0)), (-5, -32, 0), RF1, LF1, ((0.95, 0.20, 0.12), (0.75, 0.25, 0.62), (-0.6, 0, -1)), neck=(2, 38, 0)),
        KG(0.30, "in", ((-0.05, -0.55, -0.45), (8, 14, 0)), (-6, 10, 0), PUSH, STEP, ((0.20, 0.15, -1.05), (-0.30, 0.05, -1.0), (-1, 0, 0)), neck=(2, -8, 0)),
        KG(0.48, "out", ((-0.05, -0.57, -0.42), (8, 26, 0)), (-6, 18, 0), (0.50, 0.50, -34, 0), STEP, ((-0.30, 0.10, -0.75), (-1.0, 0.05, -0.25), (-0.4, 0, 1)), neck=(2, -16, 0)),
        END(0.82)]},
    # basic 2: backhand that rises from the left hip to over the right shoulder
    "SwsSlash2": {"Strike": 0.32, "Keys": [
        IDLE,
        KG(0.18, "out", ((-0.06, -0.62, -0.20), (12, 24, 0)), (-8, 16, 0), PUSH, STEP, ((-0.20, -0.30, -0.80), (-0.85, -0.45, -0.25), (-1, -0.6, 0)), neck=(4, -14, 0)),
        KG(0.26, "linear", ((-0.08, -0.66, -0.20), (13, 28, 0)), (-9, 18, 0), PUSH, STEP, ((-0.24, -0.34, -0.76), (-0.85, -0.50, -0.15), (-1, -0.6, 0)), neck=(4, -16, 0)),
        KG(0.32, "in", ((-0.02, -0.40, -0.45), (2, -14, 0)), (-2, -10, 0), PUSH, STEP, ((0.55, 0.30, -0.95), (0.15, 0.60, -0.90), (1, 1, 0)), neck=(0, 6, 0)),
        KG(0.50, "out", ((0.02, -0.34, -0.35), (-4, -30, 0)), (0, -20, 0), PUSH, STEP, ((0.85, 0.80, -0.35), (0.50, 1.0, 0.05), (0.6, 0.8, 0.4)), neck=(0, 18, 0)),
        END(0.84)]},
    # basic 3: sink with the sword raised high behind, then the shield drives up and forward
    "SwsBash": {"Strike": 0.40, "Keys": [
        IDLE,
        KG(0.22, "out", ((0.12, -0.80, 0.30), (12, -38, 0)), (-8, -24, 0), (0.55, 0.60, -45, 0), (-0.50, -0.30, -5, 0),
           ((0.75, 0.55, -0.10), (0.15, 0.80, 0.55), (0, -1, 0)), neck=(4, 26, 0), pull=0.12),
        KG(0.34, "inout", ((0.14, -0.90, 0.36), (14, -42, 0)), (-9, -20, 0), (0.55, 0.60, -45, 0), (-0.50, -0.30, -5, 0),
           ((0.90, 0.30, 0.20), (0.15, 0.80, 0.58), (0, -1, 0)), neck=(4, 28, 0), pull=0.14),
        K(0.40, "in", ((-0.04, -0.55, -0.80), (6, -18, 0)), (-4, -14, 0), (0.55, 0.30, -25, 0), (-0.50, -1.30, 6, 0),
          ((0.85, 0.55, 0.05), (0.20, 0.80, 0.55), (0, -1, 0)), ((-0.50, 0.45, -1.90), (0.05, 1.0, -0.12), (1, 0, 0.08)), neck=(2, 4, 0)),
        K(0.58, "linear", ((-0.04, -0.55, -0.76), (6, -18, 0)), (-4, -14, 0), (0.55, 0.30, -25, 0), (-0.50, -1.30, 6, 0),
          ((0.85, 0.55, 0.05), (0.20, 0.80, 0.55), (0, -1, 0)), ((-0.50, 0.45, -1.86), (0.05, 1.0, -0.12), (1, 0, 0.08)), neck=(2, 4, 0)),
        END(0.98)]},
})
# preview only: Hold the Line's pose is held (in game the code holds it 8 s)
_f = G["MOVES_SRC"]["SwsFortress"]["Keys"]
_f[3] = dict(_f[3], t=2.6)
_f[4] = END(2.9)

with contextlib.redirect_stdout(io.StringIO()):
    MOVES = G["build_moves"]()
WARN = list(G["warnings"])
BASIC = ["SwsSlash1", "SwsSlash2", "SwsBash"]
G["COMBO"] = BASIC
with open(os.path.join(REPO, "Assets", "Blender", "SwsCombo", "sws_basic_rework.lua"), "w", encoding="utf-8") as fh:
    fh.write(G["export_moves"](MOVES))

# ============================================================================================ timeline
FPS = G["FPS"]
SKILLS = [  # id, move, label, block seconds
    ("Charge", "SwsCharge", "1 Shield Charge", 2.0), ("Smite", "SwsSmite", "2 Radiant Smite", 2.4), ("Bash", "SwsShieldBash", "3 Shield Bash", 2.8),
    ("Cleave", "SwsCleave", "4 Sanctified Cleave", 2.0), ("Consecrate", "SwsConsecrate", "5 Consecration", 2.6), ("Bastion", "SwsBastion", "6 Bastion Slam", 2.8),
    ("Bulwark", "SwsBulwark", "7 Bulwark Stance", 3.0), ("Oath", "SwsZeal", "8 Steadfast Oath", 3.0), ("Wind", "SwsWind", "9 Second Wind", 3.2),
    ("Hold", "SwsFortress", "10 Hold the Line", 3.2), ("Retreat", "SwsBackstep", "11 Guarded Retreat", 2.0), ("Basic", None, "Basic attack x3", 3.4)]
START, t0 = {}, 0.0
for sid, _, _, dur in SKILLS:
    START[sid] = (t0, dur)
    t0 += dur
TOTAL = t0
BASIC_AT = [0.0, 0.95, 1.95]
keys = []
for sid, move, _, _ in SKILLS:
    uses = [(m, o) for m, o in zip(BASIC, BASIC_AT)] if sid == "Basic" else [(move, 0.0)]
    for m, off in uses:
        for k in MOVES[m]["Keys"]:
            kk = dict(k)
            kk["t"] = round(START[sid][0] + off + k["t"], 4)
            if k["t"] == 0.0 and keys:
                kk["ease"] = "linear"
            keys.append(kk)
SEQ = {"Strike": 0, "Keys": keys}


def sm0(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def body_at(t):  # the movement that lives in game code (dash, spin, leap, hop)
    for sid, (a, dur) in START.items():
        if a <= t < a + dur:
            u = t - a
            if sid == "Charge":
                return T(0, 0, -5.5 * sm0((u - 0.16) / 0.24))
            if sid == "Cleave":
                return Matrix.Rotation(math.tau * sm0((u - 0.46) / 0.3), 4, "Y")
            if sid == "Bastion" and 0.3 < u < 0.8:
                return T(0, 3.5 * math.sin(math.pi * (u - 0.3) / 0.5) ** 0.8, 0)
            if sid == "Retreat":
                lift = 1.2 * math.sin(math.pi * (u - 0.12) / 0.24) if 0.12 < u < 0.36 else 0.0
                return T(0, lift, 5.0 * sm0((u - 0.12) / 0.24))
    return Matrix.Identity(4)


_orig_world = G["idle_world_at"]


def world(spec_, seq_, t):
    B = body_at(t)
    return {k: B @ m for k, m in _orig_world(spec_, seq_, t).items()}


G["idle_world_at"] = world
spec = G["IdleSpec"]("SwsRework", "Sword + shield rework", TOTAL, 1, G["sws_pose"],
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

helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
exec(helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")])
DEEP = mat("SWR_Deep", (0.13, 0.06, 0.004), 1.0)
GREEN = mat("SWR_Gold", (0.85, 0.40, 0.02), 1.2)
MINT = mat("SWR_Pale", (1.0, 0.72, 0.20), 1.7)
WHITE = mat("SWR_White", (1.0, 0.94, 0.72), 2.8)
GOLD, PALE = GREEN, MINT
AMBER = mat("SWR_Amber", (1.0, 0.16, 0.01), 2.0)
SILVER = mat("SWR_Silver", (0.62, 0.74, 0.95), 1.6)

UP = V((0, 1, 0))
FW = V((0, 0, -1))
TARGET = 6.0
FEET = V((0.0, GY + 0.12, 0.0))
FLOORM = Matrix.Rotation(-math.pi / 2, 4, "X")  # XY shape laid on the ground, +y = forward


def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def flat_shape(pts, m, th):
    bm = bmesh.new()
    prism(bm, [(x, y, 0) for x, y in pts], th)
    return obj(bm, m)


def box(x0, y0, x1, y1, m, th):
    return flat_shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], m, th)


def group(parts, M, s, sy=None, sz=None):
    for p in parts:
        put(p, M, s, sy, sz)


# ------------------------------------------------------------------ pieces of the fortress (base at y 0, facing +-Z)
CREN = [(-1.7, 0), (1.7, 0), (1.7, 4.2), (1.0, 4.2), (1.0, 3.6), (0.35, 3.6), (0.35, 4.2), (-0.35, 4.2), (-0.35, 3.6), (-1.0, 3.6), (-1.0, 4.2), (-1.7, 4.2)]


def wall():  # solid panel (only for short moments)
    return [flat_shape(CREN, DEEP, 0.2), box(-1.7, 0, 1.7, 0.35, GOLD, 0.36), box(-1.7, 3.05, 1.7, 3.35, PALE, 0.36),
            box(-0.18, 0.8, 0.18, 2.7, WHITE, 0.34), box(-0.75, 1.9, 0.75, 2.2, WHITE, 0.34)]


def wall_frame(m=None):  # see-through version for anything that stays
    m = m or GOLD
    bm = bmesh.new()
    for i in range(len(CREN)):
        a, b = V((*CREN[i], 0)), V((*CREN[(i + 1) % len(CREN)], 0))
        c = V((0, 2.1, 0))
        prism(bm, [a, b, c + (b - c) * 0.9, c + (a - c) * 0.9], 0.18)
    return [obj(bm, m), box(-0.12, 1.0, 0.12, 2.7, PALE, 0.2), box(-0.6, 2.0, 0.6, 2.22, PALE, 0.2)]


def gate():  # two posts + arch + portcullis, 5 wide
    arch = bmesh.new()
    for i in range(10):
        a, b = math.pi * i / 10, math.pi * (i + 1) / 10
        prism(arch, [(math.cos(j) * r, 3.4 + math.sin(j) * r * 0.75, 0) for j, r in ((a, 2.5), (b, 2.5), (b, 1.9), (a, 1.9))], 0.5)
    parts = [box(-2.5, 0, -1.9, 3.4, GOLD, 0.55), box(1.9, 0, 2.5, 3.4, GOLD, 0.55), obj(arch, PALE)]
    parts += [box(x - 0.09, 0.2, x + 0.09, 4.4, DEEP, 0.2) for x in (-1.2, -0.4, 0.4, 1.2)]
    parts += [box(-1.9, y, 1.9, y + 0.16, GOLD, 0.24) for y in (1.1, 2.5)]
    parts += [flat_shape([(-0.45, 4.9), (0.45, 4.9), (0, 5.9)], WHITE, 0.3)]
    return parts


def merlon():  # one battlement tooth for the spinning row
    return [flat_shape([(-0.9, 0), (0.9, 0), (0.9, 1.5), (0.45, 1.5), (0.45, 1.0), (-0.45, 1.0), (-0.45, 1.5), (-0.9, 1.5)], GOLD, 0.28),
            box(-0.9, 0.3, 0.9, 0.55, WHITE, 0.34)]


def tile_cross():  # floor tile with a cross, XY (lay it with FLOORM)
    return [flat_shape([(-0.9, 0), (0, -0.9), (0.9, 0), (0, 0.9)], DEEP, 0.05), box(-0.12, -0.65, 0.12, 0.65, MINT, 0.1), box(-0.45, 0.08, 0.45, 0.3, MINT, 0.1)]


def cross_floor(m1=None, m2=None):
    return [flat_shape([(-0.45, -2.2), (0.45, -2.2), (0.2, 4.0), (-0.2, 4.0)], m1 or PALE, 0.05),
            flat_shape([(-2.6, 0.8), (2.6, 0.8), (2.6, 1.35), (-2.6, 1.35)], m2 or WHITE, 0.05)]


def sparks(n, m=None, size=1.0):
    return [(diamond(0.12 * size, 0.45 * size, 0.07, m or (WHITE if i % 3 == 0 else PALE)), rng.random() * math.tau, rng.uniform(2, 8), rng.uniform(2, 8)) for i in range(n)]


def spray(sp, t, t0, p, k=1.0):
    for o, a, r, h in sp:
        u = (t - t0) / 0.6
        s = 1 - ramp(u, 0.6, 1.0) if 0 <= u <= 1 else 0.0
        d = V((math.cos(a), 0, math.sin(a)))
        pos = p + d * r * 0.6 * k * sm(u) + UP * (h * 0.8 * u - 5.0 * u * u) * k
        put(o, along(pos, d + UP * 0.8), s)


def dummy(x, z):
    bm = bmesh.new()
    prism(bm, [(-1, -2.5, 0), (1, -2.5, 0), (1, 2.5, 0), (-1, 2.5, 0)], 1.2)
    o = obj(bm, mat("SWR_Straw", (0.30, 0.22, 0.08), 1.0))
    return o, V((x, GY + 2.5, z))


def dummies(*spots):
    ds = [dummy(x, z) for x, z in spots]

    def play(t):
        for o, p in ds:
            put(o, at(p), 1.0)

    return play, [p for _, p in ds]


def mount(sid, t, which="MountR"):
    return world(spec, SEQ, START[sid][0] + t)[which]


# ------------------------------------------------------------------------------------------ 1 Shield Charge: a gate runs ahead of you
def fx_charge():
    S = 0.40
    show, _ = dummies((0, -8.0))
    g = gate()
    posts = [(rod(0.28, GOLD, 4), rod(0.12, WHITE, 4), side, i) for i in range(4) for side in (-1, 1)]
    hit = Hit(1.6)
    sp = sparks(24)
    streaks = [(rod(0.07, PALE if i % 3 else WHITE), rng.uniform(-2.4, 2.4), rng.uniform(0.2, 4.0), rng.random()) for i in range(12)]

    def step(t):
        show(t)
        z = -2.6 - 5.5 * ramp(t, 0.16, S)
        v = window(t, 0.06, S + 0.45, 0.08, 0.2)
        slam = 1 + 0.25 * math.exp(-((t - S) / 0.07) ** 2)
        group(g, Matrix.Translation(V((0, GY, z + 0.9 * ramp(t, 0.06, 0.16)))) @ yaw(0.45), v * slam * 0.95)
        for o, o2, side, i in posts:
            born = 0.17 + i * 0.06
            q = ramp(t, born, born + 0.07) * (1 - ramp(t, 1.1 + i * 0.08, 1.45 + i * 0.08))
            p = V((side * 2.6, GY, -0.6 - i * 1.7))
            put(o, at(p) @ yaw(math.pi / 4), q, 3.2 * q, q)
            put(o2, at(p + V((0, 3.2 * q, 0))), q, 0.7 * q, q)
        for o, x, y, ph in streaks:
            born = 0.14 + ph * 0.2
            k = ramp(t, born, born + 0.2)
            s = window(t, born, born + 0.26, 0.03, 0.1)
            put(o, along(V((x, GY + y, 2 - 9 * k)), FW), s, 2.4 * s, s)
        hit.play(t, S, V((0, GY + 3, -7.6)), FW)
        spray(sp, t, S, V((0, GY + 2.5, -7.6)))

    return step


# ------------------------------------------------------------------------------------------ 2 Radiant Smite: a square pillar from the sky
def fx_smite():
    S = 0.50
    show, _ = dummies((0, -TARGET))
    pillar = [rod(0.95, GOLD, 4), rod(0.55, PALE, 4), rod(0.25, WHITE, 4)]
    halos = [ring(0.14, PALE), ring(0.1, WHITE), ring(0.14, GOLD)]
    hit = Hit(1.2)
    cross = cross_floor(AMBER, PALE)
    flames = [(diamond(0.16, 0.5, 0.16, AMBER if i % 2 else MINT), rng.uniform(-1.8, 1.8), rng.uniform(-1.2, 1.8), rng.random()) for i in range(16)]
    sp = sparks(20)

    def step(t):
        show(t)
        drop = ramp(t, S - 0.14, S)
        v = window(t, S - 0.16, 1.2, 0.04, 0.3)
        thin = 1 - 0.8 * ramp(t, 0.8, 1.2)
        for i, o in enumerate(pillar):
            put(o, at(V((0, GY + 18 * (1 - drop), -TARGET))) @ yaw(t * (3 - i * 2.2)), v * thin * (1 + 0.05 * i), 18 * v, v * thin * (1 + 0.05 * i))
        for i, o in enumerate(halos):
            born = 0.18 + i * 0.1
            k = ramp(t, born, S + 0.1)
            r = (2.6 - 0.3 * i) * window(t, born, 1.15, 0.08, 0.3)
            put(o, at(V((0, GY + 9.0 - (6.5 - i * 2.4) * k, -TARGET))) @ yaw(t * (4 if i % 2 else -4)), r, 1, r)
        hit.play(t, S, V((0, GY + 3, -TARGET)), UP)
        group(cross, Matrix.Translation(V((0, GY + 0.15, -TARGET - 0.6))) @ FLOORM, ramp(t, S, S + 0.1) * (1 - ramp(t, 2.0, 2.35)))
        for o, x, z, ph in flames:  # the burn keeps licking for as long as it ticks
            u = ((t - S) * 1.6 + ph) % 1.0
            s = math.sin(math.pi * u) * window(t, S + 0.1, 2.3, 0.15, 0.3)
            put(o, at(V((x, GY + 0.3 + 2.4 * u, -TARGET + z))), s)
        spray(sp, t, S, V((0, GY + 1, -TARGET)))

    return step


# ------------------------------------------------------------------------------------------ 3 Shield Bash: two walls clap, bars cage the target
def fx_bash():
    S = 0.60
    show, _ = dummies((0, -TARGET))
    walls = [wall(), wall()]
    bars = [(rod(0.11, PALE, 4), i / 8 * math.tau) for i in range(8)]
    lids = [ring(0.14, GOLD), ring(0.1, SILVER), ring(0.16, GOLD)]
    tips = [(diamond(0.18, 0.42, 0.18, SILVER), i / 8 * math.tau) for i in range(8)]
    hit = Hit(1.7)
    sp = sparks(26)

    def step(t):
        show(t)
        appear = ramp(t, 0.3, 0.48)
        close = ramp(t, S - 0.09, S)
        gone = ramp(t, S + 0.12, S + 0.34)
        for i, w in enumerate(walls):
            s = -1 if i == 0 else 1
            x = s * (4.4 - 3.5 * close + 2.0 * gone)
            M = Matrix.Translation(V((x, GY, -TARGET))) @ yaw(math.pi / 2)
            group(w, M, 1.0, appear * (1 - gone), 1.0) if appear * (1 - gone) > 0.02 else group(w, M, 0.0)
        hit.play(t, S, V((0, GY + 3, -TARGET)), FW)
        spray(sp, t, S, V((0, GY + 3, -TARGET)))
        drop = ramp(t, S + 0.14, S + 0.3)
        q = (1 if t >= S + 0.12 else 0) * (1 - ramp(t, 2.45, 2.75))
        for o, a in bars:
            p = V((math.cos(a) * 2.1, GY + 9 * (1 - drop), -TARGET + math.sin(a) * 2.1))
            put(o, at(p), q, 5.2 * q, q)
        for o, a in tips:
            put(o, at(V((math.cos(a) * 2.1, GY + 9 * (1 - drop) + 5.4, -TARGET + math.sin(a) * 2.1))), q)
        for i, o in enumerate(lids):
            y = (0.2, 2.8, 5.2)[i]
            r = 2.15 * q * ramp(t, S + 0.18, S + 0.34)
            put(o, at(V((0, GY + y, -TARGET))) @ yaw(t * (0.8 if i % 2 else -0.8)), r, 1.0 if r > 0.02 else 0.0, r)

    return step


# ------------------------------------------------------------------------------------------ 4 Sanctified Cleave: a row of battlements sweeps round
def fx_cleave():
    S = 0.60
    show, spots = dummies((0, -TARGET), (6.5, 2.0), (-6.0, 3.5))
    teeth = [(merlon(), i / 12 * math.tau) for i in range(12)]
    rings_ = [ring(0.08, PALE), ring(0.05, WHITE)]
    trail = [ring(0.16, GOLD), ring(0.1, PALE)]
    hits = [Hit(0.8) for _ in spots]
    sp = sparks(30)

    def step(t):
        show(t)
        spin = math.tau * 1.25 * sm((t - 0.46) / 0.4)
        grow = ramp(t, 0.42, 0.6) * (1 - ramp(t, 1.05, 1.35))
        radius = 2.5 + 6.5 * ramp(t, 0.46, 0.72)
        for parts, a in teeth:
            a2 = a - spin
            p = V((math.sin(a2) * radius, GY + 1.6 * (1 - ramp(t, 0.9, 1.2)), math.cos(a2) * radius))
            group(parts, Matrix.Translation(p) @ yaw(a2), grow)
        for i, o in enumerate(rings_):
            r = (radius - 0.3 - i * 0.9) * grow
            put(o, at(V((0, GY + 1.8 + i * 0.6, 0))) @ yaw(-spin * (1 + i)), r, 1, r)
        for i, o in enumerate(trail):
            r = (3 + 7 * ramp(t, S + 0.04 * i, S + 0.3)) * window(t, S, 1.2, 0.04, 0.3)
            put(o, at(FEET + V((0, 0.05 * i, 0))), r, 1, r)
        for h, p in zip(hits, spots):
            h.play(t, S + 0.05, p + V((0, 0.8, 0)), V((p.x, 0, p.z)).normalized())
        spray(sp, t, S, V((0, GY + 1.5, 0)), 1.4)

    return step


# ------------------------------------------------------------------------------------------ 5 Consecration: walls erupt row by row in a cone
def fx_consecrate():
    S = 0.70
    show, spots = dummies((0, -TARGET - 1.0), (4.6, -9.0), (-4.2, -8.0))
    rows = []
    for r_i, (dist, count) in enumerate(((3.5, 2), (6.5, 3), (9.5, 4), (12.5, 5))):
        for i in range(count):
            a = math.radians(-38 + 76 * (i + 0.5) / count)
            rows.append((wall(), tile_cross(), dist, a, r_i))
    edge = [rod(0.09, PALE), rod(0.09, PALE)]
    hits = [Hit(0.8) for _ in spots]
    flames = [(diamond(0.15, 0.45, 0.15, AMBER if i % 2 else MINT), math.radians(rng.uniform(-40, 40)), rng.uniform(3, 13.5), rng.random()) for i in range(34)]
    hit = Hit(1.0)

    def step(t):
        show(t)
        for w, tile, dist, a, r_i in rows:
            born = S + r_i * 0.09
            d = V((math.sin(a), 0, -math.cos(a)))
            p = FEET + d * dist
            up = ramp(t, born, born + 0.09) * (1 - ramp(t, born + 0.42, born + 0.62))
            M = Matrix.Translation(p - V((0, 0.1, 0))) @ yaw(-a)
            group(w, M, 0.78, 0.92 * up, 0.78) if up > 0.04 else group(w, M, 0.0)
            tv = ramp(t, born + 0.02, born + 0.1) * (1 - ramp(t, 2.1, 2.5))
            group(tile, Matrix.Translation(p + V((0, 0.04, 0))) @ yaw(-a) @ FLOORM, tv)
        for i, o in enumerate(edge):
            a = math.radians(-45 if i == 0 else 45)
            d = V((math.sin(a), 0, -math.cos(a)))
            v = window(t, S, 2.4, 0.06, 0.3)
            put(o, along(FEET + d * 1.5, d), v, 12.5 * ramp(t, S, S + 0.35), v)
        hit.play(t, S, V((0, GY + 0.8, -2.2)), UP)
        for h, p in zip(hits, spots):
            h.play(t, S + 0.2, p, UP)
        for o, a, dist, ph in flames:
            u = ((t - S) * 1.5 + ph) % 1.0
            s = math.sin(math.pi * u) * window(t, S + 0.35, 2.4, 0.2, 0.3)
            put(o, at(FEET + V((math.sin(a) * dist, 0.2 + 2.0 * u, -math.cos(a) * dist))), s)

    return step


# ------------------------------------------------------------------------------------------ 6 Bastion Slam: the whole fort rises round you
def fx_bastion():
    S = 0.80
    show, spots = dummies((0, -TARGET - 0.5), (6.0, -4.0), (-5.0, 4.0))
    walls = [wall() for _ in range(8)]
    towers = [(rod(0.45, GOLD, 4), rod(0.2, WHITE, 4), i / 8 * math.tau + math.pi / 8) for i in range(8)]
    seal = [ring(0.08, PALE), ring(0.05, WHITE), ring(0.1, GOLD)]
    dome = [ring(0.04, PALE), ring(0.04, PALE)]
    boom = Hit(2.0)
    hits = [Hit(0.8) for _ in spots]
    cross = cross_floor()
    sp = sparks(34, size=1.2)

    def step(t):
        show(t)
        for i, o in enumerate(seal):
            r = (7.6 - i * 1.5) * window(t, 0.2 + 0.1 * i, 2.5, 0.2, 0.3)
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(t * (0.8 if i % 2 else -0.8)), r, 1, r)
        for i, w in enumerate(walls):
            a = i / 8 * math.tau
            rise = ramp(t, S + 0.015 * i, S + 0.16 + 0.015 * i)
            down = ramp(t, 1.7, 2.05)
            out = V((math.sin(a), 0, math.cos(a)))
            M = Matrix.Translation(FEET + out * 8.6 + V((0, -4.4 * (1 - rise) - 4.4 * down, 0))) @ yaw(a)
            group(w, M, 1.0 if rise > 0.02 and down < 0.98 else 0.0)
        for o1, o2, a in towers:
            q = ramp(t, S + 0.06, S + 0.2) * (1 - ramp(t, 1.8, 2.2))
            p = FEET + V((math.sin(a) * 8.6, 0, math.cos(a) * 8.6))
            put(o1, at(p) @ yaw(math.pi / 4), q, 6.0 * q, q)
            put(o2, at(p + V((0, 6.0 * q, 0))), q, 1.2 * q, q)
        for i, o in enumerate(dome):
            q = window(t, S + 0.1, 2.0, 0.15, 0.3)
            M = at(V((0, GY + 0.2, 0))) @ yaw(i * math.pi / 2 + t * 0.7) @ Matrix.Rotation(math.pi / 2, 4, "X")
            put(o, M, 8.6 * q, 1, 8.6 * q)
        boom.play(t, S, V((0, GY + 1.0, -2.0)), UP)
        group(cross, Matrix.Translation(V((0, GY + 0.15, -2.0))) @ FLOORM, ramp(t, S, S + 0.1) * (1 - ramp(t, 2.1, 2.5)) * 1.3)
        for h, p in zip(hits, spots):
            h.play(t, S + 0.14, p, UP)
        spray(sp, t, S, V((0, GY + 0.8, -2.0)), 1.4)

    return step


# ------------------------------------------------------------------------------------------ buffs: emblem flat to the screen + pieces on the body only
EMBLEMS = []


def emblem(symbol):
    pivot = bpy.data.objects.new("SWR_EmblemPivot_%d" % len(EMBLEMS), None)
    coll.objects.link(pivot)
    pivot.location = to_bl(T(0, GY + 10.6, 0)).translation
    con = pivot.constraints.new("COPY_ROTATION")
    EMBLEMS.append((pivot, con))

    def flat(polys, m, depth, spin=0.0):
        bm = bmesh.new()
        for poly in polys:
            prism(bm, [(x, y, 0) for x, y in poly], 0.04)
        _n[0] += 1
        me_ = bpy.data.meshes.new("SWR_E%d" % _n[0])
        bm.to_mesh(me_)
        bm.free()
        me_.materials.append(m)
        o = bpy.data.objects.new(me_.name, me_)
        coll.objects.link(o)
        o.parent = pivot
        o.location = (0, 0, depth)
        return o, spin

    def arc(r0, r1, a0, a1, n=24):
        out = []
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            out.append([(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0),
                        (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)])
        return out

    def rect(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    disc = [[(math.cos(i / 8 * math.tau + math.pi / 8) * 1.9, math.sin(i / 8 * math.tau + math.pi / 8) * 1.9) for i in range(8)]]
    # battlement frame: eight square teeth
    teeth = []
    for i in range(8):
        a = i / 8 * math.tau
        c, s_ = math.cos(a), math.sin(a)
        teeth.append([(c * r - s_ * w, s_ * r + c * w) for r, w in ((1.98, -0.3), (2.4, -0.3), (2.4, 0.3), (1.98, 0.3))])
    parts = [flat(disc, DEEP, -0.1), flat(arc(1.78, 2.02, 0, math.tau, 48) + teeth, MINT, 0.0, 0.7),
             flat(arc(1.46, 1.66, 0.3, 2.9), WHITE, 0.03, -1.8), flat(arc(1.5, 1.6, 3.5, 5.6), GREEN, 0.04, -1.8)]
    if symbol == "shield":
        parts.append(flat([[(0, -1.25), (0.75, -0.6), (0.95, 0.25), (0.95, 1.0), (0, 0.75), (-0.95, 1.0), (-0.95, 0.25), (-0.75, -0.6)]], WHITE, 0.1))
        parts.append(flat([rect(-0.13, -0.85, 0.13, 0.6), rect(-0.6, 0.0, 0.6, 0.27)], DEEP, 0.18))
    elif symbol == "oath":  # a nail driven down with two chain links
        parts.append(flat([rect(-0.18, -0.6, 0.18, 0.95), [(-0.42, -0.55), (0.42, -0.55), (0, -1.35)], rect(-0.7, 0.95, 0.7, 1.28)], WHITE, 0.1))
        links = []
        for x in (-0.72, 0.72):
            links += [rect(x - 0.34, 0.34, x + 0.34, 0.48), rect(x - 0.34, -0.34, x + 0.34, -0.2), rect(x - 0.34, -0.2, x - 0.2, 0.34), rect(x + 0.2, -0.2, x + 0.34, 0.34)]
        parts.append(flat(links, MINT, 0.12))
    else:  # second wind: a cross rising between two wings
        parts.append(flat([rect(-0.24, -1.1, 0.24, 1.1), rect(-0.72, 0.08, 0.72, 0.56)], WHITE, 0.14))
        wings_ = []
        for s_ in (-1, 1):
            for i in range(3):
                y = 0.2 - i * 0.42
                wings_.append([(s_ * 0.35, y - 0.12), (s_ * (1.35 - i * 0.2), y + 0.45), (s_ * (1.15 - i * 0.2), y), (s_ * 0.35, y - 0.34)])
        parts.append(flat(wings_, MINT, 0.1))
    born = [False]

    def play(t, t0, t1):
        f = C.frame
        if not born[0]:
            born[0] = True
            if C.start > 0:
                for o, _ in parts:
                    o.hide_viewport = o.hide_render = True
                    o.keyframe_insert("hide_viewport", frame=0)
        v = window(t, t0, t1, 0.12, 0.25) * (1 + 0.45 * math.exp(-((t - t0 - 0.12) / 0.08) ** 2))
        for o, spin in parts:
            o.hide_viewport = o.hide_render = v < 0.02
            o.keyframe_insert("hide_viewport", frame=f)
            o.keyframe_insert("hide_render", frame=f)
            o.scale = (v * 0.8, v * 0.8, 1)
            o.rotation_euler = (0, 0, spin * t)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    return play


def feet_rings():
    rs = [ring(0.12, MINT), ring(0.07, WHITE)]

    def play(t, t0, t1):
        for i, o in enumerate(rs):
            r = (1.6 + 1.5 * ramp(t, t0, t0 + 0.3) - 0.5 * i) * window(t, t0, t1, 0.1, 0.3)
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(t * (1.5 if i == 0 else -2.0)), r, 1.0, r)

    return play


def fx_bulwark():
    S = 0.40
    plates = [(wall_frame(), i / 3 * math.tau) for i in range(3)]
    em, feet = emblem("shield"), feet_rings()
    hit = Hit(0.9)
    sp = sparks(14, size=0.8)

    def step(t):
        rise = ramp(t, S - 0.12, S + 0.08)
        v = rise * (1 - ramp(t, 2.5, 2.85))
        for parts, a in plates:
            a2 = a + t * 1.7
            radius = 3.0 + 2.0 * (1 - ramp(t, S - 0.1, S + 0.1))
            p = V((math.sin(a2) * radius, GY + 0.9 - 2.0 * (1 - rise), math.cos(a2) * radius))
            group(parts, Matrix.Translation(p) @ yaw(a2), 0.55 * v)
        hit.play(t, S, FEET + V((0, 0.3, 0)), UP)
        em(t, S, 2.85)
        feet(t, S - 0.1, 2.85)
        spray(sp, t, S, FEET, 0.6)

    return step


def fx_oath():
    S = 0.50
    pins = [(rod(0.34, GOLD, 4), rod(0.16, WHITE, 4), diamond(0.34, 0.5, 0.34, MINT), i / 4 * math.tau + math.pi / 4) for i in range(4)]
    chains = [[diamond(0.14, 0.38, 0.09, SILVER if j % 2 else MINT) for j in range(7)] for _ in range(4)]
    em, feet = emblem("oath"), feet_rings()
    hit = Hit(1.0)
    sp = sparks(18, SILVER, 0.8)

    def step(t):
        drive = ramp(t, S - 0.1, S)
        v = ramp(t, 0.2, 0.35) * (1 - ramp(t, 2.5, 2.85))
        pts = []
        for o1, o2, cap, a in pins:
            p = V((math.cos(a) * 3.0, GY + 5.0 * (1 - drive), math.sin(a) * 3.0))
            put(o1, at(p) @ yaw(math.pi / 4), v, 2.0 * v, v)
            put(o2, at(p + V((0, 2.0 * v, 0))), v, 0.5 * v, v)
            put(cap, at(p + V((0, 2.8, 0))), v)
            pts.append(V((p.x, GY + 1.5, p.z)))
        link = ramp(t, S + 0.02, S + 0.25)
        for i, chain in enumerate(chains):
            a, b = pts[i], pts[(i + 1) % 4]
            for j, o in enumerate(chain):
                u = (j + 0.5) / len(chain)
                s = v * (1.0 if u <= link else 0.0)
                p = a.lerp(b, u) - V((0, 0.55 * math.sin(math.pi * u), 0))
                put(o, along(p, b - a, math.pi / 2 * (j % 2)), s)
        hit.play(t, S, FEET + V((0, 0.3, 0)), UP)
        em(t, S, 2.85)
        feet(t, S - 0.1, 2.85)
        spray(sp, t, S, FEET, 0.7)

    return step


def fx_wind():
    S = 0.60
    # a church window behind the body: pointed arch + mullions
    def window_parts():
        bm = bmesh.new()
        outline = [(-2.4, 0), (-2.4, 4.2)] + [(-2.4 + 2.4 * math.sin(i / 8 * math.pi / 2), 4.2 + 2.9 * (1 - math.cos(i / 8 * math.pi / 2))) for i in range(1, 9)]
        outline += [(-x, y) for x, y in reversed(outline[:-1])]
        for a, b in zip(outline, outline[1:]):
            va, vb = V((*a, 0)), V((*b, 0))
            c = V((0, 3.0, 0))
            prism(bm, [va, vb, c + (vb - c) * 0.88, c + (va - c) * 0.88], 0.16)
        parts = [obj(bm, GOLD), box(-0.09, 0, 0.09, 6.4, PALE, 0.1), box(-2.2, 2.2, 2.2, 2.38, PALE, 0.1), box(-2.2, 4.2, 2.2, 4.36, PALE, 0.1)]
        return parts

    win = window_parts()
    rose = [ring(0.14, WHITE), ring(0.1, MINT)]
    motes = [(diamond(0.13, 0.36, 0.13, WHITE if i % 3 == 0 else MINT), rng.uniform(-1.9, 1.9), rng.uniform(-1.9, 1.4), rng.random()) for i in range(30)]
    bells = [ring(0.05, PALE), ring(0.05, PALE), ring(0.05, PALE)]
    em, feet = emblem("wind"), feet_rings()

    def step(t):
        rise = ramp(t, 0.15, S)
        v = ramp(t, 0.15, 0.35) * (1 - ramp(t, 2.6, 3.0))
        back = Matrix.Translation(V((0, GY - 7.0 * (1 - rise), 2.4))) @ yaw(0.3)
        group(win, back, v)
        for i, o in enumerate(rose):
            r = (1.0 - i * 0.4) * window(t, S, 2.8, 0.15, 0.3)
            put(o, Matrix.Translation(V((0, GY + 5.4, 2.4))) @ yaw(0.3) @ Matrix.Rotation(math.pi / 2, 4, "X") @ yaw(t * (1.5 if i else -1.5)), r, 1, r)
        for o, x, z, ph in motes:
            u = ((t - S) * 0.8 + ph) % 1.0
            s = math.sin(math.pi * u) * window(t, S - 0.1, 2.9, 0.2, 0.35)
            put(o, at(V((x, GY + 0.3 + 6.0 * u, z))), s)
        for i, o in enumerate(bells):  # three soft rings climbing the body = heal pulses
            born = S + i * 0.35
            u = (t - born) / 0.7
            s = math.sin(math.pi * u) if 0 <= u <= 1 else 0.0
            r = 2.4 * s
            put(o, at(V((0, GY + 0.4 + 5.0 * max(0.0, min(1.0, u)), 0))), r, 1, r)
        em(t, S, 3.0)
        feet(t, S - 0.1, 3.0)

    return step


# ------------------------------------------------------------------------------------------ 10 Hold the Line: a low see-through fort round you
def fx_hold():
    S = 0.25
    walls = [(wall_frame(), i / 6 * math.tau) for i in range(6)]
    ribs = [ring(0.025, PALE), ring(0.025, PALE), ring(0.025, PALE)]
    crown = [ring(0.06, GOLD), ring(0.05, SILVER)]
    foot = [ring(0.1, PALE), ring(0.06, WHITE)]
    boom = Hit(1.4)
    sp = sparks(22)

    def step(t):
        up = ramp(t, S, S + 0.2)
        down = ramp(t, 2.65, 2.95)
        v = (1 if t >= S else 0) * (1 - down)
        for parts, a in walls:
            p = V((math.sin(a) * 4.2, GY - 3.0 * (1 - up) - 3.0 * down, math.cos(a) * 4.2))
            group(parts, Matrix.Translation(p) @ yaw(a), 0.7 if v > 0.02 else 0.0)
        for i, o in enumerate(ribs):
            M = at(V((0, GY + 0.2, 0))) @ yaw(i * math.pi / 3 + 0.15) @ Matrix.Rotation(math.pi / 2, 4, "X")
            r = 4.4 * v * ramp(t, S + 0.06, S + 0.28)
            put(o, M, r, 1, r)
        for i, o in enumerate(crown):
            r = (1.6 - 0.5 * i) * v * up
            put(o, at(V((0, GY + 4.55 + i * 0.12, 0))) @ yaw(t * (1.2 if i else -0.9)), r, 1, r)
        for i, o in enumerate(foot):
            r = (4.9 - i * 0.7) * v * up
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(t * (0.5 if i else -0.4)), r, 1, r)
        boom.play(t, S, FEET + V((0, 0.4, 0)), UP)
        spray(sp, t, S, FEET, 1.1)

    return step


# ------------------------------------------------------------------------------------------ 11 Guarded Retreat: one wall stays behind to cover you
def fx_retreat():
    show, _ = dummies((0, -TARGET - 1.0))
    w = wall_frame()
    core = [box(-1.5, 0.25, 1.5, 0.45, WHITE, 0.3)]
    foot = ring(0.14, PALE)
    sp = sparks(16, SILVER, 0.9)
    dust = [ring(0.08, SILVER), ring(0.08, SILVER)]

    def step(t):
        show(t)
        up = ramp(t, 0.1, 0.22)
        v = 1 - ramp(t, 1.35, 1.75)
        M = Matrix.Translation(V((0, GY - 4.4 * (1 - up) - 4.4 * (1 - v), -1.8)))
        s = 1.15 if up > 0.02 and v > 0.02 else 0.0
        group(w, M, s)
        group(core, M, s)
        r = (1 + 3 * ramp(t, 0.12, 0.4)) * window(t, 0.12, 0.55, 0.02, 0.2)
        put(foot, at(V((0, GY + 0.15, -1.8))), r, 1, r)
        for i, o in enumerate(dust):
            born = 0.36 + 0.08 * i
            r = (0.8 + 2.4 * ramp(t, born, born + 0.3)) * window(t, born, born + 0.36, 0.02, 0.2)
            put(o, at(V((0, GY + 0.15, 5.0 - 1.4 * i))), r, 1, r)
        spray(sp, t, 0.14, V((0, GY + 0.5, -1.8)), 0.8)

    return step


# ------------------------------------------------------------------------------------------ basic attack
def crescent_h(radius, width, m, span=2.0):  # XY plane, bulging toward +Y
    bm = bmesh.new()
    n = 18
    rows = []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - span / 2 + span * u
        wd = width * math.sin(math.pi * u) + 0.02
        d = V((math.cos(a), math.sin(a), 0))
        rows.append((bm.verts.new(d * radius), bm.verts.new(d * (radius - wd))))
    for i in range(n):
        bm.faces.new([rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]])
    return obj(bm, m)


def fx_basic():
    show, _ = dummies((0, -5.2))
    P = V((0, GY + 3.1, -5.0))
    cut1 = [crescent_h(2.6, 0.55, PALE), crescent_h(2.5, 0.2, WHITE)]
    cut2 = [crescent_h(2.6, 0.55, PALE), crescent_h(2.5, 0.2, WHITE)]
    crest = [flat_shape([(0, -0.9), (0.55, -0.4), (0.7, 0.2), (0.7, 0.7), (0, 0.52), (-0.7, 0.7), (-0.7, 0.2), (-0.55, -0.4)], GOLD, 0.08),
             box(-0.09, -0.6, 0.09, 0.42, WHITE, 0.14), box(-0.42, 0.02, 0.42, 0.2, WHITE, 0.14)]
    bricks = [(box(-0.28, -0.14, 0.28, 0.14, PALE if i % 2 else GOLD, 0.2), rng.random() * math.tau, rng.uniform(1.5, 4.0), rng.random()) for i in range(14)]
    door = gate()
    hits = [Hit(0.55), Hit(0.55), Hit(1.0)]
    sp = sparks(18, size=0.8)
    rings_ = ring(0.12, PALE)

    def step(t):
        show(t)
        S1, S2, S3 = 0.30, BASIC_AT[1] + 0.32, BASIC_AT[2] + 0.40
        for cut, s0, roll_, sweep in ((cut1, S1, 0.12, 1), (cut2, S2, -0.75, -1)):
            k = ramp(t, s0 - 0.06, s0 + 0.12)
            v = window(t, s0 - 0.06, s0 + 0.18, 0.04, 0.1)
            M = Matrix.Translation(V((sweep * (1.2 - 2.4 * k), GY + 3.1 + (0.0 if sweep > 0 else -1.0 + 2.0 * k), -1.6))) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(roll_ + sweep * (0.5 - k), 4, "Z")
            if sweep < 0:
                M = Matrix.Translation(M.translation) @ Matrix.Rotation(-0.6, 4, "Z") @ Matrix.Translation(-M.translation) @ M
            for o in cut:
                put(o, M, v)
        v = window(t, S1, S1 + 0.28, 0.03, 0.14)
        group(crest, Matrix.Translation(P + V((0, 0.2, 0.9))) @ yaw(0.5), v * (1 + 0.4 * ramp(t, S1, S1 + 0.25)))
        for o, a, r, ph in bricks:
            u = (t - S2) / 0.45
            s = 1 - ramp(u, 0.6, 1.0) if 0 <= u <= 1 else 0.0
            d = V((math.cos(a), 0, math.sin(a)))
            put(o, Matrix.Translation(P + d * r * 0.6 * sm(u) + V((0, (1.0 + 2.5 * ph) * u - 3.5 * u * u, 0.6))) @ yaw(a) @ Matrix.Rotation(u * 6, 4, "X"), s)
        up = ramp(t, S3 - 0.1, S3)
        v = window(t, S3 - 0.1, S3 + 0.34, 0.03, 0.16)
        group(door, Matrix.Translation(V((0, GY + 1.0, -2.2 - 1.8 * up))) @ yaw(0.45), 0.55 * v)
        for h, s0, p in zip(hits, (S1, S2, S3), (P, P, P + V((0, -0.2, 0.3)))):
            h.play(t, s0, p, FW)
        r = (0.8 + 3.0 * ramp(t, S3, S3 + 0.3)) * window(t, S3, S3 + 0.4, 0.02, 0.2)
        put(rings_, at(V((0, GY + 0.15, -5.0))), r, 1, r)
        spray(sp, t, S3, P, 0.8)

    return step


FX = {"Charge": fx_charge, "Smite": fx_smite, "Bash": fx_bash, "Cleave": fx_cleave, "Consecrate": fx_consecrate, "Bastion": fx_bastion,
      "Bulwark": fx_bulwark, "Oath": fx_oath, "Wind": fx_wind, "Hold": fx_hold, "Retreat": fx_retreat, "Basic": fx_basic}
SPANS = {}
for sid, _, _, dur in SKILLS:
    a = int(round(START[sid][0] * FPS))
    b = int(round((START[sid][0] + dur) * FPS))
    SPANS[sid] = (a, b - 1)
    C.start = a
    before = set(o.name for o in coll.objects)
    step = FX[sid]()
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)
scn.timeline_markers.clear()
for sid, _, label, _ in SKILLS:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])

# ------------------------------------------------------------------ LINE LIGHT (user 2026-12-08): light runs ALONG every shape's edges
GLINT = mat("SWR_Glint", (1.0, 0.97, 0.80), 4.0)


def glint_of(o, radius):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bm.normal_update()
    keep = [e for e in bm.edges if len(e.link_faces) <= 2 and (len(e.link_faces) < 2 or e.calc_face_angle(0.0) > 0.7)]
    if not keep:
        bm.free()
        return
    cu = bpy.data.curves.new(o.name + "_L", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 0
    for e in keep:
        sp_ = cu.splines.new("POLY")
        sp_.points.add(1)
        for i, v in enumerate(e.verts):
            sp_.points[i].co = (*v.co, 1.0)
    bm.free()
    cu.materials.append(GLINT)
    g = bpy.data.objects.new(o.name + "_L", cu)
    coll.objects.link(g)
    g.rotation_mode = o.rotation_mode
    ad, src_ad = g.animation_data_create(), o.animation_data
    ad.action = src_ad.action
    if getattr(src_ad, "action_slot", None) is not None:
        ad.action_slot = src_ad.action_slot


for o in list(coll.objects):
    if o.type != "MESH" or not o.name.startswith(("SRW", "SWR_")) or o.parent or not o.animation_data or not o.animation_data.action:
        continue
    m_ = o.data.materials[0].name if o.data.materials else ""
    if m_ in ("SWR_Deep", "SWR_Straw", "SWR_Ground"):
        continue
    glint_of(o, 0.016)

me = bpy.data.meshes.new("SWR_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-22, 0, 16), (22, 0, 16), (22, 0, -30), (-22, 0, -30))], [], [(0, 1, 2, 3)])
me.materials.append(mat("SWR_Ground", (0.05, 0.05, 0.065), 1.0))
floor_ob = bpy.data.objects.new("SWR_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))

p0 = to_bl(T(0, GY, 0)).translation
fwd = (to_bl(T(0, GY, -TARGET)).translation - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up = V((0, 0, 1))


def camera(name, loc, look_, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (look_ - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


mid = p0 + fwd * 3.0
CAMS = (camera("SWA_Side", mid + side * 33 + up * 12, mid + up * 4.6, 40),
        camera("SWA_Game", p0 - fwd * 20 + side * 23 + up * 17, p0 + fwd * 4 + up * 3.6, 40))


def face_emblems(cam):
    for _, con in EMBLEMS:
        con.target = cam


scn.camera = CAMS[1]
face_emblems(CAMS[1])
scn.sync_mode = "FRAME_DROP"

LIST = [(sid, label) for sid, _, label, _ in SKILLS]
LIST = [LIST[-1]] + LIST[:-1]  # basic first


class SWA_OT_play(bpy.types.Operator):
    bl_idname = "swsall.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_SwsRework"]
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


class SWA_PT_panel(bpy.types.Panel):
    bl_label = "Sword + shield (fortress)"
    bl_idname = "SWA_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SwsRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Charge", "Bulwark", "Hold"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("swsall.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("swsall.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        op = col.operator("swsall.play", text="Play all", icon="PLAY")
        op.sid, op.slow, op.cam = "all", False, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "SWA_Side"), ("Game view", "SWA_Game")):
            op = row.operator("swsall.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


for name in ("SWR_PT_panel", "SWR_OT_play", "SWA_PT_panel", "SWA_OT_play"):  # drop the concept panel and old copies
    old = getattr(bpy.types, name, None)
    if old:
        try:
            bpy.utils.unregister_class(old)
        except RuntimeError:
            pass
bpy.utils.register_class(SWA_OT_play)
bpy.utils.register_class(SWA_PT_panel)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.03, 0.028, 0.04)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.region_3d.view_camera_zoom = 28
        sp.region_3d.view_camera_offset = (0.0, 0.0)
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "SwsRework"
                except (AttributeError, TypeError):
                    pass
        area.tag_redraw()
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])
print("[SWS ALL] objects", len(coll.objects), "| IK warnings:", WARN or "none")
print("[SWS ALL] spans", SPANS)
