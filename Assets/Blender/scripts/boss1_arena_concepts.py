"""
Aetherspire Online - Floor 1 boss arena (Grovewarden, Verdant Glade) REDESIGN CONCEPTS (user 2026-12-07:
"make Boss 1 the same standard as the other floors, design 3 options in Blender, put Floor 2-3 next to them").
Same standard as the Boss 2 / Boss 3 arenas: 210 x 210 studs = 73.7 m square (H = 36.85 m), open fight square half-side 25.5 m (invisible wall,
every prop lives in the 11.35 m border band outside it), gates 7.7 m (22 studs) in the middle of the S side (in from the bridge) and the N side
(out to Floor 2), tallest props ~42 m (120 studs), Boss-1 ranges unchanged (wake 60 studs = 21.05 m, arena 69 studs = 24.2 m, drawn as rings).
Units metres (x 2.85 -> studs).  Floor 1 look = Lush Stylized forest (greens, purple spores, red thorns), boss = Grovewarden the Thornlord.
  A  Heartwood Ring      : four colossal World-Tree trunks in the corners, a living palisade of trunks, root-arch gates, hollow heartwood stumps E / W
  B  Thornlord Briar Court: giant stag-antler spires in the corners, antler-crown gates, briar-cane hedges + stake palisade, thorn spires E / W
  C  Spore Standing Stones: giant purple spore mushrooms in the corners, trilithon gates, menhir circle, ruined ivy arches E / W
Run inside Blender (set B1_ONLY = "A" / "B" / "C" before exec to build one):
  exec(open(r"<repo>/Assets/Blender/scripts/boss1_arena_concepts.py", encoding="utf-8").read())
Scene "Boss1Arena": collections Boss1_A / Boss1_B / Boss1_C (props), Boss1_Preview (ground, rings, labels), Boss1_Refs (Boss 2 + Boss 3 instances for comparison).
All colour keys start with "g_" so no shared material of the other arenas is recoloured.
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
if "seg3d" not in _ns or "Kit" not in _ns:
    _ns["DH_KIT_ONLY"] = True
    _ns["CAMP_KIT_ONLY"] = True
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), _ns)
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), _ns)

PAL.update({
    "g_bark": hexc("6A4B34"), "g_barkDark": hexc("3F2C1E"), "g_barkLight": hexc("8A6A48"),
    "g_leaf": hexc("4F9A45"), "g_leafDeep": hexc("2F6E3A"), "g_leafLight": hexc("86C45A"),
    "g_moss": hexc("6E9A52"), "g_vineG": hexc("4F8A44"),
    "g_spore": hexc("B07BFF"), "g_sporeCyan": hexc("7DFFD0"), "g_runeV": hexc("A98BFF"),
    "g_thornDark": hexc("26302A"), "g_thornMid": hexc("3A4A36"), "g_thornTip": hexc("E0463A"), "g_crystalG": hexc("5CFF7A"),
    "g_antler": hexc("D9CBA2"), "g_antlerDark": hexc("9C8A66"),
    "g_stone": hexc("9A9C8E"), "g_stoneDark": hexc("6D7166"), "g_stoneMoss": hexc("6F8E5C"),
    "g_capP": hexc("8A4FC2"), "g_capPD": hexc("5E3590"), "g_capSpot": hexc("F0C8FF"), "g_stem": hexc("EFE6CF"),
    "g_flower": hexc("F27FA0"), "g_gold": hexc("E3AE45"),
    "pv_gold": hexc("FFD070"), "pv_red": hexc("FF5A5A"), "pv_blue": hexc("70C0FF"), "pv_green": hexc("7CFF8A"),
    "pv_player": hexc("E8E8E8"), "pv_text": hexc("FFFFFF"),
})
GLOW.update({"g_spore", "g_sporeCyan", "g_runeV", "g_thornTip", "g_crystalG", "g_capSpot", "pv_gold", "pv_red", "pv_blue", "pv_green"})

H = 36.85
INNER = 25.5
BAND = H - INNER
GHW = 3.85
CORNER = INNER + 5.7
OFFS = {"A": -100.0, "B": 0.0, "C": 100.0}
NAMES = {"A": "A  Heartwood Ring", "B": "B  Thornlord Briar Court", "C": "C  Spore Standing Stones"}
SIDE_YAW = {"N": 0, "S": 180, "E": -90, "W": 90}
TAKEN = []


# ------------------------------------------------------------------ helpers
def gR(side):
    return rz(SIDE_YAW[side])


def gpos(side, u, d):
    return gR(side) @ Vector((u, INNER + d, 0))


def gout(side):
    return gR(side) @ Vector((0, 1, 0))


def gput(k, col, side, u, d, z, size, rotz=0.0, roty=0.0, bevel=0.0, jitter=0.0):
    p = gpos(side, u, d)
    M = gR(side) @ rz(rotz) @ Matrix.Rotation(math.radians(roty), 4, "Y")
    k.box(col, (p.x, p.y, z), size, M, bevel, jitter)


def g_ok(px, py):
    """is (px, py) a legal spot for a prop (outside the fight square, inside the arena, gate corridors free)?"""
    m = max(abs(px), abs(py))
    if m < INNER + 0.4 or m > H + 0.6:
        return False
    if abs(px) < 4.4 and abs(py) > INNER - 1:
        return False
    return True


def g_tube(k, col, pts, r0=0.3, r1=0.1, segs=7, radii=None, rot=0.0, cap=True):
    """round tube along a polyline (parallel-transport frame); radii = list per point or linear r0 -> r1"""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    t = bmesh.new()
    tan0 = (pts[1] - pts[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(tan0.z) < 0.9 else Vector((1, 0, 0))
    u = tan0.cross(ref).normalized()
    v = tan0.cross(u).normalized()
    prev = tan0
    rings = []
    for i, p in enumerate(pts):
        tan = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if i > 0:
            q = prev.rotation_difference(tan)
            u = q @ u
            v = q @ v
        prev = tan
        r = radii[i] if radii else r0 + (r1 - r0) * i / (n - 1)
        rings.append([t.verts.new(p + (u * math.cos(rot + j * math.tau / segs) + v * math.sin(rot + j * math.tau / segs)) * r) for j in range(segs)])
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(segs):
            t.faces.new((a[j], a[(j + 1) % segs], b[(j + 1) % segs], b[j]))
    if cap:
        t.faces.new(list(reversed(rings[0])))
        t.faces.new(rings[-1])
    k.merge(col, t)


def g_cone(k, col, base, tip, r, segs=5):
    base, tip = Vector(base), Vector(tip)
    ax = tip - base
    L = ax.length
    if L < 1e-5:
        return
    tan = ax / L
    ref = Vector((0, 0, 1)) if abs(tan.z) < 0.9 else Vector((1, 0, 0))
    u = tan.cross(ref).normalized()
    v = tan.cross(u).normalized()
    t = bmesh.new()
    ring = [t.verts.new(base + (u * math.cos(j * math.tau / segs) + v * math.sin(j * math.tau / segs)) * r) for j in range(segs)]
    ap = t.verts.new(tip)
    for j in range(segs):
        t.faces.new((ring[j], ring[(j + 1) % segs], ap))
    t.faces.new(list(reversed(ring)))
    k.merge(col, t)


def g_leaf(k, c, r, rnd, cols=("g_leaf", "g_leafLight", "g_leafDeep"), n=4, spread=0.7, squash=0.55, sat=None):
    """lush leaf cluster: a big blob + n satellites (sat = optional list of allowed angles)"""
    c = Vector(c)
    k.gem(cols[0], c, (r, r * 0.95, r * squash), segs=7, rings=4)
    for i in range(n):
        a = i * math.tau / n + rnd.uniform(-0.3, 0.3)
        p = c + Vector((math.cos(a) * r * spread, math.sin(a) * r * spread, rnd.uniform(-0.25, 0.35) * r * squash * 1.6))
        rr = r * rnd.uniform(0.5, 0.7)
        k.gem(cols[(i + 1) % len(cols)], p, (rr, rr, rr * squash * 1.1), segs=6, rings=3)


def g_bez(p0, p1, p2, p3, n=9):
    p0, p1, p2, p3 = map(Vector, (p0, p1, p2, p3))
    out = []
    for i in range(n):
        t = i / (n - 1)
        a = (1 - t) ** 3
        b = 3 * (1 - t) ** 2 * t
        c = 3 * (1 - t) * t * t
        d = t ** 3
        out.append(p0 * a + p1 * b + p2 * c + p3 * d)
    return out


def g_shroom(k, x, y, big, rnd, cap="g_capP", capd="g_capPD", n=4):
    for i in range(n):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0.1, 0.6) * big
        mx, my = x + math.cos(a) * d, y + math.sin(a) * d
        r = rnd.uniform(0.12, 0.26) * big
        hh = rnd.uniform(0.2, 0.5) * big
        k.cyl("g_stem", (mx, my, 0), r * 0.35, hh, segs=5, r_top=r * 0.28)
        k.gem(cap if i % 2 == 0 else capd, (mx, my, hh), (r, r, r * 0.55), segs=6, rings=3)


def g_rock(k, x, y, s, rnd, moss=True, cols=("g_stone", "g_stoneDark")):
    yaw = rnd.uniform(0, 90)
    col = rnd.choice(cols)
    k.box(col, (x, y, s * 0.32), (s * rnd.uniform(0.9, 1.3), s * rnd.uniform(0.8, 1.2), s * rnd.uniform(0.6, 0.85)), rz(yaw), bevel=s * 0.12, jitter=s * 0.12)
    if moss:
        k.gem("g_moss", (x + rnd.uniform(-0.15, 0.15) * s, y + rnd.uniform(-0.15, 0.15) * s, s * 0.6), (s * 0.5, s * 0.45, s * 0.12), segs=6, rings=3)


def g_bush(k, x, y, s, rnd, cols=("g_leaf", "g_leafLight", "g_leafDeep")):
    g_leaf(k, (x, y, s * 0.55), s, rnd, cols, n=3, spread=0.75, squash=0.7)


def edge_point(rnd, dlo, dhi, ucap=None):
    for _ in range(60):
        side = rnd.choice("NSEW")
        d = rnd.uniform(dlo, dhi)
        u = rnd.uniform(-(H - 2.0), H - 2.0)
        p = gpos(side, u, d)
        if not g_ok(p.x, p.y):
            continue
        if abs(p.x) < 12.5 and abs(p.y) > INNER - 1:   # gate structures
            continue
        if abs(p.y) < 8.5 and abs(p.x) > INNER - 1:    # E / W centrepieces
            continue
        if abs(p.x) > CORNER - 6.5 and abs(p.y) > CORNER - 6.5:  # corner centrepieces
            continue
        if any((p.x - tx) ** 2 + (p.y - ty) ** 2 < (tr + 0.9) ** 2 for (tx, ty, tr) in TAKEN):
            continue
        return p.x, p.y
    return None


def g_vouss(k, col, side, u, d, zs, r, depth, thick=0.65, n=9, bevel=0.03, skip=()):
    for i in range(n):
        if i in skip:
            continue
        th = math.pi * (i + 0.5) / n
        rr = r + thick / 2
        tang = math.pi * rr / n * 1.03
        gput(k, col, side, u + rr * math.cos(th), d, zs + rr * math.sin(th), (thick, depth, tang), roty=-math.degrees(th), bevel=bevel)


# ------------------------------------------------------------------ A: trees
def g_bigtree(k, x, y, h, r, cr, seed, inward=(0, 0), lod=1, roots=None, vines=14, canopy_shift=0.25, veins=True, bark="g_bark", barkd="g_barkDark"):
    rnd = random.Random(seed)
    base = Vector((x, y, 0))
    inv = Vector((inward[0], inward[1], 0))
    sway = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0))
    sway = sway.normalized() * r * 0.45 if sway.length > 0 else sway
    if inv.length > 0:
        sway -= inv.normalized() * r * 0.2
    fs = [0, 0.06, 0.16, 0.32, 0.5, 0.68, 0.85, 1.0] if lod else [0, 0.12, 0.4, 0.7, 1.0]

    def cen(f):
        return base + Vector((sway.x * f * f, sway.y * f * f, h * f))

    def rad(f):
        return r * (0.58 + 0.42 * (1 - f)) * (1 + 0.75 * max(0.0, 1 - f / 0.17) ** 2)

    g_tube(k, bark, [cen(f) for f in fs], radii=[rad(f) for f in fs], segs=9 if lod else 6, rot=rnd.uniform(0, 1))
    if lod:
        for i in range(5):  # bark ridges
            a0 = rnd.uniform(0, math.tau)
            pts = []
            for j in range(7):
                f = 0.03 + 0.8 * j / 6
                a = a0 + f * 1.2
                pr = rad(f) * 1.05
                pts.append(cen(f) + Vector((math.cos(a) * pr, math.sin(a) * pr, 0)))
            g_tube(k, barkd, pts, r * 0.17, r * 0.07, segs=4)
        if veins:  # glowing spore veins spiralling up the trunk
            for i in range(2):
                a0 = i * math.pi + rnd.uniform(0, 0.5)
                pts = []
                for j in range(8):
                    f = 0.05 + 0.73 * j / 7
                    a = a0 + f * 1.6
                    pr = rad(f) * 1.1
                    pts.append(cen(f) + Vector((math.cos(a) * pr, math.sin(a) * pr, 0)))
                g_tube(k, "g_sporeCyan", pts, r * 0.1, r * 0.05, segs=4)
    nr = roots if roots is not None else (7 if lod else 3)
    for i in range(nr):
        a = i * math.tau / nr + rnd.uniform(-0.25, 0.25)
        d = Vector((math.cos(a), math.sin(a), 0))
        reach = rnd.uniform(2.5, 3.4) * r
        while reach > 1.4 * r and not g_ok(x + d.x * (reach + r * 0.4), y + d.y * (reach + r * 0.4)):
            reach -= 0.4 * r
        if not g_ok(x + d.x * (reach + r * 0.4), y + d.y * (reach + r * 0.4)):
            continue
        pts = [base + d * r * 0.6 + Vector((0, 0, r * 3.2)), base + d * (r * 0.6 + reach * 0.35) + Vector((0, 0, r * 1.9)),
               base + d * (r * 0.6 + reach * 0.7) + Vector((0, 0, r * 0.6)), base + d * (r * 0.4 + reach) + Vector((0, 0, -0.15))]
        g_tube(k, bark if i % 2 else barkd, pts, r * 0.42, r * 0.12, segs=5 if lod else 4)
    top = cen(1.0) + Vector((0, 0, 0.6))
    shift = -inv.normalized() * cr * canopy_shift if inv.length > 0 else Vector((0, 0, 0))
    ctr = top + shift
    cols = ("g_leaf", "g_leafLight", "g_leafDeep")
    g_leaf(k, ctr + Vector((0, 0, cr * 0.15)), cr, rnd, cols, n=5 if lod else 3)
    if lod:
        g_leaf(k, ctr + Vector((0, 0, -cr * 0.45)), cr * 0.82, rnd, ("g_leafDeep", "g_leaf"), n=5, spread=0.85)
        for i in range(5):
            a = i * math.tau / 5 + rnd.uniform(-0.3, 0.3)
            dvec = Vector((math.cos(a), math.sin(a), 0))
            if inv.length > 0 and dvec.dot(inv.normalized()) > 0.35:
                continue
            g_leaf(k, ctr + dvec * cr * 0.9 + Vector((0, 0, -rnd.uniform(0.1, 0.6) * cr * 0.5)), cr * rnd.uniform(0.45, 0.55), rnd, cols, n=3)
        for i in range(6):  # glowing spore motes in the canopy
            a = rnd.uniform(0, math.tau)
            rr = rnd.uniform(0.4, 1.0) * cr
            k.gem("g_spore", ctr + Vector((math.cos(a) * rr, math.sin(a) * rr, -rnd.uniform(0.3, 1.0) * cr * 0.5)), (0.25, 0.25, 0.3), segs=5, rings=3)
    for i in range(vines):
        a = rnd.uniform(0, math.tau)
        rr = rnd.uniform(0.35, 0.95) * cr
        sx, sy = ctr.x + math.cos(a) * rr, ctr.y + math.sin(a) * rr
        if not g_ok(sx, sy):
            continue
        z0 = ctr.z - cr * 0.3
        L = rnd.uniform(5, max(5.5, min(14, z0 - 2)))
        sw = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0))
        g_tube(k, "g_vineG", [(sx, sy, z0), (sx + sw.x * 0.5, sy + sw.y * 0.5, z0 - L * 0.5), (sx + sw.x * 1.6, sy + sw.y * 1.6, z0 - L)], 0.16, 0.05, segs=4)
        if i % 4 == 0:
            k.gem("g_spore", (sx + sw.x * 1.6, sy + sw.y * 1.6, z0 - L), (0.2, 0.2, 0.26), segs=5, rings=3)
    k.gem("g_moss", base + Vector((0, 0, 0.3)), (r * 2.2, r * 2.0, 0.6), segs=8, rings=3)
    TAKEN.append((x, y, r * 1.8))


def hollow_A(k, side, rnd):
    """heartwood stump: broken ring of staves with a doorway toward the arena, glowing heart seed inside"""
    c = gpos(side, 0, 5.6)
    toward = -gout(side)
    R = 5.3
    n = 16
    for i in range(n):
        a = i * math.tau / n + 0.1
        d = Vector((math.cos(a), math.sin(a), 0))
        h = rnd.uniform(20, 32)
        pos = c + d * R
        wide = 2 * R * math.sin(math.pi / n) * 1.12
        col = "g_bark" if i % 2 else "g_barkDark"
        if d.dot(toward) > 0.8:
            z0 = 9.5
            k.box(col, (pos.x, pos.y, (z0 + h * 0.8) / 2 + 0.2), (wide, 1.5, h * 0.8 - z0), rz(math.degrees(a) + 90), bevel=0.06, jitter=0.1)
            continue
        k.box(col, (pos.x, pos.y, h / 2), (wide, 1.5, h), rz(math.degrees(a) + 90), bevel=0.06, jitter=0.12)
        if i % 3 == 0:
            g_leaf(k, (pos.x, pos.y, h + 0.4), 1.6, rnd, n=3)
    p = c + toward * R
    k.box("g_barkLight", (p.x, p.y, 9.8), (6.4, 1.8, 1.0), rz(math.degrees(math.atan2(toward.y, toward.x)) + 90 - 90), bevel=0.05)
    k.cyl("g_barkDark", (c.x, c.y, 0), R - 0.9, 0.12, segs=14)
    k.cyl("g_spore", (c.x, c.y, 0.1), 3.6, 0.06, segs=14)
    k.gem("g_sporeCyan", (c.x, c.y, 4.6), (1.2, 1.2, 1.9), segs=7, rings=4)
    for i in range(7):
        a = rnd.uniform(0, math.tau)
        rr = rnd.uniform(1.6, 3.4)
        k.gem("g_spore", (c.x + math.cos(a) * rr, c.y + math.sin(a) * rr, rnd.uniform(1.5, 8)), (0.18, 0.18, 0.22), segs=5, rings=3)
    for i in range(6):  # roots flaring out
        a = i * math.tau / 6 + 0.5
        d = Vector((math.cos(a), math.sin(a), 0))
        if d.dot(toward) > 0.3:
            continue
        end = c + d * (R + 4.0)
        if not g_ok(end.x, end.y):
            continue
        g_tube(k, "g_bark", [c + d * (R - 0.3) + Vector((0, 0, 4.5)), c + d * (R + 1.4) + Vector((0, 0, 2.4)), c + d * (R + 2.8) + Vector((0, 0, 0.7)), end + Vector((0, 0, -0.15))], 1.0, 0.25, segs=5)
    for i in range(10):  # hanging vines on the rim
        a = rnd.uniform(0, math.tau)
        d = Vector((math.cos(a), math.sin(a), 0))
        if d.dot(toward) > 0.8:
            continue
        q = c + d * (R + 0.9)
        L = rnd.uniform(5, 11)
        g_tube(k, "g_vineG", [(q.x, q.y, 24), (q.x, q.y, 24 - L * 0.5), (q.x + 0.3, q.y, 24 - L)], 0.15, 0.05, segs=4)
    TAKEN.append((c.x, c.y, R + 2))


def gate_A(k, side, rnd, seed):
    for s in (-1, 1):
        p = gpos(side, s * 7.8, 5.7)
        out = gout(side)
        g_bigtree(k, p.x, p.y, 34, 2.3, 6.2, seed + (3 if s > 0 else 0), inward=(-out.x, -out.y), lod=1, vines=12)
    hw = GHW + 0.25
    for dd, rr in ((4.7, 1.05), (6.8, 1.05)):  # two interlaced root arches
        pts3 = []
        for z in (0.0, 3.5, 7.0):
            pts3.append((-hw, dd, z))
        for i in range(1, 10):
            th = math.pi * i / 10
            pts3.append((-hw * math.cos(th), dd + (0.35 if i % 2 else -0.35), 7.0 + 6.5 * math.sin(th)))
        for z in (7.0, 3.5, 0.0):
            pts3.append((hw, dd, z))
        pts = []
        for (u, d_, z) in pts3:
            q = gpos(side, u, d_)
            pts.append((q.x, q.y, z))
        g_tube(k, "g_bark" if dd < 5 else "g_barkDark", pts, rr, rr * 0.75, segs=6)
    # lintel root beam between the gate trees + hanging vines and lanterns
    a_, b_ = gpos(side, -7.8, 5.7), gpos(side, 7.8, 5.7)
    mid = (a_ + b_) / 2
    g_tube(k, "g_bark", [(a_.x, a_.y, 19.0), ((a_.x + mid.x) / 2, (a_.y + mid.y) / 2, 18.0), (mid.x, mid.y, 17.6), ((b_.x + mid.x) / 2, (b_.y + mid.y) / 2, 18.0), (b_.x, b_.y, 19.0)], 1.05, 0.9, segs=6)
    for i in range(7):
        u = -6.4 + i * 2.13
        q = gpos(side, u, 5.7)
        L = rnd.uniform(3, 6.5)
        g_tube(k, "g_vineG", [(q.x, q.y, 17.4), (q.x, q.y, 17.4 - L * 0.5), (q.x, q.y, 17.4 - L)], 0.13, 0.05, segs=4)
        k.gem("g_spore" if i % 2 else "g_sporeCyan", (q.x, q.y, 17.4 - L), (0.3, 0.3, 0.4), segs=6, rings=3)


def palisade_A(k, side, rnd, seed):
    gate = side in "NS"
    lo = 12.0 if gate else 9.8
    inward = -gout(side)
    for sgn in (-1, 1):
        u = lo + rnd.uniform(0, 1.2)
        while u < 23.5:
            row2 = rnd.random() < 0.3
            d = rnd.uniform(7.0, 8.6) if row2 else rnd.uniform(2.4, 4.2)
            p = gpos(side, sgn * u, d)
            h = rnd.uniform(18, 26) if row2 else rnd.uniform(13, 20)
            g_bigtree(k, p.x, p.y, h, rnd.uniform(0.9, 1.35), rnd.uniform(3.0, 4.3), seed + int(u * 10) + (7 if sgn > 0 else 0), inward=(inward.x, inward.y), lod=0, vines=3, canopy_shift=0.35)
            u += rnd.uniform(2.9, 3.7)


# ------------------------------------------------------------------ B: thorns
def g_antler(k, base, out, hgt, sweep, perp, rnd, tines=4, r0=1.3, flip=1):
    base = Vector(base)
    N = 9
    pts = []
    for i in range(N):
        t = i / (N - 1)
        off = out * (sweep * math.sin(t * math.pi * 0.5)) + perp * (math.sin(t * 4.0) * 0.5 * flip)
        pts.append(base + off + Vector((0, 0, hgt * t)))
    rads = [r0 * (1 - 0.78 * i / (N - 1)) for i in range(N)]
    g_tube(k, "g_antler", pts, radii=rads, segs=6)
    for j, t in enumerate((0.28, 0.44, 0.60, 0.76)[:tines]):
        i = int(round(t * (N - 1)))
        p = pts[i]
        dirv = (perp * flip * (1 if j % 2 == 0 else -1) * 0.9 + out * 0.5).normalized()
        L = hgt * rnd.uniform(0.18, 0.26) * (1.0 - 0.45 * t)
        tp = [p, p + dirv * L * 0.35 + Vector((0, 0, L * 0.25)), p + dirv * L * 0.7 + Vector((0, 0, L * 0.65)), p + dirv * L * 0.85 + Vector((0, 0, L))]
        rr0 = rads[i] * 0.62
        g_tube(k, "g_antler" if j % 2 else "g_antlerDark", tp, rr0, 0.16, segs=5)
        g_cone(k, "g_thornTip", tp[-1], tp[-1] + (tp[-1] - tp[-2]).normalized() * 1.9, 0.24)
        k.gem("g_antlerDark", p, (rr0 * 1.4, rr0 * 1.4, rr0 * 1.2), segs=5, rings=3)
    g_cone(k, "g_thornTip", pts[-1], pts[-1] + (pts[-1] - pts[-2]).normalized() * 3.0, rads[-1] * 1.1)


def spire_B(k, sx, sy, rnd):
    cx, cy = sx * CORNER, sy * CORNER
    out = Vector((sx, sy, 0)).normalized()
    perp = Vector((-out.y, out.x, 0))
    k.gem("g_barkDark", (cx, cy, 0.2), (4.8, 4.8, 1.8), segs=8, rings=4)
    for s_ in (-1, 1):
        ang = s_ * 0.55
        o2 = out * math.cos(ang) + perp * math.sin(ang)
        g_antler(k, Vector((cx, cy, 0.8)) + perp * s_ * 1.4, o2, 38, 5.0, perp, rnd, 4, 2.1, flip=s_)
    for i in range(12):  # armour spikes round the foot
        a = i * math.tau / 12 + 0.2
        d = Vector((math.cos(a), math.sin(a), 0))
        if not g_ok(cx + d.x * 4.8, cy + d.y * 4.8):
            continue
        tip = Vector((cx + d.x * 4.9, cy + d.y * 4.9, rnd.uniform(3, 6)))
        g_cone(k, "g_thornDark", (cx + d.x * 3.7, cy + d.y * 3.7, 0), tip, 0.85, segs=5)
        g_cone(k, "g_thornTip", tip - Vector((0, 0, 0.8)) + d * 0.15, tip + d * 0.45 + Vector((0, 0, 0.5)), 0.3, segs=4)
    for i in range(6):  # glowing cracks on the mound
        a = i * math.tau / 6 + 0.4
        k.box("g_crystalG", (cx + math.cos(a) * 3.1, cy + math.sin(a) * 3.1, 1.3), (1.9, 0.12, 0.12), rz(math.degrees(a)))
    TAKEN.append((cx, cy, 5.4))


def g_cane(k, x, y, out, hgt, rnd):
    base = Vector((x, y, 0))
    perp = Vector((-out.y, out.x, 0))
    curve = rnd.uniform(1.5, 4.0)
    N = 7
    pts = [base + out * curve * (i / (N - 1)) ** 2 + perp * math.sin(i / (N - 1) * 3 + x) * 0.6 + Vector((0, 0, hgt * i / (N - 1))) for i in range(N)]
    g_tube(k, "g_thornDark" if rnd.random() < 0.7 else "g_thornMid", pts, radii=[0.6 * (1 - 0.82 * i / (N - 1)) for i in range(N)], segs=5)
    ph = rnd.uniform(0, 6)
    for i in range(1, N - 1):
        a = i * 2.1 + ph
        dv = Vector((math.cos(a), math.sin(a), 0.35)).normalized()
        g_cone(k, "g_thornTip" if i % 2 else "g_thornDark", pts[i], pts[i] + dv * 1.3, 0.2, segs=4)
    g_cone(k, "g_thornTip", pts[-1], pts[-1] + (pts[-1] - pts[-2]).normalized() * 1.6, 0.14, segs=4)


def thorn_pillar(k, p, hgt, r, rnd):
    zs = [0, 4, 9, 15, 21, 27, hgt]
    pts = [(p.x, p.y, z) for z in zs]
    g_tube(k, "g_thornDark", pts, radii=[r * 1.25, r * 1.05, r, r * 0.9, r * 0.8, r * 0.7, r * 0.65], segs=7)
    for h_ in (0, 1):  # two thorny helices round the shaft
        hp = []
        for j in range(10):
            f = j / 9
            a = h_ * math.pi + f * 5.5
            rr = (r * 1.1 - 0.4 * f * r) + 0.1
            hp.append((p.x + math.cos(a) * rr, p.y + math.sin(a) * rr, 1.0 + f * (hgt - 3)))
        g_tube(k, "g_thornMid", hp, 0.3, 0.16, segs=4)
    for z in (5, 10, 15, 20, 25, 30):
        if z > hgt - 2:
            continue
        for j in range(5):
            a = j * math.tau / 5 + z * 0.7
            rr = r * (1.0 - 0.3 * z / hgt)
            dv = Vector((math.cos(a), math.sin(a), 0.25)).normalized()
            q = Vector((p.x + math.cos(a) * rr, p.y + math.sin(a) * rr, z))
            g_cone(k, "g_thornTip" if j % 2 else "g_thornDark", q, q + dv * 1.7, 0.3, segs=4)
    k.cyl("g_antlerDark", (p.x, p.y, hgt), r * 0.95, 0.8, segs=7, r_top=r * 1.15)
    k.gem("g_crystalG", (p.x, p.y, hgt + 2.2), (1.1, 1.1, 1.9), segs=6, rings=4)


def gate_B(k, side, rnd):
    for s in (-1, 1):
        p = gpos(side, s * 7.6, 5.6)
        thorn_pillar(k, p, 34.0, 2.2, rnd)
        # antler arch over the gate: grows from the pillar and meets the other one above the passage
        P0, P1, P2, P3 = (s * 6.0, 19.0), (s * 6.4, 28.0), (s * 3.2, 32.5), (s * 0.3, 29.5)
        pts = []
        for q in g_bez((P0[0], 5.6, P0[1]), (P1[0], 5.6, P1[1]), (P2[0], 5.6, P2[1]), (P3[0], 5.6, P3[1]), 9):
            w = gpos(side, q.x, q.y)
            pts.append((w.x, w.y, q.z))
        g_tube(k, "g_antler", pts, 1.25, 0.55, segs=6)
        for j in range(1, 7, 2):  # tines rising from the arch
            base = Vector(pts[j])
            dv = Vector((0, 0, 1)) + gout(side) * rnd.uniform(-0.4, 0.4)
            L = rnd.uniform(3.5, 5.5)
            tip = base + dv.normalized() * L
            g_tube(k, "g_antlerDark", [base, base + dv.normalized() * L * 0.5, tip], 0.42, 0.14, segs=5)
            g_cone(k, "g_thornTip", tip, tip + dv.normalized() * 1.6, 0.2, segs=4)
        # outer antler spire next to each pillar (taller than the pillar)
        ob = gpos(side, s * 14.2, 3.4)
        out = gout(side)
        perp = Vector((-out.y, out.x, 0))
        k.gem("g_barkDark", (ob.x, ob.y, 0.2), (2.6, 2.6, 1.3), segs=7, rings=3)
        g_antler(k, Vector((ob.x, ob.y, 0.5)), out * 0.7 + perp * s * 0.4, 37, 3.5, perp, rnd, 3, 1.3, flip=s)
    mid = gpos(side, 0, 5.6)
    g_tube(k, "g_thornMid", [(mid.x, mid.y, 29.3), (mid.x, mid.y, 26.5), (mid.x, mid.y, 24.0)], 0.1, 0.07, segs=4)
    k.gem("g_crystalG", (mid.x, mid.y, 23.2), (0.55, 0.55, 0.8), segs=6, rings=4)


def briar_B(k, side, rnd):
    gate = side in "NS"
    lo = 10.6 if gate else 10.2
    out = gout(side)
    for sgn in (-1, 1):
        u = lo + rnd.uniform(0, 0.8)
        while u < 24.0:
            d = rnd.uniform(3.0, 8.0)
            p = gpos(side, sgn * u, d)
            if g_ok(p.x, p.y):
                g_cane(k, p.x, p.y, out, rnd.uniform(11, 19), rnd)
                TAKEN.append((p.x, p.y, 0.9))
            u += rnd.uniform(2.0, 2.9)
        u = lo - 3.0 + rnd.uniform(0, 1.0)
        while u < 24.5:  # stake palisade along the wall line
            p = gpos(side, sgn * u, rnd.uniform(0.7, 1.5))
            if g_ok(p.x, p.y) and not (gate and u < lo - 2.5):
                hh = rnd.uniform(5.5, 11.5)
                lean = out * rnd.uniform(0.2, 1.2)
                tip = Vector((p.x, p.y, hh)) + lean
                g_cone(k, "g_thornDark", (p.x, p.y, 0), tip, 0.75, segs=5)
                g_cone(k, "g_thornTip", tip - Vector((0, 0, 1.3)) + lean * 0.12, tip + Vector((0, 0, 0.1)), 0.24, segs=4)
            u += rnd.uniform(1.7, 2.3)


def spire_E(k, side, rnd):
    """briar spire: twin spiralling thorn columns round a dark core, glowing red heart on top"""
    c = gpos(side, 0, 5.6)
    k.gem("g_barkDark", (c.x, c.y, 0.2), (4.6, 4.6, 1.7), segs=8, rings=4)
    hg = 36.0
    zs = [0, 5, 11, 18, 25, 31, hg]
    g_tube(k, "g_thornDark", [(c.x, c.y, z) for z in zs], radii=[2.2, 1.9, 1.6, 1.35, 1.1, 0.9, 0.7], segs=7)
    for h_ in range(3):
        pts = []
        for j in range(14):
            f = j / 13
            a = h_ * math.tau / 3 + f * 9.0
            rr = 3.1 * (1 - 0.65 * f) + 0.3
            pts.append((c.x + math.cos(a) * rr, c.y + math.sin(a) * rr, 0.5 + f * (hg - 3)))
        g_tube(k, "g_thornMid" if h_ % 2 else "g_antlerDark", pts, 0.55, 0.2, segs=5)
        for j in range(2, 14, 3):
            a = h_ * math.tau / 3 + j / 13 * 9.0
            q = Vector(pts[j])
            dv = Vector((math.cos(a), math.sin(a), 0.4)).normalized()
            g_cone(k, "g_thornTip", q, q + dv * 2.0, 0.32, segs=4)
    for i in range(8):  # crown of small tines round the heart
        a = i * math.tau / 8
        q = Vector((c.x + math.cos(a) * 0.9, c.y + math.sin(a) * 0.9, hg))
        g_cone(k, "g_antler", q, q + Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 4.6)), 0.34, segs=4)
    k.gem("g_crystalG", (c.x, c.y, hg + 2.2), (1.3, 1.3, 2.7), segs=7, rings=4)
    for i in range(6):
        a = i * math.tau / 6
        d = Vector((math.cos(a), math.sin(a), 0))
        e = c + d * 6.2
        if g_ok(e.x, e.y):
            g_tube(k, "g_bark", [c + d * 1.8 + Vector((0, 0, 3.0)), c + d * 3.6 + Vector((0, 0, 1.6)), e + Vector((0, 0, -0.1))], 0.8, 0.22, segs=5)
    TAKEN.append((c.x, c.y, 6.5))


# ------------------------------------------------------------------ C: standing stones + spore mushrooms
def g_menhir(k, x, y, h, r, rnd, glyph=True, segs=6):
    rot = rnd.uniform(0, 1)
    k.cyl("g_stoneDark", (x, y, 0), r * 1.45, 0.5, segs=segs, r_top=r * 1.3, rot=rot)
    k.cyl("g_stone", (x, y, 0.5), r, h - 0.5, segs=segs, r_top=r * 0.6, rot=rot)
    k.gem("g_stoneMoss", (x, y, h), (r * 0.62, r * 0.62, r * 0.42), segs=6, rings=3)
    k.gem("g_moss", (x + rnd.uniform(-0.2, 0.2), y + rnd.uniform(-0.2, 0.2), 0.7), (r * 1.25, r * 1.2, 0.5), segs=7, rings=3)
    if glyph:
        for z in (h * 0.3, h * 0.5, h * 0.7):
            rr = r * (1 - 0.4 * (z - 0.5) / (h - 0.5)) * math.cos(math.pi / segs) + 0.03
            for f in range(segs):
                a = rot + (f + 0.5) * math.tau / segs
                k.box("g_runeV", (x + math.cos(a) * rr, y + math.sin(a) * rr, z), (0.07, r * 0.45, 0.5), rz(math.degrees(a)))
    TAKEN.append((x, y, r * 1.5))


def g_giantshroom(k, x, y, h, rcap, rnd, tilt):
    top = Vector((x + tilt.x, y + tilt.y, h))
    mid = Vector((x + tilt.x * 0.3, y + tilt.y * 0.3, h * 0.5))
    g_tube(k, "g_stem", [(x, y, 0), mid, top - Vector((0, 0, 0.5))], radii=[2.9, 2.0, 1.5], segs=8)
    k.gem("g_stem", (x, y, 0.3), (3.0, 3.0, 1.5), segs=8, rings=3)
    k.gem("g_capP", top + Vector((0, 0, rcap * 0.15)), (rcap, rcap, rcap * 0.5), segs=10, rings=5)
    k.ring("g_capPD", top + Vector((0, 0, -0.15)), rcap * 0.98, rcap * 0.7, 0.4, segs=12)
    k.cyl("g_stem", top + Vector((0, 0, -0.4)), rcap * 0.55, 0.18, segs=12, r_top=rcap * 0.28)
    k.ring("g_sporeCyan", top + Vector((0, 0, -0.65)), rcap * 0.8, rcap * 0.72, 0.06, segs=12)
    for i in range(14):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0.15, 0.8) * rcap
        zz = top.z + rcap * 0.15 + rcap * 0.5 * math.sqrt(max(0.0, 1 - (d / rcap) ** 2)) * 0.97
        k.gem("g_capSpot", (top.x + math.cos(a) * d, top.y + math.sin(a) * d, zz), (rcap * 0.09, rcap * 0.09, rcap * 0.05), segs=5, rings=3)
    for t in (0.3, 0.55, 0.75):
        c = Vector((x + tilt.x * t * 0.9, y + tilt.y * t * 0.9, h * t))
        a = rnd.uniform(0, math.tau)
        k.gem("g_capPD", c + Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, 0)), (1.3, 1.3, 0.34), segs=6, rings=3)
    for i in range(6):
        a = rnd.uniform(0, math.tau)
        rr = rnd.uniform(0.3, 1.0) * rcap
        k.gem("g_sporeCyan", (top.x + math.cos(a) * rr, top.y + math.sin(a) * rr, top.z - rnd.uniform(1.5, 5)), (0.18, 0.18, 0.22), segs=5, rings=3)
    g_shroom(k, x + 3.0, y - 2.0, 2.2, rnd, n=5)
    TAKEN.append((x, y, 4.2))


def gate_C(k, side, rnd):
    for s in (-1, 1):
        p = gpos(side, s * 7.2, 5.6)
        k.cyl("g_stoneDark", (p.x, p.y, 0), 3.3, 0.7, segs=6, r_top=3.0, rot=0.2)
        k.cyl("g_stone", (p.x, p.y, 0.7), 2.3, 29.3, segs=6, r_top=1.75, rot=0.2)
        for z in (7, 13, 19, 25):
            k.ring("g_stoneDark", (p.x, p.y, z), 2.2 - 0.0125 * (z - 0.7), 1.2, 0.35, segs=6, rot=0.2)
            rr = (2.3 - 0.55 * (z - 0.7) / 29.3) * math.cos(math.pi / 6) + 0.03
            for f in range(6):
                a = 0.2 + (f + 0.5) * math.tau / 6
                k.box("g_runeV", (p.x + math.cos(a) * rr, p.y + math.sin(a) * rr, z + 2.6), (0.07, 1.0, 1.4), rz(math.degrees(a)))
        for i in range(5):
            a = rnd.uniform(0, math.tau)
            k.gem("g_moss", (p.x + math.cos(a) * 1.9, p.y + math.sin(a) * 1.9, rnd.uniform(3, 24)), (0.9, 0.9, 0.4), segs=6, rings=3)
        # flank menhir
        q = gpos(side, s * 14.8, 4.4)
        g_menhir(k, q.x, q.y, 36.0, 1.9, rnd)
    gput(k, "g_stone", side, 0.0, 5.6, 32.0, (19.2, 4.2, 4.0), bevel=0.2)
    gput(k, "g_stoneDark", side, 0.0, 5.6, 34.4, (17.0, 3.7, 1.0), bevel=0.1)
    for dd, sg in ((3.46, 1), (7.74, -1)):
        gput(k, "g_runeV", side, 0.0, dd, 32.0, (15.0, 0.07, 0.7))
        gput(k, "g_runeV", side, 0.0, dd, 30.6, (9.0, 0.07, 0.3))
        for i in range(5):
            gput(k, "g_runeV", side, -6.0 + i * 3.0, dd, 33.4, (0.5, 0.07, 0.5), rotz=0.0)
    for i in range(9):
        u = -7.2 + i * 1.8
        q = gpos(side, u, 5.6 + rnd.uniform(-1.4, 1.4))
        L = rnd.uniform(3, 7)
        g_tube(k, "g_vineG", [(q.x, q.y, 29.9), (q.x, q.y, 29.9 - L * 0.5), (q.x + 0.2, q.y, 29.9 - L)], 0.14, 0.05, segs=4)
    for i in range(5):
        q = gpos(side, rnd.uniform(-8, 8), 5.6 + rnd.uniform(-1.3, 1.3))
        k.gem("g_moss", (q.x, q.y, 34.9), (1.4, 1.2, 0.5), segs=6, rings=3)
    m = gpos(side, 0, 5.6)
    k.gem("g_sporeCyan", (m.x, m.y, 39.0), (1.5, 1.5, 1.9), segs=7, rings=4)
    for i in range(5):
        a = i * math.tau / 5
        k.gem("g_spore", (m.x + math.cos(a) * 2.8, m.y + math.sin(a) * 2.8, 39.0 + math.sin(a * 2) * 0.8), (0.3, 0.3, 0.4), segs=5, rings=3)


def arch_C(k, side, rnd):
    """ruined ivy arch with a glowing altar underneath"""
    d = 5.6
    for s in (-1, 1):
        gput(k, "g_stoneDark", side, s * 5.4, d, 0.3, (2.8, 2.8, 0.6), bevel=0.05)
        gput(k, "g_stone", side, s * 5.4, d, 6.3 if s < 0 else 9.0, (1.9, 1.9, 12.0 if s < 0 else 17.4), bevel=0.06, jitter=0.05)
        for z in (3, 7, 11):
            gput(k, "g_stoneDark", side, s * 5.4, d, z, (2.15, 2.15, 0.3), bevel=0.03)
    g_vouss(k, "g_stone", side, 0.0, d, 17.0, 4.4, 1.9, n=11, skip=(0, 1, 9, 10) if rnd.random() < 0.5 else (0, 1, 2, 10))
    for i in range(4):  # fallen blocks
        q = gpos(side, rnd.uniform(-4, 4), d + rnd.uniform(-1.8, 1.8))
        k.box("g_stone", (q.x, q.y, 0.5), (rnd.uniform(1.3, 2.0), 1.1, 1.0), rz(rnd.uniform(0, 90)), bevel=0.1, jitter=0.05)
    for i in range(10):
        s = rnd.choice((-1, 1))
        q = gpos(side, s * 5.4 + rnd.uniform(-1, 1), d + rnd.uniform(-1.3, 1.3))
        L = rnd.uniform(4, 11)
        top = rnd.uniform(8, 16)
        g_tube(k, "g_vineG", [(q.x, q.y, top), (q.x, q.y, top - L * 0.5), (q.x, q.y, max(0.3, top - L))], 0.15, 0.06, segs=4)
        k.gem("g_leaf", (q.x, q.y, top), (0.6, 0.6, 0.4), segs=6, rings=3)
    c = gpos(side, 0, d)
    k.cyl("g_stoneDark", (c.x, c.y, 0), 1.8, 0.5, segs=8, r_top=1.5)
    k.cyl("g_stone", (c.x, c.y, 0.5), 1.25, 1.5, segs=8, r_top=1.1)
    k.gem("g_sporeCyan", (c.x, c.y, 3.3), (0.8, 0.8, 1.1), segs=7, rings=4)
    TAKEN.append((c.x, c.y, 7))


def circle_C(k, side, rnd):
    gate = side in "NS"
    lo = 17.5 if gate else 12.0
    for sgn in (-1, 1):
        u = lo + rnd.uniform(0, 1)
        while u < 24.0:
            d = rnd.uniform(1.8, 8.8)
            p = gpos(side, sgn * u, d)
            if g_ok(p.x, p.y) and not any((p.x - tx) ** 2 + (p.y - ty) ** 2 < (tr + 1.6) ** 2 for (tx, ty, tr) in TAKEN):
                g_menhir(k, p.x, p.y, rnd.uniform(7, 19), rnd.uniform(0.9, 1.45), rnd)
            u += rnd.uniform(3.2, 4.4)
        u = lo - 1.5
        while u < 24.0:  # low ruined wall pieces
            p = gpos(side, sgn * u, rnd.uniform(0.8, 1.6))
            if g_ok(p.x, p.y) and not any((p.x - tx) ** 2 + (p.y - ty) ** 2 < (tr + 1.0) ** 2 for (tx, ty, tr) in TAKEN):
                L = rnd.uniform(3.0, 5.5)
                nn = rnd.randint(2, 4)
                for j in range(nn):
                    gput(k, "g_stone" if j % 2 else "g_stoneDark", side, sgn * u, rnd.uniform(0.8, 1.6) + 0, 0.5 + 0.55 * j, (L * (1 - 0.15 * j), 1.1, 1.1), bevel=0.08, jitter=0.05)
                k.gem("g_moss", (p.x, p.y, 0.5 + 0.55 * nn), (L * 0.35, 0.6, 0.2), segs=6, rings=3)
                TAKEN.append((p.x, p.y, L * 0.5))
            u += rnd.uniform(5.5, 7.5)


# ------------------------------------------------------------------ the three builders
def floor_A(k):
    k.cyl("g_moss", (0, 0, 0), 7.4, 0.05, segs=28)
    k.cyl("g_barkDark", (0, 0, 0.05), 6.3, 0.04, segs=28)
    k.cyl("g_leafLight", (0, 0, 0.09), 3.4, 0.03, segs=28)
    k.ring("g_sporeCyan", (0, 0, 0.05), 5.5, 5.2, 0.05, segs=28)
    for i in range(8):
        a = i * math.tau / 8
        k.box("g_bark", (math.cos(a) * 12.5, math.sin(a) * 12.5, 0.04), (9.0, 0.7, 0.05), rz(math.degrees(a)))
        k.box("g_sporeCyan", (math.cos(a) * 9.0, math.sin(a) * 9.0, 0.06), (2.6, 0.18, 0.05), rz(math.degrees(a)))
    k.gem("g_spore", (0, 0, 0.1), (1.3, 1.3, 0.05), segs=10, rings=3)


def floor_B(k):
    k.cyl("g_thornDark", (0, 0, 0), 7.6, 0.05, segs=28)
    k.ring("g_crystalG", (0, 0, 0.05), 7.2, 6.8, 0.05, segs=28)
    k.cyl("g_barkDark", (0, 0, 0.05), 5.4, 0.04, segs=28)
    for i in range(12):
        a = i * math.tau / 12
        k.box("g_crystalG", (math.cos(a) * 9.8, math.sin(a) * 9.8, 0.05), (3.6, 0.3, 0.05), rz(math.degrees(a)))
        g_cone(k, "g_thornDark", (math.cos(a) * 8.0, math.sin(a) * 8.0, 0.0), (math.cos(a) * 12.6, math.sin(a) * 12.6, 0.07), 0.5, segs=4)
    k.gem("g_crystalG", (0, 0, 0.1), (1.2, 1.2, 0.05), segs=10, rings=3)


def floor_C(k):
    k.cyl("g_stoneDark", (0, 0, 0), 7.8, 0.05, segs=24)
    k.ring("g_runeV", (0, 0, 0.05), 7.3, 6.9, 0.05, segs=24)
    k.cyl("g_stone", (0, 0, 0.05), 5.6, 0.04, segs=24)
    k.ring("g_runeV", (0, 0, 0.09), 3.6, 3.3, 0.04, segs=24)
    for i in range(12):
        a = i * math.tau / 12
        k.box("g_stoneDark", (math.cos(a) * 11.5, math.sin(a) * 11.5, 0.04), (2.2, 0.9, 0.05), rz(math.degrees(a) + 90), bevel=0.02)
        k.box("g_runeV", (math.cos(a) * 11.5, math.sin(a) * 11.5, 0.07), (0.9, 0.18, 0.04), rz(math.degrees(a) + 90))
    k.gem("g_spore", (0, 0, 0.1), (1.2, 1.2, 0.05), segs=10, rings=3)


def dress(k, rnd, kind):
    for i in range(34):
        p = edge_point(rnd, 0.6, 7.5)
        if not p:
            continue
        if kind == "B":
            g_bush(k, p[0], p[1], rnd.uniform(0.9, 1.7), rnd, ("g_thornDark", "g_thornMid", "g_leafDeep"))
        else:
            g_bush(k, p[0], p[1], rnd.uniform(0.9, 1.8), rnd)
        TAKEN.append((p[0], p[1], 1.0))
    for i in range(24):
        p = edge_point(rnd, 0.6, 8.5)
        if not p:
            continue
        g_rock(k, p[0], p[1], rnd.choice((0.7, 1.0, 1.4, 2.0, 2.8)), rnd, moss=(kind != "B"), cols=("g_thornDark", "g_stoneDark") if kind == "B" else ("g_stone", "g_stoneDark"))
        TAKEN.append((p[0], p[1], 0.9))
    for i in range(14):
        p = edge_point(rnd, 0.8, 8.0)
        if not p:
            continue
        if kind == "B":
            g_shroom(k, p[0], p[1], rnd.uniform(0.9, 1.5), rnd, "g_thornTip", "g_thornDark", n=3)
        else:
            g_shroom(k, p[0], p[1], rnd.uniform(0.9, 1.6), rnd, n=4)
        TAKEN.append((p[0], p[1], 0.8))
    if kind != "B":
        for i in range(26):  # flower tufts
            p = edge_point(rnd, 0.5, 6.5)
            if not p:
                continue
            for j in range(4):
                a = rnd.uniform(0, math.tau)
                dd = rnd.uniform(0, 0.5)
                seg3d(k, "g_vineG", (p[0] + math.cos(a) * dd, p[1] + math.sin(a) * dd, 0), (p[0] + math.cos(a) * dd, p[1] + math.sin(a) * dd, 0.6), 0.04)
                k.gem("g_flower" if kind == "A" else "g_capSpot", (p[0] + math.cos(a) * dd, p[1] + math.sin(a) * dd, 0.65), (0.14, 0.14, 0.1), segs=5, rings=3)



def outer_B(k, rnd):
    """B: dress the bare apron outside the arena edge (user 2026-12-07 'the outer edge looks empty'): stake rows, briar canes, thorn bushes, rocks
    out to 48 m from the centre (= the 139 stud apron), never on the bridge approach strips (|x| < 6.5 m)"""
    LIM = 48.0
    def pt(dlo, dhi):
        for _ in range(80):
            side = rnd.choice("NSEW")
            d = rnd.uniform(dlo, dhi)
            u = rnd.uniform(-LIM, LIM)
            p = gpos(side, u, d)
            m = max(abs(p.x), abs(p.y))
            if abs(p.x) > LIM - 0.4 or abs(p.y) > 43.6 or m < INNER + 0.6:   # apron = 139 studs E/W, 126 studs N/S (same as Boss 2 / 3)
                continue
            if abs(p.x) < 6.8 and abs(p.y) > INNER - 1:
                continue
            return side, p
        return None
    for i in range(210):  # stake rows
        r_ = pt(BAND - 1.5, 22.0)
        if not r_:
            continue
        side, p = r_
        hh = rnd.uniform(4.5, 10.5)
        lean = gout(side) * rnd.uniform(0.2, 1.1)
        tip = Vector((p.x, p.y, hh)) + lean
        g_cone(k, "g_thornDark", (p.x, p.y, 0), tip, 0.7, segs=5)
        g_cone(k, "g_thornTip", tip - Vector((0, 0, 1.2)) + lean * 0.1, tip + Vector((0, 0, 0.1)), 0.22, segs=4)
    for i in range(56):  # briar canes
        r_ = pt(BAND + 0.5, 21.0)
        if r_:
            g_cane(k, r_[1].x, r_[1].y, gout(r_[0]), rnd.uniform(8, 16), rnd)
    for i in range(40):
        r_ = pt(BAND, 22.0)
        if r_:
            g_bush(k, r_[1].x, r_[1].y, rnd.uniform(1.0, 1.9), rnd, ("g_thornDark", "g_thornMid", "g_leafDeep"))
    for i in range(40):
        r_ = pt(BAND, 22.0)
        if r_:
            g_rock(k, r_[1].x, r_[1].y, rnd.choice((0.8, 1.2, 1.8, 2.6, 3.4)), rnd, moss=False, cols=("g_thornDark", "g_stoneDark"))


def approach_B(k, rnd):
    """the 40-stud thorn causeways between the bridges and the gates: stake rows + a few canes on both sides (x = +-4.1 m = the 24-stud strip)"""
    for sy in (-1, 1):
        for sx in (-1, 1):
            y = H + 0.8
            while y < 50.6:
                x = sx * rnd.uniform(3.9, 4.4)
                hh = rnd.uniform(4.5, 9.0)
                lean = Vector((sx * rnd.uniform(0.3, 1.2), 0, 0))
                tip = Vector((x, sy * y, hh)) + lean
                g_cone(k, "g_thornDark", (x, sy * y, 0), tip, 0.62, segs=5)
                g_cone(k, "g_thornTip", tip - Vector((0, 0, 1.1)) + lean * 0.1, tip + Vector((0, 0, 0.1)), 0.2, segs=4)
                y += rnd.uniform(1.5, 2.2)
            for j in range(2):
                g_cane(k, sx * rnd.uniform(5.2, 6.4), sy * rnd.uniform(H + 2.0, 49.0), Vector((sx, 0, 0)), rnd.uniform(7, 12), rnd)


def build_A(k):
    rnd = random.Random(101)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g_bigtree(k, sx * CORNER, sy * CORNER, 35.0, 4.2, 6.6, 11 + sx * 3 + sy, inward=(-sx, -sy), lod=1, vines=18)
    for side in "NSEW":
        if side in "NS":
            gate_A(k, side, rnd, 200 + SIDE_YAW[side])
        else:
            hollow_A(k, side, rnd)
        palisade_A(k, side, rnd, 400 + SIDE_YAW[side])
    dress(k, rnd, "A")
    floor_A(k)


def build_B(k):
    rnd = random.Random(202)
    for sx in (-1, 1):
        for sy in (-1, 1):
            spire_B(k, sx, sy, rnd)
    for side in "NSEW":
        if side in "NS":
            gate_B(k, side, rnd)
        else:
            spire_E(k, side, rnd)
        briar_B(k, side, rnd)
    outer_B(k, rnd)
    approach_B(k, rnd)
    dress(k, rnd, "B")
    floor_B(k)


def build_C(k):
    rnd = random.Random(303)
    for sx in (-1, 1):
        for sy in (-1, 1):
            out = Vector((sx, sy, 0)).normalized()
            g_giantshroom(k, sx * CORNER, sy * CORNER, 30.0, 6.8, rnd, out * 2.6)
    for side in "NSEW":
        if side in "NS":
            gate_C(k, side, rnd)
        else:
            arch_C(k, side, rnd)
        circle_C(k, side, rnd)
    dress(k, rnd, "C")
    floor_C(k)


# ------------------------------------------------------------------ finish + preview + references
def gfinish(kk, collection, offx, limit=8000):
    out = []
    for col, bm in list(kk.acc.items()):
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        n = 1 if tris <= limit else int(math.ceil(tris / limit))
        parts = []
        if n == 1:
            parts = [bm]
        else:
            cells = max(2, n)
            for ci in range(cells):
                lo, hi = -H - 8 + ci * (2 * H + 16) / cells, -H - 8 + (ci + 1) * (2 * H + 16) / cells
                c = bm.copy()
                dead = [f for f in c.faces if not (lo <= f.calc_center_median().x < hi)]
                bmesh.ops.delete(c, geom=dead, context="FACES")
                if len(c.faces):
                    parts.append(c)
                else:
                    c.free()
            bm.free()
        for i, pbm in enumerate(parts):
            name = f"{kk.name}_{col}" + (f"_{i}" if len(parts) > 1 else "")
            me = bpy.data.meshes.new(name)
            pbm.to_mesh(me)
            pbm.free()
            ob = bpy.data.objects.new(name, me)
            collection.objects.link(ob)
            ob.data.materials.append(material(col))
            for pl in ob.data.polygons:
                pl.use_smooth = False
            ob.location.x = offx
            out.append(ob)
    kk.acc = {}
    return out


def gline(kk, pts, col, t=0.06, z=0.03):
    for a, b in zip(pts, pts[1:]):
        seg3d(kk, col, (a[0], a[1], z), (b[0], b[1], z), t)


def ground_mat(name, hexs):
    gm = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc(hexs)), 1)
    gm.diffuse_color = (*lin(hexc(hexs)), 1)
    return gm


def add_label(prev, name, text, x, y):
    bpy.ops.object.text_add(location=(x, y, 0.1), rotation=(math.radians(60), 0, 0))
    t = bpy.context.active_object
    t.name = name
    t.data.body = text
    t.data.size = 5.0
    t.data.align_x = "CENTER"
    t.data.materials.append(material("pv_text"))
    for c in t.users_collection:
        c.objects.unlink(t)
    prev.objects.link(t)


def gpreview(key):
    scn = bpy.data.scenes["Boss1Arena"]
    prev = bpy.data.collections.get("Boss1_Preview") or bpy.data.collections.new("Boss1_Preview")
    if prev.name not in scn.collection.children:
        scn.collection.children.link(prev)
    for ob in list(prev.objects):
        if ob.name.startswith("B1pv_" + key):
            bpy.data.objects.remove(ob, do_unlink=True)
    off = OFFS[key]
    gm = ground_mat("B1_grass", "5F8F48")
    bpy.ops.mesh.primitive_plane_add(size=2 * H + 8, location=(off, 0, -0.03))
    g = bpy.context.active_object
    g.name = f"B1pv_{key}_Ground"
    g.data.materials.append(gm)
    for c in g.users_collection:
        c.objects.unlink(g)
    prev.objects.link(g)
    kk = Kit(f"B1pv_{key}_Lines")
    sq = lambda h_: [(-h_, -h_), (h_, -h_), (h_, h_), (-h_, h_), (-h_, -h_)]
    gline(kk, sq(H), "pv_gold", 0.07)
    gline(kk, sq(INNER), "pv_red", 0.1)
    gline(kk, [(24.2 * math.cos(i * math.tau / 64), 24.2 * math.sin(i * math.tau / 64)) for i in range(65)], "pv_blue", 0.07)
    gline(kk, [(21.05 * math.cos(i * math.tau / 64), 21.05 * math.sin(i * math.tau / 64)) for i in range(65)], "pv_green", 0.07)
    kk.box("pv_player", (0, -H + 4.0, 0.97), (0.5, 0.35, 1.93), None, 0.05)
    kk.box("pv_player", (0, -H - 4.0, 0.97), (0.5, 0.35, 1.93), None, 0.05)
    gfinish(kk, prev, off)
    add_label(prev, f"B1pv_{key}_Label", NAMES[key], off, -H - 10.5)


def grefs(scn):
    """Boss 2 + Boss 3 next to the three concepts, same ground size, same player figure, plus a 5 m height ruler"""
    prev = bpy.data.collections.get("Boss1_Refs") or bpy.data.collections.new("Boss1_Refs")
    if prev.name not in scn.collection.children:
        scn.collection.children.link(prev)
    for ob in list(prev.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for (label, colls, x, gcol) in (("Floor 2 boss arena (ref)", ["Boss2Arena", "Boss2Tall"], -230.0, "4A4630"), ("Floor 3 boss arena (ref)", ["Boss3_B"], 230.0, "D9B572")):
        for cn in colls:
            e = bpy.data.objects.new(f"B1ref_{cn}", None)
            e.instance_type = "COLLECTION"
            e.instance_collection = bpy.data.collections[cn]
            e.location = (x, 0, 0)
            prev.objects.link(e)
        gm = ground_mat("B1_ref_" + gcol, gcol)
        bpy.ops.mesh.primitive_plane_add(size=2 * H + 8, location=(x, 0, -0.04))
        g = bpy.context.active_object
        g.name = f"B1ref_Ground_{int(x)}"
        g.data.materials.append(gm)
        for c in g.users_collection:
            c.objects.unlink(g)
        prev.objects.link(g)
        kk = Kit(f"B1ref_Lines_{int(x)}")
        sq = lambda h_: [(-h_, -h_), (h_, -h_), (h_, h_), (-h_, h_), (-h_, -h_)]
        gline(kk, sq(H), "pv_gold", 0.07)
        gline(kk, sq(INNER), "pv_red", 0.1)
        kk.box("pv_player", (0, -H + 4.0, 0.97), (0.5, 0.35, 1.93), None, 0.05)
        gfinish(kk, prev, x)
        add_label(prev, f"B1ref_Label_{int(x)}", label, x, -H - 10.5)
    kk = Kit("B1ref_Ruler")
    PAL.setdefault("pv_ruler", hexc("FFFFFF"))
    kk.box("pv_text", (0, -58, 21.0), (0.25, 0.25, 42.0))
    for z in range(0, 46, 5):
        kk.box("pv_gold" if z % 10 == 0 else "pv_text", (0, -58, z), (3.2 if z % 10 == 0 else 1.8, 0.3, 0.22))
    gfinish(kk, prev, -50.0)


scn = bpy.data.scenes.get("Boss1Arena") or bpy.data.scenes.new("Boss1Arena")
bpy.context.window.scene = scn
only = _ns.pop("B1_ONLY", None)
for key, fn in (("A", build_A), ("B", build_B), ("C", build_C)):
    if only and key != only:
        continue
    coll = reset_collection("Boss1_" + key)
    kit = Kit("G1" + key)
    TAKEN.clear()
    random.seed(7)
    fn(kit)
    objs = gfinish(kit, coll, OFFS[key])
    gpreview(key)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    zs = [(o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box]
    print(f"[BOSS1 {key}] {len(objs)} objects, {tris} tris, top {max(zs):.1f} m = {max(zs) * 2.85:.0f} studs")
if "Boss1_Sun" not in bpy.data.objects:
    sd = bpy.data.lights.new("Boss1_Sun", type="SUN")
    sd.energy = 3.2
    sd.color = (1.0, 0.96, 0.85)
    sun = bpy.data.objects.new("Boss1_Sun", sd)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    scn.collection.objects.link(sun)
w = bpy.data.worlds.get("B1_World") or bpy.data.worlds.new("B1_World")
scn.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*lin(hexc("BFD9E6")), 1)
grefs(scn)
