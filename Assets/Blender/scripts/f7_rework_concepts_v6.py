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
_head = _src[:_src.index("# ------------------------------------------------------------------ slimes")].replace('SCENE = "F1Rework"', 'SCENE = "F7Rework6"')
exec(_head)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor7Rework", "v6")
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




def leg_pair(hipx, hipz, kneez, mat, armor, w=0.17, foot=0.4, y=0.0):
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * hipx, y, hipz), (s * (hipx + 0.03), y - 0.08, kneez), (s * hipx, y, 0.08)], [(w, w * 0.9), (w * 0.75, w * 0.7), (w * 0.6, w * 0.6)], mat, n=8, name="leg")
        blade((s * (hipx + 0.03), y - 0.2, kneez), (0, -1, 0), (1, 0, 0), w * 2.4, w * 2.0, armor, th=0.05, name="kneeguard")
        blade((s * hipx, y - 0.12, kneez * 0.45), (0, -1, 0), (1, 0, 0), w * 2.0, w * 1.4, armor, th=0.04, name="greave")
        ball((s * hipx, y - foot * 0.3, 0.07), (w * 0.8, foot * 0.55, 0.08), armor, 1, name="boot")


def torso(z0, z1, w, mat, armor, gem=SKY, y=0.0):
    tube([(0, y, z0), (0, y - 0.02, (z0 + z1) / 2), (0, y, z1)], [(w * 0.8, w * 0.55), (w * 0.9, w * 0.6), (w, w * 0.62)], mat, n=10, jit=0.012, name="torso")
    blade((0, y - w * 0.58, z0 + (z1 - z0) * 0.5), (0, -0.3, 1), (1, 0, 0), (z1 - z0) * 0.7, w * 1.6, armor, th=0.07, belly=0.5, name="cuirass")
    ball((0, y - w * 0.72, z0 + (z1 - z0) * 0.58), (0.07, 0.03, 0.07), gem, 1, name="chestgem")
    ball((0, y, z0 - 0.02), (w * 0.85, w * 0.55, 0.12), armor, 1, name="belt")


def pauldrons(z, w, armor, y=0.0, size=0.2):
    for s in (-1, 1):
        ball((s * w, y, z), (size, size * 0.9, size * 0.7), armor, 1, name="pauldron")
        blade((s * w, y, z + 0.02), (s * 0.6, 0.0, -0.6), (0, 1, 0), size * 2.4, size * 1.6, armor, th=0.04, belly=0.5, name="pauldronplate")


def helm(z, r, armor, mat, visor=SKY, crest=True):
    ball((0, 0, z), (r, r * 1.05, r * 1.1), mat, 1, name="head")
    blade((0, -r * 1.0, z - 0.02), (0, -1, 0), (1, 0, 0), r * 1.7, r * 1.5, armor, th=0.04, belly=0.45, name="mask")
    blade((0, -r * 1.07, z + 0.02), (1, 0, 0), (0, 0, 1), r * 1.5, 0.035, visor, th=0.02, name="visorslit")
    for s in (-1, 1):
        blade((s * r * 0.9, 0.0, z + r * 0.4), (s * 0.7, 0.6, 0.7), (0, 0, 1), r * 2.6, r * 0.8, GOLD, th=0.03, belly=0.5, name="helmwing")
    if crest:
        blade((0, 0.0, z + r * 0.9), (0, -0.15, 1), (1, 0, 0), r * 1.9, r * 0.4, GOLD, th=0.04, belly=0.5, name="crest")


def wings(z, span, mat1, mat2, n=7, spread=1.0, y=0.25, lift=0.6):
    for s in (-1, 1):
        P("Tail" if s == 1 else "Tail")
        for k in range(n):
            blade((s * 0.25, y + 0.02 * k, z - 0.05 * k), (s * spread, 0.7 + 0.08 * k, lift - 0.22 * k), (0, 0, 1), span - 0.12 * k, 0.26, mat1 if k % 2 else mat2, th=0.02, belly=0.5, name="wing")


# ================================================================ A  DAWNBLADE  (melee, greatsword vanguard)
def dawnblade():
    leg_pair(0.20, 1.0, 0.55, PEARL, GOLD)
    P("Body")
    torso(1.0, 1.95, 0.30, PEARL, GOLD)
    pauldrons(1.95, 0.46, GOLD, size=0.24)
    P("Head")
    helm(2.2, 0.17, GOLD, PEARL)
    P("Arm", 1)
    tube([(0.46, 0.0, 1.9), (0.62, -0.2, 1.5), (0.5, -0.55, 1.35)], [(0.1, 0.1), (0.085, 0.08), (0.07, 0.07)], PEARL, n=7, name="armR")
    blade((0.5, -0.55, 1.45), (0, 0, 1), (1, 0, 0), 2.7, 0.28, MAR, th=0.08, belly=0.1, name="greatsword")                     # vertical greatsword
    line((0.5, -0.58, 1.5), (0.5, -0.58, 4.0), 0.04, SKY)
    blade((0.5, -0.55, 1.4), (1, 0, 0), (0, 0, 1), 0.7, 0.09, GOLD, th=0.07, name="crossguard")
    P("Arm", -1)
    tube([(-0.46, 0.0, 1.9), (-0.6, -0.15, 1.5), (-0.45, -0.45, 1.4)], [(0.1, 0.1), (0.085, 0.08), (0.07, 0.07)], PEARL, n=7, name="armL")
    ball((-0.45, -0.5, 1.4), (0.08, 0.08, 0.08), GOLD, 1, name="gauntlet")
    wings(1.85, 2.2, PEARL, GOLD, n=7, spread=1.0, lift=0.7)
    for k in range(5):
        blade((0, 0.2, 1.7 - 0.15 * k), (0, 1, -1.0), (1, 0, 0), 0.8, 0.4, SKY_S if k % 2 else PEARL, th=0.02, belly=0.5, name="cape")


# ================================================================ B  SKYARCHER  (ranged, light bow)
def skyarcher():
    leg_pair(0.14, 1.0, 0.55, NAVY, GOLD, w=0.12, y=0.05)
    P("Body")
    torso(1.0, 1.85, 0.2, NAVY, GOLD)
    pauldrons(1.85, 0.34, PEARL, size=0.15)
    P("Head")
    ball((0, 0, 2.08), (0.14, 0.15, 0.16), PEARL, 1, name="head")
    blade((0, -0.15, 2.08), (0, -1, 0), (1, 0, 0), 0.3, 0.26, MAR, th=0.03, name="hoodmask")
    for s in (-1, 1):
        eye((s * 0.06, -0.17, 2.1), 0.03, SKY, (s * 0.4, -1, 0), glow=True)
        blade((s * 0.12, 0.05, 2.15), (s * 0.5, 0.9, 0.5), (0, 0, 1), 0.9, 0.2, PEARL, th=0.02, belly=0.5, name="hairfeather")
    torus((0, 0.0, 2.35), 0.2, 0.025, GLOW_G, normal=(0, 0.1, 1), n=24, m=5, name="halo")
    P("Arm", -1)
    tube([(-0.34, 0.0, 1.8), (-0.55, -0.3, 1.6), (-0.7, -0.75, 1.65)], [(0.07, 0.07), (0.06, 0.06), (0.05, 0.05)], NAVY, n=6, name="armL")
    torus((-0.7, -0.75, 1.65), 1.35, 0.045, GOLD, normal=(1, 0, 0), n=40, m=5, arc=0.5, start=0.25, name="bow")                  # tall light-bow
    line((-0.7, -0.75, 0.5), (-0.7, -0.5, 2.8), 0.012, SKY)
    P("Arm", 1)
    tube([(0.34, 0.0, 1.8), (0.45, -0.3, 1.7), (0.2, -0.55, 1.65)], [(0.07, 0.07), (0.06, 0.06), (0.05, 0.05)], NAVY, n=6, name="armR")
    line((0.2, -0.55, 1.65), (-0.7, -0.7, 1.65), 0.025, SKY)
    ball((-0.7, -0.75, 1.65), (0.05, 0.05, 0.05), GLOW_G, 1, name="arrowhead")
    P("Tail")                                                                    # long hooded cloak with feather fringe
    for k in range(7):
        a = (k - 3) * 0.16
        blade((0, 0.15, 1.9), (math.sin(a), 0.9, -1.2), (0, 0, 1), 1.9 - 0.08 * abs(k - 3), 0.28, NAVY if k % 2 else PEARL, th=0.02, belly=0.5, name="cloak")
    wings(1.8, 1.4, PEARL, GOLD, n=5, spread=0.6, lift=1.0, y=0.3)


# ================================================================ C  BULWARK SERAPH  (melee tank, shield)
def bulwark():
    leg_pair(0.30, 0.95, 0.5, MAR, GOLD, w=0.26, foot=0.6)
    P("Body")
    torso(0.95, 2.05, 0.52, MAR, GOLD_D)
    pauldrons(2.05, 0.82, GOLD, size=0.42)
    P("Head")
    ball((0, 0, 2.35), (0.24, 0.25, 0.26), MAR, 1, name="head")
    blade((0, -0.26, 2.32), (0, -1, 0), (1, 0, 0), 0.5, 0.46, GOLD, th=0.05, name="faceguard")
    blade((0, -0.28, 2.38), (1, 0, 0), (0, 0, 1), 0.4, 0.045, SKY, th=0.02, name="visorslit")
    for s in (-1, 1):
        horn((s * 0.2, 0.0, 2.5), (s * 0.9, 0.0, 0.7), 0.7, 0.07, GOLD, bend=(0, 0, 0.6), segs=5, n=6, name="helmhorn")
    P("Arm", -1)                                                                 # giant tower shield wider than the body
    tube([(-0.82, 0.0, 2.0), (-1.0, -0.3, 1.6), (-0.95, -0.7, 1.4)], [(0.2, 0.2), (0.17, 0.17), (0.14, 0.14)], MAR, n=8, name="armL")
    blade((-1.0, -0.9, 0.5), (0, 0, 1), (1, 0, 0), 2.5, 1.5, GOLD_D, th=0.14, belly=0.2, name="towershield")
    blade((-1.0, -1.0, 0.7), (0, 0, 1), (1, 0, 0), 2.1, 1.1, MAR, th=0.08, belly=0.2, name="shieldface")
    ball((-1.0, -1.1, 1.6), (0.24, 0.08, 0.3), SKY, 1, name="shieldgem")
    line((-1.0, -1.12, 0.8), (-1.0, -1.12, 2.4), 0.05, GOLD)
    P("Arm", 1)
    tube([(0.82, 0.0, 2.0), (1.0, -0.2, 1.5), (0.9, -0.5, 1.2)], [(0.2, 0.2), (0.17, 0.17), (0.14, 0.14)], MAR, n=8, name="armR")
    tube([(0.9, -0.5, 1.2), (0.9, -0.5, 2.2)], [0.07, 0.07], GOLD_D, n=6, name="maceshaft")
    ball((0.9, -0.5, 2.4), (0.28, 0.28, 0.28), GOLD, 1, name="macehead")
    for k in range(8):
        a = math.tau * k / 8
        crystal((0.9 + math.cos(a) * 0.26, -0.5 + math.sin(a) * 0.26, 2.4), (math.cos(a), math.sin(a), 0.2), 0.22, 0.05, PEARL, 4, name="macespike")
    wings(1.95, 1.7, PEARL, GOLD, n=5, spread=0.8, lift=0.35, y=0.35)


# ================================================================ D  CHOIRMAGE  (ranged caster, robed, floating)
def choirmage():
    P("Body")
    lathe([(0.05, 1.9), (0.38, 1.7), (0.55, 1.2), (0.78, 0.6), (0.95, 0.25), (0.9, 0.1)], PEARL, c=(0, 0, 0.35), n=18, wave=0.03, waven=9, name="robe")
    torus((0, 0, 0.45), 0.92, 0.05, GOLD, normal=(0, 0, 1), n=30, m=5, name="hem")
    torus((0, 0, 1.2), 0.38, 0.04, GOLD, normal=(0, 0, 1), n=22, m=5, name="sash")
    blade((0, -0.4, 1.7), (0, -0.3, 1), (1, 0, 0), 1.1, 0.7, GOLD, th=0.05, belly=0.5, name="stole")
    ball((0, -0.38, 1.75), (0.08, 0.03, 0.08), SKY, 1, name="gem")
    P("Head")
    ball((0, 0, 2.55), (0.16, 0.18, 0.2), MAR, 1, name="head")                    # veiled faceless head
    blade((0, -0.18, 2.55), (0, -1, 0), (1, 0, 0), 0.32, 0.3, PEARL, th=0.03, name="veil")
    blade((0, -0.2, 2.6), (1, 0, 0), (0, 0, 1), 0.3, 0.04, SKY, th=0.02, name="eyeband")
    blade((0, 0.1, 2.5), (0, 0.6, -1), (1, 0, 0), 1.0, 0.5, PEARL, th=0.03, belly=0.5, name="hood")
    for rr, h, t in ((0.5, 3.0, 0.045), (0.8, 3.15, 0.05), (1.15, 3.35, 0.05)):   # stacked halos
        torus((0, 0.05, h), rr, t, GLOW_G if rr < 1 else GOLD, normal=(0, 0.35, 1), n=36, m=5, name="halo")
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.34, 0.0, 2.1), (s * 0.7, -0.4, 1.8), (s * 0.55, -0.9, 2.1)], [(0.09, 0.09), (0.08, 0.08), (0.06, 0.06)], PEARL, n=7, name="arm")
        for k in range(4):
            blade((s * 0.5, -0.1, 1.95 - 0.1 * k), (s * 0.6, -0.1, -0.9), (0, 1, 0), 0.9 - 0.06 * k, 0.25, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="sleeve")
        ball((s * 0.55, -0.95, 2.1), (0.07, 0.07, 0.07), GLOW_G, 1, name="handglow")
    tube([(0.55, -0.95, 0.7), (0.55, -0.95, 3.0)], [0.045, 0.045], GOLD, n=6, name="staff")
    torus((0.55, -0.95, 3.2), 0.2, 0.04, GOLD, normal=(1, 0, 0), n=22, m=5, name="staffring")
    ball((0.55, -0.95, 3.2), (0.1, 0.1, 0.1), SKY, 1, name="staffgem")
    P("Tail")
    for k in range(8):
        a = math.tau * k / 8
        ball((math.cos(a) * 1.4, math.sin(a) * 1.4, 1.5 + 0.3 * math.sin(a * 2)), 0.06, SKY if k % 2 else GLOW_G, 1, name="note")


# ================================================================ E  FOURFOLD DUELIST  (melee, four arms, inhuman)
def duelist():
    for s in (-1, 1):                                                            # digitigrade legs
        P("Leg", s)
        tube([(s * 0.18, 0.0, 1.15), (s * 0.24, 0.35, 0.75), (s * 0.2, -0.05, 0.4), (s * 0.2, -0.2, 0.06)], [(0.14, 0.13), (0.1, 0.09), (0.07, 0.07), (0.06, 0.06)], PEARL, n=7, name="leg")
        blade((s * 0.24, 0.5, 0.85), (0, 0.5, 0.2), (1, 0, 0), 0.45, 0.28, GOLD, th=0.05, name="thighplate")
        for k in (-1, 0, 1):
            horn((s * 0.2 + k * 0.05, -0.2, 0.05), (k * 0.2, -1, -0.05), 0.2, 0.025, GOLD, name="toeblade")
    P("Body")
    torso(1.05, 1.95, 0.24, PEARL, GOLD)
    pauldrons(1.95, 0.4, GOLD, size=0.2)
    P("Head")
    ball((0, 0, 2.2), (0.15, 0.17, 0.19), MAR, 1, name="head")
    blade((0, -0.17, 2.2), (0, -1, 0), (1, 0, 0), 0.34, 0.3, GOLD, th=0.03, name="mask")
    for k in range(4):                                                           # four eyes in a row
        ball((-0.075 + k * 0.05, -0.19, 2.24), 0.016, SKY, 1, name="eye")
    for s in (-1, 1):
        blade((s * 0.14, 0.0, 2.3), (s * 0.5, 0.6, 1.0), (0, 0, 1), 1.0, 0.1, GOLD, th=0.03, belly=0.5, name="helmblade")
    for s in (-1, 1):                                                            # four thin blade-arms: upper pair raised, lower pair crossed
        P("Arm", s)
        tube([(s * 0.4, 0.0, 1.9), (s * 0.75, -0.2, 2.1), (s * 0.7, -0.6, 2.5)], [(0.08, 0.08), (0.065, 0.065), (0.05, 0.05)], PEARL, n=6, name="upperarm")
        blade((s * 0.7, -0.6, 2.5), (s * 0.4, -0.5, 1.0), (0, 0, 1), 1.9, 0.12, MAR, th=0.04, belly=0.2, name="upperblade")
        tube([(s * 0.3, 0.0, 1.6), (s * 0.7, -0.2, 1.4), (s * 0.45, -0.7, 1.35)], [(0.07, 0.07), (0.06, 0.06), (0.05, 0.05)], PEARL, n=6, name="lowerarm")
        blade((s * 0.45, -0.7, 1.35), (-s * 0.8, -0.6, -0.1), (0, 0, 1), 1.5, 0.1, MAR, th=0.04, belly=0.2, name="lowerblade")
        line((s * 0.7, -0.62, 2.55), (s * 1.0, -1.1, 4.0), 0.025, SKY)
    P("Tail")
    for k in range(4):
        blade((0, 0.2, 1.8 - 0.1 * k), (0, 1.0, -1.1), (1, 0, 0), 1.3, 0.4, SKY_S if k % 2 else PEARL, th=0.02, belly=0.5, name="sash")


# ================================================================ F  VEILBLADE WARDEN  (ranged, tall, floating blades)
def veilwarden():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.14, 0.0, 1.9), (s * 0.17, 0.1, 1.0), (s * 0.15, 0.0, 0.07)], [(0.09, 0.08), (0.07, 0.07), (0.05, 0.05)], NAVY, n=7, name="leg")
        blade((s * 0.16, -0.1, 0.55), (0, -1, 0), (1, 0, 0), 0.6, 0.18, GOLD, th=0.03, name="greave")
        ball((s * 0.15, -0.1, 0.05), (0.07, 0.2, 0.05), GOLD, 1, name="foot")
    P("Body")
    tube([(0, 0, 1.85), (0, 0, 2.55), (0, 0, 3.2)], [(0.16, 0.13), (0.2, 0.14), (0.24, 0.16)], NAVY, n=9, name="torso")
    blade((0, -0.15, 2.5), (0, -0.2, 1), (1, 0, 0), 1.1, 0.36, GOLD, th=0.04, belly=0.5, name="breastplate")
    ball((0, -0.17, 2.6), (0.06, 0.03, 0.06), SKY, 1, name="gem")
    pauldrons(3.15, 0.34, PEARL, size=0.15)
    P("Head")
    tube([(0, 0, 3.3), (0, 0, 3.85)], [(0.15, 0.15), (0.12, 0.12)], MAR, n=8, name="head")                 # tall faceless oval mask
    blade((0, -0.14, 3.6), (1, 0, 0), (0, 0, 1), 0.2, 0.025, SKY, th=0.02, name="eyeslit")
    horn((0, 0, 3.85), (0, 0, 1), 0.5, 0.025, GOLD, segs=4, n=4, name="spike")
    torus((0, 0.12, 3.8), 0.45, 0.04, GLOW_G, normal=(0, 1, 0.1), n=34, m=5, name="halo")
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.32, 0.0, 3.05), (s * 0.5, -0.2, 2.4), (s * 0.4, -0.55, 2.05)], [(0.06, 0.06), (0.05, 0.05), (0.04, 0.04)], NAVY, n=6, name="arm")
        ball((s * 0.4, -0.6, 2.05), (0.05, 0.05, 0.05), GOLD, 1, name="hand")
        tube([(s * 0.4, -0.6, 2.05), (s * 0.4, -0.65, 1.0)], [0.02, 0.01], SKY_S, n=5, name="focusbeam")
    P("Tail")                                                                    # fan of floating blades behind the shoulders
    for k in range(9):
        a = (k - 4) * 0.26
        d = V(math.sin(a) * 0.9, 0.5, math.cos(a) * 0.5 + 0.3)
        blade(V(math.sin(a) * 0.9, 0.55, 3.0 + math.cos(a) * 0.7), d, (0, 1, 0), 1.5 - 0.08 * abs(k - 4), 0.13, MAR if k % 2 else GOLD, th=0.03, belly=0.2, name="floatblade")
        ball(V(math.sin(a) * 0.9, 0.55, 3.0 + math.cos(a) * 0.7) + d.normalized() * 0.1, 0.035, SKY, 1, name="bladegem")
    for k in range(5):
        blade((0, 0.1, 2.0 - 0.1 * k), (0, 1.0, -1.1), (1, 0, 0), 1.5, 0.35, NAVY if k % 2 else SKY_S, th=0.02, belly=0.5, name="coat")



# ---------------------------------------------------------------- v4 overrides: more mass, more armour detail
def torso(z0, z1, w, mat, armor, gem=SKY, y=0.0):
    zm = (z0 + z1) / 2
    tube([(0, y, z0), (0, y - 0.02, zm), (0, y, z1)], [(w * 0.85, w * 0.6), (w * 0.95, w * 0.65), (w * 1.05, w * 0.66)], mat, n=10, jit=0.012, name="torso")
    blade((0, y - w * 0.62, zm), (0, -0.3, 1), (1, 0, 0), (z1 - z0) * 0.72, w * 1.7, armor, th=0.08, belly=0.5, name="cuirass")
    for k in range(3):                                                           # ribbed plates + gold trim lines
        zz = z0 + (z1 - z0) * (0.28 + 0.2 * k)
        blade((0, y - w * 0.66, zz), (1, 0, 0), (0, -1, 0), w * 1.5, 0.03, GOLD if armor is not GOLD else PEARL, th=0.03, name="trim")
    for s2 in (-1, 1):
        line((s2 * w * 0.3, y - w * 0.7, z0 + 0.1), (s2 * w * 0.3, y - w * 0.7, z1 - 0.15), 0.025, SKY)
    ball((0, y - w * 0.76, zm + 0.08), (0.08, 0.03, 0.08), gem, 1, name="chestgem")
    ball((0, y, z0 - 0.02), (w * 0.95, w * 0.62, 0.13), armor, 1, name="belt")
    for s2 in (-1, 1):                                                           # tassets (hip armour) hanging over the thighs
        for k in range(3):
            blade((s2 * (w * 0.55 + 0.14 * k), y - 0.08, z0 - 0.02), (s2 * 0.25, -0.1, -1), (0, 1, 0), 0.55 - 0.07 * k, 0.22, armor, th=0.04, belly=0.5, name="tasset")


def helm(z, r, armor, mat, visor=SKY, crest=True):
    ball((0, 0, z), (r, r * 1.05, r * 1.1), mat, 1, name="head")
    blade((0, -r * 1.0, z - 0.02), (0, -1, 0), (1, 0, 0), r * 1.7, r * 1.5, armor, th=0.04, belly=0.45, name="mask")
    blade((0, -r * 1.07, z + 0.02), (1, 0, 0), (0, 0, 1), r * 1.5, 0.035, visor, th=0.02, name="visorslit")
    blade((0, -r * 1.1, z + r * 0.55), (1, 0, 0), (0, 0, 1), r * 1.6, 0.05, armor, th=0.04, name="brow")
    blade((0, -r * 1.1, z - r * 0.15), (0, 0.1, -1), (1, 0, 0), r * 1.0, 0.04, armor, th=0.04, name="noseridge")
    for s2 in (-1, 1):
        blade((s2 * r * 0.95, -r * 0.3, z - r * 0.2), (s2 * 0.2, -0.5, -0.8), (0, 1, 0), r * 1.2, r * 0.6, armor, th=0.03, name="cheek")
        blade((s2 * r * 0.9, 0.0, z + r * 0.4), (s2 * 0.7, 0.6, 0.7), (0, 0, 1), r * 2.8, r * 0.85, GOLD, th=0.03, belly=0.5, name="helmwing")
    if crest:
        blade((0, 0.0, z + r * 0.9), (0, -0.15, 1), (1, 0, 0), r * 2.0, r * 0.45, GOLD, th=0.04, belly=0.5, name="crest")


def skyarcher():
    leg_pair(0.17, 1.1, 0.6, NAVY, GOLD, w=0.15, y=0.05)
    P("Body")
    torso(1.1, 2.0, 0.27, NAVY, GOLD)
    pauldrons(2.0, 0.42, PEARL, size=0.2)
    P("Head")
    helm(2.28, 0.15, PEARL, MAR, crest=False)
    torus((0, 0.0, 2.6), 0.24, 0.03, GLOW_G, normal=(0, 0.1, 1), n=24, m=5, name="halo")
    for s in (-1, 1):
        blade((s * 0.14, 0.1, 2.3), (s * 0.4, 1.0, -0.2), (0, 0, 1), 1.2, 0.25, PEARL, th=0.02, belly=0.5, name="hairfeather")
    P("Arm", -1)
    tube([(-0.42, 0.0, 1.9), (-0.65, -0.35, 1.75), (-0.85, -0.85, 1.8)], [(0.09, 0.09), (0.075, 0.075), (0.06, 0.06)], NAVY, n=6, name="armL")
    torus((-0.85, -0.85, 1.8), 1.75, 0.06, GOLD, normal=(1, 0, 0), n=44, m=5, arc=0.46, start=0.27, name="bow")
    for sgn in (-1, 1):
        ball((-0.85, -0.85, 1.8 + sgn * 1.65), 0.08, GLOW_G, 1, name="bowtip")
    line((-0.85, -0.85, 0.3), (-0.85, -0.55, 3.3), 0.015, SKY)
    P("Arm", 1)
    tube([(0.42, 0.0, 1.9), (0.55, -0.35, 1.8), (0.25, -0.65, 1.8)], [(0.09, 0.09), (0.075, 0.075), (0.06, 0.06)], NAVY, n=6, name="armR")
    line((0.25, -0.65, 1.8), (-0.85, -0.8, 1.8), 0.03, SKY)
    ball((-0.85, -0.85, 1.8), (0.07, 0.07, 0.07), GLOW_G, 1, name="arrowhead")
    P("Tail")
    for k in range(8):
        a = (k - 3.5) * 0.15
        blade((0, 0.2, 2.0), (math.sin(a), 0.9, -1.1), (0, 0, 1), 2.1 - 0.08 * abs(k - 3.5), 0.34, NAVY if k % 2 else PEARL, th=0.02, belly=0.5, name="cloak")
    for k in range(5):                                                            # quiver of light arrows on the back
        line((0.12 + 0.045 * k, 0.28, 1.5), (0.14 + 0.045 * k, 0.3, 2.45), 0.03, SKY)
    ball((0.25, 0.27, 1.45), (0.14, 0.1, 0.15), GOLD, 1, name="quiver")
    wings(1.95, 1.7, PEARL, GOLD, n=6, spread=0.6, lift=1.0, y=0.35)


def choirmage():
    P("Body")
    for k, (r0, r1, z0, z1, mat) in enumerate(((1.05, 0.5, 0.2, 1.4, PEARL), (0.85, 0.45, 0.45, 1.5, NAVY), (0.62, 0.38, 0.8, 1.7, PEARL))):
        lathe([(r1, z1), (r1 + (r0 - r1) * 0.5, (z0 + z1) / 2), (r0, z0)][::-1], mat, c=(0, 0, 0), n=20, wave=0.09, waven=8 + k * 2, name="robetier")
        torus((0, 0, z0 + 0.02), r0, 0.04, GOLD, normal=(0, 0, 1), n=32, m=5, name="hem")
    blade((0, -0.45, 1.75), (0, -0.4, 1), (1, 0, 0), 1.5, 0.8, GOLD, th=0.06, belly=0.5, name="tabard")
    blade((0, -0.48, 1.2), (0, -0.2, -1), (1, 0, 0), 1.0, 0.5, NAVY, th=0.04, belly=0.5, name="tabardlow")
    ball((0, -0.5, 1.75), (0.1, 0.04, 0.1), SKY, 1, name="gem")
    ball((0, 0.0, 1.95), (0.55, 0.38, 0.3), PEARL, 1, name="shoulderline")
    for s in (-1, 1):
        blade((s * 0.5, 0.0, 2.0), (s * 0.5, 0.0, 0.2), (0, 1, 0), 0.5, 0.5, GOLD, th=0.05, belly=0.5, name="shoulderguard")
    P("Head")
    ball((0, 0, 2.65), (0.17, 0.19, 0.21), MAR, 1, name="head")
    blade((0, -0.19, 2.64), (0, -1, 0), (1, 0, 0), 0.38, 0.34, PEARL, th=0.03, name="veil")
    blade((0, -0.21, 2.7), (1, 0, 0), (0, 0, 1), 0.3, 0.04, SKY, th=0.02, name="eyeband")
    for k in range(5):
        blade((0, 0.12, 2.75 - 0.1 * k), (0, 0.7, -0.8), (1, 0, 0), 1.0, 0.55 - 0.04 * k, PEARL if k % 2 else NAVY, th=0.03, belly=0.5, name="hood")
    for rr, h, t in ((0.5, 3.1, 0.05), (0.85, 3.25, 0.055), (1.25, 3.45, 0.06)):
        torus((0, 0.05, h), rr, t, GLOW_G if rr < 1 else GOLD, normal=(0, 0.35, 1), n=36, m=5, name="halo")
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.5, 0.0, 2.15), (s * 0.85, -0.45, 1.9), (s * 0.6, -1.0, 2.15)], [(0.11, 0.11), (0.09, 0.09), (0.07, 0.07)], PEARL, n=7, name="arm")
        for k in range(5):                                                       # big bell sleeves
            blade((s * 0.7, -0.3, 2.0 - 0.09 * k), (s * 0.5, -0.5, -0.9), (0, 1, 0), 1.2 - 0.08 * k, 0.4, PEARL if k % 2 else GOLD, th=0.02, belly=0.5, name="sleeve")
        ball((s * 0.6, -1.05, 2.15), (0.08, 0.08, 0.08), GLOW_G, 1, name="handglow")
    tube([(0.6, -1.05, 0.5), (0.6, -1.05, 3.1)], [0.05, 0.05], GOLD, n=6, name="staff")
    torus((0.6, -1.05, 3.3), 0.24, 0.045, GOLD, normal=(1, 0, 0), n=22, m=5, name="staffring")
    ball((0.6, -1.05, 3.3), (0.11, 0.11, 0.11), SKY, 1, name="staffgem")
    P("Tail")
    for k in range(10):
        a = math.tau * k / 10
        ball((math.cos(a) * 1.5, math.sin(a) * 1.5, 1.5 + 0.35 * math.sin(a * 2)), 0.065, SKY if k % 2 else GLOW_G, 1, name="note")


def duelist():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.22, 0.0, 1.2), (s * 0.3, 0.4, 0.8), (s * 0.24, -0.05, 0.42), (s * 0.24, -0.25, 0.06)], [(0.17, 0.16), (0.12, 0.11), (0.08, 0.08), (0.07, 0.07)], PEARL, n=7, name="leg")
        blade((s * 0.3, 0.55, 0.9), (0, 0.5, 0.2), (1, 0, 0), 0.55, 0.34, GOLD, th=0.05, name="thighplate")
        blade((s * 0.24, -0.15, 0.3), (0, -1, 0), (1, 0, 0), 0.45, 0.2, GOLD, th=0.04, name="shinplate")
        for k in (-1, 0, 1):
            horn((s * 0.24 + k * 0.05, -0.25, 0.05), (k * 0.2, -1, -0.05), 0.25, 0.03, GOLD, name="toeblade")
    P("Body")
    torso(1.15, 2.1, 0.30, PEARL, GOLD)
    pauldrons(2.1, 0.5, GOLD, size=0.26)
    P("Head")
    helm(2.4, 0.17, GOLD, MAR)
    for k in range(4):
        ball((-0.075 + k * 0.05, -0.2, 2.45), 0.016, SKY, 1, name="eye")
    for s in (-1, 1):                                                            # four arms, clearly spread: upper V raised, lower pair swept wide
        P("Arm", s)
        tube([(s * 0.5, 0.0, 2.0), (s * 0.95, -0.1, 2.35), (s * 1.25, -0.3, 2.85)], [(0.1, 0.1), (0.08, 0.08), (0.06, 0.06)], PEARL, n=6, name="upperarm")
        blade((s * 1.25, -0.3, 2.85), (s * 0.35, -0.2, 1.0), (0, 0, 1), 2.1, 0.14, MAR, th=0.05, belly=0.2, name="upperblade")
        line((s * 1.3, -0.35, 3.0), (s * 1.6, -0.5, 4.6), 0.03, SKY)
        tube([(s * 0.4, 0.0, 1.6), (s * 0.9, -0.3, 1.55), (s * 1.3, -0.7, 1.5)], [(0.09, 0.09), (0.075, 0.075), (0.06, 0.06)], PEARL, n=6, name="lowerarm")
        blade((s * 1.3, -0.7, 1.5), (s * 0.5, -1.0, -0.1), (0, 0, 1), 1.9, 0.12, MAR, th=0.05, belly=0.2, name="lowerblade")
        ball((s * 1.3, -0.7, 1.5), (0.09, 0.09, 0.09), GOLD, 1, name="gauntlet")
    P("Tail")
    for k in range(5):
        blade((0, 0.25, 2.0 - 0.1 * k), (0, 1.0, -1.1), (1, 0, 0), 1.5, 0.45, SKY_S if k % 2 else PEARL, th=0.02, belly=0.5, name="sash")
    for s in (-1, 1):
        for k in range(3):
            blade((s * 0.2, 0.3, 1.9 - 0.1 * k), (s * 0.7, 0.8, 0.6 - 0.3 * k), (0, 0, 1), 1.0 - 0.1 * k, 0.16, GOLD, th=0.02, belly=0.5, name="backfin")


def veilwarden():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.2, 0.0, 1.9), (s * 0.25, 0.1, 1.0), (s * 0.22, 0.0, 0.07)], [(0.15, 0.13), (0.11, 0.1), (0.08, 0.08)], NAVY, n=7, name="leg")
        blade((s * 0.25, -0.15, 1.05), (0, -1, 0), (1, 0, 0), 0.5, 0.34, GOLD, th=0.05, name="kneeguard")
        blade((s * 0.23, -0.12, 0.5), (0, -1, 0), (1, 0, 0), 0.7, 0.28, GOLD, th=0.05, name="greave")
        ball((s * 0.22, -0.15, 0.05), (0.11, 0.3, 0.06), GOLD, 1, name="foot")
    P("Body")
    ball((0, 0, 1.95), (0.34, 0.25, 0.15), GOLD, 1, name="belt")
    tube([(0, 0, 1.95), (0, 0, 2.6), (0, 0, 3.25)], [(0.3, 0.2), (0.36, 0.23), (0.44, 0.26)], NAVY, n=10, name="torso")
    blade((0, -0.24, 2.6), (0, -0.2, 1), (1, 0, 0), 1.3, 0.6, GOLD, th=0.06, belly=0.5, name="breastplate")
    for k in range(3):
        blade((0, -0.27, 2.2 + 0.3 * k), (1, 0, 0), (0, -1, 0), 0.5, 0.03, PEARL, th=0.03, name="trim")
    ball((0, -0.28, 2.75), (0.08, 0.03, 0.08), SKY, 1, name="gem")
    pauldrons(3.25, 0.5, PEARL, size=0.28)
    for s in (-1, 1):
        for k in range(3):
            crystal((s * (0.55 + 0.05 * k), 0.0, 3.4 + 0.08 * k), (s * 0.5, 0, 1), 0.6 - 0.1 * k, 0.07, GOLD, 4, name="pauldronspike")
    P("Head")
    tube([(0, 0, 3.4), (0, 0, 4.05)], [(0.19, 0.17), (0.15, 0.14)], MAR, n=8, name="head")
    blade((0, -0.17, 3.75), (1, 0, 0), (0, 0, 1), 0.28, 0.03, SKY, th=0.02, name="eyeslit")
    blade((0, -0.18, 3.55), (0, 0.1, 1), (1, 0, 0), 0.6, 0.05, GOLD, th=0.03, name="maskridge")
    horn((0, 0, 4.05), (0, 0, 1), 0.6, 0.03, GOLD, segs=4, n=4, name="spike")
    torus((0, 0.14, 3.95), 0.55, 0.05, GLOW_G, normal=(0, 1, 0.1), n=34, m=5, name="halo")
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.5, 0.0, 3.15), (s * 0.7, -0.2, 2.45), (s * 0.5, -0.6, 2.05)], [(0.09, 0.09), (0.075, 0.075), (0.06, 0.06)], NAVY, n=6, name="arm")
        blade((s * 0.65, -0.2, 2.6), (s * 0.2, -0.3, -1), (0, 1, 0), 0.7, 0.22, GOLD, th=0.04, name="vambrace")
        ball((s * 0.5, -0.65, 2.05), (0.07, 0.07, 0.07), GOLD, 1, name="hand")
        tube([(s * 0.5, -0.65, 2.05), (s * 0.5, -0.75, 0.9)], [0.03, 0.012], SKY_S, n=5, name="focusbeam")
    P("Tail")
    for k in range(9):
        a = (k - 4) * 0.27
        d = V(math.sin(a) * 0.9, 0.5, math.cos(a) * 0.5 + 0.3)
        p0 = V(math.sin(a) * 1.0, 0.6, 3.15 + math.cos(a) * 0.9)
        blade(p0, d, (0, 1, 0), 2.1 - 0.1 * abs(k - 4), 0.2, MAR if k % 2 else GOLD, th=0.04, belly=0.2, name="floatblade")
        ball(p0 + d.normalized() * 0.1, 0.05, SKY, 1, name="bladegem")
    for k in range(7):                                                            # long split coat tails
        a = (k - 3) * 0.16
        blade((0, 0.1, 2.15), (math.sin(a), 0.8, -1.1), (0, 0, 1), 1.9 - 0.05 * abs(k - 3), 0.38, NAVY if k % 2 else SKY_S, th=0.02, belly=0.5, name="coat")



# =========================================================== v6: FORM FIRST. Big simple shapes, readable silhouette, few parts.
ROY = M("gRoyal", (0.10, 0.17, 0.52), 0.55)
ROY_L = M("gRoyalLight", (0.22, 0.38, 0.85), 0.5)
ROY_D = M("gRoyalDark", (0.05, 0.08, 0.28), 0.6)
IVO = M("gIvory", (0.96, 0.93, 0.84), 0.4)
AETH = M("gAether", (0.40, 0.95, 1.0), 0.3, 0, 3.0)
GOLDB = M("gGoldBright", (1.0, 0.78, 0.25), 0.28, 0.9)


CRIM = M("gCrimson", (0.78, 0.10, 0.18), 0.5)
CRIM_D = M("gCrimsonDark", (0.38, 0.04, 0.10), 0.6)
TEAL = M("gTeal", (0.10, 0.62, 0.58), 0.5)
TEAL_L = M("gTealLight", (0.55, 0.92, 0.82), 0.45)
TEAL_D = M("gTealDark", (0.04, 0.24, 0.28), 0.6)
AMBR = M("gAmber", (0.95, 0.52, 0.12), 0.45)
AMBR_D = M("gAmberDark", (0.45, 0.20, 0.08), 0.6)
VIOL = M("gViolet", (0.45, 0.20, 0.80), 0.5)
VIOL_L = M("gVioletLight", (0.72, 0.52, 1.0), 0.45)
VIOL_D = M("gVioletDark", (0.17, 0.08, 0.36), 0.6)
ROSE = M("gRose", (0.90, 0.28, 0.52), 0.5)
ROSE_D = M("gRoseDark", (0.42, 0.08, 0.26), 0.6)


def grade():
    """Top-light / bottom-dark gradient on every character material (multiplied into Base Color by world height)."""
    for m in bpy.data.materials:
        if not m.name.startswith("F1R_g") or m.get("graded"):
            continue
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        if b.inputs["Emission Strength"].default_value > 0.5:
            continue
        col = tuple(b.inputs["Base Color"].default_value)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        rng = nt.nodes.new("ShaderNodeMapRange")
        rng.inputs[1].default_value, rng.inputs[2].default_value = 0.0, 4.2
        rng.inputs[3].default_value, rng.inputs[4].default_value = 0.45, 1.25
        rng.clamp = True
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        mix.inputs[6].default_value = col
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], rng.inputs[0])
        nt.links.new(rng.outputs["Result"], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        m["graded"] = 1


def leg(s, x, hipz, kneeo, mat, boot, w=0.2, y=0.0):
    P("Leg", s)
    tube([(s * x, y, hipz), (s * (x + 0.03), y, hipz * 0.5), (s * x, y, 0.15)], [(w * 1.15, w), (w * 0.9, w * 0.85), (w * 0.8, w * 0.8)], mat, n=10, name="leg")
    ball((s * x, y, hipz * 0.5 + 0.05), (w * 1.1, w * 1.1, w * 0.8), boot, 1, name="knee")
    ball((s * x, y - w * 0.8, 0.12), (w * 1.1, w * 1.9, 0.14), boot, 1, name="boot")


def arm(s, sh, el, hd, mat, hand, r=0.15):
    P("Arm", s)
    tube([sh, el, hd], [(r * 1.1, r), (r * 0.95, r * 0.9), (r * 0.8, r * 0.8)], mat, n=9, name="arm")
    ball(hd, (r * 1.15, r * 1.15, r * 1.15), hand, 1, name="hand")


def head(z, r, mat, face, hornmat=GOLDB, y=0.0):
    P("Head")
    ball((0, y, z), (r, r * 1.05, r * 1.1), mat, 1, name="head")
    ball((0, y - r * 0.55, z - r * 0.1), (r * 0.82, r * 0.6, r * 0.82), face, 1, name="face")
    for s in (-1, 1):
        eye((s * r * 0.4, y - r * 1.1, z + r * 0.05), r * 0.3, AETH, (s * 0.3, -1, 0), glow=True, slant=0.5)


def halo(x, y, z, r, mat=None):
    torus((x, y, z), r, r * 0.12, mat or AETH, normal=(0, 1, 0.15), n=36, m=6, name="halo")


def slab(base, d, ln, wd, mat, side=(0, 1, 0), th=0.1, belly=0.5, name="slab"):
    blade(base, d, side, ln, wd, mat, th=th, belly=belly, name=name)


def dawnblade():
    leg(-1, 0.26, 1.2, 0, ROY, IVO)
    leg(1, 0.26, 1.2, 0, ROY, IVO)
    P("Body")
    tube([(0, 0, 1.2), (0, 0, 1.8), (0, 0, 2.35)], [(0.42, 0.3), (0.5, 0.34), (0.55, 0.36)], ROY, n=12, name="torso")
    ball((0, -0.12, 1.95), (0.5, 0.34, 0.45), IVO, 1, name="chestplate")
    ball((0, -0.4, 2.0), (0.14, 0.06, 0.14), AETH, 1, name="gem")
    torus((0, 0, 1.25), 0.5, 0.07, GOLDB, normal=(0, 0, 1), n=24, m=5, name="belt")
    lathe([(0.7, 0.85), (0.5, 1.3)], CRIM, c=(0, 0, 0), n=14, name="skirt", cap=False)
    for s in (-1, 1):
        ball((s * 0.72, 0, 2.3), (0.3, 0.28, 0.24), GOLDB, 1, name="shoulder")
    slab((0, 0.36, 2.3), (0, 0.5, -1.0), 1.7, 0.7, CRIM_D, name="cape")
    arm(-1, (-0.72, 0, 2.2), (-0.95, -0.1, 1.75), (-0.62, -0.2, 1.4), ROY, IVO, r=0.16)
    arm(1, (0.72, 0, 2.2), (0.95, -0.15, 1.75), (0.85, -0.5, 1.4), ROY, IVO, r=0.16)
    head(2.95, 0.34, IVO, GOLDB)
    slab((0, 0.15, 3.15), (0, 0.5, 1.0), 0.9, 0.45, GOLDB, side=(1, 0, 0), th=0.1, name="crest")
    halo(0, 0.38, 3.0, 0.5)
    P("Arm", 1)
    sw = V(0.45, -0.1, 1.0).normalized()
    b0 = V(0.85, -0.5, 1.1)
    slab(b0, sw, 3.2, 0.6, IVO, th=0.16, belly=0.15, name="greatsword")
    slab(b0 + sw * 0.1, sw, 3.0, 0.14, AETH, th=0.18, belly=0.15, name="swordcore")
    slab(b0 + sw * 0.55, V(1, 0, -0.1), 1.3, 0.2, GOLDB, th=0.18, name="crossguard")
    for s in (-1, 1):
        P("Wing", s)
        slab((s * 0.5, 0.42, 2.25), (s * 0.9, 0.55, 0.9), 2.7, 1.1, ROY_L, side=(0, 0, 1), th=0.08, name="wingA")
        slab((s * 0.5, 0.42, 2.0), (s * 1.0, 0.55, 0.15), 2.1, 0.9, ROY, side=(0, 0, 1), th=0.08, name="wingB")
        slab((s * 0.5, 0.45, 2.25), (s * 0.9, 0.55, 0.9), 2.7, 0.07, AETH, side=(0, 0, 1), th=0.12, name="wingedge")


def skyarcher():
    leg(-1, 0.2, 1.15, 0, TEAL_D, GOLDB, w=0.19)
    leg(1, 0.2, 1.15, 0, TEAL_D, GOLDB, w=0.19)
    P("Body")
    tube([(0, 0, 1.15), (0, 0, 1.75), (0, 0, 2.2)], [(0.42, 0.3), (0.48, 0.34), (0.52, 0.36)], TEAL_D, n=12, name="torso")
    ball((0, -0.1, 1.85), (0.38, 0.26, 0.38), IVO, 1, name="chest")
    ball((0, -0.32, 1.88), (0.1, 0.05, 0.1), AETH, 1, name="gem")
    for s in (-1, 1):
        ball((s * 0.52, 0, 2.15), (0.22, 0.2, 0.18), GOLDB, 1, name="shoulder")
    slab((0, 0.3, 2.15), (0, 0.5, -1.0), 2.1, 1.0, TEAL_L, name="cloak")
    arm(-1, (-0.55, 0, 2.05), (-0.8, -0.35, 1.9), (-0.95, -0.85, 1.85), TEAL_D, IVO, r=0.12)
    arm(1, (0.55, 0, 2.05), (0.65, -0.35, 1.9), (0.35, -0.6, 1.88), TEAL_D, IVO, r=0.12)
    head(2.65, 0.3, IVO, GOLDB)
    for s in (-1, 1):
        slab((s * 0.2, 0.05, 2.7), (s * 0.6, 0.5, 0.5), 0.9, 0.4, IVO, side=(0, 0, 1), name="hood")
    halo(0, 0.3, 2.7, 0.42)
    P("Arm", -1)
    torus((-0.95, -0.85, 1.85), 1.6, 0.07, GOLDB, normal=(1, 0, 0), n=44, m=5, arc=0.46, start=0.27, name="bow")
    tube([(-0.95, -0.85, 0.35), (-0.95, -0.85, 3.35)], [0.02, 0.02], AETH, n=4, name="bowstring")
    tube([(0.35, -0.6, 1.88), (-0.95, -0.85, 1.85)], [0.03, 0.03], AETH, n=4, name="arrow")
    for s in (-1, 1):
        P("Wing", s)
        slab((s * 0.3, 0.38, 2.1), (s * 0.8, 0.6, 0.7), 2.6, 1.3, TEAL, side=(0, 0, 1), th=0.08, name="wing")


def bulwark():
    leg(-1, 0.34, 1.0, 0, AMBR_D, IVO, w=0.28)
    leg(1, 0.34, 1.0, 0, AMBR_D, IVO, w=0.28)
    P("Body")
    tube([(0, 0, 1.0), (0, 0, 1.75), (0, 0, 2.3)], [(0.62, 0.45), (0.72, 0.5), (0.8, 0.52)], AMBR_D, n=12, name="torso")
    ball((0, -0.14, 1.9), (0.7, 0.45, 0.55), IVO, 1, name="chest")
    ball((0, -0.5, 1.95), (0.18, 0.07, 0.18), AETH, 1, name="gem")
    torus((0, 0, 1.05), 0.72, 0.09, GOLDB, normal=(0, 0, 1), n=24, m=5, name="belt")
    for s in (-1, 1):
        ball((s * 0.98, 0, 2.3), (0.44, 0.4, 0.34), GOLDB, 1, name="shoulder")
    head(2.85, 0.4, IVO, GOLDB)
    for s in (-1, 1):
        horn((s * 0.3, 0.0, 3.05), (s * 0.9, 0.0, 0.7), 0.9, 0.1, GOLDB, bend=(0, 0, 0.7), segs=5, n=7, name="helmhorn")
    arm(-1, (-0.98, 0, 2.15), (-1.2, -0.3, 1.7), (-1.1, -0.65, 1.4), AMBR_D, IVO, r=0.24)
    slab((-1.1, -0.85, 0.55), (0, 0, 1), 2.5, 1.7, GOLDB, side=(1, 0, 0), th=0.2, belly=0.3, name="shield")
    slab((-1.1, -1.0, 0.8), (0, 0, 1), 2.0, 1.2, AMBR, side=(1, 0, 0), th=0.1, belly=0.3, name="shieldface")
    ball((-1.1, -1.12, 1.7), (0.24, 0.08, 0.3), AETH, 1, name="shieldgem")
    arm(1, (0.98, 0, 2.15), (1.2, -0.2, 1.7), (1.1, -0.55, 1.3), AMBR_D, IVO, r=0.24)
    tube([(1.1, -0.55, 1.0), (1.1, -0.55, 2.7)], [0.08, 0.08], GOLDB, n=7, name="maceshaft")
    ball((1.1, -0.55, 2.85), (0.36, 0.36, 0.36), IVO, 1, name="macehead")
    for s in (-1, 1):
        P("Wing", s)
        slab((s * 0.5, 0.45, 2.2), (s * 0.7, 0.6, 0.6), 1.6, 0.9, ROY_L, side=(0, 0, 1), th=0.1, name="wing")


def choirmage():
    P("Body")
    lathe([(1.0, 0.1), (0.85, 0.7), (0.6, 1.25), (0.36, 1.85), (0.3, 2.2)], VIOL, c=(0, 0, 0.1), n=16, name="robe")
    lathe([(1.05, 0.1), (1.0, 0.25)], IVO, c=(0, 0, 0.1), n=16, name="robehem", cap=False)
    ball((0, -0.12, 2.0), (0.4, 0.3, 0.45), IVO, 1, name="stole")
    ball((0, -0.38, 2.0), (0.12, 0.06, 0.12), AETH, 1, name="gem")
    ball((0, 0, 2.3), (0.62, 0.38, 0.22), GOLDB, 1, name="shoulders")
    head(2.85, 0.32, IVO, VIOL_D)
    slab((0, 0.15, 3.0), (0, 0.6, -0.8), 1.3, 0.9, IVO, side=(1, 0, 0), name="hood")
    for rr, h in ((0.55, 3.2), (0.9, 3.35)):
        torus((0, 0.3, h), rr, 0.07, AETH if rr < 0.8 else GOLDB, normal=(0, 0.3, 1), n=36, m=6, name="halo")
    arm(-1, (-0.62, 0, 2.2), (-0.9, -0.4, 1.9), (-0.7, -0.9, 2.1), IVO, GOLDB, r=0.13)
    arm(1, (0.62, 0, 2.2), (0.9, -0.4, 1.9), (0.7, -0.9, 2.1), IVO, GOLDB, r=0.13)
    for s in (-1, 1):
        slab((s * 0.8, -0.35, 2.0), (s * 0.4, -0.3, -1), 1.1, 0.8, IVO, side=(0, 1, 0), name="sleeve")
    tube([(0.7, -0.95, 0.3), (0.7, -0.95, 3.3)], [0.05, 0.05], GOLDB, n=6, name="staff")
    torus((0.7, -0.95, 3.5), 0.26, 0.06, GOLDB, normal=(1, 0, 0), n=22, m=5, name="staffring")
    ball((0.7, -0.95, 3.5), (0.13, 0.13, 0.13), AETH, 1, name="staffgem")
    P("Tail")
    for k in range(6):
        a = math.tau * k / 6
        ball((math.cos(a) * 1.5, math.sin(a) * 1.5, 1.7), 0.1, AETH if k % 2 else GOLDB, 1, name="orb")


def duelist():
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.3, 0.1, 1.5), (s * 0.42, 0.5, 1.0), (s * 0.34, -0.05, 0.55), (s * 0.34, -0.3, 0.12)], [(0.3, 0.27), (0.22, 0.2), (0.16, 0.15), (0.13, 0.13)], ROSE_D, n=10, name="leg")
        ball((s * 0.42, 0.5, 1.05), (0.27, 0.27, 0.22), IVO, 1, name="thigh")
        ball((s * 0.34, -0.3, 0.12), (0.2, 0.34, 0.12), IVO, 1, name="foot")
    P("Body")
    tube([(0, 0.1, 1.5), (0, 0, 2.1), (0, -0.05, 2.7)], [(0.4, 0.28), (0.48, 0.32), (0.55, 0.34)], ROSE_D, n=12, name="torso")
    ball((0, -0.1, 2.3), (0.46, 0.34, 0.45), IVO, 1, name="chest")
    ball((0, -0.4, 2.3), (0.13, 0.06, 0.13), AETH, 1, name="gem")
    torus((0, 0.1, 1.55), 0.45, 0.07, GOLDB, normal=(0, 0, 1), n=24, m=5, name="belt")
    for s in (-1, 1):
        ball((s * 0.66, 0, 2.7), (0.28, 0.26, 0.22), GOLDB, 1, name="shoulder")
    head(3.3, 0.34, IVO, GOLDB)
    for s in (-1, 1):
        slab((s * 0.25, 0.0, 3.45), (s * 0.6, 0.5, 0.9), 1.2, 0.35, GOLDB, side=(0, 0, 1), name="helmblade")
    halo(0, 0.3, 3.4, 0.5)
    for s in (-1, 1):
        arm(s, (s * 0.66, 0, 2.6), (s * 1.1, -0.1, 2.95), (s * 1.45, -0.3, 3.3), ROSE_D, IVO, r=0.14)
        slab((s * 1.45, -0.3, 3.3), (s * 0.35, -0.2, 1.0), 2.5, 0.5, IVO, th=0.14, belly=0.15, name="upperblade")
        slab((s * 1.47, -0.32, 3.4), (s * 0.35, -0.2, 1.0), 2.3, 0.1, AETH, th=0.16, belly=0.15, name="upperblade_core")
        arm(s, (s * 0.6, 0, 2.2), (s * 1.1, -0.4, 1.95), (s * 1.5, -0.9, 1.8), ROSE_D, IVO, r=0.13)
        slab((s * 1.5, -0.9, 1.8), (s * 0.5, -1.0, 0.0), 2.2, 0.45, IVO, side=(0, 0, 1), th=0.14, belly=0.15, name="lowerblade")
        slab((s * 1.52, -0.92, 1.85), (s * 0.5, -1.0, 0.0), 2.0, 0.09, AETH, side=(0, 0, 1), th=0.16, belly=0.15, name="lowerblade_core")
    for s in (-1, 1):
        P("Wing", s)
        slab((s * 0.3, 0.35, 2.5), (s * 0.8, 0.7, 0.4), 1.8, 0.8, ROSE, side=(0, 0, 1), th=0.08, name="backwing")


def veilwarden():
    for s in (-1, 1):
        leg(s, 0.26, 1.9, 0, VIOL_D, GOLDB, w=0.2)
    P("Body")
    tube([(0, 0, 1.9), (0, 0, 2.6), (0, 0, 3.3)], [(0.5, 0.34), (0.6, 0.4), (0.7, 0.42)], VIOL_D, n=10, name="torso")
    ball((0, -0.1, 2.75), (0.42, 0.3, 0.55), GOLDB, 1, name="chest")
    ball((0, -0.38, 2.8), (0.1, 0.05, 0.1), AETH, 1, name="gem")
    for s in (-1, 1):
        ball((s * 0.75, 0, 3.3), (0.38, 0.34, 0.28), IVO, 1, name="shoulder")
    slab((0, 0.15, 3.2), (0, 0.5, -1.0), 2.9, 1.8, VIOL, name="coat")
    arm(-1, (-0.55, 0, 3.2), (-0.8, -0.2, 2.5), (-0.6, -0.6, 2.1), VIOL_D, GOLDB, r=0.1)
    arm(1, (0.55, 0, 3.2), (0.8, -0.2, 2.5), (0.6, -0.6, 2.1), VIOL_D, GOLDB, r=0.1)
    head(3.85, 0.3, IVO, ROY_D)
    halo(0, 0.3, 3.9, 0.55, GOLDB)
    P("Tail")
    for k in range(7):
        a = (k - 3) * 0.3
        slab(V(math.sin(a) * 1.0, 0.7, 3.5 + math.cos(a) * 0.8), V(math.sin(a) * 0.7, 0.2, 0.6 + math.cos(a) * 0.5), 2.2 - 0.12 * abs(k - 3), 0.3, IVO if k % 2 else GOLDB, side=(0, 1, 0), th=0.1, belly=0.2, name="floatblade")


ROW = [(dawnblade, "A_Dawnblade", -7.0, 18.0, 12, "A  DAWNBLADE", "winged greatsword vanguard"),
       (skyarcher, "B_Skyarcher", 0.0, 18.0, 16, "B  SKYARCHER", "winged light-bow archer"),
       (bulwark, "C_Bulwark", 7.0, 18.0, 14, "C  BULWARK SERAPH", "tower-shield tank"),
       (choirmage, "D_Choirmage", -7.0, -2.0, 18, "D  CHOIRMAGE", "veiled robed caster"),
       (duelist, "E_Duelist", 0.0, -2.0, 16, "E  FOURFOLD DUELIST", "four-armed blade dancer"),
       (veilwarden, "F_Veilwarden", 7.0, -2.0, 8, "F  VEIL WARDEN", "floating-blade warden")]
grade()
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


floor_m = M("s7Floor", (0.04, 0.06, 0.10), 0.95)
pad_m = M("s7Pad", (0.06, 0.09, 0.15), 0.9)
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
bg.inputs[0].default_value = (0.12, 0.17, 0.27, 1)
bg.inputs[1].default_value = 0.9
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.4, (1.0, 0.94, 0.85)), ("STAGE_fill", (68, 0, 50), 0.9, (0.7, 0.82, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 2.8, (0.55, 0.85, 1.0))):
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


shot(camera("cam_all", (0, 8.0, 1.6), 46, 20, 50), "roster_all.png", 2400, 1400)
_sil_mat = M("SIL", (0.0, 0.0, 0.0), 1.0)
_saved = {}
for o in sc.objects:
    if o.type == "MESH" and not o.name.startswith("STAGE"):
        _saved[o.name] = list(o.data.materials)
        for i in range(len(o.data.materials)):
            o.data.materials[i] = _sil_mat
for o in sc.objects:
    if o.name.startswith("STAGE_pad") or o.name == "STAGE_ground":
        _saved[o.name] = list(o.data.materials)
        o.data.materials[0] = M("SILG", (0.85, 0.85, 0.85), 1.0)
shot(camera("cam_sil", (0, -2.0, 2.0), 22, 3, 50), "silhouette_front.png", 2400, 900, ["D_Choirmage", "E_Duelist", "F_Veilwarden"])
shot(camera("cam_sil2", (0, 18.0, 2.0), 22, 3, 50), "silhouette_back.png", 2400, 900, ["A_Dawnblade", "B_Skyarcher", "C_Bulwark"])
for o in sc.objects:
    if o.name in _saved:
        for i, m in enumerate(_saved[o.name]):
            o.data.materials[i] = m
for nm, tx, ty, az, tz in (("A_Dawnblade", -7.0, 18.0, 25, 1.7), ("B_Skyarcher", 0.0, 18.0, -25, 1.7), ("C_Bulwark", 7.0, 18.0, 25, 1.7),
                           ("D_Choirmage", -7.0, -2.0, -25, 1.9), ("E_Duelist", 0.0, -2.0, 25, 1.9), ("F_Veilwarden", 7.0, -2.0, -25, 2.2)):
    shot(camera("cam_" + nm, (tx, ty, tz), 15, 7, 50, az), "close_%s.png" % nm, 1400, 1100, [nm])
for o in sc.objects:
    o.hide_render = False
print("F7 v6 built")
