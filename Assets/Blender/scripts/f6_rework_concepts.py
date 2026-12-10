"""
Aetherspire Online - FLOOR 6 MONSTERS (Stormreach Ruins) concept lineup, fantasy-CHARACTER style of Floors 1-5 (user 2026-12-09: "floor ต่อไป").
Scene "F6Rework"; concept stage only: no rig, no export, not in game. Roles / levels = board monster table (6 monsters, 3 zones, Lv76-90):
Broken Causeway (melee + ranged), Shattered Plaza (melee + ranged), Eye of the Storm (melee + ranged).
New archetypes only (F1-F5 had animals, imps, golems, bell-ringer, marionette, banner ram, mirror, forge folk):
scaffold wrecker, vane dancer (windsock ribbons), stained-glass warden, kite hexer, hollow armour lancer, coil oracle.
Rules: no plain animals, no skulls, GLOW BUILT IN (night readability, user 2026-12-09): cyan arc / glass panes / eyes on EVERY monster,
light palette (violet stone, copper, teal, cream cloth), distinct silhouettes.
Units metres, front = -Y, feet at Z = 0. Render -> Assets/Blender/Floor6Rework/.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f6_rework_concepts.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_f1 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
exec(_f1[:_f1.index("# ------------------------------------------------------------------ slimes")]
     .replace('SCENE = "F1Rework"', 'SCENE = "F6Rework"').replace('"F1R_"', '"F6R_"'))
_f4 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v2.py"), encoding="utf-8").read()
exec(_f4[_f4.index("def block("):_f4.index("# ================================================================== v2")])

# ------------------------------------------------------------------ storm palette
STONE = M("stoneV", (0.52, 0.48, 0.68), 0.85)
STONE_L = M("stoneVL", (0.70, 0.66, 0.84), 0.85)
STONE_D = M("stoneVD", (0.36, 0.33, 0.50), 0.9)
IRONV = M("ironV", (0.46, 0.46, 0.58), 0.4, 0.7)
IRONV_L = M("ironVL", (0.68, 0.68, 0.78), 0.4, 0.7)
COPPERV = M("copperV", (0.86, 0.52, 0.32), 0.32, 0.85)
TEALM = M("tealM", (0.28, 0.72, 0.70), 0.35, 0.7)
CREAMV = M("creamV", (0.93, 0.89, 0.78), 0.85)
NAVY_C = M("navyCloth", (0.30, 0.34, 0.66), 0.85)
VIOLET_C = M("violetCloth", (0.52, 0.34, 0.74), 0.85)
WOODV = M("woodV", (0.58, 0.44, 0.32), 0.85)
ARC = M("arc", (0.45, 0.95, 1.0), 0.25, 0, 2.8)
ARC_SOFT = M("arcSoft", (0.60, 0.98, 1.0), 0.2, 0, 1.2, 0.6)
GLASS_T = M("glassT", (0.35, 0.90, 0.85), 0.15, 0, 1.0, 0.8)
GLASS_V = M("glassV", (0.70, 0.45, 1.0), 0.15, 0, 1.0, 0.8)
GLASS_A = M("glassA", (1.0, 0.78, 0.30), 0.15, 0, 1.0, 0.8)
EYE_ARC = M("eyeArc", (0.55, 1.0, 1.0), 0.25, 0, 3.0)
PUFF = M("cloudPuff", (0.92, 0.94, 1.0), 0.9)


def line(p0, p1, r, mat, n=4):
    return tube([p0, p1], [r, r], mat, n=n)


def bolt(p0, p1, r, mat=None, zig=0.08, n=6):
    """jagged lightning line made of short tubes"""
    mat = mat or ARC
    a, b = Vector(p0), Vector(p1)
    pts = [a]
    for i in range(1, n):
        t = i / n
        off = V(math.sin(i * 2.3) * zig, math.cos(i * 1.7) * zig, 0)
        pts.append(a.lerp(b, t) + off)
    pts.append(b)
    for i in range(len(pts) - 1):
        line(pts[i], pts[i + 1], r, mat, n=4)


# ------------------------------------------------------------------ 1 Ruin Crawler -> SCAFFOLD WRECKER : a walking stilt scaffold with a gargoyle face and a swinging wrecking ball
def scaffold_wrecker():
    P("Legs")
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube([(sx * 0.7, sy * 0.55, 2.0), (sx * 0.9, sy * 0.7, 1.0), (sx * 0.95, sy * 0.75, 0.08)], [0.1, 0.09, 0.09], WOODV, n=5)
            ball((sx * 0.95, sy * 0.75, 0.1), (0.2, 0.2, 0.08), COPPERV, 2)                                          # copper shoe caps
            torus((sx * 0.9, sy * 0.7, 1.0), 0.12, 0.03, IRONV, normal=(0, 0, 1), n=8)
    for sx in (-1, 1):
        line((sx * 0.9, -0.7, 1.0), (sx * 0.9, 0.7, 1.4), 0.04, WOODV)                                                 # cross bracing
        line((sx * 0.9, 0.7, 1.0), (sx * 0.9, -0.7, 1.4), 0.04, WOODV)
    P("Body")
    block((0, 0, 2.15), (1.7, 1.4, 0.18), WOODV, name="deck")                                                          # plank deck
    for k in range(5):
        block((-0.7 + k * 0.35, 0, 2.25), (0.3, 1.36, 0.03), COPPERV if k % 2 else WOODV, name="plank")
    block((0, 0.1, 2.75), (1.2, 0.9, 1.0), STONE, taper=0.82, name="rubble")                                          # stone core
    for k in range(3):
        block((-0.4 + k * 0.4, 0.1, 2.5 + 0.28 * k), (0.4, 0.3, 0.3), STONE_L if k % 2 else STONE_D, yaw=0.3 * k, name="brick")
    for s in (-1, 1):                                                                                                 # hanging teal lamps
        line((s * 0.8, -0.65, 2.2), (s * 0.8, -0.65, 1.8), 0.012, IRONV)
        ball((s * 0.8, -0.65, 1.7), (0.1, 0.1, 0.13), GLASS_T, 2)
    P("Head")
    ball((0, -0.65, 2.85), (0.4, 0.3, 0.38), STONE_L, 3)                                                               # gargoyle face
    block((0, -0.88, 2.78), (0.55, 0.12, 0.18), STONE_D, name="brow")
    for s in (-1, 1):
        eye((s * 0.15, -0.9, 2.82), 0.07, EYE_ARC, (0, -1, 0), glow=True)
        horn((s * 0.28, -0.6, 3.1), (s * 0.5, -0.1, 1), 0.45, 0.07, STONE_D, bend=(0, 0.1, 0), segs=4)
        crystal((s * 0.12, -0.92, 2.64), (0, -0.3, -1), 0.14, 0.03, CREAMV, sides=4)                                  # lower fangs
    P("Arm")                                                                                                          # gantry arm + chain + wrecking ball
    tube([(0.6, 0.4, 2.4), (0.8, 0.5, 3.7), (0.7, -0.4, 4.0), (0.7, -1.0, 3.7)], [0.1, 0.09, 0.08, 0.07], WOODV, n=5)
    for k in range(6):
        torus((0.7, -1.0, 3.6 - 0.16 * k), 0.06, 0.016, IRONV_L, normal=(1 if k % 2 else 0, 0 if k % 2 else 1, 0), n=8)
    P("Ball")
    ball((0.7, -1.0, 2.35), 0.48, STONE, 3)
    torus((0.7, -1.0, 2.35), 0.49, 0.045, COPPERV, normal=(0, 1, 0), n=20)
    torus((0.7, -1.0, 2.35), 0.49, 0.04, ARC, normal=(1, 0, 0), n=20)                                                  # glowing rune band
    for k in range(6):
        ang = TAU * k / 6
        ball((0.7 + math.cos(ang) * 0.44, -1.0 + math.sin(ang) * 0.1, 2.35 + math.sin(ang) * 0.2), 0.05, COPPERV, 1)


# ------------------------------------------------------------------ 2 Gale Harpy -> VANE DANCER : slim dancer, a weathervane on her head, windsock ribbons for arms (ranged)
def vane_dancer():
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.1, 0.0, 0.95), (s * 0.12, 0.0, 0.5), (s * 0.1, -0.06, 0.1)], [0.06, 0.05, 0.04], CREAMV, n=5)
        ball((s * 0.1, -0.1, 0.06), (0.07, 0.14, 0.05), NAVY_C, 2)
    P("Body")
    lathe([(0.0, 0.0), (0.55, 0.02), (0.42, 0.25), (0.26, 0.55), (0.16, 0.75), (0.0, 0.78)], NAVY_C, c=(0, 0, 0.75), n=16, sq=(1, 1), wave=0.03)  # flared skirt
    torus((0, 0, 0.78), 0.55, 0.018, ARC, normal=(0, 0, 1), n=24)                                                      # glowing hem line
    tube([(0, 0, 1.3), (0, 0, 1.55), (0, -0.01, 1.78)], [(0.17, 0.13), (0.2, 0.15), (0.15, 0.12)], VIOLET_C, n=8)
    torus((0, 0, 1.38), 0.18, 0.025, COPPERV, normal=(0, 0, 1), n=12)
    ball((0, -0.12, 1.55), 0.05, ARC, 2)                                                                               # glowing chest brooch
    P("Head")
    ball((0, -0.02, 1.95), (0.17, 0.16, 0.2), CREAMV, 3)
    block((0, -0.15, 1.98), (0.22, 0.04, 0.12), COPPERV, taper=0.9, name="mask")
    for s in (-1, 1):
        eye((s * 0.07, -0.17, 1.99), 0.045, EYE_ARC, (0, -1, 0), glow=True)
    tube([(0, 0, 2.1), (0, 0, 2.5), (0, 0, 2.8)], [0.02, 0.02, 0.015], IRONV_L, n=4)                                   # weathervane pole on the head
    for k, (dx, dy) in enumerate(((0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2))):
        line((0, 0, 2.55), (dx, dy, 2.55), 0.012, IRONV_L)
        ball((dx * 1.2, dy * 1.2, 2.55), 0.03, COPPERV, 1)
    blade((0, 0, 2.78), (1, 0, 0), (0, 1, 0), 0.5, 0.12, COPPERV, th=0.015)                                           # arrow-shaped vane
    crystal((0.5, 0, 2.78), (1, 0, 0), 0.14, 0.05, ARC, sides=4)
    for s in (-1, 1):                                                                                                 # hair ribbons
        blade((s * 0.12, 0.06, 2.0), (s * 0.4, 0.8, -0.3), (0, 0, 1), 0.7, 0.08, VIOLET_C, th=0.012, curl=(0, 0.1, 0.2))
    P("ArmL")
    tube([(-0.17, 0, 1.7), (-0.5, -0.1, 1.9), (-0.85, -0.2, 1.85)], [0.04, 0.035, 0.03], CREAMV, n=5)
    for k in range(5):                                                                                                # striped windsock cone
        lathe([(0.0, 0.0), (0.16 - 0.025 * k, 0.0), (0.16 - 0.025 * k, 0.14)], ARC if k == 4 else (NAVY_C if k % 2 else CREAMV),
              c=(-1.0 - 0.14 * k, -0.2, 1.85), n=10, sq=(1, 1), cap=False)
    P("ArmR")
    tube([(0.17, 0, 1.7), (0.5, -0.1, 1.5), (0.85, -0.25, 1.65)], [0.04, 0.035, 0.03], CREAMV, n=5)
    for k in range(5):
        lathe([(0.0, 0.0), (0.16 - 0.025 * k, 0.0), (0.16 - 0.025 * k, 0.14)], ARC if k == 4 else (NAVY_C if k % 2 else CREAMV),
              c=(1.0 + 0.14 * k, -0.25, 1.65), n=10, sq=(1, 1), cap=False)
    P("Vanes")                                                                                                        # ring of floating wind-blades round her
    for k in range(7):
        t = TAU * k / 7
        crystal((math.cos(t) * 0.85, math.sin(t) * 0.85, 1.2 + 0.1 * math.sin(2 * t)), (-math.sin(t), math.cos(t), 0), 0.34, 0.035, TEALM if k % 2 else ARC, sides=4)


# ------------------------------------------------------------------ 3 Thunderhorn Ram -> GLASSWARDEN : a hulking stained-glass cathedral window golem with a rose-window shield
def glasswarden():
    P("Legs")
    for s in (-1, 1):
        block((s * 0.42, 0, 0.8), (0.55, 0.6, 1.6), STONE, taper=0.82, name="pillar")
        block((s * 0.42, -0.08, 0.1), (0.7, 0.85, 0.2), STONE_D, name="foot")
        block((s * 0.42, -0.31, 0.85), (0.34, 0.03, 0.9), GLASS_A, name="glass")                                      # glass slit in the leg
    P("Body")
    block((0, 0, 2.45), (1.5, 0.95, 1.8), IRONV, taper=0.9, name="frame")                                            # lead frame
    for i, (gx, gz, m) in enumerate(((-0.45, 2.9, GLASS_V), (0.0, 2.9, GLASS_T), (0.45, 2.9, GLASS_A),
                                     (-0.45, 2.3, GLASS_T), (0.0, 2.3, GLASS_V), (0.45, 2.3, GLASS_T),
                                     (-0.4, 1.8, GLASS_A), (0.4, 1.8, GLASS_A))):
        block((gx, -0.5, gz), (0.36, 0.04, 0.5 if gz > 2 else 0.42), m, name="pane")                                   # stained-glass panes (glow)
    for gx in (-0.22, 0.22):
        block((gx, -0.52, 2.45), (0.04, 0.05, 1.6), IRONV_L, name="mullion")
    for gz in (2.1, 2.62):
        block((0, -0.52, gz), (1.4, 0.05, 0.04), IRONV_L, name="transom")
    for s in (-1, 1):                                                                                                 # spired shoulders
        block((s * 0.95, 0, 3.15), (0.55, 0.55, 0.32), STONE_L, taper=0.8, name="shoulder")
        crystal((s * 0.95, 0, 3.3), (s * 0.15, 0, 1), 0.7, 0.14, STONE_L, sides=4)
        crystal((s * 0.95, -0.2, 3.3), (s * 0.15, -0.2, 1), 0.38, 0.07, ARC, sides=4)
    P("Head")                                                                                                         # pointed-arch window head
    block((0, -0.02, 3.65), (0.62, 0.5, 0.55), STONE_L, taper=0.7, name="head")
    crystal((0, -0.02, 3.9), (0, 0, 1), 0.5, 0.26, STONE_L, sides=4)
    block((0, -0.27, 3.7), (0.34, 0.04, 0.34), IRONV, taper=0.7, name="arch")
    ball((0, -0.3, 3.7), (0.1, 0.04, 0.14), EYE_ARC, 2)                                                               # one big glowing eye
    P("ArmL")                                                                                                         # rose-window shield
    tube([(-1.0, 0, 3.0), (-1.25, -0.1, 2.5), (-1.3, -0.3, 2.0)], [0.2, 0.19, 0.17], IRONV, n=6)
    torus((-1.35, -0.45, 2.0), 0.62, 0.06, IRONV_L, normal=(0, 1, 0), n=22)
    for k in range(8):
        t = TAU * k / 8
        crystal((-1.35, -0.46, 2.0), (math.cos(t), 0, math.sin(t)), 0.55, 0.12, (GLASS_V, GLASS_T, GLASS_A, GLASS_T)[k % 4], sides=3)
    ball((-1.35, -0.5, 2.0), 0.12, ARC, 2)
    P("ArmR")                                                                                                         # fist + glass club
    tube([(1.0, 0, 3.0), (1.3, -0.2, 2.4), (1.35, -0.55, 1.9)], [0.2, 0.19, 0.17], IRONV, n=6)
    block((1.35, -0.6, 1.8), (0.42, 0.42, 0.42), STONE_L, taper=0.85, name="fist")
    for k in range(3):
        block((1.35, -0.82, 1.65 + 0.15 * k), (0.34, 0.03, 0.1), GLASS_T, name="knuckle")


# ------------------------------------------------------------------ 4 Storm Sprite -> KITE HEXER : a small hooded kite-flyer, a diamond kite on her back and a lightning string (ranged)
def kite_hexer():
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.07, 0.0, 0.5), (s * 0.08, 0.0, 0.3), (s * 0.08, -0.02, 0.1)], [0.045, 0.04, 0.04], NAVY_C, n=5)
        ball((s * 0.08, -0.05, 0.06), (0.07, 0.11, 0.05), CREAMV, 2)
    P("Cloud")                                                                                                        # cloud puffs under her feet
    for k, (dx, dy) in enumerate(((0, 0), (0.18, 0.05), (-0.18, 0.02), (0.05, -0.15), (-0.08, 0.15))):
        ball((dx, dy, 0.03), (0.17, 0.17, 0.09), PUFF, 2)
    P("Body")
    lathe([(0.0, 0.0), (0.22, 0.02), (0.18, 0.2), (0.12, 0.4), (0.0, 0.42)], VIOLET_C, c=(0, 0, 0.45), n=12, sq=(1, 1))   # round coat
    torus((0, 0, 0.5), 0.21, 0.02, COPPERV, normal=(0, 0, 1), n=12)
    P("Head")
    ball((0, -0.02, 1.0), (0.2, 0.19, 0.2), CREAMV, 3)
    lathe([(0.24, 0.0), (0.22, 0.12), (0.14, 0.3), (0.0, 0.42)], NAVY_C, c=(0, 0.02, 1.0), n=12)                    # pointy hood
    for s in (-1, 1):
        eye((s * 0.085, -0.17, 1.0), 0.07, EYE_ARC, (0, -1, 0), glow=True)
    ball((0, -0.18, 0.92), (0.05, 0.03, 0.03), COPPERV, 2)
    P("Kite")                                                                                                         # big diamond kite on the back
    block((0, 0.32, 1.15), (0.06, 0.06, 1.1), WOODV, name="spar")
    block((0, 0.32, 1.1), (1.0, 0.06, 0.06), WOODV, name="spar")
    for sx, sz, m in ((1, 1, NAVY_C), (-1, 1, CREAMV), (1, -1, CREAMV), (-1, -1, NAVY_C)):
        blade((0, 0.34, 1.1), (sx * 0.5, 0, sz * 0.55), (0, 1, 0), 0.55, 0.5, m, th=0.012)
    ball((0, 0.28, 1.1), 0.07, ARC, 2)
    for k in range(4):                                                                                                # bow-tie tail
        blade((0, 0.34, 0.55 - 0.16 * k), (0, 0.2, -1), (1, 0, 0), 0.14, 0.12, ARC if k % 2 else VIOLET_C, th=0.01)
    P("ArmL")
    tube([(-0.17, 0, 0.7), (-0.28, -0.12, 0.65), (-0.2, -0.3, 0.7)], [0.035, 0.03, 0.028], CREAMV, n=5)
    P("ArmR")                                                                                                         # copper reel + a jagged lightning string up to the sky
    tube([(0.17, 0, 0.7), (0.3, -0.14, 0.75), (0.25, -0.3, 0.9)], [0.035, 0.03, 0.028], CREAMV, n=5)
    lathe([(0.0, 0.0), (0.1, 0.0), (0.1, 0.07)], COPPERV, c=(0.25, -0.32, 0.88), n=10, sq=(1, 1))
    torus((0.25, -0.32, 0.92), 0.1, 0.012, IRONV_L, normal=(0, 0, 1), n=10)
    P("Spark")
    bolt((0.25, -0.34, 0.95), (0.1, -0.5, 1.9), 0.012, ARC, zig=0.07)
    ball((0.1, -0.5, 1.95), 0.07, ARC, 2)
    for k in range(4):
        crystal((0.1, -0.5, 1.95), (math.cos(k * 1.6), -0.3, math.sin(k * 1.6)), 0.14, 0.015, ARC, sides=3)


# ------------------------------------------------------------------ 5 Tempest Knight -> HOLLOW LANCER : empty armour, pieces float apart with storm light between, lightning-rod lance
def hollow_lancer():
    P("Cloud")
    for k, (dx, dy) in enumerate(((0, 0), (0.28, 0.1), (-0.28, 0.05), (0.1, -0.3), (-0.12, 0.3), (0.3, -0.2), (-0.3, -0.2))):
        ball((dx, dy, 0.12), (0.26, 0.26, 0.15), PUFF, 2)
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.2, 0.0, 0.5), (s * 0.22, 0.0, 0.8)], [0.13, 0.12], IRONV, n=7)                                       # floating greaves
        tube([(s * 0.22, 0.0, 1.0), (s * 0.24, 0.0, 1.3)], [0.16, 0.17], IRONV_L, n=7)
        ball((s * 0.22, 0, 0.92), 0.05, ARC, 2)
    P("Body")
    tube([(0, 0, 1.75), (0, 0, 2.2), (0, -0.02, 2.55)], [(0.3, 0.2), (0.36, 0.24), (0.3, 0.2)], IRONV_L, n=10)           # cuirass
    block((0, -0.2, 2.2), (0.36, 0.05, 0.5), VIOLET_C, taper=0.8, name="tabard")
    ball((0, 0, 1.58), 0.11, ARC, 2)                                                                                  # storm light in the gap
    torus((0, 0, 1.58), 0.2, 0.03, ARC, normal=(0, 0, 1), n=14)
    blade((0, 0.25, 2.5), (0, 0.5, -1), (1, 0, 0), 1.3, 0.5, NAVY_C, th=0.012, curl=(0.2, 0, 0))                          # ragged cape
    for k in range(5):
        blade((-0.2 + 0.1 * k, 0.27, 1.9), (0, 0.2, -1), (1, 0, 0), 0.5 + 0.1 * (k % 2), 0.06, ARC_SOFT if k % 2 else TEALM, th=0.01)   # rain streaks
    for s in (-1, 1):                                                                                                 # floating pauldrons
        ball((s * 0.55, 0, 2.62), (0.24, 0.22, 0.17), IRONV, 2)
        torus((s * 0.55, 0, 2.62), 0.23, 0.025, COPPERV, normal=(0, 0, 1), n=12)
        for k in range(3):
            crystal((s * 0.55, 0, 2.72), (s * (0.5 + 0.25 * k), 0, 0.7), 0.2, 0.04, IRONV_L, sides=4)
    P("Head")                                                                                                         # empty helm
    ball((0, 0, 2.62 + 0.05), 0.02, ARC, 1)
    lathe([(0.0, 0.0), (0.2, 0.0), (0.22, 0.1), (0.2, 0.38), (0.12, 0.5), (0.0, 0.54)], IRONV_L, c=(0, 0, 2.95), n=14)
    block((0, -0.2, 3.15), (0.32, 0.03, 0.05), INK, name="visor")
    for s in (-1, 1):
        eye((s * 0.08, -0.215, 3.15), 0.05, EYE_ARC, (s * 0.2, -1, 0), glow=True)
    for s in (-1, 1):                                                                                                 # winged crest
        blade((s * 0.17, 0, 3.3), (s * 0.7, 0.3, 0.6), (0, 1, 0), 0.5, 0.14, TEALM, th=0.015)
    crystal((0, 0, 3.45), (0, 0, 1), 0.3, 0.04, ARC, sides=4)
    P("ArmL")                                                                                                         # floating gauntlet + vambrace, arc between
    ball((-0.62, -0.18, 1.9), (0.16, 0.14, 0.13), IRONV_L, 2)
    tube([(-0.62, -0.1, 2.12), (-0.6, -0.1, 2.4)], [0.1, 0.11], IRONV, n=6)
    bolt((-0.58, -0.1, 2.45), (-0.62, -0.15, 2.05), 0.014, ARC, zig=0.04, n=4)
    P("ArmR")                                                                                                         # gauntlet + the lance
    ball((0.62, -0.3, 2.0), (0.16, 0.14, 0.13), IRONV_L, 2)
    tube([(0.62, -0.2, 2.25), (0.6, -0.2, 2.5)], [0.1, 0.11], IRONV, n=6)
    bolt((0.58, -0.2, 2.55), (0.62, -0.28, 2.15), 0.014, ARC, zig=0.04, n=4)
    P("Lance")
    tube([(0.65, 0.5, 1.7), (0.65, -0.3, 2.0), (0.65, -1.5, 2.3)], [0.035, 0.035, 0.03], WOODV, n=5)
    for k in range(5):
        torus((0.65, -0.3 - 0.22 * k, 2.0 + 0.06 * k), 0.07, 0.014, COPPERV, normal=(0, 1, 0), n=8)
    crystal((0.65, -1.5, 2.3), (0, -1, 0.12), 0.5, 0.05, ARC, sides=4)
    bolt((0.65, -2.0, 2.35), (0.65, -2.5, 2.5), 0.015, ARC, zig=0.1, n=3)


# ------------------------------------------------------------------ 6 Voltaic Construct -> COIL ORACLE : a tall robed figure whose skirt is a tesla coil, a glass-bulb head and orbiting rings (ranged)
def coil_oracle():
    P("Legs")
    block((0, 0, 0.1), (0.8, 0.8, 0.2), STONE_D, taper=0.9, name="plinth")
    P("Body")
    lathe([(0.0, 0.0), (0.55, 0.0), (0.5, 0.2), (0.38, 0.7), (0.25, 1.2), (0.17, 1.7), (0.0, 1.75)], COPPERV, c=(0, 0, 0.2), n=16, sq=(1, 1))
    for k in range(7):
        r = 0.55 - 0.055 * k
        torus((0, 0, 0.3 + 0.24 * k), r, 0.022, ARC if k % 3 == 1 else IRONV_L, normal=(0, 0, 1), n=18)               # coil windings
    tube([(0, 0, 1.9), (0, 0, 2.2), (0, -0.01, 2.45)], [(0.2, 0.16), (0.24, 0.18), (0.18, 0.15)], NAVY_C, n=8)          # robed torso
    block((0, -0.17, 2.2), (0.2, 0.03, 0.55), VIOLET_C, taper=0.8, name="stole")
    torus((0, 0, 2.4), 0.22, 0.04, COPPERV, normal=(0, 0, 1), n=14)
    for s in (-1, 1):
        crystal((s * 0.28, 0, 2.5), (s * 0.5, 0, 0.8), 0.45, 0.07, ARC, sides=4)                                       # shoulder rods
    P("Head")                                                                                                         # glass bulb with a filament
    ball((0, 0, 2.95), 0.3, ARC_SOFT, 3)
    torus((0, 0, 2.65), 0.2, 0.03, COPPERV, normal=(0, 0, 1), n=12)
    bolt((-0.1, 0.0, 2.8), (0.1, 0.0, 3.1), 0.02, ARC, zig=0.06, n=4)
    ball((0, -0.12, 2.95), (0.16, 0.08, 0.14), CREAMV, 2)
    for s in (-1, 1):
        eye((s * 0.06, -0.19, 2.97), 0.045, EYE_ARC, (0, -1, 0), glow=True)
    for k in range(3):                                                                                                # crown of lightning rods
        a = TAU * k / 3 + 0.5
        crystal((math.cos(a) * 0.12, math.sin(a) * 0.12, 3.2), (math.cos(a) * 0.25, math.sin(a) * 0.25, 1), 0.5, 0.03, COPPERV, sides=4)
        ball((math.cos(a) * 0.2, math.sin(a) * 0.2, 3.7), 0.04, ARC, 2)
    P("ArmL")
    tube([(-0.22, 0, 2.35), (-0.5, -0.2, 2.5), (-0.7, -0.45, 2.8)], [0.05, 0.045, 0.04], NAVY_C, n=5)
    ball((-0.7, -0.45, 2.88), 0.08, COPPERV, 2)
    P("ArmR")
    tube([(0.22, 0, 2.35), (0.5, -0.2, 2.5), (0.7, -0.45, 2.8)], [0.05, 0.045, 0.04], NAVY_C, n=5)
    ball((0.7, -0.45, 2.88), 0.08, COPPERV, 2)
    P("Orbs")                                                                                                         # orbiting rings + orbs and an arc between the hands
    torus((0, 0, 2.2), 0.95, 0.018, ARC_SOFT, normal=(0.3, 0.2, 1), n=40)
    torus((0, 0, 2.2), 0.8, 0.018, TEALM, normal=(-0.35, 0.3, 1), n=40)
    for k in range(3):
        t = TAU * k / 3
        ball((math.cos(t) * 0.95, math.sin(t) * 0.95, 2.2 + 0.2 * math.sin(t)), 0.09, ARC, 2)
    bolt((-0.7, -0.45, 2.9), (0.7, -0.45, 2.9), 0.018, ARC, zig=0.14, n=6)


LINE = [
    (scaffold_wrecker, "ScaffoldWrecker", -4.4, 0.0, -12, "SCAFFOLD WRECKER  /  STILT CRANE", "Lv76-80  Broken Causeway"),
    (vane_dancer, "VaneDancer", 0.2, 0.0, 0, "VANE DANCER  /  WINDSOCK", "Lv76-80  Broken Causeway"),
    (glasswarden, "Glasswarden", 4.6, 0.0, 22, "GLASSWARDEN  /  STAINED GLASS", "Lv81-85  Shattered Plaza"),
    (kite_hexer, "KiteHexer", -4.4, 7.4, -10, "KITE HEXER  /  LIGHTNING STRING", "Lv81-85  Shattered Plaza"),
    (hollow_lancer, "HollowLancer", 0.2, 7.4, 0, "HOLLOW LANCER  /  EMPTY ARMOUR", "Lv86-90  Eye of the Storm"),
    (coil_oracle, "CoilOracle", 4.8, 7.6, -18, "COIL ORACLE  /  TESLA ROBE", "Lv86-90  Eye of the Storm"),
]

SCALE = {"VaneDancer": 1.2, "KiteHexer": 1.3}
for fn, name, x, y, yaw, lab, sub in LINE:
    root = start(name, x, y, yaw)
    fn()
    if name in SCALE:
        for o in root.children:
            if o.type == "MESH":
                o.data.transform(Matrix.Scale(SCALE[name], 4))
CUR["root"] = None

# ------------------------------------------------------------------ stage, labels, lights, camera (same as F4, violet tint)
_stage = _f4[_f4.index('OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v2")'):]
_stage = (_stage.replace('"Floor4Rework", "v2"', '"Floor6Rework", "v1"').replace("F4R_World", "F6R_World").replace("F4Rework built", "F6Rework built")
          .replace("(0.22, 0.27, 0.36)", "(0.30, 0.28, 0.42)").replace("(0.40, 0.46, 0.57)", "(0.48, 0.46, 0.62)")
          .replace("(0.16, 0.20, 0.30, 1)", "(0.24, 0.22, 0.34, 1)"))
exec(_stage)
