"""
Aetherspire Online - LUSH STYLIZED prop kit (user 2026-12-01 picked style "1 Lush Stylized" from tree_styles.py).

Look: dense foliage built from many small leaf CARDS (not round meshes) clustered on visible twigs. Dark cards deep
inside hide the gaps; bigger, lighter cards on the outside break the silhouette; colour = height in the crown +
how much the leaf faces up/out (sun). The same idea is applied to every plant prop: bushes, flowers, ferns, grass,
vines; mushrooms get the same level of detail (lathed caps with gills, rim ripple, glowing spots, leafy bases).

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/lush_kit.py", encoding="utf-8").read())
Builds scene "LushKit": every prop in a grid (props = collections "LK_<Name>", one object per colour,
origin = ground centre). Units metres (Roblox x2.85). Budget: trees ~5-6k tris, small props < 2k.
Set LUSH_KIT_ONLY = True before exec() to load only the helpers.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")


def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


PAL = {
    "bark": hexc("6B4A33"), "barkDark": hexc("4A3426"), "barkPine": hexc("5A3E2C"),
    "leafDeep": hexc("2F6B33"), "leafDark": hexc("3F7A3A"), "leaf": hexc("5E9E45"), "leafLight": hexc("8CC152"),
    "leafSun": hexc("B5DE6A"),
    "pineDeep": hexc("1E4A35"), "pineDark": hexc("24563F"), "pine": hexc("2F6E4F"), "pineLight": hexc("4F8F62"),
    "blossomDeep": hexc("B85C82"), "blossomDark": hexc("D9799F"), "blossom": hexc("F2A7C3"), "blossomLight": hexc("FBD3E2"),
    "flowerWhite": hexc("F7F3EA"), "flowerBlue": hexc("7FA8F0"), "flowerPink": hexc("F27FA0"), "flowerYellow": hexc("FFD45A"),
    "flowerCenter": hexc("FFC93C"), "lavender": hexc("9B7FE0"),
    "stem": hexc("EDE2CC"), "gill": hexc("C9B99C"), "capRed": hexc("D9573E"), "capRedDark": hexc("A8402E"),
    "capPurple": hexc("8A5BC2"), "capPurpleDark": hexc("663F96"), "capPurpleLight": hexc("B58FE6"),
    "twisted": hexc("6E6A7C"), "twistedDark": hexc("4F4B5C"),
    "sporeDeep": hexc("3B315F"), "sporeDark": hexc("54477F"), "spore": hexc("7A6BA8"), "sporeLight": hexc("9D8FCC"),
    "sporeSun": hexc("C2B5EA"),
    "wingL": hexc("F4F1EA"), "wingR": hexc("F4F1EA"), "butterflyBody": hexc("2A2420"),
    "wood": hexc("A8643A"), "woodRing": hexc("C9935E"),
    "stoneLight": hexc("BDB8C6"), "stone": hexc("A9A3B0"), "stoneMid": hexc("8F8A9B"), "stoneDark": hexc("7C7688"),
    "mossDark": hexc("4E7F38"), "mossLight": hexc("8FC45A"),
    "bell": hexc("9DB3F5"), "cattail": hexc("6B4A33"), "reed": hexc("9CB85A"), "clover": hexc("4F9A48"),
    "capTeal": hexc("3FA7B5"), "capTealDark": hexc("2B7C88"), "capTealLight": hexc("7FD3DA"), "capRedLight": hexc("F08A6E"), "sporeGlow": hexc("8BFFE0"), "moss": hexc("6FA34A"),
}
GLOW = {"sporeGlow"}


def material(name):
    key = "LK_" + name
    m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(PAL[name]), 1)
    b.inputs["Roughness"].default_value = 0.85
    if name in GLOW:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*lin(PAL[name]), 1)
                break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = 2.5
    m.diffuse_color = (*lin(PAL[name]), 1)
    return m


class Acc:
    """geometry per colour -> one object per colour inside the prop's collection"""

    def __init__(self, name):
        self.name, self.acc = name, {}

    def add(self, col, bm):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.acc.setdefault(col, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def finish(self, coll):
        tris = 0
        for col, bm in self.acc.items():
            me = bpy.data.meshes.new(f"{self.name}_{col}")
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(f"{self.name}_{col}", me)
            coll.objects.link(ob)
            ob.data.materials.append(material(col))
            for p in ob.data.polygons:
                p.use_smooth = False
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
        self.acc = {}
        return tris


# ---------------------------------------------------------------- geometry helpers
def frame(n):
    n = Vector(n).normalized()
    x = n.cross(Vector((0, 0, 1)))
    if x.length < 1e-3:
        x = Vector((1, 0, 0))
    x.normalize()
    return x, n.cross(x), n


def tube(acc, col, pts, radii, sides=6):
    bm = bmesh.new()
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        x, y, _ = frame(d)
        rings.append([bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * r)
                      for a in [k * math.tau / sides for k in range(sides)]])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1])
    for k in range(sides):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], tip))
    acc.add(col, bm)


def curve(a, b, bend, n=4):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2 + Vector(bend)
    return [((1 - t) ** 2) * a + 2 * (1 - t) * t * mid + (t ** 2) * b for t in [i / n for i in range(n + 1)]]


SHAPES = {  # leaf outlines (u across, v along), v from stem (-0.5) to tip (+0.55)
    "broad": [(0, -0.5), (0.26, -0.05), (0, 0.55), (-0.26, -0.05)],
    "narrow": [(0, -0.5), (0.13, 0.0), (0, 0.6), (-0.13, 0.0)],
    "petal": [(0, -0.5), (0.3, 0.1), (0, 0.5), (-0.3, 0.1)],
    "blade": [(-0.06, -0.5), (0.06, -0.5), (0, 0.6)],
}


def card(acc, col, c, normal, size, twist=0.0, shape="broad", cup=0.25, along=None):
    """double-sided leaf card (4-5 tris). `along` = direction the leaf points (else random twist)"""
    x, y, n = frame(normal)
    if along is not None:
        y = (Vector(along) - n * Vector(along).dot(n)).normalized()
        x = y.cross(n)
    else:
        rot = Matrix.Rotation(twist, 3, n)
        x, y = rot @ x, rot @ y
    bm = bmesh.new()
    pts = SHAPES[shape]
    vs = [bm.verts.new(Vector(c) + (x * u + y * v) * size + n * (abs(u) * size * cup)) for u, v in pts]
    bm.faces.new(vs)
    back = [bm.verts.new(v.co - n * 0.003) for v in vs]
    bm.faces.new(list(reversed(back)))
    acc.add(col, bm)


def shade(h, out, ramp):
    """ramp = 5 colours deep..sun; h = height 0..1 in the crown, out = 0..1 facing up/out"""
    k = 0.55 * h + 0.45 * out + random.uniform(-0.12, 0.12)
    return ramp[4] if k > 0.8 else ramp[3] if k > 0.57 else ramp[2] if k > 0.32 else ramp[1]


MOSS = ("mossDark", "mossDark", "moss", "mossLight", "leafSun")
GREEN = ("leafDeep", "leafDark", "leaf", "leafLight", "leafSun")
PINE = ("pineDeep", "pineDeep", "pineDark", "pine", "pineLight")
SPORE = ("sporeDeep", "sporeDark", "spore", "sporeLight", "sporeSun")
PINK = ("blossomDeep", "blossomDeep", "blossomDark", "blossom", "blossomLight")


def foliage(acc, rng, centre, radius, count, size, ramp, zlo, zhi, shape="broad", squash=0.85, twig_col="barkDark",
            twigs=4, along_out=False):
    """THE lush cluster: twigs fanning out + cards (deep core, lit shell) around `centre`"""
    centre = Vector(centre)
    for k in range(twigs):
        td = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.8))).normalized()
        tube(acc, twig_col, [centre - td * 0.1, centre + td * radius * 0.45, centre + td * radius * 0.75],
             [0.03, 0.02, 0.01], sides=4)
    for k in range(count):
        u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * squash)).normalized()
        depth = rng.uniform(0.0, 1.0) ** 0.6
        r = radius * (0.35 + 0.65 * depth)
        c = centre + u * r
        if c.z < zlo - 0.1:
            continue
        h = (c.z - zlo) / max(0.1, zhi - zlo)
        out = max(0.0, u.z * 0.5 + 0.5) * depth
        col = shade(h, out, ramp) if depth > 0.45 else ramp[0]
        nrm = (u * 0.8 + Vector((0, 0, 0.7))).normalized()
        sz = size * rng.uniform(0.75, 1.15) * (0.8 + 0.3 * depth)
        if along_out:
            card(acc, col, c, nrm, sz, shape=shape, along=(u + Vector((0, 0, -0.3))).normalized())
        else:
            card(acc, col, c, nrm, sz, rng.uniform(0, math.tau), shape=shape)


# ---------------------------------------------------------------- trees
def broadleaf(acc, rng, H=2.0, crown=1.5, limbs=3, subs=2, base_r=0.2, leaves=90, leaf=0.36, ramp=GREEN,
              bark="bark", lean=(0.08, 0.05)):
    trunk = curve((0, 0, -0.1), (lean[0], lean[1], H), (0.12, -0.05, 0), 5)
    tube(acc, bark, trunk, [base_r * 1.35, base_r * 1.05, base_r * 0.95, base_r * 0.85, base_r * 0.8, base_r * 0.72], sides=7)
    for i in range(5):  # flared roots
        a = i * math.tau / 5 + rng.uniform(-0.3, 0.3)
        tube(acc, "barkDark" if i % 2 else bark,
             curve((0, 0, 0.35), (math.cos(a) * base_r * 3.8, math.sin(a) * base_r * 3.8, -0.04), (0, 0, 0.15), 3),
             [base_r * 0.55, base_r * 0.4, base_r * 0.25, base_r * 0.12], sides=5)
    fork = trunk[-1]
    tips = []
    for i in range(limbs):
        a = i * math.tau / limbs + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        end = fork + out * crown * 0.85 + Vector((0, 0, crown * 0.75))
        limb = curve(fork - Vector((0, 0, 0.15)), end, out * 0.1 + Vector((0, 0, -0.25)), 4)
        tube(acc, bark, limb, [base_r * 0.72, base_r * 0.6, base_r * 0.48, base_r * 0.36, base_r * 0.24])
        tips.append((end, (end - fork).normalized()))
        for j in range(subs):
            p0 = limb[2 + j % 2]
            sa = a + (1 if j % 2 else -1) * rng.uniform(0.7, 1.1)
            sd = Vector((math.cos(sa), math.sin(sa), rng.uniform(0.5, 0.9))).normalized()
            p1 = p0 + sd * crown * rng.uniform(0.5, 0.7)
            tube(acc, bark, curve(p0, p1, (0, 0, -0.08), 3), [base_r * 0.3, base_r * 0.22, base_r * 0.15, base_r * 0.09], sides=5)
            tips.append((p1, sd))
    top = fork + Vector((0.1, -0.05, crown * 1.05))
    tube(acc, bark, curve(fork, top, (0.05, 0, 0), 3), [base_r * 0.6, base_r * 0.45, base_r * 0.3, base_r * 0.15])
    tips.append((top, Vector((0, 0, 1))))
    zhi = max(t[0].z for t in tips) + crown * 0.45
    for tip, d in tips:
        foliage(acc, rng, tip + d * 0.25, crown * 0.52, leaves, leaf, ramp, fork.z, zhi)
    return tips


def pine(acc, rng, H=4.4, tiers=7, r0=1.75):
    tube(acc, "barkPine", curve((0, 0, -0.1), (0.02, 0, H), (0.05, 0, 0), 4), [0.2, 0.17, 0.13, 0.08, 0.03], sides=6)
    for i in range(4):
        a = i * math.tau / 4 + 0.4
        tube(acc, "barkDark", curve((0, 0, 0.3), (math.cos(a) * 0.55, math.sin(a) * 0.55, -0.04), (0, 0, 0.1), 3),
             [0.1, 0.07, 0.04, 0.02], sides=4)
    for t in range(tiers):
        z = 1.0 + t * (H - 1.3) / tiers
        r = r0 * (1 - t / (tiers + 0.6))
        n = 5 + (tiers - t) // 2
        for k in range(n):
            a = k * math.tau / n + t * 0.5 + rng.uniform(-0.2, 0.2)
            d = Vector((math.cos(a), math.sin(a), -0.25)).normalized()
            p0 = Vector((0, 0, z))
            p1 = p0 + d * r
            tube(acc, "barkPine", [p0, p0.lerp(p1, 0.6), p1], [0.05, 0.03, 0.012], sides=4)
            # needle sprays: narrow cards along the branch, drooping, pointing outward
            for j in range(30):
                f = rng.uniform(0.1, 1.05)
                c = p0.lerp(p1, f) + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(-0.05, 0.12)))
                h = (z - 1.0) / (H - 1.0)
                col = shade(h, f, PINE) if f > 0.35 else "pineDeep"
                side = d.cross(Vector((0, 0, 1))).normalized() * rng.choice((-1, 1))
                card(acc, col, c, Vector((0, 0, 1)) + side * 0.4, rng.uniform(0.42, 0.58), shape="narrow",
                     along=(d + side * 0.6 + Vector((0, 0, -0.35))).normalized(), cup=0.1)
    foliage(acc, rng, (0, 0, H - 0.1), 0.45, 60, 0.4, PINE, H - 0.9, H + 0.3, shape="narrow", twigs=0)


# ---------------------------------------------------------------- small plants
def bush(acc, rng, r=0.9, flowers=None, leaves=150):
    for k in range(5):  # woody stems from the ground
        a = k * math.tau / 5 + rng.uniform(-0.3, 0.3)
        tube(acc, "barkDark", curve((0, 0, -0.05), (math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, r * 0.8), (0, 0, 0.1), 3),
             [0.05, 0.035, 0.02, 0.01], sides=4)
    foliage(acc, rng, (0, 0, r * 0.62), r, leaves, 0.3, GREEN, 0.0, r * 1.5, squash=0.75, twigs=0)
    if flowers:
        for k in range(int(leaves * 0.22)):
            u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.8 + 0.2)).normalized()
            c = Vector((0, 0, r * 0.62)) + Vector((u.x * r, u.y * r, u.z * r * 0.75)) * 1.02
            flower(acc, rng, c, u, rng.uniform(0.09, 0.12), flowers[k % len(flowers)])


def flower(acc, rng, c, normal, s, col):
    x, y, n = frame(normal)
    for i in range(5):
        a = i * math.tau / 5 + rng.uniform(-0.1, 0.1)
        d = x * math.cos(a) + y * math.sin(a)
        card(acc, col, Vector(c) + d * s * 0.55 + n * 0.01, n + d * 0.35, s * 1.1, shape="petal", along=d, cup=0.3)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s * 0.28)
    bmesh.ops.translate(bm, vec=Vector(c) + n * s * 0.12, verts=bm.verts)
    acc.add("flowerCenter", bm)


def flower_patch(acc, rng, cols, n=9, rad=0.7):
    for k in range(int(n * 2.2)):  # leaf rosettes
        a, d = rng.uniform(0, math.tau), rad * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0.04))
        b = rng.uniform(0, math.tau)
        card(acc, rng.choice(("leaf", "leafLight", "leafDark")), p + Vector((math.cos(b), math.sin(b), 0)) * 0.1,
             Vector((0, 0, 1)), rng.uniform(0.2, 0.3), along=(math.cos(b), math.sin(b), 0.35), shape="narrow")
    for k in range(n):
        a, d = rng.uniform(0, math.tau), rad * 0.85 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = rng.uniform(0.3, 0.55)
        top = base + Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), h))
        tube(acc, "leafDark", [base, base.lerp(top, 0.5) + Vector((0.02, 0, 0)), top], [0.018, 0.014, 0.01], sides=4)
        card(acc, "leaf", base.lerp(top, 0.45), Vector((0.3, 0.2, 1)), 0.13, rng.uniform(0, math.tau), shape="narrow")
        flower(acc, rng, top, Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1)), rng.uniform(0.08, 0.11), cols[k % len(cols)])


def fern(acc, rng, fronds=9, L=0.95):
    for i in range(fronds):
        a = i * math.tau / fronds + rng.uniform(-0.2, 0.2)
        out = Vector((math.cos(a), math.sin(a), 0))
        ln = L * rng.uniform(0.8, 1.1)
        pts = [Vector((0, 0, 0.03)) + out * ln * t + Vector((0, 0, math.sin(t * math.pi * 0.85) * ln * 0.55 - t * t * 0.15)) for t in
               [k / 8 for k in range(9)]]
        tube(acc, "leafDark", pts[:5] + [pts[8]], [0.018, 0.016, 0.014, 0.012, 0.01, 0.005], sides=4)
        side = out.cross(Vector((0, 0, 1))).normalized()
        for k in range(1, 9):
            p = pts[k]
            s = 0.2 * (1 - k / 10) + 0.06
            for sgn in (-1, 1):
                col = "leafLight" if k > 5 else ("leaf" if k > 2 else "leafDark")
                card(acc, col, p + side * sgn * s * 0.45, Vector((0, 0, 1)) + side * sgn * 0.2, s,
                     along=(side * sgn + out * 0.5).normalized(), shape="narrow", cup=0.15)


def grass(acc, rng, n=46, rad=0.55):
    for k in range(n):
        a, d = rng.uniform(0, math.tau), rad * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = rng.uniform(0.35, 0.75)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.1, 0.35)
        col = "leafLight" if h > 0.6 else rng.choice(("leaf", "leafLight", "leafDark"))
        card(acc, col, p + Vector((0, 0, h * 0.5)) + lean * h * 0.5, lean.cross(Vector((0, 0, 1))) + Vector((0.01, 0, 0)),
             h, shape="blade", along=(lean + Vector((0, 0, 1))).normalized(), cup=0.0)


# ---------------------------------------------------------------- mushrooms
def lathe(acc, col, profile, segs=14, wobble=None, ripple=0.0, lobes=7):
    """profile = [(r, z)] bottom->top; ripple = wavy rim amplitude on the outer rings"""
    bm = bmesh.new()
    rings = []
    for i, (r, z) in enumerate(profile):
        ring = []
        for k in range(segs):
            a = k * math.tau / segs
            rr = r * (1 + ripple * math.sin(a * lobes) * (1 if r > 0.6 * max(p[0] for p in profile) else 0))
            zz = z + (ripple * 0.5 * math.cos(a * lobes) * r if r > 0.6 * max(p[0] for p in profile) else 0)
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, zz)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return bm


def mushroom(acc, rng, h, r, cap, capDark, at=(0, 0, 0), bend=0.0, spots=7, base=True, light=None):
    at = Vector(at)
    tilt = Matrix.Translation(at) @ Matrix.Rotation(bend, 4, "Y")
    stem = lathe(acc, "stem", [(r * 0.26, 0), (r * 0.3, h * 0.08), (r * 0.22, h * 0.5), (r * 0.2, h * 0.92), (r * 0.24, h)], segs=10)
    bmesh.ops.transform(stem, matrix=tilt, verts=stem.verts)
    acc.add("stem", stem)
    ringskirt = lathe(acc, "stem", [(r * 0.2, h * 0.68), (r * 0.36, h * 0.62), (r * 0.34, h * 0.6)], segs=10, ripple=0.08, lobes=5)
    bmesh.ops.transform(ringskirt, matrix=tilt, verts=ringskirt.verts)
    acc.add("stem", ringskirt)
    # gills: radial fins under the cap
    g = bmesh.new()
    for k in range(18):
        a = k * math.tau / 18
        d = Vector((math.cos(a), math.sin(a), 0))
        v = [g.verts.new(d * r * 0.22 + Vector((0, 0, h - 0.02))), g.verts.new(d * r * 0.92 + Vector((0, 0, h + r * 0.05))),
             g.verts.new(d * r * 0.92 + Vector((0, 0, h + r * 0.13))), g.verts.new(d * r * 0.22 + Vector((0, 0, h + r * 0.1)))]
        g.faces.new(v)
        g.faces.new(list(reversed([g.verts.new(x.co + d.cross(Vector((0, 0, 1))) * 0.004) for x in v])))
    bmesh.ops.transform(g, matrix=tilt, verts=g.verts)
    acc.add("gill", g)
    # cap: dome + darker rim band, wavy edge
    top = lathe(acc, cap, [(r * 0.98, h + r * 0.14), (r * 0.9, h + r * 0.32), (r * 0.7, h + r * 0.5), (r * 0.4, h + r * 0.62),
                           (r * 0.05, h + r * 0.66)], segs=16, ripple=0.05)
    rim = lathe(acc, capDark, [(r * 0.86, h + r * 0.1), (r * 1.02, h + r * 0.08), (r * 0.98, h + r * 0.14)], segs=16, ripple=0.05)
    for b, col in ((top, cap), (rim, capDark)):
        bmesh.ops.transform(b, matrix=tilt, verts=b.verts)
        acc.add(col, b)
    if light:  # sunlit crown of the cap (lighter band on top) -> reads as a rounded, lit cap from above
        hl = lathe(acc, light, [(r * 0.62, h + r * 0.53), (r * 0.42, h + r * 0.635), (r * 0.06, h + r * 0.675)], segs=16)
        bmesh.ops.transform(hl, matrix=tilt, verts=hl.verts)
        acc.add(light, hl)
    for i in range(spots):
        a = rng.uniform(0, math.tau)
        f = rng.uniform(0.2, 0.85)
        z = h + r * (0.66 - 0.5 * f * f)
        p = tilt @ Vector((math.cos(a) * r * f * 0.95, math.sin(a) * r * f * 0.95, z + 0.01))
        s = bmesh.new()
        bmesh.ops.create_icosphere(s, subdivisions=1, radius=r * rng.uniform(0.07, 0.13))
        bmesh.ops.scale(s, vec=(1, 1, 0.45), verts=s.verts)
        bmesh.ops.translate(s, vec=p, verts=s.verts)
        acc.add("sporeGlow", s)
    if base:  # leafy / grassy base + a few baby mushrooms
        for k in range(3):
            a = rng.uniform(0, math.tau)
            p = at + Vector((math.cos(a), math.sin(a), 0)) * r * rng.uniform(0.55, 0.85)
            mushroom(acc, rng, h * rng.uniform(0.12, 0.2), r * rng.uniform(0.15, 0.22), cap, capDark, at=p,
                     bend=rng.uniform(-0.3, 0.3), spots=2, base=False)
        grass(acc, rng, 20, r * 0.8)
        for k in range(22):
            a = rng.uniform(0, math.tau)
            p = at + Vector((math.cos(a), math.sin(a), 0)) * r * rng.uniform(0.3, 0.6) + Vector((0, 0, 0.03))
            card(acc, rng.choice(("leaf", "leafDark", "moss")), p, Vector((0, 0, 1)), rng.uniform(0.18, 0.28),
                 along=(math.cos(a), math.sin(a), 0.5), shape="narrow")


def shroom_cluster(acc, rng):
    for i in range(7):
        a, d = rng.uniform(0, math.tau), rng.uniform(0.05, 0.7)
        h, r = rng.uniform(0.35, 0.85), rng.uniform(0.2, 0.4)
        cap, dark = (("capTeal", "capTealDark") if i % 2 else ("capRed", "capRedDark"))
        mushroom(acc, rng, h, r, cap, dark, at=(math.cos(a) * d, math.sin(a) * d, 0), bend=rng.uniform(-0.25, 0.25),
                 spots=4, base=False, light="capTealLight" if i % 2 else "capRedLight")
    grass(acc, rng, 26, 0.8)
    fern(acc, rng, fronds=5, L=0.6)


# ---------------------------------------------------------------- vines
def vine_hang(acc, rng, span=2.4, strands=7):
    """a mossy branch with leafy vines hanging down (for ruins / arches / cliff edges)"""
    beam = curve((-span / 2, 0, 2.2), (span / 2, 0, 2.15), (0, 0, -0.15), 6)
    tube(acc, "bark", beam, [0.09] * len(beam), sides=6)
    for i in range(strands):
        x = -span / 2 + span * (i + 0.5) / strands + rng.uniform(-0.1, 0.1)
        top = Vector((x, 0, 2.15 - 0.15 * (1 - (2 * x / span) ** 2)))
        L = rng.uniform(1.0, 2.0)
        pts = [top + Vector((math.sin(t * 3 + i) * 0.08, math.cos(t * 2 + i) * 0.06, -L * t)) for t in [k / 6 for k in range(7)]]
        tube(acc, "leafDark", pts, [0.022 - 0.002 * k for k in range(7)], sides=4)
        for k in range(1, 7):
            for sgn in (-1, 1):
                p = pts[k] + Vector((sgn * 0.07, rng.uniform(-0.04, 0.04), 0))
                col = "leafLight" if k < 3 else ("leaf" if k < 5 else "leafDark")
                card(acc, col, p, Vector((rng.uniform(-0.3, 0.3), -1, 0.3)), rng.uniform(0.16, 0.22),
                     along=(sgn * 0.6, 0, -1), shape="broad")
    foliage(acc, rng, (0, 0, 2.25), 0.45, 40, 0.24, GREEN, 1.8, 2.6, twigs=0)


def ivy(acc, rng, w=2.0, h=2.2):
    """ivy sheet for walls: leaves facing -Y (outward), denser at the bottom, ragged top edge"""
    for k in range(5):
        x0 = -w / 2 + w * (k + 0.5) / 5
        pts = [Vector((x0 + math.sin(t * 5 + k) * 0.15, -0.02, h * t)) for t in [j / 6 for j in range(7)]]
        tube(acc, "barkDark", pts, [0.02] * 7, sides=4)
    for k in range(170):
        x = rng.uniform(-w / 2, w / 2)
        z = h * (rng.random() ** 1.6)
        hh = z / h
        col = "leafSun" if hh > 0.75 and rng.random() < 0.5 else ("leafLight" if hh > 0.5 else ("leaf" if hh > 0.2 else "leafDark"))
        card(acc, col, (x, -0.05 - rng.uniform(0, 0.06), z), Vector((rng.uniform(-0.3, 0.3), -1, rng.uniform(0, 0.5))),
             rng.uniform(0.16, 0.24), rng.uniform(0, math.tau), shape="broad")



# ---------------------------------------------------------------- Sporecap Hollow + butterflies
def twisted_tree(acc, rng):
    """crooked grey trunk spiralling up, gnarled limbs, purple spore-leaf foliage dotted with glowing spores"""
    pts = [Vector((0.25 * math.sin(t * 5.0), 0.25 * math.cos(t * 4.0), t * 2.7)) for t in [k / 7 for k in range(8)]]
    tube(acc, "twisted", pts, [0.34, 0.3, 0.27, 0.24, 0.21, 0.18, 0.15, 0.12], sides=7)
    for i in range(4):
        a = i * math.tau / 4 + 0.3
        tube(acc, "twistedDark", curve((0, 0, 0.3), (math.cos(a) * 0.95, math.sin(a) * 0.95, -0.04), (0, 0, 0.2), 3),
             [0.17, 0.12, 0.07, 0.03], sides=5)
    tips = []
    for i in range(5):
        a = i * math.tau / 5 + rng.uniform(-0.3, 0.3)
        p0 = pts[4 + i % 3]
        end = p0 + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, rng.uniform(0.3, 0.9)))
        tube(acc, "twisted", curve(p0, end, (0, 0, -0.35), 4), [0.13, 0.1, 0.07, 0.05, 0.03], sides=5)
        tips.append(end)
    tips.append(pts[-1] + Vector((0, 0, 0.2)))
    for t in tips:
        foliage(acc, rng, t, 0.6, 85, 0.3, SPORE, 1.8, 4.0, twig_col="twistedDark")
        for k in range(5):
            g = bmesh.new()
            bmesh.ops.create_icosphere(g, subdivisions=1, radius=rng.uniform(0.04, 0.07))
            u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            bmesh.ops.translate(g, vec=t + u * 0.62, verts=g.verts)
            acc.add("sporeGlow", g)


def spore_pod(acc, rng):
    stem = curve((0, 0, 0), (0.12, 0.05, 0.75), (0.08, -0.04, 0), 4)
    tube(acc, "sporeDark", stem, [0.07, 0.06, 0.05, 0.045, 0.04], sides=5)
    pod = lathe(acc, "capPurple", [(0.06, 0.7), (0.24, 0.82), (0.3, 1.0), (0.24, 1.2), (0.08, 1.32)], segs=10, ripple=0.05, lobes=5)
    bmesh.ops.translate(pod, vec=(0.12, 0.05, 0.02), verts=pod.verts)
    acc.add("capPurple", pod)
    g = bmesh.new()
    bmesh.ops.create_icosphere(g, subdivisions=1, radius=0.11)
    bmesh.ops.translate(g, vec=(0.12, 0.05, 1.38), verts=g.verts)
    acc.add("sporeGlow", g)
    for k in range(10):
        a = k * math.tau / 10 + rng.uniform(-0.2, 0.2)
        card(acc, rng.choice(("spore", "sporeLight", "sporeDark")), (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.06),
             (0, 0, 1), rng.uniform(0.28, 0.4), along=(math.cos(a), math.sin(a), 0.6), shape="narrow")


def butterfly(acc, rng):
    """flapping is done in game: wingL / wingR are separate objects hinged on the body axis (+Y = forward)"""
    tube(acc, "butterflyBody", [Vector((0, -0.07, 0)), Vector((0, 0.0, 0.004)), Vector((0, 0.07, 0))], [0.012, 0.016, 0.01], sides=4)
    for side, col in ((-1, "wingL"), (1, "wingR")):
        fore = [(0.0, 0.03), (0.07, 0.09), (0.12, 0.06), (0.1, 0.0), (0.01, -0.01)]
        hind = [(0.0, -0.0), (0.08, -0.02), (0.09, -0.07), (0.04, -0.09), (0.0, -0.04)]
        for outline in (fore, hind):
            bm = bmesh.new()
            vs = [bm.verts.new((side * u, v, 0.0)) for u, v in outline]
            bm.faces.new(vs)
            back = [bm.verts.new((side * u, v, -0.002)) for u, v in outline]
            bm.faces.new(list(reversed(back)))
            acc.add(col, bm)


# ---------------------------------------------------------------- wood + rocks (lush: moss carpets of cards)
def moss_carpet(acc, rng, pts_normals, size=0.2):
    """moss = many small upward cards lying on a surface (list of (point, normal))"""
    for p, n in pts_normals:
        col = rng.choice(MOSS[1:4]) if n.z > 0.6 else MOSS[1]
        card(acc, col, p + n * 0.02, n, size * rng.uniform(0.7, 1.2), rng.uniform(0, math.tau), shape="petal", cup=0.15)


def log_prop(acc, rng, L=2.6, r=0.32, moss=0.4, extras=True):
    pts = [Vector((-L / 2 + L * t, 0.05 * math.sin(t * 5), r)) for t in [k / 6 for k in range(7)]]
    tube(acc, "bark", pts, [r * (1 - 0.06 * k) for k in range(7)], sides=9)
    for end, rr in ((pts[0], r), (pts[-1], r * 0.64)):  # cut faces with growth rings
        d = Vector((-1 if end is pts[0] else 1, 0, 0))
        disc = bmesh.new()
        ring = [disc.verts.new(end + d * 0.01 + Vector((0, math.cos(a) * rr * 0.97, math.sin(a) * rr * 0.97)))
                for a in [k * math.tau / 9 for k in range(9)]]
        disc.faces.new(ring if d.x > 0 else list(reversed(ring)))
        acc.add("woodRing", disc)
    tube(acc, "barkDark", curve(pts[2], pts[2] + Vector((0.1, 0.15, r * 1.6)), (0, 0, 0), 3), [r * 0.25, r * 0.18, r * 0.11, r * 0.05], sides=5)
    spots = []
    for k in range(int(140 * moss)):
        t = rng.uniform(0.05, 0.95)
        a = rng.uniform(-1.1, 1.1)  # top half of the log
        c = Vector((-L / 2 + L * t, 0, r)) + Vector((0, math.sin(a), math.cos(a))) * r * (1 - 0.06 * t * 6)
        spots.append((c, Vector((0, math.sin(a), math.cos(a)))))
    moss_carpet(acc, rng, spots, 0.18)
    if extras:
        grass(acc, rng, 14, L * 0.45)
        for k in range(3):
            mushroom(acc, rng, 0.18, 0.11, "capRed", "capRedDark", at=(rng.uniform(-L / 2.5, L / 2.5), r * 1.05, 0),
                     bend=rng.uniform(-0.3, 0.3), spots=2, base=False, light="capRedLight")


def stump(acc, rng):
    tube(acc, "bark", [Vector((0, 0, -0.05)), Vector((0, 0, 0.3)), Vector((0, 0, 0.6))], [0.42, 0.38, 0.36], sides=10)
    disc = bmesh.new()
    ring = [disc.verts.new((math.cos(a) * 0.34, math.sin(a) * 0.34, 0.62)) for a in [k * math.tau / 10 for k in range(10)]]
    disc.faces.new(ring)
    acc.add("woodRing", disc)
    for i in range(5):
        a = i * math.tau / 5 + 0.3
        tube(acc, "barkDark", curve((0, 0, 0.25), (math.cos(a) * 0.8, math.sin(a) * 0.8, -0.04), (0, 0, 0.12), 3),
             [0.17, 0.12, 0.07, 0.03], sides=5)
    spots = []
    for k in range(40):
        a = rng.uniform(0, math.tau)
        z = rng.uniform(0.05, 0.55)
        spots.append((Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, z)), Vector((math.cos(a), math.sin(a), 0.4)).normalized()))
    moss_carpet(acc, rng, spots, 0.16)
    for k in range(4):
        mushroom(acc, rng, 0.2, 0.12, "capRed", "capRedDark", at=(rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0),
                 bend=rng.uniform(-0.3, 0.3), spots=2, base=False, light="capRedLight")
    fern(acc, rng, fronds=5, L=0.6)


def lush_rock(acc, rng, r, moss=0.5, spore=False):
    """faceted boulder (icosphere pushed in/out, bevelled), lit top / dark underside, moss carpet + base plants"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    pts = [Vector((v.co.x * r * rng.uniform(0.82, 1.06), v.co.y * r * 0.85 * rng.uniform(0.82, 1.06),
                   max(v.co.z * r * 0.68, -0.3 * r))) for v in bm.verts]
    bm.free()
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    lift = min(v.co.z for v in bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -lift - 0.05 * r), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.09 * r, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    dark = "stoneDark" if not spore else "twistedDark"
    groups = {}
    tops = []
    bm.faces.index_update()
    for f in bm.faces:
        n = f.normal
        col = ("stoneLight" if not spore else "stone") if n.z > 0.6 else (dark if n.z < -0.15 else ("stoneMid" if f.calc_area() < 0.03 * r * r else ("stone" if not spore else "twisted")))
        groups.setdefault(col, []).append(f.index)
        if n.z > 0.35:
            tops.append((f.calc_center_median(), n.copy(), f.calc_area()))
    for col, idx in groups.items():
        c = bm.copy()
        c.faces.index_update()
        keep = set(idx)
        bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context="FACES")
        acc.add(col, c)
    bm.free()
    # moss carpet on the upper facets (one side heavier)
    side = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized()
    spots = []
    for c, n, a in tops:
        if rng.random() < moss + 0.3 * side.dot(Vector((c.x, c.y, 0)).normalized() if c.xy.length > 0.01 else side):
            for k in range(max(2, int(a / (0.008 * r * r)))):
                spots.append((c + Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0)) * r, n))
    if spore:
        for c, n in spots[:12]:
            card(acc, rng.choice(("spore", "sporeLight", "sporeDark")), c + n * 0.02, n, 0.18 * r + 0.1, rng.uniform(0, math.tau), shape="petal")
        for k in range(7):  # glowing spore crystals
            a = rng.uniform(0, math.tau)
            base = Vector((math.cos(a) * r * 0.6, math.sin(a) * r * 0.5, r * rng.uniform(0.3, 0.7)))
            d = (base.normalized() + Vector((0, 0, 1))).normalized()
            tube(acc, "sporeGlow", [base, base + d * r * 0.35], [r * 0.07, r * 0.01], sides=5)
    else:
        moss_carpet(acc, rng, spots, 0.12 + 0.08 * r)
        grass(acc, rng, int(8 + 8 * r), r * 1.1)




# ---------------------------------------------------------------- ground cover (hundreds placed: keep them light)
def tuft(acc, rng, n, rad, hmin, hmax):
    for k in range(n):
        a, d = rng.uniform(0, math.tau), rad * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = rng.uniform(hmin, hmax)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.1, 0.4)
        col = "leafLight" if h > (hmin + hmax) / 2 else rng.choice(("leaf", "leafLight", "leafDark"))
        card(acc, col, p + Vector((0, 0, h * 0.5)) + lean * h * 0.5, lean.cross(Vector((0, 0, 1))) + Vector((0.01, 0, 0)),
             h, shape="blade", along=(lean + Vector((0, 0, 1))).normalized(), cup=0.0)


def grass_patch(acc, rng):
    tuft(acc, rng, 30, 0.6, 0.12, 0.32)
    for k in range(6):
        a, d = rng.uniform(0, math.tau), 0.5 * math.sqrt(rng.random())
        card(acc, rng.choice(("leaf", "leafDark")), (math.cos(a) * d, math.sin(a) * d, 0.03), (0, 0, 1), rng.uniform(0.15, 0.22),
             rng.uniform(0, math.tau), shape="broad")


def small_flowers(acc, rng, cols, n, rad):
    for k in range(n):
        a, d = rng.uniform(0, math.tau), rad * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), rng.uniform(0.18, 0.32)))
        tube(acc, "leafDark", [base, top], [0.012, 0.008], sides=3)
        card(acc, "leaf", base + Vector((0, 0, 0.04)), (0, 0, 1), 0.12, rng.uniform(0, math.tau), shape="narrow")
        flower(acc, rng, top, Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1)), rng.uniform(0.06, 0.08), cols[k % len(cols)])


def bell_flowers(acc, rng, n=4):
    for k in range(n):
        a = k * math.tau / n + rng.uniform(-0.3, 0.3)
        base = Vector((math.cos(a) * 0.1, math.sin(a) * 0.1, 0))
        top = base + Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, rng.uniform(0.3, 0.42)))
        tube(acc, "leafDark", curve(base, top, (0, 0, 0.08), 3), [0.012, 0.01, 0.008, 0.006], sides=3)
        for j in range(3):  # drooping bells along the arch
            p = top - Vector((math.cos(a), math.sin(a), 0)) * 0.05 * j - Vector((0, 0, 0.05 + 0.04 * j))
            bell = lathe(acc, "bell", [(0.045, -0.06), (0.03, -0.02), (0.012, 0.0)], segs=6)
            bmesh.ops.translate(bell, vec=p, verts=bell.verts)
            acc.add("bell", bell)
        card(acc, "leaf", base + Vector((0, 0, 0.05)), (0, 0, 1), 0.16, a, shape="narrow")


def clover(acc, rng, n=9, rad=0.35):
    for k in range(n):
        a, d = rng.uniform(0, math.tau), rad * math.sqrt(rng.random())
        c = Vector((math.cos(a) * d, math.sin(a) * d, rng.uniform(0.05, 0.1)))
        for j in range(3):
            b = j * math.tau / 3 + rng.uniform(0, 1)
            card(acc, rng.choice(("clover", "leaf")), c + Vector((math.cos(b), math.sin(b), 0)) * 0.035, (0, 0, 1), 0.07,
                 shape="petal", along=(math.cos(b), math.sin(b), 0.2), cup=0.2)
    for k in range(2):
        g = bmesh.new()
        bmesh.ops.create_icosphere(g, subdivisions=1, radius=0.035)
        bmesh.ops.translate(g, vec=(rng.uniform(-rad, rad) * 0.6, rng.uniform(-rad, rad) * 0.6, 0.14), verts=g.verts)
        acc.add("flowerWhite", g)


def reeds(acc, rng):
    for k in range(16):
        a, d = rng.uniform(0, math.tau), 0.3 * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = rng.uniform(0.7, 1.35)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.05, 0.25)
        card(acc, rng.choice(("reed", "leaf", "leafLight")), p + Vector((0, 0, h * 0.5)) + lean * h * 0.5,
             lean.cross(Vector((0, 0, 1))) + Vector((0.01, 0, 0)), h, shape="blade", along=(lean + Vector((0, 0, 1))).normalized(), cup=0)
    for k in range(4):  # cattails
        a, d = rng.uniform(0, math.tau), 0.2 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(1.0, 1.4)))
        tube(acc, "reed", [base, top], [0.012, 0.01], sides=3)
        tube(acc, "cattail", [top - Vector((0, 0, 0.22)), top - Vector((0, 0, 0.12)), top - Vector((0, 0, 0.02))], [0.035, 0.04, 0.03], sides=5)


# ---------------------------------------------------------------- the kit
PROPS = [  # names = the Floor 1 template names they replace (+ new ones)
    ("TreeMeadowA", lambda a, r: broadleaf(a, r, H=1.8, crown=1.35, leaves=130, leaf=0.38)),
    ("TreeMeadowB", lambda a, r: broadleaf(a, r, H=2.3, crown=1.65, limbs=4, leaves=115, leaf=0.42)),
    ("TreeMeadowC", lambda a, r: broadleaf(a, r, H=1.5, crown=1.1, subs=1, leaves=125, leaf=0.34)),
    ("TreeBlossom", lambda a, r: broadleaf(a, r, H=1.9, crown=1.4, leaves=130, leaf=0.36, ramp=PINK, lean=(0.3, 0.05))),
    ("TreeOakA", lambda a, r: broadleaf(a, r, H=2.9, crown=2.2, limbs=4, base_r=0.32, leaves=105, leaf=0.52)),
    ("TreeOakB", lambda a, r: broadleaf(a, r, H=3.3, crown=2.3, limbs=5, subs=1, base_r=0.34, leaves=100, leaf=0.54)),
    ("TreePineA", lambda a, r: pine(a, r)),
    ("TreePineB", lambda a, r: pine(a, r, H=4.1, tiers=6, r0=1.9)),
    ("TwistedTree", lambda a, r: twisted_tree(a, r)),
    ("BushA", lambda a, r: bush(a, r, 0.7, leaves=120)),
    ("BushB", lambda a, r: bush(a, r, 1.0, leaves=170)),
    ("BushBlue", lambda a, r: bush(a, r, 0.95, flowers=("flowerBlue",), leaves=150)),
    ("BushWhite", lambda a, r: bush(a, r, 0.95, flowers=("flowerWhite", "flowerWhite", "flowerPink"), leaves=150)),
    ("FlowersPink", lambda a, r: flower_patch(a, r, ("flowerPink", "flowerWhite"))),
    ("FlowersYellow", lambda a, r: flower_patch(a, r, ("flowerYellow", "flowerWhite"), rad=0.85, n=11)),
    ("FlowersMixed", lambda a, r: flower_patch(a, r, ("flowerPink", "flowerYellow", "flowerBlue", "flowerWhite"))),
    ("Daisies", lambda a, r: flower_patch(a, r, ("flowerWhite",), n=10, rad=0.5)),
    ("Lavender", lambda a, r: flower_patch(a, r, ("lavender",), n=12)),
    ("Fern", lambda a, r: fern(a, r)),
    ("GrassClump", lambda a, r: grass(a, r)),
    ("ShroomGiantA", lambda a, r: mushroom(a, r, 2.2, 1.3, "capTeal", "capTealDark", bend=0.12, spots=14, light="capTealLight")),
    ("ShroomGiantB", lambda a, r: mushroom(a, r, 3.2, 1.8, "capPurple", "capPurpleDark", bend=-0.1, spots=16, light="capPurpleLight")),
    ("ShroomGiantC", lambda a, r: mushroom(a, r, 1.6, 0.95, "capTeal", "capTealDark", bend=0.2, spots=10, light="capTealLight")),
    ("ShroomRed", lambda a, r: mushroom(a, r, 1.2, 0.8, "capRed", "capRedDark", bend=-0.1, spots=10, light="capRedLight")),
    ("ShroomCluster", lambda a, r: shroom_cluster(a, r)),
    ("SporePod", lambda a, r: spore_pod(a, r)),
    ("VineHang", lambda a, r: vine_hang(a, r)),
    ("IvyWall", lambda a, r: ivy(a, r)),
    ("Butterfly", lambda a, r: butterfly(a, r)),
    ("LogFallen", lambda a, r: log_prop(a, r, 2.6, 0.32, 0.35)),
    ("MossLog", lambda a, r: log_prop(a, r, 3.6, 0.48, 0.9)),
    ("Stump", lambda a, r: stump(a, r)),
    ("GrassTuftS", lambda a, r: tuft(a, r, 8, 0.16, 0.14, 0.28)),
    ("GrassTuftM", lambda a, r: tuft(a, r, 12, 0.22, 0.22, 0.42)),
    ("GrassTuftL", lambda a, r: tuft(a, r, 16, 0.28, 0.35, 0.65)),
    ("GrassPatch", lambda a, r: grass_patch(a, r)),
    ("FlowerDaisy", lambda a, r: small_flowers(a, r, ("flowerWhite",), 3, 0.22)),
    ("FlowerTrio", lambda a, r: small_flowers(a, r, ("flowerPink", "flowerYellow", "flowerBlue"), 3, 0.25)),
    ("FlowerBell", lambda a, r: bell_flowers(a, r)),
    ("Clover", lambda a, r: clover(a, r)),
    ("Reeds", lambda a, r: reeds(a, r)),
    ("RockS", lambda a, r: lush_rock(a, r, 0.45, moss=0.15)),
    ("RockM", lambda a, r: lush_rock(a, r, 0.8, moss=0.3)),
    ("RockL", lambda a, r: lush_rock(a, r, 1.3, moss=0.35)),
    ("MossRockA", lambda a, r: lush_rock(a, r, 0.6, moss=0.6)),
    ("MossRockB", lambda a, r: lush_rock(a, r, 1.0, moss=0.7)),
    ("MossRockC", lambda a, r: lush_rock(a, r, 1.5, moss=0.55)),
    ("SporeRock", lambda a, r: lush_rock(a, r, 0.9, moss=0.5, spore=True)),
]


def build(show=True):
    scn = bpy.data.scenes.get("LushKit") or bpy.data.scenes.new("LushKit")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    root = bpy.data.collections.get("LushKit")
    if root:
        for ch in list(root.children):
            for ob in list(ch.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(ch)
    else:
        root = bpy.data.collections.new("LushKit")
    scn.collection.children.link(root)
    report = {}
    for i, (name, fn) in enumerate(PROPS):
        coll = bpy.data.collections.new("LK_" + name)
        root.children.link(coll)
        rng = random.Random(100 + i)
        random.seed(100 + i)
        acc = Acc(name)
        fn(acc, rng)
        report[name] = acc.finish(coll)
        for ob in coll.objects:  # showroom grid (6 per row)
            ob.location = ((i % 6) * 5.5, -(i // 6) * 6.0, 0)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    if show:
        try:
            scn.view_settings.view_transform = "Standard"
        except TypeError:
            pass
        scn.world = bpy.data.worlds.get("PV2_World") or scn.world
        me = bpy.data.meshes.new("LK_Ground")
        me.from_pydata([(-4, -22, 0), (32, -22, 0), (32, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
        gm = bpy.data.materials.get("TS_Grass") or bpy.data.materials.new("TS_Grass")
        me.materials.append(gm)
        scn.collection.objects.link(bpy.data.objects.new("LK_Ground", me))
        sun = bpy.data.objects.new("LK_Sun", bpy.data.lights.new("LK_Sun", "SUN"))
        sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(48), 0, math.radians(35))
        scn.collection.objects.link(sun)
    print("[LUSH KIT] tris:", report)
    return report


if not globals().get("LUSH_KIT_ONLY"):
    build()
