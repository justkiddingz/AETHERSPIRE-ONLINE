"""
Aetherspire Online - FLOOR 1 BOSS - GROVEWARDEN (Verdant Glade guardian, Lv 15 gate, arena at (0,6,615)).
User 2026-12-04: "กวาง-ต้นไม้" (an ancient stag that is half tree) + "ข้อต่อที่มากขึ้นและรายละเอียดที่ดีขึ้น".
Built with the faceted kit (facet_lib + facet_joints): bark-plated body, moss back, mushroom caps on the shoulders, a glowing
heartwood scar on the flank, root vines wrapped round the legs and neck, a leaf mane, branching antlers with glowing sprout tips.
JOINT CHAINS: spine 3, neck 3, skull + muzzle + jaw, 2 ears, antlers 2 x (3 beam + 3 tines = 9), legs 4 x 4, tail 3  (~50 moving parts).
IDLE ONLY for now (1-48): slow breathing, neck S-sway, antlers sway with a lag, ear flicks, tail sway, weight shift.
Variants (unique names across scenes!): Ancient / Embermoss / Hoarfrost.  Own scene "Grovewarden".
Config size ~10 x 14 x 10 studs -> SIZE 2.5 (model ~2.4 m tall with antlers -> ~6 m = 17 studs; shrink SIZE if too big).
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
DESIGN = globals().get("DESIGN", "elder")


def pal(base, **over):
    d = dict(base)
    d.update(over)
    return d


_ELDER = {"bark": (0.37, 0.26, 0.16), "barkDark": (0.22, 0.15, 0.09), "belly": (0.62, 0.52, 0.36), "moss": (0.34, 0.52, 0.20),
          "leaf": (0.46, 0.64, 0.22), "antler": (0.58, 0.45, 0.28), "antlerTip": (0.88, 0.80, 0.55), "cap": (0.88, 0.42, 0.15),
          "sprout": (1.0, 0.82, 0.30), "eye": (1.0, 0.85, 0.35)}
_BLOSSOM = {"bark": (0.66, 0.58, 0.52), "barkDark": (0.44, 0.36, 0.34), "belly": (0.94, 0.90, 0.82), "moss": (0.55, 0.74, 0.46),
            "leaf": (0.97, 0.62, 0.74), "antler": (0.80, 0.68, 0.60), "antlerTip": (1.0, 0.92, 0.85), "cap": (0.97, 0.62, 0.74),
            "sprout": (1.0, 0.93, 0.70), "eye": (1.0, 0.82, 0.60)}
_THORN = {"bark": (0.17, 0.19, 0.15), "barkDark": (0.08, 0.09, 0.07), "belly": (0.34, 0.30, 0.22), "moss": (0.30, 0.40, 0.14),
          "leaf": (0.50, 0.20, 0.12), "antler": (0.30, 0.24, 0.18), "antlerTip": (0.80, 0.25, 0.14), "cap": (0.70, 0.15, 0.10),
          "sprout": (1.0, 0.28, 0.12), "eye": (1.0, 0.30, 0.15)}
_OAK = {"bark": (0.40, 0.28, 0.17), "barkDark": (0.24, 0.16, 0.10), "belly": (0.58, 0.44, 0.28), "moss": (0.30, 0.48, 0.18),
        "leaf": (0.30, 0.62, 0.24), "antler": (0.46, 0.33, 0.20), "antlerTip": (0.60, 0.80, 0.30), "cap": (0.88, 0.42, 0.15),
        "sprout": (1.0, 0.78, 0.25), "eye": (1.0, 0.80, 0.30)}
DESIGNS = {
    # A: ancient mossy stag - mushrooms, moss back, bud-tipped antlers
    "elder": dict(scene="GwElder", bulk=1.0, spread=1.0, aheight=1.0, ath=1.0, plates=False, mushrooms=True, blossom=False,
                  canopy=False, thorns=0, hang=False, cracks=False, knot=False, buttress=False,
                  variants={"Ancient": _ELDER, "Embermoss": pal(_ELDER, bark=(0.33, 0.20, 0.14), leaf=(0.86, 0.42, 0.14),
                                                               sprout=(1.0, 0.55, 0.20), cap=(0.78, 0.18, 0.14)),
                            "Hoarfrost": pal(_ELDER, bark=(0.38, 0.40, 0.44), belly=(0.78, 0.82, 0.86), moss=(0.55, 0.74, 0.70),
                                             leaf=(0.70, 0.86, 0.84), antler=(0.74, 0.80, 0.84), cap=(0.40, 0.62, 0.90),
                                             sprout=(0.55, 0.95, 1.0), eye=(0.60, 0.95, 1.0))}),
    # B: blossom warden - slim and graceful, antlers in bloom, cream belly, petals on the back
    "blossom": dict(scene="GwBlossom", bulk=0.88, spread=1.3, aheight=1.15, ath=0.8, plates=False, mushrooms=False, blossom=True,
                    canopy=False, thorns=0, hang=False, cracks=False, knot=False, buttress=False,
                    variants={"Blossom": _BLOSSOM, "Moonpetal": pal(_BLOSSOM, leaf=(0.78, 0.82, 1.0), sprout=(0.75, 0.9, 1.0),
                                                                    bark=(0.55, 0.57, 0.66)),
                              "Dusk": pal(_BLOSSOM, leaf=(0.80, 0.45, 0.85), bark=(0.40, 0.34, 0.46), belly=(0.80, 0.74, 0.88))}),
    # C: thornlord - hunched and armoured, spiked plates down the spine, huge thorn antlers, glowing cracks, claw roots
    "thorn": dict(scene="GwThorn", bulk=1.2, spread=0.95, aheight=1.0, ath=1.35, plates=True, mushrooms=False, blossom=False,
                  canopy=False, thorns=2, hang=True, cracks=True, knot=False, buttress=False,
                  variants={"Thornlord": _THORN, "Cinderbark": pal(_THORN, bark=(0.30, 0.12, 0.08), barkDark=(0.14, 0.05, 0.04),
                                                                  sprout=(1.0, 0.55, 0.10), eye=(1.0, 0.75, 0.2)),
                            "Nightshade": pal(_THORN, bark=(0.20, 0.14, 0.28), barkDark=(0.10, 0.07, 0.16), sprout=(0.75, 0.35, 1.0),
                                              eye=(0.80, 0.45, 1.0), antlerTip=(0.65, 0.35, 0.95))}),
    # D: hollow oak - a whole tree grows from its back, leafy canopy antlers, glowing hollow in the chest, buttress root feet
    "oak": dict(scene="GwOak", bulk=1.25, spread=1.1, aheight=0.95, ath=1.3, plates=False, mushrooms=True, blossom=False,
                canopy=True, thorns=0, hang=True, cracks=False, knot=True, buttress=True,
                variants={"Oakheart": _OAK, "Autumnoak": pal(_OAK, leaf=(0.88, 0.50, 0.14), antlerTip=(0.95, 0.70, 0.20)),
                          "Silverbirch": pal(_OAK, bark=(0.78, 0.76, 0.70), barkDark=(0.30, 0.28, 0.26), belly=(0.90, 0.88, 0.80),
                                             antler=(0.82, 0.80, 0.74), leaf=(0.66, 0.80, 0.32))}),
}
D = DESIGNS[DESIGN]
SCENE = D["scene"]
SIZE = 2.5
VARIANTS = D["variants"]
SHARED = {"stalk": (0.88, 0.82, 0.68), "root": (0.48, 0.36, 0.22), "hoof": (0.14, 0.11, 0.09), "dark": (0.05, 0.04, 0.04)}
GLOW = {"sprout": 3.0, "eye": 3.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

FR = (0, -1, 0)
def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def interp(vals):
    """profile from per-joint values (linear between them)"""
    def f(s):
        i = max(0, min(int(s), len(vals) - 2))
        t = min(max(s - i, 0.0), 1.0 + 0.5)
        return vals[i] + (vals[i + 1] - vals[i]) * t
    return f


BULK = D["bulk"]


def prof2(ws, ds, k=None):
    k = BULK if k is None else k
    fw, fd = interp(ws), interp(ds)
    return lambda s: (fw(s) * k, fd(s) * k)


def ant(lst):
    """antler joints scaled by the design: spread (x) and height above the skull (z)"""
    return [(x * D["spread"], y, 1.6 + (z - 1.6) * D["aheight"]) for x, y, z in lst]


def clump(dst, c, r, col="leaf"):
    """low-poly leaf clump (faceted blob)"""
    c = V(c)
    rs = [ring_at(c + V(0, 0, -r * 0.55), (0, 0, 1), (0, 1, 0), r * 0.62, r * 0.62, 6, jit=r * 0.12),
          ring_at(c + V(0, 0, 0.05 * r), (0, 0, 1), (0, 1, 0), r, r, 7, jit=r * 0.15),
          ring_at(c + V(0, 0, r * 0.5), (0, 0, 1), (0, 1, 0), r * 0.7, r * 0.7, 7, jit=r * 0.12)]
    add(dst, loft(rs, lambda i, j: col, cap0=(tuple(c + V(0, 0, -r * 0.85)), col), cap1=(tuple(c + V(0, 0, r * 0.85)), col)))


def flower(dst, p, n, r=0.06):
    """5-petal blossom lying on the surface + glowing centre"""
    n = V(n).normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u).normalized()
    for k in range(5):
        a = math.tau * k / 5
        d = u * math.cos(a) + w * math.sin(a)
        add(dst, shard(V(p) + n * 0.01, n, d, r, r * 0.45, "leaf", sink=0.0, crease=0.2))
    add(dst, shard(V(p), n, n, r * 0.55, r * 0.22, "sprout", sink=0.0, crease=0.5))


def bark_cols(i, r, j):
    """belly colour on the underside, dark bark bands, bark elsewhere"""
    ca = math.cos(math.tau * (j + 0.5) / 8)
    if ca < -0.35:
        return "belly"
    return "barkDark" if (i + j) % 3 == 0 else "bark"


def limb_cols(i, r, j):
    return "barkDark" if (i + j) % 4 == 0 else "bark"


def antler_cols(i, r, j):
    return "antlerTip" if r >= 3 and i >= 1 else "antler"


def root_wrap(dst, a, b, rad, turns=1.0, thick=0.014):
    a, b = V(a), V(b)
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
    add(dst, loft(rs, lambda i, j: "root", cap0=tuple(pts[0] - t * 0.01), cap1=tuple(pts[-1] + t * 0.01)))


def mushroom(dst, p, n, r):
    """small faceted mushroom: stalk + domed cap"""
    n = V(n).normalized()
    u = n.orthogonal().normalized()
    st = [ring_at(V(p) - n * 0.01, n, u, r * 0.30, r * 0.30, 6), ring_at(V(p) + n * r * 1.15, n, u, r * 0.22, r * 0.22, 6)]
    add(dst, loft(st, lambda i, j: "stalk", cap0="flat"))
    cp = [ring_at(V(p) + n * r * 1.05, n, u, r * 1.05, r * 1.05, 7), ring_at(V(p) + n * r * 1.30, n, u, r * 0.85, r * 0.85, 7),
          ring_at(V(p) + n * r * 1.52, n, u, r * 0.42, r * 0.42, 7)]
    add(dst, loft(cp, lambda i, j: "cap", cap0="flat", cap1=(tuple(V(p) + n * r * 1.66), "cap")))


def leaf(dst, p, n, d, L, w, col="leaf"):
    add(dst, shard(p, n, d, L, w, col, sink=0.01, crease=0.25))


def bud(dst, tip, direction, L=0.09, r=0.03):
    """glowing sprout on an antler tip"""
    d = V(direction).normalized()
    add(dst, horn(V(tip) - d * 0.02, d, V(0, 0, 1) if abs(d.z) < 0.9 else V(0, -1, 0), L, r, "sprout", "sprout", bend=0.5, segs=2, flat=0.8))


def buttress(dst, foot):
    """flared root toes round the hoof (the stag stands on tree roots)"""
    foot = V(foot)
    for k in range(5):
        a = k * math.tau / 5 + 0.3
        dv = V(math.cos(a), math.sin(a), -0.15)
        add(dst, horn(foot + V(0, 0, 0.09) + dv * 0.03, dv, V(0, 0, -1), 0.17, 0.045, "root", "root", bend=0.5, segs=3, flat=0.6))


# ================================================================== SPINE (3) - hip, barrel, chest. Hip = body (pivot)
SP = [(0, 0.62, 0.80), (0, 0.12, 0.84), (0, -0.30, 0.88), (0, -0.62, 0.92)]
hip, barrel, chest = chain(["Hip", "Barrel", "Chest"], SP, prof2([.28, .33, .36, .32], [.29, .33, .38, .35]), bark_cols, n=8,
                           up=(0, 0, 1), rings_per=2)
# NECK (3)
NJ = [(0, -0.55, 1.02), (0, -0.72, 1.22), (0, -0.88, 1.40), (0, -1.00, 1.54)]
chain(["NeckA", "NeckB", "NeckC"], NJ, prof2([.23, .19, .15, .12], [.22, .18, .15, .13]), limb_cols, n=8, up=(0, 0, 1),
      parent="Chest", rings_per=2)
# SKULL + MUZZLE (2) + JAW
chain(["Skull", "Muzzle"], [(0, -0.98, 1.56), (0, -1.18, 1.50), (0, -1.40, 1.36)], prof2([.15, .13, .08], [.13, .12, .06]),
      lambda i, r, j: "belly" if (i == 1 and math.cos(math.tau * (j + .5) / 8) < -0.2) else limb_cols(i, r, j), n=8, up=(0, 0, 1),
      tip=(0, -1.47, 1.32), parent="NeckC", rings_per=2)
chain(["Jaw"], [(0, -1.10, 1.45), (0, -1.40, 1.31)], lambda s: (0.075 - 0.03 * s, 0.04), lambda i, r, j: "belly", n=6,
      up=(0, 0, 1), tip=(0, -1.45, 1.29), parent="Skull")
# EARS (leaf shaped) - L/R
for sd, side in ((1, "R"), (-1, "L")):
    chain(["Ear" + side], [(sd * .10, -1.03, 1.62), (sd * .28, -1.00, 1.70)], lambda s: (0.014, 0.05 - 0.04 * s), lambda i, r, j: "bark",
          n=6, up=(0, 0, 1), tip=(sd * .33, -0.99, 1.73), parent="Skull")

# ================================================================== ANTLERS: beam 3 + brow 2 + rear 2 + fork 2 each side
ANT = []
ATH = D["ath"]
TH = [.065, .052, .042, .030]
TN = [.038, .030, .018]


def tine_tip(g, P, L=0.09, r=0.028):
    """what grows on a tine tip: glowing bud (default), blossom, or a leaf clump"""
    d = V(P[2]) - V(P[1])
    if D["canopy"]:
        clump(g, V(P[2]) + V(0, 0, 0.03), 0.075, "leaf")
    elif D["blossom"]:
        flower(g, V(P[2]) - d.normalized() * 0.01, d, 0.07)
    else:
        bud(g, P[2], d, L, r)


for sd, side in ((1, "R"), (-1, "L")):
    AJ = ant([(sd * .08, -1.05, 1.66), (sd * .22, -1.01, 1.88), (sd * .40, -0.97, 2.05), (sd * .54, -0.95, 2.22)])

    def beam_extra(i, g, AJ=AJ, sd=sd):
        a, b = V(AJ[i]), V(AJ[i + 1])
        if i == 0:
            root_wrap(g, a.lerp(b, 0.1), a.lerp(b, 0.9), 0.05, 1.3, 0.011)
        if i == 1:
            leaf(g, a.lerp(b, 0.5) + V(sd * 0.03, 0.02, 0), V(sd, 0.4, 0.2), V(sd * 0.5, 0.5, 0.7), 0.12, 0.035)
            leaf(g, a.lerp(b, 0.75) + V(sd * 0.03, 0.02, 0), V(sd, 0.4, 0.2), V(sd * 0.7, 0.6, 0.3), 0.10, 0.03)
        if i in (1, 2):      # prongs growing off the beam
            for u, dirv in ((0.35, V(sd * 0.5, -0.9, 0.5)), (0.7, V(sd * 0.3, 0.9, 0.6))):
                add(g, horn(a.lerp(b, u), dirv, V(0, 0, 1), 0.12, 0.026, "antler", "antlerTip", bend=0.4, segs=3))
        for k in range(D["thorns"] * (2 if i else 1)):      # thornlord: a forest of spikes
            u = 0.15 + 0.7 * ((k + 0.5) / (D["thorns"] * (2 if i else 1)))
            ang = k * 2.4
            dv = V(math.cos(ang) * 0.6 + sd * 0.3, math.sin(ang) * 0.6, 0.7)
            add(g, horn(a.lerp(b, u), dv, V(0, 0, 1), 0.16 + 0.05 * (k % 2), 0.022, "antler", "antlerTip", bend=0.3, segs=3))
        if D["blossom"] and i in (0, 1, 2):
            for u in (0.3, 0.75):
                q = a.lerp(b, u) + V(sd * 0.04, -0.03, 0.03)
                flower(g, q, V(sd, -0.5, 0.6), 0.075)
        if D["canopy"] and i in (1, 2):
            clump(g, a.lerp(b, 0.55) + V(sd * 0.05, 0, 0.05), 0.10 + 0.02 * i, "leaf")
        if i == 2:
            if D["canopy"]:
                clump(g, b + V(0, 0, 0.05), 0.15, "leaf")
            elif D["blossom"]:
                flower(g, b + V(0, 0, 0.01), V(0, 0, 1), 0.10)
            else:
                bud(g, b, (b - a), 0.14, 0.04)

    chain(["AntA" + side, "AntB" + side, "AntC" + side], AJ, prof2(TH, TH, ATH), antler_cols, n=6, up=(0, 0, 1), parent="Skull",
          extra=beam_extra, rings_per=2)
    BJ = ant([(sd * .12, -1.07, 1.76), (sd * .17, -1.21, 1.90), (sd * .18, -1.33, 2.00)])
    chain(["BrowA" + side, "BrowB" + side], BJ, prof2(TN, TN, ATH), antler_cols, n=5, up=(0, 0, 1), parent="AntA" + side, rings_per=2,
          extra=lambda i, g, BJ=BJ: tine_tip(g, BJ) if i == 1 else None)
    RJ = ant([(sd * .28, -1.01, 1.95), (sd * .46, -0.86, 2.04), (sd * .60, -0.78, 2.15)])
    chain(["RearA" + side, "RearB" + side], RJ, prof2(TN, TN, ATH), antler_cols, n=5, up=(0, 0, 1), parent="AntB" + side, rings_per=2,
          extra=lambda i, g, RJ=RJ: tine_tip(g, RJ) if i == 1 else None)
    FJ = ant([(sd * .48, -0.96, 2.12), (sd * .66, -0.93, 2.24), (sd * .78, -0.93, 2.38)])
    chain(["ForkA" + side, "ForkB" + side], FJ, prof2(TN, TN, ATH), antler_cols, n=5, up=(0, 0, 1), parent="AntC" + side, rings_per=2,
          extra=lambda i, g, FJ=FJ: tine_tip(g, FJ, 0.10, 0.03) if i == 1 else None)
    ANT += [f"{n}{side}" for n in ("AntA", "AntB", "AntC", "BrowA", "BrowB", "RearA", "RearB", "ForkA", "ForkB")]

# ================================================================== LEGS: 4 x 4 (upper, fore, cannon, hoof)
LEGS = []
for sd, side in ((1, "R"), (-1, "L")):
    # front
    FJ4 = [(sd * .22, -.50, .84), (sd * .24, -.54, .52), (sd * .23, -.52, .28), (sd * .24, -.55, .07), (sd * .24, -.60, 0.0)]

    def front_extra(i, g, FJ4=FJ4, sd=sd):
        a, b = V(FJ4[i]), V(FJ4[i + 1])
        if i < 2:
            root_wrap(g, a.lerp(b, 0.15), a.lerp(b, 0.92), 0.085 - 0.012 * i, 0.9, 0.012)
        if i == 1:      # moss tuft at the knee
            leaf(g, a + V(0, -0.06, 0), V(0, -1, 0.2), V(0, -0.4, 1), 0.10, 0.04, "moss")

    def front_extra2(i, g, FJ4=FJ4, sd=sd):
        front_extra(i, g)
        if i == 3 and D["buttress"]:
            buttress(g, V(FJ4[4]))

    chain(["FUp" + side, "FFore" + side, "FCan" + side, "FHoof" + side], FJ4,
          prof2([.14, .105, .075, .065, .075], [.15, .105, .075, .065, .085]),
          lambda i, r, j: "hoof" if i == 3 else limb_cols(i, r, j), n=7, up=FR, parent="Chest", extra=front_extra2, rings_per=2)
    # hind
    HJ = [(sd * .22, .62, .80), (sd * .24, .50, .50), (sd * .24, .62, .28), (sd * .24, .60, .07), (sd * .24, .57, 0.0)]

    def hind_extra(i, g, HJ=HJ):
        a, b = V(HJ[i]), V(HJ[i + 1])
        if i < 2:
            root_wrap(g, a.lerp(b, 0.15), a.lerp(b, 0.92), 0.095 - 0.012 * i, 0.9, 0.012)
        if i == 1:      # hock tuft
            leaf(g, a + V(0, 0.07, 0), V(0, 1, 0.2), V(0, 0.4, 1), 0.10, 0.04, "moss")

    def hind_extra2(i, g, HJ=HJ):
        hind_extra(i, g)
        if i == 3 and D["buttress"]:
            buttress(g, V(HJ[4]))

    chain(["HUp" + side, "HShin" + side, "HCan" + side, "HHoof" + side], HJ,
          prof2([.19, .125, .075, .065, .075], [.21, .13, .075, .065, .085]),
          lambda i, r, j: "hoof" if i == 3 else limb_cols(i, r, j), n=7, up=FR, parent="Hip", extra=hind_extra2, rings_per=2)
    LEGS += [f"{n}{side}" for n in ("FUp", "FFore", "FCan", "FHoof", "HUp", "HShin", "HCan", "HHoof")]

# OAK: a whole tree grows out of its back (trunk 3 segments + canopy clumps)
TRUNK = []
if D["canopy"]:
    TJ = [(0, 0.05, 1.10), (0.02, 0.02, 1.42), (-0.02, 0.0, 1.72), (0, -0.02, 1.98)]

    def trunk_extra(i, g):
        a, b = V(TJ[i]), V(TJ[i + 1])
        root_wrap(g, a.lerp(b, 0.1), a.lerp(b, 0.95), 0.10 - 0.02 * i, 1.0, 0.014)
        if i >= 1:
            for k, ang in enumerate((0, 2.1, 4.2)):
                dv = V(math.cos(ang) * 0.5, math.sin(ang) * 0.5, 0.6)
                pt = a.lerp(b, 0.5)
                add(g, horn(pt, dv, V(0, 0, 1), 0.28, 0.035, "antler", "antlerTip", bend=0.3, segs=3))
                clump(g, pt + dv.normalized() * 0.30 + V(0, 0, 0.08), 0.15, "leaf")
        if i == 2:
            clump(g, b + V(0, 0, 0.10), 0.30, "leaf")
            clump(g, b + V(0.2, 0.1, -0.05), 0.20, "leaf")
            clump(g, b + V(-0.2, -0.1, -0.02), 0.22, "leaf")

    chain(["TrunkA", "TrunkB", "TrunkC"], TJ, prof2([.13, .10, .08, .05], [.13, .10, .08, .05], 1.0), limb_cols, n=7, up=(0, 1, 0),
          tip=(0, -0.02, 2.04), parent="Barrel", extra=trunk_extra, rings_per=2)
    TRUNK = ["TrunkA", "TrunkB", "TrunkC"]

# TAIL (3): a leaf tuft
chain(["TailA", "TailB", "TailC"], [(0, 0.70, 0.90), (0, 0.82, 0.92), (0, 0.92, 0.88), (0, 1.00, 0.80)],
      prof2([.07, .06, .05, .04], [.07, .06, .05, .04]), lambda i, r, j: "belly" if i == 2 else "bark", n=6, up=(0, 0, 1),
      tip=(0, 1.06, 0.74), parent="Hip", rings_per=2)

# ================================================================== DETAIL: face, mane, moss, mushrooms, plates, cracks, knot
# --- face (eyes + nostrils) on the skull
SURF_BODY = bpy.data.objects["Skull"]
fc, ey = ([], []), ([], [])
for s_ in (1, -1):
    p, n = surf((s_ * 1.0, -1.08, 1.56), (-s_, 0, 0))
    if p is not None:
        u2, v2 = eye_frame(p, n, -12 * s_)
        eye_gem(ey, p, n, u2, v2, L=0.075, H=0.024)
        add(fc, shard(p + v2 * 0.03 - u2 * 0.03 * s_, n + v2 * 0.6, V(0, -0.4, 0.2), 0.10, 0.03, "barkDark", sink=0.01, crease=0.8))
build("Eyes", ey[0], ey[1], None, tint=0.0)
PARENTS["Eyes"] = "Skull"
SURF_BODY = bpy.data.objects["Muzzle"]
for s_ in (1, -1):
    p, n = surf((s_ * 0.5, -1.40, 1.34), (-s_, 0.1, 0))
    if p is not None:
        add(fc, ([p + n * 0.004 + V(0, 0.015, 0.012), p + n * 0.004 + V(0, -0.015, 0.0), p + n * 0.004 + V(0, 0.015, -0.012)],
                 [((0, 1, 2), "dark")]))
build("Face", fc[0], fc[1], None, tint=0.0)
PARENTS["Face"] = "Skull"
if D["thorns"]:      # thorn crown behind the antlers
    SURF_BODY = bpy.data.objects["Skull"]
    cr = ([], [])
    for k in range(7):
        a_ = math.radians(-70 + k * 23)
        q, nq = surf((math.sin(a_) * 0.6, -1.0 + math.cos(a_) * 0.0, 2.0), (-math.sin(a_) * 0.5, 0, -1))
        if q is not None:
            add(cr, horn(q, V(math.sin(a_) * 0.6, 0.3, 0.8), V(0, 1, 0), 0.20 + 0.04 * (k % 2), 0.034, "antler", "antlerTip", bend=0.6, segs=3))
    build("Crown", cr[0], cr[1], None)
    PARENTS["Crown"] = "Skull"

# --- mane along the neck (leaves; blossoms for the blossom design)
for nm, a_, b_ in (("NeckB", NJ[1], NJ[2]), ("NeckA", NJ[0], NJ[1]), ("NeckC", NJ[2], NJ[3])):
    SURF_BODY = bpy.data.objects[nm]
    dt = ([], [])
    for k in range(6):
        u = (k + 0.5) / 6
        c = V(a_).lerp(V(b_), u)
        for sx in (-0.055, 0.055):
            q, nq = surf((c.x + sx, c.y, 2.4), (0, 0, -1))
            if q is not None:
                if D["blossom"] and k % 2 == 0:
                    flower(dt, q, nq, 0.07)
                else:
                    leaf(dt, q, nq, V(sx * 6, 0.9, 0.45), 0.15 + 0.03 * (k % 2), 0.04, "moss" if D["canopy"] else "leaf")
    if D["plates"] or D["canopy"]:
        q, nq = surf((0, c.y, 2.4), (0, 0, -1))
        if q is not None:
            add(dt, shard(q, nq, V(0, 0.8, 0.8), 0.22, 0.06, "barkDark" if D["plates"] else "antler", sink=0.02, crease=0.8))
    build(nm + "Mane", dt[0], dt[1], None)
    PARENTS[nm + "Mane"] = nm

# --- back: moss / blossoms, mushrooms, armour plates; flank cracks / hollow; hanging roots
for nm, ys in (("Hip", (0.52, 0.32)), ("Barrel", (0.08, -0.10, 0.28)), ("Chest", (-0.38, -0.54))):
    SURF_BODY = bpy.data.objects[nm]
    dt = ([], [])
    for k, y in enumerate(ys):
        for x in (-0.16, 0.0, 0.16):
            q, nq = surf((x, y, 2.4), (0, 0, -1))
            if q is None:
                continue
            if D["blossom"] and (k + int(x * 10)) % 2 == 0:
                flower(dt, q, nq, 0.075)
            else:
                leaf(dt, q, nq, V(x * 4, 0.7, 1), 0.13, 0.055, "moss")
        if D["plates"]:
            for x in (-0.12, 0.12):
                q, nq = surf((x, y - 0.05, 2.4), (0, 0, -1))
                if q is not None:
                    add(dt, shard(q, nq, V(x * 2, 0.9, 1.2), 0.30, 0.075, "barkDark", sink=0.03, crease=0.9))
                    add(dt, shard(q + V(0, 0.07, 0), nq, V(x * 2, 1.0, 0.8), 0.20, 0.055, "antlerTip", sink=0.03, crease=0.9))
        if D["mushrooms"]:
            for sx in (-0.24, 0.24):
                q, nq = surf((sx, y + 0.04, 2.4), (0, 0, -1))
                if q is not None and (k + (sx > 0)) % 2 == 0:
                    mushroom(dt, q, nq + V(sx * 1.5, 0, 0), 0.075 + 0.02 * (k % 2))
            for sx in (1, -1):      # shelf mushrooms on the flank
                q, nq = surf((sx * 1.3, y, 0.80), (-sx, 0, 0))
                if q is not None and k % 2 == 0:
                    mushroom(dt, q, nq, 0.07)
    if D["hang"] and nm in ("Barrel", "Chest"):
        for x in (-0.18, 0.0, 0.18):
            for y in ((0.1, -0.1) if nm == "Barrel" else (-0.40, -0.55)):
                q, nq = surf((x, y, -1.0), (0, 0, 1))
                if q is not None:
                    root_len = 0.30 + 0.12 * ((int(x * 10) + int(y * 10)) % 3)
                    add(dt, horn(q, V(x * 0.4, 0, -1), V(0, 0.4, 0), root_len, 0.035, "root", "root", bend=0.5, segs=3, flat=0.7))
    build(nm + "Detail", dt[0], dt[1], None)
    PARENTS[nm + "Detail"] = nm
glow = ([], [])
SURF_BODY = barrel
for sx in (1, -1):
    if D["cracks"]:      # jagged glowing cracks across both flanks
        pts = [(0.28, 0.98), (0.20, 0.86), (0.10, 0.80), (0.02, 0.70), (-0.08, 0.64), (-0.18, 0.58)]
        prev = None
        for yy, zz in pts:
            q, nq = surf((sx * 1.3, yy, zz), (-sx, 0, 0))
            if q is None:
                prev = None
                continue
            if prev is not None:
                aa, bb = prev[0] + prev[1] * 0.012, q + nq * 0.012
                add(glow, shard(aa, nq, bb - aa, (bb - aa).length * 1.05, 0.016, "sprout", sink=0.0, crease=0.3))
            prev = (q, nq)
    if D["knot"]:        # hollow in the trunk-like flank: dark hole with a glowing amber core
        q, nq = surf((sx * 1.3, 0.10, 0.88), (-sx, 0, 0))
        if q is not None:
            c = q + nq * 0.012
            dk = ([], [])
            rs = [ring_at(c, nq, V(0, 0, 1), 0.07, 0.11, 6), ring_at(c - nq * 0.03, nq, V(0, 0, 1), 0.05, 0.08, 6)]
            add(dk, loft(rs, lambda i, j: "dark", cap0="flat", cap1="flat"))
            rs2 = [ring_at(c + nq * 0.004, nq, V(0, 0, 1), 0.04, 0.07, 6), ring_at(c - nq * 0.015, nq, V(0, 0, 1), 0.03, 0.05, 6)]
            add(glow, loft(rs2, lambda i, j: "sprout", cap0="flat", cap1="flat"))
            build("Hollow" + ("R" if sx > 0 else "L"), dk[0], dk[1], None, tint=0.0)
            PARENTS["Hollow" + ("R" if sx > 0 else "L")] = "Barrel"
    else:                # heartwood scar: root ring + glowing sprout lines
        q, nq = surf((sx * 1.2, 0.10, 0.88), (-sx, 0, 0))
        if q is not None:
            c = q + nq * 0.012
            for a_, b_ in (((0, 0.00, -0.07), (0, 0.00, 0.01)), ((0, 0.00, 0.01), (0, -0.04, 0.07)), ((0, 0.00, 0.01), (0, 0.04, 0.07))):
                aa, bb = c + V(a_), c + V(b_)
                add(glow, shard(aa, nq, bb - aa, (bb - aa).length, 0.011, "sprout", sink=0.0, crease=0.3))
build("Heartwood", glow[0], glow[1], None, tint=0.0)
PARENTS["Heartwood"] = "Barrel"

assemble_j(hip)
preview_light()

# ================================================================== IDLE (frames 1-48)
SPINE = ["Hip", "Barrel", "Chest"]
NECK = ["NeckA", "NeckB", "NeckC"]
TAIL = ["TailA", "TailB", "TailC"]
HEADP = ["Skull", "Muzzle", "Jaw", "EarR", "EarL"]
MOVERS = SPINE + NECK + HEADP + ANT + LEGS + TAIL + TRUNK
anim_setup(MOVERS, alive=(), dead=())


def idle(ph):
    br = math.sin(math.tau * ph)
    sw = math.sin(math.tau * (ph - 0.15))
    parts = merge(
        wave(SPINE[1:], 1.2, ph, lag=0.12, axis=0),
        wave(NECK, 3.5, ph + 0.2, lag=0.12, axis=0),
        wave(NECK, 3.0, ph + 0.5, lag=0.15, axis=2),
        wave(TAIL, 9, ph + 0.1, lag=0.14, axis=2),
        {"Skull": (3 * br, 0, 2 * math.sin(math.tau * (ph + 0.3))), "Jaw": (1.5 + 1.5 * br, 0, 0)},
    )
    if TRUNK:
        parts.update(merge(wave(TRUNK, 2.5, ph + 0.1, lag=0.15, axis=0), wave(TRUNK, 3.0, ph + 0.4, lag=0.18, axis=2)))
    for side, sd in (("R", 1), ("L", -1)):
        for k, nm in enumerate(("AntA", "AntB", "AntC")):
            parts[nm + side] = (2.0 * math.sin(math.tau * (ph - 0.1 * k)), 0, sd * 1.5 * math.sin(math.tau * (ph + 0.2 - 0.12 * k)))
        for nm in ("BrowA", "BrowB", "RearA", "RearB", "ForkA", "ForkB"):
            parts[nm + side] = (1.5 * math.sin(math.tau * (ph - 0.35)), 0, sd * 2.0 * math.sin(math.tau * (ph - 0.25)))
        flick = max(0.0, math.sin(math.tau * (ph * 2 + (0.0 if side == "R" else 0.5)))) ** 8
        parts["Ear" + side] = (-6 * flick, 0, sd * 14 * flick)
        parts["FUp" + side] = (2 * (1 + br) * 0.5, 0, 0)
        parts["FFore" + side] = (-3 * (1 + br) * 0.5, 0, 0)
        parts["HUp" + side] = (-1.5 * (1 + br) * 0.5, 0, 0)
        parts["HShin" + side] = (3 * (1 + br) * 0.5, 0, 0)
    return ((0, 0, -0.012 * (1 + br) * 0.5), (0.8 * math.sin(math.tau * (ph + 0.25)), 0, 0)), parts


idle_loop(idle, keys=12)
markers()
make_variants(5.2)
print('[Grovewarden] design', DESIGN, 'scene', SCENE)
