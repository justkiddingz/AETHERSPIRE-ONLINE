"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - VOLTGILL EEL (Sunken Shrine, Lv 28-30, Thunder, always aggressive, ranged).
"ปลาไหลไฟฟ้า ครีบเรืองแสง" - an electric eel that rears up out of the shallows like a cobra: tail lying in an S on the
ground, front third raised, flat eel head with a toothy wide mouth, glowing gill slits and a glowing dorsal fin that
runs the whole length (the "charge" reads from far away), pale belly.
JOINT CHAINS (facet_joints, user 2026-12-04): 1 + 4 raised + 5 ground segments + head + jaw = 12 joints -> the most
fluid creature of the floor. IDLE ONLY for now (1-48). Variants: Storm / Abyss / Amber. Own scene "VoltgillEel".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "VoltgillEel"
SIZE = 1.0
VARIANTS = {
    "Storm": {"skin": (0.16, 0.24, 0.38), "skinDark": (0.08, 0.12, 0.22), "belly": (0.70, 0.74, 0.70), "fin": (0.45, 0.90, 1.0)},
    "Abyss": {"skin": (0.14, 0.12, 0.20), "skinDark": (0.06, 0.05, 0.10), "belly": (0.52, 0.48, 0.60), "fin": (0.80, 0.50, 1.0)},
    "Amber": {"skin": (0.30, 0.32, 0.16), "skinDark": (0.16, 0.18, 0.08), "belly": (0.80, 0.74, 0.50), "fin": (1.0, 0.85, 0.30)},
}
SHARED = {"eye": (1.0, 1.0, 0.85), "mouth": (0.40, 0.16, 0.20), "fang": (0.92, 0.90, 0.80), "pupil": (0.04, 0.04, 0.05)}
GLOW = {"fin": 2.5, "eye": 3.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

N = 8


def cols(i, r, j):
    if j in (3, 4, 5):
        return "belly"
    if j in (2, 6):
        return "skinDark"
    return "skin"


def up_of(J):
    """'up' for a chain: away from the ground for ground segments, toward the back (+Y) for raised ones"""
    def f(s):
        return (0, 0.6, 1)
    return f


def fin(J, top_h):
    def ex(i, g):
        a, b = Vector(J[i]), Vector(J[i + 1])
        t = (b - a).normalized()
        upv = Vector((0, 0.6, 1))
        upv = (upv - t * upv.dot(t)).normalized()
        for k in range(3):
            c = a.lerp(b, (k + 0.3) / 3)
            add(g, shard(c + upv * top_h(i) * 0.85, upv, upv * 0.9 - t * 0.5, 0.11, 0.02, "fin", sink=0.02, crease=0.25))
    return ex


body = chain(["Body"], [(0, 0.12, 0.13), (0, -0.14, 0.15)], lambda t: (.15, .13), cols, n=N, up=up_of(None),
             extra=fin([(0, 0.12, 0.13), (0, -0.14, 0.15)], lambda i: .13))[0]
FJ = [(0, -0.14, 0.15), (0, -0.33, 0.30), (0, -0.40, 0.55), (0, -0.36, 0.80), (0, -0.42, 1.00)]
FRONT = ["F1", "F2", "F3", "F4"]
chain(FRONT, FJ, lambda t: (.15 - .01 * t, .13 - .008 * t), cols, n=N, up=up_of(FJ), parent="Body",
      extra=fin(FJ, lambda i: .12 - .01 * i))
BJ = [(0, 0.12, 0.13), (0.20, 0.34, 0.12), (0.30, 0.60, 0.11), (0.18, 0.84, 0.10), (-0.04, 0.96, 0.085), (-0.24, 1.00, 0.07)]
BACK = ["B1", "B2", "B3", "B4", "B5"]
chain(BACK, BJ, lambda t: (max(.035, .145 - .022 * t), max(.035, .125 - .019 * t)), cols, n=N, up=(0, 0, 1), parent="Body",
      tip=(-0.40, 1.0, 0.06), extra=fin(BJ, lambda i: max(.04, .12 - .018 * i)))

# ---- HEAD (flat, wide) + JAW
P = lambda y, pts: [(x, y, z) for (x, z) in pts]
hz = 1.02
HEAD = [
    P(-0.40, [(0, hz + .11), (.10, hz + .10), (.14, hz + .04), (.135, hz - .01), (.09, hz - .03), (0, hz - .035)]),
    P(-0.52, [(0, hz + .11), (.11, hz + .10), (.15, hz + .045), (.145, hz - .01), (.10, hz - .03), (0, hz - .035)]),
    P(-0.66, [(0, hz + .075), (.085, hz + .07), (.115, hz + .03), (.11, hz - .01), (.075, hz - .025), (0, hz - .03)]),
    P(-0.76, [(0, hz + .05), (.055, hz + .045), (.075, hz + .02), (.072, hz - .008), (.05, hz - .02), (0, hz - .025)]),
]
hr = [mirror_ring(h, jit=0.003) for h in HEAD]
v, f = loft(hr, lambda i, j: "mouth" if j in (4, 5, 6) else ("skinDark" if j in (3, 7) else "skin"), cap0="flat",
            cap1=((0, -0.81, hz + 0.01), "skin"))
hg = (list(v), list(f))
for s in (1, -1):
    for y in (-0.48, -0.56, -0.64, -0.72):
        w = 0.135 - 0.09 * min(1, (-0.42 - y) / 0.34)
        add(hg, tooth(Vector((s * w * 0.9, y, hz - 0.028)), (0, 0, -1), 0.035, 0.009))
head = build("Head", hg[0], hg[1], None, origin=(0, -0.42, hz))
jr = [mirror_ring([(0, y, hz - .035), (w, y, hz - .035), (w * .95, y, hz - .07), (w * .55, y, hz - .1), (0, y, hz - .105)], jit=.003)
      for y, w in ((-0.40, .12), (-0.54, .13), (-0.68, .095), (-0.78, .05))]
v, f = loft(jr, lambda i, j: "mouth" if j in (0, 7) else ("belly" if j in (3, 4) else "skin"), cap0="flat",
            cap1=((0, -0.81, hz - 0.05), "skin"))
jg = (list(v), list(f))
for s in (1, -1):
    for y in (-0.52, -0.62, -0.72):
        w = 0.12 - 0.06 * min(1, (-0.45 - y) / 0.3)
        add(jg, tooth(Vector((s * w * 0.88, y, hz - 0.04)), (0, 0, 1), 0.03, 0.008))
build("Jaw", jg[0], jg[1], None, origin=(0, -0.42, hz - 0.035))
# eyes + glowing gill slits + head fin
SURF_BODY = head
ey, gl = ([], []), ([], [])
for s in (1, -1):
    p, n = surf((s * 0.5, -0.60, hz + 0.05), (-s, 0, 0))
    if p is not None:
        u2, v2 = eye_frame(p, n, 15)
        c = eye_gem(ey, p, n, u2, v2, L=0.05, H=0.03)
        add(ey, ([c + n * 0.01 + v2 * 0.025, c + n * 0.013 + u2 * 0.005, c + n * 0.01 - v2 * 0.025, c + n * 0.013 - u2 * 0.005],
                 [((0, 1, 2), "pupil"), ((0, 2, 3), "pupil")]))
    for k in range(3):
        q, nq = surf((s * 0.5, -0.44 + 0.035 * k, hz + 0.02), (-s, 0, 0))
        if q is not None:
            add(gl, shard(q - Vector((0, 0, 0.035)), nq, (0, 0.2, 1), 0.07, 0.008, "fin", sink=0.004, crease=0.3))
add(gl, shard(Vector((0, -0.55, hz + 0.10)), (0, 0, 1), (0, 1, 0.5), 0.16, 0.025, "fin", crease=0.3))
build("Eyes", ey[0], ey[1], None, tint=0.0)
build("Gills", gl[0], gl[1], None, tint=0.0)
for nm in ("Jaw", "Eyes", "Gills"):
    PARENTS[nm] = "Head"
PARENTS["Head"] = "F4"

# side fins (pectoral) behind the head, glowing
pf = ([], [])
for s in (1, -1):
    b = Vector((s * 0.11, -0.40, 0.92))
    add(pf, shard(b, (s, 0.3, 0), Vector((s * 0.8, 0.6, -0.3)), 0.16, 0.05, "fin", crease=0.2))
build("PecFins", pf[0], pf[1], None, tint=0.0, origin=(0, -0.40, 0.92))
PARENTS["PecFins"] = "F4"

assemble_j(body)
preview_light()

# ================================================================ IDLE: cobra sway - the raised body weaves side to side, the head
# stays level and keeps looking forward (counter-turn), the grounded tail ripples, the jaw works open and shut
anim_setup(["Body"] + FRONT + ["Head", "Jaw"] + BACK, alive=(), dead=())


def idle(ph):
    parts = merge(wave(FRONT, 6, ph, lag=0.12, axis=2), wave(FRONT, 2.5, ph + 0.25, lag=0.12, axis=1),
                  wave(BACK, 5, ph + 0.4, lag=0.16, axis=2, grow=0.2))
    weave = sum(6 * math.sin(math.tau * (ph - k * 0.12)) for k in range(4))
    parts["Head"] = (2 * math.sin(math.tau * ph * 2), 0, -weave * 0.85)   # counter-turn: head keeps facing the target
    parts["Jaw"] = (8 + 8 * math.sin(math.tau * ph * 2), 0, 0)
    return ((0, 0, 0), (0, 0, 2 * math.sin(math.tau * (ph + 0.5)))), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.3)
