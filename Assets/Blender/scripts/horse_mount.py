"""
Aetherspire Online - STARTER HORSE (mount system, user 2026-12-05): "ม้าธรรมดาๆ สีน้ำตาล มีอาน", with the REAL game character
(game_mannequin.py, R15 in studs) sitting in the saddle, because the riding idle / run have to be made WITH the rider on top.
Same faceted edge-loop method as thornwolf_v3 (facet_lib.py): hand-placed cross-section rings -> flat low-poly, one colour per object.
Design brief
  Verb   : CARRY - a calm, sturdy riding horse that gets the rider across the field faster.
  Shape  : long-legged plain bay (brown coat, dark mane / tail / socks, dark hooves), saddle + red cloth, bridle, reins, stirrups.
  Size   : withers ~1.5 m x 2.85 = 4.3 studs, nose-to-tail ~7.5 studs, belly 2.2 studs above the ground; rider seat ~4.3 studs.
Clips (24 fps, markers): Idle 1-48 (standing, breathing, tail swish, forefoot paw, rider sways) | Run 60-84 (gallop loop 1 s).
Units: horse authored in metres, SIZE 2.85 bakes it to studs. Front = -Y, feet at Z=0. Own scene "Horse".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/horse_mount.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
os.environ["AETHERSPIRE_REPO"] = REPO
SCENE = "Horse"
SIZE = 2.85
VARIANTS = {
    "Brown": {"coat": (0.50, 0.29, 0.15), "coatDark": (0.30, 0.17, 0.09), "mane": (0.13, 0.08, 0.05),
              "hoof": (0.11, 0.09, 0.08), "nose": (0.20, 0.13, 0.11), "eye": (0.02, 0.015, 0.015), "iris": (0.32, 0.15, 0.05), "glint": (1.0, 1.0, 1.0),
              "cloth": (0.62, 0.13, 0.12), "leather": (0.42, 0.23, 0.10), "leatherDark": (0.24, 0.13, 0.07),
              "metal": (0.74, 0.74, 0.78),
              "skin": (0.83, 0.62, 0.46), "shirt": (0.30, 0.34, 0.50), "pants": (0.20, 0.20, 0.25), "boots": (0.22, 0.14, 0.09)},
}
SHARED = {}
GLOW = {}
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "game_mannequin.py"), encoding="utf-8").read())

BX = lambda y: 1.0 + 0.2 * min(1.0, max(0.0, (y + 0.9) / 0.3))   # barrel wider than a real horse (the rider's legs need room)

# ================================================================ BODY + NECK + HEAD (one edge-loop mesh)
# station: (y, [(x, z) x6]) = top centre, back edge, upper side, mid side, low side, bottom centre
ST = [
    (0.95, [(0, 1.30), (.08, 1.29), (.20, 1.20), (.22, 1.05), (.14, 0.92), (0, 0.88)]),     # rump
    (0.70, [(0, 1.42), (.12, 1.41), (.27, 1.30), (.30, 1.10), (.23, 0.92), (0, 0.88)]),     # croup
    (0.35, [(0, 1.42), (.13, 1.41), (.27, 1.28), (.28, 1.08), (.20, 0.88), (0, 0.82)]),     # loin
    (0.00, [(0, 1.45), (.14, 1.44), (.29, 1.30), (.31, 1.07), (.22, 0.83), (0, 0.74)]),     # barrel
    (-0.35, [(0, 1.52), (.12, 1.51), (.28, 1.36), (.31, 1.10), (.25, 0.86), (0, 0.78)]),    # withers / chest
    (-0.62, [(0, 1.50), (.10, 1.48), (.22, 1.35), (.24, 1.12), (.15, 0.95), (0, 0.90)]),    # base of neck
    (-0.80, [(0, 1.62), (.07, 1.60), (.14, 1.50), (.15, 1.35), (.09, 1.25), (0, 1.22)]),    # neck
    (-0.95, [(0, 1.78), (.06, 1.76), (.12, 1.66), (.13, 1.52), (.08, 1.42), (0, 1.40)]),
    (-1.08, [(0, 1.92), (.07, 1.90), (.125, 1.80), (.13, 1.64), (.09, 1.54), (0, 1.50)]),   # poll
    (-1.17, [(0, 1.93), (.075, 1.915), (.145, 1.80), (.155, 1.60), (.11, 1.43), (0, 1.40)]),  # cheek / jowl (deep jaw)
    (-1.28, [(0, 1.88), (.07, 1.86), (.14, 1.74), (.145, 1.56), (.095, 1.41), (0, 1.38)]),
    (-1.40, [(0, 1.77), (.06, 1.75), (.115, 1.65), (.11, 1.51), (.075, 1.39), (0, 1.36)]),
    (-1.52, [(0, 1.68), (.055, 1.665), (.095, 1.58), (.092, 1.46), (.07, 1.37), (0, 1.34)]),
    (-1.60, [(0, 1.62), (.06, 1.605), (.098, 1.53), (.10, 1.43), (.078, 1.34), (0, 1.31)]),  # muzzle
    (-1.67, [(0, 1.60), (.062, 1.585), (.095, 1.51), (.095, 1.41), (.07, 1.33), (0, 1.30)]),
    (-1.72, [(0, 1.58), (.055, 1.57), (.082, 1.50), (.082, 1.41), (.06, 1.34), (0, 1.32)]),  # nose face
]


def half_at(y):
    """interpolated half profile [(x, y, z)] at station y (width factor applied)"""
    for (y0, h0), (y1, h1) in zip(ST, ST[1:]):
        if y1 <= y <= y0:
            t = (y0 - y) / (y0 - y1)
            return [(((a[0] + (b[0] - a[0]) * t)) * BX(y), y, a[1] + (b[1] - a[1]) * t) for a, b in zip(h0, h1)]
    raise ValueError(y)


rings = [mirror_ring([(x * BX(y), y, z) for (x, z) in h], jit=0.004) for (y, h) in ST]
NR = len(ST)


def body_col(i, j):
    if i >= NR - 2:
        return "nose"
    if 5 <= i <= 8 and j in (0, 9):
        return "mane"                      # the crest line itself is mane colour: the mane grows out of the body, no colour seam
    if 3 <= i <= 5 and j in (4, 5, 6):
        return "coatDark"
    if i >= NR - 5 and j in (5,):
        return "coatDark"
    return "coat"


v, f = loft(rings, body_col, cap0=((0, 1.02, 1.10), "coat"), cap1=((0, -1.735, 1.45), "nose"))
body = build("Body", v, f, None, origin=(0, 0.0, 1.0))


# ================================================================ small helpers
def box(c, hx, hy, hz, col):
    c = Vector(c)
    vs = [c + Vector((sx * hx, sy * hy, sz * hz)) for sz in (-1, 1) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return vs, [(ix, col) for ix in fs]


def strap(p0, p1, w, t, col):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    ref = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    sd = d.cross(ref).normalized()
    n = d.cross(sd).normalized()
    vs = [p + sd * a * w + n * b * t for p in (p0, p1) for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return vs, [(ix, col) for ix in fs]


# ================================================================ RIDER POSE (real R15 character, studs, math only)
S_M = Vector((0.0, 0.10, 1.49))          # seat point on the saddle (metres)
S_ST = S_M * SIZE                        # in studs
MROOT = Vector((0, 0, -2.0 + 0.15))      # mannequin root (feet origin) relative to the seat point: lower torso bottom sits in the seat
def Pc(part):
    c = rbx_to_bl(RIG[part][1]) + Vector((0, 0, ROOT_Z))
    if "Arm" in part or "Hand" in part:   # user 2026-12-05: the shoulders sat too far from the torso (rig rest x = +-1.5): pull the whole arm in to the torso edge
        c.x -= math.copysign(0.42, c.x)
    return c
HZ = lambda part: RIG[part][0][1] / 2    # half length along the limb (Blender Z)
RX = lambda d: Matrix.Rotation(math.radians(d), 3, "X")
RY = lambda d: Matrix.Rotation(math.radians(d), 3, "Y")


def limb(parts, J0, Jn, rots):
    """forward kinematics: parts = [(part, bottom joint rest)], rots = [R...]; returns {part: (centre, R)} + final joint"""
    out = {}
    for (part, jb), R in zip(parts, rots):
        out[part] = (Jn + R @ (Pc(part) - J0), R)
        Jn, J0 = Jn + R @ (jb - J0), jb
    return out, Jn


POSE = {}
LEG_ABD, THIGH, SHIN, ARM1, ARM2, ARM_IN = 32, -48, -8, -28, -78, 14
for side, name in (("Left", "L"), ("Right", "R")):
    sgn = 1 if Pc(side + "UpperLeg").x < 0 else -1       # blender -X = roblox right
    abd = LEG_ABD * (1 if sgn > 0 else -1) * (-1)         # right leg (blender -X) opens towards -X
    if Pc(side + "UpperLeg").x < 0:
        abd = LEG_ABD
    else:
        abd = -LEG_ABD
    hip = Pc(side + "UpperLeg") + Vector((0, 0, HZ(side + "UpperLeg")))
    knee = Pc(side + "LowerLeg") + Vector((0, 0, HZ(side + "LowerLeg")))
    ankle = Pc(side + "LowerLeg") - Vector((0, 0, HZ(side + "LowerLeg")))
    Rt, Rs = RY(abd) @ RX(THIGH), RY(abd * 0.6) @ RX(SHIN)
    o, Jn = limb([(side + "UpperLeg", knee), (side + "LowerLeg", ankle)], hip, hip, [Rt, Rs])
    POSE.update(o)
    POSE[side + "Foot"] = (Jn + Rs @ (Pc(side + "Foot") - ankle), Rs)
    # arms: reach for the pommel bar (grid search over shoulder / elbow / inward angles)
    sx_ = 1 if Pc(side + "UpperArm").x > 0 else -1   # side of the shoulder in blender X
    tgt = (Vector((sx_ * 0.30, -0.22, 1.64)) - S_M) * SIZE - MROOT
    sh = Pc(side + "UpperArm") + Vector((0, 0, HZ(side + "UpperArm")))
    el = (Pc(side + "UpperArm") - Vector((0, 0, HZ(side + "UpperArm"))) + Pc(side + "LowerArm") + Vector((0, 0, HZ(side + "LowerArm")))) * 0.5
    wr = Pc(side + "LowerArm") - Vector((0, 0, HZ(side + "LowerArm")))
    best = None
    for a1 in range(-70, 21, 5):
        for a2 in range(-130, -9, 5):
            for ain in range(0, 41, 5):
                Ra1, Ra2 = RY(sx_ * ain * 0.5) @ RX(a1), RY(sx_ * ain) @ RX(a2)
                o, Jn = limb([(side + "UpperArm", el), (side + "LowerArm", wr)], sh, sh, [Ra1, Ra2])
                hc = Jn + Ra2 @ (Pc(side + "Hand") - wr)
                err = (hc - tgt).length + 0.004 * abs(a1 + 25)
                if best is None or err < best[0]:
                    best = (err, o, hc, Ra2)
    print("[horse] hand error", side, round(best[0], 3))
    POSE.update(best[1])
    POSE[side + "Hand"] = (best[2], best[3])
for part in ("UpperTorso", "LowerTorso", "Head"):
    POSE[part] = (Pc(part), Matrix.Identity(3))
sole = {s: POSE[s + "Foot"][0] + MROOT - Vector((0, 0, 0.135)) for s in ("Left", "Right")}   # sole centre, rider/seat space (studs)
print("[horse] foot sole (studs, relative to seat)", {k: tuple(round(c, 2) for c in v) for k, v in sole.items()})

# ================================================================ SADDLE (cloth + seat + girth + stirrups)
FULL = [3, 2, 1, 0, 9, 8, 7]     # right mid side -> top -> left mid side
TOP = [2, 1, 0, 9, 8]


def band(y0, y1, idx, k, col, lift=None):
    rs = []
    for y in (y0, y1):
        r = mirror_ring(half_at(y))
        rs.append([Vector((r[i].x * k, r[i].y, r[i].z + (r[i].z - 1.0) * (k - 1) * 0.5 + (lift(y) if lift else 0))) for i in idx])
    return rs


sad = ([], [])
ys = [0.40, 0.28, 0.14, 0.00, -0.12, -0.22, -0.32]
cl = [band(ys[k], ys[k], FULL, 1.07, "cloth")[0] for k in range(len(ys))]
v, f = loft(cl, lambda i, j: "cloth", cap0="flat", cap1="flat", closed=False)
add(sad, (v, f))
seat_lift = lambda y: 0.035 + (0.06 if y > 0.30 else 0.0) + (0.05 if y < -0.17 else 0.0) - (0.015 if -0.05 < y < 0.2 else 0.0)
sr = [band(y, y, TOP, 1.10, "leather", seat_lift)[0] for y in (0.40, 0.30, 0.18, 0.06, -0.06, -0.16, -0.24)]
v, f = loft(sr, lambda i, j: "leather", cap0="flat", cap1="flat", closed=False)
add(sad, (v, f))
for sx in (-1, 1):   # pommel grab bar: two posts + a cross bar, the rider's hands rest on it
    add(sad, box((sx * 0.30, -0.22, 1.60), 0.022, 0.028, 0.05, "leather"))
add(sad, box((0, -0.22, 1.655), 0.33, 0.028, 0.022, "leather"))
gi = band(-0.30, -0.36, list(range(10)), 1.05, "leatherDark")
v, f = loft(gi, lambda i, j: "leatherDark", closed=True)
add(sad, (v, f))
for s in (1, -1):
    fx = s * -sole["Left"].x / SIZE if False else None
for name_, s in (("Left", 1), ("Right", -1)):
    p = S_M + sole[name_] / SIZE
    tread = Vector((p.x, p.y, p.z - 0.022))
    add(sad, box(tread, 0.085, 0.025, 0.014, "metal"))
    for sx in (-1, 1):
        add(sad, box(tread + Vector((sx * 0.08, 0, 0.085)), 0.013, 0.022, 0.085, "metal"))
    add(sad, box(tread + Vector((0, 0, 0.17)), 0.09, 0.022, 0.014, "metal"))
    add(sad, strap(Vector((p.x * 1.05, 0.05, 1.22)), tread + Vector((0, 0, 0.17)), 0.028, 0.008, "leatherDark"))
build("Saddle", sad[0], sad[1], None, tint=0.03)

# ================================================================ LEGS (jointed: every real joint is its own object, origin at the joint)
def leg_chain(base, chain, hoof, splits, dark_from=3, pivot_shift=1):
    x, y = hoof
    rs = jitter_rings([leg_ring(*c) for c in chain], 0.002)
    so = 1 if x >= 0 else -1
    pr = [Vector((x + so * px, y + py, 0.07)) for px, py in ((0, -.085), (.07, -.05), (.07, .05), (0, .08), (-.065, .05), (-.065, -.05))]
    sole_ = [Vector((p.x * 1.05, p.y + (-.012 if p.y < y else .005), 0.0)) for p in pr]
    NC = len(chain)
    for k, (i0, i1) in enumerate(splits):
        sub = [rs[i] for i in range(i0, i1 + 1)]
        ids = list(range(i0, i1 + 1))
        if k == len(splits) - 1:
            sub += [pr, sole_]
            ids += [NC, NC + 1]
        v, f = loft(sub, lambda i, j, ids=ids: "hoof" if ids[i] >= NC - 1 else ("coatDark" if ids[i] >= dark_from else "coat"), cap0="flat", cap1="flat")
        if chain[0][0][0] < 0:
            f = [(tuple(reversed(ix)), c) for ix, c in f]
        build(base + ("" if k == 0 else str(k + 1)), v, f, None, origin=chain[i0 + (pivot_shift if i0 == 0 else 0)][0])


LEG_PARENT = {}
for s, side in ((1, "R"), (-1, "L")):
    fx = s * 0.2 * BX(-0.45)
    leg_chain("LegF" + side, [((fx * 0.72, -0.42, 1.18), .10, .16), ((fx, -0.45, 1.06), .105, .15), ((fx, -0.45, 0.84), .09, .115, 0.0, 0.0, .01),
                              ((fx, -0.45, 0.60), .072, .085, 0.0, .012), ((fx, -0.45, 0.36), .05, .055),
                              ((fx, -0.45, 0.16), .056, .06), ((fx, -0.47, 0.085), .05, .056)], (fx, -0.48),
              [(0, 3), (3, 5), (5, 6)], dark_from=4)
    hx = s * 0.19 * BX(0.7)
    leg_chain("LegB" + side, [((hx * 0.75, 0.62, 1.16), .115, .18), ((hx, 0.68, 1.08), .125, .19), ((hx, 0.74, 0.88), .10, .17, 0.0, 0.0, .02),
                              ((hx, 0.84, 0.60), .068, .105, .04), ((hx, 0.80, 0.36), .05, .06),
                              ((hx, 0.80, 0.16), .056, .06), ((hx, 0.77, 0.085), .05, .056)], (hx, 0.76),
              [(0, 2), (2, 3), (3, 5), (5, 6)], dark_from=4)
    for nm, n in (("LegF" + side, 3), ("LegB" + side, 4)):
        for k in range(2, n + 1):
            LEG_PARENT[nm + str(k)] = nm + ("" if k == 2 else str(k - 1))

# ================================================================ TAIL (4 jointed segments so it can swish)
TAIL = [((0, 0.95, 1.27), .045, .05), ((0, 1.07, 1.22), .07, .075), ((0, 1.15, 1.05), .08, .09),
        ((0, 1.18, 0.85), .075, .085), ((0, 1.16, 0.65), .055, .065), ((0, 1.12, 0.48), .03, .04)]
trs, TF = [], []
for k, (c, w, d) in enumerate(TAIL):
    c = Vector(c)
    t = (Vector(TAIL[min(k + 1, len(TAIL) - 1)][0]) - Vector(TAIL[max(k - 1, 0)][0])).normalized()
    sd = Vector((1, 0, 0))
    up = t.cross(sd).normalized()
    ring = []
    for a in (0, 60, 120, 180, 240, 300):
        ar = math.radians(a)
        ring.append(c + up * math.cos(ar) * d + sd * math.sin(ar) * w + Vector((RNG.uniform(-.004, .004), RNG.uniform(-.004, .004), RNG.uniform(-.004, .004))))
    trs.append(ring)
    TF.append((c, t, up, sd, w, d))
TSEG = [(0, 2), (2, 3), (3, 4), (4, 5)]
for si, (i0, i1) in enumerate(TSEG):
    last = si == len(TSEG) - 1
    v, f = loft(trs[i0:i1 + 1], lambda i, j: "mane", cap0="flat" if si == 0 else None, cap1=((0, 1.11, 0.36), "mane") if last else None)
    tg = (list(v), list(f))
    for k in (2, 3, 4, 5):
        if not (i0 <= k < i1 or (last and k == i1)):
            continue
        c, t, up, sd, w, d = TF[k]
        for a in (0, 90, 180, 270):
            ar = math.radians(a + (45 if k % 2 else 0))
            rad = (up * math.cos(ar) + sd * math.sin(ar)).normalized()
            pp = c + up * math.cos(ar) * d * 0.8 + sd * math.sin(ar) * w * 0.8
            add(tg, shard(pp, rad, t + rad * 0.15, 0.17 if k < 5 else 0.14, 0.05, "mane", crease=0.5))
    build("Tail" + ("" if si == 0 else str(si + 1)), tg[0], tg[1], None, origin=TF[i0][0])
    if si:
        LEG_PARENT["Tail" + str(si + 1)] = "Tail" + ("" if si == 1 else str(si))

# ================================================================ SURFACE DETAIL (mane, forelock, ears, eyes, bridle)
SURF_BODY = body
mane = ([], [])
# continuous draped RIBBON from the crest (one sheet, its base sunk into the neck, jagged hanging edge) instead of loose blades
rows = []
YS = [-1.06 + 0.055 * i for i in range(12)]
for k, y in enumerate(YS):
    p, n = surf((0, y, 3.0), (0, 0, -1))
    ln = 1.0 if k % 2 == 0 else 0.72
    grow = 0.8 + 0.04 * k
    B0 = p + Vector((-0.022, 0, 0)) - n * 0.012
    Rg = p + n * 0.055 * grow + Vector((0.02, 0, 0))
    Tp = p + Vector((0.115 * ln * grow, 0.03, -0.075 * ln))
    Tq = Tp + Vector((0.025, 0.012, -0.05 * ln))
    B1 = p + Vector((0.04, 0, 0)) - n * 0.012
    rows.append([B0, Rg, Tp, Tq, B1])
mv = [v for r in rows for v in r]
mf = []
for i in range(len(rows) - 1):
    for kk in range(4):
        a_, b_ = i * 5 + kk, i * 5 + kk + 1
        mf.append(((a_, b_, b_ + 5, a_ + 5), "mane"))
add(mane, (mv, mf))
p, n = surf((0, -1.17, 3.0), (0, 0, -1))
if p is not None:   # forelock
    add(mane, shard(p, n, Vector((0, -0.6, -0.7)), 0.14, 0.045, "mane", crease=0.6))
build("Mane", mane[0], mane[1], None, tint=0.03)

ears = ([], [])
for s in (1, -1):
    b = [Vector((s * .045, -1.07, 1.90)), Vector((s * .105, -1.05, 1.87)), Vector((s * .095, -1.00, 1.87)), Vector((s * .045, -1.01, 1.91))]
    tip = Vector((s * .10, -1.01, 2.06))
    inner = Vector((s * .08, -1.065, 1.95))
    vs = b + [tip, inner]
    fs = [((0, 4, 5), "nose"), ((5, 4, 1), "nose"), ((0, 5, 1), "nose"), ((1, 4, 2), "coat"), ((2, 4, 3), "coat"), ((3, 4, 0), "coat"), ((0, 1, 2, 3), "coat")]
    if s < 0:
        fs = [(tuple(reversed(i)), c) for i, c in fs]
    add(ears, (vs, fs))
build("Ears", ears[0], ears[1], None)

eyes = ([], [])
brow = ([], [])
for s in (1, -1):
    p, n = surf((s * 0.5, -1.30, 1.655), (-s, 0, 0))
    if p is not None:
        u2, v2 = eye_frame(p, n, 6)
        eye_gem(eyes, p, n, u2, v2, L=0.12, H=0.065, col="coatDark")                                   # lid / socket rim
        eye_gem(eyes, p + n * 0.006, n, u2, v2, L=0.095, H=0.052, col="iris")                                 # iris (big, horses' eyes are dark and large)
        eye_gem(eyes, p + n * 0.012 + u2 * 0.004, n, u2, v2, L=0.052, H=0.034, col="eye")                     # pupil
        eye_gem(eyes, p + n * 0.017 - u2 * 0.013 + v2 * 0.012, n, u2, v2, L=0.022, H=0.014, col="glint")     # catch-light
        add(brow, shard(p + v2 * 0.035 - u2 * 0.03, n, u2 * 1.0 + v2 * 0.1, 0.085, 0.02, "coatDark", sink=0.004, crease=0.8))   # brow ridge
        add(brow, shard(p - v2 * 0.034 - u2 * 0.02, n, u2 * 1.0, 0.07, 0.012, "coatDark", sink=0.004, crease=0.6))                # lower lid
        q, qn = surf((s * 0.5, -1.17, 1.50), (-s, 0, 0))   # jaw / cheek line
        if q is not None:
            add(brow, shard(q, qn, Vector((0, 1, 0.35)), 0.12, 0.03, "coatDark", sink=0.004, crease=0.6))
    for z_ in (1.472,):   # nostril
        nu, nv = Vector((s * 0.7, 0, 0.7)).normalized(), Vector((0, 0, 1))
        eye_gem(eyes, Vector((s * 0.047, -1.722, z_)), Vector((s * 0.35, -1, 0)).normalized(), Vector((s, 0, 0)), nv, L=0.05, H=0.024)
build("Eyes", eyes[0], eyes[1], None, tint=0.0)
build("FaceDetail", brow[0], brow[1], None, tint=0.03)

br = ([], [])
for y0, y1, idx, k in ((-1.52, -1.47, list(range(10)), 1.05), (-1.215, -1.185, FULL, 1.05), (-1.12, -1.09, FULL, 1.04)):
    v, f = loft(band(y0, y1, idx, k, "leatherDark"), lambda i, j: "leatherDark", closed=len(idx) == 10)
    add(br, (v, f))
for s in (1, -1):
    add(br, box((s * 0.115 * BX(-1.6), -1.585, 1.375), 0.012, 0.02, 0.012, "metal"))
build("Bridle", br[0], br[1], None, tint=0.02)

root = assemble(body)
preview_light()
bpy.context.view_layer.update()
for child, par in LEG_PARENT.items():       # joint hierarchy (keep the rest world position)
    c, pr_ = bpy.data.objects[child], bpy.data.objects[par]
    c.parent = pr_
    c.matrix_parent_inverse = pr_.matrix_world.inverted()
bpy.context.view_layer.update()

# ================================================================ ONE MESH + ONE RIG (user 2026-12-05: "ปั้นให้เป็นชิ้นเดียวกันหมด แค่มีกระดูกเยอะหน่อย")
# Everything built above (body, neck, head, jointed legs, tail, mane, saddle, bridle...) is merged into ONE mesh "Horse" (a material slot per
# colour) and skinned to ONE armature "HorseRig" with weights blended at every joint, so nothing is a loose piece any more.
SM = lambda x, a, b: min(1.0, max(0.0, (x - a) / (b - a)))
FRONT_J, HIND_J = [0.60, 0.16], [0.88, 0.60, 0.16]
TAIL_PTS = [Vector(c) * SIZE for c, w, d in TAIL]


def leg_bones(nm):
    return (["%s_up" % nm, "%s_fore" % nm, "%s_pas" % nm] if nm.startswith("LegF")
            else ["%s_thigh" % nm, "%s_gask" % nm, "%s_cannon" % nm, "%s_pas" % nm])


def chain_w(z, joints, bones, blend=0.07):
    u = [SM(b - z, -blend, blend) for b in joints]
    w = {bones[0]: 1 - u[0]}
    for k in range(1, len(joints)):
        w[bones[k]] = u[k - 1] - u[k]
    w[bones[-1]] = u[-1]
    return w


def weights_for(name, co):
    y, z = co.y / SIZE, co.z / SIZE
    if name.startswith(("Body", "Mane")):
        hd = SM(-y, 1.02, 1.14)
        nk = SM(-y, 0.58, 0.80) * (1 - hd)
        return {"Head": hd, "Neck": nk, "Spine": 1 - hd - nk}
    if name.startswith(("Ears", "Eyes", "FaceDetail", "Bridle")):
        return {"Head": 1.0}
    if name.startswith("Saddle"):
        return {"Spine": 1.0}
    if name.startswith("Tail"):
        best, bt = 1e9, 0.0
        for i in range(len(TAIL_PTS) - 1):
            a, b = TAIL_PTS[i], TAIL_PTS[i + 1]
            ab = b - a
            t_ = max(0.0, min(1.0, (co - a).dot(ab) / ab.length_squared))
            d_ = (a + ab * t_ - co).length
            if d_ < best:
                best, bt = d_, i + t_
        u = [SM(bt, b - 0.3, b + 0.3) for b in (2, 3, 4)]
        w = {"Tail1": 1 - u[0], "Tail2": u[0] - u[1], "Tail3": u[1] - u[2], "Tail4": u[2]}
        sp = 1 - SM(bt, 0.05, 0.6)
        return {**{k: v * (1 - sp) for k, v in w.items()}, "Spine": sp}
    if name.startswith("Leg"):
        nm = name[:5]
        front = nm.startswith("LegF")
        w = chain_w(z, FRONT_J if front else HIND_J, leg_bones(nm))
        sp = SM(z, 1.12, 1.30) if front else SM(z, 1.16, 1.34)
        out = {k: v * (1 - sp) for k, v in w.items()}
        out["Spine"] = sp
        return out
    return {"Spine": 1.0}


srcs = [o for o in sc.objects if o.type == "MESH"]
bpy.context.view_layer.update()
WM = {o: o.matrix_world.copy() for o in srcs}
bm = bmesh.new()
tint_l = bm.loops.layers.float_color.new("tint")
mats, matidx, VW = [], {}, []
for o in srcs:
    me = o.data
    vmap = []
    for v in me.vertices:
        nv = bm.verts.new(WM[o] @ v.co)
        vmap.append(nv)
        VW.append(weights_for(o.name, nv.co))
    ta = me.color_attributes.get("tint")
    for pl in me.polygons:
        try:
            fc = bm.faces.new([vmap[i] for i in pl.vertices])
        except ValueError:
            continue
        mt = me.materials[pl.material_index]
        fc.material_index = matidx.setdefault(mt.name, len(matidx))
        if mt not in mats:
            mats.append(mt)
        fc.smooth = False
        for lp, li in zip(fc.loops, pl.loop_indices):
            lp[tint_l] = tuple(ta.data[li].color) if ta else (1, 1, 1, 1)
hm = bpy.data.meshes.new("Horse")
bm.to_mesh(hm)
bm.free()
for mt in sorted(mats, key=lambda m: matidx[m.name]):
    hm.materials.append(mt)
horse = bpy.data.objects.new("Horse", hm)
sc.collection.objects.link(horse)
for o in srcs:
    bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in sc.objects if o.type == "EMPTY"]:
    bpy.data.objects.remove(o, do_unlink=True)

# ---- armature (studs). Legs: front 3 bones (shoulder-forearm / forearm-cannon / pastern-hoof), hind 4 (thigh / gaskin / hock-cannon / pastern)
arm_d = bpy.data.armatures.new("HorseRig")
arm = bpy.data.objects.new("HorseRig", arm_d)
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
EB = arm_d.edit_bones
BONES = [("Root", (0, 0, 0), (0, 0, 0.3), None), ("Spine", (0, 0, 1.0), (0, -0.5, 1.05), "Root"),
         ("Neck", (0, -0.62, 1.2), (0, -0.95, 1.65), "Spine"), ("Head", (0, -0.95, 1.65), (0, -1.7, 1.40), "Neck"),
         ("Rider", tuple(S_M), (S_M.x, S_M.y, S_M.z + 0.2), "Spine")]
for s_, sd in ((1, "R"), (-1, "L")):
    fx = s_ * 0.2 * BX(-0.45)
    hx = s_ * 0.19 * BX(0.7)
    n = "LegF" + sd
    BONES += [(n + "_up", (fx, -0.45, 1.10), (fx, -0.45, 0.60), "Spine"), (n + "_fore", (fx, -0.45, 0.60), (fx, -0.45, 0.16), n + "_up"),
              (n + "_pas", (fx, -0.45, 0.16), (fx, -0.48, 0.0), n + "_fore")]
    n = "LegB" + sd
    BONES += [(n + "_thigh", (hx, 0.68, 1.16), (hx, 0.74, 0.88), "Spine"), (n + "_gask", (hx, 0.74, 0.88), (hx, 0.84, 0.60), n + "_thigh"),
              (n + "_cannon", (hx, 0.84, 0.60), (hx, 0.80, 0.16), n + "_gask"), (n + "_pas", (hx, 0.80, 0.16), (hx, 0.76, 0.0), n + "_cannon")]
BONES += [("Tail1", TAIL[0][0], TAIL[2][0], "Spine"), ("Tail2", TAIL[2][0], TAIL[3][0], "Tail1"),
          ("Tail3", TAIL[3][0], TAIL[4][0], "Tail2"), ("Tail4", TAIL[4][0], TAIL[5][0], "Tail3")]
for nm, h_, t_, par in BONES:
    eb = EB.new(nm)
    eb.head, eb.tail = Vector(h_) * SIZE, Vector(t_) * SIZE
    if par:
        eb.parent = EB[par]
bpy.ops.object.mode_set(mode="OBJECT")
vgs = {b[0]: horse.vertex_groups.new(name=b[0]) for b in BONES}
for i, w in enumerate(VW):
    for bn, wt in w.items():
        if wt > 0.002:
            vgs[bn].add([i], wt, "REPLACE")
md = horse.modifiers.new("Armature", "ARMATURE")
md.object = arm
horse.parent = arm
bpy.context.view_layer.update()
print("[horse] one mesh:", len(hm.polygons), "faces,", len(hm.materials), "materials | rig:", len(BONES), "bones")

# ================================================================ RIDER (parented to a Rider empty on the saddle; the rider is animated by that empty)
rider = bpy.data.objects.new("Rider", None)
rider.empty_display_size = 0.3
sc.collection.objects.link(rider)
rider.parent = arm
rider.parent_type = "BONE"
rider.parent_bone = "Rider"
bpy.context.view_layer.update()
_pb = arm.pose.bones["Rider"]
rider.matrix_parent_inverse = (arm.matrix_world @ _pb.matrix @ Matrix.Translation((0, _pb.bone.length, 0))).inverted()
rider.location = S_ST
mq = make_mannequin("R", sc, (0, 0, 0))
mq.parent = rider
mq.location = MROOT
for ob in list(mq.children):
    part = ob.name.split("_", 1)[1].replace("_SIZE_ONLY", "")
    cen, R = POSE[part]
    ob.location = cen
    ob.rotation_euler = R.to_euler()
    col = ("skin" if part in ("Head", "LeftHand", "RightHand") else "shirt" if ("Torso" in part and part == "UpperTorso") or "Arm" in part
           else "pants" if part == "LowerTorso" or "UpperLeg" in part or "LowerLeg" in part else "boots")
    ob["col"] = col
    ob.data.materials.clear()
    ob.data.materials.append(material(col))
    ta = ob.data.color_attributes.new("tint", "FLOAT_COLOR", "CORNER")   # the facet material multiplies by 'tint': missing = black
    for li in range(len(ob.data.loops)):
        ta.data[li].color = (1, 1, 1, 1)
bpy.context.view_layer.update()

# ================================================================ ANIMATION
PB = arm.pose.bones
REST_B = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}
BONEMAP = {"Body": "Spine", "Rider": "Rider", "Tail": "Tail1", "Tail2": "Tail2", "Tail3": "Tail3", "Tail4": "Tail4"}
for _sd in ("L", "R"):
    for _k, _n in enumerate(("_up", "_fore", "_pas")):
        BONEMAP["LegF%s%s" % (_sd, "" if _k == 0 else _k + 1)] = "LegF%s%s" % (_sd, _n)
    for _k, _n in enumerate(("_thigh", "_gask", "_cannon", "_pas")):
        BONEMAP["LegB%s%s" % (_sd, "" if _k == 0 else _k + 1)] = "LegB%s%s" % (_sd, _n)
HOOF = [n for n in PB.keys() if n.endswith("_pas")]
for _pb in PB:
    _pb.rotation_mode = "QUATERNION"
arm.animation_data_clear()


def _rot(bn, rx, ry, rz):
    R = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y") @ Matrix.Rotation(math.radians(rx), 3, "X"))
    B = REST_B[bn]
    PB[bn].rotation_quaternion = (B.inverted() @ R @ B).to_quaternion()


def _loc(bn, v):
    PB[bn].location = REST_B[bn].inverted() @ Vector(v)


def pose2(f, body=((0, 0, 0), (0, 0, 0)), **parts):
    """keys one frame of bone poses (world-axis rotations in degrees about each bone's head; same part names as before).
    The lowest hoof is ALWAYS put back on the ground (Root bone), then parts['bob'] metres of air time is added."""
    bob = parts.pop("bob", 0.0)
    for pb in PB:
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    (dl, dr) = body
    _rot("Spine", *dr)
    _loc("Spine", Vector(dl) * SIZE)
    for n, v_ in parts.items():
        bn = BONEMAP[n]
        dl_, dr_ = (v_ if isinstance(v_[0], tuple) else ((0, 0, 0), v_))
        _rot(bn, *dr_)
        if any(dl_):
            _loc(bn, Vector(dl_) * SIZE)
    bpy.context.view_layer.update()
    low = min((arm.matrix_world @ PB[h].tail).z for h in HOOF)
    _loc("Root", (0, 0, -low + bob * SIZE))
    for pb in PB:
        pb.keyframe_insert("location", frame=f)
        pb.keyframe_insert("rotation_quaternion", frame=f)


TW = lambda k, rx, rz: (rx, 0, rz)

# ---- IDLE 1-48 (loop, sampled every 3 frames): breathing, head nod, tail SWISHING (wave runs down the jointed tail, 2 swishes),
#      right forefoot paws once (shoulder forward, knee folds back, fetlock flicks), rider sways with the breath
for f in list(range(1, 49, 3)) + [48]:
    p = (f - 1) / 48.0
    dz = 0.006 * (1 - math.cos(2 * math.pi * p)) / 2
    q = (p - 0.52) / 0.26
    b = math.sin(math.pi * q) if 0 <= q <= 1 else 0.0
    parts = {"LegFR": (-26 * b, 0, 0), "LegFR2": (72 * b, 0, 0), "LegFR3": (22 * b, 0, 0), "bob": 0.0}
    for k, (amp, nm) in enumerate(((9, "Tail"), (16, "Tail2"), (24, "Tail3"), (32, "Tail4"))):
        w = math.sin(2 * math.pi * (2 * p - 0.14 * k))
        parts[nm] = (3 + 2 * math.sin(2 * math.pi * p), 0, amp * w)
    parts["Rider"] = ((0, 0, 0.004 * math.sin(math.pi * p)), (0.6 * math.sin(2 * math.pi * p), 0, 1.2 * math.sin(2 * math.pi * p)))
    pose2(f, ((0, 0, dz), (-0.8 * math.sin(2 * math.pi * p), 0, 0)), **parts)

# ---- RUN 60-84 (loop, 1 s): transverse gallop - hind pair strikes first, fore pair follows. Knees / hocks / fetlocks fold in the swing.
OFF = {"LegBL": 0.00, "LegBR": 0.10, "LegFL": 0.42, "LegFR": 0.52}
for i in range(13):
    f = 60 + 2 * i
    p = i / 12.0
    parts = {}
    for n, off in OFF.items():
        a = 2 * math.pi * (p + off)
        sw, fold = math.sin(a), max(0.0, -math.cos(a))
        if n.startswith("LegF"):
            parts[n] = (38 * sw, 0, 0)
            parts[n + "2"] = (80 * fold, 0, 0)           # knee folds the forearm back
            parts[n + "3"] = (28 * fold - 5, 0, 0)       # fetlock flicks
        else:
            parts[n] = (40 * sw, 0, 0)
            parts[n + "2"] = (14 * fold, 0, 0)           # stifle
            parts[n + "3"] = (-58 * fold, 0, 0)          # hock flexes: hoof comes forward-up
            parts[n + "4"] = (-26 * fold, 0, 0)
    for k, nm in enumerate(("Tail", "Tail2", "Tail3", "Tail4")):
        parts[nm] = (30 + 6 * k + 7 * math.sin(2 * math.pi * (p - 0.1 * k)), 0, 4 * math.sin(2 * math.pi * (p - 0.1 * k)))
    pitch = 5.5 * math.sin(2 * math.pi * (p + 0.30))
    parts["Rider"] = ((0, -0.02, 0.025 * math.cos(4 * math.pi * p) - 0.02), (9 - 0.5 * pitch, 0, 0))
    parts["bob"] = 0.07 * (1 + math.sin(2 * math.pi * (p + 0.05))) / 2
    pose2(f, ((0, 0, 0), (pitch, 0, 0)), **parts)

sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 84
sc.timeline_markers.clear()
for nm, fr in (("Idle", 1), ("Idle_end", 48), ("Run", 60), ("Run_end", 84)):
    sc.timeline_markers.new(nm, frame=fr)
sc.frame_set(1)

# preview: ground + 3/4 camera
gm = bpy.data.meshes.new("HorseGround")
gm.from_pydata([(-14, -14, -0.02), (14, -14, -0.02), (14, 14, -0.02), (-14, 14, -0.02)], [], [(0, 1, 2, 3)])
gmat = bpy.data.materials.new("HorseGroundMat")
gmat.use_nodes = True
next(n for n in gmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.20, 0.30, 0.14, 1)
gm.materials.append(gmat)
sc.collection.objects.link(bpy.data.objects.new("HorseGround", gm))
cam = bpy.data.objects.new("Horse_Cam", bpy.data.cameras.new("Horse_Cam"))
sc.collection.objects.link(cam)
tgt = Vector((0, 0, 4.0))
cam.location = tgt + Vector((-13.5, -15.0, 3.0))
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
sc.camera = cam
print("[horse] built. frames: Idle 1-48, Run 60-84")
