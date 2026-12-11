"""
Aetherspire Online - Floor 2 boss (Mistfen Marsh, arena "Sunken Maw" = white bone-rib cage, teal mushrooms, rain), FIVE concepts
side by side (user 2026-12-11: "ออกแบบ boss floor2"). Bosses of floors 1-3 keep the Floor 1 damage AREAS for now (front swipe, 90 deg
cone, circle burst round itself, lines, arena wipe with safe circles); only cast speed + damage differ. So every concept must be able to
"perform" those five shapes. Fantasy, not a plain animal (feedback-bosses-fantasy-not-animals); detail level = the Floor 1 round-2 set
(gold trim, cyan glow). Palette = marsh teal + bone white + moss + gold + cyan glow (+ lotus pink accents).
  A  MIRE NAGA QUEEN      - serpent-tailed sea-witch queen: coiled teal tail, coral armour, lotus crown, bone trident, gill fins
  B  FEN LEVIATHAN        - four-legged marsh dragon: long neck, glowing gill frills, lotus pads + reeds growing on its back
  C  LANTERN MAW          - giant angler-toad: huge jaw of bone teeth, glowing lantern lure on a bone stalk, mushroom warts
  D  DROWNED COLOSSUS     - legless shrine guardian rising from a pool: stone + bone arch shoulders, chained fists, lantern core
  E  REED MANTIS EMPRESS  - giant mantis: lotus-blade scythes, glassy teal wings, reed crown, long ringed abdomen
Front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss2_concepts.py", encoding="utf-8").read(), {})
Scene "Boss2Concepts"; renders Boss2Rework/Boss2_ABCDE.png (+ Boss2_<tag>.png close-ups when B2C_CLOSEUPS is set)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B2_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss1_concepts2.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau
OUT2 = os.path.join(REPO, "Assets", "Blender", "Boss2Rework")
os.makedirs(OUT2, exist_ok=True)

PAL.update({
    "m_teal": hexc("2E8C8A"), "m_tealD": hexc("17474D"), "m_tealL": hexc("5FC9B4"), "m_belly": hexc("D9D2A4"),
    "m_bone": hexc("EFE6CC"), "m_boneD": hexc("B8AC88"), "m_glow": hexc("62F0DC"), "m_lure": hexc("FFE27A"),
    "m_moss": hexc("6E9A52"), "m_mossD": hexc("3F6136"), "m_mud": hexc("4A3A2A"), "m_lotus": hexc("F28FB0"),
    "m_lotusL": hexc("FFD6E4"), "m_water": hexc("2F6F78"), "m_stone": hexc("6F7A72"), "m_stoneD": hexc("3E4743"),
    "m_wing": hexc("8FE8D0"), "m_coral": hexc("E8735A"), "m_violet": hexc("9A7BFF"), "m_reed": hexc("9CA65A"),
})
GLOW.update({"m_glow", "m_lure", "m_violet"})


# ---------------------------------------------------------------- shared marsh pieces
def lotus(acc, c, s=1.0, col="m_lotus", core="m_lure"):
    c = V(c)
    for k in range(8):
        a = k * TAU / 8
        d = V((math.cos(a), math.sin(a), 0.9 if k % 2 else 0.5))
        leaf(acc, col if k % 2 else "m_lotusL", c, d, 0.55 * s, 0.3 * s)
    rock(acc, core, c + P(0, 0, 0.08 * s), 0.12 * s, seed=2, jit=0.0)


def lilypad(acc, c, r):
    spun_at(acc, "m_moss", c[0], c[1], [(r, 0.0), (r, 0.04), (0.0, 0.04)], segs=12, z=c[2])


def reeds(acc, rng, c, n, h):
    for _ in range(n):
        x, y = c[0] + rng.uniform(-0.4, 0.4), c[1] + rng.uniform(-0.4, 0.4)
        hh = h * rng.uniform(0.6, 1.1)
        spike(acc, "m_reed", (x, y, c[2]), (x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.2, 0.2), c[2] + hh), 0.03, 4)
        if rng.random() < 0.5:
            rock(acc, "m_mud", (x, y, c[2] + hh * 0.8), 0.06, (1, 1, 2.6), seed=1, jit=0.0)


def mushroom(acc, c, s, cap="m_tealL"):
    spun_at(acc, "m_bone", c[0], c[1], [(0.12 * s, 0.0), (0.09 * s, 0.6 * s), (0.0, 0.6 * s)], segs=7, z=c[2])
    spun_at(acc, cap, c[0], c[1], [(0.42 * s, 0.55 * s), (0.3 * s, 0.75 * s), (0.0, 0.82 * s)], segs=9, z=c[2])


def dais2(acc, rng):
    """flooded stone disc: water ring, lily pads, reeds, bone ribs at the back (the arena's cage)"""
    spun_at(acc, "m_stoneD", 0, 0, [(4.8, -0.5), (4.6, 0.0), (0.0, 0.0)], segs=14)
    spun_at(acc, "m_water", 0, 0, [(4.5, 0.01), (4.5, 0.03), (3.4, 0.03), (3.4, 0.01)], segs=24)
    ring(acc, "m_glow", (0, 0, 0.05), 2.6, 0.035, 30, math.pi / 2)
    for k in range(9):
        a = rng.uniform(0, TAU)
        lilypad(acc, (math.cos(a) * 3.95, math.sin(a) * 3.95, 0.035), rng.uniform(0.2, 0.38))
    for k in range(7):
        a = math.pi * (0.15 + 0.7 * k / 6)
        x, y = math.cos(a) * 4.5, math.sin(a) * 4.5
        h = rng.uniform(2.4, 3.6)
        limb(acc, "m_bone", [P(x, y, -0.2), P(x * 1.02, y * 1.02, h * 0.6), P(x * 0.9, y * 0.9, h)], [0.2, 0.16, 0.05], 6)
        ring(acc, "m_moss", P(x * 1.01, y * 1.01, h * 0.35), 0.21, 0.07, 8, math.pi / 2)
    for k in range(5):
        a = rng.uniform(0.2, math.pi - 0.2)
        reeds(acc, rng, (math.cos(a) * 4.2, math.sin(a) * 4.2, 0.0), 5, 1.2)
    for k in range(4):
        a = rng.uniform(0.3, math.pi - 0.3)
        mushroom(acc, (math.cos(a) * 3.7, math.sin(a) * 3.7, 0.0), rng.uniform(0.7, 1.2))


def fin(acc, col, base, d, L, w, up=V((0, 0, 1))):
    """webbed fin: a fan of 3 thin plates with bone rays"""
    base, d = V(base), V(d).normalized()
    side = d.cross(up).normalized()
    for k, t in enumerate((-0.5, 0.0, 0.5)):
        dd = (d + side * t * 0.6 + up * 0.25 * (1 - abs(t))).normalized()
        leaf(acc, col, base, dd, L * (1 - abs(t) * 0.25), w, up=up)
        limb(acc, "m_bone", [base, base + dd * L * 0.95], [0.03, 0.008], 4)


def segment_tail(acc, col, pts, r0, r1, ring_col=None):
    n = len(pts)
    radii = [r0 + (r1 - r0) * i / (n - 1) for i in range(n)]
    limb(acc, col, pts, radii, 8)
    if ring_col:
        for i in range(1, n - 1, 2):
            ring(acc, ring_col, pts[i], radii[i] * 1.04, radii[i] * 0.18, 10, math.pi / 2)


# ---------------------------------------------------------------- A  MIRE NAGA QUEEN
def naga(acc, rng):
    # coiled tail: a spiral on the dais rising into the waist
    pts = []
    for i in range(15):
        t = i / 14
        a = -math.pi / 2 + t * TAU * 1.25
        r = 2.4 - 1.9 * t
        pts.append(P(math.cos(a) * r, 0.6 + math.sin(a) * r, 0.35 + t * 1.6))
    pts.append(P(0, 0.2, 2.6))
    pts.append(P(0, 0.0, 3.3))
    segment_tail(acc, "m_teal", pts[::-1], 0.55, 0.12, ring_col="m_belly")
    for i in range(0, 14, 2):
        fin(acc, "m_tealL", pts[i] + P(0, 0, 0.3), P(0, 0, 1), 0.5, 0.2, up=V((1, 0, 0)))
    W = P(0, 0.0, 3.3)
    rock(acc, "m_teal", W + P(0, 0, 0.6), 0.6, (1.0, 0.75, 1.1), seed=3)                     # torso
    rock(acc, "m_coral", W + P(0, -0.35, 0.9), 0.42, (1.3, 0.5, 0.9), sub=2, jit=0.04, seed=4)  # coral breastplate
    ring(acc, "n_gold", W + P(0, 0, 0.15), 0.55, 0.07, 18, math.pi / 2)
    for sx in (-1, 1):
        rock(acc, "m_coral", W + P(sx * 0.7, 0, 1.3), 0.3, (1.2, 1.0, 0.8), seed=5 + sx)           # pauldrons
        spike(acc, "m_bone", W + P(sx * 0.85, 0, 1.45), W + P(sx * 1.4, 0.2, 2.0), 0.08)
    H = W + P(0, -0.05, 1.85)
    rock(acc, "m_tealL", H, 0.36, (0.9, 0.95, 1.15), seed=6)
    eyes(acc, H + P(0, -0.33, 0.05), 0.13, 0.06, "m_glow")
    for sx in (-1, 1):
        fin(acc, "m_tealL", H + P(sx * 0.3, 0, 0.05), P(sx, 0.3, 0.3), 0.7, 0.28, up=V((0, -1, 0)))
    for k in range(5):                                                                        # lotus crown
        a = math.pi / 2 + (k - 2) * 0.45
        spike(acc, "n_gold", H + P(math.cos(a) * 0.25, -math.sin(a) * 0.1, 0.3), H + P(math.cos(a) * 0.4, -math.sin(a) * 0.12, 0.9 - abs(k - 2) * 0.15), 0.06)
    lotus(acc, H + P(0, -0.15, 0.45), 0.55)
    for k in range(6):                                                                        # kelp hair
        a = math.pi * (0.1 + 0.8 * k / 5)
        p0 = H + P(math.cos(a) * 0.3, 0.2, 0.1)
        limb(acc, "m_mossD", [p0, p0 + P(math.cos(a) * 0.3, 0.4, -0.6), p0 + P(math.cos(a) * 0.4, 0.6, -1.4)], [0.08, 0.06, 0.02], 5)
    # arms: right holds the bone trident, left casts (glow orb)
    sh = W + P(0.75, 0, 1.25)
    limb(acc, "m_teal", [sh, sh + P(0.35, -0.3, -0.5), sh + P(0.55, -0.7, -0.2)], [0.15, 0.12, 0.1], 6)
    g = sh + P(0.55, -0.75, -0.2)
    limb(acc, "m_bone", [g + P(0, 0.6, -2.4), g, g + P(0, -0.25, 1.6)], [0.06, 0.06, 0.05], 6)
    for dx in (-0.3, 0.0, 0.3):
        spike(acc, "n_gold", g + P(dx * 0.5, -0.25, 1.55), g + P(dx, -0.3, 2.3 - abs(dx)), 0.06)
    ring(acc, "n_gold", g + P(0, -0.25, 1.55), 0.18, 0.05, 12, 0.0)
    sl = W + P(-0.75, 0, 1.25)
    limb(acc, "m_teal", [sl, sl + P(-0.4, -0.4, -0.3), sl + P(-0.6, -0.8, 0.1)], [0.15, 0.12, 0.1], 6)
    rock(acc, "m_glow", sl + P(-0.65, -1.0, 0.3), 0.25, seed=2, jit=0.0)
    ring(acc, "m_glow", sl + P(-0.65, -1.0, 0.3), 0.42, 0.025, 20, 0.4)


# ---------------------------------------------------------------- B  FEN LEVIATHAN
def leviathan(acc, rng):
    rock(acc, "m_teal", (0, 0.6, 2.0), 1.7, (0.95, 1.7, 0.75), sub=2, jit=0.05, seed=2)          # body
    rock(acc, "m_belly", (0, 0.6, 1.45), 1.4, (0.8, 1.5, 0.45), seed=3)
    for sx in (-1, 1):                                                                        # legs
        for y, back in ((-1.4, False), (2.4, True)):
            pts = [P(sx * 1.1, y, 1.9), P(sx * 2.0, y + (0.3 if back else -0.2), 1.3), P(sx * 2.1, y - 0.2, 0.15)]
            limb(acc, "m_teal", pts, [0.5, 0.38, 0.28], 7)
            ring(acc, "n_gold", pts[1], 0.4, 0.06, 10, 0.0)
            claw(acc, pts[2] + P(0, -0.25, 0.05), P(0, -1, 0), 3, "m_bone", 0.4, 0.25)
    neck = [P(0, -1.4, 2.6), P(0, -2.6, 3.5), P(0, -3.7, 4.4), P(0, -4.6, 4.7)]
    segment_tail(acc, "m_teal", neck, 0.75, 0.42, ring_col="m_belly")
    H = P(0, -5.2, 4.6)
    rock(acc, "m_teal", H, 0.6, (0.8, 1.4, 0.6), sub=2, jit=0.05, seed=4)
    rock(acc, "m_tealD", H + P(0, -0.55, -0.32), 0.42, (0.7, 1.3, 0.35), seed=5)                 # jaw
    for k in range(6):
        for sx in (-1, 1):
            spike(acc, "m_bone", H + P(sx * 0.32, -0.3 - k * 0.14, -0.22), H + P(sx * 0.34, -0.3 - k * 0.14, -0.45), 0.04, 4)
    eyes(acc, H + P(0, -0.35, 0.28), 0.36, 0.09, "m_glow")
    for sx in (-1, 1):                                                                        # glowing gill frills + horns
        fin(acc, "m_glow", H + P(sx * 0.45, 0.35, 0.1), P(sx, 0.5, 0.3), 1.2, 0.4, up=V((0, -1, 0.3)))
        fin(acc, "m_tealL", neck[1] + P(sx * 0.55, 0, 0.1), P(sx, 0.3, 0.4), 1.0, 0.35, up=V((0, -1, 0)))
        limb(acc, "m_bone", [H + P(sx * 0.3, 0.3, 0.45), H + P(sx * 0.6, 0.9, 1.0), H + P(sx * 0.55, 1.5, 1.2)], [0.1, 0.07, 0.01], 5)
    for i, p in enumerate(neck[:-1]):                                                         # spine plates
        spike(acc, "m_bone", p + P(0, 0, 0.6), p + P(0, 0.3, 1.25), 0.15)
    tail = [P(0, 2.6, 2.0), P(0, 3.9, 1.5), P(0.6, 5.0, 0.9), P(1.6, 5.7, 0.55), P(2.6, 5.9, 0.4)]
    segment_tail(acc, "m_teal", tail, 0.7, 0.1)
    fin(acc, "m_tealL", tail[-1], P(1, 0.2, 0.2), 1.0, 0.5, up=V((0, 0, 1)))
    # the marsh grows on its back: moss, lily pads, lotus, reeds, little mushrooms
    rock(acc, "m_moss", (0, 0.8, 3.05), 1.2, (1.0, 1.6, 0.25), seed=6)
    for (x, y) in ((-0.5, -0.2), (0.6, 0.5), (-0.3, 1.5), (0.4, 2.2)):
        lilypad(acc, (x, y, 3.2), 0.35)
    lotus(acc, (0.6, 0.5, 3.3), 0.8)
    lotus(acc, (-0.3, 1.5, 3.3), 0.6)
    reeds(acc, rng, (-0.6, 0.6, 3.1), 6, 1.4)
    reeds(acc, rng, (0.5, 1.8, 3.1), 5, 1.1)
    mushroom(acc, (0.2, -0.4, 3.1), 0.7)
    for k in range(5):
        spike(acc, "m_bone", P(0, -0.9 + k * 0.8, 3.15), P(0, -0.7 + k * 0.8, 3.85 - k * 0.08), 0.18)


# ---------------------------------------------------------------- C  LANTERN MAW
def lantern_maw(acc, rng):
    B = P(0, 0.3, 2.0)
    rock(acc, "m_tealD", B, 2.1, (1.15, 1.0, 0.8), sub=2, jit=0.06, seed=2)                      # round body
    rock(acc, "m_belly", B + P(0, -0.7, -0.5), 1.6, (1.1, 0.7, 0.55), seed=3)
    # huge underbite jaw + bone teeth
    J = B + P(0, -1.6, -0.7)
    rock(acc, "m_teal", J, 1.25, (1.55, 0.75, 0.5), sub=2, jit=0.04, seed=4)
    for k in range(9):
        x = -1.5 + k * 0.375
        spike(acc, "m_bone", J + P(x, -0.55 + abs(x) * 0.25, 0.35), J + P(x * 1.02, -0.62 + abs(x) * 0.25, 1.05 - abs(x) * 0.18), 0.12)
    for k in range(7):
        x = -1.2 + k * 0.4
        spike(acc, "m_bone", B + P(x, -1.75 + abs(x) * 0.25, 0.1), B + P(x, -1.8 + abs(x) * 0.25, -0.45), 0.09)
    rock(acc, "m_glow", B + P(0, -1.2, -0.35), 0.9, (1.4, 0.4, 0.3), seed=1, jit=0.0)          # glow in the throat
    for sx in (-1, 1):
        rock(acc, "m_tealL", B + P(sx * 1.05, -1.1, 1.25), 0.38, (1, 1, 0.8), seed=5)
        eyes(acc, B + P(sx * 1.05, -1.42, 1.3), 0.0, 0.17, "m_lure")
        # squat frog legs
        pts = [P(sx * 1.7, -0.6, 1.5), P(sx * 2.6, -1.0, 0.9), P(sx * 2.5, -1.5, 0.12)]
        limb(acc, "m_tealD", pts, [0.45, 0.35, 0.25], 7)
        claw(acc, pts[2] + P(0, -0.2, 0.0), P(0, -1, 0), 3, "m_bone", 0.45, 0.32)
        pts = [P(sx * 1.6, 1.4, 1.4), P(sx * 2.8, 1.6, 1.6), P(sx * 2.6, 0.9, 0.15)]
        limb(acc, "m_tealD", pts, [0.65, 0.45, 0.28], 7)
        fin(acc, "m_tealL", B + P(sx * 1.9, 0.4, 0.8), P(sx, 0.3, 0.0), 1.0, 0.4, up=V((0, 0, 1)))
    # mushroom warts + moss on the back
    for k in range(9):
        a = rng.uniform(0, TAU)
        p = B + P(math.cos(a) * 1.2, 0.6 + math.sin(a) * 0.9, 1.35)
        mushroom(acc, p, rng.uniform(0.45, 0.85), cap=("m_tealL", "m_violet", "m_lotus")[k % 3])
    rock(acc, "m_moss", B + P(0, 0.7, 1.45), 1.1, (1.1, 1.0, 0.25), seed=6)
    # the lure: a bone rod from the forehead arcing forward, cage + lantern orb
    rod = [B + P(0, -0.6, 1.5), B + P(0, -0.1, 3.4), B + P(0, -1.6, 4.4), B + P(0, -2.9, 3.9), B + P(0, -3.3, 3.2)]
    limb(acc, "m_bone", rod, [0.16, 0.12, 0.09, 0.06, 0.04], 6)
    L = B + P(0, -3.3, 2.85)
    rock(acc, "m_lure", L, 0.38, seed=2, jit=0.0)
    for k in range(4):
        a = k * TAU / 4
        limb(acc, "n_gold", [L + P(0, 0, 0.45), L + P(math.cos(a) * 0.42, math.sin(a) * 0.42, 0), L + P(0, 0, -0.45)], [0.03, 0.03, 0.03], 4)
    ring(acc, "n_gold", L + P(0, 0, 0.45), 0.12, 0.04, 8, math.pi / 2)


# ---------------------------------------------------------------- D  DROWNED COLOSSUS
def colossus(acc, rng):
    spun_at(acc, "m_water", 0, 0.3, [(2.2, 0.04), (2.2, 0.08), (0.0, 0.08)], segs=18)           # its own pool
    ring(acc, "m_glow", (0, 0.3, 0.1), 2.3, 0.05, 30, math.pi / 2)
    # tapering stone trunk rising out of the water (no legs)
    for i, (z, r) in enumerate(((0.3, 1.0), (1.2, 1.15), (2.2, 1.35), (3.3, 1.6))):
        rock(acc, ("m_stoneD", "m_stone")[i % 2], (0, 0.3, z), r, (1.0, 0.8, 0.55), sub=1, jit=0.08, seed=10 + i)
    C = P(0, 0.2, 4.4)
    rock(acc, "m_stone", C, 1.6, (1.25, 0.85, 0.9), sub=2, jit=0.06, seed=3)                     # chest
    rock(acc, "m_glow", C + P(0, -1.1, 0.0), 0.45, seed=2, jit=0.0)                              # lantern core
    ring(acc, "n_gold", C + P(0, -1.12, 0.0), 0.6, 0.08, 18, 0.0)
    for k in range(6):
        a = k * TAU / 6
        spike(acc, "n_gold", C + P(math.cos(a) * 0.62, -1.15, math.sin(a) * 0.62), C + P(math.cos(a) * 0.9, -1.2, math.sin(a) * 0.9), 0.06, 4)
    for sx in (-1, 1):
        crack(acc, [C + P(sx * 0.4, -1.0, 0.5), C + P(sx * 0.9, -0.9, 1.0), C + P(sx * 1.5, -0.6, 1.1)], 0.05, "m_glow")
        # bone arch over each shoulder (the cage motif)
        S = C + P(sx * 1.9, 0, 0.8)
        rock(acc, "m_stoneD", S, 0.85, (1.0, 1.0, 0.8), sub=1, jit=0.06, seed=5 + sx)
        limb(acc, "m_bone", [S + P(sx * -0.3, -0.5, 0.4), S + P(sx * 0.4, -0.2, 1.9), S + P(sx * 0.9, 0.4, 2.3), S + P(sx * 1.1, 0.9, 1.6)], [0.16, 0.13, 0.1, 0.03], 6)
        limb(acc, "m_bone", [S + P(sx * -0.2, 0.4, 0.4), S + P(sx * 0.3, 0.6, 1.5), S + P(sx * 0.6, 1.0, 1.7)], [0.12, 0.09, 0.02], 6)
        # arms + huge chained fists resting on the water
        pts = [S, S + P(sx * 0.7, -0.6, -1.4), S + P(sx * 0.5, -1.4, -3.4)]
        limb(acc, "m_stone", pts, [0.6, 0.5, 0.45], 7)
        F = S + P(sx * 0.5, -1.6, -3.9)
        rock(acc, "m_stoneD", F, 0.85, (1.1, 1.2, 0.9), sub=1, jit=0.07, seed=8 + sx)
        ring(acc, "n_gold", pts[1].lerp(pts[2], 0.6), 0.52, 0.08, 14, 0.3)
        for k in range(6):                                                                    # hanging chain
            ring(acc, "m_boneD", F + P(sx * 0.6, 0.3, 0.3 - k * 0.3) if False else pts[2] + P(sx * 0.55, 0.2, 0.2 - k * 0.32), 0.12, 0.035, 8, (k % 2) * math.pi / 2)
        rock(acc, "m_moss", S + P(0, 0, 0.6), 0.75, (1.0, 1.0, 0.3), seed=4)
    # head: small stone mask under a mossy hood, eye slit
    Hd = C + P(0, -0.3, 1.75)
    rock(acc, "m_stoneD", Hd, 0.55, (1.0, 0.9, 1.1), sub=1, jit=0.04, seed=6)
    box(acc, "m_glow", (Hd[0], Hd[1] - 0.48, Hd[2] + 0.05), (0.55, 0.06, 0.09))
    rock(acc, "m_moss", Hd + P(0, 0.1, 0.4), 0.62, (1.1, 1.0, 0.55), seed=7)
    for k in range(7):                                                                        # moss strands
        x = -0.6 + k * 0.2
        limb(acc, "m_mossD", [Hd + P(x, -0.35, 0.3), Hd + P(x * 1.1, -0.45, -0.4), Hd + P(x * 1.1, -0.4, -1.0)], [0.05, 0.035, 0.01], 4)
    for k in range(3):
        spike(acc, "m_bone", C + P(-0.8 + k * 0.8, 0.9, 1.0), C + P(-0.9 + k * 0.9, 1.5, 2.2 - abs(k - 1) * 0.4), 0.14)
    lotus(acc, C + P(0.7, -0.9, 1.25), 0.5)
    mushroom(acc, C + P(-1.0, -0.4, 1.0), 0.6)


# ---------------------------------------------------------------- E  REED MANTIS EMPRESS
def mantis(acc, rng):
    # long ringed abdomen behind, thorax rising, head high
    ab = [P(0, 0.4, 2.0), P(0, 1.6, 2.1), P(0, 2.8, 1.9), P(0, 3.8, 1.4), P(0, 4.4, 0.9)]
    segment_tail(acc, "m_teal", ab, 0.95, 0.35, ring_col="m_moss")
    T = [P(0, 0.4, 2.1), P(0, -0.3, 2.9), P(0, -0.7, 4.0)]
    limb(acc, "m_tealD", T, [0.55, 0.45, 0.35], 7)
    ring(acc, "n_gold", T[1], 0.47, 0.07, 12, 0.6)
    H = P(0, -0.95, 4.55)
    rock(acc, "m_teal", H, 0.45, (1.4, 0.8, 0.9), sub=2, jit=0.03, seed=3)                       # triangular head
    rock(acc, "m_tealD", H + P(0, -0.35, -0.35), 0.22, (0.8, 0.8, 1.0), seed=4)
    for sx in (-1, 1):
        rock(acc, "m_glow", H + P(sx * 0.55, -0.12, 0.1), 0.22, (0.9, 0.8, 1.1), seed=1, jit=0.0)  # big compound eyes
        limb(acc, "m_reed", [H + P(sx * 0.15, -0.2, 0.35), H + P(sx * 0.5, -0.9, 1.1), H + P(sx * 0.9, -1.3, 1.3)], [0.03, 0.02, 0.008], 4)
    for k in range(5):                                                                        # reed crown
        a = math.pi / 2 + (k - 2) * 0.4
        spike(acc, "n_gold", H + P(math.cos(a) * 0.3, 0.05, 0.3), H + P(math.cos(a) * 0.45, 0.1, 1.0 - abs(k - 2) * 0.18), 0.05)
    lotus(acc, H + P(0, 0.1, 0.45), 0.45)
    # raptorial arms: bone-white with lotus-blade scythes, raised
    for sx in (-1, 1):
        s = T[1] + P(sx * 0.35, -0.2, 0.4)
        e = s + P(sx * 0.7, -1.2, 1.0)
        w = e + P(sx * 0.2, -0.6, -1.0)
        limb(acc, "m_bone", [s, e], [0.2, 0.16], 6)
        limb(acc, "m_bone", [e, w], [0.15, 0.1], 6)
        for k in range(4):
            a = e.lerp(w, 0.2 + k * 0.2)
            spike(acc, "m_coral", a, a + P(sx * 0.1, 0.18, -0.12), 0.05, 4)
        blade(acc, "m_tealL", "m_glow", w, w + P(sx * 0.25, -0.5, -1.7), 0.55, 0.14)
        lotus(acc, w + P(0, 0, 0.1), 0.35)
    # four walking legs, thin, knees high
    for sx in (-1, 1):
        for y in (0.3, 1.3):
            pts = [P(sx * 0.4, y, 2.0), P(sx * 1.8, y - 0.3, 2.8), P(sx * 2.4, y - 0.1, 0.12)]
            limb(acc, "m_tealD", pts, [0.16, 0.12, 0.07], 5)
            ring(acc, "n_gold", pts[1], 0.15, 0.04, 8, 0.0)
    # glassy wings, half open
    for sx in (-1, 1):
        for k, (L, w, lift) in enumerate(((3.6, 1.2, 0.35), (3.0, 1.0, 0.2))):
            base = P(sx * 0.3, 0.3 + k * 0.4, 2.7)
            leaf(acc, "m_wing", base, V((sx * 0.75, 1.0, lift)), L, w, up=V((0, 0, 1)), depth=0.02)
            limb(acc, "m_glow", [base, base + V((sx * 0.75, 1.0, lift)).normalized() * L], [0.025, 0.01], 4)


# ---------------------------------------------------------------- scene
BOSSES = (("A", naga), ("B", leviathan), ("C", lantern_maw), ("D", colossus), ("E", mantis))
STEP2 = 15.0


def build():
    scn = bpy.data.scenes.get("Boss2Concepts") or bpy.data.scenes.new("Boss2Concepts")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES):
        rng = random.Random(41)
        acc = Acc("b2c" + tag)
        dais2(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B2C{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B2C{tag}_{col}", me)
            ob.location.x = i * STEP2
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B2C_World") or bpy.data.worlds.new("B2C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.56, 0.6, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (1.0, 0.97, 0.9), (52, 0, -38)), ("rim", 4.0, (0.55, 1.0, 0.9), (68, 0, 145)),
                                      ("fill", 2.2, (0.8, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B2C_" + name, bpy.data.lights.new("B2C_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B2C_Cam", bpy.data.cameras.new("B2C_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run(closeups=False):
    scn, cam = build()
    scn.render.resolution_x, scn.render.resolution_y = 2400, 800
    aim(cam, V((STEP2 * 2, 0, 3.2)), V((0, -58, 7.0)), 50)
    scn.render.filepath = os.path.join(OUT2, "Boss2_ABCDE.png")
    bpy.ops.render.render(write_still=True)
    if closeups:
        scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
        for i, (tag, _) in enumerate(BOSSES):
            aim(cam, V((i * STEP2, -0.3, 2.9)), V((-6.0, -15.5, 3.6)), 50)
            scn.render.filepath = os.path.join(OUT2, f"Boss2_{tag}.png")
            bpy.ops.render.render(write_still=True)
    print("rendered boss2 concepts")


if not globals().get("B2C_HELPERS_ONLY"):
    run(bool(globals().get("B2C_CLOSEUPS")))
