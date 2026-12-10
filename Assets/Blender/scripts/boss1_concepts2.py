"""
Aetherspire Online - Floor 1 boss REWORK, round 2: FIVE NEW concepts (user 2026-12-11 rejected round 1: hydra / nine-tail fox / wyrm / ghost stag /
knight). New silhouettes only; richer detail, gold trim + cyan crystals like the F1 monster lineup. Front = -Y, metres (x 2.85 = studs).
  A  VERDANT DRAKE       - classic four-legged winged forest dragon, crystal spine, antler horns, thorn-club tail
  B  JADE QILIN          - scaled dragon-headed hooved beast, leaf-flame mane, whiskers, gold horns
  C  THORN GRIFFIN       - eagle front, lion back, huge layered feather wings (teal -> gold tips)
  D  ANTLER BEETLE KING  - armoured giant beetle, antler-branch mandibles, crystal carapace, six legs
  E  CENTAUR WARDEN      - stag-bodied archer knight with a living antler bow and leaf cape
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss1_concepts2.py", encoding="utf-8").read(), {})
Scene "Boss1Concepts2"; renders Boss1Rework/Boss1_v2_ABCDE.png (+ Boss1_v2_<tag>.png with B1_CLOSEUPS)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B1_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss1_concepts.py"), encoding="utf-8").read(), _ns)
V = Vector
OUT1 = os.path.join(REPO, "Assets", "Blender", "Boss1Rework")

PAL.update({
    "n_scale": hexc("3E9A55"), "n_scaleD": hexc("1F5A3A"), "n_scaleL": hexc("7FD36A"), "n_belly": hexc("E6CF8E"),
    "n_gold": hexc("E3AE45"), "n_goldD": hexc("A8782A"), "n_ivory": hexc("EFE3BC"), "n_crys": hexc("62F0DC"),
    "n_wing": hexc("63C98E"), "n_wingD": hexc("2F8E64"), "n_hide": hexc("B98B4F"), "n_hideD": hexc("7C5632"),
    "n_plA": hexc("2E8C8A"), "n_plB": hexc("63D6B8"), "n_plC": hexc("F4EBC8"), "n_chit": hexc("1F6A4A"), "n_chitD": hexc("123D2C"),
    "n_flame": hexc("A8FF6A"), "n_flameG": hexc("FFE05A"), "n_wood": hexc("6B4A30"), "n_moss": hexc("78A85A"),
    "n_hoof": hexc("2A2218"),
})
GLOW.update({"n_crys", "n_flame", "n_flameG"})


def claw(acc, p, d, n=3, col="n_ivory", L=0.55, spread=0.28):
    for k in range(n):
        o = (k - (n - 1) / 2) * spread
        spike(acc, col, p + P(o, 0, 0), p + d * L + P(o * 1.4, 0, 0), 0.07)


def leg(acc, col, pts, radii, foot="n_hoof", fs=0.3):
    limb(acc, col, pts, radii, 6)
    rock(acc, foot, V(pts[-1]) + P(0, -0.08, 0.05), fs, (1.0, 1.3, 0.6), seed=2, jit=0.03)


def ridge(acc, col, pts, r=0.05):
    limb(acc, col, pts, [r] * len(pts), 4)


# ---------------------------------------------------------------- A  VERDANT DRAKE
def drake(acc, rng):
    rock(acc, "n_scale", (0, -0.9, 3.3), 1.55, (1.0, 1.3, 1.05), sub=2, jit=0.05, seed=2)
    rock(acc, "n_scale", (0, 0.9, 3.2), 1.55, (0.95, 1.5, 0.95), sub=2, jit=0.05, seed=3)
    rock(acc, "n_scaleD", (0, 2.6, 3.1), 1.25, (0.9, 1.25, 0.9), seed=4)
    rock(acc, "n_belly", (0, 0.1, 2.35), 1.15, (0.75, 2.8, 0.55), seed=5)
    for k in range(7):                                       # belly plates
        ridge(acc, "n_goldD", [P(-0.78, -2.0 + k * 0.7, 2.25), P(0, -2.0 + k * 0.7, 1.75), P(0.78, -2.0 + k * 0.7, 2.25)], 0.04)
    limb(acc, "n_scale", [P(0, -1.8, 3.9), P(0, -2.9, 4.9), P(0, -3.1, 6.1), P(0, -3.8, 7.0)], [0.9, 0.72, 0.6, 0.5], 8)
    limb(acc, "n_belly", [P(0, -2.2, 3.4), P(0, -3.3, 4.6), P(0, -3.55, 5.9)], [0.45, 0.38, 0.3], 6)
    H = P(0, -4.3, 7.1)
    rock(acc, "n_scale", H, 0.72, (0.9, 1.35, 0.8), sub=2, jit=0.04, seed=6)
    limb(acc, "n_scaleL", [H + P(0, -0.4, -0.05), H + P(0, -1.45, -0.3)], [0.48, 0.3], 7)
    limb(acc, "n_scaleD", [H + P(0, -0.25, -0.42), H + P(0, -1.3, -0.62)], [0.32, 0.15], 5)
    rock(acc, "n_flame", H + P(0, -0.85, -0.45), 0.2, (1.2, 1.4, 0.5), seed=3, jit=0.0)
    for sx in (-1, 1):
        for k in range(3):
            spike(acc, "n_ivory", H + P(sx * 0.27, -0.9 - k * 0.14, -0.28), H + P(sx * 0.3, -0.86 - k * 0.14, -0.78), 0.05)
        antler(acc, "n_ivory", H + P(sx * 0.28, 0.2, 0.45), P(sx * 0.45, 0.85, 0.6), 2.4, 0.15, 2, side=sx, tipcol="n_crys", lift=0.2)
        for k in range(3):
            leaf(acc, "n_gold", H + P(sx * 0.55, 0.05 + k * 0.25, -0.1), P(sx * 0.8, 0.7, 0.1 - k * 0.25), 1.0 - k * 0.15, 0.4, up=P(0, 0, 1))
    eyes(acc, H + P(0, -0.66, 0.24), 0.34, 0.11)
    for k in range(10):                                      # crystal spine + moss
        y = -2.2 + k * 0.62
        z = 4.55 + (0.2 if 2 < k < 7 else 0) - abs(k - 5) * 0.02
        crystal(acc, 0, y, z - 0.25, 1.0 + 0.4 * math.sin(k * 0.8) ** 2, 0.34, "n_crys", (0.0, 0.18))
        if k % 3 == 1:
            rock(acc, "n_moss", (0, y + 0.1, z - 0.2), 0.55, (1.2, 1.0, 0.35), seed=k)
    for sx in (-1, 1):                                       # wings
        sh = P(sx * 1.0, -0.5, 4.5)
        W = sh + P(sx * 3.7, 0.0, 2.8)
        limb(acc, "n_scaleD", [sh, sh + P(sx * 1.8, -0.2, 1.6), W], [0.34, 0.26, 0.17], 6)
        tips = [W + P(sx * 2.4, 1.0, 1.1), W + P(sx * 3.0, 2.4, -0.7), W + P(sx * 2.2, 3.6, -2.4), W + P(sx * 0.9, 4.0, -3.7)]
        for t in tips:
            limb(acc, "n_scaleD", [W, W.lerp(t, 0.55) + P(0, 0, 0.15), t], [0.11, 0.07, 0.02], 5)
        body_pt = P(sx * 1.2, 2.0, 3.6)
        chain = [W] + tips + [body_pt]
        for a, b in zip(chain, chain[1:]):
            plate(acc, "n_wing", [sh + (W - sh) * 0.0 + (a - sh) * 0.0 + a, b, sh.lerp(body_pt, 0.45)], 0.04) if False else plate(acc, "n_wing", [a, b, W.lerp(body_pt, 0.5)], 0.05)
        for t in tips:
            ridge(acc, "n_crys", [W.lerp(t, 0.15), W.lerp(t, 0.9)], 0.03)
        spike(acc, "n_ivory", W, W + P(sx * 0.5, -0.5, 0.7), 0.1)
    for sx in (-1, 1):                                       # legs
        leg(acc, "n_scale", [P(sx * 1.15, -1.3, 3.1), P(sx * 1.35, -1.9, 1.75), P(sx * 1.15, -2.3, 0.3)], [0.62, 0.45, 0.3], "n_scaleD", 0.38)
        claw(acc, P(sx * 1.15, -2.7, 0.25), P(0, -1, 0), 3, L=0.6)
        leg(acc, "n_scale", [P(sx * 1.25, 2.7, 3.1), P(sx * 1.6, 3.5, 1.7), P(sx * 1.2, 3.0, 0.3)], [0.8, 0.5, 0.33], "n_scaleD", 0.4)
        claw(acc, P(sx * 1.2, 2.55, 0.25), P(0, -1, 0), 3, L=0.6)
        for k in range(3):
            ridge(acc, "n_gold", [P(sx * 1.4, -1.1 + k * 0.2, 3.7), P(sx * 1.5, -1.2 + k * 0.2, 2.8)], 0.05)
    tail = [P(0, 3.5, 3.0), P(0, 5.1, 2.6), P(0, 6.7, 1.9), P(1.0, 8.0, 1.3), P(2.2, 8.5, 0.9)]
    limb(acc, "n_scale", tail, [0.85, 0.6, 0.42, 0.28, 0.2], 7)
    rock(acc, "n_wood", tail[-1] + P(0.3, 0.3, 0.2), 0.55, (1, 1.2, 1), seed=4)
    for k in range(7):
        a = k * TAU / 7
        spike(acc, "n_thorn", tail[-1] + P(0.3, 0.3, 0.2), tail[-1] + P(0.3 + math.cos(a) * 1.0, 0.3 + math.sin(a) * 1.0, 0.2 + 0.2), 0.12) if "n_thorn" in PAL else spike(acc, "w_thorn", tail[-1] + P(0.3, 0.3, 0.2), tail[-1] + P(0.3 + math.cos(a) * 1.0, 0.3 + math.sin(a) * 1.0, 0.4), 0.12)


# ---------------------------------------------------------------- B  JADE QILIN
def qilin(acc, rng):
    rock(acc, "n_scale", (0, -0.7, 3.0), 1.3, (0.95, 1.25, 1.0), sub=2, jit=0.05, seed=2)
    rock(acc, "n_scale", (0, 0.7, 2.95), 1.3, (0.9, 1.5, 0.95), sub=2, jit=0.05, seed=3)
    rock(acc, "n_scaleD", (0, 2.2, 2.9), 1.15, (0.95, 1.1, 0.95), seed=4)
    rock(acc, "n_belly", (0, 0.4, 2.3), 1.05, (0.7, 2.2, 0.5), seed=5)
    for r_ in range(4):                                      # gold scale rows on the flanks
        for k in range(8):
            for sx in (-1, 1):
                y = -1.4 + k * 0.55 + (r_ % 2) * 0.27
                z = 3.5 - r_ * 0.38
                plate(acc, "n_gold" if (k + r_) % 2 else "n_goldD", [P(sx * 1.28, y, z + 0.2), P(sx * 1.36, y + 0.25, z), P(sx * 1.28, y, z - 0.2), P(sx * 1.2, y - 0.25, z)], 0.05)
    limb(acc, "n_scale", [P(0, -1.5, 3.6), P(0, -2.4, 4.7), P(0, -3.0, 5.7)], [0.85, 0.65, 0.5], 8)
    H = P(0, -3.55, 6.15)
    rock(acc, "n_scale", H, 0.7, (0.9, 1.3, 0.85), sub=2, jit=0.04, seed=6)
    limb(acc, "n_scaleL", [H + P(0, -0.4, -0.12), H + P(0, -1.4, -0.35)], [0.5, 0.32], 7)
    rock(acc, "n_scaleD", H + P(0, -1.45, -0.3), 0.3, (1.1, 0.8, 0.8), seed=3)
    for sx in (-1, 1):
        rock(acc, "n_ink" if "n_ink" in PAL else "w_ink", H + P(sx * 0.1, -1.7, -0.3), 0.07, seed=1, jit=0.0)
        limb(acc, "n_flameG", [H + P(sx * 0.3, -1.3, -0.25), H + P(sx * 1.4, -1.5, -0.7), H + P(sx * 2.3, -0.7, -1.4), H + P(sx * 2.9, 0.4, -1.1)], [0.05, 0.045, 0.035, 0.015], 4)   # whiskers
        antler(acc, "n_gold", H + P(sx * 0.25, 0.1, 0.5), P(sx * 0.35, 0.35, 1.0), 2.2, 0.13, 2, side=sx, tipcol="n_flame", lift=0.3)
        plate(acc, "n_scaleL", [H + P(sx * 0.3, 0.2, 0.2), H + P(sx * 1.2, 0.5, 0.1), H + P(sx * 0.5, 0.0, -0.2)], 0.06)
    eyes(acc, H + P(0, -0.58, 0.26), 0.34, 0.11, "n_flameG")
    for k in range(14):                                      # leaf-flame mane down neck + back
        t = k / 13.0
        p = P(0, -3.0 + t * 5.0, 5.9 - t * 2.4 - (0.2 if t > 0.4 else 0) + (0.3 if t > 0.5 else 0))
        leaf(acc, "n_flame" if k % 2 else "n_flameG", p, P(0, 0.55, 0.9 - t * 0.2), 1.5 - t * 0.5, 0.55, up=P(1, 0, 0))
    for sx in (-1, 1):
        leg(acc, "n_scale", [P(sx * 0.7, -0.9, 2.6), P(sx * 0.72, -1.2, 1.4), P(sx * 0.65, -1.2, 0.35)], [0.4, 0.27, 0.2], "n_hoof", 0.3)
        leg(acc, "n_scale", [P(sx * 0.85, 2.2, 2.6), P(sx * 1.0, 2.8, 1.4), P(sx * 0.7, 2.4, 0.35)], [0.5, 0.3, 0.2], "n_hoof", 0.3)
        for yy in (-1.2, 2.4):
            for k in range(4):
                leaf(acc, "n_flame", P(sx * 0.65, yy, 0.45), P(sx * (k - 1.5) * 0.35, 0.4, 0.8), 0.75, 0.3, up=P(0, 1, 0))
        ridge(acc, "n_flameG", [P(sx * 1.35, -0.8, 3.75), P(sx * 1.4, 0.8, 3.7), P(sx * 1.35, 2.2, 3.6)], 0.04)
    for k in range(7):                                       # tail plume
        a = (k - 3) * 0.28
        leaf(acc, "n_flame" if k % 2 else "n_flameG", P(0, 3.1, 3.3), P(math.sin(a) * 1.0, 0.9, -0.15 - abs(a) * 0.4), 3.0 - abs(k - 3) * 0.25, 0.8, up=P(0, 0, 1))


# ---------------------------------------------------------------- C  THORN GRIFFIN
def griffin(acc, rng):
    rock(acc, "n_plA", (0, -0.9, 3.7), 1.45, (0.95, 1.2, 1.15), sub=2, jit=0.05, seed=2)
    rock(acc, "n_hide", (0, 1.0, 3.0), 1.4, (0.9, 1.7, 0.95), sub=2, jit=0.05, seed=3)
    rock(acc, "n_hideD", (0, 2.6, 2.9), 1.15, (0.9, 1.1, 0.9), seed=4)
    for k in range(6):                                       # feather bib
        leaf(acc, "n_plC" if k % 2 else "n_plB", P((k - 2.5) * 0.35, -1.8, 4.6 - abs(k - 2.5) * 0.15), P((k - 2.5) * 0.1, -0.35, -1.0), 1.7, 0.6, up=P(0, 1, 0))
    limb(acc, "n_plA", [P(0, -1.5, 4.4), P(0, -2.2, 5.5)], [0.85, 0.62], 7)
    H = P(0, -2.6, 6.0)
    rock(acc, "n_plA", H, 0.68, (0.95, 1.05, 0.95), sub=2, jit=0.04, seed=5)
    rock(acc, "n_plC", H + P(0, -0.28, 0.15), 0.52, (1.05, 0.9, 0.7), seed=2)
    limb(acc, "n_gold", [H + P(0, -0.45, -0.05), H + P(0, -1.0, -0.12), H + P(0, -1.4, -0.7)], [0.34, 0.24, 0.05], 6)
    limb(acc, "n_goldD", [H + P(0, -0.4, -0.25), H + P(0, -0.9, -0.38)], [0.22, 0.1], 5)
    eyes(acc, H + P(0, -0.55, 0.22), 0.36, 0.11)
    for sx in (-1, 1):
        for k in range(5):                                   # thorn crest + ear plumes
            leaf(acc, "n_plB" if k % 2 else "n_plA", H + P(sx * 0.25, 0.1, 0.45), P(sx * (0.4 + k * 0.1), 0.5 + k * 0.12, 0.6 - k * 0.08), 1.3 - k * 0.12, 0.35, up=P(0, 1, 0))
        antler(acc, "n_ivory", H + P(sx * 0.2, 0.0, 0.62), P(sx * 0.3, 0.1, 1.0), 1.4, 0.1, 1, side=sx, tipcol="n_crys")
    for sx in (-1, 1):
        leg(acc, "n_gold", [P(sx * 0.65, -1.1, 3.0), P(sx * 0.7, -1.6, 1.6), P(sx * 0.65, -1.9, 0.5)], [0.4, 0.28, 0.22], "n_gold", 0.3)
        claw(acc, P(sx * 0.65, -2.1, 0.35), P(0, -1, -0.1), 3, L=0.75, spread=0.3)
        leg(acc, "n_hide", [P(sx * 0.9, 2.4, 2.8), P(sx * 1.1, 3.0, 1.5), P(sx * 0.8, 2.6, 0.3)], [0.58, 0.36, 0.26], "n_hideD", 0.36)
        claw(acc, P(sx * 0.8, 2.2, 0.28), P(0, -1, 0), 3, L=0.55)
        sh = P(sx * 1.0, -0.3, 4.7)                          # wings
        W = sh + P(sx * 2.5, 0.2, 3.2)
        limb(acc, "n_plA", [sh, sh + P(sx * 1.2, 0, 1.9), W], [0.36, 0.28, 0.2], 6)
        T = W + P(sx * 1.4, 0.4, 1.2)
        limb(acc, "n_plA", [W, T], [0.2, 0.1], 5)
        for row, (col, L, w, z0) in enumerate((("n_plA", 2.4, 0.85, 0.0), ("n_plB", 3.4, 0.95, -0.25), ("n_plC", 4.4, 1.0, -0.5))):
            for k in range(9):
                a = k / 8.0
                at = sh.lerp(T, 0.15 + a * 0.85) + P(0, 0.12 * row, z0)
                d = P(sx * (0.55 + a * 0.4), 0.25 + row * 0.1 + a * 0.15, -0.9 - (1 - a) * 0.25 - row * 0.1)
                leaf(acc, col if (k + row) % 3 else "n_gold" if row == 2 else col, at, d, L * (0.55 + 0.45 * math.sin(math.pi * (0.25 + a * 0.6))) , w, up=P(0, 1, 0))
    for k in range(6):                                       # lion tail with leaf tuft
        pass
    limb(acc, "n_hide", [P(0, 3.4, 3.0), P(0, 4.7, 3.2), P(0, 5.8, 4.3), P(0, 6.2, 5.3)], [0.32, 0.26, 0.2, 0.16], 6)
    for k in range(7):
        a = (k - 3) * 0.4
        leaf(acc, "n_plB" if k % 2 else "n_plA", P(0, 6.2, 5.3), P(math.sin(a) * 0.9, 0.5, 0.75 - abs(a) * 0.3), 1.7, 0.55, up=P(0, 1, 0))


# ---------------------------------------------------------------- D  ANTLER BEETLE KING
def beetle(acc, rng):
    rock(acc, "n_chitD", (0, -1.1, 3.1), 1.25, (1.0, 1.0, 0.85), sub=2, jit=0.05, seed=2)
    for sx in (-1, 1):                                       # elytra (wing cases)
        rock(acc, "n_chit", (sx * 0.78, 1.6, 3.7), 1.9, (0.58, 1.45, 0.9), sub=2, jit=0.05, seed=3 + sx)
        ridge(acc, "n_gold", [P(sx * 0.35, -0.4, 4.45), P(sx * 0.55, 1.6, 5.35), P(sx * 0.4, 3.6, 4.4)], 0.06)
        ridge(acc, "n_gold", [P(sx * 1.1, -0.3, 4.0), P(sx * 1.35, 1.6, 4.9), P(sx * 1.1, 3.5, 4.0)], 0.04)
        crystal(acc, sx * 0.9, 1.1, 4.7, 1.2, 0.3, "n_crys", (sx * 0.1, 0.0))
        crystal(acc, sx * 0.7, 2.3, 4.6, 0.9, 0.26, "n_crys", (sx * 0.1, 0.1))
        leaf(acc, "n_wing", P(sx * 0.5, 3.0, 3.4), P(sx * 0.35, 0.6, -0.25), 2.6, 0.9, up=P(0, 0, 1))
    rock(acc, "n_gold", (0, -0.35, 4.05), 0.5, (1.4, 0.7, 0.4), seed=2)
    H = P(0, -2.4, 3.2)
    rock(acc, "n_chit", H, 0.82, (1.1, 0.95, 0.8), sub=2, jit=0.04, seed=4)
    rock(acc, "n_gold", H + P(0, -0.1, 0.5), 0.45, (1.3, 0.8, 0.4), seed=5)
    eyes(acc, H + P(0, -0.7, 0.18), 0.44, 0.15)
    for sx in (-1, 1):
        antler(acc, "n_ivory", H + P(sx * 0.45, -0.5, 0.1), P(sx * 0.15, -1.0, 0.45), 3.4, 0.2, 3, side=-sx * 0.8, tipcol="n_crys", lift=0.5)
        limb(acc, "n_gold", [H + P(sx * 0.4, -0.2, 0.55), H + P(sx * 0.7, -0.1, 1.3), H + P(sx * 0.95, 0.3, 1.9)], [0.05, 0.045, 0.02], 4)
        for k in range(3):
            leaf(acc, "n_flame", H + P(sx * 0.95, 0.3, 1.9), P(sx * (0.3 + k * 0.3), 0.3, 0.8), 0.9, 0.3, up=P(0, 1, 0))
    for sx in (-1, 1):                                       # six legs
        for (y, spread, up) in ((-1.5, 1.0, 1.0), (-0.1, 1.3, 0.8), (1.5, 1.2, 0.5)):
            pts = [P(sx * 0.9, y, 3.1), P(sx * (2.3 + spread * 0.3), y - 0.5, 4.5 + up), P(sx * (3.7 + spread * 0.4), y - 0.9 - up * 0.3, 2.3), P(sx * (4.0 + spread * 0.4), y - 1.1, 0.12)]
            limb(acc, "n_chit", pts, [0.3, 0.26, 0.2, 0.1], 6)
            for k in range(4):
                spike(acc, "n_ivory", pts[2].lerp(pts[3], 0.2 * k + 0.1), pts[2].lerp(pts[3], 0.2 * k + 0.1) + P(sx * 0.35, 0.0, 0.35), 0.06)
            ring(acc, "n_gold", pts[1], 0.3, 0.05, 8, 0.0)
    rock(acc, "n_moss", (0, 1.2, 5.3), 0.7, (1.3, 1.6, 0.3), seed=6)


# ---------------------------------------------------------------- E  CENTAUR WARDEN
def centaur(acc, rng):
    rock(acc, "n_hide", (0, -0.1, 2.95), 1.3, (0.95, 1.35, 0.98), sub=2, jit=0.05, seed=2)
    rock(acc, "n_hide", (0, 1.5, 2.95), 1.3, (0.9, 1.2, 0.95), sub=2, jit=0.05, seed=3)
    rock(acc, "n_hideD", (0, 2.7, 2.9), 1.1, (0.9, 1.0, 0.95), seed=4)
    rock(acc, "n_belly", (0, 0.8, 2.2), 1.0, (0.65, 2.1, 0.5), seed=5)
    for sx in (-1, 1):
        leg(acc, "n_hide", [P(sx * 0.75, -0.9, 2.7), P(sx * 0.78, -1.15, 1.5), P(sx * 0.7, -1.15, 0.35)], [0.42, 0.28, 0.2], "n_hoof", 0.3)
        leg(acc, "n_hide", [P(sx * 0.9, 2.5, 2.7), P(sx * 1.05, 3.1, 1.5), P(sx * 0.75, 2.7, 0.35)], [0.52, 0.32, 0.2], "n_hoof", 0.3)
        ridge(acc, "n_gold", [P(sx * 1.25, -0.6, 3.5), P(sx * 1.3, 1.0, 3.45), P(sx * 1.2, 2.5, 3.3)], 0.05)
    for k in range(7):                                       # leaf blanket + tail
        x = (k - 3) * 0.3
        leaf(acc, "n_scale" if k % 2 else "n_scaleD", P(x, 3.3, 3.2), P(x * 0.3, 0.8, -0.5), 2.6 - abs(k - 3) * 0.2, 0.55, up=P(0, 0, 1))
    leaf(acc, "n_scaleD", P(0, 0.3, 3.95), P(0, 0.2, -1.0), 1.4, 2.4, up=P(1, 0, 0))
    # human torso
    rock(acc, "n_chitD", (0, -1.6, 3.9), 0.95, (1.0, 0.75, 0.8), seed=2)
    rock(acc, "n_chit", (0, -1.7, 5.0), 1.15, (1.05, 0.8, 1.15), sub=2, jit=0.04, seed=3)
    for k in range(3):
        plate(acc, "n_gold" if k == 1 else "n_chitD", [P(-0.85, -2.28, 5.45 - k * 0.45), P(0.85, -2.28, 5.45 - k * 0.45), P(0.75, -2.35, 5.1 - k * 0.45), P(-0.75, -2.35, 5.1 - k * 0.45)], 0.12)
    rock(acc, "n_crys", (0, -2.45, 5.0), 0.26, (1, 0.5, 1.3), seed=2, jit=0.0)
    for sx in (-1, 1):
        rock(acc, "n_gold", (sx * 1.5, -1.7, 5.75), 0.7, (1.0, 0.9, 0.65), seed=3 + sx)
        antler(acc, "n_ivory", P(sx * 1.6, -1.7, 6.05), P(sx * 0.45, 0, 1.0), 1.4, 0.09, 2, side=sx)
    rock(acc, "n_chitD", (0, -1.75, 6.55), 0.58, (0.95, 0.95, 1.05), seed=5)
    box(acc, "w_ink", (0, -2.28, 6.5), (0.55, 0.12, 0.13))
    eyes(acc, (0, -2.36, 6.5), 0.18, 0.06, "n_flameG")
    for sx in (-1, 1):
        antler(acc, "n_gold", P(sx * 0.28, -1.75, 6.95), P(sx * 0.4, 0, 1.0), 1.9, 0.1, 2, side=sx, tipcol="n_crys")
    # bow (antler arc) on the left, drawn right arm
    arc = [P(-3.0, -3.0, 2.9), P(-3.45, -3.3, 4.3), P(-3.5, -3.4, 5.6), P(-3.4, -3.3, 7.0), P(-3.0, -3.0, 8.3)]
    limb(acc, "n_ivory", arc, [0.05, 0.14, 0.17, 0.14, 0.05], 6)
    for z, sx_ in ((3.6, -1), (7.6, -1)):
        spike(acc, "n_ivory", P(-3.5, -3.35, z + (0 if z < 5 else 0)), P(-3.9, -3.6, z + (-0.5 if z < 5 else 0.5)), 0.07)
    rock(acc, "n_crys", arc[0], 0.14, seed=1, jit=0.0)
    rock(acc, "n_crys", arc[-1], 0.14, seed=1, jit=0.0)
    ridge(acc, "n_flame", [arc[0], P(-1.55, -2.7, 5.55), arc[-1]], 0.035)
    limb(acc, "n_chit", [P(-1.5, -1.8, 5.6), P(-2.4, -2.5, 5.7), P(-3.4, -3.3, 5.6)], [0.38, 0.32, 0.26], 7)
    limb(acc, "n_chit", [P(1.4, -1.8, 5.6), P(1.9, -2.7, 5.9), P(-1.5, -2.7, 5.55)], [0.38, 0.32, 0.26], 7)
    limb(acc, "n_wood", [P(-3.6, -3.5, 5.6), P(-1.6, -3.4, 5.58)], [0.05, 0.05], 5)
    spike(acc, "n_flame", P(-1.6, -3.4, 5.58), P(-0.9, -3.4, 5.58), 0.1)
    for k in range(5):                                       # quiver
        spike(acc, "n_ivory", P(0.5 + k * 0.1, -0.9, 6.0), P(0.5 + k * 0.12, -0.8, 7.2), 0.04)
        leaf(acc, "n_plB", P(0.5 + k * 0.12, -0.8, 7.05), P(0, 0, 1), 0.7, 0.3, up=P(1, 0, 0))
    box(acc, "n_wood", (0.7, -0.9, 5.4), (0.5, 0.5, 1.7))
    for k in range(7):                                       # leaf cape
        x = (k - 3) * 0.34
        leaf(acc, "n_scaleD" if k % 2 else "n_scale", P(x, -1.0, 6.0), P(x * 0.3, 0.3, -1.0), 3.0 - abs(k - 3) * 0.3, 0.6, up=P(0, 1, 0))


BOSSES2 = (("A", drake), ("B", qilin), ("C", griffin), ("D", beetle), ("E", centaur))


def build2():
    scn = bpy.data.scenes.get("Boss1Concepts2") or bpy.data.scenes.new("Boss1Concepts2")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES2):
        rng = random.Random(21)
        acc = Acc("b1v2" + tag)
        dais1(acc, rng)
        fn(acc, rng)
        hero(acc, -3.9, -3.4)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B2{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B2{tag}_{col}", me)
            ob.location.x = i * STEP
            scn.collection.objects.link(ob)
    world = bpy.data.worlds.get("B1_World")
    scn.world = world
    for name, energy, colour, rot in (("key", 4.4, (1.0, 0.97, 0.88), (52, 0, -38)), ("rim", 4.2, (0.6, 1.0, 0.8), (68, 0, 145)),
                                      ("fill", 2.4, (0.85, 0.75, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B2_" + name, bpy.data.lights.new("B2_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B2_Cam", bpy.data.cameras.new("B2_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, cam


def run2(closeups=False):
    scn, cam = build2()
    scn.render.resolution_x, scn.render.resolution_y = 2600, 720
    aim(cam, V((2 * STEP, 0, 4.6)), V((0, -88, 8.0)), 40)
    scn.render.filepath = os.path.join(OUT1, "Boss1_v2_ABCDE.png")
    bpy.ops.render.render(write_still=True)
    if closeups:
        scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
        for i, (tag, _) in enumerate(BOSSES2):
            aim(cam, V((i * STEP, 0.3, 4.1)), V((-6.5, -23.5, 3.0)), 50)
            scn.render.filepath = os.path.join(OUT1, f"Boss1_v2_{tag}.png")
            bpy.ops.render.render(write_still=True)
    print("rendered v2")


if not globals().get("B2_HELPERS_ONLY"):
    run2(bool(globals().get("B1_CLOSEUPS")))
