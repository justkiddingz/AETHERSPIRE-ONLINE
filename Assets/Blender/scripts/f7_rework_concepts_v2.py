"""
Aetherspire Online - FLOOR 7 (Aether Sanctum) monster concepts v2 (warrior heavenly beasts, user 2026-12-10)
(old v1 header follows)
Aetherspire Online - FLOOR 7 monster concepts v1, F1-lineup method (user 2026-12-10: "3" = start Floor 7).
Theme: white marble + gold + sky-aether glow (garden of the angel guardians). Six NEW anatomies, one melee + one ranged per zone:
 Z1 Garden Terraces : A GILDHOUND (melee, long-legged marble hound)    B PRISMOTH (ranged, stained-glass moth)
 Z2 Mirror Canals   : C PLINTH WARDEN (melee, broken statue biped)     D LYRECRANE (ranged, long-legged crane + lyre tail)
 Z3 Halo Court      : E SPIREBEARER (melee tank, tusked spire-carrier) F OPHAN EYE (ranged, floating gimbal rings)
Output -> Assets/Blender/Floor7Rework/v1.
"""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
_head = _src[:_src.index("# ------------------------------------------------------------------ slimes")].replace('SCENE = "F1Rework"', 'SCENE = "F7Rework2"')
exec(_head)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor7Rework", "v2")
os.makedirs(OUT, exist_ok=True)

MAR = M("gMarble", (0.80, 0.80, 0.84), 0.55)
MAR_D = M("gMarbleDark", (0.50, 0.52, 0.60), 0.6)
GOLD = M("gGold", (0.95, 0.68, 0.18), 0.3, 0.9)
GOLD_D = M("gGoldDark", (0.65, 0.42, 0.10), 0.35, 0.85)
NAVY = M("gNavy", (0.07, 0.10, 0.26), 0.5)
PEARL = M("gPearl", (0.96, 0.94, 0.90), 0.4)
SKY = M("gSky", (0.45, 0.85, 1.0), 0.3, 0, 3.0)
SKY_S = M("gSkySoft", (0.55, 0.85, 1.0), 0.3, 0, 1.3, 0.8)
GLOW_G = M("gGlowGold", (1.0, 0.85, 0.35), 0.3, 0, 3.4)
GLASS_R = M("gGlassRose", (0.95, 0.45, 0.55), 0.2, 0, 0.5, 0.75)
GLASS_B = M("gGlassBlue", (0.35, 0.60, 1.0), 0.2, 0, 0.5, 0.75)
GLASS_G = M("gGlassGold", (1.0, 0.80, 0.30), 0.2, 0, 0.5, 0.75)


def line(a, b, w=0.04, mat=None):
    d = Vector(b) - Vector(a)
    blade(a, d, (0, 0, 1) if abs(d.z) < abs(d.length) * 0.9 else (1, 0, 0), d.length, w, mat or GLOW_G, th=0.02, belly=0.5, name="line")



def mane(cx, cy, cz, r, n, ln, mat, mat2, yawback=0.7):
    for k in range(n):
        a = math.tau * k / n
        d = V(math.cos(a) * 0.8, yawback, math.sin(a) * 0.8)
        blade((cx + math.cos(a) * r, cy, cz + math.sin(a) * r), d, (0, 1, 0), ln * (0.8 + 0.2 * (k % 2)), 0.16, mat if k % 2 else mat2, th=0.03, belly=0.5, name="mane")


# ================================================================ A  VALORLION  (melee)
def valorlion():
    tube([(0, 1.2, 1.15), (0, 0.3, 1.3), (0, -0.6, 1.5)], [(0.42, 0.46), (0.55, 0.6), (0.62, 0.66)], MAR, n=12, jit=0.02, name="body")
    for i in range(5):                                                           # plate barding along the back and flanks
        y = 0.9 - i * 0.3
        blade((0, y, 1.85 - 0.03 * i), (0, -0.1, -1), (1, 0, 0), 0.9, 0.75 - 0.02 * i, GOLD if i % 2 == 0 else MAR_D, th=0.07, belly=0.55, name="barding")
    ball((0, -0.65, 1.35), (0.62, 0.3, 0.55), GOLD, 1, name="breastplate")
    ball((0, -0.9, 1.35), (0.2, 0.06, 0.2), SKY, 1, name="breastgem")
    for s in (-1, 1):
        blade((s * 0.5, 0.2, 1.9), (s * 0.35, 1.0, 0.45), (0, 0, 1), 1.25, 0.55, PEARL, th=0.03, belly=0.5, name="wingfold")
        blade((s * 0.5, 0.0, 1.95), (s * 0.45, 1.0, 0.2), (0, 0, 1), 1.0, 0.4, GOLD, th=0.03, belly=0.5, name="wingfold2")
    P("Head")
    ball((0, -1.15, 1.6), (0.42, 0.45, 0.4), MAR, 1, name="skull")
    tube([(0, -1.25, 1.55), (0, -1.7, 1.45), (0, -2.05, 1.4)], [(0.3, 0.26), (0.26, 0.22), (0.2, 0.17)], MAR, n=8, name="muzzle")
    ball((0, -2.1, 1.42), 0.09, GOLD, 1, name="nose")
    for s in (-1, 1):
        eye((s * 0.22, -1.5, 1.72), 0.055, SKY, (s * 0.5, -1, 0), glow=True, slant=0.5)
        blade((s * 0.22, -1.4, 1.82), (s * 0.5, -0.4, 0.5), (0, 0, 1), 0.5, 0.12, GOLD, th=0.04, name="brow")
        horn((s * 0.12, -2.0, 1.32), (s * 0.15, -0.5, -1), 0.3, 0.035, PEARL, bend=(0, -0.1, 0.1), name="fang")
    mane(0, -0.95, 1.65, 0.5, 14, 1.0, GOLD, PEARL)                              # blade-mane: gold and white swords
    P("Jaw")
    tube([(0, -1.6, 1.28), (0, -1.9, 1.22), (0, -2.0, 1.2)], [(0.14, 0.1), (0.1, 0.08), (0.06, 0.05)], MAR_D, n=7, name="jaw")
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.45, -0.5, 1.2), (s * 0.55, -0.9, 0.65), (s * 0.5, -0.85, 0.08)], [(0.24, 0.22), (0.18, 0.16), (0.14, 0.14)], MAR, n=8, name="foreleg")
        blade((s * 0.55, -0.9, 0.9), (0, -1, 0), (1, 0, 0), 0.45, 0.42, GOLD, th=0.06, name="greave")
        for k in (-1, 0, 1):
            horn((s * 0.5 + k * 0.07, -0.95, 0.06), (k * 0.2, -1, -0.05), 0.28, 0.04, GOLD, name="claw")
        P("Leg", s)
        tube([(s * 0.42, 0.95, 1.2), (s * 0.55, 1.25, 0.7), (s * 0.45, 0.9, 0.45), (s * 0.45, 1.05, 0.06)], [(0.28, 0.25), (0.17, 0.15), (0.11, 0.1), (0.1, 0.1)], MAR, n=8, name="hindleg")
        blade((s * 0.5, 1.2, 0.85), (s * 0.4, 0.6, 0.3), (0, 0, 1), 0.5, 0.4, GOLD, th=0.06, name="thighplate")
        for k in (-1, 0, 1):
            horn((s * 0.45 + k * 0.07, 0.95, 0.06), (k * 0.2, -1, -0.05), 0.26, 0.04, GOLD, name="claw")
    P("Tail")
    tube([(0, 1.2, 1.15), (0, 1.9, 1.0), (0, 2.5, 1.15)], [(0.16, 0.15), (0.1, 0.1), (0.07, 0.07)], MAR, n=8, name="tail")
    for k in range(7):
        a = (k - 3) * 0.25
        blade((0, 2.45, 1.15), (math.sin(a), 0.6, 0.5), (0, 0, 1), 0.8, 0.14, GOLD if k % 2 else PEARL, th=0.025, belly=0.5, name="tailtuft")


# ================================================================ B  SKYHAWK GRIFFIN  (ranged)
def skyhawk():
    tube([(0, 1.0, 1.35), (0, 0.2, 1.7), (0, -0.4, 2.2)], [(0.34, 0.38), (0.42, 0.46), (0.36, 0.4)], PEARL, n=12, jit=0.015, name="body")
    ball((0, -0.45, 1.95), (0.38, 0.3, 0.5), GOLD, 1, name="cuirass")
    for k in range(6):                                                            # layered breast feathers
        blade((0, -0.55, 1.4 + 0.18 * k), (0, -0.3, -1), (1, 0, 0), 0.4, 0.35 - 0.02 * k, PEARL if k % 2 else MAR, th=0.02, belly=0.5, name="breastfeather")
    P("Head")
    ball((0, -0.5, 2.5), (0.22, 0.26, 0.22), PEARL, 1, name="head")
    horn((0, -0.7, 2.5), (0, -1, -0.45), 0.55, 0.11, GOLD, bend=(0, -0.2, -0.55), segs=5, n=6, name="beak")
    for s in (-1, 1):
        eye((s * 0.15, -0.65, 2.58), 0.055, SKY, (s * 0.6, -1, 0), glow=True, slant=0.6)
        horn((s * 0.1, -0.35, 2.7), (s * 0.4, 0.9, 0.9), 0.7, 0.04, GOLD, bend=(s * 0.1, 0.4, 0.2), segs=5, n=5, name="crest")
    torus((0, -0.45, 2.15), 0.3, 0.05, GOLD, normal=(0, 0.3, 1), n=18, m=5, name="gorget")
    for s in (-1, 1):                                                            # huge raised wings, feather-blades
        P("Arm", s)
        ball((s * 0.42, -0.1, 2.2), (0.2, 0.2, 0.18), GOLD, 1, name="pauldron")
        for k in range(8):
            blade((s * 0.45, 0.0 + 0.1 * k, 2.2 - 0.04 * k), (s * 1.0, 0.45 + 0.1 * k, 0.9 - 0.18 * k), (0, 0, 1), 2.0 - 0.12 * k, 0.24, PEARL if k % 2 else MAR, th=0.02, belly=0.5, name="primary")
        for k in range(4):
            blade((s * 0.45, -0.05, 2.25 - 0.08 * k), (s * 1.0, 0.1, 0.5 - 0.1 * k), (0, 0, 1), 1.0, 0.2, GOLD, th=0.025, belly=0.5, name="goldcovert")
        P("Leg", s)
        tube([(s * 0.25, 0.8, 1.45), (s * 0.4, 1.2, 0.85), (s * 0.32, 0.9, 0.55), (s * 0.3, 1.0, 0.05)], [(0.2, 0.18), (0.13, 0.12), (0.08, 0.08), (0.07, 0.07)], PEARL, n=7, name="hindleg")
        for k in (-1, 0, 1):
            horn((s * 0.3 + k * 0.06, 0.95, 0.05), (k * 0.2, -1, -0.05), 0.3, 0.035, GOLD, name="talon")
    tube([(0.0, -0.3, 1.7), (0, -0.7, 1.2), (0, -0.85, 0.7)], [(0.1, 0.1), (0.07, 0.07), (0.05, 0.05)], GOLD_D, n=6, name="eaglelegL")
    P("Tail")
    for k in range(7):
        a = (k - 3) * 0.2
        blade((0, 1.0, 1.4), (math.sin(a), 1.0, 0.1), (0, 0, 1), 1.1, 0.2, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="tailfeather")
    for k in range(3):                                                            # arrows of light held in a quiver at the flank
        line((0.5 + 0.06 * k, 0.5, 1.55), (0.55 + 0.06 * k, 0.45, 2.3), 0.025, SKY)
    ball((0.6, 0.45, 2.35), 0.05, GLOW_G, 1, name="arrowtip")


# ================================================================ C  AURELANCE  (melee charger)
def aurelance():
    tube([(0, 1.2, 1.55), (0, 0.2, 1.65), (0, -0.6, 1.75)], [(0.3, 0.4), (0.38, 0.5), (0.34, 0.46)], PEARL, n=12, jit=0.015, name="body")
    for i in range(6):
        blade((0, 0.95 - i * 0.28, 2.0 - 0.02 * i), (0, -0.1, -1), (1, 0, 0), 0.75, 0.62, GOLD if i % 2 == 0 else MAR_D, th=0.05, belly=0.55, name="barding")
    blade((0, -0.75, 1.55), (0, -0.3, -1), (1, 0, 0), 0.75, 0.62, GOLD, th=0.08, belly=0.5, name="chestplate")
    ball((0, -0.95, 1.55), (0.12, 0.05, 0.12), SKY, 1, name="chestgem")
    P("Head")
    tube([(0, -0.8, 2.1), (0, -1.2, 2.45), (0, -1.55, 2.5), (0, -2.1, 2.2)], [(0.2, 0.22), (0.2, 0.22), (0.17, 0.2), (0.1, 0.12)], PEARL, n=9, name="head")
    blade((0, -1.5, 2.55), (0, -1, 0.1), (1, 0, 0), 0.7, 0.28, GOLD, th=0.04, belly=0.5, name="chamfron")
    horn((0, -1.65, 2.7), (0, -1, 0.45), 2.2, 0.09, GLOW_G, bend=(0, 0, 0), segs=9, n=6, twist=2.5, name="lancehorn")
    for s in (-1, 1):
        eye((s * 0.17, -1.45, 2.58), 0.05, SKY, (s * 0.6, -1, 0), glow=True, slant=0.5)
        horn((s * 0.12, -1.0, 2.5), (s * 0.3, 0.2, 1), 0.35, 0.035, GOLD, name="ear")
    for k in range(9):                                                            # mane of flame-feathers
        blade((0, -0.95 - 0.02 * k, 2.35 - 0.08 * k), (0.0, 0.7, 0.35 - 0.12 * k), (1, 0, 0), 0.6, 0.15, GOLD if k % 2 else SKY_S, th=0.02, belly=0.5, name="manefeather")
    for pos, nm in (((-1, 0.9), "0L"), ((1, 0.9), "0R"), ((-1, -0.55), "1L"), ((1, -0.55), "1R")):
        s, y = pos
        P("Leg" + nm[0], s)
        tube([(s * 0.3, y, 1.5), (s * 0.34, y + 0.15, 0.85), (s * 0.3, y + 0.1, 0.1)], [(0.16, 0.15), (0.1, 0.09), (0.08, 0.08)], PEARL, n=7, name="leg")
        blade((s * 0.34, y, 0.7), (0, -1, 0), (1, 0, 0), 0.3, 0.26, GOLD, th=0.05, name="greave")
        ball((s * 0.3, y + 0.1, 0.06), (0.12, 0.14, 0.08), GOLD, 1, name="hoof")
    P("Tail")
    for k in range(7):
        a = (k - 3) * 0.14
        blade((0, 1.2, 1.55), (math.sin(a), 1.0, -0.5), (0, 0, 1), 1.3, 0.17, PEARL if k % 2 else SKY_S, th=0.02, belly=0.5, name="tail")


# ================================================================ D  HALOWYRM  (ranged winged serpent)
def halowyrm():
    pts = [(0, 3.2, 0.3), (0.5, 2.3, 0.4), (-0.4, 1.3, 0.45), (0.2, 0.4, 0.8), (0, -0.2, 1.5), (0, -0.5, 2.3), (0, -0.7, 2.9)]
    rad = [(0.1, 0.1), (0.22, 0.2), (0.3, 0.28), (0.34, 0.32), (0.3, 0.3), (0.24, 0.24), (0.2, 0.2)]
    tube(pts, rad, PEARL, n=12, jit=0.01, name="body")
    for i in range(1, 6):                                                         # gold belly bands and dorsal plates
        p = Vector(pts[i])
        torus(p, rad[i][0] * 1.05, 0.03, GOLD, normal=(0, 1, 0.2), n=18, m=4, name="band")
        blade(p + V(0, 0.0, rad[i][0] * 1.0), (0, 0.1, 1), (1, 0, 0), 0.3, 0.32, MAR_D, th=0.05, belly=0.5, name="dorsal")
    P("Head")
    ball((0, -0.78, 3.0), (0.22, 0.3, 0.2), PEARL, 1, name="head")
    tube([(0, -0.9, 3.0), (0, -1.2, 2.95), (0, -1.45, 2.88)], [(0.14, 0.1), (0.11, 0.08), (0.06, 0.05)], MAR, n=8, name="snout")
    for s in (-1, 1):
        eye((s * 0.14, -1.0, 3.1), 0.05, SKY, (s * 0.5, -1, 0), glow=True, slant=0.5)
        horn((s * 0.1, -0.65, 3.12), (s * 0.5, 0.9, 0.5), 0.8, 0.045, GOLD, bend=(s * 0.1, 0.4, -0.2), segs=6, n=5, name="horn")
        for k in range(3):
            blade((s * 0.17, -0.75 + 0.1 * k, 2.95 - 0.05 * k), (s * 0.4, 0.9, -0.2), (0, 0, 1), 0.5 - 0.08 * k, 0.1, SKY_S, th=0.02, name="fin")
    torus((0, -0.45, 3.1), 0.62, 0.05, GLOW_G, normal=(0, 1, 0.1), n=34, m=6, name="halo")                       # halo behind the head
    for s in (-1, 1):
        P("Arm", s)
        for k in range(6):
            blade((s * 0.25, -0.35 + 0.08 * k, 2.3 - 0.05 * k), (s * 1.0, 0.6 + 0.1 * k, 0.8 - 0.2 * k), (0, 0, 1), 1.6 - 0.1 * k, 0.2, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="wing")
    P("Tail")
    for k in range(4):
        blade((0, 3.2 - 0.05 * k, 0.3), (0.0, 1.0, 0.5 - 0.2 * k), (1, 0, 0), 0.8 - 0.1 * k, 0.15, GOLD if k % 2 else SKY_S, th=0.02, belly=0.5, name="tailfan")
    ball((0, -0.45, 3.1), (0.1, 0.1, 0.1), GLOW_G, 1, name="halogem")


# ================================================================ E  BASTION AUROCHS  (melee tank)
def aurochs():
    tube([(0, 1.3, 1.9), (0, 0.2, 2.3), (0, -0.8, 2.45)], [(0.8, 0.7), (1.0, 0.95), (0.9, 0.85)], MAR, n=12, jit=0.02, name="body")
    ball((0, -0.4, 3.15), (1.15, 1.0, 0.55), GOLD_D, 1, name="hump")
    for s in (-1, 1):                                                            # wing-shaped pauldron shields
        for k in range(5):
            blade((s * 0.9, -0.3, 3.3 - 0.15 * k), (s * 0.6, 0.5, -0.5 - 0.35 * k), (0, 1, 0), 1.5 - 0.1 * k, 0.5, GOLD if k % 2 == 0 else PEARL, th=0.06, belly=0.5, name="pauldronfeather")
        blade((s * 1.0, 0.4, 2.5), (s * 0.2, 0, -1), (0, 1, 0), 1.3, 1.1, MAR_D, th=0.1, belly=0.45, name="flankshield")
        line((s * 1.05, 0.9, 2.0), (s * 1.05, -0.2, 2.6), 0.06, SKY)
    for i in range(4):
        blade((0, 1.0 - i * 0.5, 3.0), (0, 0, -1), (1, 0, 0), 0.6, 1.4 - 0.1 * i, PEARL if i % 2 else MAR_D, th=0.1, belly=0.5, name="saddleplate")
    ball((0, -1.2, 2.05), (0.7, 0.3, 0.7), GOLD, 1, name="chestarmor")
    ball((0, -1.5, 2.1), (0.2, 0.06, 0.2), SKY, 1, name="chestgem")
    P("Head")
    tube([(0, -0.9, 2.5), (0, -1.5, 2.25), (0, -2.05, 1.85)], [(0.55, 0.5), (0.45, 0.45), (0.3, 0.3)], MAR, n=10, name="head")
    blade((0, -1.7, 2.3), (0, -1, 0.1), (1, 0, 0), 0.9, 0.5, GOLD, th=0.07, name="faceplate")
    ball((0, -2.15, 1.82), (0.26, 0.15, 0.2), GOLD_D, 1, name="muzzle")
    for s in (-1, 1):
        eye((s * 0.3, -1.5, 2.45), 0.065, SKY, (s * 0.5, -1, 0), glow=True, slant=0.4)
        horn((s * 0.4, -1.15, 2.55), (s * 1.0, -0.2, 0.5), 2.1, 0.17, GOLD, bend=(s * -0.6, -0.9, 0.9), segs=8, n=8, name="horn")
        horn((s * 0.4, -1.15, 2.55), (s * 1.0, -0.2, 0.5), 1.8, 0.06, GLOW_G, bend=(s * -0.6, -0.9, 0.9), segs=8, n=5, name="hornglow")
    for pos, nm in (((-1, 0.9), "0L"), ((1, 0.9), "0R"), ((-1, -0.8), "1L"), ((1, -0.8), "1R")):
        s, y = pos
        P("Leg" + nm[0], s)
        tube([(s * 0.65, y, 1.9), (s * 0.7, y, 1.0), (s * 0.72, y, 0.12)], [(0.38, 0.36), (0.3, 0.28), (0.34, 0.36)], MAR_D, n=8, name="leg")
        blade((s * 0.72, y - 0.15, 0.9), (0, -1, 0), (1, 0, 0), 0.8, 0.7, GOLD, th=0.07, name="greave")
        ball((s * 0.72, y, 0.08), (0.34, 0.4, 0.1), GOLD_D, 1, name="hoof")
    P("Tail")
    tube([(0, 1.3, 2.0), (0, 1.9, 1.4)], [(0.2, 0.2), (0.08, 0.08)], MAR_D, n=7, name="tail")
    for k in range(5):
        blade((0, 1.95, 1.35), (math.sin((k - 2) * 0.3), 0.3, -0.7), (0, 0, 1), 0.7, 0.14, GOLD if k % 2 else PEARL, th=0.02, name="tailtuft")


# ================================================================ F  SUNWHEEL OWL  (ranged chakram thrower)
def sunwheelowl():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.2, 0.05, 1.25), (s * 0.24, 0.1, 0.6), (s * 0.24, -0.05, 0.05)], [(0.12, 0.1), (0.08, 0.08), (0.07, 0.07)], GOLD_D, n=6, name="leg")
        for k in (-1, 0, 1):
            horn((s * 0.24 + k * 0.06, -0.1, 0.04), (k * 0.2, -1, -0.05), 0.3, 0.035, GOLD, name="talon")
    P("Body")
    tube([(0, 0.2, 1.3), (0, 0, 2.0), (0, -0.1, 2.9)], [(0.38, 0.32), (0.44, 0.38), (0.34, 0.3)], PEARL, n=12, jit=0.015, name="body")
    for k in range(7):
        blade((0, -0.28, 1.4 + 0.2 * k), (0, -0.3, -1), (1, 0, 0), 0.4, 0.42 - 0.025 * k, PEARL if k % 2 else MAR, th=0.02, belly=0.5, name="breastfeather")
    ball((0, -0.3, 2.55), (0.36, 0.15, 0.3), GOLD, 1, name="gorget")
    ball((0, -0.45, 2.55), (0.1, 0.04, 0.1), SKY, 1, name="gorgetgem")
    P("Head")
    ball((0, -0.15, 3.15), (0.36, 0.3, 0.32), PEARL, 1, name="head")
    for s in (-1, 1):                                                            # facial disc and ear-tuft blades
        ball((s * 0.15, -0.38, 3.2), (0.17, 0.05, 0.17), MAR, 1, name="facedisc")
        eye((s * 0.15, -0.42, 3.22), 0.085, SKY, (s * 0.4, -1, 0), glow=True)
        horn((s * 0.2, -0.05, 3.4), (s * 0.5, 0.2, 1), 0.8, 0.06, GOLD, bend=(s * 0.1, 0.1, 0.0), segs=5, n=5, name="eartuft")
    horn((0, -0.44, 3.1), (0, -1, -0.5), 0.2, 0.06, GOLD, name="beak")
    blade((0, -0.1, 3.5), (0, -0.2, 1), (1, 0, 0), 0.45, 0.14, GOLD, th=0.04, name="helmcrest")
    P("ArmR")                                                                    # wing arm raised, holding the great chakram
    for k in range(6):
        blade((0.38, 0.0, 2.7 - 0.05 * k), (1.0, 0.3, 0.4 - 0.2 * k), (0, 0, 1), 1.5 - 0.1 * k, 0.2, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="wingR")
    P("Arm", 1)
    torus((1.6, -0.5, 2.5), 0.75, 0.08, GOLD, normal=(0, 1, 0.1), n=36, m=6, name="chakram")
    torus((1.6, -0.5, 2.5), 0.5, 0.04, GLOW_G, normal=(0, 1, 0.1), n=30, m=5, name="chakraminner")
    for k in range(8):
        a = math.tau * k / 8
        blade((1.6 + math.cos(a) * 0.75, -0.5, 2.5 + math.sin(a) * 0.75), (math.cos(a), 0, math.sin(a)), (0, 1, 0), 0.3, 0.1, GOLD, th=0.03, name="chakramblade")
    P("ArmL")
    for k in range(6):
        blade((-0.38, 0.0, 2.7 - 0.05 * k), (-1.0, 0.4, -0.1 - 0.2 * k), (0, 0, 1), 1.5 - 0.1 * k, 0.2, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="wingL")
    P("Tail")
    for k in range(5):
        blade((0, 0.3, 1.3), (math.sin((k - 2) * 0.25), 0.6, -0.8), (0, 0, 1), 0.9, 0.17, PEARL if k % 2 else GOLD, th=0.02, name="tail")


ROW = [(valorlion, "A_Valorlion", -5.6, 9.0, 12, "A  VALORLION", "armored winged lion - melee"),
       (skyhawk, "B_Skyhawk", 0.0, 9.0, 16, "B  SKYHAWK", "griffin archer - ranged"),
       (aurelance, "C_Aurelance", 5.6, 9.0, 14, "C  AURELANCE", "lance-horned charger - melee"),
       (halowyrm, "D_Halowyrm", -5.6, -2.5, 18, "D  HALOWYRM", "winged serpent - ranged"),
       (aurochs, "E_Aurochs", 0.0, -2.5, 16, "E  BASTION AUROCHS", "shield-winged bull - melee tank"),
       (sunwheelowl, "F_Sunwheelowl", 5.6, -2.5, 8, "F  SUNWHEEL OWL", "chakram-throwing owl - ranged")]
for fn, name, x, y, yaw, lab, sub in ROW:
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


floor_m = M("s7Floor", (0.30, 0.36, 0.42), 0.95)
pad_m = M("s7Pad", (0.55, 0.52, 0.46), 0.9)
title_m = M("s5Title", (1.0, 0.9, 0.75), 0.5, 0, 1.2)
flat("STAGE_ground", [(-60, -40, -0.02), (60, -40, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in ROW:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 2.7, y + math.sin(TAU * i / 48) * 2.7, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 3.9, 0.34, title_m)
    label("STAGE_s_" + name, sub, x, y - 4.4, 0.22, title_m)
world = sc.world or bpy.data.worlds.new("F7R1_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.30, 0.42, 0.62, 1)
bg.inputs[1].default_value = 0.45
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 2.0, (1.0, 0.96, 0.88)), ("STAGE_fill", (68, 0, 50), 0.45, (0.75, 0.85, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 2.2, (1.0, 0.85, 0.6))):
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
    if globals().get("NO_RENDER"):
        return
    names = [r[1] for r in ROW]
    for o in sc.objects:
        top = o.parent.name if o.parent else o.name
        owner = next((n for n in names if top == n or o.name.endswith("_" + n)), None)
        o.hide_render = bool(only and owner and owner not in only)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=sc.name)


shot(camera("cam_all", (0, 3.5, 1.5), 40, 34, 50), "roster_all.png", 2600, 1500)
for nm, tx, ty, az, tz in (("A_Valorlion", -5.6, 9.0, 20, 1.0), ("B_Skyhawk", 0.0, 9.0, 22, 1.2), ("C_Aurelance", 5.6, 9.0, -15, 1.2),
                           ("D_Halowyrm", -5.6, -2.5, 20, 1.2), ("E_Aurochs", 0.0, -2.5, 22, 2.0), ("F_Sunwheelowl", 5.6, -2.5, -15, 2.2)):
    shot(camera("cam_" + nm, (tx, ty - 0.3, tz), 14.5, 10, 50, az), "close_%s.png" % nm, 1500, 1100, [nm])
for o in sc.objects:
    o.hide_render = False
print("F7 v1 built")
