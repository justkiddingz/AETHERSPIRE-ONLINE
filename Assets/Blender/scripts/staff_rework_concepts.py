"""STAFF REWORK - 3 concept directions on the SAME skill (Arcane Comet: cast, release, 3 beats, finisher) so the user can pick (2026-12-08).
  A = your staff, magnified (a giant staff forms above the circle, pulses 3 times, then plunges)
  B = stacked spell rings (a comet drops through 3 rings, each ring is one beat)
  C = six prisms (the staff crystal splits, the prisms drive in two by two, light lines draw a star, a glacier bursts)
Arcane / frost cyan. Preview only, writes no game files.
    exec(open(r"<repo>/Assets/Blender/scripts/staff_rework_concepts.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
TMP = os.path.join(os.environ.get("TEMP", "."), "staff_rework_proto")
BLOCK = 4.4
CAST = 1.4  # cast bar (shortened for the preview; in game it is 3 s before Cast Speed)

src = open(os.path.join(SCR, "staff_skills.py"), encoding="utf-8").read()
src = src.replace('.replace("StaffCombo", "StaffSkills")', '.replace("StaffCombo", "StaffRework")')
head, tail = src.rsplit("SC_SPEC, SC_SEQ, SC_MOVES = run()", 1)
demo = """
_cast = MOVES_SRC["StfCastAtk"]["Keys"][:-1] + [RA(%(cast)r, "inout")]
_rel = [dict(k, t=round(k["t"] + %(cast)r, 4)) for k in MOVES_SRC["StfComet"]["Keys"][1:]]
MOVES_SRC.clear()
MOVES_SRC["StfDemo"] = {"Strike": %(cast)r + 0.3, "Keys": _cast + _rel + [end(%(block)r - 0.02)]}
COMBO = ["StfDemo"] * 3
INTERVAL = %(block)r
OUT_DIR = r"%(tmp)s"
SC_SPEC, SC_SEQ, SC_MOVES = run()
""" % {"cast": CAST, "block": BLOCK, "tmp": TMP}
G = {"__name__": "staffproto"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(head + demo + tail, G)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, FPS, GY, T = G["PB"], G["to_bl"], G["FPS"], G["GROUND_Y"], G["T"]
for o in list(coll.objects):
    if o.name.endswith("Ground"):
        bpy.data.objects.remove(o, do_unlink=True)

V = Vector
TARGET = 19.0  # the marked spot
R = 15.0  # circle radius of the skill
FLOOR = V((0.0, GY + 0.1, -TARGET))
STRIKE = CAST + 0.3
B1, B2, B3, FIN = STRIKE + 0.1, STRIKE + 0.45, STRIKE + 0.8, STRIKE + 1.25
END = BLOCK - 0.25
rng = random.Random(11)
UPV = V((0, 1, 0))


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


NIGHT = mat("STW_Night", (0.004, 0.03, 0.11), 1.0)
DEEP = mat("STW_Deep", (0.008, 0.12, 0.38), 1.0)
BLUE = mat("STW_Blue", (0.02, 0.35, 0.72), 1.1)
CYAN = mat("STW_Cyan", (0.12, 0.8, 1.0), 1.8)
WHITE = mat("STW_White", (0.82, 0.98, 1.0), 3.2)
GOLD = mat("STW_Gold", (0.85, 0.55, 0.12), 1.0)
WOOD = mat("STW_Wood", (0.09, 0.04, 0.02), 1.0)
ICE = (BLUE, CYAN, DEEP)  # facet cycle, so crystals read as solid volumes (never flat paper)
_n = [0]


class C:
    frame = 0
    start = 0


def obj(bm, mats):
    _n[0] += 1
    mats = mats if isinstance(mats, (tuple, list)) else (mats,)
    me = bpy.data.meshes.new("STW_%d" % _n[0])
    for v in bm.verts:
        v.co = PB @ v.co
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.material_index = i % len(mats)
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


def window(t, a, b, fi=0.08, fo=0.2):
    return ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b))


def along(p, d, spin=0.0):  # frame at p whose +Y follows d
    y = d.normalized()
    x = y.orthogonal().normalized()
    if abs(y.y) < 0.9:
        x = V((0, 1, 0)).cross(y).normalized()
    M = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    M.translation = p
    return M @ Matrix.Rotation(spin, 4, "Y")


def at(p, spin=0.0):
    return Matrix.Translation(p) @ Matrix.Rotation(spin, 4, "Y")


def on_circle(a, r, y=0.0):
    return FLOOR + V((math.cos(a) * r, y, math.sin(a) * r))


# ------------------------------------------------------------------ shapes (roblox coords, long axis = +Y)
def crystal(h, r, mats=ICE, sides=6, base=0.18):  # pointed hex crystal, y 0..h
    bm = bmesh.new()
    rows = [(base * h, r), (h * 0.68, r * 0.82)]
    rings = [[bm.verts.new((math.cos(k / sides * math.tau) * rr, y, math.sin(k / sides * math.tau) * rr)) for k in range(sides)] for y, rr in rows]
    lo, hi = bm.verts.new((0, 0, 0)), bm.verts.new((0, h, 0))
    for k in range(sides):
        j = (k + 1) % sides
        bm.faces.new([lo, rings[0][j], rings[0][k]])
        bm.faces.new([rings[0][k], rings[0][j], rings[1][j], rings[1][k]])
        bm.faces.new([rings[1][k], rings[1][j], hi])
    return obj(bm, mats)


def rod(radius, m, sides=5):  # y 0..1
    bm = bmesh.new()
    a = [bm.verts.new((math.cos(k / sides * math.tau) * radius, 0, math.sin(k / sides * math.tau) * radius)) for k in range(sides)]
    b = [bm.verts.new((math.cos(k / sides * math.tau) * radius, 1, math.sin(k / sides * math.tau) * radius)) for k in range(sides)]
    for k in range(sides):
        bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    return obj(bm, m)


def link(o, p, q, grow=1.0, thick=1.0):  # a rod drawn from p toward q
    d = q - p
    if d.length < 1e-4:
        put(o, at(p), 0)
        return
    put(o, along(p, d), thick, d.length * grow, thick)


def torus(radius, tube, m, n=48, gaps=0, phase=0.0):  # in the XZ plane, authored at its real size
    bm = bmesh.new()
    rows = []
    for i in range(n):
        a = i / n * math.tau + phase
        rows.append([bm.verts.new((math.cos(a) * (radius + dx), dy, math.sin(a) * (radius + dx))) for dx, dy in ((tube, 0), (0, tube), (-tube, 0), (0, -tube))])
    for i in range(n):
        if gaps and i % gaps == gaps - 1:
            continue
        a, b = rows[i], rows[(i + 1) % n]
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
    return obj(bm, m)


def star(radius, tube, m, points, skip):  # glyph lines inside a ring (polygon {points/skip})
    bm = bmesh.new()
    pts = [V((math.cos(i / points * math.tau) * radius, 0, math.sin(i / points * math.tau) * radius)) for i in range(points)]
    for i in range(points):
        p, q = pts[i], pts[(i + skip) % points]
        side = (q - p).cross(UPV).normalized() * tube
        up = V((0, tube, 0))
        a = [bm.verts.new(p + side), bm.verts.new(p + up), bm.verts.new(p - side), bm.verts.new(p - up)]
        b = [bm.verts.new(q + side), bm.verts.new(q + up), bm.verts.new(q - side), bm.verts.new(q - up)]
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
    return obj(bm, m)


def helix(r0, r1, height, turns, tube, m, phase=0.0, n=60):
    bm = bmesh.new()
    prev = None
    for i in range(n + 1):
        u = i / n
        a = phase + u * turns * math.tau
        r = r0 + (r1 - r0) * u
        c = V((math.cos(a) * r, u * height, math.sin(a) * r))
        out = V((math.cos(a), 0, math.sin(a))) * tube
        row = [bm.verts.new(c + out), bm.verts.new(c + V((0, tube, 0))), bm.verts.new(c - out), bm.verts.new(c - V((0, tube, 0)))]
        if prev:
            for k in range(4):
                bm.faces.new([prev[k], prev[(k + 1) % 4], row[(k + 1) % 4], row[k]])
        prev = row
    return obj(bm, m)


# ------------------------------------------------------------------ shared pieces
def crystal_at(spec_t):
    W = G["idle_world_at"](G["SC_SPEC"], G["SC_SEQ"], spec_t)
    return (W["MountR"] @ T(0.0, 3.68, 0.0)).translation.copy()


class Cast:  # what every concept shows while the cast bar fills: the circle is drawn on the ground, motes gather on the staff
    def __init__(self):
        self.outer = torus(R, 0.09, CYAN, 72)
        self.inner = torus(R * 0.86, 0.05, BLUE, 72, gaps=6)
        self.glyph = star(R * 0.86, 0.05, BLUE, 12, 5)
        self.motes = [(crystal(0.6, 0.13, (CYAN, WHITE)), i / 9 * math.tau, i * 0.07) for i in range(9)]

    def play(self, t, tm):
        v = ramp(t, 0.15, 0.5) * (1 - ramp(t, END - 0.3, END))
        k = ramp(t, 0.15, CAST)
        put(self.outer, at(FLOOR, t * 0.5), v * (0.35 + 0.65 * k), v, v * (0.35 + 0.65 * k))
        put(self.inner, at(FLOOR, -t * 0.8), v * k, v, v * k)
        g = v * ramp(t, 0.6, CAST) * (1 - ramp(t, FIN, FIN + 0.3))
        put(self.glyph, at(FLOOR, t * 0.35), g)
        head = crystal_at(tm)
        for o, a, ph in self.motes:
            u = ((t * 1.3 + ph) % 1.0)
            s = (1 - ramp(u, 0.8, 1.0)) * ramp(u, 0, 0.15) * window(t, 0.2, STRIKE, 0.1, 0.1)
            aa = a + t * 4
            p = head + V((math.cos(aa), math.sin(aa * 0.7) * 0.5, math.sin(aa))) * (2.2 * (1 - u) + 0.15)
            put(o, along(p, head - p + V((0, 0.001, 0))), s)


class Shock:  # ground ring running out + a row of ice spikes where it passes
    def __init__(self, radius, n, tall, rings=(CYAN,)):
        self.radius = radius
        self.rings = [torus(1.0, 0.025 - 0.008 * i, m, 56) for i, m in enumerate(rings)]
        self.spikes = []
        for i in range(n):
            a = (i + rng.uniform(-0.25, 0.25)) / n * math.tau
            self.spikes.append((crystal(tall * rng.uniform(0.6, 1.15), tall * 0.16), a, radius * rng.uniform(0.86, 1.04)))

    def play(self, t, t0, hold=1.0):
        for i, o in enumerate(self.rings):
            r = 0.5 + (self.radius - 0.5) * ramp(t, t0 + 0.05 * i, t0 + 0.28 + 0.05 * i)
            v = window(t, t0 + 0.05 * i, t0 + 0.55, 0.02, 0.2)
            put(o, at(FLOOR + V((0, 0.15, 0))), r * v, min(1.0, v) * r * 0.5, r * v)
        for o, a, r in self.spikes:
            born = t0 + 0.16 * r / R
            up = ramp(t, born, born + 0.12)
            down = ramp(t, t0 + hold, t0 + hold + 0.45)
            s = up * (1 - down * 0.6) if born <= t < t0 + hold + 0.45 else 0.0
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(on_circle(a, r, -0.3 - down * 1.2), V((out.x * 0.4, 1, out.z * 0.4))), s, s, s)


class Glacier:  # the finisher growth in the middle
    def __init__(self, tall, n=9):
        self.items = [(crystal(tall, tall * 0.17), V((0, 1, 0)), V((0, 0, 0)))]
        for i in range(n):
            a = i / n * math.tau + 0.3
            out = V((math.cos(a), 0, math.sin(a)))
            h = tall * rng.uniform(0.4, 0.75)
            self.items.append((crystal(h, h * 0.18), V((out.x * 0.75, 1, out.z * 0.75)), out * rng.uniform(0.8, 2.2)))
        self.core = crystal(tall * 1.08, tall * 0.05, (WHITE,))
        self.bits = [(crystal(rng.uniform(0.7, 1.5), 0.22, (CYAN, WHITE, BLUE)), rng.random() * math.tau, rng.uniform(0.4, 1.0)) for _ in range(30)]

    def play(self, t, t0):
        up = ramp(t, t0, t0 + 0.14)
        down = ramp(t, END - 0.45, END)
        s = up * (1 - down) if t >= t0 else 0.0
        for o, d, off in self.items:
            put(o, along(FLOOR + off + V((0, -0.5 - 2.0 * down, 0)), d), s)
        flash = window(t, t0, t0 + 0.3, 0.02, 0.2)
        put(self.core, at(FLOOR), flash)
        for o, a, sp in self.bits:
            u = (t - t0) / 0.9
            v = 1 - ramp(u, 0.6, 1.0) if 0 <= u <= 1 else 0.0
            u = max(0.0, u)
            p = on_circle(a, 1.0 + u * sp * (R - 2), 0.6 + math.sin(min(1.0, u) * math.pi) * 6 * sp)
            put(o, at(p) @ Matrix.Rotation(u * 9 + a, 4, "X"), v)


# ------------------------------------------------------------------ A: your staff, magnified
def giant_staff():
    """parts of a 17-stud copy of the Aether Staff, local +Y = toward the crystal; crystal centre at y = 0"""
    parts = []
    shaft = rod(0.42, (WOOD,), 8)
    parts.append((shaft, V((0, -14.5, 0)), (1, 12.2, 1), 0))
    for i in range(2):
        parts.append((helix(0.55, 0.55, 12.0, 3.0, 0.16, (GOLD,), i * math.pi), V((0, -14.3, 0)), (1, 1, 1), 0))
    parts.append((torus(0.75, 0.3, (GOLD,), 16), V((0, -2.4, 0)), (1, 1, 1), 0))
    for i in range(4):
        a = i / 4 * math.tau
        out = V((math.cos(a), 0, math.sin(a)))
        parts.append((crystal(3.0, 0.38, (GOLD, WOOD)), out * 0.6 + V((0, -2.5, 0)), (1, 1, 1), ("lean", V((out.x * 0.75, 1, out.z * 0.75)))))
        parts.append((crystal(2.0, 0.26, (GOLD, WOOD)), out * 2.1 + V((0, -0.4, 0)), (1, 1, 1), ("lean", V((-out.x * 0.55, 1, -out.z * 0.55)))))
    parts.append((crystal(4.6, 1.25, ICE, 6, 0.42), V((0, -2.0, 0)), (1, 1, 1), 0))
    parts.append((crystal(2.4, 0.45, (WHITE,), 6, 0.45), V((0, -0.9, 0)), (1, 1, 1), 0))
    for i in range(3):
        a = i / 3 * math.tau
        parts.append((crystal(1.3, 0.28, (CYAN, WHITE)), V((math.cos(a) * 3.0, -0.6, math.sin(a) * 3.0)), (1, 1, 1), 1))
    halo = [(torus(3.6, 0.1, CYAN, 40, gaps=5), 1.0), (torus(2.7, 0.07, WHITE, 40, gaps=8), -1.6)]
    return parts, halo


def concept_a():
    cast = Cast()
    parts, halo = giant_staff()
    pulses = [Shock(5.0, 8, 2.2), Shock(9.5, 14, 2.6), Shock(13.5, 18, 3.0)]
    drops = [[crystal(3.2, 0.5, (CYAN, WHITE, BLUE)) for _ in range(3)] for _ in range(3)]
    final = Shock(R, 26, 4.2, (WHITE, CYAN, BLUE))
    glacier = Glacier(9.0)
    seams = [rod(0.09, CYAN) for _ in range(10)]

    def step(t, tm):
        cast.play(t, tm)
        appear = ramp(t, CAST - 0.25, STRIKE + 0.05)
        gone = ramp(t, END - 0.45, END - 0.05)
        v = appear * (1 - gone) if t >= CAST - 0.25 else 0.0
        tilt = V((0, -1.0, -0.12)).normalized()
        kick = sum(1.1 * math.exp(-((t - b + 0.05) / 0.07) ** 2) for b in (B1, B2, B3))  # rises before every pulse
        plunge = ramp(t, FIN - 0.12, FIN)
        lift = ramp(t, B3 + 0.15, FIN - 0.14) * 3.5
        y = GY + 13.5 + kick + lift - plunge * (13.5 + 3.5 - 4.2)
        base = V((0, y, -TARGET))
        M = along(base, tilt)
        for o, off, sc, extra in parts:
            if isinstance(extra, tuple):
                put(o, M @ along(off, extra[1]), v * sc[0], v * sc[1], v * sc[2])
            else:
                spin = Matrix.Rotation(t * 2.4, 4, "Y") if extra == 1 else Matrix.Identity(4)
                put(o, M @ spin @ T(off.x, off.y, off.z), v * sc[0], v * sc[1], v * sc[2])
        for o, sp in halo:
            put(o, at(base, t * sp * 2), v * (1 + 0.35 * kick))
        for i, (b, shock) in enumerate(zip((B1, B2, B3), pulses)):
            shock.play(t, b, FIN - b + 0.1)
            for j, o in enumerate(drops[i]):  # ice thrown from the crystal on every pulse
                a = (i * 3 + j) / 9 * math.tau
                goal = on_circle(a, shock.radius * 0.65, 0.0)
                start = base + V((0, -2.5, 0))
                k = ramp(t, b - 0.14, b)
                s = window(t, b - 0.16, b + 0.3, 0.03, 0.15)
                put(o, along(start.lerp(goal, k) - (goal - start).normalized() * 1.5, goal - start), s)
        final.play(t, FIN, END - FIN - 0.45)
        glacier.play(t, FIN + 0.02)
        for i, o in enumerate(seams):
            a = i / 10 * math.tau + 0.2
            s = window(t, FIN, END, 0.05, 0.4)
            link(o, on_circle(a, 2.0, 0.12), on_circle(a + 0.14, R * 0.97, 0.12), ramp(t, FIN, FIN + 0.18), s)

    return step


# ------------------------------------------------------------------ B: stacked spell rings, a comet through them
def concept_b():
    cast = Cast()
    levels = [(19.0, 7.5, B1, 6, 2), (13.0, 6.0, B2, 8, 3), (7.0, 4.6, B3, 5, 2)]
    rings = []
    for i, (h, r, _, pts, skip) in enumerate(levels):
        rings.append([torus(r, 0.18, CYAN), torus(r * 0.8, 0.08, BLUE, 48, gaps=6), star(r * 0.8, 0.08, CYAN if i != 1 else WHITE, pts, skip),
                      [crystal(1.7, 0.34) for _ in range(pts)], torus(r * 1.18, 0.06, WHITE, 48, gaps=4)])
    head = [crystal(4.2, 1.2, ICE, 6, 0.5), crystal(2.6, 0.55, (WHITE,), 6, 0.5)]
    fins = [crystal(5.0, 0.6, (BLUE, CYAN)) for _ in range(5)]
    tails = [helix(1.5, 0.05, 9.0, 1.3, 0.14, m, i * 2.09) for i, m in enumerate((CYAN, WHITE, BLUE))]
    waves = [Shock(4.5, 8, 1.8), Shock(8.0, 12, 2.2), Shock(11.5, 16, 2.6)]
    final = Shock(R, 26, 4.2, (WHITE, CYAN, BLUE))
    glacier = Glacier(8.0)
    tethers = [rod(0.07, WHITE) for _ in range(6)]

    def step(t, tm):
        cast.play(t, tm)
        for i, ((h, r, beat, pts, skip), (outer, inner, glyph, gems, flare)) in enumerate(zip(levels, rings)):
            born = 0.35 + i * 0.3  # the rings are built one by one during the cast, top first
            v = ramp(t, born, born + 0.22)
            punch = math.exp(-((t - beat) / 0.07) ** 2)
            fall = ramp(t, FIN, FIN + 0.2)  # finisher: all rings drop to the ground and run outward
            grow = 1 + 0.22 * punch + fall * (R / r * (1 - 0.22 * i) - 1)
            y = h * (1 - fall) + 0.2 * (i + 1) * fall
            fade = 1 - ramp(t, FIN + 0.25, FIN + 0.6)
            c = V((0, GY + y, -TARGET))
            s = v * fade if t >= born else 0.0
            put(outer, at(c, t * (0.7 + i * 0.3)), s * grow, s, s * grow)
            put(inner, at(c, -t * 1.4), s * grow, s, s * grow)
            put(glyph, at(c, t * (1.1 if i % 2 else -1.1)), s * grow, s, s * grow)
            for j, o in enumerate(gems):
                a = j / pts * math.tau + t * (0.7 + i * 0.3)
                out = V((math.cos(a), 0, math.sin(a)))
                p = c + out * r * grow
                put(o, along(p, V((out.x, 0.25 - punch, out.z))), s * (1 + 0.5 * punch))
            fl = window(t, beat, beat + 0.3, 0.02, 0.2)
            put(flare, at(c), fl * (1 + 0.8 * ramp(t, beat, beat + 0.25)), fl, fl * (1 + 0.8 * ramp(t, beat, beat + 0.25)))
        # the comet: born above the top ring at the release, each ring it passes makes it bigger
        keys = [(STRIKE - 0.05, 27.0), (B1, 19.0), (B2, 13.0), (B3, 7.0), (FIN - 0.18, 6.2), (FIN, 0.5)]
        y = G["curve_at"](keys, max(t, STRIKE - 0.05))
        size = 0.55 + 0.2 * ramp(t, B1, B1 + 0.06) + 0.25 * ramp(t, B2, B2 + 0.06) + 0.35 * ramp(t, B3, B3 + 0.3)
        v = window(t, STRIKE - 0.1, FIN + 0.06, 0.08, 0.05) * size
        p = V((0, GY + y, -TARGET))
        for i, o in enumerate(head):
            put(o, at(p + V((0, (-2.1, -1.3)[i] * size, 0)), t * 5), v)
        for i, o in enumerate(fins):
            a = i / 5 * math.tau + t * 5
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(p + out * 0.9 * size, V((out.x * 0.35, 1, out.z * 0.35))), v)
        for o in tails:
            put(o, at(p, -t * 9), v)
        for b, w in zip((B1, B2, B3), waves):
            w.play(t, b, FIN - b + 0.1)
        for i, o in enumerate(tethers):
            a = i / 6 * math.tau
            s = window(t, B3, FIN, 0.08, 0.06)
            link(o, V((math.cos(a) * 4.6, GY + 7.0, -TARGET + math.sin(a) * 4.6)), on_circle(a, R * 0.86, 0.1), ramp(t, B3, B3 + 0.25), s)
        final.play(t, FIN, END - FIN - 0.45)
        glacier.play(t, FIN + 0.02)

    return step


# ------------------------------------------------------------------ C: six prisms
def concept_c():
    cast = Cast()
    prisms = []
    for i in range(6):
        parts = [crystal(5.6, 0.85, ICE, 6, 0.4), crystal(6.0, 0.22, (WHITE,), 6, 0.45), torus(1.15, 0.1, GOLD, 20)]
        prisms.append((parts, i / 6 * math.tau + math.pi / 6))
    order = [(0, 3, B1), (2, 5, B2), (4, 1, B3)]
    when = {}
    for a, b, tb in order:
        when[a], when[b] = tb, tb
    edges = [(rod(0.14, CYAN), i, (i + 2) % 6) for i in range(6)] + [(rod(0.08, BLUE), i, (i + 1) % 6) for i in range(6)]
    spokes = [rod(0.1, WHITE) for _ in range(6)]
    pops = [(torus(1.0, 0.07, WHITE, 28), torus(1.0, 0.05, CYAN, 28), i) for i in range(6)]
    spikes = [[(crystal(rng.uniform(1.4, 3.0), 0.4), rng.random() * math.tau, rng.uniform(0.9, 2.6)) for _ in range(7)] for _ in range(6)]
    final = Shock(R, 28, 3.8, (WHITE, CYAN, BLUE))
    glacier = Glacier(11.0, 11)

    def foot(i):
        return on_circle(i / 6 * math.tau + math.pi / 6, R * 0.8, 0.12)

    def step(t, tm):
        cast.play(t, tm)
        head = crystal_at(tm)
        for i, (parts, a) in enumerate(prisms):
            born = 0.3 + i * 0.09  # split off the staff crystal, fly out and hang over the circle
            k = ramp(t, born, born + 0.55)
            hang = on_circle(a, R * 0.8, 11.0 + 0.35 * math.sin(t * 3 + i))
            p = head.lerp(hang, k) + V((0, math.sin(k * math.pi) * 5.0, 0))
            tb = when[i]
            drive = ramp(t, tb - 0.09, tb)
            p = p.lerp(foot(i) + V((0, -1.0, 0)), drive)
            shatter = ramp(t, FIN + 0.05, FIN + 0.25)
            s = (0.25 + 0.75 * k) * (1 - shatter) if t >= born else 0.0
            out = V((math.cos(a), 0, math.sin(a)))
            d = V((-out.x * 0.15 * drive, 1, -out.z * 0.15 * drive)).normalized()
            # point down while hanging (spear-like), settle upright in the ground
            dd = V((0, -1, 0)) if t < tb else d
            base = p + V((0, 5.6 * s, 0)) if t < tb else p
            put(parts[0], along(base, dd, t * 1.5), s)
            put(parts[1], along(base, dd), s)
            put(parts[2], at(p + V((0, 2.9 * s, 0)), t * 4), s)
        for o, w, i in pops:
            tb = when[i]
            v = window(t, tb, tb + 0.35, 0.02, 0.2)
            r = (0.8 + 3.6 * ramp(t, tb, tb + 0.25)) * v
            put(o, at(foot(i)), r, v, r)
            put(w, at(foot(i) + V((0, 0.3, 0))), r * 0.65, v, r * 0.65)
        for i, group in enumerate(spikes):
            tb = when[i]
            for o, a, rr in group:
                s = ramp(t, tb, tb + 0.1) * (1 - ramp(t, END - 0.45, END)) if t >= tb else 0.0
                out = V((math.cos(a), 0, math.sin(a)))
                put(o, along(foot(i) + out * rr + V((0, -0.5, 0)), V((out.x * 0.6, 1, out.z * 0.6))), s)
        for o, i, j in edges:
            born = max(when[i], when[j]) + 0.04  # a line is drawn once both of its prisms are in
            s = window(t, born, END - 0.2, 0.04, 0.3) * (1 + 1.2 * math.exp(-((t - FIN + 0.05) / 0.09) ** 2))
            link(o, foot(i), foot(j), ramp(t, born, born + 0.2), s)
        for i, o in enumerate(spokes):
            s = window(t, FIN - 0.2, END - 0.3, 0.05, 0.3)
            link(o, foot(i), FLOOR + V((0, 0.12, 0)), ramp(t, FIN - 0.2, FIN), s)
        final.play(t, FIN + 0.02, END - FIN - 0.45)
        glacier.play(t, FIN + 0.02)

    return step


STEP = int(round(BLOCK * FPS))
for i, make in enumerate((concept_a, concept_b, concept_c)):
    C.start = i * STEP
    before = set(o.name for o in coll.objects)
    step = make()
    for f in range(i * STEP, (i + 1) * STEP):
        C.frame = f
        step((f - i * STEP) / FPS, f / FPS)
    for o in coll.objects:
        if o.name not in before:
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=(i + 1) * STEP)
            o.keyframe_insert("hide_render", frame=(i + 1) * STEP)

# ground + straw dummies inside the circle (size reference)
me = bpy.data.meshes.new("STW_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-30, 0, 14), (30, 0, 14), (30, 0, -44), (-30, 0, -44))], [], [(0, 1, 2, 3)])
me.materials.append(mat("STW_Ground", (0.04, 0.055, 0.07), 1.0))
floor_ob = bpy.data.objects.new("STW_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))
STRAW = mat("STW_Straw", (0.35, 0.24, 0.08), 1.0)
C.start, C.frame = 0, 0
for a, r in ((0.4, 4.0), (2.6, 6.5), (4.6, 5.0), (1.6, 10.0), (5.6, 11.0)):
    bm = bmesh.new()
    for cx, cy, cz, sx, sy, sz in ((0, 2.0, 0, 0.45, 4.0, 0.45), (0, 2.8, 0, 1.6, 1.8, 1.0), (0, 4.4, 0, 1.1, 1.1, 1.1), (0, 3.2, 0, 3.6, 0.4, 0.4)):
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)), verts=res["verts"])
    o = obj(bm, STRAW)
    o.matrix_world = to_bl(Matrix.Translation(on_circle(a, r, -0.1)))

p0 = to_bl(T(0, GY, 0)).translation
p1 = to_bl(T(0, GY, -TARGET)).translation
fwd = (p1 - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up = V((0, 0, 1))


def camera(name, loc, look, lens):
    cam = bpy.data.objects.get(name)
    if cam:
        bpy.data.objects.remove(cam, do_unlink=True)
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


mid = p0 + fwd * (TARGET * 0.55)
camera("STW_Side", mid + side * 68 + up * 25, mid + up * 11.0, 36)
camera("STW_Game", p0 - fwd * 33 + side * 21 + up * 33, p0 + fwd * 14 + up * 6.0, 32)
scn.camera = bpy.data.objects["STW_Side"]
scn.frame_start, scn.frame_end = 0, STEP - 1
if not scn.world:
    scn.world = bpy.data.worlds.new("STW_World")
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.light = "FLAT"
        sp.shading.color_type = "MATERIAL"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.018, 0.028, 0.045)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.show_region_ui = True

TITLES = ["A  giant staff", "B  spell rings + comet", "C  six prisms"]


class STW_OT_play(bpy.types.Operator):
    bl_idname = "staffrw.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=-1)
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = context.scene
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
            return {"FINISHED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        s.frame_start, s.frame_end = self.idx * int(round(BLOCK * FPS)), (self.idx + 1) * int(round(BLOCK * FPS)) - 1
        s.render.fps = FPS // 3 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class STW_PT_panel(bpy.types.Panel):
    bl_label = "Staff concepts"
    bl_idname = "STW_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "StaffRework"

    def draw(self, context):
        col = self.layout.column()
        col.label(text="play         |  slow")
        for i, title in enumerate(TITLES):
            row = col.row(align=True)
            op = row.operator("staffrw.play", text=title, icon="PLAY")
            op.idx, op.slow, op.cam = i, False, ""
            op = row.operator("staffrw.play", text="1/3")
            op.idx, op.slow, op.cam = i, True, ""
        col.separator()
        col.label(text="Camera")
        for text, cam in (("Side", "STW_Side"), ("Like in game", "STW_Game")):
            op = col.operator("staffrw.play", text=text, icon="CAMERA_DATA")
            op.cam = cam


for cls in (STW_OT_play, STW_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
for other in ("BR_PT_panel", "SRW_PT_panel"):
    if hasattr(bpy.types, other):
        bpy.utils.unregister_class(getattr(bpy.types, other))
scn.frame_set(int(round((FIN + 0.25) * FPS)))
print("[STAFF CONCEPTS] objects", len(coll.objects), "IK warnings", G["warnings"] or "none", "beats", B1, B2, B3, FIN)
