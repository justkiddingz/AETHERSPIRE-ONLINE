"""Soul Grimoire shadows - NEW CONCEPTS (user 2026-12-09: "the two shadows don't look cool"). Same roles: HUNTER = single target,
GIANT = area (half body out of a shadow pool). Fix for the old look (thin stick limbs, no mass): big armour silhouettes,
layered plates, one strong weapon / feature each, glowing cracks.  Renders Assets/Blender/GrimShadows/v2_A.png / v2_B.png.
    exec(open(r"<repo>/Assets/Blender/scripts/grim_shadow_concepts_v2.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_v1 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "grim_shadow_concepts.py"), encoding="utf-8").read()
_pool = _v1[_v1.index("def pool("):_v1.index("def big_arm(")]   # the shadow pool under a giant
_v1 = _v1.split("# ---------------------------------------------------------------- HUNTERS")[0].replace('"GrimShadows"', '"GrimShadows2"')
exec(_v1 + _pool)
import bpy, bmesh, math, random
from mathutils import Vector
V = Vector

PLATE = mat("plate", "2B1B4E", 0.38)
RIM = mat("rim", "7B4FD0", 0.35, "7B4FD0", 0.5)
STEEL = mat("steel", "B79CFF", 0.25, "8E5BFF", 1.6)


def plate(parent, outline, y, depth, material=PLATE, bevel=0.82):
    """faceted armour plate: outline [(x, z)] at y, a smaller face pushed toward the viewer (-Y)"""
    bm = bmesh.new()
    cx = sum(p[0] for p in outline) / len(outline)
    cz = sum(p[1] for p in outline) / len(outline)
    back = [bm.verts.new((x, y + depth * 0.3, z)) for x, z in outline]
    mid = [bm.verts.new((x, y, z)) for x, z in outline]
    front = [bm.verts.new((cx + (x - cx) * bevel, y - depth, cz + (z - cz) * bevel)) for x, z in outline]
    n = len(outline)
    for a, b in ((back, mid), (mid, front)):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(front)
    bm.faces.new(back[::-1])
    return add("plate", bm, material, parent)


def mirror(pts):
    return [(-x, z) for x, z in pts][::-1]


def both(parent, outline, y, depth, material=PLATE, bevel=0.82):
    plate(parent, outline, y, depth, material, bevel)
    plate(parent, mirror(outline), y, depth, material, bevel)


def spike(parent, base, tip, r, material=RIM, sides=4):
    b, t = V(base), V(tip)
    return limb(parent, [b, b.lerp(t, 0.5) + V((0, 0, 0.04)), t], [r, r * 0.55, 0], material, sides)


def crack(parent, pts, r=0.022, material=GLOW):
    radii = [0] + [r] * (len(pts) - 2) + [0]
    return limb(parent, pts, radii, material, 4)


def flame(parent, rng, base, height, width, material, n=5, lean=0.3):
    """tongues of shadow smoke rising from a point"""
    b = V(base)
    for i in range(n):
        x = (i - (n - 1) / 2) / max(1, n - 1) * width * 2
        h = height * rng.uniform(0.6, 1.1)
        limb(parent, [b + V((x * 0.5, 0, 0)), b + V((x + lean * 0.4, 0.08, h * 0.45)), b + V((x * 0.7 + lean, 0.12, h * 0.75)),
                      b + V((x * 1.1 + lean * 1.5, 0.16, h))], [width * 0.38, width * 0.3, width * 0.14, 0], material, 4)


def tail_smoke(parent, rng, top_z, n=9, r=0.5):
    for i in range(n):
        a = i / n * math.tau
        x, y = math.cos(a) * r, math.sin(a) * r * 0.6
        limb(parent, [(x * 0.7, y * 0.7, top_z), (x * 1.15, y, top_z * 0.55), (x * 0.9 + rng.uniform(-0.2, 0.2), y, rng.uniform(0.0, top_z * 0.28))],
             [0.2, 0.11, 0], DEEP if i % 2 else MID, 4)


def chest(parent, z, w, h, y, core=True):
    """layered cuirass: two pectoral plates, 3 belly lames, a glowing core"""
    both(parent, [(0.03, z + h * 0.55), (w * 0.75, z + h * 0.75), (w, z + h * 0.25), (w * 0.55, z - h * 0.2), (0.03, z - h * 0.05)], y, 0.16)
    for i in range(3):
        k = 1 - i * 0.18
        zz = z - h * 0.28 - i * h * 0.24
        plate(parent, [(-w * 0.55 * k, zz + h * 0.1), (0, zz + h * 0.02), (w * 0.55 * k, zz + h * 0.1), (w * 0.42 * k, zz - h * 0.08),
                       (0, zz - h * 0.16), (-w * 0.42 * k, zz - h * 0.08)], y + 0.04 + 0.02 * i, 0.09)
    if core:
        plate(parent, [(0, z + h * 0.5), (w * 0.16, z + h * 0.2), (0, z - h * 0.12), (-w * 0.16, z + h * 0.2)], y - 0.19, 0.08, HOT, 0.5)


def pauldrons(parent, x, z, size, y, spikes=3):
    both(parent, [(x - size * 0.55, z + size * 0.5), (x + size * 0.25, z + size * 0.75), (x + size * 0.95, z + size * 0.15), (x + size * 0.6, z - size * 0.35),
                  (x - size * 0.35, z - size * 0.15)], y, size * 0.4)
    for s in (-1, 1):
        for i in range(spikes):
            t = i / max(1, spikes - 1)
            base = (s * (x + size * (0.05 + 0.65 * t)), y, z + size * (0.65 - 0.35 * t))
            spike(parent, base, (s * (x + size * (0.25 + 1.15 * t)), y + 0.1, z + size * (1.55 - 0.65 * t)), size * 0.17)


def horns(parent, base_x, base_z, path, r, material=RIM):
    for s in (-1, 1):
        pts = [(s * base_x, 0, base_z)] + [(s * x, y, z) for x, y, z in path]
        limb(parent, pts, [r * (1 - i / (len(pts) - 1)) for i in range(len(pts))], material, 5)


def arm(root, name, sh, el, wr, r, hand_dir=None, claws_n=0, claw_len=0.0, bracer=True):
    a = empty(name, root, sh)
    s = V(sh)
    e, w = V(el) - s, V(wr) - s
    limb(a, [(0, 0, 0), e * 0.5, e], [r * 1.05, r * 0.85, r * 0.7], DARK, 6)
    limb(a, [e, e.lerp(w, 0.4), e.lerp(w, 0.8), w], [r * 0.75, r * 1.25, r * 1.05, r * 0.7], PLATE if bracer else DARK, 6)
    if bracer:
        for t in (0.28, 0.82):
            limb(a, [e.lerp(w, t - 0.05), e.lerp(w, t + 0.05)], [r * 1.34, r * 1.28], RIM, 6)
        spike(a, e, e + V((s.x * 0.35, 0.15, 0.3)), r * 0.55)
    blob(a, w + (w - e).normalized() * r * 0.7, (r * 0.95, r * 0.85, r * 0.95), DARK, 1, 0.1, 5)
    if claws_n:
        claws(a, w + (w - e).normalized() * r * 1.3, hand_dir or (w - e), claws_n, claw_len, r * 0.55, r * 0.27)
    return a


# ================================================================ HUNTERS (about 1.5 x player)
def h_reaper(root):
    """A1 armoured reaper: hood, huge scythe over the shoulder, ragged cape, no legs (smoke)"""
    rng = random.Random(11)
    body = empty("body", root)
    tail_smoke(body, rng, 1.35, 11, 0.4)
    limb(body, [(0, 0.05, 1.15), (0, 0.02, 1.6), (0, 0, 2.05), (0, 0, 2.35)], [0.2, 0.26, 0.46, 0.22], DARK, 8)
    chest(body, 2.0, 0.5, 0.6, -0.4)
    pauldrons(body, 0.42, 2.25, 0.42, -0.08)
    limb(body, [(0, 0.0, 2.2), (0, -0.07, 2.62)], [0.23, 0.17], DARK, 7)
    for i in range(9):  # cape
        x = -1.0 + i * 0.25
        blade(body, [(x * 0.45, 0.42, 2.35), (x * 0.85, 0.55, 1.6), (x * 1.15, 0.62, 0.85), (x * 1.25 + rng.uniform(-0.1, 0.1), 0.65, rng.uniform(0.1, 0.55))],
              [0.3, 0.34, 0.26, 0.0], MID if i % 2 else DEEP)
    head = empty("head", root, (0, -0.1, 2.68))
    blob(head, (0, 0.08, 0.03), (0.32, 0.34, 0.36), PLATE, 2, 0.03, 3)
    blob(head, (0, -0.16, -0.04), (0.21, 0.17, 0.25), DEEP, 2, 0.02, 4)
    both(head, [(0.03, 0.42), (0.34, 0.22), (0.36, -0.2), (0.24, -0.34), (0.23, 0.06), (0.03, 0.24)], -0.2, 0.08)
    spike(head, (0, 0.0, 0.36), (0.0, 0.42, 0.72), 0.2, PLATE, 5)
    eyes(head, (0, -0.34, -0.01), 0.09, 0.075, 0.03, 0.9)
    crack(head, [(0, -0.33, -0.1), (0.04, -0.34, -0.18), (-0.01, -0.3, -0.27)], 0.015)
    arm(root, "armL", (-0.62, -0.05, 2.18), (-1.0, -0.15, 1.72), (-0.82, -0.62, 1.6), 0.16)
    arm(root, "armR", (0.62, -0.05, 2.18), (1.05, -0.2, 1.8), (0.72, -0.62, 2.05), 0.16)
    scythe = empty("scythe", root)
    limb(scythe, [(-1.15, -0.72, 1.2), (0.1, -0.75, 1.85), (1.25, -0.6, 2.75)], [0.06, 0.075, 0.07], DEEP, 6)
    spike(scythe, (-1.15, -0.72, 1.2), (-1.45, -0.72, 0.98), 0.12)
    blob(scythe, (1.2, -0.62, 2.72), (0.17, 0.13, 0.17), RIM, 1, 0.15, 8)
    blade(scythe, [(1.2, -0.62, 2.75), (0.65, -0.64, 3.45), (-0.35, -0.66, 3.55), (-1.25, -0.68, 3.1), (-1.75, -0.7, 2.35)],
          [0.5, 0.62, 0.48, 0.28, 0.0], STEEL, 0.07)
    blade(scythe, [(1.12, -0.7, 2.55), (0.62, -0.72, 3.18), (-0.3, -0.74, 3.32), (-1.2, -0.75, 2.94), (-1.75, -0.74, 2.35)],
          [0.03, 0.09, 0.08, 0.05, 0.0], HOT, 0.03)
    spike(scythe, (1.3, -0.62, 2.85), (1.85, -0.62, 3.1), 0.14, STEEL)


def h_oni(root):
    """A2 oni blade-master: horned war mask, twin long swords, burning scarf, strong legs in a low guard"""
    rng = random.Random(23)
    body = empty("body", root)
    legs = empty("legs", root)
    for s in (-1, 1):
        limb(legs, [(s * 0.2, 0, 1.4), (s * 0.55, -0.15, 0.85), (s * 0.62, 0.05, 0.2)], [0.23, 0.17, 0.12], DARK, 6)
        limb(legs, [(s * 0.53, -0.16, 0.92), (s * 0.6, -0.08, 0.5), (s * 0.62, 0.02, 0.18)], [0.2, 0.21, 0.13], PLATE, 6)
        spike(legs, (s * 0.55, -0.3, 0.9), (s * 0.7, -0.55, 1.15), 0.12)
        limb(legs, [(s * 0.62, 0.08, 0.2), (s * 0.66, -0.25, 0.06)], [0.15, 0.05], RIM, 5)
    limb(body, [(0, 0.03, 1.3), (0, 0, 1.55), (0, -0.04, 2.0), (0, 0, 2.3)], [0.27, 0.22, 0.46, 0.22], DARK, 8)
    chest(body, 1.98, 0.52, 0.62, -0.42)
    pauldrons(body, 0.46, 2.18, 0.46, -0.1, 2)
    limb(body, [(0, 0.0, 2.18), (0, -0.06, 2.66)], [0.22, 0.16], DARK, 7)
    for i, x in enumerate((-0.36, -0.12, 0.12, 0.36)):  # waist armour skirt
        plate(body, [(x - 0.13, 1.45), (x + 0.13, 1.45), (x * 1.35 + 0.1, 0.85), (x * 1.35, 0.68), (x * 1.35 - 0.1, 0.85)], -0.27 - 0.03 * (i % 2), 0.07)
    for s in (-1, 1):  # burning scarf flying back
        blade(body, [(s * 0.16, 0.2, 2.42), (s * 0.9, 0.5, 2.5), (s * 1.35, 0.62, 2.95), (s * 2.0, 0.7, 2.8), (s * 2.35, 0.75, 3.25)],
              [0.28, 0.36, 0.28, 0.18, 0.0], EDGE)
    head = empty("head", root, (0, -0.1, 2.7))
    blob(head, (0, 0.08, 0.02), (0.27, 0.27, 0.3), DEEP, 2, 0.03, 7)
    plate(head, [(-0.27, 0.18), (-0.1, 0.27), (0, 0.2), (0.1, 0.27), (0.27, 0.18), (0.2, -0.14), (0.08, -0.28), (-0.08, -0.28), (-0.2, -0.14)], -0.2, 0.12, BONE, 0.7)
    eyes(head, (0, -0.35, 0.06), 0.1, 0.075, 0.028, 1.0, GLOW)
    for s in (-1, 1):
        spike(head, (s * 0.06, -0.3, -0.18), (s * 0.12, -0.38, -0.02), 0.035, HOT)
    crack(head, [(0, -0.33, 0.16), (0.04, -0.34, 0.02), (-0.02, -0.33, -0.1)], 0.014)
    horns(head, 0.15, 0.22, [(0.45, 0, 0.45), (0.55, -0.1, 0.85), (0.42, -0.18, 1.12)], 0.11)
    flame(head, rng, (0, 0.2, 0.2), 0.85, 0.22, MID, 5, 0.25)
    arm(root, "armL", (-0.66, -0.05, 2.12), (-1.08, -0.15, 1.66), (-1.05, -0.6, 1.38), 0.165)
    arm(root, "armR", (0.66, -0.05, 2.12), (1.12, -0.12, 1.9), (0.98, -0.6, 2.25), 0.165)
    for name, grip, tip, bend in (("swordL", (-1.05, -0.72, 1.35), (-2.35, -0.9, 0.35), -0.22), ("swordR", (0.98, -0.72, 2.3), (1.75, -0.75, 4.0), 0.3)):
        sw = empty(name, root)
        g, t = V(grip), V(tip)
        d = (t - g).normalized()
        side = d.cross(V((0, 1, 0))).normalized()
        limb(sw, [g - d * 0.35, g + d * 0.1], [0.06, 0.06], DEEP, 6)
        limb(sw, [g + d * 0.1 - side * 0.2, g + d * 0.12, g + d * 0.1 + side * 0.2], [0, 0.09, 0], RIM, 4)
        blade(sw, [g + d * 0.15, g.lerp(t, 0.45) + side * bend, g.lerp(t, 0.8) + side * bend * 0.85, t], [0.24, 0.25, 0.19, 0.0], STEEL, 0.05)
        blade(sw, [g + d * 0.2 + V((0, -0.05, 0)), g.lerp(t, 0.45) + side * bend + V((0, -0.05, 0)), t + V((0, -0.05, 0))], [0.03, 0.05, 0.0], HOT, 0.02)


def h_wing(root):
    """A3 fallen-angel hunter: blade wings, crowned faceless helm, arm blades, floating"""
    rng = random.Random(37)
    body = empty("body", root)
    legs = empty("legs", root)
    for s in (-1, 1):
        limb(legs, [(s * 0.14, 0, 1.5), (s * 0.24, -0.1, 0.98), (s * 0.18, 0.1, 0.32)], [0.2, 0.12, 0.0], DARK, 5)
        limb(legs, [(s * 0.23, -0.12, 1.0), (s * 0.21, -0.02, 0.66), (s * 0.18, 0.08, 0.34)], [0.15, 0.12, 0.0], PLATE, 5)
    limb(body, [(0, 0, 1.4), (0, 0, 1.65), (0, -0.04, 2.1), (0, 0, 2.38)], [0.24, 0.18, 0.4, 0.17], DARK, 8)
    chest(body, 2.08, 0.46, 0.6, -0.36)
    pauldrons(body, 0.36, 2.3, 0.34, -0.08, 2)
    limb(body, [(0, 0.0, 2.25), (0, -0.05, 2.68)], [0.19, 0.14], DARK, 7)
    for s in (-1, 1):
        plate(body, [(s * 0.06, 1.55), (s * 0.34, 1.5), (s * 0.6, 0.85), (s * 0.42, 1.05), (s * 0.12, 1.2)][::s], -0.22, 0.07)
        w = empty("wing" + ("R" if s > 0 else "L"), root)
        limb(w, [(s * 0.25, 0.3, 2.25), (s * 1.0, 0.45, 3.15), (s * 1.9, 0.5, 3.4), (s * 2.65, 0.55, 3.05)], [0.14, 0.11, 0.08, 0.0], PLATE, 5)
        for i in range(7):  # blade feathers hanging from the wing bone
            t = i / 6
            root_p = V((s * (0.5 + 2.0 * t), 0.5 + 0.01 * i, 2.65 + 0.85 * math.sin(math.pi * (0.2 + 0.7 * t))))
            end = root_p + V((s * (0.15 + 0.75 * t), 0.05, -(1.65 - 0.55 * t)))
            blade(w, [root_p, root_p.lerp(end, 0.45) + V((s * 0.18, 0, 0)), end], [0.26, 0.3, 0.0], STEEL if i % 2 else EDGE, 0.05)
    head = empty("head", root, (0, -0.08, 2.72))
    limb(head, [(0, 0, -0.3), (0, -0.02, -0.05), (0, 0, 0.18), (0, 0.03, 0.3)], [0.07, 0.23, 0.22, 0.05], PLATE, 7)
    crack(head, [(-0.2, -0.17, 0.05), (0, -0.25, 0.01), (0.2, -0.17, 0.05)], 0.035, HOT)
    crack(head, [(0, -0.25, 0.0), (0, -0.24, -0.14), (0, -0.14, -0.28)], 0.022, HOT)
    for i, (x, h) in enumerate(((-0.24, 0.35), (-0.12, 0.52), (0.0, 0.72), (0.12, 0.52), (0.24, 0.35))):
        spike(head, (x * 0.8, -0.02, 0.22), (x * 1.5, 0.02, 0.22 + h), 0.07, RIM if i % 2 == 0 else STEEL)
    for s, n in ((-1, "armL"), (1, "armR")):
        a = arm(root, n, (s * 0.55, -0.05, 2.22), (s * 1.0, -0.2, 1.78), (s * 1.02, -0.62, 1.5), 0.14)
        o = V((s * 0.55, -0.05, 2.22))
        blade(a, [V((s * 1.0, -0.42, 1.72)) - o, V((s * 1.28, -0.75, 1.3)) - o, V((s * 1.5, -0.9, 0.65)) - o, V((s * 1.45, -0.95, 0.15)) - o],
              [0.16, 0.34, 0.22, 0.0], STEEL, 0.06)
    flame(body, rng, (0, 0.25, 0.4), 0.7, 0.3, DEEP, 5, 0.2)


# ================================================================ GIANTS (half body out of the pool, about 2.5 x player)
def giant_base(body, rng):
    limb(body, [(0, 0.15, 0.0), (0, 0.1, 0.8), (0, 0.02, 1.6), (0, -0.1, 2.55), (0, 0, 3.1)], [0.95, 0.65, 0.85, 1.3, 0.55], DARK, 10)
    skirt = empty("legs", body.parent)
    for i in range(10):
        a = i / 10 * math.tau
        flame(skirt, rng, (math.cos(a) * 0.95, math.sin(a) * 0.55, 0), 0.95, 0.2, DEEP if i % 2 else MID, 3, math.cos(a) * 0.35)


def g_lord(root):
    """B1 demon lord: great curved horns, crown, jaw, heavy layered armour, chains, giant fists"""
    rng = random.Random(51)
    pool(root, rng, 2.2)
    body = empty("body", root)
    giant_base(body, rng)
    chest(body, 2.45, 1.3, 1.5, -1.05)
    pauldrons(body, 1.0, 2.95, 1.05, -0.2, 3)
    for i in range(7):  # spine spikes behind the neck
        x = -0.9 + i * 0.3
        spike(body, (x, 0.6, 3.0), (x * 2.0, 0.9, 4.4 - abs(x) * 0.5), 0.2, MID)
    head = empty("head", root, (0, -1.0, 3.92))
    head.scale = (1.35, 1.35, 1.35)
    limb(body, [(0, -0.3, 3.0), (0, -0.7, 3.6)], [0.45, 0.32], DARK, 7)
    blob(head, (0, 0.05, 0.04), (0.5, 0.46, 0.46), DARK, 2, 0.04, 61)
    both(head, [(0.04, 0.46), (0.38, 0.38), (0.54, 0.1), (0.34, 0.02), (0.04, 0.12)], -0.38, 0.2)
    plate(head, [(-0.34, -0.18), (0.34, -0.18), (0.26, -0.5), (0.1, -0.68), (-0.1, -0.68), (-0.26, -0.5)], -0.36, 0.16)
    for i in range(6):
        x = -0.22 + i * 0.088
        spike(head, (x, -0.52, -0.2), (x, -0.54, -0.36), 0.035, HOT)
    eyes(head, (0, -0.52, 0.04), 0.19, 0.13, 0.05, 1.0)
    horns(head, 0.4, 0.24, [(1.05, 0.05, 0.35), (1.55, -0.05, 0.95), (1.45, -0.3, 1.65), (1.0, -0.5, 1.95)], 0.27)
    for i, (x, h) in enumerate(((-0.24, 0.45), (0.0, 0.8), (0.24, 0.45))):
        spike(head, (x, -0.15, 0.4), (x * 1.5, -0.1, 0.4 + h), 0.12, STEEL)
    for s, n in ((-1, "armL"), (1, "armR")):
        a = arm(root, n, (s * 1.55, -0.2, 2.9), (s * 2.55, -0.35, 1.95), (s * 2.35, -1.15, 1.0), 0.42, (0, -0.7, -0.6), 4, 0.75)
        o = V((s * 1.55, -0.2, 2.9))
        for k in range(6):  # broken chain off the wrist
            p = V((s * (2.55 + 0.05 * (k % 2)), -1.0, 1.15 - k * 0.19)) - o
            limb(a, [p + V((-0.09, 0, 0)), p + V((0, -0.05 * (k % 2), -0.11)), p + V((0.09, 0, 0))], [0.035, 0.045, 0.035], RIM, 4)
    for s in (-1, 1):
        crack(body, [(s * 0.35, -1.05, 1.7), (s * 0.6, -0.98, 1.35), (s * 0.45, -0.85, 0.95), (s * 0.65, -0.7, 0.55)], 0.05)


def g_knight(root):
    """B2 abyss colossus knight: sealed helm with one burning slit, tower pauldrons, a greatsword planted in the pool"""
    rng = random.Random(63)
    pool(root, rng, 2.2)
    body = empty("body", root)
    giant_base(body, rng)
    chest(body, 2.4, 1.35, 1.5, -1.05)
    both(body, [(0.85, 3.55), (1.75, 3.95), (2.55, 3.35), (2.3, 2.45), (1.35, 2.6)], -0.35, 0.55)
    both(body, [(1.05, 3.8), (1.6, 4.75), (2.0, 3.85)], -0.05, 0.22, RIM)
    both(body, [(1.75, 3.75), (2.55, 4.25), (2.45, 3.45)], 0.05, 0.2, RIM)
    both(body, [(1.5, 3.1), (2.15, 2.9), (1.9, 2.15), (1.4, 2.35)], -0.75, 0.2, MID)
    limb(body, [(0, -0.2, 2.9), (0, -0.7, 3.55)], [0.5, 0.34], DARK, 8)
    head = empty("head", root, (0, -0.75, 3.7))
    limb(head, [(0, 0, -0.45), (0, 0, -0.1), (0, 0.02, 0.35), (0, 0.05, 0.62)], [0.34, 0.52, 0.46, 0.14], PLATE, 8)
    plate(head, [(-0.46, 0.16), (0.46, 0.16), (0.4, -0.04), (-0.4, -0.04)], -0.47, 0.06, DEEP, 0.9)
    crack(head, [(-0.38, -0.56, 0.06), (0, -0.62, 0.05), (0.38, -0.56, 0.06)], 0.05, HOT)
    crack(head, [(0, -0.6, 0.02), (0, -0.56, -0.2), (0, -0.42, -0.4)], 0.03)
    plate(head, [(-0.07, 0.35), (0, 1.15), (0.07, 0.35)], -0.45, 0.1, STEEL, 0.7)
    horns(head, 0.42, 0.15, [(0.85, 0.05, 0.45), (0.9, 0.0, 1.15)], 0.19)
    flame(head, rng, (0, 0.3, 0.4), 1.3, 0.35, MID, 6, 0.35)
    arm(root, "armL", (-1.75, -0.25, 2.85), (-2.65, -0.45, 1.9), (-2.3, -1.2, 0.95), 0.44, (-0.2, -0.7, -0.6), 4, 0.55)
    arm(root, "armR", (1.75, -0.25, 2.85), (2.45, -0.65, 2.05), (1.75, -1.55, 2.0), 0.44)
    sw = empty("sword", root)
    blade(sw, [(1.75, -1.75, 1.75), (1.78, -1.75, 1.2), (1.8, -1.75, 0.55), (1.8, -1.75, -0.1)], [0.7, 0.78, 0.66, 0.4], STEEL, 0.14)
    crack(sw, [(1.76, -1.86, 1.6), (1.8, -1.87, 0.9), (1.8, -1.86, 0.1)], 0.06, HOT)
    plate(sw, [(1.0, 2.0), (1.45, 1.75), (2.05, 1.75), (2.5, 2.0), (2.05, 1.92), (1.45, 1.92)], -1.75, 0.16, RIM)
    limb(sw, [(1.75, -1.75, 1.9), (1.75, -1.75, 2.55)], [0.11, 0.11], DEEP, 6)
    blob(sw, (1.75, -1.75, 2.68), (0.19, 0.17, 0.2), HOT, 1, 0.2, 4)


def g_titan(root):
    """B3 many-eyed abyss titan: no neck - a huge fanged maw in the chest, a halo of blades, four arms"""
    rng = random.Random(77)
    pool(root, rng, 2.2)
    body = empty("body", root)
    giant_base(body, rng)
    pauldrons(body, 1.05, 3.0, 0.9, -0.3, 3)
    plate(body, [(-0.95, 2.45), (0, 2.75), (0.95, 2.45), (0.7, 1.65), (0, 1.3), (-0.7, 1.65)], -1.05, 0.12, DEEP, 0.85)
    blob(body, (0, -1.08, 2.05), (0.42, 0.18, 0.3), HOT, 1, 0.25, 9)
    for i in range(8):
        x = -0.77 + i * 0.22
        top = 2.52 + 0.18 * (1 - abs(x))
        spike(body, (x, -1.2, top), (x * 0.85, -1.32, top - 0.5), 0.085, BONE)
        spike(body, (x * 0.8, -1.2, 1.55 - 0.18 * (1 - abs(x))), (x * 0.7, -1.32, 2.0 - 0.15 * (1 - abs(x))), 0.075, BONE)
    limb(body, [(0, -0.2, 2.85), (0, -0.65, 3.3)], [0.55, 0.36], DARK, 8)
    head = empty("head", root, (0, -0.7, 3.35))
    blob(head, (0, 0.05, 0), (0.55, 0.45, 0.4), PLATE, 2, 0.05, 71)
    for x, z, w in ((0.0, 0.08, 0.16), (-0.27, -0.06, 0.1), (0.27, -0.06, 0.1), (-0.16, 0.24, 0.07), (0.16, 0.24, 0.07)):
        limb(head, [(x - w, -0.4, z), (x, -0.46, z), (x + w, -0.4, z)], [0, w * 0.45, 0], HOT, 4)
    horns(head, 0.35, 0.22, [(0.75, 0.1, 0.8), (0.6, 0.15, 1.45)], 0.2)
    halo = empty("halo", root)
    for i in range(13):
        a = math.radians(-20 + i * 220 / 12)
        d = V((math.cos(a), 0, math.sin(a)))
        c = V((0, 0.8, 3.3))
        blade(halo, [c + d * 1.75, c + d * 2.35, c + d * (3.0 + 0.35 * (i % 2 == 0))], [0.12, 0.34, 0.0], STEEL if i % 2 == 0 else EDGE, 0.08)
    for s, n in ((-1, "armL"), (1, "armR")):
        arm(root, n, (s * 1.45, -0.2, 2.95), (s * 2.55, -0.2, 2.85), (s * 2.8, -0.7, 3.9), 0.32, (0, -0.3, 0.9), 4, 0.65)
        arm(root, n + "2", (s * 1.25, -0.35, 2.15), (s * 2.35, -0.55, 1.45), (s * 1.95, -1.45, 0.65), 0.34, (-s * 0.2, -0.65, -0.6), 4, 0.65)


# ---------------------------------------------------------------- stage
def player(root):
    for s in (-1, 1):
        limb(root, [(s * 0.17, 0, 0.0), (s * 0.17, 0, 0.7)], [0.2, 0.2], LEG, 4, math.pi / 4)
        limb(root, [(s * 0.52, 0, 0.72), (s * 0.52, 0, 1.4)], [0.19, 0.19], SHIRT, 4, math.pi / 4)
    limb(root, [(0, 0, 0.7), (0, 0, 1.45)], [0.48, 0.48], SHIRT, 4, math.pi / 4)
    limb(root, [(0, 0, 1.48), (0, 0, 1.93)], [0.32, 0.32], SKIN, 4, math.pi / 4)


def text(body, loc, size):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x = body, size, "CENTER"
    cu.materials.append(LABEL)
    o = bpy.data.objects.new("label", cu)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)


ROWS = {
    "A": {"x": (-4.2, 0.6, 6.2), "fns": (h_reaper, h_oni, h_wing), "names": ("A1  REAPER", "A2  ONI BLADES", "A3  BLADE WINGS"),
          "player": -7.8, "off": 0.0, "lift": 0.15, "ly": -1.4, "lz": -0.5, "ts": 0.4},
    "B": {"x": (-6.4, 0.6, 8.0), "fns": (g_lord, g_knight, g_titan), "names": ("B1  DEMON LORD", "B2  ABYSS KNIGHT", "B3  THOUSAND MAW"),
          "player": -11.4, "off": 100.0, "lift": 0.0, "ly": -2.6, "lz": -0.95, "ts": 0.58},
}
for key, row in ROWS.items():
    off = row["off"]
    for i, (x, fn, name) in enumerate(zip(row["x"], row["fns"], row["names"])):
        root = empty(f"{key}{i + 1}", None, (off + x, 0, row["lift"]))
        root.rotation_euler = (0, 0, math.radians(-16))
        fn(root)
        motes(root, random.Random(i + 5), (0, 0.1, 1.6 if key == "B" else 1.1), (2.4, 0.8, 1.8) if key == "B" else (1.1, 0.5, 1.1),
              26 if key == "B" else 16, 0.05 if key == "B" else 0.03)
        text(name, (off + x, row["ly"], row["lz"]), row["ts"])
    p = empty(key + "_player", None, (off + row["player"], 0, 0))
    player(p)
    text("PLAYER", (off + row["player"], row["ly"], row["lz"]), row["ts"] * 0.75)

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=250)
add("floor", bm, GROUND, None, (50, 0, 0))

world = bpy.data.worlds.get("GrimShadowWorld") or bpy.data.worlds.new("GrimShadowWorld")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = lin("A7A3C4")
bg.inputs["Strength"].default_value = 0.75
SC.world = world


def sun(name, color, power, rx, rz):
    l = bpy.data.lights.new(name, "SUN")
    l.color, l.energy, l.angle = lin(color)[:3], power, math.radians(8)
    o = bpy.data.objects.new(name, l)
    SC.collection.objects.link(o)
    o.rotation_euler = (math.radians(rx), 0, math.radians(rz))


sun("key", "FFF1DC", 3.4, 48, -40)
sun("rim", "B07CFF", 5.5, -55, 25)
sun("fill", "8FA8FF", 0.9, 70, 55)

cam = bpy.data.cameras.new("gscam2")
cam.type = "ORTHO"
co = bpy.data.objects.new("gscam2", cam)
SC.collection.objects.link(co)
SC.camera = co
SC.render.engine = "CYCLES"
SC.cycles.samples = 40
SC.cycles.use_denoising = True
SC.view_settings.view_transform = "Standard"


def shoot(key, cx, cz, width, w, h):
    el = math.radians(12)
    cam.ortho_scale = width
    co.location = (cx, -30 * math.cos(el), cz + 30 * math.sin(el))
    co.rotation_euler = (math.radians(90) - el, 0, 0)
    SC.render.resolution_x, SC.render.resolution_y = w, h
    SC.render.filepath = os.path.join(OUT, f"v2_{key}.png")
    bpy.ops.render.render(write_still=True, scene=SC.name)


shoot("A", 0.35, 1.6, 19.4, 1800, 660)
shoot("B", 100 - 1.2, 2.45, 27.5, 1800, 700)
print("done", len(SC.collection.all_objects))
