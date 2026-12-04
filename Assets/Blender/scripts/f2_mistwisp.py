"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - MISTWISP (Drowned Grove, Lv 20-23, Wind, aggro 50%).
"ดวงวิญญาณหมอก ลอยได้" - a hooded fog spirit that floats above the water: pointed hood with a dark face and two
glowing slanted eyes, a glowing core in the chest, ragged mist tatters, long wispy arms and a curling tail of mist.
JOINT CHAINS (facet_joints, user 2026-12-04): tail 5 segments, arms 3 each, head on the torso -> soft, drifting motion.
IDLE ONLY for now (1-48). Variants: Pale / Teal / Twilight. Units metres, front = -Y. Own scene "Mistwisp".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "Mistwisp"
SIZE = 1.0
VARIANTS = {
    "Pale": {"mist": (0.80, 0.86, 0.88), "mistDark": (0.55, 0.63, 0.68), "core": (0.70, 0.95, 1.0), "eye": (0.65, 0.95, 1.0)},
    "Teal": {"mist": (0.55, 0.80, 0.76), "mistDark": (0.32, 0.55, 0.54), "core": (0.55, 1.0, 0.80), "eye": (0.80, 1.0, 0.55)},
    "Twilight": {"mist": (0.56, 0.52, 0.72), "mistDark": (0.34, 0.31, 0.50), "core": (0.95, 0.65, 1.0), "eye": (1.0, 0.80, 0.45)},
}
SHARED = {"face": (0.06, 0.07, 0.10)}
GLOW = {"core": 3.0, "eye": 4.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())


def cols(i, r, j):
    return "mistDark" if j in (4, 5, 6) else "mist"


FRONT = (0, -1, 0)
# torso: from the hood down to where the tail starts (vertical, slightly leaning forward)
body = chain(["Body"], [(0, 0.0, 1.22), (0, 0.06, 0.86)], lambda t: (.20 - .04 * t, .17 - .03 * t), cols, n=8, up=FRONT)[0]
# hood: rises from the shoulders, peak swept back
head = chain(["Head"], [(0, 0.0, 1.14), (0, 0.08, 1.42)], lambda t: (.23 - .06 * t, .22 - .05 * t), cols, n=8, up=FRONT,
             tip=(0, 0.26, 1.56), parent="Body")[0]
# tail: curls down and back, thinning to a point
TJ = [(0, 0.06, 0.88), (0, 0.13, 0.66), (0, 0.24, 0.49), (0, 0.38, 0.37), (0, 0.54, 0.31), (0, 0.70, 0.34)]
TAIL = ["T1", "T2", "T3", "T4", "T5"]
chain(TAIL, TJ, lambda t: (max(.03, .16 - .028 * t), max(.03, .14 - .024 * t)), cols, n=8, up=FRONT,
      tip=(0, 0.82, 0.42), parent="Body")
# arms
for s, side in ((1, "R"), (-1, "L")):
    AJ = [(s * .19, -0.01, 1.12), (s * .33, -0.08, .94), (s * .37, -0.20, .80), (s * .34, -0.29, .72)]
    chain(["ArmU" + side, "ArmF" + side, "Hand" + side], AJ, lambda t: (max(.025, .07 - .014 * t), max(.025, .065 - .013 * t)),
          cols, n=6, up=(0, 0, 1), tip=(s * .33, -0.37, .66), parent="Body")
    # 3 mist claws at the hand
    cl = ([], [])
    w = Vector(AJ[-1])
    for k in (-1, 0, 1):
        d = Vector((s * 0.15 * k, -1, -0.6)).normalized()
        add(cl, horn(w + Vector((s * 0.02 * k, 0, 0)), d, (0, 1, 0), 0.11, 0.022, "mistDark", "mist", bend=-0.25, segs=3))
    build("Claws" + side, cl[0], cl[1], None, origin=tuple(w))
    PARENTS["Claws" + side] = "Hand" + side

# face: dark hollow under the hood + slanted glowing eyes
SURF_BODY = head
fc = ([], [])
p, n = surf((0, -1.0, 1.34), (0, 1, 0))
if p is not None:
    u2, v2 = Vector((1, 0, 0)), Vector((0, 0, 1))
    ov = [p + n * 0.02 + u2 * math.sin(a) * 0.14 + v2 * math.cos(a) * 0.12 - n * 0.03 * (abs(math.sin(a)) ** 2) for a in (math.tau * k / 10 for k in range(10))]
    add(fc, (ov + [p + n * 0.005], [((k, (k + 1) % 10, 10), "face") for k in range(10)]))
build("Face", fc[0], fc[1], None, tint=0.0)
ey = ([], [])
for s in (1, -1):
    q, nq = surf((s * 0.06, -1.0, 1.33), (0, 1, 0))
    if q is not None:
        u2, v2 = eye_frame(q, nq, 0)
        e = q + nq * 0.045 + Vector((0, -0.01, 0))
        sl = math.radians(-18 * s)
        ax = Vector((s, 0, 0))
        up_ = Vector((0, 0, 1))
        a1 = (ax * math.cos(sl) + up_ * math.sin(-sl * 0)).normalized()
        L, H = 0.085, 0.032
        tilt = Vector((0, 0, 0.012))
        ev = [e - ax * L * 0.45 - tilt, e + up_ * H, e + ax * L * 0.55 + tilt, e - up_ * H * 0.6, e - nq * 0.01 + Vector((0, -0.01, 0))]
        add(ey, (ev, [((0, 1, 4), "eye"), ((1, 2, 4), "eye"), ((2, 3, 4), "eye"), ((3, 0, 4), "eye")]))
build("Eyes", ey[0], ey[1], None, tint=0.0)
PARENTS["Face"] = "Head"
PARENTS["Eyes"] = "Head"

# core: glowing faceted gem in the chest
SURF_BODY = body
cg = ([], [])
p, n = surf((0, -1.0, 1.04), (0, 1, 0))
if p is not None:
    c = p + n * 0.02
    rs = [ring_at(c + n * z, n, (0, 0, 1), r, r * 1.2, 6) for z, r in ((-0.03, .05), (0.01, .06))]
    add(cg, loft(rs, lambda i, j: "core", cap0="flat", cap1=(tuple(c + n * 0.06), "core")))
build("Core", cg[0], cg[1], None, tint=0.0)

# tatters: ragged mist blades hanging from the hood rim, shoulders and the torso
tt = ([], [])
for z, L in ((1.15, 0.16), (1.0, 0.14), (0.9, 0.12)):
    for a in range(0, 360, 40):
        ar = math.radians(a + (20 if z < 1.1 else 0))
        rad = Vector((math.sin(ar), -math.cos(ar), 0))
        p, n = surf(Vector((0, 0.03, z)) + rad * 0.8, -rad)
        if p is not None:
            add(tt, shard(p, n, Vector((0, 0.35, -1)) + n * 0.3, L * RNG.uniform(0.85, 1.15), 0.045,
                          "mistDark" if (a // 40) % 2 else "mist", crease=0.4))
build("Tatters", tt[0], tt[1], None, tint=0.04)
SURF_BODY = head
ht = ([], [])
for a in range(-150, 151, 30):
    ar = math.radians(a)
    rad = Vector((math.sin(ar), -math.cos(ar), 0))
    p, n = surf(Vector((0, 0.03, 1.22)) + rad * 0.8, -rad)
    if p is not None and abs(a) > 30:
        add(ht, shard(p, n, Vector((0, 0.3, -1)) + n * 0.5, 0.13, 0.04, "mist", crease=0.4))
build("HoodRim", ht[0], ht[1], None, tint=0.04)
PARENTS["HoodRim"] = "Head"

assemble_j(body)
preview_light()

# ================================================================ IDLE: hovering bob, the tail ripples, arms drift, head tilts
LIMBS = [n + s for s in ("R", "L") for n in ("ArmU", "ArmF", "Hand")]
anim_setup(["Body", "Head"] + TAIL + LIMBS, alive=(), dead=())


def idle(ph):
    bob = math.sin(math.tau * ph)
    parts = merge(wave(TAIL, 7, ph, lag=0.15, axis=2, grow=0.3), wave(TAIL, 5, ph + 0.25, lag=0.15, axis=0, grow=0.2))
    parts["Head"] = (3 * math.sin(math.tau * (ph - 0.15)), 0, 4 * math.sin(math.tau * (ph * 1 + 0.3)))
    for s, sg in (("R", 1), ("L", -1)):
        w = math.sin(math.tau * (ph + (0 if sg > 0 else 0.5)))
        parts["ArmU" + s] = (-6 * w, 0, sg * 4 * w)
        parts["ArmF" + s] = (-8 * w, 0, 0)
        parts["Hand" + s] = (-10 * w, 0, 0)
    return ((0, 0, 0.05 + 0.05 * bob), (2 * bob, 0, 0)), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.1)
