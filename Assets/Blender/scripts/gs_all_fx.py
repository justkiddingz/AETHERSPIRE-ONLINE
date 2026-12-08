"""BLOOD RAGE effects on every redesigned greatsword move (user 2026-12-08 "let me see it with effects"). Preview only.
Crimson-black rage ENERGY (no liquid / gore). Builds the pose scene (gs_all_onehand.py) then adds the effects to the same scene "Idle_GsAll",
so the same side-panel buttons ("Moves") play them.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_all_fx.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
NS = {"__name__": "__gsa__", "bpy": bpy}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(os.path.join(SCR, "gs_all_onehand.py"), encoding="utf-8").read(), NS)
G, T, SEQ, spec, MOVES, start, DUMMY = (NS[k] for k in ("G", "T", "SEQ", "spec", "MOVES", "start", "DUMMY"))
scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, FPS, GY = G["PB"], G["to_bl"], G["FPS"], G["GROUND_Y"]
K = NS["SWORD_SCALE"]

helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
exec(helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")])
BLACK = mat("GBL_Black", (0.012, 0.0, 0.004), 1.0)
DARK = mat("GBL_Dark", (0.13, 0.0, 0.008), 1.0)
BLOOD = mat("GBL_Blood", (0.50, 0.0, 0.012), 1.3)
CRIM = mat("GBL_Crimson", (1.0, 0.02, 0.035), 2.2)
HOT = mat("GBL_Hot", (1.0, 0.42, 0.36), 3.0)
DEEP, GREEN, MINT, WHITE = DARK, BLOOD, CRIM, HOT  # the shared Hit flash uses these names
UP = V((0, 1, 0))
FWD = V((0, 0, -1))
FLOORM = Matrix.Rotation(-math.pi / 2, 4, "X")
_cache = {}


def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def world(t):
    key = round(t, 4)
    if key not in _cache:
        _cache[key] = NS["world"](spec, SEQ, t)
    return _cache[key]


def needle(w, m):  # a four-sided spike from y 0 to y 1, widest low down
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((0, 0, 0), (w, 0.22, 0), (0, 0.22, w), (-w, 0.22, 0), (0, 0.22, -w), (0, 1, 0))]
    for i in range(4):
        a, b = v[1 + i], v[1 + (i + 1) % 4]
        bm.faces.new([v[0], a, b])
        bm.faces.new([v[5], b, a])
    return obj(bm, m)


def stick(o, p, d, length, s=1.0, spin=0.0):
    put(o, along(p, d, spin), s, length * s, s)


def cracks(n, length, m, width, spread=math.tau, face=0.0):
    paths = []
    for i in range(n):
        a = face + (i / n - 0.5) * spread + rng.uniform(-0.2, 0.2)
        p, pts = V((0, 0, 0)), [V((0, 0, 0))]
        for _ in range(4):
            a2 = a + rng.uniform(-0.55, 0.55)
            p = p + V((math.cos(a2), math.sin(a2), 0)) * length / 4 * rng.uniform(0.75, 1.15)
            pts.append(p)
        paths.append(pts)
    bm = bmesh.new()
    for pts in paths:
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            d = (b - a).normalized()
            side = V((-d.y, d.x, 0))
            w0, w1 = width * (1 - j / 4), width * (1 - (j + 1) / 4) + 0.01
            prism(bm, [a + side * w0, b + side * w1, b - side * w1, a - side * w0], 0.05)
    return obj(bm, m)


def run(t0, t1, step):
    """keyframe one effect over its own window only"""
    a, b = max(0, int(t0 * FPS) - 1), int(t1 * FPS) + 2
    C.start = max(a, 1)
    for f in range(a, b + 1):
        C.frame = f
        step(f / FPS)


def effect(t0, t1, build):
    a, b = max(0, int(t0 * FPS) - 1), int(t1 * FPS) + 2
    C.start = max(a, 1)
    C.frame = a
    before = set(o.name for o in coll.objects)
    step = build()
    run(t0, t1, step)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b + 1)
            o.keyframe_insert("hide_render", frame=b + 1)


def blade_points(t):
    M = world(t)["MountR"]
    return (M @ T(0, 2.7 * K, 0)).translation.copy(), (M @ T(0, 4.6 * K, 0)).translation.copy()


# ------------------------------------------------------------------ building blocks
def cut(strike, big=1.0, lead=0.065, tail=0.035):  # a ribbon swept along the REAL blade path
    def build():
        n = 14
        t0, t1 = strike - lead, strike + tail
        raw = [blade_points(t0 + (t1 - t0) * i / n) for i in range(n + 1)]
        layers = ((BLACK, 0.56, 0.18, 1.12), (BLOOD, 0.68, 0.24, 1.05), (CRIM, 0.87, 0.28, 1.02), (HOT, 0.96, 0.30, 1.0))
        segs = []
        for i in range(n):
            for m, inner_k, th, out_k in layers:
                quad = []
                for j in (i, i + 1):
                    base, tip = raw[j]
                    u = j / n
                    taper = math.sin(math.pi * min(0.97, max(0.04, u * 0.9 + 0.06))) ** 0.6
                    inner = tip + (base - tip) * ((1 - inner_k) * 1.3 * taper * min(1.0, big) + 0.03)
                    outer = base + (tip - base) * out_k * (1 + 0.04 * big * taper)
                    if m in (BLACK, BLOOD) and j % 3 == 1:
                        outer = base + (outer - base) * 1.1
                    quad.append((inner, outer))
                (i0, o0), (i1, o1) = quad
                normal = (o0 - i0).cross(i1 - i0)
                normal = normal.normalized() if normal.length > 1e-5 else V((0, 1, 0))
                half = normal * th * 0.28 * big
                mid = (i0 + o0 + i1 + o1) / 4
                bm = bmesh.new()
                ring_ = [bm.verts.new(p - mid) for p in (i0, i1, o1, o0)]
                top = bm.verts.new((o0 + o1) / 2 * 0.65 + (i0 + i1) / 2 * 0.35 + half - mid)
                bot = bm.verts.new((o0 + o1) / 2 * 0.65 + (i0 + i1) / 2 * 0.35 - half - mid)
                for a in range(4):
                    b = (a + 1) % 4
                    bm.faces.new([ring_[a], ring_[b], top])
                    bm.faces.new([ring_[b], ring_[a], bot])
                segs.append((obj(bm, m), mid, t0 + (t1 - t0) * (i + 0.5) / n))
        torn = []
        for i in range(2, n, 3):
            base, tip = raw[i]
            d = (tip - raw[i - 1][1]).normalized() + (tip - base).normalized() * 0.7
            torn.append((needle(0.09 * big, CRIM if i % 2 else BLACK), tip, d.normalized(), t0 + (t1 - t0) * i / n, rng.uniform(0.6, 1.3) * big))

        def step(t):
            for o, mid, born in segs:
                age = t - born
                s = (1 - ramp(age, 0.05, 0.17)) if age >= 0 else 0.0
                put(o, at(mid + V((0, 0.5 * max(0.0, age - 0.1), 0))), s)
            for o, p, d, born, length in torn:
                s = window(t, born, born + 0.32, 0.03, 0.18)
                stick(o, p + d * (3.0 * max(0.0, t - born)), d, length, s)

        return step

    effect(strike - lead, strike + tail + 0.35, build)


def splash(strike, p, size):  # needles and shards thrown out of what was hit
    def build():
        spikes = []
        for i in range(10):
            a = i / 10 * math.tau
            d = V((math.cos(a), math.sin(a), rng.uniform(-0.5, 0.5))).normalized()
            spikes.append((needle(0.13 * size, (CRIM, BLACK, BLOOD)[i % 3]), d, rng.uniform(1.6, 3.2) * size))
        shards = [(diamond(0.10, 0.32, 0.07, (CRIM, BLOOD, HOT)[i % 3]), rng.random() * math.tau, rng.uniform(2, 6) * size, rng.uniform(2, 8))
                  for i in range(int(10 * size))]
        hit = Hit(1.0 * size)

        def step(t):
            k = ramp(t, strike, strike + 0.1)
            s = window(t, strike, strike + 0.28, 0.02, 0.18)
            for o, d, length in spikes:
                stick(o, p + d * (0.2 + 1.5 * k * size), d, length * (0.35 + 0.65 * k), s)
            for o, a, r, h in shards:
                u = (t - strike) / 0.6
                q = 1 - ramp(u, 0.55, 1.0) if 0 <= u <= 1 else 0.0
                d = V((math.cos(a), 0, math.sin(a)))
                put(o, along(p + d * r * 0.7 * sm(u) + UP * (h * 0.7 * u - 5.0 * u * u), d + UP * (0.8 - 1.8 * u)), q)
            hit.play(t, strike, p, FWD)

        return step

    effect(strike, strike + 0.7, build)


def crown(strike, centre, radius, count, height, hold=0.7, arc=math.tau, face=math.pi):  # dark spikes bursting out of the ground
    def build():
        sp = []
        for i in range(count):
            a = face + (i / count - 0.5) * arc + rng.uniform(-0.1, 0.1)
            sp.append((needle(0.55, BLACK), needle(0.30, BLOOD), needle(0.13, CRIM), a, radius * rng.uniform(0.93, 1.07), height * rng.uniform(0.7, 1.15)))

        def step(t):
            q = ramp(t, strike, strike + 0.1)
            s = (1 - ramp(t, strike + hold - 0.25, strike + hold)) if q > 0.02 else 0.0
            for o1, o2, o3, a, r, h in sp:
                side = V((math.sin(a), 0, math.cos(a)))
                d = V((side.x * 0.45, 1, side.z * 0.45))
                p = V((centre.x + side.x * r, GY, centre.z + side.z * r))
                stick(o1, p, d, h * q, s, a)
                stick(o2, p - side * 0.24, d, h * 0.82 * q, s, a)
                stick(o3, p - side * 0.42, d, h * 0.6 * q, s, a)

        return step

    effect(strike, strike + hold, build)


def ground(strike, centre, length, hold=0.8, wave=True, spread=math.tau, face=0.0):  # crimson cracks + a ring running outward
    def build():
        a, b = cracks(10, length, CRIM, 0.2, spread, face), cracks(10, length * 1.1, BLACK, 0.45, spread, face)
        rings = [ring(0.16, BLACK, False), ring(0.07, CRIM, False)] if wave else []

        def step(t):
            v = window(t, strike, strike + hold, 0.05, 0.3)
            put(b, at(V((centre.x, GY + 0.03, centre.z))) @ FLOORM, v * ramp(t, strike, strike + 0.1))
            put(a, at(V((centre.x, GY + 0.1, centre.z))) @ FLOORM, v * ramp(t, strike, strike + 0.13))
            for i, o in enumerate(rings):
                r = (1.2 + (length - 1.5 * i) * ramp(t, strike + 0.04 * i, strike + 0.3)) * window(t, strike, strike + 0.55, 0.02, 0.3)
                put(o, at(V((centre.x, GY + 0.35 + 0.1 * i, centre.z))), r, 1, r)

        return step

    effect(strike, strike + hold, build)


def coat(t0, t1, size=1.0):  # the blade wrapped in rage
    def build():
        a, b = needle(0.34 * size, BLACK), needle(0.2 * size, CRIM)
        drips = [(needle(0.08, CRIM if i % 2 else BLOOD), rng.uniform(0.2, 1.0), rng.random()) for i in range(8)]

        def step(t):
            on = window(t, t0, t1, 0.08, 0.15)
            M = world(t)["MountR"]
            axis = (M.to_3x3() @ UP).normalized()
            root = (M @ T(0, 0.9 * K, 0)).translation
            stick(a, root - axis * 0.1, axis, 4.7 * K, on, t * 5)
            stick(b, root, axis, 4.1 * K + 0.35 * math.sin(t * 17), on, -t * 7)
            for o, u, phase in drips:
                p = (t * 2.4 + phase) % 1
                stick(o, root + axis * (u * 3.6 * K) + UP * (1.1 * p), UP, 0.8, on * math.sin(math.pi * p))

        return step

    effect(t0, t1, build)


def aura(t0, t1, strike, n=24, power=1.0, eyes=True):  # streaks welling up round the body
    def build():
        streaks = [(needle(rng.uniform(0.07, 0.15), (CRIM, BLACK, BLOOD, BLACK)[i % 4]), rng.random() * math.tau, rng.uniform(0.9, 1.9),
                    rng.uniform(0.45, 0.8), rng.random(), rng.uniform(0.9, 2.1)) for i in range(n)]
        ey = [needle(0.07, HOT), needle(0.07, HOT)] if eyes else []
        rings = [ring(0.12, BLOOD), ring(0.05, CRIM)]
        burstn = [(needle(0.2, CRIM if i % 2 else BLACK), i / 14 * math.tau) for i in range(14)]

        def step(t):
            on = window(t, t0, t1, 0.15, 0.25)
            boost = power * (1 + 0.6 * window(t, strike, strike + 0.45, 0.06, 0.3))
            W = world(t)
            base = W["LowerTorso"].translation
            for o, a, r, period, phase, length in streaks:
                p = (t / period + phase) % 1
                ang = a + t * 1.3
                pos = V((base.x + math.cos(ang) * r * (1 - 0.25 * p), GY + 0.1 + 3.6 * p * boost, base.z + math.sin(ang) * r * (1 - 0.25 * p)))
                stick(o, pos, V((-math.sin(ang) * 0.18, 1, math.cos(ang) * 0.18)), length * boost, on * math.sin(math.pi * p))
            Hd = W["Head"]
            for i, o in enumerate(ey):
                eye = (Hd @ T(0.24 if i else -0.24, 0.05, -0.64)).translation
                d = -(Hd.to_3x3() @ FWD) + UP * 0.5 + (Hd.to_3x3() @ V((0.6 if i else -0.6, 0, 0)))
                stick(o, eye, d, 0.9 + 0.2 * math.sin(t * 21 + i), on)
            for i, o in enumerate(rings):
                r = (1.9 + 0.35 * i) * on
                put(o, at(V((base.x, GY + 0.12 + 0.1 * i, base.z))) @ yaw(t * (2.5 if i else -1.6)), r, 1, r)
            k = ramp(t, strike, strike + 0.18)
            for o, a in burstn:
                d = V((math.sin(a), 0.35, math.cos(a))).normalized()
                stick(o, V((base.x, GY + 0.3, base.z)) + d * (1.2 + 3.2 * k * power), d, 2.2 * power, window(t, strike, strike + 0.4, 0.03, 0.26))

        return step

    effect(t0, t1, build)


def rush(t0, t1):  # streaks torn off the body while it dashes
    def build():
        bits = [(needle(rng.uniform(0.1, 0.2), (CRIM, BLACK, BLOOD)[i % 3]), rng.uniform(-0.9, 0.9), rng.uniform(0.3, 3.4), t0 + (t1 - t0) * i / 16) for i in range(16)]

        def step(t):
            for o, x, y, born in bits:
                base = world(born)["LowerTorso"].translation
                stick(o, V((base.x + x, GY + y, base.z)), -FWD, 3.0, window(t, born, born + 0.22, 0.02, 0.15))

        return step

    effect(t0, t1 + 0.25, build)


def wave(t0, z0, z1):  # a crescent of spikes rolling forward along the ground
    def build():
        sp = [(needle(0.42, BLACK), needle(0.2, CRIM), (i - 4) / 4.0) for i in range(9)]
        tail = cracks(7, abs(z1 - z0) * 0.9, CRIM, 0.18, 0.5, math.pi / 2)

        def step(t):
            u = ramp(t, t0, t0 + 0.45)
            s = window(t, t0, t0 + 0.55, 0.03, 0.15)
            z = z0 + (z1 - z0) * u
            for o1, o2, x in sp:
                h = (3.8 - 1.8 * abs(x)) * (0.6 + 0.4 * math.sin(math.pi * min(1, u + 0.15)))
                p = V((x * (2.0 + 1.6 * u), GY, z + abs(x) * 2.2))
                stick(o1, p, V((x * 0.35, 1, -0.55)), h, s)
                stick(o2, p + V((0, 0, 0.35)), V((x * 0.35, 1, -0.55)), h * 0.7, s)
            put(tail, at(V((0, GY + 0.07, z0))) @ FLOORM, window(t, t0 + 0.05, t0 + 0.75, 0.2, 0.25))

        return step

    effect(t0, t0 + 0.8, build)


def shield(t0, t1, dist, radius, tall=False):  # the guard: a wheel of blades in front, or a wall of tall ones
    def build():
        r1, r2 = ring(0.10, CRIM), ring(0.06, BLACK)
        n = 11
        sp = [(needle(0.34 if tall else 0.2, BLACK), needle(0.17 if tall else 0.1, CRIM), i) for i in range(n)]

        def step(t):
            on = window(t, t0, t1, 0.14, 0.2)
            base = world(t)["LowerTorso"].translation
            c = V((base.x, GY + 3.0, base.z - dist))
            if tall:
                for o1, o2, i in sp:
                    a = (i / (n - 1) - 0.5) * 2.4
                    p = V((base.x + math.sin(a) * radius, GY, base.z - math.cos(a) * radius))
                    h = (4.6 + 0.4 * math.sin(t * 9 + i)) * ramp(t, t0, t0 + 0.2 + 0.01 * abs(i - 5))
                    stick(o1, p, UP, h, on)
                    stick(o2, p + V((0, 0, -0.3)), UP, h * 0.75, on)
                put(r1, at(V((base.x, GY + 0.15, base.z))) @ yaw(t), radius * on, 1, radius * on)
                put(r2, at(V((base.x, GY + 0.3, base.z))) @ yaw(-t * 1.4), (radius + 0.4) * on, 1, (radius + 0.4) * on)
            else:
                put(r1, along(c, FWD, t * 2.2), radius * on)
                put(r2, along(c + FWD * 0.1, FWD, -t * 1.6), radius * 1.25 * on)
                for o1, o2, i in sp:
                    a = i / n * math.tau + t * 2.2
                    d = V((math.cos(a), math.sin(a), 0))
                    stick(o1, c + d * radius * on, d, 1.0, on)
                    stick(o2, c + d * radius * on, d, 0.7, on)

        return step

    effect(t0, t1, build)


def circles(t0, p, n=3, size=3.0):  # pressure rings facing the blow
    def build():
        rs = [ring(0.1, (CRIM, BLACK, BLOOD)[i % 3], False) for i in range(n)]

        def step(t):
            for i, o in enumerate(rs):
                s0 = t0 + 0.05 * i
                r = (0.4 + size * ramp(t, s0, s0 + 0.25)) * window(t, s0, s0 + 0.32, 0.02, 0.18)
                put(o, along(p + FWD * (0.7 * i), FWD), r, min(r, 1.4), r)

        return step

    effect(t0, t0 + 0.55, build)


# ------------------------------------------------------------------ the moves
def S(name, t=0.0):
    return start[name] + t


def target(name, y=3.0):
    return V((0.0, GY + y, -DUMMY[name]))


def ahead(t, d):  # a ground point d studs in front of where the body is at time t
    base = world(t)["LowerTorso"].translation
    return V((0.0, GY, base.z - d))


# basic combo
for name, big in (("GreatswordChop1", 0.8), ("GreatswordSweep2", 0.8), ("GreatswordSlam3", 1.15)):
    st = S(name, MOVES[name]["Strike"])
    cut(st, big)
    splash(st, target(name), big * 0.8)
st = S("GreatswordSlam3", 0.52)
ground(st, ahead(st, 5.5), 5.0, 0.7)
crown(st, ahead(st, 5.5), 2.2, 7, 2.2, 0.55)

# 1 cinder cleave
n = "GsCinderCleave"
rush(S(n, 0.12), S(n, 0.28))
for t, big in ((0.28, 0.85), (0.50, 0.85), (0.78, 1.15)):
    cut(S(n, t), big)
    splash(S(n, t), target(n), big * 0.8)
circles(S(n, 0.78), target(n), 3, 3.2)

# 2 molten twist
n = "GsUppercut"
cut(S(n, 0.30), 0.55)
splash(S(n, 0.30), target(n), 0.9)
coat(S(n, 0.14), S(n, 1.34), 0.8)
for i, t in enumerate((0.46, 0.62, 0.78, 0.94)):
    splash(S(n, t), target(n, 2.8 + 0.25 * i), 0.45 + 0.1 * i)
cut(S(n, 1.24), 1.0, 0.10, 0.04)
splash(S(n, 1.22), target(n, 3.6), 1.2)

# 3 magma crusher (side blow)
n = "GsMagmaCrusher"
coat(S(n, 0.22), S(n, 0.62), 1.1)
cut(S(n, 0.60), 1.25)
splash(S(n, 0.60), target(n), 1.3)
circles(S(n, 0.60), target(n), 4, 4.0)


def stun():
    stars = [diamond(0.22, 0.4, 0.22, HOT if i % 2 else CRIM) for i in range(4)]

    def step(t):
        on = window(t, S(n, 0.68), S(n, 1.25), 0.08, 0.15)
        for i, o in enumerate(stars):
            a = t * 7 + i * math.tau / 4
            put(o, at(target(n, 5.2) + V((math.cos(a) * 1.1, 0, math.sin(a) * 1.1))), on)

    return step


effect(S(n, 0.68), S(n, 1.25), stun)

# 4 volcanic plunge: three presses, three rings of spikes
n = "GsPowerSlash"
coat(S(n, 0.14), S(n, 1.95), 0.9)
st = S(n, 0.46)
spot = ahead(st, 3.4)
splash(st, spot + V((0, 0.8, 0)), 0.8)
for t, r, count, h, length in ((0.70, 4.0, 10, 2.6, 4.5), (1.10, 7.5, 16, 3.4, 8.0), (1.50, 11.0, 22, 4.4, 11.5)):
    crown(S(n, t), spot, r, count, h, 0.55 if r < 10 else 0.9)
    ground(S(n, t), spot, length, 0.6 if r < 10 else 1.0)

# 5 flame wave -> rage wave
n = "GsFlameWave"
cut(S(n, 0.35), 1.0, 0.07, 0.08)
splash(S(n, 0.35), ahead(S(n, 0.35), 4.0) + V((0, 0.7, 0)), 0.9)
wave(S(n, 0.37), -4.5, -17.0)

# 6 leap slam: the somersault draws a wheel
n = "GsLeapSlam"
coat(S(n, 0.20), S(n, 0.48), 0.9)
for t in (0.57, 0.66, 0.76):
    cut(S(n, t), 0.75, 0.05, 0.02)
st = S(n, 0.80)
spot = ahead(st, 3.0)
splash(st, spot + V((0, 1.2, 0)), 1.4)
crown(st, ahead(st, 0), 4.2, 11, 3.6, 0.8)
crown(st + 0.09, ahead(st, 0), 8.4, 17, 4.6, 0.8)
ground(st, ahead(st, 0), 10.0, 0.95)

# 7 blazing blade
n = "GsBlazingBlade"
for t in (0.26, 0.38):
    cut(S(n, t), 0.6, 0.06, 0.02)
coat(S(n, 0.40), S(n, 1.0), 1.25)
aura(S(n, 0.40), S(n, 1.0), S(n, 0.50), 10, 0.8, False)

# 8 bloodfire rage
n = "GsBloodfireRage"
aura(S(n, 0.10), S(n, 1.1), S(n, 0.55), 34, 1.25)
ground(S(n, 0.55), ahead(S(n, 0.55), 0), 5.0, 0.55)
coat(S(n, 0.68), S(n, 1.1), 1.0)

# 9 ember heart
n = "GsEmberHeart"
aura(S(n, 0.20), S(n, 0.9), S(n, 0.30), 16, 0.85)
circles(S(n, 0.30), V((0, GY + 3.0, -1.0)), 3, 2.0)

# 10 parry + counter
shield(S("GsParry", 0.18), S("GsParry", 0.68), 2.2, 2.1)
n = "GsParryCounter"
for t, big in ((0.22, 0.95), (0.50, 1.2)):
    cut(S(n, t), big)
    splash(S(n, t), target(n), big)
ground(S(n, 0.50), ahead(S(n, 0.50), 5.0), 4.5, 0.5)

# 11 sanguine bulwark
n = "GsBulwark"
ground(S(n, 0.50), ahead(S(n, 0.50), 2.2), 4.0, 0.55)
shield(S(n, 0.44), S(n, 1.1), 2.4, 3.6, True)
aura(S(n, 0.44), S(n, 1.1), S(n, 0.50), 10, 0.7, False)

# dim stage so the glow reads
gm = bpy.data.objects.get("GsAl_Ground")
if gm and gm.data.materials:
    gm.data.materials[0] = mat("GBL_Ground", (0.16, 0.15, 0.19), 1.0)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.09, 0.085, 0.11)
        sp.region_3d.view_camera_zoom = 30
scn.frame_set(0)
print("[GS FX] objects", len(coll.objects), "frames", scn.frame_end)
