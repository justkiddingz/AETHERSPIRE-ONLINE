"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - MARSH STALKER (Fungal Bog, Lv 24-27, aggro 70%).
"นกกระสายักษ์ ขายาว จะงอยแหลม" - a tall predatory heron: long S-neck, dagger beak, plume crest, folded wings with
sharp primaries, stilt legs with backward-bending ankles and spread toes, glowing hunter eyes.
JOINT CHAINS (facet_joints, user 2026-12-04): neck 3 segments + head + lower beak, wings 2 each, legs 3 each, tail.
IDLE ONLY for now (1-48): neck sway + head tilts (watching the water), feather ruffle. Variants: Slate / Reed / Night.
Own scene "MarshStalker".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "MarshStalker"
SIZE = 1.0
VARIANTS = {
    "Slate": {"feather": (0.52, 0.58, 0.66), "featherDark": (0.26, 0.30, 0.38), "chest": (0.88, 0.88, 0.86),
              "crest": (0.12, 0.13, 0.17), "eye": (1.0, 0.65, 0.15)},
    "Reed": {"feather": (0.62, 0.50, 0.36), "featherDark": (0.36, 0.26, 0.18), "chest": (0.90, 0.84, 0.70),
             "crest": (0.24, 0.14, 0.10), "eye": (1.0, 0.85, 0.30)},
    "Night": {"feather": (0.26, 0.26, 0.36), "featherDark": (0.12, 0.12, 0.20), "chest": (0.60, 0.62, 0.72),
              "crest": (0.50, 0.28, 0.62), "eye": (1.0, 0.35, 0.40)},
}
SHARED = {"beak": (0.90, 0.70, 0.25), "beakDark": (0.40, 0.28, 0.12), "leg": (0.55, 0.48, 0.25), "claw": (0.12, 0.10, 0.09),
          "pupil": (0.05, 0.04, 0.03)}
GLOW = {"eye": 2.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

FR = (0, -1, 0)


def body_cols(i, r, j):
    return "chest" if j in (4, 5, 6) else ("featherDark" if j in (3, 7) else "feather")


# ---- torso: an egg tilted up at the chest
body = chain(["Body"], [(0, 0.32, 0.98), (0, -0.20, 1.12)], lambda t: (.20, .21 if t > .3 else .17), body_cols, n=10,
             tip=(0, -0.27, 1.16))[0]
# ---- neck S-curve + head
NJ = [(0, -0.20, 1.16), (0, -0.30, 1.38), (0, -0.22, 1.58), (0, -0.30, 1.77)]
NECK = ["N1", "N2", "N3"]
chain(NECK, NJ, lambda t: (.085 - .012 * t, .09 - .013 * t), lambda i, r, j: "chest" if j in (4, 5, 6) else "feather", n=8,
      up=FR, parent="Body")
HJ = [(0, -0.30, 1.77), (0, -0.44, 1.81)]
head = chain(["Head"], HJ, lambda t: (.065, .075 - .01 * t), lambda i, r, j: "feather", n=8, parent="N3")[0]
# upper beak (long dagger) built onto the head; lower beak = Jaw
bg = ([], [])
add(bg, loft([ring_at(Vector((0, -0.43, 1.805)), (0, -1, 0), (0, 0, 1), .032, .03, 6),
              ring_at(Vector((0, -0.60, 1.79)), (0, -1, -0.05), (0, 0, 1), .022, .02, 6)],
             lambda i, j: "beakDark" if j in (2, 3, 4) else "beak", cap0="flat", cap1=((0, -0.86, 1.765), "beak")))
add(head_g := bg, ([], []))
build("Beak", bg[0], bg[1], None, origin=(0, -0.43, 1.80))
PARENTS["Beak"] = "Head"
jg = loft([ring_at(Vector((0, -0.43, 1.772)), (0, -1, 0), (0, 0, 1), .028, .014, 6),
           ring_at(Vector((0, -0.60, 1.765)), (0, -1, 0), (0, 0, 1), .019, .011, 6)],
          lambda i, j: "beakDark", cap0="flat", cap1=((0, -0.82, 1.755), "beak"))
build("Jaw", jg[0], jg[1], None, origin=(0, -0.43, 1.772))
PARENTS["Jaw"] = "Head"
# eyes + crest plumes
SURF_BODY = head
ey, cr = ([], []), ([], [])
for s in (1, -1):
    p, n = surf((s * 0.5, -0.40, 1.815), (-s, 0, 0))
    if p is not None:
        u2, v2 = eye_frame(p, n, 12)
        c = eye_gem(ey, p, n, u2, v2, L=0.04, H=0.022)
        add(ey, ([c + n * 0.008 + v2 * 0.01, c + n * 0.01 + u2 * 0.006, c + n * 0.008 - v2 * 0.01, c + n * 0.01 - u2 * 0.006],
                 [((0, 1, 2), "pupil"), ((0, 2, 3), "pupil")]))
        add(cr, shard(p + u2 * 0.02 + v2 * 0.02, n, u2 * 1.0 + v2 * 0.2, 0.06, 0.012, "crest", sink=0.005))   # dark eye stripe
for k, (L, up) in enumerate(((0.26, 0.25), (0.22, 0.1), (0.17, 0.0))):
    add(cr, shard(Vector((0, -0.30 - 0.01 * k, 1.83 - 0.012 * k)), (0, 0.2, 1), (0, 1, up), L, 0.02, "crest", crease=0.5))
build("Eyes", ey[0], ey[1], None, tint=0.0)
build("Crest", cr[0], cr[1], None)
PARENTS["Eyes"] = "Head"
PARENTS["Crest"] = "Head"
# neck plumes (chest ruff hanging down)
SURF_BODY = bpy.data.objects["N1"]
ru = ([], [])
for a in (-50, -25, 0, 25, 50):
    ar = math.radians(a)
    p, n = surf((math.sin(ar) * 0.6, -0.8, 1.22), (-math.sin(ar), 1, 0))
    if p is not None:
        add(ru, shard(p, n, (0, -0.1, -1), 0.2, 0.03, "chest", crease=0.4))
build("Ruff", ru[0], ru[1], None)
PARENTS["Ruff"] = "N1"


# ---- WINGS folded along the sides (2 segments: arm coverts + primaries), feather blades along the lower edge
def wing_cols(i, r, j):
    return "featherDark" if j in (3, 4, 5) else "feather"


WINGS = []
for s, side in ((1, "R"), (-1, "L")):
    J = [(s * .19, -0.14, 1.20), (s * .23, 0.16, 1.13), (s * .17, 0.50, 0.96)]

    def feathers(i, g, s=s, J=J):
        a, b = Vector(J[i]), Vector(J[i + 1])
        for k in range(4):
            c = a.lerp(b, (k + 0.5) / 4) - Vector((0, 0, 0.10 if i == 0 else 0.07))
            add(g, shard(c, (s, 0, 0), Vector((0, 0.8, -0.7 if i == 0 else -0.3)), 0.16 if i == 0 else 0.2, 0.04,
                         "featherDark", sink=0.0, crease=0.3))

    chain(["WingU" + side, "WingL" + side], J, lambda t: (.035, .15 - .03 * t), wing_cols, n=6, up=(0, 0, 1),
          tip=(s * .13, 0.68, 0.86), parent="Body", extra=feathers)
    WINGS += ["WingU" + side, "WingL" + side]
# ---- tail fan
tf = ([], [])
for k in range(5):
    a = (k - 2) * 0.22
    add(tf, shard(Vector((0, 0.30, 1.0)), (0, 0.3, 1), (math.sin(a), 1, -0.35), 0.26, 0.05, "featherDark" if k % 2 else "feather",
                  crease=0.3))
build("Tail", tf[0], tf[1], None, origin=(0, 0.30, 1.0))

# ---- LEGS: stilts, ankle bends backward, 3 front toes + 1 back
LEGS = []
for s, side in ((1, "R"), (-1, "L")):
    J = [(s * .09, 0.04, 0.98), (s * .11, 0.12, 0.52), (s * .11, 0.02, 0.05), (s * .11, -0.16, 0.015)]

    def toes(i, g, s=s, J=J):
        if i != 2:
            return
        b = Vector(J[3]) + Vector((0, 0.08, 0))
        for d in ((s * 0.45, -1, 0), (0, -1, 0), (-s * 0.45, -1, 0), (0, 1, 0)):
            d = Vector(d).normalized()
            L = 0.16 if d.y < 0 else 0.09
            add(g, loft([ring_at(b, d, (0, 0, 1), .016, .014, 5), ring_at(b + d * L, d, (0, 0, 1), .01, .009, 5)],
                        lambda r, j: "leg", cap0="flat", cap1=(tuple(b + d * (L + 0.03) - Vector((0, 0, 0.005))), "claw")))

    chain(["LegU" + side, "LegL" + side, "Foot" + side], J,
          lambda t: (.06, .07) if t < 0.6 else ((.026, .028) if t < 2 else (.022, .02)),
          lambda i, r, j: "feather" if i == 0 else "leg", n=6, parent="Body", extra=toes)
    LEGS += ["LegU" + side, "LegL" + side, "Foot" + side]

assemble_j(body)
preview_light()

# ================================================================ IDLE: watching the water - neck sways, head snaps to look,
# beak clacks once, wings ruffle, tail flicks
anim_setup(["Body"] + NECK + ["Head", "Jaw", "Tail"] + WINGS + LEGS, alive=(), dead=())


def idle(ph):
    br = math.sin(math.tau * ph)
    parts = merge(wave(NECK, 4, ph, lag=0.12, axis=0), wave(NECK, 3, ph + 0.3, lag=0.15, axis=2))
    look = 1.0 if 0.25 < ph < 0.55 else (-1.0 if 0.7 < ph < 0.9 else 0.0)
    parts["Head"] = (-3 * br, 18 * look * 0.4, 22 * look)
    parts["Jaw"] = (12 if 0.58 < ph < 0.66 else 0, 0, 0)
    parts["Tail"] = (-6 * math.sin(math.tau * ph * 2), 0, 0)
    for s, sg in (("R", 1), ("L", -1)):
        parts["WingU" + s] = (0, sg * 2 * br, -sg * 2 * br)
        parts["WingL" + s] = (0, 0, sg * 3 * math.sin(math.tau * (ph - 0.15)))
    return ((0, 0, -0.006 * (1 - br)), (-1.5 * br, 0, 0)), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.1)
