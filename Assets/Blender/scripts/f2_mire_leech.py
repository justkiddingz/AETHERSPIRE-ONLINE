"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - MIRE LEECH (Reedmire Shallows, Lv 16-19, aggro 30%).
"ปลิงยักษ์ ตัวเงาลื่น" - a giant glossy leech: ringed body made of 9 JOINTED SEGMENTS (body + 5 forward + 3 back,
facet_joints, user 2026-12-04 "more joints"), so it ripples like a real leech; raised front with a round sucker mouth
ringed by teeth, tiny glowing eye spots, side stripes, flat rear sucker disc. IDLE ONLY for now (1-48).
Variants: Bog / Blood / Oil. Units metres, front = -Y, ground Z=0. Own scene "MireLeech".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "MireLeech"
SIZE = 1.0
VARIANTS = {
    "Bog": {"skin": (0.20, 0.24, 0.16), "skinDark": (0.11, 0.13, 0.09), "belly": (0.48, 0.44, 0.30),
            "stripe": (0.78, 0.50, 0.18)},
    "Blood": {"skin": (0.42, 0.12, 0.14), "skinDark": (0.24, 0.06, 0.08), "belly": (0.62, 0.38, 0.32),
              "stripe": (0.95, 0.72, 0.40)},
    "Oil": {"skin": (0.20, 0.16, 0.30), "skinDark": (0.10, 0.08, 0.16), "belly": (0.42, 0.40, 0.52),
            "stripe": (0.40, 0.85, 0.70)},
}
SHARED = {"eye": (1.0, 0.85, 0.35), "mouth": (0.40, 0.10, 0.12), "fang": (0.92, 0.88, 0.76), "dark": (0.05, 0.04, 0.05)}
GLOW = {"eye": 2.0}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

N = 10


def cols(i, r, j):
    if r == 0:
        return "skinDark"          # ring groove at every joint
    if j in (4, 5):
        return "belly"
    if j in (2, 7):
        return "stripe"
    return "skin"


FRONT = ["F1", "F2", "F3", "F4", "F5"]
BACK = ["B1", "B2", "B3"]
body = chain(["Body"], [(0, 0.12, 0.17), (0, -0.12, 0.175)], lambda t: (.23, .155), cols, n=N, flat=0.4)[0]
FJ = [(0, -0.12, 0.175), (0, -0.30, 0.18), (0, -0.47, 0.20), (0, -0.62, 0.245), (0, -0.74, 0.30), (0, -0.83, 0.36)]
FP = [(.22, .15), (.20, .14), (.18, .13), (.155, .115), (.135, .105), (.15, .115)]


def fprof(t):
    i = min(int(t), 4)
    k = t - i
    a, b = FP[i], FP[i + 1]
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def mouth(i, g):
    if i != 4:
        return
    c = Vector(FJ[-1])
    t = (Vector(FJ[-1]) - Vector(FJ[-2])).normalized()
    # dark gullet disc set into the flat front cap + a ring of hooked teeth around it
    ring = ring_at(c + t * 0.004, t, (0, 0, 1), .10, .085, 10)
    add(g, (ring + [c - t * 0.03], [((k, (k + 1) % 10, 10), "mouth") for k in range(10)]))
    for k in range(10):
        a = math.tau * k / 10
        p = c + t * 0.01 + Vector((math.sin(a) * .105, 0, math.cos(a) * .09))
        inward = (c - p).normalized()
        add(g, tooth(p, (inward * 0.6 + t * 0.6), 0.05, 0.014))
    # lip ridge round the sucker
    for k in range(10):
        a = math.tau * (k + 0.5) / 10
        p = c + Vector((math.sin(a) * .135, 0, math.cos(a) * .115))
        add(g, shard(p, Vector((math.sin(a), 0, math.cos(a))), t, 0.05, 0.035, "skinDark", sink=0.02, crease=0.4))


chain(FRONT, FJ, fprof, cols, n=N, flat=0.35, parent="Body", extra=mouth)
BJ = [(0, 0.12, 0.17), (0, 0.33, 0.155), (0, 0.53, 0.135), (0, 0.71, 0.11)]
BP = [(.23, .155), (.21, .14), (.17, .115), (.12, .085)]


def bprof(t):
    i = min(int(t), 2)
    k = t - i
    a, b = BP[i], BP[i + 1]
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def sucker(i, g):
    if i != 2:
        return
    c = Vector((0, 0.80, 0.03))
    disc = [c + Vector((math.cos(a) * .15, math.sin(a) * .13, 0)) for a in (math.tau * k / 9 for k in range(9))]
    top = [p + Vector((0, 0, 0.035)) for p in disc]
    v, f = loft([disc, top], lambda r, j: "skinDark", cap0="flat", cap1=(tuple(c + Vector((0, -0.03, 0.07))), "skinDark"))
    add(g, (v, f))


chain(BACK, BJ, bprof, cols, n=N, flat=0.35, parent="Body", tip=(0, 0.80, 0.08), extra=sucker)

# eye spots: 3 pairs of tiny glowing dots on top of the front segments
SURF_BODY = bpy.data.objects["F5"]
ey = ([], [])
for k, (y, x) in enumerate(((-0.80, 0.05), (-0.77, 0.085), (-0.73, 0.105))):
    for s in (1, -1):
        p, n = surf((s * x, y, 1.0), (0, 0, -1))
        if p is not None:
            u2, v2 = eye_frame(p, n, 0)
            eye_gem(ey, p, n, u2, v2, L=0.024, H=0.014)
build("Eyes", ey[0], ey[1], None, tint=0.0)
PARENTS["Eyes"] = "F5"
SURF_BODY = body

assemble_j(body)
preview_light()

# ================================================================ IDLE: a slow ripple runs head -> tail, the head lifts and
# sweeps side to side "tasting" the air, the rear sucker stays anchored.
anim_setup(["Body"] + FRONT + BACK, alive=(), dead=())


def idle(ph):
    parts = merge(
        wave(FRONT, 4, ph, lag=0.14, axis=0, grow=0.25),       # vertical ripple (nod) forward
        wave(FRONT, 5, ph + 0.25, lag=0.12, axis=2, grow=0.35),  # head sweep (yaw)
        wave(BACK, 3, ph + 0.5, lag=0.16, axis=0),
        wave(BACK, 3, ph + 0.75, lag=0.16, axis=2),
    )
    lift = -5 - 4 * math.sin(math.tau * ph)                      # front raises a bit more on the in-breath
    parts["F4"] = merge({"a": parts["F4"]}, {"a": (lift, 0, 0)})["a"]
    br = math.sin(math.tau * ph)
    return ((0, 0, 0.006 * (br + 1)), (0, 0, 1.5 * math.sin(math.tau * (ph + 0.5)))), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.0)
