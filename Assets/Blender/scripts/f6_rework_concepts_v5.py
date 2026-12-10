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

SCENE = "F6Rework5"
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


# ============================================================ FLOOR 6 v5 : all-new Stormreach roster (user 2026-12-10: "redesign everything, forget the old way, use the F1-F7 method")
# Six NEW creatures, each with its own skeleton / silhouette: Cogfang (clockwork hound), Rain Wraith (lantern spectre), Belfry Crab (tower-shell crab),
# Skyray (storm manta), Tempest Stag (conductor-antler stag), Orrery Eye (gimbal-ring eye).
SLATE = M("6slate", (0.30, 0.30, 0.50), 0.55)
SLATE_D = M("6slateD", (0.15, 0.15, 0.28), 0.6)
SLATE_L = M("6slateL", (0.55, 0.57, 0.78), 0.5)
VIOL = M("6viol", (0.52, 0.28, 0.88), 0.4)
VIOL_D = M("6violD", (0.28, 0.14, 0.52), 0.5)
BRASS = M("6brass", (0.84, 0.58, 0.22), 0.35, 0.85)
BRASS_D = M("6brassD", (0.50, 0.33, 0.14), 0.45, 0.8)
COPPER = M("6copper", (0.74, 0.38, 0.24), 0.4, 0.8)
BOLT = M("6bolt", (0.62, 0.93, 1.0), 0.25, 0, 3.0)
BOLT_V = M("6boltV", (0.78, 0.52, 1.0), 0.3, 0, 2.4)
CREAM = M("6cream", (0.90, 0.88, 0.97), 0.5)
STONE = M("6stone", (0.47, 0.49, 0.60), 0.85)
STONE_D = M("6stoneD", (0.30, 0.31, 0.42), 0.9)
STONE_L = M("6stoneL", (0.66, 0.68, 0.80), 0.8)
IRON = M("6iron", (0.11, 0.11, 0.17), 0.4, 0.6)
CLOAK = M("6cloak", (0.20, 0.17, 0.38), 0.7)
CLOAK_L = M("6cloakL", (0.36, 0.30, 0.62), 0.7)
MARBLE = M("6marble", (0.84, 0.84, 0.92), 0.55)


def limb(pts, rads, mat, n=7):
    return tube([V(*p) for p in pts], rads, mat, n=n)


def ring_on(c, rmaj, rmin, mat, normal, m=5):
    return torus(c, rmaj, rmin, mat, normal=normal, n=16, m=m)


def gear(c, r, normal, mat, teeth=10, hub=None, spokes=3):
    c, nrm = Vector(c), Vector(normal).normalized()
    a, b = _basis(nrm)
    torus(c, r, r * 0.13, mat, normal=nrm, n=24, m=5)
    for k in range(teeth):
        t = TAU * k / teeth
        rad = a * math.cos(t) + b * math.sin(t)
        horn(c + rad * r, rad, r * 0.26, r * 0.12, mat, segs=2, n=4)
    for k in range(spokes):
        t = TAU * k / (spokes * 2)
        rad = a * math.cos(t) + b * math.sin(t)
        tube([c - rad * r, c + rad * r], [r * 0.05, r * 0.05], hub or mat, n=4)
    ball(c, r * 0.2, hub or mat, 1)


# ------------------------------------------------------------------ A: COGFANG, clockwork hound
def cogfang():
    P("Body")
    limb([(0, -0.3, 0.62), (0, 0.0, 0.64), (0, 0.34, 0.6)], [(0.2, 0.22), (0.22, 0.22), (0.17, 0.19)], IRON, n=10)
    for i in range(6):                                      # exposed rib cage
        torus((0, -0.28 + i * 0.12, 0.63), 0.235 - abs(i - 2.5) * 0.012, 0.017, COPPER, normal=(0, 1, 0), n=22, m=5)
    ball((0, -0.3, 0.58), 0.1, BOLT, 2)
    torus((0, -0.3, 0.58), 0.14, 0.014, BRASS, normal=(0, 1, 0), n=18, m=5)
    for s in (-1, 1):
        gear((s * 0.25, 0.04, 0.72), 0.13, (s, 0, 0), BRASS, hub=BRASS_D)
        gear((s * 0.23, 0.26, 0.62), 0.08, (s, 0, 0), COPPER, teeth=8, spokes=2)
        limb([(s * 0.1, 0.12, 0.8), (s * 0.1, 0.12, 1.02)], [0.04, 0.036], BRASS_D, n=6)  # smoke pipes
        ball((s * 0.1, 0.12, 1.04), 0.05, BRASS, 1)
        for k in range(3):
            ball((s * 0.1, 0.12 + k * 0.06, 1.12 + k * 0.1), 0.05 + k * 0.02, SLATE_L, 1, jit=0.01)
    for i in range(5):                                      # spine plates
        blade((0, -0.22 + i * 0.14, 0.82), (0, 0.1, 1), (1, 0, 0), 0.16, 0.06, BRASS if i % 2 else COPPER, th=0.018)
    limb([(0, -0.32, 0.66), (0, -0.46, 0.8)], [0.12, 0.1], IRON, n=8)
    for k in range(9):
        a = TAU * k / 9
        horn(V(math.cos(a) * 0.11, -0.4, 0.74 + math.sin(a) * 0.11), V(math.cos(a), -0.2, math.sin(a)), 0.1, 0.02, BRASS, segs=2, n=4)
    ring_on((0, -0.4, 0.74), 0.11, 0.022, BRASS_D, (0, -0.5, 0.5))
    P("Head")
    ball((0, -0.54, 0.84), (0.14, 0.17, 0.13), IRON, 3)
    limb([(0, -0.62, 0.84), (0, -0.86, 0.78)], [(0.1, 0.09), (0.05, 0.04)], COPPER, n=8)
    ball((0, -0.87, 0.78), 0.035, BOLT, 1)
    for k in range(5):
        for s in (-1, 1):
            horn((s * (0.045 - k * 0.003), -0.68 - k * 0.04, 0.73), (0, -0.1, -1), 0.07, 0.014, CREAM, segs=2, n=4)
    tube([V(0, -0.64, 0.73), V(0, -0.82, 0.68), V(0, -0.9, 0.64)], [0.06, 0.04, 0.02], IRON, n=6)
    for s in (-1, 1):
        eye((s * 0.085, -0.66, 0.9), 0.05, BOLT, glow=True, slant=0.35)
        blade((s * 0.07, -0.5, 0.93), (s * 0.3, 0.3, 1), (1, 0, 0), 0.26, 0.06, BRASS, th=0.014)
        blade((s * 0.07, -0.51, 0.94), (s * 0.3, 0.3, 1), (1, 0, 0), 0.18, 0.035, BOLT, th=0.01)
        gear((s * 0.15, -0.5, 0.86), 0.05, (s, 0, 0), BRASS_D, teeth=6, spokes=2)
    for fy, hind in ((-0.2, False), (0.26, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.14, fy, 0.52)
            pts = [hip, V(s * 0.15, fy + (-0.09 if hind else 0.02), 0.3), V(s * 0.15, fy + (0.1 if hind else -0.01), 0.14), V(s * 0.15, fy - 0.02, 0.03)]
            limb(pts, [0.07, 0.045, 0.034, 0.03], IRON, n=7)
            tube([hip + V(s * 0.06, 0.0, -0.04), pts[1] + V(s * 0.07, 0.03, 0.02)], [0.015, 0.015], BRASS, n=5)   # piston rod
            ball(pts[1], 0.05, BRASS_D, 1)
            ring_on(pts[2], 0.045, 0.012, COPPER, (0, 0, 1))
            ball(pts[-1] + V(0, -0.03, 0), (0.05, 0.075, 0.035), BRASS_D, 2)
            for k in (-1, 0, 1):
                horn(V(s * 0.15 + k * 0.03, fy - 0.1, 0.03), (k * 0.2, -1, -0.1), 0.06, 0.012, CREAM, segs=2, n=4)
    P("Tail")                                               # spring tail ending in a tesla coil
    pts = []
    for i in range(22):
        t = i / 21
        pts.append(V(math.cos(t * TAU * 3) * 0.05, 0.34 + t * 0.5, 0.62 + t * 0.4 + math.sin(t * TAU * 3) * 0.05))
    tube(pts, [0.016] * 22, BRASS, n=5)
    tc = pts[-1]
    ball(tc, 0.075, BRASS_D, 2)
    ball(tc + V(0, 0.02, 0.07), 0.06, BOLT, 2)
    for k in range(3):
        a = TAU * k / 3
        crystal(tc + V(0, 0, 0.08), V(math.cos(a) * 0.7, 0.2, 0.7), 0.14, 0.018, BOLT_V, 4)
    torus(tc + V(0, 0, 0.04), 0.1, 0.01, BOLT, normal=(0, 0.2, 1), n=24, m=4, arc=0.5)


# ------------------------------------------------------------------ B: RAIN WRAITH, floating lantern spectre
def wraith():
    P("Body")
    lathe([(0.05, 0.28), (0.3, 0.44), (0.34, 0.6), (0.25, 0.9), (0.2, 1.2), (0.24, 1.32), (0.1, 1.4)], CLOAK, n=16, wave=0.12, waven=7, jit=0.01)
    hem(0, 0.5, 0.34, 11, 0.34, 0.07, CLOAK_L, CLOAK, y=0)
    limb([(0, 0, 0.3), (0, 0.12, 0.18), (0, 0.3, 0.08)], [0.1, 0.06, 0.02], CLOAK_L, n=7)      # tail wisp
    torus((0, 0, 0.98), 0.23, 0.02, BRASS_D, n=18, m=5)
    ball((0, -0.1, 1.0), 0.05, BOLT_V, 1)
    for k in range(5):                                      # storm cloud mantle on the shoulders
        a = TAU * k / 5
        ball((math.cos(a) * 0.27, math.sin(a) * 0.2, 1.3 + 0.03 * (k % 2)), (0.15, 0.13, 0.1), SLATE_L if k % 2 else SLATE, 2, jit=0.02)
    crystal((0.2, 0.06, 1.38), (0.2, 0, 1), 0.18, 0.025, BOLT, 4)
    crystal((-0.22, 0.04, 1.36), (-0.3, 0, 1), 0.14, 0.022, BOLT_V, 4)
    P("Head")
    ball((0, -0.02, 1.52), (0.2, 0.22, 0.25), CLOAK, 3, jit=0.01)
    horn((0, 0.1, 1.7), (0, 0.5, 0.8), 0.22, 0.12, CLOAK_L, segs=3, n=7)
    ball((0, -0.13, 1.5), (0.13, 0.1, 0.17), INK, 2)
    for s in (-1, 1):
        eye((s * 0.06, -0.21, 1.53), 0.045, BOLT, glow=True, slant=0.3)
    ring_on((0, 0.0, 1.78), 0.16, 0.018, BRASS, (0, 0.1, 1))
    for k in range(5):
        crystal((math.cos(k * 1.26) * 0.14, math.sin(k * 1.26) * 0.14, 1.78), (math.cos(k * 1.26) * 0.3, math.sin(k * 1.26) * 0.3, 1), 0.12, 0.018, BOLT if k % 2 else BOLT_V, 4)
    P("Arm", -1)
    limb([(-0.2, 0.0, 1.22), (-0.34, -0.12, 1.02), (-0.3, -0.3, 1.04)], [0.06, 0.05, 0.035], CLOAK_L, n=7)
    ball((-0.3, -0.32, 1.04), 0.05, CREAM, 2)
    for k in (-1, 0, 1):
        horn((-0.3 + k * 0.025, -0.34, 1.05), (k * 0.2, -1, -0.1), 0.1, 0.012, CREAM, segs=3, n=4)
    P("Arm", 1)                                             # the lantern arm
    limb([(0.2, 0.0, 1.22), (0.36, -0.1, 1.05), (0.44, -0.28, 1.18)], [0.06, 0.05, 0.035], CLOAK_L, n=7)
    ball((0.45, -0.3, 1.18), 0.05, CREAM, 2)
    tube([V(0.45, -0.3, 0.55), V(0.45, -0.3, 1.9)], [0.014, 0.014], BRASS_D, n=5)         # staff
    torus((0.45, -0.3, 1.52), 0.06, 0.012, BRASS, normal=(0, 0, 1), n=12, m=4)
    lathe([(0.11, 1.58), (0.14, 1.66), (0.14, 1.82), (0.09, 1.92)], BRASS_D, c=(0.45, -0.3, 0), n=6, cap=True)
    ball((0.45, -0.3, 1.75), 0.1, BOLT, 3)
    for k in range(6):
        a = TAU * k / 6
        tube([V(0.45 + math.cos(a) * 0.14, -0.3 + math.sin(a) * 0.14, 1.6), V(0.45 + math.cos(a) * 0.14, -0.3 + math.sin(a) * 0.14, 1.9)], [0.01, 0.01], BRASS, n=4)
    torus((0.45, -0.3, 1.96), 0.05, 0.009, BRASS, normal=(0, 0, 1), n=12, m=4)
    P("Body")
    for k in range(10):                                     # falling rain streaks
        a = R.uniform(0, TAU)
        rr = R.uniform(0.5, 0.85)
        z = R.uniform(0.3, 1.9)
        blade((math.cos(a) * rr, math.sin(a) * rr, z + 0.14), (0, 0, -1), (1, 0, 0), 0.14, 0.012, BOLT, th=0.006)


# ------------------------------------------------------------------ C: BELFRY CRAB, hermit crab in a ruined spiral tower
def crab():
    P("Body")
    ball((0, -0.12, 0.34), (0.5, 0.38, 0.2), COPPER, 3, jit=0.02)
    ball((0, -0.3, 0.38), (0.36, 0.2, 0.15), BRASS_D, 3, jit=0.015)
    for k in range(7):
        a = math.radians(-60 + k * 20)
        horn((math.sin(a) * 0.4, -0.38 - math.cos(a) * 0.05, 0.45), (math.sin(a), -0.3, 0.7), 0.12, 0.03, BRASS, segs=2, n=4)
    for s in (-1, 1):
        tube([V(s * 0.12, -0.4, 0.5), V(s * 0.16, -0.46, 0.7)], [0.02, 0.016], IRON, n=5)   # eye stalks
        ball((s * 0.16, -0.47, 0.72), 0.045, CREAM, 2)
        ball((s * 0.16, -0.51, 0.72), 0.026, BOLT, 1)
        limb([(s * 0.06, -0.48, 0.34), (s * 0.1, -0.54, 0.26), (s * 0.12, -0.52, 0.2)], [0.02, 0.016, 0.01], IRON, n=5)  # mandibles
    for i, s in enumerate((-1, 1)):                         # big lightning claw (right) and small claw (left)
        P("Arm", s)
        big = s > 0
        sc_ = 1.0 if big else 0.62
        sh = V(s * 0.42, -0.26, 0.38)
        el = V(s * 0.78 * sc_ + s * 0.1, -0.52, 0.5 + 0.1 * sc_)
        wr = V(s * 0.85 * sc_ + s * 0.14, -0.9 * sc_ - 0.2, 0.42)
        limb([sh, el, wr], [0.1 * sc_, 0.085 * sc_, 0.075 * sc_], COPPER, n=8)
        ring_on(el, 0.1 * sc_, 0.018, BRASS, (el - sh))
        ball(wr, (0.12 * sc_, 0.14 * sc_, 0.11 * sc_), COPPER, 3, jit=0.01)
        horn(wr + V(-s * 0.04, -0.06, 0.04), (-s * 0.25, -1, 0.15), 0.34 * sc_, 0.075 * sc_, BRASS, bend=(-s * 0.14, 0, 0.0), segs=5, n=6)
        horn(wr + V(s * 0.05, -0.04, -0.03), (s * 0.15, -1, -0.15), 0.28 * sc_, 0.06 * sc_, BRASS_D, bend=(s * 0.08, 0, 0), segs=5, n=6)
        if big:
            for k in range(3):
                crystal(wr + V(-0.01, -0.34 + k * 0.0, 0.12 + k * 0.01), (k * 0.2 - 0.2, -0.3, 1), 0.16, 0.025, BOLT, 4)
            torus(wr + V(0, -0.3, 0.02), 0.07, 0.01, BOLT, normal=(0, 1, 0), n=16, m=4, arc=0.7)
    for i, y in enumerate((-0.28, -0.04, 0.2)):             # walking legs, 3 pairs
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.38, y, 0.32)
            kn = V(s * 0.72, y - 0.04 + 0.04 * i, 0.55)
            ft = V(s * 0.98, y - 0.16 + 0.1 * i, 0.0)
            limb([hip, kn, ft], [0.045, 0.04, 0.016], COPPER, n=6)
            ball(kn, 0.04, BRASS, 1)
            ring_on(kn.lerp(ft, 0.5), 0.032, 0.01, BRASS_D, (kn - ft))
    P("Shell")                                              # the ruined belfry shell
    pts, rad = [], []
    N = 16
    for i in range(N + 1):
        t = i / N
        ang = 0.4 + t * TAU * 1.5
        Rr = 0.44 * (1 - 0.72 * t)
        pts.append(V(math.cos(ang) * Rr * 0.5, 0.3 + math.sin(ang) * Rr * 0.8 - 0.0, 0.62 + t * 1.15))
        rad.append(0.34 * (1 - 0.65 * t) + 0.05)
    tube(pts, rad, STONE, n=10, jit=0.008)
    for i in range(1, N, 2):
        ring_on(pts[i], rad[i] * 1.04, 0.018, BRASS_D, pts[i + 1] - pts[i - 1], m=4)
        c = pts[i] + V(0, -rad[i] * 0.9, 0)
        blade(pts[i] + V(0, -rad[i] * 0.55, rad[i] * 0.2), (0, -1, 0.2), (1, 0, 0), rad[i] * 0.55, rad[i] * 0.22, BOLT if i % 4 == 1 else IRON, th=0.02)  # arched windows
    for k in range(5):
        a = R.uniform(0, TAU)
        ball(pts[R.randint(2, 9)] + V(math.cos(a) * 0.3, math.sin(a) * 0.25, 0), R.uniform(0.05, 0.09), STONE_L if k % 2 else STONE_D, 1, jit=0.02)
    top = pts[-1]
    lathe([(0.08, top.z - 0.06), (0.07, top.z + 0.02), (0.045, top.z + 0.12), (0.02, top.z + 0.18)], BRASS, c=(top.x, top.y, 0), n=10)
    crystal(top + V(0, 0, 0.12), (0, 0, 1), 0.34, 0.022, BOLT, 4)
    for s in (-1, 1):
        crystal(pts[8] + V(s * 0.22, 0, 0.0), (s, 0, 0.8), 0.2, 0.03, BOLT_V, 4)
    ball((0, 0.28, 0.5), (0.22, 0.2, 0.12), STONE, 2)


# ------------------------------------------------------------------ D: SKYRAY, floating storm manta
def skyray():
    P("Body")
    z0 = 1.25
    ball((0, 0, z0), (0.5, 0.52, 0.12), SLATE, 3, jit=0.012)
    ball((0, -0.02, z0 - 0.07), (0.38, 0.42, 0.1), CREAM, 3)
    ball((0, -0.34, z0 + 0.02), (0.2, 0.2, 0.1), SLATE, 3)
    for s in (-1, 1):
        eye((s * 0.14, -0.5, z0 + 0.06), 0.05, BOLT, glow=True, slant=0.3)
        horn((s * 0.14, -0.5, z0 + 0.0), (s * 0.35, -1, -0.2), 0.34, 0.06, SLATE_L, bend=(s * 0.1, -0.2, 0.1), segs=5, n=6)
        for k in range(4):                                  # gill slits
            blade((s * (0.18 + k * 0.03), -0.12 + k * 0.0, z0 - 0.08), (s * 0.2, 0, -1), (0, 1, 0), 0.07, 0.014, BOLT_V, th=0.008)
    for k in range(3):
        crystal((0, -0.1 + k * 0.17, z0 + 0.12), (0, 0.1, 1), 0.2 - k * 0.02, 0.03, BOLT if k % 2 else BOLT_V, 4)
    for s in (-1, 1):
        P("Wing", s)
        root = V(s * 0.3, -0.18, z0 + 0.02)
        tips = [V(s * 1.45, -0.3, z0 + 0.22), V(s * 1.55, 0.1, z0 + 0.08), V(s * 1.28, 0.5, z0 - 0.06), V(s * 0.6, 0.62, z0 - 0.1)]
        membrane(root, tips, VIOL, sag=0.1)
        membrane(root + V(0, 0, -0.012), [t + V(0, 0, -0.012) for t in tips], CLOAK_L, sag=0.1)
        for ti, t in enumerate(tips[:3]):
            limb([root, root.lerp(t, 0.5) + V(0, 0, 0.1), t], [0.05, 0.035, 0.012], SLATE_D, n=6)
            crystal(t, (s * 1, 0.1 * (ti - 1), 0.2), 0.14, 0.02, BOLT, 4)
        for k in range(5):
            tube([root + V(s * 0.1 * k, 0.0, 0.0), root.lerp(tips[1], 0.2 + 0.15 * k) + V(0, 0.0, 0.02)], [0.008, 0.006], BOLT, n=4)
    P("Tail")
    limb([(0, 0.46, z0 - 0.02), (0, 0.9, z0 - 0.1), (0, 1.3, z0 - 0.02), (0, 1.62, z0 + 0.16)], [0.07, 0.05, 0.03, 0.012], SLATE_D, n=7)
    for i, (y, z) in enumerate(((0.8, z0 - 0.08), (1.0, z0 - 0.09), (1.2, z0 - 0.05))):
        crystal((0, y, z + 0.03), (0, 0, 1), 0.12, 0.022, BOLT_V, 4)
        ring_on((0, y, z), 0.05, 0.01, BRASS, (0, 1, 0), m=4)
    crystal((0, 1.62, z0 + 0.16), (0, 0.3, 1), 0.3, 0.024, BOLT, 4)
    P("Body")
    for k in range(7):                                      # little cloud puffs hanging below
        a = TAU * k / 7
        ball((math.cos(a) * 0.3, math.sin(a) * 0.3 + 0.05, 0.9 + 0.04 * (k % 2)), (0.16, 0.14, 0.08), SLATE_L if k % 2 else SLATE, 2, jit=0.02)
    for k in range(3):
        torus((0, 0.02, 0.88), 0.42 + k * 0.1, 0.01, BOLT, normal=(0, 0, 1), n=32, m=4, arc=0.14, start=k * 2.1)


# ------------------------------------------------------------------ E: TEMPEST STAG, conductor-antler stag
def antler(s, base, sc_=1.0):
    pts = [base, base + V(s * 0.12, -0.04, 0.22) * sc_, base + V(s * 0.3, -0.12, 0.42) * sc_, base + V(s * 0.46, -0.28, 0.6) * sc_, base + V(s * 0.52, -0.46, 0.8) * sc_]
    limb(pts, [0.045, 0.04, 0.034, 0.026, 0.012], CREAM, n=6)
    for i in range(1, 5):
        ring_on(pts[i], 0.045 * (1 - i * 0.12), 0.01, BRASS, pts[i] - pts[i - 1], m=4)
    for i in (1, 2, 3):
        d = V(s * 0.5, 0.1 * (i - 2), 1)
        horn(pts[i], d, 0.3 * sc_ * (1 - i * 0.1), 0.026, CREAM, bend=(s * 0.06, -0.06, 0.04), segs=4, n=5)
        crystal(pts[i] + d.normalized() * 0.3 * sc_ * (1 - i * 0.1) + V(s * 0.06, -0.06, 0.04), d, 0.1, 0.016, BOLT, 4)
    crystal(pts[4], (s * 0.3, -0.5, 1), 0.16, 0.018, BOLT, 4)
    return pts


def stag():
    P("Body")
    limb([(0, -0.35, 1.0), (0, 0.0, 1.0), (0, 0.4, 0.94)], [(0.2, 0.24), (0.23, 0.25), (0.19, 0.22)], SLATE_D, n=10)
    ball((0, -0.36, 0.98), (0.22, 0.24, 0.26), SLATE_D, 3)
    ball((0, 0.4, 0.94), (0.2, 0.22, 0.22), SLATE_D, 3)
    for s in (-1, 1):                                       # broken marble column plates + violet rune lines
        for k in range(3):
            blade((s * 0.2, -0.32 + k * 0.28, 1.1 - k * 0.02), (s * 0.7, 0.0, 0.55), (0, 1, 0), 0.26, 0.11, MARBLE if k % 2 == 0 else STONE_L, th=0.04)
        limb([(s * 0.23, -0.3, 0.95), (s * 0.26, -0.05, 0.88), (s * 0.24, 0.2, 0.92), (s * 0.2, 0.38, 0.86)], [0.012, 0.014, 0.014, 0.01], BOLT_V, n=4)
    for k in range(6):                                      # cream chest mane
        blade((0, -0.46, 0.96 - k * 0.04), (0, -0.4, -0.7), (1, 0, 0), 0.2, 0.06, CREAM, th=0.01, curl=((k % 2) * 0.05, 0, 0))
    limb([(0, -0.38, 1.08), (0, -0.52, 1.3), (0, -0.62, 1.52)], [0.14, 0.11, 0.09], SLATE_D, n=9)
    for k in range(5):
        blade((0, -0.42 - k * 0.06, 1.2 + k * 0.08), (0, 0.4, 0.7), (1, 0, 0), 0.2, 0.07, VIOL, th=0.012)    # nape crest
    P("Head")
    ball((0, -0.68, 1.58), (0.11, 0.16, 0.12), SLATE_D, 3)
    limb([(0, -0.74, 1.56), (0, -0.92, 1.5)], [(0.08, 0.07), (0.04, 0.035)], SLATE, n=8)
    ball((0, -0.93, 1.5), 0.035, IRON, 1)
    for s in (-1, 1):
        eye((s * 0.085, -0.76, 1.62), 0.05, BOLT, glow=True, slant=0.3)
        blade((s * 0.08, -0.62, 1.64), (s * 0.9, 0.3, 0.3), (0, 0, 1), 0.22, 0.07, SLATE_D, th=0.012)
        a = antler(s, V(s * 0.06, -0.62, 1.68), 1.0)
        tube([V(s * 0.06, -0.6, 1.66), V(s * 0.06, -0.58, 1.7)], [0.04, 0.04], BRASS_D, n=6)
    torus((0, -0.5, 2.1), 0.5, 0.012, BOLT, normal=(0, 1, 0), n=30, m=4, arc=0.22, start=1.25)    # arc between antlers
    P("Body")
    for fy, hind in ((-0.3, False), (0.34, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.17, fy, 0.86)
            pts = [hip, V(s * 0.18, fy + (-0.1 if hind else 0.02), 0.52), V(s * 0.18, fy + (0.1 if hind else -0.01), 0.24), V(s * 0.18, fy - 0.01, 0.06)]
            limb(pts, [0.09, 0.055, 0.04, 0.045], SLATE_D, n=7)
            ball(pts[-1] + V(0, -0.015, -0.02), (0.05, 0.07, 0.04), IRON, 2)
            ring_on(pts[2], 0.05, 0.013, BRASS, (0, 0, 1))
            blade(pts[1] + V(s * 0.04, 0, 0.02), (s * 0.4, 0, 1), (0, 1, 0), 0.2, 0.05, MARBLE, th=0.02)
    P("Tail")
    for k in range(4):
        ball((0, 0.52 + k * 0.05, 1.04 - k * 0.05), 0.07 - k * 0.008, SLATE_L if k % 2 else CREAM, 1, jit=0.01)
    crystal((0, 0.68, 0.9), (0, 0.5, 0.2), 0.18, 0.022, BOLT_V, 4)


# ------------------------------------------------------------------ F: ORRERY EYE, floating eye inside gimbal rings
def orrery():
    P("Body")
    lathe([(0.3, 0.0), (0.26, 0.1), (0.16, 0.2), (0.12, 0.3)], STONE_D, c=(0, 0, 0), n=8, jit=0.02)       # broken pedestal stub
    for k in range(4):
        a = TAU * k / 4 + 0.4
        ball((math.cos(a) * 0.34, math.sin(a) * 0.3, 0.06), R.uniform(0.07, 0.11), STONE if k % 2 else STONE_L, 1, jit=0.02)
    zc = 1.3
    P("Eye")
    ball((0, 0, zc), 0.34, CREAM, 3)
    ball((0, -0.2, zc), (0.2, 0.16, 0.2), VIOL, 3)
    ball((0, -0.3, zc), (0.1, 0.08, 0.1), BOLT, 2)
    ball((0, -0.37, zc), (0.06, 0.05, 0.075), INK, 2)
    ball((0.05, -0.4, zc + 0.05), 0.016, WHITE, 1)
    for k in range(8):                                      # veins
        a = TAU * k / 8
        limb([(math.cos(a) * 0.1, -0.29, zc + math.sin(a) * 0.1), (math.cos(a) * 0.2, -0.27, zc + math.sin(a) * 0.2), (math.cos(a) * 0.3, -0.12, zc + math.sin(a) * 0.3)],
             [0.008, 0.007, 0.005], BOLT_V, n=4)
    P("Ring", 0)
    torus((0, 0, zc), 0.62, 0.035, BRASS, normal=(0, 1, 0), n=48, m=6)
    P("Ring", 1)
    torus((0, 0, zc), 0.8, 0.03, BRASS_D, normal=(0.6, 0.0, 0.8), n=48, m=6)
    P("Ring", -1)
    torus((0, 0, zc), 0.98, 0.026, COPPER, normal=(1, 0.2, 0), n=56, m=6)
    for rr, nrm, mt, pn_ in ((0.62, V(0, 1, 0), BRASS, "Ring"), (0.8, V(0.6, 0, 0.8), BRASS_D, "RingR"), (0.98, V(1, 0.2, 0), COPPER, "RingL")):
        CUR["part"] = pn_
        a, b = _basis(nrm)
        for k in range(10):                                 # rune notches around each ring
            t = TAU * k / 10
            p = V(0, 0, zc) + (a * math.cos(t) + b * math.sin(t)) * rr
            blade(p, (a * math.cos(t) + b * math.sin(t)), nrm.cross(a * math.cos(t) + b * math.sin(t)), 0.1, 0.03, BOLT if k % 3 == 0 else mt, th=0.012)
        t = 1.0
        ball(V(0, 0, zc) + (a * math.cos(t) + b * math.sin(t)) * rr, 0.07, [BOLT, BOLT_V, CREAM][int(rr * 10) % 3], 2)    # orbiting marker
    P("Body")
    for k in range(3):                                      # axle posts
        a = TAU * k / 3 + 0.3
        tube([V(math.cos(a) * 0.62, math.sin(a) * 0.62, zc), V(math.cos(a) * 0.34, math.sin(a) * 0.34, zc)], [0.02, 0.02], BRASS_D, n=5)
    P("Tent")
    for k in range(8):                                      # cable tentacles hanging underneath
        a = TAU * k / 8
        base = V(math.cos(a) * 0.2, math.sin(a) * 0.2, zc - 0.28)
        pts = [base, base + V(math.cos(a) * 0.18, math.sin(a) * 0.18, -0.25), base + V(math.cos(a) * 0.3 + math.sin(a) * 0.1, math.sin(a) * 0.3 - math.cos(a) * 0.1, -0.5),
               base + V(math.cos(a) * 0.34, math.sin(a) * 0.34, -0.75 + 0.12 * (k % 2))]
        limb(pts, [0.035, 0.03, 0.025, 0.02], IRON if k % 2 else CLOAK, n=6)
        ring_on(pts[1], 0.04, 0.01, BRASS, pts[1] - pts[0], m=4)
        horn(pts[3], (math.cos(a) * 0.2, math.sin(a) * 0.2, -1), 0.09, 0.03, BRASS, segs=2, n=5)
        crystal(pts[3] + V(0, 0, -0.08), (0, 0, -1), 0.1, 0.014, BOLT, 4)
    P("Body")
    limb([(0, 0, zc + 0.3), (0, 0, zc + 0.55)], [0.03, 0.02], BRASS_D, n=6)           # crown antenna
    crystal((0, 0, zc + 0.52), (0, 0, 1), 0.4, 0.03, BOLT, 4)
    for k in range(3):
        torus((0, 0, zc + 0.5), 0.14 + k * 0.05, 0.008, BOLT, normal=(0, 0, 1), n=24, m=4, arc=0.3, start=k * 2.1)


LINE = [
    (cogfang, "A_Cogfang", -8.5, 4.0, 22, "COGFANG", "Broken Causeway"),
    (wraith, "B_Wraith", -5.1, 4.0, 14, "RAIN WRAITH", "Broken Causeway"),
    (crab, "C_Crab", -1.7, 4.0, 18, "BELFRY CRAB", "Shattered Plaza"),
    (skyray, "D_Skyray", 1.7, 4.0, -18, "SKYRAY", "Shattered Plaza"),
    (stag, "E_Stag", 5.1, 4.0, -24, "TEMPEST STAG", "Eye of the Storm"),
    (orrery, "F_Orrery", 8.5, 4.0, -12, "ORRERY EYE", "Eye of the Storm"),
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
OUT = os.path.join(REPO, "Assets", "Blender", "Floor6Rework", "v5")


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
print("F6 v5 built:", len(sc.objects), "objects")
