"""
Aetherspire Online - FLOOR 7 (Aether Sanctum) monster concepts v1, F1-lineup method (user 2026-12-10: "3" = start Floor 7).
Theme: white marble + gold + sky-aether glow (garden of the angel guardians). Six NEW anatomies, one melee + one ranged per zone:
 Z1 Garden Terraces : A GILDHOUND (melee, long-legged marble hound)    B PRISMOTH (ranged, stained-glass moth)
 Z2 Mirror Canals   : C PLINTH WARDEN (melee, broken statue biped)     D LYRECRANE (ranged, long-legged crane + lyre tail)
 Z3 Halo Court      : E SPIREBEARER (melee tank, tusked spire-carrier) F OPHAN EYE (ranged, floating gimbal rings)
Output -> Assets/Blender/Floor7Rework/v1.
"""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
_head = _src[:_src.index("# ------------------------------------------------------------------ slimes")].replace('SCENE = "F1Rework"', 'SCENE = "F7Rework1"')
exec(_head)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor7Rework", "v1")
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


# ================================================================ A  GILDHOUND
def gildhound():
    tube([(0, 0.95, 1.05), (0, 0.2, 1.12), (0, -0.55, 1.2)], [(0.34, 0.40), (0.42, 0.46), (0.36, 0.40)], MAR, n=12, jit=0.02, name="body")
    for i in range(6):                                                           # gold-edged rib plates
        y = 0.75 - i * 0.26
        blade((0, y, 1.5 - 0.02 * i), (0, -0.1, -1), (1, 0, 0), 0.62, 0.50 - 0.02 * i, MAR_D if i % 2 else MAR, th=0.05, belly=0.55, name="plate")
        line((-0.2, y - 0.02, 1.55), (0.2, y - 0.02, 1.55), 0.025, GOLD)
    ball((0, -0.35, 1.0), (0.32, 0.30, 0.2), SKY_S, 1, name="chestglow")
    P("Head")
    tube([(0, -0.55, 1.28), (0, -1.05, 1.32), (0, -1.6, 1.15)], [(0.22, 0.24), (0.22, 0.2), (0.12, 0.1)], MAR, n=10, name="head")
    ball((0, -1.66, 1.13), 0.07, GOLD, 1, name="nose")
    for s in (-1, 1):
        eye((s * 0.16, -1.08, 1.42), 0.05, SKY, (s * 0.5, -1, 0.1), glow=True, slant=0.3)
        blade((s * 0.14, -0.7, 1.5), (s * 0.55, 0.8, 0.9), (0, 0, 1), 0.7, 0.18, PEARL, th=0.025, belly=0.5, name="earfeather")
    ball((0, -0.62, 1.12), (0.30, 0.1, 0.28), GOLD, 1, name="collar")
    torus((0, -0.6, 1.3), 0.30, 0.04, GOLD, normal=(0, 1, 0.1), n=22, m=5, name="collarring")
    P("Jaw")
    tube([(0, -0.9, 1.1), (0, -1.3, 1.05), (0, -1.5, 1.03)], [(0.12, 0.1), (0.09, 0.07), (0.05, 0.04)], MAR_D, n=7, name="jaw")
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.30, -0.3, 1.0), (s * 0.34, -0.75, 0.55), (s * 0.30, -0.7, 0.06)], [(0.16, 0.14), (0.1, 0.09), (0.08, 0.08)], MAR, n=8, name="foreleg")
        for k in (-1, 0, 1):
            horn((s * 0.30 + k * 0.05, -0.8, 0.05), (k * 0.2, -1, -0.05), 0.2, 0.03, GOLD, name="claw")
        P("Leg", s)
        tube([(s * 0.30, 0.75, 1.0), (s * 0.4, 1.05, 0.55), (s * 0.32, 0.7, 0.35), (s * 0.30, 0.85, 0.05)], [(0.2, 0.18), (0.12, 0.1), (0.07, 0.07), (0.07, 0.07)], MAR, n=8, name="hindleg")
        for k in (-1, 0, 1):
            horn((s * 0.30 + k * 0.05, 0.75, 0.05), (k * 0.2, -1, -0.05), 0.2, 0.03, GOLD, name="claw")
    P("Tail")
    for k in range(7):                                                            # tail of white feathers
        a = (k - 3) * 0.2
        blade((0, 1.0, 1.1), (math.sin(a), 1.0, 0.45 + 0.1 * (k % 2)), (0, 0, 1), 1.0 - 0.05 * abs(k - 3), 0.16, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="tailfeather")


# ================================================================ B  PRISMOTH
def prismoth():
    tube([(0, 0.45, 1.5), (0, 0, 1.6), (0, -0.45, 1.7)], [(0.14, 0.14), (0.2, 0.2), (0.15, 0.15)], PEARL, n=10, name="thorax")
    tube([(0, 0.45, 1.5), (0, 0.85, 1.3), (0, 1.3, 1.1)], [(0.14, 0.14), (0.12, 0.12), (0.05, 0.05)], MAR, n=8, name="abdomen")
    for i in range(4):
        torus((0, 0.55 + i * 0.2, 1.45 - i * 0.1), 0.12 - i * 0.015, 0.02, GOLD, normal=(0, 1, 0), n=14, m=4, name="abdband")
    P("Head")
    ball((0, -0.6, 1.72), (0.14, 0.14, 0.13), PEARL, 1, name="head")
    for s in (-1, 1):
        eye((s * 0.1, -0.72, 1.76), 0.07, SKY, (s * 0.6, -1, 0), glow=True)
        horn((s * 0.05, -0.7, 1.84), (s * 0.5, -0.6, 1.0), 0.6, 0.015, GOLD, bend=(s * 0.2, -0.3, 0.1), segs=5, n=4, name="antenna")
        ball((s * 0.3, -1.1, 2.3), 0.035, GLOW_G, 1, name="anttip")
    tube([(0, -0.7, 1.64), (0, -0.95, 1.5), (0, -1.1, 1.3)], [0.03, 0.025, 0.015], GOLD, n=5, name="proboscis")
    for s in (-1, 1):                                                            # four large stained-glass wings
        P("Arm", s)
        for j, (ln, wd, tilt, mat) in enumerate(((1.7, 1.2, 0.5, GLASS_B), (1.3, 0.9, -0.2, GLASS_R))):
            blade((s * 0.15, -0.05 + 0.3 * j, 1.65 - 0.18 * j), (s * 1.0, -0.2 + 0.6 * j, tilt), (0, 0, 1), ln, wd, mat, th=0.015, belly=0.5, name="wing")
            blade((s * 0.15, -0.05 + 0.3 * j, 1.65 - 0.18 * j), (s * 1.0, -0.2 + 0.6 * j, tilt), (0, 0, 1), ln, 0.05, GOLD, th=0.03, belly=0.5, name="wingspar")
            for k in range(1, 4):
                blade((s * 0.15 + s * k * 0.3, -0.1 + 0.3 * j, 1.65 - 0.18 * j), (0, 0.1, 1), (1, 0, 0), 0.4, 0.03, GOLD, th=0.02, name="wingrib")
            ball((s * (0.15 + ln * 0.5), 0.1 + 0.3 * j, 1.65 - 0.18 * j + tilt * ln * 0.3), 0.1, GLASS_G, 1, name="eyespot")
    for s in (-1, 1):
        P("Leg", s)
        for j in range(3):
            tube([(s * 0.1, -0.3 + j * 0.3, 1.45), (s * 0.28, -0.35 + j * 0.3, 1.1), (s * 0.3, -0.35 + j * 0.3, 0.75)], [0.03, 0.025, 0.02], MAR_D, n=5, name="leg")
    P("Tail")
    ball((0, 1.35, 1.08), (0.07, 0.07, 0.07), SKY, 1, name="stinger")


# ================================================================ C  PLINTH WARDEN
def plinthwarden():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.38, 0.0, 1.65), (s * 0.42, 0.05, 0.9), (s * 0.42, 0.0, 0.1)], [(0.3, 0.28), (0.24, 0.22), (0.28, 0.32)], MAR, n=8, name="leg")
        blade((s * 0.42, -0.2, 0.85), (0, -1, 0), (1, 0, 0), 0.45, 0.4, GOLD_D, th=0.06, name="greave")
        ball((s * 0.42, -0.05, 0.08), (0.3, 0.46, 0.1), MAR_D, 1, name="foot")
    P("Body")
    ball((0, 0, 1.8), (0.55, 0.4, 0.3), GOLD_D, 1, name="hips")
    tube([(0, 0.05, 1.85), (0, -0.05, 2.6), (0, -0.05, 3.2)], [(0.50, 0.40), (0.58, 0.44), (0.62, 0.42)], MAR, n=12, jit=0.02, name="torso")
    for z in (2.2, 2.55, 2.9):                                                   # fluted-column grooves
        for s in (-0.4, -0.15, 0.15, 0.4):
            line((s, -0.43, z - 0.12), (s, -0.43, z + 0.12), 0.03, MAR_D)
    ball((0, -0.36, 2.65), (0.2, 0.1, 0.2), SKY, 1, name="breastgem")
    torus((0, -0.36, 2.65), 0.26, 0.04, GOLD, normal=(0, -1, 0), n=18, m=5, name="gemring")
    ball((0, 0, 3.15), (0.95, 0.45, 0.30), MAR_D, 1, name="shoulders")
    P("Head")
    tube([(0, -0.1, 3.3), (0, -0.1, 3.7)], [(0.26, 0.24), (0.22, 0.2)], MAR, n=8, name="head")                 # helmeted, faceless
    blade((0, -0.32, 3.55), (0, -1, 0), (1, 0, 0), 0.42, 0.06, SKY, th=0.02, name="visorslit")
    blade((0, 0.0, 3.7), (0, -0.2, 1), (1, 0, 0), 0.6, 0.12, GOLD, th=0.04, belly=0.5, name="crest")
    P("ArmR")                                                                    # the great marble sword, broken
    tube([(0.85, 0.0, 3.1), (1.2, -0.35, 2.35), (1.2, -0.75, 1.75)], [(0.28, 0.26), (0.22, 0.2), (0.17, 0.16)], MAR, n=8, name="armR")
    blade((1.2, -0.85, 1.75), (0, -0.2, 1), (1, 0, 0), 2.4, 0.38, MAR_D, th=0.1, belly=0.2, name="greatsword")
    line((1.2, -0.9, 1.9), (1.2, -0.95, 3.9), 0.05, SKY)
    blade((1.2, -0.85, 1.7), (1, 0, 0), (0, 0, 1), 0.7, 0.12, GOLD, th=0.1, name="guard")
    P("ArmL")
    tube([(-0.85, 0.0, 3.1), (-1.1, -0.25, 2.4), (-1.0, -0.55, 1.95)], [(0.24, 0.22), (0.2, 0.18), (0.16, 0.15)], MAR, n=8, name="armL")
    blade((-1.1, -0.65, 2.1), (0, -1, 0), (1, 0, 0), 1.0, 0.9, GOLD, th=0.08, belly=0.4, name="tower")   # kite shield
    ball((-1.1, -0.76, 2.1), (0.17, 0.05, 0.17), SKY, 1, name="shieldgem")
    for k in range(4):                                                            # crack lines of light
        line((0.1 * k - 0.15, -0.44, 2.2 + 0.2 * k), (0.1 * k + 0.1, -0.44, 2.35 + 0.2 * k), 0.025, SKY)


# ================================================================ D  LYRECRANE
def lyrecrane():
    tube([(0, 0.45, 2.0), (0, 0, 2.15), (0, -0.4, 2.25)], [(0.22, 0.28), (0.28, 0.34), (0.2, 0.24)], PEARL, n=10, name="body")
    P("Head")
    tube([(0, -0.4, 2.25), (0, -0.6, 2.9), (0, -0.8, 3.5), (0, -1.0, 3.9)], [0.1, 0.075, 0.06, 0.07], PEARL, n=8, name="neck")
    tube([(0, -1.0, 3.9), (0, -1.5, 3.85), (0, -2.0, 3.7)], [(0.1, 0.1), (0.07, 0.07), (0.03, 0.03)], GOLD, n=7, name="beak")
    for s in (-1, 1):
        eye((s * 0.09, -1.1, 3.95), 0.045, SKY, (s * 0.6, -1, 0), glow=True)
    for k in range(5):
        horn((0, -0.95 + 0.04 * k, 3.95), (0, 0.3 + 0.1 * k, 1 - 0.1 * k), 0.55 - 0.05 * k, 0.015, GOLD, bend=(0, 0.3, 0), segs=4, n=4, name="crestfeather")
    ball((0, -1.15, 3.7), (0.05, 0.05, 0.15), SKY_S, 1, name="throatglow")
    for s in (-1, 1):
        P("Arm", s)                                                              # folded wings, long primaries
        for k in range(6):
            blade((s * 0.2, 0.15 - 0.12 * k, 2.3 - 0.04 * k), (s * 0.5, 1.0, -0.6 - 0.1 * k), (0, 0, 1), 1.4 - 0.1 * k, 0.15, PEARL if k % 2 else MAR, th=0.02, belly=0.5, name="primary")
        for k in range(3):
            blade((s * 0.2, 0.3 - 0.1 * k, 2.4), (s * 0.5, 0.6, -0.3), (0, 0, 1), 0.6, 0.12, GOLD, th=0.02, name="goldcovert")
        P("Leg", s)
        tube([(s * 0.14, 0.1, 2.0), (s * 0.18, 0.15, 1.2), (s * 0.18, -0.05, 0.6), (s * 0.2, -0.05, 0.05)], [(0.07, 0.07), (0.05, 0.05), (0.045, 0.045), (0.04, 0.04)], GOLD_D, n=6, name="leg")
        for k in (-1, 0, 1):
            horn((s * 0.2 + k * 0.05, -0.1, 0.04), (k * 0.3, -1, -0.05), 0.28, 0.02, GOLD, name="toe")
    P("Tail")                                                                    # the lyre tail
    tube([(0, 0.45, 2.0), (0, 0.9, 1.9)], [(0.12, 0.1), (0.07, 0.07)], PEARL, n=7, name="tailbase")
    for s in (-1, 1):
        horn((s * 0.05, 0.9, 1.9), (s * 0.6, 0.7, 1.0), 1.5, 0.05, GOLD, bend=(s * 0.5, 0.3, 0.6), segs=8, n=6, name="lyrearm")
    for k in range(7):
        x = (k - 3) * 0.17
        line((x, 1.25, 2.05 + 0.06 * (3 - abs(k - 3))), (x, 1.5, 3.0 - 0.05 * abs(k - 3)), 0.015, SKY)
    ball((0, 1.5, 3.0), 0.05, GLOW_G, 1, name="lyregem")


# ================================================================ E  SPIREBEARER
def spirebearer():
    for pos, nm in (((-1, 0.8), "0L"), ((1, 0.8), "0R"), ((-1, -0.7), "1L"), ((1, -0.7), "1R")):
        s, y = pos
        P("Leg" + nm[0], s)
        tube([(s * 0.65, y, 1.8), (s * 0.7, y, 0.9), (s * 0.72, y, 0.12)], [(0.38, 0.36), (0.32, 0.3), (0.38, 0.4)], MAR_D, n=8, name="leg")
        torus((s * 0.7, y, 0.6), 0.34, 0.05, GOLD, normal=(0, 0, 1), n=14, m=5, name="legband")
    tube([(0, 1.3, 2.3), (0, 0.3, 2.45), (0, -0.7, 2.4)], [(0.8, 0.7), (0.95, 0.85), (0.85, 0.75)], MAR, n=12, jit=0.02, name="body")
    for i in range(4):
        blade((0, 1.0 - i * 0.55, 3.0), (0, 0, -1), (1, 0, 0), 0.5, 1.5 - 0.1 * i, MAR_D if i % 2 else PEARL, th=0.1, belly=0.5, name="saddleplate")
    for s in (-1, 1):
        line((s * 0.95, 0.9, 2.2), (s * 0.95, -0.4, 2.5), 0.05, SKY)
    crystal((0, 0.2, 3.1), (0, 0, 1), 3.2, 0.3, PEARL, 6, name="spire")                                   # the cathedral spire on its back
    crystal((0, 0.2, 3.1), (0.02, 0, 1), 3.0, 0.1, GOLD, 6, name="spirecore")
    for k in range(3):
        torus((0, 0.2, 3.7 + k * 0.75), 0.36 - 0.07 * k, 0.04, GOLD, normal=(0, 0, 1), n=16, m=5, name="spiresring")
    ball((0, 0.2, 6.4), 0.18, GLOW_G, 1, name="spiretip")
    for s in (-1, 1):
        crystal((s * 0.55, 0.7, 3.0), (s * 0.3, 0, 1), 1.2, 0.18, MAR, 5, name="minaret")
    P("Head")
    tube([(0, -0.7, 2.4), (0, -1.3, 2.2), (0, -1.9, 1.7)], [(0.5, 0.5), (0.4, 0.42), (0.2, 0.2)], MAR, n=10, name="head")
    for s in (-1, 1):
        eye((s * 0.3, -1.2, 2.5), 0.06, SKY, (s * 0.5, -1, 0), glow=True, slant=0.3)
        horn((s * 0.22, -1.55, 1.95), (s * 0.4, -1, -0.3), 1.6, 0.13, GOLD, bend=(s * -0.3, -0.2, 0.9), segs=7, n=7, name="tusk")
        blade((s * 0.35, -1.0, 2.7), (s * 1.0, 0.1, -0.3), (0, 0, 1), 1.2, 0.5, PEARL, th=0.05, name="earplate")
    P("Tail")
    tube([(0, 1.3, 2.3), (0, 1.9, 2.0)], [(0.2, 0.2), (0.08, 0.08)], MAR_D, n=7, name="tail")
    ball((0, 1.95, 1.95), 0.14, SKY, 1, name="tailgem")


# ================================================================ F  OPHAN EYE
def ophaneye():
    ball((0, 0, 2.8), 0.34, SKY, 1, name="core")
    ball((0, -0.25, 2.8), (0.2, 0.06, 0.2), PEARL, 1, name="sclera")
    P("Head")
    ball((0, -0.3, 2.8), (0.09, 0.04, 0.09), NAVY, 1, name="pupil")
    for rr, nrm, col in ((1.0, (0, 1, 0), GOLD), (1.35, (1, 0, 0), MAR), (1.7, (0.7, 0.7, 0.2), GOLD_D)):
        torus((0, 0, 2.8), rr, 0.09, col, normal=nrm, n=40, m=6, name="gimbal")
    for k in range(10):                                                           # eyes studded round the outer ring
        t = math.tau * k / 10
        ball((math.cos(t) * 1.7, math.sin(t) * 0.14, 2.8 + math.sin(t) * 1.7 * 0.7), 0.075, SKY if k % 2 else GLOW_G, 1, name="ringeye")
    for s in (-1, 1):
        P("Arm", s)
        for k in range(5):
            blade((s * 0.38, 0.0, 2.9 - 0.06 * k), (s * 1.0, 0.45, 0.35 - 0.3 * k), (0, 0, 1), 1.4 - 0.1 * k, 0.17, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="wingblade")
    P("Tail")
    for k in range(6):
        a = k * 0.5 - 1.25
        horn((math.sin(a) * 0.15, 0.1, 2.5), (math.sin(a) * 0.5, 0.3, -1), 1.3 - 0.07 * k, 0.03, SKY_S, bend=(0, 0.2, 0), segs=5, n=4, name="trail")
    ball((0, 0, 0.9), (0.16, 0.16, 0.12), GLOW_G, 1, name="trailtip")


ROW = [(gildhound, "A_Gildhound", -5.6, 9.0, 12, "A  GILDHOUND", "long-legged marble hound - melee"),
       (prismoth, "B_Prismoth", 0.0, 9.0, 16, "B  PRISMOTH", "stained-glass moth - ranged"),
       (plinthwarden, "C_Plinthwarden", 5.6, 9.0, 14, "C  PLINTH WARDEN", "broken statue biped - melee"),
       (lyrecrane, "D_Lyrecrane", -5.6, -2.5, 18, "D  LYRECRANE", "crane with lyre tail - ranged"),
       (spirebearer, "E_Spirebearer", 0.0, -2.5, 16, "E  SPIREBEARER", "spire-carrier tusker - melee tank"),
       (ophaneye, "F_Ophaneye", 5.6, -2.5, 8, "F  OPHAN EYE", "floating gimbal rings - ranged")]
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
for nm, tx, ty, az, tz in (("A_Gildhound", -5.6, 9.0, 20, 1.0), ("B_Prismoth", 0.0, 9.0, 22, 1.2), ("C_Plinthwarden", 5.6, 9.0, -15, 1.2),
                           ("D_Lyrecrane", -5.6, -2.5, 20, 1.2), ("E_Spirebearer", 0.0, -2.5, 22, 2.0), ("F_Ophaneye", 5.6, -2.5, -15, 2.2)):
    shot(camera("cam_" + nm, (tx, ty - 0.3, tz), 14.5, 10, 50, az), "close_%s.png" % nm, 1500, 1100, [nm])
for o in sc.objects:
    o.hide_render = False
print("F7 v1 built")
