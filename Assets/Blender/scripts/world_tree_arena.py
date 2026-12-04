"""
Aetherspire Online - FLOOR 1 BOSS ARENA: THE WORLD TREE (user 2026-12-04).
"ต้นไม้โลกสูงๆ ... ลานบอสเป็นวงกลมใหญ่ 2 ใน 3 ของเมือง floor0 ... บอสอยู่ข้างใน ... ไม่อยากให้คนเห็นบอสก่อนเดินเข้าไปจริงๆ"
+ "ในโพรงเอาโล่ง บอสยืนตรงกลางโพรง".
A colossal hollow trunk: the boss stands in the open-topped hollow (sky visible), walls are inner bark rising ~220 studs.
Hidden from outside: opaque trunk wall, ONE straight root-tunnel entrance, and a curved root BAFFLE just inside the mouth so
the boss only shows once the player walks round it.  Story: the tree is being swallowed by Grovewarden's spores (glowing spore
veins + mushrooms on the walls, thorn growths, thorn-vine roots).
Units: 1 Blender unit = 1 stud (import scale 1).  Entrance faces -Y (Blender).  Preview scene "WorldTree".
Parameters below (ARENA_R, TREE_H) are the defaults pending the user's answer: radius 69 (= 2/3 of the town by AREA), height 220.
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "WorldTree"
SIZE = 1.0
VARIANTS = {"Day": {
    "bark": (0.30, 0.22, 0.15), "barkDark": (0.16, 0.11, 0.08), "barkLight": (0.46, 0.36, 0.24), "moss": (0.30, 0.46, 0.18),
    "leaf": (0.26, 0.50, 0.20), "leafLight": (0.42, 0.66, 0.24), "root": (0.40, 0.30, 0.19), "soil": (0.20, 0.17, 0.12),
    "stone": (0.46, 0.45, 0.42), "spore": (0.45, 1.0, 0.60), "thorn": (0.14, 0.10, 0.08), "thornTip": (0.90, 0.28, 0.14),
    "dark": (0.04, 0.03, 0.03),
    "vine": (0.16, 0.45, 0.16), "ore": (0.22, 0.85, 0.45), "oreDark": (0.10, 0.50, 0.28), "oreTip": (0.65, 1.0, 0.75)}}
SHARED = {}
GLOW = {"spore": 3.0, "thornTip": 1.5, "vine": 0.8, "ore": 2.5, "oreTip": 3.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())   # ring_at

ARENA_R = 69.0       # inner radius at the floor
TREE_H = 260.0       # wall height (user: big, tall trunk)
TH0 = -math.pi / 2   # entrance direction (-Y)
TUN_W, TUN_H = 7.5, 18.0     # user 2026-12-04: opening as narrow as the bridge (14) and lower
N = 96               # slices around the trunk
rng = random.Random(11)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def P(th, r, z):
    return Vector((r * math.cos(th), r * math.sin(th), z))


def rin(z):
    return ARENA_R - 7.0 * (z / TREE_H) ** 2


def rout(z):
    return 108.0 - 22.0 * (z / TREE_H) + 22.0 * math.exp(-z / 24.0)


def bump(th, z):
    return (1 + 0.035 * math.sin(7 * th + 0.8) + 0.025 * math.sin(13 * th + z * 0.03) + 0.02 * math.sin(23 * th + 2.1)
            + 0.015 * math.sin(41 * th + z * 0.05))


def ztop(th):
    return TREE_H - 4 + 16 * math.sin(3 * th + 0.4) + 9 * math.sin(7 * th + 1.0) + 5 * math.sin(17 * th)


def door_dist(a):
    """angular distance to the nearest of the two doors: entrance (TH0, -Y) and EXIT to the next floor's bridge (TH0 + pi, +Y)"""
    return min(abs(((a - t) + math.pi) % math.tau - math.pi) for t in (TH0, TH0 + math.pi))


def notch(th, r):
    best = 0.0
    for t0 in (TH0, TH0 + math.pi):
        d = (th - t0 + math.pi) % math.tau - math.pi
        if abs(d) > 0.6:
            continue
        x = r * math.sin(d)
        if abs(x) < TUN_W:
            best = max(best, TUN_H * math.sqrt(max(0.0, 1 - (x / TUN_W) ** 2)))
    return best


def tube(path, rad, col, n=6, cap1=None, jit=0.08):
    rings = []
    for k, p in enumerate(path):
        t = path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]
        up = (0, 0, 1) if abs(t.normalized().z) < 0.9 else (1, 0, 0)
        r = rad(k / max(1, len(path) - 1)) if callable(rad) else rad
        rings.append(ring_at(p, t, up, r, r, n, jit=r * jit))
    return loft(rings, lambda i, j: col, cap0="flat", cap1=cap1 if cap1 else "flat")


def clump(dst, c, r, col="leaf"):
    c = V(c)
    rs = [ring_at(c + V(0, 0, -r * 0.55), (0, 0, 1), (0, 1, 0), r * 0.62, r * 0.62, 7, jit=r * 0.14),
          ring_at(c + V(0, 0, 0.05 * r), (0, 0, 1), (0, 1, 0), r, r, 8, jit=r * 0.18),
          ring_at(c + V(0, 0, r * 0.5), (0, 0, 1), (0, 1, 0), r * 0.7, r * 0.7, 8, jit=r * 0.14)]
    add(dst, loft(rs, lambda i, j: col if (i + j) % 3 else "leafLight" if col == "leaf" else col,
                  cap0=(tuple(c + V(0, 0, -r * 0.85)), col), cap1=(tuple(c + V(0, 0, r * 0.85)), col)))


# ============================================================ TRUNK WALL (hollow shell, outside + inside, tunnel notch)
FR = [0, .065, .15, .24, .35, .47, .6, .73, .86, 1.0]
slices = []
for i in range(N):
    th = math.tau * i / N
    zt = ztop(th)
    ring = []
    outer, inner = [], []
    for k, f in enumerate(FR):
        z = zt * f
        ro = rout(z) * bump(th, z) + rng.uniform(-0.7, 0.7)
        ri = rin(z) * (1 + 0.45 * (bump(th + 0.9, z) - 1)) + rng.uniform(-0.5, 0.5)
        zo = max(z, notch(th, ro)) if z < TUN_H + 2 else z
        zi = max(z, notch(th, ri)) if z < TUN_H + 2 else z
        outer.append(P(th, ro, zo + rng.uniform(-0.4, 0.4)))
        inner.append(P(th, ri, zi + rng.uniform(-0.4, 0.4)))
    ring = outer + inner[::-1]
    slices.append(ring)
slices.append(slices[0])
NP = len(slices[0])


def _h(a, b, salt=0):
    """deterministic 0..1 hash (patchy, not a checkerboard)"""
    x = math.sin(a * 127.1 + b * 311.7 + salt * 74.7) * 43758.5453
    return x - math.floor(x)


def wall_col(i, j):
    """vertical bark bands of varying length: groups of slices share a colour for a few rings, moss only in clusters at the base"""
    if j >= NP - 1 or j == len(FR) - 1 or j == len(FR):
        return "bark"
    inside = j >= len(FR)
    band = i // 3 + (j // 2) * 5
    h = _h(band, j // 2, 1 if inside else 0)
    if h > 0.86:
        return "barkLight"
    return "bark"


v, f = loft(slices, wall_col)
wall = build("TrunkWall", v, f, None, tint=0.06)

# ============================================================ FLOOR: dark spore soil disc + tunnel floor + root ridges
FR = (15.0, 19.0, 25.0, 26.2, 36.0, 37.0, ARENA_R + 1.5)
BAND = ("soil",) * 6      # plain floor, no pattern (user 2026-12-04)
rings = [[P(math.tau * k / 64, rr, 0.0) for k in range(64)] for rr in FR]     # ONE flat mesh, nothing stacked on it
fv, ff = loft(rings, lambda i, j: BAND[j] if j < len(BAND) else "soil", cap0=(tuple(V(0, 0, 0)), "soil"))
# tunnel floor strip (-Y), starts just outside the disc, top 2 cm lower so nothing is coplanar
strip = [[V(-TUN_W + 0.5, y, -0.02), V(TUN_W - 0.5, y, -0.02), V(TUN_W - 0.5, y, -0.8), V(-TUN_W + 0.5, y, -0.8)]
         for y in (-ARENA_R - 1.6, -ARENA_R - 10, -ARENA_R - 24, -ARENA_R - 38, -ARENA_R - 60)]
add((fv, ff), loft(strip, lambda i, j: "soil", cap0=None, cap1=None))
strip2 = [[V(-TUN_W + 0.5, -y, -0.02), V(-TUN_W + 0.5, -y, -0.8), V(TUN_W - 0.5, -y, -0.8), V(TUN_W - 0.5, -y, -0.02)]
          for y in (-ARENA_R - 1.6, -ARENA_R - 10, -ARENA_R - 24, -ARENA_R - 38, -ARENA_R - 60)]
add((fv, ff), loft(strip2, lambda i, j: "soil", cap0=None, cap1=None))
build("ArenaFloor", fv, ff, None, tint=0.05)

# ============================================================ BAFFLE: curved root screen just inside the tunnel mouth
# (baffle removed: user 2026-12-04 - the screen was in the way; the boss is hidden by game logic until the player is inside)

# ============================================================ OUTSIDE: buttress roots, glowing spore shelves
ou = ([], [])
BUTT = []      # (centre-line samples, radius) of every buttress root, so the vines can go OVER them instead of through
for k in range(12):
    a = math.tau * (k + 0.5) / 12 + rng.uniform(-0.08, 0.08)
    if door_dist(a) < 0.32:
        continue
    zs = rng.uniform(55, 95)
    L = rng.uniform(46, 70)
    pts = []
    for t in [u / 12 for u in range(13)]:
        r = rout(zs * (1 - t) ** 1.6) * 0.96 + L * t ** 0.85
        pts.append(P(a + 0.05 * math.sin(t * 5 + k), r, max(-2.0, zs * (1 - t) ** 1.8 - 2.0 * t)))
    add(ou, tube(pts, lambda t: 11.0 * (1 - t) ** 0.7 + 1.6, "root" if k % 2 else "bark", n=7))
    for q in range(len(pts) - 1):
        for u in range(4):
            tq = (q + u / 4) / (len(pts) - 1)
            BUTT.append((pts[q].lerp(pts[q + 1], u / 4), 11.0 * (1 - tq) ** 0.7 + 1.6))
for k in range(26):    # glowing spore shelves climbing the outside
    a = rng.uniform(0, math.tau)
    if door_dist(a) < 0.3:
        continue
    z = rng.uniform(20, 190)
    c = P(a, rout(z) * bump(a, z) - 1.5, z)
    n = V(math.cos(a), math.sin(a), 0.15)
    rr = rng.uniform(3.0, 6.5)
    rs = [ring_at(c, n, (0, 0, 1), rr * 0.2, rr * 0.2, 6), ring_at(c + n * rr * 0.5, n, (0, 0, 1), rr, rr * 0.8, 7, jit=0.2),
          ring_at(c + n * rr * 0.9, n, (0, 0, 1), rr * 0.7, rr * 0.55, 7, jit=0.2)]
    add(ou, loft(rs, lambda i, j: "spore" if i else "barkDark", cap0="flat", cap1=(tuple(c + n * rr * 1.2), "spore")))
# ---- WINDING ROOTS round the trunk (user 2026-12-04: "รากที่วนลำต้นให้เยอะกว่านี้ แล้วมีใบไม้แปะตามราก")
LEAF_T = [0.0, 0.15, 0.40, 0.70, 1.0]      # game LOD (was 7 stations)


def leaf_real(dst, p, out, dirv, L, W, col_a, col_b, curl=1.0):
    """a REAL leaf (user 2026-12-04: not random triangles): ovate blade with a rounded base, pointed tip, a midrib that splits the
    blade into two tones, edges folded up (V section), arched then drooping along its length, a short petiole, thin solid body."""
    d = V(dirv).normalized()
    n = V(out) - d * V(out).dot(d)
    if n.length < 1e-4:
        n = d.orthogonal()
    n.normalize()
    sd = d.cross(n).normalized()
    th = 0.05 * L / 8
    vs, fs = [], []
    ring = []      # per station: (centre, left, right) for front, then back
    for t in LEAF_T:
        if t < 0.14:                                  # petiole: visible stem
            w = 0.11 * W
        else:
            tt = (t - 0.14) / 0.86
            w = W * (math.sin(math.pi * tt ** 0.78)) ** 0.8 + 0.02 * W
            if t >= 1.0:
                w = 0.0
        c = V(p) + d * (L * t) + n * (curl * L * (0.16 * math.sin(math.pi * min(t, 1.0) * 0.9) - 0.20 * t * t))
        ring.append((c, c + sd * w + n * (w * 0.32 * curl), c - sd * w * 0.95 + n * (w * 0.30 * curl)))
    nS = len(ring)
    for (c, l_, r_) in ring:          # front
        vs += [c, l_, r_]
    for (c, l_, r_) in ring:          # back (thickness)
        vs += [c - n * th, l_ - n * th, r_ - n * th]
    B = 3 * nS
    for i in range(nS - 1):
        c0, l0, r0 = 3 * i, 3 * i + 1, 3 * i + 2
        c1, l1, r1 = 3 * (i + 1), 3 * (i + 1) + 1, 3 * (i + 1) + 2
        fs += [((c0, l0, l1), col_a), ((c0, l1, c1), col_a), ((c0, r1, r0), col_b), ((c0, c1, r1), col_b)]            # front
        fs += [((B + c0, B + l1, B + l0), "leaf"), ((B + c0, B + c1, B + l1), "leaf"),
               ((B + c0, B + r0, B + r1), "leaf"), ((B + c0, B + r1, B + c1), "leaf")]                                    # back
        fs += [((l0, l1, B + l1), "leaf"), ((l0, B + l1, B + l0), "leaf"), ((r0, B + r1, r1), "leaf"), ((r0, B + r0, B + r1), "leaf")]  # rims
    add(dst, (vs, fs))


def leaves_along(dst, pts, step=3, size=1.0, density=2, normal_of=None, rad=None):
    """leaves arranged like ivy (user 2026-12-04 "จัดเรียงใบไม้กับรากให้ดีกว่านี้"): placed by ARC LENGTH at an even gap, alternating
    left / right of the root, every third node a pair, each leaf lying along the root and the surface (only slightly lifted),
    drooping a little, smaller towards the root tip, two greens alternating by node (not random)."""
    cum = [0.0]
    for k in range(1, len(pts)):
        cum.append(cum[-1] + (pts[k] - pts[k - 1]).length)
    total = cum[-1]
    gap = 2.6 * size
    nodes = max(2, int(total / gap))
    for m in range(nodes):
        target = total * (m + 0.5) / nodes
        k = next((q for q in range(1, len(cum)) if cum[q] >= target), len(cum) - 1)
        k = min(max(k, 1), len(pts) - 2)
        p_ = pts[k]
        tng = (pts[k + 1] - pts[k - 1]).normalized()
        out = V(p_.x, p_.y, 0).normalized() if normal_of is None else normal_of(p_)
        side = tng.cross(out)
        if side.length < 1e-4:
            side = V(0, 0, 1).cross(out)
        side.normalize()
        taper = 1.0 - 0.45 * (m / nodes)
        sides = (1, -1) if m % 3 == 2 else ((1,) if m % 2 == 0 else (-1,))
        for sg in sides:
            dv = (tng * 0.55 + side * sg * 0.75 + out * 0.30 + V(0, 0, -0.18)).normalized()
            L = (7.0 if (m + (1 if sg > 0 else 0)) % 2 else 17.0) * size * taper * (0.9 + 0.2 * ((m * 7) % 3) / 2)
            ca, cb = ("leaf", "leafLight") if m % 2 == 0 else ("leafLight", "leaf")
            leaf_real(dst, p_ + dv * (rad(m / nodes) * 0.92 if rad else 0.0), out, dv, L, L * (0.20 + 0.04 * ((m * 7) % 3) / 2), ca, cb, 0.9)


GRID = {}
CELL = 16.0
VINE_OUT, VINE_IN = [], []      # every vine centre-line sample (outside / inside the trunk) for denting the bark


def _cell(p_):
    return (int(math.floor(p_.x / CELL)), int(math.floor(p_.y / CELL)), int(math.floor(p_.z / CELL)))


def grid_add(c, rr):
    GRID.setdefault(_cell(c), []).append((c, rr))


for _c, _r in BUTT:
    grid_add(_c, _r)


def resample(pts, step=3.5):
    out_ = [pts[0]]
    for k in range(1, len(pts)):
        a_, b_ = pts[k - 1], pts[k]
        n_ = max(1, int((b_ - a_).length / step))
        for u in range(1, n_ + 1):
            out_.append(a_.lerp(b_, u / n_))
    return out_


def _push(pts, rad_at, gap):
    for i, p_ in enumerate(pts):
        vr = rad_at(i / (len(pts) - 1))
        cx, cy, cz = _cell(p_)
        out_ = V(p_.x, p_.y, 0)
        out_ = out_.normalized() if out_.length > 1e-4 else V(1, 0, 0)
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                for dz in (-2, -1, 0, 1, 2):
                    for (c, rr) in GRID.get((cx + dx, cy + dy, cz + dz), ()):
                        need = rr + vr + gap
                        d = p_ - c
                        L_ = d.length
                        if L_ < need:
                            if L_ < 1e-4:
                                d = out_.copy()
                            else:
                                d = d / L_
                            k_ = d.dot(out_)
                            if k_ < 0.15:             # always climb OVER the obstacle (away from the trunk), never into it
                                d = (d - out_ * (k_ - 0.45)).normalized()
                            p_ = c + d * need
        pts[i] = p_


def avoid_all(pts, rad_at):
    """vine centre-line goes OVER buttress roots and OVER earlier vines (no clipping): dense resample, push out, smooth, repeat, final push"""
    pts[:] = resample(pts)
    for _ in range(3):
        _push(pts, rad_at, 0.8)
        pts[:] = [pts[0]] + [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) * 0.25 for i in range(1, len(pts) - 1)] + [pts[-1]]
    _push(pts, rad_at, 0.4)
    for i, p_ in enumerate(pts):
        grid_add(p_, rad_at(i / (len(pts) - 1)))
        VINE_OUT.append((p_, rad_at(i / (len(pts) - 1))))


def in_door_zone(p_):
    """no vines in front of the tunnel mouth: |angle from the entrance| < 0.55 rad and below z = 70"""
    ang = math.atan2(p_.y, p_.x)
    return door_dist(ang) < 0.055 and p_.z < TUN_H + 0.2     # vines come down to just above the door (user: camera must see them)


def door_runs(pts, min_len=8):
    runs, cur = [], []
    for p_ in pts:
        if in_door_zone(p_):
            if len(cur) >= min_len:
                runs.append(cur)
            cur = []
        else:
            cur.append(p_)
    if len(cur) >= min_len:
        runs.append(cur)
    return runs


def spiral_root(dst, a0, direction, turns, z0, z1, thick, lift=0.5, leaf_step=2, leafy=1.0, n=8):
    """the VINE leads (user 2026-12-04): a clean smooth spiral on the mean trunk radius (no wobble following the bark noise);
    the bark is dented / filled under it afterwards.  Split where it would cross the entrance."""
    pts = []
    M = max(10, int(26 * turns) + 10)
    for k in range(M + 1):
        t = k / M
        a = a0 + direction * math.tau * turns * t
        z = z0 + (z1 - z0) * (t ** 0.9)
        pts.append(P(a, rout(max(z, 0)) + thick * lift, z))
    allp = []
    for run in door_runs(pts):
        avoid_all(run, lambda f: thick * (1 - 0.55 * f ** 1.4) * 1.15 + 0.5)
        add(dst, tube(run, lambda t: (thick * (1 - 0.55 * t ** 1.4) + 0.35) * (0.3 + 0.7 * min(1.0, t * 10, (1 - t) * 10)), "vine", n=n))
        leaves_along(dst, run, leaf_step, leafy, 2, None, lambda f: thick * (1 - 0.55 * f ** 1.4) * 1.0 + 0.35)
        allp += run
    return allp


def clear_of_entrance(a, margin=0.12):   # existing vines may now come down right beside the doors (user 2026-12-04)
    return door_dist(a) > margin


for k in range(4):      # main thick vines: now START right at the top edge of each door and climb away from it (user 2026-12-04: lower!)
    _door = TH0 if k < 2 else TH0 + math.pi
    _side = 1 if k % 2 == 0 else -1
    a0 = _door + _side * 0.075
    spiral_root(ou, a0, _side, rng.uniform(0.45, 0.7), TUN_H + 0.5, (170, 230, 190, 245)[k], rng.uniform(2.2, 3.0), 0.5, 3, 0.65)   # smaller vines + leaves (user 2026-12-04)
for k in range(7):      # thinner roots wrapped over the thick ones
    a0 = math.tau * k / 7 + 0.55
    if k not in (1, 4):
        continue
    if not clear_of_entrance(a0, 0.1):
        continue
    d = 1 if k % 2 else -1
    z0 = 30 + 28 * k
    spiral_root(ou, a0, d, rng.uniform(0.2, 0.55), z0, z0 + rng.uniform(25, 70), rng.uniform(1.1, 1.7), 0.45, 3, 0.55, 7)
for k in range(0):      # (root bundles removed: fewer roots)
    a0 = rng.uniform(0, math.tau)
    if not clear_of_entrance(a0, 0.4):
        continue
    for m in range(2):
        spiral_root(ou, a0 + 0.09 * m, rng.choice((-1, 1)), rng.uniform(0.25, 0.6), rng.uniform(0, 15), rng.uniform(55, 120),
                    rng.uniform(2.6, 4.2), 0.5, 3, 1.3)
build("OutsideDetail", ou[0], ou[1], None, tint=0.04)
# (no loose leaves: leaves exist ONLY on vines, user 2026-12-04)


# ============================================================ INSIDE: thorn growths, spore shelves + veins, hanging roots
inn = ([], [])
# ---- INSIDE (user 2026-12-04): nothing but GREEN ORE clusters stuck on the inner wall (no vines / roots / thorns on this side)
for k in range(120):
    z = 3 + 175 * (k / 120) ** 0.85 + rng.uniform(-4, 4)
    th = rng.uniform(0, math.tau)
    if door_dist(th) < (0.5 if z < 40 else 0.12):
        continue
    ri = rin(z) * (1 + 0.45 * (bump(th + 0.9, z) - 1))
    base = P(th, ri + 2.0, z)                    # sunk 2 studs into the wall so the crystals never float
    inward = V(-math.cos(th), -math.sin(th), 0)
    for q in range(rng.randint(3, 6)):
        d = (inward * rng.uniform(0.7, 1.0) + V(0, 0, rng.uniform(-0.35, 0.65)) + V(-math.sin(th), math.cos(th), 0) * rng.uniform(-0.45, 0.45)).normalized()
        L = rng.uniform(3.5, 9.0) * (1.4 if q == 0 else 1.0)
        off = V(-math.sin(th), math.cos(th), 0) * rng.uniform(-2.2, 2.2) + V(0, 0, rng.uniform(-2.0, 2.0))
        add(inn, horn(base + off, d, V(0, 0, 1), L, L * 0.2, "ore" if q % 2 == 0 else "oreDark", "oreTip", bend=0.0, segs=2, sink=0.5, flat=0.9))
build("InsideDetail", inn[0], inn[1], None, tint=0.04)

# (no crown / branches: user 2026-12-04 - only the trunk rising high, so it reads as 'inside a tree')

# (tunnel mouth frame / root pillars / thorn arch removed: user 2026-12-04 - only the plain hollow opening, entrance and exit)

# ============================================================ scale references: Thornlord boss at the centre + a 5-stud player
bpy.context.view_layer.update()
preview_light()
inst_ok = False
col = bpy.data.collections.get("GwThorn_Thornlord")
if col:
    inst = bpy.data.objects.new("BossRef", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = col
    sc.collection.objects.link(inst)
    ref = bpy.data.objects.get("Thornlord_Root")
    if ref is not None:
        inst.location = -ref.location * 2.85
    inst.scale = (2.85, 2.85, 2.85)
    inst_ok = True
from mathutils import Matrix
pm = bpy.data.meshes.new("PlayerRef")
po = bpy.data.objects.new("PlayerRef", pm)
sc.collection.objects.link(po)
import bmesh as _bm
b = _bm.new()
_bm.ops.create_cube(b, size=1.0)
_bm.ops.scale(b, vec=(1.6, 1.0, 5.0), verts=b.verts)
b.to_mesh(pm); b.free()
po.location = (0, -(ARENA_R + 45), 2.5)
mat = material("thornTip")
pm.materials.append(mat)
sc.frame_set(1)

# ---- DENT the bark under every vine (user 2026-12-04: the trunk surface must sink along the vines, never poke through them)
import bmesh as _bmesh
_bm = _bmesh.new(); _bm.from_mesh(wall.data)
_bmesh.ops.subdivide_edges(_bm, edges=_bm.edges[:], cuts=2, use_grid_fill=True)     # finer mesh so the groove has some shape
vgrid = {}
for _tag, _lst in ((1, VINE_OUT), (-1, VINE_IN)):
    for _p, _r in _lst:
        vgrid.setdefault((_tag, int(_p.x // 12), int(_p.y // 12), int(_p.z // 12)), []).append((_p, _r))
dented = 0
for _v in _bm.verts:
    co_ = _v.co
    rr_ = math.hypot(co_.x, co_.y)
    zz_ = max(co_.z, 0.0)
    if rr_ < 1e-3 or co_.z < 0.5:
        continue
    outer = rr_ > (rin(zz_) + rout(zz_)) * 0.5
    tag = 1 if outer else -1
    cx_, cy_, cz_ = int(co_.x // 12), int(co_.y // 12), int(co_.z // 12)
    best = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for (c, r_) in vgrid.get((tag, cx_ + dx, cy_ + dy, cz_ + dz), ()):
                    if (co_ - c).length < r_ * 1.5 + 0.8:
                        rc = math.hypot(c.x, c.y)
                        tgt = rc - r_ * 0.6 if outer else rc + r_ * 0.6
                        best = tgt if best is None else (min(best, tgt) if outer else max(best, tgt))
    if best is not None:
        if abs(best - rr_) > 0.05:
            k = best / rr_
            _v.co.x *= k; _v.co.y *= k
            dented += 1
_bm.to_mesh(wall.data); _bm.free()
wall.data.update()
print("[WorldTree] dented bark vertices:", dented)
print("[WorldTree] done; boss instance:", inst_ok, "| objects", len(sc.objects))
