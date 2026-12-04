"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - SWAMP LURKER (Drowned Grove, Lv 20-23, always aggressive).
"จระเข้หนองน้ำ หลังมีตะไคร่" - a low, heavy swamp crocodile: armoured scute ridges, moss clumps growing on the back,
long toothy snout, glowing slit eyes on top of the head, sprawled clawed legs, thick tail.
JOINT CHAINS (facet_joints, user 2026-12-04): chest + pelvis spine, head + jaw, tail 5 segments, legs 3 each.
IDLE ONLY for now (1-48): basking gape, slow tail S-sway, breathing. Variants: Fen / Mud / Gloom. Own scene "SwampLurker".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "SwampLurker"
SIZE = 1.0
VARIANTS = {
    "Fen": {"hide": (0.27, 0.33, 0.20), "hideDark": (0.16, 0.20, 0.12), "belly": (0.70, 0.66, 0.46),
             "scute": (0.20, 0.24, 0.15), "moss": (0.36, 0.55, 0.20), "mossDark": (0.22, 0.38, 0.14)},
    "Mud": {"hide": (0.40, 0.31, 0.21), "hideDark": (0.25, 0.18, 0.12), "belly": (0.76, 0.66, 0.48),
            "scute": (0.28, 0.21, 0.14), "moss": (0.45, 0.52, 0.22), "mossDark": (0.30, 0.36, 0.15)},
    "Gloom": {"hide": (0.20, 0.24, 0.27), "hideDark": (0.11, 0.13, 0.16), "belly": (0.56, 0.58, 0.55),
              "scute": (0.14, 0.16, 0.19), "moss": (0.30, 0.50, 0.42), "mossDark": (0.18, 0.32, 0.28)},
}
SHARED = {"eye": (1.0, 0.80, 0.20), "pupil": (0.05, 0.04, 0.03), "fang": (0.93, 0.89, 0.74), "mouth": (0.55, 0.25, 0.25),
          "claw": (0.12, 0.11, 0.10)}
GLOW = {"eye": 1.5}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

N = 10


def cols(i, r, j):
    if j in (4, 5, 6):
        return "belly"
    if j in (3, 7):
        return "hideDark"
    return "hide"


def scutes(dst, a, b, h, w, k=3, col="scute"):
    """paired + centre armour ridges along the top from a to b (h = top height above the centre line)"""
    a, b = Vector(a), Vector(b)
    for i in range(k):
        t = (i + 0.5) / k
        c = a.lerp(b, t)
        d = (b - a).normalized()
        add(dst, horn(c + Vector((0, 0, h)), (0, 0, 1), d * -1 if d.y < 0 else d, 0.06, 0.045, col, col, bend=0.3, segs=2, flat=0.6))
        for s in (1, -1):
            add(dst, horn(c + Vector((s * w, 0, h * 0.85)), Vector((s * 0.35, 0, 1)), (0, 1, 0), 0.04, 0.035, col, col,
                          bend=0.2, segs=2, flat=0.7))


# ---- spine: chest (Body) + pelvis
body = chain(["Body"], [(0, 0.05, 0.27), (0, -0.40, 0.28)], lambda t: (.31 - .03 * t, .17), cols, n=N, flat=0.45,
             extra=lambda i, g: scutes(g, (0, 0.05, 0.27), (0, -0.40, 0.28), 0.16, 0.14))[0]
chain(["Pelvis"], [(0, 0.05, 0.27), (0, 0.46, 0.25)], lambda t: (.31 - .07 * t, .17 - .02 * t), cols, n=N, flat=0.45,
      parent="Body", extra=lambda i, g: scutes(g, (0, 0.05, 0.27), (0, 0.46, 0.25), 0.155, 0.12))
TJ = [(0, 0.46, 0.25), (0, 0.74, 0.22), (0, 1.00, 0.19), (0, 1.24, 0.16), (0, 1.44, 0.13), (0, 1.60, 0.11)]
TAIL = ["T1", "T2", "T3", "T4", "T5"]


def tail_extra(i, g):
    a, b = Vector(TJ[i]), Vector(TJ[i + 1])
    hh = 0.14 - 0.022 * i
    for k in range(2):
        c = a.lerp(b, (k + 0.5) / 2)
        add(g, horn(c + Vector((0, 0, hh)), (0, 0.2, 1), (0, 1, 0), 0.07 - 0.008 * i, 0.04 - 0.005 * i, "scute", "scute",
                    bend=0.35, segs=2, flat=0.5))


chain(TAIL, TJ, lambda t: (max(.035, .23 - .04 * t), max(.04, .15 - .022 * t)), cols, n=N, flat=0.3, parent="Pelvis",
      tip=(0, 1.74, 0.10), extra=tail_extra)

# ---- HEAD (skull + upper snout) hinged at the neck, and the JAW
P = lambda y, pts: [(x, y, z) for (x, z) in pts]
HEAD = [
    P(-0.38, [(0, .44), (.15, .43), (.25, .36), (.26, .27), (.18, .23), (0, .22)]),
    P(-0.55, [(0, .43), (.14, .42), (.22, .35), (.22, .265), (.15, .235), (0, .23)]),
    P(-0.72, [(0, .37), (.10, .365), (.165, .31), (.165, .255), (.12, .235), (0, .23)]),
    P(-0.90, [(0, .325), (.085, .32), (.13, .285), (.13, .25), (.09, .235), (0, .232)]),
    P(-1.04, [(0, .315), (.095, .31), (.135, .28), (.135, .25), (.095, .238), (0, .235)]),   # bulb at the snout tip
]
hr = [mirror_ring(h, jit=0.004) for h in HEAD]
v, f = loft(hr, lambda i, j: "mouth" if j in (4, 5, 6) else ("hideDark" if j in (3, 7) else "hide"),
            cap0="flat", cap1=((0, -1.10, 0.27), "hide"))
hg = (list(v), list(f))
for s in (1, -1):   # upper teeth sticking down outside the lip
    for k, y in enumerate((-0.48, -0.58, -0.68, -0.78, -0.88, -0.97, -1.03)):
        w = 0.23 - 0.1 * min(1, (-0.38 - y) / 0.4) + (0.012 if y < -0.95 else 0)
        add(hg, tooth(Vector((s * w * 0.95, y, 0.245)), (s * 0.15, 0, -1), 0.045 if k in (1, 6) else 0.03, 0.011))
    add(hg, shard(Vector((s * 0.03, -1.07, 0.31)), (s * 0.4, -0.5, 1), (0, -1, 0), 0.03, 0.02, "hideDark", crease=0.4))
head = build("Head", hg[0], hg[1], None, origin=(0, -0.40, 0.30))


def jaw_ring(y, w, top, bot):
    return mirror_ring([(0, y, top), (w, y, top), (w * 0.97, y, top - (top - bot) * 0.5), (w * 0.6, y, bot), (0, y, bot - 0.005)],
                       jit=0.003)


jr = [jaw_ring(-0.40, .25, .225, .13), jaw_ring(-0.56, .215, .23, .155), jaw_ring(-0.74, .16, .232, .18),
      jaw_ring(-0.92, .125, .233, .195), jaw_ring(-1.04, .13, .235, .2)]
v, f = loft(jr, lambda i, j: "mouth" if j in (0, 7) else ("belly" if j in (3, 4) else "hide"), cap0="flat",
            cap1=((0, -1.09, 0.22), "hide"))
jg = (list(v), list(f))
for s in (1, -1):
    for y in (-0.53, -0.66, -0.79, -0.92, -1.01):
        w = 0.2 - 0.07 * min(1, (-0.45 - y) / 0.4)
        add(jg, tooth(Vector((s * w * 0.9, y, 0.228)), (0, 0, 1), 0.03, 0.01))
jaw = build("Jaw", jg[0], jg[1], None, origin=(0, -0.40, 0.235))

# eyes on raised bumps on top of the head + brow scute
ey = ([], [])
bumps = ([], [])
for s in (1, -1):
    c = Vector((s * 0.12, -0.60, 0.43))
    rs = [ring_at(c + Vector((0, 0, z)), (0, 0, 1), (0, -1, 0), r, r * 1.2, 7) for z, r in ((-0.05, .07), (0.0, .065))]
    add(bumps, loft(rs, lambda i, j: "hide", cap0="flat", cap1=(tuple(c + Vector((0, 0.01, 0.045))), "hideDark")))
    e = c + Vector((s * 0.03, -0.045, 0.01))
    nrm = Vector((s * 0.6, -1, 0.35)).normalized()
    u2, v2 = eye_frame(e, nrm, 0)
    eye_gem(ey, e, nrm, u2, v2, L=0.06, H=0.03)
    add(ey, ([e + nrm * 0.012 + v2 * 0.026, e + nrm * 0.016 + u2 * 0.006, e + nrm * 0.012 - v2 * 0.026, e + nrm * 0.016 - u2 * 0.006],
             [((0, 1, 2), "pupil"), ((0, 2, 3), "pupil")]))
    add(bumps, horn(c + Vector((0, 0.03, 0.04)), (s * 0.3, 0.3, 1), (0, 1, 0), 0.05, 0.03, "scute", "scute", bend=0.4, segs=2))
build("EyeBumps", bumps[0], bumps[1], None)
build("Eyes", ey[0], ey[1], None, tint=0.0)
for nm in ("Jaw", "EyeBumps", "Eyes"):
    PARENTS[nm] = "Head"
PARENTS["Head"] = "Body"


# ---- LEGS: sprawled, 3 segments each, clawed toes
def toes(dst, base, fwd, n=4, L=0.09):
    for k in range(n):
        a = (k - (n - 1) / 2) * 0.38
        d = Vector((fwd.x * math.cos(a) - fwd.y * math.sin(a), fwd.x * math.sin(a) + fwd.y * math.cos(a), 0)).normalized()
        add(dst, shard(base + d * 0.01, (0, 0, 1), d, L, 0.025, "hideDark", sink=0.01, crease=0.4))
        add(dst, horn(base + d * L * 0.95 + Vector((0, 0, 0.008)), d, (0, 0, -1), 0.04, 0.012, "claw", "claw", bend=0.5, segs=2))


LIMBS = []
for s, side in ((1, "R"), (-1, "L")):
    for nm, J, fwd in (("F", [(s * .25, -0.27, .22), (s * .44, -0.30, .20), (s * .47, -0.40, .045), (s * .49, -0.50, .025)],
                        (s * 0.3, -1, 0)),
                       ("B", [(s * .23, 0.38, .21), (s * .46, 0.32, .22), (s * .49, 0.45, .045), (s * .53, 0.33, .025)],
                        (s * 0.5, -1, 0))):
        names = [f"Leg{nm}U{side}", f"Leg{nm}L{side}", f"Foot{nm}{side}"]
        LIMBS += names

        def ex(i, g, J=J, fwd=fwd):
            if i == 2:
                toes(g, Vector(J[3]), Vector(fwd).normalized())

        chain(names, J, lambda t, nm=nm: (.10, .09) if t < 1 else ((.07, .065) if t < 2 else (.08, .025)), cols, n=8,
              parent="Body" if nm == "F" else "Pelvis", extra=ex)

# ---- MOSS growing on the back: clumps of soft blades + a few hanging strands
SURF_BODY = body
ms = ([], [])
for (x, y) in ((0.12, -0.25), (-0.15, -0.12), (0.05, -0.02), (-0.08, -0.32), (0.18, -0.05)):
    p, n = surf((x, y, 1.2), (0, 0, -1))
    if p is None:
        continue
    for k in range(6):
        a = math.tau * k / 6 + RNG.uniform(0, 0.5)
        d = Vector((math.cos(a), math.sin(a), 0.9))
        add(ms, shard(p + Vector((math.cos(a), math.sin(a), 0)) * 0.03, n, d, 0.09 * RNG.uniform(0.7, 1.2), 0.04,
                      "moss" if k % 2 else "mossDark", crease=0.5))
for s in (1, -1):   # strands hanging off the flanks
    for y in (-0.3, -0.05):
        p, n = surf((s * 1.0, y, 0.3), (-s, 0, 0))
        if p is not None:
            add(ms, shard(p, n, Vector((s * 0.2, 0, -1)), 0.1, 0.03, "mossDark", crease=0.4))
build("Moss", ms[0], ms[1], None, tint=0.05)

assemble_j(body)
preview_light()

# ================================================================ IDLE: basking - slow jaw gape, tail S-sway, breathing
anim_setup(["Body", "Pelvis", "Head", "Jaw"] + TAIL + LIMBS, alive=(), dead=())


def idle(ph):
    br = math.sin(math.tau * ph)
    gape = 0.5 - 0.5 * math.cos(math.tau * ph)
    parts = merge(wave(TAIL, 5, ph, lag=0.13, axis=2, grow=0.25), wave(TAIL, 1.5, ph + 0.3, lag=0.13, axis=0))
    parts["Pelvis"] = (0, 0, -2 * math.sin(math.tau * (ph + 0.1)))
    parts["Head"] = (-4 * gape, 0, 2 * math.sin(math.tau * (ph - 0.2)))
    parts["Jaw"] = (16 * gape, 0, 0)
    return ((0, 0, 0.008 * (br + 1)), (-0.8 * br, 0, 1.5 * math.sin(math.tau * ph))), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.7)
