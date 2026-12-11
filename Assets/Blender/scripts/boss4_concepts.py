"""
Aetherspire Online - Floor 4 boss (Frostveil Peaks, arena "Moon Summit Altar" = mountain-top ring of peaks, crescent ice moon,
prayer flags, snow forest; the floor's lore = a ruined frozen kingdom, "Throne of Ice" statue in the camp). FIVE concepts side by side
(user 2026-12-11: "boss ตัวต่อไป"). Replaces the planned sabertooth "Rimefang": bosses are fantasy beings, not animals
(feedback-bosses-fantasy-not-animals). Floor 4 = first Place B boss: new shapes allowed, CRYSTALS to break (design-boss-mechanics-ledger).
Palette: glacier ice, deep navy, snow white, moon silver, pale cyan glow + one cold aurora violet accent; no skulls.
  A  RIME MONARCH        - the frozen kingdom's last king: tall robed ice monarch, floating shard crown, frost-chain mantle, moon sceptre
  B  GLACIER WARDEN      - hulking golem of glacier blocks, aurora heart in the chest, two ice-pillar fists, snow-capped shoulders
  C  MOONVEIL SNOW WITCH - veiled sorceress floating on a crescent of ice, shard halo, long trailing veil, moon-lantern staff
  D  SHARDBLADE RONIN    - tall slim ice swordsman, horned frost mask, six floating ice katanas fanned behind, long scarf
  E  AVALANCHE JOTUN     - hunched frost giant, icicle beard, rune tattoos, boulder-and-ice hammer, fur mantle
Front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss4_concepts.py", encoding="utf-8").read(), {})
Scene "Boss4Concepts"; renders Boss4Rework/Boss4_ABCDE.png (+ Boss4_<tag>.png close-ups when B4C_CLOSEUPS is set)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B3C_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss3_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau
OUT4 = os.path.join(REPO, "Assets", "Blender", "Boss4Rework")
os.makedirs(OUT4, exist_ok=True)

PAL.update({
    "f_ice": hexc("A9DDF2"), "f_iceD": hexc("5E9FC6"), "f_iceL": hexc("DDF4FC"), "f_navy": hexc("1E2A4F"), "f_navyL": hexc("34477A"),
    "f_snow": hexc("F4F8FB"), "f_silver": hexc("C9D3DE"), "f_silverD": hexc("8C99AA"), "f_glow": hexc("8FF4FF"), "f_glowW": hexc("E6FDFF"),
    "f_aurora": hexc("B07CFF"), "f_fur": hexc("E9E4DA"), "f_furD": hexc("A79F92"), "f_skin": hexc("8FB3C9"), "f_stone": hexc("6E7C8C"),
    "f_stoneD": hexc("465161"), "f_rune": hexc("7FE9FF"),
})
GLOW.update({"f_glow", "f_glowW", "f_aurora", "f_rune"})


# ---------------------------------------------------------------- shared frost pieces
def icicle(acc, c, L, r=0.08, col="f_iceL"):
    spike(acc, col, V(c), V(c) + P(0, 0, -L), r, 4)


def crystal(acc, c, h, r, col="f_ice", lean=(0, 0)):
    c = V(c)
    spike(acc, col, c, c + P(lean[0], lean[1], h), r, 5)
    spike(acc, col, c + P(lean[0] * 0.02, lean[1] * 0.02, 0.02), c + P(0, 0, -h * 0.25), r, 5)


def dais4(acc, rng):
    """snowy moon-altar disc with an inlaid crescent, a ring of ice peaks and prayer-flag posts behind"""
    spun_at(acc, "f_stoneD", 0, 0, [(4.8, -0.5), (4.6, 0.0), (0.0, 0.0)], segs=16)
    spun_at(acc, "f_snow", 0, 0, [(4.5, 0.0), (4.5, 0.02), (0.0, 0.02)], segs=24)
    ring(acc, "f_iceD", (0, 0, 0.03), 3.6, 0.07, 32, math.pi / 2)
    ring(acc, "f_glow", (0, 0, 0.035), 1.1, 0.04, 20, math.pi / 2)
    for k in range(8):
        a = k * TAU / 8
        limb(acc, "f_silver", [P(math.cos(a) * 1.5, math.sin(a) * 1.5, 0.03), P(math.cos(a) * 2.6, math.sin(a) * 2.6, 0.03)], [0.04, 0.04], 4)
    for k in range(7):
        a = math.pi * (0.1 + 0.8 * k / 6)
        x, y = math.cos(a) * 4.3, math.sin(a) * 4.3
        crystal(acc, P(x, y, 0), rng.uniform(1.6, 3.6), rng.uniform(0.35, 0.6), ("f_ice", "f_iceD", "f_iceL")[k % 3],
                lean=(math.cos(a) * 0.3, math.sin(a) * 0.3))
    for sx in (-1, 1):                                                   # prayer-flag posts
        p0 = P(sx * 3.6, 2.6, 0)
        limb(acc, "f_stoneD", [p0, p0 + P(0, 0, 3.0)], [0.06, 0.05], 5)
    for k in range(9):
        u = k / 8
        x = -3.6 + 7.2 * u
        z = 2.9 - math.sin(u * math.pi) * 0.5
        plate(acc, ("f_navyL", "f_snow", "f_aurora")[k % 3], [P(x - 0.25, 2.6, z), P(x + 0.25, 2.6, z), P(x + 0.2, 2.6, z - 0.5), P(x - 0.2, 2.6, z - 0.5)], 0.02)


# ---------------------------------------------------------------- A  RIME MONARCH
def monarch(acc, rng):
    # long navy robe with silver hem + ice-plated panels, floating a little (the robe ends in icicles)
    spun_at(acc, "f_navy", 0, 0.1, [(1.25, 0.35), (1.0, 1.2), (0.7, 2.8), (0.62, 3.4), (0.0, 3.4)], segs=14)
    ring(acc, "f_silver", P(0, 0.1, 0.4), 1.24, 0.06, 22, math.pi / 2)
    for k in range(10):
        a = k * TAU / 10
        icicle(acc, P(math.cos(a) * 1.1, 0.1 + math.sin(a) * 1.1, 0.4), 0.35 + (k % 3) * 0.12, 0.09)
    for k in range(3):
        x = -0.4 + k * 0.4
        plate(acc, ("f_ice", "f_silver", "f_ice")[k], [P(x - 0.13, -0.66, 2.7), P(x + 0.13, -0.66, 2.7), P(x + 0.2, -1.12, 0.6), P(x - 0.2, -1.12, 0.6)], 0.05)
    T = P(0, 0.1, 3.9)
    rock(acc, "f_silver", T, 0.75, (1.2, 0.8, 0.95), sub=2, jit=0.03, seed=3)          # breastplate
    rock(acc, "f_glow", T + P(0, -0.62, 0.15), 0.16, seed=1, jit=0.0)
    for sx in (-1, 1):                                                                 # frost-chain mantle on the shoulders
        rock(acc, "f_ice", T + P(sx * 0.9, 0.05, 0.5), 0.42, (1.2, 1.0, 0.75), sub=1, jit=0.05, seed=6)
        for k in range(4):
            spike(acc, "f_iceL", T + P(sx * (0.7 + k * 0.12), 0.05, 0.75), T + P(sx * (0.9 + k * 0.2), 0.1, 1.35 + k * 0.08), 0.09, 4)
        pts = [T + P(sx * 0.75, -0.3, 0.4) + P(sx * 0.05 * i, -0.05 * math.sin(i), -0.25 * i) for i in range(6)]
        for i in range(len(pts) - 1):
            ring(acc, "f_silverD", pts[i], 0.08, 0.025, 8, 0.6 if i % 2 else 2.2)
    # cape
    plate(acc, "f_navyL", [T + P(-0.85, 0.5, 0.5), T + P(0.85, 0.5, 0.5), T + P(1.4, 1.6, -3.4), T + P(-1.4, 1.6, -3.4)], 0.06)
    # head: pale blue face with a cold glow, long frost beard
    H = T + P(0, -0.05, 1.25)
    rock(acc, "f_skin", H, 0.36, (0.9, 0.9, 1.1), sub=2, jit=0.02, seed=4)
    eyes(acc, H + P(0, -0.32, 0.06), 0.12, 0.05, "f_glow")
    limb(acc, "f_iceL", [H + P(0, -0.28, -0.22), H + P(0, -0.35, -0.75), H + P(0, -0.25, -1.2)], [0.18, 0.12, 0.02], 6)
    # floating shard crown (detached ring of spikes above the head)
    C = H + P(0, 0.05, 0.75)
    ring(acc, "f_glow", C, 0.48, 0.025, 20, math.pi / 2)
    for k in range(9):
        a = k * TAU / 9
        h = 0.55 if k % 3 == 0 else 0.35
        crystal(acc, C + P(math.cos(a) * 0.48, math.sin(a) * 0.48, 0.05), h, 0.08, "f_iceL")
    # arms: right holds the moon sceptre, left open with a floating snowflake rune
    sr = T + P(0.85, 0, 0.3)
    limb(acc, "f_navy", [sr, sr + P(0.35, -0.3, -0.5), sr + P(0.6, -0.55, -0.2)], [0.2, 0.17, 0.13], 6)
    g = sr + P(0.65, -0.6, -0.2)
    limb(acc, "f_silver", [g + P(0, 0, -2.8), g + P(0, 0, 1.6)], [0.06, 0.06], 6)
    C2 = g + P(0, 0, 2.1)
    ring(acc, "f_silver", C2, 0.45, 0.06, 20, 0.0)
    rock(acc, "f_glowW", C2 + P(0.12, 0, 0), 0.28, (0.7, 0.5, 1.1), seed=2, jit=0.0)    # crescent moon gem
    rock(acc, "f_navy", C2 + P(0.28, -0.02, 0.05), 0.26, (0.7, 0.6, 1.1), seed=3, jit=0.0)
    sl = T + P(-0.85, 0, 0.3)
    limb(acc, "f_navy", [sl, sl + P(-0.45, -0.3, 0.2), sl + P(-0.6, -0.65, 0.55)], [0.2, 0.17, 0.13], 6)
    F = sl + P(-0.7, -0.95, 1.0)
    for k in range(6):
        a = k * TAU / 6
        spike(acc, "f_glow", F, F + P(math.cos(a) * 0.45, 0, math.sin(a) * 0.45), 0.04, 4)
    # floating ice shards round him
    for k in range(8):
        a = rng.uniform(0, TAU)
        rock(acc, "f_iceL", P(math.cos(a) * 1.9, math.sin(a) * 1.5, rng.uniform(1.0, 4.5)), 0.16, (0.5, 0.5, 1.6), sub=1, jit=0.2, seed=k)


# ---------------------------------------------------------------- B  GLACIER WARDEN
def warden(acc, rng):
    # legs: stacked glacier blocks
    for sx in (-1, 1):
        for i, (z, r) in enumerate(((0.45, 0.62), (1.35, 0.55))):
            rock(acc, ("f_iceD", "f_ice")[i], P(sx * 0.95, 0.2, z), r, (1.0, 1.0, 1.0), sub=1, jit=0.12, seed=10 + i + sx)
    # body: a huge faceted block with snow on top, aurora heart behind a crack
    B = P(0, 0.2, 3.1)
    rock(acc, "f_ice", B, 1.55, (1.2, 0.85, 1.0), sub=1, jit=0.1, seed=3)
    rock(acc, "f_iceD", B + P(0, 0.35, -0.6), 1.25, (1.1, 0.8, 0.7), sub=1, jit=0.1, seed=4)
    rock(acc, "f_snow", B + P(0, 0.1, 1.25), 1.2, (1.25, 0.9, 0.35), sub=1, jit=0.08, seed=5)
    rock(acc, "f_aurora", B + P(0, -1.12, 0.1), 0.42, seed=1, jit=0.0)
    rock(acc, "f_glow", B + P(0, -1.2, 0.1), 0.24, seed=2, jit=0.0)
    for a in range(6):
        t = a * TAU / 6
        crack(acc, [B + P(0, -1.18, 0.1), B + P(math.cos(t) * 0.75, -1.15, 0.1 + math.sin(t) * 0.75)], 0.035, "f_aurora")
    # small head sunk between the shoulders: a block with a glowing visor
    H = B + P(0, -0.5, 1.6)
    rock(acc, "f_stone", H, 0.45, (1.1, 0.9, 0.8), sub=1, jit=0.06, seed=6)
    box(acc, "f_glow", (H[0], H[1] - 0.42, H[2] + 0.05), (0.55, 0.05, 0.08))
    for sx in (-1, 1):
        # snow-capped shoulder boulders with ice crystals growing out
        S = B + P(sx * 1.85, 0.05, 0.9)
        rock(acc, "f_iceD", S, 0.75, (1.0, 1.0, 0.9), sub=1, jit=0.1, seed=7)
        rock(acc, "f_snow", S + P(0, 0, 0.55), 0.62, (1.1, 1.1, 0.35), sub=1, jit=0.06, seed=8)
        for k in range(3):
            crystal(acc, S + P(sx * 0.2 + k * 0.15 * sx, 0.1 * k, 0.7), 0.9 - k * 0.2, 0.18, "f_iceL", lean=(sx * 0.3, 0.1))
        # arms: floating chunks down to an ice-pillar fist (a tall hexagonal column)
        E = S + P(sx * 0.6, -0.4, -1.2)
        rock(acc, "f_ice", E, 0.5, (0.9, 0.9, 1.1), sub=1, jit=0.1, seed=9)
        Fi = E + P(sx * 0.2, -0.5, -1.25)
        limb(acc, "f_iceL", [Fi + P(0, 0, -0.9), Fi + P(0, 0, 0.9)], [0.55, 0.5], 6)
        ring(acc, "f_glow", Fi + P(0, 0, 0.3), 0.56, 0.03, 12, math.pi / 2)
        spike(acc, "f_iceL", Fi + P(0, 0, -0.9), Fi + P(0, 0, -1.4), 0.5, 6)
    # rune lines on the body
    for z in (2.4, 3.6):
        limb(acc, "f_rune", [B + P(-1.2, -1.05, z - 3.1), B + P(-0.6, -1.2, z - 3.0)], [0.025, 0.025], 4)
        limb(acc, "f_rune", [B + P(1.2, -1.05, z - 3.1), B + P(0.6, -1.2, z - 3.0)], [0.025, 0.025], 4)


# ---------------------------------------------------------------- C  MOONVEIL SNOW WITCH
def witch(acc, rng):
    # a crescent of ice she floats on
    M0 = P(0, 0.2, 0.9)
    pts, pts2 = [], []
    for i in range(13):
        a = math.pi * (0.15 + 0.7 * i / 12)
        r = 1.6
        th = 0.35 * math.sin(math.pi * i / 12) + 0.04
        pts.append(M0 + P(-math.cos(a) * r, 0, -math.sin(a) * r * 0.55 + 0.55))
        pts2.append(M0 + P(-math.cos(a) * (r - th), 0, -math.sin(a) * (r - th) * 0.55 + 0.55))
    plate(acc, "f_iceL", pts + pts2[::-1], 0.5)
    ring(acc, "f_glow", M0 + P(0, 0, -0.05), 1.3, 0.03, 24, math.pi / 2)
    # body: slim, long white dress that spills over the crescent, veil from the head down behind her
    spun_at(acc, "f_snow", 0, 0.2, [(0.75, 1.2), (0.55, 2.0), (0.35, 3.0), (0.3, 3.5), (0.0, 3.5)], segs=14)
    ring(acc, "f_silver", P(0, 0.2, 1.25), 0.74, 0.04, 20, math.pi / 2)
    T = P(0, 0.2, 3.75)
    rock(acc, "f_iceL", T, 0.42, (1.05, 0.75, 1.0), sub=2, jit=0.02, seed=3)
    H = T + P(0, -0.05, 0.75)
    rock(acc, "f_skin", H, 0.27, (0.9, 0.9, 1.1), sub=2, jit=0.02, seed=4)
    eyes(acc, H + P(0, -0.25, 0.04), 0.09, 0.04, "f_glow")
    # veil: a big translucent-looking pale plate behind, flowing to the ground
    plate(acc, "f_ice", [H + P(-0.35, 0.1, 0.3), H + P(0.35, 0.1, 0.3), H + P(1.3, 1.4, -3.7), H + P(-1.3, 1.4, -3.7)], 0.04)
    rock(acc, "f_iceL", H + P(0, 0.05, 0.2), 0.3, (1.05, 1.0, 0.6), seed=5)
    # halo of shards behind the head
    C = H + P(0, 0.35, 0.25)
    ring(acc, "f_glowW", C, 0.85, 0.03, 30, 0.0)
    for k in range(12):
        a = k * TAU / 12
        d = P(math.cos(a), 0, math.sin(a))
        spike(acc, "f_iceL", C + d * 0.85, C + d * (1.25 + 0.2 * (k % 2)), 0.07, 4)
    # arms: right raised with the moon-lantern staff, left reaching forward casting snow
    sr = T + P(0.45, 0, 0.25)
    limb(acc, "f_snow", [sr, sr + P(0.35, -0.2, 0.2), sr + P(0.5, -0.4, 0.6)], [0.11, 0.09, 0.07], 6)
    g = sr + P(0.55, -0.45, 0.6)
    limb(acc, "f_silverD", [g + P(0, 0, -2.4), g + P(0, 0, 1.3)], [0.05, 0.04], 6)
    L = g + P(0, 0, 1.7)
    limb(acc, "f_silver", [g + P(0, 0, 1.3), g + P(0.25, 0, 1.55), L + P(0.25, 0, 0.3)], [0.04, 0.03, 0.03], 4)
    rock(acc, "f_glowW", L + P(0.25, 0, -0.1), 0.2, (1, 1, 1.3), seed=1, jit=0.0)
    ring(acc, "f_silver", L + P(0.25, 0, -0.1), 0.24, 0.03, 12, math.pi / 2)
    sl = T + P(-0.45, 0, 0.25)
    limb(acc, "f_snow", [sl, sl + P(-0.3, -0.45, -0.05), sl + P(-0.35, -0.95, 0.15)], [0.11, 0.09, 0.07], 6)
    for k in range(7):
        rock(acc, "f_glow", sl + P(-0.4 + rng.uniform(-0.3, 0.3), -1.3 - k * 0.2, 0.2 + rng.uniform(-0.3, 0.3)), 0.06, seed=k, jit=0.0)
    for k in range(8):
        a = rng.uniform(0, TAU)
        rock(acc, "f_iceL", P(math.cos(a) * 1.8, 0.2 + math.sin(a) * 1.3, rng.uniform(1.4, 4.8)), 0.13, (0.5, 0.5, 1.6), sub=1, jit=0.2, seed=k)


# ---------------------------------------------------------------- D  SHARDBLADE RONIN
def ronin(acc, rng):
    # long legs in navy hakama, wide stance
    for sx in (-1, 1):
        limb(acc, "f_navy", [P(sx * 0.25, 0.1, 2.5), P(sx * 0.65, -0.1, 1.3), P(sx * 0.95, 0.0, 0.15)], [0.38, 0.42, 0.45], 7)
        rock(acc, "f_silverD", P(sx * 0.95, -0.05, 0.12), 0.25, (1.0, 1.4, 0.5), seed=2)
    T = P(0, 0.1, 3.3)
    rock(acc, "f_iceL", T, 0.6, (1.15, 0.7, 1.1), sub=2, jit=0.03, seed=3)            # ice lamellar chest
    for k in range(4):
        ring(acc, ("f_silver", "f_iceD")[k % 2], T + P(0, 0, 0.5 - k * 0.25), 0.62 - k * 0.04, 0.04, 16, math.pi / 2)
    ring(acc, "f_navyL", T + P(0, 0, -0.65), 0.55, 0.12, 16, math.pi / 2)              # sash
    for sx in (-1, 1):                                                                 # layered shoulder plates
        for k in range(3):
            plate(acc, ("f_ice", "f_silver", "f_iceD")[k], [T + P(sx * 0.55, -0.3, 0.55 - k * 0.15), T + P(sx * 1.05, -0.3, 0.45 - k * 0.15),
                                                            T + P(sx * 1.1, 0.3, 0.4 - k * 0.15), T + P(sx * 0.55, 0.3, 0.5 - k * 0.15)], 0.05)
    H = T + P(0, -0.05, 0.95)
    rock(acc, "f_silver", H, 0.3, (0.9, 0.95, 1.1), sub=2, jit=0.02, seed=4)           # frost mask
    box(acc, "f_glow", (H[0], H[1] - 0.29, H[2] + 0.05), (0.32, 0.04, 0.05))
    for sx in (-1, 1):
        limb(acc, "f_iceL", [H + P(sx * 0.2, 0, 0.2), H + P(sx * 0.55, 0.1, 0.6), H + P(sx * 0.6, 0.25, 1.1)], [0.07, 0.05, 0.01], 5)
    # long scarf trailing behind
    plate(acc, "f_aurora", [H + P(-0.2, 0.2, -0.3), H + P(0.2, 0.2, -0.3), H + P(1.6, 2.4, -1.0), H + P(1.3, 2.5, -1.2)], 0.03)
    # arms: two-hand grip on a long ice katana, held low across
    for sx in (-1, 1):
        sh = T + P(sx * 0.75, 0, 0.35)
        limb(acc, "f_navyL", [sh, sh + P(sx * 0.2, -0.4, -0.55), P(0.25 * sx, -0.75, 2.75)], [0.14, 0.12, 0.1], 6)
    g = P(0.2, -0.8, 2.7)
    limb(acc, "f_navy", [g + P(-0.25, 0.1, 0.1), g + P(0.25, -0.1, -0.1)], [0.05, 0.05], 5)
    blade(acc, "f_iceL", "f_glow", g + P(0.25, -0.1, -0.1), g + P(2.2, -0.9, -1.0), 0.18, 0.05, side=V((0, 0, 1)))
    # six floating ice katanas fanned behind like wings
    for sx in (-1, 1):
        for k in range(3):
            base = T + P(sx * (0.4 + 0.15 * k), 0.8, 0.3 + 0.1 * k)
            d = V((sx * (0.8 - 0.15 * k), 0.4, 0.5 + 0.35 * k)).normalized()
            tip = base + d * (2.4 - 0.25 * k)
            limb(acc, "f_navy", [base - d * 0.3, base], [0.04, 0.04], 4)
            blade(acc, "f_iceL", "f_glow", base, tip, 0.16, 0.04, side=V((0, 1, 0)))


# ---------------------------------------------------------------- E  AVALANCHE JOTUN
def jotun(acc, rng):
    for sx in (-1, 1):                                                                 # thick bowed legs + fur boots
        limb(acc, "f_skin", [P(sx * 0.55, 0.4, 2.0), P(sx * 0.9, 0.2, 1.0), P(sx * 0.9, 0.2, 0.3)], [0.42, 0.38, 0.4], 7)
        rock(acc, "f_fur", P(sx * 0.9, 0.15, 0.35), 0.5, (1.0, 1.1, 0.8), sub=1, jit=0.08, seed=2)
    # belly + hunched torso leaning forward
    B = P(0, 0.2, 2.6)
    rock(acc, "f_skin", B, 1.1, (1.15, 1.0, 0.95), sub=2, jit=0.03, seed=3)
    rock(acc, "f_navyL", B + P(0, 0.1, -0.55), 0.95, (1.15, 1.0, 0.5), seed=4)          # loincloth / belt area
    ring(acc, "f_stoneD", B + P(0, 0, -0.35), 1.05, 0.1, 20, math.pi / 2)
    T = P(0, -0.1, 3.7)
    rock(acc, "f_skin", T, 1.2, (1.3, 0.95, 0.8), sub=2, jit=0.03, seed=5)
    for k in range(4):                                                                 # glowing rune tattoos
        a = k * 0.5 - 0.75
        limb(acc, "f_rune", [T + P(a, -1.0, 0.3), T + P(a + 0.15, -1.05, -0.2), T + P(a, -1.0, -0.6)], [0.03, 0.03, 0.03], 4)
    # fur mantle over the shoulders and back
    rock(acc, "f_fur", T + P(0, 0.35, 0.65), 1.35, (1.35, 1.0, 0.55), sub=1, jit=0.12, seed=6)
    for k in range(10):
        a = math.pi * (0.1 + 0.8 * k / 9)
        spike(acc, "f_furD", T + P(math.cos(a) * 1.4, 0.4 + math.sin(a) * 0.3, 0.5), T + P(math.cos(a) * 1.9, 0.6 + math.sin(a) * 0.5, 0.2), 0.16, 4)
    # head jutting forward: horned helm, icicle beard, glowing eyes
    H = T + P(0, -0.85, 0.75)
    rock(acc, "f_skin", H, 0.45, (1.0, 1.0, 0.95), sub=2, jit=0.02, seed=7)
    rock(acc, "f_stone", H + P(0, 0.05, 0.25), 0.42, (1.1, 1.05, 0.6), seed=8)
    for sx in (-1, 1):
        limb(acc, "f_iceL", [H + P(sx * 0.35, 0, 0.35), H + P(sx * 0.8, -0.1, 0.6), H + P(sx * 0.95, -0.35, 1.05)], [0.12, 0.08, 0.02], 5)
    eyes(acc, H + P(0, -0.42, 0.08), 0.15, 0.06, "f_glow")
    for k in range(7):
        x = -0.3 + k * 0.1
        icicle(acc, H + P(x, -0.35, -0.25), 0.55 + (1 - abs(k - 3) / 3) * 0.45, 0.07)
    # arms: huge, the right drags a boulder hammer bound with ice, the left fist on the ground
    for sx in (-1, 1):
        S = T + P(sx * 1.35, 0, 0.3)
        rock(acc, "f_fur", S, 0.55, (1.0, 1.0, 0.8), sub=1, jit=0.1, seed=9)
        E = S + P(sx * 0.45, -0.5, -1.0)
        W = E + P(sx * 0.1, -0.5, -1.0)
        limb(acc, "f_skin", [S, E, W], [0.42, 0.36, 0.32], 7)
        ring(acc, "f_silverD", W + P(0, 0, 0.25), 0.34, 0.07, 12, math.pi / 2)
        rock(acc, "f_skin", W + P(0, -0.1, -0.2), 0.36, (1.0, 1.1, 0.9), seed=10)
    W = T + P(1.9, -1.1, 1.3 - 2.7)
    limb(acc, "f_stoneD", [W + P(0, 0.2, -0.2), W + P(0.6, -1.4, 0.3)], [0.1, 0.1], 5)          # haft
    Hm = W + P(0.75, -1.8, 0.4)
    rock(acc, "f_stone", Hm, 0.8, (1.2, 1.0, 0.9), sub=1, jit=0.1, seed=11)
    for k in range(5):
        a = k * TAU / 5
        crystal(acc, Hm + P(math.cos(a) * 0.6, math.sin(a) * 0.5, 0.3), 0.7, 0.14, "f_iceL", lean=(math.cos(a) * 0.4, math.sin(a) * 0.3))
    ring(acc, "f_glow", Hm, 0.85, 0.04, 16, 0.4)


# ---------------------------------------------------------------- scene
BOSSES = (("A", monarch), ("B", warden), ("C", witch), ("D", ronin), ("E", jotun))
STEP4 = 15.0


def build():
    scn = bpy.data.scenes.get("Boss4Concepts") or bpy.data.scenes.new("Boss4Concepts")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES):
        rng = random.Random(47)
        acc = Acc("b4c" + tag)
        dais4(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B4C{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B4C{tag}_{col}", me)
            ob.location.x = i * STEP4
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B4C_World") or bpy.data.worlds.new("B4C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.5, 0.62, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.2, (0.95, 0.97, 1.0), (52, 0, -38)), ("rim", 3.8, (0.6, 0.85, 1.0), (68, 0, 145)),
                                      ("fill", 2.0, (0.8, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B4C_" + name, bpy.data.lights.new("B4C_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B4C_Cam", bpy.data.cameras.new("B4C_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run(closeups=False):
    scn, cam = build()
    scn.render.resolution_x, scn.render.resolution_y = 2400, 800
    aim(cam, V((STEP4 * 2, 0, 3.4)), V((0, -64, 8.0)), 30)
    scn.render.filepath = os.path.join(OUT4, "Boss4_ABCDE.png")
    bpy.ops.render.render(write_still=True)
    if closeups:
        scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
        for i, (tag, _) in enumerate(BOSSES):
            aim(cam, V((i * STEP4, -0.3, 3.0)), V((-6.0, -15.5, 3.8)), 50)
            scn.render.filepath = os.path.join(OUT4, f"Boss4_{tag}.png")
            bpy.ops.render.render(write_still=True)
    print("rendered boss4 concepts")


if not globals().get("B4C_HELPERS_ONLY"):
    run(bool(globals().get("B4C_CLOSEUPS")))
