"""GREATSWORD second rework - the WHOLE set in one Blender preview (user 2026-12-08 "do all of them"). Nothing in game yet.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_jaw_all.py", encoding="utf-8").read())
Scene "Idle_GsJawAll", side panel "Moves": one Play button per move + 1/3 slow. Poses: gs_jaw_moves.py. The living jaw is a SKILL effect only.
"""
import bpy, bmesh, math, os, io, contextlib, random, json, hashlib
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "gs_jaw_moves.py"), encoding="utf-8").read())
IDLE = MOVES["Idle"]["Keys"][0]["pose"]
for name in SRC:
    for k in (MOVES[name]["Keys"][0], MOVES[name]["Keys"][-1]):
        k["pose"] = {j: m.copy() for j, m in IDLE.items()}
old = bpy.data.scenes.get("Idle_GsJaw")          # the example preview: not needed any more, it only slows Blender
if old:
    for o in list(old.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.scenes.remove(old)

# ---------------------------------------------------------------- timeline
SEGMENTS = [("0 Idle", "Idle")] + [(LABEL[n], n) for n in SRC]
keys, SPAN_T, start, t = [], [], {}, 0.0
for label, name in SEGMENTS:
    a = t
    start[name] = t
    for k in MOVES[name]["Keys"]:
        keys.append(dict(k, t=round(t + k["t"], 4)))
    t += MOVES[name]["Keys"][-1]["t"] + 0.5
    keys.append({"t": round(t - 0.02, 4), "ease": "linear", "twoHand": 0, "pose": keys[-1]["pose"]})
    SPAN_T.append((label, a, t))
TOTAL = t
SEQ = {"Strike": 0, "Keys": keys}


def curve(c, u):
    if u <= c[0][0]:
        return c[0][1]
    for (a, va), (b, vb) in zip(c, c[1:]):
        if a <= u <= b:
            return va + (vb - va) * (u - a) / (b - a)
    return c[-1][1]


_base_world = G["_orig_iwa"]


def world_of(spec_, seq_, u):
    W = _base_world(spec_, seq_, u)
    grip = G["pose_at"](seq_, min(u, spec_.length))[0].get("Grip")
    if grip is not None:
        W["MountR"] = W["RightHand"] @ grip
    for name, a in start.items():
        if name in TRAVEL and a <= u < a + MOVES[name]["Keys"][-1]["t"]:
            B = T(0, 0, -curve(TRAVEL[name], u - a))
            return {k: B @ m for k, m in W.items()}
    return W


G["idle_world_at"] = world_of
spec = G["IdleSpec"]("GsJawAll", "Greatsword jaw full set", TOTAL, 1, G["axe_pose"], holdR=G["HOLD_R"], meshesR=("Greatsword",),
                     camera=((-22.0, -10.5, 8.5), (0.0, -5.0, 3.6), 32))
spec.ref_torso = None
with contextlib.redirect_stdout(io.StringIO()):
    G["build_idle_preview"](spec, SEQ)
scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, FPS, GY = G["PB"], G["to_bl"], G["FPS"], G["GROUND_Y"]
scn.sync_mode = "FRAME_DROP"

# the held sword: the new WIDE blade (same widening as the game, weapon_floors.py), x1.4
swords = [o for o in coll.objects if o.type == "MESH" and "_Greatsword_" in o.name]
pts = [v.co.copy() for o in swords for v in o.data.vertices]
ext = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
LA = ext.index(max(ext))                                            # blade axis
WA = max((i for i in range(3) if i != LA), key=lambda i: ext[i])    # width axis
sign = 1 if max(p[LA] for p in pts) > -min(p[LA] for p in pts) else -1
unit = max(sign * p[LA] for p in pts) / (1.96 * 0.66)               # mesh units per authored metre (x0.66)
for o in swords:
    o.data = o.data.copy()
    mname = o.data.materials[0].name.lower() if o.data.materials else o.name.lower()
    is_blade = any(c in mname or c in o.name.lower() for c in ("steel", "ember"))
    for v in o.data.vertices:
        zz = sign * v.co[LA] / unit / 0.66
        x = v.co[WA]
        ax, half = abs(x), 0.130 * 0.66 * unit
        if is_blade or zz > 0.5:
            v.co[WA] = math.copysign(ax * 2 if ax <= half + 1e-4 else half * 2 + (ax - half) * 1.25, x)
        elif zz > 0.20 and ax > 0.06 * 0.66 * unit:
            v.co[WA] = math.copysign(0.06 * 0.66 * unit + (ax - 0.06 * 0.66 * unit) * 1.4, x)
        v.co *= K

# ---------------------------------------------------------------- effects (Blood Rage helpers of gs_all_fx.py + the jaw)
NS = {"world": world_of}
DUMMY = {n: DIST[n] for n in SRC}
fx_src = read("gs_all_fx.py")
exec(fx_src[fx_src.index("helpers = open("):fx_src.index("# ------------------------------------------------------------------ the moves")])
STEEL = mat("GJW_Black", (0.035, 0.012, 0.03), 1.0)
EDGEM = mat("GJW_Edge", (0.45, 0.30, 0.34), 1.0)
BONE = mat("GJW_Bone", (0.85, 0.74, 0.58), 1.0)
EYEM = mat("GJW_Eye", (1.0, 0.30, 0.02), 2.5)
JB = 0.42


def poly(pts, t, m):
    bm = bmesh.new()
    prism(bm, [(x, z - JB, 0) for x, z in pts], t)
    return obj(bm, m)


def tooth(a, b, tip, t, m):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((a[0], a[1] - JB, 0), (b[0], b[1] - JB, 0), (tip[0], tip[1] - JB, 0),
                                   ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - JB, -t), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - JB, t))]
    for f in ((0, 3, 2), (3, 1, 2), (0, 2, 4), (4, 2, 1), (0, 4, 3), (3, 4, 1)):
        bm.faces.new([v[i] for i in f])
    return obj(bm, m)


class Jaw:
    """the 'kram asura' head the user picked: two halves hinged at the base, teeth inward, an eye"""
    SEAM = [(0.0, JB)] + [(0.065 * (1 if i % 2 else -1), JB + (2.12 - JB) * i / 9) for i in range(1, 9)] + [(0.0, 2.12), (0.02, 2.22)]
    OUTER = [(0.13, JB), (0.2, JB + 0.1), (0.23, 1.0), (0.38, 1.55), (0.47, 1.95), (0.45, 2.24), (0.30, 2.47), (0.13, 2.50), (0.12, 2.33)]

    def __init__(self):
        self.half = []
        for side in (1, -1):
            pts = [(side * x, z) for x, z in self.OUTER] + [(side * 0.008 + x, z) for x, z in reversed(self.SEAM)]
            parts = [poly(pts, 0.16, STEEL)]
            rim = [(side * x, z) for x, z in self.OUTER]
            parts.append(poly(rim + [(x - side * 0.045, z) for x, z in reversed(rim)], 0.19, CRIM))
            for k, i in enumerate(range(2, 9)):
                x, z = self.SEAM[i]
                size = 0.27 if (k + (side > 0)) % 2 else 0.17
                zz = z + (0.05 if side > 0 else -0.05)
                parts.append(tooth((x + side * 0.05, zz - size * 0.42), (x + side * 0.05, zz + size * 0.42), (x - side * size, zz + size * 0.12), 0.075, BONE))
            for x, z in ((0.29, 1.3), (0.40, 1.68), (0.45, 2.05)):
                parts.append(tooth((side * x, z - 0.1), (side * x, z + 0.07), (side * (x + 0.2), z - 0.2), 0.05, BLOOD))
            self.half.append((side, parts))
        self.eye = []
        for rx, rz, t, m in ((0.23, 0.19, 0.20, BLACK), (0.16, 0.13, 0.24, EYEM), (0.035, 0.12, 0.27, BLACK)):
            self.eye.append(poly([(math.cos(i / 10 * math.tau) * rx, JB + 0.06 + math.sin(i / 10 * math.tau) * rz) for i in range(10)], t, m))

    def play(self, M, scale, open_deg, show=1.0, wide=1.5):
        s = scale * show
        M = M @ Matrix.Diagonal((wide, 1.0, 1.0, 1.0))
        for side, parts in self.half:
            piv = T(side * 0.05 * s, 0, 0)
            R = M @ piv @ Matrix.Rotation(-side * math.radians(open_deg), 4, "Z") @ piv.inverted()
            for o in parts:
                put(o, R, s, s, s)
        for o in self.eye:
            put(o, M, s, s, s)


def curve_fx(c):
    return lambda u: curve(c, u)


def held_jaw(name, scale_c, open_c, scale=2.75):
    """jaw wrapped round the held sword; curves are over the move's own time"""
    a = start[name]
    t0, t1 = scale_c[0][0], scale_c[-1][0]

    def build():
        j = Jaw()

        def step(t):
            u = t - a
            M = world(t)["MountR"] @ T(0, 0.95, 0)
            show = curve(scale_c, u) if t0 <= u <= t1 else 0.0
            j.play(M, scale, curve(open_c, u), show)

        return step

    effect(a + t0, a + t1, build)


def S(name, u=0.0):
    return start[name] + u


def target(name, y=3.0):
    return Vector((0.0, GY + y, -DIST[name]))


def front(t, d):
    base = world(t)["LowerTorso"].translation
    return Vector((0.0, GY, base.z - d))


# ---- BASIC: a trail on the real blade path, a splash on contact, the ground giving way more each time
for u, big in STRIKES["Basic"]:
    st = S("Basic", u)
    main = u in (0.58, 1.40, 2.52, 2.96)
    if main:
        cut(st, 0.65 + 0.25 * big, 0.12, 0.03)
    splash(st, target("Basic", 3.4 if u < 2 else 2.2), 0.4 + 0.4 * big)
ground(S("Basic", 0.84), front(S("Basic", 0.84), 4.4), 3.2, 0.5)
ground(S("Basic", 2.52), front(S("Basic", 2.52), 4.6), 4.5, 0.5)
crown(S("Basic", 2.52), front(S("Basic", 2.52), 4.6), 1.9, 7, 2.0, 0.40)
ground(S("Basic", 2.96), front(S("Basic", 2.96), 4.6), 7.5, 0.8)
crown(S("Basic", 2.96), front(S("Basic", 2.96), 4.6), 3.4, 11, 3.8, 0.65)

# ---- BITE
coat(S("Bite", 0.10), S("Bite", 0.55), 0.9)
aura(S("Bite", 0.10), S("Bite", 0.75), S("Bite", 0.40), 14, 0.8, True)
held_jaw("Bite", [(0.28, 0.0), (0.52, 1.12), (0.64, 1.0), (0.80, 1.1), (1.10, 1.35), (2.40, 1.25), (2.70, 1.15), (2.95, 0.0)],
         [(0.28, 2), (0.52, 6), (0.66, 26), (0.92, 42), (1.04, 44), (1.10, 0), (1.34, 5), (1.45, 0), (1.58, 5), (1.70, 0), (1.80, 6),
          (1.90, 0), (1.98, 6), (2.08, 0), (2.30, 0), (2.40, 46), (2.70, 30), (2.95, 5)])
cut(S("Bite", 0.92), 0.7, 0.10, 0.03)
splash(S("Bite", 0.92), target("Bite"), 0.8)
splash(S("Bite", 1.10), target("Bite"), 1.5)
circles(S("Bite", 1.10), target("Bite"), 3, 3.4)
for i, u in enumerate((1.34, 1.58, 1.80, 1.98)):
    splash(S("Bite", u), target("Bite", 2.6 + 0.35 * i), 0.65)
cut(S("Bite", 2.40), 1.3, 0.14, 0.05)
splash(S("Bite", 2.38), target("Bite", 4.2), 1.5)
circles(S("Bite", 2.40), target("Bite", 4.2), 3, 3.0)


# ---- DEVOUR (4 Volcanic Plunge)
def great_jaw(t_rise, t_snap, t_end, spot, scale=4.2, turn=math.pi / 2, wide_open=30, rest=1.5, after=None):
    """two halves out of the ground facing each other: they gape, then close over whatever stands there"""
    def build():
        j = Jaw()

        def step(t):
            show = window(t, t_rise, t_end, 0.12, 0.25)
            rise = ramp(t, t_rise, t_rise + 0.2)
            shut = ramp(t, t_snap - 0.07, t_snap)
            opened = (12 + wide_open * ramp(t, t_rise, t_snap - 0.12)) * (1 - shut) + rest
            if after:
                opened += after[1] * ramp(t, after[0], after[0] + 0.08)
            M = Matrix.Translation(spot + Vector((0, -scale * 1.3 * (1 - rise) - 0.3, 0))) @ yaw(turn)
            j.play(M, scale * (1 + 0.08 * window(t, t_snap, t_snap + 0.2, 0.02, 0.14)), opened, show)

        return step

    effect(t_rise, t_end, build)


n = "Devour"
ground(S(n, 0.34), front(S(n, 0.34), 1.6), 4.0, 0.6)
aura(S(n, 0.40), S(n, 1.30), S(n, 0.86), 36, 1.3, True)
coat(S(n, 0.66), S(n, 1.25), 1.0)
held_jaw(n, [(0.62, 0.0), (0.86, 1.2), (1.05, 1.0), (3.36, 1.05), (3.50, 0.0)],
         [(0.62, 4), (0.86, 40), (1.05, 12), (1.38, 34), (1.52, 0), (1.72, 6), (1.92, 32), (2.04, 0), (2.24, 8), (2.92, 38), (3.14, 44), (3.32, 4), (3.5, 0)])
for u, big in ((1.52, 1.3), (2.04, 1.15), (3.32, 1.35)):
    cut(S(n, u), big, 0.13, 0.04)
    splash(S(n, u), target(n, 2.6 if u < 3 else 1.8), big)
circles(S(n, 1.52), target(n), 3, 3.6)
spot = Vector((0.0, GY, -DIST[n]))
ground(S(n, 3.32), spot, 8.0, 1.0)
great_jaw(S(n, 3.34), S(n, 3.62), S(n, 4.35), spot)
splash(S(n, 3.62), target(n, 5.0), 2.2)
circles(S(n, 3.62), target(n, 4.0), 4, 5.0)
crown(S(n, 3.62), spot, 5.5, 16, 3.6, 0.7)
ground(S(n, 3.62), spot, 11.0, 0.9)

# ================================================================ the rest of the set
def feet(t):
    base = world(t)["LowerTorso"].translation
    return Vector((base.x, GY, base.z))


def stun_stars(t0, t1, p):
    def build():
        stars = [diamond(0.22, 0.4, 0.22, HOT if i % 2 else CRIM) for i in range(4)]

        def step(t):
            on = window(t, t0, t1, 0.08, 0.15)
            for i, o in enumerate(stars):
                a = t * 7 + i * math.tau / 4
                put(o, at(p + Vector((math.cos(a) * 1.1, 0, math.sin(a) * 1.1))), on)

        return step

    effect(t0, t1, build)


RUN = Matrix(((0, 0, -1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))      # jaw lying down: mouth ahead (-Z), gaping up and down


def jaw_run(t0, t1, z0, z1, scale):
    """a jaw torn loose from the blade, running along the ground and biting shut at the end"""
    def build():
        j = Jaw()

        def step(t):
            show = window(t, t0, t1 + 0.12, 0.05, 0.12)
            u = ramp(t, t0, t1)
            opened = 34 * (1 - ramp(t, t1 - 0.07, t1)) + 8 * abs(math.sin(t * 30)) * (1 - u) + 1
            M = Matrix.Translation(Vector((0, GY + 0.55 * scale, z0 + (z1 - z0) * u))) @ RUN
            j.play(M, scale * (0.6 + 0.4 * u), opened, show, 1.4)

        return step

    effect(t0, t1 + 0.12, build)


def held(name, a, b, open_c, scale=2.75):
    held_jaw(name, [(a, 0.0), (a + 0.16, 1.12), (a + 0.26, 1.0), (b - 0.18, 1.1), (b, 0.0)], open_c, scale)


# 1 Cinder Cleave
n = "Cleave"
rush(S(n, 0.28), S(n, 0.50))
for u, big in ((0.46, 0.95), (0.80, 0.95), (1.24, 1.35)):
    cut(S(n, u), big, 0.12, 0.03)
    splash(S(n, u), target(n, 3.0 if u < 1 else 2.0), big)
held(n, 0.86, 1.80, [(0.86, 4), (1.10, 44), (1.24, 0), (1.80, 6)])
spot = Vector((0.0, GY, -DIST[n]))
ground(S(n, 1.24), spot, 5.5, 0.6)
crown(S(n, 1.24), spot, 2.4, 9, 2.6, 0.5)
circles(S(n, 1.24), target(n, 2.5), 3, 3.2)

# 3 Magma Crusher
n = "Crush"
coat(S(n, 0.15), S(n, 0.80), 1.0)
cut(S(n, 0.82), 1.2, 0.13, 0.03)
splash(S(n, 0.82), target(n), 1.3)
circles(S(n, 0.82), target(n), 3, 3.4)
held(n, 0.94, 2.10, [(0.94, 6), (1.30, 24), (1.46, 0), (2.10, 4)], 3.5)
cut(S(n, 1.46), 1.4, 0.13, 0.03)
spot = Vector((0.0, GY, -DIST[n]))
splash(S(n, 1.46), target(n, 2.2), 2.0)
ground(S(n, 1.46), spot, 7.0, 0.8)
crown(S(n, 1.46), spot, 2.8, 10, 3.2, 0.6)
stun_stars(S(n, 1.55), S(n, 2.25), target(n, 5.6))

# 5 Flame Wave
n = "Wave"
coat(S(n, 0.08), S(n, 0.52), 0.9)
cut(S(n, 0.52), 1.0, 0.12, 0.06)
jaw_run(S(n, 0.55), S(n, 0.95), -5.0, -13.0, 2.0)
cut(S(n, 0.98), 1.35, 0.13, 0.04)
ground(S(n, 0.98), front(S(n, 0.98), 4.5), 5.0, 0.6)
wave(S(n, 1.00), -5.0, -17.0)
jaw_run(S(n, 1.00), S(n, 1.45), -5.0, -14.0, 3.4)
splash(S(n, 1.45), target(n), 1.8)
circles(S(n, 1.45), target(n), 3, 3.6)

# 6 Leap Slam: four small jaws snap shut round the landing spot
n = "Leap"
aura(S(n, 0.10), S(n, 0.60), S(n, 0.46), 12, 0.8, True)
coat(S(n, 0.30), S(n, 1.00), 1.1)
cut(S(n, 1.02), 1.4, 0.15, 0.03)
spot = Vector((0.0, GY, -DIST[n]))
splash(S(n, 1.02), target(n, 1.8), 1.8)
ground(S(n, 1.02), spot, 9.0, 1.0)
crown(S(n, 1.02), spot, 3.0, 11, 2.8, 0.5)
for i in range(4):
    a = i * math.pi / 2 + math.pi / 4
    p = spot + Vector((math.cos(a) * 4.6, 0, math.sin(a) * 4.6))
    great_jaw(S(n, 1.03), S(n, 1.24), S(n, 1.75), p, 2.0, -a + math.pi / 2, 34)
crown(S(n, 1.24), spot, 6.4, 18, 3.4, 0.6)
stun_stars(S(n, 1.40), S(n, 2.05), target(n, 5.6))

# 7 Blazing Blade: the jaw wakes on the sword and stays
n = "Blaze"
coat(S(n, 0.10), S(n, 0.60), 1.0)
held(n, 0.30, 1.70, [(0.30, 4), (0.56, 42), (0.76, 10), (0.92, 36), (1.18, 0), (1.70, 8)], 2.9)
aura(S(n, 0.45), S(n, 1.70), S(n, 1.18), 16, 0.95, True)
ground(S(n, 1.18), feet(S(n, 1.18)), 4.0, 0.5)
circles(S(n, 1.18), feet(S(n, 1.18)) + Vector((0, 4.2, -1.5)), 3, 2.6)

# 8 Bloodfire Rage: heart beats, then a great head rises behind and roars with you
n = "Rage"
ground(S(n, 0.34), front(S(n, 0.34), 1.6), 4.0, 0.5)
for u, r in ((0.74, 3.0), (1.00, 4.0)):
    ground(S(n, u), feet(S(n, u)), r, 0.28)
aura(S(n, 0.10), S(n, 2.05), S(n, 1.30), 38, 1.35, True)
coat(S(n, 1.20), S(n, 2.00), 1.1)
great_jaw(S(n, 0.95), S(n, 1.95), S(n, 2.10), feet(S(n, 1.30)) + Vector((0, 0, 3.6)), 3.6, math.pi / 2, 34, 1.0)
ground(S(n, 1.30), feet(S(n, 1.30)), 8.0, 0.8)
crown(S(n, 1.30), feet(S(n, 1.30)), 3.6, 12, 2.4, 0.5)

# 9 Ember Heart: two beats on the chest, then it goes out to the party
n = "Heart"
for u, r in ((0.40, 1.8), (0.74, 2.4)):
    circles(S(n, u), feet(S(n, u)) + Vector((0, 3.2, -1.0)), 3, r)
    ground(S(n, u), feet(S(n, u)), 2.5 + r, 0.3)
aura(S(n, 0.30), S(n, 1.90), S(n, 1.12), 20, 0.95, False)
for delay, r in ((0.0, 7.0), (0.14, 10.0), (0.28, 13.0)):
    ground(S(n, 1.12 + delay), feet(S(n, 1.12)), r, 0.55)

# 10 Parry: the eye opens and watches, a wheel of blades in front
n = "Parry"
shield(S(n, 0.20), S(n, 1.85), 2.4, 2.2)
held(n, 0.24, 1.95, [(0.24, 4), (0.46, 16), (1.10, 9), (1.50, 18), (1.95, 6)], 2.4)

# 10b Parry counter
n = "Counter"
cut(S(n, 0.30), 1.05, 0.11, 0.03)
splash(S(n, 0.30), target(n), 1.2)
circles(S(n, 0.30), target(n), 3, 2.8)
held(n, 0.32, 1.25, [(0.32, 8), (0.52, 46), (0.68, 0), (1.25, 6)], 3.0)
cut(S(n, 0.68), 1.35, 0.12, 0.03)
splash(S(n, 0.68), target(n, 2.4), 1.9)
ground(S(n, 0.68), front(S(n, 0.68), 4.8), 6.0, 0.6)
crown(S(n, 0.68), front(S(n, 0.68), 4.8), 2.4, 9, 2.8, 0.5)

# 11 Sanguine Bulwark: the jaws close round YOU like a cage, then burst open
n = "Bulwark"
me_ = feet(S(n, 0.46))
ground(S(n, 0.46), me_, 5.0, 0.7)
great_jaw(S(n, 0.34), S(n, 0.62), S(n, 2.25), me_, 3.2, math.pi / 2, 26, 9.0, (S(n, 1.96), 34.0))
aura(S(n, 0.50), S(n, 2.00), S(n, 1.10), 16, 0.8, False)
for u in (0.90, 1.30, 1.70):
    ground(S(n, u), me_, 3.6, 0.3)
crown(S(n, 1.98), me_, 4.2, 14, 3.2, 0.6)
ground(S(n, 1.98), me_, 9.0, 0.75)
circles(S(n, 1.98), me_ + Vector((0, 3.0, -1.0)), 4, 4.0)

# ---------------------------------------------------------------- dummy, camera shake
def dummy_state(u):
    """(distance, lean back, height) of the training dummy at timeline time u"""
    name = next((n for n, a in start.items() if DIST.get(n) and a - 0.05 <= u < a + MOVES[n]["Keys"][-1]["t"] + 0.4), None)
    if not name:
        return None
    d = u - start[name]
    kick = 0.0
    for h, power in STRIKES[name]:
        if 0 <= d - h < 0.35 and not (name == "Devour" and h < 1):   # the first beat is a stomp, far from the dummy
            kick = max(kick, power * 14 * (1 - (d - h) / 0.35) ** 2)
    up = 0.0
    if name == "Bite" and 2.40 <= d < 3.1:
        up = 3.6 * math.sin(math.pi * (d - 2.40) / 0.7)
        kick += 80 * math.sin(math.pi * (d - 2.40) / 0.7)
    if name == "Devour" and 2.04 <= d < 3.34:
        up = curve([(2.04, 0), (2.5, 2.6), (2.95, 2.9), (3.34, 0.2)], d)
        kick += 30 * math.sin(math.pi * (d - 2.04) / 1.3)
    return DIST[name], kick, up


dummy = G["make_box"]("GsAl_Dummy", (0.8, 4.6, 0.8), G["make_mat"]("GsAl_Straw", (0.80, 0.62, 0.25)), coll)
cam = scn.camera
cam_home = cam.location.copy()
HITS = [(start[n] + h, p) for n in SRC for h, p in STRIKES[n]]
for f in range(int(TOTAL * FPS) + 1):
    u = f / FPS
    st = dummy_state(u)
    dist, kick, up = st if st else (60, 0, 0)
    m = T(0, GY + up, -dist) @ A(kick, 0, 0) @ T(0, 2.3, 0)
    dummy.matrix_world = to_bl(m)
    dummy.keyframe_insert("location", frame=f)
    dummy.keyframe_insert("rotation_quaternion" if dummy.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
    shake = max([p * 0.17 * (1 - (u - h) / 0.2) for h, p in HITS if 0 <= u - h < 0.2] or [0.0])
    cam.location = cam_home + Vector((0, shake * (1 if f % 2 else -1) * 0.6, shake * (1 if (f // 2) % 2 else -1)))
    cam.keyframe_insert("location", frame=f)
SPANS = [(label, int(a * FPS), int(b * FPS) - 1) for label, a, b in SPAN_T]
scn.timeline_markers.clear()
for label, first, _ in SPANS:
    scn.timeline_markers.new(label, frame=first)


for handler in list(bpy.app.handlers.frame_change_pre):     # left over from older preview viewers
    if handler.__name__ == "update" and "RANGES" in handler.__code__.co_names:
        bpy.app.handlers.frame_change_pre.remove(handler)


# ---------------------------------------------------------------- panel
class GSJ_OT_play(bpy.types.Operator):
    bl_idname = "gsjaw.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=0)
    slow: bpy.props.BoolProperty(default=False)

    def execute(self, context):
        s = bpy.data.scenes["Idle_GsJawAll"]
        context.window.scene = s
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        s.frame_start, s.frame_end = (SPANS[self.idx][1], SPANS[self.idx][2]) if self.idx >= 0 else (0, SPANS[-1][2])
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GSJ_PT_panel(bpy.types.Panel):
    bl_label = "Greatsword - full set"
    bl_idname = "GSJ_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Moves"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.15
        for i, (label, _, _) in enumerate(SPANS):
            row = col.row(align=True)
            op = row.operator("gsjaw.play", text=label, icon="PLAY")
            op.idx, op.slow = i, False
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("gsjaw.play", text="1/3")
            op.idx, op.slow = i, True
        col.separator()
        op = col.operator("gsjaw.play", text="Play all", icon="PLAY")
        op.idx, op.slow = -1, False
        self.layout.label(text="Space = pause")


for old_name in ("GSA_PT_panel", "GSJ_PT_panel", "GSJ_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (GSJ_OT_play, GSJ_PT_panel):
    bpy.utils.register_class(cls)
gm = next((o for o in coll.objects if o.name.endswith("Ground")), None)
if gm and gm.data.materials:
    gm.data.materials[0] = mat("GBL_Ground", (0.16, 0.15, 0.19), 1.0)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "IMAGE_EDITOR":
        area.type = "VIEW_3D"
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.09, 0.085, 0.11)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.region_3d.view_camera_zoom = 28
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Moves"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = 0, SPANS[-1][2]
scn.frame_set(0)

# ---------------------------------------------------------------- measured, not eyeballed
print("[GS JAW] sword axes: blade", LA, "width", WA, "unit", round(unit, 3), "objects", len(swords))
for name in ["Idle"] + list(SRC):
    a, dur = start[name], MOVES[name]["Keys"][-1]["t"]
    arm = blade = gap = 0.0
    low = 99.0
    for i in range(int(dur * 30)):
        u = i / 30
        W = world_of(spec, SEQ, a + u)
        inv = G["_solids"](W)
        arm = max(arm, G["_arm_hit"](W, "Right", inv), G["_arm_hit"](W, "Left", inv))
        blade = max(blade, G["_blade_hit"](W["MountR"], inv))
        low = min(low, (W["MountR"] @ T(0, 5.16, 0)).translation.y - GY)
        if name in SRC and SRC[name][0]["t"] <= u <= SRC[name][-1]["t"]:
            d = min((W["LeftHand"].translation - (W["MountR"] @ T(0, y, 0)).translation).length for y in (-0.75, -0.65, -0.55, -0.45, -0.35))
            gap = max(gap, d)
    print(f"{name:7s} arm-in-body {arm:.2f}  blade-in-body {blade:.2f}  left hand to hilt max {gap:.2f}  tip lowest {low:+.2f}")
    if name in SRC:
        for h, _ in STRIKES[name]:
            W = world_of(spec, SEQ, a + h)
            tip = (W["MountR"] @ T(0, 5.16, 0)).translation
            M0, M1 = world_of(spec, SEQ, a + h - 0.035)["MountR"], W["MountR"]
            v = (M1 @ Vector((0, 3.2, 0))) - (M0 @ Vector((0, 3.2, 0)))
            axis = (M1.to_3x3() @ Vector((0, 1, 0))).normalized()
            v -= axis * v.dot(axis)
            off = math.degrees((M1.to_3x3() @ Vector((-1, 0, 0))).angle(v)) if v.length > 0.25 else None
            print(f"   hit {h:.2f}: tip x {tip.x:+.1f}  y {tip.y - GY:+.1f}  z {tip.z:+.1f}   edge off the cut: "
                  + ("(no cut)" if off is None else f"{off:.0f} deg"))
