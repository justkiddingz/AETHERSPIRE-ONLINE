"""SPEAR REWORK - 3 concept directions on the SAME move (Pinning Thrust, 4 hits) so the user can pick (2026-12-08 "ต่อไป หอก").
  A = the spear itself, magnified (a giant wind spear that thrusts with you)
  B = afterimage spears (copies of your spear strike from all sides, finisher = a cage of spears)
  C = the wind made visible (ribbons round the spear, drill vortex, tornado finisher)
Wind green. Preview only.  exec(open(r"<repo>/Assets/Blender/scripts/spear_rework_concepts.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
TMP = os.path.join(os.environ.get("TEMP", "."), "spear_rework_proto")
BLOCK = 2.8

src = open(os.path.join(SCR, "spear_skills.py"), encoding="utf-8").read()
for a, b in (("for _n in ORDER:\n    for _i", 'ORDER = ["SpearPin"] * 3\nfor _n in ORDER[:1]:\n    for _i'),
             ("t0 += spec.end + 0.4", "t0 += %r" % BLOCK),
             ('OUT = os.path.join(REPO, "Assets", "Blender", "SpearSkills")', 'OUT = r"%s"' % TMP)):  # never overwrite the game moves
    assert a in src, a
    src = src.replace(a, b)
G = {"__name__": "spearproto"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)

scn = bpy.context.window.scene
coll = scn.collection
FPS = G["FPS"]
PB, to_bl, T = G["PB"], G["to_bl"], G["T"]
spec, move = G["SPECS"]["SpearPin"], G["moves"]["SpearPin"]
GY = G["GROUND_Y"]
TIP = G["SPEAR_TIP"]
TARGET = 7.0
for o in list(coll.objects):
    if "TipTrail" in o.name or o.name.endswith("Ground"):
        bpy.data.objects.remove(o, do_unlink=True)


def mat(name, rgb, glow):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = glow
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


DEEP = mat("SRW_Deep", (0.004, 0.09, 0.05), 1.0)
GREEN = mat("SRW_Green", (0.02, 0.55, 0.22), 1.3)
MINT = mat("SRW_Mint", (0.22, 1.0, 0.5), 2.0)
WHITE = mat("SRW_White", (0.82, 1.0, 0.9), 3.5)
rng = random.Random(7)
V = Vector
_n = [0]


class C:
    frame = 0
    start = 0


def obj(bm, m):
    _n[0] += 1
    me = bpy.data.meshes.new("SRW_%d" % _n[0])
    for v in bm.verts:
        v.co = PB @ v.co
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    coll.objects.link(o)
    o.rotation_mode = "QUATERNION"
    o["born"] = False
    return o


def put(o, M, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    f = C.frame
    if not o["born"]:
        o["born"] = True
        if C.start > 0:
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=0)
            o.keyframe_insert("hide_render", frame=0)
    hide = min(sx, sy, sz) < 0.02
    o.hide_viewport = o.hide_render = hide
    o.keyframe_insert("hide_viewport", frame=f)
    o.keyframe_insert("hide_render", frame=f)
    if hide:
        return
    o.matrix_world = to_bl(M @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    for path in ("location", "rotation_quaternion", "scale"):
        o.keyframe_insert(path, frame=f)


def sm(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def ramp(t, a, b):
    return sm((t - a) / (b - a))


def window(t, a, b, fi=0.06, fo=0.12):
    return ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b))


def along(p, d, spin=0.0):  # frame at p whose +Y follows d
    y = d.normalized()
    x = y.orthogonal().normalized()
    if abs(y.y) < 0.9:
        x = V((0, 1, 0)).cross(y).normalized()
    M = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    M.translation = p
    return M @ Matrix.Rotation(spin, 4, "Y")


def at(p):
    return Matrix.Translation(p)


# ------------------------------------------------------------------ shapes (roblox coords, long axis = +Y)
def prism(bm, pts, th):
    pts = [V(p) for p in pts]
    n = V((0, 0, 0))
    for i in range(len(pts)):
        n += pts[i].cross(pts[(i + 1) % len(pts)])
    n.normalize()
    a = [bm.verts.new(p - n * th / 2) for p in pts]
    b = [bm.verts.new(p + n * th / 2) for p in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([a[i], a[j], b[j], b[i]])


def blade(length, width, m, th=0.14):  # leaf-shaped spearhead from y=0 to y=length, two crossed plates
    out = [(0.0, 0.0), (0.32, 0.12), (0.5, 0.32), (0.27, 0.68), (0.0, 1.0)]
    pts = [(w * width, y * length) for w, y in out] + [(-w * width, y * length) for w, y in reversed(out[1:-1])]
    bm = bmesh.new()
    prism(bm, [(x, y, 0) for x, y in pts], th)
    prism(bm, [(0, y, x * 0.45) for x, y in pts], th * 0.8)
    return obj(bm, m)


def wings(span, drop, m):  # swept guard blades under a spearhead
    bm = bmesh.new()
    for s in (-1, 1):
        prism(bm, [(s * x, y, 0) for x, y in ((0.15, 0.3), (span * 0.6, -0.1), (span, -drop), (span * 0.45, -0.35), (0.15, -0.5))], 0.16)
    return obj(bm, m)


def rod(radius, m, sides=6):  # y 0..1
    bm = bmesh.new()
    a = [bm.verts.new((math.cos(k / sides * math.tau) * radius, 0, math.sin(k / sides * math.tau) * radius)) for k in range(sides)]
    b = [bm.verts.new((math.cos(k / sides * math.tau) * radius, 1, math.sin(k / sides * math.tau) * radius)) for k in range(sides)]
    for k in range(sides):
        bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    return obj(bm, m)


def helix(r0, r1, height, turns, width, m, phase=0.0, n=40):  # flat ribbon wound round +Y
    bm = bmesh.new()
    prev = None
    for i in range(n + 1):
        u = i / n
        a = phase + u * turns * math.tau
        r = r0 + (r1 - r0) * u
        w = width * max(0.04, math.sin(math.pi * u))
        c = V((math.cos(a) * r, u * height, math.sin(a) * r))
        row = [bm.verts.new(c + V((0, w, 0))), bm.verts.new(c - V((0, w, 0)))]
        if prev:
            bm.faces.new([prev[0], row[0], row[1], prev[1]])
        prev = row
    return obj(bm, m)


def ring(width, m, gaps=True):  # radius 1 in the XZ plane (normal = Y)
    bm = bmesh.new()
    n = 48
    for i in range(n):
        if gaps and i % 12 in (10, 11):
            continue
        q = [(math.cos(j / n * math.tau) * r, 0, math.sin(j / n * math.tau) * r) for j, r in ((i, 1), (i + 1, 1), (i + 1, 1 + width), (i, 1 + width))]
        prism(bm, q, 0.04)
    return obj(bm, m)


def burst(m, n=12):  # star in the XZ plane, radius 1
    bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau
        r = 1.0 if i % 2 == 0 else 0.55
        prism(bm, [(math.cos(a - 0.15) * 0.2, 0, math.sin(a - 0.15) * 0.2), (math.cos(a) * r, 0, math.sin(a) * r),
                   (math.cos(a + 0.15) * 0.2, 0, math.sin(a + 0.15) * 0.2)], 0.05)
    return obj(bm, m)


def diamond(rx, ry, rz, m):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((rx, 0, 0), (-rx, 0, 0), (0, ry, 0), (0, -ry, 0), (0, 0, rz), (0, 0, -rz))]
    for a in (0, 1):
        for b in (2, 3):
            for c in (4, 5):
                bm.faces.new([v[a], v[b], v[c]])
    return obj(bm, m)


class Hit:  # flash + ring across the thrust
    def __init__(self, size):
        self.s = size
        self.a, self.b, self.r = burst(WHITE), burst(MINT, 16), ring(0.14, MINT)

    def play(self, t, t0, p, d):
        on = t0 <= t < t0 + 0.35
        k = ramp(t, t0, t0 + 0.12)
        s = (0.4 + 0.6 * k) * (1 - ramp(t, t0 + 0.07, t0 + 0.2)) if on else 0.0
        put(self.a, along(p, d, t), 2.4 * self.s * s)
        put(self.b, along(p - d * 0.3, d, -t), 3.2 * self.s * s)
        r = (0.5 + 2.8 * ramp(t, t0, t0 + 0.28)) * (1 - ramp(t, t0 + 0.18, t0 + 0.32)) * self.s if on else 0.0
        put(self.r, along(p, d), r, min(r, 1.5), r)


def spear_now(tm):
    W = G["spear_world_at"](move, tm)
    sp = G["body_at"](spec, tm) @ W["Spear"]
    return sp.translation.copy(), sp.to_3x3().col[1].normalized()


S1, S2, S3, S4 = spec.strikes
HITP = V((0.0, GY + 3.2, -TARGET))
FLOOR = V((0.0, GY + 0.12, -TARGET))


# ------------------------------------------------------------------ A: your spear, magnified
def concept_a():
    parts = [(blade(8.0, 2.8, GREEN, 0.3), 0.0), (blade(8.7, 1.5, MINT, 0.38), -0.2), (blade(7.4, 0.45, WHITE, 0.5), 0.3)]
    guard, guard2 = wings(2.7, 1.8, MINT), wings(2.0, 1.3, DEEP)
    shaft, core = rod(0.34, DEEP), rod(0.16, MINT)
    spirals = [helix(1.5, 0.15, 9.5, 2.0, 0.22, MINT if i else WHITE, i * math.pi) for i in range(2)]
    hits = [Hit(0.7), Hit(0.7), Hit(0.7), Hit(1.5)]
    spikes = [(blade(rng.uniform(1.4, 3.4), 0.6, GREEN if i % 2 else MINT), i / 12 * math.tau) for i in range(12)]
    floor = [ring(0.12, MINT), ring(0.07, WHITE)]

    def step(t):
        pivot, axis = spear_now(min(t, spec.end))
        grow = ramp(t, 0.08, 0.32) * (1 - ramp(t, 1.75, 2.05))
        push = sum(3.2 * math.exp(-((t - s - 0.02) / 0.05) ** 2) for s in (S1, S2, S3))
        base = pivot + axis * (TIP - 3.0 + push)
        d = axis
        scale = 1.0
        k = ramp(t, S4 - 0.1, S4 + 0.02)  # finisher: it leaps over the target and nails it down
        if k > 0:
            fb, fd = V((0, GY + 11.0, -TARGET + 2.2)), V((0, -1.0, -0.2)).normalized()
            k_up = ramp(t, 0.96, 1.04)
            drop = ramp(t, 1.04, S4 + 0.02)
            base = base.lerp(fb, k_up).lerp(V((0, GY - 1.2, -TARGET)) - fd * 6.0, drop)
            d = axis.lerp(fd, k_up).normalized()
            scale = 1 + 0.35 * k_up
        for o, off in parts:
            put(o, along(base + d * off, d), grow * scale)
        put(guard, along(base, d), grow * scale)
        put(guard2, along(base - d * 0.7, d), grow * scale)
        L = 7.0 * scale
        put(shaft, along(base - d * L, d), grow, L * grow, grow)
        put(core, along(base - d * L, d), grow, L * grow, grow)
        for i, o in enumerate(spirals):
            put(o, along(base - d * 4.0, d, t * 14 * (1 if i else -1)), grow * scale)
        for s, h in zip((S1, S2, S3), hits[:3]):
            h.play(t, s, HITP, V((0, 0, -1)))
        hits[3].play(t, S4 + 0.02, V((0, GY + 1.0, -TARGET)), V((0, 1, 0)))
        for i, o in enumerate(floor):
            r = (1 + (7 - 2 * i) * ramp(t, S4, S4 + 0.3)) * (1 - ramp(t, 1.7, 2.1)) if t >= S4 else 0.0
            put(o, at(FLOOR + V((0, 0.05 * i, 0))), r, 1.0, r)
        for o, a in spikes:
            s = ramp(t, S4 + 0.02, S4 + 0.14) * (1 - ramp(t, 1.7, 2.05))
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(FLOOR + out * 2.6, V((out.x * 0.55, 1, out.z * 0.55))), s)

    return step


# ------------------------------------------------------------------ B: afterimage spears
class Ghost:
    def __init__(self, m=MINT, s=1.0):
        self.p = [blade(2.3 * s, 0.85 * s, m), blade(1.9 * s, 0.3 * s, WHITE, 0.2), rod(0.09 * s, GREEN), wings(0.8 * s, 0.55 * s, GREEN)]
        self.len = 5.2 * s

    def put(self, tip, d, s):
        base = tip - d * 2.3
        put(self.p[0], along(base, d), s)
        put(self.p[1], along(base + d * 0.2, d), s)
        put(self.p[2], along(base - d * (self.len - 2.3), d), s, (self.len - 2.3) * s, s)
        put(self.p[3], along(base, d), s)


def concept_b():
    waves = []
    for k, s in enumerate((S1, S2, S3)):
        group = []
        for i in range(3):
            a = math.radians(90 + 120 * i + 40 * k)
            start = V((math.cos(a) * 4.2, GY + 3.6 + math.sin(a) * 2.8, -TARGET + 5.8))
            group.append((Ghost(), start, i * 0.018))
        waves.append((s, group))
    halo = [(Ghost(MINT, 0.62), math.radians(-60 + 24 * i)) for i in range(6)]
    cage = [(Ghost(MINT, 1.15), i / 8 * math.tau) for i in range(8)]
    hits = [Hit(0.6), Hit(0.6), Hit(0.6), Hit(1.4)]
    floor = [ring(0.1, MINT), ring(0.07, WHITE)]
    links = [rod(0.07, WHITE) for _ in range(8)]

    def step(t):
        pivot, axis = spear_now(min(t, spec.end))
        for i, (g, a) in enumerate(halo):  # copies fanned behind the shoulders while charging
            s = window(t, 0.1 + i * 0.025, S1 - 0.04 + i * 0.08, 0.12, 0.06)
            c = V((math.sin(a) * 3.0, 0.9 + math.cos(a) * 2.4, 1.6))
            g.put(c + V((math.sin(a) * 0.6, math.cos(a) * 0.6, -1.4)), V((math.sin(a) * 0.35, math.cos(a) * 0.35, -1)).normalized(), s)
        for s0, group in waves:
            for g, start, delay in group:
                born = s0 - 0.14 + delay
                end = HITP + (HITP - start).normalized() * 0.9
                d = (end - start).normalized()
                k = ramp(t, born + 0.03, s0 + delay)
                v = window(t, born, s0 + 0.2 + delay, 0.03, 0.1)
                g.put(start.lerp(end, k), d, v)
        for s0, h in zip((S1, S2, S3), hits[:3]):
            h.play(t, s0, HITP, V((0, 0, -1)))
        for i, (g, a) in enumerate(cage):
            out = V((math.cos(a), 0, math.sin(a)))
            stick = FLOOR + out * 2.7
            d = V((-out.x * 0.42, -1.0, -out.z * 0.42)).normalized()
            arrive = S4 + i * 0.012
            k = ramp(t, arrive - 0.12, arrive)
            v = window(t, arrive - 0.16, 2.35, 0.03, 0.2)
            g.put((stick - d * 8.0).lerp(stick + d * 0.5, k), d, v)
        for i, o in enumerate(links):  # wind strands tying the cage to the target
            a = i / 8 * math.tau
            p = FLOOR + V((math.cos(a) * 3.9, 3.2, math.sin(a) * 3.9))
            q = HITP
            vv = window(t, S4 + 0.14, 2.3, 0.08, 0.2)
            put(o, along(p, q - p), vv, (q - p).length * ramp(t, S4 + 0.14, S4 + 0.26), vv)
        hits[3].play(t, S4 + 0.1, V((0, GY + 1.2, -TARGET)), V((0, 1, 0)))
        for i, o in enumerate(floor):
            r = (1 + (4.2 - i) * ramp(t, S4, S4 + 0.22)) * (1 - ramp(t, 2.1, 2.4)) if t >= S4 else 0.0
            put(o, at(FLOOR + V((0, 0.05 * i, 0))) @ Matrix.Rotation(t * (1.5 - 3 * i), 4, "Y"), r, 1.0, r)

    return step


# ------------------------------------------------------------------ C: the wind itself
def concept_c():
    wrap = [helix(1.1, 0.25, 5.5, 2.2, 0.2, [MINT, WHITE, GREEN][i], i * 2.09) for i in range(3)]
    drills = []
    for s in (S1, S2, S3):
        drills.append((s, [helix(1.7, 0.05, 6.5, 1.6, 0.34, [MINT, GREEN, WHITE][i], i * 2.09) for i in range(3)], [ring(0.12, MINT), ring(0.08, WHITE)]))
    tornado = [helix(1.6 + 0.35 * i, 3.4 + 0.3 * i, 8.0, 2.4, 0.42 - 0.05 * i, [MINT, GREEN, WHITE, MINT, DEEP][i], i * 1.26) for i in range(5)]
    nail = [blade(6.0, 1.5, MINT), blade(6.4, 0.5, WHITE, 0.2)]
    leaves = [(diamond(0.12, 0.34, 0.04, MINT if i % 3 else GREEN), rng.random() * math.tau, rng.uniform(1.2, 3.6), rng.random()) for i in range(36)]
    hits = [Hit(0.6), Hit(0.6), Hit(0.6), Hit(1.4)]
    floor = [ring(0.12, MINT), ring(0.07, WHITE)]

    def step(t):
        pivot, axis = spear_now(min(t, spec.end))
        v = window(t, 0.1, 1.5, 0.15, 0.25)
        for i, o in enumerate(wrap):
            put(o, along(pivot + axis * (TIP - 4.6), axis, t * 16 + i), v * (1 + 0.5 * math.exp(-((t - 0.3) / 0.15) ** 2)), v, v * (1 + 0.5 * math.exp(-((t - 0.3) / 0.15) ** 2)))
        fwd = V((0, 0, -1))
        for s, hel, rings in drills:
            k = ramp(t, s - 0.05, s + 0.07)
            vv = window(t, s - 0.05, s + 0.22, 0.04, 0.12)
            start = V((0.0, HITP.y, -TARGET + 5.2 - 5.0 * k))
            for i, o in enumerate(hel):
                put(o, along(start, fwd, t * 26 + i * 2.09), vv * (1 + 0.4 * ramp(t, s + 0.05, s + 0.2)), vv, vv * (1 + 0.4 * ramp(t, s + 0.05, s + 0.2)))
            for i, o in enumerate(rings):
                r = (0.6 + 2.2 * ramp(t, s, s + 0.2)) * window(t, s, s + 0.24, 0.02, 0.12)
                put(o, along(HITP + fwd * (i * 2.2 - 0.4), fwd), r, min(r, 1.0), r)
        for s0, h in zip((S1, S2, S3), hits[:3]):
            h.play(t, s0, HITP, fwd)
        tv = window(t, S4 - 0.06, 2.35, 0.1, 0.3)
        rise = ramp(t, S4 - 0.06, S4 + 0.2)
        for i, o in enumerate(tornado):
            put(o, at(V((0, GY, -TARGET))) @ Matrix.Rotation(-t * (9 + i), 4, "Y"), tv, tv * (0.2 + 0.8 * rise), tv)
        drop = ramp(t, S4 - 0.12, S4 + 0.02)
        nv = window(t, S4 - 0.14, 2.2, 0.03, 0.25)
        for i, o in enumerate(nail):
            tip_y = GY + 14.0 - 13.6 * drop
            put(o, along(V((0, tip_y + 6.0 + 0.4 * i, -TARGET)), V((0, -1, 0))), nv)
        hits[3].play(t, S4 + 0.02, V((0, GY + 1.0, -TARGET)), V((0, 1, 0)))
        for i, o in enumerate(floor):
            r = (1 + (6 - 2 * i) * ramp(t, S4, S4 + 0.3)) * (1 - ramp(t, 2.0, 2.4)) if t >= S4 else 0.0
            put(o, at(FLOOR + V((0, 0.05 * i, 0))), r, 1.0, r)
        for o, a, r, ph in leaves:
            born = S4 + ph * 0.5 if ph > 0.5 else 0.15 + ph
            u = (t - born) / 0.9
            lv = 1 - ramp(u, 0.65, 1.0) if 0 <= u <= 1 else 0.0
            aa = a + u * 7
            centre = V((0, GY + 0.4 + u * 6, -TARGET)) if ph > 0.5 else V((0, GY + 1 + u * 3.5, -1.0))
            put(o, at(centre + V((math.cos(aa) * r, 0, math.sin(aa) * r))) @ Matrix.Rotation(aa * 3, 4, "X"), lv)

    return step


STEP = int(round(BLOCK * FPS))
for i, make in enumerate((concept_a, concept_b, concept_c)):
    C.start = i * STEP
    before = set(o.name for o in coll.objects)
    step = make()
    for f in range(i * STEP, (i + 1) * STEP):
        C.frame = f
        step((f - i * STEP) / FPS)
    for o in coll.objects:
        if o.name not in before:
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=(i + 1) * STEP)
            o.keyframe_insert("hide_render", frame=(i + 1) * STEP)

me = bpy.data.meshes.new("SRW_Floor")
me.from_pydata([tuple((PB @ V(p)) + V((0, 0, 0))) for p in ((-18, 0, 12), (18, 0, 12), (18, 0, -26), (-18, 0, -26))], [], [(0, 1, 2, 3)])
me.materials.append(mat("SRW_Ground", (0.045, 0.065, 0.06), 1.0))
floor_ob = bpy.data.objects.new("SRW_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0)) @ Matrix.Identity(4)

p0 = to_bl(T(0, GY, 0)).translation
p1 = to_bl(T(0, GY, -TARGET)).translation
fwd = (p1 - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up = V((0, 0, 1))


def camera(name, loc, look, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


mid = p0 + fwd * 4.5
camera("SRW_Side", mid + side * 27 + up * 9, mid + up * 3.5, 36)
camera("SRW_Game", p0 - fwd * 17 + side * 11 + up * 15, p0 + fwd * 6 + up * 2.5, 36)
scn.camera = bpy.data.objects["SRW_Side"]
scn.frame_start, scn.frame_end = 0, STEP - 1
if not scn.world:
    scn.world = bpy.data.worlds.new("SRW_World")
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.02, 0.035, 0.03)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.show_region_ui = True

TITLES = ["A  giant wind spear", "B  afterimage spears", "C  wind itself"]


class SRW_OT_play(bpy.types.Operator):
    bl_idname = "spearrw.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=-1)
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = context.scene
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        if self.idx >= 0:
            s.frame_start, s.frame_end = self.idx * STEP, (self.idx + 1) * STEP - 1
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class SRW_PT_panel(bpy.types.Panel):
    bl_label = "Spear concepts"
    bl_idname = "SRW_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SpearRework"

    def draw(self, context):
        col = self.layout.column()
        col.label(text="play         |  slow")
        for i, title in enumerate(TITLES):
            row = col.row(align=True)
            op = row.operator("spearrw.play", text=title, icon="PLAY")
            op.idx, op.slow = i, False
            op = row.operator("spearrw.play", text="1/3")
            op.idx, op.slow = i, True
        col.separator()
        col.label(text="Camera")
        for text, cam in (("Side", "SRW_Side"), ("Like in game", "SRW_Game")):
            op = col.operator("spearrw.play", text=text, icon="CAMERA_DATA")
            op.cam = cam


for cls in (SRW_OT_play, SRW_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
if hasattr(bpy.types, "BR_PT_panel"):
    bpy.utils.unregister_class(bpy.types.BR_PT_panel)
print("[SPEAR CONCEPTS] objects", len(coll.objects))
