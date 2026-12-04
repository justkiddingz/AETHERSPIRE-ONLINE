"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - BLOATCAP (Fungal Bog, Lv 24-27, always aggressive, explodes spores).
"เห็ดพองพิษ ระเบิดสปอร์" - a swollen poison mushroom: a huge bloated cap studded with glowing pustules, gill ring
underneath, pear-shaped stem body with a sickly glowing face, stubby root legs and little arms.
(Different from Floor 1's Capshroom: fat, sick, leaking, ready to burst.)
JOINT CHAINS (facet_joints, user 2026-12-04): stem 2 segments + cap, arms 3, legs 2 -> wobbly, squishy motion.
IDLE ONLY for now (1-48). Variants: Toxic / Sulfur / Ash. Own scene "Bloatcap".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "Bloatcap"
SIZE = 1.0
VARIANTS = {
    "Toxic": {"cap": (0.46, 0.26, 0.56), "capDark": (0.30, 0.15, 0.38), "pus": (0.62, 1.0, 0.30), "eye": (0.70, 1.0, 0.30)},
    "Sulfur": {"cap": (0.80, 0.56, 0.18), "capDark": (0.58, 0.34, 0.10), "pus": (1.0, 0.40, 0.25), "eye": (1.0, 0.55, 0.25)},
    "Ash": {"cap": (0.38, 0.44, 0.52), "capDark": (0.24, 0.28, 0.35), "pus": (0.35, 1.0, 0.85), "eye": (0.45, 1.0, 0.90)},
}
SHARED = {"stem": (0.82, 0.78, 0.66), "stemDark": (0.60, 0.55, 0.45), "gill": (0.45, 0.38, 0.34), "mouth": (0.20, 0.12, 0.12),
          "dark": (0.06, 0.05, 0.05)}
GLOW = {"pus": 1.6, "eye": 3.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

UPF = (0, -1, 0)


def stem_cols(i, r, j):
    return "stemDark" if j in (3, 4, 5, 6, 7) and r == 0 else "stem"


body = chain(["Body"], [(0, 0, 0.14), (0, 0.01, 0.46)], lambda t: (.31 - .04 * t, .29 - .04 * t), stem_cols, n=10, up=UPF)[0]
chain(["StemU"], [(0, 0.01, 0.46), (0, 0.02, 0.80)], lambda t: (.25 - .09 * t, .24 - .09 * t), stem_cols, n=10, up=UPF,
      parent="Body")

# ---- CAP: bloated dome, origin at the top of the stem
C0 = Vector((0, 0.02, 0.78))
CAP = [(0.12, 0.02), (0.46, -0.03), (0.57, 0.06), (0.61, 0.20), (0.58, 0.34), (0.48, 0.46), (0.32, 0.54), (0.15, 0.58)]
rs = [ring_at(C0 + Vector((0, 0, z)), (0, 0, 1), UPF, r * (1 + 0.02 * math.sin(k)), r, 12, jit=0.006)
      for k, (r, z) in enumerate(CAP)]
v, f = loft(rs, lambda i, j: "gill" if i == 0 else ("capDark" if i == 1 or (i >= 3 and j % 3 == 0) else "cap"),
            cap0="flat", cap1=(tuple(C0 + Vector((0, 0, 0.60))), "cap"))
cg = (list(v), list(f))
for k in range(16):   # gill ridges on the underside
    a = math.tau * k / 16
    d = Vector((math.cos(a), math.sin(a), 0))
    add(cg, shard(C0 + d * 0.15 + Vector((0, 0, 0.004)), (0, 0, -1), d, 0.30, 0.025, "gill", sink=0.0, crease=0.6))
cap = build("Cap", cg[0], cg[1], None, origin=tuple(C0))
PARENTS["Cap"] = "StemU"

# pustules: glowing swollen blisters on the cap (some burst = dark crater)
SURF_BODY = cap
pu = ([], [])
for k, (a, el) in enumerate(((0, 30), (50, 55), (100, 25), (150, 45), (200, 30), (250, 60), (300, 35), (330, 70), (20, 80),
                             (130, 75), (230, 20), (75, 15), (185, 15), (290, 15))):
    ar, er = math.radians(a), math.radians(el)
    dirv = Vector((math.cos(ar) * math.cos(er), math.sin(ar) * math.cos(er), math.sin(er)))
    p, n = surf(C0 + Vector((0, 0, 0.2)) + dirv * 2.0, -dirv)
    if p is None:
        continue
    r = 0.06 if k % 3 else 0.085
    rr = [ring_at(p + n * z, n, (0, 0, 1), rad, rad, 7) for z, rad in ((-0.01, r), (r * 0.45, r * 0.85))]
    burst = k in (3, 9)
    add(pu, loft(rr, lambda i, j: "dark" if burst and i == 1 else "pus", cap0="flat",
                 cap1=(tuple(p + n * (r * 0.4 if burst else r * 0.75)), "dark" if burst else "pus")))
build("Pustules", pu[0], pu[1], None, tint=0.0)
PARENTS["Pustules"] = "Cap"

# ---- FACE on the stem: droopy glowing eyes, wavy frown
SURF_BODY = body
fc, ey = ([], []), ([], [])
for s in (1, -1):
    p, n = surf((s * 0.1, -1, 0.42), (0, 1, 0))
    if p is not None:
        u2, v2 = eye_frame(p, n, -14 * s)
        eye_gem(ey, p, n, u2, v2, L=0.095, H=0.045)
        add(fc, shard(p + v2 * 0.035 - u2 * 0.03, n, u2 * s + v2 * -0.3, 0.07, 0.012, "stemDark", sink=0.004, crease=0.6))
for k in range(5):   # wavy mouth
    x = -0.08 + 0.04 * k
    p, n = surf((x, -1, 0.29 + (0.012 if k % 2 else -0.004)), (0, 1, 0))
    if p is not None:
        add(fc, shard(p - Vector((0.017, 0, 0)), n, (1, 0, 0.3 if k % 2 == 0 else -0.3), 0.045, 0.016, "mouth", sink=0.004, crease=0.5))
build("Face", fc[0], fc[1], None, tint=0.0)
build("Eyes", ey[0], ey[1], None, tint=0.0)

# ---- LIMBS
LIMBS = []
for s, side in ((1, "R"), (-1, "L")):
    names = ["ArmU" + side, "ArmF" + side, "Hand" + side]
    chain(names, [(s * .2, -0.01, .56), (s * .32, -0.05, .45), (s * .36, -0.10, .34), (s * .35, -0.15, .27)],
          lambda t: (max(.03, .055 - .008 * t), max(.03, .05 - .007 * t)), lambda i, r, j: "stem", n=6, up=(0, 0, 1),
          tip=(s * .34, -0.17, .22), parent="StemU")
    LIMBS += names
    names = ["Leg" + side, "Foot" + side]
    chain(names, [(s * .12, 0.0, .18), (s * .2, -0.02, .07), (s * .23, -0.13, .03)],
          lambda t: (.075, .07) if t < 1 else (.08, .035), lambda i, r, j: "stemDark" if i == 1 else "stem", n=7, up=(0, 0, 1),
          tip=(s * .23, -0.2, .02), parent="Body")
    LIMBS += names
    # root toes
    rt = ([], [])
    for k in (-1, 0, 1):
        d = Vector((s * 0.4 * k, -1, -0.15)).normalized()
        add(rt, horn(Vector((s * .23, -0.13, .03)), d, (0, 0, -1), 0.09, 0.025, "stemDark", "stemDark", bend=0.2, segs=2))
    build("Toes" + side, rt[0], rt[1], None, origin=(s * .23, -0.13, .03))
    PARENTS["Toes" + side] = "Foot" + side

assemble_j(body)
preview_light()

# ================================================================ IDLE: swollen wobble - the cap lags behind the stem sway,
# breathing in big slow puffs, arms dangle, feet shuffle
anim_setup(["Body", "StemU", "Cap"] + LIMBS, alive=(), dead=())


def idle(ph):
    w = math.sin(math.tau * ph)
    w2 = math.sin(math.tau * (ph - 0.12))
    w3 = math.sin(math.tau * (ph - 0.25))
    parts = {"StemU": (2 * w2, 3 * w2, 0), "Cap": (3 * w3, 5 * w3, 0)}
    for s, sg in (("R", 1), ("L", -1)):
        parts["ArmU" + s] = (-4 * w2, 0, sg * 6 * w3)
        parts["ArmF" + s] = (-6 * w3, 0, 0)
        parts["Hand" + s] = (-8 * w3, 0, 0)
        parts["Leg" + s] = (0, -sg * 2 * w, 0)
    return ((0, 0, 0.01 * (1 + math.sin(math.tau * ph * 2))), (0, 2.5 * w, 0)), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.4)
