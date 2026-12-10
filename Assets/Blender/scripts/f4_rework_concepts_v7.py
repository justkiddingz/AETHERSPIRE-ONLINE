"""
Aetherspire Online - FLOOR 4 concept v7 (user 2026-12-09: same 3 designs, revised notes). Built NEXT TO v6 for comparison.
A Hoarstalker: predator body (near-horizontal spine, withers hump, clear digitigrade hind legs, deer-wolf skull, antlers grow from skull pedicles)
B Rimeback: carapace from overlapping scutes + keel (not crystals on top), jointed arthropod legs, DIFFERENT claws (crusher vs cutter), monstrous mouth
C Tuskmaw: walrus / big-mammal anatomy (sloped spine, hump, blubber folds, whisker pad, clawed hands), dorsal plates grown from a spinal ridge
Output -> Assets/Blender/Floor4Rework/v7.
"""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_v6 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v6.py"), encoding="utf-8").read()
exec(_v6[:_v6.index("LINE6 = [")].replace('SCENE = "F4Rework6"', 'SCENE = "F4Rework7"').replace('"v6")', '"v7")'))
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v7")
os.makedirs(OUT, exist_ok=True)
SKINW = M("wSkin", (0.46, 0.50, 0.62), 0.85)
SKIND = M("wSkinDark", (0.28, 0.32, 0.44), 0.9)
INKM = INK


def ring_on(p, d, rad, rmin, mat, arc=1.0, down=False):
    d = Vector(d).normalized()
    ref = V(0, 0, 1) if abs(d.z) < 0.9 else V(0, 1, 0)
    start = (1.5 * math.pi - math.pi * arc) if down else 0.0
    return torus(p, rad, rmin, mat, normal=d, n=18, m=5, arc=arc, start=start, name="rib")


# ================================================================ A  HOARSTALKER 7
def hoarstalker7():
    sp = [(0, 0.95, 1.45), (0, 0.55, 1.62), (0, 0.0, 1.88), (0, -0.38, 2.08)]
    tube(sp, [(0.30, 0.30), (0.36, 0.34), (0.46, 0.42), (0.42, 0.40)], FUR_D, n=11, jit=0.02, name="torso")
    sd = (0, -0.88, 0.47)
    for i, (y, z, r) in enumerate(((0.38, 1.70, 0.44), (0.18, 1.80, 0.48), (-0.02, 1.90, 0.50), (-0.22, 1.99, 0.48))):
        ring_on((0, y, z - 0.02), sd, r, 0.035, BONEI, arc=0.8, down=True)
    for i, (y, z) in enumerate(((0.92, 1.80), (0.65, 1.92), (0.35, 2.05), (0.05, 2.22), (-0.22, 2.38))):      # vertebral spikes along the hunched back
        horn((0, y, z), (0, 0.45, 1), 0.38 - i * 0.02, 0.06, BONEI, segs=3, n=5)
    for s in (-1, 1):                                                       # withers mantle: fur grown as a hump
        for k, (x, y, z, ln) in enumerate(((0.3, -0.05, 2.25, 0.9), (0.52, 0.0, 2.1, 0.85), (0.62, 0.1, 1.9, 0.7), (0.25, 0.35, 2.0, 0.8))):
            tuft((s * x, y, z), (s * 0.35, 0.8, -0.35), ln, 0.19, FUR_L if k % 2 else FUR)
        for k in range(4):
            tuft((s * 0.4, 0.5 + k * 0.28, 1.72 - k * 0.04), (s * 0.5, 0.2, -0.9), 0.5, 0.13, FUR)
    # hind legs: clear digitigrade Z (knee forward, hock back)
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.32, 0.90, 1.55), (s * 0.42, 0.45, 1.00), (s * 0.40, 1.05, 0.62), (s * 0.36, 0.88, 0.12)],
             [(0.26, 0.24), (0.17, 0.16), (0.11, 0.10), (0.07, 0.07)], FUR_D, n=9, jit=0.012, name="hindleg")
        ball((s * 0.42, 0.42, 1.0), (0.14, 0.14, 0.15), SLATE, 1)                    # knee cap
        horn((s * 0.42, 1.10, 0.66), (s * 0.15, 1, 0.35), 0.34, 0.055, ICE)         # hock spur
        tube([(s * 0.36, 0.88, 0.10), (s * 0.34, 0.50, 0.05)], [(0.09, 0.05), (0.08, 0.04)], SKIN, n=7, name="toe")
        for k in (-1, 0, 1):
            horn((s * 0.34 + k * 0.06, 0.35, 0.05), (k * 0.1, -1, -0.1), 0.26, 0.03, ICE)
        for z in (1.35, 1.1, 0.85):
            tuft((s * 0.5, 0.65, z), (s * 0.4, 0.5, -1), 0.3, 0.1, FUR)
    # forelegs: long, elbow back, knuckle claws
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.46, -0.12, 1.98), (s * 0.55, 0.28, 1.25), (s * 0.52, -0.38, 0.70), (s * 0.50, -0.78, 0.14)],
             [(0.19, 0.17), (0.13, 0.12), (0.095, 0.09), (0.085, 0.08)], FUR_D, n=9, jit=0.012, name="foreleg")
        ball((s * 0.55, 0.30, 1.25), (0.11, 0.12, 0.12), SLATE, 1)
        for z in (1.5, 1.0):
            tuft((s * 0.58, 0.1, z), (s * 0.3, 0.6, -1), 0.4, 0.1, FUR)
        tube([(s * 0.50, -0.78, 0.12), (s * 0.48, -1.00, 0.06)], [(0.10, 0.06), (0.09, 0.05)], SKIN, n=7, name="paw")
        for k in (-1.5, -0.5, 0.5, 1.5):
            horn((s * 0.50 + k * 0.05, -1.0, 0.07), (k * 0.08, -1, -0.15), 0.42, 0.03, ICE, bend=(0, -0.05, -0.08))
    # neck + deer-wolf skull
    P("Head")
    tube([(0, -0.30, 2.05), (0, -0.62, 2.35), (0, -0.95, 2.52)], [(0.34, 0.30), (0.26, 0.24), (0.22, 0.22)], FUR_D, n=9, name="neck")
    ball((0, -1.0, 2.55), (0.27, 0.32, 0.27), FUR_D, 2, jit=0.015, name="cheek")
    tube([(0, -1.0, 2.64), (0, -1.38, 2.52), (0, -1.86, 2.30)], [(0.20, 0.22), (0.15, 0.16), (0.085, 0.09)], BONEI, n=8, name="skull_muzzle")
    ball((0, -1.88, 2.31), (0.095, 0.07, 0.07), SLATE, 2)
    P("Jaw")
    tube([(0, -1.05, 2.40), (0, -1.45, 2.22), (0, -1.78, 2.12)], [(0.14, 0.06), (0.10, 0.05), (0.06, 0.035)], BONEI, n=7, name="jaw")
    for k in (-2, -1, 0, 1, 2):
        horn((k * 0.04, -1.52 - abs(k) * 0.05, 2.27), (0, -0.1, 1), 0.10, 0.017, BONEI)
    P("Head")
    for s in (-1, 1):
        horn((s * 0.075, -1.70, 2.34), (s * 0.05, -0.15, -1), 0.4, 0.034, BONEI, bend=(0, -0.06, 0))        # saber fangs
        ball((s * 0.15, -1.18, 2.66), (0.075, 0.09, 0.075), INK, 1)                                           # eye socket
        eye((s * 0.15, -1.255, 2.675), 0.075, GLOWC, (s * 0.4, -1, 0), glow=True, slant=0.5)
        blade((s * 0.09, -1.15, 2.78), (s * 0.7, -0.4, 0.3), (0, 0, 1), 0.38, 0.09, SLATE, th=0.06)         # brow ridge
        blade((s * 0.22, -0.88, 2.70), (s * 1, 0.55, 0.05), (0, 0, 1), 0.5, 0.12, FUR, th=0.04)              # ear
        # antler: bone pedicle grown from the skull roof, thick beam, bone at root, ice at the tines
        tube([(s * 0.12, -1.0, 2.70), (s * 0.18, -0.98, 2.90)], [(0.13, 0.13), (0.11, 0.11)], BONEI, n=8, name="pedicle")
        ball((s * 0.18, -0.98, 2.92), (0.15, 0.15, 0.08), BONEI, 1, name="burr")
        L = 1.35 if s > 0 else 0.95
        d0 = Vector((s * 0.35, 0.3, 1)).normalized()
        base = Vector((s * 0.18, -0.98, 2.94))
        bend = V(s * 0.3, 0.45, 0.1) * L
        horn(base, d0, L, 0.10, BONEI, bend=bend, segs=6, n=7, name="beam")
        for t, k in ((0.30, 1.0), (0.50, 0.9), (0.72, 0.65), (0.92, 0.4)):
            p = base + d0 * L * t + bend * t * t
            sd_ = V(s * 0.9, -0.55 + t * 0.9, 0.55)
            horn(p, sd_, L * 0.45 * k, 0.065 * (1.1 - t * 0.5), ICE, bend=(0, 0.12, 0.14), segs=4, n=5, name="tine")
        horn(base + d0 * L * 0.9 + bend * 0.8, V(s * 0.2, 0.2, 1), L * 0.3, 0.05, ICE, segs=3, n=5)
    for k in range(7):                                       # icicle beard
        x = (k - 3) * 0.075
        horn((x, -1.52, 2.22), (x * 0.5, -0.2, -1), 0.22 + (3 - abs(k - 3)) * 0.06, 0.024, ICE)
    for k in range(9):                                       # neck ruff
        a = (k - 4) * 0.2
        tuft((math.sin(a) * 0.38, -0.35 - math.cos(a) * 0.12, 2.12), (math.sin(a), -0.3, -0.7), 0.5, 0.13, FUR_L)
    ball((0, -0.28, 1.80), (0.15, 0.10, 0.18), GLOWC, 2, name="chestlight")
    tube([(0, 0.95, 1.45), (0, 1.5, 1.20), (0, 2.1, 0.85), (0, 2.65, 0.45)], [0.15, 0.12, 0.08, 0.03], FUR_D, n=7, name="tail")
    for y, z in ((1.2, 1.45), (1.6, 1.22), (2.0, 0.98)):
        horn((0, y, z), (0, 0.6, 1), 0.3, 0.05, ICE, segs=3, n=5)


# ================================================================ B  RIMEBACK 7
def dome_z(rn):
    return 0.62 + 0.78 * (1 - rn ** 2.0)


def seg_leg(pts, radii, mat, joint_mat, spines=True):
    for i in range(len(pts) - 1):
        tube([pts[i], pts[i + 1]], [radii[i], radii[i + 1]], mat, n=7, jit=0.008, name="legseg")
        if i > 0:
            ball(pts[i], radii[i] * 1.45, joint_mat, 1, name="joint")
            ring_on(Vector(pts[i]) * 0.85 + Vector(pts[i + 1]) * 0.15, Vector(pts[i + 1]) - Vector(pts[i]), radii[i] * 1.1, 0.025, joint_mat)
        if spines and i in (1, 2):
            mid = (Vector(pts[i]) + Vector(pts[i + 1])) / 2
            horn(mid, (0, 0, 1), 0.2, radii[i] * 0.45, ICE, segs=3, n=5)


def rimeback7():
    prof = [(rn * 1.08, dome_z(rn)) for rn in (1.0, 0.93, 0.80, 0.62, 0.40, 0.18, 0.0)]
    lathe(prof, SLATE, c=(0, 0, 0), n=24, sq=(1.12, 0.92), jit=0.015, wave=0.05, waven=12, name="carapace")
    ball((0, 0.0, 0.50), (1.12, 0.95, 0.20), SKIND, 2, jit=0.03, name="underbody")
    rg = random.Random(5)
    # overlapping carapace scutes following the dome (armour plates, not crystals)
    for rn, n, ln, wd in ((0.88, 22, 0.55, 0.19), (0.66, 16, 0.50, 0.19), (0.44, 11, 0.42, 0.17), (0.22, 6, 0.34, 0.14)):
        for k in range(n):
            th = math.tau * (k + 0.5 * (rn > 0.7)) / n
            cx, cy = math.cos(th), math.sin(th)
            if cy < -0.55 and rn > 0.3:          # leave the front clear for the head
                continue
            p = V(cx * rn * 1.12 * 1.08, cy * rn * 0.92 * 1.08, dome_z(rn) - 0.02)
            slope = 0.55 * rn
            d = V(cx, cy * 0.85, -slope)
            blade(p, d, V(-cy, cx, 0), ln * (0.85 + 0.3 * rg.random()), wd, GLAC if k % 3 else ICE_D, th=0.07, belly=0.5)
    for i in range(7):                                        # keel: bigger overlapping plates along the midline, shell's own spine
        y = -0.55 + i * 0.22
        rn = min(1.0, abs(y) / 1.0)
        blade((0, y, dome_z(rn * 0.9) - 0.02), (0, 0.45, 0.55 - 0.1 * i), (1, 0, 0), 0.62 - abs(i - 3) * 0.05, 0.22, ICE, th=0.1, belly=0.5)
    for k in range(5):                                        # rim: frost crust in layers
        th = math.pi * (0.1 + 0.2 * k)
        blade((math.cos(th) * 1.22, math.sin(th) * 1.0, 0.6), (math.cos(th), math.sin(th), -0.1), (0, 0, 1), 0.4, 0.22, ICE, th=0.05)
    for k in range(4):                                        # crevasse glow cracks between plates
        x = (k - 1.5) * 0.45
        tube([(x, -0.2, 1.36 - abs(x) * 0.3), (x * 1.2, 0.2, 1.22 - abs(x) * 0.4), (x * 1.5, 0.6, 1.0 - abs(x) * 0.35)], [0.018] * 3, GLOWC, n=4)
    # head + mouth
    P("Head")
    ball((0, -1.05, 0.78), (0.55, 0.42, 0.36), SLATE, 2, jit=0.025, name="head")
    for s in (-1, 1):
        blade((s * 0.30, -1.22, 1.02), (s * 0.55, -0.45, 0.2), (0, 0, 1), 0.46, 0.10, SKIND, th=0.08)          # brow plate
        tube([(s * 0.30, -1.0, 1.0), (s * 0.36, -1.14, 1.32), (s * 0.40, -1.22, 1.52)], [0.07, 0.06, 0.05], SKIND, n=6, name="stalk")
        ball((s * 0.40, -1.24, 1.55), 0.12, SKIND, 2)
        eye((s * 0.40, -1.35, 1.57), 0.085, GLOWC, (s * 0.2, -1, 0), glow=True, slant=0.5)
        for k in range(3):                                    # extra small eyes
            ball((s * (0.12 + 0.09 * k), -1.37, 0.95 - 0.01 * k), 0.032, GLOWC, 1)
    P("Jaw")
    ball((0, -1.38, 0.55), (0.34, 0.20, 0.22), INK, 2, name="mouth")
    ball((0, -1.50, 0.52), (0.20, 0.08, 0.12), GLOWC, 1, name="mouthglow")
    for s in (-1, 1):
        for j in range(2):
            horn((s * (0.20 + 0.06 * j), -1.46, 0.60 - 0.12 * j), (s * 0.7, -1, -0.15), 0.62 - 0.1 * j, 0.07, BONEI, bend=(-s * 0.35, -0.2, -0.05), segs=5, n=6, name="mandible")
        for k in range(4):
            crystal((s * (0.34 + 0.06 * k), -1.62 - 0.1 * k, 0.5), (-s * 0.5, -0.2, 0.5), 0.15, 0.03, BONEI, 4)
        tube([(s * 0.10, -1.40, 0.38), (s * 0.12, -1.55, 0.25), (s * 0.06, -1.68, 0.18)], [0.04, 0.035, 0.02], SKIND, n=5, name="palp")
    for k in range(7):
        x = (k - 3) * 0.10
        horn((x, -1.30, 0.38), (x * 0.4, -0.3, -1), 0.18 + (3 - abs(k - 3)) * 0.05, 0.03, ICE)
    # jointed walking legs
    for s in (-1, 1):
        for i in range(3):
            P("Leg%d" % i, s)
            y0 = -0.45 + i * 0.5
            sp = 0.18 * (i - 1)
            seg_leg([(s * 0.95, y0 * 0.8, 0.62), (s * 1.55, y0 + sp, 1.18), (s * 2.08, y0 + 0.28 + sp, 0.70), (s * 2.40, y0 + 0.34 + sp, 0.0)],
                    [0.14, 0.12, 0.09, 0.025], SLATE, GLAC)
    # LEFT: heavy crusher claw (glacier armour, blunt molar teeth)
    P("ClawL")
    seg_leg([(-0.95, -0.7, 0.85), (-1.45, -1.05, 1.25), (-1.80, -1.65, 1.00)], [0.34, 0.30, 0.32], SLATE, GLAC, spines=False)
    ball((-1.82, -2.05, 1.02), (0.66, 0.68, 0.52), GLAC, 2, jit=0.04, name="palm")
    for k in range(4):
        blade((-1.5 - 0.1 * k, -1.65 - 0.18 * k, 1.38), (-0.25, -0.2, 0.5), (1, 0, 0), 0.56, 0.2, ICE, th=0.08)
    horn((-1.82, -2.35, 1.30), (0.15, -1, 0.2), 1.45, 0.34, GLAC, bend=(0.95, -0.2, -0.7), segs=6, n=8, name="finger_fixed")
    horn((-1.82, -2.35, 0.72), (0.15, -1, -0.12), 1.30, 0.28, SLATE, bend=(0.95, -0.1, 0.55), segs=6, n=8, name="finger_moving")
    for k in range(4):
        ball((-1.80 + 0.19 * k, -2.75 - 0.25 * k, 1.0 - 0.07 * k), (0.11, 0.11, 0.10), BONEI, 1, name="molar")
    # RIGHT: slim serrated cutter claw (blades), clearly different
    P("ClawR")
    seg_leg([(0.95, -0.55, 0.85), (1.45, -0.95, 1.18), (1.75, -1.55, 0.95), (1.90, -2.0, 0.80)], [0.16, 0.14, 0.13, 0.11], SLATE, BONEI, spines=False)
    horn((1.92, -2.05, 0.90), (0.12, -1, 0.15), 1.25, 0.10, BONEI, bend=(-0.55, -0.1, 0.0), segs=6, n=6, name="cutter_a")
    horn((1.92, -2.05, 0.68), (0.12, -1, -0.05), 1.15, 0.085, SLATE, bend=(-0.55, -0.05, 0.1), segs=6, n=6, name="cutter_b")
    for k in range(7):
        crystal((1.90 - 0.07 * k, -2.55 - 0.13 * k, 0.80), (0.2, -0.15, 0.1), 0.15, 0.025, BONEI, 4)


# ================================================================ C  TUSKMAW 7
def tuskmaw7():
    sp = [(0, 0.90, 1.05), (0, 0.40, 1.35), (0, -0.15, 1.85), (0, -0.50, 2.05)]
    tube(sp, [(0.56, 0.50), (0.72, 0.62), (1.05, 0.82), (0.98, 0.76)], SKINW, n=13, jit=0.03, name="torso")
    ball((0, -0.05, 2.0), (0.95, 0.70, 0.46), SKINW, 2, jit=0.03, name="hump")
    ball((0, -0.5, 1.2), (0.65, 0.5, 0.45), SKIND, 2, jit=0.02, name="belly")
    for i, (y, z, r) in enumerate(((0.60, 1.20, 0.66), (0.30, 1.40, 0.76), (0.0, 1.65, 0.86))):               # blubber folds
        ring_on((0, y, z), (0, -0.6, 0.5), r, 0.09, SKIND)
    # spinal ridge + dorsal plates grown from it (adaptation, not a cape)
    ridge = [(0, 0.95, 1.55), (0, 0.45, 1.85), (0, -0.10, 2.35), (0, -0.55, 2.52)]
    tube(ridge, [0.13, 0.15, 0.18, 0.15], SKIND, n=8, name="ridge")
    rg = random.Random(3)
    for i in range(9):
        t = i / 8
        p = Vector(ridge[0]) * (1 - t) ** 2 + Vector(ridge[2]) * 2 * t * (1 - t) + Vector(ridge[3]) * t * t
        ln = 0.45 + 0.75 * math.sin(math.pi * min(1, t * 1.05)) + 0.1 * rg.random()
        sd_ = 1 if i % 2 else -1
        blade(p, (sd_ * 0.22, 0.30, 1), (1, 0, 0), ln, 0.30 + 0.06 * math.sin(math.pi * t), GLAC if i % 3 else ICE, th=0.12, belly=0.5)
    for s in (-1, 1):
        for k, (x, z, ln) in enumerate(((0.75, 2.38, 0.7), (0.98, 2.22, 0.6), (1.15, 2.0, 0.5))):             # shoulder frost plates
            blade((s * x, -0.05, z), (s * 0.8, 0.2, 0.3 - 0.35 * k), (0, 0, 1), ln, 0.26, GLAC, th=0.10, belly=0.5)
    # hind legs: short, thick
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.52, 0.85, 1.15), (s * 0.62, 0.72, 0.62), (s * 0.58, 0.45, 0.12)], [(0.42, 0.38), (0.32, 0.30), (0.30, 0.28)], SKINW, n=10, jit=0.015, name="hindleg")
        ball((s * 0.58, 0.20, 0.12), (0.34, 0.50, 0.13), SKIND, 2, name="foot")
        for k in (-1.5, -0.5, 0.5, 1.5):
            horn((s * 0.58 + k * 0.11, -0.22, 0.10), (k * 0.08, -1, 0), 0.22, 0.05, BONEI)
    # left arm: planted knuckle-walker, real hand
    P("Arm", -1)
    tube([(-1.00, -0.28, 1.98), (-1.38, 0.05, 1.22), (-1.32, -0.45, 0.55)], [(0.50, 0.46), (0.40, 0.37), (0.32, 0.30)], SKINW, n=11, jit=0.02, name="armL")
    ball((-1.38, 0.05, 1.22), (0.30, 0.30, 0.30), SKIND, 1, name="elbow")
    ball((-1.32, -0.70, 0.28), (0.40, 0.48, 0.22), SKIND, 2, name="palmL")
    for k in range(4):
        x = -1.32 + (k - 1.5) * 0.19
        tube([(x, -0.85, 0.22), (x, -1.18, 0.11)], [(0.11, 0.10), (0.085, 0.07)], SKIND, n=6, name="finger")
        horn((x, -1.18, 0.09), (0, -1, -0.15), 0.28, 0.045, BONEI, bend=(0, -0.05, -0.08))
    for z in (1.5, 1.1):
        tuft((-1.46, 0.0, z), (-0.3, 0.5, -1), 0.45, 0.15, FUR)
    # right arm: raised, fingers wrapped round a whale-rib club
    P("Arm", 1)
    tube([(1.00, -0.28, 1.98), (1.55, -0.10, 1.70), (1.62, -0.62, 2.15)], [(0.50, 0.46), (0.38, 0.36), (0.30, 0.28)], SKINW, n=11, jit=0.02, name="armR")
    ball((1.55, -0.10, 1.70), (0.28, 0.28, 0.28), SKIND, 1, name="elbowR")
    ball((1.68, -0.78, 2.35), (0.30, 0.30, 0.26), SKIND, 2, name="palmR")
    tube([(1.72, -0.80, 1.80), (1.86, -0.92, 2.7), (2.0, -0.98, 3.6), (1.95, -0.98, 4.35)], [0.11, 0.17, 0.21, 0.10], BONEI, n=7, name="club")
    for z in (2.18, 2.38, 2.58):
        ring_on((1.72 + (z - 2.0) * 0.07, -0.82, z), (0.1, -0.05, 1), 0.20, 0.08, SKIND)
    for i in range(6):
        horn((1.9 + 0.04 * i, -1.0, 2.9 + i * 0.28), (0.2, -0.3, 0.3), 0.3, 0.055, ICE_D, segs=3, n=5)
    # head: walrus
    P("Head")
    tube([(0, -0.55, 2.00), (0, -0.98, 1.98), (0, -1.32, 1.76)], [(0.52, 0.46), (0.56, 0.46), (0.54, 0.40)], SKINW, n=11, jit=0.02, name="head")
    ball((0, -0.95, 1.40), (0.48, 0.42, 0.30), SKIND, 2, jit=0.02, name="dewlap")
    ball((0, -1.46, 1.62), (0.52, 0.30, 0.28), FUR_L, 2, jit=0.02, name="whiskerpad")
    for k in range(14):
        a = (k - 6.5) * 0.17
        horn((math.sin(a) * 0.45, -1.68, 1.62 + 0.1 * math.cos(a * 3)), (math.sin(a) * 0.7, -1, math.cos(a * 3) * 0.2), 0.3, 0.012, BONEI, segs=2, n=4)
    for s in (-1, 1):
        ball((s * 0.10, -1.74, 1.78), (0.05, 0.03, 0.04), INK, 1, name="nostril")
        horn((s * 0.28, -1.50, 1.52), (s * 0.08, -0.25, -1), 1.40, 0.105, BONEI, bend=(-s * 0.12, -0.30, 0.25), segs=6, n=7, name="tusk")
        eye((s * 0.34, -1.19, 2.07), 0.07, GLOWC, (s * 0.5, -1, 0), glow=True, slant=0.5)
        blade((s * 0.22, -1.12, 2.16), (s * 0.7, -0.4, 0.15), (0, 0, 1), 0.42, 0.10, SKIND, th=0.07)
        ball((s * 0.12, -0.92, 2.32), (0.05, 0.05, 0.07), INK, 1)
    blade((0, -0.85, 2.38), (0, -0.5, 0.5), (1, 0, 0), 0.6, 0.18, GLAC, th=0.08, belly=0.55)
    P("Body")
    for pts in (((-0.25, -0.98, 1.62), (-0.10, -1.05, 1.30)), ((0.28, -0.98, 1.6), (0.12, -1.05, 1.35))):
        tube(pts, [0.026] * 2, GLOWC, n=4, name="crack")


ROWS = [(hoarstalker, "A6_Hoarstalker", -5.2, 6.5, 14, "v6  A  HOARSTALKER", ""), (rimeback, "B6_Rimeback", 0.0, 6.5, 22, "v6  B  RIMEBACK", ""),
        (tuskmaw, "C6_Tuskmaw", 5.2, 6.5, -18, "v6  C  TUSKMAW", ""),
        (hoarstalker7, "A7_Hoarstalker", -5.2, -2.0, 14, "v7  A  HOARSTALKER", "predator body - ranged"),
        (rimeback7, "B7_Rimeback", 0.0, -2.0, 22, "v7  B  RIMEBACK", "scute carapace crab - melee"),
        (tuskmaw7, "C7_Tuskmaw", 5.2, -2.0, -18, "v7  C  TUSKMAW", "walrus brute - tank")]
for fn, name, x, y, yaw, lab, sub in ROWS:
    start(name, x, y, yaw)
    fn()
CUR["root"] = None


def link(o):
    sc.collection.objects.link(o)
    return o


def flat(name, verts, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [tuple(range(len(verts)))])
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def label(name, text, x, y, size, mat):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x = text, size, "CENTER"
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    o.location = (x, y, 0.12)
    o.rotation_euler = (math.radians(52), 0, 0)
    return o


floor_m = M("s7Floor", (0.30, 0.37, 0.48), 0.9)
pad_m = M("s7Pad", (0.55, 0.65, 0.78), 0.9)
title_m = M("s7Title", (1.0, 1.0, 1.0), 0.5, 0, 1.2)
flat("STAGE_ground", [(-60, -40, -0.02), (60, -40, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in ROWS:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 2.7, y + math.sin(TAU * i / 48) * 2.7, 0.0) for i in range(48)], pad_m)
    o = label("STAGE_l_" + name, lab, x, y - 3.9, 0.34, title_m)
    o.visible_shadow = False if hasattr(o, "visible_shadow") else None
    if sub:
        label("STAGE_s_" + name, sub, x, y - 4.4, 0.22, title_m)
world = sc.world or bpy.data.worlds.new("F4R7_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.35, 0.45, 0.62, 1)
bg.inputs[1].default_value = 0.9
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.6, (1.0, 0.96, 0.9)), ("STAGE_fill", (68, 0, 50), 1.0, (0.7, 0.82, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 3.0, (0.6, 0.88, 1.0))):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy, ld.color, ld.angle = energy, col, math.radians(8)
    link(bpy.data.objects.new(name, ld)).rotation_euler = [math.radians(a) for a in rot]
sc.view_settings.view_transform = "Standard"


def camera(name, target, dist, elev, lens, az=0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    o = link(bpy.data.objects.new(name, cd))
    t, e, a = Vector(target), math.radians(elev), math.radians(az)
    o.location = t + V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)) * dist
    o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def shot(cam, file, w, h, only=None):
    names = [r[1] for r in ROWS]
    for o in sc.objects:
        top = o.parent.name if o.parent else o.name
        owner = next((n for n in names if top == n or o.name.endswith("_" + n)), None)
        o.hide_render = bool(only and owner and owner not in only)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=sc.name)


shot(camera("cam_cmp", (0, 2.2, 1.6), 34, 22, 50), "compare_v6_v7.png", 2400, 1500)
shot(camera("cam_7", (0, -2.0, 1.5), 27, 12, 46), "lineup_v7.png", 2400, 1000, ["A7_Hoarstalker", "B7_Rimeback", "C7_Tuskmaw"])
for nm, tx, az, tz in (("A7_Hoarstalker", -5.2, 25, 1.5), ("B7_Rimeback", 0.0, 26, 0.9), ("C7_Tuskmaw", 5.2, -22, 1.8)):
    shot(camera("cam_" + nm, (tx, -2.2, tz), 13.5, 12, 50, az), "close_%s.png" % nm, 1500, 1100, [nm])
    shot(camera("camb_" + nm, (tx, -2.2, tz), 13.5, 14, 50, az + 150 if az > 0 else az - 150), "back_%s.png" % nm, 1500, 1100, [nm])
for o in sc.objects:
    o.hide_render = False
print("F4 v7 built")
