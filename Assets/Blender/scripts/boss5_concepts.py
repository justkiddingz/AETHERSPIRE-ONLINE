"""
Aetherspire Online - Floor 5 boss, THREE fantasy concepts (user 2026-12-07: "no more animal bosses, make them fantasy
and cool"). Low-poly faceted, front = -Y, metres (x 2.85 = studs). A player-sized figure stands beside each for scale.
  A  FORGE TYRANT     - hulking demon smith, furnace in the chest, curled horns, giant war hammer
  B  CINDER SOVEREIGN - tall dark knight-king, spiked crown, burning greatsword, torn cape, ring of floating blades
  C  EMBER SERAPH     - fallen flame angel hovering on wings of obsidian blades, halo, twin-bladed glaive
Run inside Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss5_concepts.py", encoding="utf-8").read(), {})
Scene "Boss5Concepts"; renders Floor5Cinder/Boss_A.png, Boss_B.png, Boss_C.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["CINDER_TAGS"] = ""
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "cinder_concepts.py"), encoding="utf-8").read(), _ns)
OUT5 = os.path.join(REPO, "Assets", "Blender", "Floor5Cinder")
V = Vector

PAL.update({"ob": hexc("2A2230"), "obL": hexc("4A3C52"), "obD": hexc("17121C"), "plate": hexc("3B3440"),
            "plateL": hexc("6A5C66"), "gold": hexc("C98F3C"), "goldL": hexc("F0C46A"), "skin": hexc("6E2620"),
            "skinD": hexc("45171A"), "leather": hexc("4A2A1E"), "cloth": hexc("7A1B1B"), "clothD": hexc("3E0F14"),
            "bone": hexc("C9B49A"), "mag": hexc("FF5A14"), "magH": hexc("FFC23C"), "magW": hexc("FFF0B0"),
            "hero": hexc("7FA8C8"), "floorB": hexc("3A2A30")})
GLOW.update({"mag", "magH", "magW"})


# ---------------------------------------------------------------- shape helpers
def rock(acc, col, c, r, s=(1, 1, 1), sub=1, jit=0.07, seed=1, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    rnd = random.Random(seed)
    m = rot or Matrix.Identity(3)
    for v in bm.verts:
        k = 1 + rnd.uniform(-jit, jit)
        v.co = m @ V((v.co.x * s[0] * k, v.co.y * s[1] * k, v.co.z * s[2] * k)) + V(c)
    acc.add(col, bm)


def plate(acc, col, pts, depth=0.16):
    """flat faceted piece: outline points in 3D, thickened along its normal"""
    pts = [V(p) for p in pts]
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized() * (depth / 2)
    bm = bmesh.new()
    a = [bm.verts.new(p - n) for p in pts]
    b = [bm.verts.new(p + n) for p in pts]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    acc.add(col, bm)


def limb(acc, col, pts, radii, sides=7):
    tube(acc, col, [V(p) for p in pts], radii, sides=sides)


def spike(acc, col, base, tip, r, sides=5):
    limb(acc, col, [base, tip], [r, 0.01], sides)


def crack(acc, pts, r=0.045, col="mag"):
    limb(acc, col, pts, [r] * len(pts), 4)


def blade(acc, col, edge, base, tip, width, depth=0.12, side=V((1, 0, 0))):
    """leaf-shaped blade from base to tip; thin glowing line down its middle"""
    base, tip = V(base), V(tip)
    d = tip - base
    w = (side - d.normalized() * side.dot(d.normalized())).normalized() * width / 2
    outline = [base + w * 0.5, base + d * 0.3 + w, base + d * 0.72 + w * 0.6, tip, base + d * 0.72 - w * 0.6, base + d * 0.3 - w, base - w * 0.5]
    plate(acc, col, outline, depth)
    n = d.cross(w).normalized()
    if n.y > 0:
        n = -n
    crack(acc, [base + d * 0.08 + n * depth * 0.6, base + d * 0.8 + n * depth * 0.6], width * 0.07, edge)


def ring(acc, col, c, r, thick, n=28, tilt=0.0):
    m = Matrix.Rotation(tilt, 3, "X")
    pts = [V(c) + m @ V((math.cos(i * math.tau / n) * r, 0, math.sin(i * math.tau / n) * r)) for i in range(n + 1)]
    limb(acc, col, pts, [thick] * len(pts), 5)


def hero(acc, x, y):
    box(acc, "hero", (x - 0.17, y, 0.4), (0.24, 0.3, 0.8))
    box(acc, "hero", (x + 0.17, y, 0.4), (0.24, 0.3, 0.8))
    box(acc, "hero", (x, y, 1.15), (0.66, 0.38, 0.7))
    box(acc, "hero", (x, y, 1.72), (0.4, 0.4, 0.4))
    box(acc, "ob", (x + 0.52, y - 0.2, 1.15), (0.08, 0.1, 1.3))


def dais(acc, rng):
    spun_at(acc, "obD", 0, 0, [(4.6, -0.5), (4.4, 0.0), (0.0, 0.0)], segs=12)
    for k in range(9):
        a = k * math.tau / 9 + 0.2
        pts = [V((math.cos(a) * r, math.sin(a) * r, 0.02)) + V((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0)) for r in (1.2, 2.4, 3.4, 4.2)]
        crack(acc, pts, 0.06)
    for k in range(12):
        a = k * math.tau / 12
        if math.sin(a) > -0.3:
            crystal(acc, math.cos(a) * 4.5, math.sin(a) * 4.5, -0.2, rng.uniform(0.7, 1.8), rng.uniform(0.22, 0.4), "ob",
                    (math.cos(a) * 0.3, math.sin(a) * 0.3))


def flame(acc, rng, x, y, z, s):
    """a licking flame: curved tongues that thin to nothing"""
    for k, (col, h, r, spread) in enumerate((("mag", 1.5, 0.30, 0.22), ("mag", 1.1, 0.22, 0.34), ("mag", 1.0, 0.2, 0.34),
                                               ("magH", 1.15, 0.2, 0.12), ("magW", 0.6, 0.13, 0.04))):
        a = k * 2.5 + rng.uniform(-0.4, 0.4)
        dx, dy = math.cos(a) * spread * s, math.sin(a) * spread * s * 0.7
        sway = rng.uniform(-0.18, 0.18) * s
        limb(acc, col, [(x + dx * 0.3, y + dy * 0.3, z), (x + dx, y + dy, z + h * s * 0.28),
                        (x + dx * 0.55 - sway, y + dy * 0.6, z + h * s * 0.62), (x + dx * 0.35 + sway, y + dy * 0.3, z + h * s)],
             [r * s * 0.7, r * s, r * s * 0.5, 0.004], 5)


# ---------------------------------------------------------------- A  FORGE TYRANT
def tyrant(acc, rng):
    # legs
    for sx in (-1, 1):
        limb(acc, "skinD", [(sx * 0.75, 0.1, 2.4), (sx * 1.25, -0.25, 1.35), (sx * 1.2, 0.05, 0.3)], [0.62, 0.45, 0.4])
        rock(acc, "ob", (sx * 1.25, -0.2, 0.32), 0.62, (1.0, 1.35, 0.62), seed=3 + sx)
        rock(acc, "plate", (sx * 1.27, -0.55, 1.4), 0.46, (1, 0.8, 1.15), seed=5 + sx)
        spike(acc, "gold", (sx * 1.3, -0.85, 1.5), (sx * 1.45, -1.4, 1.75), 0.14)
        crack(acc, [(sx * 1.25, -0.72, 0.5), (sx * 1.18, -0.68, 0.9), (sx * 1.3, -0.72, 1.1)])
    # waist, apron
    rock(acc, "obD", (0, 0.1, 2.55), 1.0, (1.25, 0.9, 0.75), seed=9)
    limb(acc, "gold", [(-1.2, -0.45, 2.7), (0, -0.85, 2.65), (1.2, -0.45, 2.7)], [0.16, 0.16, 0.16], 6)
    plate(acc, "leather", [(-0.65, -0.9, 2.6), (0.65, -0.9, 2.6), (0.5, -1.05, 1.15), (0, -1.1, 0.8), (-0.5, -1.05, 1.15)], 0.14)
    plate(acc, "gold", [(0, -1.0, 2.35), (0.3, -1.06, 1.95), (0, -1.12, 1.5), (-0.3, -1.06, 1.95)], 0.08)
    for sx in (-1, 1):
        plate(acc, "clothD", [(sx * 0.75, -0.75, 2.6), (sx * 1.35, -0.3, 2.6), (sx * 1.5, -0.35, 1.5), (sx * 1.1, -0.55, 1.75), (sx * 0.85, -0.8, 1.3)], 0.12)
    # torso: great wedge with a furnace in the chest
    rock(acc, "skin", (0, 0.15, 3.65), 1.35, (1.35, 0.95, 1.05), seed=11)
    for sx in (-1, 1):
        rock(acc, "plate", (sx * 0.95, -0.55, 4.15), 0.85, (1.05, 0.75, 0.85), seed=13 + sx)
        crack(acc, [(sx * 1.75, -0.85, 4.3), (sx * 1.25, -1.17, 4.0), (sx * 1.4, -1.08, 3.55), (sx * 0.95, -1.1, 3.25)], 0.06)
    spun_at(acc, "obD", 0, -1.0, [(0.01, 3.1)], segs=4) if False else None
    rock(acc, "magH", (0, -1.0, 3.7), 0.55, (0.95, 0.42, 1.0), seed=2, jit=0.02)
    rock(acc, "magW", (0, -1.18, 3.7), 0.26, (1, 0.4, 1), seed=2, jit=0.02)
    ring(acc, "gold", (0, -1.22, 3.7), 0.66, 0.14, 10)
    for k in (-0.3, 0.0, 0.3):
        limb(acc, "obD", [(k, -1.34, 3.12), (k, -1.34, 4.28)], [0.07, 0.07], 4)
    rock(acc, "ob", (0, 0.65, 4.45), 1.2, (1.45, 0.95, 0.9), seed=17)
    # back: smoke stacks and spines
    for sx in (-1, 1):
        limb(acc, "ob", [(sx * 0.75, 0.9, 4.6), (sx * 1.05, 1.45, 6.0)], [0.36, 0.3], 8)
        ring(acc, "gold", (sx * 1.0, 1.36, 5.75), 0.32, 0.08, 8, math.pi / 2)
        flame(acc, rng, sx * 1.07, 1.5, 6.0, 0.75)
    for k in range(4):
        spike(acc, "obL", (0, 1.25 - k * 0.1, 4.9 - k * 0.55), (0, 2.2 - k * 0.15, 5.5 - k * 0.6), 0.24)
    # head: low between the shoulders
    rock(acc, "skinD", (0, -0.75, 5.15), 0.6, (0.95, 0.95, 0.95), seed=19)
    plate(acc, "ob", [(-0.66, -1.28, 5.42), (0, -1.46, 5.2), (0.66, -1.28, 5.42), (0.42, -1.1, 5.8), (-0.42, -1.1, 5.8)], 0.16)
    for sx in (-1, 1):
        rock(acc, "magW", (sx * 0.24, -1.36, 5.17), 0.11, (1.4, 0.5, 0.6), seed=1, jit=0.0)
        limb(acc, "obL", [(sx * 0.45, -0.8, 5.55), (sx * 1.15, -0.65, 5.95), (sx * 1.75, -0.9, 6.0), (sx * 2.0, -1.35, 6.45), (sx * 1.75, -1.55, 6.95)], [0.3, 0.27, 0.21, 0.13, 0.02], 7)
        ring(acc, "gold", (sx * 1.0, -0.69, 5.86), 0.27, 0.07, 8, 0.0)
        spike(acc, "bone", (sx * 0.28, -1.3, 4.72), (sx * 0.42, -1.55, 5.08), 0.11)
    for k, (px, ln) in enumerate(((-0.28, 0.6), (-0.1, 0.9), (0.1, 0.85), (0.28, 0.55))):
        spike(acc, "mag" if k % 2 else "magH", (px, -1.2, 4.75), (px * 1.3, -1.38, 4.75 - ln), 0.14)
    # shoulders
    for sx in (-1, 1):
        rock(acc, "ob", (sx * 2.15, 0.05, 4.65), 0.95, (1.1, 1.05, 0.85), seed=23 + sx)
        ring(acc, "gold", (sx * 2.2, -0.82, 4.55), 0.4, 0.09, 8)
        rock(acc, "magH", (sx * 2.2, -0.86, 4.55), 0.2, (1, 0.5, 1), seed=4)
        for a, ln in ((0.25, 1.5), (0.75, 1.15), (1.15, 0.85)):
            base = V((sx * (2.0 + 0.4 * a), 0.1, 5.15))
            spike(acc, "obL", base, base + V((sx * math.sin(a) * ln, 0.15, math.cos(a) * ln)), 0.28)
    # arms
    limb(acc, "skin", [(-2.25, 0, 4.35), (-3.05, -0.35, 3.35), (-3.0, -1.0, 2.45)], [0.58, 0.46, 0.4])
    limb(acc, "plate", [(-3.04, -0.62, 3.0), (-3.0, -0.98, 2.5)], [0.62, 0.52])
    rock(acc, "skinD", (-3.0, -1.1, 2.2), 0.55, (1, 1, 0.95), seed=29)
    limb(acc, "skin", [(2.25, 0, 4.35), (3.15, -0.45, 3.5), (3.05, -1.25, 3.0)], [0.58, 0.46, 0.4])
    limb(acc, "plate", [(3.12, -0.78, 3.28), (3.05, -1.2, 3.02)], [0.62, 0.52])
    rock(acc, "skinD", (3.05, -1.4, 2.9), 0.55, seed=31)
    for sx, z in ((-1, 2.85), (1, 3.3)):
        crack(acc, [(sx * 2.7, -0.55, 4.0), (sx * 3.15, -0.9, 3.45), (sx * 3.0, -1.3, z)], 0.06)
    for k in range(7):  # chain from the left fist
        ring(acc, "plateL", (-3.05 - 0.06 * k, -1.35, 1.85 - k * 0.27), 0.17, 0.05, 6, 0.0 if k % 2 else math.pi / 2)
    # war hammer, head on the ground
    limb(acc, "leather", [(3.05, -1.42, 4.0), (3.05, -1.42, 1.0)], [0.17, 0.17], 8)
    for z in (3.45, 2.35):
        ring(acc, "gold", (3.05, -1.42, z), 0.2, 0.08, 8, math.pi / 2)
    spike(acc, "gold", (3.05, -1.42, 4.0), (3.05, -1.42, 4.6), 0.2)
    box(acc, "ob", (3.05, -1.42, 0.65), (2.1, 1.25, 1.25))
    for dx in (-1.05, 1.05):
        box(acc, "gold", (3.05 + dx, -1.42, 0.65), (0.26, 1.45, 1.45))
        box(acc, "magH", (3.05 + dx * 1.15, -1.42, 0.65), (0.08, 0.85, 0.85))
    crack(acc, [(2.35, -2.07, 0.35), (2.8, -2.07, 0.85), (3.25, -2.07, 0.5), (3.75, -2.07, 0.95)], 0.08, "magH")


# ---------------------------------------------------------------- B  CINDER SOVEREIGN
def sovereign(acc, rng):
    for sx, fy in ((-1, -0.55), (1, 0.3)):
        limb(acc, "plate", [(sx * 0.42, 0.1, 3.35), (sx * 0.72, fy * 0.7, 1.9), (sx * 0.85, fy, 0.35)], [0.42, 0.28, 0.24])
        rock(acc, "ob", (sx * 0.74, fy * 0.7 - 0.12, 1.95), 0.36, (1, 1, 1.25), seed=3 + sx)
        spike(acc, "gold", (sx * 0.76, fy * 0.7 - 0.3, 2.15), (sx * 0.9, fy * 0.7 - 0.55, 2.8), 0.13)
        limb(acc, "ob", [(sx * 0.77, fy * 0.8, 1.55), (sx * 0.86, fy, 0.35)], [0.36, 0.3])
        plate(acc, "obL", [(sx * 0.55, fy - 0.1, 0.0), (sx * 1.15, fy - 0.1, 0.0), (sx * 0.86, fy - 0.95, 0.04)], 0.14)
        box(acc, "ob", (sx * 0.85, fy, 0.2), (0.6, 0.7, 0.4), taper=0.8)
        crack(acc, [(sx * 0.8, fy - 0.38, 0.5), (sx * 0.84, fy * 0.8 - 0.34, 1.3), (sx * 0.76, fy * 0.75 - 0.36, 1.6)])
    # tassets + tabard
    for sx in (-1, 1):
        for k, (a, ln) in enumerate(((0.5, 1.3), (0.9, 1.05))):
            plate(acc, "ob" if k else "plate", [(sx * 0.25 * (1 + k), -0.5 + k * 0.2, 3.5), (sx * (0.75 + k * 0.28), -0.4 + k * 0.25, 3.45),
                                              (sx * (0.95 + k * 0.3), -0.55 + k * 0.25, 3.45 - ln)], 0.14)
    plate(acc, "cloth", [(-0.34, -0.56, 3.5), (0.34, -0.56, 3.5), (0.42, -0.8, 1.7), (0.1, -0.84, 2.0), (0, -0.84, 1.25), (-0.2, -0.82, 1.85), (-0.42, -0.8, 1.6)], 0.08)
    limb(acc, "gold", [(-0.72, -0.3, 3.55), (0, -0.62, 3.45), (0.72, -0.3, 3.55)], [0.13, 0.13, 0.13], 6)
    rock(acc, "magH", (0, -0.72, 3.46), 0.16, (1, 0.6, 1), seed=5)
    # torso
    limb(acc, "plate", [(0, 0.05, 3.5), (0, 0.0, 4.2), (0, -0.05, 4.95)], [0.55, 0.66, 0.9], 8)
    for sx in (-1, 1):
        plate(acc, "ob", [(sx * 0.06, -0.92, 5.1), (sx * 0.92, -0.6, 5.3), (sx * 0.8, -0.72, 4.55), (sx * 0.06, -0.96, 4.25)], 0.2)
        limb(acc, "gold", [(sx * 0.92, -0.66, 5.32), (sx * 0.08, -1.02, 5.12)], [0.06, 0.06], 5)
        crack(acc, [(sx * 0.12, -1.07, 4.62), (sx * 0.42, -0.98, 4.95), (sx * 0.68, -0.86, 4.9)], 0.05)
    plate(acc, "magW", [(0, -1.12, 4.98), (0.2, -1.12, 4.65), (0, -1.12, 4.28), (-0.2, -1.12, 4.65)], 0.08)
    # head: closed helm, tall crown
    rock(acc, "obD", (0, -0.12, 5.75), 0.43, (0.9, 0.95, 1.1), seed=7)
    plate(acc, "plate", [(-0.34, -0.5, 5.98), (0.34, -0.5, 5.98), (0.22, -0.56, 5.45), (0, -0.62, 5.25), (-0.22, -0.56, 5.45)], 0.1)
    limb(acc, "magW", [(-0.26, -0.6, 5.8), (0, -0.66, 5.72), (0.26, -0.6, 5.8)], [0.045, 0.06, 0.045], 4)
    crack(acc, [(0, -0.65, 5.72), (0, -0.66, 5.45)], 0.03, "magH")
    ring(acc, "gold", (0, -0.12, 6.08), 0.4, 0.07, 10, math.pi / 2)
    for a, h in ((0.0, 1.15), (0.62, 0.8), (-0.62, 0.8), (1.25, 0.95), (-1.25, 0.95), (2.2, 0.6), (-2.2, 0.6), (3.14, 0.7)):
        base = V((math.sin(a) * 0.4, -0.12 - math.cos(a) * 0.4, 6.08))
        spike(acc, "gold" if a == 0 else "obL", base, base + V((math.sin(a) * 0.32, -math.cos(a) * 0.32, h)), 0.13)
    flame(acc, rng, 0, -0.1, 6.15, 0.55)
    # pauldrons and arms
    for sx in (-1, 1):
        rock(acc, "ob", (sx * 1.28, -0.05, 5.15), 0.66, (1.15, 1.0, 0.8), seed=11 + sx)
        plate(acc, "plate", [(sx * 0.9, -0.5, 5.35), (sx * 2.15, -0.4, 5.1), (sx * 1.95, -0.55, 4.65), (sx * 1.0, -0.65, 4.9)], 0.16)
        limb(acc, "gold", [(sx * 0.92, -0.62, 5.38), (sx * 2.16, -0.5, 5.12)], [0.07, 0.07], 5)
        for a, ln in ((0.35, 1.6), (0.85, 1.15)):
            base = V((sx * (1.3 + a * 0.35), 0.0, 5.45))
            limb(acc, "obL", [base, base + V((sx * math.sin(a) * ln * 0.6, 0.1, math.cos(a) * ln * 0.55)),
                              base + V((sx * math.sin(a) * ln * 0.75, 0.1, math.cos(a) * ln * 1.15))], [0.24, 0.14, 0.01], 6)
    # right arm out with the greatsword, left hand holds a fire
    limb(acc, "plate", [(1.3, -0.05, 4.95), (1.95, -0.3, 4.0), (2.3, -0.95, 3.35)], [0.34, 0.27, 0.24])
    limb(acc, "ob", [(2.02, -0.45, 3.85), (2.3, -0.92, 3.4)], [0.38, 0.3])
    rock(acc, "obD", (2.34, -1.05, 3.28), 0.31, seed=13)
    limb(acc, "plate", [(-1.3, -0.05, 4.95), (-2.15, -0.45, 4.0), (-2.65, -1.15, 3.75)], [0.34, 0.27, 0.24])
    limb(acc, "ob", [(-2.28, -0.65, 3.92), (-2.62, -1.1, 3.77)], [0.38, 0.3])
    rock(acc, "obD", (-2.72, -1.28, 3.72), 0.3, seed=15)
    rock(acc, "magW", (-2.74, -1.36, 4.25), 0.18, seed=2, jit=0.15)
    flame(acc, rng, -2.74, -1.36, 4.1, 0.75)
    grip, dirv = V((2.34, -1.08, 3.28)), V((0.5, -0.05, -0.87)).normalized()
    limb(acc, "leather", [grip - dirv * 0.75, grip + dirv * 0.35], [0.12, 0.12], 7)
    spike(acc, "gold", grip - dirv * 0.75, grip - dirv * 1.15, 0.2)
    guard = grip + dirv * 0.42
    across = V((dirv.z, 0, -dirv.x))
    for sx in (-1, 1):
        limb(acc, "gold", [guard, guard + across * sx * 0.55, guard + across * sx * 0.85 - dirv * 0.32], [0.16, 0.12, 0.02], 6)
    rock(acc, "magW", guard + V((0, -0.14, 0)), 0.15, seed=1)
    blade(acc, "obD", "magH", guard, guard + dirv * 3.65, 0.72, 0.16, across)
    for t in (0.9, 1.7, 2.5, 3.1):
        p = guard + dirv * t + across * 0.36
        flame(acc, rng, p.x, p.y - 0.05, p.z, 0.45)
    # torn cape
    hem = random.Random(5)
    nx, nz = 10, 6
    grid = []
    for j in range(nz + 1):
        t = j / nz
        w = 1.9 + 2.5 * t
        grid.append([V(((i / nx - 0.5) * w - 0.3 * t, 0.55 + 0.9 * t + math.sin(i * 2.4) * 0.2 * (0.3 + t),
                        5.2 - 4.7 * t + (hem.uniform(-0.55, 0.35) if j == nz else 0))) for i in range(nx + 1)])
    for j in range(nz):
        for i in range(nx):
            plate(acc, "cloth" if (i + j // 3) % 5 else "clothD", [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], 0.05)
    for i in range(0, nx, 2):
        crack(acc, [grid[nz][i] + V((0, -0.06, 0)), grid[nz][i + 1] + V((0, -0.06, 0))], 0.05)
    # ring of floating blades
    c = V((0, 0.95, 5.45))
    ring(acc, "magH", c, 1.75, 0.05, 36)
    for a in (-2.15, -1.45, -0.75, 0.0, 0.75, 1.45, 2.15):
        out = V((math.sin(a), 0, math.cos(a)))
        blade(acc, "obL", "mag", c + out * 1.9, c + out * (3.35 if a == 0 else 3.0), 0.36, 0.1, V((out.z, 0, -out.x)))


# ---------------------------------------------------------------- C  EMBER SERAPH
def seraph(acc, rng):
    z0 = 1.15  # she hovers
    # flame skirt: layered blade plates tapering to a point
    for k in range(10):
        a = k * math.tau / 10 + 0.31
        out = V((math.sin(a), -math.cos(a) * 0.75, 0))
        tan = V((math.cos(a), math.sin(a) * 0.75, 0))
        top = V((0, 0, z0 + 2.55)) + out * 0.4
        mid = V((0, 0.1, z0 + 1.4)) + out * 0.95
        tip = V((0, 0.35, z0 - 0.15 - (k % 3) * 0.28)) + out * 0.75
        plate(acc, "cloth" if k % 2 else "clothD", [top - tan * 0.18, top + tan * 0.18, mid + tan * 0.34, tip, mid - tan * 0.34], 0.06)
        crack(acc, [mid + out * 0.07, tip + out * 0.05], 0.04, "mag" if k % 2 else "magH")
    for k in range(5):
        a = k * math.tau / 5
        flame(acc, rng, math.sin(a) * 0.4, math.cos(a) * 0.3, z0 - 0.55, 0.75)
    limb(acc, "magH", [(0, 0.1, z0 + 1.7), (0, 0.15, z0 + 0.5), (0.15, 0.35, z0 - 0.6)], [0.34, 0.2, 0.02], 7)
    # waist, breastplate
    ring(acc, "goldL", (0, 0, z0 + 2.6), 0.42, 0.09, 12, math.pi / 2)
    limb(acc, "plate", [(0, 0, z0 + 2.55), (0, 0, z0 + 3.0), (0, -0.05, z0 + 3.65)], [0.36, 0.3, 0.56], 8)
    for sx in (-1, 1):
        plate(acc, "gold", [(sx * 0.04, -0.58, z0 + 3.75), (sx * 0.56, -0.38, z0 + 3.88), (sx * 0.44, -0.5, z0 + 3.4), (sx * 0.04, -0.56, z0 + 3.1)], 0.12)
    rock(acc, "magW", (0, -0.68, z0 + 3.52), 0.17, (0.8, 0.6, 1.2), seed=2)
    plate(acc, "goldL", [(0.14, -0.5, z0 + 2.65), (0, -0.55, z0 + 2.05), (-0.14, -0.5, z0 + 2.65)], 0.08)
    # head, long burning hair, horned crown, halo
    limb(acc, "skin", [(0, -0.05, z0 + 3.7), (0, -0.08, z0 + 4.0)], [0.17, 0.15], 7)
    rock(acc, "bone", (0, -0.12, z0 + 4.28), 0.36, (0.9, 0.9, 1.08), sub=2, jit=0.0)
    plate(acc, "gold", [(-0.36, -0.42, z0 + 4.42), (0, -0.5, z0 + 4.28), (0.36, -0.42, z0 + 4.42), (0, -0.46, z0 + 4.78)], 0.08)
    for sx in (-1, 1):
        rock(acc, "magW", (sx * 0.13, -0.45, z0 + 4.25), 0.06, (1.5, 0.4, 0.6), seed=1, jit=0.0)
        limb(acc, "obD", [(sx * 0.28, -0.15, z0 + 4.55), (sx * 0.7, 0.0, z0 + 4.85), (sx * 0.85, -0.05, z0 + 5.35), (sx * 0.62, -0.2, z0 + 5.75)], [0.14, 0.11, 0.07, 0.01], 6)
        limb(acc, "mag", [(sx * 0.28, 0.05, z0 + 4.45), (sx * 0.7, 0.35, z0 + 3.8), (sx * 0.95, 0.5, z0 + 3.1), (sx * 1.35, 0.7, z0 + 2.7)], [0.2, 0.22, 0.14, 0.01], 6)
    limb(acc, "magH", [(0, 0.2, z0 + 4.5), (0, 0.55, z0 + 3.9), (0.1, 0.8, z0 + 3.0), (-0.1, 1.0, z0 + 2.1)], [0.3, 0.34, 0.22, 0.01], 7)
    hc = V((0, 0.35, z0 + 4.75))
    ring(acc, "magH", hc, 0.95, 0.07, 30)
    ring(acc, "goldL", hc, 0.72, 0.04, 24)
    for k in range(12):
        a = k * math.tau / 12
        out = V((math.sin(a), 0, math.cos(a)))
        spike(acc, "magW" if k % 3 == 0 else "magH", hc + out * 0.98, hc + out * (1.5 if k % 3 == 0 else 1.22), 0.07)
    # shoulders and arms
    for sx in (-1, 1):
        rock(acc, "gold", (sx * 0.68, -0.02, z0 + 3.78), 0.28, (1.2, 1.0, 0.75), seed=7 + sx)
        spike(acc, "obD", (sx * 0.75, 0, z0 + 3.9), (sx * 1.35, 0.05, z0 + 4.35), 0.14)
    limb(acc, "bone", [(0.7, 0, z0 + 3.7), (1.25, -0.35, z0 + 3.1), (1.3, -1.0, z0 + 3.0)], [0.15, 0.12, 0.1])
    limb(acc, "ob", [(1.27, -0.55, z0 + 3.05), (1.3, -0.95, z0 + 3.0)], [0.2, 0.16])
    rock(acc, "bone", (1.3, -1.08, z0 + 3.0), 0.14, seed=3)
    limb(acc, "bone", [(-0.7, 0, z0 + 3.7), (-1.4, -0.25, z0 + 3.35), (-1.95, -0.7, z0 + 3.55)], [0.15, 0.12, 0.1])
    limb(acc, "ob", [(-1.6, -0.43, z0 + 3.42), (-1.92, -0.68, z0 + 3.54)], [0.2, 0.16])
    rock(acc, "bone", (-2.02, -0.76, z0 + 3.6), 0.14, seed=5)
    rock(acc, "magW", (-2.1, -0.85, z0 + 4.1), 0.2, seed=2, jit=0.1)
    flame(acc, rng, -2.1, -0.85, z0 + 4.05, 0.5)
    ring(acc, "magH", (-2.1, -0.85, z0 + 4.1), 0.4, 0.025, 16, 0.5)
    # twin-bladed glaive
    a, b = V((1.05, -1.1, z0 + 0.9)), V((1.6, -1.1, z0 + 5.2))
    limb(acc, "gold", [a, b], [0.075, 0.075], 7)
    d = (b - a).normalized()
    for end, sgn in ((b, 1), (a, -1)):
        side = V((d.z, 0, -d.x)) * sgn
        plate(acc, "obD", [end, end + d * sgn * 0.45 + side * 0.55, end + d * sgn * 1.45 + side * 0.4, end + d * sgn * 1.9 - side * 0.12,
                           end + d * sgn * 1.0 + side * 0.08], 0.1)
        crack(acc, [end + d * sgn * 0.45 + side * 0.55 + V((0, -0.09, 0)), end + d * sgn * 1.45 + side * 0.4 + V((0, -0.09, 0)),
                    end + d * sgn * 1.9 - side * 0.12 + V((0, -0.09, 0))], 0.055, "magH")
        ring(acc, "magH", end, 0.17, 0.05, 8, math.pi / 2)
    # wings of obsidian blades
    for sx in (-1, 1):
        shoulder = V((sx * 0.35, 0.55, z0 + 3.55))
        elbow = V((sx * 1.9, 0.85, z0 + 4.75))
        wrist = V((sx * 3.4, 0.95, z0 + 4.95))
        limb(acc, "ob", [shoulder, elbow, wrist, wrist + V((sx * 0.5, 0, 0.65))], [0.2, 0.17, 0.12, 0.02], 7)
        crack(acc, [shoulder + V((0, -0.2, 0)), elbow + V((0, -0.19, 0)), wrist + V((0, -0.15, 0))], 0.05, "magH")
        feathers = ((0.0, 0.12, 2.0, 0.2), (0.25, 0.3, 2.5, 0.3), (0.5, 0.45, 2.9, 0.42), (0.75, 0.62, 3.15, 0.58),
                    (1.0, 0.85, 3.2, 0.8), (1.3, 1.1, 3.1, 1.05), (1.65, 1.38, 2.8, 1.35), (1.95, 1.7, 2.3, 1.7))
        for i, (t, ang, ln, _) in enumerate(feathers):
            base = shoulder.lerp(elbow, min(t, 1.0)) if t <= 1.0 else elbow.lerp(wrist, t - 1.0)
            out = V((sx * math.sin(ang), 0.06, -math.cos(ang)))
            base = base + V((0, 0.03 * (i % 2), 0))
            blade(acc, "obD" if i % 2 else "ob", "mag" if i % 2 else "magH", base, base + out * ln, 0.5, 0.08,
                  V((math.cos(ang), 0, sx * math.sin(ang))))
        for ang, ln in ((2.1, 1.5), (2.6, 1.15)):
            out = V((sx * math.sin(ang), 0, -math.cos(ang)))
            blade(acc, "obL", "magH", wrist, wrist + out * ln, 0.38, 0.08, V((out.z, 0, -out.x)))
    for k in range(14):  # drifting embers
        p = V((rng.uniform(-3, 3), rng.uniform(-1.4, 0.2), rng.uniform(0.6, 5.5)))
        if abs(p.x) > 1.6:
            rock(acc, "magH", p, 0.07, seed=k, jit=0.2)


# ---------------------------------------------------------------- scene + renders
scn = bpy.data.scenes.get("Boss5Concepts") or bpy.data.scenes.new("Boss5Concepts")
bpy.context.window.scene = scn
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass


def build(tag, fn, x):
    rng = random.Random(55)
    acc = Acc("boss" + tag)
    dais(acc, rng)
    fn(acc, rng)
    hero(acc, -3.6, -2.9)
    obs = []
    for col, (verts, faces) in acc.acc.items():
        me = bpy.data.meshes.new(f"B5{tag}_{col}")
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.materials.append(material(col))
        ob = bpy.data.objects.new(f"B5{tag}_{col}", me)
        ob.location.x = x
        scn.collection.objects.link(ob)
        obs.append(ob)
    return obs


BOSSES = (("A", tyrant), ("B", sovereign), ("C", seraph))
for i, (tag, fn) in enumerate(BOSSES):
    build(tag, fn, i * 60.0)

world = bpy.data.worlds.get("B5_World") or bpy.data.worlds.new("B5_World")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.055, 0.022, 0.028, 1)
bg.inputs["Strength"].default_value = 1.0
scn.world = world
for name, energy, colour, rot in (("key", 4.4, (1.0, 0.88, 0.78), (52, 0, -38)), ("rim", 4.5, (1.0, 0.42, 0.2), (68, 0, 145)),
                                  ("fill", 2.6, (0.6, 0.68, 1.0), (70, 0, 40))):
    sun = bpy.data.objects.new("B5_" + name, bpy.data.lights.new("B5_" + name, "SUN"))
    sun.data.energy, sun.data.color = energy, colour
    sun.rotation_euler = tuple(math.radians(a) for a in rot)
    scn.collection.objects.link(sun)
cam = bpy.data.objects.new("B5_Cam", bpy.data.cameras.new("B5_Cam"))
scn.collection.objects.link(cam)
scn.camera = cam
cam.data.lens = 58
scn.render.resolution_x, scn.render.resolution_y = 1000, 1100
for i, (tag, fn) in enumerate(BOSSES):
    target = V((i * 60.0, 0, 3.45))
    cam.location = target + V((-6.2, -21.0, 2.4))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.render.filepath = os.path.join(OUT5, f"Boss_{tag}.png")
    bpy.ops.render.render(write_still=True)
print("rendered")
