# ============================================================ FLOOR 6 v4 : Stormreach monsters built the Floor 1 / Floor 7 way
# (real anatomy per creature, tube / ball / horn / crystal helpers, 5-7 tones each, many small trim pieces).
# Palette: slate + violet bodies, brass trim, cyan-white lightning, violet glow.  (Spider, Harpy, Kitsune, Aurochs, Komainu, Wyrm)
SLATE = M("6slate", (0.30, 0.30, 0.50), 0.55)
SLATE_D = M("6slateD", (0.15, 0.15, 0.28), 0.6)
SLATE_L = M("6slateL", (0.55, 0.57, 0.78), 0.5)
VIOL = M("6viol", (0.52, 0.28, 0.88), 0.4)
VIOL_D = M("6violD", (0.28, 0.14, 0.52), 0.5)
BRASS = M("6brass", (0.84, 0.58, 0.22), 0.35, 0.85)
BRASS_D = M("6brassD", (0.50, 0.33, 0.14), 0.45, 0.8)
BOLT = M("6bolt", (0.62, 0.93, 1.0), 0.25, 0, 3.0)
BOLT_V = M("6boltV", (0.78, 0.52, 1.0), 0.3, 0, 2.4)
CREAM = M("6cream", (0.90, 0.88, 0.97), 0.5)
STONE = M("6stone", (0.47, 0.49, 0.60), 0.85)
STONE_D = M("6stoneD", (0.30, 0.31, 0.42), 0.9)
STONE_L = M("6stoneL", (0.62, 0.64, 0.76), 0.8)
IRON = M("6iron", (0.11, 0.11, 0.17), 0.4, 0.6)


def limb(pts, rads, mat, n=7):
    return tube([V(*p) for p in pts], rads, mat, n=n)


def ring_on(c, rmaj, rmin, mat, normal, m=5):
    return torus(c, rmaj, rmin, mat, normal=normal, n=16, m=m)


def spider():
    P("Body")
    ball((0, 0.42, 0.72), (0.52, 0.66, 0.46), SLATE_D, 3, jit=0.03)
    ball((0, -0.22, 0.66), (0.36, 0.38, 0.32), SLATE, 3, jit=0.02)
    ball((0, -0.58, 0.58), (0.25, 0.27, 0.22), SLATE, 3)
    for dy in (-0.32, 0.0, 0.32):
        s = math.sqrt(1 - (dy / 0.66) ** 2)
        torus((0, 0.42 + dy, 0.72), 0.5 * s + 0.02, 0.022, BRASS_D, normal=(0, 1, 0), n=24, m=5)
    for k in range(9):                                    # cairn stones heaped on the back
        a = R.uniform(0, TAU)
        rr = R.uniform(0.06, 0.34)
        ball((math.cos(a) * rr, 0.42 + math.sin(a) * rr, 1.06 + R.uniform(-0.04, 0.03)),
             R.uniform(0.07, 0.12), STONE if k % 2 else STONE_D, 1, jit=0.02)
    # belfry
    P("Belfry")
    tube([V(0, 0.42, 1.12), V(0, 0.42, 1.18)], [0.26, 0.26], SLATE_L, n=6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube([V(sx * 0.16, 0.42 + sy * 0.16, 1.18), V(sx * 0.16, 0.42 + sy * 0.16, 1.62)], [0.03, 0.025], BRASS_D, n=5)
    lathe([(0.13, 1.34), (0.115, 1.42), (0.075, 1.52), (0.03, 1.58)], BRASS, c=(0, 0.42, 0), n=12)
    ball((0, 0.42, 1.34), 0.035, BOLT, 1)
    horn((0, 0.42, 1.60), (0, 0, 1), 0.26, 0.24, SLATE_L, segs=2, n=4)
    crystal((0, 0.42, 1.84), (0, 0, 1), 0.3, 0.025, BOLT, 4)
    P("Body")
    for s in (-1, 1):                                     # storm cracks along the abdomen
        for i in range(5):
            y = 0.1 + i * 0.22
            crystal((s * 0.47 * math.sqrt(max(0.1, 1 - ((y - 0.42) / 0.66) ** 2)), y, 0.86), (s * 0.8, 0, 0.6),
                    0.16 + 0.04 * (i % 2), 0.022, BOLT_V if i % 2 else BOLT, 4)
    # head details
    for s in (-1, 1):
        eye((s * 0.1, -0.79, 0.64), 0.07, BOLT, glow=True, slant=0.25)
        ball((s * 0.15, -0.74, 0.7), 0.028, BOLT, 1)
        ball((s * 0.07, -0.78, 0.72), 0.022, BOLT, 1)
        horn((s * 0.08, -0.74, 0.5), (s * 0.12, -0.35, -1), 0.17, 0.034, CREAM, segs=3, n=5)
        tube([V(s * 0.12, -0.66, 0.5), V(s * 0.2, -0.82, 0.42), V(s * 0.16, -0.93, 0.36)], [0.04, 0.032, 0.02], SLATE_D, n=6)
        horn((s * 0.16, -0.93, 0.36), (s * 0.1, -0.5, -0.8), 0.1, 0.022, BRASS, segs=3, n=5)
    # legs: 4 pairs
    for i, (y, dy) in enumerate(((-0.34, -0.7), (-0.14, -0.32), (0.08, 0.34), (0.3, 0.74))):
        for s in (-1, 1):
            P("Leg", s)
            hip, knee, foot = V(s * 0.24, y, 0.64), V(s * 0.78, y + dy * 0.45, 1.08), V(s * 1.22, y + dy, 0.02)
            limb([hip, hip.lerp(knee, 0.55), knee, knee.lerp(foot, 0.5), foot], [0.065, 0.055, 0.05, 0.036, 0.018], SLATE_D)
            ring_on(knee, 0.062, 0.015, BRASS, (knee - hip))
            ball(knee + V(0, 0, 0.05), 0.04, BOLT, 1)
            horn(foot, (s * 0.2, dy * 0.3, -1), 0.1, 0.028, IRON, segs=3, n=5)
            ring_on(foot.lerp(knee, 0.3), 0.04, 0.011, BRASS_D, (knee - foot))


def squall_wing(s, base, n, ln, wd, rise, step, mats, y=0.25, name="Wing"):
    P(name, s)
    tube([base, base + V(s * 0.28, 0.04, 0.16), base + V(s * 0.55, 0.08, 0.2)], [0.045, 0.032, 0.02], SLATE_D, n=6)
    for k in range(n):
        a = math.radians(rise + k * step)
        d = V(s * math.cos(a), y, math.sin(a))
        L = ln * (1 - 0.06 * k)
        b0 = base + V(0, 0.012 * k, -0.01 * k)
        blade(b0, d, (0, 0, 1), L, wd, mats[k % len(mats)], th=0.02, curl=(0, 0.06, -0.08))
        crystal(b0 + d.normalized() * L, d, 0.1, 0.022, BOLT, 4)


def harpy():
    P("Body")
    for s in (-1, 1):
        P("Leg", s)
        hip, knee, ank, toe = V(s * 0.13, 0, 0.82), V(s * 0.15, -0.14, 0.55), V(s * 0.15, 0.08, 0.28), V(s * 0.15, -0.1, 0.02)
        limb([hip, knee, ank, toe], [0.07, 0.05, 0.032, 0.03], SLATE_D)
        ball(hip, (0.1, 0.12, 0.14), CREAM, 2, jit=0.01)
        ring_on(ank, 0.05, 0.014, BRASS, (0, 0, 1))
        for k in (-1, 0, 1):
            horn(toe + V(k * 0.035, 0, 0.01), V(k * 0.25, -1, -0.1), 0.14, 0.016, IRON, bend=(0, -0.02, -0.04), segs=3, n=5)
        horn(toe + V(0, 0.01, 0.02), V(0, 1, -0.1), 0.09, 0.014, IRON, segs=3, n=5)
    P("Body")
    ball((0, 0, 1.08), (0.25, 0.2, 0.36), SLATE, 3, jit=0.02)
    ball((0, -0.1, 1.1), (0.2, 0.14, 0.3), CREAM, 3, jit=0.015)
    torus((0, 0, 0.86), 0.2, 0.02, BRASS, n=20, m=5)
    for k in range(7):                                    # hip feather skirt
        a = TAU * k / 7
        blade((math.cos(a) * 0.14, math.sin(a) * 0.12, 0.84), (math.cos(a) * 0.3, math.sin(a) * 0.3, -0.9),
              (-math.sin(a), math.cos(a), 0), 0.3, 0.06, SLATE_L if k % 2 else VIOL, th=0.015)
    for k in range(-2, 3):                                # tail
        blade((0, 0.2, 0.9), (k * 0.14, 1, -0.45), (1, 0, 0), 0.55 - abs(k) * 0.05, 0.06, VIOL if k % 2 else SLATE, th=0.018)
    P("Head")
    ball((0, -0.04, 1.58), 0.17, SLATE, 3)
    horn((0, -0.17, 1.56), (0, -1, -0.25), 0.18, 0.07, BRASS, segs=3, n=6)
    horn((0, -0.16, 1.53), (0, -1, -0.6), 0.13, 0.05, BRASS_D, segs=3, n=6)
    for s in (-1, 1):
        eye((s * 0.1, -0.13, 1.63), 0.06, BOLT, glow=True, slant=0.3)
    for k in range(-2, 3):
        blade((0, 0.05, 1.7), (k * 0.17, 0.45, 0.9), (1, 0, 0), 0.3 - abs(k) * 0.03, 0.05, BOLT_V if k % 2 else VIOL, th=0.014)
    torus((0, -0.02, 1.43), 0.11, 0.02, BRASS, n=14, m=5)
    squall_wing(-1, V(-0.2, 0.06, 1.32), 7, 0.85, 0.12, -10, 14, [SLATE, VIOL, SLATE_L], name="WingU")
    squall_wing(1, V(0.2, 0.06, 1.32), 7, 0.85, 0.12, -10, 14, [SLATE, VIOL, SLATE_L], name="WingU")
    squall_wing(-1, V(-0.18, 0.08, 1.1), 5, 0.52, 0.09, -48, 12, [VIOL_D, SLATE_D], name="WingL")
    squall_wing(1, V(0.18, 0.08, 1.1), 5, 0.52, 0.09, -48, 12, [VIOL_D, SLATE_D], name="WingL")
    P("Body")
    for i in range(4):                                    # squall ring
        torus((0, 0.05, 1.12), 0.92, 0.012, BOLT, normal=(0, 0, 1), n=40, m=4, arc=0.17, start=i * TAU / 4)


def kitsune():
    P("Body")
    limb([(0, -0.28, 0.6), (0, 0.0, 0.62), (0, 0.3, 0.6)], [(0.17, 0.19), (0.2, 0.2), (0.16, 0.17)], SLATE, n=9)
    ball((0, -0.3, 0.56), (0.18, 0.2, 0.2), CREAM, 3, jit=0.01)
    ball((0, 0.28, 0.6), (0.17, 0.2, 0.18), SLATE, 3)
    for i in range(6):                                    # violet back markings
        blade((0, -0.2 + 0.12 * i, 0.78), (0, 0.15, 0.9), (1, 0, 0), 0.16, 0.05, VIOL if i % 2 else BOLT_V, th=0.015)
    limb([(0, -0.3, 0.64), (0, -0.44, 0.78)], [0.12, 0.09], SLATE, n=8)
    P("Head")
    ball((0, -0.52, 0.86), (0.12, 0.14, 0.11), SLATE, 3)
    limb([(0, -0.6, 0.85), (0, -0.84, 0.79)], [0.075, 0.03], CREAM, n=7)
    ball((0, -0.85, 0.79), 0.03, IRON, 1)
    for s in (-1, 1):
        blade((s * 0.07, -0.5, 0.94), (s * 0.25, 0.2, 1), (1, 0, 0), 0.34, 0.09, SLATE, th=0.016)
        blade((s * 0.07, -0.51, 0.95), (s * 0.25, 0.2, 1), (1, 0, 0), 0.25, 0.05, VIOL_D, th=0.012)
        eye((s * 0.075, -0.64, 0.88), 0.05, BOLT, glow=True, slant=0.35)
        ball((s * 0.06, -0.62, 0.8), 0.015, CREAM, 1)
    crystal((0, -0.62, 0.95), (0, -0.3, 1), 0.12, 0.022, BOLT_V, 4)
    P("Body")
    for k in range(9):                                    # cream mane ruff
        a = TAU * k / 9
        blade((math.cos(a) * 0.1, -0.4, 0.74 + math.sin(a) * 0.1), (math.cos(a) * 0.5, -0.4, math.sin(a) * 0.5 - 0.1),
              (0, 1, 0), 0.17, 0.05, CREAM, th=0.012)
    ring_on((0, -0.4, 0.74), 0.13, 0.016, BRASS, (0, -0.5, 0.5))
    ball((0, -0.5, 0.64), 0.035, BRASS, 1)
    blade((0.03, -0.5, 0.62), (0.1, -0.1, -1), (1, 0, 0), 0.16, 0.035, CREAM, th=0.008)
    for fy, hind in ((-0.22, False), (0.24, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.14, fy, 0.52)
            if hind:
                pts = [hip, V(s * 0.15, fy - 0.07, 0.3), V(s * 0.15, fy + 0.08, 0.14), V(s * 0.15, fy - 0.01, 0.04)]
            else:
                pts = [hip, V(s * 0.14, fy, 0.3), V(s * 0.14, fy - 0.01, 0.14), V(s * 0.14, fy - 0.03, 0.04)]
            limb(pts, [0.07, 0.045, 0.032, 0.03], SLATE_D)
            ball(pts[-1] + V(0, -0.03, 0.0), (0.05, 0.075, 0.035), CREAM, 2)
            ring_on(pts[2], 0.04, 0.012, BRASS, (0, 0, 1))
    for i in range(-2, 3):                                # five tails
        P("Tail", 0)
        a = i * 0.36
        d = V(math.sin(a), 0.5, 0.9 * math.cos(a)).normalized()
        base = V(0, 0.34, 0.62)
        L = 0.78 + 0.08 * (2 - abs(i))
        pts = [base + d * L * t + V(0, 0.22 * t * t, -0.05 * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        limb(pts, [0.05, 0.085, 0.095, 0.07, 0.025], SLATE if i % 2 == 0 else VIOL, n=8)
        ball(pts[-1], (0.05, 0.05, 0.07), CREAM, 2)
        ball(pts[-1] + d * 0.12, 0.045, BOLT, 1)
        ring_on(pts[1], 0.09, 0.013, BRASS, d)


def aurochs():
    P("Body")
    limb([(0, -0.45, 0.9), (0, -0.05, 0.92), (0, 0.45, 0.82)], [(0.34, 0.38), (0.4, 0.42), (0.3, 0.34)], SLATE, n=10)
    ball((0, -0.3, 1.18), (0.34, 0.36, 0.28), SLATE_D, 3, jit=0.015)
    ball((0, 0.0, 0.7), (0.36, 0.5, 0.26), SLATE_L, 2)
    for i in range(6):                                    # armour ridge + lightning spikes
        y = -0.45 + 0.18 * i
        blade((0, y, 1.22 - 0.06 * max(0, i - 2)), (0, 0.15, 1), (1, 0, 0), 0.22, 0.09, SLATE_L, th=0.025)
        crystal((0, y + 0.04, 1.36 - 0.07 * max(0, i - 2)), (0, 0, 1), 0.2 + 0.05 * (i % 2), 0.035, BOLT if i % 2 else BOLT_V, 4)
    for s in (-1, 1):
        for k in range(3):                                # chest plates
            blade((s * 0.2, -0.62 + k * 0.07, 0.95 - k * 0.12), (s * 0.6, -0.2, -0.3), (0, 1, 0), 0.34, 0.1, BRASS_D if k % 2 else BRASS, th=0.03)
    limb([(0, -0.5, 1.02), (0, -0.84, 0.95)], [0.27, 0.2], SLATE, n=9)
    P("Head")
    ball((0, -1.0, 0.86), (0.2, 0.28, 0.2), SLATE_D, 3, jit=0.012)
    ball((0, -1.22, 0.78), (0.14, 0.15, 0.12), SLATE, 3)
    torus((0, -1.28, 0.74), 0.06, 0.012, BRASS, normal=(0, 1, 0.2), n=14, m=5)
    for s in (-1, 1):
        horn((s * 0.17, -0.94, 1.0), (s, -0.25, 0.25), 0.72, 0.08, CREAM, bend=(s * 0.1, -0.35, 0.55), segs=7, n=7)
        ring_on((s * 0.26, -0.97, 1.04), 0.085, 0.016, BRASS, (s, -0.25, 0.25))
        ring_on((s * 0.45, -1.03, 1.1), 0.065, 0.014, BOLT, (s, -0.3, 0.3), m=4)
        crystal((s * 0.8, -1.2, 1.5), (s * 0.2, -0.3, 1), 0.15, 0.03, BOLT, 4)
        eye((s * 0.15, -1.1, 0.93), 0.055, BOLT, glow=True, slant=-0.25)
        blade((s * 0.2, -0.88, 0.94), (s * 0.9, 0.2, 0.3), (0, 0, 1), 0.18, 0.07, SLATE_D, th=0.014)
    P("Body")
    for fy, hind in ((-0.4, False), (0.38, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.28, fy, 0.8)
            pts = [hip, V(s * 0.3, fy + (-0.05 if hind else 0.02), 0.46), V(s * 0.3, fy + (0.1 if hind else 0), 0.2), V(s * 0.3, fy, 0.08)]
            limb(pts, [0.15, 0.1, 0.075, 0.095], SLATE_D, n=8)
            ball(pts[-1] + V(0, 0, -0.03), (0.1, 0.13, 0.05), IRON, 2)
            ring_on(pts[2], 0.085, 0.018, BRASS, (0, 0, 1))
            ball(pts[1], (0.11, 0.11, 0.1), SLATE_L, 1)
    P("Tail")
    limb([(0, 0.46, 0.86), (0, 0.62, 0.72), (0, 0.7, 0.42)], [0.06, 0.05, 0.035], SLATE_D, n=6)
    for k in range(4):
        crystal((0, 0.7, 0.42), (math.sin(k * 1.6) * 0.5, 0.35, -1), 0.2, 0.04, BOLT if k % 2 else BOLT_V, 4)
    ball((0, 0.7, 0.4), 0.06, SLATE_L, 1)


def komainu():
    P("Body")
    limb([(0, -0.3, 0.78), (0, 0.05, 0.8), (0, 0.42, 0.72)], [(0.28, 0.3), (0.3, 0.3), (0.24, 0.26)], STONE, n=9)
    ball((0, -0.34, 0.76), (0.29, 0.28, 0.3), STONE, 3, jit=0.015)
    ball((0, 0.4, 0.72), (0.25, 0.25, 0.27), STONE_D, 3, jit=0.015)
    for s in (-1, 1):                                     # glowing rune lines on the flanks
        for j, z in enumerate((0.95, 0.78)):
            limb([(s * 0.3, -0.18, z), (s * 0.34, -0.02, z - 0.05), (s * 0.32, 0.14, z + 0.02), (s * 0.28, 0.3, z - 0.04)],
                 [0.012, 0.014, 0.014, 0.01], BOLT, n=4)
    P("Head")
    for k in range(16):                                   # stone mane
        a = TAU * k / 16
        c = V(math.cos(a) * 0.2, -0.46, 1.05 + math.sin(a) * 0.2)
        horn(c, V(math.cos(a), 0.6, math.sin(a)), 0.3, 0.07, STONE_D if k % 2 else STONE, bend=(-math.sin(a) * 0.14, 0.15, math.cos(a) * 0.14), segs=4, n=5)
    for k in range(10):
        a = TAU * (k + 0.5) / 10
        ball(V(math.cos(a) * 0.3, -0.44, 1.05 + math.sin(a) * 0.3), 0.06, STONE, 1, jit=0.015)
    ball((0, -0.6, 1.03), (0.2, 0.2, 0.19), STONE_L, 3, jit=0.01)
    ball((0, -0.79, 0.97), (0.13, 0.13, 0.1), STONE_L, 3)
    ball((0, -0.74, 0.88), (0.1, 0.1, 0.05), BOLT, 1)                                      # glowing mouth
    for s in (-1, 1):
        horn((s * 0.06, -0.8, 0.9), (s * 0.15, -0.2, -1), 0.12, 0.025, CREAM, segs=3, n=5)
        eye((s * 0.09, -0.74, 1.08), 0.06, BOLT, glow=True, slant=0.4)
        tube([V(s * 0.04, -0.72, 1.14), V(s * 0.11, -0.74, 1.15), V(s * 0.17, -0.7, 1.11)], [0.025, 0.025, 0.015], STONE_D, n=5)
    crystal((0, -0.66, 1.2), (0, -0.2, 1), 0.2, 0.03, BOLT, 4)
    P("Body")
    ring_on((0, -0.42, 0.9), 0.17, 0.028, BRASS_D, (0, -0.4, 0.6))
    ball((0, -0.56, 0.74), 0.05, BRASS, 1)
    for k in range(4):
        blade((0.04 - k * 0.025, -0.5, 0.76), (0.05, -0.15, -1), (1, 0, 0), 0.2 - k * 0.02, 0.04, CREAM, th=0.008, curl=(0.05 * (1 if k % 2 else -1), 0, 0))
    for fy, hind in ((-0.26, False), (0.4, True)):
        for s in (-1, 1):
            P("Leg", s)
            hip = V(s * 0.19, fy, 0.66)
            if hind:
                pts = [hip, V(s * 0.2, fy - 0.1, 0.4), V(s * 0.2, fy + 0.07, 0.17), V(s * 0.2, fy - 0.02, 0.05)]
            else:
                pts = [hip, V(s * 0.2, fy, 0.4), V(s * 0.2, fy - 0.02, 0.2), V(s * 0.2, fy - 0.04, 0.05)]
            limb(pts, [0.12, 0.085, 0.07, 0.075], STONE, n=8)
            ball(pts[-1] + V(0, -0.04, -0.01), (0.08, 0.12, 0.05), STONE_D, 2)
            for k in (-1, 0, 1):
                horn(V(s * 0.2 + k * 0.04, fy - 0.12, 0.03), (k * 0.2, -1, -0.1), 0.06, 0.016, CREAM, segs=2, n=4)
            ring_on(pts[2], 0.07, 0.014, BRASS_D, (0, 0, 1))
    P("Tail")
    limb([(0, 0.46, 0.8), (0, 0.7, 0.98), (0, 0.74, 1.24), (0, 0.55, 1.42)], [0.09, 0.08, 0.07, 0.05], STONE_D, n=8)
    for k in range(8):
        a = TAU * k / 8
        horn(V(0, 0.55, 1.42), V(math.cos(a), -0.1, math.sin(a) * 0.9 + 0.3), 0.22, 0.045, STONE if k % 2 else STONE_D,
             bend=(0, 0, 0.06), segs=3, n=5)
    ball((0, 0.5, 1.5), 0.06, BOLT, 1)
    P("Body")
    torus((0, 0.0, 1.5), 0.55, 0.012, BOLT_V, normal=(0, 0, 1), n=40, m=4, arc=0.35, start=0.5)


def wyrm():
    P("Body")
    N = 26
    pts, rad = [], []
    for i in range(N + 1):
        t = i / N
        ang = -0.6 + t * TAU * 1.55
        Rr = 0.66 - 0.2 * t
        z = 0.12 + 1.15 * t ** 1.35
        pts.append(V(math.cos(ang) * Rr, math.sin(ang) * Rr, z))
        rad.append(0.04 + 0.17 * min(1.0, t * 2.4) * (1 - 0.3 * max(0.0, t - 0.82) / 0.18))
    tube(pts, rad, SLATE, n=10)
    tail_tip = pts[0]
    crystal(tail_tip, (math.cos(-0.6 - 0.3), math.sin(-0.6 - 0.3), 0.3), 0.24, 0.04, BOLT, 4)
    for i in range(2, N, 3):                              # brass segment bands, dorsal fin blades, belly scutes
        p = pts[i]
        d = (pts[i + 1] - pts[i - 1])
        ring_on(p, rad[i] * 1.06, 0.014, BRASS if i % 2 else BRASS_D, d, m=4)
        blade(p + V(0, 0, rad[i] * 0.85), (0, 0, 1), (d.x, d.y, 0), 0.2 + 0.1 * min(1, i / N), 0.07, VIOL if (i // 3) % 2 else BOLT_V, th=0.016)
    for i in range(1, N, 2):
        p = pts[i]
        c = V(-p.x, -p.y, 0).normalized()
        ball(p + c * rad[i] * 0.55 + V(0, 0, -rad[i] * 0.3), (rad[i] * 0.55, rad[i] * 0.55, rad[i] * 0.4), CREAM, 1)
    P("Head")
    top = pts[-1]
    hp = top + V(0, -0.2, 0.3)
    tube([top, top + V(0, -0.06, 0.14), hp], [rad[-1], 0.12, 0.13], SLATE, n=9)
    ball(hp, (0.17, 0.22, 0.14), SLATE_D, 3, jit=0.01)
    horn(hp + V(0, -0.12, -0.01), (0, -1, -0.1), 0.26, 0.1, SLATE, segs=3, n=7)
    horn(hp + V(0, -0.1, -0.08), (0, -1, -0.35), 0.18, 0.07, CREAM, segs=3, n=6)
    for k in range(4):
        horn(hp + V((k - 1.5) * 0.04, -0.3, -0.11), (0, -0.3, -1), 0.08, 0.016, CREAM, segs=2, n=4)
    for s in (-1, 1):
        eye(hp + V(s * 0.11, -0.12, 0.07), 0.065, BOLT, glow=True, slant=0.3)
        horn(hp + V(s * 0.08, 0.1, 0.1), (s * 0.5, 0.8, 0.8), 0.42, 0.045, BRASS, bend=(s * 0.1, 0.25, 0.1), segs=5, n=6)
        tube([hp + V(s * 0.06, -0.26, -0.03), hp + V(s * 0.3, -0.34, -0.1), hp + V(s * 0.55, -0.2, -0.28)], [0.014, 0.011, 0.006], BOLT, n=4)
        for k in range(4):
            blade(hp + V(s * 0.14, 0.08, -0.02 + k * 0.03), (s * 0.9, 0.7, 0.25 - k * 0.3), (0, 0, 1), 0.3 - k * 0.04, 0.07,
                  VIOL if k % 2 else BOLT_V, th=0.014)
    for k in range(5):
        crystal(hp + V((k - 2) * 0.05, 0.12, 0.12 - abs(k - 2) * 0.01), (0, 0.6, 0.8), 0.15, 0.022, BOLT, 4)
    P("Body")
    for i in range(3):                                    # storm rings
        torus((0, 0, 1.35), 0.95 - i * 0.05, 0.012, BOLT, normal=(0, 0, 1), n=40, m=4, arc=0.17, start=i * TAU / 3 + 0.4)


LINE = [
    (spider, "A_Spider", -8.5, 4.0, 18, "CAIRN SPIDER", "Broken Causeway"),
    (harpy, "B_Harpy", -5.1, 4.0, 10, "SQUALL HARPY", "Broken Causeway"),
    (kitsune, "C_Kitsune", -1.7, 4.0, 24, "THUNDER KITSUNE", "Shattered Plaza"),
    (aurochs, "D_Aurochs", 1.7, 4.0, -26, "THUNDERHORN AUROCHS", "Shattered Plaza"),
    (komainu, "E_Komainu", 5.1, 4.0, -22, "STORM KOMAINU", "Eye of the Storm"),
    (wyrm, "F_Wyrm", 8.5, 4.0, -10, "COIL WYRM", "Eye of the Storm"),
]


