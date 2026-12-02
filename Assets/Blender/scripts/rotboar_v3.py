"""
Aetherspire Online - ROTBOAR v3 (Classic + Stylized Fantasy low-poly) - same method as Thornwolf v3 (facet_lib.py):
hand-placed edge-loop meshes, deliberate facets, flat shading, colour blocking.
Design brief: a stocky boar the Sporecap Hollow's rot has taken over.
  * Silhouette = a WEDGE: massive shoulder hump, back sloping down to a small rump, short thick legs, big low head,
    long snout ending in a flat disc. A dark bristle crest runs from the skull over the hump.
  * Identity: curling ivory tusks, sickly glowing spore-green eyes under a heavy brow, faceted mushrooms + moss
    growing out of its back.
ONE basic attack: GORE - scrapes the ground with a front hoof, drops its head, short CHARGE and flicks the tusks up
(hit at frame 118).
Variants: Umber / Ashen / Dusk (same names as the old Rotboar -> Config keeps working).
Units metres, front = -Y, feet at Z=0. Own scene "Rotboar_v3".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/rotboar_v3.py", encoding="utf-8").read())
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCENE = "Rotboar_v3"
SIZE = 0.85   # user 2026-12-02: "ตัวเล็กลงนิดนึง" -> boar scaled down 15% (baked into the meshes)
VARIANTS = {
    "Umber": {"fur": (0.45, 0.32, 0.23), "furDark": (0.30, 0.21, 0.15), "bristle": (0.19, 0.13, 0.10),
              "snout": (0.78, 0.55, 0.50)},
    "Ashen": {"fur": (0.52, 0.51, 0.50), "furDark": (0.36, 0.35, 0.35), "bristle": (0.22, 0.22, 0.24),
              "snout": (0.74, 0.60, 0.60)},
    "Dusk": {"fur": (0.34, 0.26, 0.32), "furDark": (0.22, 0.16, 0.21), "bristle": (0.13, 0.09, 0.13),
             "snout": (0.62, 0.44, 0.52)},
}
SHARED = {"hoof": (0.16, 0.13, 0.12), "tusk": (0.95, 0.90, 0.78), "tuskTip": (0.78, 0.70, 0.56),
          "dark": (0.10, 0.08, 0.08), "eye": (0.80, 1.0, 0.30), "moss": (0.40, 0.56, 0.24),
          "mossDark": (0.27, 0.40, 0.17), "shroom": (0.92, 0.85, 0.70), "shroomTop": (0.80, 0.38, 0.26)}
GLOW = {"eye": 4.0}
VERT_HOOK = None
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "facet_lib.py"), encoding="utf-8").read())

# ================================================================ BODY + HEAD (one continuous edge-loop mesh)
# half-profiles: top-centre, back edge, upper side, mid side, low side (belly edge), bottom
P = lambda y, pts: [(x, y + dy, z) for (x, z, dy) in pts]
BODY = [
    P(0.52, [(0, .58, 0), (.07, .575, 0), (.11, .52, 0), (.10, .44, 0), (.06, .40, 0), (0, .39, 0)]),        # rump
    P(0.40, [(0, .66, 0), (.15, .645, 0), (.23, .55, 0), (.22, .42, 0), (.15, .33, 0), (0, .31, 0)]),        # haunch
    P(0.18, [(0, .70, 0), (.17, .69, 0), (.27, .58, 0), (.27, .43, 0), (.19, .30, 0), (0, .27, 0)]),         # barrel
    P(-0.02, [(0, .80, 0), (.18, .78, 0), (.29, .64, 0), (.29, .45, 0), (.20, .30, 0), (0, .26, 0)]),        # ribs
    P(-0.20, [(0, .92, 0), (.17, .88, 0), (.29, .72, 0), (.29, .50, 0), (.20, .32, 0), (0, .27, 0)]),        # HUMP
    P(-0.36, [(0, .86, 0), (.15, .83, 0), (.25, .68, 0), (.25, .48, -.01), (.17, .33, -.03), (0, .29, -.04)]),  # neck
    P(-0.48, [(0, .76, 0), (.13, .74, 0), (.21, .63, 0), (.21, .47, 0), (.14, .36, 0), (0, .33, 0)]),        # skull
    P(-0.58, [(0, .70, 0), (.11, .705, 0), (.17, .60, 0), (.17, .47, 0), (.11, .38, 0), (0, .35, 0)]),       # cheeks
    P(-0.66, [(0, .645, 0), (.085, .65, 0), (.12, .56, 0), (.125, .46, 0), (.085, .39, 0), (0, .37, 0)]),    # brow
    P(-0.78, [(0, .555, 0), (.065, .555, 0), (.085, .50, 0), (.085, .44, 0), (.06, .40, 0), (0, .385, 0)]),  # snout
    P(-0.88, [(0, .525, 0), (.07, .522, 0), (.092, .48, 0), (.092, .43, 0), (.066, .395, 0), (0, .385, 0)]),  # flare
    P(-0.90, [(0, .505, 0), (.055, .503, 0), (.072, .475, 0), (.072, .435, 0), (.05, .405, 0), (0, .398, 0)]),  # disc rim
]
rings = [mirror_ring(h, jit=0.007) for h in BODY]
NR = len(BODY)


def body_col(i, j):
    if i >= NR - 2 or j < 0 and i == NR - 1:
        return "snout"
    if i >= 9:
        return "snout" if j in (0, 1, 9) or i == 10 else "fur"
    if j in (4, 5) and 1 <= i <= 6:
        return "furDark"                          # darker belly
    if j in (0, 9) and 3 <= i <= 6:
        return "furDark"                          # darker saddle over the hump
    return "fur"


v, f = loft(rings, body_col, cap0=((0, 0.545, 0.48), "fur"), cap1=((0, -0.912, 0.452), "snout"))
body = build("Body", v, f, origin=(0, 0.0, 0.52))
SURF_BODY = body

# ================================================================ EARS (triangular, pointing out and back)
for s, side in ((1, "R"), (-1, "L")):
    b = [Vector((s * .07, -0.50, .765)), Vector((s * .15, -0.505, .725)),
         Vector((s * .14, -0.44, .72)), Vector((s * .08, -0.45, .755))]
    tip = Vector((s * .26, -0.40, .84))
    inner = Vector((s * .14, -0.50, .78))
    vs = b + [tip, inner]
    fs = [((0, 4, 5), "snout"), ((5, 4, 1), "snout"), ((0, 5, 1), "furDark"),
          ((1, 4, 2), "furDark"), ((2, 4, 3), "furDark"), ((3, 4, 0), "furDark"), ((0, 1, 2, 3), "furDark")]
    if s < 0:
        fs = [(tuple(reversed(i)), c) for i, c in fs]
    build("Ear" + side, vs, fs, origin=(s * .11, -0.475, .75))


# ================================================================ LEGS (short, thick, split hooves)
def leg(name, chain, hoof):
    rs = jitter_rings([leg_ring(*c) for c in chain])
    x, y = hoof
    so = 1 if x >= 0 else -1
    top = [Vector((x + so * px, y + py, .075)) for px, py, _ in
           ((0, -.06, 0), (.055, -.03, 0), (.052, .04, 0), (0, .055, 0), (-.05, .04, 0), (-.05, -.03, 0))]
    sole = [Vector((x + so * px, y + py, 0.0)) for px, py, _ in
            ((0, -.085, 0), (.062, -.045, 0), (.058, .045, 0), (0, .06, 0), (-.056, .045, 0), (-.056, -.045, 0))]
    rs += [top, sole]
    n = len(rs)
    v, f = loft(rs, lambda i, j: "hoof" if i >= n - 2 else ("furDark" if i >= n - 4 else "fur"),
                cap0="flat", cap1="flat")
    g = (list(v), list(f))
    # hoof cleft: a dark notch splitting the front of the hoof into two toes
    cf = Vector((x, y - .086, 0.0))
    add(g, ([cf + Vector((0, 0, .001)), cf + Vector((0, .03, .001)), cf + Vector((0, -.004, .05)),
             cf + Vector((-.006, .0, .02)), cf + Vector((.006, .0, .02))],
            [((0, 1, 2), "dark"), ((0, 3, 1), "dark"), ((0, 1, 4), "dark")]))
    if chain[0][0][0] < 0:
        g = (g[0], [(tuple(reversed(ix)), c) for ix, c in g[1]])
    t = chain[0][0]
    return build(name, g[0], g[1], origin=(t[0], t[1], t[2] - 0.05))


for s, side in ((1, "R"), (-1, "L")):
    leg("LegF" + side, [((s * .13, -0.20, .62), .08, .12),
                        ((s * .20, -0.20, .42), .085, .12, 0, .01, .02),      # shoulder muscle
                        ((s * .20, -0.18, .30), .07, .085, .03),              # elbow
                        ((s * .195, -0.21, .18), .06, .06, 0, .008),          # forearm
                        ((s * .19, -0.225, .10), .052, .052)], (s * .19, -0.23))
    leg("LegB" + side, [((s * .12, 0.36, .62), .09, .14),
                        ((s * .19, 0.35, .42), .09, .14, .02, 0, .02),        # ham
                        ((s * .18, 0.42, .25), .06, .07, .035),               # hock (points back)
                        ((s * .175, 0.40, .14), .05, .052),                   # cannon
                        ((s * .17, 0.39, .10), .05, .05)], (s * .17, 0.38))

# ================================================================ TAIL (thin, kinked, bristle tuft)
TAILC = [Vector((0, .53, .52)), Vector((0, .58, .49)), Vector((0, .61, .43)), Vector((0.012, .60, .38))]
trs = []
for k, c in enumerate(TAILC):
    t = (TAILC[min(k + 1, 3)] - TAILC[max(k - 1, 0)]).normalized()
    sd = Vector((1, 0, 0))
    up = t.cross(sd).normalized()
    r = 0.022 * (1 - k * 0.2)
    trs.append([c + (up * math.cos(math.radians(a)) + sd * math.sin(math.radians(a))) * r for a in (0, 72, 144, 216, 288)])
v, f = loft(trs, lambda i, j: "fur", cap0="flat", cap1="flat")
tg = (list(v), list(f))
for a in (0, 120, 240):
    aa = math.radians(a)
    rad = Vector((math.sin(aa), 0.3, math.cos(aa))).normalized()
    add(tg, shard(TAILC[-1], rad, Vector((0, -0.1, -1)) + rad * 0.4, 0.07, 0.014, "bristle", sink=0.005))
build("Tail", tg[0], tg[1], origin=(0, .53, .52))

# ================================================================ FACE: eyes, brows, tusks, nostrils
face, eyes, xeyes = ([], []), ([], []), ([], [])
for s in (1, -1):
    e = (rings[7][2] + rings[8][2]) * 0.5
    p, n = surf(Vector((s * 0.6, e.y - 0.15, e.z + 0.025)), Vector((-s, 0.25, 0)))
    u2, v2 = eye_frame(p, n, 28)
    c = eye_gem(eyes, p, n, u2, v2, L=0.04, H=0.013)
    x_eye(xeyes, c, n, u2, v2, "dark", 0.022)
    # heavy brow plate (scowl) + a bristle tuft above it
    add(face, shard(c - u2 * 0.03 + v2 * 0.016, n + v2 * 0.3, u2 + v2 * 0.1 + n * 0.1, 0.075, 0.022, "bristle",
                    sink=0.006, crease=0.9))
    # tusk: from the lower lip, curling out, up and back
    tb = Vector((s * .075, -0.82, .41))
    add(face, horn(tb, (s * 0.8, -0.35, 0.8), (s * 0.1, 0.4, 0.5), 0.17, 0.03, "tusk", "tuskTip", bend=0.65,
                   segs=4, sink=0.012, flat=0.8))
    add(face, horn(Vector((s * .07, -0.70, .40)), (s * 0.5, -0.2, 1), (s * 0.2, 0.7, 0), 0.06, 0.012, "tusk",
                   "tuskTip", bend=0.4, segs=3, sink=0.008))
    # nostril on the disc
    nc = Vector((s * 0.032, -0.913, 0.452))
    add(face, ([nc + Vector((0, 0, .016)), nc + Vector((s * .012, 0, 0)), nc + Vector((0, 0, -.016)),
                nc + Vector((-s * .010, 0, 0)), nc + Vector((0, .006, 0))],
               [((0, 1, 4), "dark"), ((1, 2, 4), "dark"), ((2, 3, 4), "dark"), ((3, 0, 4), "dark")]))
    # mouth line: a thin dark blade along the lip from the tusk back to the cheek
    q, qn = surf(Vector((s * 0.5, -0.72, 0.415)), Vector((-s, 0, 0)))
    if q is not None:
        add(face, shard(q + Vector((0, -0.06, 0)), qn, Vector((0, 1, 0.12)), 0.14, 0.006, "dark", sink=0.004,
                        crease=0.2))
build("Face", face[0], face[1], tint=0.03)
build("Eyes", eyes[0], eyes[1], tint=0.0)
build("EyesDead", xeyes[0], xeyes[1], tint=0.0)

# ================================================================ BRISTLE CREST (skull -> over the hump)
crest = ([], [])
for k, y in enumerate((-0.52, -0.45, -0.38, -0.31, -0.24, -0.17, -0.10, -0.03, 0.04, 0.11)):
    hump = 1 - min(1, abs(y + 0.22) / 0.4)
    for a in ((-16, 16) if k % 2 else (0,)):
        ar = math.radians(a)
        rad = Vector((math.sin(ar), 0, math.cos(ar)))
        p, n = surf(Vector((0, y, 0.5)) + rad * 0.8, -rad)
        if p is not None:
            L = 0.09 + 0.11 * hump
            add(crest, shard(p, n, Vector((0, 1, 0)) + n * 0.9 + rad * 0.3, L, 0.032, "bristle", crease=0.7))
build("Crest", crest[0], crest[1], tint=0.05)

# ================================================================ ROT: faceted mushrooms + moss on the back


def mushroom(dst, p, n, h, r, lean):
    n = (Vector(n) + Vector(lean)).normalized()
    sd = n.cross(Vector((0, 1, 0)))
    if sd.length < 1e-3:
        sd = Vector((1, 0, 0))
    sd.normalize()
    fw = sd.cross(n).normalized()
    ring = lambda c, rr, k=6, ph=0: [c + (sd * math.cos(math.radians(a + ph)) + fw * math.sin(math.radians(a + ph))) * rr
                                     for a in range(0, 360, 360 // k)]
    stem = [ring(p - n * 0.02, r * 0.32), ring(p + n * h * 0.55, r * 0.26, ph=10), ring(p + n * h, r * 0.3)]
    add(dst, loft(stem, lambda i, j: "shroom", cap0="flat"))
    top = p + n * h
    cap = [ring(top - n * r * 0.15, r * 0.45, ph=30), ring(top - n * r * 0.1, r, ph=30),
           ring(top + n * r * 0.35, r * 0.78)]
    add(dst, loft(cap, lambda i, j: "shroom" if i == 0 else "shroomTop", cap0="flat",
                  cap1=(tuple(top + n * r * 0.62), "shroomTop")))


rot = ([], [])
for (x, y, h, r, lean) in ((0.10, 0.22, 0.13, 0.065, (0.3, 0.2, 0)), (0.16, 0.30, 0.08, 0.045, (0.5, 0, 0)),
                           (-0.12, 0.12, 0.10, 0.055, (-0.3, 0.1, 0)), (-0.05, 0.34, 0.06, 0.035, (-0.2, 0.3, 0))):
    p, n = surf((x, y, 1.5), (0, 0, -1))
    if p is not None:
        mushroom(rot, p, n, h, r, lean)
# moss: flat leaf-blades lying on the back around the mushrooms
for k in range(22):
    x = RNG.uniform(-0.2, 0.2)
    y = RNG.uniform(0.02, 0.42)
    p, n = surf((x, y, 1.5), (0, 0, -1))
    if p is None:
        continue
    d = Vector((RNG.uniform(-1, 1), RNG.uniform(-1, 1), 0))
    d = (d - n * d.dot(n)).normalized() + n * 0.2
    add(rot, shard(p, n, d, RNG.uniform(0.05, 0.09), RNG.uniform(0.02, 0.03), "moss" if k % 3 else "mossDark",
                   sink=0.006, crease=0.35))
build("Rot", rot[0], rot[1], tint=0.05)

root = assemble(body)
preview_light()

# ================================================================ ANIMATION (24 fps)
# Idle 1-48 | Walk 60-84 | Attack 100-136 (GORE contact 118) | Death 150-200
anim_setup(["Body", "EarL", "EarR", "Tail", "LegFL", "LegFR", "LegBL", "LegBR"])

# ---- IDLE 1-48 (loop): heavy breathing, snout sniffs the ground, tail flicks, ear flick
for f, dz, rx, tl, ear in ((1, 0, 0, 0, 0), (10, .008, 3, 25, 0), (16, .004, 5, -10, 0), (24, 0, 2, 20, 0),
                           (30, .006, 4, 0, -20), (33, .008, 4, 10, 0), (40, .004, 1, -15, 0), (48, 0, 0, 0, 0)):
    pose(f, ((0, 0, dz), (rx, 0, 0)), Tail=(0, 0, tl), EarL=(ear, 0, 0), EarR=(0, 0, 0))

# ---- WALK 60-84 (loop): short-legged trot, diagonal pairs, heavy bob + roll, tail swings
for i, f in enumerate((60, 66, 72, 78, 84)):
    sw = (1, 0, -1, 0, 1)[i]
    up = 0.02 if sw == 0 else 0.0
    pose(f, ((0, 0, up), (2 * (1 - abs(sw)), 3 * sw, 0)), Tail=(0, 0, -20 * sw), EarL=(-8, 0, 0), EarR=(-8, 0, 0),
         **legs(-22 * sw, 22 * sw, 22 * sw, -22 * sw))

# ---- ATTACK 100-136, GORE at 118
#   anticipation 100-112: hoof scrapes the ground twice, head drops, ears pin (during the red telegraph)
#   strike 112-118: short charge, then the head FLICKS UP - tusks rip upward at 118
#   follow-through 118-124, recovery 124-136
pose(100)
pose(103, ((0, 0.02, 0), (4, 0, 0)), EarL=(-20, 0, 0), EarR=(-20, 0, 0), **legs(-30, 0, 0, 0))
pose(106, ((0, 0.03, 0), (6, 0, 0)), EarL=(-25, 0, 0), EarR=(-25, 0, 0), **legs(28, 0, 0, 0))
pose(109, ((0, 0.03, 0), (8, 0, 0)), EarL=(-30, 0, 0), EarR=(-30, 0, 0), **legs(-28, 0, 0, 0))
pose(112, ((0, 0.06, -0.03), (15, 0, 0)), EarL=(-40, 0, 0), EarR=(-40, 0, 0), Tail=(20, 0, 0),
     **legs(12, -6, -8, -8))
pose(115, ((0, -0.26, -0.02), (14, 0, 0)), EarL=(-45, 0, 0), EarR=(-45, 0, 0), Tail=(30, 0, 0),
     **legs(-38, -30, 30, 30))
pose(118, ((0, -0.36, 0.0), (-10, 0, 0)), EarL=(-30, 0, 0), EarR=(-30, 0, 0), Tail=(25, 0, 0),
     **legs(-20, -16, 28, 28))
pose(121, ((0, -0.36, 0.0), (-7, 0, 4)), EarL=(-20, 0, 0), EarR=(-20, 0, 0), Tail=(15, 0, 10),
     **legs(-14, -10, 20, 20))
pose(126, ((0, -0.28, 0.0), (0, 0, 0)), EarL=(-8, 0, 0), EarR=(-8, 0, 0), **legs(4, 4, 4, 4))
pose(131, ((0, -0.10, 0.0), (1, 0, 0)), **legs(-6, 2, 2, -4))
pose(136)

# ---- DEATH 150-200: squeal (head up, X eyes), legs buckle, topples onto its side with stiff legs, twitch, still
pose(150)
pose(155, ((0, 0.04, 0.03), (-12, 0, 0)), dead=True, EarL=(25, 0, 0), EarR=(25, 0, 0), Tail=(30, 0, 0),
     **legs(-8, -8, 8, 8))
pose(163, ((0.06, 0.02, -0.12), (6, 35, 0)), dead=True, EarL=(30, 0, 0), EarR=(30, 0, 0), Tail=(0, 0, 15),
     **legs(-15, 10, 20, -5, spread=8))
side = ((0.18, 0.0, -0.6), (0, 86, 0))          # dz is too low on purpose: pose() lifts it onto the ground
stiff = dict(EarL=(35, 0, 0), EarR=(35, 0, 0), Tail=(-10, 0, 25), **legs(-20, -8, 20, 10, spread=4))
pose(170, side, dead=True, **stiff)
pose(174, ((0.18, 0.0, -0.5), (0, 81, 0)), dead=True, **stiff)
pose(178, side, dead=True, **stiff)
pose(184, side, dead=True, **dict(stiff, **legs(-26, -8, 26, 10, spread=4)))   # last leg twitch
pose(200, side, dead=True, **stiff)

# ---- CHARGE 211-250 (2nd attack, user 2026-12-02: a short straight-line rush with a red line telegraph; the game
#      picks gore or charge at random). Keys sit on frames 1 + 3k (export samples every 3 frames).
#   wind-up 211-223 (stretched over the server Windup): head drops, one hoof scrape, coils on the hind legs
#   dash 226-232 (looped by the client while the server slides the boar along the line): gallop, tusks forward
#   recovery 235-250: skids to a stop, tosses the head, settles
pose(211)
pose(214, ((0, 0.04, -0.02), (10, 0, 0)), EarL=(-30, 0, 0), EarR=(-30, 0, 0), **legs(-5, -5, 15, 15))
pose(217, ((0, 0.06, -0.02), (12, 0, 0)), EarL=(-35, 0, 0), EarR=(-35, 0, 0), **legs(-32, -5, 15, 15))
pose(220, ((0, 0.06, -0.02), (12, 0, 0)), EarL=(-35, 0, 0), EarR=(-35, 0, 0), **legs(26, -5, 15, 15))
pose(223, ((0, 0.09, -0.05), (15, 0, 0)), EarL=(-45, 0, 0), EarR=(-45, 0, 0), Tail=(25, 0, 0),
     **legs(-10, -10, 24, 24))
pose(226, ((0, 0, 0.03), (9, 0, 0)), EarL=(-55, 0, 0), EarR=(-55, 0, 0), Tail=(35, 0, 0),
     **legs(-46, -38, 40, 34))                                  # stretched (front reach, hind push)
pose(229, ((0, 0, 0.0), (13, 0, 0)), EarL=(-55, 0, 0), EarR=(-55, 0, 0), Tail=(30, 0, 0),
     **legs(24, 18, -26, -20))                                  # gathered
pose(232, ((0, 0, 0.03), (9, 0, 0)), EarL=(-55, 0, 0), EarR=(-55, 0, 0), Tail=(35, 0, 0),
     **legs(-46, -38, 40, 34))                                  # = 226 (seamless loop)
pose(235, ((0, -0.04, 0.0), (-6, 0, 0)), EarL=(-30, 0, 0), EarR=(-30, 0, 0), Tail=(20, 0, 0),
     **legs(-36, -32, 12, 12))                                  # skid: front legs braced
pose(238, ((0, -0.02, 0.0), (-13, 0, 3)), EarL=(-10, 0, 0), EarR=(-10, 0, 0), Tail=(10, 0, 15),
     **legs(-20, -18, 8, 8))                                    # head toss
pose(244, ((0, 0, 0), (2, 0, 0)), **legs(-4, 2, 2, -3))
pose(250)

markers((("Charge", 211), ("Charge_go", 223), ("Charge_dash", 226), ("Charge_dash_end", 232), ("Charge_end", 250)),
        end=250)
make_variants(0.9)
