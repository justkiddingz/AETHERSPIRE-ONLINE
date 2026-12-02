"""
Aetherspire Online - THORNWOLF v3 (Classic + Stylized Fantasy low-poly). NEW METHOD (user 2026-12-02), now the
shared kit facet_lib.py: no ellipsoids / voxel remesh / decimate. Every part is a hand-placed EDGE-LOOP mesh:
anatomical cross-section rings bridged into triangles with alternating diagonals -> deliberate facets.
Design: a lean stalking wolf the Grovewarden's briars have grown into - head carried low, deep chest, tucked waist,
glowing slanted eyes, heavy brow, snarl fangs, clawed paws, plume tail, curved bark-green thorns along the spine.
(The neck mane was tried and cut by the user: MANE = False.)
ONE basic attack: BITE - coils back with the jaw wide, pounces, SNAPS shut at frame 118, tearing head-shake.
Variants: Grey / Brown / Shadow (same names as the old Thornwolf -> Config keeps working).
Units metres, front = -Y, feet at Z=0. Own scene "Thornwolf_v3".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/thornwolf_v3.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCENE = "Thornwolf_v3"
MANE = False
SIZE = 0.8   # user 2026-12-02: "ตัวใหญ่เกิน" -> whole wolf scaled down 20% (baked into the meshes)
VARIANTS = {
    "Grey": {"fur": (0.36, 0.38, 0.46), "furDark": (0.22, 0.23, 0.30), "cream": (0.78, 0.76, 0.74),
             "mane": (0.46, 0.49, 0.58), "maneDark": (0.27, 0.28, 0.36), "ear": (0.55, 0.36, 0.38),
             "eye": (1.0, 0.72, 0.18)},
    "Brown": {"fur": (0.47, 0.34, 0.24), "furDark": (0.30, 0.21, 0.15), "cream": (0.86, 0.77, 0.62),
              "mane": (0.58, 0.44, 0.31), "maneDark": (0.28, 0.19, 0.13), "ear": (0.62, 0.40, 0.36),
              "eye": (1.0, 0.82, 0.25)},
    "Shadow": {"fur": (0.20, 0.19, 0.25), "furDark": (0.12, 0.11, 0.16), "cream": (0.52, 0.50, 0.57),
               "mane": (0.30, 0.28, 0.37), "maneDark": (0.10, 0.09, 0.13), "ear": (0.42, 0.22, 0.30),
               "eye": (0.78, 0.40, 1.0)},
}
SHARED = {"nose": (0.08, 0.07, 0.08), "mouth": (0.42, 0.14, 0.17), "fang": (0.95, 0.92, 0.82),
          "claw": (0.13, 0.12, 0.14), "thorn": (0.30, 0.44, 0.20), "thornTip": (0.78, 0.64, 0.36)}
GLOW = {"eye": 4.0}


def head_drop(y):
    """stalking posture: everything forward of the neck sits lower"""
    return -0.05 * min(1.0, max(0.0, (-0.38 - y) / 0.2))


def VERT_HOOK(name, verts):
    if name in ("Body", "Jaw") or name.startswith("Ear"):
        return [Vector((v.x, v.y, v.z + head_drop(v.y))) for v in verts]
    return verts


exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "facet_lib.py"), encoding="utf-8").read())

# ================================================================ BODY + HEAD (one continuous edge-loop mesh)
# half-profiles (x, y, z): top-centre, scapula/back edge, upper side, mid side, low side (rib/belly edge), bottom.
# Muscle planes come from where those 6 lines bend between rings.
P = lambda y, pts: [(x, y + dy, z) for (x, z, dy) in pts]
BODY = [
    # rump (tail root)
    P(0.47, [(0, .68, 0), (.05, .675, 0), (.075, .64, 0), (.07, .59, 0), (.04, .565, 0), (0, .56, 0)]),
    # haunch - widest at the hip bones, glute plane
    P(0.36, [(0, .735, 0), (.10, .72, 0), (.155, .65, 0), (.15, .56, 0), (.09, .51, -.01), (0, .50, -.01)]),
    # loin / waist - tucked belly, narrow
    P(0.16, [(0, .745, 0), (.085, .735, 0), (.115, .665, 0), (.105, .585, 0), (.06, .53, 0), (0, .515, 0)]),
    # rear ribcage
    P(-0.02, [(0, .81, 0), (.125, .80, 0), (.18, .70, 0), (.175, .56, 0), (.115, .45, 0), (0, .42, 0)]),
    # shoulders - scapula ridge high, deepest chest
    P(-0.20, [(0, .90, 0), (.15, .885, 0), (.225, .75, 0), (.215, .57, 0), (.14, .41, 0), (0, .35, 0)]),
    # front of chest / base of neck - sternum pushed forward
    P(-0.34, [(0, .92, .02), (.13, .905, .01), (.19, .79, 0), (.18, .62, -.02), (.11, .48, -.05), (0, .43, -.08)]),
    # neck (rises + forward, head carried low and level = stalking)
    P(-0.47, [(0, .935, 0), (.085, .925, 0), (.125, .86, 0), (.12, .76, -.02), (.08, .69, -.03), (0, .67, -.03)]),
    # back of skull
    P(-0.555, [(0, .985, 0), (.075, .975, 0), (.12, .92, 0), (.125, .83, 0), (.08, .755, 0), (0, .74, 0)]),
    # cheekbones (widest point of the head)
    P(-0.635, [(0, 1.0, 0), (.07, .995, 0), (.14, .915, 0), (.135, .82, 0), (.085, .765, 0), (0, .755, 0)]),
    # brow ridge + eye socket (point 1 = brow, point 2 = socket pulled in)
    P(-0.705, [(0, .975, 0), (.078, .985, 0), (.10, .905, 0), (.095, .815, 0), (.06, .775, 0), (0, .77, 0)]),
    # stop / muzzle base
    P(-0.775, [(0, .915, 0), (.045, .91, 0), (.07, .86, 0), (.068, .805, 0), (.05, .78, 0), (0, .775, 0)]),
    # muzzle - flat top plane, vertical side plane
    P(-0.865, [(0, .885, 0), (.038, .88, 0), (.055, .845, 0), (.053, .80, 0), (.04, .785, 0), (0, .782, 0)]),
    # nose pad
    P(-0.925, [(0, .875, 0), (.028, .87, 0), (.036, .845, 0), (.035, .81, 0), (.025, .795, 0), (0, .792, 0)]),
]
rings = [mirror_ring(h, jit=0.006) for h in BODY]
NR = len(BODY)


def body_col(i, j):
    n = len(rings[0])
    lower = j in (4, 5, 6) if j >= 0 else False   # belly segments
    if i >= 8 and j in (3, 4, 5, 6):               # roof of the mouth (hidden by the closed jaw);
        return "nose" if i >= 10 else "mouth"      # front part = black lips at the mouth corner
    if i >= NR - 2:
        return "nose" if i == NR - 1 or j < 0 else "fur"
    if 5 <= i <= 7 and j in (4, 5):                # cream throat: chin -> throat -> chest, one light band
        return "cream"
    if 2 <= i <= 6 and lower:
        return "furDark"
    return "fur"


v, f = loft(rings, body_col, cap0=((0, 0.49, 0.62), "fur"), cap1=((0, -0.94, 0.835), "nose"))
body = build("Body", v, f, None, origin=(0, 0.0, 0.62))

# ================================================================ JAW (hinged, opens for the bite)
# The jaw's top edge IS the head's lip line: it reuses the head ring vertices (low-side point 4 / 6 and the
# bottom centre 5) so the cheek planes flow straight down into the jaw - one surface, split only at the lip.
def jaw_ring(i, depth, inset=1.0, dy=0.0):
    r = rings[i]
    lipR, bot, lipL = r[3], r[5], r[7]
    top = Vector((0, bot.y, bot.z - 0.006))
    def side(lp, sgn):
        return [Vector((lp.x * inset, lp.y, lp.z)),                                   # lip corner
                Vector((lp.x * 0.92 * inset, lp.y, lp.z - depth * 0.5)),              # jaw side
                Vector((lp.x * 0.5 * inset, lp.y + 0.005, lp.z - depth * 0.97))]     # under-jaw edge
    R, L = side(lipR, 1), side(lipL, -1)
    ring = [top] + R + [Vector((0, bot.y + 0.008, bot.z - depth))] + list(reversed(L))
    for p in ring:
        p.y += dy
    return ring


# lean wolf jaw: thin, the underline rises back into the throat, a small pointed chin under the nose
jr = [jaw_ring(8, 0.035, 0.7, 0.06), jaw_ring(8, 0.07), jaw_ring(9, 0.066), jaw_ring(10, 0.056), jaw_ring(11, 0.046),
      jaw_ring(12, 0.036)]
chin = Vector((0, rings[12][5].y - 0.008, rings[12][3].z - 0.024))
v, f = loft(jr, lambda i, j: "mouth" if j in (0, 7) else ("cream" if j in (3, 4) else "fur"),
            cap0="flat", cap1=(tuple(chin), "cream"))
jg = (list(v), list(f))
for s in (1, -1):   # lower canines (inside the upper lip; show when the mouth opens) + small teeth
    lp = jr[4][1] if s > 0 else jr[4][7]
    add(jg, tooth(Vector((lp.x * 0.78, lp.y - 0.01, lp.z - 0.004)), (0, 0.15, 1), 0.04, 0.01))
    for k in (2, 3):
        lp = jr[k][1] if s > 0 else jr[k][7]
        add(jg, tooth(Vector((lp.x * 0.85, lp.y, lp.z - 0.003)), (0, 0, 1), 0.018, 0.007))
jaw = build("Jaw", jg[0], jg[1], None, origin=(0, -0.60, 0.76))

# ================================================================ EARS (tall, swept back, inner hollow plane)
for s, side in ((1, "R"), (-1, "L")):
    b = [Vector((s * .03, -0.605, .99)), Vector((s * .12, -0.59, .95)),
         Vector((s * .095, -0.53, .945)), Vector((s * .04, -0.54, .975))]
    tip = Vector((s * .13, -0.49, 1.115))
    inner = Vector((s * .075, -0.59, 1.02))        # hollow of the ear (front face pushed in)
    vs = b + [tip, inner]
    fs = [((0, 4, 5), "ear"), ((5, 4, 1), "ear"), ((0, 5, 1), "furDark"),      # front (hollow)
          ((1, 4, 2), "furDark"), ((2, 4, 3), "furDark"), ((3, 4, 0), "furDark"),  # back / sides
          ((0, 1, 2, 3), "furDark")]
    if s < 0:
        fs = [(tuple(reversed(i)), c) for i, c in fs]
    build("Ear" + side, vs, fs, None, origin=(s * .07, -0.57, .97))


# ================================================================ LEGS (separate, origin at shoulder / hip)
def leg(name, chain, paw, tuft=None):
    rs = jitter_rings([leg_ring(*c) for c in chain])
    # paw: wide flat wedge, toes forward, flat sole
    x, y = paw
    so = 1 if x >= 0 else -1
    pr = [Vector((x + so * px, y + py, pz)) for px, py, pz in
          ((0, -.10, .035), (.06, -.07, .04), (.058, .03, .05), (0, .055, .055), (-.052, .03, .05), (-.052, -.07, .04))]
    sole = [Vector((p.x, p.y + (-.012 if i in (0, 1, 5) else 0), 0.0)) for i, p in enumerate(pr)]
    rs += [pr, sole]
    n = len(rs)
    v, f = loft(rs, lambda i, j: "furDark" if i >= n - 5 else "fur",
                cap0="flat", cap1="flat")
    if chain[0][0][0] < 0:
        f = [(tuple(reversed(ix)), c) for ix, c in f]
    g = (list(v), list(f))
    # 4 toes (faceted pads) + hooked claws
    for ox in (-.036, -.012, .012, .036):
        tc = Vector((x + so * ox, y - 0.083 + abs(ox) * 0.55, 0.022))
        tw, td, th_ = 0.016, 0.03, 0.024
        tv = [tc + Vector((0, -td, 0)), tc + Vector((tw, 0, 0.004)), tc + Vector((0, td * 0.8, 0.008)),
              tc + Vector((-tw, 0, 0.004)), tc + Vector((0, -td * 0.2, th_)), Vector((tc.x, tc.y - td * 0.2, 0.0))]
        add(g, (tv, [((0, 1, 4), "furDark"), ((1, 2, 4), "furDark"), ((2, 3, 4), "furDark"), ((3, 0, 4), "furDark"),
                     ((1, 0, 5), "furDark"), ((2, 1, 5), "furDark"), ((3, 2, 5), "furDark"), ((0, 3, 5), "furDark")]))
        cb = tc + Vector((0, -td * 0.75, 0.01))
        cv = [cb + Vector((-.006, 0, .006)), cb + Vector((.006, 0, .006)), cb + Vector((0, .01, -.004)),
              cb + Vector((0, -0.032, -0.008))]
        add(g, (cv, [((0, 1, 3), "claw"), ((1, 2, 3), "claw"), ((2, 0, 3), "claw"), ((0, 2, 1), "claw")]))
    if tuft:   # sharp fur spurs behind the elbow
        p, d_ = tuft
        add(g, shard(p, (so * 0.4, 1, 0), d_, 0.09, 0.022, "furDark"))
        add(g, shard(p + Vector((0, -0.01, -0.05)), (so * 0.4, 1, 0), d_, 0.065, 0.018, "furDark"))
    top = chain[0][0]
    return build(name, g[0], g[1], None, origin=(top[0], top[1], top[2] - 0.05))


for s, side in ((1, "R"), (-1, "L")):
    # front leg: scapula (hidden in body) -> elbow (points back) -> straight forearm -> wrist -> pastern
    leg("LegF" + side, [((s * .09, -0.20, .80), .07, .10),
                        ((s * .14, -0.20, .52), .065, .105, 0.0, 0.015, .012),     # shoulder / triceps bulge
                        ((s * .155, -0.19, .41), .055, .07, .05),                  # elbow (points back)
                        ((s * .15, -0.215, .26), .05, .05, 0, .01),                # forearm
                        ((s * .145, -0.225, .13), .04, .042),                      # wrist
                        ((s * .145, -0.245, .075), .042, .042)], (s * .145, -0.27),   # pastern
        tuft=(Vector((s * .16, -0.13, .43)), (s * 0.15, 1, -0.7)))
    # hind leg: big thigh -> knee forward -> long shin back -> hock (sharp point back) -> metatarsal
    leg("LegB" + side, [((s * .07, 0.30, .72), .07, .12),
                        ((s * .11, 0.27, .50), .07, .125, 0.02, 0.0, .015),       # thigh
                        ((s * .13, 0.22, .40), .06, .08, 0, .035),                 # knee (stifle) forward
                        ((s * .125, 0.31, .27), .045, .05),                        # gaskin, angled back
                        ((s * .12, 0.385, .17), .038, .045, .045),                 # hock point
                        ((s * .12, 0.355, .07), .036, .038)], (s * .12, 0.33))     # metatarsal

# ================================================================ TAIL (thick at the root, hangs low, sharp tip)
TAIL = [((0, 0.47, .66), .045, .05), ((0, 0.58, .63), .075, .085), ((0, 0.70, .54), .09, .10),
        ((0, 0.80, .42), .08, .09), ((0, 0.87, .31), .055, .06), ((0, 0.91, .22), .03, .035)]
trs, TAILF = [], []
for k, (c, w, d) in enumerate(TAIL):
    c = Vector(c)
    nxt = Vector(TAIL[min(k + 1, len(TAIL) - 1)][0]) - Vector(TAIL[max(k - 1, 0)][0])
    t = nxt.normalized()
    side = Vector((1, 0, 0))
    up = t.cross(side).normalized()
    ring = []
    for a, rr in ((0, 1.0), (60, 0.85), (120, 0.9), (180, 1.0), (240, 0.9), (300, 0.85)):
        ang = math.radians(a)
        ring.append(c + up * math.cos(ang) * d * rr + side * math.sin(ang) * w * rr
                    + Vector((RNG.uniform(-.004, .004), RNG.uniform(-.004, .004), RNG.uniform(-.004, .004))))
    trs.append(ring)
    TAILF.append((c, t, up, side, w, d))
v, f = loft(trs, lambda i, j: "furDark" if i >= 3 and j in (0, 1, 5) else "fur", cap0="flat",
            cap1=((0, 0.935, 0.12), "furDark"))
tg = (list(v), list(f))
for k in (1, 2, 3, 4):
    c, t, up, side, w, d = TAILF[k]
    for a in (0, 90, -90, 180):
        aa = math.radians(a + (45 if k % 2 else 0))
        rad = (up * math.cos(aa) + side * math.sin(aa)).normalized()
        p = c + up * math.cos(aa) * d * 0.8 + side * math.sin(aa) * w * 0.8
        ln = 0.17 if k < 4 else 0.14
        col = "furDark" if k >= 3 else ("mane" if abs(a) < 60 else "fur")
        add(tg, shard(p, rad, t + rad * 0.18, ln, 0.055, col, crease=0.5))
c, t, up, side, w, d = TAILF[1]
up = up if up.z > 0 else -up
add(tg, horn(c + up * d * 0.9, up, t, 0.12, 0.035, "thorn", "thornTip", bend=0.7, segs=4))
build("Tail", tg[0], tg[1], None, origin=(0, 0.47, 0.66))

# ================================================================ SURFACE DETAIL
SURF_BODY = body

# ---- MANE: 5 overlapping rows of blades around the neck sweeping back; longest at the shoulders,
#      cream ruff blades at the throat point down-back. Rows offset half a step -> layered silhouette.
mane = ([], [])
ROWS = [(-0.53, 0.13), (-0.46, 0.18), (-0.39, 0.22), (-0.32, 0.24)]
for r_i, (y, L0) in enumerate(ROWS):
    zc = 0.66 + (0.83 - 0.66) * min(1, max(0, (-0.23 - y) / 0.27))
    step = 30
    for a in range(-150, 151, step):
        a = a + (step / 2 if r_i % 2 else 0)
        if abs(a) > 140 or (r_i == 0 and abs(a) > 95):
            continue
        ar = math.radians(a)
        rad = Vector((math.sin(ar), 0, math.cos(ar)))
        p, n = surf(Vector((0, y, zc)) + rad * 0.6, -rad)
        if p is None:
            continue
        under = abs(a) > 105
        L = L0 * (0.65 if under else (1.0 if abs(a) < 60 else 0.9)) * RNG.uniform(0.9, 1.08)
        d = Vector((0, 1, 0)) + n * 0.22 + Vector((0, 0, -0.45 if under else -0.08 * abs(math.sin(ar))))
        col = "cream" if under else ("mane" if r_i < 2 else ("maneDark" if (int(a // step) + r_i) % 4 == 0 else "fur"))
        add(mane, shard(p, n, d, L, 0.07 if not under else 0.05, col, crease=0.5))
# a short ridge of hackles continuing the mane down the spine
for y, L in ((-0.24, 0.16), (-0.16, 0.12)):
    for a in (-22, 22):
        ar = math.radians(a)
        rad = Vector((math.sin(ar), 0, math.cos(ar)))
        p, n = surf(Vector((0, y, 0.6)) + rad * 0.6, -rad)
        if p is not None:
            add(mane, shard(p, n, Vector((0, 1, 0)) + n * 0.25, L, 0.06, "fur", crease=0.5))
if MANE:   # user 2026-12-02: mane removed ("ตัดแผงคอออก"); kept behind a flag
    build("Mane", mane[0], mane[1], None)

# ---- FACE: glowing slanted eyes in the sockets, heavy brow blades, cheek tufts, upper fangs
face, eyes, xeyes = ([], []), ([], []), ([], [])
for s in (1, -1):
    e = (rings[8][2] + rings[9][2]) * 0.5
    e = Vector((s * abs(e.x) * 0.96, e.y, e.z - 0.01 + head_drop(e.y)))
    p, n = surf(e + Vector((s * 0.4, -0.25, 0.04)), Vector((-s * 0.4, 0.25, -0.04)))
    if p is None:
        continue
    back = Vector((0, 1, 0))
    u = (back - n * back.dot(n)).normalized()
    v_ = n.cross(u).normalized()
    if v_.z < 0:
        v_ = -v_
    sl = math.radians(22)                       # outer corner higher = angry slant
    u2 = (u * math.cos(sl) + v_ * math.sin(sl)).normalized()
    v2 = n.cross(u2).normalized()
    if v2.z < 0:
        v2 = -v2
    L, H = 0.05, 0.016
    c = p + n * 0.004
    ev = [c - u2 * L * 0.5, c - u2 * L * 0.1 + v2 * H, c + u2 * L * 0.25 + v2 * H * 0.7, c + u2 * L * 0.5,
          c + u2 * L * 0.15 - v2 * H * 0.8, c - u2 * L * 0.25 - v2 * H * 0.5, c + n * 0.009]
    add(eyes, (ev, [((k, (k + 1) % 6, 6), "eye") for k in range(6)]))
    for a_ in (u2 + v2 * 0.9, u2 - v2 * 0.9):   # X eye: two crossed diamond bars, shown only when dead
        a_ = a_.normalized()
        b_ = n.cross(a_).normalized()
        xv = [c + a_ * 0.026, c + b_ * 0.006, c - a_ * 0.026, c - b_ * 0.006, c + n * 0.008]
        add(xeyes, (xv, [((0, 1, 4), "nose"), ((1, 2, 4), "nose"), ((2, 3, 4), "nose"), ((3, 0, 4), "nose"),
                         ((0, 3, 2, 1), "nose")]))
    # dark rim under the eye
    add(face, shard(c - u2 * L * 0.45 - v2 * H * 0.9, n, u2 * 1.0 - v2 * 0.25, L * 1.05, 0.008, "maneDark", sink=0.004))
    # brow: two heavy blades from above the inner corner, sweeping back and up
    bp = c - u2 * L * 0.6 + v2 * H * 1.1
    add(face, shard(bp, n + v2 * 0.25, u2 * 1.0 + v2 * 0.12 + n * 0.12, 0.085, 0.022, "maneDark", sink=0.006,
                    crease=0.9))
    # cheek tufts: 3 blades sweeping back from the cheekbone
    cp = rings[8][2]
    for k, (dz, ln) in enumerate(((0.03, 0.11), (-0.01, 0.13), (-0.05, 0.1))):
        q, qn = surf(Vector((s * 0.5, cp.y + 0.01 + k * 0.012, cp.z + dz + head_drop(cp.y))), Vector((-s, 0, 0)))
        if q is not None:
            add(face, shard(q, qn, Vector((0, 1, -0.25 - 0.2 * k)) + qn * 0.55, ln, 0.03, "mane" if k == 1 else "fur"))
    # upper fangs just outside the jaw (snarl), small teeth behind them
    lp = rings[11][3] if s > 0 else rings[11][7]
    fb = Vector((lp.x * 0.92, lp.y + 0.005, lp.z + head_drop(lp.y)))
    add(face, tooth(fb, (s * 0.05, 0.12, -1), 0.05, 0.011))
    for k in (9, 10):
        lp = rings[k][3] if s > 0 else rings[k][7]
        add(face, tooth(Vector((lp.x * 0.93, lp.y, lp.z + head_drop(lp.y))), (0, 0, -1), 0.02, 0.007))
build("Face", face[0], face[1], None, tint=0.02)
build("Eyes", eyes[0], eyes[1], None, tint=0.0)
build("EyesDead", xeyes[0], xeyes[1], None, tint=0.0)

# ---- THORNS: the briar growing out of the wolf's spine (its identity)
th = ([], [])
for y, L, r in ((-0.08, 0.2, 0.05), (0.06, 0.17, 0.045), (0.2, 0.13, 0.038)):
    p, n = surf((0, y, 1.6), (0, 0, -1))
    if p is not None:
        add(th, horn(p, n + Vector((0, 0.15, 0)), (0, 1, 0), L, r, "thorn", "thornTip", bend=0.75, segs=4))
for s in (1, -1):   # one pair on the shoulders, angled out
    p, n = surf((s * 0.6, -0.1, 0.8), (-s, 0, -0.3))
    if p is not None:
        add(th, horn(p, n + Vector((0, 0.4, 0.5)), (0, 1, 0), 0.1, 0.02, "thorn", "thornTip", bend=0.5))
build("Thorns", th[0], th[1], None, tint=0.04)

root = assemble(body)      # SIZE baked, hierarchy, Root, one colour per object
preview_light()

# ================================================================ ANIMATION (24 fps)
# Same frame layout as the old Thornwolf so Config StrikeAt stays valid:
# Idle 1-48 | Walk 60-84 | Attack 100-136 (BITE contact 118) | Death 150-200.
anim_setup(["Body", "Jaw", "EarL", "EarR", "Tail", "LegFL", "LegFR", "LegBL", "LegBR"])

# ---- IDLE 1-48 (loop): breathing, slow tail sway, an ear twitch, light panting
for f, dz, rx, tz, jw, ear in ((1, 0, 0, 0, 2, 0), (12, .008, -1, 10, 5, 0), (24, 0, 0, 0, 2, 0),
                               (30, .004, -.5, -6, 3, 12), (33, .006, -.5, -9, 4, 0), (36, .008, -1, -10, 5, 0),
                               (48, 0, 0, 0, 2, 0)):
    pose(f, ((0, 0, dz), (rx, 0, 0)), Jaw=(jw, 0, 0), Tail=(0, 0, tz), EarL=(ear, 0, 0), EarR=(0, 0, 0))

# ---- WALK 60-84 (loop): diagonal pairs (FL+BR / FR+BL), body bob + roll, tail counter-sway, head nod
for i, f in enumerate((60, 66, 72, 78, 84)):
    ph = (0, 1, 0, -1, 0)[i]          # -1/1 = legs at the extremes, 0 = passing (body high)
    sw = (1, 0, -1, 0, 1)[i]
    up = 0.015 if sw == 0 else 0.0
    pose(f, ((0, 0, up), (1.5 * (1 - abs(sw)), 2.5 * sw, 0)),
         Tail=(-5, 0, -8 * sw), Jaw=(4, 0, 0), EarL=(-6, 0, 0), EarR=(-6, 0, 0),
         **legs(-24 * sw, 24 * sw, 24 * sw, -24 * sw))

# ---- ATTACK 100-136, BITE at 118 (0.75 s from start = StrikeAt)
#   anticipation 100-112: weight shifts back, head drops, ears pin, jaw opens WIDE (reads during the red telegraph)
#   strike 112-118: lunge off the hind legs, head thrusts, jaw SNAPS shut at 118
#   hold 118-127: tearing head-shake while gripping
#   recovery 127-136: steps back to rest
pose(100)
pose(105, ((0, 0.04, -0.02), (5, 0, 0)), Jaw=(14, 0, 0), EarL=(-35, 0, 0), EarR=(-35, 0, 0), Tail=(-12, 0, 0),
     **legs(-8, -8, 6, 6))
pose(111, ((0, 0.07, -0.045), (9, 0, 0)), Jaw=(38, 0, 0), EarL=(-50, 0, 0), EarR=(-50, 0, 0), Tail=(-18, 0, 0),
     **legs(-14, -14, 12, 12))
pose(115, ((0, -0.15, 0.01), (-5, 0, 0)), Jaw=(46, 0, 0), EarL=(-55, 0, 0), EarR=(-55, 0, 0), Tail=(10, 0, 0),
     **legs(-34, -30, 26, 24))
pose(118, ((0, -0.21, -0.03), (11, 0, 0)), Jaw=(-2, 0, 0), EarL=(-55, 0, 0), EarR=(-55, 0, 0), Tail=(18, 0, 0),
     **legs(-22, -18, 20, 18))
pose(121, ((0.015, -0.21, -0.03), (11, -5, 14)), Jaw=(0, 0, 0), EarL=(-50, 0, 0), EarR=(-50, 0, 0), Tail=(12, 0, 12),
     **legs(-22, -18, 20, 18))
pose(124, ((-0.015, -0.21, -0.03), (11, 5, -14)), Jaw=(0, 0, 0), EarL=(-50, 0, 0), EarR=(-50, 0, 0), Tail=(12, 0, -12),
     **legs(-22, -18, 20, 18))
pose(127, ((0, -0.17, -0.02), (8, 0, 5)), Jaw=(6, 0, 0), EarL=(-40, 0, 0), EarR=(-40, 0, 0), Tail=(6, 0, 4),
     **legs(-16, -14, 14, 12))
pose(132, ((0, -0.04, 0.005), (1, 0, 0)), Jaw=(4, 0, 0), EarL=(-12, 0, 0), EarR=(-12, 0, 0), **legs(-4, -3, 3, 3))
pose(136)

# ---- DEATH 150-200: yelp (head up, jaw open, X eyes), legs buckle, falls onto its right side, twitch, still
pose(150)
pose(155, ((0, 0.05, 0.03), (-14, 0, 0)), dead=True, Jaw=(34, 0, 0), EarL=(25, 0, 0), EarR=(25, 0, 0), Tail=(20, 0, 0),
     **legs(-6, -6, 8, 8))
pose(162, ((0.08, 0.03, -0.14), (4, 45, 0)), dead=True, Jaw=(28, 0, 0), EarL=(35, 0, 0), EarR=(35, 0, 0),
     Tail=(5, 0, 10), **legs(-20, 10, 25, -5, spread=10))
side = ((0.16, 0.0, -0.385), (0, 88, 0))
limp = dict(Jaw=(22, 0, 0), EarL=(40, 0, 0), EarR=(40, 0, 0), Tail=(-10, 0, 25), **legs(-28, -12, 30, 18, spread=6))
pose(170, side, dead=True, **limp)
pose(174, ((0.16, 0.0, -0.36), (0, 83, 0)), dead=True, **limp)
pose(178, side, dead=True, **limp)
pose(200, side, dead=True, **limp)

markers()
make_variants(0.8)
