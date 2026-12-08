"""NINJA DAGGER skills preview (user 2026-12-09: "2F เท่มาก เอา 2F ทำ skills ให้ฉันดู"). Idle = 2F (right blade reversed,
twirls to a forward grip when a move starts). Kunai A + shuriken 3 "Venom Wheel", shadow ninjas, more beats. Black + venom green.
Built ON TOP of dagger_rework_all.py (rig, cuts, emblems, panel): this file patches its source and overrides the moves/effects.
Preview only. Scene "Idle_NinjaSkills", N panel tab "NinjaSkills".
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_ninja_skills.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# ============================================================================================ 2F idle + new move keys
PRE = r'''
def _idle_2f():
    spec = G["IdleSpec"]("Ninja2F", "2F", 3.6, 36, None,
                         holdR=dict(grip=(0, 0, 0), shaft=(0, -1, 0), forearm=(0, 0, 1)),
                         holdL=dict(grip=(0, 0, 0), shaft=(0, 1, 0), forearm=(0, 0, 1)))
    k = {"root": ((0.0, -0.80, 0.1), (12, 24, 0)), "waist": (-16, 12, 0), "neck": (14, -30, 0),
         "rf": (0.68, -0.68, -20, 0), "lf": (-0.72, 0.72, 55, 0),
         "Rhold": ((0.5, 0.0, -0.75), (0.82, -0.57, 0.05), (-0.5654, -0.7936, 0.2248)),
         "Lhold": ((-0.62, -1.08, 0.78), (0.70, 0.66, 0.26), (-0.1756, -0.1939, 0.9652)),
         "rpole": (1, 0.1, -0.6), "lpole": (-1.0, -0.2, 0.6)}
    spec.ref_torso = G["fk"]({"Root": G["T"](*k["root"][0]) @ G["A"](*k["root"][1]), "Waist": G["A"](*k["waist"])})["UpperTorso"]
    pose = G["solve_idle_key"](k, spec, "2F")
    flip = G["mount_of"]((0, 0, 0), (0, 1, 0), (0, 0, 1)).inverted() @ G["mount_of"](**spec.holdR) @ Matrix.Rotation(-1.34374, 4, "Y")
    return pose, flip


G["IDLE0"], FLIP = _idle_2f()

_s = SKILLS["Stab"][1][:4]
SKILLS["Stab"] = ("DaggerStab", _s + [
    P(0.28, "in", -0.82, -0.40, 16, -6, THRUST_R, REST_L, **LUNGE_FEET),
    P(0.40, "in", -0.86, -0.50, 18, 10, hand(0.80, -0.10, -0.55, (0.1, -0.5, -1.0), (-1, 0, 0)), THRUST_L, **LUNGE_FEET),
    P(0.58, "out", -1.00, 0.10, 18, -30, hand(1.00, -0.45, 0.35, (0.4, -0.8, 0.3), (-1, 0, 0)),
      hand(-0.55, -0.35, -0.75, (-0.2, -0.9, -0.4), (1, 0, 0))),
    P(0.86, "linear", -1.02, 0.12, 19, -34, hand(1.02, -0.45, 0.38, (0.4, -0.8, 0.3), (-1, 0, 0)),
      hand(-0.55, -0.35, -0.75, (-0.2, -0.9, -0.4), (1, 0, 0))),
    P(1.02, "in", -0.55, 0.05, 0, -14, hand(1.35, 0.80, -0.20, (0.6, 0.7, -0.3), (1, 0.6, 0)),
      hand(-1.35, -0.55, -0.20, (-0.7, -0.7, -0.2), (-1, -0.6, 0))),
    P(1.22, "linear", -0.55, 0.05, 0, -14, hand(1.36, 0.82, -0.18, (0.6, 0.7, -0.3), (1, 0.6, 0)),
      hand(-1.36, -0.56, -0.18, (-0.7, -0.7, -0.2), (-1, -0.6, 0))),
    idle(1.50)], [0.28, 0.40, 0.52, 0.64, 0.76], 1.02, 2.5)

HIGH_R = hand(0.75, 0.75, 0.15, (0.2, 0.7, 0.6), (0, -1, -0.5))
SKILLS["Nerve"] = ("DaggerNerve", [idle(0.0, None),
    P(0.16, "out", -0.80, 0.10, 8, -34, HIGH_R, REST_L),
    P(0.30, "in", -0.72, -0.30, 14, 24, hand(0.20, 0.10, -1.45, (-0.1, -0.4, -1.0), (0, -1, 0)), REST_L, **LUNGE_FEET),
    P(0.46, "out", -1.15, 0.0, 24, 0, DOWN_R, DOWN_L),
    P(0.56, "linear", -1.05, 0.10, 14, -24, hand(1.00, 0.10, 0.20, (0.3, 0.3, -0.9), (-1, 0, 0)),
      hand(-0.80, -0.10, -0.60, (-0.2, -0.5, -0.9), (1, 0, 0))),
    P(0.70, "in", -0.66, -0.42, 14, 20, hand(0.30, 0.60, -1.40, (-0.1, -0.1, -1.0), (-1, 0, 0)), REST_L, **LUNGE_FEET),
    P(0.85, "in", -0.70, -0.46, 16, -28, REST_R, hand(-0.30, 0.45, -1.40, (0.1, -0.1, -1.0), (1, 0, 0)), **LUNGE_FEET),
    P(0.96, "out", -0.60, 0.0, 2, -10, hand(0.60, 1.25, -0.20, (0.0, 0.3, -1.0), (0, -1, 0)),
      hand(-0.60, 1.20, -0.20, (0.0, 0.3, -1.0), (0, -1, 0))),
    P(1.08, "in", -1.00, -0.50, 26, -4, hand(0.45, -0.20, -1.35, (0.0, -0.7, -0.7), (0, -1, 0)),
      hand(-0.45, -0.20, -1.35, (0.0, -0.7, -0.7), (0, -1, 0)), **LUNGE_FEET),
    P(1.26, "linear", -1.00, -0.50, 26, -4, hand(0.46, -0.22, -1.34, (0.0, -0.7, -0.7), (0, -1, 0)),
      hand(-0.46, -0.22, -1.34, (0.0, -0.7, -0.7), (0, -1, 0)), **LUNGE_FEET),
    idle(1.60)], [0.32, 0.70, 0.85], 1.08, 2.7)
'''

# the right blade is reversed while standing; it twirls forward as a move starts and back as it ends
FLIPCODE = r'''
SPANS_MOVE = []
for _sid, _ in LIST:
    for _n, _off in ([("B1", BASIC_AT[0]), ("B2", BASIC_AT[1]), ("B3", BASIC_AT[2])] if _sid == "Basic" else [(_sid, 0.0)]):
        SPANS_MOVE.append((START[_sid] + _off, START[_sid] + _off + MOVES[_n]["Keys"][-1]["t"]))


def reverse_weight(t):
    w = 1.0
    for a, b in SPANS_MOVE:
        if a <= t <= b:
            w = min(w, 1.0 - sm((t - a) / 0.09) + sm((t - (b - 0.16)) / 0.16))
    return max(0.0, min(1.0, w))


def moved(spec, move, t):
    W = _iwa(spec, move, t)
    W["MountR"] = W["MountR"] @ Matrix.Identity(4).lerp(FLIP, reverse_weight(t))
    z, y, spin = body(t)
    if z or y or spin:
        B = T(0.0, y, z) @ Matrix.Rotation(spin, 4, "Y")
        W = {k: B @ v for k, v in W.items()}
    return W
'''

# ============================================================================================ ninja props + effects
FXCODE = r'''
def flat_xz(pts, depth, m):
    """a plate lying in XZ (normal +Y)"""
    bm = bmesh.new()
    a = [bm.verts.new((x, -depth, z)) for x, z in pts]
    b = [bm.verts.new((x, depth, z)) for x, z in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([a[i], b[i], b[j], a[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(bm, m)


def star(r, inner, sweep, points=6):
    out = []
    for i in range(points):
        a = i / points * math.tau
        for da, rr in ((0.0, inner), (sweep + 0.5, r), (sweep + 0.72, inner * 1.12)):
            b = a + da * math.tau / points
            out.append((math.cos(b) * rr, math.sin(b) * rr))
    return out


class Wheel:
    """shuriken 3 VENOM WHEEL: six swept points, black plate, venom edge, hub rings"""

    def __init__(self, radius=1.0):
        self.r = radius
        self.p = [flat_xz(star(1.0, 0.46, 0.28), 0.05, BLACK), flat_xz(star(1.12, 0.45, 0.30), 0.02, ACID),
                  torus(0.30, 0.045, ACID, 20), torus(0.52, 0.025, VENOM, 28, gaps=6)]

    def play(self, p, s, spin, normal=None):
        M = along(p, normal if normal is not None else UPV, spin)
        for o in self.p:
            put(o, M, self.r * s)


def kunai_mesh():
    """blade A KUNAI FANG: leaf-diamond spike + ring pommel, tip at +Y, length 1"""
    def slab(poly, depth, m):
        bm = bmesh.new()
        a = [bm.verts.new((x, y, -depth)) for x, y in poly]
        b = [bm.verts.new((x, y, depth)) for x, y in poly]
        bm.faces.new(a[::-1])
        bm.faces.new(b)
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            bm.faces.new([a[i], a[j], b[j], b[i]])
        return obj(bm, m)

    parts = [slab([(0.0, 1.0), (0.13, 0.62), (0.035, 0.42), (-0.035, 0.42), (-0.13, 0.62)], 0.03, BLACK),
             slab([(0.0, 1.06), (0.17, 0.62), (0.05, 0.40), (0.035, 0.42), (0.13, 0.62), (0.0, 1.0), (-0.13, 0.62), (-0.035, 0.42), (-0.05, 0.40), (-0.17, 0.62)], 0.012, ACID),
             slab([(0.0, 0.9), (0.025, 0.62), (0.0, 0.48), (-0.025, 0.62)], 0.037, VENOM),
             slab([(0.035, 0.42), (0.03, 0.16), (-0.03, 0.16), (-0.035, 0.42)], 0.03, SHADE)]
    ring = []
    for i in range(8):
        a, b = i / 8 * math.tau, (i + 1) / 8 * math.tau
        ring.append(slab([(math.cos(a) * 0.1, 0.08 + math.sin(a) * 0.1), (math.cos(b) * 0.1, 0.08 + math.sin(b) * 0.1),
                          (math.cos(b) * 0.062, 0.08 + math.sin(b) * 0.062), (math.cos(a) * 0.062, 0.08 + math.sin(a) * 0.062)], 0.022, MOSS))
    return parts + ring


class Kunai:
    def __init__(self, length=2.6):
        self.len = length
        self.p = kunai_mesh()

    def play(self, p, d, s, roll=0.0):
        d = d.normalized()
        M = along(p - d * self.len * 0.6 * s, d, roll)
        for o in self.p:
            put(o, M, self.len * s)


def ring_at(o, p, r0, r1, t, t0, life):
    put(o, at(p), (r0 + (r1 - r0) * ramp(t, t0, t0 + life * 0.55)) * window(t, t0, t0 + life, 0.02, life * 0.45))


def puff_set(n, r, size):
    return [(blob(rng.uniform(0.5, 1.0) * size, (SMOKE_A, SMOKE_B)[i % 2]), V((rng.uniform(-1, 1), rng.uniform(-0.3, 1), rng.uniform(-1, 1))).normalized() * r * rng.uniform(0.3, 1.0)) for i in range(n)]


def play_puffs(ps, t, t0, p, life=0.55):
    for o, u in ps:
        k = ramp(t, t0, t0 + 0.2)
        s = window(t, t0, t0 + life, 0.04, life * 0.6) * (0.5 + 0.5 * k)
        put(o, at(p + u * k, t), s)


# basic: the same three moves, more cut light, small wheels on the finisher
_basic0 = fx_basic


def fx_basic(tg0):
    old = _basic0(tg0)
    s1, s2, s3 = BASIC_AT[0] + 0.20, BASIC_AT[1] + 0.20, BASIC_AT[2] + 0.34
    extra = [Cut(3.8, 0.12), Cut(3.8, 0.12)]
    wheels = [Wheel(0.75), Wheel(0.75)]

    def step(t, tg):
        old(t, tg)
        extra[0].play(t, s1 + 0.04, 0, NEAR + V((0.2, -0.5, 1.0)), arc_dir(math.radians(142)))
        extra[1].play(t, s2 + 0.04, 0, NEAR + V((-0.2, -0.5, 1.0)), arc_dir(math.radians(38)))
        for i, o in enumerate(wheels):
            sgn = 1 - 2 * i
            k = (t - (s3 - 0.05)) / 0.22
            p = V((sgn * 1.2, GY + 3.4, -0.5)).lerp(NEAR + V((sgn * 0.5, 0.2, 0.3)), max(0.0, min(1.0, k))) + V((sgn * 2.2 * math.sin(math.pi * max(0.0, min(1.0, k))), 0, 0))
            o.play(p, window(t, s3 - 0.05, s3 + 0.3, 0.03, 0.08), t * 30 * sgn, V((0.25 * sgn, 1, 0.5)))

    return step


# 1 Shadow Stab: dash stab, then shadows lunge through the target from every side, one big cross closes it
STAB_FROM = [math.radians(a) for a in (35, 155, 285, 215)]


def fx_stab(tg0):
    _, _, beats, fin, block = SKILLS["Stab"]
    dm = Dummies(((0.0, -15.8),))
    runs = [Cut(12.0, 0.16) for _ in range(3)]
    stabs = [Cut(5.5, 0.22), Cut(5.5, 0.22)]
    lunges = [Cut(11.0, 0.2) for _ in STAB_FROM]
    marks = [torus(1.0, 0.07, ACID, 28, gaps=4) for _ in STAB_FROM]
    smoke = [puff_set(5, 1.1, 0.8) for _ in STAB_FROM]
    late = [Cut(9.0, 0.34), Cut(9.0, 0.34)]
    hits = [Splash(0.55), Splash(0.55)] + [Splash(0.6, 6) for _ in STAB_FROM] + [Splash(1.9, 22)]
    ground = torus(1.0, 0.05, ACID, 48)
    trail = Trail()

    def step(t, tg):
        dm.play(beats + [fin], t)
        trail.play(t, tg, 0.2, fin + 0.1)
        for i, o in enumerate(runs):
            o.play(t, 0.20 + 0.02 * i, 0, V(((i - 1) * 1.1, GY + 1.2 + 1.3 * (i % 2), -7.0)), FW, 1.0)
        stabs[0].play(t, beats[0], fin, FAR + V((0.35, 0.2, 0)), V((0.25, 0.05, -1)))
        stabs[1].play(t, beats[1], fin, FAR + V((-0.35, -0.4, 0)), V((-0.25, -0.05, -1)))
        for i, a in enumerate(STAB_FROM):
            b = [beats[1] + 0.04] + beats[2:]
            b = b[i]
            out = V((math.cos(a), 0, math.sin(a)))
            lunges[i].play(t, b, fin, FAR + V((0, -0.3 + 0.35 * i, 0)), -out + V((0, 0.07 * (-1) ** i, 0)))
            play_puffs(smoke[i], t, b - 0.14, V((0, GY + 2.2, -15.8)) + out * 7.0, 0.4)
            ring_at(marks[i], V((0, GY + 0.2, -15.8)) + out * 7.0, 0.5, 2.2, t, b - 0.14, 0.45)
        for i, o in enumerate(late):
            o.play(t, fin, 0, FAR + V((0, 0.2, 1.4 - 0.2 * i)), arc_dir(math.radians(55 if i == 0 else 125)), 1.1)
        for h, b in zip(hits, beats[:2] + [beats[1] + 0.08] + beats[2:] + [fin]):
            h.play(t, b, FAR)
        ring_at(ground, V((0, GY + 0.2, -15.8)), 1.0, 8.0, t, fin, 0.5)

    return step


# 2 Dancing Blades: wheels orbit out while you spin, kunai plant in a ring, then all snap back to you
def fx_whirl(tg0):
    _, _, beats, fin, block = SKILLS["Whirl"]
    dm = Dummies(PACK)
    centre = V((0, GY, 0))
    area = torus(11.0, 0.1, MOSS, 72, gaps=6)
    wheels = [Wheel(1.5) for _ in range(5)]
    kunai = [Kunai(3.4) for _ in range(10)]
    wires = [Cut(1.0, 0.1) for _ in range(10)]
    rings = [[Cut(r * 0.9, 0.14) for _ in range(6)] for r in (5.0, 8.0, 10.5)]
    hits = [[Splash(0.5, 4) for _ in range(4)] for _ in PACK]
    boom = Splash(1.6, 18)

    def step(t, tg):
        end = block - 0.2
        dm.play(beats + [fin + 0.22], t)
        put(area, at(centre + V((0, 0.1, 0)), t), window(t, 0.15, end, 0.2, 0.3))
        for i, o in enumerate(wheels):
            k = ramp(t, 0.4, 0.9)
            back = ramp(t, fin + 0.06, fin + 0.24)
            a = i / 5 * math.tau + t * 8.0
            r = (1.5 + 8.5 * k) * (1 - back) + 0.6 * back
            o.play(centre + V((math.cos(a) * r, 2.6 + 0.5 * math.sin(a * 2), math.sin(a) * r)), window(t, 0.36, fin + 0.3, 0.08, 0.06), t * 34)
        for j, (r, b) in enumerate(zip((5.0, 8.0, 10.5), beats)):
            for i, o in enumerate(rings[j]):
                a = i / 6 * math.tau + r
                o.play(t, b - 0.08 + 0.025 * i, 0, centre + V((math.cos(a) * r, 2.7, math.sin(a) * r)), V((-math.sin(a), 0.14, math.cos(a))))
        for i, (o, w) in enumerate(zip(kunai, wires)):  # planted one after another round the edge, then pulled home
            a = i / 10 * math.tau + 0.3
            out = V((math.cos(a), 0, math.sin(a)))
            born = beats[0] + 0.05 * i
            fall = ramp(t, born - 0.1, born)
            back = ramp(t, fin + 0.02 + 0.008 * i, fin + 0.2 + 0.008 * i)
            p = (centre + out * 9.2 + V((0, 1.2 + 5.0 * (1 - fall), 0))).lerp(centre + V((0, 3.0, 0)), back * back)
            d = V((out.x * 0.25, -1, out.z * 0.25)).lerp(out, min(1.0, back * 3))
            o.play(p, d, window(t, born - 0.1, fin + 0.24, 0.03, 0.05))
            w.len = max(0.1, (p - centre - V((0, 3.0, 0))).length)
            w.play(t, fin, fin + 0.18, (p + centre + V((0, 3.0, 0))) / 2, p - centre - V((0, 3.0, 0)))
        for j, (x, z) in enumerate(PACK):
            for h, b in zip(hits[j], beats + [fin + 0.1]):
                h.play(t, b + 0.02 * j, V((x, GY + 3.0, z)), UPV)
        boom.play(t, fin + 0.22, centre + V((0, 3.0, 0)), UPV)

    return step


# 3 Nerve Strike: a kunai pins the shadow, you vanish, appear behind and strike the nape
def fx_nerve(tg0):
    _, _, beats, fin, block = SKILLS["Nerve"]
    dm = Dummies(((0.0, -3.9),))
    mid = V((0, GY + 3.0, -3.9))
    foot = V((0, GY + 0.2, -3.9))
    thrown = Kunai(3.2)
    pool = [torus(2.2, 0.35, BLACK, 36), torus(2.9, 0.09, ACID, 40, gaps=6)]
    tendrils = [needle(0.22, 0.22, BLACK) for _ in range(6)]
    gone = [puff_set(12, 2.0, 1.1), puff_set(12, 2.0, 1.1)]
    jabs = [Cut(4.6, 0.22), Cut(4.6, 0.22)]
    nape = [Cut(7.5, 0.34), Cut(7.5, 0.34)]
    hits = [Splash(0.6), Splash(0.7), Splash(0.7), Splash(1.8, 18)]
    pin = Kunai(2.6)

    def step(t, tg):
        end = block - 0.2
        dm.play(beats + [fin], t)
        k = ramp(t, 0.2, beats[0])
        a = V((0.4, GY + 3.6, -0.8))
        b = foot + V((0.0, 0.8, 1.3))
        thrown.play(a.lerp(b, k), b - a, window(t, 0.18, end, 0.03, 0.25))
        v = window(t, beats[0], end, 0.1, 0.25)
        put(pool[0], at(foot, 0), v)
        put(pool[1], at(foot + V((0, 0.05, 0)), t * 2), v)
        for i, o in enumerate(tendrils):  # the pinned shadow climbs the target = the stun
            ang = i / 6 * math.tau + t * 1.5
            top = mid + V((math.cos(ang + 0.9) * 0.9, 0.6 * math.sin(t * 4 + i), math.sin(ang + 0.9) * 0.9))
            low = foot + V((math.cos(ang) * 2.1, 0, math.sin(ang) * 2.1))
            put(o, along((low + top) / 2, top - low), v, (top - low).length * ramp(t, beats[0], beats[0] + 0.2) * (v > 0.02), v)
        play_puffs(gone[0], t, 0.46, V((0, GY + 2.6, 0.0)))
        play_puffs(gone[1], t, 0.52, V((0, GY + 2.6, -7.6)))
        jabs[0].play(t, beats[1], fin, mid + V((-0.2, 1.1, -0.9)), V((0.15, -0.1, 1)))
        jabs[1].play(t, beats[2], fin, mid + V((0.2, 0.9, -0.9)), V((-0.15, -0.1, 1)))
        for i, o in enumerate(nape):
            o.play(t, fin, 0, mid + V((0, 1.0, -1.1)), arc_dir(math.radians(60 if i == 0 else 120)))
        pin.play(mid + V((0, 2.1, -0.4)), V((0, -1, 0.35)), window(t, fin, end, 0.03, 0.25))
        for h, when in zip(hits, beats + [fin]):
            h.play(t, when, mid + V((0, 0.8, 0)))

    return step


# 4 Venom Cyclone: a giant Venom Wheel tears round you three times, leaving poison, then the ring erupts
def fx_cyclone(tg0):
    _, _, beats, fin, block = SKILLS["Cyclone"]
    dm = Dummies(PACK)
    centre = V((0, GY, 0))
    big = Wheel(3.4)
    small = [Wheel(1.1) for _ in range(3)]
    tail = [Cut(6.5, 0.4) for _ in range(30)]
    spikes = [(crystal(rng.uniform(2.0, 4.4), 0.45, (MOSS, VENOM, BLACK)), i / 34 * math.tau, 8.0 + rng.uniform(-1.6, 1.8)) for i in range(34)]
    poison = [torus(8.0, 0.5, MOSS, 64, gaps=7), torus(9.8, 0.09, ACID, 72, gaps=5)]
    drips = [Drip(6) for _ in PACK]
    hits = [[Splash(0.5, 4) for _ in beats] for _ in PACK]
    t0, t1 = 0.40, fin - 0.08

    def ang(u):
        return max(0.0, min(1.0, (u - t0) / (t1 - t0))) * math.tau * 3 - 1.57

    def step(t, tg):
        end = block - 0.2
        dm.play(beats + [fin], t)
        r = 8.0 * ramp(t, t0 - 0.05, t0 + 0.18)
        a = ang(t)
        p = centre + V((math.cos(a) * r, 2.6, math.sin(a) * r))
        grow = window(t, 0.22, t1 + 0.1, 0.18, 0.1)
        if t < t0:
            p = centre + V((0, 6.0, 0))
        big.play(p, grow, t * 30)
        for i, o in enumerate(small):
            b = a - 0.9 - 0.7 * i
            o.play(centre + V((math.cos(b) * r, 2.2 + 0.5 * i, math.sin(b) * r)), window(t, t0 + 0.1, t1 + 0.1, 0.1, 0.1), t * 40)
        for i, o in enumerate(tail):  # the torn path stays in the air until the eruption
            when = t0 + (t1 - t0) * (i + 0.5) / len(tail)
            c = ang(when)
            o.play(t, when, fin, centre + V((math.cos(c) * 8.0, 2.6 + 0.7 * math.sin(c * 2), math.sin(c) * 8.0)), V((-math.sin(c), 0.1, math.cos(c))))
        v = window(t, t0 + 0.3, end, 0.4, 0.3)
        put(poison[0], at(centre + V((0, 0.12, 0)), t), v * 1.0, v * 0.25, v * 1.0)
        put(poison[1], at(centre + V((0, 0.2, 0)), -t * 1.5), v)
        for o, c, rr in spikes:
            born = fin + 0.12 * (c / math.tau)
            up = ramp(t, born, born + 0.1)
            s = up * (1 - 0.8 * ramp(t, fin + 0.55, fin + 0.95)) if born <= t < fin + 0.95 else 0.0
            out = V((math.cos(c), 0, math.sin(c)))
            put(o, along(centre + out * rr + V((0, -0.4, 0)), V((out.x * 0.35, 1, out.z * 0.35))), s)
        for j, ((x, z), drip) in enumerate(zip(PACK, drips)):
            drip.play(t, fin + 0.15, end, V((x, GY, z)))
            for h, when in zip(hits[j], beats):
                h.play(t, when + 0.02 * j, V((x, GY + 3.0, z)), UPV)

    return step


# 5 Hemorrhage: the leap and X cuts, a rain of kunai pins the wounds, then everything tears open
_hemo0 = fx_hemo


def fx_hemo(tg0):
    _, _, beats, fin, block = SKILLS["Hemo"]
    old = _hemo0(tg0)
    mid = V((0, GY + 3.0, -15.8))
    rain = []
    for i in range(9):
        a = i / 9 * math.tau
        rain.append((Kunai(2.8), V((math.cos(a) * (0.7 + 1.5 * (i % 3) / 2), -2.9, math.sin(a) * (0.7 + 1.5 * (i % 3) / 2))), beats[1] + 0.035 * i))
    flash = [Cut(5.0, 0.12) for _ in rain]

    def step(t, tg):
        end = block - 0.2
        old(t, tg)
        for (o, off, when), line in zip(rain, flash):
            fall = ramp(t, when - 0.12, when)
            land = mid + off + V((0, 0.9, 0))
            top = land + V((off.x * 0.8, 8.0, off.z * 0.8))
            o.play(top.lerp(land, fall * fall), land - top, window(t, when - 0.12, end, 0.03, 0.25))
            line.play(t, when, 0, (top + land) / 2, land - top, 0.9)

    return step


# Q Umbral Flash: leap, a ring of kunai slams down, black pillars of shadow flash up from the circle
def fx_umbral(tg0):
    _, _, beats, fin, block = SKILLS["Umbral"]
    dm = Dummies(PACK)
    centre = V((0, GY, 0))
    kunai = [Kunai(3.8) for _ in range(12)]
    seal = [torus(9.5, 0.12, ACID, 72, gaps=3), torus(6.0, 0.09, VENOM, 64, gaps=6), torus(11.0, 0.1, MOSS, 72, gaps=6)]
    lines = [Cut(18.0, 0.22) for _ in range(6)]
    air = [Wheel(1.3) for _ in range(6)]
    shadows = [(needle(0.36, 0.36, BLACK), needle(0.2, 0.2, ACID), rng.random() * math.tau, math.sqrt(rng.random()) * 9.0, rng.uniform(5.0, 9.5)) for _ in range(18)]
    hits = [Splash(0.8, 8) for _ in PACK]
    stun = [torus(1.5, 0.08, ACID, 28, gaps=5) for _ in PACK]

    def step(t, tg):
        end = block - 0.2
        dm.play(beats + [fin], t)
        for i, o in enumerate(air):
            a = i / 6 * math.tau + t * 7
            r = 2.0 + 5.0 * ramp(t, beats[0] - 0.1, beats[1])
            o.play(centre + V((math.cos(a) * r, 7.0, math.sin(a) * r)), window(t, beats[0] - 0.15, beats[2], 0.08, 0.12), t * 36)
        for i, o in enumerate(kunai):
            a = i / 12 * math.tau
            out = V((math.cos(a), 0, math.sin(a)))
            when = beats[1] + 0.012 * i
            fall = ramp(t, when - 0.16, when)
            p = (centre + out * 2.0 + V((0, 8.0, 0))).lerp(centre + out * 9.5 + V((0, 1.2, 0)), fall)
            o.play(p, V((out.x * 0.7, -1, out.z * 0.7)), window(t, beats[0], end, 0.05, 0.25))
        for i, o in enumerate(seal):
            put(o, at(centre + V((0, 0.15 + 0.04 * i, 0)), t * (1.4 - i)), window(t, beats[2] - 0.08, end, 0.15, 0.3))
        for i, o in enumerate(lines):
            a = i / 6 * math.pi
            o.play(t, beats[2] + 0.02 * i, fin, centre + V((0, 0.35, 0)), V((math.cos(a), 0, math.sin(a))))
        for body_, core, a, r, h in shadows:
            when = fin + 0.012 * r
            v = window(t, when, when + 0.5, 0.05, 0.28)
            p = centre + V((math.cos(a) * r, 0, math.sin(a) * r))
            length = h * ramp(t, when, when + 0.1)
            put(body_, along(p + V((0, length / 2, 0)), UPV), v, length * (v > 0.02), v)
            put(core, along(p + V((0, length * 0.62, 0)), UPV), v, length * 0.8 * (v > 0.02), v)
        for j, (x, z) in enumerate(PACK):
            hits[j].play(t, fin, V((x, GY + 3.0, z)), UPV)
            put(stun[j], at(V((x, GY + 5.6, z)), t * 3), window(t, fin + 0.1, end, 0.15, 0.25))

    return step


# 7 Phantom Tempo: little wheels race round the waist (nothing leaves the body)
_tempo0 = fx_tempo


def fx_tempo(tg0):
    _, _, beats, fin, block = SKILLS["Tempo"]
    old = _tempo0(tg0)
    wheels = [Wheel(0.8) for _ in range(3)]

    def step(t, tg):
        old(t, tg)
        v = window(t, fin - 0.2, block - 0.15, 0.2, 0.3)
        for i, o in enumerate(wheels):
            a = i / 3 * math.tau - t * 8
            o.play(V((math.cos(a) * 3.6, GY + 3.6 + 0.8 * math.sin(a), math.sin(a) * 3.6)), v, t * 30)

    return step


# 9 Fade Step: substitution - a log is left where you stood
def log_prop():
    bm = bmesh.new()
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=9, radius1=1.0, radius2=0.92, depth=3.6)
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.pi / 2, 4, "X"), verts=res["verts"])
    wood = obj(bm, STRAW)
    return [wood, torus(0.98, 0.09, SHADE, 18), torus(0.55, 0.06, SHADE, 14)]


def fx_fade(tg0):
    _, _, beats, fin, block = SKILLS["Fade"]
    dm = Dummies(((0.0, -5.0),))
    log = log_prop()
    smoke = puff_set(18, 2.4, 1.2)
    streaks = [Cut(8.6, 0.17) for _ in range(4)]
    cuts = [Cut(4.5, 0.2), Cut(4.5, 0.2)]

    def step(t, tg):
        dm.play((), t)
        v = window(t, 0.14, 1.5, 0.03, 0.35)
        hop = ramp(t, 0.14, 0.34)
        M = at(V((0, GY + 1.9 + 1.2 * math.sin(math.pi * hop), 0.2)), 0.4) @ Matrix.Rotation(0.5 * ramp(t, 0.5, 0.9), 4, "Z")
        put(log[0], M, v)
        put(log[1], M @ Matrix.Translation((0, 1.82, 0)), v)
        put(log[2], M @ Matrix.Translation((0, 1.84, 0)), v)
        play_puffs(smoke, t, 0.12, V((0, GY + 2.4, 0.2)), 0.8)
        for i, o in enumerate(streaks):
            o.play(t, 0.17 + 0.015 * i, 0, V(((i - 1.5) * 0.8, GY + 0.9 + 1.4 * (i % 3), -4.5)), FW)
        for i, o in enumerate(cuts):
            o.play(t, 0.55, 0, V((0, GY + 3.0, 0.4)), arc_dir(math.radians(45 + 90 * i)))

    return step


# 0 Smoke Veil: slam a smoke bomb at your feet, kunai glint inside the cloud
_smoke0 = fx_smoke


def fx_smoke(tg0):
    _, _, beats, fin, block = SKILLS["Smoke"]
    old = _smoke0(tg0)
    ball = [blob(0.55, BLACK), torus(0.62, 0.08, ACID, 18)]
    glint = [Kunai(2.4) for _ in range(4)]

    def step(t, tg):
        old(t, tg)
        S = beats[0]
        k = ramp(t, 0.08, S)
        p = V((1.0, GY + 4.0, -0.4)).lerp(V((0.5, GY + 0.5, -1.2)), k * k)
        v = 1.0 if 0.08 <= t < S else 0.0
        put(ball[0], at(p, t * 9), v)
        put(ball[1], at(p, t * 9) @ Matrix.Rotation(0.5, 4, "X"), v)
        for i, o in enumerate(glint):
            a = i / 4 * math.tau + t * 3.2
            q = V((math.cos(a) * 6.0, GY + 2.8 + math.sin(a * 2), math.sin(a) * 6.0))
            o.play(q, V((-math.sin(a), 0, math.cos(a))), window(t, S + 0.3, block - 0.5, 0.2, 0.3))

    return step


'''

# ============================================================================================ shadow ninjas (copies of the body)
GHOSTS = r'''
SHADOW = glass("DGW_Shadow", (0.004, 0.02, 0.008), 0.82)


def body_matrix(g):
    z, y, spin = body(g)
    return T(0.0, y, z) @ Matrix.Rotation(spin, 4, "Y")


def snapshot(sid, when):
    """the character's pose at that moment, relative to its own root"""
    f = int(round((START[sid] + when) * FPS))
    scn.frame_set(f)
    bpy.context.view_layer.update()
    inv = to_bl(body_matrix(f / FPS)).inverted()
    return [(o.data, inv @ o.matrix_world) for o in CHARACTER if not o.hide_viewport]


def ghost(snap, m):
    out = []
    for data, rel in snap:
        c = bpy.data.objects.new("DGW_Ninja", data)
        coll.objects.link(c)
        for slot in c.material_slots:
            slot.link = "OBJECT"
            slot.material = m
        c.rotation_mode = "QUATERNION"
        out.append((c, rel))
    return out


def key_ghost(g, frame, M, show=True):
    for c, rel in g:
        c.matrix_world = to_bl(M) @ rel
        for path in ("location", "rotation_quaternion", "scale"):
            c.keyframe_insert(path, frame=frame)
        c.hide_viewport = c.hide_render = not show
        c.keyframe_insert("hide_viewport", frame=frame)
        c.keyframe_insert("hide_render", frame=frame)


# 1 Shadow Stab: four shadows appear around the target and drive through it
_stab_beats = SKILLS["Stab"][2]
_lunge = snapshot("Stab", 0.28)
_when = [_stab_beats[1] + 0.04] + _stab_beats[2:]
for a, b in zip(STAB_FROM, _when):
    g = ghost(_lunge, SHADOW)
    out = V((math.cos(a), 0, math.sin(a)))
    face = math.atan2(out.x, out.z)  # the character looks down -Z: turn so that it looks at the target
    centre = V((0.0, 0.0, -15.8))
    f0 = int(round((START["Stab"] + b - 0.14) * FPS))
    f1 = int(round((START["Stab"] + b + 0.12) * FPS))
    key_ghost(g, 0, Matrix.Identity(4), False)
    for f in range(f0, f1 + 1):
        u = f / FPS - START["Stab"]
        r = 7.0 - 11.0 * sm((u - (b - 0.06)) / 0.09)
        p = centre + out * r
        key_ghost(g, f, T(p.x, p.y, p.z) @ Matrix.Rotation(face, 4, "Y"), True)
    key_ghost(g, f1 + 1, Matrix.Identity(4), False)

# 8 Shadow Dance: two shadow clones copy you a beat late
_db = SKILLS["Dance"]
for side_x, delay in ((-3.6, 0.12), (3.6, 0.22)):
    frames = range(int(round((START["Dance"] + 0.25) * FPS)), int(round((START["Dance"] + BLOCK["Dance"] - 0.2) * FPS)))
    snaps = []
    for f in frames:
        src = f - int(round(delay * FPS))
        scn.frame_set(max(src, int(round(START["Dance"] * FPS))))
        bpy.context.view_layer.update()
        snaps.append([o.matrix_world.copy() for o in CHARACTER])
    clones = []
    for o in CHARACTER:
        c = bpy.data.objects.new("DGW_Clone", o.data)
        coll.objects.link(c)
        for slot in c.material_slots:
            slot.link = "OBJECT"
            slot.material = SHADOW
        c.rotation_mode = "QUATERNION"
        c.hide_viewport = c.hide_render = True
        c.keyframe_insert("hide_viewport", frame=0)
        c.keyframe_insert("hide_render", frame=0)
        clones.append(c)
    shift = to_bl(T(side_x, 0.0, 1.4)) @ to_bl(Matrix.Identity(4)).inverted()
    for f, mats in zip(frames, snaps):
        for c, M in zip(clones, mats):
            c.matrix_world = shift @ M
            for path in ("location", "rotation_quaternion", "scale"):
                c.keyframe_insert(path, frame=f)
            c.hide_viewport = c.hide_render = False
            c.keyframe_insert("hide_viewport", frame=f)
            c.keyframe_insert("hide_render", frame=f)
    for c in clones:
        c.hide_viewport = c.hide_render = True
        c.keyframe_insert("hide_viewport", frame=frames[-1] + 1)
        c.keyframe_insert("hide_render", frame=frames[-1] + 1)

for when in (0.14, 0.19, 0.23):
    afterimage("Stab", when, 0.28, GHOST)
for when in (0.28, 0.38, 0.48):
    afterimage("Hemo", when, 0.24, GHOST)
for when in (0.44, 0.48):
    afterimage("Nerve", when, 0.30, GHOST)
for when in (0.50, 0.70, 0.95, 1.20):
    afterimage("Tempo", when, 0.22, GHOST)
for when in (0.17, 0.22, 0.27):
    afterimage("Fade", when, 0.45, GHOST)
for when in (0.36, 0.48, 0.60):
    afterimage("Smoke", when, 0.30, GHOST)

'''

NERVE_BODY = '''            if sid == "Nerve":
                return (-7.6, 0.0, math.pi) if u >= 0.50 else (0.0, 0.0, 0.0)  # stays behind
            if sid == "Fade":'''


def _patch(src, old, new, count=1):
    assert src.count(old) == count, (old, src.count(old))
    return src.replace(old, new)


_src = open(os.path.join(_SCR, "dagger_rework_all.py"), encoding="utf-8").read()
_src = _patch(_src, "ORDER = [\"Stab\"", PRE + "\nORDER = [\"Stab\"")
_a, _b = _src.index("def moved(spec, move, t):"), _src.index('G["idle_world_at"] = moved')
_src = _src[:_a] + FLIPCODE + "\n\n" + _src[_b:]
_src = _patch(_src, '            if sid == "Fade":', NERVE_BODY)
_src = _patch(_src, "FX = {\"Basic\": fx_basic", FXCODE + "FX = {\"Basic\": fx_basic")
_a, _b = _src.index("for when in (0.14, 0.19, 0.23):"), _src.index("scn.timeline_markers.clear()")
_src = _src[:_a] + GHOSTS + _src[_b:]
_src = _src.replace("DaggerReworkAll", "NinjaSkills").replace('bl_category = "DaggerRework"', 'bl_category = "NinjaSkills"')
_src = _src.replace('active_panel_category = "DaggerRework"', 'active_panel_category = "NinjaSkills"')
_src = _src.replace('"Dagger rework (all moves)"', '"Ninja dagger skills"')
_src = _patch(_src, '("Umbral", "6 Umbral Flash"), ("Edge", "7 Shadow Edge"),', '("Umbral", "Q Umbral Flash"), ("Edge", "6 Shadow Edge"),')
_src = _patch(_src, '("Tempo", "8 Phantom Tempo"), ("Dance", "9 Shadow Dance"), ("Fade", "10 Fade Step"), ("Smoke", "11 Smoke Veil")]',
              '("Tempo", "7 Phantom Tempo"), ("Dance", "8 Shadow Dance"), ("Fade", "9 Fade Step"), ("Smoke", "0 Smoke Veil")]')
exec(compile(_src, "dagger_ninja_skills(patched)", "exec"))
