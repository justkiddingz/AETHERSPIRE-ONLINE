"""
Aetherspire Online - Floor 7 boss, THREE concepts (user 2026-12-07: "an angel with golden wings holding a spear and a shield").
Low-poly faceted, front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
  A  VALKYRIE OF THE SPIRE  - agile warrior maiden: winged helm, braid, long spear levelled, tall kite shield
  B  SIX-WINGED SERAPH      - hovering holy being: six wings, flowing gown, sun-disc shield, great star lance
  C  EMPRESS AEGIS          - heavy guardian queen: tower shield planted, upright lance, crown halo, blade wings, cape
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss7_concepts.py", encoding="utf-8").read(), {})
Scene "Boss7Concepts"; renders Floor7Sanctum/Boss_A.png, Boss_B.png, Boss_C.png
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
OUT7 = os.path.join(REPO, "Assets", "Blender", "Floor7Sanctum")
os.makedirs(OUT7, exist_ok=True)
V = Vector

PAL.update({
    "g1": hexc("F6C342"), "g2": hexc("FFDD7A"), "g3": hexc("C58A1E"), "wht": hexc("F4F0E6"), "whtD": hexc("C9C2B2"),
    "skin": hexc("F6CDA8"), "hairG": hexc("FFD56A"), "hairW": hexc("F3EEDD"), "hairR": hexc("C9602E"), "blu": hexc("2E55B0"),
    "bluD": hexc("1D3678"), "crim": hexc("B02E44"), "eye": hexc("3FD6FF"), "lip": hexc("D9707A"), "light7": hexc("FFF1B0"),
    "core7": hexc("FFFDF0"), "marb": hexc("E8E3D6"), "hero": hexc("7FA8C8"), "ob": hexc("2A2840"),
})
GLOW.update({"eye", "light7", "core7"})


def wing(acc, root, sx, size=1.0, lift=1.0, droop=0.0, cols=("g1", "g2", "g3"), n=15, back=0.0):
    """feathered wing: a curved arm bone with three rows of pointed feathers hanging from it"""
    root = V(root)
    bone = [root, root + V((sx * 1.5, back * 0.3, 1.35 * lift)) * 1.0, root + V((sx * 3.1, back * 0.6, 2.15 * lift)),
            root + V((sx * 4.5, back, 1.75 * lift - droop))]
    bone = [root + (p - root) * size for p in bone]

    def on(t):
        k = min(int(t * 3), 2)
        return bone[k].lerp(bone[k + 1], t * 3 - k)

    for row, (col, count, length, width, dy) in enumerate(((cols[0], n, 3.5, 0.34, 0.10), (cols[1], n - 3, 2.1, 0.30, -0.04),
                                                          (cols[2], n - 6, 1.15, 0.27, -0.18))):
        for i in range(count):
            t = i / (count - 1)
            a = math.radians(-98 + 106 * t ** 1.5)
            d = V((sx * math.cos(a), 0, math.sin(a)))
            perp = V((-d.z * sx, 0, d.x * sx))
            L = length * size * (0.62 + 0.55 * math.sin(math.pi * (0.2 + 0.62 * t)))
            w = width * size
            p0 = on(t * (1.0 if row == 0 else 0.92)) + V((0, dy * size + i * 0.006, 0))
            m = p0 + d * L * 0.62
            plate(acc, col, [p0 + perp * w * 0.6, m + perp * w, p0 + d * L, m - perp * w * 0.7, p0 - perp * w * 0.6], 0.07 * size)
    limb(acc, cols[2], bone, [0.26 * size, 0.22 * size, 0.15 * size, 0.05 * size], 7)


def face(acc, z, hair, long_hair=True):
    rock(acc, "skin", (0, -0.05, z), 0.46, (0.9, 0.9, 1.05), sub=2, jit=0.0, seed=1)
    for sx in (-1, 1):
        rock(acc, "eye", (sx * 0.16, -0.44, z + 0.03), 0.065, (1.35, 0.5, 0.8), jit=0.0)
        limb(acc, "g3", [(sx * 0.07, -0.47, z + 0.14), (sx * 0.27, -0.43, z + 0.17)], [0.022, 0.015], 4)
    box(acc, "lip", (0, -0.45, z - 0.2), (0.14, 0.05, 0.05))
    rock(acc, hair, (0, 0.1, z + 0.12), 0.52, (1.02, 0.95, 0.95), jit=0.05, seed=3)
    for sx in (-1, 1):
        limb(acc, hair, [(sx * 0.12, -0.36, z + 0.46), (sx * 0.42, -0.3, z + 0.18), (sx * 0.46, -0.18, z - 0.45)], [0.2, 0.15, 0.02], 6)
    if long_hair:
        for k, x in enumerate((-0.36, -0.12, 0.12, 0.36)):
            limb(acc, hair, [(x, 0.25, z + 0.2), (x * 1.8, 0.55, z - 0.9), (x * 2.6, 0.75 + 0.1 * (k % 2), z - 2.0 - 0.25 * (k % 3))],
                 [0.24, 0.2, 0.02], 6)


def torso(acc, z, armour, trim):
    """female figure from the waist (z) to the neck"""
    limb(acc, armour, [(0, 0, z), (0, 0, z + 0.45), (0, -0.04, z + 1.05), (0, 0, z + 1.35)], [0.34, 0.31, 0.55, 0.36], 8)
    for sx in (-1, 1):
        plate(acc, trim, [(sx * 0.03, -0.6, z + 1.18), (sx * 0.46, -0.42, z + 1.28), (sx * 0.36, -0.52, z + 0.9), (sx * 0.04, -0.6, z + 0.72)], 0.1)
    ring(acc, trim, (0, 0, z + 0.03), 0.4, 0.09, 12, math.pi / 2)
    limb(acc, "skin", [(0, 0, z + 1.35), (0, -0.02, z + 1.65)], [0.16, 0.15], 7)
    ring(acc, trim, (0, -0.02, z + 1.4), 0.24, 0.06, 10, math.pi / 2)
    rock(acc, "light7", (0, -0.68, z + 1.0), 0.12, (0.8, 0.6, 1.3), jit=0.0)


def arm(acc, shoulder, elbow, hand, armour, trim):
    shoulder, elbow, hand = V(shoulder), V(elbow), V(hand)
    limb(acc, "skin", [shoulder, elbow], [0.19, 0.14])
    limb(acc, armour, [elbow, hand], [0.17, 0.14])
    ring(acc, trim, elbow.lerp(hand, 0.15), 0.18, 0.05, 9, math.pi / 2)
    rock(acc, "skin", hand, 0.15, jit=0.02)
    rock(acc, trim, shoulder, 0.34, (1.15, 1.0, 0.75), seed=7)


def spear(acc, a, b, head=1.4):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    side = d.cross(V((0, 1, 0))).normalized()
    limb(acc, "g3", [a, b], [0.075, 0.075], 8)
    for t in (0.04, 0.45, 0.55, 0.97):
        p = a.lerp(b, t)
        limb(acc, "g2", [p - d * 0.07, p + d * 0.07], [0.13, 0.13], 8)
    spike(acc, "g2", a, a - d * 0.5, 0.1)
    plate(acc, "core7", [b, b + d * head * 0.35 + side * 0.3, b + d * head, b + d * head * 0.35 - side * 0.3], 0.1)
    limb(acc, "g1", [b, b + d * head * 0.8], [0.09, 0.02], 5)
    for s in (-1, 1):
        limb(acc, "g1", [b, b + side * s * 0.45 + d * 0.15, b + side * s * 0.52 + d * 0.65], [0.11, 0.08, 0.01], 5)


# ---------------------------------------------------------------- A  VALKYRIE OF THE SPIRE
def valkyrie(acc, rng):
    z = 0.35
    # legs in greaves, one knee forward
    for sx, fy in ((-1, -0.55), (1, 0.2)):
        knee = V((sx * 0.42, fy * 0.8, z + 1.5))
        limb(acc, "skin", [(sx * 0.24, 0, z + 2.8), knee], [0.27, 0.18])
        limb(acc, "g1", [knee, (sx * 0.5, fy, z + 0.2)], [0.23, 0.15])
        rock(acc, "g2", knee + V((0, -0.12, 0.05)), 0.22, (1, 0.8, 1.3))
        spike(acc, "g3", (sx * 0.5, fy - 0.05, z + 0.12), (sx * 0.52, fy - 0.65, z - 0.25), 0.2)
    # battle skirt
    for k in range(10):
        a = k * math.tau / 10 + 0.31
        out = V((math.sin(a), -math.cos(a) * 0.8, 0))
        tan = V((math.cos(a), math.sin(a) * 0.8, 0))
        top = V((0, 0, z + 2.95)) + out * 0.36
        low = V((0, 0.05, z + 1.75 - (0.5 if out.y > 0.2 else 0))) + out * 0.9
        plate(acc, "wht" if k % 2 else "blu", [top - tan * 0.16, top + tan * 0.16, low + tan * 0.27, low - V((0, 0, 0.3)), low - tan * 0.27], 0.06)
    plate(acc, "g1", [(-0.24, -0.55, z + 3.0), (0.24, -0.55, z + 3.0), (0.16, -0.82, z + 2.1), (0, -0.86, z + 1.7), (-0.16, -0.82, z + 2.1)], 0.08)
    torso(acc, z + 3.0, "wht", "g1")
    hz = z + 4.95
    face(acc, hz, "hairG")
    ring(acc, "g1", (0, 0.02, hz + 0.3), 0.47, 0.08, 14, math.pi / 2)
    rock(acc, "eye", (0, -0.5, hz + 0.34), 0.09, (0.8, 0.5, 1.3), jit=0.0)
    for sx in (-1, 1):                                  # winged helm
        for k in range(4):
            base = V((sx * 0.45, 0.0, hz + 0.28))
            spike(acc, "g2" if k % 2 else "wht", base, base + V((sx * (0.35 + k * 0.12), 0.15 * k, 0.75 - k * 0.14)), 0.11)
        wing(acc, (sx * 0.35, 0.55, z + 4.1), sx, 0.8, 1.7, back=0.4)
    # right arm levels the spear, left arm holds the kite shield
    arm(acc, (0.62, 0, z + 4.15), (1.3, -0.2, z + 3.4), (1.75, -0.9, z + 3.4), "g1", "g2")
    spear(acc, (2.35, -0.95, z - 0.1), (1.05, -0.95, z + 6.3), 1.7)
    arm(acc, (-0.62, 0, z + 4.15), (-1.3, -0.3, z + 3.4), (-1.55, -0.9, z + 3.25), "g1", "g2")
    c = V((-1.65, -1.15, z + 3.0))
    outline = [(-0.85, 1.15), (0, 1.4), (0.85, 1.15), (0.7, -0.35), (0, -1.75), (-0.7, -0.35)]
    plate(acc, "g1", [c + V((x, 0, y)) for x, y in outline], 0.18)
    plate(acc, "blu", [c + V((x * 0.76, -0.14, y * 0.76)) for x, y in outline], 0.08)
    for s in (-1, 1):
        for k in range(3):
            spike(acc, "wht", c + V((s * 0.06, -0.24, 0.1 - k * 0.2)), c + V((s * (0.55 - k * 0.09), -0.24, 0.55 - k * 0.3)), 0.08)
    rock(acc, "light7", c + V((0, -0.26, 0.2)), 0.18, (1, 0.5, 1.2), jit=0.0)


# ---------------------------------------------------------------- B  SIX-WINGED SERAPH
def seraph6(acc, rng):
    z = 1.5  # hovers
    for k in range(12):                                   # long flowing gown
        a = k * math.tau / 12 + 0.26
        out = V((math.sin(a), -math.cos(a) * 0.75, 0))
        tan = V((math.cos(a), math.sin(a) * 0.75, 0))
        top = V((0, 0, z + 2.7)) + out * 0.34
        mid = V((0, 0.05, z + 1.2)) + out * 0.8
        tip = V((0, 0.35, z - 0.9 - (k % 3) * 0.3)) + out * 1.05
        plate(acc, "wht" if k % 2 else "whtD", [top - tan * 0.14, top + tan * 0.14, mid + tan * 0.3, tip, mid - tan * 0.3], 0.06)
        if k % 2 == 0:
            limb(acc, "g1", [top + out * 0.06, mid + out * 0.07, tip + out * 0.04], [0.05, 0.045, 0.01], 4)
    plate(acc, "g2", [(-0.2, -0.5, z + 2.75), (0.2, -0.5, z + 2.75), (0.12, -0.8, z + 1.2), (0, -0.85, z + 0.5), (-0.12, -0.8, z + 1.2)], 0.08)
    for sx in (-1, 1):                                    # ribbons of light
        limb(acc, "light7", [(sx * 0.4, 0, z + 2.8), (sx * 1.5, 0.3, z + 2.0), (sx * 1.2, 0.2, z + 0.7), (sx * 2.2, 0.4, z - 0.3)],
             [0.07, 0.08, 0.05, 0.01], 5)
    torso(acc, z + 2.75, "wht", "g1")
    hz = z + 4.7
    face(acc, hz, "hairW")
    ring(acc, "light7", (0, 0.35, hz + 0.2), 1.05, 0.07, 36, 0.0)
    for k in range(10):
        a = k * math.tau / 10
        out = V((math.sin(a), 0, math.cos(a)))
        spike(acc, "g2", V((0, 0.35, hz + 0.2)) + out * 1.1, V((0, 0.35, hz + 0.2)) + out * (1.7 if k % 2 == 0 else 1.42), 0.1)
    rock(acc, "core7", (0, -0.45, hz + 0.34), 0.09, (0.7, 0.5, 1.4), jit=0.0)
    for sx in (-1, 1):                                    # three pairs of wings
        wing(acc, (sx * 0.3, 0.55, z + 4.0), sx, 0.78, 1.7, back=0.5)
        wing(acc, (sx * 0.4, 0.75, z + 3.55), sx, 0.68, 0.35, 0.5, ("wht", "g2", "g1"), 13, 0.3)
        wing(acc, (sx * 0.3, 0.45, z + 2.9), sx, 0.48, -0.9, 1.2, ("g1", "g2", "g3"), 12, 0.2)
    # sun-disc shield floating at the left hand, star lance upright in the right
    arm(acc, (-0.6, 0, z + 3.9), (-1.45, -0.2, z + 3.35), (-2.2, -0.85, z + 3.35), "g1", "g2")
    c = V((-2.55, -1.15, z + 3.35))
    limb(acc, "g1", [c + V((0, 0.1, 0)), c + V((0, -0.08, 0))], [1.0, 1.0], 16)
    limb(acc, "wht", [c + V((0, -0.08, 0)), c + V((0, -0.14, 0))], [0.76, 0.76], 16)
    ring(acc, "g2", c + V((0, -0.14, 0)), 0.98, 0.09, 24, 0.0)
    for k in range(12):
        a = k * math.tau / 12
        out = V((math.sin(a), 0, math.cos(a)))
        spike(acc, "g2", c + out * 1.0, c + out * (1.55 if k % 3 == 0 else 1.28), 0.1)
        spike(acc, "g1", c + V((0, -0.2, 0)) + out * 0.2, c + V((0, -0.2, 0)) + out * 0.68, 0.09)
    rock(acc, "core7", c + V((0, -0.24, 0)), 0.24, (1, 0.5, 1), jit=0.0)
    arm(acc, (0.6, 0, z + 3.9), (1.35, -0.2, z + 3.45), (1.85, -0.7, z + 3.85), "g1", "g2")
    spear(acc, (1.9, -0.75, z + 0.4), (1.9, -0.75, z + 6.1), 1.7)
    ring(acc, "light7", (1.9, -0.75, z + 6.35), 0.55, 0.045, 24, 0.0)


# ---------------------------------------------------------------- C  EMPRESS AEGIS
def empress(acc, rng):
    z = 0.1
    # broad armoured skirt down to the floor
    for k in range(12):
        a = k * math.tau / 12 + 0.26
        out = V((math.sin(a), -math.cos(a) * 0.8, 0))
        tan = V((math.cos(a), math.sin(a) * 0.8, 0))
        top = V((0, 0, z + 3.05)) + out * 0.45
        low = V((0, 0, z + 0.15)) + out * (1.35 + 0.1 * (k % 2))
        plate(acc, "wht" if k % 2 else "g1", [top - tan * 0.2, top + tan * 0.2, low + tan * 0.4, low + out * 0.14, low - tan * 0.4], 0.1)
        limb(acc, "g3", [low + tan * 0.38 + out * 0.07, low + out * 0.2, low - tan * 0.38 + out * 0.07], [0.055] * 3, 4)
    plate(acc, "crim", [(-0.3, -0.62, z + 3.05), (0.3, -0.62, z + 3.05), (0.42, -1.28, z + 0.6), (0, -1.36, z + 0.25), (-0.42, -1.28, z + 0.6)], 0.08)
    torso(acc, z + 3.1, "g1", "g2")
    hz = z + 5.05
    face(acc, hz, "hairR", False)
    for sx in (-1, 1):
        limb(acc, "hairR", [(sx * 0.4, 0.2, hz), (sx * 0.7, 0.35, hz - 0.9), (sx * 0.55, 0.1, hz - 1.7)], [0.26, 0.18, 0.03], 6)
        rock(acc, "g1", (sx * 0.95, 0.0, z + 4.4), 0.55, (1.25, 1.0, 0.75), seed=11 + sx)
        for k in range(3):
            spike(acc, "g2", (sx * (1.0 + k * 0.2), 0, z + 4.7 - k * 0.1), (sx * (1.6 + k * 0.28), 0.1, z + 5.4 - k * 0.35), 0.14)
    ring(acc, "g1", (0, 0, hz + 0.32), 0.49, 0.1, 14, math.pi / 2)
    for a, h in ((0.0, 1.15), (0.55, 0.8), (-0.55, 0.8), (1.1, 0.6), (-1.1, 0.6)):
        base = V((math.sin(a) * 0.48, -math.cos(a) * 0.48, hz + 0.35))
        spike(acc, "g2", base, base + V((math.sin(a) * 0.22, -math.cos(a) * 0.1, h)), 0.12)
        rock(acc, "eye" if a == 0 else "crim", base + V((0, -0.08, 0.12)), 0.08, (0.8, 0.5, 1.2), jit=0.0)
    ring(acc, "light7", (0, 0.4, hz + 0.35), 1.2, 0.08, 40, 0.0)
    # cape and wings of golden blades
    plate(acc, "crim", [(-0.75, 0.5, z + 4.35), (0.75, 0.5, z + 4.35), (1.9, 1.05, z + 0.25), (0.6, 1.15, z + 0.6), (0, 1.2, z + 0.15),
                        (-0.6, 1.15, z + 0.6), (-1.9, 1.05, z + 0.25)], 0.1)
    for sx in (-1, 1):
        root = V((sx * 0.55, 0.75, z + 4.2))
        for i in range(8):
            a = math.radians(74 - i * 18)
            d = V((sx * math.cos(a), 0, math.sin(a)))
            start = root + d * 1.0
            L = 3.3 - abs(i - 1.5) * 0.25
            perp = V((-d.z * sx, 0, d.x * sx))
            plate(acc, "g1" if i % 2 else "g2", [start + perp * 0.12, start + d * L * 0.3 + perp * 0.34, start + d * L,
                                                  start + d * L * 0.3 - perp * 0.26, start - perp * 0.12], 0.14)
            limb(acc, "light7", [start + V((0, -0.1, 0)), start + d * L * 0.82 + V((0, -0.1, 0))], [0.045, 0.01], 4)
        ring(acc, "g3", root, 1.0, 0.14, 24, 0.0)
    # tower shield planted before her left side, lance upright in the right hand
    arm(acc, (-0.72, 0, z + 4.2), (-1.5, -0.35, z + 3.6), (-1.7, -0.95, z + 3.3), "g1", "g2")
    c = V((-1.9, -1.35, z + 2.2))
    outline = [(-1.05, 1.9), (-0.5, 2.35), (0, 2.1), (0.5, 2.35), (1.05, 1.9), (0.95, -1.5), (0, -2.15), (-0.95, -1.5)]
    plate(acc, "g1", [c + V((x, 0, y)) for x, y in outline], 0.24)
    plate(acc, "wht", [c + V((x * 0.76, -0.17, y * 0.8)) for x, y in outline], 0.1)
    plate(acc, "g2", [c + V((0, -0.28, 1.45)), c + V((0.2, -0.28, 0.2)), c + V((0, -0.28, -1.45)), c + V((-0.2, -0.28, 0.2))], 0.08)
    plate(acc, "g2", [c + V((-0.72, -0.28, 0.3)), c + V((0, -0.28, 0.52)), c + V((0.72, -0.28, 0.3)), c + V((0, -0.28, 0.08))], 0.08)
    rock(acc, "eye", c + V((0, -0.36, 0.3)), 0.26, (1, 0.5, 1), jit=0.0)
    arm(acc, (0.72, 0, z + 4.2), (1.55, -0.3, z + 3.55), (1.85, -0.9, z + 3.7), "g1", "g2")
    spear(acc, (1.9, -1.0, z + 0.2), (1.9, -1.0, z + 6.4), 1.9)
    plate(acc, "crim", [(1.95, -1.0, z + 6.1), (3.2, -0.9, z + 5.85), (2.75, -0.9, z + 5.5), (3.15, -0.9, z + 5.1), (1.95, -1.0, z + 5.2)], 0.05)


# ---------------------------------------------------------------- scene + renders
def dais7(acc, rng):
    spun_at(acc, "marb", 0, 0, [(4.6, -0.5), (4.4, 0.0), (0.0, 0.0)], segs=12)
    ring(acc, "g1", (0, 0, 0.02), 3.5, 0.07, 36, math.pi / 2)
    ring(acc, "g2", (0, 0, 0.02), 2.3, 0.045, 30, math.pi / 2)
    for k in range(8):
        a = k * math.tau / 8
        if math.sin(a) > -0.2:
            box(acc, "wht", (math.cos(a) * 4.5, math.sin(a) * 4.5, 0.6), (0.5, 0.5, 1.2), taper=0.75)
            rock(acc, "light7", (math.cos(a) * 4.5, math.sin(a) * 4.5, 1.45), 0.2, jit=0.0)


BOSSES7 = (("A", valkyrie), ("B", seraph6), ("C", empress))
scn = bpy.data.scenes.get("Boss7Concepts") or bpy.data.scenes.new("Boss7Concepts")
bpy.context.window.scene = scn
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass
for i, (tag, fn) in enumerate(BOSSES7):
    rng = random.Random(77)
    acc = Acc("boss7" + tag)
    dais7(acc, rng)
    fn(acc, rng)
    hero(acc, -3.6, -2.9)
    for col, (verts, faces) in acc.acc.items():
        me = bpy.data.meshes.new(f"B7{tag}_{col}")
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.materials.append(material(col))
        ob = bpy.data.objects.new(f"B7{tag}_{col}", me)
        ob.location.x = i * 60.0
        scn.collection.objects.link(ob)
world = bpy.data.worlds.get("B7_World") or bpy.data.worlds.new("B7_World")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.09, 0.19, 0.42, 1)
bg.inputs["Strength"].default_value = 0.9
scn.world = world
for name, energy, colour, rot in (("key", 2.9, (1.0, 0.93, 0.8), (52, 0, -38)), ("rim", 2.6, (0.7, 0.85, 1.0), (68, 0, 145)),
                                  ("fill", 0.9, (0.9, 0.88, 1.0), (70, 0, 40))):
    sun = bpy.data.objects.new("B7_" + name, bpy.data.lights.new("B7_" + name, "SUN"))
    sun.data.energy, sun.data.color = energy, colour
    sun.rotation_euler = tuple(math.radians(a) for a in rot)
    scn.collection.objects.link(sun)
cam = bpy.data.objects.new("B7_Cam", bpy.data.cameras.new("B7_Cam"))
scn.collection.objects.link(cam)
scn.camera = cam
cam.data.lens = 68
scn.render.resolution_x, scn.render.resolution_y = 1100, 1100
for i, (tag, fn) in enumerate(BOSSES7):
    target = V((i * 60.0, 0, 4.35))
    cam.location = target + V((-5.4, -23.5, 2.0))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.render.filepath = os.path.join(OUT7, f"Boss_{tag}.png")
    bpy.ops.render.render(write_still=True)
print("rendered bosses 7")
