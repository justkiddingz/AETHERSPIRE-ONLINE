"""
Aetherspire Online - FLOOR 4 MONSTERS (Frostveil Peaks), concept lineup in the 2026-12-09 fantasy-CHARACTER style of Floors 1-3
(user: "ทำ monster กันต่อ floor4 ออกแบบมาเลย"). Scene "F4Rework"; concept stage only: no rig, no export, not in game.
Roster / roles = board monster table (6 monsters, 3 zones, Lv46-60): Alpine Village (Yetling melee, Frostquill ranged), Frozen Ruins (Rime Elk melee charge,
Rime Wraith ranged slow), Glacier (Shardback Tortoise melee roll, Glacier Brute ranged throw).
Rules learned from F1-F3: NO plain animals (characters with clothes / armour / props), no skulls, glow = EYES only (plus one held chunk),
a distinct silhouette per monster. Theme: a mountain kingdom frozen mid-winter - white fur, navy cloth, pale-blue ice, silver armour, violet dusk.
Units metres, front = -Y, feet at Z = 0. Render -> Assets/Blender/Floor4Rework/.
Run:  exec(open(r"<repo>/Assets/Blender/scripts/f4_rework_concepts.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_f1 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f1_rework_concepts.py"), encoding="utf-8").read()
exec(_f1[:_f1.index("# ------------------------------------------------------------------ slimes")]
     .replace('SCENE = "F1Rework"', 'SCENE = "F4Rework"').replace('"F1R_"', '"F4R_"'))

# ------------------------------------------------------------------ frost palette
ICE = M("ice", (0.62, 0.86, 0.98), 0.12, 0.0, 0.0, 0.92)
ICE_S = M("iceSolid", (0.55, 0.80, 0.95), 0.25)
ICE_D = M("iceDeep", (0.28, 0.52, 0.80), 0.3)
ICE_W = M("iceWhite", (0.88, 0.96, 1.0), 0.35)
FUR_W = M("furWhite", (0.92, 0.95, 0.99), 0.95)
FUR_G = M("furGrey", (0.60, 0.67, 0.78), 0.95)
NAVY = M("navy", (0.10, 0.16, 0.36), 0.8)
NAVY_L = M("navyLight", (0.20, 0.30, 0.58), 0.8)
VIOLET = M("violet", (0.42, 0.36, 0.72), 0.85)
VIOLET_D = M("violetDark", (0.22, 0.18, 0.42), 0.85)
STONE_N = M("stoneN", (0.30, 0.35, 0.46), 0.85)
STONE_NL = M("stoneNL", (0.48, 0.54, 0.64), 0.85)
SILV = M("silverArmor", (0.78, 0.84, 0.92), 0.3, 0.8)
SILV_D = M("silverDark", (0.40, 0.46, 0.58), 0.4, 0.7)
LEATHER = M("leatherF4", (0.38, 0.26, 0.20), 0.8)
EYE_ICE = M("eyeIce", (0.55, 0.96, 1.0), 0.25, 0, 2.2)
EYE_VIO = M("eyeViolet", (0.78, 0.60, 1.0), 0.25, 0, 2.2)
CORE_ICE = M("coreIce", (0.45, 0.90, 1.0), 0.2, 0, 1.4, 0.9)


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


def mitten(c, r, mat=None):
    ball(c, (r, r * 0.95, r * 0.9), mat or FUR_W, 2, jit=0.01)


# ------------------------------------------------------------------ 1 Yetling : snow-troll child in a too-big fur coat, swinging a frozen log
def yetling():
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.16, 0.0, 0.50), (s * 0.19, 0.02, 0.24), (s * 0.20, -0.04, 0.05)], [0.13, 0.12, 0.11], FUR_G, n=6)
        ball((s * 0.20, -0.10, 0.08), (0.17, 0.24, 0.12), LEATHER, 2)                                  # snow boot
        torus((s * 0.20, -0.04, 0.22), 0.13, 0.025, LEATHER, normal=(0, 0, 1), n=12)
    P("Body")
    ball((0, 0.02, 0.78), (0.44, 0.38, 0.46), FUR_W, 3, jit=0.03)                                       # fat coat
    ball((0, -0.28, 0.72), (0.28, 0.16, 0.32), FUR_G, 2, jit=0.02)                                      # belly fur patch
    torus((0, 0, 0.60), 0.40, 0.04, LEATHER, normal=(0, 0, 1), n=20)                                    # belt
    block((0, -0.40, 0.60), (0.12, 0.03, 0.12), SILV, taper=1.0)                                        # buckle
    blade((0.12, 0.30, 1.05), (0.2, 1, -0.5), (0, 0, 1), 0.9, 0.2, NAVY_L, th=0.012, curl=(0.1, 0.3, -0.3))   # trailing scarf
    torus((0, -0.02, 1.05), 0.26, 0.07, NAVY_L, normal=(0, 0.1, 1), n=16)
    P("Head")
    ball((0, -0.03, 1.28), (0.34, 0.31, 0.32), FUR_W, 3, jit=0.03)                                      # big hood
    ball((0, -0.24, 1.24), (0.22, 0.12, 0.2), INK, 2)                                                   # shadowed face
    for s in (-1, 1):
        eye((s * 0.09, -0.34, 1.28), 0.055, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.25)
        crystal((s * 0.17, -0.02, 1.52), (s * 0.35, 0, 1), 0.34, 0.06, ICE, sides=4)                    # little ice horns
        ball((s * 0.30, 0.0, 1.30), (0.1, 0.1, 0.12), FUR_G, 2)                                         # ear fluff
    crystal((0, -0.05, 1.58), (0, 0, 1), 0.26, 0.05, ICE_W, sides=4)
    for s in (-1, 1):
        P("Arm", s)
        a = [(s * 0.40, 0.0, 1.0), (s * 0.58, -0.10, 0.78), (s * 0.55, -0.34, 0.74)]
        tube(a, [0.14, 0.12, 0.11], FUR_W, n=6)
        mitten(a[-1], 0.15, ICE_D if s == 1 else FUR_G)
    P("Club")                                                                                           # frozen log in the right mitten
    tube([(0.55, -0.34, 0.45), (0.58, -0.40, 1.0), (0.60, -0.46, 1.62)], [0.07, 0.10, 0.14], BARK, n=6)
    for k in range(5):
        crystal((0.60 + 0.12 * math.cos(k * 1.3), -0.46 + 0.12 * math.sin(k * 1.3), 1.16 + k * 0.1),
                (math.cos(k * 1.3), math.sin(k * 1.3), 0.4), 0.26, 0.045, ICE, sides=4)
    ball((0.60, -0.46, 1.68), (0.17, 0.17, 0.14), ICE_S, 2, jit=0.02)                                   # ice cap of the club


# ------------------------------------------------------------------ 2 Frostquill : hunched quill-cloaked hermit, throws ice quills
def frostquill():
    P("Legs")
    for s in (-1, 1):
        tube([(s * 0.14, 0.0, 0.62), (s * 0.18, 0.04, 0.32), (s * 0.18, -0.06, 0.04)], [0.09, 0.08, 0.07], NAVY, n=5)
        block((s * 0.18, -0.12, 0.04), (0.2, 0.34, 0.08), LEATHER, taper=0.75)
    P("Body")
    tube([(0, 0.12, 0.45), (0, 0.04, 1.0), (0, -0.14, 1.34)], [(0.46, 0.40), (0.38, 0.34), (0.26, 0.24)], NAVY, n=9)       # hunched cloak
    for i in range(9):                                                                                  # hem tatters
        t = TAU * i / 9
        blade((math.cos(t) * 0.42, math.sin(t) * 0.38 + 0.1, 0.5), (math.cos(t) * 0.3, math.sin(t) * 0.3, -1), (-math.sin(t), math.cos(t), 0),
              0.34, 0.12, NAVY_L if i % 2 else VIOLET_D, th=0.012)
    for row in range(4):                                                                                # quill rows over the back
        for k in range(7 - row):
            a = math.radians(-150 + k * 300 / (7 - row) + row * 8)
            base = V(math.sin(a) * (0.36 - row * 0.03), 0.22 + math.cos(a) * 0.1, 0.68 + row * 0.2)
            d = V(math.sin(a) * 0.8, 0.9, 0.5 + row * 0.15)
            crystal(base, d, 0.55 - row * 0.05, 0.045, ICE if (k + row) % 2 else ICE_W, sides=4)
    P("Head")
    ball((0, -0.12, 1.5), (0.27, 0.25, 0.27), VIOLET_D, 3, jit=0.015)                                    # hood
    ball((0, -0.30, 1.47), (0.17, 0.09, 0.18), INK, 2)
    torus((0, -0.30, 1.47), 0.19, 0.03, FUR_W, normal=(0, -1, 0), n=16)                                 # fur trim
    for s in (-1, 1):
        eye((s * 0.07, -0.38, 1.50), 0.045, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.35)
        crystal((s * 0.12, -0.10, 1.70), (s * 0.5, 0.1, 1), 0.28, 0.045, ICE_W, sides=4)
    P("ArmL")
    tube([(-0.30, -0.06, 1.2), (-0.50, -0.26, 1.0), (-0.42, -0.48, 1.04)], [0.07, 0.06, 0.05], NAVY, n=5)
    ball((-0.42, -0.50, 1.04), 0.06, FUR_W, 2)
    P("ArmR")                                                                                           # arm cocked back, holding a quill
    tube([(0.30, -0.04, 1.28), (0.55, 0.06, 1.46), (0.52, -0.20, 1.64)], [0.07, 0.06, 0.05], NAVY, n=5)
    ball((0.52, -0.22, 1.65), 0.06, FUR_W, 2)
    crystal((0.52, -0.1, 1.55), (0.0, -1, 0.25), 0.9, 0.05, ICE, sides=4)                               # the quill to throw
    P("Quills")
    spoke(8, (0, 0.05), 0.85, 1.25, 0.34, 0.03, ICE_W, tilt=0.0, start=0.3)                             # floating spare quills


# ------------------------------------------------------------------ 3 Rime Elk -> Antler Lancer : tall frost knight with a great antler helm and a lance
def rime_elk():
    P("Legs")
    for s in (-1, 1):
        pts = [(s * 0.22, 0.0, 1.25), (s * 0.30, 0.20, 0.80), (s * 0.26, -0.02, 0.50), (s * 0.28, -0.14, 0.06)]
        tube(pts, [0.15, 0.12, 0.09, 0.07], SILV_D, n=6)
        ball(pts[1], 0.14, SILV, 2)
        block((s * 0.28, -0.18, 0.05), (0.22, 0.40, 0.10), SILV, taper=0.7)
        blade((s * 0.30, 0.20, 1.0), (s * 0.15, 0.1, -1), (1, 0, 0), 0.5, 0.18, ICE_W, th=0.015)        # frost cape-skirt
    P("Body")
    block((0, 0.0, 1.62), (0.66, 0.40, 0.85), SILV, taper=1.18, tilt=0.0)                               # breastplate
    block((0, -0.22, 1.66), (0.42, 0.06, 0.55), ICE_S, taper=0.9)                                       # ice chest plate
    crystal((0, -0.27, 1.64), (0, -1, 0.1), 0.2, 0.08, CORE_ICE, sides=6)                              # heart gem
    for k in range(3):
        block((0, -0.2, 1.36 - k * 0.1), (0.58 - k * 0.05, 0.36, 0.1), SILV_D if k % 2 else SILV, taper=1.0)   # tassets
    tube([(0, 0.18, 1.9), (0.1, 0.40, 1.5), (0.2, 0.55, 0.9)], [0.18, 0.2, 0.2], ICE_W, n=6)             # long spectral cape
    blade((0, 0.30, 2.0), (0.2, 0.7, -1), (1, 0, 0), 1.3, 0.55, VIOLET, th=0.012, curl=(0.1, 0.4, -0.2))
    for s in (-1, 1):
        ball((s * 0.44, 0.0, 2.0), (0.22, 0.22, 0.16), SILV, 2)                                           # pauldrons
        for k in range(3):
            crystal((s * (0.5 + k * 0.05), 0.0, 2.0 + k * 0.05), (s * 0.7, 0, 0.8), 0.25 - k * 0.04, 0.045, ICE, sides=4)
    P("Head")
    ball((0, -0.02, 2.14), (0.2, 0.2, 0.22), SILV, 3)                                                   # helm
    block((0, -0.18, 2.12), (0.24, 0.06, 0.12), INK, taper=1.0)                                         # visor slit
    for s in (-1, 1):
        eye((s * 0.07, -0.22, 2.12), 0.035, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.3)
        pts = [(s * 0.14, 0.0, 2.3), (s * 0.40, 0.04, 2.6), (s * 0.64, 0.0, 2.9), (s * 0.58, -0.04, 3.28)]   # great antlers
        tube(pts, [0.06, 0.05, 0.04, 0.03], ICE_S, n=5)
        for k, (t0, ln) in enumerate(((0.35, 0.5), (0.65, 0.55), (0.9, 0.4))):
            base = Vector(pts[0]).lerp(Vector(pts[-1]), t0)
            crystal(base, (s * 0.6, -0.3, 0.8), ln, 0.035, ICE_W, sides=4)
    P("ArmL")
    a = [(-0.46, 0.0, 1.9), (-0.66, -0.14, 1.64), (-0.60, -0.4, 1.58)]
    tube(a, [0.10, 0.08, 0.07], SILV_D, n=6)
    ball(a[-1], 0.09, SILV, 2)
    P("ArmR")
    a = [(0.46, 0.0, 1.9), (0.68, -0.14, 1.66), (0.58, -0.46, 1.66)]
    tube(a, [0.10, 0.08, 0.07], SILV_D, n=6)
    ball(a[-1], 0.09, SILV, 2)
    P("Lance")                                                                                          # lance held low and forward (charge pose)
    tube([(0.58, 0.5, 1.5), (0.58, -0.8, 1.66), (0.58, -1.9, 1.78)], [0.04, 0.04, 0.035], LEATHER, n=5)
    crystal((0.58, -1.9, 1.78), (0, -1, 0.05), 0.9, 0.09, ICE, sides=4)
    torus((0.58, -1.7, 1.76), 0.08, 0.02, SILV, normal=(0, 1, 0.05), n=10)
    blade((0.58, -1.6, 1.8), (0, 0.1, 1), (1, 0, 0), 0.45, 0.14, VIOLET, th=0.01, curl=(0.3, 0.1, 0.1))     # pennant


# ------------------------------------------------------------------ 4 Rime Wraith : hovering blizzard spirit in a tattered robe, holding a snowball
def rime_wraith():
    P("Robe")
    tube([(0, 0, 0.55), (0, 0.02, 1.2), (0, -0.02, 1.85)], [(0.12, 0.12), (0.40, 0.36), (0.26, 0.24)], VIOLET, n=10)
    for i in range(12):                                                                                 # torn hem, no legs - it floats
        t = TAU * i / 12
        blade((math.cos(t) * 0.34, math.sin(t) * 0.30, 0.9), (math.cos(t) * 0.25, math.sin(t) * 0.25, -1), (-math.sin(t), math.cos(t), 0),
              0.62 + 0.14 * math.sin(i * 2.1), 0.17, VIOLET_D if i % 2 else VIOLET, th=0.01, curl=(math.cos(t) * 0.1, math.sin(t) * 0.1, 0))
    for k in range(3):                                                                                  # snow swirl under it
        torus((0, 0, 0.22 + k * 0.17), 0.30 + k * 0.1, 0.03, ICE_W, normal=(0.1, 0.05, 1), n=24)
    for i in range(7):
        a = TAU * i / 7 + 0.3
        crystal((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.15 + 0.18 * i % 0.6), (0, 0, 1), 0.2, 0.035, ICE, sides=4)
    P("Head")
    ball((0, -0.02, 2.0), (0.26, 0.24, 0.28), VIOLET_D, 3, jit=0.015)                                   # deep hood
    ball((0, -0.20, 1.98), (0.17, 0.10, 0.2), INK, 2)
    for s in (-1, 1):
        eye((s * 0.07, -0.29, 2.02), 0.05, EYE_VIO, (s * 0.2, -1, 0), glow=True, slant=0.4)
    for i in range(7):                                                                                  # icicle crown
        a = math.radians(-70 + i * 23.3)
        crystal((math.sin(a) * 0.2, 0.0 + math.cos(a) * 0.08, 2.22), (math.sin(a) * 0.4, 0, 1), 0.3 + 0.08 * (3 - abs(i - 3)), 0.04, ICE, sides=4)
    for s in (-1, 1):
        P("Arm", s)
        a = [(s * 0.30, 0.0, 1.7), (s * 0.58, -0.16, 1.5), (s * 0.40, -0.52, 1.46)]
        tube(a, [0.10, 0.09, 0.07], VIOLET, n=6)
        blade((s * 0.5, -0.1, 1.55), (s * 0.4, 0.2, -1), (1, 0, 0), 0.7, 0.3, VIOLET_D, th=0.01, curl=(0.1, 0.2, 0))   # wide sleeve
        ball(a[-1], 0.07, ICE_W, 2)
    P("Snowball")
    ball((0, -0.62, 1.52), 0.28, FUR_W, 3, jit=0.05)
    for k in range(6):
        t = TAU * k / 6
        crystal((math.cos(t) * 0.24, -0.62 + math.sin(t) * 0.24, 1.52 + 0.1 * math.cos(k * 2)), (math.cos(t), math.sin(t) * 0.8, 0.3), 0.16, 0.035, ICE, sides=4)


# ------------------------------------------------------------------ 5 Shardback Tortoise -> Carapace Golem : crouched stone-and-crystal golem with a crystal shell
def shardback():
    P("Legs")
    for s in (-1, 1):
        for y in (-0.5, 0.45):
            tube([(s * 0.5, y, 0.7), (s * 0.78, y, 0.42), (s * 0.72, y - 0.05, 0.05)], [0.22, 0.19, 0.16], STONE_N, n=6)
            block((s * 0.74, y - 0.14, 0.06), (0.34, 0.5, 0.12), STONE_NL, taper=0.8)
            for k in range(3):
                crystal((s * 0.74 + (k - 1) * 0.08, y - 0.38, 0.1), (0, -1, 0.1), 0.22, 0.03, ICE_W, sides=4)         # claws
    P("Body")
    ball((0, 0.05, 0.95), (0.78, 0.92, 0.5), STONE_N, 3, jit=0.03)                                       # low heavy body
    for k in range(5):                                                                                  # banded shell plates (it rolls into a ball)
        block((0, 0.62 - k * 0.32, 1.28 - 0.04 * abs(k - 2)), (1.0 - 0.1 * abs(k - 2), 0.30, 0.2), STONE_NL if k % 2 else STONE_N, taper=0.85)
    for i, (x, y, ln) in enumerate(((0, 0.2, 1.1), (0.4, 0.45, 0.8), (-0.4, 0.4, 0.85), (0.28, -0.1, 0.7), (-0.3, -0.05, 0.75), (0.0, 0.8, 0.6), (0.55, 0.1, 0.55), (-0.55, 0.1, 0.55))):
        crystal((x, y, 1.32), (x * 0.5, 0.3 + 0.2 * (i % 3), 1), ln, 0.12 - 0.01 * (i % 4), ICE if i % 2 else ICE_W, sides=5)   # shard back
    ball((0, 0.2, 1.35), (0.22, 0.22, 0.12), CORE_ICE, 2)                                               # glowing core between the shards
    P("Head")
    ball((0, -0.78, 1.0), (0.3, 0.32, 0.26), STONE_NL, 3, jit=0.02)                                     # head under a stone brow
    block((0, -0.95, 1.16), (0.5, 0.2, 0.1), STONE_N, taper=1.0, tilt=0.2)
    for s in (-1, 1):
        eye((s * 0.1, -1.04, 1.04), 0.05, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.3)
        crystal((s * 0.22, -0.8, 1.22), (s * 0.5, -0.2, 0.9), 0.32, 0.05, ICE, sides=4)
    block((0, -1.05, 0.82), (0.26, 0.1, 0.1), STONE_N, taper=1.0)                                      # jaw


# ------------------------------------------------------------------ 6 Glacier Brute : ice giant hurling a boulder of ice
def glacier_brute():
    P("Legs")
    for s in (-1, 1):
        pts = [(s * 0.40, 0.0, 1.5), (s * 0.46, 0.1, 0.9), (s * 0.44, -0.04, 0.12)]
        tube(pts, [0.30, 0.26, 0.22], ICE_S, n=7)
        ball((s * 0.44, -0.16, 0.14), (0.32, 0.46, 0.2), FUR_W, 2, jit=0.03)                            # fur boots
        torus((s * 0.45, 0.0, 0.7), 0.27, 0.05, LEATHER, normal=(0, 0, 1), n=12)
    P("Body")
    ball((0, 0.0, 2.1), (0.85, 0.62, 0.78), ICE_S, 3, jit=0.04)                                          # huge chest
    block((0, -0.5, 2.16), (0.9, 0.12, 0.7), ICE, taper=0.9)                                            # glassy chest plate
    crystal((0, -0.58, 2.14), (0, -1, 0.1), 0.26, 0.12, CORE_ICE, sides=6)                             # frozen heart
    ball((0, 0.0, 1.5), (0.7, 0.52, 0.4), FUR_W, 3, jit=0.05)                                            # fur kilt
    torus((0, 0, 1.58), 0.62, 0.07, LEATHER, normal=(0, 0, 1), n=20)
    block((0, -0.56, 1.58), (0.2, 0.04, 0.2), SILV, taper=1.0)
    for s in (-1, 1):
        ball((s * 0.95, 0.0, 2.55), (0.42, 0.38, 0.32), FUR_W, 3, jit=0.05)                             # shoulder fur
        for k in range(4):
            crystal((s * (0.9 + k * 0.08), 0.0, 2.7 + k * 0.03), (s * 0.5, 0, 1), 0.4 - k * 0.05, 0.07, ICE, sides=4)
    for k in range(6):                                                                                  # back spines
        crystal((-0.5 + k * 0.2, 0.5, 2.5 + 0.1 * (k % 2)), (0, 0.6, 1), 0.5, 0.08, ICE_W, sides=4)
    P("Head")
    ball((0, -0.06, 3.0), (0.3, 0.28, 0.3), ICE_W, 3, jit=0.02)
    ball((0, -0.28, 2.96), (0.2, 0.1, 0.16), INK, 2)
    for s in (-1, 1):
        eye((s * 0.09, -0.36, 3.0), 0.05, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.35)
        horn((s * 0.2, -0.04, 3.2), (s * 0.7, 0, 1), 0.5, 0.06, ICE, bend=(s * 0.1, 0, 0.1))
    for k in range(5):                                                                                  # icicle beard
        blade((-0.16 + k * 0.08, -0.26, 2.84), (0, -0.2, -1), (1, 0, 0), 0.32 - 0.04 * abs(k - 2), 0.08, ICE, th=0.02)
    P("ArmL")
    a = [(-0.95, 0.0, 2.4), (-1.3, -0.18, 1.95), (-1.1, -0.5, 1.65)]
    tube(a, [0.26, 0.22, 0.2], ICE_S, n=7)
    mitten(a[-1], 0.26, FUR_W)
    P("ArmR")                                                                                           # arm raised, ice boulder ready to throw
    a = [(0.95, 0.0, 2.45), (1.35, 0.0, 2.9), (1.2, -0.3, 3.35)]
    tube(a, [0.26, 0.22, 0.2], ICE_S, n=7)
    P("Chunk")
    ball((1.15, -0.3, 3.75), (0.46, 0.44, 0.42), ICE_S, 2, jit=0.07)
    for k in range(7):
        t = TAU * k / 7
        crystal((1.15 + math.cos(t) * 0.36, -0.3 + math.sin(t) * 0.34, 3.75 + 0.2 * math.sin(k * 2.3)), (math.cos(t), math.sin(t), 0.5), 0.3, 0.07, ICE, sides=4)
    mitten((1.18, -0.3, 3.4), 0.27, FUR_W)


LINE = [
    (yetling, "Yetling", -4.0, 0.0, -8, "YETLING", "Lv46-50  Alpine Village"),
    (frostquill, "Frostquill", 0.0, 0.0, 0, "FROSTQUILL", "Lv46-50  Alpine Village"),
    (rime_elk, "RimeElk", 4.2, 0.0, 12, "RIME ELK", "Lv51-55  Frozen Ruins"),
    (rime_wraith, "RimeWraith", -4.0, 7.2, -10, "RIME WRAITH", "Lv51-55  Frozen Ruins"),
    (shardback, "Shardback", 0.1, 7.2, 20, "SHARDBACK TORTOISE", "Lv56-60  Glacier"),
    (glacier_brute, "GlacierBrute", 4.8, 7.4, -14, "GLACIER BRUTE", "Lv56-60  Glacier"),
]

for fn, name, x, y, yaw, lab, sub in LINE:
    start(name, x, y, yaw)
    fn()
CUR["root"] = None

# ------------------------------------------------------------------ stage, labels, lights, camera
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework")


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


floor_m = M("stageFloor", (0.55, 0.62, 0.72), 0.9)
pad_m = M("stagePad", (0.80, 0.86, 0.93), 0.9)
title_m = M("stageTitle", (0.85, 0.95, 1.0), 0.5, 0, 1.0)
sub_m = M("stageSub", (0.75, 0.85, 0.95), 0.5, 0, 0.7)
flat("STAGE_ground", [(-60, -30, -0.02), (60, -30, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in LINE:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 1.7, y + math.sin(TAU * i / 48) * 1.7, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 2.1, 0.29, title_m)
    label("STAGE_s_" + name, sub, x, y - 2.62, 0.20, sub_m)

world = sc.world or bpy.data.worlds.new("F4R_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.30, 0.38, 0.52, 1)
bg.inputs[1].default_value = 0.9
for name, rot, energy, col in (("STAGE_key", (48, 0, -35), 3.4, (0.95, 0.97, 1.0)),
                               ("STAGE_fill", (68, 0, 50), 1.2, (0.75, 0.85, 1.0)),
                               ("STAGE_rim", (55, 0, 160), 3.0, (0.7, 0.8, 1.0))):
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
CAM_ALL = camera("STAGE2_cam", (0.3, 3.6, 1.5), 28, 28, 48)
CAM_FRONT = camera("STAGE_cam_front", (0.3, -2.0, 1.2), 22, 14, 48)
CAM_BACK = camera("STAGE_cam_back", (0.3, 6.4, 1.8), 22, 14, 48)
if not globals().get("NO_RENDER"):
    shot(CAM_ALL, "lineup.png", 2200, 1300)
    shot(CAM_FRONT, "monsters_1.png", 2200, 900, [r[1] for r in LINE[:3]])
    shot(CAM_BACK, "monsters_2.png", 2200, 1000, [r[1] for r in LINE[3:]])
for o in sc.objects:
    o.hide_render = False
sc.camera = CAM_ALL
sc.render.resolution_x, sc.render.resolution_y = 2200, 1300
print("F4Rework built:", len(sc.objects), "objects")
