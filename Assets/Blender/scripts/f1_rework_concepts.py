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

SCENE = "F1Rework"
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


# ------------------------------------------------------------------ slimes
SLIME_PROFILE = [(0.40, 0.0), (0.55, 0.05), (0.60, 0.16), (0.575, 0.32), (0.50, 0.50), (0.39, 0.66), (0.25, 0.79),
                 (0.12, 0.87), (0.03, 0.93)]


def slime_surface(z):
    p = SLIME_PROFILE
    for (r0, z0), (r1, z1) in zip(p, p[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
    return p[-1][0]


def slime_front(x, z, push=0.012):
    r = slime_surface(z)
    return V(x, -math.sqrt(max(r * r - x * x, 0.001)) - push, z)


def slime_face(zeye=0.44, dx=0.19, size=0.095, slit=False, col=None, fangs=False):
    for s in (-1, 1):
        p = slime_front(s * dx, zeye, 0.02)
        look = V(p.x, p.y, 0.12).normalized()
        if slit:
            eye(p, size * 1.15, col or AETHER, look, glow=True, slant=0.42)
            blade(p + V(-s * 0.01, -0.025, -0.035), (0, 0, 1), (1, 0, 0), 0.07, 0.012, INK, th=0.006, belly=0.5)
        else:
            eye(p, size, None, look)
        a = slime_front(s * (dx + 0.10), zeye + 0.17, 0.015)
        b = slime_front(s * (dx - 0.085), zeye + 0.115, 0.015)
        tube([a, (a + b) / 2 + V(0, -0.02, 0.012), b], [0.012, 0.02, 0.009], INK, n=5)
    m = [slime_front(x, z, 0.012) for x, z in ((-0.085, 0.285), (-0.04, 0.255), (0, 0.268), (0.04, 0.255), (0.085, 0.29))]
    tube(m, [0.006, 0.012, 0.012, 0.012, 0.006], INK, n=5)
    if fangs:
        for s in (-1, 1):
            horn(slime_front(s * 0.05, 0.262, 0.02), (0, -0.1, -1), 0.075, 0.022, IVORY)


def slime_body(outer, inner, bubbles=True):
    lathe(SLIME_PROFILE, outer, n=22, jit=0.006, name="body")
    lathe([(r * 0.62, z * 0.62 + 0.07) for r, z in SLIME_PROFILE], inner, n=14, jit=0.012, name="inner")
    P("Puddle")
    for i in range(7):                                      # puddle droplets round the base
        t = i * 0.9 + 0.4
        ball((math.cos(t) * (0.62 + R.random() * 0.1), math.sin(t) * (0.62 + R.random() * 0.1), 0.025),
             (0.07, 0.07, 0.035), outer, 2)
    P("Body")
    if bubbles:
        for _ in range(9):
            t, z = R.uniform(0, TAU), R.uniform(0.1, 0.6)
            r = slime_surface(z) * R.uniform(0.45, 0.82)
            ball((math.cos(t) * r, math.sin(t) * r, z), R.uniform(0.012, 0.028), WHITE, 1)


def slime_a():
    gel = M("slimeA", (0.36, 0.86, 0.95), 0.08, 0, 0.28, 0.46)
    deep = M("slimeAdeep", (0.12, 0.55, 0.85), 0.15, 0, 0.35, 0.55)
    wing = M("slimeAwing", (0.62, 0.96, 1.0), 0.1, 0.1, 0.9, 0.7)
    slime_body(gel, deep)
    crystal((0, 0.05, 0.15), (0, 0, 1), 0.46, 0.12, AETHER, 6)
    for s in (-1, 1):
        crystal((s * 0.08, 0.1, 0.18), (s * 0.5, 0.1, 1), 0.26, 0.06, AETHER, 5)
    slime_face()
    for s in (-1, 1):                                       # two pairs of crystal wings
        P("Wing", s)
        shoulder = V(s * 0.44, 0.2, 0.52)
        elbow = shoulder + V(s * 0.42, 0.08, 0.34)
        tube([shoulder, (shoulder + elbow) / 2 + V(0, 0, 0.09), elbow], [0.045, 0.034, 0.018], GOLD, n=6)
        for i, (ang, ln) in enumerate(((62, 0.72), (38, 0.80), (14, 0.70), (-10, 0.55), (-32, 0.40))):
            a = math.radians(ang)
            base = shoulder.lerp(elbow, 1.0 - i * 0.2)
            blade(base, (s * math.cos(a), 0.12, math.sin(a)), (0, 0, 1), ln, 0.085 - i * 0.006, wing, th=0.02,
                  curl=(0, 0, -0.07), belly=0.45)
            blade(base + V(0, -0.025, 0), (s * math.cos(a), 0.12, math.sin(a)), (0, 0, 1), ln * 0.58, 0.016, AETHER,
                  th=0.01, curl=(0, 0, -0.025))
        low = V(s * 0.50, 0.17, 0.30)
        for ang, ln in ((-18, 0.46), (-40, 0.36), (-60, 0.26)):
            a = math.radians(ang)
            blade(low, (s * math.cos(a), 0.2, math.sin(a)), (0, 0, 1), ln, 0.055, wing, th=0.016)
        ball(shoulder, 0.07, GOLD, 1)
        crystal(shoulder + V(0, -0.05, 0), (0, -1, 0.2), 0.09, 0.04, AETHER)
    P("Crown")
    torus((0, 0, 1.07), 0.17, 0.016, GOLD, normal=(0, -0.2, 1))           # floating crown
    for i in range(5):
        t = TAU * i / 5 + 0.3
        p = V(math.cos(t) * 0.17, math.sin(t) * 0.17, 1.07)
        crystal(p, (math.cos(t) * 0.35, math.sin(t) * 0.35, 1), 0.16 if i % 2 else 0.11, 0.032, AETHER)
    P("Drops")
    for p, r in (((-0.55, -0.25, 0.98), 0.038), ((0.6, -0.1, 1.12), 0.028), ((0.34, -0.45, 0.9), 0.02)):
        ball(p, (r, r, r * 1.3), AETHER_SOFT, 2)
        horn(V(*p) + V(0, 0, r), (0, 0, 1), r * 2.2, r * 0.7, AETHER_SOFT)


def slime_b():
    gel = M("slimeB", (0.25, 0.55, 0.98), 0.1, 0, 0.22, 0.66)
    deep = M("slimeBdeep", (0.10, 0.25, 0.66), 0.2, 0, 0.2, 0.8)
    red = M("plume", (0.88, 0.16, 0.20), 0.55)
    slime_body(gel, deep)
    slime_face(zeye=0.43)
    helm = [(0.505, 0.555), (0.49, 0.62), (0.43, 0.74), (0.33, 0.86), (0.19, 0.955), (0.05, 1.0)]
    lathe(helm, STEEL, n=20, name="helm")
    torus((0, 0, 0.565), 0.508, 0.032, GOLD, normal=(0, 0, 1))
    for i in range(11):                                     # crest ridge + plume
        t = -1.15 + i * 0.23
        y, z = math.sin(t) * 0.40, 0.62 + math.cos(t) * 0.40
        blade((0, y, z), (0, 0.55 + t * 0.4, 0.85 - abs(t) * 0.25), (0, 1, -0.2), 0.30 - abs(t - 0.1) * 0.07, 0.07,
              red, th=0.03, curl=(0, 0.14, -0.06))
    blade((0, -0.50, 0.68), (0, -0.12, -1), (1, 0, 0), 0.22, 0.045, GOLD, th=0.028)       # nose guard
    crystal((0, -0.455, 0.70), (0, -0.55, 0.85), 0.17, 0.06, AETHER, 6)
    for s in (-1, 1):
        blade((s * 0.24, -0.43, 0.655), (s * 1, 0.5, 0.35), (0, 0, 1), 0.34, 0.052, GOLD, th=0.022)
        P("Wing", s)
        hinge = V(s * 0.46, 0.05, 0.66)
        ball(hinge, 0.085, GOLD, 1)
        for i, (ang, ln) in enumerate(((64, 0.55), (46, 0.50), (28, 0.42), (10, 0.32))):
            a = math.radians(ang)
            blade(hinge + V(s * 0.02, 0.03 * i, 0), (s * math.cos(a), 0.28, math.sin(a)), (0, 0, 1), ln, 0.062,
                  STEEL if i % 2 == 0 else STEEL_D, th=0.02, curl=(0, 0.05, 0.06), belly=0.5)
        P("Body")
        ball((s * 0.57, -0.06, 0.25), (0.08, 0.17, 0.17), STEEL, 1)                       # side plates
        ball((s * 0.64, -0.08, 0.25), (0.035, 0.09, 0.09), GOLD, 1)
    P("Sword")
    sx, sy = 0.92, -0.22                                                                  # floating sword
    blade((sx, sy, 0.50), (0.12, 0, 1), (1, 0, -0.12), 0.80, 0.085, M("sword", (0.55, 0.92, 1.0), 0.1, 0.3, 1.3, 0.9),
          th=0.032, belly=0.6)
    blade((sx, sy - 0.034, 0.52), (0.12, 0, 1), (1, 0, -0.12), 0.58, 0.018, WHITE, th=0.006)
    tube([(sx - 0.18, sy, 0.53), (sx, sy, 0.485), (sx + 0.18, sy, 0.49)], [0.022, 0.048, 0.022], GOLD, n=6)
    tube([(sx, sy, 0.47), (sx - 0.032, sy, 0.24)], [0.032, 0.03], INK, n=7)
    for k in range(4):
        torus((sx - 0.006 - k * 0.0075, sy, 0.43 - k * 0.052), 0.034, 0.007, GOLD, normal=(0.12, 0, 1), n=12)
    crystal((sx - 0.035, sy, 0.235), (-0.15, 0, -1), 0.11, 0.045, AETHER)
    torus((sx - 0.02, sy, 0.36), 0.14, 0.008, AETHER_SOFT, normal=(0.12, 0, 1), arc=0.7, start=2.0)


def slime_c():
    gel = M("slimeC", (0.55, 0.28, 0.92), 0.12, 0, 0.2, 0.8)
    deep = M("slimeCdeep", (0.30, 0.08, 0.55), 0.2, 0, 0.35, 0.9)
    skin = M("slimeCskin", (0.82, 0.30, 0.72), 0.35, 0, 0.18, 0.88)
    belly = M("slimeCbelly", (1.0, 0.72, 0.45), 0.35)
    slime_body(gel, deep, bubbles=False)
    slime_face(zeye=0.45, slit=True, col=M("dragonEye", (1.0, 0.85, 0.15), 0.2, 0, 2.2), fangs=True)
    for s in (-1, 1):
        P("Body")
        horn((s * 0.24, -0.08, 0.74), (s * 0.55, 0.05, 0.85), 0.52, 0.10, BONE, bend=(s * 0.02, 0.30, 0), segs=7, n=7)
        for k in range(3):
            torus((s * (0.27 + k * 0.05), -0.08 + k * k * 0.012, 0.79 + k * 0.075), 0.088 - k * 0.018, 0.012, GOLD,
                  normal=(s * 0.55, 0.15 + k * 0.1, 0.85), n=14)
        horn((s * 0.37, 0.0, 0.62), (s, 0.25, 0.3), 0.2, 0.055, BONE, bend=(0, 0.06, 0.05))
        P("Wing", s)
        root = V(s * 0.40, 0.26, 0.54)
        wrist = root + V(s * 0.40, 0.10, 0.46)
        tips = [wrist + V(s * 0.40, 0.05, 0.28), V(s * 1.33, 0.40, 0.80), V(s * 1.12, 0.40, 0.42),
                V(s * 0.78, 0.36, 0.24)]
        tube([root, root.lerp(wrist, 0.5) + V(0, 0, 0.06), wrist], [0.07, 0.05, 0.04], skin, n=7)
        for t in tips:
            tube([wrist, wrist.lerp(t, 0.5) + V(0, 0, 0.035), t], [0.034, 0.022, 0.006], skin, n=6)
        membrane(wrist, tips + [root], M("membraneC", (0.95, 0.38, 0.62), 0.4, 0, 0.45, 0.72))
        horn(wrist, (s * 0.1, -0.2, 1), 0.17, 0.04, BONE, bend=(-s * 0.04, -0.05, 0))
        P("Foot", s)
        ball((s * 0.30, -0.47, 0.055), (0.13, 0.15, 0.075), gel, 2)                  # little claws
        for k in (-1, 0, 1):
            horn((s * 0.30 + k * 0.065, -0.58, 0.05), (k * 0.2, -1, -0.15), 0.09, 0.026, BONE)
    P("Body")
    for k, z in enumerate((0.225, 0.165, 0.105, 0.05)):                               # belly plates
        w = 0.17 - abs(k - 1) * 0.018
        pts = [slime_front(x, z, 0.018) for x in (-w, -w * 0.5, 0, w * 0.5, w)]
        tube(pts, [(0.01, 0.01), (0.026, 0.02), (0.03, 0.022), (0.026, 0.02), (0.01, 0.01)], belly, n=6)
    for k, (y, z) in enumerate(((-0.02, 0.92), (0.16, 0.82), (0.30, 0.68), (0.42, 0.52), (0.52, 0.36))):
        horn((0, y, z - 0.03), (0, 0.55, 0.85 - k * 0.06), 0.24 - k * 0.025, 0.07 - k * 0.006, GOLD, bend=(0, 0.07, 0))
    P("Tail")
    tail = [V(0.05, 0.45, 0.14), V(0.45, 0.72, 0.10), V(0.86, 0.55, 0.16), V(0.98, 0.18, 0.36), V(0.90, -0.02, 0.60)]
    tube(tail, [0.17, 0.12, 0.085, 0.055, 0.03], gel, n=9)
    end = tail[-1]
    blade(end, (-0.25, -0.45, 0.85), (1, 0, 0.3), 0.30, 0.13, GOLD, th=0.035, belly=0.28)
    for p in tail[1:4]:
        horn(p + V(0, 0, 0.06), (0.1, 0.1, 1), 0.11, 0.03, GOLD)


# ------------------------------------------------------------------ Hornhare : wind-horn hare
def hornhare():
    fur = M("hareFur", (0.93, 0.90, 0.84), 0.9)
    fur_d = M("hareFurDark", (0.62, 0.70, 0.80), 0.9)
    teal = M("hareTeal", (0.18, 0.55, 0.62), 0.6)
    tube([(0, 0.50, 0.40), (0, 0.32, 0.50), (0, 0.04, 0.46), (0, -0.20, 0.52), (0, -0.30, 0.66)],
         [(0.15, 0.15), (0.30, 0.30), (0.23, 0.22), (0.25, 0.26), (0.15, 0.17)], fur, n=11, jit=0.012)
    for s in (-1, 1):
        P("LegB", s)
        ball((s * 0.24, 0.30, 0.38), (0.14, 0.24, 0.25), fur, 2, jit=0.018)          # haunch
        tube([(s * 0.28, 0.40, 0.30), (s * 0.30, 0.16, 0.12), (s * 0.29, 0.30, 0.07), (s * 0.28, -0.06, 0.055)],
             [0.11, 0.075, 0.065, 0.06], fur, n=7)
        ball((s * 0.28, -0.08, 0.055), (0.085, 0.15, 0.055), fur_d, 2)
        P("LegF", s)
        tube([(s * 0.17, -0.20, 0.44), (s * 0.18, -0.30, 0.24), (s * 0.18, -0.33, 0.08)], [0.095, 0.062, 0.055], fur, n=7)
        ball((s * 0.18, -0.37, 0.055), (0.075, 0.11, 0.055), fur_d, 2)
        for k in (-1, 0, 1):
            horn((s * 0.18 + k * 0.04, -0.46, 0.045), (k * 0.2, -1, -0.2), 0.06, 0.017, STEEL_D)
        P("Body")
        for k, (z, ln) in enumerate(((0.52, 0.28), (0.43, 0.22), (0.35, 0.17))):       # blue wind tufts on haunch
            blade((s * 0.36, 0.30, z), (s * 0.35, 0.9, 0.35), (0, 0, 1), ln, 0.055, teal if k != 1 else fur_d, th=0.02)
    P("Head")
    ball((0, -0.37, 0.80), (0.24, 0.22, 0.21), fur, 2, jit=0.012)                     # head
    ball((0, -0.54, 0.73), (0.13, 0.12, 0.095), fur, 2)
    ball((0, -0.665, 0.755), (0.036, 0.025, 0.027), THORN_D, 2)
    for s in (-1, 1):
        P("Head")
        eye((s * 0.125, -0.565, 0.835), 0.062, AETHER, (s * 0.45, -1, 0.05), glow=True, slant=0.38)
        tube([(s * 0.20, -0.52, 0.90), (s * 0.07, -0.60, 0.865)], [0.014, 0.022], teal, n=5)
        for k, (z, ln) in enumerate(((0.76, 0.30), (0.70, 0.22))):
            blade((s * 0.17, -0.43, z), (s * 0.85, 0.45, -0.1 - k * 0.25), (0, 0, 1), ln, 0.06, fur, th=0.025)
        P("Ear", s)
        base = V(s * 0.12, -0.32, 0.95)                                               # long blade ears
        blade(base, (s * 0.30, 0.45, 0.84), (1, 0, -0.3), 0.72, 0.115, fur, th=0.038, curl=(s * 0.03, 0.22, -0.08), belly=0.5)
        blade(base + V(0, -0.028, 0.03), (s * 0.30, 0.45, 0.84), (1, 0, -0.3), 0.50, 0.055, teal, th=0.02,
              curl=(s * 0.02, 0.14, -0.05), belly=0.5)
        for k in range(3):
            blade(base + V(s * 0.05, 0.04 + k * 0.05, 0.05 + k * 0.02), (s * (0.55 + k * 0.12), 0.75, 0.45 - k * 0.2),
                  (1, 0, -0.2), 0.40 - k * 0.07, 0.045, fur_d, th=0.016, curl=(0, 0.1, -0.05))
        P("Head")
        for k in (0, 1):
            tube([(s * 0.07, -0.65, 0.73 - k * 0.025), (s * 0.30, -0.66, 0.755 - k * 0.07)], [0.005, 0.002], WHITE, n=4)
    # spiral aether horn
    P("Head")
    base, tip = V(0, -0.50, 0.94), V(0, -0.78, 1.38)
    crystal(base, tip - base, (tip - base).length, 0.075, AETHER_SOFT, 6)
    for strand in range(2):
        pts, rad = [], []
        for i in range(25):
            t = i / 24
            ang = t * TAU * 2.4 + strand * math.pi
            a, b = _basis(tip - base)
            pts.append(base.lerp(tip, t * 0.94) + (a * math.cos(ang) + b * math.sin(ang)) * 0.072 * (1 - t * 0.8))
            rad.append(0.019 * (1 - t * 0.7))
        tube(pts, rad, AETHER, n=5)
    torus(base + V(0, -0.015, 0.025), 0.08, 0.022, GOLD, normal=(tip - base), n=18)
    P("Body")
    for i in range(11):                                                               # chest fluff
        x = -0.17 + (i % 6) * 0.068
        z = 0.62 - (i // 6) * 0.10
        blade((x, -0.44 + abs(x) * 0.35, z), (x * 0.5, -0.45, -0.85), (1, 0, 0), 0.20 - abs(x) * 0.3, 0.05, fur, th=0.028)
    P("Tail")
    for i in range(9):                                                                # cloud tail
        t = i * 0.8
        ball((math.cos(t) * 0.07, 0.62 + math.sin(t * 1.7) * 0.04, 0.50 + math.sin(t) * 0.08), 0.085, fur, 1, jit=0.012)
    P("Swirl")
    for i in range(5):                                                                # wind swirls at the feet
        torus((0, 0.02 + i * 0.015, 0.07 + i * 0.055), 0.60 - i * 0.045, 0.014, AETHER_SOFT, normal=(0.05, 0.03, 1),
              arc=0.30, start=i * 1.9)


# ------------------------------------------------------------------ Sproutling : seed spirit
def sproutling():
    seed = M("seed", (0.80, 0.62, 0.36), 0.75)
    petal = M("petal", (1.0, 0.55, 0.72), 0.45, 0, 0.5)
    wing = M("leafWing", (0.62, 1.0, 0.55), 0.3, 0, 0.75, 0.62)
    lathe([(0.10, 0.22), (0.24, 0.30), (0.31, 0.46), (0.30, 0.64), (0.24, 0.80), (0.13, 0.90), (0.04, 0.94)], seed,
          n=14, jit=0.008)
    mask = M("mask", (0.62, 0.44, 0.26), 0.65)
    ball((0, -0.25, 0.64), (0.225, 0.085, 0.215), mask, 2, jit=0.008)                 # wooden mask
    for s in (-1, 1):
        ball((s * 0.088, -0.318, 0.655), (0.068, 0.02, 0.048), INK, 2)
        eye((s * 0.088, -0.342, 0.655), 0.056, AETHER, (0, -1, 0), glow=True, slant=0.40)
        horn((s * 0.14, -0.27, 0.80), (s * 0.55, -0.1, 0.8), 0.24, 0.045, BARK_L, bend=(s * 0.07, 0, 0))
        blade((s * 0.18, -0.32, 0.575), (s * 0.15, 0, -1), (1, 0, 0), 0.13, 0.026, LEAF_D, th=0.01)
    blade((0, -0.345, 0.83), (0, 0.02, -1), (1, 0, 0), 0.17, 0.028, GOLD, th=0.012)
    for k in range(3):
        tube([(-0.05 + k * 0.05, -0.34, 0.56), (-0.05 + k * 0.05, -0.34, 0.50)], [0.007, 0.006], INK, n=4)
    P("Hair")
    for i in range(12):                                                               # leaf hair crown
        t = TAU * i / 12
        d = V(math.cos(t), math.sin(t) * 0.9 + 0.2, 0.55 if i % 2 else 0.28)
        blade((math.cos(t) * 0.12, math.sin(t) * 0.12 + 0.02, 0.90), d, d.cross(V(0, 0, 1)), 0.40 if i % 2 else 0.31,
              0.095, LEAF if i % 3 else LEAF_L, th=0.022, curl=(0, 0, -0.17))
    for i in range(6):                                                                # flower bud
        t = TAU * i / 6
        blade((math.cos(t) * 0.03, math.sin(t) * 0.03, 1.06), (math.cos(t) * 0.5, math.sin(t) * 0.5, 0.95),
              (-math.sin(t), math.cos(t), 0), 0.25, 0.075, petal, th=0.02, curl=(-math.cos(t) * 0.1, -math.sin(t) * 0.1, 0))
    tube([(0, 0, 0.92), (0.01, 0, 1.02), (0, 0, 1.08)], [0.05, 0.035, 0.05], LEAF_D, n=7)
    ball((0, 0, 1.17), 0.07, M("bud", (1.0, 0.93, 0.45), 0.2, 0, 3.0), 2)
    P("Body")
    for i in range(16):                                                               # leaf skirt
        t = TAU * i / 16
        blade((math.cos(t) * 0.25, math.sin(t) * 0.25, 0.43), (math.cos(t) * 0.55, math.sin(t) * 0.55, -0.82),
              (-math.sin(t), math.cos(t), 0), 0.27 if i % 2 else 0.21, 0.07, LEAF_D if i % 2 else LEAF, th=0.016)
    torus((0, 0, 0.445), 0.285, 0.026, BARK, normal=(0, 0, 1), n=26)
    crystal((0, -0.29, 0.43), (0, -1, 0), 0.09, 0.05, AETHER, 6)
    for s in (-1, 1):                                                                 # root legs + toes
        P("Leg", s)
        tube([(s * 0.12, 0, 0.30), (s * 0.19, -0.04, 0.16), (s * 0.17, -0.02, 0.05)], [0.072, 0.045, 0.058], BARK, n=7)
        for dx, dy in ((-0.08, -0.14), (0.02, -0.18), (0.11, -0.10), (0.05, 0.12)):
            tube([(s * 0.17, -0.02, 0.07), (s * 0.17 + s * dx, -0.02 + dy, 0.02)], [0.038, 0.008], BARK_D, n=5)
        P("Wing", s)
        for k, (ang, ln, w) in enumerate(((38, 0.72, 0.17), (-4, 0.56, 0.13))):        # leaf wings
            a = math.radians(ang)
            d = V(s * math.cos(a), 0.30, math.sin(a))
            base = V(s * 0.16, 0.25, 0.66 - k * 0.07)
            blade(base, d, (0, 0, 1), ln, w, wing, th=0.014, curl=(0, 0.08, 0.05))
            tube([base, base + d.normalized() * ln * 0.55 + V(0, 0.0, 0.012), base + d.normalized() * ln * 0.95 + V(0, 0.07, 0.045)],
                 [0.016, 0.01, 0.003], LEAF_L, n=5)
    P("ArmL")
    tube([(-0.26, -0.03, 0.64), (-0.40, -0.10, 0.54), (-0.43, -0.22, 0.52)], [0.05, 0.034, 0.03], BARK, n=6)
    P("ArmR")
    tube([(0.26, -0.03, 0.64), (0.43, -0.08, 0.55), (0.50, -0.22, 0.58)], [0.05, 0.034, 0.03], BARK, n=6)
    for s, h in ((-1, V(-0.43, -0.23, 0.52)), (1, V(0.50, -0.23, 0.58))):
        P("Arm", s)
        for dx in (-0.05, 0.0, 0.05):
            tube([h, h + V(dx, -0.07, -0.03)], [0.018, 0.005], BARK_D, n=4)
        blade(h + V(s * 0.0, 0.1, 0.06), (s * 0.6, 0.2, 0.7), (0, 1, 0), 0.14, 0.05, LEAF_L, th=0.012)
    # thorn-wood spear with a glowing leaf head
    P("ArmR")
    a, b = V(0.55, -0.20, 0.05), V(0.47, -0.29, 1.30)
    tube([a, a.lerp(b, 0.3) + V(0.025, 0, 0), a.lerp(b, 0.65) + V(-0.02, 0, 0), b], [0.022, 0.028, 0.026, 0.03], BARK_D, n=7)
    blade(b, (-0.05, -0.05, 1), (1, 0, 0), 0.42, 0.095, M("spearLeaf", (0.55, 1.0, 0.6), 0.2, 0, 1.8), th=0.032, belly=0.3)
    blade(b + V(0, -0.035, 0), (-0.05, -0.05, 1), (1, 0, 0), 0.30, 0.014, WHITE, th=0.006)
    for s in (-1, 1):
        blade(b + V(0, 0, 0.0), (s * 0.85, -0.05, 0.55), (0, 1, 0), 0.20, 0.045, GOLD, th=0.014, curl=(0, 0, 0.08))
    torus(b + V(0, 0, -0.02), 0.042, 0.016, GOLD, normal=(b - a), n=14)
    P("Motes")
    for p in ((-0.55, -0.1, 0.95), (-0.34, -0.3, 1.18), (0.2, -0.35, 1.28), (0.62, 0.1, 0.9)):
        ball(p, 0.017, AETHER, 1)


# ------------------------------------------------------------------ Thornback Bear : bark armour
def bear():
    fur = M("bearFur", (0.34, 0.22, 0.17), 0.95)
    fur_l = M("bearFurLight", (0.62, 0.45, 0.30), 0.95)
    plate = M("bearBark", (0.46, 0.31, 0.18), 0.8)
    claw = M("bearClaw", (0.62, 1.0, 0.45), 0.3, 0, 1.9)
    tube([(0, 0.88, 0.92), (0, 0.62, 1.02), (0, 0.22, 1.02), (0, -0.22, 1.28), (0, -0.52, 1.22), (0, -0.72, 1.10)],
         [(0.22, 0.24), (0.52, 0.50), (0.46, 0.45), (0.66, 0.62), (0.52, 0.48), (0.30, 0.30)], fur, n=13, jit=0.03)
    for s in (-1, 1):
        for fr, hy, knee, foot in ((True, -0.36, -0.52, -0.66), (False, 0.58, 0.40, 0.56)):
            P("LegF" if fr else "LegB", s)
            x = s * (0.50 if fr else 0.42)
            tube([(x * 0.85, hy, 1.12 if fr else 0.96), (x * 1.18, knee, 0.58), (x * 1.20, (knee + foot) / 2, 0.28),
                  (x * 1.20, foot, 0.12)], [0.31 if fr else 0.29, 0.20, 0.165, 0.16], fur, n=10, jit=0.016)
            ball((x * 1.20, foot - 0.09, 0.11), (0.20, 0.26, 0.11), fur, 2, jit=0.012)
            for k in (-1.5, -0.5, 0.5, 1.5):
                horn((x * 1.20 + k * 0.085, foot - 0.30, 0.10), (k * 0.1, -1, -0.12), 0.19, 0.040, claw, bend=(0, 0, -0.07))
            torus((x * 1.20, (knee + foot) / 2, 0.30), 0.19, 0.04, plate, normal=(0, 0.1, 1), n=18)
        # layered bark pauldrons
        P("Body")
        for k, (z, y, ln, w) in enumerate(((1.80, -0.34, 0.62, 0.27), (1.62, -0.36, 0.58, 0.23), (1.43, -0.36, 0.48, 0.19))):
            blade((s * (0.36 + k * 0.17), y - 0.14, z), (s * 0.42, 0.86, -0.10 - k * 0.1), (s, 0, -0.9), ln, w,
                  plate if k != 1 else BARK_D, th=0.095, belly=0.45)
        crystal((s * 0.56, -0.28, 1.78), (s * 0.75, 0.15, 0.75), 0.50, 0.105, AETHER, 6)
        crystal((s * 0.68, -0.14, 1.66), (s * 0.9, 0.35, 0.45), 0.30, 0.065, AETHER, 5)
        for _ in range(7):                                                            # moss tufts
            p = V(s * R.uniform(0.32, 0.62), R.uniform(-0.45, 0.15), R.uniform(1.62, 1.84))
            blade(p, (s * R.uniform(0, 0.6), R.uniform(-0.2, 0.6), R.uniform(-0.4, 0.3)), (1, 0, 0), R.uniform(0.14, 0.26),
                  0.07, MOSS, th=0.035)
    for i, (y, z, ln) in enumerate(((-0.40, 1.86, 0.62), (-0.14, 1.90, 0.78), (0.14, 1.64, 0.62), (0.40, 1.46, 0.50),
                                    (0.63, 1.46, 0.40), (0.82, 1.28, 0.28))):          # spine crystals
        crystal((0, y, z - 0.18), (0, 0.45, 0.9), ln, 0.12 - i * 0.008, AETHER, 6)
        for s in (-1, 1):
            horn((s * 0.14, y + 0.05, z - 0.16), (s * 0.6, 0.45, 0.7), ln * 0.6, 0.065, BARK_D, bend=(0, 0.1, 0))
    # head
    P("Head")
    ball((0, -0.94, 1.18), (0.36, 0.32, 0.31), fur, 2, jit=0.022)
    tube([(0, -1.08, 1.12), (0, -1.30, 1.06), (0, -1.42, 1.04)], [(0.21, 0.17), (0.16, 0.12), (0.11, 0.085)], fur_l, n=9)
    ball((0, -1.455, 1.09), (0.085, 0.06, 0.055), INK, 2)
    P("Jaw")
    tube([(0, -1.02, 0.97), (0, -1.28, 0.90), (0, -1.36, 0.89)], [(0.17, 0.07), (0.12, 0.05), (0.07, 0.035)], fur_l, n=8)
    P("Head")
    ball((0, -1.22, 0.965), (0.12, 0.16, 0.035), THORN_D, 2)
    for s in (-1, 1):
        horn((s * 0.085, -1.34, 1.01), (s * 0.1, -0.1, -1), 0.12, 0.030, IVORY)
        P("Jaw")
        horn((s * 0.075, -1.30, 0.915), (s * 0.05, -0.1, 1), 0.075, 0.022, IVORY)
        P("Head")
        eye((s * 0.155, -1.228, 1.245), 0.075, claw, (s * 0.35, -1, 0), glow=True, slant=0.45)
        blade((s * 0.04, -1.20, 1.32), (s * 1, 0.3, 0.38), (0, 0, 1), 0.34, 0.085, BARK_D, th=0.055)
        ball((s * 0.27, -0.86, 1.45), (0.11, 0.065, 0.12), fur, 2)
        ball((s * 0.27, -0.915, 1.445), (0.055, 0.025, 0.065), fur_l, 2)
        horn((s * 0.22, -1.02, 1.40), (s * 0.7, -0.05, 0.72), 0.52, 0.085, BARK_L, bend=(s * 0.05, 0.1, 0.12), segs=6)
        horn((s * 0.38, -1.02, 1.56), (s * 0.15, -0.3, 1), 0.2, 0.035, BARK_L)
        for k, (z, ln) in enumerate(((1.16, 0.34), (1.05, 0.27), (0.96, 0.20))):
            blade((s * 0.27, -0.94, z), (s * 0.8, 0.5, -0.25 - k * 0.2), (0, 0, 1), ln, 0.085, fur, th=0.04)
    blade((0, -1.28, 1.30), (0, 0.65, 0.76), (1, 0, 0), 0.46, 0.17, plate, th=0.065, belly=0.55)     # brow plate
    crystal((0, -1.25, 1.39), (0, -0.55, 0.85), 0.17, 0.062, AETHER, 6)
    P("Body")
    for i in range(15):                                                               # chest ruff
        x = -0.34 + (i % 5) * 0.17
        row = i // 5
        blade((x, -0.82 + abs(x) * 0.5 + row * 0.07, 1.02 - row * 0.13), (x * 0.35, -0.35, -0.94), (1, 0, 0),
              0.28 - abs(x) * 0.2, 0.09, fur_l, th=0.04)
    for k in range(4):
        blade((0, 0.86, 1.02 - k * 0.06), (0, 1, 0.35 - k * 0.25), (1, 0, 0), 0.28, 0.09, fur, th=0.045)


# ------------------------------------------------------------------ Capshroom : spore mage
def capshroom():
    robe = M("robe", (0.29, 0.16, 0.42), 0.85)
    robe_d = M("robeDark", (0.17, 0.08, 0.27), 0.9)
    cap = M("capTop", (0.78, 0.17, 0.36), 0.5)
    gill = M("gill", (0.97, 0.86, 0.72), 0.7)
    stem = M("stem", (0.90, 0.83, 0.68), 0.75)
    spot = M("capSpot", (1.0, 0.90, 0.62), 0.3, 0, 1.5)
    lathe([(0.46, 0.06), (0.36, 0.28), (0.27, 0.55), (0.25, 0.74), (0.20, 0.86)], robe, n=18, jit=0.01, wave=0.12, waven=9)
    lathe([(0.37, 0.10), (0.30, 0.30), (0.23, 0.48)], robe_d, n=14, name="under")
    for i in range(9):                                                                # tattered hem
        t = TAU * (i + 0.25) / 9
        blade((math.cos(t) * 0.40, math.sin(t) * 0.40, 0.19), (math.cos(t) * 0.35, math.sin(t) * 0.35, -0.9),
              (-math.sin(t), math.cos(t), 0), 0.20, 0.085, robe_d, th=0.014)
    for s in (-1, 1):                                                                 # front sash
        tube([(s * 0.17, -0.19, 0.80), (s * 0.03, -0.28, 0.56), (s * 0.06, -0.40, 0.14)], [0.022, 0.028, 0.026], GOLD, n=5)
    torus((0, 0, 0.55), 0.28, 0.028, BARK, normal=(0, 0, 1), n=24)
    crystal((0, -0.29, 0.55), (0, -1, 0), 0.08, 0.055, SPORE, 6)
    P("Head")
    ball((0, -0.02, 0.98), (0.23, 0.21, 0.19), stem, 2)                               # head under the hood
    ball((0, -0.155, 0.985), (0.18, 0.09, 0.125), INK, 2)
    for s in (-1, 1):
        eye((s * 0.075, -0.252, 1.0), 0.055, M("shroomEye", (1.0, 0.88, 0.30), 0.2, 0, 3.0), (0, -1, 0), glow=True,
            slant=0.40)
        horn((s * 0.05, -0.20, 0.88), (s * 0.8, -0.3, -0.55), 0.22, 0.045, gill, bend=(0, 0, -0.09))
    # wide tilted cap hood
    P("Cap")
    hood = [(0.20, 1.05), (0.74, 1.09), (0.78, 1.15), (0.70, 1.28), (0.52, 1.42), (0.30, 1.53), (0.10, 1.59), (0.02, 1.62)]
    lathe(hood[:2], gill, n=24, cap=False, name="gills")
    lathe(hood[1:], cap, n=24, jit=0.012, name="capTop", cap=True)
    torus((0, 0, 1.095), 0.745, 0.028, GOLD, normal=(0, 0, 1), n=44)
    for i in range(28):
        t = TAU * i / 28
        tube([(math.cos(t) * 0.22, math.sin(t) * 0.22, 1.045), (math.cos(t) * 0.70, math.sin(t) * 0.70, 1.08)],
             [0.008, 0.016], BONE, n=4)
    for t, h, r in ((4.4, 0.5, 0.105), (5.4, 0.28, 0.075), (3.6, 0.2, 0.08), (0.3, 0.45, 0.09), (1.5, 0.3, 0.08),
                    (2.6, 0.55, 0.06), (4.9, 0.8, 0.055)):
        rad = 0.78 - h * 0.62
        ball((math.cos(t) * rad, math.sin(t) * rad, 1.15 + h * 0.46), (r, r, r * 0.55), spot, 2)
    for i in range(10):                                                               # hanging spore charms
        t = TAU * i / 10 + 0.2
        top = V(math.cos(t) * 0.73, math.sin(t) * 0.73, 1.08)
        ln = 0.10 + (i % 3) * 0.06
        tube([top, top - V(0, 0, ln)], [0.006, 0.005], BARK_D, n=4)
        crystal(top - V(0, 0, ln), (0, 0, -1), 0.09, 0.025, SPORE)
    for k, (x, y, z, r) in enumerate(((0.20, 0.10, 1.55, 0.12), (0.02, 0.26, 1.58, 0.085), (0.34, 0.20, 1.44, 0.07))):
        tube([(x, y, z - 0.05), (x * 1.15, y * 1.15, z + 0.13)], [0.035, 0.026], stem, n=6)
        lathe([(r, 0), (r * 0.8, r * 0.5), (r * 0.1, r * 0.85)], cap, c=(x * 1.15, y * 1.15, z + 0.12), n=12)
    for s in (-1, 1):                                                                 # sleeves + hands
        P("Arm", s)
        h = V(s * 0.52, -0.20, 0.64)
        tube([(s * 0.20, -0.02, 0.78), (s * 0.38, -0.08, 0.66), h], [0.085, 0.085, 0.13], robe, n=9)
        torus(h, 0.13, 0.018, GOLD, normal=h - V(s * 0.38, -0.08, 0.66), n=18)
        ball(h + V(s * 0.04, -0.05, 0), 0.062, stem, 2)
        P("Foot", s)
        ball((s * 0.17, -0.12, 0.06), (0.11, 0.15, 0.065), stem, 2)
        P("Body")
        for k in range(3):                                                            # shoulder mushrooms
            x, z = s * (0.25 + k * 0.06), 0.84 - k * 0.075
            lathe([(0.07 - k * 0.012, 0), (0.05 - k * 0.01, 0.035), (0.008, 0.055)], cap, c=(x, -0.06 + k * 0.05, z), n=10)
    # spore staff
    P("ArmR")
    a, b = V(0.60, -0.26, 0.05), V(0.55, -0.27, 1.36)
    tube([a, a.lerp(b, 0.35) + V(0.04, 0, 0), a.lerp(b, 0.7) + V(-0.03, 0, 0), b], [0.025, 0.032, 0.028, 0.042], BARK_D, n=7)
    for s in (-1, 1):
        tube([b, b + V(s * 0.14, 0, 0.10), b + V(s * 0.13, 0, 0.27), b + V(s * 0.04, 0, 0.35)],
             [0.032, 0.025, 0.018, 0.006], BARK, n=6)
    ball(b + V(0, 0, 0.19), 0.095, SPORE, 2)
    ball(b + V(0, 0, 0.19), 0.135, M("orbHalo", (0.82, 0.55, 1.0), 0.1, 0, 0.7, 0.3), 2)
    torus(b + V(0, 0, 0.19), 0.185, 0.008, GOLD, normal=(0.3, -0.6, 0.7), n=34)
    P("Orbs")
    for p, r in (((-0.78, -0.2, 0.86), 0.07), ((-0.58, 0.2, 1.62), 0.05), ((0.88, 0.1, 0.95), 0.045)):
        ball(p, r, SPORE, 2)
        torus(p, r * 1.9, 0.006, SPORE, normal=(0.2, -0.5, 0.8), arc=0.65, start=r * 40)


# ------------------------------------------------------------------ Rotboar : venom boar
def rotboar():
    hide = M("boarHide", (0.30, 0.24, 0.30), 0.95)
    belly = M("boarBelly", (0.50, 0.36, 0.38), 0.95)
    mane = M("boarMane", (0.13, 0.07, 0.17), 0.9)
    eye_c = M("boarEye", (0.70, 1.0, 0.18), 0.2, 0, 3.0)
    tube([(0, 0.80, 0.68), (0, 0.55, 0.72), (0, 0.12, 0.80), (0, -0.24, 0.98), (0, -0.50, 0.86), (0, -0.66, 0.72)],
         [(0.14, 0.16), (0.34, 0.33), (0.40, 0.40), (0.54, 0.55), (0.40, 0.40), (0.30, 0.28)], hide, n=12, jit=0.025)
    tube([(0, 0.55, 0.50), (0, 0.10, 0.47), (0, -0.38, 0.52)], [(0.22, 0.14), (0.32, 0.17), (0.28, 0.17)], belly, n=9)
    for s in (-1, 1):
        for y, hip, r in ((-0.40, 0.76, 0.20), (0.54, 0.66, 0.18)):
            P("LegF" if y < 0 else "LegB", s)
            x = s * 0.36
            tube([(x * 0.85, y, hip), (x * 1.08, y + (0.06 if y > 0 else -0.05), 0.36), (x * 1.08, y - 0.02, 0.12)],
                 [r, 0.11, 0.095], hide, n=8, jit=0.01)
            lathe([(0.135, 0.0), (0.115, 0.07), (0.095, 0.12)], INK, c=(x * 1.08, y - 0.04, 0.0), n=8)
            torus((x * 1.08, y - 0.02, 0.16), 0.11, 0.024, BONE, normal=(0, 0, 1), n=14)
        # double curved tusks
        P("Head")
        horn((s * 0.17, -1.06, 0.55), (s * 0.55, -0.72, 0.12), 0.58, 0.082, IVORY, bend=(-s * 0.02, 0.14, 0.34), segs=7, n=7)
        horn((s * 0.16, -0.98, 0.66), (s * 0.85, -0.35, 0.18), 0.36, 0.052, IVORY, bend=(0, 0.08, 0.20), segs=6)
        torus((s * 0.22, -1.125, 0.557), 0.082, 0.018, GOLD, normal=(s * 0.55, -0.72, 0.15), n=16)
        eye((s * 0.17, -0.995, 0.855), 0.068, eye_c, (s * 0.5, -1, 0.1), glow=True, slant=0.45)
        blade((s * 0.04, -1.02, 0.93), (s * 1, 0.4, 0.32), (0, 0, 1), 0.30, 0.07, mane, th=0.05)
        blade((s * 0.24, -0.72, 1.02), (s * 0.7, 0.35, 0.75), (1, 0, -0.5), 0.34, 0.095, hide, th=0.035)      # ears
        # bone shoulder armour with spikes
        P("Body")
        for k, (z, y, ln) in enumerate(((1.28, -0.46, 0.52), (1.10, -0.50, 0.46), (0.90, -0.48, 0.36))):
            blade((s * (0.36 + k * 0.09), y, z), (s * 0.28, 0.93, -0.20), (s * 0.7, 0, -0.75), ln, 0.14 - k * 0.012, BONE,
                  th=0.055, belly=0.4)
            horn((s * (0.44 + k * 0.09), y + 0.14, z), (s * 0.8, 0.2, 0.55), 0.24 - k * 0.03, 0.05, IVORY, bend=(0, 0.07, 0))
    P("Head")
    tube([(0, -0.62, 0.80), (0, -0.88, 0.74), (0, -1.10, 0.62), (0, -1.24, 0.56)],
         [(0.31, 0.29), (0.25, 0.23), (0.16, 0.15), (0.14, 0.13)], hide, n=10, jit=0.012)
    tube([(0, -1.235, 0.56), (0, -1.31, 0.545)], [(0.16, 0.14), (0.155, 0.135)], belly, n=10)
    for s in (-1, 1):
        ball((s * 0.06, -1.325, 0.55), (0.032, 0.018, 0.043), INK, 2)
    blade((0, -1.14, 0.76), (0, 0.80, 0.60), (1, 0, 0), 0.52, 0.17, BONE, th=0.07, belly=0.5)         # skull plate
    horn((0, -1.02, 0.90), (0, -0.65, 0.75), 0.24, 0.062, IVORY, bend=(0, 0.02, 0.10))
    P("Body")
    for i in range(18):                                                               # crest of dark bristles
        t = i / 17
        y = -0.80 + t * 1.45
        z = 1.06 + 0.46 * math.exp(-((y + 0.22) / 0.30) ** 2) - max(0, y - 0.15) * 0.35
        for dx in (-0.07, 0.07):
            blade((dx * 0.6, y, z - 0.10), (dx * 1.5, 0.55, 0.75), (0, 1, -0.5),
                  0.20 + 0.20 * math.exp(-((y + 0.25) / 0.35) ** 2), 0.055, mane, th=0.02, curl=(0, 0.09, -0.02))
    for x, y, z, r in ((0.24, -0.10, 1.30, 0.15), (-0.27, 0.06, 1.22, 0.12), (0.18, 0.28, 1.12, 0.10),
                       (-0.16, 0.46, 1.04, 0.085), (-0.36, -0.20, 1.31, 0.085), (0.34, 0.16, 1.14, 0.07)):   # fungus
        top = V(x * 1.18, y, z + r * 1.1)
        tube([(x * 0.85, y, z - 0.10), top], [r * 0.34, r * 0.24], BONE, n=6)
        lathe([(r, -r * 0.1), (r * 0.82, r * 0.38), (r * 0.40, r * 0.70), (r * 0.05, r * 0.8)], SPORE, c=top, n=11)
        lathe([(r * 0.92, -r * 0.14), (r * 0.2, -r * 0.05)], mane, c=top, n=11)
    P("Breath")
    for p, r in (((-0.22, -1.42, 0.62), 0.085), ((-0.36, -1.50, 0.76), 0.062), ((0.24, -1.44, 0.58), 0.075),
                 ((0.40, -1.46, 0.72), 0.05), ((0.30, -1.55, 0.86), 0.035)):          # poison breath
        ball(p, r, VENOM, 2, jit=0.018)
    P("Tail")
    tube([(0, 0.80, 0.78), (0, 0.98, 0.90), (0.04, 1.02, 1.06)], [0.05, 0.03, 0.02], hide, n=6)
    for k in range(4):
        blade((0.04, 1.02, 1.05), ((k - 1.5) * 0.35, 0.2, 1), (1, 0, 0), 0.20, 0.035, mane, th=0.016)
    P("Body")
    for _ in range(10):
        s = R.choice((-1, 1))
        ball((s * R.uniform(0.37, 0.47), R.uniform(-0.1, 0.55), R.uniform(0.68, 0.98)), (0.045, 0.045, 0.045), VENOM, 1)


# ------------------------------------------------------------------ Mossguard : floating rune sentinel
def mossguard():
    stone = M("stone", (0.55, 0.58, 0.60), 0.95)
    stone_d = M("stoneDark", (0.34, 0.37, 0.43), 0.95)
    trim = M("stoneTrim", (0.72, 0.62, 0.40), 0.5, 0.6)
    ball((0, 0.02, 1.62), (0.62, 0.40, 0.50), stone, 2, jit=0.055)                     # chest
    ball((0, 0.02, 1.12), (0.34, 0.28, 0.24), stone_d, 1, jit=0.04)                    # waist
    P("Base")
    for c, r in (((0, 0.04, 0.72), 0.22), ((0.07, 0.02, 0.42), 0.14), ((-0.05, 0.0, 0.20), 0.085)):
        ball(c, (r, r, r * 0.72), stone_d if r < 0.2 else stone, 1, jit=r * 0.18)
        torus((c[0], c[1], c[2] + r * 0.9), r * 0.7, 0.012, AETHER, normal=(0, 0, 1), n=22)
    P("Body")
    torus((0, -0.38, 1.66), 0.205, 0.062, stone_d, normal=(0, 1, 0), n=20, m=6)        # core socket
    torus((0, -0.43, 1.66), 0.165, 0.022, trim, normal=(0, 1, 0), n=28)
    crystal((0, -0.40, 1.52), (0, -0.1, 1), 0.29, 0.10, AETHER, 6)
    for i in range(6):
        t = TAU * i / 6 + 0.5
        tube([(math.cos(t) * 0.22, -0.425, 1.66 + math.sin(t) * 0.22), (math.cos(t) * 0.36, -0.40, 1.66 + math.sin(t) * 0.30),
              (math.cos(t + 0.28) * 0.47, -0.33, 1.66 + math.sin(t + 0.28) * 0.37)], [0.020, 0.015, 0.006], AETHER, n=4)
    P("Head")
    ball((0, -0.08, 2.34), (0.25, 0.23, 0.22), stone, 1, jit=0.016)                    # floating head
    tube([(-0.19, -0.285, 2.37), (0, -0.325, 2.345), (0.19, -0.285, 2.37)], [0.016, 0.028, 0.016], INK, n=5)
    for s in (-1, 1):
        P("Head")
        eye((s * 0.085, -0.335, 2.352), 0.075, AETHER, (0, -1, 0), glow=True, slant=0.20)
        blade((s * 0.02, -0.30, 2.43), (s * 1, 0.2, 0.22), (0, 0, 1), 0.30, 0.06, stone_d, th=0.045)
        horn((s * 0.20, -0.06, 2.45), (s * 0.7, 0.05, 0.72), 0.46, 0.085, trim, bend=(-s * 0.02, 0, 0.2), segs=6)
        # floating shoulders
        P("Shoulder", s)
        ball((s * 0.87, 0.02, 2.02), (0.31, 0.31, 0.27), stone, 2, jit=0.045)
        torus((s * 0.87, 0.02, 1.95), 0.30, 0.028, trim, normal=(s * 0.25, 0, 1), n=26)
        for k, (dx, ln) in enumerate(((0.02, 0.42), (0.18, 0.30), (-0.14, 0.26))):
            crystal((s * (0.87 + dx), 0.05 + k * 0.03, 2.20), (s * (0.2 + dx), 0.1, 1), ln, 0.075 - k * 0.012, AETHER, 6)
        for _ in range(14):
            p = V(s * R.uniform(0.66, 1.08), R.uniform(-0.24, 0.20), R.uniform(2.15, 2.27))
            ball(p, (R.uniform(0.06, 0.11), R.uniform(0.06, 0.11), 0.042), MOSS if R.random() < 0.6 else LEAF_D, 1, jit=0.014)
        for k in range(3):
            top = V(s * (0.92 + k * 0.07), -0.24 + k * 0.05, 2.16)
            tube([top, top + V(s * 0.03, -0.02, -0.26 - k * 0.08), top + V(0, -0.01, -0.46 - k * 0.12)], [0.014, 0.011, 0.005],
                 LEAF_D, n=4)
            blade(top + V(0, -0.02, -0.46 - k * 0.12), (0, 0, -1), (1, 0, 0), 0.11, 0.04, LEAF, th=0.01)
        # detached forearm + huge fist
        P("Fist", s)
        ball((s * 1.07, -0.12, 1.36), (0.17, 0.17, 0.23), stone_d, 1, jit=0.025)
        fc = V(s * 1.17, -0.26, 0.80)
        ball(fc, (0.33, 0.30, 0.29), stone, 2, jit=0.045)
        torus(fc + V(0, 0, 0.23), 0.22, 0.045, trim, normal=(0, 0, 1), n=24)
        for k in range(4):
            x = fc.x - 0.19 + k * 0.127
            ball((x, fc.y - 0.27, fc.z - 0.05), (0.062, 0.09, 0.085), stone_d, 1, jit=0.008)
            ball((x, fc.y - 0.30, fc.z - 0.17), (0.055, 0.075, 0.055), stone, 1)
        crystal(fc + V(0, -0.29, 0.08), (0, -1, 0.15), 0.12, 0.065, AETHER, 4)
        torus((s * 1.12, -0.19, 1.10), 0.12, 0.012, AETHER, normal=(s * 0.1, -0.2, 1), n=22)
        P("Body")
        blade((s * 0.30, -0.36, 1.98), (s * 0.9, 0.12, -0.18), (0, 0, 1), 0.34, 0.095, stone_d, th=0.05)
    # rune ring behind
    P("Ring")
    cz = 1.95
    for i in range(4):
        torus((0, 0.52, cz), 1.06, 0.060, stone_d, normal=(0, 1, 0), arc=0.205, start=i * TAU / 4 + 0.18)
    torus((0, 0.52, cz), 0.90, 0.013, AETHER, normal=(0, 1, 0), n=60)
    for i in range(16):
        t = TAU * i / 16 + 0.1
        c = V(math.cos(t) * 0.98, 0.47, cz + math.sin(t) * 0.98)
        rad = V(math.cos(t), 0, math.sin(t))
        tan = V(-math.sin(t), 0, math.cos(t))
        tube([c - rad * 0.045 - tan * 0.02, c + rad * 0.045], [0.01, 0.01], AETHER, n=4)
        if i % 2:
            tube([c + tan * 0.04, c - tan * 0.02 + rad * 0.015], [0.01, 0.008], AETHER, n=4)
    for i in range(4):
        t = TAU * i / 4 + math.pi / 4
        crystal((math.cos(t) * 1.06, 0.52, cz + math.sin(t) * 1.06), (math.cos(t), 0, math.sin(t)), 0.30, 0.075, AETHER, 6)
    P("Body")
    for _ in range(18):                                                               # moss on chest top
        ball((R.uniform(-0.42, 0.42), R.uniform(-0.24, 0.24), R.uniform(2.02, 2.10)),
             (R.uniform(0.06, 0.12), R.uniform(0.06, 0.12), 0.04), MOSS, 1, jit=0.012)
    P("Base")
    for p in ((-0.55, -0.35, 0.45), (0.5, -0.2, 0.3), (0.62, 0.2, 0.75), (-0.7, 0.1, 1.05)):
        ball(p, (0.07, 0.06, 0.05), stone_d, 1, jit=0.015)

    P("Rock")
    ball((0, -0.35, 3.05), (0.46, 0.44, 0.42), stone_d, 2, jit=0.09)
    for k in range(3):
        crystal((0.12 * (k - 1), -0.70, 3.05 + 0.1 * (k % 2)), (0.3 * (k - 1), -1, 0.3), 0.24, 0.07, AETHER, 5)


# ------------------------------------------------------------------ Thornwolf : crimson thorn shadow
def thornwolf():
    fur = M("wolfFur", (0.17, 0.17, 0.27), 0.9)
    fur_l = M("wolfFurLight", (0.42, 0.41, 0.54), 0.9)
    shade = M("wolfShade", (0.10, 0.06, 0.17), 0.5, 0, 0.1, 0.55)
    tube([(0, 0.66, 0.88), (0, 0.46, 0.92), (0, 0.14, 0.86), (0, -0.20, 0.92), (0, -0.46, 0.96), (0, -0.62, 1.16),
          (0, -0.74, 1.30)],
         [(0.12, 0.13), (0.25, 0.26), (0.19, 0.20), (0.32, 0.37), (0.28, 0.32), (0.19, 0.21), (0.15, 0.16)], fur, n=11, jit=0.016)
    tube([(0, -0.20, 0.70), (0, -0.50, 0.80), (0, -0.70, 1.08)], [(0.18, 0.12), (0.19, 0.13), (0.10, 0.09)], fur_l, n=8)
    for s in (-1, 1):
        # front legs
        P("LegF", s)
        tube([(s * 0.23, -0.36, 0.92), (s * 0.30, -0.30, 0.58), (s * 0.30, -0.44, 0.30), (s * 0.30, -0.52, 0.09)],
             [0.15, 0.09, 0.068, 0.062], fur, n=8, jit=0.006)
        # hind legs
        P("LegB", s)
        tube([(s * 0.20, 0.46, 0.90), (s * 0.29, 0.28, 0.60), (s * 0.29, 0.60, 0.37), (s * 0.29, 0.50, 0.09)],
             [0.19, 0.115, 0.062, 0.058], fur, n=8, jit=0.006)
        for y in (-0.55, 0.47):
            P("LegF" if y < 0 else "LegB", s)
            ball((s * 0.30, y - 0.03, 0.065), (0.095, 0.13, 0.065), shade, 2)
            for k in (-1, 0, 1):
                horn((s * 0.30 + k * 0.055, y - 0.15, 0.05), (k * 0.15, -1, -0.15), 0.10, 0.024, THORN, bend=(0, 0, -0.03))
            for k in range(7):                                                        # smoke wisps
                t = k * 0.9
                blade((s * 0.30 + math.cos(t) * 0.07, y + math.sin(t) * 0.07 + 0.02, 0.10 + k * 0.018),
                      (math.cos(t) * 0.3, 0.7, 0.55), (1, 0, 0), 0.22 + (k % 3) * 0.05, 0.045, shade, th=0.012,
                      curl=(0, 0.04, 0.09))
        P("Body")
        blade((s * 0.30, -0.46, 1.16), (s * 0.15, 0.85, -0.45), (s * 0.6, 0, -0.8), 0.46, 0.115, BARK_D, th=0.045)
        horn((s * 0.33, -0.32, 1.12), (s * 0.8, 0.35, 0.55), 0.30, 0.055, THORN, bend=(0, 0.10, 0.02))
        tube([(s * 0.34, -0.44, 0.98), (s * 0.37, -0.28, 0.80), (s * 0.34, -0.36, 0.62)], [0.014, 0.018, 0.006], THORN, n=4)
    P("Head")
    ball((0, -0.88, 1.38), (0.19, 0.19, 0.17), fur, 2, jit=0.012)                      # head
    tube([(0, -0.98, 1.40), (0, -1.17, 1.35), (0, -1.33, 1.32)], [(0.125, 0.095), (0.085, 0.065), (0.055, 0.045)], fur, n=8)
    P("Jaw")
    tube([(0, -0.94, 1.26), (0, -1.10, 1.16), (0, -1.24, 1.12)], [(0.10, 0.052), (0.072, 0.038), (0.038, 0.025)], fur_l, n=8)
    P("Head")
    ball((0, -1.355, 1.345), (0.042, 0.035, 0.033), INK, 2)
    ball((0, -1.08, 1.235), (0.07, 0.13, 0.03), THORN_D, 2)
    for s in (-1, 1):
        horn((s * 0.050, -1.27, 1.30), (s * 0.05, -0.1, -1), 0.11, 0.022, IVORY)
        horn((s * 0.062, -1.13, 1.30), (s * 0.05, 0, -1), 0.065, 0.017, IVORY)
        P("Jaw")
        horn((s * 0.036, -1.21, 1.14), (0, -0.1, 1), 0.065, 0.016, IVORY)
        P("Head")
        eye((s * 0.108, -1.062, 1.435), 0.062, THORN, (s * 0.6, -1, 0.1), glow=True, slant=0.50)
        blade((s * 0.02, -1.08, 1.48), (s * 0.9, 0.55, 0.34), (0, 0, 1), 0.24, 0.045, fur, th=0.032)
        blade((s * 0.11, -0.82, 1.50), (s * 0.38, 0.38, 0.84), (1, 0, -0.4), 0.38, 0.085, fur, th=0.032, belly=0.22)
        blade((s * 0.115, -0.845, 1.52), (s * 0.38, 0.38, 0.84), (1, 0, -0.4), 0.23, 0.040, THORN_D, th=0.016, belly=0.22)
        horn((s * 0.09, -0.90, 1.52), (s * 0.25, 0.75, 0.6), 0.30, 0.036, THORN, bend=(0, 0.14, -0.03))
        for k, (z, ln) in enumerate(((1.38, 0.26), (1.29, 0.22), (1.21, 0.17))):
            blade((s * 0.15, -0.86, z), (s * 0.65, 0.75, -0.2 - k * 0.2), (0, 0, 1), ln, 0.052, fur_l, th=0.025)
    P("Body")
    for i in range(15):                                                               # fur + crystal thorn mane
        t = -2.3 + i * 4.6 / 14
        base = V(math.sin(t) * 0.19, -0.68, 1.16 + math.cos(t) * 0.20)
        d = V(math.sin(t) * 0.8, 0.72, math.cos(t) * 0.8)
        blade(base, d, d.cross(V(0, 1, 0)), 0.36, 0.07, fur, th=0.028, curl=(0, 0.10, -0.03))
        if i % 2 == 0:
            crystal(base + V(0, 0.07, 0), d + V(0, 0.15, 0.1), 0.40 - abs(t) * 0.07, 0.045, THORN, 4)
    for i, (y, z, ln) in enumerate(((-0.46, 1.26, 0.44), (-0.26, 1.24, 0.40), (-0.05, 1.12, 0.32), (0.16, 1.03, 0.25),
                                    (0.34, 1.12, 0.27), (0.52, 1.12, 0.22))):
        horn((0, y, z - 0.06), (0, 0.5, 0.87), ln, 0.062, THORN_D, bend=(0, ln * 0.30, -0.03))
        crystal((0, y + ln * 0.36, z + ln * 0.54), (0, 0.9, 0.5), ln * 0.40, 0.022, THORN, 4)
        for s in (-1, 1):
            horn((s * 0.10, y + 0.06, z - 0.09), (s * 0.55, 0.6, 0.6), ln * 0.55, 0.036, THORN_D, bend=(0, 0.07, 0))
    for s in (-1, 1):                                                                 # split twin tails
        P("Tail", s)
        pts = [V(s * 0.04, 0.68, 0.92), V(s * 0.20, 0.98, 1.02), V(s * 0.38, 1.12, 1.30), V(s * 0.38, 1.02, 1.62)]
        tube(pts, [0.085, 0.10, 0.065, 0.03], fur, n=8, jit=0.012)
        for p in pts[1:3]:
            for k in range(4):
                blade(p, (s * (0.1 + k * 0.1), 0.6, 0.75 - k * 0.35), (1, 0, 0), 0.26, 0.055, fur, th=0.022)
        crystal(pts[-1] - V(0, 0, 0.04), (s * -0.05, -0.30, 1), 0.34, 0.07, THORN, 5)
        for k in (-1, 1):
            horn(pts[-1], (s * 0.5 * k, -0.1, 0.85), 0.2, 0.026, THORN_D)


# ------------------------------------------------------------------ lineup
LINE = [
    # (builder, root name, x, y, yaw, label, sub label)
    (slime_a, "SlimeA_Wing", -2.1, -2.8, 0, "SLIME A", "Aether Wing"),
    (slime_b, "SlimeB_Knight", 1.1, -2.8, 0, "SLIME B", "Slime Knight"),
    (slime_c, "SlimeC_Dragon", 4.4, -2.8, -8, "SLIME C", "Dragon Slime"),
    (hornhare, "Hornhare", -7.4, 3.9, 28, "HORNHARE", "Zone 1"),
    (sproutling, "Sproutling", -4.6, 3.9, 14, "SPROUTLING", "Zone 2"),
    (bear, "ThornbackBear", -1.5, 4.2, 34, "THORNBACK BEAR", "Zone 2"),
    (capshroom, "Capshroom", 1.8, 3.9, -10, "CAPSHROOM", "Zone 3"),
    (rotboar, "Rotboar", 4.8, 3.9, -36, "ROTBOAR", "Zone 3"),
    (mossguard, "Mossguard", 8.1, 4.3, -12, "MOSSGUARD", "Zone 4"),
    (thornwolf, "Thornwolf", 11.6, 3.9, -42, "THORNWOLF", "Zone 4"),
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
OUT = os.path.join(REPO, "Assets", "Blender", "Floor1Rework")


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
CAM_ALL = camera("STAGE_cam", (2.1, 0.7, 0.55), 29, 23, 46)
CAM_SLIME = camera("STAGE_cam_slime", (1.15, -3.0, 0.45), 12.0, 14, 48)
CAM_LEFT = camera("STAGE_cam_left", (-2.9, 3.2, 0.8), 17.5, 14, 48)
CAM_RIGHT = camera("STAGE_cam_right", (6.8, 3.2, 1.0), 17.5, 14, 48)
shot(CAM_ALL, "lineup.png", 2400, 1100)
shot(CAM_SLIME, "slimes.png", 1800, 800, [r[1] for r in LINE[:3]])
shot(CAM_LEFT, "monsters_1.png", 1800, 800, [r[1] for r in LINE[3:7]])
shot(CAM_RIGHT, "monsters_2.png", 1800, 800, [r[1] for r in LINE[6:]])
for o in sc.objects:
    o.hide_render = False
sc.camera = CAM_ALL
sc.render.resolution_x, sc.render.resolution_y = 2400, 1100
print("F1Rework built:", len(sc.objects), "objects")
