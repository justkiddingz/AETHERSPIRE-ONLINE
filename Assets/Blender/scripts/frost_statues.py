"""
Aetherspire Online - Floor 4 FrozenKing statue, THREE new versions (user 2026-12-07: "add detail, make it cool, show me 3").
Same footprint as the statue in game (base about 4.2 m, metres x 2.85 = studs), front = -Y. No skulls.
  1  WINTER GUARDIAN   - both hands on a planted runed greatsword, heavy cape, crown of ice
  2  CONQUEROR         - one boot on a rock, greatsword raised to the sky, kite shield, winged helm, cape blown aside
  3  THRONE OF ICE     - seated on a throne under a great fan of ice crystals, sword standing at the right hand
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/frost_statues.py", encoding="utf-8").read(), {})
Scene "FrostStatues", render -> Assets/Blender/Floor4Frost/Statues_123.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["FROST_TAGS"] = ""
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "frost_concepts.py"), encoding="utf-8").read(), _ns)

PAL.update({"st": hexc("8E9BB5"), "stL": hexc("BCC8DC"), "stD": hexc("59657F"), "stDD": hexc("3C4660"),
            "cape": hexc("2B3F78"), "capeIn": hexc("1D2A52"), "trim": hexc("D4AE55"), "runeC": hexc("7DF0FF")})
GLOW.update({"runeC"})
V = Vector


def poly(acc, col, pts):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    acc.add(col, bm)


def limb(acc, col, a, b, r0, r1, sides=7):
    tube(acc, col, [V(a), V(b)], [r0, r1], sides=sides)


def plinth(acc, rng, rock=False):
    for col, prof in (("stDD", [(2.9, 0.0), (2.9, 0.35), (2.6, 0.5), (0.0, 0.5)]),
                      ("stD", [(2.35, 0.5), (2.2, 1.35), (0.0, 1.35)]),
                      ("stL", [(2.42, 1.35), (2.42, 1.58), (2.25, 1.66), (0.0, 1.66)])):
        bm = lathe(acc, col, prof, segs=8)
        acc.add(col, bm)
    for k in range(8):  # glowing runes on every face of the drum
        a = (k + 0.5) * math.tau / 8
        out = V((math.cos(a), math.sin(a), 0))
        tan = V((-math.sin(a), math.cos(a), 0))
        mid = out * 2.17 + V((0, 0, 0.92))
        ring = [mid + tan * u + V((0, 0, w)) for u, w in ((0, 0.28), (0.19, 0), (0, -0.28), (-0.19, 0), (0, 0.28))]
        tube(acc, "runeC", ring, [0.035] * 5, sides=4)
        glow_orb(acc, "runeC", mid, 0.07)
    for k in range(8):
        a = k * math.tau / 8
        box(acc, "trim", (math.cos(a) * 2.28, math.sin(a) * 2.28, 0.92), (0.2, 0.2, 0.86), rotz=a)
    for k in range(11):
        a = k * math.tau / 11 + 0.3
        r = rng.uniform(2.9, 3.2)
        crystal(acc, math.cos(a) * r, math.sin(a) * r, 0, rng.uniform(0.6, 1.9), rng.uniform(0.18, 0.38),
                ("ice", "iceDeep", "icePale")[k % 3], (math.cos(a) * 0.35, math.sin(a) * 0.35))
    for k in range(6):
        a = k * 1.05 + 0.7
        drift(acc, math.cos(a) * 2.9, math.sin(a) * 2.9, rng.uniform(0.4, 0.8), rng.uniform(0.15, 0.4))
    icicles(acc, rng, -1.7, 1.7, -2.36, 1.38, 10, 0.15, 0.6)


def cape(acc, rng, top, width_top, width_bot, length, blow=(0.0, 0.0), back=0.5):
    """folded cloth with a ragged hem, two layers so it reads from both sides"""
    nx, nz = 10, 7
    for layer, col in ((0.0, "cape"), (-0.07, "capeIn")):
        grid = []
        hem = random.Random(7)
        for j in range(nz + 1):
            t = j / nz
            row = []
            for i in range(nx + 1):
                u = i / nx - 0.5
                w = width_top + (width_bot - width_top) * t
                fold = math.sin(i * math.pi * 0.9) * 0.16 * (0.3 + t)
                z = top[2] - length * t + (hem.uniform(-0.45, 0.25) if j == nz else 0.0)
                row.append(V((top[0] + u * w + blow[0] * t * t, top[1] + back * t + fold + layer + blow[1] * t * t, z)))
            grid.append(row)
        for j in range(nz):
            for i in range(nx):
                poly(acc, col, [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
        if layer == 0.0:
            for side in (0, nx):
                tube(acc, "trim", [grid[j][side] for j in range(nz + 1)], [0.06] * (nz + 1), sides=5)


def greatsword(acc, grip, tip, width):
    """blade with a diamond cross-section, glowing fuller, winged guard, wrapped grip and pommel gem"""
    g, t = V(grip), V(tip)
    d = (t - g).normalized()
    side = d.cross(V((0, 1, 0))).normalized()
    if side.length < 0.1:
        side = V((1, 0, 0))
    face = side.cross(d).normalized()
    if face.y > 0:
        face = -face
    L = (t - g).length
    sh = g + d * L * 0.84
    for f in (face, -face):
        for s in (side, -side):
            poly(acc, "icePale" if s == side else "ice", [g, g + s * width / 2, sh + s * width * 0.42, sh + f * 0.1])
            poly(acc, "icePale" if s == side else "ice", [g, sh + f * 0.1, g + f * 0.14])
            poly(acc, "icePale" if s == side else "ice", [sh + f * 0.1, sh + s * width * 0.42, t])
        tube(acc, "runeC", [g + d * L * 0.08 + f * 0.15, g + d * L * 0.74 + f * 0.12], [0.045, 0.03], sides=4)
    for s in (side, -side):
        tube(acc, "trim", [g, g + s * width * 0.75 - d * 0.02, g + s * width * 1.15 + d * 0.38], [0.19, 0.15, 0.04], sides=6)
    glow_orb(acc, "runeC", g + face * 0.24, 0.17)
    limb(acc, "stDD", g, g - d * 0.95, 0.14, 0.13)
    for k in range(4):
        p = g - d * (0.18 + k * 0.2)
        limb(acc, "trim", p, p - d * 0.05, 0.17, 0.17)
    glow_orb(acc, "trim", g - d * 1.08, 0.22)
    glow_orb(acc, "runeC", g - d * 1.08 + face * 0.2, 0.09)


def leg(acc, hip, knee, ankle):
    limb(acc, "stD", hip, knee, 0.46, 0.34)
    limb(acc, "st", knee, ankle, 0.36, 0.3)
    k, a = V(knee), V(ankle)
    glow_orb(acc, "stL", k + V((0, -0.16, 0)), 0.34)
    limb(acc, "trim", k + V((0, -0.42, 0.06)), k + V((0, -0.56, 0.06)), 0.11, 0.05)
    box(acc, "stDD", (a.x, a.y - 0.22, a.z - 0.1), (0.66, 1.05, 0.44), taper=0.8)
    box(acc, "stL", (a.x, a.y - 0.58, a.z + 0.02), (0.5, 0.36, 0.24), taper=0.7)
    limb(acc, "trim", a + V((0, 0, 0.18)), a + V((0, 0, 0.3)), 0.4, 0.4)


def arm(acc, shoulder, elbow, hand):
    s, e, h = V(shoulder), V(elbow), V(hand)
    limb(acc, "stD", s, e, 0.34, 0.27)
    glow_orb(acc, "stL", e, 0.31)
    limb(acc, "st", e, h, 0.3, 0.25)
    limb(acc, "trim", e.lerp(h, 0.6), e.lerp(h, 0.72), 0.34, 0.34)
    box(acc, "stL", h, (0.52, 0.52, 0.52))


def pauldron(acc, rng, x, y, z, sx, spikes=True):
    for k, (col, w, dz, dx) in enumerate((("stL", 1.35, 0.22, 0.0), ("trim", 1.42, -0.04, 0.03), ("st", 1.2, -0.24, 0.14), ("stD", 0.98, -0.55, 0.22))):
        box(acc, col, (x + sx * dx, y, z + dz), (w, 1.3 - k * 0.07, 0.14 if col == "trim" else 0.4), roty=sx * 0.28, taper=0.8 if col != "trim" else 1.0)
    if spikes:
        for j, (dx, dy, H) in enumerate(((0.45, 0.0, 1.25), (0.15, 0.35, 0.85), (0.2, -0.35, 0.7))):
            crystal(acc, x + sx * dx, y + dy, z + 0.2, H, 0.19, ("icePale", "ice", "crysCyan")[j], (sx * 0.55, dy * 0.4))


def torso(acc, x, y, z, lean=0.0):
    """z = waist height"""
    box(acc, "stD", (x, y, z), (1.5, 1.0, 0.7))
    box(acc, "st", (x, y + lean * 0.4, z + 0.75), (1.5, 1.05, 0.9), taper=1.25)
    box(acc, "stL", (x, y + lean, z + 1.65), (2.15, 1.3, 1.0), taper=0.86)
    box(acc, "stD", (x, y + lean + 0.02, z + 2.28), (1.25, 1.0, 0.3), taper=0.8)
    for sx in (-1, 1):  # breastplate halves + gold lines
        box(acc, "st", (x + sx * 0.46, y + lean - 0.66, z + 1.68), (0.78, 0.16, 0.74), roty=sx * 0.16, taper=1.12)
        box(acc, "trim", (x + sx * 0.48, y + lean - 0.75, z + 2.04), (0.86, 0.06, 0.09), roty=-sx * 0.22)
        box(acc, "trim", (x + sx * 0.3, y + lean - 0.72, z + 1.18), (0.66, 0.08, 0.09), roty=sx * 0.5)
    box(acc, "trim", (x, y + lean - 0.77, z + 1.7), (0.56, 0.1, 0.56), roty=math.pi / 4)
    glow_orb(acc, "runeC", V((x, y + lean - 0.86, z + 1.7)), 0.19)
    box(acc, "trim", (x, y, z + 0.3), (1.64, 1.14, 0.26))
    box(acc, "stL", (x, y - 0.6, z + 0.3), (0.46, 0.14, 0.46), roty=math.pi / 4)
    box(acc, "cape", (x, y - 0.6, z - 0.75), (0.66, 0.1, 1.8), taper=1.1)
    box(acc, "trim", (x, y - 0.67, z - 1.1), (0.34, 0.05, 0.34), roty=math.pi / 4)
    for sx in (-1, 1):  # tassets
        box(acc, "st", (x + sx * 0.66, y - 0.42, z - 0.38), (0.62, 0.3, 1.05), roty=-sx * 0.16, taper=0.85)
        box(acc, "trim", (x + sx * 0.75, y - 0.44, z - 0.9), (0.66, 0.33, 0.11), roty=-sx * 0.16)
        box(acc, "stD", (x + sx * 0.86, y + 0.05, z - 0.32), (0.34, 0.8, 0.95), roty=-sx * 0.22)


def head(acc, rng, x, y, z, helm="crown"):
    limb(acc, "stD", (x, y, z - 0.35), (x, y, z), 0.3, 0.3)
    box(acc, "stL", (x, y, z + 0.45), (0.96, 0.94, 0.98), taper=0.9)
    box(acc, "stD", (x, y - 0.47, z + 0.56), (0.8, 0.12, 0.2))
    for sx in (-1, 1):
        box(acc, "runeC", (x + sx * 0.2, y - 0.545, z + 0.55), (0.2, 0.05, 0.09), roty=sx * 0.18)
        box(acc, "stL", (x + sx * 0.23, y - 0.52, z + 0.72), (0.38, 0.14, 0.1), roty=sx * 0.3)  # frowning brow
    box(acc, "st", (x, y - 0.54, z + 0.36), (0.17, 0.2, 0.34), taper=0.7)
    for sx in (-1, 1):  # moustache + braided beard
        tube(acc, "icePale", [V((x + sx * 0.06, y - 0.54, z + 0.2)), V((x + sx * 0.42, y - 0.52, z + 0.06)), V((x + sx * 0.55, y - 0.46, z - 0.42))], [0.14, 0.11, 0.03], sides=5)
    for dx, L, r in ((0.0, 1.25, 0.34), (-0.27, 0.9, 0.22), (0.27, 0.9, 0.22)):
        tube(acc, "snowShade" if dx else "icePale", [V((x + dx, y - 0.4, z + 0.08)), V((x + dx * 1.1, y - 0.72, z - L * 0.5)), V((x + dx * 0.7, y - 0.74, z - L))], [r, r * 0.72, 0.03], sides=6)
    limb(acc, "trim", (x, y - 0.73, z - 0.76), (x, y - 0.74, z - 0.88), 0.17, 0.15)
    box(acc, "trim", (x, y, z + 0.98), (1.08, 1.06, 0.24))
    if helm == "crown":
        for k in range(10):
            a = k * math.tau / 10 - math.pi / 2
            H = 1.15 if k == 0 else (0.75 if k % 2 == 0 else 0.45)
            crystal(acc, x + math.cos(a) * 0.5, y + math.sin(a) * 0.5, z + 1.05, H, 0.13, ("crysCyan", "icePale", "ice")[k % 3], (math.cos(a) * 0.25, math.sin(a) * 0.25))
        glow_orb(acc, "runeC", V((x, y - 0.57, z + 0.98)), 0.13)
    else:  # winged helm
        box(acc, "st", (x, y + 0.03, z + 1.22), (0.98, 0.96, 0.34), taper=0.62)
        crystal(acc, x, y, z + 1.32, 0.9, 0.17, "crysCyan")
        for sx in (-1, 1):
            for k in range(4):
                base = V((x + sx * 0.52, y + 0.06 + k * 0.08, z + 0.9 - k * 0.1))
                end = base + V((sx * (0.55 + k * 0.2), 0.2 + k * 0.1, 1.15 - k * 0.3))
                poly(acc, "icePale" if k % 2 == 0 else "stL", [base + V((0, 0, 0.3)), end, base - V((0, 0, 0.32))])
                tube(acc, "trim", [base + V((0, 0, 0.3)), end], [0.07, 0.02], sides=4)
        glow_orb(acc, "runeC", V((x, y - 0.57, z + 0.98)), 0.13)


# ---------------------------------------------------------------- 1
def statue_guardian(acc, rng):
    plinth(acc, rng)
    z0 = 1.66
    for sx in (-1, 1):
        leg(acc, (sx * 0.52, 0.05, z0 + 2.9), (sx * 0.72, -0.12, z0 + 1.55), (sx * 0.86, -0.02, z0 + 0.34))
    torso(acc, 0, 0, z0 + 3.2)
    cape(acc, rng, (0, 0.72, z0 + 5.45), 2.7, 4.3, 5.4, back=0.75)
    for sx in (-1, 1):
        pauldron(acc, rng, sx * 1.42, 0.0, z0 + 5.15, sx)
        arm(acc, (sx * 1.35, 0, z0 + 4.9), (sx * 1.6, -0.5, z0 + 3.9), (sx * 0.22, -1.28, z0 + 3.95 + sx * 0.14))
        box(acc, "trim", (sx * 0.9, 0.55, z0 + 5.45), (0.9, 0.5, 0.5), roty=sx * 0.5)  # collar clasps of the cape
    box(acc, "stD", (0, 0.5, z0 + 5.75), (1.9, 0.5, 0.75), taper=1.35)  # high collar
    greatsword(acc, (0, -1.38, z0 + 3.55), (0, -1.38, z0 - 0.05), 0.9)
    head(acc, rng, 0, -0.02, z0 + 5.85, "crown")


# ---------------------------------------------------------------- 2
def statue_conqueror(acc, rng):
    plinth(acc, rng)
    z0 = 1.66
    for k, (x, y, q, h) in enumerate(((-0.95, -0.85, 1.5, 1.25), (-1.5, -0.35, 0.9, 0.8), (-0.3, -1.25, 0.8, 0.65))):
        box(acc, "stDD" if k else "stD", (x, y, z0 + h / 2), (q, q * 0.9, h), rotz=0.4 + k, taper=0.68)
    leg(acc, (-0.55, 0.0, z0 + 2.85), (-1.15, -1.05, z0 + 2.4), (-1.0, -0.85, z0 + 1.55))   # boot up on the rock
    leg(acc, (0.55, 0.05, z0 + 2.85), (0.95, 0.15, z0 + 1.55), (1.2, 0.42, z0 + 0.34))
    torso(acc, 0, 0, z0 + 3.15, lean=-0.08)
    cape(acc, rng, (0.1, 0.72, z0 + 5.4), 2.4, 3.6, 4.6, blow=(2.9, 1.1), back=0.8)
    for sx in (-1, 1):
        pauldron(acc, rng, sx * 1.42, -0.05, z0 + 5.1, sx, spikes=sx < 0)
    arm(acc, (1.35, -0.05, z0 + 4.95), (2.15, -0.3, z0 + 5.75), (1.9, -0.55, z0 + 6.9))     # sword arm raised
    greatsword(acc, (1.88, -0.57, z0 + 7.2), (1.05, -0.75, z0 + 11.4), 0.88)
    arm(acc, (-1.35, -0.05, z0 + 4.9), (-1.95, -0.45, z0 + 3.9), (-1.8, -1.05, z0 + 3.6))
    # kite shield with an ice star
    c = V((-2.05, -1.38, z0 + 3.45))
    outline = [(-0.95, 1.35), (0.95, 1.35), (1.0, 0.2), (0.0, -1.85), (-1.0, 0.2)]
    for col, k, dy in (("trim", 1.0, 0.0), ("cape", 0.84, -0.09)):
        poly(acc, col, [c + V((u * k, dy, w * k)) for u, w in outline])
        for i in range(len(outline)):
            (u0, w0), (u1, w1) = outline[i], outline[(i + 1) % len(outline)]
            poly(acc, col, [c + V((u0 * k, dy, w0 * k)), c + V((u0 * k, dy + 0.22, w0 * k)), c + V((u1 * k, dy + 0.22, w1 * k)), c + V((u1 * k, dy, w1 * k))])
    for k in range(6):
        a = k * math.tau / 6 + math.pi / 2
        tube(acc, "runeC", [c + V((0, -0.17, 0.15)), c + V((math.cos(a) * 0.62, -0.17, 0.15 + math.sin(a) * 0.62))], [0.07, 0.02], sides=4)
    glow_orb(acc, "icePale", c + V((0, -0.18, 0.15)), 0.17)
    box(acc, "stD", (0, 0.5, z0 + 5.7), (1.8, 0.5, 0.65), taper=1.3)
    head(acc, rng, 0, -0.12, z0 + 5.8, "wing")


# ---------------------------------------------------------------- 3
def statue_throne(acc, rng):
    plinth(acc, rng)
    z0 = 1.66
    # fan of ice behind the throne
    for k in range(13):
        a = math.radians(15 + k * 12.5)
        H = 6.6 - abs(k - 6) * 0.42 + (0.9 if k % 2 == 0 else 0.0)
        base = V((math.cos(a) * 0.9, 1.5, z0 + 2.6 + math.sin(a) * 0.9))
        d = V((math.cos(a), 0.12, math.sin(a))).normalized()
        tube(acc, ("iceDeep", "ice", "icePale", "crysCyan")[k % 4], [base, base + d * H * 0.74, base + d * H], [0.34, 0.4, 0.02], sides=5)
    box(acc, "stDD", (0, 1.05, z0 + 3.2), (2.9, 0.65, 6.4), taper=0.82)   # high back
    box(acc, "trim", (0, 0.72, z0 + 6.3), (2.5, 0.12, 0.2))
    for sx in (-1, 1):
        box(acc, "stD", (sx * 1.55, 1.05, z0 + 3.0), (0.55, 0.75, 6.0))
        crystal(acc, sx * 1.55, 1.05, z0 + 6.0, 1.6, 0.36, "crysCyan")
        box(acc, "stD", (sx * 1.65, -0.15, z0 + 1.05), (0.7, 2.2, 2.1))   # arm rests
        box(acc, "stL", (sx * 1.65, -0.15, z0 + 2.22), (0.86, 2.35, 0.26))
        box(acc, "trim", (sx * 1.65, -1.28, z0 + 1.6), (0.46, 0.08, 0.46), roty=math.pi / 4)
        glow_orb(acc, "runeC", V((sx * 1.65, -1.36, z0 + 1.6)), 0.12)
    box(acc, "st", (0, 0.1, z0 + 0.75), (2.7, 2.0, 1.5))
    box(acc, "stL", (0, 0.1, z0 + 1.55), (2.85, 2.15, 0.2))
    for sx in (-1, 1):
        leg(acc, (sx * 0.52, 0.35, z0 + 2.05), (sx * 0.72, -1.05, z0 + 2.1), (sx * 0.8, -1.35, z0 + 0.34))
    torso(acc, 0, 0.3, z0 + 2.25)
    cape(acc, rng, (0, 0.68, z0 + 4.45), 2.5, 3.2, 3.9, back=-0.05)
    for sx in (-1, 1):
        pauldron(acc, rng, sx * 1.42, 0.3, z0 + 4.2, sx, spikes=False)
    arm(acc, (-1.35, 0.3, z0 + 3.95), (-1.7, 0.2, z0 + 2.75), (-1.65, -0.95, z0 + 2.6))       # resting fist
    arm(acc, (1.35, 0.3, z0 + 3.95), (2.15, -0.2, z0 + 3.35), (2.2, -1.2, z0 + 4.0))          # hand on the sword
    greatsword(acc, (2.22, -1.35, z0 + 3.6), (2.22, -1.35, z0 - 0.05), 0.78)
    head(acc, rng, 0, 0.24, z0 + 4.85, "crown")


# ---------------------------------------------------------------- render
def build():
    scn = bpy.data.scenes.get("FrostStatues") or bpy.data.scenes.new("FrostStatues")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
        if c.name.startswith("FS_"):
            bpy.data.collections.remove(c)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    spacing = 10.5
    for i, (name, fn) in enumerate((("Guardian", statue_guardian), ("Conqueror", statue_conqueror), ("Throne", statue_throne))):
        coll = bpy.data.collections.new("FS_" + name)
        scn.collection.children.link(coll)
        rng = random.Random(31 + i)
        random.seed(31 + i)
        acc = Acc("fs" + name)
        fn(acc, rng)
        person(acc, 3.6, -2.6)
        tris = acc.finish(coll)
        for ob in coll.objects:
            ob.location = ((i - 1) * spacing, 0, 0)
            ob.rotation_euler = (0, 0, math.radians((-20, -14, -22)[i]))
            for p in ob.data.polygons:
                p.use_smooth = False
        print(name, "tris", tris)
    gm = bpy.data.materials.get("FS_Ground") or bpy.data.materials.new("FS_Ground")
    gm.use_nodes = True
    b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(hexc("C9D8EE")), 1)
    b.inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new("FS_Ground")
    me.from_pydata([(-80, -50, -0.02), (80, -50, -0.02), (80, 90, -0.02), (-80, 90, -0.02)], [], [(0, 1, 2, 3)])
    me.materials.append(gm)
    scn.collection.objects.link(bpy.data.objects.new("FS_Ground", me))
    for name, energy, color, rot in (("FS_Sun", 2.6, (1.0, 0.9, 0.78), (50, 0, 38)), ("FS_Rim", 2.2, (0.45, 0.75, 1.0), (-55, 0, -35))):
        sun = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        sun.data.energy, sun.data.color = energy, color
        sun.rotation_euler = tuple(math.radians(v) for v in rot)
        scn.collection.objects.link(sun)
    w = bpy.data.worlds.get("FS_World") or bpy.data.worlds.new("FS_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin(hexc("5F7FB4")), 1)
    bg.inputs["Strength"].default_value = 0.7
    scn.world = w
    cam = bpy.data.objects.new("FS_Cam", bpy.data.cameras.new("FS_Cam"))
    scn.collection.objects.link(cam)
    cam.data.lens = 80
    eye, tgt = V((0, -66, 15.0)), V((0, 0, 6.6))
    cam.location = eye
    cam.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1900, 950
    scn.render.filepath = os.path.join(OUT, "Statues_123.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", scn.render.filepath)


build()
