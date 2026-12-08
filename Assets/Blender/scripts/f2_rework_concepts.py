"""
Aetherspire Online - FLOOR 2 MONSTERS (Mistfen Marsh), concept lineup in the 2026-12-09 fantasy style of Floor 1
(user: "design the Floor 2 monsters, skip the boss for now"). Scene "F2Rework"; concept stage only: no rig, no export.
The 2026-12-04 f2_*.py set is untouched.
Roster / behaviour = board monster table. Theme: a drowned shrine marsh - mud, reeds, lotus, verdigris and old gold,
turning sickly in the Fungal Bog and ancient at the Sunken Shrine. Glow = EYES ONLY (performance). No skulls.
Units metres, front = -Y, feet at Z = 0. Render -> Assets/Blender/Floor2Rework/.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f2_rework_concepts.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_f1 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
# the geometry kit of the Floor 1 concepts (tube / horn / ball / blade / lathe / torus / membrane / eye), own scene + materials
exec(_f1[:_f1.index("# ------------------------------------------------------------------ slimes")]
     .replace('SCENE = "F1Rework"', 'SCENE = "F2Rework"').replace('"F1R_"', '"F2R_"'))

# ------------------------------------------------------------------ marsh palette
GOLD_OLD = M("goldOld", (0.82, 0.64, 0.28), 0.4, 0.8)
VERD = M("verdigris", (0.24, 0.62, 0.55), 0.55, 0.35)
MUD = M("mud", (0.34, 0.25, 0.17), 0.85)
MUD_D = M("mudDark", (0.20, 0.15, 0.11), 0.9)
STONE = M("stone", (0.52, 0.55, 0.52), 0.9)
STONE_D = M("stoneDark", (0.30, 0.33, 0.33), 0.9)
LILY = M("lily", (0.22, 0.52, 0.30), 0.6)
LILY_L = M("lilyLight", (0.45, 0.72, 0.36), 0.6)
LOTUS = M("lotus", (0.98, 0.62, 0.76), 0.5)
LOTUS_W = M("lotusPale", (1.0, 0.86, 0.90), 0.5)
REED = M("reed", (0.62, 0.62, 0.28), 0.8)
CATTAIL = M("cattail", (0.36, 0.19, 0.10), 0.8)
EYE_AMBER = M("eyeAmber", (1.0, 0.74, 0.16), 0.25, 0, 1.6)
EYE_RED = M("eyeRed", (1.0, 0.22, 0.20), 0.25, 0, 1.8)
EYE_MIST = M("eyeMist", (0.62, 0.98, 1.0), 0.25, 0, 2.0)
EYE_LIME = M("eyeLime", (0.72, 1.0, 0.20), 0.25, 0, 1.7)
MOUTH = M("mouth", (0.45, 0.07, 0.12), 0.6)
TONGUE = M("tongue", (0.90, 0.36, 0.48), 0.4)


def lotus(c, r, open_=0.7):
    c = Vector(c)
    for ring, (n, tilt, ln, mat) in enumerate(((7, 0.45, r * 1.25, LOTUS), (5, open_ + 0.5, r, LOTUS_W))):
        for i in range(n):
            t = TAU * i / n + ring * 0.4
            d = V(math.cos(t), math.sin(t), tilt)
            blade(c, d, d.cross(V(0, 0, 1)), ln, r * 0.4, mat, th=r * 0.12, curl=(0, 0, r * 0.35), belly=0.5)
    ball(c + V(0, 0, r * 0.25), r * 0.28, GOLD_OLD, 1)


def lily_pad(c, r, mat, tilt=(0, 0, 1), notch=0.5):
    c, n = Vector(c), Vector(tilt).normalized()
    a, b = _basis(n)
    verts, faces = [c + n * r * 0.16], []
    steps = 20
    for i in range(steps + 1):
        t = notch / 2 + (TAU - notch) * i / steps
        p = c + (a * math.cos(t) + b * math.sin(t)) * r * (1 + 0.05 * math.sin(i * 2.4))
        verts.append(p)
    faces = [(0, i, i + 1) for i in range(1, steps + 1)]
    obj("lilypad", verts, faces, mat)
    for i in range(1, steps + 1, 3):
        tube([c + n * r * 0.17, verts[i] + n * 0.012], [r * 0.022, r * 0.008], LILY_L, n=4)


def cattail(base, h, lean=(0, 0)):
    base = Vector(base)
    top = base + V(lean[0], lean[1], h)
    tube([base, base.lerp(top, 0.5) + V(lean[0] * -0.2, 0, 0), top], [0.014, 0.011, 0.008], REED, n=5)
    d = (top - base).normalized()
    tube([top - d * h * 0.24, top - d * h * 0.18, top - d * h * 0.06, top - d * h * 0.02],
         [0.012, 0.036, 0.036, 0.01], CATTAIL, n=7)
    blade(base, (lean[0] * 2 + 0.2, lean[1] * 2, 1), (1, 0, -0.2), h * 0.7, 0.022, REED, th=0.008, curl=(0.12, 0, -0.1))


def surf(c, rad, direction, push=1.0):
    """point on an ellipsoid in a direction"""
    d = Vector(direction).normalized()
    k = 1.0 / math.sqrt((d.x / rad[0]) ** 2 + (d.y / rad[1]) ** 2 + (d.z / rad[2]) ** 2)
    return Vector(c) + d * k * push


# ------------------------------------------------------------------ 1 Bogtoad : lotus-crowned elder toad (passive)
def bogtoad():
    skin = M("toadSkin", (0.36, 0.50, 0.22), 0.7)
    dark = M("toadDark", (0.20, 0.31, 0.15), 0.75)
    belly = M("toadBelly", (0.93, 0.83, 0.55), 0.55)
    wart = M("toadWart", (0.86, 0.55, 0.24), 0.45)
    c, rad = V(0, 0.08, 0.60), (0.76, 0.72, 0.50)
    ball(c, rad, skin, 3, jit=0.025)
    ball((0, -0.20, 0.43), (0.60, 0.52, 0.34), belly, 3)
    for k, z in enumerate((0.28, 0.40, 0.52)):                                    # belly folds
        tube([(x, -0.20 - 0.52 * math.sqrt(max(0, 1 - (x / 0.60) ** 2 - ((z - 0.43) / 0.34) ** 2)) - 0.008, z)
              for x in (-0.34, -0.17, 0, 0.17, 0.34)], [0.008, 0.016, 0.018, 0.016, 0.008], MUD, n=5)
    for i in range(22):
        t, u = R.uniform(0, TAU), R.uniform(0.15, 0.85)
        d = V(math.cos(t), math.sin(t) * 0.8 + 0.2, u)
        if d.y < -0.35:
            continue
        s = R.uniform(0.035, 0.075)
        ball(surf(c, rad, d, 0.99), (s, s, s * 0.8), wart if i % 3 == 0 else dark, 1)
    P("Head")
    tube([(-0.52, -0.52, 0.66), (-0.30, -0.70, 0.60), (0, -0.74, 0.58), (0.30, -0.70, 0.60), (0.52, -0.52, 0.66)],
         [0.02, 0.045, 0.052, 0.045, 0.02], MOUTH, n=7)                            # wide mouth
    for s in (-1, 1):
        P("Head")
        ball((s * 0.34, -0.38, 1.04), (0.20, 0.19, 0.19), skin, 2, jit=0.012)       # eye domes
        eye((s * 0.37, -0.555, 1.07), 0.095, EYE_AMBER, (s * 0.3, -1, 0.05), glow=True, slant=0.12)
        blade((s * 0.37, -0.585, 1.07), (0, 0, 1), (1, 0, 0), 0.05, 0.014, INK, th=0.008, belly=0.5)
        blade((s * 0.16, -0.52, 1.16), (s, 0.3, 0.32), (0, 0, 1), 0.54, 0.085, dark, th=0.045, curl=(0, 0.14, 0.05))  # brows
        P("LegB", s)
        ball((s * 0.70, 0.30, 0.36), (0.27, 0.40, 0.30), skin, 2, jit=0.02)
        tube([(s * 0.78, 0.52, 0.30), (s * 0.94, 0.16, 0.12), (s * 0.90, -0.10, 0.07)], [0.15, 0.10, 0.075], dark, n=8)
        for k in (-1, 0, 1):
            toe = V(s * 0.90 + k * 0.17 * 1, -0.34 + abs(k) * 0.07, 0.04)
            tube([(s * 0.90, -0.10, 0.07), toe], [0.055, 0.03], dark, n=6)
            ball(toe, 0.045, wart, 1)
        membrane((s * 0.90, -0.10, 0.05), [(s * 0.73, -0.27, 0.035), (s * 0.90, -0.34, 0.035), (s * 1.07, -0.27, 0.035)], skin, 0.05)
        P("LegF", s)
        tube([(s * 0.46, -0.34, 0.50), (s * 0.64, -0.55, 0.28), (s * 0.55, -0.66, 0.07)], [0.15, 0.095, 0.075], skin, n=8)
        torus((s * 0.575, -0.63, 0.15), 0.098, 0.022, GOLD_OLD, normal=(s * -0.3, -0.25, -0.9), n=18)
        for k in (-1, 0, 1):
            toe = V(s * 0.55 + k * 0.15, -0.86 + abs(k) * 0.05, 0.035)
            tube([(s * 0.55, -0.66, 0.07), toe], [0.05, 0.027], skin, n=6)
            ball(toe, 0.04, wart, 1)
    P("Tongue")
    tube([(0.06, -0.72, 0.55), (0.16, -0.90, 0.46), (0.28, -0.96, 0.27), (0.42, -1.00, 0.22), (0.50, -1.00, 0.30)],
         [(0.09, 0.035), (0.085, 0.032), (0.07, 0.028), (0.06, 0.025), (0.045, 0.022)], TONGUE, n=8)
    P("Back")
    lily_pad((0.02, 0.34, 1.12), 0.62, LILY, (0.05, 0.28, 1))                       # lily saddle with a lotus
    lily_pad((-0.38, 0.56, 1.04), 0.30, LILY_L, (-0.35, 0.4, 1))
    lotus((0.12, 0.40, 1.24), 0.24)
    lotus((-0.40, 0.58, 1.10), 0.11)
    for x, y, h, lx in ((0.38, 0.50, 0.70, 0.08), (0.48, 0.38, 0.52, 0.14), (0.28, 0.62, 0.58, 0.02)):
        cattail((x, y, 0.95), h, (lx, 0.05))
    torus((0, -0.30, 0.88), 0.40, 0.024, GOLD_OLD, normal=(0, -0.55, 1), n=28, arc=0.5, start=3.3)


# ------------------------------------------------------------------ 2 Mire Leech : armoured blood leech
def mire_leech():
    skin = M("leechSkin", (0.24, 0.12, 0.28), 0.18)
    plate = M("leechPlate", (0.12, 0.30, 0.34), 0.3, 0.25)
    under = M("leechUnder", (0.76, 0.24, 0.30), 0.3)
    fin = M("leechFin", (0.88, 0.34, 0.42), 0.45)
    path = [V(0.55, 0.95, 0.07), V(0.10, 0.78, 0.13), V(-0.35, 0.45, 0.20), V(-0.22, 0.05, 0.28), V(0.12, -0.02, 0.50),
            V(0.12, 0.08, 0.84), V(0.02, -0.12, 1.15), V(0, -0.40, 1.26)]
    radii = [0.05, 0.13, 0.23, 0.29, 0.27, 0.245, 0.23, 0.22]
    for part, a, b in (("Tail", 0, 2), ("Body", 2, 4), ("N1", 4, 5), ("N2", 5, 6), ("N3", 6, 7)):   # one piece per joint
        P(part)
        tube(path[a:b + 1], radii[a:b + 1], skin, n=12, jit=0.006)
        if a:
            ball(path[a], radii[a] * 1.0, skin, 2)
    for i in range(2, 7):                                                           # back armour + sail fins
        P({4: "N1", 5: "N2", 6: "N3"}.get(i, "Body"))
        p, r = path[i], radii[i]
        d = (path[i + 1] - path[i - 1]).normalized()
        back = d.cross(V(1, 0, 0))
        if back.length < 0.2:
            back = V(0, 1, 0)
        back.normalize()
        if back.z < 0 and abs(d.z) < 0.7 or back.y < 0 and abs(d.z) >= 0.7:
            back = -back
        ball(p + back * r * 0.62, (r * 0.95, r * 0.95, r * 0.72), plate, 1)
        blade(p + back * r * 1.05, back + d * 0.55, d, 0.30 - abs(i - 4) * 0.03, 0.09, fin, th=0.016, curl=d * 0.1)
        torus(p.lerp(path[i + 1], 0.45), (r + radii[i + 1]) * 0.505, 0.017, under, normal=path[i + 1] - p, n=24)
    P("Tail")
    blade(path[0], (0.9, 0.25, 0.35), (0, 0, 1), 0.42, 0.16, fin, th=0.025, belly=0.55)
    blade(path[0], (0.9, 0.25, -0.12), (0, 0, 1), 0.30, 0.10, plate, th=0.02, belly=0.55)
    P("Head")
    head, f = path[-1], V(0, -1, -0.12).normalized()
    ball(head, (0.27, 0.27, 0.27), skin, 2)
    mouth = head + f * 0.22
    torus(mouth, 0.21, 0.065, under, normal=f, n=28, m=8)                            # round sucker maw
    ball(mouth - f * 0.04, (0.17, 0.08, 0.17), MOUTH, 2)
    a, b = _basis(f)
    for ring, (n, rr, ln) in enumerate(((11, 0.165, 0.11), (7, 0.085, 0.075))):
        for i in range(n):
            t = TAU * i / n + ring * 0.3
            rim = (a * math.cos(t) + b * math.sin(t))
            horn(mouth + rim * rr + f * (0.045 - ring * 0.02), -rim * 0.8 + f * 0.75, ln, 0.024, IVORY)
    for s in (-1, 1):
        for k, (dx, dz, sz) in enumerate(((0.17, 0.15, 0.052), (0.235, 0.055, 0.036), (0.105, 0.225, 0.03))):
            eye(head + V(s * dx, -0.17, dz), sz, EYE_RED, (s * 0.7, -0.6, 0.45), glow=True, slant=0.2)
        for k in range(3):                                                          # head frill
            ang = math.radians(48 - k * 34)
            d = V(s * math.cos(ang), 0.55, math.sin(ang))
            blade(head + V(s * 0.18, 0.06, 0), d, (0, 1, 0), 0.46 - k * 0.07, 0.085, fin, th=0.015, curl=(0, 0.14, 0))
            tube([head + V(s * 0.18, 0.06, 0), head + V(s * 0.18, 0.06, 0) + d.normalized() * (0.46 - k * 0.07)],
                 [0.026, 0.007], plate, n=5)
        horn(head + V(s * 0.08, -0.02, 0.23), (s * 0.35, 0.35, 1), 0.28, 0.045, plate, bend=(0, 0.14, -0.02))
    torus(head + V(0, 0.14, 0), 0.258, 0.026, GOLD_OLD, normal=(0, 1, 0.12), n=28)
    P("Ground")
    for x, y, r in ((0.55, 0.30, 0.07), (-0.55, 0.85, 0.05), (0.35, -0.30, 0.045)):  # bubbling mud at the base
        ball((x, y, 0.02), (r, r, r * 0.6), MUD, 2)


# ------------------------------------------------------------------ 3 Mistwisp : drowned lantern spirit (ranged, wind)
def mistwisp():
    robe = M("wispRobe", (0.34, 0.45, 0.66), 0.6)
    robe_d = M("wispRobeDark", (0.17, 0.22, 0.40), 0.7)
    mist = M("wispMist", (0.74, 0.90, 0.96), 0.4, 0, 0.12, 0.55)
    wood = M("wispWood", (0.46, 0.38, 0.32), 0.85)
    lathe([(0.04, 0.34), (0.20, 0.54), (0.24, 0.82), (0.20, 1.05), (0.25, 1.20), (0.16, 1.32)], robe_d, n=14, name="robe")
    for i in range(11):                                                             # torn robe tails
        t = TAU * i / 11
        d = V(math.cos(t), math.sin(t), 0)
        top = V(0, 0, 1.12) + d * 0.18
        blade(top, d * 0.32 + V(0, 0, -1), d.cross(V(0, 0, 1)), 0.72 + (i % 3) * 0.13, 0.12,
              robe if i % 2 else robe_d, th=0.022, curl=d * 0.14 + V(0, 0.10, 0), belly=0.35)
    tube([(0, 0.02, 0.45), (0.08, 0.14, 0.26), (-0.06, 0.30, 0.16), (0.04, 0.48, 0.20)], [0.10, 0.07, 0.035, 0.006], mist, n=8)
    P("Head")
    ball((0, 0.03, 1.52), (0.25, 0.25, 0.27), robe, 2)                              # hood
    ball((0, -0.12, 1.49), (0.17, 0.13, 0.19), INK, 2)
    blade((0, 0.02, 1.76), (0, 0.75, 0.65), (1, 0, 0), 0.46, 0.14, robe, th=0.05, curl=(0, 0.06, -0.24))
    for s in (-1, 1):
        eye((s * 0.07, -0.255, 1.52), 0.045, EYE_MIST, (s * 0.2, -1, 0), glow=True, slant=0.36)
        blade((s * 0.20, -0.12, 1.62), (s * 0.2, -0.1, -1), (0, 1, 0), 0.38, 0.07, robe, th=0.025)
        b = V(s * 0.17, 0.05, 1.72)                                                 # willow antlers
        m1 = b + V(s * 0.24, 0.02, 0.24)
        tube([b, m1, m1 + V(s * 0.12, 0.05, 0.30)], [0.04, 0.026, 0.008], wood, n=6)
        tube([m1, m1 + V(s * 0.26, 0, 0.06)], [0.022, 0.006], wood, n=5)
        for p in (m1 + V(s * 0.26, 0, 0.06), m1 + V(s * 0.12, 0.05, 0.30), m1 + V(s * 0.07, 0.03, 0.14)):
            for k in range(3):
                blade(p, (s * (0.15 + k * 0.2), 0.1, -1 + k * 0.12), (1, 0, 0.2), 0.20 - k * 0.03, 0.028, LILY_L, th=0.006)
    P("Body")
    torus((0, 0, 1.24), 0.23, 0.03, GOLD_OLD, normal=(0, -0.2, 1), n=26)
    for i in range(5):
        t = -2.4 + i * 0.4
        p = V(math.cos(t) * 0.23, math.sin(t) * 0.23, 1.21 + math.sin(t) * 0.045)
        tube([p, p + V(0, -0.02, -0.14)], [0.006, 0.006], GOLD_OLD, n=4)
        ball(p + V(0, -0.025, -0.17), 0.028, VERD, 1)
    for s in (-1, 1):                                                               # floating driftwood hands
        P("Arm", s)
        h = V(s * 0.50, -0.30, 1.02)
        tube([(s * 0.24, 0, 1.18), (s * 0.44, -0.04, 1.00), h], [0.09, 0.06, 0.012], robe, n=8)
        ball(h, 0.07, wood, 1)
        for k in range(3):
            d = V(-s * 0.25 + (k - 1) * 0.5 * s, -0.8, 0.35 - k * 0.2)
            horn(h, d, 0.22, 0.028, wood, bend=(0, 0, 0.09))
        torus(h + V(s * -0.01, 0.07, 0.0), 0.085, 0.014, GOLD_OLD, normal=(s * 0.2, 1, 0), n=16)
    P("Lantern")
    lc = V(0, -0.52, 0.98)                                                          # shrine lantern it conjures with
    lathe([(0.07, -0.13), (0.12, -0.08), (0.13, 0.05), (0.08, 0.10)], mist, c=lc, n=8, name="lampGlass")
    ball(lc, 0.055, EYE_MIST, 1)
    for z, r in ((-0.13, 0.085), (0.10, 0.10)):
        torus(lc + V(0, 0, z), r, 0.022, GOLD_OLD, normal=(0, 0, 1), n=8)
    for k in range(4):
        t = TAU * k / 4 + 0.4
        tube([lc + V(math.cos(t) * 0.085, math.sin(t) * 0.085, -0.13), lc + V(math.cos(t) * 0.14, math.sin(t) * 0.14, -0.02),
              lc + V(math.cos(t) * 0.09, math.sin(t) * 0.09, 0.10)], [0.012, 0.012, 0.012], GOLD_OLD, n=4)
    lathe([(0.16, 0.10), (0.07, 0.19), (0.012, 0.27)], VERD, c=lc, n=8, name="lampRoof")
    P("Motes")                                                                      # leaves circling in its wind
    for i in range(9):
        t = TAU * i / 9
        p = V(math.cos(t) * 0.66, math.sin(t) * 0.66, 0.72 + 0.34 * math.sin(t * 2 + 0.6) + i * 0.035)
        d = V(-math.sin(t), math.cos(t), 0.25)
        blade(p, d, (0, 0, 1), 0.17, 0.045, LILY_L if i % 2 else REED, th=0.008, curl=(0, 0, 0.04))


# ------------------------------------------------------------------ 4 Swamp Lurker : ruin-backed crocodile
def swamp_lurker():
    hide = M("crocHide", (0.27, 0.38, 0.25), 0.7)
    scute = M("crocScute", (0.15, 0.23, 0.19), 0.6)
    belly = M("crocBelly", (0.80, 0.72, 0.46), 0.6)
    tube([(0, 0.78, 0.34), (0, 0.42, 0.44), (0, -0.02, 0.45), (0, -0.40, 0.42), (0, -0.62, 0.44)],
         [(0.20, 0.17), (0.38, 0.26), (0.43, 0.29), (0.35, 0.25), (0.25, 0.20)], hide, n=13, jit=0.012)
    tube([(0, 0.72, 0.23), (0, 0.20, 0.23), (0, -0.30, 0.23), (0, -0.62, 0.30)],
         [(0.13, 0.08), (0.31, 0.12), (0.27, 0.11), (0.17, 0.08)], belly, n=11)
    for s in (-1, 1):
        for k, y in enumerate((-0.40, -0.14, 0.12, 0.38, 0.62)):                     # side scutes
            blade((s * (0.36 - abs(k - 2) * 0.035), y, 0.52), (s * 0.7, 0.55, 0.55), (0, 1, -0.2), 0.20, 0.08, scute, th=0.04)
        for tag, y, bend in (("LegF", -0.38, -0.10), ("LegB", 0.45, 0.08)):
            P(tag, s)
            tube([(s * 0.30, y, 0.40), (s * 0.60, y + bend, 0.26), (s * 0.64, y - 0.06, 0.07)], [0.17, 0.105, 0.085], hide, n=8)
            ball((s * 0.64, y - 0.10, 0.06), (0.12, 0.14, 0.065), hide, 2)
            for k in (-1, 0, 1):
                horn((s * 0.64 + k * 0.075, y - 0.20, 0.055), (k * 0.35, -1, -0.15), 0.12, 0.03, IVORY, bend=(0, 0, -0.03))
        P("Body")
    torus((s * 0.0, -0.55, 0.43), 0.255, 0.035, GOLD_OLD, normal=(0, 1, 0.05), n=28)
    P("Head")
    tube([(0, -0.58, 0.55), (0, -0.82, 0.60), (0, -1.12, 0.55), (0, -1.50, 0.50), (0, -1.66, 0.52)],
         [(0.24, 0.17), (0.25, 0.15), (0.15, 0.085), (0.11, 0.065), (0.13, 0.075)], hide, n=11, jit=0.006)
    for s in (-1, 1):
        ball((s * 0.15, -0.86, 0.71), (0.09, 0.12, 0.09), hide, 2)
        eye((s * 0.205, -0.92, 0.735), 0.055, EYE_AMBER, (s * 0.8, -0.6, 0.15), glow=True, slant=0.25)
        blade((s * 0.12, -0.98, 0.79), (s * 0.35, 0.9, 0.28), (1, 0, 0), 0.32, 0.055, scute, th=0.035)
        ball((s * 0.06, -1.64, 0.59), 0.035, scute, 1)
        for k, y in enumerate((-0.98, -1.12, -1.26, -1.40, -1.55, -1.66)):
            x = s * (0.19 - k * 0.022 if k < 4 else 0.10)
            horn((x, y, 0.485), (s * 0.25, 0, -1), 0.10 if k % 2 == 0 else 0.065, 0.024, IVORY)
        for k in range(3):
            blade((s * 0.22, -0.70 + k * 0.02, 0.58 - k * 0.07), (s * 0.6, 0.8, 0.15 - k * 0.2), (0, 0, 1), 0.26, 0.05,
                  scute, th=0.02)
    P("Jaw")
    tube([(0, -0.62, 0.34), (0, -0.92, 0.27), (0, -1.28, 0.25), (0, -1.56, 0.27)],
         [(0.20, 0.09), (0.19, 0.065), (0.12, 0.045), (0.09, 0.045)], hide, n=10)
    tube([(0, -0.70, 0.39), (0, -1.10, 0.325), (0, -1.45, 0.315)], [(0.13, 0.025), (0.10, 0.022), (0.05, 0.018)], MOUTH, n=8)
    for s in (-1, 1):
        for k, y in enumerate((-1.04, -1.20, -1.36, -1.52)):
            horn((s * (0.14 - k * 0.022), y, 0.30), (s * 0.2, 0, 1), 0.075 if k % 2 == 0 else 0.055, 0.020, IVORY)
    P("Tail")
    tail = [V(0, 0.74, 0.35), V(0.16, 1.12, 0.28), V(0.45, 1.40, 0.24), V(0.82, 1.48, 0.28), V(1.10, 1.34, 0.42)]
    tube(tail, [(0.21, 0.18), (0.15, 0.14), (0.10, 0.105), (0.065, 0.075), (0.025, 0.035)], hide, n=10)
    for i in range(1, 4):
        blade(tail[i] + V(0, 0, 0.07), (0.25, 0.3, 1), tail[i + 1] - tail[i - 1], 0.26 - i * 0.03, 0.09, scute, th=0.03)
    blade(tail[-1], (0.45, -0.35, 0.80), (1, 0, -0.4), 0.38, 0.14, scute, th=0.035, belly=0.3)
    torus(tail[2], 0.115, 0.025, GOLD_OLD, normal=tail[3] - tail[1], n=20)
    P("Back")                                                                       # a piece of the shrine it dragged up
    for x, y, h, r in ((-0.16, -0.14, 0.52, 0.085), (0.18, 0.04, 0.36, 0.08), (-0.10, 0.34, 0.24, 0.075)):
        lathe([(r * 1.35, 0.0), (r * 1.35, 0.05), (r, 0.07), (r * 0.9, h), (r * 1.2, h + 0.03), (r * 1.2, h + 0.08)],
              STONE, c=(x, y, 0.68), n=8, jit=0.006, name="pillar")
        torus((x, y, 0.68 + h * 0.62), r * 0.98, 0.016, VERD, normal=(0, 0, 1), n=16)
    tube([(-0.30, -0.14, 1.30), (0.02, -0.07, 1.36), (0.20, -0.02, 1.28)], [(0.05, 0.045), (0.055, 0.05), (0.045, 0.04)], STONE_D, n=4)
    for i in range(14):
        ball((R.uniform(-0.30, 0.30), R.uniform(-0.35, 0.55), R.uniform(0.66, 0.74)),
             (R.uniform(0.08, 0.16), R.uniform(0.08, 0.16), R.uniform(0.04, 0.07)), MOSS if i % 3 else LILY, 1, jit=0.01)
    for x, y, z in ((-0.24, -0.20, 1.22), (0.20, 0.0, 1.06)):
        for k in range(3):
            tube([(x + k * 0.04, y, z), (x + k * 0.07, y - 0.04, z - 0.22 - k * 0.07)], [0.012, 0.004], LILY, n=4)
    lotus((0.20, 0.36, 0.78), 0.13)
    cattail((0.04, 0.50, 0.68), 0.60, (0.10, 0.12))
    cattail((-0.24, 0.42, 0.68), 0.46, (-0.08, 0.10))


# ------------------------------------------------------------------ 5 Bloatcap : swollen poison bomb (explodes)
def bloatcap():
    flesh = M("bloatFlesh", (0.72, 0.74, 0.28), 0.5)
    sac = M("bloatSac", (0.86, 0.96, 0.30), 0.15, 0, 0.08, 0.9)
    cap = M("bloatCap", (0.40, 0.16, 0.34), 0.6)
    spot = M("bloatSpot", (0.88, 0.80, 0.52), 0.6)
    vein = M("bloatVein", (0.52, 0.22, 0.44), 0.5)
    c, rad = V(0, 0.02, 0.74), (0.64, 0.58, 0.56)
    ball(c, rad, flesh, 3, jit=0.03)
    for d, s in (((-0.9, -0.2, 0.4), 0.23), ((0.95, 0.0, 0.15), 0.27), ((-0.6, 0.6, -0.1), 0.20), ((0.45, 0.7, 0.6), 0.25),
                 ((-0.85, -0.35, -0.3), 0.13), ((0.75, -0.55, 0.55), 0.14), ((0.0, 0.95, 0.0), 0.18)):
        p = surf(c, rad, d, 0.96)
        ball(p, s, sac, 2, jit=0.012)
        torus(surf(c, rad, d, 0.99), s * 0.92, 0.024, vein, normal=Vector(d), n=20)
        out = Vector(d).normalized()
        ball(p + out * s * 0.86, s * 0.20, vein, 1)
    for k, t in enumerate((-2.4, -1.9, -0.9, -0.5)):                                 # veins creeping over the belly
        pts = [surf(c, rad, (math.cos(t + i * 0.1 * (k % 2 * 2 - 1)), math.sin(t), -0.7 + i * 0.4), 1.012) for i in range(4)]
        tube(pts, [0.024, 0.018, 0.012, 0.005], vein, n=5)
    P("Head")
    for s in (-1, 1):
        p = surf(c, rad, (s * 0.38, -1, 0.34), 1.015)
        eye(p, 0.082 if s < 0 else 0.064, EYE_LIME, (s * 0.3, -1, 0.25), glow=True, slant=0.40)
        a, b = surf(c, rad, (s * 0.62, -1, 0.60), 1.04), surf(c, rad, (s * 0.14, -1, 0.40), 1.05)
        tube([a, b], [0.026, 0.042], vein, n=6)
    mouth = [surf(c, rad, (x, -1, z), 1.012) for x, z in ((-0.55, 0.02), (-0.30, -0.14), (0, -0.19), (0.30, -0.14), (0.55, 0.02))]
    tube(mouth, [0.02, 0.055, 0.062, 0.055, 0.02], MOUTH, n=7)
    for i, (x, z, up) in enumerate(((-0.36, -0.09, -1), (-0.16, -0.14, -1), (0.12, -0.14, -1), (0.34, -0.09, -1),
                                    (-0.26, -0.18, 1), (0.02, -0.22, 1), (0.25, -0.18, 1))):
        horn(surf(c, rad, (x, -1, z), 1.05), (0, -0.3, up), 0.10, 0.032, IVORY)
    P("Cap")                                                                        # far-too-small cracked cap
    lathe([(0.44, 0.0), (0.46, 0.05), (0.38, 0.17), (0.22, 0.27), (0.05, 0.31)], cap, c=(0.06, 0.06, 1.22), n=16,
          jit=0.012, wave=0.10, waven=5, name="cap")
    lathe([(0.20, -0.02), (0.40, 0.0)], spot, c=(0.06, 0.06, 1.21), n=16, name="gills", cap=False)
    for x, y, z, r in ((-0.20, -0.16, 1.43, 0.075), (0.28, -0.10, 1.42, 0.06), (0.10, 0.26, 1.45, 0.07), (0.02, -0.02, 1.53, 0.055)):
        ball((x, y, z), (r, r, r * 0.5), spot, 1)
    for x, y, h, lean in ((-0.20, 0.16, 0.34, -0.12), (0.30, 0.14, 0.24, 0.14), (0.10, -0.06, 0.18, 0.02)):   # chimney shrooms
        base, top = V(x, y, 1.40), V(x + lean, y, 1.40 + h)
        tube([base, top], [0.055, 0.04], spot, n=8)
        torus(top, 0.052, 0.022, cap, normal=top - base, n=14)
        ball(top, (0.032, 0.032, 0.012), INK, 1)
    P("Body")
    torus((0, 0.02, 0.42), 0.545, 0.034, MUD_D, normal=(0.05, -0.1, 1), n=36)        # rope belt it has burst out of
    for t in (-2.3, -1.9, -1.2):
        p = V(math.cos(t) * 0.55, math.sin(t) * 0.55 + 0.02, 0.41)
        tube([p, p + V(0, -0.05, -0.17)], [0.026, 0.012], MUD, n=5)
        torus(p, 0.04, 0.014, GOLD_OLD, normal=(math.cos(t), math.sin(t), 0), n=12)
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.54, -0.20, 0.66), (s * 0.80, -0.36, 0.50), (s * 0.76, -0.52, 0.34)], [0.12, 0.08, 0.10], flesh, n=8)
        for k in (-1, 0, 1):
            horn((s * 0.76 + k * 0.055, -0.58, 0.30), (k * 0.3, -0.6, -0.8), 0.12, 0.028, vein)
        P("Leg", s)
        tube([(s * 0.28, 0, 0.30), (s * 0.34, -0.06, 0.10)], [0.15, 0.13], flesh, n=9)
        ball((s * 0.35, -0.12, 0.07), (0.17, 0.21, 0.08), vein, 2, jit=0.01)


# ------------------------------------------------------------------ 6 Marsh Stalker : heron lancer
def marsh_stalker():
    plume = M("heronBlue", (0.34, 0.44, 0.62), 0.75)
    dark = M("heronDark", (0.16, 0.20, 0.34), 0.7)
    pale = M("heronPale", (0.86, 0.88, 0.90), 0.75)
    leg = M("heronLeg", (0.80, 0.62, 0.24), 0.55)
    tip = M("heronTip", (0.78, 0.24, 0.26), 0.6)
    tube([(0, 0.46, 1.16), (0, 0.22, 1.25), (0, -0.04, 1.33), (0, -0.20, 1.42)],
         [(0.07, 0.08), (0.23, 0.21), (0.24, 0.24), (0.13, 0.15)], plume, n=12, jit=0.008)
    ball((0, -0.12, 1.27), (0.19, 0.20, 0.19), pale, 2)
    for k in range(7):                                                              # chest plumes
        x = (k - 3) * 0.052
        blade((x, -0.27 + abs(x) * 0.3, 1.30), (x * 0.6, -0.15, -1), (1, 0, 0), 0.34 - abs(x) * 0.7, 0.036, pale, th=0.012)
    for i in range(9):                                                              # tail fan
        x = (i - 4) * 0.045
        blade((x * 0.5, 0.40, 1.18), (x * 2.0, 1, -0.35 - abs(x) * 0.5), (1, 0, 0), 0.62 - abs(x) * 1.0, 0.055,
              dark if i % 2 else plume, th=0.014, curl=(0, 0.04, -0.14))
    for s in (-1, 1):
        P("Wing", s)
        root = V(s * 0.22, -0.06, 1.42)
        for i in range(8):                                                          # folded blade wings, raised a little
            t = i / 7
            base = root + V(s * 0.03 * t, 0.30 * t, -0.04 * t)
            blade(base, (s * (0.28 + 0.1 * t), 0.80, -0.10 - 0.50 * t), (0, 0.3, 1), 0.78 - t * 0.30, 0.065,
                  plume if i % 3 else dark, th=0.016, curl=(0, 0.05, -0.08), belly=0.45)
        blade(root + V(s * 0.02, 0.0, 0.04), (s * 0.4, 0.9, 0.12), (0, 0, 1), 0.60, 0.04, tip, th=0.012)
        ball(root, (0.09, 0.12, 0.09), GOLD_OLD, 1)
        P("Leg", s)
        hip, knee, ankle = V(s * 0.13, 0.08, 1.12), V(s * 0.17, 0.30, 0.66), V(s * 0.18, -0.02, 0.08)
        tube([hip, hip.lerp(knee, 0.55)], [0.11, 0.055], plume, n=8)
        tube([hip.lerp(knee, 0.5), knee, ankle], [0.034, 0.042, 0.028], leg, n=7)
        tube([knee.lerp(ankle, 0.25), knee.lerp(ankle, 0.62)], [0.052, 0.045], VERD, n=8)     # greave
        torus(knee, 0.052, 0.018, GOLD_OLD, normal=(0, 0.3, 1), n=14)
        horn(knee + V(0, 0.03, 0), (0, 1, 0.5), 0.14, 0.028, VERD)
        for ang, ln in ((-0.5, 0.28), (0.0, 0.34), (0.5, 0.28), (math.pi, 0.18)):
            d = V(math.sin(ang), -math.cos(ang), 0)
            end = ankle + d * ln + V(0, 0, -0.055)
            tube([ankle, ankle + d * ln * 0.5 + V(0, 0, -0.025), end], [0.028, 0.02, 0.012], leg, n=5)
            horn(end, d + V(0, 0, -0.3), 0.07, 0.014, INK)
    P("Neck")
    neck = [V(0, -0.14, 1.42), V(0, -0.36, 1.60), V(0, -0.28, 1.85), V(0, -0.14, 2.04), V(0, -0.30, 2.22)]
    tube(neck, [0.12, 0.075, 0.062, 0.062, 0.085], pale, n=10)
    torus(neck[1].lerp(neck[2], 0.2), 0.082, 0.022, GOLD_OLD, normal=neck[2] - neck[1], n=18)
    torus(neck[2].lerp(neck[3], 0.5), 0.07, 0.016, GOLD_OLD, normal=neck[3] - neck[2], n=16)
    for k in range(4):
        p = neck[1].lerp(neck[3], k / 3)
        blade(p + V(0, 0.05, 0), (0, 0.9, -0.35), (1, 0, 0), 0.20, 0.035, plume, th=0.01)
    P("Head")
    head = V(0, -0.34, 2.24)
    ball(head, (0.11, 0.15, 0.11), pale, 2)
    blade(head + V(0, 0.05, 0.075), (0, -1, -0.12), (1, 0, 0), 0.26, 0.085, dark, th=0.04)        # mask
    for s in (-1, 1):
        eye(head + V(s * 0.092, -0.07, 0.02), 0.042, EYE_RED, (s * 0.9, -0.5, 0), glow=True, slant=0.35)
        blade(head + V(s * 0.07, -0.02, 0.06), (s * 0.25, 1, 0.22), (0, 0, 1), 0.52, 0.035, dark, th=0.012, curl=(0, 0.1, -0.1))
    for i, (z, ln) in enumerate(((0.10, 0.56), (0.07, 0.44), (0.03, 0.34))):
        blade(head + V(0, 0.08, z), (0, 1, 0.55 - i * 0.2), (1, 0, 0), ln, 0.032, tip if i == 0 else plume, th=0.01,
              curl=(0, 0.08, -0.14))
    P("Beak")
    horn(head + V(0, -0.12, 0.0), (0, -1, -0.26), 0.66, 0.062, leg, segs=6, n=5)
    horn(head + V(0, -0.12, -0.05), (0, -1, -0.20), 0.46, 0.036, MUD, segs=5, n=5)
    tube([head + V(0, -0.14, 0.005), head + V(0, -0.30, -0.037)], [0.064, 0.052], GOLD_OLD, n=6)
    horn(head + V(0, -0.46, -0.075), (0, -1, -0.28), 0.36, 0.030, STEEL, n=4)                     # steel-tipped lance beak
    P("Ground")
    for x, y, h in ((-0.55, 0.35, 0.72), (-0.46, 0.48, 0.55), (0.52, 0.42, 0.62)):                 # reeds it hides in
        cattail((x, y, 0), h, (x * 0.12, 0.04))


# ------------------------------------------------------------------ 7 Bog Golem : mangrove-root colossus with a shrine heart
def bog_golem():
    root = M("golemRoot", (0.40, 0.28, 0.18), 0.85)
    root_d = M("golemRootDark", (0.24, 0.16, 0.11), 0.9)
    for a, b, r in (((0, 0.05, 1.02), (0, 0.10, 1.70), 0.46),):
        ball((0, 0.10, 1.55), (0.66, 0.50, 0.56), MUD, 3, jit=0.05)                 # mud torso
        ball((0, 0.06, 1.02), (0.38, 0.32, 0.30), MUD_D, 2, jit=0.035)
    for k in range(9):                                                              # roots wound round the torso
        t0 = TAU * k / 9
        pts = []
        for i in range(6):
            t = t0 + i * 0.52
            z = 0.88 + i * 0.25
            r = 0.40 + 0.28 * math.sin(math.pi * min(1, i / 4.4))
            pts.append(V(math.cos(t) * r, math.sin(t) * r * 0.76 + 0.10, z))
        tube(pts, [0.05, 0.065, 0.058, 0.048, 0.034, 0.012], root if k % 2 else root_d, n=6)
    P("Head")
    ball((0, -0.34, 2.04), (0.28, 0.24, 0.24), MUD, 2, jit=0.025)
    lathe([(0.02, -0.17), (0.13, -0.10), (0.18, 0.04), (0.16, 0.14), (0.04, 0.19)], STONE, c=(0, -0.53, 2.03), n=8,
          sq=(1.0, 0.38), name="mask")                                              # old stone mask
    for s in (-1, 1):
        eye((s * 0.075, -0.612, 2.075), 0.048, EYE_LIME, (s * 0.15, -1, 0), glow=True, slant=0.30)
        tube([(s * 0.17, -0.58, 2.16), (s * 0.02, -0.635, 2.115)], [0.022, 0.034], STONE_D, n=5)
        tube([(s * 0.18, -0.34, 2.20), (s * 0.42, -0.30, 2.44), (s * 0.46, -0.22, 2.74)], [0.07, 0.045, 0.014], root_d, n=7)
        tube([(s * 0.40, -0.30, 2.43), (s * 0.66, -0.34, 2.54)], [0.034, 0.008], root_d, n=5)
    tube([(0, -0.615, 1.99), (0, -0.625, 1.87)], [0.026, 0.012], STONE_D, n=5)
    blade((0, -0.55, 2.18), (0, -0.1, 1), (1, 0, 0), 0.19, 0.055, GOLD_OLD, th=0.022, belly=0.3)
    P("Heart")                                                                      # shrine sunk into its chest
    hc = V(0, -0.40, 1.50)
    for s in (-1, 1):
        tube([hc + V(s * 0.19, 0, -0.24), hc + V(s * 0.17, 0, 0.18)], [0.045, 0.04], STONE, n=6)
    tube([hc + V(-0.31, -0.01, 0.22), hc + V(0, -0.02, 0.28), hc + V(0.31, -0.01, 0.22)], [0.036, 0.055, 0.036], VERD, n=4)
    tube([hc + V(-0.23, 0, 0.12), hc + V(0.23, 0, 0.12)], [0.028, 0.028], VERD, n=4)
    tube([hc + V(-0.25, 0, -0.26), hc + V(0.25, 0, -0.26)], [0.05, 0.05], STONE_D, n=4)
    ball(hc + V(0, 0.04, -0.08), (0.15, 0.08, 0.18), INK, 2)
    crystal(hc + V(0, -0.06, -0.20), (0, 0, 1), 0.28, 0.07, EYE_LIME, 6)
    for s in (-1, 1):
        P("Arm", s)
        sh, el, hand = V(s * 0.74, 0.06, 1.84), V(s * 1.10, -0.06, 1.18), V(s * 1.12, -0.34, 0.50)
        ball(sh, (0.34, 0.32, 0.30), MUD, 2, jit=0.035)
        tube([sh, el, hand], [0.19, 0.15, 0.22], MUD_D, n=10, jit=0.02)
        for k in range(4):
            t = TAU * k / 4 + 0.6
            off = V(math.cos(t) * 0.17, math.sin(t) * 0.17, 0)
            tube([sh + off * 1.2, el + off.cross(V(0, 0, 1)) * 0.9, hand + off * 1.25], [0.05, 0.045, 0.034], root, n=6)
        ball(hand, (0.27, 0.27, 0.23), MUD, 2, jit=0.03)
        for k in (-1, 0, 1):
            f0 = hand + V(k * 0.14, -0.16, -0.04)
            tube([f0, f0 + V(k * 0.04, -0.12, -0.20), f0 + V(k * 0.06, -0.12, -0.42)], [0.085, 0.06, 0.022], root_d, n=7)
        torus(el.lerp(hand, 0.55), 0.235, 0.035, GOLD_OLD, normal=hand - el, n=24)
        ball(sh + V(s * 0.02, 0.02, 0.24), (0.30, 0.28, 0.12), MOSS, 2, jit=0.03)
        for k in range(3):
            p = sh + V(s * (0.06 + k * 0.09), 0.06 - k * 0.06, 0.34 - k * 0.04)
            tube([p, p + V(s * 0.02, 0, 0.14 - k * 0.025)], [0.028, 0.02], LOTUS_W, n=6)
            lathe([(0.10 - k * 0.018, 0.0), (0.06, 0.055), (0.01, 0.08)], M("golemShroom", (0.62, 0.30, 0.20), 0.6),
                  c=p + V(s * 0.02, 0, 0.12 - k * 0.025), n=10, name="shroom")
        for k in range(4):
            p = sh + V(s * (k - 1.5) * 0.12, -0.24, -0.02)
            tube([p, p + V(0, -0.05, -0.25 - (k % 2) * 0.14)], [0.018, 0.005], LILY, n=4)
        P("Leg", s)
        tube([(s * 0.26, 0.08, 0.98), (s * 0.46, 0.02, 0.58), (s * 0.48, 0.0, 0.18)], [0.21, 0.17, 0.20], MUD_D, n=9, jit=0.02)
        ball((s * 0.47, -0.04, 0.55), (0.20, 0.20, 0.17), STONE, 1, jit=0.02)
        for k in range(5):                                                          # root feet spreading into the mud
            t = -math.pi / 2 + (k - 2) * 0.75 + (s > 0) * 0.15
            end = V(s * 0.48 + math.cos(t) * 0.46, math.sin(t) * 0.46, 0.025)
            tube([(s * 0.48, 0.0, 0.34), V(s * 0.48 + math.cos(t) * 0.24, math.sin(t) * 0.24, 0.17), end],
                 [0.09, 0.062, 0.014], root_d, n=6)
    P("Back")
    for x, y, z, h in ((-0.30, 0.46, 1.90, 0.62), (0.34, 0.50, 1.78, 0.48), (0.04, 0.56, 1.96, 0.40)):
        cattail((x, y, z), h, (x * 0.35, 0.22))
    lily_pad((0.0, 0.30, 2.13), 0.36, LILY, (0, 0.2, 1))
    lotus((-0.12, 0.30, 2.20), 0.13)


# ------------------------------------------------------------------ 8 Voltgill Eel : storm eel guardian (ranged line)
def voltgill_eel():
    skin = M("eelSkin", (0.13, 0.12, 0.22), 0.2)
    under = M("eelBelly", (0.50, 0.46, 0.66), 0.35)
    stripe = M("eelStripe", (1.0, 0.84, 0.16), 0.3)
    fin = M("eelFin", (0.68, 0.36, 0.98), 0.35, 0, 0.12, 0.88)
    path = [V(0.95, 0.55, 0.10), V(0.35, 0.82, 0.14), V(-0.40, 0.55, 0.18), V(-0.55, 0.0, 0.24), V(-0.10, -0.28, 0.34),
            V(0.32, 0.0, 0.62), V(0.20, 0.30, 1.02), V(-0.04, 0.16, 1.42), V(0, -0.18, 1.62), V(0, -0.44, 1.60)]
    radii = [0.045, 0.11, 0.17, 0.215, 0.23, 0.22, 0.20, 0.175, 0.155, 0.165]
    seg = lambda i: "Tail" if i < 2 else "Body" if i < 5 else "N1" if i < 6 else "N2" if i < 7 else "N3"
    under_path = [p + V(0, -0.06, -0.035) for p in path]
    for part, a, b in (("Tail", 0, 2), ("Body", 2, 5), ("N1", 5, 6), ("N2", 6, 7), ("N3", 7, 9)):
        P(part)
        tube(path[a:b + 1], radii[a:b + 1], skin, n=12)
        if a:
            ball(path[a], radii[a], skin, 2)
        a2 = max(a, 3)
        if b > a2:
            tube(under_path[a2:b + 1], [r * 0.80 for r in radii[a2:b + 1]], under, n=10)
    for i in range(1, len(path) - 1):
        p, r = path[i], radii[i]
        P(seg(i))
        d = (path[i + 1] - path[i - 1]).normalized()
        up = V(0, 0, 1) - d * d.z
        if up.length < 0.45:
            up = V(0, 1, 0) - d * d.y
        up.normalize()
        for k in (0, 1):                                                            # continuous dorsal sail
            q = p.lerp(path[i + 1], k * 0.5)
            blade(q + up * r * 0.85, up + d * 0.65, d, 0.15 + r * 0.85 - k * 0.03, 0.085, fin, th=0.012, curl=d * 0.09)
        torus(p.lerp(path[i + 1], 0.35), r * 0.62 + radii[i + 1] * 0.38 + 0.004, 0.015, stripe, normal=path[i + 1] - p, n=22)
    P("Tail")
    blade(path[0], (1, -0.35, 0.55), (0, 0, 1), 0.50, 0.19, fin, th=0.02, belly=0.5)
    blade(path[0], (1, -0.35, -0.10), (0, 0, 1), 0.34, 0.11, skin, th=0.02, belly=0.5)
    P("Head")
    head = V(0, -0.52, 1.60)
    ball(head, (0.20, 0.25, 0.17), skin, 2)
    tube([head + V(0, -0.10, 0.04), head + V(0, -0.36, 0.03), head + V(0, -0.47, 0.065)],
         [(0.15, 0.085), (0.095, 0.052), (0.06, 0.035)], skin, n=10)
    horn(head + V(0, -0.44, 0.09), (0, -0.4, 1), 0.16, 0.032, stripe, bend=(0, 0.1, 0))
    for s in (-1, 1):
        P("Head")
        eye(head + V(s * 0.155, -0.17, 0.065), 0.052, EYE_AMBER, (s * 0.75, -0.65, 0.2), glow=True, slant=0.35)
        tube([head + V(s * 0.17, -0.24, 0.12), head + V(s * 0.10, -0.06, 0.20), head + V(s * 0.20, 0.14, 0.30)],
             [0.026, 0.036, 0.006], stripe, n=6)
        for k in range(3):
            horn(head + V(s * (0.095 - k * 0.018), -0.24 - k * 0.09, -0.015), (s * 0.1, 0, -1), 0.085 - k * 0.012, 0.019, IVORY)
        P("Gill", s)
        for k, (ang, ln) in enumerate(((58, 0.56), (20, 0.62), (-20, 0.48))):          # feathery gill stalks
            a = math.radians(ang)
            r0 = head + V(s * 0.15, 0.08 + k * 0.03, 0.02 - k * 0.05)
            mid = r0 + V(s * math.cos(a) * ln * 0.55, 0.16, math.sin(a) * ln * 0.55 + 0.05)
            end = r0 + V(s * math.cos(a) * ln, 0.40, math.sin(a) * ln)
            tube([r0, mid, end], [0.05, 0.034, 0.012], skin, n=6)
            for j in range(1, 7):
                t = j / 6.5
                q = r0.lerp(mid, t * 2) if t < 0.5 else mid.lerp(end, t * 2 - 1)
                for up in (-1, 1):
                    blade(q, (s * 0.25, 0.55, up * 0.9), (s, 0, 0), 0.18 * (1 - t * 0.35), 0.028, fin, th=0.008, curl=(0, 0.07, 0))
            ball(end, 0.032, stripe, 1)
    P("Jaw")
    tube([head + V(0, -0.04, -0.10), head + V(0, -0.24, -0.17), head + V(0, -0.40, -0.16)],
         [(0.14, 0.055), (0.10, 0.038), (0.055, 0.028)], under, n=9)
    tube([head + V(0, -0.08, -0.06), head + V(0, -0.34, -0.12)], [(0.09, 0.022), (0.045, 0.014)], MOUTH, n=8)
    for s in (-1, 1):
        horn(head + V(s * 0.055, -0.36, -0.14), (s * 0.1, 0, 1), 0.08, 0.018, IVORY)
    P("N3")
    for i, rr in ((7, 0.19), (8, 0.17)):                                            # shrine collar rings
        torus(path[i].lerp(path[i + 1], 0.5), rr + 0.012, 0.032, GOLD_OLD, normal=path[i + 1] - path[i], n=24)
    P("Ground")
    torus((-0.05, 0.05, 0.03), 0.78, 0.026, M("eelWater", (0.46, 0.76, 0.82), 0.15, 0, 0.05, 0.7), normal=(0, 0, 1), n=48, arc=0.8,
          start=1.2)
    for x, y, h in ((-0.78, -0.32, 0.13), (0.66, -0.40, 0.18), (0.80, 0.05, 0.10)):
        horn((x, y, 0.0), (x * 0.2, y * 0.2, 1), h * 1.6, 0.05, fin)


# ------------------------------------------------------------------ lineup
LINE = [
    # (builder, root name, x, y, yaw, label, sub label)
    (bogtoad, "Bogtoad", -5.4, -1.9, 24, "BOGTOAD", "Lv16-19  Reedmire"),
    (mire_leech, "MireLeech", -1.8, -1.9, 40, "MIRE LEECH", "Lv16-19  Reedmire"),
    (mistwisp, "Mistwisp", 1.8, -1.9, 12, "MISTWISP", "Lv20-23  Drowned Grove"),
    (swamp_lurker, "SwampLurker", 5.7, -1.9, 52, "SWAMP LURKER", "Lv20-23  Drowned Grove"),
    (bloatcap, "Bloatcap", -5.4, 5.8, 14, "BLOATCAP", "Lv24-27  Fungal Bog"),
    (marsh_stalker, "MarshStalker", -1.8, 5.8, 46, "MARSH STALKER", "Lv24-27  Fungal Bog"),
    (bog_golem, "BogGolem", 1.9, 5.9, 18, "BOG GOLEM", "Lv28-30  Sunken Shrine"),
    (voltgill_eel, "VoltgillEel", 5.7, 5.8, 22, "VOLTGILL EEL", "Lv28-30  Sunken Shrine"),
]

for fn, name, x, y, yaw, lab, sub in LINE:
    start(name, x, y, yaw)
    fn()
CUR["root"] = None

# ------------------------------------------------------------------ stage, labels, lights, camera
OUT = os.path.join(REPO, "Assets", "Blender", "Floor2Rework")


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
    o.location = (x, y, 0.07)
    o.rotation_euler = (math.radians(52), 0, 0)


floor_m = M("stageFloor", (0.10, 0.17, 0.18), 0.9)
pad_m = M("stagePad", (0.17, 0.27, 0.27), 0.9)
title_m = M("stageTitle", (0.97, 0.86, 0.55), 0.5, 0, 1.0)
sub_m = M("stageSub", (0.80, 0.90, 0.92), 0.5, 0, 0.7)
flat("STAGE_ground", [(-60, -30, -0.02), (60, -30, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in LINE:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 1.45, y + math.sin(TAU * i / 48) * 1.45, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 1.85, 0.29, title_m)
    label("STAGE_s_" + name, sub, x, y - 2.38, 0.20, sub_m)

world = sc.world or bpy.data.worlds.new("F2R_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.13, 0.21, 0.27, 1)
bg.inputs[1].default_value = 0.9
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.4, (1.0, 0.94, 0.85)),
                               ("STAGE_fill", (68, 0, 50), 1.0, (0.7, 0.82, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 2.8, (0.55, 0.9, 0.95))):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy, ld.color, ld.angle = energy, col, math.radians(8)
    link(bpy.data.objects.new(name, ld)).rotation_euler = [math.radians(a) for a in rot]
sc.view_settings.view_transform = "Standard"


def camera(name, target, dist, elev, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    o = link(bpy.data.objects.new(name, cd))
    t, e = Vector(target), math.radians(elev)
    o.location = t + V(0, -math.cos(e), math.sin(e)) * dist
    o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def shot(cam, file, w, h, only=None):
    names = [r[1] for r in LINE]
    for o in sc.objects:                                      # close-ups show only their own group
        top = o.parent.name if o.parent else o.name
        owner = next((n for n in names if top == n or o.name.endswith("_" + n)), None)
        o.hide_render = bool(only and owner and owner not in only)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=sc.name)


os.makedirs(OUT, exist_ok=True)
CAM_ALL = camera("STAGE2_cam", (0.15, 1.2, 0.4), 25, 31, 48)
CAM_FRONT = camera("STAGE_cam_front", (0.15, -2.2, 0.55), 21, 17, 48)
CAM_BACK = camera("STAGE_cam_back", (0.15, 5.3, 0.95), 21, 17, 48)
if not globals().get("NO_RENDER"):                            # the animation script only needs the models
    shot(CAM_ALL, "lineup.png", 2200, 1300)
    shot(CAM_FRONT, "monsters_1.png", 2200, 800, [r[1] for r in LINE[:4]])
    shot(CAM_BACK, "monsters_2.png", 2200, 900, [r[1] for r in LINE[4:]])
for o in sc.objects:
    o.hide_render = False
sc.camera = CAM_ALL
sc.render.resolution_x, sc.render.resolution_y = 2200, 1300
print("F2Rework built:", len(sc.objects), "objects")
