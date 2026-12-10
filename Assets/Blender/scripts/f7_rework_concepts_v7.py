"""
Aetherspire Online - FLOOR 1 MONSTER REWORK, concept lineup (user 2026-12-09: "cooler fantasy, line them all up").
10 detailed faceted concepts in their own scene "F1Rework": Slime A (aether wing) / B (knight) / C (dragon), Hornhare,
Sproutling, Thornback Bear, Capshroom, Rotboar, Mossguard, Thornwolf. Concept stage only: no rig, no export.
Theme: a glade woken by aether, then swallowed by the Grovewarden's thorns the closer you get to the boss.
Units metres, front = -Y, feet at Z = 0. Render -> Assets/Blender/Floor1Rework/.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f1_rework_concepts.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise

SCENE = "F7Rework7"
R = random.Random(11)
TAU = math.tau

sc = bpy.data.scenes.get(SCENE)
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCENE)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
bpy.context.window.scene = sc


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def V(*a):
    return Vector(a)


# ------------------------------------------------------------------ materials
def M(name, rgb, rough=0.75, metal=0.0, emit=0.0, alpha=1.0):
    key = "F1R_" + name
    m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(rgb), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (*lin(rgb), 1)
    b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            pass
        m.use_transparency_overlap = False
    m.diffuse_color = (*lin(rgb), alpha)
    return m


# shared palette
AETHER = M("aether", (0.35, 1.0, 0.86), 0.3, 0, 2.6)
AETHER_SOFT = M("aetherSoft", (0.55, 1.0, 0.92), 0.2, 0, 1.1, 0.55)
THORN = M("thorn", (1.0, 0.17, 0.22), 0.3, 0, 2.4)
THORN_D = M("thornDark", (0.45, 0.05, 0.10), 0.4, 0, 0.25)
GOLD = M("gold", (0.97, 0.76, 0.30), 0.32, 0.85)
STEEL = M("steel", (0.80, 0.85, 0.93), 0.3, 0.8)
STEEL_D = M("steelDark", (0.30, 0.36, 0.50), 0.35, 0.75)
BARK = M("bark", (0.36, 0.23, 0.14))
BARK_D = M("barkDark", (0.22, 0.13, 0.08))
BARK_L = M("barkLight", (0.55, 0.38, 0.22))
LEAF = M("leaf", (0.38, 0.72, 0.24), 0.6)
LEAF_L = M("leafLight", (0.66, 0.90, 0.30), 0.6)
LEAF_D = M("leafDark", (0.17, 0.43, 0.19), 0.7)
MOSS = M("moss", (0.33, 0.52, 0.18), 0.9)
IVORY = M("ivory", (0.95, 0.90, 0.76), 0.45)
BONE = M("bone", (0.82, 0.76, 0.62), 0.55)
INK = M("ink", (0.05, 0.04, 0.07), 0.35)
WHITE = M("white", (1.0, 1.0, 1.0), 0.2, 0, 0.9)
SPORE = M("spore", (0.74, 0.40, 1.0), 0.35, 0, 2.2)
VENOM = M("venom", (0.60, 1.0, 0.25), 0.4, 0, 1.5, 0.42)


# ------------------------------------------------------------------ geometry
CUR = {"root": None, "part": "Body"}


def P(name, side=0):
    """Current moving part for the pieces built next (side -1 / +1 -> ...L / ...R)."""
    CUR["part"] = name + ("L" if side < 0 else "R" if side > 0 else "")


def obj(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.parent = CUR["root"]
    o["part"] = CUR["part"]
    return o


def _basis(d):
    d = d.normalized()
    ref = V(0, 0, 1) if abs(d.z) < 0.9 else V(0, 1, 0)
    a = d.cross(ref).normalized()
    b = a.cross(d).normalized()
    return a, b


def tube(pts, radii, mat, n=9, jit=0.0, name="tube", cap=True, twist=0.0):
    """Faceted tube along pts; radii = float or (side, up) per point. The workhorse: bodies, legs, horns, tails."""
    pts = [Vector(p) for p in pts]
    rings, verts, faces = [], [], []
    prev_a = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        a, b = _basis(d)
        if prev_a is not None:          # keep rings from flipping
            a = (prev_a - d.normalized() * prev_a.dot(d.normalized())).normalized()
            b = a.cross(d.normalized()).normalized()
        prev_a = a
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        rx, ry = r if isinstance(r, (list, tuple)) else (r, r)
        ring = []
        for k in range(n):
            t = TAU * k / n + twist * i
            v = p + a * math.cos(t) * rx + b * math.sin(t) * ry
            if jit:
                v += V(R.uniform(-jit, jit), R.uniform(-jit, jit), R.uniform(-jit, jit))
            ring.append(len(verts))
            verts.append(v)
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(n):
            a_, b_ = rings[i][k], rings[i][(k + 1) % n]
            c_, d_ = rings[i + 1][(k + 1) % n], rings[i + 1][k]
            faces += [(a_, b_, c_), (a_, c_, d_)] if (i + k) % 2 == 0 else [(a_, b_, d_), (b_, c_, d_)]
    if cap:
        faces.append(tuple(reversed(rings[0])))
        faces.append(tuple(rings[-1]))
    return obj(name, verts, faces, mat)


def horn(base, d, length, r, mat, bend=(0, 0, 0), segs=5, n=6, twist=0.0, name="horn"):
    base, d, bend = Vector(base), Vector(d).normalized(), Vector(bend)
    pts, rad = [], []
    for i in range(segs + 1):
        t = i / segs
        pts.append(base + d * length * t + bend * (t * t))
        rad.append(max(r * (1 - t) ** 0.85, 0.004))
    return tube(pts, rad, mat, n=n, name=name, twist=twist)


def ball(c, rad, mat, sub=2, jit=0.0, name="ball", rot=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    rx, ry, rz = rad if isinstance(rad, (list, tuple)) else (rad, rad, rad)
    for v in bm.verts:
        p = V(v.co.x * rx, v.co.y * ry, v.co.z * rz)
        if jit:
            p += p.normalized() * noise.noise(p * 5.0 + V(*c) * 3.0) * jit * 2
        v.co = p
    if rot:
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(rot[1], 3, rot[0]))
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(c))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.parent = CUR["root"]
    o["part"] = CUR["part"]
    return o


def crystal(base, d, length, r, mat, sides=5, name="crystal"):
    base, d = Vector(base), Vector(d).normalized()
    a, b = _basis(d)
    verts = [base - d * length * 0.06]
    for h, k in ((0.08, 0.75), (0.68, 1.0)):
        for s in range(sides):
            t = TAU * s / sides + h
            verts.append(base + d * length * h + (a * math.cos(t) + b * math.sin(t)) * r * k)
    verts.append(base + d * length)
    tip = len(verts) - 1
    faces = []
    for s in range(sides):
        s2 = (s + 1) % sides
        faces += [(0, 1 + s2, 1 + s), (1 + s, 1 + s2, 1 + sides + s2, 1 + sides + s), (1 + sides + s, 1 + sides + s2, tip)]
    return obj(name, verts, faces, mat)


def blade(base, d, side, length, width, mat, th=0.018, curl=(0, 0, 0), name="blade", belly=0.38):
    """Leaf / feather / plate: pointed, with a raised spine on both faces."""
    base, d = Vector(base), Vector(d).normalized()
    side = Vector(side)
    side = (side - d * side.dot(d)).normalized()
    nrm = d.cross(side).normalized()
    curl = Vector(curl)
    st = [(0.0, 0.22), (0.18, 0.80), (belly, 1.0), (0.68, 0.72), (0.86, 0.40)]
    verts, faces = [], []
    for t, w in st:
        c = base + d * length * t + curl * t * t
        verts += [c + side * width * w, c + nrm * th * (1 - t * 0.5), c - side * width * w, c - nrm * th * (1 - t * 0.5)]
    verts.append(base + d * length + curl)
    tip = len(verts) - 1
    for i in range(len(st) - 1):
        for k in range(4):
            a_, b_ = i * 4 + k, i * 4 + (k + 1) % 4
            faces.append((a_, b_, b_ + 4, a_ + 4))
    last = (len(st) - 1) * 4
    for k in range(4):
        faces.append((last + k, last + (k + 1) % 4, tip))
    faces.append((3, 2, 1, 0))
    return obj(name, verts, faces, mat)


def lathe(profile, mat, c=(0, 0, 0), n=18, sq=(1, 1), jit=0.0, name="lathe", wave=0.0, waven=7, cap=True):
    """profile = [(radius, z)] bottom -> top."""
    c = Vector(c)
    verts, faces = [], []
    for i, (r, z) in enumerate(profile):
        for k in range(n):
            t = TAU * k / n
            w = 1 + (wave * math.sin(t * waven) if i == 0 else 0)
            v = c + V(math.cos(t) * r * sq[0] * w, math.sin(t) * r * sq[1] * w, z)
            if jit:
                v += V(R.uniform(-jit, jit), R.uniform(-jit, jit), R.uniform(-jit, jit))
            verts.append(v)
    for i in range(len(profile) - 1):
        for k in range(n):
            a_, b_ = i * n + k, i * n + (k + 1) % n
            faces += [(a_, b_, b_ + n), (a_, b_ + n, a_ + n)] if (i + k) % 2 == 0 else [(a_, b_, a_ + n), (b_, b_ + n, a_ + n)]
    if cap:
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple(range((len(profile) - 1) * n, len(profile) * n)))
    return obj(name, verts, faces, mat)


def torus(c, rmaj, rmin, mat, normal=(0, 1, 0), n=40, m=6, arc=1.0, start=0.0, name="ring"):
    c, normal = Vector(c), Vector(normal).normalized()
    a, b = _basis(normal)
    steps = max(3, int(n * arc))
    pts = [c + (a * math.cos(start + TAU * arc * i / steps) + b * math.sin(start + TAU * arc * i / steps)) * rmaj
           for i in range(steps + 1)]
    if arc >= 0.999:
        rad = [rmin] * len(pts)
    else:
        rad = [max(0.004, rmin * math.sin(math.pi * (i / steps) * 0.9 + 0.15)) for i in range(steps + 1)]
    return tube(pts, rad, mat, n=m, name=name)


def membrane(root, tips, mat, sag=0.16, name="membrane"):
    """Bat wing skin between finger tips, scalloped edge."""
    root = Vector(root)
    tips = [Vector(t) for t in tips]
    verts, faces = [root], []
    for i, t in enumerate(tips):
        verts.append(t)
        if i < len(tips) - 1:
            mid = (t + tips[i + 1]) / 2
            verts.append(mid.lerp(root, sag * 2))
    for i in range(1, len(verts) - 1):
        faces.append((0, i, i + 1))
    return obj(name, verts, faces, mat)


def eye(c, size, mat=None, look=(0, -1, 0), glow=False, slant=0.0, name="eye"):
    """Big readable eye: glossy dark almond + two highlights (cute) or a glowing slit (fierce)."""
    c, f = Vector(c), Vector(look).normalized()
    side = f.cross(V(0, 0, 1)).normalized()
    up = side.cross(f).normalized()
    s = 1 if c.x >= 0 else -1
    long_, tall = (size, size * 0.42) if glow else (size * 0.74, size)
    verts = [c + f * size * 0.2]
    for k in range(14):
        t = TAU * k / 14
        u, v = math.cos(t) * long_, math.sin(t) * tall
        v += u * slant * (1 if side.x * s >= 0 else -1)
        verts.append(c + side * u + up * v)
    obj(name, verts, [(0, 1 + k, 1 + (k + 1) % 14) for k in range(14)], mat or INK)
    if not glow:
        ball(c + f * size * 0.2 + up * size * 0.38 + side * size * 0.2, size * 0.2, WHITE, 2)
        ball(c + f * size * 0.2 - up * size * 0.36 - side * size * 0.18, size * 0.1, WHITE, 1)


def start(name, x, y, yaw=0.0):
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.2
    sc.collection.objects.link(root)
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, math.radians(yaw))
    CUR["root"] = root
    CUR["part"] = "Body"
    return root


# ============================================================ FLOOR 7 v7 : built the Floor 1 way (chibi warriors, lathe + jittered balls + many small trim pieces, 5-6 tones each)
def feather_wing(s, base, rows, mats, aether=True, rise=25, step=15, n=5, yb=0.30):
    """rows = [(length, width)]; fanned feather blades with aether tips."""
    P("Wing", s)
    for r, (ln, wd) in enumerate(rows):
        for k in range(n):
            a = math.radians(rise + k * step - r * 6)
            d = V(s * math.cos(a), yb, math.sin(a))
            b0 = base + V(0, 0.02 * r, -0.05 * k)
            L = ln * (1 - 0.09 * k)
            blade(b0, d, (0, 0, 1), L, wd, mats[(r + k) % len(mats)], th=0.02, curl=(0, 0.08, -0.05))
            if aether and r == 0:
                crystal(b0 + d.normalized() * L, d, 0.12, 0.028, AETHER, 4)


def hem(cx, cz, rad, count, drop, wid, mat, mat2=None, y=0.0):
    for i in range(count):
        t = TAU * (i + 0.25) / count
        blade((cx + math.cos(t) * rad, y + math.sin(t) * rad, cz), (math.cos(t) * 0.35, math.sin(t) * 0.35, -0.9),
              (-math.sin(t), math.cos(t), 0), drop * (1.0 if i % 2 else 0.8), wid, mat2 if (mat2 and i % 2) else mat, th=0.014)


def dawnblade():
    royal = M("7royal", (0.12, 0.22, 0.62), 0.5)
    royal_d = M("7royalD", (0.06, 0.11, 0.36), 0.6)
    royal_l = M("7royalL", (0.30, 0.50, 0.95), 0.45)
    ivo = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    crim = M("7crimson", (0.80, 0.12, 0.20), 0.5)
    crim_d = M("7crimsonD", (0.42, 0.05, 0.12), 0.6)
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.17, 0, 0.64), (s * 0.19, -0.02, 0.36), (s * 0.18, -0.04, 0.10)], [(0.14, 0.14), (0.115, 0.115), (0.12, 0.12)], royal, n=8, jit=0.004)
        ball((s * 0.19, -0.10, 0.40), (0.13, 0.10, 0.14), ivo, 2, jit=0.006)
        blade((s * 0.18, -0.13, 0.52), (0, -0.1, -1), (1, 0, 0), 0.36, 0.09, ivo, th=0.03)
        ball((s * 0.18, -0.10, 0.07), (0.15, 0.22, 0.08), ivo, 2)
        torus((s * 0.18, -0.04, 0.18), 0.125, 0.016, GOLD, normal=(0, 0, 1), n=16)
    P("Body")
    lathe([(0.30, 0.60), (0.34, 0.86), (0.40, 1.10), (0.38, 1.28)], royal, n=14, jit=0.008)
    ball((0, -0.10, 1.06), (0.38, 0.26, 0.30), ivo, 2, jit=0.01)
    torus((0, -0.37, 1.08), 0.125, 0.024, GOLD, normal=(0, 1, 0), n=22)
    crystal((0, -0.36, 1.0), (0, -1, 0.1), 0.11, 0.065, AETHER, 6)
    torus((0, 0, 0.62), 0.33, 0.03, GOLD, normal=(0, 0, 1), n=24)
    for i in range(12):
        t = TAU * i / 12
        blade((math.cos(t) * 0.31, math.sin(t) * 0.31, 0.66), (math.cos(t) * 0.45, math.sin(t) * 0.45, -0.85), (-math.sin(t), math.cos(t), 0),
              0.34, 0.085, royal_l if i % 2 else ivo, th=0.018)
    blade((0, 0.30, 1.22), (0, 0.45, -1), (1, 0, 0), 1.15, 0.36, crim, th=0.02, belly=0.3)
    blade((0, 0.31, 1.22), (0, 0.45, -1), (1, 0, 0), 0.9, 0.12, crim_d, th=0.03, belly=0.3)
    for s in (-1, 1):
        P("Arm", s)
        ball((s * 0.50, 0, 1.22), (0.21, 0.20, 0.16), ivo, 2, jit=0.01)
        torus((s * 0.50, 0, 1.17), 0.2, 0.02, GOLD, normal=(s * 0.3, 0, 1), n=20)
        for k in range(3):
            blade((s * 0.52, 0, 1.30), (s * (0.9 + 0.2 * k), 0.1, 0.1 - 0.4 * k), (0, 1, 0), 0.30 - 0.03 * k, 0.07, royal_l if k else GOLD, th=0.02)
        crystal((s * 0.56, 0, 1.36), (s * 0.4, 0, 1), 0.2, 0.05, AETHER, 6)
    P("Arm", 1)
    h = V(0.52, -0.36, 0.72)
    tube([(0.46, 0, 1.12), (0.62, -0.1, 0.9), h], [0.085, 0.075, 0.085], royal, n=8)
    ball(h, 0.075, ivo, 2)
    sw = V(0.28, -0.1, 1).normalized()
    tube([h - sw * 0.2, h + sw * 0.2], [0.03, 0.03], royal_d, n=6)
    for sd in (-1, 1):
        blade(h + sw * 0.22, (sd, 0, -0.15), (0, 1, 0), 0.30, 0.07, GOLD, th=0.03)
    blade(h + sw * 0.26, sw, (0, 1, 0), 1.9, 0.2, ivo, th=0.07, belly=0.15)
    blade(h + sw * 0.3 + V(0, -0.045, 0), sw, (0, 1, 0), 1.6, 0.04, AETHER, th=0.03, belly=0.15)
    ball(h - sw * 0.22, 0.05, AETHER, 1)
    P("Arm", -1)
    tube([(-0.46, 0, 1.12), (-0.66, -0.04, 0.86), (-0.40, -0.10, 0.68)], [0.085, 0.075, 0.085], royal, n=8)
    ball((-0.40, -0.10, 0.68), 0.075, ivo, 2)
    P("Head")
    ball((0, -0.02, 1.62), (0.27, 0.26, 0.27), ivo, 2, jit=0.008)
    ball((0, -0.18, 1.60), (0.20, 0.12, 0.17), INK, 2)
    for s in (-1, 1):
        eye((s * 0.075, -0.285, 1.63), 0.065, AETHER, (0, -1, 0), glow=True, slant=0.4)
        blade((s * 0.2, -0.10, 1.52), (s * 0.5, -0.4, -0.8), (0, 0, 1), 0.2, 0.06, GOLD, th=0.02)
        horn((s * 0.2, 0, 1.78), (s * 0.9, 0.1, 0.5), 0.42, 0.05, GOLD, bend=(s * 0.1, 0, 0.15))
    for k in range(7):
        a = (k - 3) * 0.3
        blade((0, 0.05, 1.86), (math.sin(a) * 0.9, 0.6, 0.9), (1, 0, 0), 0.46 - 0.04 * abs(k - 3), 0.07, crim if k % 2 else crim_d, th=0.02)
    torus((0, 0.28, 1.66), 0.36, 0.02, AETHER, normal=(0, 1, 0.15), n=30)
    for s in (-1, 1):
        feather_wing(s, V(s * 0.22, 0.28, 1.18), [(1.15, 0.2), (0.85, 0.16)], [royal_l, royal])
    P("Motes")
    for p in ((-0.8, -0.2, 1.2), (0.9, -0.1, 1.6), (-0.4, -0.4, 1.9)):
        ball(p, 0.022, AETHER, 1)


def skyarcher():
    teal = M("7royal", (0.12, 0.22, 0.62), 0.5)
    acc = M("7accTeal", (0.15, 0.78, 0.72), 0.45)
    teal_d = M("7royalD", (0.06, 0.11, 0.36), 0.6)
    teal_l = M("7royalL", (0.30, 0.50, 0.95), 0.45)
    ivo = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    P("Body")
    lathe([(0.36, 0.08), (0.29, 0.4), (0.22, 0.75), (0.20, 1.0), (0.17, 1.12)], teal, n=16, jit=0.008, wave=0.1, waven=9)
    hem(0, 0.22, 0.32, 10, 0.26, 0.085, teal_d, acc)
    for s in (-1, 1):
        tube([(s * 0.14, -0.15, 1.02), (s * 0.04, -0.27, 0.70), (s * 0.06, -0.33, 0.16)], [0.02, 0.026, 0.024], GOLD, n=5)
    torus((0, 0, 0.68), 0.25, 0.026, GOLD, normal=(0, 0, 1), n=22)
    ball((0, -0.12, 0.98), (0.2, 0.15, 0.18), ivo, 2, jit=0.008)
    crystal((0, -0.26, 0.96), (0, -1, 0.1), 0.09, 0.05, AETHER, 6)
    for s in (-1, 1):
        P("Leg", s)
        ball((s * 0.13, -0.12, 0.06), (0.1, 0.15, 0.06), ivo, 2)
        blade((s * 0.19, -0.04, 0.10), (s * 0.7, 0.55, 0.45), (0, 0, 1), 0.34, 0.06, acc, th=0.014)
        blade((s * 0.19, -0.04, 0.07), (s * 0.8, 0.45, 0.2), (0, 0, 1), 0.28, 0.05, teal, th=0.014)
    P("Head")
    ball((0, -0.02, 1.34), (0.20, 0.19, 0.19), ivo, 2)
    ball((0, -0.20, 1.36), (0.17, 0.09, 0.17), INK, 2)
    for s in (-1, 1):
        eye((s * 0.065, -0.285, 1.385), 0.055, AETHER, (0, -1, 0), glow=True, slant=0.35)
    lathe([(0.31, 1.18), (0.34, 1.34), (0.29, 1.54), (0.17, 1.74), (0.04, 1.88)], ivo, c=(0, 0.09, 0), n=16, sq=(1, 0.78), jit=0.01, name="hood")
    torus((0, 0.09, 1.2), 0.31, 0.022, GOLD, normal=(0, 0, 1), n=24)
    tube([(0, 0.1, 1.88), (0, 0.32, 1.78), (0, 0.5, 1.5)], [0.04, 0.03, 0.01], ivo, n=6)
    for s in (-1, 1):
        crystal((s * 0.24, -0.02, 1.52), (s * 0.5, 0, 1), 0.2, 0.04, AETHER, 5)
    P("Arm", -1)
    h = V(-0.50, -0.42, 1.0)
    tube([(-0.2, 0, 1.06), (-0.40, -0.18, 1.04), h], [0.065, 0.058, 0.06], teal_d, n=7)
    ball(h, 0.06, ivo, 2)
    pts, rad = [], [0.012, 0.03, 0.045, 0.03, 0.012]
    for i in range(5):
        t = -1 + i / 2
        pts.append(V(-0.50, -0.62 + 0.28 * t * t, 1.0 + t * 0.9))
    tube(pts, rad, GOLD, n=6, name="bow")
    tube([pts[0], pts[-1]], [0.006, 0.006], AETHER, n=4, name="string")
    for k in (-1, 1):
        crystal(pts[2 + 2 * k], (0, 0.5, k), 0.1, 0.03, AETHER, 4)
    P("Arm", 1)
    h2 = V(0.30, -0.30, 0.92)
    tube([(0.2, 0, 1.06), (0.34, -0.14, 1.0), h2], [0.065, 0.058, 0.06], teal_d, n=7)
    ball(h2, 0.06, ivo, 2)
    crystal(h2 + V(0, 0, -0.1), (0.04, -0.02, 1), 0.7, 0.026, AETHER, 4)
    for k in range(3):
        blade(h2 + V(0, 0, -0.1 - k * 0.0), (0.0, 0.0, 1), (1, 0, 0), 0.14, 0.04, GOLD, th=0.01)
    P("Body")
    tube([(0.18, 0.28, 0.72), (0.26, 0.33, 1.35)], [0.09, 0.10], teal_d, n=7)
    for k in range(4):
        crystal((0.18 + 0.025 * k, 0.28 + 0.01 * k, 1.33 + 0.02 * k), (0.2, 0.05, 1), 0.28, 0.026, AETHER, 4)
    for s in (-1, 1):
        feather_wing(s, V(s * 0.2, 0.26, 1.0), [(0.85, 0.16), (0.6, 0.13)], [teal_l, acc], rise=20, step=17, n=4)
    P("Motes")
    for p in ((-0.9, -0.3, 1.5), (0.7, -0.3, 1.7), (-0.3, -0.5, 0.5)):
        ball(p, 0.022, AETHER, 1)


def bulwark():
    bronze = M("7royal", (0.12, 0.22, 0.62), 0.5)
    bronze_d = M("7royalD", (0.06, 0.11, 0.36), 0.6)
    amber = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    acc = M("7accAmber", (0.95, 0.55, 0.15), 0.4)
    ivo = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.24, 0, 0.62), (s * 0.27, -0.02, 0.34), (s * 0.26, -0.04, 0.10)], [(0.19, 0.19), (0.16, 0.16), (0.17, 0.17)], bronze, n=8, jit=0.005)
        ball((s * 0.27, -0.14, 0.40), (0.17, 0.12, 0.17), amber, 2, jit=0.008)
        ball((s * 0.26, -0.12, 0.08), (0.20, 0.28, 0.09), ivo, 2)
        torus((s * 0.26, -0.04, 0.19), 0.17, 0.02, GOLD, normal=(0, 0, 1), n=16)
    P("Body")
    lathe([(0.42, 0.55), (0.50, 0.85), (0.56, 1.10), (0.50, 1.28)], bronze, n=14, jit=0.01)
    ball((0, -0.16, 1.02), (0.52, 0.34, 0.38), amber, 2, jit=0.014)
    torus((0, -0.5, 1.04), 0.16, 0.03, GOLD, normal=(0, 1, 0), n=22)
    crystal((0, -0.49, 0.97), (0, -1, 0.1), 0.12, 0.08, AETHER, 6)
    torus((0, 0, 0.58), 0.45, 0.035, GOLD, normal=(0, 0, 1), n=24)
    for i in range(10):
        t = TAU * i / 10
        blade((math.cos(t) * 0.43, math.sin(t) * 0.43, 0.6), (math.cos(t) * 0.4, math.sin(t) * 0.4, -0.85), (-math.sin(t), math.cos(t), 0),
              0.32, 0.12, bronze_d if i % 2 else acc, th=0.02)
    for s in (-1, 1):
        P("Arm", s)
        ball((s * 0.68, 0, 1.24), (0.30, 0.28, 0.22), amber, 2, jit=0.014)
        torus((s * 0.68, 0, 1.17), 0.29, 0.026, GOLD, normal=(s * 0.3, 0, 1), n=22)
        for k in range(3):
            crystal((s * (0.62 + 0.1 * k), 0, 1.38), (s * (0.3 + 0.35 * k), 0, 1), 0.26 - 0.04 * k, 0.06, AETHER, 5)
    P("Arm", -1)
    h = V(-0.80, -0.38, 0.70)
    tube([(-0.62, 0, 1.12), (-0.86, -0.1, 0.92), h], [0.12, 0.10, 0.11], bronze, n=8)
    ball(h, 0.10, ivo, 2)
    blade((-0.80, -0.50, 0.12), (0, 0, 1), (1, 0, 0), 1.65, 0.62, bronze_d, th=0.16, belly=0.45, name="shield")
    blade((-0.80, -0.58, 0.28), (0, 0, 1), (1, 0, 0), 1.30, 0.48, M("7royalL", (0.30, 0.50, 0.95), 0.45), th=0.10, belly=0.45, name="shieldface")
    ball((-0.80, -0.70, 0.95), (0.13, 0.05, 0.18), AETHER, 2)
    tube([(-0.80, -0.66, 0.40), (-0.80, -0.66, 1.55)], [0.02, 0.02], GOLD, n=5)
    tube([(-1.12, -0.66, 0.95), (-0.48, -0.66, 0.95)], [0.02, 0.02], GOLD, n=5)
    P("Arm", 1)
    h2 = V(0.80, -0.40, 0.66)
    tube([(0.62, 0, 1.12), (0.88, -0.08, 0.9), h2], [0.12, 0.10, 0.11], bronze, n=8)
    ball(h2, 0.10, ivo, 2)
    tube([h2 + V(0, 0, -0.3), h2 + V(0.02, 0, 0.95)], [0.04, 0.045], bronze_d, n=7)
    mh = h2 + V(0.02, 0, 1.12)
    ball(mh, (0.22, 0.22, 0.22), ivo, 2, jit=0.02)
    for k in range(8):
        t = TAU * k / 8
        crystal(mh + V(math.cos(t) * 0.18, math.sin(t) * 0.18, 0), (math.cos(t), math.sin(t), 0.2), 0.16, 0.05, AETHER if k % 2 else GOLD, 4)
    torus(mh + V(0, 0, -0.2), 0.12, 0.02, GOLD, normal=(0, 0, 1), n=16)
    P("Head")
    ball((0, -0.04, 1.62), (0.33, 0.30, 0.30), ivo, 2, jit=0.01)
    ball((0, -0.24, 1.60), (0.25, 0.12, 0.18), INK, 2)
    for s in (-1, 1):
        eye((s * 0.09, -0.35, 1.64), 0.075, AETHER, (0, -1, 0), glow=True, slant=-0.2)
        horn((s * 0.28, 0, 1.76), (s * 0.7, 0, 0.5), 0.6, 0.085, GOLD, bend=(s * 0.1, 0, 0.5), segs=6)
        blade((s * 0.27, -0.14, 1.5), (s * 0.4, -0.5, -0.8), (0, 0, 1), 0.28, 0.08, GOLD, th=0.03)
    blade((0, -0.1, 1.9), (0, 0.2, 1), (1, 0, 0), 0.34, 0.1, GOLD, th=0.03)
    torus((0, -0.1, 1.22), 0.34, 0.03, GOLD, normal=(0, 0, 1), n=22)
    for s in (-1, 1):
        feather_wing(s, V(s * 0.3, 0.3, 1.1), [(0.8, 0.2), (0.6, 0.16)], [M("7royalL", (0.30, 0.50, 0.95), 0.45), amber], rise=15, step=18, n=4)
    P("Ring")
    torus((0, 0, 0.03), 1.1, 0.025, AETHER, normal=(0, 0, 1), n=40)


def choirmage():
    vio = M("7royal", (0.12, 0.22, 0.62), 0.5)
    vio_d = M("7royalD", (0.06, 0.11, 0.36), 0.6)
    vio_l = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    acc = M("7accViolet", (0.72, 0.52, 1.0), 0.45)
    ivo = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    P("Body")
    lathe([(0.46, 0.06), (0.36, 0.28), (0.27, 0.55), (0.25, 0.80), (0.20, 1.02)], vio, n=18, jit=0.01, wave=0.12, waven=9)
    hem(0, 0.19, 0.40, 9, 0.22, 0.09, vio_d, acc)
    for s in (-1, 1):
        tube([(s * 0.17, -0.19, 0.98), (s * 0.03, -0.28, 0.66), (s * 0.06, -0.40, 0.14)], [0.03, 0.036, 0.03], acc, n=5)
    torus((0, 0, 0.62), 0.28, 0.028, GOLD, normal=(0, 0, 1), n=24)
    crystal((0, -0.29, 0.62), (0, -1, 0), 0.08, 0.055, AETHER, 6)
    ball((0, 0, 1.0), (0.42, 0.3, 0.14), GOLD, 2, jit=0.008)
    P("Head")
    ball((0, -0.02, 1.2), (0.20, 0.19, 0.19), ivo, 2)
    ball((0, -0.17, 1.2), (0.17, 0.09, 0.17), INK, 2)
    for s in (-1, 1):
        eye((s * 0.065, -0.255, 1.215), 0.055, AETHER, (0, -1, 0), glow=True, slant=0.35)
    lathe([(0.31, 1.04), (0.36, 1.20), (0.30, 1.42), (0.17, 1.64), (0.03, 1.84)], vio_l, c=(0, 0.08, 0), n=18, sq=(1, 0.8), jit=0.012, name="hood")
    torus((0, 0.08, 1.06), 0.32, 0.024, GOLD, normal=(0, 0, 1), n=24)
    blade((0, -0.10, 1.34), (0, -0.4, -1), (1, 0, 0), 0.34, 0.2, ivo, th=0.02, name="veil")
    for rr, h, mt in ((0.50, 1.50, GOLD), (0.74, 1.62, AETHER), (0.98, 1.74, GOLD)):
        torus((0, 0.32, h), rr, 0.022, mt, normal=(0, 1, 0.12), n=40)
        crystal((0, 0.34, h + rr), (0, 0, 1), 0.14, 0.04, AETHER, 5)
    for s in (-1, 1):
        P("Arm", s)
        h = V(s * 0.50, -0.34, 0.86)
        tube([(s * 0.22, -0.02, 0.98), (s * 0.42, -0.10, 0.90), h], [0.09, 0.10, 0.14], vio, n=9)
        torus(h, 0.14, 0.02, GOLD, normal=h - V(s * 0.42, -0.1, 0.9), n=18)
        ball(h + V(s * 0.03, -0.05, 0), 0.06, ivo, 2)
        blade((s * 0.5, -0.1, 0.9), (s * 0.3, -0.2, -1), (0, 1, 0), 0.42, 0.14, acc, th=0.02)
    P("Arm", 1)
    a, b = V(0.62, -0.42, 0.04), V(0.58, -0.43, 1.65)
    tube([a, a.lerp(b, 0.4) + V(0.03, 0, 0), a.lerp(b, 0.75) + V(-0.02, 0, 0), b], [0.026, 0.032, 0.028, 0.04], GOLD, n=7)
    torus(b + V(0, 0, 0.12), 0.18, 0.026, GOLD, normal=(1, 0, 0), n=24)
    ball(b + V(0, 0, 0.12), 0.10, AETHER, 2)
    for k in range(5):
        t = TAU * k / 5
        blade(b + V(0, 0, -0.1), (math.cos(t) * 0.6, math.sin(t) * 0.6, 0.6), (0, 0, 1), 0.2, 0.05, ivo, th=0.012)
    P("Orbs")
    for p, r in (((-0.9, -0.2, 1.0), 0.08), ((-0.7, 0.2, 1.8), 0.06), ((0.95, 0.1, 1.3), 0.06), ((0.2, -0.7, 1.9), 0.05)):
        ball(p, r, AETHER, 2)
        torus(p, r * 1.9, 0.007, GOLD, normal=(0.2, -0.5, 0.8), arc=0.65, start=r * 40)


def duelist():
    rose = M("7rose", (0.88, 0.25, 0.48), 0.5)
    rose_d = M("7royalD", (0.06, 0.11, 0.36), 0.6)
    rose_l = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    ivo = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.16, 0.04, 0.82), (s * 0.20, 0.14, 0.52), (s * 0.17, -0.08, 0.30), (s * 0.17, -0.14, 0.08)], [0.12, 0.10, 0.07, 0.07], rose_d, n=8, jit=0.004)
        ball((s * 0.20, 0.12, 0.54), (0.13, 0.13, 0.12), ivo, 2, jit=0.006)
        blade((s * 0.17, -0.14, 0.34), (0, -0.2, -1), (1, 0, 0), 0.3, 0.07, ivo, th=0.02)
        ball((s * 0.17, -0.20, 0.05), (0.09, 0.2, 0.05), ivo, 2)
        for dx in (-0.05, 0.0, 0.05):
            crystal((s * 0.17 + dx, -0.36, 0.04), (0, -1, 0), 0.1, 0.02, ivo, 4)
    P("Body")
    lathe([(0.26, 0.80), (0.30, 1.0), (0.34, 1.22), (0.32, 1.38)], rose_d, n=14, jit=0.006)
    ball((0, -0.08, 1.20), (0.32, 0.22, 0.24), ivo, 2, jit=0.008)
    torus((0, -0.29, 1.22), 0.1, 0.02, GOLD, normal=(0, 1, 0), n=20)
    crystal((0, -0.28, 1.17), (0, -1, 0.1), 0.09, 0.055, AETHER, 6)
    torus((0, 0, 0.82), 0.27, 0.026, GOLD, normal=(0, 0, 1), n=22)
    for s in (-1, 1):
        tube([(s * 0.08, 0.1, 0.80), (s * 0.12, 0.35, 0.5), (s * 0.18, 0.5, 0.05)], [0.05, 0.045, 0.01], rose, n=6)
        blade((s * 0.12, -0.2, 0.84), (s * 0.3, -0.3, -1), (0, 1, 0), 0.4, 0.09, rose_l, th=0.02)
    for s in (-1, 1):
        P("Arm", s)
        ball((s * 0.40, 0, 1.38), (0.17, 0.16, 0.13), rose_l, 2, jit=0.008)
        torus((s * 0.40, 0, 1.33), 0.16, 0.018, GOLD, normal=(s * 0.3, 0, 1), n=18)
        h = V(s * 0.78, -0.16, 1.62)
        tube([(s * 0.36, 0, 1.30), (s * 0.60, -0.06, 1.50), h], [0.065, 0.055, 0.06], rose_d, n=7)
        ball(h, 0.06, ivo, 2)
        blade(h, (s * 0.25, -0.1, 1), (0, 1, 0), 1.45, 0.11, ivo, th=0.04, belly=0.2, curl=(s * -0.28, 0, 0.05))
        blade(h + V(0, -0.03, 0.05), (s * 0.25, -0.1, 1), (0, 1, 0), 1.15, 0.025, AETHER, th=0.02, belly=0.2, curl=(s * -0.2, 0, 0.04))
        h2 = V(s * 0.66, -0.48, 1.12)
        tube([(s * 0.34, -0.02, 1.2), (s * 0.5, -0.2, 1.1), h2], [0.06, 0.052, 0.056], rose_d, n=7)
        ball(h2, 0.058, ivo, 2)
        blade(h2, (s * 0.35, -1, 0.05), (0, 0, 1), 1.25, 0.1, ivo, th=0.04, belly=0.2, curl=(s * 0.18, 0, 0.0))
        blade(h2 + V(0, -0.03, 0.03), (s * 0.35, -1, 0.05), (0, 0, 1), 1.0, 0.022, AETHER, th=0.02, belly=0.2)
    P("Head")
    ball((0, 0.0, 1.78), (0.2, 0.25, 0.23), ivo, 2, jit=0.008)
    ball((0, -0.19, 1.77), (0.16, 0.1, 0.17), INK, 2)
    for s in (-1, 1):
        eye((s * 0.07, -0.285, 1.80), 0.06, AETHER, (0, -1, 0), glow=True, slant=0.5)
        eye((s * 0.045, -0.29, 1.72), 0.036, AETHER, (0, -1, 0), glow=True, slant=0.5)
        horn((s * 0.1, 0.06, 1.9), (s * 0.5, 0.9, 0.4), 0.85, 0.05, GOLD, bend=(s * 0.1, 0.3, 0.2), segs=6)
        blade((s * 0.18, -0.06, 1.72), (s * 0.6, 0.2, -0.5), (0, 0, 1), 0.26, 0.07, GOLD, th=0.02)
    tube([(0, 0.18, 1.82), (0, 0.45, 1.7), (0, 0.65, 1.3), (0, 0.7, 0.8)], [0.05, 0.05, 0.035, 0.01], rose, n=6)
    torus((0, 0.22, 1.8), 0.28, 0.018, AETHER, normal=(0, 1, 0.1), n=26)
    for s in (-1, 1):
        feather_wing(s, V(s * 0.16, 0.24, 1.3), [(0.9, 0.15), (0.62, 0.12)], [M("7royalL", (0.30, 0.50, 0.95), 0.45), rose], rise=30, step=14, n=4)


def veilwarden():
    vio_d = M("7royalD", (0.06, 0.11, 0.36), 0.6)
    vio = M("7royal", (0.12, 0.22, 0.62), 0.5)
    vio_l = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    acc = M("7accViolet", (0.72, 0.52, 1.0), 0.45)
    ivo = M("7ivory", (0.96, 0.93, 0.84), 0.4)
    P("Body")
    lathe([(0.44, 0.04), (0.34, 0.40), (0.28, 0.85), (0.26, 1.25), (0.30, 1.52), (0.24, 1.66)], vio_d, n=18, jit=0.01, wave=0.1, waven=9)
    hem(0, 0.14, 0.38, 12, 0.34, 0.1, vio, acc)
    blade((0, -0.27, 1.5), (0, -0.05, -1), (1, 0, 0), 1.25, 0.14, GOLD, th=0.03, belly=0.3)
    for s in (-1, 1):
        blade((s * 0.2, -0.25, 1.62), (s * 0.6, -0.3, 0.8), (0, 1, 0), 0.4, 0.1, vio_l, th=0.02)
        blade((s * 0.22, -0.2, 1.7), (s * 0.7, -0.1, 0.9), (0, 1, 0), 0.34, 0.09, GOLD, th=0.02)
    torus((0, 0, 0.9), 0.30, 0.026, GOLD, normal=(0, 0, 1), n=22)
    crystal((0, -0.30, 1.32), (0, -1, 0.1), 0.10, 0.06, AETHER, 6)
    torus((0, -0.28, 1.34), 0.12, 0.022, GOLD, normal=(0, 1, 0), n=20)
    for s in (-1, 1):
        P("Leg", s)
        ball((s * 0.15, -0.14, 0.06), (0.1, 0.17, 0.06), ivo, 2)
        P("Arm", s)
        ball((s * 0.32, 0, 1.62), (0.2, 0.19, 0.15), ivo, 2, jit=0.008)
        torus((s * 0.32, 0, 1.57), 0.19, 0.02, GOLD, normal=(s * 0.3, 0, 1), n=18)
    P("Arm", -1)
    h = V(-0.42, -0.40, 1.08)
    tube([(-0.3, 0, 1.55), (-0.5, -0.1, 1.3), h], [0.055, 0.05, 0.055], vio_d, n=7)
    ball(h, 0.055, ivo, 2)
    P("Arm", 1)
    h2 = V(0.46, -0.50, 1.28)
    tube([(0.3, 0, 1.55), (0.52, -0.2, 1.42), h2], [0.055, 0.05, 0.055], vio_d, n=7)
    ball(h2, 0.055, ivo, 2)
    tube([h2 + V(0, 0, 0.06), h2 + V(0, 0, 0.3)], [0.01, 0.01], GOLD, n=4)
    ball(h2 + V(0, 0, 0.42), 0.12, AETHER, 2)
    torus(h2 + V(0, 0, 0.42), 0.17, 0.012, GOLD, normal=(0, 1, 0), n=20)
    torus(h2 + V(0, 0, 0.42), 0.17, 0.012, GOLD, normal=(1, 0, 0), n=20)
    P("Head")
    ball((0, 0, 1.98), (0.22, 0.2, 0.30), ivo, 2, jit=0.008)
    tube([(0, -0.19, 1.80), (0, -0.2, 1.98), (0, -0.19, 2.14)], [0.014, 0.022, 0.014], AETHER, n=5)
    ball((0, -0.18, 2.1), (0.07, 0.03, 0.04), AETHER, 1)
    blade((0, -0.05, 2.22), (0, 0.1, 1), (1, 0, 0), 0.3, 0.1, GOLD, th=0.03)
    for s in (-1, 1):
        blade((s * 0.2, 0.02, 2.0), (s * 0.4, 0.8, -0.8), (0, 0, 1), 0.9, 0.12, acc, th=0.02)
    torus((0, 0.34, 2.06), 0.5, 0.025, GOLD, normal=(0, 1, 0.1), n=36)
    P("Blades")
    for k in range(7):
        a = (k - 3) * 0.33
        base = V(math.sin(a) * 0.62, 0.46, 2.06 + math.cos(a) * 0.5 - 0.1 * abs(k - 3))
        blade(base, (math.sin(a) * 0.9, 0.1, math.cos(a)), (0, 1, 0), 1.05 - 0.06 * abs(k - 3), 0.12, ivo if k % 2 else GOLD, th=0.04, belly=0.2)
        blade(base + V(0, 0.03, 0), (math.sin(a) * 0.9, 0.1, math.cos(a)), (0, 1, 0), 0.8, 0.026, AETHER, th=0.03, belly=0.2)


LINE = [
    (dawnblade, "A_Dawnblade", -8.5, 4.0, 22, "DAWNBLADE", "Garden Terraces"),
    (skyarcher, "B_Skyarcher", -5.1, 4.0, 14, "SKYARCHER", "Garden Terraces"),
    (bulwark, "C_Bulwark", -1.7, 4.0, 18, "BULWARK SERAPH", "Mirror Canals"),
    (choirmage, "D_Choirmage", 1.7, 4.0, -12, "CHOIRMAGE", "Mirror Canals"),
    (duelist, "E_Duelist", 5.1, 4.0, -22, "FOURFOLD DUELIST", "Halo Court"),
    (veilwarden, "F_Veilwarden", 8.5, 4.0, -10, "VEIL WARDEN", "Halo Court"),
]


def build_all():
    for fn, name, x, y, yaw, lab, sub in LINE:
        start(name, x, y, yaw)
        fn()
    CUR["root"] = None


build_all()


# ------------------------------------------------------------------ stage, labels, lights, camera
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Floor7Rework", "v7")


def link(o):
    sc.collection.objects.link(o)
    return o


def flat(name, verts, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [tuple(range(len(verts)))])
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def label(name, text, x, y, size, mat):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x = text, size, "CENTER"
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    o.location = (x, y, 0.07)
    o.rotation_euler = (math.radians(52), 0, 0)


floor_m = M("stageFloor", (0.13, 0.16, 0.20), 0.9)
pad_m = M("stagePad", (0.20, 0.25, 0.29), 0.9)
title_m = M("stageTitle", (0.97, 0.86, 0.55), 0.5, 0, 1.0)
sub_m = M("stageSub", (0.80, 0.86, 0.95), 0.5, 0, 0.7)
flat("STAGE_ground", [(-60, -30, -0.02), (60, -30, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in LINE:
    r = 1.15 if y < 1 else 1.3
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * r, y + math.sin(TAU * i / 48) * r, 0.0) for i in range(48)],
         pad_m)
    fy = y - (1.55 if y < 1 else 1.95)
    label("STAGE_l_" + name, lab, x, fy, 0.30, title_m)
    label("STAGE_s_" + name, sub, x, fy - 0.40, 0.22, sub_m)

world = sc.world or bpy.data.worlds.new("F1R_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.12, 0.17, 0.27, 1)
bg.inputs[1].default_value = 0.9
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.4, (1.0, 0.94, 0.85)),
                               ("STAGE_fill", (68, 0, 50), 0.9, (0.7, 0.82, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 2.8, (0.55, 0.85, 1.0))):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy, ld.color, ld.angle = energy, col, math.radians(8)
    link(bpy.data.objects.new(name, ld)).rotation_euler = [math.radians(a) for a in rot]
sc.view_settings.view_transform = "Standard"


def camera(name, target, dist, elev, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    o = link(bpy.data.objects.new(name, cd))
    t, e = Vector(target), math.radians(elev)
    o.location = t + V(0, -math.cos(e), math.sin(e)) * dist
    o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def shot(cam, file, w, h, only=None):
    names = [r[1] for r in LINE]
    for o in sc.objects:                                      # close-ups show only their own group
        top = o.parent.name if o.parent else o.name
        owner = next((n for n in names if top == n or o.name.endswith("_" + n)), None)
        o.hide_render = bool(only and owner and owner not in only)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=sc.name)


os.makedirs(OUT, exist_ok=True)
CAM_ALL = camera("STAGE_cam", (0, 4.0, 1.0), 31, 17, 46)
if not globals().get("NO_RENDER"):
    shot(CAM_ALL, "lineup.png", 2400, 1000)
    for fn, name, x, y, yaw, lab, sub in LINE:
        shot(camera("STAGE_cam_" + name, (x, y, 1.0), 8.5, 10, 46), "close_%s.png" % name, 1300, 1100, [name])
    for o in sc.objects:
        o.hide_render = False
sc.camera = CAM_ALL
sc.render.resolution_x, sc.render.resolution_y = 2400, 1000
print("F7 v7 built:", len(sc.objects), "objects")
