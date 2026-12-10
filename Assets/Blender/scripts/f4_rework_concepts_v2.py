"""
Aetherspire Online - FLOOR 4 MONSTERS v2 (Frostveil Peaks, DARK + out-of-the-box: no golems / hermits / giants), concept lineup in the 2026-12-09 fantasy-CHARACTER style of Floors 1-3
(user: "ทำ monster กันต่อ floor4 ออกแบบมาเลย"). Scene "F4Rework"; concept stage only: no rig, no export, not in game.
Roster / roles = board monster table (6 monsters, 3 zones, Lv46-60): Alpine Village (Yetling melee, Frostquill ranged), Frozen Ruins (Rime Elk melee charge,
Rime Wraith ranged slow), Glacier (Shardback Tortoise melee roll, Glacier Brute ranged throw).
Rules learned from F1-F3: NO plain animals (characters with clothes / armour / props), no skulls, glow = EYES only (plus one held chunk),
a distinct silhouette per monster. Theme: a mountain kingdom frozen mid-winter - white fur, navy cloth, pale-blue ice, silver armour, violet dusk.
Units metres, front = -Y, feet at Z = 0. Render -> Assets/Blender/Floor4Rework/ (v2 files).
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


# ================================================================== v2 (user 2026-12-09: "ไม่เท่ ... นอกกรอบ ... เหมือนเอาตัวเก่ามาย้อมสี, โกเลมมีทุก floor"):
# NO golems / hooded hermits / giants (F1-F3 already have them). Dark-fantasy NEW archetypes from a frozen mountain kingdom:
# bell-ringer, marionette, haunted siege ram, living mirror, torture wheel, drowned ice-fisher.
BLK = M("blackArmor", (0.24, 0.29, 0.40), 0.4, 0.5)
BLK_L = M("blackArmorLight", (0.38, 0.45, 0.58), 0.45, 0.45)
TARN = M("tarnish", (0.68, 0.74, 0.82), 0.45, 0.6)
WOOD_D = M("woodDark", (0.40, 0.30, 0.26), 0.85)
WOOD_F = M("woodFrost", (0.58, 0.50, 0.46), 0.85)
BANNER = M("banner", (0.70, 0.14, 0.24), 0.85)
BANNER_D = M("bannerDark", (0.42, 0.09, 0.18), 0.85)
PORC = M("porcelain", (0.90, 0.92, 0.95), 0.25)
OIL = M("oilskin", (0.26, 0.38, 0.52), 0.6)
OIL_L = M("oilskinLight", (0.44, 0.58, 0.70), 0.6)
THREAD = M("thread", (0.75, 0.92, 1.0), 0.2, 0, 0.8)


def line(p0, p1, r, mat, n=4):
    return tube([p0, p1], [r, r], mat, n=n)


# ------------------------------------------------------------------ 1 Yetling -> Frostbitten BELL-RINGER : gaunt body, a cracked church bell for a head, chain-and-ice mace
def yetling():
    P("Legs")
    for s in (-1, 1):
        pts = [(s * 0.14, 0.0, 0.95), (s * 0.20, 0.10, 0.52), (s * 0.18, -0.04, 0.06)]
        tube(pts, [0.07, 0.06, 0.05], OIL, n=5)
        ball((s * 0.18, -0.12, 0.06), (0.1, 0.18, 0.06), WOOD_D, 2)
        for k in range(3):
            torus(Vector(pts[0]).lerp(Vector(pts[2]), 0.3 + k * 0.25), 0.07, 0.015, BANNER_D, normal=(0, 0.2, 1), n=8)
    P("Body")
    tube([(0, 0.05, 0.9), (0, 0.0, 1.3), (0, -0.05, 1.55)], [(0.24, 0.2), (0.28, 0.22), (0.2, 0.18)], OIL, n=8)         # gaunt torso in a long coat
    for i in range(10):
        t = TAU * i / 10
        blade((math.cos(t) * 0.26, math.sin(t) * 0.2, 0.95), (math.cos(t) * 0.2, math.sin(t) * 0.2, -1), (-math.sin(t), math.cos(t), 0),
              0.62 - 0.1 * (i % 3), 0.11, OIL_L if i % 2 else BLK_L, th=0.01)
    torus((0, 0, 1.2), 0.27, 0.035, TARN, normal=(0, 0, 1), n=14)                                                   # rope belt
    for k in range(4):                                                                                              # frost on shoulders
        crystal((-0.2 + k * 0.13, 0.05, 1.5), (0, 0.2, 1), 0.2, 0.04, ICE, sides=4)
    P("Head")
    lathe([(0.40, 0.0), (0.39, 0.05), (0.36, 0.2), (0.30, 0.38), (0.22, 0.52), (0.12, 0.62), (0.05, 0.68)], TARN, c=(0, -0.02, 1.52), n=14, jit=0.006)   # BELL head
    torus((0, -0.02, 1.53), 0.40, 0.035, BLK_L, normal=(0, 0, 1), n=18)
    torus((0, -0.02, 1.88), 0.28, 0.02, BLK_L, normal=(0, 0, 1), n=14)
    ball((0, -0.02, 1.42), (0.3, 0.28, 0.16), INK, 2)                                                              # dark under the rim
    ball((0, -0.02, 2.22), (0.08, 0.08, 0.06), BLK_L, 1)
    for s in (-1, 1):
        eye((s * 0.1, -0.37, 1.72), 0.06, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.35)                         # glowing slits in the bell wall
        blade((s * 0.30, -0.18, 1.82), (s * 0.4, -0.2, -0.1), (0, 0, 1), 0.34, 0.02, BLK, th=0.05, curl=(s * 0.05, 0, -0.08))   # crack in the metal
    for k in range(7):                                                                                              # icicles on the rim
        a = TAU * k / 7
        crystal((math.cos(a) * 0.38, -0.02 + math.sin(a) * 0.38, 1.53), (0, 0, -1), 0.22 + 0.1 * (k % 3), 0.035, ICE, sides=4)
    tube([(0, -0.02, 1.52), (0, -0.04, 1.36), (0, -0.04, 1.26)], [0.02, 0.02, 0.02], TARN, n=4)                      # clapper hanging out of the mouth
    ball((0, -0.04, 1.2), 0.07, TARN, 2)
    P("ArmL")
    a = [(-0.26, 0.0, 1.45), (-0.44, -0.08, 1.0), (-0.40, -0.2, 0.55)]
    tube(a, [0.06, 0.05, 0.05], OIL, n=5)
    for k in range(4):
        crystal((-0.40 + 0.03 * k, -0.2, 0.55), (-0.2 + 0.2 * k, -0.4, -0.4), 0.2, 0.025, ICE_W, sides=4)             # long frozen fingers
    P("ArmR")
    a = [(0.26, 0.0, 1.45), (0.5, -0.1, 1.05), (0.5, -0.3, 0.7)]
    tube(a, [0.06, 0.05, 0.05], OIL, n=5)
    ball(a[-1], 0.07, ICE_S, 1)
    P("Chain")                                                                                                      # chain dragging to an ice weight on the ground
    tube([(0.5, -0.3, 0.7), (0.62, -0.7, 0.3), (0.7, -1.15, 0.12), (0.8, -1.5, 0.3)], [0.025, 0.025, 0.025, 0.025], TARN, n=4)
    for k in range(5):
        torus(Vector((0.5, -0.3, 0.7)).lerp(Vector((0.7, -1.15, 0.12)), k / 4), 0.045, 0.012, TARN, normal=(1, 0, 0.5 * (k % 2)), n=8)
    ball((0.8, -1.55, 0.38), (0.34, 0.34, 0.34), ICE_S, 2, jit=0.06)
    for k in range(8):
        t = TAU * k / 8
        crystal((0.8 + math.cos(t) * 0.28, -1.55 + math.sin(t) * 0.28, 0.4 + 0.15 * math.sin(k * 2)), (math.cos(t), math.sin(t), 0.4), 0.3, 0.05, ICE, sides=4)


# ------------------------------------------------------------------ 2 Frostquill -> Frost MARIONETTE : floating puppet on glowing threads, ice-needle fingers
def frostquill():
    P("Bar")
    tube([(-0.7, 0.0, 3.0), (0.0, 0.0, 3.04), (0.7, 0.0, 3.0)], [0.03, 0.035, 0.03], WOOD_D, n=5)
    crystal((0, 0, 3.04), (0, 0, 1), 0.35, 0.05, ICE_W, sides=4)
    for s in (-1, 1):
        crystal((s * 0.7, 0, 3.0), (s * 0.5, 0, 0.8), 0.22, 0.04, ICE, sides=4)
        torus((s * 0.34, 0, 3.0), 0.05, 0.012, TARN, normal=(0, 1, 0), n=8)
    P("Body")
    block((0, 0, 1.52), (0.46, 0.26, 0.55), WOOD_D, taper=0.9)                                                       # wooden torso
    block((0, -0.14, 1.55), (0.36, 0.04, 0.4), BLK_L, taper=1.0)
    for i in range(7):                                                                                              # tattered coat tails
        x = -0.24 + i * 0.08
        blade((x, 0.12, 1.28), (0, 0.15, -1), (1, 0, 0), 0.55 + 0.12 * (i % 3), 0.07, BLK if i % 2 else BANNER_D, th=0.01)
    ball((0, 0, 1.12), (0.22, 0.14, 0.14), WOOD_F, 2)                                                                # hip joint
    for k in range(9):                                                                                              # ruff collar of ice petals
        t = TAU * k / 9
        blade((math.cos(t) * 0.12, math.sin(t) * 0.12, 1.84), (math.cos(t) * 0.8, math.sin(t) * 0.8, 0.5), (0, 0, 1), 0.22, 0.07, ICE_W, th=0.01)
    P("Head")
    ball((0, -0.02, 2.05), (0.2, 0.19, 0.24), PORC, 3)                                                              # porcelain face
    block((0, -0.18, 1.94), (0.2, 0.03, 0.04), INK, taper=1.0)                                                      # stitched grin
    for k in range(5):
        block((-0.08 + k * 0.04, -0.2, 1.94), (0.01, 0.02, 0.07), INK, taper=1.0)
    for s in (-1, 1):
        eye((s * 0.08, -0.2, 2.08), 0.05, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.4)
        crystal((s * 0.14, -0.1, 2.26), (s * 0.7, 0, 1), 0.3, 0.035, ICE, sides=4)
    ball((0, 0, 2.3), (0.22, 0.2, 0.08), BLK, 2)                                                                     # tiny black cap
    crystal((0.1, 0, 2.34), (0.4, 0, 1), 0.5, 0.03, ICE_W, sides=4)
    for s in (-1, 1):
        P("Arm", s)
        a = [(s * 0.28, 0.0, 1.72), (s * 0.62, -0.1, 1.5), (s * 0.78, -0.42, 1.62)]
        tube(a, [0.035, 0.03, 0.03], WOOD_F, n=5)
        ball(a[1], 0.05, ICE_S, 1)
        ball(a[2], 0.06, PORC, 2)
        for k in range(5):                                                                                          # needle fingers
            crystal(a[2], (s * 0.1 * (k - 2) + 0.0, -1, 0.1 * (k - 2)), 0.42 - 0.04 * abs(k - 2), 0.02, ICE, sides=4)
        P("Leg", s)
        l = [(s * 0.12, 0.0, 1.1), (s * 0.18, -0.04, 0.72), (s * 0.16, 0.06, 0.34)]
        tube(l, [0.04, 0.035, 0.03], WOOD_F, n=5)
        ball(l[1], 0.05, ICE_S, 1)
        block((s * 0.16, 0.0, 0.3), (0.12, 0.26, 0.08), BLK, taper=0.7)
    P("Strings")
    for tgt in ((0, 0, 2.3), (-0.62, -0.1, 1.5), (0.62, -0.1, 1.5), (-0.78, -0.42, 1.62), (0.78, -0.42, 1.62), (-0.18, -0.04, 0.72), (0.18, -0.04, 0.72), (0, 0, 1.9)):
        top = (max(-0.6, min(0.6, tgt[0] * 0.8)), 0.0, 3.0)
        line(top, tgt, 0.007, THREAD)
    P("Needles")
    spoke(8, (0, -0.2), 0.95, 1.4, 0.3, 0.025, ICE_W, tilt=0.0, start=0.4)


# ------------------------------------------------------------------ 3 Rime Elk -> Haunted BANNER RAM : a cursed siege ram on wheels with a wrecked knight fused on top
def rime_elk():
    P("Wheels")
    for s in (-1, 1):
        for y in (-0.8, 0.9):
            torus((s * 0.78, y, 0.55), 0.55, 0.09, WOOD_D, normal=(1, 0, 0), n=18)
            torus((s * 0.78, y, 0.55), 0.62, 0.04, TARN, normal=(1, 0, 0), n=18)
            for k in range(6):
                t = TAU * k / 6
                line((s * 0.78, y, 0.55), (s * 0.78, y + math.cos(t) * 0.52, 0.55 + math.sin(t) * 0.52), 0.035, WOOD_F, n=4)
            ball((s * 0.78, y, 0.55), 0.1, TARN, 1)
            for k in range(5):
                t = TAU * k / 5 + 0.2
                crystal((s * 0.85, y + math.cos(t) * 0.55, 0.55 + math.sin(t) * 0.55), (s * 1.0, math.cos(t) * 0.5, math.sin(t) * 0.5), 0.2, 0.035, ICE, sides=4)
    P("Cart")
    block((0, 0.05, 0.72), (1.2, 2.5, 0.18), WOOD_D, taper=0.97)
    block((0, 0.9, 1.0), (1.0, 0.7, 0.4), WOOD_F, taper=0.9)                                                         # rear castle box
    for s in (-1, 1):
        block((s * 0.58, 0.1, 0.95), (0.06, 2.3, 0.3), BLK_L, taper=1.0)                                             # side rails
    P("Ram")
    tube([(0, 1.0, 1.15), (0, -0.3, 1.2), (0, -1.5, 1.22)], [0.2, 0.22, 0.24], WOOD_D, n=8)                          # the beam
    for y in (-0.2, 0.4):
        for s in (-1, 1):
            line((s * 0.2, y, 1.34), (s * 0.45, y, 1.0), 0.02, TARN)                                                  # hanging chains
    for k in range(4):
        torus((0, -1.4 + k * 0.28, 1.22), 0.25, 0.04, TARN, normal=(0, 1, 0), n=12)                                  # iron bands
    ball((0, -1.62, 1.22), (0.3, 0.28, 0.28), BLK, 2)                                                                # iron head
    for s in (-1, 1):                                                                                               # great antlers sweeping forward = the 'elk'
        pts = [(s * 0.22, -1.6, 1.3), (s * 0.5, -1.9, 1.7), (s * 0.7, -2.4, 1.9), (s * 0.5, -2.9, 1.8)]
        tube(pts, [0.07, 0.06, 0.05, 0.03], ICE_S, n=5)
        for k, (t0, ln) in enumerate(((0.35, 0.5), (0.65, 0.45), (0.9, 0.35))):
            b = Vector(pts[0]).lerp(Vector(pts[-1]), t0)
            crystal(b, (s * 0.5, -0.5, 1.0), ln, 0.04, ICE_W, sides=4)
    P("Rider")
    block((0, 0.9, 1.45), (0.5, 0.34, 0.55), BLK, taper=1.15)                                                        # wrecked knight torso fused to the cart
    block((0, 0.73, 1.5), (0.36, 0.05, 0.36), ICE_S, taper=0.9)
    ball((0, 0.9, 1.95), (0.2, 0.19, 0.22), BLK_L, 3)
    block((0, 0.72, 1.95), (0.22, 0.05, 0.1), INK, taper=1.0)
    for s in (-1, 1):
        eye((s * 0.07, 0.69, 1.95), 0.035, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.3)
        ball((s * 0.34, 0.9, 1.7), (0.18, 0.18, 0.13), BLK_L, 2)
        a = [(s * 0.3, 0.88, 1.62), (s * 0.5, 0.6, 1.45), (s * 0.34, 0.2, 1.3)]
        tube(a, [0.07, 0.06, 0.05], BLK_L, n=5)
    crystal((0, 0.92, 2.1), (0, 0.2, 1), 0.5, 0.05, ICE, sides=4)
    P("Banner")
    tube([(0, 1.2, 1.3), (0, 1.25, 2.4), (0, 1.25, 3.2)], [0.03, 0.03, 0.03], WOOD_D, n=5)                          # banner pole
    crystal((0, 1.25, 3.2), (0, 0, 1), 0.3, 0.05, ICE_W, sides=4)
    for i in range(5):
        blade((0.02, 1.28, 3.05 - i * 0.04), (0.3, 1, -0.5 - 0.2 * i), (0, 0, 1), 1.1 + 0.15 * i, 0.2, BANNER if i % 2 else BANNER_D, th=0.012, curl=(0.2, 0.5, -0.1))


# ------------------------------------------------------------------ 4 Rime Wraith -> LOOKING-GLASS : a living cracked mirror whose pale hands reach out with a snowball
def rime_wraith():
    P("Frame")
    ring = [(math.sin(TAU * k / 28) * 0.62, 0.0, 1.55 + math.cos(TAU * k / 28) * 0.98) for k in range(29)]
    tube(ring, [0.07] * 29, BLK, n=6)
    ring2 = [(math.sin(TAU * k / 28) * 0.74, 0.0, 1.55 + math.cos(TAU * k / 28) * 1.08) for k in range(29)]
    tube(ring2, [0.03] * 29, TARN, n=4)
    for k in range(14):                                                                                             # frost spikes growing from the frame
        t = TAU * k / 14 + 0.2
        crystal((math.sin(t) * 0.66, 0.0, 1.55 + math.cos(t) * 1.02), (math.sin(t), 0.1, math.cos(t)), 0.3 + 0.2 * (k % 3), 0.045, ICE if k % 2 else ICE_W, sides=4)
    ball((0, 0.0, 2.62), (0.16, 0.08, 0.1), TARN, 2)
    for s in (-1, 1):
        blade((s * 0.3, 0.02, 2.55), (s * 0.3, 0.1, -1), (1, 0, 0), 1.3, 0.2, PORC, th=0.01, curl=(s * 0.1, 0.1, 0))   # veil draped on the top of the frame
    P("Glass")
    ball((0, 0.0, 1.55), (0.56, 0.025, 0.93), ICE, 3)                                                               # the mirror surface
    ball((0, -0.03, 1.7), (0.17, 0.03, 0.23), PORC, 3)                                                              # a pale face in the glass
    for s in (-1, 1):
        eye((s * 0.07, -0.07, 1.74), 0.05, EYE_ICE, (s * 0.1, -1, 0), glow=True, slant=0.4)
    block((0, -0.07, 1.6), (0.08, 0.01, 0.1), INK, taper=1.0)
    for a_ in (35, -50, 110):                                                                                       # cracks
        t = math.radians(a_)
        blade((0, -0.04, 1.4), (math.sin(t), 0.0, math.cos(t)), (0, 1, 0), 0.8, 0.03, BLK, th=0.01)
    P("Legs")
    for k, (x, y) in enumerate(((-0.45, 0.0), (0.45, 0.0), (0.0, 0.55))):                                           # spindly stand legs
        tube([(x * 0.6, 0.0, 0.62), (x * 1.1, y * 0.5, 0.3), (x * 1.3, y, 0.02)], [0.05, 0.04, 0.03], BLK, n=5)
        crystal((x * 1.3, y, 0.02), (0, 0, 1), 0.18, 0.04, ICE, sides=4)
    block((0, 0.02, 0.62), (0.7, 0.14, 0.12), BLK, taper=0.85)
    P("Hands")
    for s in (-1, 1):
        a = [(s * 0.32, -0.05, 1.3), (s * 0.5, -0.45, 1.25), (s * 0.28, -0.85, 1.35)]
        tube(a, [0.06, 0.055, 0.05], PORC, n=6)                                                                     # long white arms out of the glass
        ball(a[-1], (0.08, 0.1, 0.06), PORC, 2)
        for k in range(4):
            horn((s * 0.28 + (k - 1.5) * 0.03, -0.93, 1.36), (0.0, -1, 0.1 * (k - 1.5)), 0.18, 0.012, PORC, bend=(0, 0, -0.03), segs=3, n=4)
    P("Snowball")
    ball((0, -0.95, 1.45), 0.3, FUR_W, 3, jit=0.05)
    for k in range(6):
        t = TAU * k / 6
        crystal((math.cos(t) * 0.26, -0.95 + math.sin(t) * 0.26 * 0.8, 1.45 + 0.1 * math.cos(k * 2)), (math.cos(t), math.sin(t) * 0.8, 0.3), 0.18, 0.035, ICE, sides=4)


# ------------------------------------------------------------------ 5 Shardback -> WHEEL OF SHARDS : a bound armoured knight on a spiked ice breaking-wheel that rolls over its prey
def shardback():
    nrm = Vector((0.45, 0.89, 0.0)).normalized()
    side = Vector((0.89, -0.45, 0.0)).normalized()
    cz = 1.1
    P("Wheel")
    torus((0, 0, cz), 1.05, 0.12, BLK, normal=nrm, n=32, m=6)
    torus((0, 0, cz), 0.62, 0.05, TARN, normal=nrm, n=24, m=5)
    for k in range(10):
        t = TAU * k / 10
        d = side * math.cos(t) + V(0, 0, 1) * math.sin(t)
        line(V(0, 0, cz) + nrm * 0.0, V(0, 0, cz) + d * 1.02, 0.04, WOOD_D, n=4)
        crystal(V(0, 0, cz) + d * 1.08, d, 0.5 + 0.2 * (k % 2), 0.09, ICE if k % 2 else ICE_W, sides=4)             # shards on the rim
        crystal(V(0, 0, cz) + d * 1.0 + nrm * 0.15, d * 0.4 + nrm, 0.3, 0.05, ICE_S, sides=4)
    ball((0, 0, cz), 0.2, CORE_ICE, 2)
    torus((0, 0, cz), 0.22, 0.04, TARN, normal=nrm, n=14)
    P("Body")                                                                                                       # the strapped armoured knight (head up, spread on the spokes)
    c0 = V(0, 0, cz) - nrm * 0.12
    tube([c0 + V(0, 0, 0.5), c0 + V(0, 0, 0.1), c0 + V(0, 0, -0.35)], [(0.26, 0.2), (0.28, 0.2), (0.2, 0.16)], BLK_L, n=7)
    block(c0 + V(0, 0, 0.18) - nrm * 0.12, (0.4, 0.1, 0.4), ICE_S, yaw=math.radians(26), taper=0.9)
    ball(c0 + V(0, 0, 0.82), (0.19, 0.18, 0.21), BLK, 3)
    for s in (-1, 1):
        e = c0 + V(0, 0, 0.84) - nrm * 0.17 + side * s * 0.07
        eye(e, 0.04, EYE_ICE, (-nrm.x, -nrm.y, 0), glow=True, slant=0.3)
        a = [c0 + side * s * 0.25 + V(0, 0, 0.45), c0 + side * s * 0.55 + V(0, 0, 0.6), c0 + side * s * 0.88 + V(0, 0, 0.8)]
        tube(a, [0.07, 0.06, 0.05], BLK_L, n=5)
        torus(a[-1], 0.07, 0.02, TARN, normal=side, n=8)                                                            # shackles on the spokes
        l = [c0 + side * s * 0.12 + V(0, 0, -0.3), c0 + side * s * 0.35 + V(0, 0, -0.65), c0 + side * s * 0.55 + V(0, 0, -0.95)]
        tube(l, [0.08, 0.07, 0.06], BLK_L, n=5)
        torus(l[-1], 0.07, 0.02, TARN, normal=side, n=8)
    crystal(c0 + V(0, 0, 1.0), (0, 0, 1), 0.4, 0.05, ICE, sides=4)
    for k in range(3):
        crystal(c0 + V(0.0, 0.0, 0.9) + side * (k - 1) * 0.12, side * (k - 1) * 0.6 + V(0, 0, 1), 0.3, 0.035, ICE_W, sides=4)
    P("Chains")
    for k in range(5):
        t = TAU * k / 5 + 0.5
        d = side * math.cos(t) + V(0, 0, 1) * math.sin(t)
        tube([V(0, 0, cz) + d * 1.05, V(0, 0, cz) + d * 1.35 - nrm * 0.1 + V(0, 0, -0.25), V(0, 0, cz) + d * 1.5 + V(0, 0, -0.5)], [0.02, 0.02, 0.02], TARN, n=4)   # trailing chains


# ------------------------------------------------------------------ 6 Glacier Brute -> DROWNED ICE-FISHER : tall stooped figure in frozen oilskins, huge sling-net of ice, hooked pole
def glacier_brute():
    P("Legs")
    for s in (-1, 1):
        pts = [(s * 0.28, 0.1, 1.7), (s * 0.34, 0.2, 0.9), (s * 0.32, 0.0, 0.1)]
        tube(pts, [0.2, 0.17, 0.17], OIL, n=7)                                                                      # wader boots
        ball((s * 0.32, -0.12, 0.12), (0.26, 0.4, 0.14), BLK, 2)
        for k in range(4):
            crystal((s * 0.32 + (k - 1.5) * 0.08, -0.4, 0.14), (0, -1, 0.1), 0.16, 0.025, ICE_W, sides=4)
        torus(Vector(pts[0]).lerp(Vector(pts[2]), 0.45), 0.2, 0.03, TARN, normal=(0, 0.1, 1), n=10)
    P("Body")
    tube([(0, 0.2, 1.7), (0, 0.4, 2.4), (0, 0.15, 3.1)], [(0.46, 0.34), (0.5, 0.36), (0.32, 0.28)], OIL, n=9)     # stooped long coat
    for i in range(12):
        t = TAU * i / 12
        blade((math.cos(t) * 0.46, 0.2 + math.sin(t) * 0.34, 1.75), (math.cos(t) * 0.2, math.sin(t) * 0.2, -1), (-math.sin(t), math.cos(t), 0),
              0.78 - 0.14 * (i % 3), 0.15, OIL_L if i % 2 else BLK_L, th=0.012)
    for k in range(7):                                                                                              # ice crusted on the coat
        crystal((-0.4 + k * 0.13, -0.15, 2.3 + 0.2 * (k % 3)), (0, -0.6, 0.5), 0.3, 0.05, ICE, sides=4)
    torus((0, 0.3, 2.1), 0.5, 0.06, LEATHER, normal=(0, 0, 1), n=18)
    P("Creel")                                                                                                      # basket on the back, full of ice chunks
    lathe([(0.2, 0.0), (0.46, 0.2), (0.52, 0.6), (0.44, 0.9)], WOOD_F, c=(0, 0.82, 2.2), n=10, wave=0.05)
    for k in range(6):
        t = TAU * k / 6
        crystal((0.0 + math.cos(t) * 0.3, 0.82 + math.sin(t) * 0.3, 3.05), (math.cos(t) * 0.4, math.sin(t) * 0.4, 1), 0.45 + 0.1 * (k % 2), 0.09, ICE if k % 2 else ICE_W, sides=4)
    P("Head")
    ball((0, -0.1, 3.4), (0.26, 0.25, 0.3), BLK_L, 3)
    ball((0, -0.3, 3.36), (0.18, 0.1, 0.2), INK, 2)
    for s in (-1, 1):
        eye((s * 0.08, -0.38, 3.4), 0.05, EYE_ICE, (s * 0.2, -1, 0), glow=True, slant=0.35)
    lathe([(0.62, 0.0), (0.4, 0.05), (0.26, 0.14), (0.2, 0.3), (0.05, 0.55)], OIL, c=(0, -0.1, 3.6), n=12)             # wide sou'wester hat, tall crown
    torus((0, -0.1, 3.62), 0.62, 0.04, BLK, normal=(0, 0, 1), n=18)
    for k in range(9):                                                                                              # frozen beard
        blade((-0.2 + k * 0.05, -0.32, 3.2), (0, -0.2, -1), (1, 0, 0), 0.55 - 0.08 * abs(k - 4), 0.045, ICE, th=0.02)
    P("ArmL")                                                                                                       # hooked pole
    a = [(-0.5, 0.1, 2.9), (-0.85, -0.2, 2.45), (-0.8, -0.55, 2.2)]
    tube(a, [0.1, 0.08, 0.07], OIL, n=6)
    ball(a[-1], 0.1, BLK, 2)
    tube([(-0.8, -0.55, 0.0), (-0.8, -0.55, 2.2), (-0.8, -0.55, 3.9)], [0.05, 0.045, 0.04], WOOD_D, n=5)
    tube([(-0.8, -0.55, 3.9), (-0.8, -0.8, 4.1), (-0.8, -0.95, 3.7), (-0.8, -0.8, 3.45)], [0.04, 0.035, 0.03, 0.02], TARN, n=5)   # barbed hook
    crystal((-0.8, -0.8, 3.45), (0, 0.4, 1), 0.2, 0.03, ICE_W, sides=4)
    P("ArmR")                                                                                                       # arm cocked back with the sling-net of ice
    a = [(0.5, 0.1, 2.9), (0.95, 0.2, 3.2), (0.9, -0.15, 3.65)]
    tube(a, [0.1, 0.08, 0.07], OIL, n=6)
    P("Sling")
    ball((0.9, -0.2, 4.0), (0.42, 0.4, 0.4), ICE_S, 2, jit=0.07)
    for k in range(6):
        t = TAU * k / 6
        crystal((0.9 + math.cos(t) * 0.33, -0.2 + math.sin(t) * 0.3, 4.0 + 0.2 * math.sin(k * 2)), (math.cos(t), math.sin(t), 0.5), 0.28, 0.06, ICE, sides=4)
    for k in range(4):                                                                                              # the rope net around the ice
        torus((0.9, -0.2, 4.0), 0.44, 0.015, TARN, normal=(math.cos(k * 0.8), math.sin(k * 0.8), 0.5), n=14)
    line((0.9, -0.15, 3.65), (0.9, -0.2, 3.75), 0.02, TARN)


LINE = [
    (yetling, "Yetling", -4.3, 0.0, -10, "YETLING  /  BELL-RINGER", "Lv46-50  Alpine Village"),
    (frostquill, "Frostquill", 0.1, 0.0, 0, "FROSTQUILL  /  MARIONETTE", "Lv46-50  Alpine Village"),
    (rime_elk, "RimeElk", 4.6, 0.0, 28, "RIME ELK  /  BANNER RAM", "Lv51-55  Frozen Ruins"),
    (rime_wraith, "RimeWraith", -4.3, 7.4, -12, "RIME WRAITH  /  LOOKING-GLASS", "Lv51-55  Frozen Ruins"),
    (shardback, "Shardback", 0.1, 7.4, 0, "SHARDBACK  /  WHEEL OF SHARDS", "Lv56-60  Glacier"),
    (glacier_brute, "GlacierBrute", 4.8, 7.6, -22, "GLACIER BRUTE  /  ICE-FISHER", "Lv56-60  Glacier"),
]

for fn, name, x, y, yaw, lab, sub in LINE:
    start(name, x, y, yaw)
    fn()
CUR["root"] = None

# ------------------------------------------------------------------ stage, labels, lights, camera
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v2")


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


floor_m = M("stageFloor", (0.22, 0.27, 0.36), 0.9)
pad_m = M("stagePad", (0.40, 0.46, 0.57), 0.9)
title_m = M("stageTitle", (0.85, 0.95, 1.0), 0.5, 0, 1.0)
sub_m = M("stageSub", (0.75, 0.85, 0.95), 0.5, 0, 0.7)
flat("STAGE_ground", [(-60, -30, -0.02), (60, -30, -0.02), (60, 40, -0.02), (-60, 40, -0.02)], floor_m)
for fn, name, x, y, yaw, lab, sub in LINE:
    flat("STAGE_pad_" + name, [(x + math.cos(TAU * i / 48) * 1.7, y + math.sin(TAU * i / 48) * 1.7, 0.0) for i in range(48)], pad_m)
    label("STAGE_l_" + name, lab, x, y - 2.1, 0.26, title_m)
    label("STAGE_s_" + name, sub, x, y - 2.62, 0.20, sub_m)

world = sc.world or bpy.data.worlds.new("F4R_World")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.16, 0.20, 0.30, 1)
bg.inputs[1].default_value = 0.7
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
