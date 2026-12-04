"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - BOG GOLEM (Sunken Shrine, Lv 28-30, always aggressive).
"โกเลมโคลน มีรากพัน" - a hulking mud golem from the drowned shrine: huge shoulders, small sunken head with glowing
eye slits, long arms ending in heavy fists, roots wrapped round the limbs, stones stuck in the mud, moss on the
shoulders, mud dripping, an old shrine rune-stone glowing in its chest.
JOINT CHAINS (facet_joints, user 2026-12-04): pelvis + chest spine + head, arms 3 each, legs 3 each.
IDLE ONLY for now (1-48): heavy breathing, arms hang and sway, mud weight shift. Variants: Bogstone / Clay / Silt.
Own scene "BogGolem".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "BogGolem"
SIZE = 1.0
VARIANTS = {
    "Bogstone": {"mud": (0.36, 0.28, 0.20), "mudDark": (0.22, 0.17, 0.12), "root": (0.46, 0.34, 0.22), "moss": (0.36, 0.52, 0.20),
             "eye": (0.75, 1.0, 0.35)},
    "Clay": {"mud": (0.52, 0.32, 0.22), "mudDark": (0.33, 0.19, 0.13), "root": (0.36, 0.26, 0.18), "moss": (0.45, 0.55, 0.22),
             "eye": (1.0, 0.70, 0.30)},
    "Silt": {"mud": (0.34, 0.37, 0.38), "mudDark": (0.20, 0.23, 0.25), "root": (0.42, 0.36, 0.28), "moss": (0.30, 0.50, 0.42),
             "eye": (0.45, 0.95, 1.0)},
}
SHARED = {"stone": (0.55, 0.55, 0.52), "stoneDark": (0.36, 0.36, 0.35), "dark": (0.06, 0.05, 0.05)}
GLOW = {"eye": 3.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

FR = (0, -1, 0)


def mud_cols(i, r, j):
    return "mudDark" if (j + i) % 4 == 0 or r == 0 else "mud"


def rock(dst, c, n, r, col="stone"):
    n = Vector(n).normalized()
    rs = [ring_at(Vector(c) - n * r * 0.5, n, (0, 0, 1), r, r * 0.8, 5, jit=r * 0.12),
          ring_at(Vector(c) + n * r * 0.25, n, (0, 0, 1), r * 0.8, r * 0.65, 5, jit=r * 0.1)]
    add(dst, loft(rs, lambda i, j: "stoneDark" if i == 0 else col, cap0="flat", cap1=(tuple(Vector(c) + n * r * 0.6), col)))


def root_wrap(dst, a, b, rad, turns=1.0, thick=0.03):
    """a root spiralling round a limb from a to b"""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    side = t.orthogonal().normalized()
    up = t.cross(side)
    pts = []
    for k in range(9):
        u = k / 8
        ang = math.tau * turns * u
        pts.append(a.lerp(b, u) + (side * math.cos(ang) + up * math.sin(ang)) * rad)
    rs = [ring_at(p, (pts[min(k + 1, 8)] - pts[max(k - 1, 0)]), t, thick * (1 - 0.4 * abs(k - 4) / 4), thick, 5)
          for k, p in enumerate(pts)]
    add(dst, loft(rs, lambda i, j: "root", cap0=tuple(pts[0] - t * 0.02), cap1=tuple(pts[-1] + t * 0.02)))


# ---- spine
body = chain(["Body"], [(0, 0.0, 0.74), (0, -0.02, 1.02)], lambda t: (.33, .27), mud_cols, n=9, up=FR)[0]


def chest_extra(i, g):
    root_wrap(g, (0.42, -0.05, 1.05), (-0.36, -0.1, 1.5), 0.36, 0.55, 0.04)


chest = chain(["Chest"], [(0, -0.02, 1.0), (0, -0.07, 1.58)], lambda t: (.36 + .16 * t, .30 + .02 * t), mud_cols, n=9, up=FR,
              parent="Body", extra=chest_extra)[0]
head = chain(["Head"], [(0, -0.14, 1.50), (0, -0.20, 1.80)], lambda t: (.17 - .03 * t, .16), mud_cols, n=7, up=FR,
             tip=(0, -0.20, 1.86), parent="Chest")[0]

# face: heavy brow ridge, two glowing slits, a dark mouth crack
SURF_BODY = head
fc, ey = ([], []), ([], [])
for s in (1, -1):
    p, n = surf((s * 0.065, -1, 1.70), (0, 1, 0))
    if p is not None:
        u2, v2 = eye_frame(p, n, -10 * s)
        eye_gem(ey, p, n, u2, v2, L=0.075, H=0.022)
        add(fc, shard(p + v2 * 0.04 - u2 * 0.04 * s, n + v2 * 0.6, Vector((s, 0, 0.1)), 0.11, 0.035, "mudDark", sink=0.01, crease=0.8))
p, n = surf((0, -1, 1.60), (0, 1, 0))
if p is not None:
    add(fc, ([p - Vector((0.05, 0, 0)) + n * 0.005, p + Vector((0, 0, 0.012)) + n * 0.005, p + Vector((0.05, 0, -0.005)) + n * 0.005,
              p - Vector((0, 0, 0.012)) + n * 0.005], [((0, 1, 2, 3), "dark")]))
build("Face", fc[0], fc[1], None, tint=0.0)
build("Eyes", ey[0], ey[1], None, tint=0.0)
PARENTS["Face"] = "Head"
PARENTS["Eyes"] = "Head"

# chest rune-stone (shrine relic) + stones + moss on the shoulders + mud drips
SURF_BODY = chest
dt = ([], [])
p, n = surf((0.05, -1, 1.30), (0, 1, 0))
if p is not None:
    rk = ([], [])
    rock(rk, p + n * 0.02, n, 0.12, "stone")
    build("RuneStone", rk[0], rk[1], None)
    PARENTS["RuneStone"] = "Chest"
    rn = ([], [])
    c = p + n * 0.095
    for a, b in (((0, 0.06), (0, -0.06)), ((-0.04, 0.02), (0.04, 0.02)), ((-0.03, -0.04), (0.03, -0.01))):
        aa, bb = c + Vector((a[0], 0, a[1])), c + Vector((b[0], 0, b[1]))
        d = (bb - aa)
        add(rn, shard(aa, n, d, d.length, 0.012, "eye", sink=0.0, crease=0.3))
    build("Rune", rn[0], rn[1], None, tint=0.0)
    PARENTS["Rune"] = "Chest"
for (x, y, z, r) in ((0.3, -1, 1.45, .07), (-0.25, -1, 1.18, .06), (0.6, 0, 1.5, .08), (-0.6, 0, 1.4, .07), (0.2, 1, 1.4, .08)):
    q, nq = surf((x * 2, y * 2 if y else 0, z), (-x, -y, 0))
    if q is not None:
        rock(dt, q, nq, r)
for a in range(-60, 241, 30):   # moss on the shoulders + upper back
    ar = math.radians(a)
    for side in (1, -1):
        q, nq = surf((side * 0.45 + math.cos(ar) * 0.1, math.sin(ar) * 0.15, 2.4), (0, 0, -1))
        if q is not None:
            add(dt, shard(q, nq, Vector((math.cos(ar), math.sin(ar), 0.5)), 0.1, 0.04, "moss", crease=0.5))
for x, z in ((0.3, 1.15), (-0.2, 1.08), (0.0, 1.1), (0.42, 1.3), (-0.42, 1.25)):   # mud drips hanging off the chest
    q, nq = surf((x, -1, z), (0, 1, 0))
    if q is not None:
        add(dt, shard(q, nq, (0, -0.15, -1), 0.13, 0.03, "mudDark", crease=0.4))
build("ChestDetail", dt[0], dt[1], None)
PARENTS["ChestDetail"] = "Chest"


# ---- ARMS (long, heavy fists) and LEGS (short, thick)
def fist(dst, c, fwd):
    c, fwd = Vector(c), Vector(fwd).normalized()
    rs = [ring_at(c + fwd * z, fwd, (0, -1, 0), w, d, 7, jit=0.006) for z, w, d in ((-0.06, .15, .13), (0.06, .17, .15), (0.16, .13, .12))]
    add(dst, loft(rs, lambda i, j: "mud" if j % 3 else "mudDark", cap0="flat", cap1="flat"))
    for k in (-1, 0, 1):   # knuckle stones
        rock(dst, c + fwd * 0.17 + Vector((0.07 * k, -0.06, 0)), fwd + Vector((0, -0.4, 0)), 0.045)


LIMBS = []
for s, side in ((1, "R"), (-1, "L")):
    AJ = [(s * .50, -0.06, 1.45), (s * .68, -0.03, 1.08), (s * .70, -0.12, 0.74), (s * .68, -0.18, 0.60)]

    def arm_extra(i, g, AJ=AJ, s=s):
        a, b = Vector(AJ[i]), Vector(AJ[i + 1])
        if i < 2:
            root_wrap(g, a.lerp(b, 0.15), a.lerp(b, 0.9), 0.15 - 0.02 * i, 0.9, 0.028)
            add(g, shard(a.lerp(b, 0.6) + Vector((0, -0.12, 0)), (0, -1, 0), (0, -0.1, -1), 0.12, 0.03, "mudDark"))
        else:
            fist(g, b - (b - a).normalized() * 0.05, (b - a))

    chain(["ArmU" + side, "ArmF" + side, "Hand" + side], AJ, lambda t: (.18, .17) if t < 1 else ((.15, .14) if t < 2 else (.13, .12)),
          mud_cols, n=8, up=FR, parent="Chest", extra=arm_extra)
    LIMBS += ["ArmU" + side, "ArmF" + side, "Hand" + side]
    LJ = [(s * .20, 0.0, 0.80), (s * .27, -0.06, 0.44), (s * .28, 0.0, 0.12), (s * .29, -0.24, 0.06)]

    def leg_extra(i, g, LJ=LJ):
        if i == 0:
            root_wrap(g, Vector(LJ[0]).lerp(Vector(LJ[1]), 0.2), Vector(LJ[1]), 0.15, 0.8, 0.026)
        if i == 2:
            for k in (-1, 0, 1):
                rock(g, Vector(LJ[3]) + Vector((0.08 * k, -0.02, -0.01)), (0, -1, 0.3), 0.05, "mudDark")

    chain(["Thigh" + side, "Shin" + side, "Foot" + side], LJ,
          lambda t: (.17, .17) if t < 1 else ((.15, .15) if t < 2 else (.15, .07)), mud_cols, n=8, up=FR if True else (0, 0, 1),
          parent="Body", extra=leg_extra)
    LIMBS += ["Thigh" + side, "Shin" + side, "Foot" + side]

assemble_j(body)
preview_light()

# ================================================================ IDLE: heavy breathing (chest heaves), arms hang and sway with
# the weight, head lolls a little, knees give a touch
anim_setup(["Body", "Chest", "Head"] + LIMBS, alive=(), dead=())


def idle(ph):
    br = math.sin(math.tau * ph)
    sw = math.sin(math.tau * (ph - 0.15))
    parts = {"Chest": (-3 * br, 0, 2 * math.sin(math.tau * (ph + 0.25))), "Head": (4 * br, 0, -3 * math.sin(math.tau * (ph + 0.1)))}
    for s, sg in (("R", 1), ("L", -1)):
        parts["ArmU" + s] = (3 * sw * sg, 0, -sg * 2 * br)
        parts["ArmF" + s] = (-5 * sw * sg - 3 * br, 0, 0)
        parts["Hand" + s] = (-4 * sw * sg, 0, 0)
        parts["Thigh" + s] = (2 * (1 + br) * 0.5, 0, 0)
        parts["Shin" + s] = (-4 * (1 + br) * 0.5, 0, 0)
        parts["Foot" + s] = (2 * (1 + br) * 0.5, 0, 0)
    return ((0, 0, -0.015 * (1 + br) * 0.5), (0, 1.5 * math.sin(math.tau * (ph + 0.25)), 0)), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.9)
