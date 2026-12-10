# ============================================================ FLOOR 6 v5 : all-new Stormreach roster (user 2026-12-10: "redesign everything, forget the old way, use the F1-F7 method")
# Six NEW creatures, each with its own skeleton / silhouette: Cogfang (clockwork hound), Rain Wraith (lantern spectre), Belfry Crab (tower-shell crab),
# Skyray (storm manta), Tempest Stag (conductor-antler stag), Orrery Eye (gimbal-ring eye).
SLATE = M("6slate", (0.30, 0.30, 0.50), 0.55)
SLATE_D = M("6slateD", (0.15, 0.15, 0.28), 0.6)
SLATE_L = M("6slateL", (0.55, 0.57, 0.78), 0.5)
VIOL = M("6viol", (0.52, 0.28, 0.88), 0.4)
VIOL_D = M("6violD", (0.28, 0.14, 0.52), 0.5)
BRASS = M("6brass", (0.84, 0.58, 0.22), 0.35, 0.85)
BRASS_D = M("6brassD", (0.50, 0.33, 0.14), 0.45, 0.8)
COPPER = M("6copper", (0.74, 0.38, 0.24), 0.4, 0.8)
BOLT = M("6bolt", (0.62, 0.93, 1.0), 0.25, 0, 3.0)
BOLT_V = M("6boltV", (0.78, 0.52, 1.0), 0.3, 0, 2.4)
CREAM = M("6cream", (0.90, 0.88, 0.97), 0.5)
STONE = M("6stone", (0.47, 0.49, 0.60), 0.85)
STONE_D = M("6stoneD", (0.30, 0.31, 0.42), 0.9)
STONE_L = M("6stoneL", (0.66, 0.68, 0.80), 0.8)
IRON = M("6iron", (0.11, 0.11, 0.17), 0.4, 0.6)
CLOAK = M("6cloak", (0.20, 0.17, 0.38), 0.7)
CLOAK_L = M("6cloakL", (0.36, 0.30, 0.62), 0.7)
MARBLE = M("6marble", (0.84, 0.84, 0.92), 0.55)


def limb(pts, rads, mat, n=7):
    return tube([V(*p) for p in pts], rads, mat, n=n)


def ring_on(c, rmaj, rmin, mat, normal, m=5):
    return torus(c, rmaj, rmin, mat, normal=normal, n=16, m=m)


def gear(c, r, normal, mat, teeth=10, hub=None, spokes=3):
    c, nrm = Vector(c), Vector(normal).normalized()
    a, b = _basis(nrm)
    torus(c, r, r * 0.13, mat, normal=nrm, n=24, m=5)
    for k in range(teeth):
        t = TAU * k / teeth
        rad = a * math.cos(t) + b * math.sin(t)
        horn(c + rad * r, rad, r * 0.26, r * 0.12, mat, segs=2, n=4)
    for k in range(spokes):
        t = TAU * k / (spokes * 2)
        rad = a * math.cos(t) + b * math.sin(t)
        tube([c - rad * r, c + rad * r], [r * 0.05, r * 0.05], hub or mat, n=4)
    ball(c, r * 0.2, hub or mat, 1)


# ------------------------------------------------------------------ A: COGFANG, clockwork hound
def cogfang():
    P("Body")
    limb([(0, -0.3, 0.62), (0, 0.0, 0.64), (0, 0.34, 0.6)], [(0.2, 0.22), (0.22, 0.22), (0.17, 0.19)], IRON, n=10)
    for i in range(6):                                      # exposed rib cage
        torus((0, -0.28 + i * 0.12, 0.63), 0.235 - abs(i - 2.5) * 0.012, 0.017, COPPER, normal=(0, 1, 0), n=22, m=5)
    ball((0, -0.3, 0.58), 0.1, BOLT, 2)
    torus((0, -0.3, 0.58), 0.14, 0.014, BRASS, normal=(0, 1, 0), n=18, m=5)
    for s in (-1, 1):
        gear((s * 0.25, 0.04, 0.72), 0.13, (s, 0, 0), BRASS, hub=BRASS_D)
        gear((s * 0.23, 0.26, 0.62), 0.08, (s, 0, 0), COPPER, teeth=8, spokes=2)
        limb([(s * 0.1, 0.12, 0.8), (s * 0.1, 0.12, 1.02)], [0.04, 0.036], BRASS_D, n=6)  # smoke pipes
        ball((s * 0.1, 0.12, 1.04), 0.05, BRASS, 1)
        for k in range(3):
            ball((s * 0.1, 0.12 + k * 0.06, 1.12 + k * 0.1), 0.05 + k * 0.02, SLATE_L, 1, jit=0.01)
    for i in range(5):                                      # spine plates
        blade((0, -0.22 + i * 0.14, 0.82), (0, 0.1, 1), (1, 0, 0), 0.16, 0.06, BRASS if i % 2 else COPPER, th=0.018)
    limb([(0, -0.32, 0.66), (0, -0.46, 0.8)], [0.12, 0.1], IRON, n=8)
    for k in range(9):
        a = TAU * k / 9
        horn(V(math.cos(a) * 0.11, -0.4, 0.74 + math.sin(a) * 0.11), V(math.cos(a), -0.2, math.sin(a)), 0.1, 0.02, BRASS, segs=2, n=4)
    ring_on((0, -0.4, 0.74), 0.11, 0.022, BRASS_D, (0, -0.5, 0.5))
    P("Head")
    ball((0, -0.54, 0.84), (0.14, 0.17, 0.13), IRON, 3)
    limb([(0, -0.62, 0.84), (0, -0.86, 0.78)], [(0.1, 0.09), (0.05, 0.04)], COPPER, n=8)
    ball((0, -0.87, 0.78), 0.035, BOLT, 1)
    for k in range(5):
        for s in (-1, 1):
            horn((s * (0.045 - k * 0.003), -0.68 - k * 0.04, 0.73), (0, -0.1, -1), 0.07, 0.014, CREAM, segs=2, n=4)
    tube([V(0, -0.64, 0.73), V(0, -0.82, 0.68), V(0, -0.9, 0.64)], [0.06, 0.04, 0.02], IRON, n=6)
    for s in (-1, 1):
        eye((s * 0.085, -0.66, 0.9), 0.05, BOLT, glow=True, slant=0.35)
        blade((s * 0.07, -0.5, 0.93), (s * 0.3, 0.3, 1), (1, 0, 0), 0.26, 0.06, BRASS, th=0.014)
        blade((s * 0.07, -0.51, 0.94), (s * 0.3, 0.3, 1), (1, 0, 0), 0.18, 0.035, BOLT, th=0.01)
        gear((s * 0.15, -0.5, 0.86), 0.05, (s, 0, 0), BRASS_D, teeth=6, spokes=2)
    for fy, hind in ((-0.2, False), (0.26, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.14, fy, 0.52)
            pts = [hip, V(s * 0.15, fy + (-0.09 if hind else 0.02), 0.3), V(s * 0.15, fy + (0.1 if hind else -0.01), 0.14), V(s * 0.15, fy - 0.02, 0.03)]
            limb(pts, [0.07, 0.045, 0.034, 0.03], IRON, n=7)
            tube([hip + V(s * 0.06, 0.0, -0.04), pts[1] + V(s * 0.07, 0.03, 0.02)], [0.015, 0.015], BRASS, n=5)   # piston rod
            ball(pts[1], 0.05, BRASS_D, 1)
            ring_on(pts[2], 0.045, 0.012, COPPER, (0, 0, 1))
            ball(pts[-1] + V(0, -0.03, 0), (0.05, 0.075, 0.035), BRASS_D, 2)
            for k in (-1, 0, 1):
                horn(V(s * 0.15 + k * 0.03, fy - 0.1, 0.03), (k * 0.2, -1, -0.1), 0.06, 0.012, CREAM, segs=2, n=4)
    P("Tail")                                               # spring tail ending in a tesla coil
    pts = []
    for i in range(22):
        t = i / 21
        pts.append(V(math.cos(t * TAU * 3) * 0.05, 0.34 + t * 0.5, 0.62 + t * 0.4 + math.sin(t * TAU * 3) * 0.05))
    tube(pts, [0.016] * 22, BRASS, n=5)
    tc = pts[-1]
    ball(tc, 0.075, BRASS_D, 2)
    ball(tc + V(0, 0.02, 0.07), 0.06, BOLT, 2)
    for k in range(3):
        a = TAU * k / 3
        crystal(tc + V(0, 0, 0.08), V(math.cos(a) * 0.7, 0.2, 0.7), 0.14, 0.018, BOLT_V, 4)
    torus(tc + V(0, 0, 0.04), 0.1, 0.01, BOLT, normal=(0, 0.2, 1), n=24, m=4, arc=0.5)


# ------------------------------------------------------------------ B: RAIN WRAITH, floating lantern spectre
def wraith():
    P("Body")
    lathe([(0.05, 0.28), (0.3, 0.44), (0.34, 0.6), (0.25, 0.9), (0.2, 1.2), (0.24, 1.32), (0.1, 1.4)], CLOAK, n=16, wave=0.12, waven=7, jit=0.01)
    hem(0, 0.5, 0.34, 11, 0.34, 0.07, CLOAK_L, CLOAK, y=0)
    limb([(0, 0, 0.3), (0, 0.12, 0.18), (0, 0.3, 0.08)], [0.1, 0.06, 0.02], CLOAK_L, n=7)      # tail wisp
    torus((0, 0, 0.98), 0.23, 0.02, BRASS_D, n=18, m=5)
    ball((0, -0.1, 1.0), 0.05, BOLT_V, 1)
    for k in range(5):                                      # storm cloud mantle on the shoulders
        a = TAU * k / 5
        ball((math.cos(a) * 0.27, math.sin(a) * 0.2, 1.3 + 0.03 * (k % 2)), (0.15, 0.13, 0.1), SLATE_L if k % 2 else SLATE, 2, jit=0.02)
    crystal((0.2, 0.06, 1.38), (0.2, 0, 1), 0.18, 0.025, BOLT, 4)
    crystal((-0.22, 0.04, 1.36), (-0.3, 0, 1), 0.14, 0.022, BOLT_V, 4)
    P("Head")
    ball((0, -0.02, 1.52), (0.2, 0.22, 0.25), CLOAK, 3, jit=0.01)
    horn((0, 0.1, 1.7), (0, 0.5, 0.8), 0.22, 0.12, CLOAK_L, segs=3, n=7)
    ball((0, -0.13, 1.5), (0.13, 0.1, 0.17), INK, 2)
    for s in (-1, 1):
        eye((s * 0.06, -0.21, 1.53), 0.045, BOLT, glow=True, slant=0.3)
    ring_on((0, 0.0, 1.78), 0.16, 0.018, BRASS, (0, 0.1, 1))
    for k in range(5):
        crystal((math.cos(k * 1.26) * 0.14, math.sin(k * 1.26) * 0.14, 1.78), (math.cos(k * 1.26) * 0.3, math.sin(k * 1.26) * 0.3, 1), 0.12, 0.018, BOLT if k % 2 else BOLT_V, 4)
    P("Arm", -1)
    limb([(-0.2, 0.0, 1.22), (-0.34, -0.12, 1.02), (-0.3, -0.3, 1.04)], [0.06, 0.05, 0.035], CLOAK_L, n=7)
    ball((-0.3, -0.32, 1.04), 0.05, CREAM, 2)
    for k in (-1, 0, 1):
        horn((-0.3 + k * 0.025, -0.34, 1.05), (k * 0.2, -1, -0.1), 0.1, 0.012, CREAM, segs=3, n=4)
    P("Arm", 1)                                             # the lantern arm
    limb([(0.2, 0.0, 1.22), (0.36, -0.1, 1.05), (0.44, -0.28, 1.18)], [0.06, 0.05, 0.035], CLOAK_L, n=7)
    ball((0.45, -0.3, 1.18), 0.05, CREAM, 2)
    tube([V(0.45, -0.3, 0.55), V(0.45, -0.3, 1.9)], [0.014, 0.014], BRASS_D, n=5)         # staff
    torus((0.45, -0.3, 1.52), 0.06, 0.012, BRASS, normal=(0, 0, 1), n=12, m=4)
    lathe([(0.11, 1.58), (0.14, 1.66), (0.14, 1.82), (0.09, 1.92)], BRASS_D, c=(0.45, -0.3, 0), n=6, cap=True)
    ball((0.45, -0.3, 1.75), 0.1, BOLT, 3)
    for k in range(6):
        a = TAU * k / 6
        tube([V(0.45 + math.cos(a) * 0.14, -0.3 + math.sin(a) * 0.14, 1.6), V(0.45 + math.cos(a) * 0.14, -0.3 + math.sin(a) * 0.14, 1.9)], [0.01, 0.01], BRASS, n=4)
    torus((0.45, -0.3, 1.96), 0.05, 0.009, BRASS, normal=(0, 0, 1), n=12, m=4)
    P("Body")
    for k in range(10):                                     # falling rain streaks
        a = R.uniform(0, TAU)
        rr = R.uniform(0.5, 0.85)
        z = R.uniform(0.3, 1.9)
        blade((math.cos(a) * rr, math.sin(a) * rr, z + 0.14), (0, 0, -1), (1, 0, 0), 0.14, 0.012, BOLT, th=0.006)


# ------------------------------------------------------------------ C: BELFRY CRAB, hermit crab in a ruined spiral tower
def crab():
    P("Body")
    ball((0, -0.12, 0.34), (0.5, 0.38, 0.2), COPPER, 3, jit=0.02)
    ball((0, -0.3, 0.38), (0.36, 0.2, 0.15), BRASS_D, 3, jit=0.015)
    for k in range(7):
        a = math.radians(-60 + k * 20)
        horn((math.sin(a) * 0.4, -0.38 - math.cos(a) * 0.05, 0.45), (math.sin(a), -0.3, 0.7), 0.12, 0.03, BRASS, segs=2, n=4)
    for s in (-1, 1):
        tube([V(s * 0.12, -0.4, 0.5), V(s * 0.16, -0.46, 0.7)], [0.02, 0.016], IRON, n=5)   # eye stalks
        ball((s * 0.16, -0.47, 0.72), 0.045, CREAM, 2)
        ball((s * 0.16, -0.51, 0.72), 0.026, BOLT, 1)
        limb([(s * 0.06, -0.48, 0.34), (s * 0.1, -0.54, 0.26), (s * 0.12, -0.52, 0.2)], [0.02, 0.016, 0.01], IRON, n=5)  # mandibles
    for i, s in enumerate((-1, 1)):                         # big lightning claw (right) and small claw (left)
        P("Arm", s)
        big = s > 0
        sc_ = 1.0 if big else 0.62
        sh = V(s * 0.42, -0.26, 0.38)
        el = V(s * 0.78 * sc_ + s * 0.1, -0.52, 0.5 + 0.1 * sc_)
        wr = V(s * 0.85 * sc_ + s * 0.14, -0.9 * sc_ - 0.2, 0.42)
        limb([sh, el, wr], [0.1 * sc_, 0.085 * sc_, 0.075 * sc_], COPPER, n=8)
        ring_on(el, 0.1 * sc_, 0.018, BRASS, (el - sh))
        ball(wr, (0.12 * sc_, 0.14 * sc_, 0.11 * sc_), COPPER, 3, jit=0.01)
        horn(wr + V(-s * 0.04, -0.06, 0.04), (-s * 0.25, -1, 0.15), 0.34 * sc_, 0.075 * sc_, BRASS, bend=(-s * 0.14, 0, 0.0), segs=5, n=6)
        horn(wr + V(s * 0.05, -0.04, -0.03), (s * 0.15, -1, -0.15), 0.28 * sc_, 0.06 * sc_, BRASS_D, bend=(s * 0.08, 0, 0), segs=5, n=6)
        if big:
            for k in range(3):
                crystal(wr + V(-0.01, -0.34 + k * 0.0, 0.12 + k * 0.01), (k * 0.2 - 0.2, -0.3, 1), 0.16, 0.025, BOLT, 4)
            torus(wr + V(0, -0.3, 0.02), 0.07, 0.01, BOLT, normal=(0, 1, 0), n=16, m=4, arc=0.7)
    for i, y in enumerate((-0.28, -0.04, 0.2)):             # walking legs, 3 pairs
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.38, y, 0.32)
            kn = V(s * 0.72, y - 0.04 + 0.04 * i, 0.55)
            ft = V(s * 0.98, y - 0.16 + 0.1 * i, 0.0)
            limb([hip, kn, ft], [0.045, 0.04, 0.016], COPPER, n=6)
            ball(kn, 0.04, BRASS, 1)
            ring_on(kn.lerp(ft, 0.5), 0.032, 0.01, BRASS_D, (kn - ft))
    P("Shell")                                              # the ruined belfry shell
    pts, rad = [], []
    N = 16
    for i in range(N + 1):
        t = i / N
        ang = 0.4 + t * TAU * 1.5
        Rr = 0.44 * (1 - 0.72 * t)
        pts.append(V(math.cos(ang) * Rr * 0.5, 0.3 + math.sin(ang) * Rr * 0.8 - 0.0, 0.62 + t * 1.15))
        rad.append(0.34 * (1 - 0.65 * t) + 0.05)
    tube(pts, rad, STONE, n=10, jit=0.008)
    for i in range(1, N, 2):
        ring_on(pts[i], rad[i] * 1.04, 0.018, BRASS_D, pts[i + 1] - pts[i - 1], m=4)
        c = pts[i] + V(0, -rad[i] * 0.9, 0)
        blade(pts[i] + V(0, -rad[i] * 0.55, rad[i] * 0.2), (0, -1, 0.2), (1, 0, 0), rad[i] * 0.55, rad[i] * 0.22, BOLT if i % 4 == 1 else IRON, th=0.02)  # arched windows
    for k in range(5):
        a = R.uniform(0, TAU)
        ball(pts[R.randint(2, 9)] + V(math.cos(a) * 0.3, math.sin(a) * 0.25, 0), R.uniform(0.05, 0.09), STONE_L if k % 2 else STONE_D, 1, jit=0.02)
    top = pts[-1]
    lathe([(0.08, top.z - 0.06), (0.07, top.z + 0.02), (0.045, top.z + 0.12), (0.02, top.z + 0.18)], BRASS, c=(top.x, top.y, 0), n=10)
    crystal(top + V(0, 0, 0.12), (0, 0, 1), 0.34, 0.022, BOLT, 4)
    for s in (-1, 1):
        crystal(pts[8] + V(s * 0.22, 0, 0.0), (s, 0, 0.8), 0.2, 0.03, BOLT_V, 4)
    ball((0, 0.28, 0.5), (0.22, 0.2, 0.12), STONE, 2)


# ------------------------------------------------------------------ D: SKYRAY, floating storm manta
def skyray():
    P("Body")
    z0 = 1.25
    ball((0, 0, z0), (0.5, 0.52, 0.12), SLATE, 3, jit=0.012)
    ball((0, -0.02, z0 - 0.07), (0.38, 0.42, 0.1), CREAM, 3)
    ball((0, -0.34, z0 + 0.02), (0.2, 0.2, 0.1), SLATE, 3)
    for s in (-1, 1):
        eye((s * 0.14, -0.5, z0 + 0.06), 0.05, BOLT, glow=True, slant=0.3)
        horn((s * 0.14, -0.5, z0 + 0.0), (s * 0.35, -1, -0.2), 0.34, 0.06, SLATE_L, bend=(s * 0.1, -0.2, 0.1), segs=5, n=6)
        for k in range(4):                                  # gill slits
            blade((s * (0.18 + k * 0.03), -0.12 + k * 0.0, z0 - 0.08), (s * 0.2, 0, -1), (0, 1, 0), 0.07, 0.014, BOLT_V, th=0.008)
    for k in range(3):
        crystal((0, -0.1 + k * 0.17, z0 + 0.12), (0, 0.1, 1), 0.2 - k * 0.02, 0.03, BOLT if k % 2 else BOLT_V, 4)
    for s in (-1, 1):
        P("Wing", s)
        root = V(s * 0.3, -0.18, z0 + 0.02)
        tips = [V(s * 1.45, -0.3, z0 + 0.22), V(s * 1.55, 0.1, z0 + 0.08), V(s * 1.28, 0.5, z0 - 0.06), V(s * 0.6, 0.62, z0 - 0.1)]
        membrane(root, tips, VIOL, sag=0.1)
        membrane(root + V(0, 0, -0.012), [t + V(0, 0, -0.012) for t in tips], CLOAK_L, sag=0.1)
        for ti, t in enumerate(tips[:3]):
            limb([root, root.lerp(t, 0.5) + V(0, 0, 0.1), t], [0.05, 0.035, 0.012], SLATE_D, n=6)
            crystal(t, (s * 1, 0.1 * (ti - 1), 0.2), 0.14, 0.02, BOLT, 4)
        for k in range(5):
            tube([root + V(s * 0.1 * k, 0.0, 0.0), root.lerp(tips[1], 0.2 + 0.15 * k) + V(0, 0.0, 0.02)], [0.008, 0.006], BOLT, n=4)
    P("Tail")
    limb([(0, 0.46, z0 - 0.02), (0, 0.9, z0 - 0.1), (0, 1.3, z0 - 0.02), (0, 1.62, z0 + 0.16)], [0.07, 0.05, 0.03, 0.012], SLATE_D, n=7)
    for i, (y, z) in enumerate(((0.8, z0 - 0.08), (1.0, z0 - 0.09), (1.2, z0 - 0.05))):
        crystal((0, y, z + 0.03), (0, 0, 1), 0.12, 0.022, BOLT_V, 4)
        ring_on((0, y, z), 0.05, 0.01, BRASS, (0, 1, 0), m=4)
    crystal((0, 1.62, z0 + 0.16), (0, 0.3, 1), 0.3, 0.024, BOLT, 4)
    P("Body")
    for k in range(7):                                      # little cloud puffs hanging below
        a = TAU * k / 7
        ball((math.cos(a) * 0.3, math.sin(a) * 0.3 + 0.05, 0.9 + 0.04 * (k % 2)), (0.16, 0.14, 0.08), SLATE_L if k % 2 else SLATE, 2, jit=0.02)
    for k in range(3):
        torus((0, 0.02, 0.88), 0.42 + k * 0.1, 0.01, BOLT, normal=(0, 0, 1), n=32, m=4, arc=0.14, start=k * 2.1)


# ------------------------------------------------------------------ E: TEMPEST STAG, conductor-antler stag
def antler(s, base, sc_=1.0):
    pts = [base, base + V(s * 0.12, -0.04, 0.22) * sc_, base + V(s * 0.3, -0.12, 0.42) * sc_, base + V(s * 0.46, -0.28, 0.6) * sc_, base + V(s * 0.52, -0.46, 0.8) * sc_]
    limb(pts, [0.045, 0.04, 0.034, 0.026, 0.012], CREAM, n=6)
    for i in range(1, 5):
        ring_on(pts[i], 0.045 * (1 - i * 0.12), 0.01, BRASS, pts[i] - pts[i - 1], m=4)
    for i in (1, 2, 3):
        d = V(s * 0.5, 0.1 * (i - 2), 1)
        horn(pts[i], d, 0.3 * sc_ * (1 - i * 0.1), 0.026, CREAM, bend=(s * 0.06, -0.06, 0.04), segs=4, n=5)
        crystal(pts[i] + d.normalized() * 0.3 * sc_ * (1 - i * 0.1) + V(s * 0.06, -0.06, 0.04), d, 0.1, 0.016, BOLT, 4)
    crystal(pts[4], (s * 0.3, -0.5, 1), 0.16, 0.018, BOLT, 4)
    return pts


def stag():
    P("Body")
    limb([(0, -0.35, 1.0), (0, 0.0, 1.0), (0, 0.4, 0.94)], [(0.2, 0.24), (0.23, 0.25), (0.19, 0.22)], SLATE_D, n=10)
    ball((0, -0.36, 0.98), (0.22, 0.24, 0.26), SLATE_D, 3)
    ball((0, 0.4, 0.94), (0.2, 0.22, 0.22), SLATE_D, 3)
    for s in (-1, 1):                                       # broken marble column plates + violet rune lines
        for k in range(3):
            blade((s * 0.2, -0.32 + k * 0.28, 1.1 - k * 0.02), (s * 0.7, 0.0, 0.55), (0, 1, 0), 0.26, 0.11, MARBLE if k % 2 == 0 else STONE_L, th=0.04)
        limb([(s * 0.23, -0.3, 0.95), (s * 0.26, -0.05, 0.88), (s * 0.24, 0.2, 0.92), (s * 0.2, 0.38, 0.86)], [0.012, 0.014, 0.014, 0.01], BOLT_V, n=4)
    for k in range(6):                                      # cream chest mane
        blade((0, -0.46, 0.96 - k * 0.04), (0, -0.4, -0.7), (1, 0, 0), 0.2, 0.06, CREAM, th=0.01, curl=((k % 2) * 0.05, 0, 0))
    limb([(0, -0.38, 1.08), (0, -0.52, 1.3), (0, -0.62, 1.52)], [0.14, 0.11, 0.09], SLATE_D, n=9)
    for k in range(5):
        blade((0, -0.42 - k * 0.06, 1.2 + k * 0.08), (0, 0.4, 0.7), (1, 0, 0), 0.2, 0.07, VIOL, th=0.012)    # nape crest
    P("Head")
    ball((0, -0.68, 1.58), (0.11, 0.16, 0.12), SLATE_D, 3)
    limb([(0, -0.74, 1.56), (0, -0.92, 1.5)], [(0.08, 0.07), (0.04, 0.035)], SLATE, n=8)
    ball((0, -0.93, 1.5), 0.035, IRON, 1)
    for s in (-1, 1):
        eye((s * 0.085, -0.76, 1.62), 0.05, BOLT, glow=True, slant=0.3)
        blade((s * 0.08, -0.62, 1.64), (s * 0.9, 0.3, 0.3), (0, 0, 1), 0.22, 0.07, SLATE_D, th=0.012)
        a = antler(s, V(s * 0.06, -0.62, 1.68), 1.0)
        tube([V(s * 0.06, -0.6, 1.66), V(s * 0.06, -0.58, 1.7)], [0.04, 0.04], BRASS_D, n=6)
    torus((0, -0.5, 2.1), 0.5, 0.012, BOLT, normal=(0, 1, 0), n=30, m=4, arc=0.22, start=1.25)    # arc between antlers
    P("Body")
    for fy, hind in ((-0.3, False), (0.34, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.17, fy, 0.86)
            pts = [hip, V(s * 0.18, fy + (-0.1 if hind else 0.02), 0.52), V(s * 0.18, fy + (0.1 if hind else -0.01), 0.24), V(s * 0.18, fy - 0.01, 0.06)]
            limb(pts, [0.09, 0.055, 0.04, 0.045], SLATE_D, n=7)
            ball(pts[-1] + V(0, -0.015, -0.02), (0.05, 0.07, 0.04), IRON, 2)
            ring_on(pts[2], 0.05, 0.013, BRASS, (0, 0, 1))
            blade(pts[1] + V(s * 0.04, 0, 0.02), (s * 0.4, 0, 1), (0, 1, 0), 0.2, 0.05, MARBLE, th=0.02)
    P("Tail")
    for k in range(4):
        ball((0, 0.52 + k * 0.05, 1.04 - k * 0.05), 0.07 - k * 0.008, SLATE_L if k % 2 else CREAM, 1, jit=0.01)
    crystal((0, 0.68, 0.9), (0, 0.5, 0.2), 0.18, 0.022, BOLT_V, 4)


# ------------------------------------------------------------------ F: ORRERY EYE, floating eye inside gimbal rings
def orrery():
    P("Body")
    lathe([(0.3, 0.0), (0.26, 0.1), (0.16, 0.2), (0.12, 0.3)], STONE_D, c=(0, 0, 0), n=8, jit=0.02)       # broken pedestal stub
    for k in range(4):
        a = TAU * k / 4 + 0.4
        ball((math.cos(a) * 0.34, math.sin(a) * 0.3, 0.06), R.uniform(0.07, 0.11), STONE if k % 2 else STONE_L, 1, jit=0.02)
    zc = 1.3
    P("Eye")
    ball((0, 0, zc), 0.34, CREAM, 3)
    ball((0, -0.2, zc), (0.2, 0.16, 0.2), VIOL, 3)
    ball((0, -0.3, zc), (0.1, 0.08, 0.1), BOLT, 2)
    ball((0, -0.37, zc), (0.06, 0.05, 0.075), INK, 2)
    ball((0.05, -0.4, zc + 0.05), 0.016, WHITE, 1)
    for k in range(8):                                      # veins
        a = TAU * k / 8
        limb([(math.cos(a) * 0.1, -0.29, zc + math.sin(a) * 0.1), (math.cos(a) * 0.2, -0.27, zc + math.sin(a) * 0.2), (math.cos(a) * 0.3, -0.12, zc + math.sin(a) * 0.3)],
             [0.008, 0.007, 0.005], BOLT_V, n=4)
    P("Ring", 0)
    torus((0, 0, zc), 0.62, 0.035, BRASS, normal=(0, 1, 0), n=48, m=6)
    P("Ring", 1)
    torus((0, 0, zc), 0.8, 0.03, BRASS_D, normal=(0.6, 0.0, 0.8), n=48, m=6)
    P("Ring", -1)
    torus((0, 0, zc), 0.98, 0.026, COPPER, normal=(1, 0.2, 0), n=56, m=6)
    for rr, nrm, mt, pn_ in ((0.62, V(0, 1, 0), BRASS, "Ring"), (0.8, V(0.6, 0, 0.8), BRASS_D, "RingR"), (0.98, V(1, 0.2, 0), COPPER, "RingL")):
        CUR["part"] = pn_
        a, b = _basis(nrm)
        for k in range(10):                                 # rune notches around each ring
            t = TAU * k / 10
            p = V(0, 0, zc) + (a * math.cos(t) + b * math.sin(t)) * rr
            blade(p, (a * math.cos(t) + b * math.sin(t)), nrm.cross(a * math.cos(t) + b * math.sin(t)), 0.1, 0.03, BOLT if k % 3 == 0 else mt, th=0.012)
        t = 1.0
        ball(V(0, 0, zc) + (a * math.cos(t) + b * math.sin(t)) * rr, 0.07, [BOLT, BOLT_V, CREAM][int(rr * 10) % 3], 2)    # orbiting marker
    P("Body")
    for k in range(3):                                      # axle posts
        a = TAU * k / 3 + 0.3
        tube([V(math.cos(a) * 0.62, math.sin(a) * 0.62, zc), V(math.cos(a) * 0.34, math.sin(a) * 0.34, zc)], [0.02, 0.02], BRASS_D, n=5)
    P("Tent")
    for k in range(8):                                      # cable tentacles hanging underneath
        a = TAU * k / 8
        base = V(math.cos(a) * 0.2, math.sin(a) * 0.2, zc - 0.28)
        pts = [base, base + V(math.cos(a) * 0.18, math.sin(a) * 0.18, -0.25), base + V(math.cos(a) * 0.3 + math.sin(a) * 0.1, math.sin(a) * 0.3 - math.cos(a) * 0.1, -0.5),
               base + V(math.cos(a) * 0.34, math.sin(a) * 0.34, -0.75 + 0.12 * (k % 2))]
        limb(pts, [0.035, 0.03, 0.025, 0.02], IRON if k % 2 else CLOAK, n=6)
        ring_on(pts[1], 0.04, 0.01, BRASS, pts[1] - pts[0], m=4)
        horn(pts[3], (math.cos(a) * 0.2, math.sin(a) * 0.2, -1), 0.09, 0.03, BRASS, segs=2, n=5)
        crystal(pts[3] + V(0, 0, -0.08), (0, 0, -1), 0.1, 0.014, BOLT, 4)
    P("Body")
    limb([(0, 0, zc + 0.3), (0, 0, zc + 0.55)], [0.03, 0.02], BRASS_D, n=6)           # crown antenna
    crystal((0, 0, zc + 0.52), (0, 0, 1), 0.4, 0.03, BOLT, 4)
    for k in range(3):
        torus((0, 0, zc + 0.5), 0.14 + k * 0.05, 0.008, BOLT, normal=(0, 0, 1), n=24, m=4, arc=0.3, start=k * 2.1)


LINE = [
    (cogfang, "A_Cogfang", -8.5, 4.0, 22, "COGFANG", "Broken Causeway"),
    (wraith, "B_Wraith", -5.1, 4.0, 14, "RAIN WRAITH", "Broken Causeway"),
    (crab, "C_Crab", -1.7, 4.0, 18, "BELFRY CRAB", "Shattered Plaza"),
    (skyray, "D_Skyray", 1.7, 4.0, -18, "SKYRAY", "Shattered Plaza"),
    (stag, "E_Stag", 5.1, 4.0, -24, "TEMPEST STAG", "Eye of the Storm"),
    (orrery, "F_Orrery", 8.5, 4.0, -12, "ORRERY EYE", "Eye of the Storm"),
]


