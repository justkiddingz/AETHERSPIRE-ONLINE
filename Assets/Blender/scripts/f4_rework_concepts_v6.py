"""
Aetherspire Online - FLOOR 4 concept v6 (user 2026-12-09: rebuild from scratch, F1 lineup = master art direction).
Same hand-faceted method as f1_rework_concepts.py (tube / horn / blade / crystal / ball, NO sphere-union blobs).
A HOARSTALKER (tall hunched antlered stalker), B RIMEBACK (low glacier-shell crab, one huge claw), C TUSKMAW (inverted-triangle tusked brute).
Output -> Assets/Blender/Floor4Rework/v6.   Run: exec(open(r"<repo>/Assets/Blender/scripts/f4_rework_concepts_v6.py", encoding="utf-8").read())
"""
import os
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
_head = _src[:_src.index("# ------------------------------------------------------------------ slimes")].replace('SCENE = "F1Rework"', 'SCENE = "F4Rework6"')
exec(_head)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v6")
os.makedirs(OUT, exist_ok=True)

FUR = M("hFur", (0.80, 0.86, 0.94), 0.95)
FUR_L = M("hFurLight", (0.95, 0.98, 1.0), 0.95)
FUR_D = M("hFurDark", (0.30, 0.37, 0.50), 0.95)
SLATE = M("hSlate", (0.17, 0.22, 0.34), 0.8)
ICE = M("hIce", (0.55, 0.82, 0.97), 0.18, 0, 0.18)
ICE_D = M("hIceDeep", (0.28, 0.55, 0.85), 0.2, 0, 0.12)
GLAC = M("hGlacier", (0.66, 0.80, 0.93), 0.35)
BONEI = M("hBone", (0.88, 0.90, 0.88), 0.5)
GLOWC = M("hGlow", (0.40, 0.95, 1.0), 0.25, 0, 2.8)
SKIN = M("hSkin", (0.42, 0.50, 0.66), 0.85)


def tuft(p, d, ln, w, mat=None, side=(1, 0, 0)):
    blade(p, d, side, ln, w, mat or FUR, th=0.035, belly=0.4)


def antler(base, d, length, r, s, depth=2):
    """Frozen branching antler: curved main beam with forked tines (asymmetric via length/r)."""
    base, d = Vector(base), Vector(d).normalized()
    bend = V(s * 0.25, 0.35, 0.1) * length
    horn(base, d, length, r, ICE, bend=bend, segs=6, n=6, name="antler")
    for t, k in ((0.35, 1.0), (0.55, 0.85), (0.78, 0.6)):
        p = base + d * length * t + bend * t * t
        side = V(s * 0.9, -0.5 + t * 0.9, 0.55)
        horn(p, side, length * 0.42 * k, r * 0.55, ICE, bend=(0, 0.1, 0.12), segs=4, n=5, name="tine")
        if depth > 1 and t < 0.6:
            horn(p + side.normalized() * length * 0.2 * k, V(s * 0.3, 0.2, 1), length * 0.2, r * 0.3, ICE, segs=3, n=4, name="tine2")


# ============================================================ A  HOARSTALKER
def hoarstalker():
    # torso: hunched, ribs showing, narrow waist, heavy shoulders
    tube([(0, 0.55, 1.30), (0, 0.42, 1.65), (0, 0.18, 2.00), (0, -0.12, 2.30)],
         [(0.26, 0.22), (0.30, 0.26), (0.46, 0.38), (0.60, 0.42)], FUR_D, n=11, jit=0.02, name="torso")
    for i, z in enumerate((1.58, 1.76, 1.94, 2.10)):
        y = 0.52 - (z - 1.3) * 0.43
        torus((0, y + 0.02, z), 0.30 + i * 0.045, 0.034, BONEI, normal=(0, 0, 1), n=16, m=5, arc=0.56, start=1.5 * math.pi - math.pi * 0.56, name="rib")
    ball((0, -0.05, 1.82), (0.17, 0.10, 0.34), GLOWC, 2, name="chestlight")
    crystal((0, -0.02, 1.65), (0, -0.6, 0.35), 0.28, 0.07, ICE, 5)
    # frost mantle: shaggy shoulder cape + spine fur
    for s in (-1, 1):
        for k, (x, z, ln) in enumerate(((0.35, 2.32, 0.7), (0.6, 2.25, 0.8), (0.82, 2.10, 0.65), (0.5, 2.0, 0.6))):
            tuft((s * x, 0.0 + k * 0.03, z), (s * 0.5, 0.6, -0.5 - k * 0.1), ln, 0.17, FUR_L if k % 2 else FUR)
        crystal((s * 0.72, 0.1, 2.32), (s * 0.55, 0.35, 0.8), 0.55, 0.10, ICE, 6)
        crystal((s * 0.95, 0.0, 2.18), (s * 1.0, 0.1, 0.55), 0.34, 0.07, ICE, 5)
    for i, z in enumerate((2.38, 2.15, 1.92, 1.70, 1.48)):
        y = 0.55 - (z - 1.3) * 0.43 + 0.22
        tuft((0, y, z), (0, 0.8, 0.55 - i * 0.12), 0.46 - i * 0.04, 0.12, FUR_L)
        crystal((0, y + 0.04, z), (0, 0.7, 0.8), 0.34 - i * 0.03, 0.06, ICE_D, 5)
    # digitigrade legs
    for s in (-1, 1):
        P("Leg", s)
        x = s * 0.28
        tube([(x, 0.48, 1.40), (s * 0.36, -0.05, 0.92), (s * 0.34, 0.52, 0.52), (s * 0.32, 0.44, 0.10)],
             [0.20, 0.16, 0.10, 0.075], FUR_D, n=9, jit=0.012, name="leg")
        tube([(s * 0.32, 0.44, 0.08), (s * 0.30, -0.10, 0.05)], [(0.09, 0.05), (0.07, 0.04)], SKIN, n=7, name="foot")
        for k in (-1, 0, 1):
            horn((s * 0.30 + k * 0.06, -0.14, 0.05), (k * 0.1, -1, -0.1), 0.2, 0.03, ICE)
        for z in (1.15, 0.95):
            tuft((s * 0.40, 0.05, z), (s * 0.6, 0.1, -1), 0.3, 0.1, FUR)
        horn((s * 0.40, 0.58, 0.58), (s * 0.2, 1, 0.2), 0.32, 0.05, ICE)           # hock spur
    # long arms to the ground
    for s in (-1, 1):
        P("Arm", s)
        tube([(s * 0.60, -0.12, 2.18), (s * 0.80, -0.28, 1.42), (s * 0.85, -0.52, 0.72), (s * 0.84, -0.72, 0.30)],
             [0.17, 0.14, 0.11, 0.10], FUR_D, n=9, jit=0.012, name="arm")
        for z in (1.5, 1.2, 0.95):
            tuft((s * 0.84, -0.3, z), (s * 0.3, 0.0, -1), 0.4, 0.11, FUR)
        ball((s * 0.84, -0.78, 0.26), (0.13, 0.15, 0.12), SKIN, 2)
        for k in (-1, 0, 1):
            horn((s * 0.84 + k * 0.07, -0.88, 0.22), (k * 0.12, -1, -0.45), 0.5, 0.035, ICE, bend=(0, -0.05, -0.12))
    # neck + deer-wolf head, long muzzle
    P("Head")
    tube([(0, -0.18, 2.28), (0, -0.50, 2.55), (0, -0.78, 2.62)], [(0.30, 0.28), (0.23, 0.22), (0.20, 0.20)], FUR_D, n=9, name="neck")
    tube([(0, -0.82, 2.70), (0, -1.12, 2.64), (0, -1.55, 2.50)], [(0.21, 0.24), (0.15, 0.16), (0.09, 0.09)], FUR, n=9, name="muzzle")
    ball((0, -1.58, 2.52), (0.09, 0.07, 0.07), SLATE, 2)
    P("Jaw")
    tube([(0, -0.95, 2.50), (0, -1.28, 2.38), (0, -1.50, 2.36)], [(0.13, 0.06), (0.10, 0.05), (0.06, 0.035)], FUR_L, n=8, name="jaw")
    for k in (-1, 0, 1):
        horn((k * 0.055, -1.32, 2.42), (0, -0.2, 1), 0.12, 0.022, BONEI)
    P("Head")
    for k in (-1, 0, 1):
        horn((k * 0.06, -1.40, 2.46), (0, -0.1, -1), 0.14, 0.024, BONEI)
    for s in (-1, 1):
        eye((s * 0.15, -1.05, 2.76), 0.075, GLOWC, (s * 0.4, -1, 0), glow=True, slant=0.5)
        blade((s * 0.08, -0.98, 2.84), (s * 0.7, -0.3, 0.35), (0, 0, 1), 0.34, 0.08, SLATE, th=0.05)     # brow
        blade((s * 0.2, -0.76, 2.72), (s * 1, 0.5, -0.1), (0, 0, 1), 0.5, 0.11, FUR, th=0.04)          # ear
    antler((0.12, -0.78, 2.84), (0.35, 0.25, 1), 1.25, 0.075, 1)             # long right antler
    antler((-0.12, -0.78, 2.84), (-0.45, 0.2, 1), 0.85, 0.07, -1, depth=1)   # shorter, broken left
    # beard of icicles + chest ruff
    for k in range(7):
        x = (k - 3) * 0.075
        horn((x, -1.30, 2.30), (x * 0.5, -0.2, -1), 0.22 + (3 - abs(k - 3)) * 0.06, 0.025, ICE)
    for k in range(9):
        a = (k - 4) * 0.2
        tuft((math.sin(a) * 0.5, -0.3 - math.cos(a) * 0.12, 2.10), (math.sin(a), -0.5, -0.6), 0.45, 0.12, FUR_L)
    P("Tail")
    # tail with ice crest
    tube([(0, 0.55, 1.30), (0, 1.00, 1.05), (0, 1.55, 0.70), (0, 2.05, 0.35)], [0.14, 0.11, 0.08, 0.03], FUR_D, n=7, name="tail")
    for i, (y, z) in enumerate(((1.05, 1.20), (1.35, 1.0), (1.65, 0.80))):
        crystal((0, y, z), (0, 0.5, 1), 0.3, 0.06, ICE, 5)


# ============================================================ B  RIMEBACK
def rimeback():
    # shell: low glacier dome over a dark crab body
    ball((0, 0, 0.78), (1.15, 0.95, 0.50), SLATE, 3, jit=0.05, name="shell_under")
    ball((0, 0.05, 0.98), (1.10, 0.90, 0.42), GLAC, 3, jit=0.07, name="shell")
    ball((0, 0.0, 0.60), (1.28, 1.05, 0.22), ICE_D, 2, jit=0.04, name="rim")
    rg = random.Random(4)
    for r in range(4):                                         # glacier ridge rows: jagged slabs, tall in the middle
        for k in range(8):
            x = (k - 3.5) * 0.30 + rg.uniform(-0.05, 0.05)
            y = -0.55 + r * 0.38 + rg.uniform(-0.04, 0.04)
            h = (0.55 + 0.35 * rg.random()) * (1.0 - abs(x) * 0.28) * (1 - abs(y) * 0.2)
            crystal((x, y, 1.12 - abs(x) * 0.2), (x * 0.18, 0.12, 1), h, 0.11 + 0.04 * rg.random(), ICE if (k + r) % 3 else GLAC, 5)
    for k in range(5):                                          # crevasse glow lines along the shell
        x = (k - 2) * 0.42
        pts = [(x + 0.1 * ((i % 2) - 0.5), -0.6 + i * 0.3, 1.34 - abs(x) * 0.24 - i * 0.03) for i in range(5)]
        tube(pts, [0.02] * 5, GLOWC, n=4, name="crevasse")
    # eyes on stalks + brow
    for s in (-1, 1):
        tube([(s * 0.35, -0.80, 0.98), (s * 0.40, -1.00, 1.30), (s * 0.42, -1.12, 1.52)], [0.07, 0.06, 0.05], SKIN, n=6, name="stalk")
        ball((s * 0.42, -1.14, 1.55), 0.12, SLATE, 2)
        eye((s * 0.42, -1.25, 1.57), 0.085, GLOWC, (s * 0.2, -1, 0), glow=True, slant=0.5)
        blade((s * 0.42, -1.16, 1.66), (s * 0.4, -0.5, 0.1), (0, 0, 1), 0.3, 0.07, SLATE, th=0.05)
    # mandibles + icicle beard
    for s in (-1, 1):
        horn((s * 0.14, -0.95, 0.62), (s * 0.5, -1, -0.2), 0.45, 0.08, BONEI, bend=(-s * 0.25, -0.1, -0.1))
    for k in range(9):
        x = (k - 4) * 0.12
        horn((x, -0.92, 0.55), (x * 0.4, -0.3, -1), 0.28 + (4 - abs(k - 4)) * 0.06, 0.035, ICE)
    # six walking legs (3 per side), spiked knees
    for s in (-1, 1):
        for i in range(3):
            P("Leg%d" % i, s)
            y0 = -0.35 + i * 0.5
            spread = 0.15 * (i - 1)
            tube([(s * 0.95, y0 * 0.8, 0.68), (s * 1.65, y0 + spread, 1.15), (s * 2.15, y0 + 0.2 + spread, 0.55), (s * 2.40, y0 + 0.25 + spread, 0.0)],
                 [0.15, 0.12, 0.09, 0.03], SLATE, n=7, jit=0.01, name="leg")
            crystal((s * 1.65, y0 + spread, 1.20), (s * 0.3, 0, 1), 0.34, 0.07, ICE, 5)
            horn((s * 2.05, y0 + spread + 0.1, 0.78), (s * 0.4, 0.3, 1), 0.2, 0.04, ICE)
    # big claw (left, front) and small claw (right)
    P("ClawL")
    tube([(-0.95, -0.65, 0.85), (-1.55, -1.15, 1.20), (-1.80, -1.85, 0.95)], [0.30, 0.28, 0.30], SLATE, n=9, jit=0.012, name="clawarm")
    for k in range(4):
        crystal((-1.35 - k * 0.12, -1.0 - k * 0.2, 1.38), (-0.2, -0.2, 1), 0.34, 0.08, ICE, 5)
    ball((-1.82, -2.10, 0.98), (0.60, 0.65, 0.48), GLAC, 3, jit=0.03, name="palm")
    horn((-1.85, -2.35, 1.30), (0.15, -1, 0.25), 1.55, 0.30, GLAC, bend=(0.9, -0.2, -0.65), segs=6, n=7, name="pincer_up")
    horn((-1.85, -2.35, 0.68), (0.15, -1, -0.12), 1.35, 0.25, SLATE, bend=(0.9, -0.1, 0.55), segs=6, n=7, name="pincer_low")
    for k in range(5):
        crystal((-1.85 + 0.12 * k, -2.6 - 0.2 * k, 1.05 - 0.08 * k), (0.35, -0.2, 0.3), 0.20, 0.045, BONEI, 4)
    for k in range(4):
        crystal((-1.5 - k * 0.12, -2.15 - k * 0.1, 1.38), (-0.3, -0.1, 1), 0.46 - k * 0.06, 0.09, ICE, 5)
    tube([(-1.85, -2.4, 1.18), (-1.6, -2.9, 1.08), (-1.2, -3.2, 0.95)], [0.03, 0.03, 0.03], GLOWC, n=4, name="clawglow")
    P("ClawR")
    tube([(0.95, -0.55, 0.85), (1.35, -1.0, 1.0), (1.50, -1.45, 0.85)], [0.17, 0.15, 0.15], SLATE, n=8, name="smallarm")
    ball((1.52, -1.60, 0.86), (0.26, 0.30, 0.24), GLAC, 2)
    horn((1.52, -1.8, 1.0), (0.2, -1, 0.25), 0.6, 0.12, GLAC, bend=(-0.3, -0.05, -0.2), segs=5)
    horn((1.52, -1.8, 0.74), (0.2, -1, -0.1), 0.55, 0.10, SLATE, bend=(-0.3, 0, 0.2), segs=5)


# ============================================================ C  TUSKMAW
def tuskmaw():
    # short thick legs
    for s in (-1, 1):
        P("Leg", s)
        tube([(s * 0.46, 0.05, 1.10), (s * 0.50, 0.0, 0.55), (s * 0.50, -0.05, 0.12)], [0.40, 0.34, 0.34], FUR_D, n=10, jit=0.015, name="leg")
        ball((s * 0.50, -0.30, 0.12), (0.38, 0.48, 0.14), SLATE, 2)
        for k in (-1, 0, 1):
            horn((s * 0.50 + k * 0.14, -0.72, 0.12), (k * 0.1, -1, 0), 0.22, 0.06, BONEI)
        for z in (0.95, 0.75, 0.5):
            tuft((s * 0.62, -0.05, z), (s * 0.4, 0, -1), 0.38, 0.14, FUR)
    # barrel torso: inverted triangle (narrow hips, enormous shoulders)
    tube([(0, 0.1, 1.00), (0, 0.0, 1.55), (0, -0.05, 2.15), (0, -0.05, 2.45)], [(0.50, 0.46), (0.68, 0.56), (1.00, 0.72), (0.90, 0.60)], FUR_D, n=13, jit=0.03, name="torso")
    ball((0, -0.38, 1.45), (0.62, 0.42, 0.55), SKIN, 2, jit=0.02, name="belly")
    for k in range(6):                                       # belly fur apron
        x = (k - 2.5) * 0.24
        tuft((x, -0.62, 1.2), (x * 0.3, -0.25, -1), 0.55, 0.15, FUR_L)
    # glacier-slab cloak on the back
    rg = random.Random(9)
    for r, (z, wid) in enumerate(((2.55, 0.9), (2.25, 1.0), (1.95, 0.9), (1.65, 0.7))):
        for k in range(5):
            x = (k - 2) * wid * 0.45 + rg.uniform(-0.05, 0.05)
            blade((x, 0.55, z), (x * 0.15, 0.55 + 0.1 * r, 0.8 - 0.25 * r), (1, 0, 0), 0.95 - 0.12 * r + rg.uniform(-0.1, 0.1), 0.26, GLAC if (k + r) % 2 else ICE, th=0.09, belly=0.5)
    for s in (-1, 1):                                        # shoulder pauldrons: stacked ice slabs
        for k, (dx, dz, ln) in enumerate(((0.95, 2.50, 0.85), (1.15, 2.30, 0.7), (1.25, 2.05, 0.55))):
            blade((s * dx, -0.05, dz), (s * 0.7, 0.1, 0.6 - 0.3 * k), (0, 0, 1), ln, 0.30, GLAC, th=0.1, belly=0.5)
        crystal((s * 0.80, -0.05, 2.62), (s * 0.4, 0.1, 1), 0.7, 0.14, ICE, 6)
    # left arm: hangs to the ground, huge fist
    P("Arm", -1)
    tube([(-1.02, -0.02, 2.30), (-1.36, -0.18, 1.35), (-1.42, -0.45, 0.55)], [0.42, 0.46, 0.42], FUR_D, n=10, jit=0.02, name="armL")
    for z in (1.7, 1.35, 1.0):
        tuft((-1.4, -0.1, z), (-0.4, 0, -1), 0.5, 0.16, FUR)
    ball((-1.44, -0.62, 0.34), (0.52, 0.52, 0.42), SKIN, 2, jit=0.02, name="fistL")
    for k in range(4):
        crystal((-1.44 + (k - 1.5) * 0.2, -1.05, 0.50), (0, -1, 0.1), 0.26, 0.07, ICE, 5)
    # right arm: raised with a whale-rib club
    P("Arm", 1)
    tube([(1.02, -0.02, 2.30), (1.55, -0.30, 2.05), (1.70, -0.75, 2.45)], [0.40, 0.36, 0.30], FUR_D, n=10, jit=0.02, name="armR")
    ball((1.72, -0.82, 2.55), (0.34, 0.34, 0.30), SKIN, 2)
    tube([(1.72, -0.85, 2.15), (1.85, -0.95, 3.0), (2.0, -1.0, 3.9), (1.9, -1.0, 4.55)], [0.12, 0.17, 0.22, 0.10], BONEI, n=7, name="club")
    for i in range(6):
        z = 2.8 + i * 0.30
        horn((1.9 + 0.04 * i, -1.0, z), (0.2, -0.3, 0.3), 0.3, 0.06, ICE_D, segs=3, n=5)
    tube([(1.6, -0.9, 2.55), (1.5, -1.0, 2.0)], [0.06, 0.05], GLOWC, n=4)
    # small head, walrus jowl, long tusks
    P("Head")
    tube([(0, -0.10, 2.40), (0, -0.40, 2.65)], [(0.45, 0.38), (0.36, 0.32)], FUR_D, n=10, name="neck")
    ball((0, -0.52, 2.78), (0.40, 0.40, 0.34), SKIN, 2, jit=0.015, name="head")
    ball((0, -0.76, 2.55), (0.50, 0.30, 0.26), FUR_L, 2, jit=0.015, name="jowl")
    ball((0, -0.98, 2.62), (0.14, 0.10, 0.10), SLATE, 2)
    for s in (-1, 1):
        horn((s * 0.30, -0.80, 2.50), (s * 0.22, -0.55, -1), 1.05, 0.085, BONEI, bend=(s * 0.12, -0.55, 0.3), segs=6, n=7, name="tusk")
        horn((s * 0.15, -0.86, 2.48), (s * 0.1, -1, -0.3), 0.3, 0.05, BONEI, segs=3)
        eye((s * 0.20, -0.88, 2.84), 0.07, GLOWC, (s * 0.35, -1, 0), glow=True, slant=0.5)
        blade((s * 0.08, -0.84, 2.94), (s * 0.7, -0.2, 0.2), (0, 0, 1), 0.4, 0.09, SLATE, th=0.06)
        ball((s * 0.42, -0.42, 2.84), (0.07, 0.06, 0.10), FUR, 1)
    blade((0, -0.80, 3.0), (0, 0.5, 0.8), (1, 0, 0), 0.5, 0.2, GLAC, th=0.08, belly=0.55)
    crystal((0, -0.80, 3.05), (0, -0.4, 1), 0.4, 0.09, ICE, 5)
    P("Jaw")
    for k in range(5):
        a = (k - 2) * 0.2
        tuft((math.sin(a) * 0.55, -0.5 - math.cos(a) * 0.15, 2.45), (math.sin(a), -0.4, -0.7), 0.5, 0.14, FUR_L)
    # chest crack glow
    P("Body")
    for pts in (((-0.22, -0.78, 1.95), (-0.10, -0.92, 1.70), (-0.24, -0.98, 1.45)), ((0.25, -0.78, 1.90), (0.12, -0.92, 1.62))):
        tube(pts, [0.028] * len(pts), GLOWC, n=4, name="crack")


LINE6 = [(hoarstalker, "Hoarstalker", -5.2, 0.0, 14, "A  HOARSTALKER", "tall hunched stalker - ranged"),
         (rimeback, "Rimeback", 0.0, 0.0, 22, "B  RIMEBACK", "glacier-shell crab - melee"),
         (tuskmaw, "Tuskmaw", 5.2, 0.0, -18, "C  TUSKMAW", "tusked glacier brute - tank")]
for fn, name, x, y, yaw, lab, sub in LINE6:
    start(name, x, y, yaw)
    fn()
CUR["root"] = None

# ---- stage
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


floor_m = M("sFloor", (0.30, 0.37, 0.48), 0.9)
pad_m = M("sPad", (0.55, 0.65, 0.78), 0.9)
title_m = M("sTitle", (0.10, 0.15, 0.30), 0.5)
flat("STAGE_ground", [(-60, -30, -0.02), (60, -30, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in LINE6:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 2.6, y + math.sin(TAU * i / 48) * 2.6, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 3.9, 0.36, title_m)
    label("STAGE_s_" + name, sub, x, y - 4.45, 0.24, title_m)
world = sc.world or bpy.data.worlds.new("F4R6_World")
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
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else sc.render.engine


def camera(name, target, dist, elev, lens, az=0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    o = link(bpy.data.objects.new(name, cd))
    t, e, a = Vector(target), math.radians(elev), math.radians(az)
    o.location = t + V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)) * dist
    o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def shot(cam, file, w, h, only=None):
    for o in sc.objects:
        top = o.parent.name if o.parent else o.name
        owner = next((n[1] for n in LINE6 if top == n[1] or o.name.endswith("_" + n[1])), None)
        o.hide_render = bool(only and owner and owner not in only)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True, scene=sc.name)


shot(camera("cam_all", (0, 0.2, 1.7), 30, 14, 46), "lineup.png", 2400, 1000)
for nm, tx, az in (("Hoarstalker", -5.2, 20), ("Rimeback", 0.0, 24), ("Tuskmaw", 5.2, -18)):
    shot(camera("cam_" + nm, (tx, -0.3, 1.5 if nm != "Rimeback" else 0.9), 13.5, 12, 50, az), "close_%s.png" % nm, 1500, 1100, [nm])
for o in sc.objects:
    o.hide_render = False
print("F4 v6 built")
