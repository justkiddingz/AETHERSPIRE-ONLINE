"""GREATSWORD rework - all 11 skills + the new BASIC 3-hit, style B+C "eruption and raging fire" (user 2026-12-08 "ทำเลย").
Rule of the set: ROCK is what STANDS (holds, blocks, stuns), FIRE is what MOVES (cuts, spreads, burns). Preview only.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_rework_all.py", encoding="utf-8").read())
Scene "Idle_GsRework", side panel "GsRework" (N): one Play button per move + 1/3 slow + play all + 2 cameras.
Also writes Assets/Blender/GreatswordSkills/greatsword_basic_rework.lua (new GreatswordChop1 / Sweep2 / Slam3, same strike times).
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# natural two-hand grip for the basic moves: gs_grip_solver.py (preview of the basic alone: gs_basic_preview.py)

# ============================================================================================ character moves
src = open(os.path.join(SCR, "greatsword_skills_v2.py"), encoding="utf-8").read()
src = src[:src.rindex("GS_SPEC, GS_SEQ, GS_MOVES = run_gs()")]  # everything but v2's own preview run
G = {"__name__": "gsall"}
BASIC = ["GreatswordChop1", "GreatswordSweep2", "GreatswordSlam3"]
MOVE_NAMES = ["GsCinderCleave", "GsUppercut", "GsMagmaCrusher", "GsPowerSlash", "GsFlameWave", "GsLeapSlam", "GsBlazingBlade",
              "GsBloodfireRage", "GsEmberHeart", "GsParry", "GsParryCounter", "GsBulwark"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
    for new, old in zip(BASIC, ("GsBasic1", "GsBasic2", "GsBasic3")):
        G["MOVES_SRC"][new] = G["MOVES_SRC"][old]
    G["ORDER"] = BASIC + MOVE_NAMES
    G["BODY"] = {}
    exec(open(os.path.join(SCR, "gs_grip_solver.py"), encoding="utf-8").read(), G)
    MOVES = G["build_gs"]()
    G["regrip"](MOVES, BASIC)
    with open(os.path.join(REPO, "Assets", "Blender", "GreatswordSkills", "greatsword_basic_rework.lua"), "w", encoding="utf-8") as fh:
        G["ORDER"] = BASIC
        fh.write(G["export_gs"](MOVES))
        G["ORDER"] = BASIC + MOVE_NAMES
WARN = list(G["warnings"])
T, IDLE0, FPS = G["T"], G["IDLE0"], G["FPS"]

# ============================================================================================ timeline
SKILLS = [  # id, label, block seconds, [(move, offset, cut)]
    ("Cleave", "1 Cinder Cleave", 2.4, [("GsCinderCleave", 0.0, None)]),
    ("Twist", "2 Molten Twist", 2.8, [("GsUppercut", 0.0, None)]),
    ("Crusher", "3 Magma Crusher", 3.0, [("GsMagmaCrusher", 0.0, None)]),
    ("Plunge", "4 Volcanic Plunge", 3.4, [("GsPowerSlash", 0.0, None)]),
    ("Wave", "5 Flame Wave", 2.4, [("GsFlameWave", 0.0, None)]),
    ("Leap", "6 Leap Slam", 3.0, [("GsLeapSlam", 0.0, None)]),
    ("Blazing", "7 Blazing Blade", 3.0, [("GsBlazingBlade", 0.0, None)]),
    ("Rage", "8 Bloodfire Rage", 3.0, [("GsBloodfireRage", 0.0, None)]),
    ("Heart", "9 Ember Heart", 3.0, [("GsEmberHeart", 0.0, None)]),
    ("Parry", "10 Parry + counter", 3.4, [("GsParry", 0.0, 1.2), ("GsParryCounter", 1.4, None)]),
    ("Bulwark", "11 Sanguine Bulwark", 3.4, [("GsBulwark", 0.0, None)]),
    ("Basic", "Basic attack x3", 3.9, [(BASIC[0], 0.0, None), (BASIC[1], 1.1, None), (BASIC[2], 2.2, None)])]
START, t0 = {}, 0.0
for sid, _, dur, _ in SKILLS:
    START[sid] = (t0, dur)
    t0 += dur
TOTAL = t0
keys = []
for sid, _, _, uses in SKILLS:
    for move, off, cut in uses:
        for k in MOVES[move]["Keys"]:
            if cut and k["t"] > cut:
                break
            kk = dict(k)
            kk["t"] = round(START[sid][0] + off + k["t"], 4)
            if k["t"] == 0.0 and keys:
                kk["ease"] = "linear"
                if kk["t"] - keys[-1]["t"] < 1e-3:
                    keys.pop()
            keys.append(kk)
    keys.append({"t": round(START[sid][0] + START[sid][1] - 0.02, 4), "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE0.items()}})
SEQ = {"Strike": 0, "Keys": keys}


def curve(c, t):
    if t <= c[0][0]:
        return c[0][1]
    for (a, va), (b, vb) in zip(c, c[1:]):
        if a <= t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return c[-1][1]


TRAVEL = {"Cleave": [(0.0, 0), (0.10, 0), (0.28, 3.4), (0.50, 3.4), (0.78, 4.2), (1.9, 4.2), (2.3, 0)],
          "Twist": [(0.0, 0), (0.14, 0), (0.30, 1.3), (2.2, 1.3), (2.7, 0)],
          "Crusher": [(0.0, 0), (0.46, 0), (0.60, 0.8), (2.4, 0.8), (2.9, 0)],
          "Parry": [(0.0, 0), (1.5, 0), (1.62, 2.2), (2.6, 2.2), (3.2, 0)]}
LIFT = [(0.0, 0), (0.30, 0), (0.46, 2.3), (0.62, 3.6), (0.72, 3.4), (0.80, 0), (3.0, 0)]


def body_at(t):  # movement that lives in game code (dash, leap)
    for sid, (a, dur) in START.items():
        if a <= t < a + dur:
            if sid in TRAVEL:
                return T(0, 0, -curve(TRAVEL[sid], t - a))
            if sid == "Leap":
                return T(0, curve(LIFT, t - a), 0)
    return Matrix.Identity(4)


_orig_world = G["_orig_iwa"]


def world(spec_, seq_, t):
    B = body_at(t)
    return {k: B @ m for k, m in _orig_world(spec_, seq_, t).items()}


G["idle_world_at"] = world
spec = G["IdleSpec"]("GsRework", "Greatsword rework", TOTAL, 1, G["axe_pose"], holdR=G["HOLD_R"], meshesR=("Greatsword",),
                     camera=((-9.0, -11.5, 4.4), (0.0, -1.5, 2.2), 34))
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
helpers = helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")]
exec(helpers)
CHAR = mat("GRW_Char", (0.045, 0.016, 0.012), 1.0)
ROCK = mat("GRW_Rock", (0.085, 0.042, 0.034), 1.0)
RED = mat("GRW_Red", (0.62, 0.025, 0.004), 1.3)
ORANGE = mat("GRW_Orange", (1.0, 0.20, 0.008), 1.7)
HOT = mat("GRW_Hot", (1.0, 0.70, 0.18), 2.8)
DEEP, GREEN, MINT, WHITE = CHAR, RED, ORANGE, HOT

UP = V((0, 1, 0))
FW = V((0, 0, -1))
FEET = V((0.0, GY + 0.12, 0.0))
FLOORM = Matrix.Rotation(-math.pi / 2, 4, "X")  # XY shape laid on the ground, +y = forward


# ============================================================================================ shapes (all unit-sized, scaled by put)
def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def flat_shape(pts, m, th):
    bm = bmesh.new()
    prism(bm, [(x, y, 0) for x, y in pts], th)
    return obj(bm, m)


def lines(paths, width, m, th):
    bm = bmesh.new()
    for path in paths:
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            d = V((x1 - x0, y1 - y0, 0))
            n = V((-d.y, d.x, 0)).normalized() * width
            prism(bm, [V((x0, y0, 0)) + n, V((x1, y1, 0)) + n * 0.7, V((x1, y1, 0)) - n * 0.7, V((x0, y0, 0)) - n], th)
    return obj(bm, m)


def group(parts, M, s, sy=None, sz=None):
    for p in parts:
        put(p, M, s, sy, sz)


def column(w0, w1, h, m, off=0.0):
    bm = bmesh.new()
    a = [bm.verts.new((math.cos(k / 5 * math.tau) * w0, 0, math.sin(k / 5 * math.tau) * w0 + off)) for k in range(5)]
    b = [bm.verts.new((math.cos(k / 5 * math.tau) * w1, h * (1 + 0.12 * (k % 2)), math.sin(k / 5 * math.tau) * w1 + off)) for k in range(5)]
    for k in range(5):
        bm.faces.new([a[k], a[(k + 1) % 5], b[(k + 1) % 5], b[k]])
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    return obj(bm, m)


def basalt():  # unit column: height 4, base radius 0.7, lava seams front and back
    return [column(0.7, 0.38, 4.0, ROCK), column(0.17, 0.05, 3.6, ORANGE, 0.55), column(0.17, 0.05, 2.8, ORANGE, -0.55)]


def flame(m, lean=0.35):  # unit flame: height 4, width 2, two crossed plates
    pts = [(0, 0), (0.5, 0.14), (0.42, 0.4), (0.16, 0.62), (0.34, 0.82), (lean, 1.0), (0.02, 0.8), (-0.18, 0.6), (-0.34, 0.74), (-0.5, 0.4), (-0.38, 0.14)]
    bm = bmesh.new()
    prism(bm, [(x * 2.0, y * 4.0, 0) for x, y in pts], 0.1)
    prism(bm, [(0, y * 4.0, x * 1.1) for x, y in pts], 0.08)
    return obj(bm, m)


def jag(m, thick, depth=0.06, span=2.6):  # ragged fire slash, radius 1, XY plane, bulging +Y
    n = 22
    outer, inner = [], []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - span / 2 + span * u
        tooth = 1.16 if i % 3 == 1 else 1.0
        outer.append((math.cos(a) * tooth, math.sin(a) * tooth))
        w = thick * math.sin(math.pi * u) + 0.01
        inner.append((math.cos(a) * (1 - w), math.sin(a) * (1 - w)))
    bm = bmesh.new()
    for i in range(n):
        prism(bm, [(*outer[i], 0), (*outer[i + 1], 0), (*inner[i + 1], 0), (*inner[i], 0)], depth)
    return obj(bm, m)


def slash(k=1.0):  # three layered ragged crescents (red wide, orange, hot edge)
    return [jag(RED, 0.46 * k, 0.05), jag(ORANGE, 0.26 * k, 0.09), jag(HOT, 0.08 * k, 0.13)]


def star_cracks():  # radius 5, XY
    r = random.Random(11)
    paths = []
    for i in range(9):
        a = i / 9 * math.tau + r.uniform(-0.2, 0.2)
        p, pts = V((0, 0, 0)), [(0, 0)]
        for _ in range(4):
            a2 = a + r.uniform(-0.5, 0.5)
            p = p + V((math.cos(a2), math.sin(a2), 0)) * 1.25 * r.uniform(0.8, 1.15)
            pts.append((p.x, p.y))
        paths.append(pts)
    return lines(paths, 0.13, ORANGE, 0.05)


SEAM = [(0, 0), (0.45, 0.2), (-0.3, 0.42), (0.35, 0.66), (-0.12, 0.84), (0, 1.0)]


def fissure():  # a jagged lava line, length 1 along +y (scale y = length)
    def band(w, m, th):
        bm = bmesh.new()
        for (x0, y0), (x1, y1) in zip(SEAM, SEAM[1:]):
            prism(bm, [(x0 - w, y0, 0), (x0 + w, y0, 0), (x1 + w, y1, 0), (x1 - w, y1, 0)], th)
        return obj(bm, m)

    return [band(0.34, ORANGE, 0.05), band(0.12, HOT, 0.09)]


def chunk():
    r = random.Random(len(coll.objects))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.6)
    for v in bm.verts:
        v.co *= r.uniform(0.7, 1.25)
    return obj(bm, ROCK)


def sparks(n, mats=None, size=1.0):
    ms = mats or (ORANGE, HOT, RED)
    return [(diamond(0.14 * size, 0.42 * size, 0.1 * size, ms[i % len(ms)]), rng.random() * math.tau, rng.uniform(2, 8), rng.uniform(3, 9)) for i in range(n)]


def spray(sp, t, t0, p, k=1.0):
    for o, a, r, h in sp:
        u = (t - t0) / 0.65
        s = 1 - ramp(u, 0.6, 1.0) if 0 <= u <= 1 else 0.0
        d = V((math.cos(a), 0, math.sin(a)))
        put(o, along(p + d * r * 0.6 * k * sm(u) + UP * (h * 0.8 * u - 5.0 * u * u) * k, d + UP * 0.8), s)


def rubble(n):
    return [(chunk(), i / n * math.tau + rng.uniform(-0.2, 0.2), rng.uniform(0.5, 1.1)) for i in range(n)]


def fling(rb, t, t0, p, dist=4.5, k=1.0):
    for o, a, s0 in rb:
        u = (t - t0) / 0.75
        q = (1 - ramp(u, 0.65, 1.0)) if 0 <= u <= 1 else 0.0
        out = V((math.cos(a), 0, math.sin(a)))
        put(o, at(p + out * (1.0 + dist * sm(u)) + UP * (5 * u - 5.2 * u * u)) @ yaw(a + u * 6), q * s0 * k)


def flick(t, i):
    return 1 + 0.16 * math.sin(t * 22 + i * 2.1)


def licks(n, mats=(ORANGE, HOT, RED)):  # small rising flames on a patch of ground
    return [(flame(mats[i % len(mats)], 0.35 if i % 2 else -0.35), rng.uniform(-1, 1), rng.uniform(-1, 1), rng.random()) for i in range(n)]


def burn(ls, t, t0, t1, centre, rx, rz, size=0.4):
    for i, (o, x, z, ph) in enumerate(ls):
        u = ((t - t0) * 1.7 + ph) % 1
        s = math.sin(math.pi * u) * window(t, t0, t1, 0.15, 0.3)
        put(o, at(centre + V((x * rx, 0.7 * u, z * rz))) @ yaw(ph * 6 + t * 2), s * size, s * size * flick(t, i), s * size)


def column_at(parts, p, face, q, down, height=1.0, width=1.0, lean=0.35):  # a basalt column rising out of the floor and sinking back
    M = at(p + V((0, -4.6 * height * (1 - q) - 4.6 * height * down, 0))) @ yaw(face) @ Matrix.Rotation(lean, 4, "X")
    on = q > 0.02 and down < 0.98
    group(parts, M, width if on else 0.0, height if on else 0.0, width if on else 0.0)


def dummy(x, z):
    bm = bmesh.new()
    prism(bm, [(-1, -2.5, 0), (1, -2.5, 0), (1, 2.5, 0), (-1, 2.5, 0)], 1.2)
    o = obj(bm, mat("GRW_Straw", (0.30, 0.22, 0.08), 1.0))
    return o, V((x, GY + 2.5, z))


def dummies(*spots):
    ds = [dummy(x, z) for x, z in spots]

    def play(t):
        for o, p in ds:
            put(o, at(p), 1.0)

    return play


def mount(sid, t):
    return world(spec, SEQ, START[sid][0] + t)["MountR"]


def tip_of(sid, t, y):
    return (mount(sid, t) @ T(0, y, 0)).translation


def slash_pose(centre, k, yaw_=-0.6, a0=-20, a1=130):  # a vertical slash plane along the aim line, turned to read from behind
    return (Matrix.Translation(centre) @ Matrix.Rotation(yaw_, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Y")
            @ Matrix.Rotation(math.radians(a0 + (a1 - a0) * k), 4, "Z"))


# ============================================================================================ 1 Cinder Cleave: lava drag, two crossed cuts, three columns
def fx_cleave():
    TD = 9.0
    S = (0.28, 0.50, 0.78)
    show = dummies((0, -TD))
    drag = fissure()
    cut1, cut2 = slash(), slash()
    cols = [basalt() for _ in range(3)]
    hits = [Hit(1.2), Hit(1.3), Hit(1.9)]
    sp = [sparks(14), sparks(14), sparks(28)]
    rb = rubble(8)
    star = star_cracks()
    ls = licks(10)
    hp = V((0, GY + 2.8, -TD + 0.8))

    def step(t):
        show(t)
        z = curve(TRAVEL["Cleave"], t)
        v = 1 - ramp(t, 1.7, 2.2)
        group(drag, at(FEET) @ FLOORM, 0.8 * v if z > 0.2 else 0.0, max(z, 0.01) * v, v if z > 0.2 else 0.0)
        burn(ls, t, 0.2, 2.2, V((0, GY, -2.2)), 0.7, 2.0, 0.35)
        for cut, s_, roll, i in ((cut1, S[0], 0.6, 0), (cut2, S[1], -0.7, 1)):
            k = ramp(t, s_ - 0.08, s_ + 0.06)
            av = window(t, s_ - 0.08, s_ + 0.22, 0.02, 0.14)
            M = Matrix.Translation(V((0, GY + 2.9, -TD + 2.0))) @ Matrix.Rotation(roll, 4, "Z") @ FLOORM @ Matrix.Rotation((0.7 - 1.4 * k) * (1 if i == 0 else -1), 4, "Z")
            group(cut, M, av * 3.4, av * 3.4, av)
        for i, s_ in enumerate(S):
            hits[i].play(t, s_, hp, FW)
            spray(sp[i], t, s_, hp)
        for i, parts in enumerate(cols):
            a = (i - 1) * 1.15
            q = ramp(t, S[2] - 0.04 + 0.03 * i, S[2] + 0.1 + 0.03 * i)
            column_at(parts, V((math.sin(a) * 1.7, GY, -TD - math.cos(a) * 1.0)), a + math.pi, q, ramp(t, 1.75, 2.2), 1.45 if i == 1 else 1.05, 1.0, -0.28)
        put(star, at(V((0, GY + 0.1, -TD))) @ FLOORM, ramp(t, S[2], S[2] + 0.1) * (1 - ramp(t, 1.8, 2.3)) * 0.7)
        fling(rb, t, S[2], V((0, GY, -TD)), 3.5, 0.8)

    return step


# ============================================================================================ 2 Molten Twist: fire cut, spiral winds up turn by turn, bursts
def fx_twist():
    TD = 4.6
    S = 0.30
    show = dummies((0, -TD))
    cut = slash()
    coils = [helix(2.1, 1.5, 1.9, 1.15, 0.34, m, i * 2.2, 36) for i, m in enumerate((RED, ORANGE, HOT, ORANGE))]
    burst_f = [(flame(ORANGE if i % 2 else RED, 0.4), i / 8 * math.tau) for i in range(8)]
    hit, boom = Hit(1.2), Hit(1.9)
    sp, sp2 = sparks(20), sparks(30)
    ls = licks(12)
    T_END = 1.35

    def step(t):
        show(t)
        k = ramp(t, S - 0.1, S + 0.05)
        av = window(t, S - 0.1, S + 0.26, 0.02, 0.14)
        group(cut, slash_pose(V((0, GY + 3.0, -TD + 2.6)), k), av * 3.6)
        hit.play(t, S, V((0, GY + 3, -TD + 0.7)), FW)
        spray(sp, t, S, V((0, GY + 3, -TD)))
        # each wrist twist winds one more coil higher up the target
        for i, o in enumerate(coils):
            born = 0.46 + i * 0.2
            q = ramp(t, born, born + 0.14) * (1 - ramp(t, T_END, T_END + 0.18))
            open_ = 1 + 1.4 * ramp(t, T_END, T_END + 0.18)
            put(o, at(V((0, GY + 0.2 + 1.15 * i, -TD))) @ yaw(t * (9 if i % 2 else -9)), q * open_, q, q * open_)
        for i, (o, a) in enumerate(burst_f):
            q = window(t, T_END, T_END + 0.5, 0.05, 0.28)
            out = V((math.sin(a), 0, math.cos(a)))
            grow = 0.6 + 0.5 * ramp(t, T_END, T_END + 0.25)
            put(o, along(V((0, GY + 3, -TD)) + out * (0.6 + 2.2 * ramp(t, T_END, T_END + 0.4)), out + UP * 0.7), q * grow, q * grow, q * grow)
        boom.play(t, T_END, V((0, GY + 3, -TD)), UP)
        spray(sp2, t, T_END, V((0, GY + 3, -TD)), 1.2)
        burn(ls, t, T_END, 2.75, V((0, GY, -TD)), 1.3, 1.3, 0.55)

    return step


# ============================================================================================ 3 Magma Crusher: crack runs, stones follow, rock jaws shut
def fx_crusher():
    TD = 6.4
    S = 0.60
    show = dummies((0, -TD))
    crack = fissure()
    stones = [(basalt(), (0.8 if i % 2 else -0.8), 1.2 + i * 0.9) for i in range(4)]
    jaw = [basalt() for _ in range(6)]
    pool = [ring(0.4, RED, False), ring(0.1, HOT)]
    core = [flame(HOT, 0.15), flame(ORANGE, -0.3)]
    hit = Hit(1.8)
    sp = sparks(28)
    rb = rubble(8)

    def step(t):
        show(t)
        v = 1 - ramp(t, 1.6, 2.0)
        run = ramp(t, S - 0.16, S)
        group(crack, at(FEET + V((0, 0, -0.8))) @ FLOORM, v if run > 0.02 else 0.0, max(0.01, (TD - 0.8) * run * v), v if run > 0.02 else 0.0)
        for parts, x, z in stones:
            q = ramp(t, S - 0.14 + z * 0.02, S - 0.02 + z * 0.02)
            column_at(parts, V((x, GY, -z)), math.pi / 2 if x > 0 else -math.pi / 2, q, ramp(t, 1.5, 1.9), 0.34, 0.6, 0.45)
        # the jaw: opens outward, snaps shut, then sinks to half height and stays as a cage for the stun
        for i, parts in enumerate(jaw):
            a = i / 6 * math.tau + 0.3
            rise = ramp(t, S - 0.08, S + 0.04)
            snap = ramp(t, S + 0.04, S + 0.12)
            low = ramp(t, 1.2, 1.5)
            h = 1.35 - 0.7 * low
            lean = 0.45 - 0.78 * snap + 0.2 * low
            column_at(parts, V((math.sin(a) * 2.4, GY, -TD + math.cos(a) * 2.4)), a, rise, ramp(t, 2.6, 2.95), h, 1.0, lean)
        for i, o in enumerate(pool):
            r = (2.4 + 0.5 * i) * window(t, S, 2.9, 0.08, 0.3)
            put(o, at(V((0, GY + 0.1 + 0.06 * i, -TD))), r, 1, r)
        for i, o in enumerate(core):
            q = window(t, S + 0.1, 1.15, 0.05, 0.35)
            put(o, at(V((0, GY, -TD))) @ yaw(t * 5 + i * 2), q * 0.9, q * 1.7 * flick(t, i), q * 0.9)
        hit.play(t, S + 0.1, V((0, GY + 3.4, -TD)), UP)
        spray(sp, t, S + 0.1, V((0, GY + 4.5, -TD)))
        fling(rb, t, S, V((0, GY, -TD)), 3.5, 0.8)

    return step


# ============================================================================================ 4 Volcanic Plunge: three plants, three rings
def fx_plunge():
    S = (0.7, 1.1, 1.5)
    show = dummies((0, -6.0), (5.0, -3.0), (-5.0, -3.0))
    C0 = V((0, GY, -2.4))
    inner = [basalt() for _ in range(6)]
    mid = [basalt() for _ in range(9)]
    outer = [basalt() for _ in range(12)]
    geys = [(rod(0.5, ORANGE, 6), rod(0.22, HOT, 6), i / 5 * math.tau + 0.5) for i in range(5)]
    cracks = [star_cracks(), star_cracks(), star_cracks()]
    waves = [ring(0.1, ORANGE), ring(0.1, RED), ring(0.12, ORANGE)]
    hits = [Hit(1.0), Hit(1.4), Hit(2.0)]
    sps = [sparks(12), sparks(18), sparks(32)]
    rb = rubble(12)

    def step(t):
        show(t)
        for ring_, radius, s_, h, w in ((inner, 3.0, S[0], 0.55, 0.75), (mid, 6.2, S[1], 0.95, 0.9), (outer, 10.0, S[2], 1.45, 1.0)):
            for i, parts in enumerate(ring_):
                a = i / len(ring_) * math.tau + radius
                q = ramp(t, s_ + 0.006 * i, s_ + 0.12 + 0.006 * i)
                column_at(parts, C0 + V((math.sin(a) * radius, 0, math.cos(a) * radius)), a, q, ramp(t, 2.5, 2.95), h, w, 0.18)
        for i, o in enumerate(cracks):
            r = (0.6, 1.25, 2.1)[i]
            put(o, at(C0 + V((0, 0.05 + 0.03 * i, 0))) @ yaw(i * 0.35) @ FLOORM, r * ramp(t, S[i], S[i] + 0.08) * (1 - ramp(t, 2.6, 3.1)))
        for i, o in enumerate(waves):
            r = (4.0, 7.5, 11.0)[i] * ramp(t, S[i], S[i] + 0.25)
            put(o, at(C0 + V((0, 0.25, 0))), r * window(t, S[i], S[i] + 0.4, 0.02, 0.18), 1, r * window(t, S[i], S[i] + 0.4, 0.02, 0.18))
        for o1, o2, a in geys:
            q = window(t, S[2] + 0.05, S[2] + 0.75, 0.08, 0.3)
            p = C0 + V((math.sin(a) * 8.0, 0, math.cos(a) * 8.0))
            put(o1, at(p) @ yaw(t * 4), q * 1.3, 11.0 * q, q * 1.3)
            put(o2, at(p) @ yaw(-t * 4), q * 1.3, 13.5 * q, q * 1.3)
        for i, s_ in enumerate(S):
            hits[i].play(t, s_, C0 + V((0, 1.0, 0)), UP)
            spray(sps[i], t, s_, C0 + V((0, 0.8, 0)), 0.7 + 0.35 * i)
        fling(rb, t, S[2], C0, 6.0, 0.9)

    return step


# ============================================================================================ 5 Flame Wave: a scythe of fire, a wave that flows, spikes close it
def fx_wave():
    S = 0.35
    show = dummies((-3.0, -8.0), (3.0, -11.0), (0, -14.0))
    sweep = slash(1.15)
    front = [slash(0.9), slash(0.7)]
    tongues = [(flame((ORANGE, RED, HOT)[i % 3], 0.4 if i % 2 else -0.4), -7.0 + i * 1.0, rng.uniform(-0.4, 0.4)) for i in range(15)]
    spikes = [basalt() for _ in range(9)]
    edge = [fissure(), fissure()]
    ls = licks(30)
    sp = sparks(30)

    def step(t):
        show(t)
        k = ramp(t, S - 0.12, S + 0.06)
        av = window(t, S - 0.12, S + 0.2, 0.02, 0.12)
        group(sweep, at(V((0, GY + 2.2, -1.0))) @ FLOORM @ Matrix.Rotation(1.0 - 2.0 * k, 4, "Z"), av * 5.2, av * 5.2, av)
        go = ramp(t, S, S + 0.45)
        z = -3.0 - 13.0 * go
        v = window(t, S, S + 0.75, 0.04, 0.25)
        for i, parts in enumerate(front):
            M = at(V((0, GY + 0.9 + 0.9 * i, z + 1.6 * i))) @ Matrix.Rotation(-math.pi / 2 + 0.35, 4, "X")
            group(parts, M, v * (8.0 - 1.5 * i), v * (4.2 - i), v)
        for i, (o, x, dz) in enumerate(tongues):
            put(o, at(V((x, GY, z + 1.2 + dz + abs(x) * 0.3))) @ Matrix.Rotation(0.45, 4, "X"), v, v * (1.0 - abs(x) * 0.06) * flick(t, i), v)
        for i, parts in enumerate(spikes):
            x = -7.2 + 1.8 * i
            q = ramp(t, S + 0.42 + abs(x) * 0.012, S + 0.52 + abs(x) * 0.012)
            column_at(parts, V((x, GY, -16.0 + abs(x) * 0.28)), math.pi, q, ramp(t, 1.5, 1.95), 0.75 + 0.35 * (i % 2), 0.9, -0.3)
        for i, parts in enumerate(edge):
            x = -8.0 if i == 0 else 8.0
            q = 1 - ramp(t, 1.9, 2.35)
            group(parts, at(V((x * 0.1, GY + 0.1, -1.5))) @ yaw(-x / 8.0 * 0.45) @ FLOORM, 0.55 * q if go > 0.05 else 0.0, max(0.01, 15.0 * go * q), q if go > 0.05 else 0.0)
        burn(ls, t, S + 0.2, 2.35, V((0, GY, -9.0)), 6.5, 6.5, 0.45)
        spray(sp, t, S + 0.45, V((0, GY + 1.5, -15.0)))

    return step


# ============================================================================================ 6 Leap Slam: spiral up, floor breaks, two rings and a fire wall
def fx_leap():
    S = 0.80
    show = dummies((5.5, -3.0), (-5.5, -3.0), (0, -7.0))
    twist = [helix(1.3, 3.0, 7.5, 1.7, 0.5, m, i * math.tau / 3, 48) for i, m in enumerate((RED, ORANGE, HOT))]
    inner = [basalt() for _ in range(8)]
    outer = [basalt() for _ in range(14)]
    wall = [(flame((RED, ORANGE, RED)[i % 3], 0.4 if i % 2 else -0.4), i / 18 * math.tau) for i in range(18)]
    claws = [(jag(ORANGE if i % 2 else RED, 0.24, 0.06, 1.6), i / 6 * math.tau) for i in range(6)]
    crater = [star_cracks(), star_cracks()]
    waves = [ring(0.14, RED), ring(0.08, HOT)]
    boom = Hit(2.1)
    sp = sparks(40)
    rb = rubble(14)

    def step(t):
        show(t)
        p = V((0, GY + curve(LIFT, t), 0))
        q = window(t, 0.25, S + 0.3, 0.2, 0.2)
        for o in twist:
            flat_ = 1 - 0.55 * ramp(t, S, S + 0.25)
            wide = 1 + 0.7 * ramp(t, S, S + 0.25)
            put(o, at(p + V((0, 0.1, 0))) @ yaw(t * 9), q * wide, q * flat_, q * wide)
        down = ramp(t, 2.3, 2.75)
        for ring_, radius, lag, h, w, lean in ((inner, 4.2, 0.0, 0.3, 1.3, 0.85), (outer, 8.8, 0.09, 0.5, 2.0, 1.05)):  # slabs tipped outward = a crater
            for i, parts in enumerate(ring_):
                a = i / len(ring_) * math.tau + radius
                qq = ramp(t, S + lag + 0.006 * i, S + lag + 0.12 + 0.006 * i)
                column_at(parts, FEET + V((math.sin(a) * radius, 0, math.cos(a) * radius)), a, qq, down, h, w, lean)
        for i, o in enumerate(crater):
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(i * 0.4) @ FLOORM, (2.0, 1.1)[i] * ramp(t, S, S + 0.1) * (1 - ramp(t, 2.45, 2.9)))
        out_r = 2.5 + 8.5 * ramp(t, S + 0.05, S + 0.45)
        wv = ramp(t, S, S + 0.08) * (1 - ramp(t, 1.55, 2.1))
        for i, (o, a) in enumerate(wall):
            out = V((math.sin(a), 0, math.cos(a)))
            put(o, at(FEET + out * out_r) @ yaw(a) @ Matrix.Rotation(0.35, 4, "X"), wv, wv * flick(t, i), wv)
        for o, a in claws:
            c = window(t, S, S + 0.55, 0.04, 0.3)
            M = at(FEET + V((0, 0.4, 0))) @ yaw(a + 3.0 * ramp(t, S, S + 0.5)) @ FLOORM
            put(o, M, c * (2 + 6.5 * ramp(t, S, S + 0.4)))
        for i, o in enumerate(waves):
            r = (1.5 + (9.5 - 2.5 * i) * ramp(t, S + 0.04 * i, S + 0.35)) * window(t, S, 2.0, 0.02, 0.4)
            put(o, at(FEET + V((0, 0.2 + 0.06 * i, 0))), r, 1, r)
        boom.play(t, S, V((0, GY + 1.0, -1.5)), UP)
        spray(sp, t, S, V((0, GY + 0.8, 0)), 1.2)
        fling(rb, t, S, V((0, GY, 0)), 6.0)

    return step


# ============================================================================================ buffs: emblem flat to the screen + pieces on the body only
EMBLEMS = []


def emblem(symbol):
    pivot = bpy.data.objects.new("GRW_EmblemPivot_%d" % len(EMBLEMS), None)
    coll.objects.link(pivot)
    pivot.location = to_bl(T(0, GY + 10.6, 0)).translation
    con = pivot.constraints.new("COPY_ROTATION")
    EMBLEMS.append((pivot, con))

    def flat(polys, m, depth, spin=0.0):
        bm = bmesh.new()
        for poly in polys:
            prism(bm, [(x, y, 0) for x, y in poly], 0.04)
        _n[0] += 1
        me_ = bpy.data.meshes.new("GRW_E%d" % _n[0])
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
    teeth = []  # eight flame tongues, all swept the same way
    for i in range(8):
        a = i / 8 * math.tau
        pts = [(1.98, -0.34), (2.3, -0.1), (2.72, 0.42), (2.24, 0.24), (1.98, 0.3)]
        teeth.append([(math.cos(a) * r - math.sin(a) * w, math.sin(a) * r + math.cos(a) * w) for r, w in pts])
    parts = [flat(disc, DEEP, -0.1), flat(arc(1.78, 2.02, 0, math.tau, 48) + teeth, ORANGE, 0.0, 0.7),
             flat(arc(1.46, 1.66, 0.3, 2.9), HOT, 0.03, -1.8), flat(arc(1.5, 1.6, 3.5, 5.6), RED, 0.04, -1.8)]
    if symbol == "blade":  # an upright blade wrapped by two flame licks
        parts.append(flat([[(-0.28, -0.5), (0.28, -0.5), (0.24, 0.85), (0, 1.4), (-0.24, 0.85)], rect(-0.75, -0.74, 0.75, -0.5), rect(-0.14, -1.3, 0.14, -0.74)], HOT, 0.14))
        parts.append(flat([[(s * x, y) for x, y in ((0.42, -0.35), (1.15, 0.05), (1.0, 0.55), (1.22, 1.05), (0.62, 0.62), (0.7, 0.2))] for s in (-1, 1)], ORANGE, 0.12))
    elif symbol == "fang":  # two upper and two lower fangs: rage
        parts.append(flat([[(s * x, y) for x, y in ((0.2, 1.0), (1.05, 1.1), (0.62, -0.55))] for s in (-1, 1)], HOT, 0.14))
        parts.append(flat([[(s * x, y) for x, y in ((0.0, -1.2), (0.62, -1.05), (0.24, -0.05))] for s in (-1, 1)], RED, 0.12))
    else:  # ember heart
        heart = [(0, -1.2), (0.95, -0.25), (1.15, 0.45), (0.85, 0.95), (0.4, 0.95), (0, 0.5), (-0.4, 0.95), (-0.85, 0.95), (-1.15, 0.45), (-0.95, -0.25)]
        parts.append(flat([heart], RED, 0.1))
        parts.append(flat([[(-0.18, -0.6), (0.38, -0.12), (0.2, 0.18), (0.34, 0.55), (0, 0.22), (-0.3, 0.3), (-0.36, -0.2)]], HOT, 0.18))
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
    rs = [ring(0.12, ORANGE), ring(0.07, HOT)]

    def play(t, t0, t1):
        for i, o in enumerate(rs):
            r = (1.6 + 1.5 * ramp(t, t0, t0 + 0.3) - 0.5 * i) * window(t, t0, t1, 0.1, 0.3)
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(t * (1.5 if i == 0 else -2.0)), r, 1.0, r)

    return play


def fx_blazing():
    S = 0.50
    snakes = [helix(1.7, 0.9, 5.0, 1.6, 0.22, m, i * math.pi, 44) for i, m in enumerate((ORANGE, RED))]
    blade_f = [flame((HOT, ORANGE, RED)[i % 3], 0.4 if i % 2 else -0.4) for i in range(6)]
    em, feet, sp = emblem("blade"), feet_rings(), sparks(16, None, 0.8)

    def step(t):
        up = ramp(t, 0.05, S)
        v = window(t, 0.05, S + 0.35, 0.1, 0.25)
        for o in snakes:
            put(o, at(FEET) @ yaw(t * 7), v, v * up, v)
        q = ramp(t, S - 0.05, S + 0.15) * (1 - ramp(t, 2.6, 2.95))
        M = mount("Blazing", t)
        axis = (M.to_3x3() @ UP).normalized()
        for i, o in enumerate(blade_f):
            p = (M @ T(0, 1.1 + i * 0.55, 0)).translation
            side = axis.orthogonal().normalized() * (0.18 if i % 2 else -0.18)
            put(o, along(p + side, (UP * 1.0 + axis * 0.7), t * 6 + i), q * 0.4, q * 0.42 * flick(t, i), q * 0.4)
        em(t, S, 2.85)
        feet(t, S - 0.1, 2.85)
        spray(sp, t, S, FEET + V((0, 4.5, 0)), 0.7)

    return step


def fx_rage():
    S = 0.55
    plates = [(chunk(), i / 8 * math.tau) for i in range(8)]
    star = star_cracks()
    inward = [(flame(RED if i % 2 else ORANGE, 0.35), i / 10 * math.tau) for i in range(10)]
    shoulders = [(flame((RED, ORANGE)[i % 2], 0.45 if i < 3 else -0.45), (i % 3), -1 if i < 3 else 1) for i in range(6)]
    em, feet, sp = emblem("fang"), feet_rings(), sparks(22, (RED, ORANGE, RED), 0.9)

    def step(t):
        put(star, at(FEET) @ FLOORM, ramp(t, S - 0.2, S - 0.08) * (1 - ramp(t, 1.4, 1.8)) * 0.75)
        for o, a in plates:
            q = window(t, S - 0.2, S + 0.55, 0.08, 0.25)
            lift = 1.6 * ramp(t, S - 0.2, S + 0.3)
            put(o, at(FEET + V((math.sin(a) * 2.9, lift, math.cos(a) * 2.9))) @ yaw(a + t * 2), q * 0.8)
        for i, (o, a) in enumerate(inward):
            k = ramp(t, S - 0.25, S + 0.02)
            q = window(t, S - 0.25, S + 0.1, 0.1, 0.08)
            out = V((math.sin(a), 0, math.cos(a)))
            put(o, along(FEET + V((0, 2.6, 0)) + out * (5.0 - 4.2 * k), out + UP * 0.5), q * 0.55)
        grow = ramp(t, S, S + 0.2) * (1 - ramp(t, 2.6, 2.95))
        torso = world(spec, SEQ, START["Rage"][0] + t)["UpperTorso"]
        rise = 1 + 0.5 * ramp(t, 1.4, 2.4)  # the lower your HP, the taller (shown rising)
        for i, (o, j, side) in enumerate(shoulders):
            p = (torso @ T(side * (0.7 + 0.3 * j), 0.35 - 0.15 * j, 0.75)).translation
            put(o, at(p) @ Matrix.Rotation(-side * (0.35 + 0.22 * j), 4, "Z"), grow * 0.5, grow * (0.7 - 0.12 * j) * rise * flick(t, i), grow * 0.5)
        em(t, S, 2.85)
        feet(t, S - 0.1, 2.85)
        spray(sp, t, S, FEET + V((0, 0.5, 0)), 0.7)

    return step


def fx_heart():
    S = 0.30
    orbit = [diamond(0.28, 0.5, 0.28, (ORANGE, HOT, RED)[i % 3]) for i in range(9)]
    beats = [(ring(0.14, RED), 0.0), (ring(0.1, ORANGE), 0.38)]
    em, feet = emblem("heart"), feet_rings()
    motes = [(diamond(0.1, 0.3, 0.1, ORANGE if i % 2 else HOT), rng.random() * math.tau, math.sqrt(rng.random()), rng.random()) for i in range(18)]

    def step(t):
        pulse = 1 + 0.3 * math.exp(-((t - S - 0.1) / 0.07) ** 2) + 0.3 * math.exp(-((t - S - 0.48) / 0.07) ** 2)
        v = ramp(t, 0.1, S) * (1 - ramp(t, 2.6, 2.95))
        for i, o in enumerate(orbit):
            a = i / 9 * math.tau + t * 2.4
            put(o, at(FEET + V((math.cos(a) * 2.3 * pulse, 2.4 + 0.5 * math.sin(a * 2), math.sin(a) * 2.3 * pulse))), v * 0.8 * pulse)
        for o, lag in beats:
            s_ = S + lag
            r = (1.2 + 6.0 * ramp(t, s_, s_ + 0.4)) * window(t, s_, s_ + 0.5, 0.03, 0.3)
            put(o, at(FEET + V((0, 2.6, 0))), r, 1, r)
        for o, a, r, ph in motes:
            u = ((t - S) * 0.8 + ph) % 1
            s = math.sin(math.pi * u) * window(t, S, 2.8, 0.2, 0.3)
            put(o, at(FEET + V((math.cos(a) * 2.0 * r, 0.2 + 5.0 * u, math.sin(a) * 2.0 * r))), s)
        em(t, S, 2.85)
        feet(t, S - 0.1, 2.85)

    return step


# ============================================================================================ 10 Parry: rock guard, it breaks when hit, two-beat counter
def fx_parry():
    TD = 7.0
    HIT_IN = 1.25
    C1, C2 = 1.4 + 0.22, 1.4 + 0.50
    show = dummies((0, -TD))
    guard = [basalt() for _ in range(3)]
    smoulder = licks(10, (ORANGE, RED))
    rb = rubble(10)
    block = Hit(1.5)
    cut1, cut2 = slash(), slash()
    hits = [Hit(1.3), Hit(1.8)]
    sps = [sparks(14), sparks(16), sparks(28)]

    def step(t):
        show(t)
        for i, parts in enumerate(guard):
            a = (i - 1) * 0.75
            q = ramp(t, 0.15 + 0.03 * i, 0.32 + 0.03 * i)
            broken = ramp(t, HIT_IN, HIT_IN + 0.04)
            column_at(parts, V((math.sin(a) * 2.7, GY, -math.cos(a) * 2.7)), a + math.pi, q, broken, 0.9 if i == 1 else 0.7, 1.1, 0.12)
        burn(smoulder, t, 0.3, HIT_IN, V((0, GY, -2.8)), 2.4, 0.6, 0.4)
        block.play(t, HIT_IN, V((0, GY + 2.6, -2.9)), FW)
        fling(rb, t, HIT_IN, V((0, GY + 1.2, -2.9)), 3.0, 0.8)
        spray(sps[0], t, HIT_IN, V((0, GY + 2.6, -2.9)))
        for cut, s_, roll, i in ((cut1, C1, 0.7, 0), (cut2, C2, -0.6, 1)):
            k = ramp(t, s_ - 0.08, s_ + 0.06)
            av = window(t, s_ - 0.08, s_ + 0.24, 0.02, 0.14)
            M = Matrix.Translation(V((0, GY + 2.9, -TD + 2.0))) @ Matrix.Rotation(roll, 4, "Z") @ FLOORM @ Matrix.Rotation((0.7 - 1.4 * k) * (1 if i == 0 else -1), 4, "Z")
            group(cut, M, av * (3.4 + 0.7 * i), av * (3.4 + 0.7 * i), av)
            hits[i].play(t, s_, V((0, GY + 2.9, -TD + 0.8)), FW)
            spray(sps[i + 1], t, s_, V((0, GY + 2.9, -TD + 0.8)))

    return step


# ============================================================================================ 11 Sanguine Bulwark: six columns, the seams glow redder, it flows back
def fx_bulwark():
    S = 0.50
    BREAK = 2.45
    cols = [basalt() for _ in range(6)]
    foot = [ring(0.12, RED), ring(0.06, ORANGE)]
    glow = [(rod(0.09, RED), rod(0.045, HOT), i / 6 * math.tau + math.pi / 6) for i in range(6)]
    belts = [ring(0.05, RED), ring(0.05, ORANGE)]
    hits = [Hit(1.0), Hit(1.0), Hit(1.0)]
    at_hit = ((1.0, 0.4), (1.5, 2.6), (2.0, 4.6))
    back = [(flame(RED if i % 2 else ORANGE, 0.35), i / 10 * math.tau) for i in range(10)]
    rb = rubble(12)
    boom = Hit(1.6)

    def step(t):
        up = ramp(t, S - 0.2, S)
        broke = ramp(t, BREAK, BREAK + 0.05)
        charge = ramp(t, 0.9, 2.3)
        for i, parts in enumerate(cols):
            a = i / 6 * math.tau
            column_at(parts, FEET + V((math.sin(a) * 3.3, 0, math.cos(a) * 3.3)), a, ramp(t, S - 0.2 + 0.015 * i, S + 0.015 * i), broke, 1.0, 0.95, -0.2)
        for o1, o2, a in glow:  # red light seams between the columns, taller with every hit taken
            h = (1.0 + 3.0 * charge) * up * (1 - broke)
            p = FEET + V((math.sin(a) * 3.0, 0, math.cos(a) * 3.0))
            put(o1, at(p), up * (1 - broke), max(0.01, h), up * (1 - broke))
            put(o2, at(p), up * (1 - broke), max(0.01, h * 0.8), up * (1 - broke))
        for i, o in enumerate(foot):
            r = (4.2 - 0.9 * i) * up * (1 - ramp(t, BREAK, BREAK + 0.3))
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(t * (0.8 if i else -0.8)), r, 1, r)
        for i, o in enumerate(belts):
            r = 3.1 * up * (1 - broke)
            put(o, at(FEET + V((0, 1.0 + 1.8 * i * charge, 0))) @ yaw(t * (1.2 if i else -1.2)), r, 1, r)
        for hit, (s_, a) in zip(hits, at_hit):
            out = V((math.sin(a), 0, math.cos(a)))
            hit.play(t, s_, FEET + out * 3.7 + V((0, 2.6, 0)), out)
        fling(rb, t, BREAK, V((0, GY + 1.5, 0)), 4.0, 0.9)
        boom.play(t, BREAK, V((0, GY + 3.0, 0)), UP)
        for i, (o, a) in enumerate(back):  # the stored fire pours back into the body = the heal
            k = ramp(t, BREAK + 0.05, BREAK + 0.5)
            q = window(t, BREAK + 0.02, BREAK + 0.55, 0.06, 0.15)
            out = V((math.sin(a), 0, math.cos(a)))
            put(o, along(FEET + V((0, 2.8, 0)) + out * (4.6 - 3.9 * k), out + UP * 0.4), q * 0.6)

    return step


# ============================================================================================ basic 3 hits: light fire on 1-2, a little broken ground on 3
def fx_basic():
    TD = 5.5
    O = (0.0, 1.1, 2.2)
    S = (O[0] + 0.36, O[1] + 0.34, O[2] + 0.52)
    show = dummies((0, -TD))
    a = [jag(ORANGE, 0.2, 0.05, 2.2), jag(HOT, 0.07, 0.09, 2.2)]
    b = [jag(RED, 0.2, 0.05, 2.2), jag(ORANGE, 0.08, 0.09, 2.2)]
    hits = [Hit(0.7), Hit(0.7), Hit(1.2)]
    sps = [sparks(6, None, 0.7), sparks(14, None, 0.7), sparks(18)]
    star = star_cracks()
    wave = ring(0.1, ORANGE)
    pops = [basalt() for _ in range(3)]
    rb = rubble(6)

    def step(t):
        show(t)
        k = ramp(t, S[0] - 0.07, S[0] + 0.08)
        av = window(t, S[0] - 0.07, S[0] + 0.2, 0.02, 0.12)
        group(a, slash_pose(V((0, GY + 3.0, -2.4)), k, -0.6, 0, 125), av * 3.0, av * 3.0, av)
        k = ramp(t, S[1] - 0.07, S[1] + 0.08)
        av = window(t, S[1] - 0.07, S[1] + 0.2, 0.02, 0.12)
        group(b, at(V((0, GY + 2.7, -1.2))) @ FLOORM @ Matrix.Rotation(-0.9 + 1.8 * k - 0.4, 4, "Z"), av * 3.4, av * 3.4, av)
        for i, s_ in enumerate(S):
            hits[i].play(t, s_, V((0, GY + (2.9 if i < 2 else 1.4), -TD + 0.8)), UP if i == 2 else FW)
            spray(sps[i], t, s_, V((0, GY + (2.9 if i < 2 else 0.6), -TD + 0.8)), 0.7)
        C0 = V((0, GY, -4.2))
        put(star, at(C0 + V((0, 0.1, 0))) @ FLOORM, ramp(t, S[2], S[2] + 0.07) * (1 - ramp(t, S[2] + 0.5, S[2] + 0.9)) * 0.6)
        r = (1.0 + 3.2 * ramp(t, S[2], S[2] + 0.3)) * window(t, S[2], S[2] + 0.42, 0.02, 0.2)
        put(wave, at(C0 + V((0, 0.2, 0))), r, 1, r)
        for i, parts in enumerate(pops):
            ang = (i - 1) * 1.1
            q = ramp(t, S[2], S[2] + 0.08)
            column_at(parts, C0 + V((math.sin(ang) * 2.0, 0, -math.cos(ang) * 1.6)), ang + math.pi, q, ramp(t, S[2] + 0.4, S[2] + 0.7), 0.45, 0.7, -0.4)
        fling(rb, t, S[2], C0, 2.2, 0.55)

    return step


FX = {"Cleave": fx_cleave, "Twist": fx_twist, "Crusher": fx_crusher, "Plunge": fx_plunge, "Wave": fx_wave, "Leap": fx_leap,
      "Blazing": fx_blazing, "Rage": fx_rage, "Heart": fx_heart, "Parry": fx_parry, "Bulwark": fx_bulwark, "Basic": fx_basic}
SPANS = {}
for sid, _, dur, _ in SKILLS:
    a_ = int(round(START[sid][0] * FPS))
    b_ = int(round((START[sid][0] + dur) * FPS))
    SPANS[sid] = (a_, b_ - 1)
    C.start = a_
    before = set(o.name for o in coll.objects)
    step = FX[sid]()
    for f in range(a_, b_):
        C.frame = f
        step((f - a_) / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b_)
            o.keyframe_insert("hide_render", frame=b_)
scn.timeline_markers.clear()
for sid, label, _, _ in SKILLS:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])

# ------------------------------------------------------------------ LINE LIGHT: light runs ALONG every glowing shape's edges
GLINT = mat("GRW_Glint", (1.0, 0.86, 0.45), 4.0)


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
    if o.type != "MESH" or not o.name.startswith(("SRW", "GRW_")) or o.parent or not o.animation_data or not o.animation_data.action:
        continue
    m_ = o.data.materials[0].name if o.data.materials else ""
    if m_ in ("GRW_Char", "GRW_Rock", "GRW_Straw", "GRW_Ground"):
        continue
    glint_of(o, 0.016)

me = bpy.data.meshes.new("GRW_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-22, 0, 16), (22, 0, 16), (22, 0, -30), (-22, 0, -30))], [], [(0, 1, 2, 3)])
me.materials.append(mat("GRW_Ground", (0.05, 0.05, 0.065), 1.0))
floor_ob = bpy.data.objects.new("GRW_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))

p0 = to_bl(T(0, GY, 0)).translation
fwd = (to_bl(T(0, GY, -6)).translation - p0).normalized()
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
CAMS = (camera("GRA_Side", mid + side * 33 + up * 12, mid + up * 4.6, 40),
        camera("GRA_Game", p0 - fwd * 20 + side * 23 + up * 17, p0 + fwd * 4 + up * 3.6, 40))


def face_emblems(cam):
    for _, con in EMBLEMS:
        con.target = cam


scn.camera = CAMS[1]
face_emblems(CAMS[1])
scn.sync_mode = "FRAME_DROP"

LIST = [(sid, label) for sid, label, _, _ in SKILLS]
LIST = [LIST[-1]] + LIST[:-1]  # basic first


class GRA_OT_play(bpy.types.Operator):
    bl_idname = "gsall.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_GsRework"]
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


class GRA_PT_panel(bpy.types.Panel):
    bl_label = "Greatsword (eruption + fire)"
    bl_idname = "GRA_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "GsRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Cleave", "Blazing", "Parry"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("gsall.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("gsall.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        op = col.operator("gsall.play", text="Play all", icon="PLAY")
        op.sid, op.slow, op.cam = "all", False, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "GRA_Side"), ("Game view", "GRA_Game")):
            op = row.operator("gsall.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


for name in ("GRW_PT_panel", "GRW_OT_play", "GRA_PT_panel", "GRA_OT_play"):  # drop the concept panel and old copies
    old = getattr(bpy.types, name, None)
    if old:
        try:
            bpy.utils.unregister_class(old)
        except RuntimeError:
            pass
bpy.utils.register_class(GRA_OT_play)
bpy.utils.register_class(GRA_PT_panel)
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
                    region.active_panel_category = "GsRework"
                except (AttributeError, TypeError):
                    pass
        area.tag_redraw()
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])
print("[GS ALL] objects", len(coll.objects), "| IK warnings:", WARN or "none")
print("[GS ALL] spans", SPANS)
