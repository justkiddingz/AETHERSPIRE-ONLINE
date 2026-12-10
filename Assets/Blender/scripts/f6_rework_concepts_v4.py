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

SCENE = "F6Rework4"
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
    key = "F6R_" + name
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


# ============================================================ FLOOR 6 v4 : Stormreach monsters built the Floor 1 / Floor 7 way
# (real anatomy per creature, tube / ball / horn / crystal helpers, 5-7 tones each, many small trim pieces).
# Palette: slate + violet bodies, brass trim, cyan-white lightning, violet glow.  (Spider, Harpy, Kitsune, Aurochs, Komainu, Wyrm)
SLATE = M("6slate", (0.30, 0.30, 0.50), 0.55)
SLATE_D = M("6slateD", (0.15, 0.15, 0.28), 0.6)
SLATE_L = M("6slateL", (0.55, 0.57, 0.78), 0.5)
VIOL = M("6viol", (0.52, 0.28, 0.88), 0.4)
VIOL_D = M("6violD", (0.28, 0.14, 0.52), 0.5)
BRASS = M("6brass", (0.84, 0.58, 0.22), 0.35, 0.85)
BRASS_D = M("6brassD", (0.50, 0.33, 0.14), 0.45, 0.8)
BOLT = M("6bolt", (0.62, 0.93, 1.0), 0.25, 0, 3.0)
BOLT_V = M("6boltV", (0.78, 0.52, 1.0), 0.3, 0, 2.4)
CREAM = M("6cream", (0.90, 0.88, 0.97), 0.5)
STONE = M("6stone", (0.47, 0.49, 0.60), 0.85)
STONE_D = M("6stoneD", (0.30, 0.31, 0.42), 0.9)
STONE_L = M("6stoneL", (0.62, 0.64, 0.76), 0.8)
IRON = M("6iron", (0.11, 0.11, 0.17), 0.4, 0.6)


def limb(pts, rads, mat, n=7):
    return tube([V(*p) for p in pts], rads, mat, n=n)


def ring_on(c, rmaj, rmin, mat, normal, m=5):
    return torus(c, rmaj, rmin, mat, normal=normal, n=16, m=m)


def spider():
    P("Body")
    ball((0, 0.42, 0.72), (0.52, 0.66, 0.46), SLATE_D, 3, jit=0.03)
    ball((0, -0.22, 0.66), (0.36, 0.38, 0.32), SLATE, 3, jit=0.02)
    ball((0, -0.58, 0.58), (0.25, 0.27, 0.22), SLATE, 3)
    for dy in (-0.32, 0.0, 0.32):
        s = math.sqrt(1 - (dy / 0.66) ** 2)
        torus((0, 0.42 + dy, 0.72), 0.5 * s + 0.02, 0.022, BRASS_D, normal=(0, 1, 0), n=24, m=5)
    for k in range(9):                                    # cairn stones heaped on the back
        a = R.uniform(0, TAU)
        rr = R.uniform(0.06, 0.34)
        ball((math.cos(a) * rr, 0.42 + math.sin(a) * rr, 1.06 + R.uniform(-0.04, 0.03)),
             R.uniform(0.07, 0.12), STONE if k % 2 else STONE_D, 1, jit=0.02)
    # belfry
    P("Belfry")
    tube([V(0, 0.42, 1.12), V(0, 0.42, 1.18)], [0.26, 0.26], SLATE_L, n=6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube([V(sx * 0.16, 0.42 + sy * 0.16, 1.18), V(sx * 0.16, 0.42 + sy * 0.16, 1.62)], [0.03, 0.025], BRASS_D, n=5)
    lathe([(0.13, 1.34), (0.115, 1.42), (0.075, 1.52), (0.03, 1.58)], BRASS, c=(0, 0.42, 0), n=12)
    ball((0, 0.42, 1.34), 0.035, BOLT, 1)
    horn((0, 0.42, 1.60), (0, 0, 1), 0.26, 0.24, SLATE_L, segs=2, n=4)
    crystal((0, 0.42, 1.84), (0, 0, 1), 0.3, 0.025, BOLT, 4)
    P("Body")
    for s in (-1, 1):                                     # storm cracks along the abdomen
        for i in range(5):
            y = 0.1 + i * 0.22
            crystal((s * 0.47 * math.sqrt(max(0.1, 1 - ((y - 0.42) / 0.66) ** 2)), y, 0.86), (s * 0.8, 0, 0.6),
                    0.16 + 0.04 * (i % 2), 0.022, BOLT_V if i % 2 else BOLT, 4)
    # head details
    for s in (-1, 1):
        eye((s * 0.1, -0.79, 0.64), 0.07, BOLT, glow=True, slant=0.25)
        ball((s * 0.15, -0.74, 0.7), 0.028, BOLT, 1)
        ball((s * 0.07, -0.78, 0.72), 0.022, BOLT, 1)
        horn((s * 0.08, -0.74, 0.5), (s * 0.12, -0.35, -1), 0.17, 0.034, CREAM, segs=3, n=5)
        tube([V(s * 0.12, -0.66, 0.5), V(s * 0.2, -0.82, 0.42), V(s * 0.16, -0.93, 0.36)], [0.04, 0.032, 0.02], SLATE_D, n=6)
        horn((s * 0.16, -0.93, 0.36), (s * 0.1, -0.5, -0.8), 0.1, 0.022, BRASS, segs=3, n=5)
    # legs: 4 pairs
    for i, (y, dy) in enumerate(((-0.34, -0.7), (-0.14, -0.32), (0.08, 0.34), (0.3, 0.74))):
        for s in (-1, 1):
            P("Leg", s)
            hip, knee, foot = V(s * 0.24, y, 0.64), V(s * 0.78, y + dy * 0.45, 1.08), V(s * 1.22, y + dy, 0.02)
            limb([hip, hip.lerp(knee, 0.55), knee, knee.lerp(foot, 0.5), foot], [0.065, 0.055, 0.05, 0.036, 0.018], SLATE_D)
            ring_on(knee, 0.062, 0.015, BRASS, (knee - hip))
            ball(knee + V(0, 0, 0.05), 0.04, BOLT, 1)
            horn(foot, (s * 0.2, dy * 0.3, -1), 0.1, 0.028, IRON, segs=3, n=5)
            ring_on(foot.lerp(knee, 0.3), 0.04, 0.011, BRASS_D, (knee - foot))


def squall_wing(s, base, n, ln, wd, rise, step, mats, y=0.25, name="Wing"):
    P(name, s)
    tube([base, base + V(s * 0.28, 0.04, 0.16), base + V(s * 0.55, 0.08, 0.2)], [0.045, 0.032, 0.02], SLATE_D, n=6)
    for k in range(n):
        a = math.radians(rise + k * step)
        d = V(s * math.cos(a), y, math.sin(a))
        L = ln * (1 - 0.06 * k)
        b0 = base + V(0, 0.012 * k, -0.01 * k)
        blade(b0, d, (0, 0, 1), L, wd, mats[k % len(mats)], th=0.02, curl=(0, 0.06, -0.08))
        crystal(b0 + d.normalized() * L, d, 0.1, 0.022, BOLT, 4)


def harpy():
    P("Body")
    for s in (-1, 1):
        P("Leg", s)
        hip, knee, ank, toe = V(s * 0.13, 0, 0.82), V(s * 0.15, -0.14, 0.55), V(s * 0.15, 0.08, 0.28), V(s * 0.15, -0.1, 0.02)
        limb([hip, knee, ank, toe], [0.07, 0.05, 0.032, 0.03], SLATE_D)
        ball(hip, (0.1, 0.12, 0.14), CREAM, 2, jit=0.01)
        ring_on(ank, 0.05, 0.014, BRASS, (0, 0, 1))
        for k in (-1, 0, 1):
            horn(toe + V(k * 0.035, 0, 0.01), V(k * 0.25, -1, -0.1), 0.14, 0.016, IRON, bend=(0, -0.02, -0.04), segs=3, n=5)
        horn(toe + V(0, 0.01, 0.02), V(0, 1, -0.1), 0.09, 0.014, IRON, segs=3, n=5)
    P("Body")
    ball((0, 0, 1.08), (0.25, 0.2, 0.36), SLATE, 3, jit=0.02)
    ball((0, -0.1, 1.1), (0.2, 0.14, 0.3), CREAM, 3, jit=0.015)
    torus((0, 0, 0.86), 0.2, 0.02, BRASS, n=20, m=5)
    for k in range(7):                                    # hip feather skirt
        a = TAU * k / 7
        blade((math.cos(a) * 0.14, math.sin(a) * 0.12, 0.84), (math.cos(a) * 0.3, math.sin(a) * 0.3, -0.9),
              (-math.sin(a), math.cos(a), 0), 0.3, 0.06, SLATE_L if k % 2 else VIOL, th=0.015)
    for k in range(-2, 3):                                # tail
        blade((0, 0.2, 0.9), (k * 0.14, 1, -0.45), (1, 0, 0), 0.55 - abs(k) * 0.05, 0.06, VIOL if k % 2 else SLATE, th=0.018)
    P("Head")
    ball((0, -0.04, 1.58), 0.17, SLATE, 3)
    horn((0, -0.17, 1.56), (0, -1, -0.25), 0.18, 0.07, BRASS, segs=3, n=6)
    horn((0, -0.16, 1.53), (0, -1, -0.6), 0.13, 0.05, BRASS_D, segs=3, n=6)
    for s in (-1, 1):
        eye((s * 0.1, -0.13, 1.63), 0.06, BOLT, glow=True, slant=0.3)
    for k in range(-2, 3):
        blade((0, 0.05, 1.7), (k * 0.17, 0.45, 0.9), (1, 0, 0), 0.3 - abs(k) * 0.03, 0.05, BOLT_V if k % 2 else VIOL, th=0.014)
    torus((0, -0.02, 1.43), 0.11, 0.02, BRASS, n=14, m=5)
    squall_wing(-1, V(-0.2, 0.06, 1.32), 7, 0.85, 0.12, -10, 14, [SLATE, VIOL, SLATE_L], name="WingU")
    squall_wing(1, V(0.2, 0.06, 1.32), 7, 0.85, 0.12, -10, 14, [SLATE, VIOL, SLATE_L], name="WingU")
    squall_wing(-1, V(-0.18, 0.08, 1.1), 5, 0.52, 0.09, -48, 12, [VIOL_D, SLATE_D], name="WingL")
    squall_wing(1, V(0.18, 0.08, 1.1), 5, 0.52, 0.09, -48, 12, [VIOL_D, SLATE_D], name="WingL")
    P("Body")
    for i in range(4):                                    # squall ring
        torus((0, 0.05, 1.12), 0.92, 0.012, BOLT, normal=(0, 0, 1), n=40, m=4, arc=0.17, start=i * TAU / 4)


def kitsune():
    P("Body")
    limb([(0, -0.28, 0.6), (0, 0.0, 0.62), (0, 0.3, 0.6)], [(0.17, 0.19), (0.2, 0.2), (0.16, 0.17)], SLATE, n=9)
    ball((0, -0.3, 0.56), (0.18, 0.2, 0.2), CREAM, 3, jit=0.01)
    ball((0, 0.28, 0.6), (0.17, 0.2, 0.18), SLATE, 3)
    for i in range(6):                                    # violet back markings
        blade((0, -0.2 + 0.12 * i, 0.78), (0, 0.15, 0.9), (1, 0, 0), 0.16, 0.05, VIOL if i % 2 else BOLT_V, th=0.015)
    limb([(0, -0.3, 0.64), (0, -0.44, 0.78)], [0.12, 0.09], SLATE, n=8)
    P("Head")
    ball((0, -0.52, 0.86), (0.12, 0.14, 0.11), SLATE, 3)
    limb([(0, -0.6, 0.85), (0, -0.84, 0.79)], [0.075, 0.03], CREAM, n=7)
    ball((0, -0.85, 0.79), 0.03, IRON, 1)
    for s in (-1, 1):
        blade((s * 0.07, -0.5, 0.94), (s * 0.25, 0.2, 1), (1, 0, 0), 0.34, 0.09, SLATE, th=0.016)
        blade((s * 0.07, -0.51, 0.95), (s * 0.25, 0.2, 1), (1, 0, 0), 0.25, 0.05, VIOL_D, th=0.012)
        eye((s * 0.075, -0.64, 0.88), 0.05, BOLT, glow=True, slant=0.35)
        ball((s * 0.06, -0.62, 0.8), 0.015, CREAM, 1)
    crystal((0, -0.62, 0.95), (0, -0.3, 1), 0.12, 0.022, BOLT_V, 4)
    P("Body")
    for k in range(9):                                    # cream mane ruff
        a = TAU * k / 9
        blade((math.cos(a) * 0.1, -0.4, 0.74 + math.sin(a) * 0.1), (math.cos(a) * 0.5, -0.4, math.sin(a) * 0.5 - 0.1),
              (0, 1, 0), 0.17, 0.05, CREAM, th=0.012)
    ring_on((0, -0.4, 0.74), 0.13, 0.016, BRASS, (0, -0.5, 0.5))
    ball((0, -0.5, 0.64), 0.035, BRASS, 1)
    blade((0.03, -0.5, 0.62), (0.1, -0.1, -1), (1, 0, 0), 0.16, 0.035, CREAM, th=0.008)
    for fy, hind in ((-0.22, False), (0.24, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.14, fy, 0.52)
            if hind:
                pts = [hip, V(s * 0.15, fy - 0.07, 0.3), V(s * 0.15, fy + 0.08, 0.14), V(s * 0.15, fy - 0.01, 0.04)]
            else:
                pts = [hip, V(s * 0.14, fy, 0.3), V(s * 0.14, fy - 0.01, 0.14), V(s * 0.14, fy - 0.03, 0.04)]
            limb(pts, [0.07, 0.045, 0.032, 0.03], SLATE_D)
            ball(pts[-1] + V(0, -0.03, 0.0), (0.05, 0.075, 0.035), CREAM, 2)
            ring_on(pts[2], 0.04, 0.012, BRASS, (0, 0, 1))
    for i in range(-2, 3):                                # five tails
        P("Tail", 0)
        a = i * 0.36
        d = V(math.sin(a), 0.5, 0.9 * math.cos(a)).normalized()
        base = V(0, 0.34, 0.62)
        L = 0.78 + 0.08 * (2 - abs(i))
        pts = [base + d * L * t + V(0, 0.22 * t * t, -0.05 * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        limb(pts, [0.05, 0.085, 0.095, 0.07, 0.025], SLATE if i % 2 == 0 else VIOL, n=8)
        ball(pts[-1], (0.05, 0.05, 0.07), CREAM, 2)
        ball(pts[-1] + d * 0.12, 0.045, BOLT, 1)
        ring_on(pts[1], 0.09, 0.013, BRASS, d)


def aurochs():
    P("Body")
    limb([(0, -0.45, 0.9), (0, -0.05, 0.92), (0, 0.45, 0.82)], [(0.34, 0.38), (0.4, 0.42), (0.3, 0.34)], SLATE, n=10)
    ball((0, -0.3, 1.18), (0.34, 0.36, 0.28), SLATE_D, 3, jit=0.015)
    ball((0, 0.0, 0.7), (0.36, 0.5, 0.26), SLATE_L, 2)
    for i in range(6):                                    # armour ridge + lightning spikes
        y = -0.45 + 0.18 * i
        blade((0, y, 1.22 - 0.06 * max(0, i - 2)), (0, 0.15, 1), (1, 0, 0), 0.22, 0.09, SLATE_L, th=0.025)
        crystal((0, y + 0.04, 1.36 - 0.07 * max(0, i - 2)), (0, 0, 1), 0.2 + 0.05 * (i % 2), 0.035, BOLT if i % 2 else BOLT_V, 4)
    for s in (-1, 1):
        for k in range(3):                                # chest plates
            blade((s * 0.2, -0.62 + k * 0.07, 0.95 - k * 0.12), (s * 0.6, -0.2, -0.3), (0, 1, 0), 0.34, 0.1, BRASS_D if k % 2 else BRASS, th=0.03)
    limb([(0, -0.5, 1.02), (0, -0.84, 0.95)], [0.27, 0.2], SLATE, n=9)
    P("Head")
    ball((0, -1.0, 0.86), (0.2, 0.28, 0.2), SLATE_D, 3, jit=0.012)
    ball((0, -1.22, 0.78), (0.14, 0.15, 0.12), SLATE, 3)
    torus((0, -1.28, 0.74), 0.06, 0.012, BRASS, normal=(0, 1, 0.2), n=14, m=5)
    for s in (-1, 1):
        horn((s * 0.17, -0.94, 1.0), (s, -0.25, 0.25), 0.72, 0.08, CREAM, bend=(s * 0.1, -0.35, 0.55), segs=7, n=7)
        ring_on((s * 0.26, -0.97, 1.04), 0.085, 0.016, BRASS, (s, -0.25, 0.25))
        ring_on((s * 0.45, -1.03, 1.1), 0.065, 0.014, BOLT, (s, -0.3, 0.3), m=4)
        crystal((s * 0.8, -1.2, 1.5), (s * 0.2, -0.3, 1), 0.15, 0.03, BOLT, 4)
        eye((s * 0.15, -1.1, 0.93), 0.055, BOLT, glow=True, slant=-0.25)
        blade((s * 0.2, -0.88, 0.94), (s * 0.9, 0.2, 0.3), (0, 0, 1), 0.18, 0.07, SLATE_D, th=0.014)
    P("Body")
    for fy, hind in ((-0.4, False), (0.38, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.28, fy, 0.8)
            pts = [hip, V(s * 0.3, fy + (-0.05 if hind else 0.02), 0.46), V(s * 0.3, fy + (0.1 if hind else 0), 0.2), V(s * 0.3, fy, 0.08)]
            limb(pts, [0.15, 0.1, 0.075, 0.095], SLATE_D, n=8)
            ball(pts[-1] + V(0, 0, -0.03), (0.1, 0.13, 0.05), IRON, 2)
            ring_on(pts[2], 0.085, 0.018, BRASS, (0, 0, 1))
            ball(pts[1], (0.11, 0.11, 0.1), SLATE_L, 1)
    P("Tail")
    limb([(0, 0.46, 0.86), (0, 0.62, 0.72), (0, 0.7, 0.42)], [0.06, 0.05, 0.035], SLATE_D, n=6)
    for k in range(4):
        crystal((0, 0.7, 0.42), (math.sin(k * 1.6) * 0.5, 0.35, -1), 0.2, 0.04, BOLT if k % 2 else BOLT_V, 4)
    ball((0, 0.7, 0.4), 0.06, SLATE_L, 1)


def komainu():
    P("Body")
    limb([(0, -0.3, 0.78), (0, 0.05, 0.8), (0, 0.42, 0.72)], [(0.28, 0.3), (0.3, 0.3), (0.24, 0.26)], STONE, n=9)
    ball((0, -0.34, 0.76), (0.29, 0.28, 0.3), STONE, 3, jit=0.015)
    ball((0, 0.4, 0.72), (0.25, 0.25, 0.27), STONE_D, 3, jit=0.015)
    for s in (-1, 1):                                     # glowing rune lines on the flanks
        for j, z in enumerate((0.95, 0.78)):
            limb([(s * 0.3, -0.18, z), (s * 0.34, -0.02, z - 0.05), (s * 0.32, 0.14, z + 0.02), (s * 0.28, 0.3, z - 0.04)],
                 [0.012, 0.014, 0.014, 0.01], BOLT, n=4)
    P("Head")
    for k in range(16):                                   # stone mane
        a = TAU * k / 16
        c = V(math.cos(a) * 0.2, -0.46, 1.05 + math.sin(a) * 0.2)
        horn(c, V(math.cos(a), 0.6, math.sin(a)), 0.3, 0.07, STONE_D if k % 2 else STONE, bend=(-math.sin(a) * 0.14, 0.15, math.cos(a) * 0.14), segs=4, n=5)
    for k in range(10):
        a = TAU * (k + 0.5) / 10
        ball(V(math.cos(a) * 0.3, -0.44, 1.05 + math.sin(a) * 0.3), 0.06, STONE, 1, jit=0.015)
    ball((0, -0.6, 1.03), (0.2, 0.2, 0.19), STONE_L, 3, jit=0.01)
    ball((0, -0.79, 0.97), (0.13, 0.13, 0.1), STONE_L, 3)
    ball((0, -0.74, 0.88), (0.1, 0.1, 0.05), BOLT, 1)                                      # glowing mouth
    for s in (-1, 1):
        horn((s * 0.06, -0.8, 0.9), (s * 0.15, -0.2, -1), 0.12, 0.025, CREAM, segs=3, n=5)
        eye((s * 0.09, -0.74, 1.08), 0.06, BOLT, glow=True, slant=0.4)
        tube([V(s * 0.04, -0.72, 1.14), V(s * 0.11, -0.74, 1.15), V(s * 0.17, -0.7, 1.11)], [0.025, 0.025, 0.015], STONE_D, n=5)
    crystal((0, -0.66, 1.2), (0, -0.2, 1), 0.2, 0.03, BOLT, 4)
    P("Body")
    ring_on((0, -0.42, 0.9), 0.17, 0.028, BRASS_D, (0, -0.4, 0.6))
    ball((0, -0.56, 0.74), 0.05, BRASS, 1)
    for k in range(4):
        blade((0.04 - k * 0.025, -0.5, 0.76), (0.05, -0.15, -1), (1, 0, 0), 0.2 - k * 0.02, 0.04, CREAM, th=0.008, curl=(0.05 * (1 if k % 2 else -1), 0, 0))
    for fy, hind in ((-0.26, False), (0.4, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.19, fy, 0.66)
            if hind:
                pts = [hip, V(s * 0.2, fy - 0.1, 0.4), V(s * 0.2, fy + 0.07, 0.17), V(s * 0.2, fy - 0.02, 0.05)]
            else:
                pts = [hip, V(s * 0.2, fy, 0.4), V(s * 0.2, fy - 0.02, 0.2), V(s * 0.2, fy - 0.04, 0.05)]
            limb(pts, [0.12, 0.085, 0.07, 0.075], STONE, n=8)
            ball(pts[-1] + V(0, -0.04, -0.01), (0.08, 0.12, 0.05), STONE_D, 2)
            for k in (-1, 0, 1):
                horn(V(s * 0.2 + k * 0.04, fy - 0.12, 0.03), (k * 0.2, -1, -0.1), 0.06, 0.016, CREAM, segs=2, n=4)
            ring_on(pts[2], 0.07, 0.014, BRASS_D, (0, 0, 1))
    P("Tail")
    limb([(0, 0.46, 0.8), (0, 0.7, 0.98), (0, 0.74, 1.24), (0, 0.55, 1.42)], [0.09, 0.08, 0.07, 0.05], STONE_D, n=8)
    for k in range(8):
        a = TAU * k / 8
        horn(V(0, 0.55, 1.42), V(math.cos(a), -0.1, math.sin(a) * 0.9 + 0.3), 0.22, 0.045, STONE if k % 2 else STONE_D,
             bend=(0, 0, 0.06), segs=3, n=5)
    ball((0, 0.5, 1.5), 0.06, BOLT, 1)
    P("Body")
    torus((0, 0.0, 1.5), 0.55, 0.012, BOLT_V, normal=(0, 0, 1), n=40, m=4, arc=0.35, start=0.5)


def wyrm():
    P("Body")
    N = 26
    pts, rad = [], []
    for i in range(N + 1):
        t = i / N
        ang = -0.6 + t * TAU * 1.55
        Rr = 0.66 - 0.2 * t
        z = 0.12 + 1.15 * t ** 1.35
        pts.append(V(math.cos(ang) * Rr, math.sin(ang) * Rr, z))
        rad.append(0.04 + 0.17 * min(1.0, t * 2.4) * (1 - 0.3 * max(0.0, t - 0.82) / 0.18))
    tube(pts, rad, SLATE, n=10)
    tail_tip = pts[0]
    crystal(tail_tip, (math.cos(-0.6 - 0.3), math.sin(-0.6 - 0.3), 0.3), 0.24, 0.04, BOLT, 4)
    for i in range(2, N, 3):                              # brass segment bands, dorsal fin blades, belly scutes
        p = pts[i]
        d = (pts[i + 1] - pts[i - 1])
        ring_on(p, rad[i] * 1.06, 0.014, BRASS if i % 2 else BRASS_D, d, m=4)
        blade(p + V(0, 0, rad[i] * 0.85), (0, 0, 1), (d.x, d.y, 0), 0.2 + 0.1 * min(1, i / N), 0.07, VIOL if (i // 3) % 2 else BOLT_V, th=0.016)
    for i in range(1, N, 2):
        p = pts[i]
        c = V(-p.x, -p.y, 0).normalized()
        ball(p + c * rad[i] * 0.55 + V(0, 0, -rad[i] * 0.3), (rad[i] * 0.55, rad[i] * 0.55, rad[i] * 0.4), CREAM, 1)
    P("Head")
    top = pts[-1]
    hp = top + V(0, -0.2, 0.3)
    tube([top, top + V(0, -0.06, 0.14), hp], [rad[-1], 0.12, 0.13], SLATE, n=9)
    ball(hp, (0.17, 0.22, 0.14), SLATE_D, 3, jit=0.01)
    horn(hp + V(0, -0.12, -0.01), (0, -1, -0.1), 0.26, 0.1, SLATE, segs=3, n=7)
    horn(hp + V(0, -0.1, -0.08), (0, -1, -0.35), 0.18, 0.07, CREAM, segs=3, n=6)
    for k in range(4):
        horn(hp + V((k - 1.5) * 0.04, -0.3, -0.11), (0, -0.3, -1), 0.08, 0.016, CREAM, segs=2, n=4)
    for s in (-1, 1):
        eye(hp + V(s * 0.11, -0.12, 0.07), 0.065, BOLT, glow=True, slant=0.3)
        horn(hp + V(s * 0.08, 0.1, 0.1), (s * 0.5, 0.8, 0.8), 0.42, 0.045, BRASS, bend=(s * 0.1, 0.25, 0.1), segs=5, n=6)
        tube([hp + V(s * 0.06, -0.26, -0.03), hp + V(s * 0.3, -0.34, -0.1), hp + V(s * 0.55, -0.2, -0.28)], [0.014, 0.011, 0.006], BOLT, n=4)
        for k in range(4):
            blade(hp + V(s * 0.14, 0.08, -0.02 + k * 0.03), (s * 0.9, 0.7, 0.25 - k * 0.3), (0, 0, 1), 0.3 - k * 0.04, 0.07,
                  VIOL if k % 2 else BOLT_V, th=0.014)
    for k in range(5):
        crystal(hp + V((k - 2) * 0.05, 0.12, 0.12 - abs(k - 2) * 0.01), (0, 0.6, 0.8), 0.15, 0.022, BOLT, 4)
    P("Body")
    for i in range(3):                                    # storm rings
        torus((0, 0, 1.35), 0.95 - i * 0.05, 0.012, BOLT, normal=(0, 0, 1), n=40, m=4, arc=0.17, start=i * TAU / 3 + 0.4)


LINE = [
    (spider, "A_Spider", -8.5, 4.0, 18, "CAIRN SPIDER", "Broken Causeway"),
    (harpy, "B_Harpy", -5.1, 4.0, 10, "SQUALL HARPY", "Broken Causeway"),
    (kitsune, "C_Kitsune", -1.7, 4.0, 24, "THUNDER KITSUNE", "Shattered Plaza"),
    (aurochs, "D_Aurochs", 1.7, 4.0, -26, "THUNDERHORN AUROCHS", "Shattered Plaza"),
    (komainu, "E_Komainu", 5.1, 4.0, -22, "STORM KOMAINU", "Eye of the Storm"),
    (wyrm, "F_Wyrm", 8.5, 4.0, -10, "COIL WYRM", "Eye of the Storm"),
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
OUT = os.path.join(REPO, "Assets", "Blender", "Floor6Rework", "v4")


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
print("F6 v4 built:", len(sc.objects), "objects")
