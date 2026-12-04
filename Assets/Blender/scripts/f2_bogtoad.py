"""
Aetherspire Online - FLOOR 2 (Mistfen Marsh) - BOGTOAD (Reedmire Shallows, Lv 16-19, passive).
"คางคกยักษ์ตัวปุ่ม ลิ้นยาว" - squat giant toad, warty back, bulging glowing eyes with blinking lids, wide jaw,
puffing throat sac, folded frog legs. Faceted kit (facet_lib) + JOINT CHAINS (facet_joints, user 2026-12-04:
more joints -> smoother motion): arms 3 segments (upper / fore / hand), legs 3 (thigh / shin / webbed foot),
head + jaw + throat sac + 2 lids. IDLE ONLY for now (frames 1-48).
Variants: Moss / Peat / Mire. Units metres, front = -Y, feet at Z=0. Own scene "Bogtoad".
"""
import os, math
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
S = os.path.join(REPO, "Assets", "Blender", "scripts")
SCENE = "Bogtoad"
SIZE = 1.0
VARIANTS = {
    "Moss": {"skin": (0.34, 0.45, 0.22), "skinDark": (0.20, 0.28, 0.14), "belly": (0.80, 0.76, 0.52),
             "wart": (0.52, 0.42, 0.22), "wartTip": (0.86, 0.70, 0.30)},
    "Peat": {"skin": (0.45, 0.34, 0.22), "skinDark": (0.27, 0.19, 0.13), "belly": (0.84, 0.72, 0.52),
             "wart": (0.30, 0.36, 0.18), "wartTip": (0.62, 0.74, 0.30)},
    "Mire": {"skin": (0.24, 0.34, 0.36), "skinDark": (0.13, 0.19, 0.22), "belly": (0.70, 0.76, 0.66),
             "wart": (0.42, 0.30, 0.45), "wartTip": (0.80, 0.55, 0.85)},
}
SHARED = {"eye": (1.0, 0.74, 0.18), "pupil": (0.06, 0.05, 0.04), "mouth": (0.55, 0.22, 0.24), "dark": (0.06, 0.05, 0.05)}
GLOW = {"eye": 1.2}

exec(open(os.path.join(S, "facet_lib.py"), encoding="utf-8").read())
exec(open(os.path.join(S, "facet_joints.py"), encoding="utf-8").read())

P = lambda y, pts: [(x, y, z) for (x, z) in pts]
# ================================================================ BODY (rear -> shoulders), sits low, back slopes to the rump
BODY = [
    P(0.50, [(0, .30), (.10, .30), (.16, .24), (.15, .15), (.09, .09), (0, .08)]),
    P(0.40, [(0, .43), (.20, .42), (.31, .33), (.32, .20), (.22, .09), (0, .07)]),
    P(0.22, [(0, .53), (.27, .51), (.41, .41), (.43, .24), (.30, .09), (0, .06)]),
    P(0.02, [(0, .57), (.29, .55), (.43, .45), (.45, .27), (.32, .11), (0, .08)]),
    P(-0.14, [(0, .58), (.26, .57), (.39, .48), (.41, .31), (.29, .17), (0, .14)]),
]
rings = [mirror_ring(h, jit=0.006) for h in BODY]
v, f = loft(rings, lambda i, j: "belly" if j in (3, 4, 5, 6) else ("skinDark" if j in (2, 7) and i >= 1 else "skin"),
            cap0=((0, 0.53, 0.18), "skinDark"), cap1="flat")
body = build("Body", v, f, None, origin=(0, 0.1, 0.32))

# ================================================================ HEAD (wide flat skull, hinged at the neck) + JAW
HEAD = [
    P(-0.10, [(0, .59), (.25, .58), (.37, .50), (.38, .38), (.28, .31), (0, .30)]),
    P(-0.28, [(0, .61), (.27, .61), (.39, .53), (.40, .40), (.31, .32), (0, .31)]),
    P(-0.44, [(0, .58), (.23, .58), (.34, .50), (.34, .39), (.26, .33), (0, .32)]),
    P(-0.56, [(0, .51), (.16, .51), (.24, .45), (.24, .37), (.17, .335), (0, .33)]),
]
hr = [mirror_ring(h, jit=0.005) for h in HEAD]
v, f = loft(hr, lambda i, j: "mouth" if j in (4, 5, 6) else ("skinDark" if j in (3, 7) else "skin"),
            cap0="flat", cap1=((0, -0.62, 0.42), "skin"))
head = build("Head", v, f, None, origin=(0, -0.12, 0.40))


def jaw_ring(y, w, top, bot):
    return mirror_ring([(0, y, top), (w, y, top), (w * 0.97, y, top - (top - bot) * 0.45), (w * 0.62, y, bot + 0.01),
                        (0, y, bot)], jit=0.003)


jr = [jaw_ring(-0.10, .36, .31, .20), jaw_ring(-0.28, .385, .315, .19), jaw_ring(-0.44, .33, .325, .21),
      jaw_ring(-0.56, .23, .33, .25)]
v, f = loft(jr, lambda i, j: "mouth" if j in (0, 7) else ("belly" if j in (3, 4) else "skin"),
            cap0="flat", cap1=((0, -0.61, 0.30), "belly"))
jaw = build("Jaw", v, f, None, origin=(0, -0.10, 0.31))

# throat sac: a soft pouch under the jaw that puffs in and out
sr = [mirror_ring([(0, y, zc + h), (w * .7, y, zc + h * .8), (w, y, zc), (w * .7, y, zc - h * .8), (0, y, zc - h)], jit=.003)
      for y, w, h, zc in ((-0.10, .14, .07, .22), (-0.22, .22, .10, .18), (-0.36, .20, .09, .19), (-0.46, .12, .06, .22))]
v, f = loft(sr, lambda i, j: "belly", cap0="flat", cap1="flat")
sac = build("Sac", v, f, None, origin=(0, -0.12, 0.22))

# ================================================================ EYES: bulging domes, glowing iris + slit pupil, blinking lids
for s, side in ((1, "R"), (-1, "L")):
    c = Vector((s * 0.21, -0.30, 0.60))
    dome = [ring_at(c + Vector((0, 0, z)), (0, 0, 1), (0, -1, 0), r, r, 8) for z, r in ((-.04, .10), (.04, .115), (.10, .095))]
    v, f = loft(dome, lambda i, j: "skinDark" if i == 0 else "skin", cap0="flat", cap1=(tuple(c + Vector((0, 0, .13))), "skin"))
    g = (list(v), list(f))
    build("Dome" + side, g[0], g[1], None, origin=tuple(c))
    # eyeball: glowing faceted gem pushed out of the dome front-side
    e = c + Vector((s * 0.035, -0.07, 0.065))
    nrm = Vector((s * 0.45, -1, 0.25)).normalized()
    ev = ([], [])
    ball = [ring_at(e + nrm * z, nrm, (0, 0, 1), r, r, 8) for z, r in ((-.03, .06), (.02, .07), (.055, .05))]
    v, f = loft(ball, lambda i, j: "eye", cap0="flat", cap1=(tuple(e + nrm * .075), "eye"))
    add(ev, (v, f))
    # vertical slit pupil
    u = Vector((0, 0, 1))
    pv = [e + nrm * .077 + u * .045, e + nrm * .079 + nrm.cross(u) * .012, e + nrm * .077 - u * .045,
          e + nrm * .079 - nrm.cross(u) * .012, e + nrm * .084]
    add(ev, (pv, [((0, 1, 4), "pupil"), ((1, 2, 4), "pupil"), ((2, 3, 4), "pupil"), ((3, 0, 4), "pupil")]))
    build("Eye" + side, ev[0], ev[1], None, tint=0.0, origin=tuple(e))
    # lid: a shell over the top of the eyeball; rotates down over it to blink (hinge at the back of the eye)
    lid = []
    for z, r in ((-0.005, .078), (.03, .074), (.058, .058)):
        rr = ring_at(e + nrm * z, nrm, (0, 0, 1), r, r, 10)
        lid.append([rr[k] for k in (8, 9, 0, 1, 2)])          # upper arc only
    v, f = loft(lid, lambda i, j: "skinDark", closed=False, cap1=(tuple(e + nrm * .078 + Vector((0, 0, .01))), "skinDark"))
    lv = list(v)
    lf = list(f) + [(tuple(reversed(ix)), cc) for ix, cc in f]   # two-sided (thin shell)
    build("Lid" + side, lv, lf, None, origin=tuple(e - nrm * 0.02 + Vector((0, 0, 0.01))))
    lidob = bpy.data.objects["Lid" + side]
    lidob.rotation_euler = (math.radians(-55), 0, 0)              # rest = OPEN (rolled back up over the dome)

# nostrils + mouth corner line
face = ([], [])
for s in (1, -1):
    p = Vector((s * 0.06, -0.58, 0.49))
    add(face, ([p + Vector((0, -.01, .012)), p + Vector((s * .02, -.008, 0)), p + Vector((0, -.012, -.01)), p + Vector((0, -.03, 0))],
               [((0, 1, 3), "dark"), ((1, 2, 3), "dark"), ((2, 0, 3), "dark")]))
build("Nostrils", face[0], face[1], None, tint=0.0)


# ================================================================ LIMBS (joint chains)
def limb_cols(i, r, j):
    return "belly" if j in (3, 4, 5) else "skin"


def fingers(dst, base, fwd, spread, L, w, col="skinDark", n=3):
    for k in range(n):
        a = (k - (n - 1) / 2) * spread
        d = Vector((fwd.x * math.cos(a) - fwd.y * math.sin(a), fwd.x * math.sin(a) + fwd.y * math.cos(a), 0)).normalized()
        p = base + d * 0.01
        add(dst, shard(p, (0, 0, 1), d, L, w, col, sink=0.01, crease=0.5))
        add(dst, horn(p + d * L * 0.9 + Vector((0, 0, 0.005)), (0, 0, 1), d, 0.025, 0.018, col, "wartTip", bend=0.0, segs=2))


for s, side in ((1, "R"), (-1, "L")):
    sh = Vector((s * 0.30, -0.10, 0.30))
    el = Vector((s * 0.43, -0.16, 0.15))
    wr = Vector((s * 0.38, -0.30, 0.045))
    ht = Vector((s * 0.37, -0.40, 0.03))

    def hand_extra(i, g, s=s, wr=wr, ht=ht):
        if i == 2:
            fingers(g, ht - Vector((0, -0.01, 0.0)), (ht - wr).normalized() + Vector((s * 0.2, 0, 0)), 0.5, 0.08, 0.022)

    chain(["ArmU" + side, "ArmF" + side, "Hand" + side], [sh, el, wr, ht],
          lambda t: (.085, .075) if t < 1 else ((.06, .055) if t < 2 else (.07, .025)),
          limb_cols, up=(0, 0, 1), n=8, parent="Body", extra=hand_extra)
    hp = Vector((s * 0.27, 0.30, 0.26))
    kn = Vector((s * 0.47, 0.06, 0.22))
    an = Vector((s * 0.42, 0.40, 0.08))
    tt = Vector((s * 0.44, 0.00, 0.025))

    def foot_extra(i, g, s=s, an=an, tt=tt):
        if i == 2:
            fingers(g, tt, (tt - an).normalized(), 0.42, 0.13, 0.035, n=4)

    chain(["Thigh" + side, "Shin" + side, "Foot" + side], [hp, kn, an, tt],
          lambda t: (.13, .12) if t < 1 else ((.075, .07) if t < 2 else (.085, .028)),
          limb_cols, up=(0, 0, 1), n=8, parent="Body", extra=foot_extra)

# ================================================================ WARTS on the back + head (identity)
SURF_BODY = body
wa = ([], [])
for x, y, L, r in ((0.0, 0.05, .06, .05), (0.17, 0.12, .05, .045), (-0.17, 0.12, .05, .045), (0.26, -0.02, .045, .04),
                   (-0.26, -0.02, .045, .04), (0.09, 0.26, .05, .04), (-0.09, 0.26, .05, .04), (0.22, 0.32, .04, .035),
                   (-0.22, 0.32, .04, .035), (0.0, 0.38, .04, .035), (0.33, 0.2, .04, .035), (-0.33, 0.2, .04, .035)):
    p, n = surf((x * 0.8, y, 1.2), (x * 0.4, 0, -1))
    if p is not None:
        add(wa, horn(p, n, (0, 1, 0), L * 0.6, r * 1.25, "wart", "wartTip", bend=0.05, segs=3, flat=0.95))
build("Warts", wa[0], wa[1], None, tint=0.05)
SURF_BODY = head
hw = ([], [])
for x, y in ((0.12, -0.16), (-0.12, -0.16), (0.30, -0.22), (-0.30, -0.22), (0.0, -0.20)):
    p, n = surf((x, y, 1.2), (0, 0, -1))
    if p is not None:
        add(hw, horn(p, n, (0, 1, 0), .035, .03, "wart", "wartTip", bend=0.05, segs=2, flat=0.9))
build("HeadWarts", hw[0], hw[1], None, tint=0.05)
SURF_BODY = body

for nm in ("Jaw", "DomeR", "DomeL", "EyeR", "EyeL", "LidR", "LidL", "Nostrils", "HeadWarts"):
    PARENTS[nm] = "Head"
PARENTS["Head"] = "Body"
PARENTS["Sac"] = "Body"

root = assemble_j(body)
preview_light()

# ================================================================ IDLE (1-48 loop)
LIMBS = [n + s for s in ("R", "L") for n in ("ArmU", "ArmF", "Hand", "Thigh", "Shin", "Foot")]
anim_setup(["Body", "Head", "Jaw", "Sac", "LidR", "LidL"] + LIMBS, alive=(), dead=())


def idle(ph):
    br = math.sin(math.tau * ph)                 # slow breath
    puff = max(0.0, math.sin(math.tau * ph * 2))  # throat sac puffs twice per loop
    blink = 1.0 if 0.62 < ph < 0.72 else 0.0     # one blink
    parts = {
        "Head": (-2 * br, 0, 1.5 * math.sin(math.tau * (ph - 0.1))),
        "Jaw": (-1.5 * puff, 0, 0),
        "Sac": ((0, -0.015 * puff, -0.035 * puff), (-6 * puff, 0, 0)),
        "LidR": (55 * blink, 0, 0), "LidL": (55 * blink, 0, 0),
    }
    # front arms brace as the chest rises (upper + fore counter-rotate = the wrist stays planted)
    for s in ("R", "L"):
        parts["ArmU" + s] = (3 * br, 0, 0)
        parts["ArmF" + s] = (-4 * br, 0, 0)
        parts["Hand" + s] = (1 * br, 0, 0)
        parts["Thigh" + s] = (-1.5 * br, 0, 0)
        parts["Shin" + s] = (2 * br, 0, 0)
        parts["Foot" + s] = (-0.5 * br, 0, 0)
    return ((0, 0, 0.012 * (br + 1) * 0.5), (-1.5 * br, 0, 0)), parts


idle_loop(idle, keys=12)
markers()
make_variants(1.2)
