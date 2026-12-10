"""
Aetherspire Online - FLOOR 3 MONSTERS (Sunscar Dunes), concept lineup in the 2026-12-09 fantasy style of Floors 1-2
(user: "ต่อไปออกแบบ monster floor3 ให้ฉันดู"). Scene "F3Rework"; concept stage only: no rig, no export.
Roster / behaviour = board monster table (8 monsters, 4 zones, Lv31-45). Theme: a sun empire swallowed by the desert -
sand, terracotta, old gold, turquoise and lapis; wind and heat get stronger toward the Mirage Ruins. Glow = EYES (and one tail tip) only.
No skulls. Units metres, front = -Y, feet at Z = 0. Render -> Assets/Blender/Floor3Rework/.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f3_rework_concepts.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_f1 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
exec(_f1[:_f1.index("# ------------------------------------------------------------------ slimes")]
     .replace('SCENE = "F1Rework"', 'SCENE = "F3Rework"').replace('"F1R_"', '"F3R_"'))

# ------------------------------------------------------------------ desert palette
SAND = M("sand", (0.86, 0.70, 0.45), 0.85)
SAND_D = M("sandDark", (0.66, 0.48, 0.29), 0.85)
SAND_L = M("sandLight", (0.96, 0.86, 0.62), 0.8)
TERRA = M("terra", (0.72, 0.34, 0.20), 0.75)
STONE_S = M("stoneS", (0.82, 0.67, 0.47), 0.9)
STONE_SD = M("stoneSD", (0.55, 0.40, 0.27), 0.9)
GOLD_S = M("goldS", (0.97, 0.76, 0.30), 0.32, 0.85)
TURQ = M("turq", (0.16, 0.70, 0.68), 0.45, 0.1)
LAPIS = M("lapis", (0.16, 0.28, 0.64), 0.4, 0.1)
CACT = M("cactus", (0.28, 0.60, 0.30), 0.65)
CACT_L = M("cactusLight", (0.56, 0.80, 0.40), 0.65)
SPINE = M("spine", (0.98, 0.92, 0.75), 0.4)
FLOWER = M("flower", (1.0, 0.45, 0.62), 0.5)
LIZ = M("liz", (0.92, 0.46, 0.14), 0.5)
LIZ_D = M("lizDark", (0.58, 0.20, 0.10), 0.55)
LIZ_L = M("lizLight", (0.99, 0.80, 0.32), 0.45)
FUR = M("fur", (0.80, 0.62, 0.38), 0.9)
FUR_D = M("furDark", (0.42, 0.30, 0.22), 0.9)
FUR_L = M("furLight", (0.95, 0.86, 0.68), 0.9)
SCORP = M("scorp", (0.36, 0.16, 0.12), 0.35, 0.2)
SCORP_L = M("scorpLight", (0.80, 0.36, 0.16), 0.4)
WIND = M("wind", (0.82, 0.94, 1.0), 0.2, 0, 0.35, 0.55)
SKIN_D = M("djinnSkin", (0.30, 0.52, 0.86), 0.35)
EYE_EMB = M("eyeEmber", (1.0, 0.52, 0.12), 0.25, 0, 1.8)
EYE_AIR = M("eyeAir", (0.62, 0.98, 1.0), 0.25, 0, 2.0)
EYE_TURQ = M("eyeTurq", (0.30, 1.0, 0.88), 0.25, 0, 2.0)
STING = M("stinger", (1.0, 0.45, 0.10), 0.3, 0, 2.2)


def leg(p0, p1, p2, r0, r1, mat, foot=None, fm=None):
    tube([p0, p1, p2], [r0, (r0 + r1) / 2, r1], mat, n=7)
    if foot:
        ball(p2, foot, fm or mat, 1)


# ------------------------------------------------------------------ v2 (user: too cute, must differ from other floors):
# ancient sun-empire RELICS awakened by the mirage - angular stone + gold constructs with floating glass shards (A + C)
BASALT = M("basalt", (0.17, 0.14, 0.16), 0.7)
STONE_DK = M("stoneDk", (0.40, 0.31, 0.25), 0.9)
GLASS = M("glassCyan", (0.45, 0.92, 0.90), 0.1, 0, 0.35, 0.6)
GLASS_AMB = M("glassAmber", (1.0, 0.70, 0.22), 0.1, 0, 0.5, 0.65)
GLASS_VIO = M("glassViolet", (0.66, 0.50, 1.0), 0.1, 0, 0.35, 0.6)
CLOTH = M("cloth", (0.90, 0.80, 0.60), 0.9)
CLOTH_T = M("clothTurq", (0.12, 0.55, 0.58), 0.9)


def block(c, size, mat, yaw=0.0, taper=1.0, name="block", tilt=0.0):
    """angular slab: size = (x, y, z) full extents, top face scaled by taper, yawed about Z and pitched about X"""
    c = Vector(c)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    vs = []
    for z, k in ((-sz, 1.0), (sz, taper)):
        for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
            vs.append(Matrix.Rotation(yaw, 3, "Z") @ (Matrix.Rotation(tilt, 3, "X") @ V(x * k, y * k, z)) + c)
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return obj(name, vs, f, mat)


def spoke(n, c, r, z, length, rad, mat, tilt=0.35, start=0.0):
    for i in range(n):
        t = start + TAU * i / n
        d = V(math.cos(t), math.sin(t), tilt)
        crystal(V(c[0] + math.cos(t) * r, c[1] + math.sin(t) * r, z), d, length, rad, mat, sides=4)


# ------------------------------------------------------------------ v3 (user: still too animal - look at F1/F2: characters, not animals):
# robed hermit, masked imp, cactus shaman, saurian sun-priest, jackal-headed warrior - each a fantasy CHARACTER with props

# ------------------------------------------------------------------ 1 Dune Scuttler : hooded hermit carrying a stepped-ziggurat shell, crab claws
def scuttler():
    base = [(1.25, 1.10, 0.30, STONE_DK), (1.0, 0.90, 0.28, STONE_S), (0.74, 0.66, 0.26, STONE_DK), (0.50, 0.44, 0.24, STONE_S)]
    z = 0.62
    for i, (w, d, h, m) in enumerate(base):
        block((0, 0.28, z + h / 2), (w, d, h), m, taper=0.86, tilt=-0.10)
        tube([(-w * 0.43, 0.28 - d * 0.43, z + h + 0.01), (w * 0.43, 0.28 - d * 0.43, z + h + 0.01)], [0.018, 0.018], GOLD_S, n=4)
        z += h * 0.92
    crystal((0, 0.3, z + 0.02), (0, 0, 1), 0.42, 0.11, GLASS_AMB, sides=5)                       # beacon on top of the shell
    for k in range(3):
        block((0, -0.16 + k * 0.0, 0.84 + k * 0.28), (0.9 - k * 0.24, 0.04, 0.05), GOLD_S, taper=1.0, tilt=-0.1)   # glyph bands
    P("Body")
    ball((0, -0.42, 0.78), (0.34, 0.30, 0.46), CLOTH_T, 2, jit=0.02)                              # robed hermit under the shell
    for i, x in enumerate((-0.26, -0.09, 0.09, 0.26)):
        blade((x, -0.55, 0.62), (x * 0.4, -0.1, -1), (1, 0, 0), 0.6, 0.1, CLOTH if i % 2 else TERRA, th=0.012, curl=(0, -0.06, 0))
    P("Head")
    ball((0, -0.52, 1.12), (0.25, 0.23, 0.26), CLOTH, 2, jit=0.01)                                 # hood
    ball((0, -0.66, 1.10), (0.17, 0.10, 0.19), INK, 2)                                              # dark face
    for s in (-1, 1):
        P("Head")
        eye((s * 0.07, -0.74, 1.14), 0.05, EYE_TURQ, (s * 0.3, -1, 0), glow=True, slant=0.3)
        P("Claw", s)
        tube([(s * 0.30, -0.45, 0.78), (s * 0.70, -0.70, 0.74), (s * 0.82, -1.04, 0.62)], [0.10, 0.09, 0.08], BASALT, n=5)
        torus((s * 0.62, -0.62, 0.75), 0.12, 0.03, GOLD_S, normal=(s * 0.8, -0.6, 0), n=12)
        blade((s * 0.74, -1.06, 0.62), (s * -0.3, -1, 0), (0, 0, 1), 0.66, 0.13, STONE_S, th=0.06, curl=(s * -0.22, 0, 0.02))
        blade((s * 0.90, -1.06, 0.58), (s * 0.3, -1, 0), (0, 0, 1), 0.62, 0.12, GOLD_S, th=0.05, curl=(s * 0.22, 0, 0.02))
        P("Legs", s)
        for k, y in enumerate((-0.10, 0.22, 0.54)):
            tube([(s * 0.46, y, 0.58), (s * 0.95, y + 0.04, 0.80), (s * 1.28, y + 0.16, 0.03)], [0.06, 0.045, 0.02], BASALT, n=4)
            ball((s * 0.95, y + 0.04, 0.80), 0.06, GOLD_S, 1)


# ------------------------------------------------------------------ 2 Sand Jerboa : masked tomb imp, glass ears, spring boots, crescent dagger
def sand_jerboa():
    P("Body")
    ball((0, 0, 0.78), (0.26, 0.2, 0.34), TERRA, 2, jit=0.015)                                       # robe
    block((0, 0, 0.62), (0.46, 0.34, 0.1), GOLD_S, taper=1.0)                                       # wide belt
    for i, x in enumerate((-0.14, 0, 0.14)):
        blade((x, -0.16, 0.58), (0, -0.1, -1), (1, 0, 0), 0.34, 0.07, LAPIS if i == 1 else GOLD_S, th=0.01)
    blade((0, 0.16, 0.95), (0.1, 1, -0.4), (0, 0, 1), 0.95, 0.2, CLOTH_T, th=0.01, curl=(0.15, 0.2, -0.25))   # trailing scarf
    P("Head")
    ball((0, -0.04, 1.2), (0.21, 0.19, 0.22), BASALT, 2)
    block((0, -0.19, 1.2), (0.30, 0.05, 0.32), GOLD_S, taper=0.85)                                   # gold mask
    for s in (-1, 1):
        P("Head")
        eye((s * 0.07, -0.23, 1.23), 0.04, EYE_EMB, (s * 0.3, -1, 0), glow=True, slant=0.4)
        blade((s * 0.14, 0.0, 1.30), (s * 0.5, 0.35, 1), (1, 0, 0), 0.95, 0.12, GLASS, th=0.02, curl=(s * 0.2, 0.2, 0.0))   # glass ears
        horn((s * 0.12, -0.12, 1.36), (s * 0.4, -0.2, 1), 0.2, 0.03, GOLD_S, bend=(s * 0.06, -0.05, 0))
        P("Leg", s)
        pts = [(s * 0.12, 0.0, 0.55), (s * 0.20, 0.18, 0.30), (s * 0.16, -0.02, 0.24), (s * 0.14, 0.1, 0.03)]
        tube(pts, [0.07, 0.055, 0.045, 0.03], BASALT, n=4)
        for k in range(3):
            torus(Vector(pts[1]).lerp(Vector(pts[3]), 0.2 + k * 0.28), 0.06, 0.013, GOLD_S, normal=(0, 0.3, 1), n=10)
        block((s * 0.14, 0.06, 0.03), (0.16, 0.3, 0.06), STONE_S, taper=0.8)
    P("ArmL")
    tube([(-0.2, 0, 0.92), (-0.34, -0.14, 0.78), (-0.30, -0.30, 0.74)], [0.05, 0.04, 0.035], BASALT, n=4)
    ball((-0.30, -0.33, 0.74), 0.045, BASALT, 1)
    P("ArmR")
    tube([(0.2, 0, 0.92), (0.38, -0.1, 0.84), (0.46, -0.3, 0.92)], [0.05, 0.04, 0.035], BASALT, n=4)
    blade((0.46, -0.3, 0.92), (0.2, -0.4, 1), (1, 0, 0), 0.62, 0.12, STEEL, th=0.03, curl=(0.34, -0.2, 0.1))    # crescent dagger
    P("Shards")
    for i in range(4):                                                                              # orbiting glass shards
        a = TAU * i / 4 + 0.4
        crystal((math.cos(a) * 0.62, math.sin(a) * 0.62, 0.9 + 0.1 * i), (0, 0, 1), 0.2, 0.04, GLASS if i % 2 else GLASS_AMB, sides=4)


# ------------------------------------------------------------------ 3 Pricklet : bandaged cactus shaman with a crystal staff and orbiting needles
def pricklet():
    P("Body")
    tube([(0, 0, 0.5), (0, 0, 0.95), (0, 0, 1.4)], [(0.34, 0.30), (0.40, 0.34), (0.30, 0.26)], CACT, n=7)
    for i in range(7):
        t = TAU * i / 7
        tube([(math.cos(t) * 0.34, math.sin(t) * 0.30, 0.55), (math.cos(t) * 0.40, math.sin(t) * 0.34, 0.95), (math.cos(t) * 0.30, math.sin(t) * 0.26, 1.35)],
             [0.035, 0.04, 0.03], BASALT, n=4)
        horn(V(math.cos(t) * 0.40, math.sin(t) * 0.34, 0.9), V(math.cos(t), math.sin(t), 0.15), 0.26, 0.025, SPINE, n=4, segs=2)
    for k in range(5):                                                                              # wrapped cloth bands
        torus((0, 0, 0.62 + k * 0.16), 0.40 - 0.02 * abs(k - 2), 0.035, CLOTH if k % 2 else CLOTH_T, normal=(0.05, 0.05, 1), n=22)
    P("Poncho")
    for i in range(8):
        t = TAU * i / 8
        blade((math.cos(t) * 0.30, math.sin(t) * 0.26, 1.34), (math.cos(t) * 0.5, math.sin(t) * 0.5, -1), (-math.sin(t), math.cos(t), 0), 0.62, 0.13,
              TERRA if i % 2 else LAPIS, th=0.012, curl=(math.cos(t) * 0.1, math.sin(t) * 0.1, 0))
    P("Head")
    ball((0, 0, 1.62), (0.27, 0.25, 0.28), CLOTH, 2, jit=0.015)                                      # bandaged head
    ball((0, -0.20, 1.62), (0.2, 0.08, 0.1), INK, 1)
    eye((0, -0.27, 1.63), 0.1, EYE_EMB, (0, -1, 0), glow=True)                                       # single slit eye
    ball((0.05, 0.0, 1.92), (0.15, 0.15, 0.1), FLOWER, 2)
    for i in range(5):
        t = TAU * i / 5
        blade((0.05, 0.0, 1.92), (math.cos(t), math.sin(t), 0.6), (0, 0, 1), 0.2, 0.08, FLOWER, th=0.012, curl=(0, 0, -0.06))
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.36, 0, 1.18), (s * 0.66, -0.1, 1.0), (s * 0.70, -0.4, 1.02)], [0.12, 0.10, 0.085], CACT, n=5)
        for dx in (-0.05, 0.0, 0.05):
            horn((s * 0.70 + dx, -0.42, 1.02), (dx * 2, -1, 0.1), 0.2, 0.03, SPINE, n=4)
        P("Legs", s)
        tube([(s * 0.18, 0, 0.55), (s * 0.24, 0.05, 0.28), (s * 0.28, -0.04, 0.0)], [0.14, 0.12, 0.10], CACT, n=5)
        block((s * 0.28, -0.08, 0.03), (0.3, 0.4, 0.07), STONE_DK, taper=0.8)
    P("Staff")
    tube([(0.74, -0.46, 0.0), (0.74, -0.46, 1.5), (0.74, -0.46, 2.1)], [0.035, 0.035, 0.03], BASALT, n=4)
    torus((0.74, -0.46, 1.9), 0.09, 0.02, GOLD_S, normal=(0, 0, 1), n=12)
    crystal((0.74, -0.46, 2.0), (0, 0, 1), 0.4, 0.1, GLASS_AMB, sides=5)
    P("Needles")
    spoke(10, (0, 0), 0.95, 1.3, 0.5, 0.04, GLASS, tilt=0.0, start=0.2)                             # orbiting needles (3-way shot)


# ------------------------------------------------------------------ 4 Sunscale Lizard : saurian sun-priest with a sun staff, amber fire orb
def sunscale_lizard():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.22, 0.0, 1.0), (s * 0.30, 0.22, 0.58), (s * 0.26, 0.0, 0.34), (s * 0.28, -0.14, 0.04)], [0.17, 0.13, 0.09, 0.06], LIZ_D, n=5)
        for dx in (-1, 0, 1):
            horn((s * 0.28 + dx * 0.05, -0.14, 0.04), (dx * 0.2, -1, 0.05), 0.2, 0.025, SPINE, n=4, segs=2)
    P("Body")
    tube([(0, 0.1, 1.0), (0, 0.0, 1.45), (0, -0.05, 1.85)], [(0.34, 0.26), (0.36, 0.28), (0.30, 0.24)], LIZ, n=6)
    block((0, -0.22, 1.5), (0.6, 0.12, 0.62), GOLD_S, taper=1.12)                                    # gold breastplate
    crystal((0, -0.30, 1.5), (0, -1, 0), 0.2, 0.12, GLASS_AMB, sides=6)
    for i in range(5):
        blade((0, 0.2, 1.9 - i * 0.2), (0, 1, 0.3), (1, 0, 0), 0.34, 0.11, LIZ_D if i % 2 else GOLD_S, th=0.03)         # dorsal plates
    blade((0, 0.18, 1.0), (0, 0.3, -1), (1, 0, 0), 0.55, 0.5, CLOTH_T, th=0.01)                       # waist cloth
    P("Tail")
    tube([(0, 0.18, 1.0), (0, 0.8, 0.8), (0, 1.5, 0.5), (0.1, 2.0, 0.3)], [0.14, 0.11, 0.07, 0.03], LIZ, n=5)
    torus((0, 0.8, 0.8), 0.14, 0.03, GOLD_S, normal=(0, 1, 0.3), n=12)
    blade((0.1, 2.0, 0.3), (0, 1, 0.1), (1, 0, 0), 0.4, 0.14, GOLD_S, th=0.04)
    P("Head")
    tube([(0, -0.05, 2.0), (0, -0.28, 2.0), (0, -0.62, 1.92)], [(0.2, 0.2), (0.16, 0.14), (0.04, 0.04)], LIZ, n=5)
    for s in (-1, 1):
        P("Head")
        eye((s * 0.12, -0.2, 2.08), 0.055, EYE_EMB, (s * 0.5, -1, 0.1), glow=True, slant=0.4)
        P("Arm", s)
        shoulder = V(s * 0.46, 0.0, 1.78)
        tube([shoulder, V(s * 0.66, -0.05, 1.42), V(s * 0.62, -0.38, 1.28)], [0.11, 0.09, 0.075], LIZ, n=5)
        torus(V(s * 0.64, -0.2, 1.36), 0.1, 0.03, GOLD_S, normal=(s * 0.3, -0.9, 0.2), n=12)
    P("Head")
    torus((0, 0.12, 2.18), 0.46, 0.04, GOLD_S, normal=(0, -1, 0.1), n=30)                           # sun halo headdress
    for i in range(10):
        t = math.pi * (0.05 + 0.9 * i / 9)
        crystal((math.cos(t) * 0.46, 0.12, 2.18 + math.sin(t) * 0.46), (math.cos(t), 0, math.sin(t)), 0.26, 0.045, GOLD_S if i % 2 else LIZ, sides=4)
    P("Staff")
    tube([(-0.72, -0.40, 0.0), (-0.72, -0.40, 1.5), (-0.72, -0.40, 2.3)], [0.04, 0.04, 0.035], BASALT, n=4)
    torus((-0.72, -0.40, 2.34), 0.2, 0.03, GOLD_S, normal=(0, -1, 0), n=20)                         # sun staff
    crystal((-0.72, -0.40, 2.34), (0, -1, 0.0), 0.0001, 0.001, GOLD_S, sides=3)
    ball((-0.72, -0.4, 2.34), 0.1, GLASS_AMB, 2)
    P("Orb")
    ball((0.62, -0.46, 1.5), 0.13, GLASS_AMB, 2)                                                    # floating fire orb in the free hand


# ------------------------------------------------------------------ 5 Dust Jackal : jackal-headed warrior with khopesh and gold shield
def dust_jackal():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.2, 0.0, 1.0), (s * 0.28, 0.2, 0.62), (s * 0.22, 0.0, 0.34), (s * 0.24, -0.1, 0.04)], [0.12, 0.09, 0.06, 0.04], BASALT, n=5)
        block((s * 0.24, -0.12, 0.04), (0.2, 0.36, 0.08), STONE_DK, taper=0.8)
    P("Body")
    tube([(0, 0.05, 1.0), (0, 0.0, 1.45), (0, -0.02, 1.78)], [(0.30, 0.22), (0.34, 0.24), (0.30, 0.22)], BASALT, n=6)
    block((0, -0.2, 1.5), (0.5, 0.1, 0.5), GOLD_S, taper=1.12)                                       # harness plate
    ball((0, -0.26, 1.5), 0.07, LAPIS, 2)
    for i, x in enumerate((-0.2, -0.07, 0.07, 0.2)):
        blade((x, -0.2, 1.02), (0, -0.1, -1), (1, 0, 0), 0.6, 0.08, CLOTH if i % 2 else CLOTH_T, th=0.01)    # tattered kilt
    blade((0, 0.2, 1.7), (0.1, 1, -0.5), (1, 0, 0), 1.1, 0.5, CLOTH_T, th=0.01, curl=(0.1, 0.25, -0.3))        # torn cape
    P("Head")
    tube([(0, -0.05, 1.98), (0, -0.3, 1.94), (0, -0.74, 1.82)], [(0.19, 0.2), (0.13, 0.12), (0.035, 0.035)], BASALT, n=4)
    block((0, -0.04, 2.0), (0.34, 0.3, 0.3), BASALT, taper=0.85)
    for s in (-1, 1):
        blade((s * 0.12, -0.02, 2.12), (s * 0.25, 0.15, 1), (1, 0, 0), 0.62, 0.14, BASALT, th=0.04, curl=(s * 0.05, 0.1, 0))
        blade((s * 0.12, -0.03, 2.14), (s * 0.25, 0.15, 1), (1, 0, 0), 0.5, 0.07, GOLD_S, th=0.045, curl=(s * 0.05, 0.1, 0))
        eye((s * 0.12, -0.28, 2.04), 0.055, EYE_EMB, (s * 0.5, -1, 0.1), glow=True, slant=0.4)
    torus((0, -0.02, 1.84), 0.3, 0.06, GOLD_S, normal=(0, 0, 1), n=20)                              # gold gorget
    P("ArmR")
    tube([(0.36, 0.0, 1.7), (0.6, -0.1, 1.45), (0.62, -0.42, 1.55)], [0.10, 0.085, 0.07], BASALT, n=5)
    tube([(0.62, -0.42, 1.55), (0.62, -0.46, 1.9)], [0.03, 0.03], BASALT, n=4)
    blade((0.62, -0.46, 1.9), (0.05, -0.2, 1), (1, 0, 0), 1.0, 0.16, STEEL, th=0.04, curl=(0.5, -0.5, 0.05))    # khopesh
    P("ArmL")
    tube([(-0.36, 0.0, 1.7), (-0.62, -0.1, 1.45), (-0.62, -0.42, 1.4)], [0.10, 0.085, 0.07], BASALT, n=5)
    torus((-0.66, -0.52, 1.4), 0.34, 0.05, GOLD_S, normal=(0.1, -1, 0), n=22)                       # round shield
    ball((-0.66, -0.52, 1.4), (0.3, 0.05, 0.3), TERRA, 2)
    ball((-0.66, -0.58, 1.4), (0.09, 0.05, 0.09), GLASS_AMB, 2)
    P("Tail")
    tube([(0, 0.2, 1.0), (0, 0.65, 0.85), (0, 1.0, 0.55)], [0.07, 0.055, 0.03], BASALT, n=4)
    blade((0, 1.0, 0.55), (0, 0.3, -0.5), (1, 0, 0), 0.3, 0.1, GOLD_S, th=0.03)


# ------------------------------------------------------------------ 6 Scorch Scorpion : black-stone war scorpion, glass-ember stinger
def scorch_scorpion():
    block((0, 0.05, 0.40), (0.9, 1.5, 0.24), BASALT, taper=0.78)
    for i in range(4):
        y = -0.32 + i * 0.28
        block((0, y, 0.55), (0.86 - i * 0.07, 0.30, 0.20), SCORP_L if i % 2 else STONE_DK, taper=0.76, tilt=-0.15)
        tube([(-0.28, y - 0.15, 0.68), (0, y - 0.16, 0.72), (0.28, y - 0.15, 0.68)], [0.014, 0.02, 0.014], GOLD_S, n=4)
    P("Brazier")
    lathe([(0.12, 0.0), (0.30, 0.10), (0.36, 0.24), (0.32, 0.30), (0.28, 0.27)], STONE_DK, c=(0, 0.1, 0.70), n=10)
    torus((0, 0.1, 0.98), 0.33, 0.03, GOLD_S, normal=(0, 0, 1), n=18)
    for i, (x, y, h) in enumerate(((0, 0.1, 0.55), (0.12, 0.2, 0.4), (-0.12, 0.0, 0.42), (0.1, 0.0, 0.34), (-0.08, 0.2, 0.3))):
        crystal((x, y, 0.98), (x * 0.4, y * 0.1, 1), h, 0.08, GLASS_AMB, sides=4)
    for s_ in (-1, 1):
        tube([(s_ * 0.34, 0.1, 0.98), (s_ * 0.5, 0.1, 0.78), (s_ * 0.42, 0.1, 0.62)], [0.015, 0.015, 0.015], GOLD_S, n=3)   # chains
    P("Head")
    block((0, -0.72, 0.46), (0.5, 0.34, 0.24), BASALT, taper=0.6)
    for s in (-1, 1):
        P("Head")
        eye((s * 0.14, -0.90, 0.50), 0.05, EYE_EMB, (s * 0.4, -1, 0), glow=True, slant=0.35)
        P("Claw", s)
        tube([(s * 0.36, -0.66, 0.42), (s * 0.80, -0.95, 0.48), (s * 0.90, -1.32, 0.42)], [0.11, 0.1, 0.09], BASALT, n=5)
        block((s * 0.92, -1.46, 0.42), (0.30, 0.28, 0.2), SCORP_L, taper=0.7)
        blade((s * 0.82, -1.52, 0.42), (s * -0.3, -1, 0), (0, 0, 1), 0.7, 0.15, STONE_S, th=0.07, curl=(s * -0.25, 0, 0))
        blade((s * 1.02, -1.52, 0.42), (s * 0.3, -1, 0), (0, 0, 1), 0.66, 0.13, GOLD_S, th=0.06, curl=(s * 0.25, 0, 0))
        P("Legs", s)
        for k, y in enumerate((-0.32, -0.04, 0.24, 0.52)):
            tube([(s * 0.42, y, 0.38), (s * 0.95, y + 0.05, 0.70), (s * 1.18, y + 0.20, 0.02)], [0.05, 0.04, 0.018], BASALT, n=4)
    P("Tail")
    pts = [(0, 0.62, 0.48), (0, 1.05, 0.70), (0, 1.25, 1.10), (0, 1.05, 1.52), (0, 0.65, 1.70), (0, 0.30, 1.52)]
    tube(pts, [0.17, 0.14, 0.13, 0.12, 0.10, 0.07], BASALT, n=5)
    for p in pts[1:5]:
        torus(p, 0.14, 0.03, GOLD_S, normal=(0, 0.3, 1), n=12)
    horn((0, 0.30, 1.52), (0, -0.3, -1), 0.5, 0.075, STING, bend=(0, -0.08, -0.15), n=5)
    crystal((0, 0.34, 1.62), (0, 0, 1), 0.2, 0.09, GLASS_AMB, sides=5)


# ------------------------------------------------------------------ 7 Sandstone Sentinel : colossal relic guardian, floating forearms + halo
def sandstone_sentinel():
    for s in (-1, 1):
        P("Leg", s)
        block((s * 0.36, 0.02, 0.10), (0.5, 0.7, 0.2), STONE_DK, taper=0.9)                  # feet
        block((s * 0.36, 0.0, 0.62), (0.40, 0.42, 0.85), STONE_S, taper=0.85)                # legs
        blade((s * 0.36, -0.22, 0.98), (0, 0, -1), (1, 0, 0), 0.7, 0.12, GOLD_S, th=0.03)
    P("Body")
    block((0, 0.0, 1.12), (0.98, 0.58, 0.28), STONE_DK, taper=1.1)                           # hips
    for i in range(5):
        blade((-0.38 + i * 0.19, -0.33, 1.2), (0, -0.15, -1), (1, 0, 0), 0.62, 0.11, LAPIS if i % 2 == 0 else GOLD_S, th=0.03)
    P("Torso")
    block((0, 0.0, 1.88), (1.16, 0.64, 1.0), STONE_S, taper=1.18)                            # big inverted trapezoid chest
    block((0, -0.34, 1.9), (0.52, 0.1, 0.52), GOLD_S, taper=1.0, yaw=0.785)                  # diamond frame
    crystal((0, -0.40, 1.9), (0, -1, 0), 0.24, 0.17, GLASS_AMB, sides=6)                     # glass heart core
    for k in range(4):
        block((0, -0.34, 1.5 + k * 0.28), (0.9 - k * 0.06, 0.05, 0.03), GOLD_S, taper=1.0)  # glyph bands
    for s in (-1, 1):
        P("Shoulder", s)
        block((s * 0.78, 0.0, 2.30), (0.5, 0.5, 0.34), STONE_DK, taper=0.8, yaw=s * 0.3)
        for k in range(3):
            horn((s * (0.62 + k * 0.14), 0.0, 2.44), (s * 0.3, 0, 1), 0.3 - k * 0.04, 0.06, GOLD_S, n=4, segs=2)
        P("Arm", s)
        block((s * 0.94, 0.0, 1.78), (0.34, 0.34, 0.74), STONE_S, taper=0.85)               # upper arm
        torus((s * 0.94, 0.0, 1.38), 0.22, 0.04, GOLD_S, normal=(0, 0, 1), n=14)
        block((s * 0.98, -0.14, 0.98), (0.40, 0.42, 0.84), STONE_DK, taper=1.0)              # floating forearm (gap above it)
        block((s * 0.98, -0.2, 0.40), (0.52, 0.46, 0.46), STONE_S, taper=1.1)                # floating fist
        crystal((s * 0.98, -0.1, 1.28), (0, 0, 1), 0.26, 0.05, GLASS, sides=4)
    P("Head")
    block((0, -0.02, 2.62), (0.46, 0.42, 0.52), STONE_DK, taper=0.82)                        # faceless mask
    block((0, -0.22, 2.64), (0.44, 0.04, 0.10), BASALT, taper=1.0)
    eye((0, -0.26, 2.66), 0.1, EYE_TURQ, (0, -1, 0), glow=True)
    for s_ in (-1, 1):                                                                       # striped nemes headdress
        for k in range(5):
            blade((s_ * 0.22, -0.02, 2.82 - k * 0.0), (s_ * 0.5, 0.05, -1), (0, 1, 0), 0.8 - k * 0.04, 0.09, LAPIS if k % 2 == 0 else GOLD_S, th=0.03, curl=(s_ * 0.1, 0.06 * k, 0))
    P("Float")
    for i in range(7):
        a_ = TAU * i / 7
        block((math.cos(a_) * 0.95, math.sin(a_) * 0.55 - 0.1, 1.2 + 1.3 * (i % 3) / 2), (0.14, 0.14, 0.14), STONE_DK, taper=0.8, yaw=a_)   # orbiting fragments
    P("Halo")
    torus((0, 0.42, 2.80), 0.52, 0.05, GOLD_S, normal=(0, -1, 0.1), n=30)                    # floating sun-disc halo behind the head
    for i in range(12):
        t = TAU * i / 12
        crystal((math.cos(t) * 0.52, 0.42, 2.80 + math.sin(t) * 0.52), (math.cos(t), 0, math.sin(t)), 0.3, 0.05, GOLD_S if i % 2 else TURQ, sides=4)
    P("Torso")
    for i in range(7):
        ball((R.uniform(-0.45, 0.45), -0.33, R.uniform(1.4, 2.3)), (0.14, 0.02, 0.012), INK, 1)


# ------------------------------------------------------------------ 8 Mirage Djinn : masked wind spirit, shard-stream body, detached arms
def mirage_djinn():
    lathe([(0.20, 0.0), (0.44, 0.14), (0.52, 0.32), (0.34, 0.5), (0.26, 0.60), (0.34, 0.66)], GOLD_S, c=(0, 0, 0.0), n=14, wave=0.05)   # broken golden urn
    torus((0, 0, 0.66), 0.34, 0.035, LAPIS, normal=(0, 0, 1), n=18)
    P("Smoke")
    lathe([(0.30, 0.64), (0.26, 0.9), (0.20, 1.16), (0.14, 1.4)], WIND, c=(0, 0, 0), n=14, wave=0.18, waven=4, cap=False)             # smoke tail
    for i in range(46):                                                                   # helix of falling glass shards = lower body
        t = i / 46
        a = TAU * 3.2 * t
        r = 0.45 * (1 - t) + 0.05
        z = 1.25 * (1 - t)
        crystal(V(math.cos(a) * r, math.sin(a) * r, z), V(-math.sin(a) * 0.4, math.cos(a) * 0.4, -0.9), 0.3 - 0.12 * t, 0.07 * (1 - t * 0.6),
                (GLASS, GLASS_VIO, GLASS_AMB)[i % 3], sides=4)
    P("Torso")
    ball((0, 0, 1.72), (0.40, 0.26, 0.48), SKIN_D, 2, jit=0.02)
    block((0, -0.08, 1.92), (0.86, 0.3, 0.14), GOLD_S, taper=1.0)                            # gold collar
    for s in (-1, 1):
        blade((s * 0.44, 0, 1.96), (s, 0, 0.5), (0, 1, 0), 0.5, 0.2, GOLD_S, th=0.05, curl=(s * 0.1, 0, 0.2))   # pauldrons
    torus((0, 0, 1.38), 0.33, 0.06, GOLD_S, normal=(0, 0, 1), n=22)
    P("Head")
    block((0, -0.02, 2.30), (0.34, 0.28, 0.42), GOLD_S, taper=0.75)                          # gold mask
    for s in (-1, 1):
        P("Head")
        eye((s * 0.09, -0.17, 2.32), 0.065, EYE_AIR, (s * 0.3, -1, 0), glow=True, slant=0.4)
        horn((s * 0.14, 0.0, 2.50), (s * 0.9, 0.2, 0.6), 0.5, 0.05, GOLD_S, bend=(s * 0.2, 0.1, 0.3))
        P("Arm", s)
        block((s * 0.82, -0.18, 1.78), (0.2, 0.22, 0.4), SKIN_D, taper=1.0, tilt=0.2)         # detached forearms hovering
        torus((s * 0.82, -0.18, 1.58), 0.14, 0.035, GOLD_S, normal=(0, 0, 1), n=12)
        for k in range(4):
            horn((s * (0.72 + k * 0.05), -0.30, 1.46), (s * 0.1, -1, -0.25), 0.26, 0.022, SKIN_D, n=4, segs=2)
        crystal((s * 1.1, -0.2, 1.9), (s * 0.4, 0, 1), 0.3, 0.05, GLASS_VIO, sides=4)
    P("Head")
    crystal((0, -0.10, 2.70), (0, 0, 1), 0.34, 0.08, GLASS, sides=5)
    P("Ground")
    torus((0, 0, 0.03), 0.8, 0.02, SAND_L, normal=(0, 0, 1), n=40, arc=0.8, start=0.5)
    torus((0, 0, 0.03), 1.1, 0.018, SAND, normal=(0, 0, 1), n=44, arc=0.6, start=2.5)


# ------------------------------------------------------------------ lineup
LINE = [
    (scuttler, "DuneScuttler", -5.4, -1.9, 24, "DUNE SCUTTLER", "Lv31-34  Golden Flats"),
    (sand_jerboa, "SandJerboa", -1.8, -1.9, 28, "SAND JERBOA", "Lv31-34  Golden Flats"),
    (pricklet, "Pricklet", 1.8, -1.9, 12, "PRICKLET", "Lv35-38  Cactus Wastes"),
    (sunscale_lizard, "SunscaleLizard", 5.7, -1.9, 40, "SUNSCALE LIZARD", "Lv35-38  Cactus Wastes"),
    (dust_jackal, "DustJackal", -5.4, 5.8, 38, "DUST JACKAL", "Lv39-42  Bone Canyon"),
    (scorch_scorpion, "ScorchScorpion", -1.8, 5.8, 30, "SCORCH SCORPION", "Lv39-42  Bone Canyon"),
    (sandstone_sentinel, "SandstoneSentinel", 1.9, 5.9, 18, "SANDSTONE SENTINEL", "Lv43-45  Mirage Ruins"),
    (mirage_djinn, "MirageDjinn", 5.7, 5.8, 22, "MIRAGE DJINN", "Lv43-45  Mirage Ruins"),
]

for fn, name, x, y, yaw, lab, sub in LINE:
    start(name, x, y, yaw)
    fn()
CUR["root"] = None

# ------------------------------------------------------------------ stage, labels, lights, camera
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Rework")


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


floor_m = M("stageFloor", (0.30, 0.22, 0.15), 0.9)
pad_m = M("stagePad", (0.46, 0.34, 0.22), 0.9)
title_m = M("stageTitle", (1.0, 0.88, 0.55), 0.5, 0, 1.0)
sub_m = M("stageSub", (0.95, 0.88, 0.80), 0.5, 0, 0.7)
flat("STAGE_ground", [(-60, -30, -0.02), (60, -30, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in LINE:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 1.45, y + math.sin(TAU * i / 48) * 1.45, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 1.85, 0.29, title_m)
    label("STAGE_s_" + name, sub, x, y - 2.38, 0.20, sub_m)

world = sc.world or bpy.data.worlds.new("F3R_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.42, 0.30, 0.22, 1)
bg.inputs[1].default_value = 0.9
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.6, (1.0, 0.92, 0.78)),
                               ("STAGE_fill", (68, 0, 50), 1.0, (0.8, 0.85, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 2.8, (1.0, 0.85, 0.6))):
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
    for o in sc.objects:
        top = o.parent.name if o.parent else o.name
        owner = next((n for n in names if top == n or o.name.endswith("_" + n)), None)
        o.hide_render = bool(only and owner and owner not in only)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=sc.name)


os.makedirs(OUT, exist_ok=True)
CAM_ALL = camera("STAGE2_cam", (0.15, 1.2, 0.6), 25, 31, 48)
CAM_FRONT = camera("STAGE_cam_front", (0.15, -2.2, 0.7), 21, 17, 48)
CAM_BACK = camera("STAGE_cam_back", (0.15, 5.3, 1.1), 21, 17, 48)
if not globals().get("NO_RENDER"):
    shot(CAM_ALL, "lineup.png", 2200, 1300)
    shot(CAM_FRONT, "monsters_1.png", 2200, 800, [r[1] for r in LINE[:4]])
    shot(CAM_BACK, "monsters_2.png", 2200, 900, [r[1] for r in LINE[4:]])
for o in sc.objects:
    o.hide_render = False
sc.camera = CAM_ALL
sc.render.resolution_x, sc.render.resolution_y = 2200, 1300
print("F3Rework built:", len(sc.objects), "objects")
