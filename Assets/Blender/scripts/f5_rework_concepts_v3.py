"""
Aetherspire Online - FLOOR 5 (Cinder Depths) monster rework v3, F1-lineup method (user 2026-12-10: "ออกแบบ floor5 ต่อเลย").
Six NEW anatomies (no knights / humans - the old forge-character set is replaced), one pair per zone (melee + ranged):
 Z1 Ashen Tunnels  : A ASHMOLE (melee, low slab-clawed digger)      B CINDERSPINE (ranged, hunched spine-quiller)
 Z2 Lava Rivers    : C BASALT RAM (melee, column-backed charger)    D LAVAFIN (ranged, arched fire salamander)
 Z3 Obsidian Forge : E SLAG TITAN (melee, one giant hammer arm)     F CRUCIBLE WISP (ranged, floating molten bell)
Output -> Assets/Blender/Floor5Rework/v3.   Run: exec(open(r"<repo>/Assets/Blender/scripts/f5_rework_concepts_v3.py", encoding="utf-8").read())
"""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
_head = _src[:_src.index("# ------------------------------------------------------------------ slimes")].replace('SCENE = "F1Rework"', 'SCENE = "F5Rework3"')
exec(_head)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor5Rework", "v3")
os.makedirs(OUT, exist_ok=True)

ASH = M("fAsh", (0.17, 0.16, 0.18), 0.95)
ASH_L = M("fAshLight", (0.36, 0.33, 0.32), 0.95)
BASALT = M("fBasalt", (0.20, 0.21, 0.27), 0.8)
BASALT_L = M("fBasaltLight", (0.34, 0.36, 0.44), 0.7)
CRUST = M("fCrust", (0.30, 0.15, 0.11), 0.9)
SCORCH = M("fScorch", (0.20, 0.09, 0.08), 0.85)
IRON = M("fIron", (0.34, 0.35, 0.40), 0.45, 0.65)
IRON_D = M("fIronDark", (0.14, 0.14, 0.17), 0.5, 0.6)
OBS = M("fObs", (0.04, 0.05, 0.08), 0.14, 0.3)
OBSG = M("fObsGlass", (0.10, 0.07, 0.10), 0.12, 0.2, 0.0, 0.62)
BONEA = M("fBoneAsh", (0.78, 0.72, 0.64), 0.7)
MAGMA = M("fMagma", (1.0, 0.45, 0.08), 0.3, 0, 3.2)
MAGMA_D = M("fMagmaDeep", (0.95, 0.22, 0.04), 0.3, 0, 1.6)
EMBER = M("fEmber", (1.0, 0.80, 0.30), 0.3, 0, 3.6)
FLAME = M("fFlame", (1.0, 0.50, 0.12), 0.3, 0, 1.4, 0.85)


def vein(a, b, w=0.05, mat=None):
    d = Vector(b) - Vector(a)
    blade(a, d, (0, 0, 1) if abs(d.z) < abs(d.length) * 0.9 else (1, 0, 0), d.length, w, mat or MAGMA, th=0.02, belly=0.5, name="vein")


# ================================================================ A  ASHMOLE
def ashmole():
    tube([(0, 1.05, 0.72), (0, 0.4, 0.95), (0, -0.35, 1.0)], [(0.50, 0.46), (0.70, 0.62), (0.66, 0.58)], ASH, n=12, jit=0.025, name="body")
    for i in range(6):                                                           # ash-crust dorsal plates, overlapping
        y = 0.9 - i * 0.28
        blade((0, y, 1.35 - 0.02 * i), (0, -0.25, 0.55), (1, 0, 0), 0.55, 0.62 - 0.03 * i, ASH_L if i % 2 else BASALT, th=0.08, belly=0.55, name="plate")
        vein((0, y - 0.02, 1.62 - 0.02 * i), (0, y - 0.20, 1.72 - 0.02 * i), 0.05)
    for s in (-1, 1):                                                            # glowing flank cracks
        vein((s * 0.60, 0.75, 0.9), (s * 0.68, 0.35, 1.05), 0.05)
        vein((s * 0.64, 0.2, 1.1), (s * 0.60, -0.15, 0.78), 0.045)
    P("Head")
    tube([(0, -0.35, 1.0), (0, -0.95, 0.80), (0, -1.55, 0.52)], [(0.36, 0.34), (0.28, 0.26), (0.13, 0.12)], SCORCH, n=10, name="snout")
    ball((0, -1.62, 0.5), 0.09, EMBER, 1, name="nose")
    for k in range(6):                                                           # feeler whiskers of cooled slag
        a = k * 0.5 - 1.25
        horn((math.sin(a) * 0.09, -1.55, 0.52), (math.sin(a) * 0.9, -0.5, -0.2), 0.34, 0.018, CRUST, bend=(0, 0, -0.08), segs=3, n=4)
    for s in (-1, 1):
        eye((s * 0.2, -1.0, 0.97), 0.045, EMBER, (s * 0.5, -1, 0.1), glow=True, slant=0.3)
        blade((s * 0.28, -0.6, 1.08), (s * 0.5, 0.5, 0.6), (0, 0, 1), 0.55, 0.14, BASALT_L, th=0.06, name="brow")
    P("Jaw")
    tube([(0, -0.7, 0.60), (0, -1.15, 0.45), (0, -1.4, 0.40)], [(0.2, 0.15), (0.14, 0.1), (0.07, 0.06)], SCORCH, n=8, name="jaw")
    for k in (-1, 1):
        crystal((k * 0.07, -1.15, 0.54), (0, -0.2, 1), 0.2, 0.03, BONEA, 4, name="tooth")
    for s in (-1, 1):                                                            # enormous digging arms
        P("Arm", s)
        tube([(s * 0.62, -0.1, 1.15), (s * 1.05, -0.45, 0.62), (s * 1.12, -1.05, 0.30)], [(0.34, 0.30), (0.30, 0.28), (0.22, 0.2)], ASH, n=9, jit=0.02, name="arm")
        ball((s * 0.72, -0.12, 1.2), (0.36, 0.34, 0.30), BASALT, 1, name="shoulder")
        for z in (0.95, 0.72):
            blade((s * 0.95, -0.35, z), (s * 0.4, -0.5, -0.4), (0, 0, 1), 0.5, 0.2, BASALT_L, th=0.07, name="armor")
        ball((s * 1.12, -1.1, 0.30), (0.26, 0.2, 0.2), CRUST, 1, name="palm")
        for k in (-1.5, -0.5, 0.5, 1.5):                                         # four slab claws, glowing seam on each
            horn((s * 1.12 + k * 0.11, -1.2, 0.28), (k * 0.08, -1, -0.28), 0.8, 0.07, BONEA, bend=(0, -0.05, -0.18), segs=4, n=5, name="claw")
            horn((s * 1.12 + k * 0.11, -1.22, 0.33), (k * 0.08, -1, -0.28), 0.45, 0.03, MAGMA_D, segs=3, n=4, name="clawglow")
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.45, 0.85, 0.85), (s * 0.55, 1.0, 0.4), (s * 0.55, 0.85, 0.07)], [(0.26, 0.24), (0.2, 0.18), (0.16, 0.14)], ASH, n=8, name="leg")
        ball((s * 0.55, 0.78, 0.07), (0.22, 0.30, 0.07), CRUST, 1, name="foot")
        for k in (-1, 0, 1):
            horn((s * 0.55 + k * 0.08, 0.62, 0.06), (k * 0.2, -1, -0.05), 0.2, 0.03, BONEA)
    P("Tail")
    tube([(0, 1.05, 0.72), (0, 1.5, 0.62), (0, 1.8, 0.7)], [(0.3, 0.26), (0.2, 0.18), (0.12, 0.1)], ASH, n=8, name="tail")
    ball((0, 1.85, 0.7), 0.14, MAGMA, 1, name="tailember")


# ================================================================ B  CINDERSPINE
def cinderspine():
    tube([(0, 0.55, 1.0), (0, 0.2, 1.45), (0, -0.2, 1.85)], [(0.28, 0.26), (0.38, 0.34), (0.32, 0.3)], SCORCH, n=10, jit=0.02, name="torso")
    ball((0, 0.12, 1.25), (0.36, 0.3, 0.42), CRUST, 1, name="belly")
    for k in range(16):                                                           # the quill mantle
        t = k / 15
        base = V(0, 0.45 - 0.62 * t, 1.18 + 0.7 * t)
        for side in (-1, 0, 1):
            if side == 0 and k % 2:
                continue
            ln = 0.65 + 0.55 * math.sin(math.pi * (0.2 + 0.7 * t)) + 0.1 * side * side
            d = V(side * 0.55, 0.8 - 0.3 * t, 0.9 + 0.2 * t)
            horn(base + V(side * 0.14, 0, 0.05), d, ln, 0.04, OBS if (k + side) % 2 else IRON_D, bend=(0, 0.2, 0.1), segs=4, n=5, name="quill")
            if k % 2 == 0:
                horn(base + V(side * 0.14, 0, 0.05) + d.normalized() * ln * 0.78, d, ln * 0.28, 0.022, MAGMA, segs=2, n=4, name="quilltip")
    P("Head")
    tube([(0, -0.2, 1.85), (0, -0.62, 1.78), (0, -1.1, 1.58)], [(0.2, 0.2), (0.16, 0.15), (0.07, 0.07)], SCORCH, n=9, name="head")
    ball((0, -1.14, 1.57), 0.08, EMBER, 1, name="nose")
    for s in (-1, 1):
        eye((s * 0.14, -0.72, 1.86), 0.05, EMBER, (s * 0.6, -1, 0), glow=True, slant=0.4)
        horn((s * 0.12, -0.35, 1.98), (s * 0.5, 0.5, 0.8), 0.45, 0.035, BONEA, bend=(s * 0.1, 0.2, 0.0), segs=4, n=5, name="ear")
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.30, -0.1, 1.7), (s * 0.45, -0.35, 1.25), (s * 0.30, -0.65, 1.15)], [(0.1, 0.1), (0.08, 0.08), (0.07, 0.07)], SCORCH, n=7, name="arm")
        ball((s * 0.30, -0.7, 1.15), 0.09, MAGMA, 1, name="handglow")
        for k in (-1, 0, 1):
            horn((s * 0.30 + k * 0.04, -0.72, 1.14), (k * 0.2, -1, -0.2), 0.2, 0.02, BONEA)
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.22, 0.45, 1.05), (s * 0.28, 0.1, 0.65), (s * 0.28, 0.5, 0.35), (s * 0.28, 0.3, 0.04)], [(0.18, 0.17), (0.11, 0.1), (0.07, 0.07), (0.05, 0.05)], SCORCH, n=7, name="leg")
        for k in (-1, 0, 1):
            horn((s * 0.28, 0.25, 0.05), (k * 0.4, -1, -0.05), 0.3, 0.03, BONEA)
    P("Tail")
    tube([(0, 0.6, 1.0), (0, 1.2, 0.85), (0, 1.9, 0.95)], [(0.14, 0.12), (0.09, 0.08), (0.04, 0.04)], SCORCH, n=7, name="tail")
    for k in range(5):
        horn((0, 1.45 + 0.1 * k, 0.9 + 0.02 * k), (0, 0.4, 1), 0.4 - 0.04 * k, 0.03, OBS if k % 2 else IRON_D, name="tailquill")
    ball((0, 1.95, 0.97), 0.07, MAGMA, 1, name="tailtip")


# ================================================================ C  BASALT RAM
def basaltram():
    tube([(0, 1.0, 1.25), (0, 0.2, 1.4), (0, -0.55, 1.35)], [(0.72, 0.68), (0.85, 0.78), (0.78, 0.72)], BASALT, n=12, jit=0.02, name="body")
    for i in range(5):                                                           # hexagonal basalt columns forming a ridge
        for s in (-1, 1):
            crystal((s * 0.28, 0.85 - i * 0.38, 1.85 - 0.04 * i), (s * 0.18, -0.12 + 0.05 * i, 1), 0.85 - abs(i - 2) * 0.1, 0.16, BASALT_L if (i + s) % 2 else BASALT, 6, name="column")
        crystal((0, 0.9 - i * 0.38, 2.0), (0, -0.1, 1), 0.62, 0.12, BASALT, 6, name="column")
        vein((0, 0.75 - i * 0.38, 1.96), (0, 0.72 - i * 0.38, 2.4), 0.04)
    for s in (-1, 1):                                                            # lava cracks between the flank slabs
        for k in range(3):
            vein((s * 0.82, 0.8 - k * 0.5, 1.0), (s * 0.78, 0.55 - k * 0.5, 1.5), 0.05)
    P("Head")
    tube([(0, -0.55, 1.35), (0, -1.15, 1.18), (0, -1.65, 0.95)], [(0.46, 0.44), (0.40, 0.38), (0.30, 0.28)], BASALT_L, n=9, name="head")
    ball((0, -1.7, 0.92), (0.30, 0.18, 0.2), CRUST, 1, name="muzzle")
    for s in (-1, 1):
        eye((s * 0.30, -1.25, 1.32), 0.06, EMBER, (s * 0.5, -1, 0), glow=True, slant=0.35)
        horn((s * 0.34, -1.05, 1.5), (s * 1.0, 0.2, 0.55), 1.25, 0.15, BASALT, bend=(s * 0.1, -0.55, -0.85), segs=7, n=8, name="horn")
        horn((s * 0.36, -1.05, 1.52), (s * 1.0, 0.2, 0.55), 1.05, 0.05, MAGMA_D, bend=(s * 0.1, -0.55, -0.85), segs=6, n=5, name="hornvein")
        crystal((s * 0.30, -1.45, 1.55), (s * 0.3, 0.2, 1), 0.3, 0.06, BASALT_L, 6, name="brow")
    for pos, nm in ((( -1, 0.75), "0L"), ((1, 0.75), "0R"), ((-1, -0.35), "1L"), ((1, -0.35), "1R")):
        s, y = pos
        P("Leg" + nm[0], s)
        tube([(s * 0.55, y, 1.15), (s * 0.62, y + 0.05, 0.55), (s * 0.62, y, 0.12)], [(0.30, 0.28), (0.24, 0.22), (0.2, 0.2)], BASALT, n=8, name="leg")
        crystal((s * 0.62, y, 0.02), (0, 0, 1), 0.2, 0.22, CRUST, 6, name="hoof")
        vein((s * 0.66, y, 0.3), (s * 0.66, y, 0.8), 0.04)
    P("Tail")
    tube([(0, 1.0, 1.2), (0, 1.5, 1.05)], [(0.18, 0.16), (0.08, 0.08)], CRUST, n=7, name="tail")
    ball((0, 1.55, 1.05), 0.12, MAGMA, 1, name="tailember")


# ================================================================ D  LAVAFIN
def lavafin():
    pts = [(0, -0.75, 0.62), (0, -0.1, 0.62), (0, 0.8, 0.60), (0, 1.7, 0.62), (0, 2.45, 0.95), (0, 2.85, 1.55), (0, 2.65, 2.15)]
    rad = [(0.30, 0.22), (0.46, 0.34), (0.52, 0.36), (0.42, 0.30), (0.32, 0.26), (0.22, 0.2), (0.08, 0.08)]
    tube(pts, rad, SCORCH, n=12, jit=0.02, name="body")
    for i in range(14):                                                           # glowing mottle spots along the back
        t = i / 13
        k = min(5, int(t * 5.99))
        a, b = Vector(pts[k]), Vector(pts[k + 1])
        p = a.lerp(b, t * 6 - k)
        ball(p + V((i % 3 - 1) * 0.14, 0, 0.26 * (k < 4)), 0.05 + 0.02 * (i % 2), MAGMA if i % 3 == 0 else MAGMA_D, 1, name="spot") if k < 4 else None
    for i in range(5):                                                            # dorsal flame-fin
        t = i / 10
        k = min(5, int(t * 5.99))
        a, b = Vector(pts[k]), Vector(pts[k + 1])
        p = a.lerp(b, t * 6 - k)
        blade(p + V(0, 0, 0.3), (0, 0.2, 1), (1, 0, 0), 0.4 + 0.4 * math.sin(math.pi * t), 0.14, FLAME, th=0.02, belly=0.5, name="fin")
    P("Head")
    tube([(0, -0.75, 0.62), (0, -1.15, 0.95), (0, -1.55, 1.22)], [(0.28, 0.2), (0.3, 0.2), (0.22, 0.14)], SCORCH, n=10, name="head")
    ball((0, -1.5, 1.12), (0.28, 0.2, 0.12), CRUST, 1, name="jawline")
    ball((0, -1.7, 1.2), (0.12, 0.05, 0.07), MAGMA, 1, name="mouthglow")
    for s in (-1, 1):
        eye((s * 0.2, -1.3, 1.3), 0.055, EMBER, (s * 0.6, -1, 0.2), glow=True, slant=0.3)
        for k in range(4):                                                        # external gills of flame
            a = 0.4 + k * 0.22
            blade((s * 0.22, -1.0, 1.1 + 0.04 * k), (s * math.cos(a), 0.0, math.sin(a) * 0.9), (0, 1, 0), 0.65 - 0.06 * k, 0.12, FLAME if k % 2 else MAGMA_D, th=0.02, curl=(0, 0, 0.05), name="gill")
    for pos in ((-1, -0.25), (1, -0.25), (-1, 1.2), (1, 1.2)):
        s, y = pos
        P("Leg" + ("0" if y < 0 else "1"), s)
        tube([(s * 0.38, y, 0.6), (s * 0.78, y - 0.05, 0.38), (s * 0.82, y - 0.25, 0.06)], [(0.15, 0.13), (0.11, 0.1), (0.1, 0.08)], SCORCH, n=7, name="leg")
        for k in (-1, 0, 1):
            horn((s * 0.82 + k * 0.05, y - 0.3, 0.05), (k * 0.2, -1, -0.05), 0.22, 0.025, BONEA)
    P("Tail")
    ball((0, 2.65, 2.25), (0.14, 0.14, 0.18), FLAME, 1, name="tailflame")


# ================================================================ E  SLAG TITAN
def slagtitan():
    for s in (-1, 1):                                                            # short pillar legs
        P("Leg", s)
        tube([(s * 0.42, 0.0, 1.55), (s * 0.5, 0.05, 0.8), (s * 0.52, 0.0, 0.1)], [(0.34, 0.32), (0.28, 0.26), (0.30, 0.34)], BASALT, n=8, name="leg")
        blade((s * 0.52, -0.2, 0.9), (0, -1, 0), (1, 0, 0), 0.5, 0.45, IRON_D, th=0.08, name="kneeguard")
        ball((s * 0.52, -0.1, 0.1), (0.36, 0.5, 0.12), IRON_D, 1, name="foot")
    P("Body")
    ball((0, 0, 1.75), (0.62, 0.5, 0.35), IRON_D, 1, name="hips")
    tube([(0, 0.05, 1.8), (0, -0.05, 2.5), (0, -0.1, 3.05)], [(0.58, 0.5), (0.66, 0.58), (0.62, 0.5)], CRUST, n=12, jit=0.02, name="torso")
    ball((0, -0.42, 2.35), (0.52, 0.2, 0.48), MAGMA_D, 1, name="furnace")
    torus((0, -0.5, 2.35), 0.52, 0.09, IRON, normal=(0, -1, 0), n=24, m=6, name="furnacerim")
    for k in range(6):                                                           # furnace grate bars
        x = (k - 2.5) * 0.18
        blade((x, -0.57, 1.95), (0, 0, 1), (1, 0, 0), 0.8, 0.035, IRON_D, th=0.03, name="bar")
    ball((0, -0.45, 2.35), (0.38, 0.14, 0.34), MAGMA, 1, name="furnacecore")
    ball((0, 0, 3.0), (1.05, 0.55, 0.42), BASALT, 1, jit=0.02, name="shoulders")             # wide slab shoulders
    for s in (-1, 1):
        for k in range(3):
            crystal((s * (0.55 + 0.32 * k), 0.0, 3.35 - 0.04 * k), (s * 0.2, 0, 1), 0.55 - 0.1 * k, 0.14, BASALT_L, 6, name="shouldercol")
        vein((s * 0.5, -0.3, 3.1), (s * 0.7, -0.3, 2.75), 0.05)
    P("Head")
    ball((0, -0.12, 3.5), (0.3, 0.3, 0.3), IRON, 1, name="head")
    blade((0, -0.4, 3.52), (0, -1, 0), (1, 0, 0), 0.5, 0.45, IRON_D, th=0.05, belly=0.45, name="mask")
    for s in (-1, 1):
        eye((s * 0.13, -0.42, 3.55), 0.05, EMBER, (s * 0.4, -1, 0), glow=True, slant=0.5)
    horn((0, -0.1, 3.75), (0, 0.2, 1), 0.75, 0.1, IRON_D, segs=5, n=7, name="chimney")
    ball((0, -0.05, 4.55), (0.18, 0.18, 0.22), FLAME, 1, name="smokeglow")
    P("ArmR")                                                                    # the giant hammer arm
    tube([(0.95, 0.0, 3.05), (1.5, -0.35, 2.1), (1.55, -0.85, 1.0)], [(0.4, 0.38), (0.5, 0.48), (0.55, 0.5)], CRUST, n=10, jit=0.02, name="armR")
    ball((1.55, -1.0, 0.75), (0.95, 0.75, 0.62), IRON_D, 1, name="fist")
    blade((1.55, -1.0, 1.28), (0, 0, 1), (1, 0, 0), 0.25, 1.5, IRON, th=0.12, name="anviltop")
    for k in range(5):
        vein((1.1 + 0.2 * k, -1.1, 0.7), (1.1 + 0.2 * k, -1.2, 1.1), 0.045)
    P("ArmL")
    tube([(-0.95, 0.0, 3.05), (-1.15, -0.3, 2.4), (-1.0, -0.6, 1.8)], [(0.2, 0.2), (0.15, 0.15), (0.12, 0.12)], CRUST, n=8, name="armL")
    ball((-1.0, -0.65, 1.7), (0.17, 0.17, 0.17), MAGMA, 1, name="handglow")
    for z in (2.4, 2.1):
        torus((-1.1, -0.3, z), 0.22, 0.045, IRON, normal=(0.3, 0, 1), n=14, m=5, name="chain")


# ================================================================ F  CRUCIBLE WISP
def crucible():
    prof = [(0.05, 3.7), (0.35, 3.6), (0.62, 3.35), (0.8, 3.0), (0.84, 2.7), (0.92, 2.45), (1.0, 2.25)]
    lathe(prof, OBSG, c=(0, 0, 0), n=20, jit=0.01, name="bell", cap=False)
    torus((0, 0, 2.27), 0.98, 0.09, IRON, normal=(0, 0, 1), n=26, m=6, name="rim")
    for k in range(10):                                                           # glowing cracks running over the shell
        t = math.tau * k / 10
        vein((math.cos(t) * 0.8, math.sin(t) * 0.8, 2.55), (math.cos(t + 0.15) * 0.52, math.sin(t + 0.15) * 0.52, 3.3), 0.04)
    ball((0, 0, 2.7), (0.42, 0.42, 0.4), MAGMA_D, 1, name="coreglow")
    ball((0, 0, 2.7), (0.26, 0.26, 0.25), EMBER, 1, name="core")
    P("Head")
    for s in (-1, 1):
        eye((s * 0.30, -0.78, 3.0), 0.06, EMBER, (s * 0.4, -1, 0), glow=True, slant=0.55)
    horn((0, 0, 3.7), (0, 0, 1), 0.5, 0.06, IRON, segs=4, n=6, name="hook")
    torus((0, 0, 4.35), 0.12, 0.03, IRON, normal=(1, 0, 0), n=14, m=5, name="ring")
    for k in range(9):                                                            # dripping tendrils with ember beads
        t = math.tau * k / 9
        x, y = math.cos(t) * 0.66, math.sin(t) * 0.66
        P("Arm" if k % 2 else "Tail")
        tube([(x, y, 2.3), (x * 1.15, y * 1.15, 1.7), (x * 0.9 + 0.1 * math.sin(k), y * 0.9, 1.1), (x * 1.0, y * 1.0, 0.65)], [0.06, 0.05, 0.04, 0.025], IRON_D, n=6, name="tendril")
        ball((x * 1.0, y * 1.0, 0.62), 0.07, MAGMA, 1, name="bead")
    for k in range(7):                                                            # orbiting cinder shards
        t = math.tau * k / 7 + 0.3
        crystal((math.cos(t) * 1.3, math.sin(t) * 1.3, 1.9 + 0.35 * math.sin(k * 2.1)), (math.cos(t), math.sin(t), 0.6), 0.28, 0.06, BASALT_L if k % 2 else MAGMA_D, 4, name="shard")


ROW = [(ashmole, "A_Ashmole", -5.6, 9.0, 12, "A  ASHMOLE", "low slab-clawed digger - melee"),
       (cinderspine, "B_Cinderspine", 0.0, 9.0, 16, "B  CINDERSPINE", "hunched quill-back - ranged"),
       (basaltram, "C_Basaltram", 5.6, 9.0, 14, "C  BASALT RAM", "column-backed charger - melee"),
       (lavafin, "D_Lavafin", -5.6, -2.5, 18, "D  LAVAFIN", "arched fire salamander - ranged"),
       (slagtitan, "E_Slagtitan", 0.0, -2.5, 16, "E  SLAG TITAN", "giant hammer-arm - melee tank"),
       (crucible, "F_Crucible", 5.6, -2.5, 8, "F  CRUCIBLE WISP", "floating molten bell - ranged")]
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


floor_m = M("s5Floor", (0.16, 0.14, 0.15), 0.95)
pad_m = M("s5Pad", (0.30, 0.27, 0.27), 0.9)
title_m = M("s5Title", (1.0, 0.9, 0.75), 0.5, 0, 1.2)
flat("STAGE_ground", [(-60, -40, -0.02), (60, -40, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in ROW:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 2.7, y + math.sin(TAU * i / 48) * 2.7, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 3.9, 0.34, title_m)
    label("STAGE_s_" + name, sub, x, y - 4.4, 0.22, title_m)
world = sc.world or bpy.data.worlds.new("F5R3_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.20, 0.13, 0.12, 1)
bg.inputs[1].default_value = 0.8
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.4, (1.0, 0.90, 0.80)), ("STAGE_fill", (68, 0, 50), 1.1, (1.0, 0.75, 0.6)),
                               ("STAGE_rim", (55, 0, 160), 3.2, (1.0, 0.55, 0.3))):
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


shot(camera("cam_all", (0, 2.0, 1.7), 36, 20, 50), "roster_all.png", 2600, 1500)
for nm, tx, ty, az, tz in (("A_Ashmole", -5.6, 9.0, 20, 1.0), ("B_Cinderspine", 0.0, 9.0, 22, 1.2), ("C_Basaltram", 5.6, 9.0, -15, 1.2),
                           ("D_Lavafin", -5.6, -2.5, 20, 1.2), ("E_Slagtitan", 0.0, -2.5, 22, 2.0), ("F_Crucible", 5.6, -2.5, -15, 2.2)):
    shot(camera("cam_" + nm, (tx, ty - 0.3, tz), 14.5, 10, 50, az), "close_%s.png" % nm, 1500, 1100, [nm])
for o in sc.objects:
    o.hide_render = False
print("F5 v3 built")
