"""
Aetherspire Online - Floor 3 boss (Sunscar Dunes, arena "Sun Temple Colosseum" = sandstone towers, obelisks, gold sun discs, lapis
banners, sun-ray floor), FIVE concepts side by side (user 2026-12-11: "มาทำ boss3 ต่อ"). Floors 1-3 keep the Floor 1 damage AREAS
(front arc, 90 deg cone, circle r20, lines 7x66, safe circles r9); the boss differs in HOW the move reaches the player.
Fantasy, not a plain animal (feedback-bosses-fantasy-not-animals). Palette = the F3 monster set: sandstone, black basalt, gold,
turquoise, lapis, sun-orange glow (eyes / sun cores only), floating glass shards, no skulls.
  A  SOLAR COLOSSUS     - hovering pharaoh statue: nemes headdress, sun-disc halo, FOUR floating arms with khopesh blades, obelisk tail
  B  SPHINX REGENT      - winged sphinx: sandstone lion body in gold armour, calm mask face, sun crown, lapis feather wings
  C  DJINN SULTAN       - giant djinn whose lower body is a sand vortex rising from a gold urn; four arms, scimitars, sun-gem turban
  D  COBRA SUN-PRIESTESS- tall priestess with a cobra-hood headdress, sun-mirror staff, gold-and-lapis robes, a glass mirage twin behind
  E  CHARIOT KING       - armoured sun king on a chariot with sun-spoke wheels, pulled by two golden ram constructs, spear + shield
Front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss3_concepts.py", encoding="utf-8").read(), {})
Scene "Boss3Concepts"; renders Boss3Rework/Boss3_ABCDE.png (+ Boss3_<tag>.png close-ups when B3C_CLOSEUPS is set)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B2C_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
TAU = math.tau
OUT3 = os.path.join(REPO, "Assets", "Blender", "Boss3Rework")
os.makedirs(OUT3, exist_ok=True)

PAL.update({
    "s_sand": hexc("E3C892"), "s_sandD": hexc("B08A5A"), "s_sandL": hexc("F5E8C6"), "s_lapis": hexc("2D4FA3"),
    "s_lapisD": hexc("1B2C63"), "s_turq": hexc("3FC1B0"), "s_basalt": hexc("2C2A31"), "s_basaltL": hexc("4A4752"),
    "s_red": hexc("C4553A"), "s_cloth": hexc("F2ECDC"), "s_sun": hexc("FFB547"), "s_sunW": hexc("FFE6A0"),
    "s_glass": hexc("A8EEF2"), "s_mirage": hexc("8FD3DD"), "s_goldL": hexc("F7D27A"), "s_vortex": hexc("D9B477"),
})
GLOW.update({"s_sun", "s_sunW", "s_glass"})


# ---------------------------------------------------------------- shared sun-temple pieces
def sun_disc(acc, c, r, tilt=0.0, rays=12, col="n_gold", core="s_sun"):
    """flat gold disc facing -Y with a glowing core and short rays"""
    c = V(c)
    m = Matrix.Rotation(tilt, 3, "Z")
    n = m @ V((0, 1, 0))
    for k in range(rays):
        a = k * TAU / rays
        d = m @ V((math.cos(a), 0, math.sin(a)))
        spike(acc, col, c + d * r * 0.95, c + d * r * 1.35, r * 0.09, 4)
    pts = [c + m @ V((math.cos(i * TAU / 16) * r, 0, math.sin(i * TAU / 16) * r)) for i in range(16)]
    plate(acc, col, pts, 0.08)
    pts2 = [c - n * 0.05 + m @ V((math.cos(i * TAU / 12) * r * 0.55, 0, math.sin(i * TAU / 12) * r * 0.55)) for i in range(12)]
    plate(acc, core, pts2, 0.06)
    ring(acc, "s_lapis", c - n * 0.06, r * 0.75, r * 0.05, 20, 0.0)


def shard(acc, rng, c, s=0.25, col="s_glass"):
    rock(acc, col, c, s, (0.5, 0.5, 1.6), sub=1, jit=0.25, seed=rng.randint(1, 99))


def khopesh(acc, hilt, d, L=1.6, side=V((1, 0, 0))):
    hilt, d = V(hilt), V(d).normalized()
    limb(acc, "s_basalt", [hilt - d * 0.25, hilt + d * 0.15], [0.07, 0.06], 5)
    ring(acc, "n_gold", hilt + d * 0.15, 0.1, 0.04, 8, 0.0)
    mid = hilt + d * L * 0.55
    hook = mid + d * L * 0.45 + side * 0.45
    blade(acc, "n_gold", "s_sun", hilt + d * 0.2, mid, 0.32, 0.08, side=side)
    blade(acc, "n_gold", "s_sun", mid, hook, 0.42, 0.08, side=side)


def nemes(acc, H, s=1.0):
    """striped pharaoh headdress round a head centre H"""
    rock(acc, "n_gold", H + P(0, 0.2, 0.16) * s, 0.46 * s, (1.15, 0.8, 0.95), sub=2, jit=0.02, seed=3)
    for sx in (-1, 1):
        plate(acc, "n_gold", [H + P(sx * 0.42, -0.05, 0.1) * s, H + P(sx * 0.62, -0.1, -0.75) * s, H + P(sx * 0.45, -0.18, -1.05) * s, H + P(sx * 0.3, -0.1, -0.2) * s], 0.1 * s)
        for k in range(4):
            z = 0.05 - k * 0.27
            limb(acc, "s_lapis", [H + P(sx * 0.44, -0.12, z) * s, H + P(sx * 0.6, -0.15, z - 0.12) * s], [0.035 * s, 0.035 * s], 4)
    for k in range(5):                                                                        # stripes on the BACK half only (face stays clear)
        a0, a1 = math.radians(15), math.radians(165)
        pts = [H + P(math.cos(a0 + (a1 - a0) * i / 6) * 0.5, 0.2 + math.sin(a0 + (a1 - a0) * i / 6) * 0.38, 0.5 - k * 0.14) * s for i in range(7)]
        limb(acc, "s_lapis", pts, [0.03 * s] * 7, 4)


def dais3(acc, rng):
    """sandstone disc with the sun-ray inlay, a lapis ring, broken columns + obelisks behind (the colosseum)"""
    spun_at(acc, "s_sandD", 0, 0, [(4.8, -0.5), (4.6, 0.0), (0.0, 0.0)], segs=16)
    spun_at(acc, "s_sand", 0, 0, [(4.5, 0.0), (4.5, 0.02), (0.0, 0.02)], segs=24)
    ring(acc, "s_lapis", (0, 0, 0.03), 3.6, 0.07, 32, math.pi / 2)
    ring(acc, "n_gold", (0, 0, 0.035), 1.1, 0.05, 20, math.pi / 2)
    for k in range(12):
        a = k * TAU / 12
        limb(acc, ("s_turq", "n_gold")[k % 2], [P(math.cos(a) * 1.5, math.sin(a) * 1.5, 0.03), P(math.cos(a) * 2.6, math.sin(a) * 2.6, 0.03)], [0.05, 0.05], 4)
    for k in range(6):
        a = math.pi * (0.12 + 0.76 * k / 5)
        x, y = math.cos(a) * 4.4, math.sin(a) * 4.4
        h = rng.uniform(1.6, 3.4)
        if k in (0, 5):                                                                           # obelisks at the ends
            limb(acc, "s_sandL", [P(x, y, 0), P(x, y, h + 1.2)], [0.36, 0.22], 4)
            spike(acc, "n_gold", P(x, y, h + 1.2), P(x, y, h + 1.7), 0.24, 4)
        else:
            limb(acc, "s_sandL", [P(x, y, 0), P(x, y, h)], [0.34, 0.32], 8)
            ring(acc, "s_turq", P(x, y, h * 0.75), 0.35, 0.04, 10, math.pi / 2)
            rock(acc, "s_sand", P(x, y, h + 0.1), 0.42, (1.1, 1.1, 0.4), seed=k)
    for k in range(5):
        a = rng.uniform(0.25, math.pi - 0.25)
        rock(acc, "s_sandD", P(math.cos(a) * 3.9, math.sin(a) * 3.9, 0.1), rng.uniform(0.2, 0.4), (1.2, 1.0, 0.6), seed=20 + k)


# ---------------------------------------------------------------- A  SOLAR COLOSSUS
def colossus3(acc, rng):
    # obelisk "tail" hovering above a ring of glass shards (no legs)
    limb(acc, "s_sandD", [P(0, 0.2, 0.9), P(0, 0.15, 2.6)], [0.25, 0.8], 4)
    for k in range(8):
        a = k * TAU / 8
        shard(acc, rng, P(math.cos(a) * 1.1, 0.2 + math.sin(a) * 1.1, 0.7 + (k % 2) * 0.3), 0.18)
    ring(acc, "s_sun", P(0, 0.2, 0.45), 1.0, 0.03, 24, math.pi / 2)
    # kilt + belt
    rock(acc, "s_cloth", P(0, 0.1, 2.9), 1.0, (1.0, 0.75, 0.55), seed=2)
    for k in range(7):
        x = -0.75 + k * 0.25
        plate(acc, ("n_gold", "s_lapis")[k % 2], [P(x, -0.62, 3.1), P(x + 0.22, -0.62, 3.1), P(x + 0.2, -0.72, 2.45), P(x + 0.02, -0.72, 2.45)], 0.05)
    ring(acc, "n_gold", P(0, 0.1, 3.25), 0.95, 0.09, 20, math.pi / 2)
    # torso: sandstone with a gold pectoral collar
    T = P(0, 0.1, 4.1)
    rock(acc, "s_sand", T, 1.0, (1.2, 0.8, 0.95), sub=2, jit=0.03, seed=3)
    for k in range(3):
        ring(acc, ("n_gold", "s_lapis", "s_turq")[k], T + P(0, -0.1, 0.65 - k * 0.14), 0.95 - k * 0.12, 0.07, 22, math.pi / 2 - 0.25)
    rock(acc, "s_sun", T + P(0, -0.82, 0.05), 0.24, seed=1, jit=0.0)
    crack(acc, [T + P(-0.45, -0.75, -0.3), T + P(-0.1, -0.8, -0.05)], 0.035, "s_sun")
    crack(acc, [T + P(0.5, -0.72, -0.4), T + P(0.15, -0.8, -0.1)], 0.035, "s_sun")
    # head
    H = T + P(0, -0.05, 1.45)
    rock(acc, "s_sandL", H, 0.4, (0.95, 0.9, 1.1), sub=2, jit=0.02, seed=4)
    nemes(acc, H)
    box(acc, "s_sun", (H[0] - 0.15, H[1] - 0.38, H[2] + 0.05), (0.14, 0.04, 0.05))
    box(acc, "s_sun", (H[0] + 0.15, H[1] - 0.38, H[2] + 0.05), (0.14, 0.04, 0.05))
    limb(acc, "s_lapisD", [H + P(0, -0.32, -0.35), H + P(0, -0.36, -0.75)], [0.07, 0.05], 5)      # false beard
    spike(acc, "n_gold", H + P(0, -0.45, 0.55), H + P(0, -0.55, 0.85), 0.07, 4)                    # uraeus
    # sun-disc halo behind the head
    sun_disc(acc, H + P(0, 0.75, 0.4), 1.25, rays=16)
    # four floating arms (detached at shoulder + elbow), each with a khopesh
    for sx in (-1, 1):
        for row, (z, spread, down) in enumerate(((0.55, 1.0, 0.0), (-0.15, 0.85, -0.6))):
            S = T + P(sx * (1.3 + row * 0.1), 0, z)
            rock(acc, "n_gold", S, 0.32, (1.0, 1.0, 0.8), seed=5 + row)
            E = S + P(sx * spread, -0.4 - row * 0.3, -0.5 + down * 0.4 + (0.6 if row == 0 else 0))
            limb(acc, "s_sand", [S + P(sx * 0.2, 0, 0), E], [0.22, 0.18], 6)
            Wr = E + P(sx * 0.3, -0.7, (0.5 if row == 0 else -0.3))
            limb(acc, "s_sand", [E + P(sx * 0.12, -0.12, 0), Wr], [0.17, 0.14], 6)
            ring(acc, "n_gold", Wr, 0.18, 0.05, 10, 0.4)
            khopesh(acc, Wr, P(sx * 0.4, -0.3, 1.0) if row == 0 else P(sx * 0.6, -0.6, -0.4), 1.7, side=V((sx, 0, 0)))


# ---------------------------------------------------------------- B  SPHINX REGENT
def sphinx(acc, rng):
    B = P(0, 0.5, 2.0)
    rock(acc, "s_sand", B, 1.6, (0.9, 1.75, 0.7), sub=2, jit=0.04, seed=2)                           # lion body
    rock(acc, "s_sandL", B + P(0, -0.2, -0.55), 1.3, (0.8, 1.5, 0.35), seed=3)
    # gold armour saddle-cloth with lapis bands
    plate(acc, "n_gold", [P(-1.25, -0.6, 2.7), P(1.25, -0.6, 2.7), P(1.3, 1.8, 2.6), P(-1.3, 1.8, 2.6)], 0.12)
    for k in range(4):
        limb(acc, "s_lapis", [P(-1.28, -0.4 + k * 0.6, 2.62), P(1.28, -0.4 + k * 0.6, 2.62)], [0.05, 0.05], 4)
    for sx in (-1, 1):
        for y, back in ((-0.9, False), (2.1, True)):
            pts = [P(sx * 0.95, y, 1.9), P(sx * 1.25, y + (0.35 if back else -0.25), 1.0), P(sx * 1.2, y - 0.3, 0.15)]
            limb(acc, "s_sand", pts, [0.5, 0.38, 0.3], 7)
            ring(acc, "n_gold", pts[1], 0.4, 0.06, 10, 0.0)
            claw(acc, pts[2] + P(0, -0.3, 0.05), P(0, -1, 0), 3, "s_basalt", 0.35, 0.22)
    tail = [P(0, 2.4, 2.1), P(0.5, 3.4, 2.6), P(1.1, 3.9, 3.4), P(1.2, 3.6, 4.1)]
    limb(acc, "s_sand", tail, [0.22, 0.17, 0.12, 0.06], 6)
    rock(acc, "s_lapis", tail[-1], 0.25, (1, 1, 1.6), seed=4)
    # human torso rising from the chest
    C = P(0, -1.3, 3.3)
    rock(acc, "s_sandL", C, 0.8, (1.1, 0.75, 1.1), sub=2, jit=0.03, seed=5)
    for k in range(3):
        ring(acc, ("n_gold", "s_turq", "s_lapis")[k], C + P(0, -0.05, 0.55 - k * 0.13), 0.8 - k * 0.1, 0.06, 20, math.pi / 2 - 0.3)
    H = C + P(0, -0.15, 1.25)
    rock(acc, "s_sandL", H, 0.38, (0.95, 0.9, 1.1), sub=2, jit=0.02, seed=6)
    nemes(acc, H, 1.05)
    eyes(acc, H + P(0, -0.36, 0.06), 0.13, 0.06, "s_turq")
    sun_disc(acc, H + P(0, 0.1, 1.15), 0.55, rays=10)                                              # sun crown
    for sx in (-1, 1):
        limb(acc, "n_gold", [H + P(sx * 0.3, 0.05, 0.5), H + P(sx * 0.45, 0.15, 1.0)], [0.06, 0.03], 4)
        # arms holding an ankh-like sun sceptre
        sh = C + P(sx * 0.85, 0, 0.35)
        limb(acc, "s_sandL", [sh, sh + P(sx * 0.3, -0.5, -0.5), sh + P(sx * 0.1, -0.9, -0.2)], [0.18, 0.14, 0.12], 6)
    g = C + P(0, -1.0, 0.1)
    limb(acc, "n_gold", [g + P(0, 0, -1.2), g + P(0, 0, 1.0)], [0.06, 0.06], 6)
    ring(acc, "n_gold", g + P(0, 0, 1.3), 0.28, 0.06, 14, 0.0)
    rock(acc, "s_sun", g + P(0, 0, 1.3), 0.15, seed=1, jit=0.0)
    # lapis feather wings, raised
    for sx in (-1, 1):
        base = P(sx * 0.8, 0.0, 2.9)
        for k in range(7):
            d = V((sx * (0.9 - k * 0.05), 0.35 + k * 0.12, 0.55 + k * 0.12)).normalized()
            L = 2.6 + k * 0.25 - abs(k - 3) * 0.15
            leaf(acc, ("s_lapis", "s_lapisD", "s_turq")[k % 3] if k < 6 else "n_gold", base + P(0, k * 0.1, k * 0.05), d, L, 0.42, up=V((0, -1, 0)))
        limb(acc, "n_gold", [base, base + V((sx * 0.9, 0.4, 0.6)).normalized() * 2.4], [0.09, 0.04], 5)


# ---------------------------------------------------------------- C  DJINN SULTAN
def djinn(acc, rng):
    # gold urn on the dais, sand vortex rising out of it into the waist
    spun_at(acc, "n_gold", 0, 0.2, [(0.7, 0.0), (1.1, 0.35), (0.95, 0.85), (0.55, 1.05), (0.75, 1.2), (0.0, 1.2)], segs=14)
    ring(acc, "s_lapis", P(0, 0.2, 0.55), 1.1, 0.06, 20, math.pi / 2)
    ring(acc, "s_turq", P(0, 0.2, 1.15), 0.72, 0.05, 16, math.pi / 2)
    for i in range(9):
        t = i / 8
        r = 0.55 + t * 0.55
        z = 1.25 + t * 1.9
        a0 = t * 2.6
        for k in range(3):
            a = a0 + k * TAU / 3
            limb(acc, "s_vortex", [P(math.cos(a) * r, 0.2 + math.sin(a) * r, z), P(math.cos(a + 0.9) * r * 1.05, 0.2 + math.sin(a + 0.9) * r * 1.05, z + 0.2)], [0.13, 0.05], 4)
    rock(acc, "s_vortex", P(0, 0.2, 2.3), 0.6, (1.0, 1.0, 1.5), seed=2)
    for k in range(6):
        a = rng.uniform(0, TAU)
        shard(acc, rng, P(math.cos(a) * 1.4, 0.2 + math.sin(a) * 1.4, rng.uniform(1.4, 3.2)), 0.16, ("s_glass", "s_sun")[k % 2])
    # torso: turquoise-skinned (spirit), gold sash, lapis vest
    T = P(0, 0.15, 3.9)
    rock(acc, "s_turq", T, 0.95, (1.25, 0.85, 1.0), sub=2, jit=0.03, seed=3)
    limb(acc, "n_gold", [T + P(-0.95, -0.55, 0.7), T + P(0, -0.86, 0.0), T + P(0.95, -0.55, -0.7)], [0.1, 0.1, 0.1], 5)   # sash
    for sx in (-1, 1):
        rock(acc, "s_lapisD", T + P(sx * 1.05, 0, 0.75), 0.36, (1.1, 1.0, 0.7), seed=8)                     # lapis pauldrons
        ring(acc, "n_gold", T + P(sx * 1.05, 0, 0.62), 0.38, 0.04, 12, math.pi / 2)
    ring(acc, "n_gold", T + P(0, 0, -0.75), 0.9, 0.1, 20, math.pi / 2)
    H = T + P(0, -0.05, 1.35)
    rock(acc, "s_turq", H, 0.42, (1.0, 0.9, 1.05), sub=2, jit=0.02, seed=4)
    eyes(acc, H + P(0, -0.38, 0.06), 0.14, 0.06, "s_sunW")
    for sx in (-1, 1):                                                                             # pointed ears + beard
        spike(acc, "s_turq", H + P(sx * 0.38, 0, 0.05), H + P(sx * 0.7, 0.1, 0.25), 0.08, 4)
    limb(acc, "s_cloth", [H + P(0, -0.3, -0.25), H + P(0, -0.35, -0.6), H + P(0, -0.2, -0.95)], [0.1, 0.07, 0.01], 5)
    # turban + sun gem
    rock(acc, "s_cloth", H + P(0, 0.02, 0.42), 0.52, (1.1, 1.05, 0.65), sub=2, jit=0.04, seed=5)
    ring(acc, "n_gold", H + P(0, 0.02, 0.32), 0.5, 0.05, 18, math.pi / 2)
    rock(acc, "s_sun", H + P(0, -0.5, 0.45), 0.13, seed=1, jit=0.0)
    for k in range(3):
        spike(acc, "s_lapis", H + P(-0.2 + k * 0.2, 0.0, 0.7), H + P(-0.3 + k * 0.3, 0.2, 1.3 - abs(k - 1) * 0.25), 0.07, 4)
    # four arms: upper pair raised with scimitars, lower pair folded with a floating orb between the hands
    for sx in (-1, 1):
        S = T + P(sx * 1.15, 0, 0.55)
        E = S + P(sx * 0.75, -0.3, 0.55)
        Wr = E + P(sx * 0.2, -0.45, 0.75)
        limb(acc, "s_turq", [S, E, Wr], [0.24, 0.18, 0.14], 6)
        ring(acc, "n_gold", Wr, 0.17, 0.05, 10, 0.4)
        blade(acc, "s_goldL", "s_sun", Wr + P(0, 0, 0.1), Wr + P(sx * 0.6, -0.2, 2.0), 0.4, 0.08, side=V((sx, 0, 0)))
        S2 = T + P(sx * 1.0, -0.1, -0.15)
        E2 = S2 + P(sx * 0.5, -0.4, -0.5)
        W2 = E2 + P(-sx * 0.45, -0.45, 0.15)
        limb(acc, "s_turq", [S2, E2, W2], [0.2, 0.16, 0.12], 6)
        ring(acc, "n_gold", W2, 0.15, 0.04, 10, 0.4)
    rock(acc, "s_sun", T + P(0, -1.35, -0.45), 0.28, seed=2, jit=0.0)
    ring(acc, "s_sunW", T + P(0, -1.35, -0.45), 0.45, 0.025, 20, 0.6)


# ---------------------------------------------------------------- D  COBRA SUN-PRIESTESS
def priestess(acc, rng):
    # long robe (cone), gold hem, lapis panels
    spun_at(acc, "s_cloth", 0, 0.1, [(1.1, 0.0), (0.95, 0.6), (0.6, 2.4), (0.5, 3.1), (0.0, 3.1)], segs=14)
    ring(acc, "n_gold", P(0, 0.1, 0.12), 1.08, 0.07, 22, math.pi / 2)
    for k in range(3):
        x = -0.35 + k * 0.35
        plate(acc, ("s_lapis", "n_gold", "s_lapis")[k], [P(x - 0.12, -0.55, 2.4), P(x + 0.12, -0.55, 2.4), P(x + 0.17, -1.0, 0.2), P(x - 0.17, -1.0, 0.2)], 0.05)
    T = P(0, 0.1, 3.6)
    rock(acc, "s_sandL", T, 0.6, (1.05, 0.75, 1.0), sub=2, jit=0.03, seed=3)
    for k in range(3):
        ring(acc, ("n_gold", "s_turq", "s_lapis")[k], T + P(0, -0.05, 0.4 - k * 0.12), 0.65 - k * 0.07, 0.05, 20, math.pi / 2 - 0.3)
    H = T + P(0, -0.05, 1.0)
    rock(acc, "s_sandL", H, 0.32, (0.9, 0.9, 1.1), sub=2, jit=0.02, seed=4)
    eyes(acc, H + P(0, -0.3, 0.05), 0.11, 0.05, "s_turq")
    # cobra hood headdress: a big fan behind the head, lapis scales, gold rim, cobra head on top
    hood = [H + P(math.cos(a) * 1.0, 0.25, 0.35 + math.sin(a) * 1.25) for a in [math.pi * (0.05 + 0.9 * i / 9) for i in range(10)]]
    hood = [H + P(0.35, 0.25, -0.5)] + hood + [H + P(-0.35, 0.25, -0.5)]
    plate(acc, "s_lapis", hood, 0.1)
    for i in range(len(hood) - 1):
        limb(acc, "n_gold", [hood[i] + P(0, -0.06, 0), hood[i + 1] + P(0, -0.06, 0)], [0.04, 0.04], 4)
    for k in range(5):
        rock(acc, ("s_turq", "n_gold")[k % 2], H + P(-0.5 + k * 0.25, 0.18, 0.7 + (1 - abs(k - 2) / 2) * 0.5), 0.09, seed=10 + k)
    ch = H + P(0, -0.1, 1.85)
    limb(acc, "n_gold", [H + P(0, 0.1, 1.2), ch], [0.14, 0.12], 6)
    rock(acc, "n_gold", ch + P(0, -0.15, 0.05), 0.22, (0.8, 1.3, 0.6), seed=5)
    eyes(acc, ch + P(0, -0.4, 0.1), 0.1, 0.04, "s_sun")
    # arms: right holds the sun-mirror staff, left raised with a spinning ring
    sh = T + P(0.62, 0, 0.3)
    limb(acc, "s_sandL", [sh, sh + P(0.35, -0.35, -0.45), sh + P(0.6, -0.55, -0.15)], [0.13, 0.11, 0.09], 6)
    g = sh + P(0.62, -0.6, -0.15)
    limb(acc, "s_basalt", [g + P(0, 0, -3.1), g + P(0, 0, 1.4)], [0.06, 0.06], 6)
    for k in range(3):
        ring(acc, "n_gold", g + P(0, 0, -0.5 + k * 0.6), 0.09, 0.03, 8, math.pi / 2)
    sun_disc(acc, g + P(0, 0, 2.0), 0.48, rays=10, core="s_glass")
    for sx_s in (-1, 1):
        limb(acc, "n_gold", [g + P(0, 0, 1.35), g + P(sx_s * 0.45, 0, 1.6), g + P(sx_s * 0.4, 0, 2.0)], [0.04, 0.04, 0.03], 4)
    sl = T + P(-0.62, 0, 0.3)
    limb(acc, "s_sandL", [sl, sl + P(-0.45, -0.2, 0.35), sl + P(-0.6, -0.45, 0.85)], [0.13, 0.11, 0.09], 6)
    ring(acc, "s_sun", sl + P(-0.65, -0.55, 1.2), 0.38, 0.03, 20, 0.5)
    # the glass mirage twin standing behind-left (same silhouette, see-through) + floating glass shards
    for k in range(7):
        a = rng.uniform(0, TAU)
        shard(acc, rng, P(math.cos(a) * 1.8, 0.4 + math.sin(a) * 1.2, rng.uniform(1.0, 4.0)), 0.16)
    tw = P(-1.9, 1.6, 0)
    spun_at(acc, "s_mirage", tw[0], tw[1], [(0.85, 0.0), (0.5, 2.4), (0.0, 2.7)], segs=10)
    rock(acc, "s_mirage", tw + P(0, 0, 3.0), 0.45, (1.0, 0.8, 1.0), seed=6)
    rock(acc, "s_mirage", tw + P(0, 0, 3.8), 0.26, seed=7)
    plate(acc, "s_mirage", [tw + P(0.6, 0.2, 3.4), tw + P(0.75, 0.2, 4.5), tw + P(0, 0.2, 5.0), tw + P(-0.75, 0.2, 4.5), tw + P(-0.6, 0.2, 3.4)], 0.06)


# ---------------------------------------------------------------- E  CHARIOT KING
def wheel(acc, c, r, sx):
    c = V(c)
    m = Matrix.Rotation(math.pi / 2, 3, "Z")
    pts = [c + m @ V((math.cos(i * TAU / 20) * r, 0, math.sin(i * TAU / 20) * r)) for i in range(21)]
    limb(acc, "n_gold", pts, [0.1] * 21, 5)
    for k in range(8):
        a = k * TAU / 8
        limb(acc, "s_basalt", [c, c + m @ V((math.cos(a) * r, 0, math.sin(a) * r))], [0.05, 0.05], 4)
    rock(acc, "s_sun", c + P(sx * 0.1, 0, 0), 0.22, seed=1, jit=0.0)


def ram(acc, base, sx):
    """golden ram construct (geometric, not a real animal): faceted body, spiral horns, glass shard mane"""
    b = V(base)
    rock(acc, "n_gold", b + P(0, 0, 1.2), 0.75, (0.7, 1.4, 0.65), sub=1, jit=0.05, seed=3 + sx)
    rock(acc, "s_basalt", b + P(0, -1.1, 1.65), 0.38, (0.7, 1.1, 0.75), sub=1, jit=0.04, seed=5)
    eyes(acc, b + P(0, -1.45, 1.75), 0.18, 0.05, "s_sun")
    for side in (-1, 1):
        pts = [b + P(side * 0.25, -1.0, 1.95)]
        for i in range(1, 7):
            a = i * 0.9
            pts.append(b + P(side * (0.3 + 0.07 * i), -1.0 + math.sin(a) * 0.32, 1.95 + math.cos(a) * 0.32 - 0.05 * i))
        limb(acc, "s_sandL", pts, [0.13 - i * 0.015 for i in range(7)], 5)
        for y in (-0.7, 0.6):
            limb(acc, "s_basalt", [b + P(side * 0.35, y, 1.0), b + P(side * 0.4, y - 0.15, 0.25)], [0.11, 0.07], 5)
            rock(acc, "n_gold", b + P(side * 0.4, y - 0.15, 0.12), 0.13, (1, 1.2, 0.8), seed=2)
    for k in range(4):
        shard(acc, random.Random(k + sx), b + P(0, -0.7 + k * 0.3, 1.85), 0.12)


def chariot(acc, rng):
    # car: a gold-and-lapis half-shell on two sun wheels
    C = P(0, 0.9, 0)
    for sx in (-1, 1):
        wheel(acc, C + P(sx * 1.35, 0.3, 1.0), 1.0, sx)
    plate(acc, "s_lapis", [C + P(-1.15, -0.8, 0.9), C + P(1.15, -0.8, 0.9), C + P(1.2, -1.05, 2.0), C + P(-1.2, -1.05, 2.0)], 0.12)
    plate(acc, "n_gold", [C + P(-1.2, -0.85, 0.9), C + P(-1.2, 1.2, 0.9), C + P(-1.2, 1.2, 1.7), C + P(-1.25, -1.05, 2.0)], 0.1)
    plate(acc, "n_gold", [C + P(1.2, -0.85, 0.9), C + P(1.2, 1.2, 0.9), C + P(1.2, 1.2, 1.7), C + P(1.25, -1.05, 2.0)], 0.1)
    box(acc, "s_basalt", (C[0], C[1] + 0.2, C[2] + 0.85), (2.4, 2.1, 0.15))
    sun_disc(acc, C + P(0, -1.12, 1.45), 0.4, rays=10)
    limb(acc, "s_basalt", [C + P(0, -0.9, 0.9), C + P(0, -3.0, 1.2)], [0.08, 0.08], 5)                  # draught pole
    limb(acc, "n_gold", [C + P(-1.3, -3.0, 1.6), C + P(1.3, -3.0, 1.6)], [0.07, 0.07], 5)               # yoke
    for sx in (-1, 1):
        ram(acc, C + P(sx * 1.0, -3.1, 0), sx)
    # the king: tall armoured figure standing in the car
    K = C + P(0, 0.2, 2.5)
    rock(acc, "s_cloth", K + P(0, 0, -0.5), 0.6, (1.0, 0.8, 0.8), seed=6)
    rock(acc, "n_gold", K + P(0, 0, 0.4), 0.65, (1.15, 0.8, 1.0), sub=2, jit=0.03, seed=7)
    for k in range(3):
        ring(acc, ("s_lapis", "s_turq", "n_gold")[k], K + P(0, -0.05, 0.8 - k * 0.13), 0.68 - k * 0.06, 0.05, 20, math.pi / 2 - 0.3)
    for sx in (-1, 1):
        rock(acc, "n_gold", K + P(sx * 0.75, 0, 0.8), 0.3, (1.1, 1.0, 0.7), seed=8)
        spike(acc, "s_sun", K + P(sx * 0.85, 0, 0.95), K + P(sx * 1.2, 0.1, 1.45), 0.06, 4)
    H = K + P(0, -0.05, 1.3)
    rock(acc, "s_basalt", H, 0.34, (0.9, 0.95, 1.1), sub=2, jit=0.02, seed=9)
    box(acc, "s_sun", (H[0], H[1] - 0.33, H[2] + 0.05), (0.4, 0.04, 0.06))                            # visor slit
    for k in range(7):                                                                              # sun-ray crown
        a = math.pi * (0.1 + 0.8 * k / 6)
        spike(acc, "n_gold", H + P(math.cos(a) * 0.3, 0.05, 0.25 + math.sin(a) * 0.15), H + P(math.cos(a) * 0.6, 0.1, 0.35 + math.sin(a) * 0.65), 0.06, 4)
    # long cape
    plate(acc, "s_red", [K + P(-0.6, 0.45, 0.9), K + P(0.6, 0.45, 0.9), K + P(0.9, 1.6, -1.2), K + P(-0.9, 1.6, -1.2)], 0.06)
    # spear (right) + round sun shield (left)
    sr = K + P(0.75, -0.2, 0.6)
    limb(acc, "n_gold", [sr, sr + P(0.25, -0.55, -0.2)], [0.13, 0.1], 6)
    g = sr + P(0.3, -0.6, -0.2)
    limb(acc, "s_basalt", [g + P(0, 0.4, -1.4), g + P(0, -0.6, 2.4)], [0.05, 0.05], 5)
    blade(acc, "n_gold", "s_sun", g + P(0, -0.6, 2.3), g + P(0, -0.75, 3.2), 0.3, 0.07)
    sl = K + P(-0.75, -0.2, 0.6)
    limb(acc, "n_gold", [sl, sl + P(-0.3, -0.45, -0.1)], [0.13, 0.1], 6)
    sun_disc(acc, sl + P(-0.45, -0.75, 0.0), 0.75, rays=12, col="n_gold", core="s_lapis")


# ---------------------------------------------------------------- scene
BOSSES = (("A", colossus3), ("B", sphinx), ("C", djinn), ("D", priestess), ("E", chariot))
STEP3 = 15.0


def build():
    scn = bpy.data.scenes.get("Boss3Concepts") or bpy.data.scenes.new("Boss3Concepts")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES):
        rng = random.Random(43)
        acc = Acc("b3c" + tag)
        dais3(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B3C{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B3C{tag}_{col}", me)
            ob.location.x = i * STEP3
            scn.collection.objects.link(ob)
    w = bpy.data.worlds.get("B3C_World") or bpy.data.worlds.new("B3C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.62, 0.52, 0.42, 1.0)
    bg.inputs[1].default_value = 0.9
    scn.world = w
    for name, energy, colour, rot in (("key", 4.4, (1.0, 0.94, 0.84), (52, 0, -38)), ("rim", 3.6, (1.0, 0.8, 0.55), (68, 0, 145)),
                                      ("fill", 2.0, (0.75, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B3C_" + name, bpy.data.lights.new("B3C_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B3C_Cam", bpy.data.cameras.new("B3C_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run(closeups=False):
    scn, cam = build()
    scn.render.resolution_x, scn.render.resolution_y = 2400, 800
    aim(cam, V((STEP3 * 2, 0, 3.4)), V((0, -64, 8.0)), 30)
    scn.render.filepath = os.path.join(OUT3, "Boss3_ABCDE.png")
    bpy.ops.render.render(write_still=True)
    if closeups:
        scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
        for i, (tag, _) in enumerate(BOSSES):
            aim(cam, V((i * STEP3, -0.3, 3.0)), V((-6.0, -15.5, 3.8)), 50)
            scn.render.filepath = os.path.join(OUT3, f"Boss3_{tag}.png")
            bpy.ops.render.render(write_still=True)
    print("rendered boss3 concepts")


if not globals().get("B3C_HELPERS_ONLY"):
    run(bool(globals().get("B3C_CLOSEUPS")))
