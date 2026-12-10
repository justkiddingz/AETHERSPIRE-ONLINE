"""
Aetherspire Online - FLOOR 6 MONSTERS v2 (Stormreach Ruins): user 2026-12-09 "ขอความเป็นสัตว์กลับมาหน่อยแต่แฟนตาซี ธีมสายฟ้ามืดหม่นตามธีมแมพ".
Fantasy BEASTS (not plain animals), lightning theme, dark / muted map palette (slate, storm violet, dull copper), glow built in (cyan arcs, eyes).
Same roles / zones as v1: Broken Causeway (melee+ranged), Shattered Plaza, Eye of the Storm. Front = -Y, metres, feet at Z=0.
Run: exec(open(r"<repo>/Assets/Blender/scripts/f6_rework_concepts_v2.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_v1 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f6_rework_concepts.py"), encoding="utf-8").read()
exec(_v1[:_v1.index("# ------------------------------------------------------------------ 1 Ruin Crawler")].replace('"F6Rework"', '"F6ReworkV2"'))

# dark / muted storm palette (same names -> M() updates the values)
STONE = M("stoneV", (0.34, 0.34, 0.44), 0.85)
STONE_L = M("stoneVL", (0.48, 0.48, 0.60), 0.85)
STONE_D = M("stoneVD", (0.22, 0.22, 0.31), 0.9)
IRONV = M("ironV", (0.30, 0.31, 0.40), 0.4, 0.7)
IRONV_L = M("ironVL", (0.50, 0.52, 0.62), 0.4, 0.7)
COPPERV = M("copperV", (0.58, 0.38, 0.28), 0.35, 0.8)
TEALM = M("tealM", (0.20, 0.50, 0.52), 0.35, 0.6)
CREAMV = M("creamV", (0.66, 0.64, 0.66), 0.85)
NAVY_C = M("navyCloth", (0.20, 0.22, 0.42), 0.85)
VIOLET_C = M("violetCloth", (0.36, 0.26, 0.52), 0.85)
PUFF = M("cloudPuff", (0.50, 0.52, 0.62), 0.9)
SLATE = M("slate", (0.28, 0.30, 0.40), 0.7)
SLATE_L = M("slateL", (0.42, 0.45, 0.56), 0.6)
HIDE = M("hide", (0.30, 0.26, 0.38), 0.9)
HIDE_L = M("hideL", (0.44, 0.40, 0.54), 0.9)

# ---- angular pass (user 2026-12-09: "ไม่เท่ ลดความกลมลงหน่อย"): fewer segments everywhere, faceted blobs
_ball0, _tube0, _lathe0 = ball, tube, lathe
def ball(c, rad, mat, sub=2, jit=0.0, name="ball", rot=None):
    big = (max(rad) if isinstance(rad, (tuple, list)) else rad) > 0.12
    return _ball0(c, rad, mat, 1 if big else min(sub, 1), jit=(0.035 if big else jit), name=name, rot=rot)
def tube(pts, radii, mat, n=9, **k):
    return _tube0(pts, radii, mat, n=min(n, 5), **k)
def lathe(profile, mat, c=(0, 0, 0), n=18, **k):
    return _lathe0(profile, mat, c=c, n=min(n, 7), **k)


def legs4(front_x, back_x, fy, by, hip, h, rad, mat, hoof=STONE_D, spread=0.08):
    for sx, sy, x, y in ((-1, 1, front_x, fy), (1, 1, front_x, fy), (-1, -1, back_x, by), (1, -1, back_x, by)):
        pass
    for s in (-1, 1):
        for y in (fy, by):
            tube([(s * front_x, y, hip), (s * (front_x + spread), y + 0.05, hip * 0.5), (s * front_x, y - 0.03, 0.06)], [rad, rad * 0.8, rad * 0.75], mat, n=6)
            ball((s * front_x, y - 0.08, 0.07), (rad * 1.0, rad * 1.5, 0.07), hoof, 2)


# ------------------------------------------------------------------ 1 CAIRN SPIDER : giant stone spider carrying a crumbling belfry on its back (Causeway, melee)
def cairn_spider():
    P("Legs")
    for s in (-1, 1):
        for k in range(4):
            y = -0.7 + k * 0.5
            out = 1.5 + 0.2 * (k % 2)
            tube([(s * 0.5, y * 0.5, 1.2), (s * (0.9 + 0.1 * k * 0.3), y, 1.9), (s * out, y * 1.2, 1.2), (s * (out + 0.2), y * 1.3, 0.06)],
                 [0.12, 0.11, 0.09, 0.06], IRONV, n=6)
            ball((s * (out + 0.2), y * 1.3, 0.06), 0.07, ARC, 2)
    P("Body")
    ball((0, -0.35, 1.3), (0.75, 0.85, 0.55), STONE, 3)
    ball((0, 0.7, 1.45), (0.95, 1.05, 0.7), STONE_L, 3)
    for k in range(5):                                                                                                 # glowing cracks in the shell
        a = -0.5 + 0.25 * k
        tube([(a * 0.6, 0.2 + 0.1 * k, 2.05), (a, 0.5 + 0.1 * k, 2.12), (a * 1.3, 0.9 + 0.12 * k, 2.0)], [0.02, 0.025, 0.02], ARC, n=4)
    P("Tower")                                                                                                         # crumbling belfry on the back
    block((0, 0.75, 2.5), (0.8, 0.8, 1.0), STONE_D, taper=0.85, name="belfry")
    block((0, 0.75, 3.15), (0.7, 0.7, 0.3), STONE, taper=0.8, name="broken top")
    crystal((0.2, 0.9, 3.3), (0.2, 0, 1), 0.4, 0.14, STONE, sides=4)
    block((0, 0.35, 2.55), (0.3, 0.04, 0.55), ARC, name="window")
    ball((0, 0.75, 3.0), 0.1, ARC, 2)
    P("Head")
    ball((0, -1.15, 1.2), (0.45, 0.4, 0.38), STONE, 3)
    for dx, dz in ((-0.15, 1.28), (0.15, 1.28), (-0.27, 1.17), (0.27, 1.17)):
        eye((dx, -1.5, dz), 0.05, EYE_ARC, (0, -1, 0), glow=True)
    for s in (-1, 1):
        crystal((s * 0.15, -1.45, 1.0), (s * 0.4, -0.8, -0.6), 0.45, 0.07, CREAMV, sides=4)                         # fangs
        crystal((s * 0.3, -1.1, 1.5), (s * 0.5, -0.2, 0.8), 0.4, 0.06, ARC, sides=4)


# ------------------------------------------------------------------ 2 SQUALL HARPY : owl-faced raptor with four slate-feather wings and a ring of wind (Causeway, ranged)
def squall_harpy():
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.15, 0.0, 0.95), (s * 0.18, 0.1, 0.5), (s * 0.16, -0.05, 0.08)], [0.08, 0.06, 0.05], COPPERV, n=5)
        for k in (-1, 0, 1):
            crystal((s * 0.16, -0.05, 0.06), (k * 0.25 + s * 0.1, -1, -0.1), 0.26, 0.03, STONE_D, sides=3)
    P("Body")
    lathe([(0.0, 0.0), (0.22, 0.02), (0.3, 0.3), (0.27, 0.6), (0.14, 0.8), (0.0, 0.84)], HIDE, c=(0, 0.05, 0.9), n=12, sq=(1, 0.85))
    for k in range(5):
        blade((0, -0.22, 1.5 - 0.12 * k), (0, -0.1, -1), (1, 0, 0), 0.22, 0.2 - 0.02 * k, HIDE_L, th=0.01)               # breast feathers
    for k in range(5):                                                                                                 # tail feathers
        a = (k - 2) * 0.28
        blade((0, 0.3, 1.0), (a, 1, -0.4), (0, 0, 1), 0.8, 0.12, SLATE_L if k % 2 else SLATE, th=0.012)
        crystal((a * 0.8, 1.1, 0.75), (a * 0.4, 1, -0.4), 0.12, 0.03, ARC, sides=3)
    ball((0, -0.22, 1.35), 0.07, ARC, 2)
    P("Head")
    ball((0, -0.12, 1.88), (0.26, 0.24, 0.26), HIDE_L, 3)
    for s in (-1, 1):
        ball((s * 0.11, -0.3, 1.9), (0.13, 0.04, 0.13), CREAMV, 2)                                                    # owl face discs
        eye((s * 0.11, -0.34, 1.9), 0.07, EYE_ARC, (0, -1, 0), glow=True)
        blade((s * 0.14, -0.05, 2.1), (s * 0.4, 0, 1), (0, 1, 0), 0.38, 0.1, SLATE, th=0.014)                       # ear tufts
    crystal((0, -0.38, 1.82), (0, -1, -0.3), 0.2, 0.05, COPPERV, sides=4)                                              # hooked beak
    P("WingL")
    for k in range(6):                                                                                                # two stacked fans of feathers each side
        blade((-0.28, 0.05, 1.45), (-1, -0.2 + 0.1 * k, 0.5 - 0.22 * k), (0, 0, 1), 1.0 - 0.06 * k, 0.16, SLATE_L if k % 2 else SLATE, th=0.012)
        crystal((-1.28 + 0.06 * k, -0.2 + 0.1 * k, 1.9 - 0.3 * k), (-1, 0, 0.1), 0.12, 0.025, ARC, sides=3)
    P("WingR")
    for k in range(6):
        blade((0.28, 0.05, 1.45), (1, -0.2 + 0.1 * k, 0.5 - 0.22 * k), (0, 0, 1), 1.0 - 0.06 * k, 0.16, SLATE_L if k % 2 else SLATE, th=0.012)
        crystal((1.28 - 0.06 * k, -0.2 + 0.1 * k, 1.9 - 0.3 * k), (1, 0, 0.1), 0.12, 0.025, ARC, sides=3)
    P("Ring")
    torus((0, 0.05, 1.3), 0.95, 0.018, ARC_SOFT, normal=(0.15, 0.05, 1), n=40)


# ------------------------------------------------------------------ 3 THUNDERHORN AUROCHS : armoured storm bull-ram, four spiral horns tipped with arcs, cloud mane (Plaza, melee)
def thunderhorn_aurochs():
    legs4(0.45, 0.45, -0.75, 0.75, 1.3, 1.3, 0.2, HIDE, spread=0.06)
    P("Legs")
    for s in (-1, 1):
        for y in (-0.75, 0.75):
            block((s * 0.45, y, 0.55), (0.34, 0.34, 0.5), STONE, taper=0.85, name="greave")
    P("Body")
    ball((0, 0.1, 1.75), (0.75, 1.35, 0.75), HIDE, 3)
    for k in range(6):                                                                                                # stone back plates
        block((0, -0.6 + k * 0.28, 2.5 - 0.02 * abs(k - 2)), (0.6 - 0.04 * k, 0.24, 0.1), STONE_L, taper=0.8, name="plate")
        crystal((0, -0.6 + k * 0.28, 2.55), (0, 0, 1), 0.24, 0.07, STONE, sides=4)
    for k in range(4):                                                                                                # cracks of light along the flank
        s = -1 if k % 2 else 1
        tube([(s * 0.6, -0.4 + 0.3 * k, 2.0), (s * 0.72, -0.35 + 0.3 * k, 1.75), (s * 0.66, -0.4 + 0.3 * k, 1.5)], [0.018, 0.022, 0.018], ARC, n=4)
    tube([(0, 1.4, 2.0), (0, 1.8, 1.7), (0, 1.9, 1.2)], [0.08, 0.07, 0.05], HIDE, n=6)                               # tail
    ball((0, 1.92, 1.1), 0.14, ARC, 2)
    P("Head")
    ball((0, -1.55, 2.1), (0.42, 0.55, 0.4), HIDE_L, 3)
    block((0, -1.95, 2.0), (0.4, 0.3, 0.3), STONE, taper=0.85, name="muzzle")
    for s in (-1, 1):
        eye((s * 0.22, -1.82, 2.25), 0.07, EYE_ARC, (s * 0.3, -1, 0), glow=True)
        horn((s * 0.28, -1.5, 2.3), (s * 1.0, 0.0, 0.5), 1.0, 0.13, STONE_L, bend=(0, 0, 0.5), segs=6, twist=0.8)    # big spiral horns
        horn((s * 0.28, -1.3, 2.35), (s * 0.7, 0.5, 0.9), 0.7, 0.08, STONE_L, bend=(0, 0.3, 0.2), segs=5, twist=0.8)
        ball((s * 1.4, -1.5, 2.9), 0.08, ARC, 2)
        ball((s * 0.75, -0.95, 3.0), 0.06, ARC, 2)
    P("Mane")
    for k in range(8):                                                                                                # storm-cloud mane
        a = TAU * k / 8
        blade((math.cos(a) * 0.3, -0.7, 2.25 + math.sin(a) * 0.3), (math.cos(a), 0.7, math.sin(a) * 0.8), (0, 1, 0), 0.55, 0.16, PUFF if k % 2 else SLATE_L, th=0.02)
    bolt((-0.4, -1.0, 2.5), (0.4, -1.0, 2.2), 0.02, ARC, zig=0.1, n=5)


# ------------------------------------------------------------------ 4 THUNDER KITSUNE : five-tailed fox, every tail ends in a cyan flame, a lightning gem on the chest (Plaza, ranged)
def thunder_kitsune():
    P("Legs")
    for s in (-1, 1):
        for y in (-0.28, 0.3):
            tube([(s * 0.13, y, 0.55), (s * 0.15, y + 0.03, 0.3), (s * 0.14, y - 0.02, 0.05)], [0.06, 0.045, 0.04], HIDE, n=5)
            ball((s * 0.14, y - 0.06, 0.05), (0.06, 0.1, 0.045), SLATE_L, 2)
    P("Body")
    ball((0, 0.0, 0.8), (0.28, 0.55, 0.28), HIDE, 3)
    ball((0, -0.5, 0.95), 0.2, HIDE_L, 3)                                                                              # chest ruff
    for k in range(7):
        blade((0, -0.55, 1.0 - 0.05 * k), (0, -0.8, -0.2), (1, 0, 0), 0.2, 0.08, CREAMV, th=0.01)
    ball((0, -0.62, 0.88), 0.07, ARC, 2)
    P("Tails")
    for k in range(5):
        a = (k - 2) * 0.35
        pts = [(0, 0.5, 0.85), (math.sin(a) * 0.5, 0.95, 0.9 + 0.3 * math.cos(a)), (math.sin(a) * 1.0, 1.3, 1.2 + 0.5 * math.cos(a) * 0.8)]
        tube(pts, [0.09, 0.12, 0.05], HIDE if k % 2 else HIDE_L, n=7)
        ball(pts[-1], 0.1, ARC, 2)
        crystal(pts[-1], (math.sin(a), 0.2, 1), 0.3, 0.06, ARC, sides=3)
    P("Head")
    ball((0, -0.78, 1.1), (0.2, 0.22, 0.18), HIDE_L, 3)
    ball((0, -0.98, 1.05), (0.09, 0.12, 0.07), CREAMV, 2)
    ball((0, -1.07, 1.06), 0.03, ARC, 1)
    for s in (-1, 1):
        eye((s * 0.1, -0.93, 1.17), 0.06, EYE_ARC, (s * 0.2, -1, 0), glow=True)
        blade((s * 0.12, -0.72, 1.22), (s * 0.3, 0, 1), (0, 1, 0), 0.42, 0.14, SLATE, th=0.014)                    # tall ears
        blade((s * 0.12, -0.74, 1.25), (s * 0.3, 0, 1), (0, 1, 0), 0.3, 0.06, ARC, th=0.012)
        tube([(s * 0.1, -0.95, 1.12), (s * 0.14, -0.95, 1.02)], [0.012, 0.012], ARC, n=3)                           # face-paint line
    P("Orbs")
    for k in range(3):
        a = TAU * k / 3
        ball((math.cos(a) * 0.55, -0.2 + math.sin(a) * 0.4, 1.4 + 0.12 * k), 0.07, ARC, 2)


# ------------------------------------------------------------------ 5 STORM KOMAINU : stone guardian lion-dog, a mane of slate blades edged with light, one horn (Eye, melee)
def storm_komainu():
    legs4(0.4, 0.4, -0.55, 0.65, 1.2, 1.2, 0.2, STONE, spread=0.05)
    P("Legs")
    for s in (-1, 1):
        for y in (-0.55, 0.65):
            torus((s * 0.4, y, 0.45), 0.2, 0.04, ARC, normal=(0, 0, 1), n=12)
            for k in (-1, 0, 1):
                crystal((s * 0.4 + k * 0.08, y - 0.12, 0.06), (k * 0.2, -1, 0), 0.14, 0.03, CREAMV, sides=3)
    P("Body")
    ball((0, 0.0, 1.5), (0.55, 1.0, 0.6), STONE, 3)
    ball((0, -0.5, 1.7), (0.5, 0.45, 0.55), STONE_L, 3)                                                               # chest
    for k in range(5):
        block((0, -0.4 + 0.25 * k, 2.1), (0.4 - 0.03 * k, 0.12, 0.1), STONE_D, taper=0.8, name="spine")
        tube([(0, -0.4 + 0.25 * k, 2.15), (0, -0.4 + 0.25 * k, 2.3)], [0.03, 0.02], ARC, n=4)
    tube([(0, 0.9, 1.6), (0, 1.3, 2.0), (-0.3, 1.45, 2.4), (-0.5, 1.2, 2.6)], [0.12, 0.14, 0.12, 0.08], STONE_L, n=7)   # curled tail
    ball((-0.5, 1.2, 2.65), 0.12, ARC, 2)
    torus((0, -0.35, 1.0), 0.55, 0.035, ARC_SOFT, normal=(0, 1, 0.1), n=20, arc=0.5, start=0.25)
    P("Head")
    ball((0, -1.1, 1.95), (0.42, 0.42, 0.4), STONE_L, 3)
    block((0, -1.5, 1.82), (0.45, 0.35, 0.32), STONE, taper=0.85, name="muzzle")
    block((0, -1.67, 1.65), (0.4, 0.04, 0.12), CREAMV, name="teeth")
    for s in (-1, 1):
        eye((s * 0.2, -1.42, 2.05), 0.07, EYE_ARC, (s * 0.2, -1, 0), glow=True)
        crystal((s * 0.18, -1.62, 1.72), (s * 0.2, -0.3, -1), 0.25, 0.05, CREAMV, sides=4)
        blade((s * 0.3, -1.05, 2.2), (s * 0.5, 0, 0.8), (0, 1, 0), 0.3, 0.12, STONE, th=0.02)
    crystal((0, -1.2, 2.3), (0, -0.3, 1), 0.55, 0.08, ARC, sides=4)                                                    # single glowing horn
    P("Mane")
    for r, n, ln, mat in ((0.5, 12, 0.7, SLATE), (0.38, 10, 0.55, SLATE_L)):
        for k in range(n):
            a = TAU * k / n
            blade((math.cos(a) * r * 0.5, -0.45 + math.sin(a) * 0.2, 1.95 + math.sin(a) * r), (math.cos(a), 0.35, math.sin(a) * 0.9),
                  (0, 1, 0), ln, 0.14, mat, th=0.015)
            crystal((math.cos(a) * r * 1.3, -0.3, 1.95 + math.sin(a) * r * 1.3), (math.cos(a), 0.2, math.sin(a)), 0.18, 0.02, ARC, sides=3)


# ------------------------------------------------------------------ 6 COIL WYRM : floating sky serpent coiled like a tesla coil, antlered head with arc tips (Eye, ranged)
def coil_wyrm():
    P("Cloud")
    for k, (dx, dy) in enumerate(((0, 0), (0.4, 0.15), (-0.4, 0.1), (0.15, -0.4), (-0.2, 0.4), (0.45, -0.3), (-0.45, -0.3))):
        ball((dx, dy, 0.2), (0.34, 0.34, 0.2), PUFF, 2)
    P("Body")
    pts, rad = [], []
    for i in range(23):
        t = i / 22
        ang = t * TAU * 2.4
        r = 0.75 - 0.2 * t
        pts.append((math.cos(ang) * r, math.sin(ang) * r, 0.5 + t * 2.3))
        rad.append(0.2 - 0.07 * t if t < 0.85 else 0.13)
    tube(pts, rad, HIDE, n=8)
    for i in range(1, 22, 2):                                                                                          # glowing belly bands + back spikes
        x, y, z = pts[i]
        torus((x, y, z), rad[i] + 0.02, 0.025, ARC, normal=(-y, x, 0.3), n=10)
        crystal((x * 1.15, y * 1.15, z + 0.1), (x, y, 0.6), 0.2, 0.04, SLATE_L, sides=3)
    P("Tail")
    tube([(0.75, 0.0, 0.5), (1.0, 0.3, 0.3), (1.2, 0.8, 0.45)], [0.14, 0.09, 0.04], HIDE, n=6)
    ball((1.22, 0.85, 0.5), 0.11, ARC, 2)
    crystal((1.22, 0.85, 0.5), (0.3, 1, 0.3), 0.3, 0.05, ARC, sides=3)
    P("Head")
    hx, hy, hz = pts[-1]
    ball((hx, hy - 0.2, hz + 0.1), (0.42, 0.55, 0.36), HIDE_L, 3)
    block((hx, hy - 0.8, hz + 0.0), (0.32, 0.4, 0.22), HIDE, taper=0.7, name='snout')
    for s in (-1, 1):
        eye((hx + s * 0.16, hy - 0.4, hz + 0.2), 0.065, EYE_ARC, (s * 0.2, -1, 0), glow=True)
        horn((hx + s * 0.18, hy - 0.1, hz + 0.28), (s * 0.5, 0.2, 1), 0.7, 0.05, STONE_L, bend=(s * 0.2, 0, 0.1), segs=5)   # antlers
        horn((hx + s * 0.2, hy - 0.05, hz + 0.45), (s * 0.9, 0.3, 0.9), 0.45, 0.035, STONE_L, bend=(0, 0, 0.1), segs=4)
        ball((hx + s * 0.55, hy + 0.2, hz + 0.9), 0.06, ARC, 2)
        tube([(hx + s * 0.15, hy - 0.62, hz), (hx + s * 0.4, hy - 0.7, hz - 0.2), (hx + s * 0.55, hy - 0.5, hz - 0.5)], [0.015, 0.012, 0.01], ARC, n=4)  # whiskers
        crystal((hx + s * 0.07, hy - 0.68, hz - 0.06), (0, -0.3, -1), 0.14, 0.03, CREAMV, sides=3)
    P("Spark")
    bolt((hx - 0.55, hy + 0.2, hz + 0.9), (hx + 0.55, hy + 0.2, hz + 0.9), 0.015, ARC, zig=0.12, n=6)


LINE = [
    (cairn_spider, "CairnSpider", -4.8, 0.0, -14, "CAIRN SPIDER  /  BELFRY BACK", "Lv76-80  Broken Causeway"),
    (squall_harpy, "SquallHarpy", 0.2, 0.0, 0, "SQUALL HARPY  /  FOUR WINGS", "Lv76-80  Broken Causeway"),
    (thunderhorn_aurochs, "Aurochs", 5.2, 0.4, 28, "THUNDERHORN AUROCHS  /  STORM BULL", "Lv81-85  Shattered Plaza"),
    (thunder_kitsune, "Kitsune", -4.4, 7.8, -10, "THUNDER KITSUNE  /  FIVE TAILS", "Lv81-85  Shattered Plaza"),
    (storm_komainu, "Komainu", 0.3, 8.0, 0, "STORM KOMAINU  /  STONE GUARDIAN", "Lv86-90  Eye of the Storm"),
    (coil_wyrm, "CoilWyrm", 5.0, 8.0, -18, "COIL WYRM  /  SKY SERPENT", "Lv86-90  Eye of the Storm"),
]
SCALE = {"SquallHarpy": 1.15, "Kitsune": 1.4}
for fn, name, x, y, yaw, lab, sub in LINE:
    root = start(name, x, y, yaw)
    fn()
    if name in SCALE:
        for o in root.children:
            if o.type == "MESH":
                o.data.transform(Matrix.Scale(SCALE[name], 4))
CUR["root"] = None

_stage = _f4[_f4.index('OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v2")'):]
_stage = (_stage.replace('"Floor4Rework", "v2"', '"Floor6Rework", "v2"').replace("F4R_World", "F6R_World").replace("F4Rework built", "F6ReworkV2 built")
          .replace("(0.22, 0.27, 0.36)", "(0.20, 0.20, 0.30)").replace("(0.40, 0.46, 0.57)", "(0.30, 0.30, 0.42)")
          .replace("(0.16, 0.20, 0.30, 1)", "(0.14, 0.14, 0.22, 1)"))
exec(_stage)
