"""
Aetherspire Online - DESERT KIT for Floor 3 "Sunscar Dunes" (user 2026-12-06: "ลองสร้างใน blender มาก่อน").
Props first, shown in Blender before any Roblox import. Built on lush_kit.py (same Acc / tube / card / foliage helpers,
metres, Roblox x2.85, one object per colour, origin = ground centre).

Look: warm golden sand, banded red-orange sandstone, chunky angular cacti, bleached bones, dry olive acacias and oasis palms,
weathered sandstone ruins with faintly glowing amber glyphs (Mirage Ruins). Zones: Golden Flats (dunes, dry grass, rocks),
Cactus Wastes (cacti, tumbleweed), Bone Canyon (hoodoos, arches, giant bones), Mirage Ruins (columns, obelisk, amber crystals).

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/desert_kit.py", encoding="utf-8").read())
Builds scene "DesertKit": every prop in a grid, collection "DK_<Name>", empty "G_<Name>" = handle (origin = ground centre).
Set DESERT_KIT_ONLY = True before exec() to load only the helpers.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

COLS, PX, PY = 6, 7.5, 8.0
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["LUSH_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "lush_kit.py"), encoding="utf-8").read(), _ns)

# ---------------------------------------------------------------- palette (added to lush_kit's PAL)
PAL.update({
    "sandDeep": hexc("B98A45"), "sandDark": hexc("D2A857"), "sand": hexc("E3C078"), "sandLight": hexc("F0D9A0"),
    "rockDeep": hexc("8A4F2E"), "rockDark": hexc("A9673A"), "rock": hexc("C98B52"), "rockLight": hexc("E0A66A"),
    "rockPale": hexc("EBC38A"), "rockRed": hexc("B5573A"),
    "cacDeep": hexc("2F5F3A"), "cacDark": hexc("3F7A45"), "cac": hexc("5A9A4E"), "cacLight": hexc("86BC62"),
    "cacSun": hexc("B3D678"), "spine": hexc("F2E9B8"), "cacFlower": hexc("F2557E"), "cacFlowerY": hexc("FFC93C"),
    "fruit": hexc("D6405A"),
    "dryDeep": hexc("5C6A33"), "dryDark": hexc("78864A"), "dry": hexc("9AA55C"), "dryLight": hexc("BBC278"), "drySun": hexc("D8D690"),
    "acBark": hexc("6A4B30"), "acBarkDark": hexc("463121"), "deadWood": hexc("A58F70"), "deadWoodDark": hexc("7A6850"),
    "deadWoodLight": hexc("CDBB98"),
    "palmDeep": hexc("2E6B38"), "palmDark": hexc("3F8040"), "palm": hexc("58A04A"), "palmLight": hexc("84C25A"), "palmSun": hexc("B2DE78"),
    "palmTrunk": hexc("8A6A47"), "palmTrunkDark": hexc("5E4630"), "date": hexc("8C4A22"),
    "strawDark": hexc("A88A4A"), "straw": hexc("CDAE62"), "strawLight": hexc("E8D08A"),
    "bone": hexc("EDE3C9"), "boneDark": hexc("BDAE88"), "boneShade": hexc("8E8062"), "socket": hexc("3A2E22"),
    "ruinLight": hexc("E6C48E"), "ruin": hexc("CDA568"), "ruinDark": hexc("A67E48"), "ruinDeep": hexc("7C5A34"),
    "glyph": hexc("FFB43A"), "amberCrystal": hexc("FFC247"), "amberDeep": hexc("E0831E"),
    "clothRed": hexc("C94A3A"), "clothTeal": hexc("3FA7B5"), "clothCream": hexc("F1E6C8"), "pole": hexc("5A4430"),
})
GLOW.update({"glyph", "amberCrystal"})
SAND = ("sandDeep", "sandDark", "sand", "sandLight", "sandLight")
CAC = ("cacDeep", "cacDark", "cac", "cacLight", "cacSun")
DRY = ("dryDeep", "dryDark", "dry", "dryLight", "drySun")
PALM = ("palmDeep", "palmDark", "palm", "palmLight", "palmSun")
STRAW = ("strawDark", "strawDark", "straw", "strawLight", "strawLight")
ROCKBANDS = ("rockRed", "rockDark", "rock", "rockLight", "rockPale", "rock", "rockDark")


# ---------------------------------------------------------------- helpers
def box(acc, col, centre, size, rotz=0.0, roty=0.0, taper=1.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        s = taper if v.co.z > 0 else 1.0
        v.co = Vector((v.co.x * size[0] * s, v.co.y * size[1] * s, v.co.z * size[2]))
    rot = Matrix.Rotation(rotz, 3, "Z") @ Matrix.Rotation(roty, 3, "Y")
    for v in bm.verts:
        v.co = rot @ v.co + Vector(centre)
    acc.add(col, bm)


def glow_orb(acc, col, c, r):
    g = bmesh.new()
    bmesh.ops.create_icosphere(g, subdivisions=1, radius=r)
    bmesh.ops.translate(g, vec=Vector(c), verts=g.verts)
    acc.add(col, g)


def ridged_tube(acc, col, pts, radii, sides=12, ridge=0.2):
    """cactus column: alternate outer / inner vertices so the ridges show"""
    bm = bmesh.new()
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        x, y, _ = frame(d)
        rings.append([bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * r * (1 + ridge * (1 if k % 2 == 0 else -0.5)))
                      for k, a in enumerate([k * math.tau / sides for k in range(sides)])])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    # rounded cap
    tip = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.8)
    for k in range(sides):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], tip))
    acc.add(col, bm)


def spines(acc, rng, pts, radii, n=26, col="spine"):
    """tiny pale needle cards scattered along a cactus column"""
    for _ in range(n):
        i = rng.randrange(1, len(pts) - 1)
        a = rng.uniform(0, math.tau)
        d = (pts[i + 1] - pts[i - 1]).normalized()
        x, y, _ = frame(d)
        out = (x * math.cos(a) + y * math.sin(a)).normalized()
        p = pts[i] + out * radii[i] * 1.12
        card(acc, col, p, out, 0.1, shape="blade", along=(out + Vector((0, 0, 0.5))).normalized(), cup=0.0)


def layered(acc, rng, profile, cols, segs=7, jit=0.12):
    """banded sandstone tower. profile = [(z, r), ...] bottom->top; each slab between two profile points gets the next band colour."""
    off = [rng.uniform(1 - jit, 1 + jit) for _ in range(segs)]
    rot0 = rng.uniform(0, math.tau)

    def ring(bm, z, r):
        return [bm.verts.new((math.cos(rot0 + k * math.tau / segs) * r * off[k], math.sin(rot0 + k * math.tau / segs) * r * off[k], z))
                for k in range(segs)]
    for i in range(len(profile) - 1):
        bm = bmesh.new()
        a = ring(bm, *profile[i])
        b = ring(bm, *profile[i + 1])
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
        if i == 0:
            bm.faces.new(list(reversed(a)))
        if i == len(profile) - 2:
            bm.faces.new(b)
        acc.add(cols[i % len(cols)], bm)


def boulder(acc, rng, r, cols=("rockLight", "rock", "rockDark"), flat=0.68):
    """faceted sandstone boulder: convex hull of a jittered icosphere, top lit, sides mid, underside dark, one pale band"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    pts = [Vector((v.co.x * r * rng.uniform(0.82, 1.08), v.co.y * r * 0.88 * rng.uniform(0.82, 1.08),
                   max(v.co.z * r * flat, -0.3 * r))) for v in bm.verts]
    bm.free()
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    lift = min(v.co.z for v in bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -lift - 0.05 * r), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.08 * r, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.index_update()
    groups = {}
    for f in bm.faces:
        n = f.normal
        z = f.calc_center_median().z / max(r, 0.1)
        col = cols[0] if n.z > 0.6 else (cols[2] if n.z < -0.15 else ("rockPale" if 0.28 < z < 0.4 else cols[1]))
        groups.setdefault(col, []).append(f.index)
    for col, idx in groups.items():
        c = bm.copy()
        c.faces.index_update()
        keep = set(idx)
        bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context="FACES")
        acc.add(col, c)
    bm.free()


def dry_tuft(acc, rng, n, rad, hmin, hmax):
    for k in range(n):
        a, d = rng.uniform(0, math.tau), rad * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = rng.uniform(hmin, hmax)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.15, 0.5)
        col = "strawLight" if h > (hmin + hmax) / 2 else rng.choice(("straw", "strawDark", "strawLight"))
        card(acc, col, p + Vector((0, 0, h * 0.5)) + lean * h * 0.5, lean.cross(Vector((0, 0, 1))) + Vector((0.01, 0, 0)),
             h, shape="blade", along=(lean + Vector((0, 0, 1))).normalized(), cup=0.0)


# ---------------------------------------------------------------- cacti
def saguaro(acc, rng, H=3.4, arms=2, r=0.3):
    n = 7
    trunk = [Vector((0.05 * math.sin(t * 3), 0.04 * math.cos(t * 2), t * H)) for t in [k / n for k in range(n + 1)]]
    rad = [r * (0.92 + 0.08 * math.sin(t * 3)) * (1 - 0.22 * t ** 2) for t in [k / n for k in range(n + 1)]]
    ridged_tube(acc, "cac", trunk, rad)
    spines(acc, rng, trunk, rad, 34)
    for i in range(arms):
        a = i * math.pi + rng.uniform(-0.5, 0.5) + 0.4
        d = Vector((math.cos(a), math.sin(a), 0))
        z0 = H * rng.uniform(0.32, 0.5)
        L = rng.uniform(0.9, 1.3)
        up = H * rng.uniform(0.22, 0.34)
        p0 = trunk[min(n, int(z0 / H * n))] * 0 + Vector((0, 0, z0))
        elbow = p0 + d * (r + L * 0.7)
        top = elbow + Vector((0, 0, up))
        arm = [p0, p0 + d * (r + 0.2), elbow, elbow + Vector((0, 0, up * 0.5)), top]
        ar = [r * 0.62, r * 0.6, r * 0.56, r * 0.54, r * 0.46]
        ridged_tube(acc, "cacDark" if i % 2 else "cac", arm, ar, sides=10)
        spines(acc, rng, arm, ar, 12)
        glow_orb(acc, "cacFlower", top + Vector((0, 0, r * 0.45)), 0.08)
    glow_orb(acc, "cacFlowerY", trunk[-1] + Vector((0.0, 0, 0.18)), 0.1)
    for k in range(4):
        a = rng.uniform(0, math.tau)
        glow_orb(acc, "cacFlower", trunk[-1] + Vector((math.cos(a) * 0.09, math.sin(a) * 0.09, 0.1)), 0.05)
    tuft_sand(acc, rng)


def tuft_sand(acc, rng):
    dry_tuft(acc, rng, 9, 0.55, 0.12, 0.3)


def barrel_cactus(acc, rng, r=0.55, h=0.7):
    pts = [Vector((0, 0, 0.0)), Vector((0, 0, h * 0.28)), Vector((0, 0, h * 0.65)), Vector((0, 0, h))]
    rad = [r * 0.7, r, r * 0.92, r * 0.5]
    ridged_tube(acc, "cacDark", pts, rad, sides=14, ridge=0.16)
    spines(acc, rng, pts, rad, 36)
    for k in range(7):  # crown of flowers
        a = k * math.tau / 7
        card(acc, "cacFlower" if k % 2 else "cacFlowerY", Vector((math.cos(a) * 0.16, math.sin(a) * 0.16, h + 0.05)),
             Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 1)), 0.18, shape="petal")
    glow_orb(acc, "cacFlowerY", Vector((0, 0, h + 0.06)), 0.07)
    dry_tuft(acc, rng, 7, 0.65, 0.1, 0.22)


def paddle_cactus(acc, rng):
    """prickly pear: flattened pads stacked and branching, red fruit on the rim"""
    def pad(p, ang, tilt, s, depth=0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * s * 0.78, v.co.y * s * 0.2, v.co.z * s))
        rot = Matrix.Rotation(ang, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")
        for v in bm.verts:
            v.co = rot @ v.co + p
        acc.add("cac" if depth % 2 == 0 else "cacLight", bm)
        top = p + rot @ Vector((0, 0, s * 0.95))
        for k in range(5):
            q = p + rot @ Vector((rng.uniform(-0.6, 0.6) * s, 0.22 * s, rng.uniform(-0.6, 0.8) * s))
            card(acc, "spine", q, rot @ Vector((0, 1, 0)), 0.09, shape="blade", along=rot @ Vector((rng.uniform(-0.4, 0.4), 0.6, 0.5)), cup=0.0)
        return top, rot
    base = Vector((0, 0, 0.0))
    top, rot = pad(base + Vector((0, 0, 0.45)), rng.uniform(0, math.tau), 0.1, 0.5, 0)
    kids = [(top + Vector((0.25, 0, -0.1)), 0.6), (top + Vector((-0.25, 0.05, -0.1)), -0.6)]
    for i, (p, tl) in enumerate(kids):
        ang = rng.uniform(-0.4, 0.4)
        t2, r2 = pad(p + Vector((0, 0, 0.35)), ang, tl, 0.42, 1)
        for j, off in enumerate((0.45, -0.4)):
            t3, r3 = pad(t2 + Vector((off * 0.55, 0, 0.0)), ang + off, tl * 0.8, 0.34, 2)
            glow_orb(acc, "fruit", t3 + Vector((0, 0, 0.0)), 0.07)
    dry_tuft(acc, rng, 8, 0.8, 0.1, 0.22)


def cactus_cluster(acc, rng):
    for i in range(3):
        a = i * math.tau / 3 + 0.5
        base = Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 0))
        h = rng.uniform(0.9, 1.6)
        pts = [base + Vector((0, 0, h * t)) for t in (0, 0.3, 0.65, 1.0)]
        rad = [0.2, 0.2, 0.18, 0.14]
        ridged_tube(acc, "cac" if i != 1 else "cacLight", pts, rad, sides=10)
        spines(acc, rng, pts, rad, 12)
        glow_orb(acc, "cacFlower", pts[-1] + Vector((0, 0, 0.08)), 0.06)
    dry_tuft(acc, rng, 9, 0.8, 0.1, 0.25)


def aloe(acc, rng):
    """spiky succulent rosette with a flower stalk"""
    for k in range(14):
        a = k * math.tau / 14 + rng.uniform(-0.15, 0.15)
        d = Vector((math.cos(a), math.sin(a), 0))
        L = rng.uniform(0.45, 0.65)
        col = ("cacLight", "cac", "cacDark")[k % 3]
        card(acc, col, d * 0.22 + Vector((0, 0, L * 0.45)), d.cross(Vector((0, 0, 1))) + Vector((0.001, 0, 0)), L,
             shape="narrow", along=(d * 0.9 + Vector((0, 0, 0.7))).normalized(), cup=0.0)
    top = Vector((0.03, 0, 0.85))
    tube(acc, "cacDark", [Vector((0, 0, 0.1)), Vector((0.03, 0, 0.5)), top], [0.03, 0.025, 0.018], sides=4)
    for k in range(6):
        glow_orb(acc, "cacFlowerY" if k % 2 else "fruit", top + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), -k * 0.05)), 0.055)


# ---------------------------------------------------------------- trees / plants
def palm(acc, rng, H=4.2):
    n = 8
    pts = [Vector((0.25 * math.sin(t * 2.4), 0.12 * t * t, t * H)) for t in [k / n for k in range(n + 1)]]
    rad = [0.24 - 0.1 * t for t in [k / n for k in range(n + 1)]]
    tube(acc, "palmTrunk", pts, rad, sides=7)
    for k in range(1, n):  # ring bands
        tube(acc, "palmTrunkDark", [pts[k] - Vector((0, 0, 0.03)), pts[k] + Vector((0, 0, 0.03))], [rad[k] * 1.12, rad[k] * 1.12], sides=7)
    top = pts[-1]
    for k in range(10):  # fronds: arching rachis + paired leaflets
        a = k * math.tau / 10 + rng.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        L = rng.uniform(1.9, 2.4)
        up = rng.uniform(0.2, 0.9)
        r = curve(top, top + d * L + Vector((0, 0, up * 0.2)), Vector((0, 0, up + 0.7)), 6)
        tube(acc, "palmTrunkDark", r, [0.04, 0.036, 0.03, 0.025, 0.018, 0.012, 0.006], sides=3)
        for j in range(1, 7):
            tan = (r[min(j + 1, 6)] - r[j - 1]).normalized()
            side = tan.cross(Vector((0, 0, 1))).normalized()
            for sg in (-1, 1):
                col = PALM[2 + (j + k) % 3] if j > 2 else PALM[1]
                card(acc, col, r[j] + side * sg * 0.05, side * sg * 0.3 + Vector((0, 0, 1)), 0.95 * (1.05 - j * 0.1),
                     shape="narrow", along=(side * sg * 0.9 + Vector((0, 0, -0.45)) + tan * 0.3).normalized(), cup=0.1)
    for k in range(5):  # date cluster
        a = rng.uniform(0, math.tau)
        glow_orb(acc, "date", top + Vector((math.cos(a) * 0.14, math.sin(a) * 0.14, -0.22 - rng.uniform(0, 0.12))), 0.07)
    dry_tuft(acc, rng, 8, 0.7, 0.1, 0.25)


def acacia(acc, rng, H=3.0, span=2.4):
    """flat-topped dry tree: twisted trunk, 3 limbs, a wide shallow umbrella of olive cards"""
    pts = [Vector((0.18 * math.sin(t * 4.2), 0.14 * math.cos(t * 3.4), t * H * 0.6)) for t in [k / 5 for k in range(6)]]
    tube(acc, "acBark", pts, [0.26, 0.22, 0.19, 0.16, 0.13, 0.1], sides=6)
    fork = pts[-1]
    tips = []
    for i in range(3):
        a = i * math.tau / 3 + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        end = fork + out * span * 0.5 + Vector((0, 0, H * 0.3))
        tube(acc, "acBarkDark", curve(fork, end, out * 0.1 + Vector((0, 0, 0.2)), 4), [0.11, 0.09, 0.07, 0.05, 0.03], sides=5)
        tips.append(end)
    zlo = fork.z
    zhi = H * 1.05
    for e in tips:
        foliage(acc, rng, e + Vector((0, 0, 0.1)), span * 0.42, 120, 0.34, DRY, zlo, zhi, squash=0.3, twig_col="acBarkDark", twigs=3)
    foliage(acc, rng, fork + Vector((0, 0, H * 0.35)), span * 0.5, 110, 0.36, DRY, zlo, zhi, squash=0.28, twigs=0)
    dry_tuft(acc, rng, 8, 0.8, 0.1, 0.25)


def dead_tree(acc, rng, H=3.2):
    """bleached crooked trunk with a few bare limbs"""
    pts = [Vector((0.25 * math.sin(t * 3.6), 0.2 * math.cos(t * 3.0), t * H)) for t in [k / 7 for k in range(8)]]
    tube(acc, "deadWood", pts, [0.36, 0.3, 0.26, 0.22, 0.18, 0.15, 0.11, 0.08], sides=6)
    for i in range(4):
        a = i * math.tau / 4 + 0.3
        tube(acc, "deadWoodDark", curve((0, 0, 0.3), (math.cos(a) * 0.8, math.sin(a) * 0.8, -0.05), (0, 0, 0.15), 3),
             [0.14, 0.09, 0.05, 0.02], sides=5)
    for i in range(6):
        a = i * math.tau / 6 + rng.uniform(-0.3, 0.3)
        p0 = pts[2 + i % 5]
        end = p0 + Vector((math.cos(a) * rng.uniform(0.9, 1.6), math.sin(a) * rng.uniform(0.9, 1.6), rng.uniform(0.3, 1.0)))
        limb = curve(p0, end, (0, 0, -0.2), 4)
        tube(acc, "deadWoodLight" if i % 2 else "deadWood", limb, [0.09, 0.07, 0.05, 0.03, 0.012], sides=4)
        for j in range(2):
            q = limb[3]
            e2 = q + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0.1, 0.5)))
            tube(acc, "deadWoodDark", [q, e2], [0.025, 0.01], sides=3)
    dry_tuft(acc, rng, 6, 0.6, 0.1, 0.22)


def tumbleweed(acc, rng, r=0.5):
    """round ball of crossed twigs"""
    for k in range(28):
        u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        c = Vector((0, 0, r * 0.95))
        tube(acc, "deadWood" if k % 3 else "deadWoodDark", [c + u * r, c + (u + v).normalized() * r * 0.55 * 0.4, c + v * r],
             [0.012, 0.014, 0.012], sides=3)
    for k in range(10):
        u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        card(acc, "dry", Vector((0, 0, r * 0.95)) + u * r * 0.85, u, 0.16, rng.uniform(0, math.tau), shape="narrow")


def dry_grass(acc, rng):
    dry_tuft(acc, rng, 52, 0.7, 0.2, 0.6)
    for k in range(4):
        a, d = rng.uniform(0, math.tau), 0.4 * math.sqrt(rng.random())
        card(acc, rng.choice(("dry", "dryDark")), (math.cos(a) * d, math.sin(a) * d, 0.03), (0, 0, 1), rng.uniform(0.14, 0.2),
             rng.uniform(0, math.tau), shape="broad")


def desert_flowers(acc, rng):
    for k in range(9):
        a, d = rng.uniform(0, math.tau), 0.5 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), rng.uniform(0.18, 0.34)))
        tube(acc, "dryDark", [base, top], [0.012, 0.008], sides=3)
        card(acc, "dry", base + Vector((0, 0, 0.04)), (0, 0, 1), 0.12, rng.uniform(0, math.tau), shape="narrow")
        for p in range(5):
            b = p * math.tau / 5
            card(acc, ("cacFlower", "cacFlowerY", "flowerWhite")[k % 3], top + Vector((math.cos(b) * 0.04, math.sin(b) * 0.04, 0)),
                 Vector((math.cos(b) * 0.7, math.sin(b) * 0.7, 1)), 0.075, shape="petal")
    dry_tuft(acc, rng, 12, 0.55, 0.1, 0.25)


# ---------------------------------------------------------------- rocks / canyon
def hoodoo(acc, rng, H=3.6, r=0.7):
    """hoodoo: banded slabs, narrow neck, wide cap stone"""
    prof = [(0.0, r * 1.15), (H * 0.12, r * 1.0), (H * 0.3, r * 0.82), (H * 0.46, r * 0.62), (H * 0.6, r * 0.56),
            (H * 0.74, r * 0.7), (H * 0.84, r * 0.95), (H * 0.9, r * 1.05), (H * 0.96, r * 0.9)]
    layered(acc, rng, prof, ROCKBANDS, segs=8, jit=0.1)
    boulder(acc, rng, r * 0.35, flat=0.5)


def mesa_pillar(acc, rng, H=5.0, r=1.2):
    """big cliff stack, a few steps"""
    prof = [(0, r * 1.3), (H * 0.18, r * 1.15), (H * 0.34, r * 1.05), (H * 0.5, r * 0.98), (H * 0.66, r * 0.9),
            (H * 0.82, r * 0.82), (H, r * 0.76)]
    layered(acc, rng, prof, ROCKBANDS, segs=9, jit=0.14)
    boulder(acc, rng, r * 0.5)


def sandstone_arch(acc, rng, W=4.6, H=3.6):
    """natural rock arch: two banded legs + a curved lintel of slabs"""
    for s_ in (-1, 1):
        layered_at(acc, rng, [(0, 1.05), (H * 0.3, 0.92), (H * 0.6, 0.86), (H * 0.78, 0.84)], ROCKBANDS, (s_ * W / 2, 0), segs=8)
    n = 9
    for k in range(n):
        t = k / (n - 1)
        ang = math.pi * t
        vr = W / 2 * 0.8
        c = Vector((math.cos(ang) * W / 2, 0, H * 0.74 + math.sin(ang) * vr))
        tang = math.atan2(math.cos(ang) * vr, -math.sin(ang) * W / 2)
        box(acc, ROCKBANDS[(k + 2) % 7], c, (1.0, 1.5, 0.85), roty=-tang)
    boulder(acc, rng, 0.45, flat=0.5)


def giant_ribs(acc, rng, n=5, R=1.9, L=0.62):
    """half-buried giant ribcage + spine"""
    for i in range(n):
        y = (i - (n - 1) / 2) * L
        sc = 1.0 - 0.1 * abs(i - (n - 1) / 2)
        for s in (-1, 1):
            pts = []
            for k in range(8):
                t = k / 7
                a = t * math.radians(150)
                pts.append(Vector((s * math.sin(a) * R * sc, y, -0.35 + math.cos(a) * R * sc * 0.9 * (1 - 0.0))))
            pts = [Vector((p.x, p.y, max(p.z, -0.2) + 0.55)) for p in pts]
            tube(acc, "bone" if i % 2 else "boneDark", pts, [0.15, 0.14, 0.12, 0.1, 0.085, 0.065, 0.04, 0.02], sides=5)
    # spine
    for i in range(n + 2):
        y = (i - (n + 1) / 2) * L
        box(acc, "boneDark", (0, y, R * 0.9 + 0.55), (0.3, 0.34, 0.26), rotz=rng.uniform(-0.2, 0.2))
        tube(acc, "bone", [Vector((0, y, R * 0.9 + 0.62)), Vector((0, y, R * 0.9 + 0.95))], [0.06, 0.02], sides=4)
    boulder(acc, rng, 0.5, ("rockPale", "sandLight", "sand"))
    for k in range(5):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(1.5, 2.4)
        box(acc, "sand", (math.cos(a) * d, math.sin(a) * d * 0.6, 0.06), (0.9, 0.7, 0.14), rotz=a)


def beast_skull(acc, rng, s=1.0):
    """huge horned skull half-sunk in the sand"""
    cr = lathe(acc, "bone", [(0.0, 0.0), (0.55 * s, 0.1 * s), (0.78 * s, 0.5 * s), (0.7 * s, 0.95 * s), (0.4 * s, 1.15 * s), (0.0, 1.2 * s)], segs=9)
    bmesh.ops.scale(cr, vec=(1.0, 1.15, 1.0), verts=cr.verts)
    acc.add("bone", cr)
    box(acc, "boneDark", (0, -0.9 * s, 0.38 * s), (0.62 * s, 0.9 * s, 0.5 * s), taper=0.8)
    for sx in (-1, 1):
        glow_orb(acc, "socket", Vector((sx * 0.3 * s, -0.42 * s, 0.7 * s)), 0.2 * s)
        tube(acc, "boneDark", curve(Vector((sx * 0.62 * s, 0.1 * s, 0.85 * s)), Vector((sx * 1.55 * s, -0.3 * s, 1.75 * s)),
                                    Vector((sx * 0.6 * s, 0.2 * s, 0.05)), 5), [0.17 * s, 0.14 * s, 0.11 * s, 0.075 * s, 0.045 * s, 0.015 * s], sides=6)
    for k in range(6):  # teeth
        x = (k - 2.5) * 0.12 * s
        tube(acc, "bone", [Vector((x, -1.25 * s, 0.22 * s)), Vector((x, -1.28 * s, 0.0))], [0.045 * s, 0.01], sides=3)
    box(acc, "sand", (0, 0, 0.0), (2.2 * s, 2.4 * s, 0.3 * s), taper=0.8)


def desert_rock(acc, rng, r=0.8):
    boulder(acc, rng, r)
    dry_tuft(acc, rng, 6, r * 1.1, 0.1, 0.22)


def rock_spires(acc, rng):
    """cluster of sandstone spikes"""
    for i in range(5):
        a = i * math.tau / 5 + rng.uniform(-0.3, 0.3)
        d = 0.0 if i == 0 else rng.uniform(0.5, 0.9)
        h = 2.3 if i == 0 else rng.uniform(0.9, 1.7)
        cx, cy = math.cos(a) * d, math.sin(a) * d
        prof = [(0, 0.45), (h * 0.35, 0.36), (h * 0.7, 0.22), (h, 0.03)]
        layered_at(acc, rng, prof, ROCKBANDS, (cx, cy), segs=6)
    dry_tuft(acc, rng, 8, 1.0, 0.1, 0.22)


def layered_at(acc, rng, profile, cols, at, segs=7, jit=0.1):
    off = [rng.uniform(1 - jit, 1 + jit) for _ in range(segs)]
    rot0 = rng.uniform(0, math.tau)

    def ring(bm, z, r):
        return [bm.verts.new((at[0] + math.cos(rot0 + k * math.tau / segs) * r * off[k], at[1] + math.sin(rot0 + k * math.tau / segs) * r * off[k], z))
                for k in range(segs)]
    for i in range(len(profile) - 1):
        bm = bmesh.new()
        a = ring(bm, *profile[i])
        b = ring(bm, *profile[i + 1])
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
        if i == 0:
            bm.faces.new(list(reversed(a)))
        if i == len(profile) - 2:
            bm.faces.new(b)
        acc.add(cols[i % len(cols)], bm)


# ---------------------------------------------------------------- Mirage Ruins
def glyph_band(acc, x, y, z, w, face):
    """a few glowing amber glyph bars on a wall face (face = +1 / -1 along y)"""
    for k in range(3):
        box(acc, "glyph", (x + (k - 1) * w * 0.28, y + face * 0.02, z), (w * 0.14, 0.04, 0.05))
    box(acc, "glyph", (x, y + face * 0.02, z - 0.12), (w * 0.5, 0.04, 0.04))


def ruin_column(acc, rng, H=3.2, broken=False):
    r = 0.42
    box(acc, "ruinDeep", (0, 0, 0.14), (r * 3.0, r * 3.0, 0.28), rotz=rng.uniform(-0.1, 0.1))
    box(acc, "ruinDark", (0, 0, 0.42), (r * 2.4, r * 2.4, 0.28))
    top = H if not broken else H * 0.62
    layered(acc, rng, [(0.5, r * 1.0), (top * 0.3, r * 0.92), (top * 0.55, r * 0.9), (top * 0.78, r * 0.88), (top, r * 0.85 if not broken else r * 0.6)],
            ("ruin", "ruinLight", "ruin", "ruinDark"), segs=8, jit=0.04)
    if not broken:
        box(acc, "ruinLight", (0, 0, top + 0.12), (r * 2.3, r * 2.3, 0.26))
        box(acc, "ruinDark", (0, 0, top + 0.34), (r * 2.6, r * 2.6, 0.2))
    else:
        for k in range(3):
            box(acc, "ruin", (rng.uniform(0.7, 1.4), rng.uniform(-0.6, 0.6), 0.2), (0.5, 0.4, 0.4), rotz=rng.uniform(0, 3))
    glyph_band(acc, 0, -r * 0.95, 0.9, 0.4, -1)
    glyph_band(acc, 0, -r * 0.9, 1.6, 0.4, -1) if top > 2 else None
    boulder(acc, rng, 0.35, ("ruinLight", "ruin", "ruinDark"), flat=0.5)


def ruin_arch(acc, rng, W=4.6, H=4.0):
    for s in (-1, 1):
        x = s * W / 2
        box(acc, "ruinDeep", (x, 0, 0.18), (1.5, 1.5, 0.36))
        for k in range(5):
            box(acc, "ruinLight" if k % 2 else "ruin", (x + rng.uniform(-0.03, 0.03), 0, 0.36 + 0.58 * k + 0.29), (1.1 - k * 0.02, 1.1, 0.56),
                rotz=rng.uniform(-0.05, 0.05))
        glyph_band(acc, x, -0.57, 1.5, 0.7, -1)
    n = 9
    for k in range(n):
        t = k / (n - 1)
        ang = math.pi * t
        vr = 1.7
        c = Vector((math.cos(ang) * W / 2, 0, 3.15 + math.sin(ang) * vr))
        tang = math.atan2(math.cos(ang) * vr, -math.sin(ang) * W / 2)
        box(acc, "ruinDark" if k % 2 else "ruin", c, (0.95, 1.1, 0.72), roty=-tang)
    box(acc, "ruinLight", (0, 0, 3.15 + 1.7 + 0.1), (0.7, 1.2, 0.5))
    glow_orb(acc, "glyph", Vector((0, -0.62, 4.0)), 0.1)
    for k in range(4):
        box(acc, "ruin", (rng.uniform(-2, 2), rng.uniform(-1.5, -0.8), 0.18), (0.6, 0.5, 0.36), rotz=rng.uniform(0, 3))


def obelisk(acc, rng, H=4.4, w=0.78):
    box(acc, "ruinDeep", (0, 0, 0.15), (w * 2.2, w * 2.2, 0.3))
    box(acc, "ruinDark", (0, 0, 0.45), (w * 1.7, w * 1.7, 0.3))
    layered(acc, rng, [(0.6, w * 0.8), (H * 0.35, w * 0.7), (H * 0.7, w * 0.55), (H, w * 0.4)], ("ruin", "ruinLight", "ruin"), segs=4, jit=0.0)
    tip = bmesh.new()
    bmesh.ops.create_cone(tip, cap_ends=True, segments=4, radius1=w * 0.4, radius2=0.02, depth=0.5)
    bmesh.ops.translate(tip, vec=(0, 0, H + 0.25), verts=tip.verts)
    acc.add("ruinLight", tip)
    for k in range(5):
        glyph_band(acc, 0, -w * 0.62 + 0.0, 0.95 + k * 0.65, 0.5 - k * 0.05, -1)
    for k in range(3):
        box(acc, "ruin", (rng.uniform(0.9, 1.5), rng.uniform(-1, 1), 0.17), (0.55, 0.4, 0.34), rotz=rng.uniform(0, 3))


def ruin_wall(acc, rng, L=4.2, H=2.0):
    n = int(L / 0.7)
    for k in range(n):
        h = H * (0.55 + 0.45 * abs(math.sin(k * 1.7 + 0.4)))
        rows = int(h / 0.5)
        for j in range(rows):
            box(acc, ("ruin", "ruinLight", "ruinDark")[(k + j) % 3], (-L / 2 + 0.35 + k * 0.7 + rng.uniform(-0.02, 0.02), 0, 0.25 + j * 0.5),
                (0.68, 0.8, 0.48), rotz=rng.uniform(-0.04, 0.04))
    glyph_band(acc, 0.4, -0.42, 0.9, 0.9, -1)
    boulder(acc, rng, 0.4, ("ruinLight", "ruin", "ruinDark"), flat=0.5)
    dry_tuft(acc, rng, 7, 1.4, 0.1, 0.2)


def amber_crystals(acc, rng):
    """glowing amber crystal cluster growing from a sandstone base"""
    boulder(acc, rng, 0.8, flat=0.5)
    for k in range(7):
        a = k * math.tau / 7 + rng.uniform(-0.2, 0.2)
        d = 0.0 if k == 0 else rng.uniform(0.25, 0.55)
        h = 1.7 if k == 0 else rng.uniform(0.7, 1.3)
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0.35))
        tilt = Vector((math.cos(a), math.sin(a), 0)) * (0.0 if k == 0 else rng.uniform(0.2, 0.5))
        tube(acc, "amberCrystal" if k % 2 == 0 else "amberDeep", [base, base + (tilt + Vector((0, 0, 1))).normalized() * h],
             [0.17, 0.02], sides=5)
        box(acc, "amberDeep", base, (0.3, 0.3, 0.1), rotz=a)


def sand_mound(acc, rng, R=1.8):
    """low rippled dune lump"""
    prof = [(R, 0.0), (R * 0.88, 0.12), (R * 0.62, 0.3), (R * 0.34, 0.42), (R * 0.1, 0.46)]
    bm = lathe(acc, "sandDark", [(r, z) for r, z in prof], segs=12)
    for v in bm.verts:
        v.co.x *= 1.25
        v.co.z *= 1.0 + 0.2 * math.sin(v.co.x * 5)
    acc.add("sandDark", bm)
    for k in range(4):  # lighter crest ridges
        a = rng.uniform(0, math.tau)
        tube(acc, "sandLight", [Vector((math.cos(a) * R * 0.2, math.sin(a) * R * 0.2, 0.45)), Vector((math.cos(a) * R * 0.6, math.sin(a) * R * 0.6, 0.27))],
             [0.03, 0.02], sides=3)
    dry_tuft(acc, rng, 7, R * 0.8, 0.1, 0.26)


def nomad_banner(acc, rng):
    """tattered cloth banner on a leaning pole"""
    pole = [Vector((0, 0, 0)), Vector((0.05, 0, 1.6)), Vector((0.12, 0, 3.2))]
    tube(acc, "pole", pole, [0.07, 0.06, 0.045], sides=5)
    glow_orb(acc, "clothRed", Vector((0.12, 0, 3.3)), 0.07)
    top = Vector((0.12, 0, 3.0))
    for k, col in enumerate(("clothRed", "clothCream", "clothRed")):
        bm = bmesh.new()
        z0 = top.z - k * 0.5
        w = 1.0 - k * 0.12
        vs = [bm.verts.new((top.x + 0.04, 0, z0)), bm.verts.new((top.x + 0.04 + w, 0.1 * math.sin(k), z0 - 0.03)),
              bm.verts.new((top.x + 0.04 + w * 0.8, 0.14, z0 - 0.5)), bm.verts.new((top.x + 0.04, 0, z0 - 0.5))]
        bm.faces.new(vs)
        back = [bm.verts.new(v.co + Vector((0, 0.004, 0))) for v in vs]
        bm.faces.new(list(reversed(back)))
        acc.add(col, bm)
    box(acc, "sandDark", (0, 0, 0.1), (0.9, 0.8, 0.2), taper=0.7)
    dry_tuft(acc, rng, 6, 0.6, 0.1, 0.22)


# ---------------------------------------------------------------- the kit
PROPS = [
    ("CactusSaguaro", lambda a, r: saguaro(a, r)),
    ("CactusSaguaroB", lambda a, r: saguaro(a, r, H=4.4, arms=3, r=0.36)),
    ("CactusBarrel", lambda a, r: barrel_cactus(a, r)),
    ("CactusPaddle", lambda a, r: paddle_cactus(a, r)),
    ("CactusCluster", lambda a, r: cactus_cluster(a, r)),
    ("Aloe", lambda a, r: aloe(a, r)),
    ("PalmOasis", lambda a, r: palm(a, r)),
    ("Acacia", lambda a, r: acacia(a, r)),
    ("DeadTreeDesert", lambda a, r: dead_tree(a, r)),
    ("Tumbleweed", lambda a, r: tumbleweed(a, r)),
    ("DryGrass", lambda a, r: dry_grass(a, r)),
    ("DesertFlowers", lambda a, r: desert_flowers(a, r)),
    ("Hoodoo", lambda a, r: hoodoo(a, r)),
    ("SandstoneArch", lambda a, r: sandstone_arch(a, r)),
    ("MesaPillar", lambda a, r: mesa_pillar(a, r)),
    ("RockSpires", lambda a, r: rock_spires(a, r)),
    ("RockBoulder", lambda a, r: desert_rock(a, r, 1.0)),
    ("RockSmall", lambda a, r: desert_rock(a, r, 0.5)),
    ("GiantRibs", lambda a, r: giant_ribs(a, r)),
    ("BeastSkull", lambda a, r: beast_skull(a, r)),
    ("RuinColumn", lambda a, r: ruin_column(a, r)),
    ("RuinColumnBroken", lambda a, r: ruin_column(a, r, broken=True)),
    ("RuinArch", lambda a, r: ruin_arch(a, r)),
    ("RuinWall", lambda a, r: ruin_wall(a, r)),
    ("Obelisk", lambda a, r: obelisk(a, r)),
    ("AmberCrystals", lambda a, r: amber_crystals(a, r)),
    ("SandMound", lambda a, r: sand_mound(a, r)),
    ("NomadBanner", lambda a, r: nomad_banner(a, r)),
]


def build(show=True):
    scn = bpy.data.scenes.get("DesertKit") or bpy.data.scenes.new("DesertKit")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    root = bpy.data.collections.get("DesertKit")
    if root:
        for ch in list(root.children):
            for ob in list(ch.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(ch)
    else:
        root = bpy.data.collections.new("DesertKit")
    scn.collection.children.link(root)
    report = {}
    for i, (name, fn) in enumerate(PROPS):
        coll = bpy.data.collections.new("DK_" + name)
        root.children.link(coll)
        rng = random.Random(900 + i)
        random.seed(900 + i)
        acc = Acc(name)
        fn(acc, rng)
        report[name] = acc.finish(coll)
        grp = bpy.data.objects.new("G_" + name, None)
        grp.empty_display_size = 0.2
        coll.objects.link(grp)
        grp.location = ((i % COLS) * PX, -(i // COLS) * PY, 0)
        for ob in list(coll.objects):
            if ob is not grp:
                ob.parent = grp
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    if show:
        try:
            scn.view_settings.view_transform = "Standard"
        except TypeError:
            pass
        gm = bpy.data.materials.get("DK_Sand") or bpy.data.materials.new("DK_Sand")
        gm.use_nodes = True
        b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*lin(hexc("DDB873")), 1)
        b.inputs["Roughness"].default_value = 1.0
        me = bpy.data.meshes.new("DK_Ground")
        rows = (len(PROPS) + COLS - 1) // COLS
        x1, y0 = COLS * PX + 2, -rows * PY - 2
        me.from_pydata([(-6, y0, 0), (x1, y0, 0), (x1, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(gm)
        scn.collection.objects.link(bpy.data.objects.new("DK_Ground", me))
        sun = bpy.data.objects.new("DK_Sun", bpy.data.lights.new("DK_Sun", "SUN"))
        sun.data.energy = 4.0
        sun.data.color = (1.0, 0.93, 0.8)
        sun.rotation_euler = (math.radians(52), 0, math.radians(35))
        scn.collection.objects.link(sun)
        w = bpy.data.worlds.get("DK_World") or bpy.data.worlds.new("DK_World")
        w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (*lin(hexc("CFE0EA")), 1)
        bg.inputs["Strength"].default_value = 1.0
        scn.world = w
    print("[DESERT KIT] tris:", report)
    return report


if not globals().get("DESERT_KIT_ONLY"):
    build()
