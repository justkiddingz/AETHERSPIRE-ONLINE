"""
Aetherspire Online - Floor 6 boss, THREE fantasy concepts (user 2026-12-07: "let me choose"). No animals, no skulls.
Low-poly faceted, front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
  A  STORMBINDER ARCHMAGE  - tall hooded sorcerer, staff with a caged storm, great astrolabe behind
  B  ENGINE COLOSSUS       - stone and copper titan of the lightning engine, storm core in the chest, rods on its back
  C  THUNDER ASURA         - four-armed storm god, two war hammers, a ring of war drums behind
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss6_concepts.py", encoding="utf-8").read(), {})
Scene "Boss6Concepts"; renders Floor6Storm/Boss_A.png, Boss_B.png, Boss_C.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["KIT_RENDER"] = []
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "storm_kit.py"), encoding="utf-8").read(), _ns)
V = Vector
_b5 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss5_concepts.py"), encoding="utf-8").read().replace("\r\n", "\n")
exec(_b5.split("# ---------------------------------------------------------------- shape helpers")[1]
     .split("# ---------------------------------------------------------------- A  FORGE TYRANT")[0], _ns)
OUT6 = os.path.join(REPO, "Assets", "Blender", "Floor6Storm")
V = Vector

PAL.update({"robe": hexc("3D2C80"), "robeD": hexc("231954"), "robeL": hexc("6B52BE"), "ink": hexc("141226"),
            "skinS": hexc("5E7FC8"), "skinSD": hexc("3C5698"), "mane": hexc("DCEBFF"), "drum": hexc("8E2F4E"),
            "drumS": hexc("EAD9B8"), "hero": hexc("7FA8C8"), "ob": hexc("2A2840")})


def zap(acc, rng, a, b, r=0.07, jitter=0.35, n=6):
    a, b = V(a), V(b)
    pts = [a] + [a.lerp(b, i / n) + V((rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter) * 0.5,
                                       rng.uniform(-jitter, jitter))) for i in range(1, n)] + [b]
    limb(acc, "arc", pts, [r] * n + [r * 0.4], 4)
    limb(acc, "arcCore", [p + V((0, -r, 0)) for p in pts], [r * 0.4] * n + [r * 0.15], 4)


def dais6(acc, rng):
    spun_at(acc, "slateD", 0, 0, [(4.6, -0.5), (4.4, 0.0), (0.0, 0.0)], segs=12)
    ring(acc, "copper", (0, 0, 0.02), 3.5, 0.07, 36, math.pi / 2)
    ring(acc, "arc", (0, 0, 0.02), 2.3, 0.045, 30, math.pi / 2)
    for k in range(12):
        a = k * math.tau / 12
        if math.sin(a) > -0.2:
            rune_stone(acc, math.cos(a) * 4.5, math.sin(a) * 4.5, rng.uniform(0.7, 1.3), 0.5, a + math.pi / 2)


# ---------------------------------------------------------------- A  STORMBINDER ARCHMAGE
def archmage(acc, rng):
    # long robe: layered panels down to the floor
    for k in range(12):
        a = k * math.tau / 12 + 0.26
        out = V((math.sin(a), -math.cos(a) * 0.8, 0))
        tan = V((math.cos(a), math.sin(a) * 0.8, 0))
        top = V((0, 0, 4.0)) + out * 0.5
        low = V((0, 0, 0.12 + (k % 3) * 0.14)) + out * (1.75 + 0.2 * (k % 2))
        plate(acc, "robe" if k % 2 else "robeD", [top - tan * 0.2, top + tan * 0.2, low + tan * 0.52, low + out * 0.12, low - tan * 0.52], 0.09)
        limb(acc, "copper", [low + tan * 0.5 + out * 0.06, low + out * 0.18, low - tan * 0.5 + out * 0.06], [0.05] * 3, 4)
    plate(acc, "robeL", [(-0.36, -0.55, 4.0), (0.36, -0.55, 4.0), (0.62, -1.52, 0.5), (0, -1.66, 0.12), (-0.62, -1.52, 0.5)], 0.1)
    for k, z in enumerate((3.1, 2.2, 1.35)):
        p = V((0, -0.55 - (4.0 - z) * 0.29 - 0.1, z))
        plate(acc, "goldY", [p + V((0, 0, 0.25)), p + V((0.18, 0, 0)), p + V((0, 0, -0.25)), p + V((-0.18, 0, 0))], 0.07)
    # belt, chest
    ring(acc, "copperL", (0, 0, 4.05), 0.56, 0.12, 12, math.pi / 2)
    limb(acc, "robe", [(0, 0, 4.0), (0, 0, 4.7), (0, -0.05, 5.4)], [0.52, 0.55, 0.78], 8)
    plate(acc, "verd", [(0, -0.82, 5.5), (0.5, -0.66, 5.2), (0, -0.78, 4.45), (-0.5, -0.66, 5.2)], 0.14)
    rock(acc, "arc", (0, -0.9, 5.02), 0.2, (0.8, 0.6, 1.25), seed=2)
    # mantle and high collar
    for sx in (-1, 1):
        rock(acc, "robeD", (sx * 0.95, 0.0, 5.5), 0.6, (1.25, 1.0, 0.7), seed=3 + sx)
        plate(acc, "copper", [(sx * 0.55, -0.55, 5.75), (sx * 1.75, -0.4, 5.55), (sx * 2.05, -0.35, 5.05), (sx * 1.0, -0.68, 5.3)], 0.12)
        plate(acc, "robe", [(sx * 0.3, 0.25, 5.55), (sx * 1.25, 0.35, 5.8), (sx * 1.5, 0.55, 7.15), (sx * 0.55, 0.45, 6.5)], 0.12)
        limb(acc, "copperL", [(sx * 1.25, 0.3, 5.82), (sx * 1.5, 0.5, 7.17), (sx * 0.55, 0.4, 6.52)], [0.05] * 3, 4)
    # head: deep hood, burning eyes, long white beard, crown spikes
    rock(acc, "robeD", (0, 0.02, 6.2), 0.55, (1.0, 1.0, 1.1), seed=5)
    rock(acc, "ink", (0, -0.34, 6.15), 0.35, (0.95, 0.6, 1.05), seed=6, jit=0.02)
    for sx in (-1, 1):
        rock(acc, "arcCore", (sx * 0.14, -0.56, 6.24), 0.07, (1.6, 0.5, 0.6), seed=1, jit=0.0)
        limb(acc, "robe", [(sx * 0.05, -0.38, 6.78), (sx * 0.43, -0.42, 6.45), (sx * 0.42, -0.38, 5.82)], [0.13, 0.13, 0.08], 5)
    for k, (x, ln) in enumerate(((-0.2, 0.8), (0.0, 1.25), (0.2, 0.85))):
        spike(acc, "mane", (x, -0.52, 5.95), (x * 1.4, -0.82, 5.95 - ln), 0.17)
    ring(acc, "goldY", (0, 0.0, 6.62), 0.45, 0.06, 12, math.pi / 2)
    for a, h in ((0.0, 1.0), (0.9, 0.65), (-0.9, 0.65), (2.0, 0.5), (-2.0, 0.5)):
        base = V((math.sin(a) * 0.43, -math.cos(a) * 0.43, 6.62))
        spike(acc, "copperL", base, base + V((math.sin(a) * 0.25, -math.cos(a) * 0.25, h)), 0.11)
    # arms with wide sleeves
    limb(acc, "robe", [(1.15, 0, 5.3), (1.95, -0.35, 4.5), (2.3, -1.0, 4.35)], [0.32, 0.34, 0.55])
    limb(acc, "robe", [(-1.15, 0, 5.3), (-2.0, -0.35, 4.75), (-2.45, -0.95, 5.1)], [0.32, 0.34, 0.55])
    rock(acc, "skinS", (2.36, -1.2, 4.35), 0.22, seed=7)
    rock(acc, "skinS", (-2.55, -1.12, 5.2), 0.22, seed=8)
    for k in range(4):
        spike(acc, "skinS", (-2.55 - 0.13 * (k - 1.5), -1.2, 5.3), (-2.62 - 0.3 * (k - 1.5), -1.4, 5.75), 0.06)
    # staff with a caged storm
    limb(acc, "woodSD", [(2.4, -1.28, 0.05), (2.4, -1.28, 6.5)], [0.13, 0.13], 8)
    for z in (0.5, 3.2, 5.6):
        ring(acc, "copper", (2.4, -1.28, z), 0.17, 0.07, 8, math.pi / 2)
    c = V((2.4, -1.28, 7.45))
    rock(acc, "arc", c, 0.46, seed=2, jit=0.06)
    rock(acc, "arcCore", c + V((0, -0.34, 0)), 0.2, seed=3)
    ring(acc, "copperL", c, 0.85, 0.07, 24, 0.0)
    ring(acc, "copper", c, 0.85, 0.07, 24, math.pi / 2)
    for sx in (-1, 1):
        limb(acc, "copper", [(2.4, -1.28, 6.45), (2.4 + sx * 0.75, -1.28, 6.95), (2.4 + sx * 0.5, -1.28, 8.2)], [0.1, 0.08, 0.02], 6)
    zap(acc, rng, c, (3.8, -1.3, 8.7), 0.06, 0.3)
    zap(acc, rng, c, (1.2, -1.3, 8.9), 0.05, 0.3)
    zap(acc, rng, (-2.65, -1.35, 5.75), (-3.5, -1.5, 7.2), 0.07, 0.3)
    zap(acc, rng, (-2.7, -1.35, 5.4), (-3.9, -1.2, 3.4), 0.06, 0.35)
    # the astrolabe on the back
    hub = V((0, 1.0, 5.9))
    limb(acc, "copper", [(0, 0.5, 5.0), hub], [0.2, 0.2], 6)
    ring(acc, "copperL", hub, 2.7, 0.13, 44, 0.0)
    ring(acc, "verd", hub + V((0, 0.12, 0)), 2.15, 0.09, 36, 0.0)
    ring(acc, "copper", hub, 2.45, 0.07, 36, 1.1)
    for k in range(12):
        a = k * math.tau / 12
        out = V((math.sin(a), 0, math.cos(a)))
        rock(acc, "arc" if k % 3 == 0 else "goldY", hub + out * 2.7, 0.22 if k % 3 == 0 else 0.13, seed=k)
        if k % 3 == 0:
            spike(acc, "copperL", hub + out * 2.85, hub + out * 3.6, 0.14)


# ---------------------------------------------------------------- B  ENGINE COLOSSUS
def colossus(acc, rng):
    for sx in (-1, 1):
        limb(acc, "slateD", [(sx * 0.9, 0.1, 2.7), (sx * 1.35, -0.2, 1.5), (sx * 1.4, 0.0, 0.5)], [0.6, 0.5, 0.55])
        rock(acc, "slate", (sx * 1.45, -0.15, 0.42), 0.78, (1.05, 1.35, 0.6), seed=3 + sx)
        rock(acc, "slateL", (sx * 1.4, -0.45, 1.55), 0.52, (1, 0.8, 1.2), seed=5 + sx)
        ring(acc, "copper", (sx * 1.38, -0.08, 1.0), 0.58, 0.12, 12, math.pi / 2)
        rock(acc, "arc", (sx * 1.42, -0.9, 1.55), 0.17, seed=2)
    rock(acc, "slateD", (0, 0.1, 2.95), 0.95, (1.3, 0.95, 0.7), seed=9)
    ring(acc, "copperL", (0, 0.05, 2.95), 1.2, 0.17, 18, math.pi / 2)
    plate(acc, "bannerX", [(-0.6, -1.15, 2.9), (0.6, -1.15, 2.9), (0.5, -1.3, 1.5), (0, -1.35, 1.1), (-0.5, -1.3, 1.5)], 0.12)
    plate(acc, "goldY", [(0, -1.3, 2.55), (0.25, -1.36, 2.15), (0, -1.4, 1.75), (-0.25, -1.36, 2.15)], 0.08)
    # huge torso with the storm core in an open cage
    rock(acc, "slate", (0, 0.45, 4.3), 1.6, (1.45, 0.9, 1.1), seed=11)
    for sx in (-1, 1):
        rock(acc, "slateL", (sx * 1.5, -0.25, 4.75), 1.0, (1.0, 0.85, 1.0), seed=13 + sx)
    core = V((0, -1.1, 4.35))
    rock(acc, "arc", core, 0.72, seed=2, jit=0.05)
    rock(acc, "arcCore", core + V((0, -0.55, 0)), 0.32, seed=3)
    ring(acc, "copperL", core + V((0, -0.2, 0)), 1.05, 0.17, 20, 0.0)
    ring(acc, "copper", core + V((0, -0.35, 0)), 0.9, 0.07, 18, 0.9)
    for k in range(8):
        a = k * math.tau / 8
        box(acc, "copper", tuple(core + V((math.sin(a) * 1.18, -0.2, math.cos(a) * 1.18))), (0.28, 0.35, 0.28), roty=a)
    # small armoured head sunk between the shoulders
    rock(acc, "slateD", (0, -0.45, 5.9), 0.55, (1.0, 0.95, 0.9), seed=19)
    plate(acc, "copper", [(-0.6, -0.95, 6.12), (0, -1.14, 5.95), (0.6, -0.95, 6.12), (0.38, -0.82, 6.55), (-0.38, -0.82, 6.55)], 0.16)
    box(acc, "arcCore", (0, -1.02, 5.82), (0.62, 0.1, 0.12))
    spike(acc, "copperL", (0, -0.75, 6.45), (0, -0.85, 7.35), 0.16)
    box(acc, "slate", (0, -0.9, 5.45), (0.7, 0.35, 0.5), taper=0.7)
    # shoulders + lightning rods + back gear
    for sx in (-1, 1):
        rock(acc, "slate", (sx * 2.7, 0.1, 5.35), 1.15, (1.1, 1.05, 0.85), seed=23 + sx)
        ring(acc, "copperL", (sx * 2.75, -0.9, 5.3), 0.45, 0.1, 10, 0.0)
        rock(acc, "arc", (sx * 2.75, -0.95, 5.3), 0.24, seed=4)
        base = V((sx * 2.5, 0.35, 6.0))
        top = base + V((sx * 0.55, 0.1, 2.5))
        limb(acc, "copper", [base, top], [0.2, 0.12], 7)
        for k in range(5):
            p = base.lerp(top, 0.15 + k * 0.15)
            ring(acc, "copperL", p, 0.42 - k * 0.04, 0.08, 12, math.pi / 2)
        rock(acc, "arc", top + V((0, 0, 0.25)), 0.3, seed=5)
    zap(acc, rng, (-3.05, 0.4, 8.75), (3.05, 0.4, 8.75), 0.09, 0.55, 10)
    hub = V((0, 1.7, 5.2))
    ring(acc, "copper", hub, 2.3, 0.3, 30, 0.0)
    ring(acc, "verd", hub, 0.9, 0.2, 18, 0.0)
    for k in range(12):
        a = k * math.tau / 12
        out = V((math.sin(a), 0, math.cos(a)))
        box(acc, "copperL", tuple(hub + out * 2.75), (0.55, 0.45, 0.55), roty=a)
        if k % 2 == 0:
            limb(acc, "copper", [hub + out * 0.9, hub + out * 2.3], [0.13, 0.13], 5)
    # arms down to the ground: coil-wound forearms, great fists
    for sx in (-1, 1):
        elbow = V((sx * 3.55, -0.2, 3.55))
        wrist = V((sx * 3.75, -1.05, 1.65))
        limb(acc, "slateD", [(sx * 2.85, 0.05, 5.0), elbow], [0.55, 0.45])
        rock(acc, "copper", elbow, 0.55, seed=27 + sx)
        limb(acc, "slate", [elbow, wrist], [0.55, 0.8])
        for k in range(4):
            p = elbow.lerp(wrist, 0.25 + k * 0.2)
            ring(acc, "copperL" if k % 2 else "copper", p, 0.62 + k * 0.07, 0.11, 14, math.pi / 2 - 0.4)
        rock(acc, "slateL", (sx * 3.8, -1.3, 0.8), 0.9, (1.05, 1.1, 0.95), seed=29 + sx)
        for k in range(3):
            box(acc, "copper", (sx * 3.8 + (k - 1) * 0.46, -2.22, 0.85), (0.34, 0.2, 0.5))
        crack(acc, [(sx * 3.5, -1.3, 2.9), (sx * 3.9, -1.55, 2.4), (sx * 3.6, -1.8, 1.9)], 0.06, "arc")
        zap(acc, rng, (sx * 3.9, -2.0, 1.4), (sx * 4.9, -1.9, 0.1), 0.06, 0.25, 5)
    crack(acc, [(-1.9, -1.05, 3.6), (-1.35, -1.15, 3.9), (-1.2, -1.1, 4.4)], 0.07, "violet")
    crack(acc, [(1.95, -1.05, 5.2), (1.5, -1.2, 4.9), (1.25, -1.18, 4.5)], 0.07, "violet")


# ---------------------------------------------------------------- C  THUNDER ASURA
def asura(acc, rng):
    for sx, fy in ((-1, -0.45), (1, 0.25)):
        knee = V((sx * 1.05, fy * 0.8, 1.85))
        limb(acc, "robeD", [(sx * 0.45, 0.05, 3.2), knee, (sx * 1.15, fy, 0.65)], [0.55, 0.5, 0.26])
        limb(acc, "copper", [(sx * 1.13, fy * 0.95, 1.0), (sx * 1.17, fy, 0.3)], [0.32, 0.34])
        box(acc, "skinSD", (sx * 1.17, fy - 0.2, 0.17), (0.6, 0.95, 0.34), taper=0.8)
        ring(acc, "goldY", (sx * 1.15, fy, 0.75), 0.32, 0.08, 10, math.pi / 2)
    # sash and war skirt
    ring(acc, "goldY", (0, 0, 3.35), 0.72, 0.17, 14, math.pi / 2)
    plate(acc, "bannerX", [(-0.45, -0.78, 3.3), (0.45, -0.78, 3.3), (0.6, -1.0, 1.7), (0.15, -1.05, 1.95), (0, -1.05, 1.3), (-0.55, -1.0, 1.75)], 0.1)
    for sx in (-1, 1):
        plate(acc, "robe", [(sx * 0.55, -0.55, 3.35), (sx * 1.1, -0.1, 3.35), (sx * 1.65, -0.1, 2.0), (sx * 1.05, -0.55, 2.2)], 0.12)
        limb(acc, "drum", [(sx * 0.65, 0.2, 3.35), (sx * 1.6, 0.5, 2.9), (sx * 2.55, 0.65, 3.35), (sx * 3.2, 0.5, 2.55)], [0.2, 0.17, 0.12, 0.02], 5)
    # torso
    limb(acc, "skinS", [(0, 0.05, 3.35), (0, 0.0, 4.0), (0, -0.05, 4.9)], [0.55, 0.65, 1.05], 8)
    for sx in (-1, 1):
        rock(acc, "skinS", (sx * 0.55, -0.55, 4.8), 0.6, (1.05, 0.75, 0.8), seed=13 + sx)
        crack(acc, [(sx * 0.2, -1.08, 4.4), (sx * 0.65, -1.05, 4.75), (sx * 1.15, -0.85, 4.9)], 0.05, "arc")
        limb(acc, "goldY", [(sx * 1.0, -0.6, 5.35), (sx * 0.12, -1.1, 4.35)], [0.08, 0.08], 5)
    rock(acc, "arc", (0, -1.15, 4.35), 0.23, (1, 0.5, 1), seed=2)
    ring(acc, "goldY", (0, -1.12, 4.35), 0.32, 0.07, 10, 0.0)
    # head: fierce mask, white hair standing up, small horns of copper
    rock(acc, "skinSD", (0, -0.25, 5.85), 0.52, (0.95, 0.95, 1.05), seed=7)
    plate(acc, "copper", [(-0.55, -0.68, 6.08), (0, -0.86, 5.92), (0.55, -0.68, 6.08), (0.32, -0.6, 6.42), (-0.32, -0.6, 6.42)], 0.14)
    for sx in (-1, 1):
        rock(acc, "arcCore", (sx * 0.2, -0.74, 5.87), 0.085, (1.5, 0.5, 0.6), seed=1, jit=0.0)
        spike(acc, "mane", (sx * 0.17, -0.7, 5.58), (sx * 0.26, -0.86, 5.84), 0.07)
        spike(acc, "goldY", (sx * 0.35, -0.55, 6.3), (sx * 0.85, -0.7, 6.95), 0.14)
    box(acc, "ink", (0, -0.72, 5.55), (0.45, 0.08, 0.16))
    for a, h, back in ((0.0, 1.5, 0.35), (0.5, 1.3, 0.45), (-0.5, 1.3, 0.45), (1.0, 1.1, 0.3), (-1.0, 1.1, 0.3), (1.5, 0.9, 0.2),
                       (-1.5, 0.9, 0.2), (0.25, 1.0, 0.9), (-0.25, 1.0, 0.9)):
        base = V((math.sin(a) * 0.38, -0.1, 6.15 + math.cos(a) * 0.2))
        mid = base + V((math.sin(a) * h * 0.45, back * 0.6, math.cos(a) * h * 0.6))
        limb(acc, "mane", [base, mid, mid + V((math.sin(a) * h * 0.5, back * 0.5, h * 0.35))], [0.24, 0.15, 0.01], 6)
    # shoulders and four arms
    for sx in (-1, 1):
        rock(acc, "copper", (sx * 1.38, 0.0, 5.2), 0.52, (1.15, 1.0, 0.8), seed=11 + sx)
        spike(acc, "goldY", (sx * 1.55, 0, 5.45), (sx * 2.15, 0.0, 5.95), 0.17)
        # front arms: war hammers held out low
        e = V((sx * 2.05, -0.35, 4.15))
        h = V((sx * 2.4, -1.2, 3.35))
        limb(acc, "skinS", [(sx * 1.35, -0.05, 5.0), e, h], [0.42, 0.33, 0.26])
        limb(acc, "copper", [e.lerp(h, 0.35), h], [0.36, 0.32])
        rock(acc, "skinSD", h + V((0, -0.1, 0)), 0.33, seed=15 + sx)
        top, bot = h + V((sx * 0.15, -0.18, 1.0)), h + V((-sx * 0.2, -0.18, -2.0))
        limb(acc, "woodSD", [top, bot], [0.11, 0.11], 7)
        head = bot + V((-sx * 0.04, 0, -0.15))
        box(acc, "slateD", tuple(head), (1.35, 0.9, 0.9))
        for dx in (-0.72, 0.72):
            box(acc, "copperL", tuple(head + V((dx, 0, 0))), (0.18, 1.05, 1.05))
            box(acc, "arc", tuple(head + V((dx * 1.14, 0, 0))), (0.06, 0.6, 0.6))
        zap(acc, rng, head, head + V((sx * 1.2, -0.3, 0.9)), 0.06, 0.25, 5)
        # back arms: raised, holding raw lightning
        e2 = V((sx * 2.25, 0.35, 5.7))
        h2 = V((sx * 2.35, -0.15, 6.9))
        limb(acc, "skinSD", [(sx * 1.2, 0.35, 5.05), e2, h2], [0.4, 0.3, 0.22])
        ring(acc, "goldY", (sx * 2.32, -0.06, 6.55), 0.29, 0.08, 10, math.pi / 2)
        rock(acc, "skinS", h2 + V((0, -0.05, 0.1)), 0.28, seed=17 + sx)
        zap(acc, rng, h2 + V((-sx * 0.5, -0.3, -0.7)), h2 + V((sx * 0.8, -0.3, 1.8)), 0.11, 0.3, 7)
    # ring of war drums on a copper frame
    hub = V((0, 1.15, 5.45))
    limb(acc, "copper", [(0, 0.5, 4.6), hub], [0.22, 0.22], 6)
    ring(acc, "copper", hub, 3.15, 0.13, 48, 0.0)
    ring(acc, "goldY", hub, 2.0, 0.07, 36, 0.0)
    for a in (-2.35, -1.55, -0.78, 0.0, 0.78, 1.55, 2.35):
        out = V((math.sin(a), 0, math.cos(a)))
        c = hub + out * 3.2
        limb(acc, "copper", [hub + out * 0.4, hub + out * 2.0], [0.09, 0.09], 5)
        limb(acc, "drum", [c + V((0, 0.35, 0)), c + V((0, -0.35, 0))], [0.62, 0.62], 12)
        limb(acc, "drumS", [c + V((0, -0.35, 0)), c + V((0, -0.42, 0))], [0.55, 0.55], 12)
        ring(acc, "goldY", c + V((0, -0.42, 0)), 0.6, 0.07, 14, 0.0)
        rock(acc, "arc", c + V((0, -0.46, 0)), 0.2, (1, 0.35, 1), seed=3)
    zap(acc, rng, hub + V((-3.0, -0.2, 1.1)), hub + V((-1.1, -0.2, 3.5)), 0.05, 0.25, 6)
    zap(acc, rng, hub + V((3.0, -0.2, 1.1)), hub + V((1.1, -0.2, 3.5)), 0.05, 0.25, 6)


# ---------------------------------------------------------------- scene + renders
BOSSES6 = (("A", archmage), ("B", colossus), ("C", asura))


def render_bosses():
    scn = bpy.data.scenes.get("Boss6Concepts") or bpy.data.scenes.new("Boss6Concepts")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    for i, (tag, fn) in enumerate(BOSSES6):
        rng = random.Random(66)
        acc = Acc("boss6" + tag)
        dais6(acc, rng)
        fn(acc, rng)
        hero(acc, -3.6, -2.9)
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"B6{tag}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"B6{tag}_{col}", me)
            ob.location.x = i * 60.0
            scn.collection.objects.link(ob)
    world = bpy.data.worlds.get("B6_World") or bpy.data.worlds.new("B6_World")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.035, 0.03, 0.09, 1)
    bg.inputs["Strength"].default_value = 1.0
    scn.world = world
    for name, energy, colour, rot in (("key", 4.4, (0.95, 0.93, 1.0), (52, 0, -38)), ("rim", 4.5, (0.45, 0.8, 1.0), (68, 0, 145)),
                                      ("fill", 2.4, (0.8, 0.65, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("B6_" + name, bpy.data.lights.new("B6_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        scn.collection.objects.link(sun)
    cam = bpy.data.objects.new("B6_Cam", bpy.data.cameras.new("B6_Cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.lens = 54
    scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
    for i, (tag, fn) in enumerate(BOSSES6):
        target = V((i * 60.0, 0, 4.1))
        cam.location = target + V((-6.2, -22.5, 2.4))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(OUT6, f"Boss_{tag}.png")
        bpy.ops.render.render(write_still=True)
    print("rendered bosses")


if not globals().get("B6_HELPERS_ONLY"):
    render_bosses()
