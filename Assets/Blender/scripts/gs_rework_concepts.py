"""GREATSWORD rework - 3 LOOK concepts (Berserker, ember red), each shown on Magma Crusher + Leap Slam. Preview only.
  A molten giant greatsword (the weapon itself, magnified)   B the ground erupts (basalt + lava)   C raging fire (jagged flame)
  exec(open(r"<repo>/Assets/Blender/scripts/gs_rework_concepts.py", encoding="utf-8").read())
Scene "Idle_GsRework", side panel "GsRework" (N): one Play button per concept + 1/3 slow + 2 cameras.
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

src = open(os.path.join(SCR, "greatsword_skills.py"), encoding="utf-8").read()
src = src.replace("GS_SPEC, GS_SEQ, GS_MOVES = run_gs()", "")
G = {"__name__": "gsrw"}
BLOCK = 3.8
MOVE_AT = (("GsMagmaCrusher", 0.0), ("GsLeapSlam", 1.8))
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
    T = G["T"]
    moves = G["build_gs"]()
    IDLE0 = G["IDLE0"]
    keys = []

    def idle_key(t):
        keys.append({"t": round(t, 4), "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE0.items()}})

    for c in range(3):
        for name, off in MOVE_AT:
            t0 = c * BLOCK + off
            first = True
            for k in moves[name]["Keys"]:
                kk = dict(k)
                kk["t"] = round(k["t"] + t0, 4)
                if first and keys:
                    kk["ease"] = "linear"
                    if abs(kk["t"] - keys[-1]["t"]) < 1e-3:
                        keys.pop()
                first = False
                keys.append(kk)
        idle_key((c + 1) * BLOCK)
    seq = {"Strike": 0, "Keys": keys}
    LEAP = G["BODY"].get("GsLeapSlam", {})
    base_iwa = G["_orig_iwa"]

    def lifted(spec, move, t):
        u = (t % BLOCK) - 1.8
        W = base_iwa(spec, move, t)
        if 0 <= u <= 1.6 and LEAP.get("lift"):
            B = T(0, G["curve_v"](LEAP["lift"], u), 0)
            return {k: B @ v for k, v in W.items()}
        return W

    G["idle_world_at"] = lifted
    spec = G["IdleSpec"]("GsRework", "Greatsword looks", 3 * BLOCK, 1, G["axe_pose"], holdR=G["HOLD_R"], meshesR=("Greatsword",),
                         camera=((-9.0, -11.5, 4.4), (0.0, -1.5, 2.2), 34))
    spec.ref_torso = None
    G["build_idle_preview"](spec, seq)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, FPS, GY = G["PB"], G["to_bl"], G["FPS"], G["GROUND_Y"]
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)

helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
helpers = helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")]
exec(helpers)
CHAR = mat("GRW_Char", (0.035, 0.012, 0.01), 1.0)
ROCK = mat("GRW_Rock", (0.075, 0.035, 0.028), 1.0)
RED = mat("GRW_Red", (0.62, 0.025, 0.004), 1.3)
ORANGE = mat("GRW_Orange", (1.0, 0.20, 0.008), 1.7)
HOT = mat("GRW_Hot", (1.0, 0.70, 0.18), 2.8)
DEEP, GREEN, MINT, WHITE = CHAR, RED, ORANGE, HOT

UP = V((0, 1, 0))
TARGET = 4.6
FEET = V((0.0, GY + 0.12, 0.0))
TFOOT = V((0.0, GY + 0.12, -TARGET))
HITP = V((0.0, GY + 3.0, -TARGET))
FLOORM = Matrix.Rotation(-math.pi / 2, 4, "X")  # XY shape laid on the ground, +y = forward
S1, S2 = 0.6, 1.8 + 0.8  # strike times inside a block (Magma Crusher, Leap Slam)


def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def flat_shape(pts, m, th):
    bm = bmesh.new()
    prism(bm, [(x, y, 0) for x, y in pts], th)
    return obj(bm, m)


def lines(paths, width, m, th):  # flat strokes in the XY plane (lava seams)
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


def sparks(n, mats=(ORANGE, HOT, RED)):
    return [(diamond(0.14, 0.42, 0.1, mats[i % len(mats)]), rng.random() * math.tau, rng.uniform(2, 8), rng.uniform(3, 9)) for i in range(n)]


def spray(sp, t, t0, p):
    for o, a, r, h in sp:
        u = (t - t0) / 0.7
        s = 1 - ramp(u, 0.6, 1.0) if 0 <= u <= 1 else 0.0
        d = V((math.cos(a), 0, math.sin(a)))
        put(o, along(p + d * r * 0.6 * sm(u) + UP * (h * 0.8 * u - 5.0 * u * u), d + UP * 0.8), s)


def rock_chunk(r, m=ROCK):  # a lumpy stone
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    for v in bm.verts:
        v.co *= rng.uniform(0.7, 1.25)
    return obj(bm, m)


def basalt(height, width):  # a leaning five-sided column with a lava seam, base at y 0
    def column(w0, w1, h, m, off=0.0):
        bm = bmesh.new()
        a = [bm.verts.new((math.cos(k / 5 * math.tau) * w0, 0, math.sin(k / 5 * math.tau) * w0 + off)) for k in range(5)]
        b = [bm.verts.new((math.cos(k / 5 * math.tau) * w1, h * (1 + 0.12 * (k % 2)), math.sin(k / 5 * math.tau) * w1 + off)) for k in range(5)]
        for k in range(5):
            bm.faces.new([a[k], a[(k + 1) % 5], b[(k + 1) % 5], b[k]])
        bm.faces.new(a[::-1])
        bm.faces.new(b)
        return obj(bm, m)

    return [column(width, width * 0.55, height, ROCK), column(width * 0.28, width * 0.1, height * 0.9, ORANGE, width * 0.78),
            column(width * 0.28, width * 0.1, height * 0.7, ORANGE, -width * 0.78)]


def flame(height, width, m, lean=0.35):  # a curling flame tongue, base at y 0, two crossed plates
    pts = [(0, 0), (0.5, 0.14), (0.42, 0.4), (0.16, 0.62), (0.34, 0.82), (lean, 1.0), (0.02, 0.8), (-0.18, 0.6), (-0.34, 0.74), (-0.5, 0.4), (-0.38, 0.14)]
    bm = bmesh.new()
    prism(bm, [(x * width, y * height, 0) for x, y in pts], 0.1)
    prism(bm, [(0, y * height, x * width * 0.55) for x, y in pts], 0.08)
    return obj(bm, m)


def jag_crescent(m, span=2.6, r=1.0, thick=0.34, n=22, th=0.06):  # a ragged fire slash, radius 1, XY plane, bulging +Y
    outer, inner = [], []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - span / 2 + span * u
        tooth = 1.16 if i % 3 == 1 else 1.0
        outer.append((math.cos(a) * r * tooth, math.sin(a) * r * tooth))
        w = thick * math.sin(math.pi * u) + 0.01
        inner.append((math.cos(a) * (r - w), math.sin(a) * (r - w)))
    bm = bmesh.new()
    for i in range(n):
        prism(bm, [(*outer[i], 0), (*outer[i + 1], 0), (*inner[i + 1], 0), (*inner[i], 0)], th)
    return obj(bm, m)


# ------------------------------------------------------------------ A: the weapon itself, magnified and molten
def molten_sword():  # grip at y 0, blade up to y 10, plate in the XY plane
    return [
        flat_shape([(-1.25, 1.2), (1.25, 1.2), (1.45, 5.2), (1.1, 8.4), (0, 10.6), (-1.1, 8.4), (-0.9, 6.6), (-1.5, 5.6), (-1.15, 4.4)], CHAR, 0.34),
        lines([[(0, 1.4), (0.18, 3.0), (-0.12, 4.6), (0.22, 6.4), (0, 8.2), (0, 9.8)], [(0.18, 3.0), (0.9, 3.8), (1.3, 5.0)],
               [(-0.12, 4.6), (-0.8, 5.3), (-1.35, 5.6)], [(0.22, 6.4), (0.75, 7.4), (0.95, 8.3)]], 0.2, HOT, 0.46),
        lines([[(-1.25, 1.2), (-1.15, 4.4), (-1.5, 5.6), (-0.9, 6.6), (-1.1, 8.4), (0, 10.6), (1.1, 8.4), (1.45, 5.2), (1.25, 1.2)]], 0.12, ORANGE, 0.42),
        flat_shape([(-2.6, 1.6), (-1.5, 0.75), (0, 0.5), (1.5, 0.75), (2.6, 1.6), (1.4, 1.35), (0, 1.2), (-1.4, 1.35)], RED, 0.6),
        flat_shape([(-0.25, -1.1), (0.25, -1.1), (0.25, 0.6), (-0.25, 0.6)], CHAR, 0.4),
        flat_shape([(0, -1.9), (0.55, -1.3), (0, -0.85), (-0.55, -1.3)], ORANGE, 0.5),
    ]


def cracks(n, length, m, width=0.16):  # lava cracks in the XY plane, from the origin
    paths = []
    for i in range(n):
        a = i / n * math.tau + rng.uniform(-0.2, 0.2)
        p, pts = V((0, 0, 0)), [(0, 0)]
        for j in range(4):
            a2 = a + rng.uniform(-0.5, 0.5)
            p = p + V((math.cos(a2), math.sin(a2), 0)) * length / 4 * rng.uniform(0.75, 1.15)
            pts.append((p.x, p.y))
        paths.append(pts)
    return lines(paths, width, m, 0.05)


def concept_a(base):
    sword = molten_sword()
    hit, boom = Hit(1.5), Hit(2.1)
    small = cracks(7, 3.6, ORANGE)
    big = cracks(11, 10.5, ORANGE, 0.24)
    core = cracks(8, 5.5, HOT, 0.12)
    wave = [ring(0.12, ORANGE), ring(0.07, HOT)]
    stunr = [ring(0.1, RED), ring(0.06, HOT)]
    drips = [(diamond(0.14, 0.5, 0.14, ORANGE if i % 2 else HOT), rng.uniform(0, 1), rng.uniform(1.5, 10.0)) for i in range(14)]
    slabs = [(rock_chunk(rng.uniform(0.5, 0.95)), i / 10 * math.tau) for i in range(10)]
    sp1, sp2 = sparks(24), sparks(36)

    def step(t):
        # Magma Crusher: the giant blade rears back with the swing and comes down flat on the target
        s = ramp(t, 0.1, 0.38) * (1 - ramp(t, 1.15, 1.5))
        ang = math.radians(-45 * ramp(t, 0.12, 0.44) + 140 * ramp(t, S1 - 0.12, S1))
        d = V((0, math.cos(ang), -math.sin(ang)))
        pivot = V((1.5, GY + 4.4, 0.8))
        group(sword, along(pivot, d, 0.5), s * 0.82)
        for o, u0, y in drips:
            u = (t * 1.6 + u0) % 1
            put(o, at(pivot + d * y * 0.82 + V((0, -2.4 * u, 0))), s * math.sin(math.pi * u))
        hit.play(t, S1, V((0, GY + 1.6, -TARGET)), UP)
        cs = ramp(t, S1, S1 + 0.08) * (1 - ramp(t, 1.4, 1.75))
        put(small, at(TFOOT) @ FLOORM, cs)
        for i, o in enumerate(stunr):
            r = 1.8 * window(t, S1 + 0.12, 1.75, 0.1, 0.25)
            put(o, at(V((0, GY + 5.6 + 0.4 * i, -TARGET))) @ yaw(t * (6 if i else -6)), r - 0.4 * i * (r > 0), 1, r - 0.4 * i * (r > 0))
        spray(sp1, t, S1, V((0, GY + 1, -TARGET)))
        # Leap Slam: the blade grows over the leaping body and is driven point-first into the ground
        s2 = ramp(t, 2.05, 2.3) * (1 - ramp(t, 3.35, 3.7))
        drop = ramp(t, S2 - 0.12, S2)
        tip = V((0, GY + 4.5 * (1 - drop) - 1.2, -3.2))
        if s2 > 0:
            group(sword, along(tip + V((0, 10.6 * 0.9, 0)), V((0, -1, 0)), 0.65), s2 * 0.9)
        boom.play(t, S2, V((0, GY + 1.0, -3.2)), UP)
        v = ramp(t, S2, S2 + 0.1) * (1 - ramp(t, 3.4, 3.75))
        put(big, at(V((0, GY + 0.1, -3.2))) @ FLOORM, v * ramp(t, S2, S2 + 0.14))
        put(core, at(V((0, GY + 0.16, -3.2))) @ FLOORM @ Matrix.Rotation(0.4, 4, "Z"), v)
        for i, o in enumerate(wave):
            r = (1.5 + (10 - 2.5 * i) * ramp(t, S2 + 0.05 * i, S2 + 0.35)) * window(t, S2, 3.4, 0.02, 0.4)
            put(o, at(FEET + V((0, 0.2 + 0.06 * i, 0))), r, 1, r)
        for o, a in slabs:
            u = (t - S2) / 0.8
            q = (1 - ramp(u, 0.65, 1.0)) if 0 <= u <= 1 else 0.0
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, at(V((0, GY, -3.2)) + out * (2 + 4.5 * sm(u)) + UP * (5 * u - 5.2 * u * u)) @ yaw(a + t * 5), q)
        spray(sp2, t, S2, V((0, GY + 0.8, -3.2)))

    return step


# ------------------------------------------------------------------ B: the ground erupts - basalt and lava
def concept_b(base):
    fissure = [lines([[(0, 0), (0.45, 1.0), (-0.3, 2.1), (0.35, 3.2), (0, TARGET)]], 0.34, ORANGE, 0.06),
               lines([[(0, 0), (0.45, 1.0), (-0.3, 2.1), (0.35, 3.2), (0, TARGET)]], 0.13, HOT, 0.1)]
    stones = [(basalt(rng.uniform(0.8, 1.5), 0.35), (0.7 if i % 2 else -0.7), 0.8 + i * 0.75) for i in range(4)]
    cage = [(basalt(rng.uniform(4.2, 6.0), 0.7), i / 6 * math.tau) for i in range(6)]
    pool = [ring(0.5, RED, False), ring(0.1, HOT)]
    hit, boom = Hit(1.4), Hit(2.1)
    inner = [(basalt(rng.uniform(2.0, 3.0), 0.55), i / 8 * math.tau) for i in range(8)]
    outer = [(basalt(rng.uniform(3.6, 5.2), 0.85), i / 12 * math.tau + 0.2) for i in range(12)]
    big = cracks(10, 10.0, ORANGE, 0.3)
    geysers = [(rod(0.55, ORANGE, 6), rod(0.25, HOT, 6), i / 5 * math.tau + 0.5) for i in range(5)]
    wave = [ring(0.14, RED), ring(0.08, ORANGE)]
    sp1, sp2 = sparks(26), sparks(36)

    def step(t):
        # Magma Crusher: a lava crack races to the target and a basalt jaw closes round it
        v = 1 - ramp(t, 1.35, 1.7)
        run = ramp(t, S1 - 0.14, S1)
        group(fissure, at(FEET) @ FLOORM, v if run > 0.02 else 0.0, v * run if run > 0.02 else 0.0, v if run > 0.02 else 0.0)
        for parts, x, z in stones:
            q = ramp(t, S1 - 0.12 + z * 0.02, S1 + z * 0.02) * v
            group(parts, at(V((x, GY, -z))) @ Matrix.Rotation(-0.5 if x > 0 else 0.5, 4, "Z"), q)
        for i, (parts, a) in enumerate(cage):
            q = ramp(t, S1 - 0.02 + 0.012 * i, S1 + 0.1 + 0.012 * i)
            down = ramp(t, 1.4, 1.75)
            out = V((math.sin(a), 0, math.cos(a)))
            M = at(TFOOT + out * 2.3 + V((0, -6 * (1 - q) - 6 * down, 0))) @ yaw(a) @ Matrix.Rotation(-0.3 * q, 4, "X")
            group(parts, M, 1.0 if q > 0.02 and down < 0.98 else 0.0)
        for i, o in enumerate(pool):
            r = (2.1 + 0.5 * i) * window(t, S1, 1.7, 0.08, 0.3)
            put(o, at(TFOOT + V((0, 0.08 * i, 0))), r, 1, r)
        hit.play(t, S1, V((0, GY + 1.6, -TARGET)), UP)
        spray(sp1, t, S1, V((0, GY + 1, -TARGET)))
        # Leap Slam: the landing breaks the floor open - two rings of columns and lava geysers
        put(big, at(FEET + V((0, 0.05, 0))) @ FLOORM, ramp(t, S2, S2 + 0.12) * (1 - ramp(t, 3.4, 3.75)))
        down = ramp(t, 3.3, 3.7)
        for ring_, radius, lag, lean in ((inner, 4.2, 0.0, 0.35), (outer, 8.8, 0.1, 0.45)):
            for i, (parts, a) in enumerate(ring_):
                q = ramp(t, S2 + lag + 0.008 * i, S2 + lag + 0.13 + 0.008 * i)
                out = V((math.sin(a), 0, math.cos(a)))
                M = at(FEET + out * radius + V((0, -6 * (1 - q) - 6 * down, 0))) @ yaw(a) @ Matrix.Rotation(lean, 4, "X")
                group(parts, M, 1.0 if q > 0.02 and down < 0.98 else 0.0)
        for o1, o2, a in geysers:
            q = window(t, S2 + 0.14, S2 + 0.75, 0.08, 0.25)
            p = FEET + V((math.sin(a) * 6.4, 0, math.cos(a) * 6.4))
            put(o1, at(p) @ yaw(t * 4), q, 8.0 * q, q)
            put(o2, at(p) @ yaw(-t * 4), q, 10.0 * q, q)
        for i, o in enumerate(wave):
            r = (1.5 + (10 - 2.5 * i) * ramp(t, S2 + 0.04 * i, S2 + 0.3)) * window(t, S2, 3.3, 0.02, 0.4)
            put(o, at(FEET + V((0, 0.2 + 0.06 * i, 0))), r, 1, r)
        boom.play(t, S2, V((0, GY + 1.0, -2.0)), UP)
        spray(sp2, t, S2, V((0, GY + 0.8, 0)))

    return step


# ------------------------------------------------------------------ C: raging fire - jagged slashes, flame tongues
def concept_c(base):
    slashes = [(jag_crescent(m, 2.7, 1.0, th_, 22, d), s) for m, th_, s, d in ((RED, 0.46, 4.4, 0.05), (ORANGE, 0.26, 4.0, 0.09), (HOT, 0.08, 3.8, 0.13))]
    pyre = [(flame(rng.uniform(4.5, 6.5), rng.uniform(1.8, 2.4), RED if i % 2 else ORANGE), i / 7 * math.tau) for i in range(7)]
    heart = [flame(4.2, 1.6, HOT, 0.15), flame(5.4, 2.2, ORANGE, -0.3)]
    hit, boom = Hit(1.7), Hit(2.1)
    twist = [helix(1.2, 3.2, 8.0, 1.7, 0.55, m, i * math.tau / 3, 48) for i, m in enumerate((RED, ORANGE, HOT))]
    wall = [(flame(rng.uniform(3.2, 5.4), rng.uniform(2.2, 3.0), (RED, ORANGE, RED)[i % 3], rng.uniform(-0.4, 0.4)), i / 18 * math.tau) for i in range(18)]
    claws = [(jag_crescent(ORANGE if i % 2 else RED, 1.6, 1.0, 0.24), i / 6 * math.tau) for i in range(6)]
    wave = [ring(0.16, RED), ring(0.08, HOT)]
    sp1, sp2 = sparks(34), sparks(44)

    def step(t):
        # Magma Crusher: a ragged slash of fire comes down with the blade and bursts into a pyre on the target
        k = ramp(t, S1 - 0.13, S1 + 0.04)
        av = window(t, S1 - 0.13, S1 + 0.28, 0.03, 0.16)
        ang = math.radians(150 * k - 20)
        centre = V((0, GY + 3.2, -1.2))
        for o, s in slashes:
            M = Matrix.Translation(centre + V((0, 0, -1.2 * k))) @ Matrix.Rotation(-0.6, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(ang, 4, "Z")
            put(o, M, av * s)
        flick = lambda i: 1 + 0.16 * math.sin(t * 22 + i * 2.1)
        for i, (o, a) in enumerate(pyre):
            q = ramp(t, S1, S1 + 0.1) * (1 - ramp(t, 1.25, 1.65))
            out = V((math.sin(a), 0, math.cos(a)))
            put(o, at(TFOOT + out * 1.7) @ yaw(a + math.pi / 2 + t) @ Matrix.Rotation(0.18, 4, "X"), q, q * flick(i), q)
        for i, o in enumerate(heart):
            q = ramp(t, S1, S1 + 0.08) * (1 - ramp(t, 1.0, 1.4))
            put(o, at(TFOOT) @ yaw(-t * 5 + i), q, q * flick(i + 7), q)
        hit.play(t, S1, HITP, V((0, 0, -1)))
        spray(sp1, t, S1, HITP)
        # Leap Slam: a fire spiral follows the leap, the landing throws a wall of flame outward
        p = V((0, GY, 0))
        q = window(t, 2.05, S2 + 0.5, 0.2, 0.3)
        for i, o in enumerate(twist):
            put(o, at(p + V((0, 0.2, 0))) @ yaw(t * 9), q * (1 + 0.6 * ramp(t, S2, S2 + 0.3)), q * (1 - 0.55 * ramp(t, S2, S2 + 0.3)), q * (1 + 0.6 * ramp(t, S2, S2 + 0.3)))
        out_r = 2.5 + 6.8 * ramp(t, S2, S2 + 0.38)
        w = ramp(t, S2, S2 + 0.08) * (1 - ramp(t, 3.15, 3.65))
        for i, (o, a) in enumerate(wall):
            out = V((math.sin(a), 0, math.cos(a)))
            put(o, at(FEET + out * out_r) @ yaw(a) @ Matrix.Rotation(0.35, 4, "X"), w, w * flick(i), w)
        for o, a in claws:
            c = window(t, S2, S2 + 0.55, 0.04, 0.3)
            M = at(FEET + V((0, 0.4, 0))) @ yaw(a + 3.0 * ramp(t, S2, S2 + 0.5)) @ FLOORM
            put(o, M, c * (2 + 6.5 * ramp(t, S2, S2 + 0.4)))
        for i, o in enumerate(wave):
            r = (1.5 + (10 - 2.5 * i) * ramp(t, S2 + 0.04 * i, S2 + 0.35)) * window(t, S2, 3.4, 0.02, 0.4)
            put(o, at(FEET + V((0, 0.1 + 0.06 * i, 0))), r, 1, r)
        boom.play(t, S2, V((0, GY + 1.2, 0)), UP)
        spray(sp2, t, S2, V((0, GY + 0.8, 0)))

    return step


CONCEPTS = [("A  Giant molten sword", concept_a), ("B  Ground erupts", concept_b), ("C  Raging fire", concept_c)]
SPANS = []
for i, (label, make) in enumerate(CONCEPTS):
    a, b = int(round(i * BLOCK * FPS)), int(round((i + 1) * BLOCK * FPS))
    SPANS.append((a, b - 1))
    C.start = a
    before = set(o.name for o in coll.objects)
    step = make(i * BLOCK)
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)
scn.timeline_markers.clear()
for i, (label, _) in enumerate(CONCEPTS):
    scn.timeline_markers.new(label, frame=SPANS[i][0])

# floor + target dummy + cameras
me = bpy.data.meshes.new("GRW_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-20, 0, 14), (20, 0, 14), (20, 0, -28), (-20, 0, -28))], [], [(0, 1, 2, 3)])
me.materials.append(mat("GRW_Ground", (0.05, 0.05, 0.065), 1.0))
floor_ob = bpy.data.objects.new("GRW_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))
bm = bmesh.new()
prism(bm, [(-1, -2.5, 0), (1, -2.5, 0), (1, 2.5, 0), (-1, 2.5, 0)], 1.2)
dum = obj(bm, mat("GRW_Straw", (0.30, 0.22, 0.08), 1.0))
dum.matrix_world = to_bl(Matrix.Translation((0, GY + 2.5, -TARGET)))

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
CAMS = (camera("GRW_Side", mid + side * 31 + up * 12, mid + up * 4.4, 40),
        camera("GRW_Game", p0 - fwd * 19 + side * 22 + up * 16, p0 + fwd * 3.5 + up * 3.6, 40))
scn.camera = CAMS[1]
scn.sync_mode = "FRAME_DROP"


class GRW_OT_play(bpy.types.Operator):
    bl_idname = "gsrw.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=0)
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_GsRework"]
        context.window.scene = s
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
            return {"FINISHED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        s.frame_start, s.frame_end = SPANS[self.idx] if self.idx >= 0 else (0, SPANS[-1][1])
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GRW_PT_panel(bpy.types.Panel):
    bl_label = "Greatsword looks"
    bl_idname = "GRW_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "GsRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.4
        for i, (label, _) in enumerate(CONCEPTS):
            row = col.row(align=True)
            op = row.operator("gsrw.play", text=label, icon="PLAY")
            op.idx, op.slow, op.cam = i, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("gsrw.play", text="1/3")
            op.idx, op.slow, op.cam = i, True, ""
        col.separator()
        op = col.operator("gsrw.play", text="Play all", icon="PLAY")
        op.idx, op.slow, op.cam = -1, False, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "GRW_Side"), ("Game view", "GRW_Game")):
            op = row.operator("gsrw.play", text=text, icon="CAMERA_DATA")
            op.idx, op.slow, op.cam = 0, False, cam
        self.layout.label(text="Space = pause")


for cls in (GRW_OT_play, GRW_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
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
scn.frame_start, scn.frame_end = SPANS[0]
scn.frame_set(0)
print("[GS REWORK] objects", len(coll.objects), "| warnings", G["warnings"] or "none", "| spans", SPANS)
