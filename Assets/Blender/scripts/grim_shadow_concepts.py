"""Soul Grimoire summons - CONCEPTS (user 2026-12-07: "ออกแบบเงา ของ นักล่ากับยักษ์มาก่อน ให้ฉันเลือก").
A = HUNTER (single-target skills): A1 hooded reaper, A2 feral stalker, A3 masked blade dancer.
B = GIANT  (area skills, half body out of a shadow pool): B1 brute, B2 horned colossus, B3 four-armed abyss.
Each shadow is built from separate parts (body / head / arm L / arm R) so the chosen one can be animated afterwards.
Scene "GrimShadows"; renders Assets/Blender/GrimShadows/row_A.png and row_B.png. Metres, figures face -Y.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "GrimShadows")
os.makedirs(OUT, exist_ok=True)
V = Vector

old = bpy.data.scenes.get("GrimShadows")
if old:
    for o in list(old.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    SC = old
else:
    SC = bpy.data.scenes.new("GrimShadows")


def lin(h):
    def f(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


def mat(name, col, rough=0.75, emit=None, power=0.0):
    m = bpy.data.materials.get("GS_" + name) or bpy.data.materials.new("GS_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = lin(emit or col)
    b.inputs["Emission Strength"].default_value = power
    return m


DARK = mat("dark", "1B1030", 0.7)
DEEP = mat("deep", "0C0718", 0.8)
MID = mat("mid", "3A2266", 0.6)
EDGE = mat("edge", "6A3FB5", 0.5, "6A3FB5", 0.25)
GLOW = mat("glow", "C77DFF", 0.4, "C77DFF", 4.0)
HOT = mat("hot", "F2D9FF", 0.4, "E6B8FF", 6.0)
CLAW = mat("claw", "A66BE8", 0.35, "9B4DFF", 1.2)
BONE = mat("mask", "D9D2EA", 0.5)
POOL = mat("pool", "140A28", 0.2, "3B1470", 0.5)
SKIN = mat("pskin", "C9A27E")
SHIRT = mat("pshirt", "2F8C96")
LEG = mat("pleg", "4B2D86")
GROUND = mat("ground", "6E6A86", 0.95)
LABEL = mat("label", "FFFFFF", 1.0, "FFFFFF", 1.0)


def add(name, bm, material, parent, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    SC.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def limb(parent, pts, radii, material, sides=6, twist=0.0):
    """faceted tube through pts with a radius at each point (radius 0 = sharp tip)"""
    bm = bmesh.new()
    pts = [V(p) for p in pts]
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        if r <= 0.001:
            rings.append([bm.verts.new(p)])
        else:
            rings.append([bm.verts.new(p + (u * math.cos(a) + w * math.sin(a)) * r)
                          for a in (k / sides * math.tau + twist for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            f = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]
            uniq = []
            for v in f:
                if v not in uniq:
                    uniq.append(v)
            if len(uniq) > 2:
                try:
                    bm.faces.new(uniq)
                except ValueError:
                    pass
    for ring in (rings[0], rings[-1]):
        if len(ring) > 2:
            try:
                bm.faces.new(ring)
            except ValueError:
                pass
    return add("limb", bm, material, parent)


def blob(parent, center, size, material, sub=1, jitter=0.08, seed=1):
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        k = 1.0 + rng.uniform(-jitter, jitter)
        v.co = V((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2] * k)) + V(center)
    return add("blob", bm, material, parent)


def blade(parent, pts, widths, material, thick=0.03):
    """flat sharp strip (cloth tatter / scythe) in the X-Z plane following pts"""
    bm = bmesh.new()
    pts = [V(p) for p in pts]
    rows = []
    for i, (p, w) in enumerate(zip(pts, widths)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.cross(V((0, 1, 0))).normalized()
        n = V((0, thick / 2, 0))
        rows.append([bm.verts.new(p + side * w / 2 - n), bm.verts.new(p - side * w / 2 - n),
                     bm.verts.new(p - side * w / 2 + n), bm.verts.new(p + side * w / 2 + n)])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    return add("blade", bm, material, parent)


def claws(parent, palm, direction, n, length, spread, radius, material=CLAW):
    palm, d = V(palm), V(direction).normalized()
    side = d.cross(V((0, 1, 0))).normalized()
    if side.length < 0.1:
        side = V((1, 0, 0))
    for i in range(n):
        s = (i - (n - 1) / 2) * spread
        base = palm + side * s * 0.6
        mid = base + (d + side * s * 1.6).normalized() * length * 0.55 + V((0, -0.06 * length, 0))
        tip = mid + (d + side * s * 0.6 + V((0, -0.55, 0))).normalized() * length * 0.55
        limb(parent, [base, mid, tip], [radius, radius * 0.7, 0], material, 4)


def eyes(parent, center, gap, w, h, tilt=0.35, material=HOT):
    c = V(center)
    for s in (-1, 1):
        p = c + V((s * gap, 0, 0))
        limb(parent, [p + V((-s * w, 0, -h * tilt)), p, p + V((s * w, 0, h * tilt))], [0, h, 0], material, 4)


def motes(parent, rng, center, spread, n, size):
    for i in range(n):
        p = V(center) + V((rng.uniform(-1, 1) * spread[0], rng.uniform(-1, 1) * spread[1], rng.uniform(-1, 1) * spread[2]))
        s = rng.uniform(0.5, 1.4) * size
        blob(parent, p, (s, s, s * 1.8), GLOW if i % 3 else EDGE, 1, 0.2, i)


# ---------------------------------------------------------------- HUNTERS (about 1.4 x player height)
def hunter_reaper(root):
    body = empty("body", root)
    limb(body, [(0, 0.1, 0.25), (0, 0.05, 0.7), (0, 0, 1.45), (0, -0.04, 1.95), (0, -0.02, 2.15)],
         [0, 0.17, 0.27, 0.42, 0.2], DARK, 7)
    for i, (x, y, w) in enumerate([(-0.3, 0.1, 0.26), (-0.12, -0.12, 0.2), (0.1, -0.14, 0.24), (0.3, 0.08, 0.28), (0.0, 0.22, 0.4)]):
        blade(body, [(x, y, 1.5), (x * 1.5, y, 0.9), (x * 1.9 + 0.06, y, 0.35 + 0.12 * (i % 2)), (x * 1.7, y, 0.12 + 0.15 * (i % 3))],
              [w, w * 0.9, w * 0.45, 0.0], DEEP if i % 2 else MID)
    head = empty("head", root, (0, -0.06, 2.3))
    blob(head, (0, 0.03, 0.02), (0.3, 0.32, 0.34), MID, 2, 0.04, 3)
    blob(head, (0, -0.2, -0.02), (0.2, 0.14, 0.23), DEEP, 2, 0.02, 4)
    limb(head, [(0, 0.05, 0.28), (0.02, 0.3, 0.5), (0.1, 0.55, 0.52)], [0.2, 0.09, 0], MID, 5)
    eyes(head, (0, -0.35, 0.02), 0.09, 0.06, 0.028)
    for s, name in ((-1, "armL"), (1, "armR")):
        arm = empty(name, root, (s * 0.4, 0, 1.95))
        limb(arm, [(0, 0, 0), (s * 0.38, 0.05, -0.3), (s * 0.48, -0.25, -0.72)], [0.17, 0.09, 0.07], DARK, 5)
        blade(arm, [(s * 0.1, 0.02, 0.0), (s * 0.5, 0.05, -0.2), (s * 0.55, 0.05, -0.65)], [0.34, 0.24, 0], MID)
        blob(arm, (s * 0.5, -0.28, -0.78), (0.1, 0.09, 0.1), DARK, 1)
        claws(arm, (s * 0.5, -0.3, -0.82), (s * 0.25, -0.2, -1), 3, 0.55, 0.14, 0.04)


def hunter_stalker(root):
    body = empty("body", root)
    limb(body, [(0, 0.45, 0.95), (0, 0.2, 1.25), (0, -0.1, 1.55), (0, -0.3, 1.65)], [0.14, 0.24, 0.42, 0.2], DARK, 6)
    for i in range(6):
        t = i / 5
        base = V((0, 0.45 - 0.6 * t, 1.12 + 0.75 * t))
        limb(body, [base, base + V((0, 0.2, 0.22 + 0.16 * math.sin(t * 3.1))), base + V((0, 0.42, 0.24 + 0.22 * math.sin(t * 3.1)))],
             [0.09, 0.05, 0], EDGE, 4)
    for s in (-1, 1):
        limb(body, [(s * 0.16, 0.4, 1.0), (s * 0.5, 0.05, 0.72), (s * 0.38, 0.45, 0.34), (s * 0.45, 0.18, 0.02)],
             [0.16, 0.11, 0.07, 0.05], DARK, 5)
        claws(body, (s * 0.45, 0.16, 0.05), (0, -1, -0.1), 3, 0.2, 0.07, 0.03)
    limb(body, [(0, 0.5, 0.95), (0.2, 0.95, 0.8), (0.55, 1.2, 1.05), (0.85, 1.15, 1.45)], [0.12, 0.08, 0.05, 0], MID, 5)
    head = empty("head", root, (0, -0.52, 1.72))
    blob(head, (0, 0, 0), (0.24, 0.28, 0.21), DARK, 2, 0.05, 6)
    limb(head, [(0, -0.15, -0.04), (0, -0.4, -0.12), (0, -0.52, -0.18)], [0.15, 0.08, 0], DEEP, 5)
    for s in (-1, 1):
        limb(head, [(s * 0.14, 0.0, 0.13), (s * 0.34, 0.2, 0.36), (s * 0.3, 0.5, 0.44)], [0.08, 0.05, 0], EDGE, 4)
    eyes(head, (0, -0.28, 0.05), 0.11, 0.07, 0.026, 0.6)
    limb(head, [(-0.12, -0.34, -0.1), (0, -0.46, -0.13), (0.12, -0.34, -0.1)], [0, 0.022, 0], GLOW, 4)
    for s, name in ((-1, "armL"), (1, "armR")):
        arm = empty(name, root, (s * 0.42, -0.18, 1.6))
        limb(arm, [(0, 0, 0), (s * 0.42, 0.1, -0.35), (s * 0.46, -0.45, -0.95), (s * 0.46, -0.52, -1.25)],
             [0.2, 0.1, 0.12, 0.09], DARK, 6)
        limb(arm, [(s * 0.42, 0.12, -0.35), (s * 0.62, 0.32, -0.18)], [0.08, 0], EDGE, 4)
        claws(arm, (s * 0.46, -0.55, -1.3), (s * 0.1, -0.55, -0.7), 4, 0.5, 0.12, 0.045)


def hunter_dancer(root):
    body = empty("body", root)
    limb(body, [(0, 0.06, 0.2), (0.04, 0, 0.75), (-0.03, 0, 1.25), (0, 0, 1.55), (0, -0.03, 1.95), (0, 0, 2.08)],
         [0, 0.12, 0.2, 0.13, 0.3, 0.1], DARK, 6)
    limb(body, [(0, -0.28, 1.72), (0, -0.33, 1.86), (0, -0.28, 2.0)], [0, 0.07, 0], GLOW, 4)
    for s in (-1, 1):
        blade(body, [(s * 0.16, 0.04, 1.45), (s * 0.55, 0.1, 1.0), (s * 0.5, 0.12, 0.55), (s * 0.82, 0.12, 0.25)],
              [0.26, 0.22, 0.14, 0], MID)
        blade(body, [(s * 0.12, 0.15, 2.05), (s * 0.75, 0.35, 2.15), (s * 1.15, 0.4, 1.7), (s * 1.6, 0.42, 1.78)],
              [0.18, 0.2, 0.1, 0], EDGE)
    head = empty("head", root, (0, -0.04, 2.32))
    blob(head, (0, 0.05, 0.02), (0.2, 0.2, 0.24), DEEP, 2, 0.03, 9)
    limb(head, [(0, -0.12, -0.28), (0, -0.19, -0.04), (0, -0.17, 0.16), (0, -0.1, 0.27)], [0, 0.17, 0.16, 0.03], BONE, 6)
    eyes(head, (0, -0.37, 0.04), 0.075, 0.055, 0.018, 0.9, GLOW)
    for s in (-1, 1):
        limb(head, [(s * 0.12, 0.0, 0.18), (s * 0.3, 0.08, 0.5), (s * 0.2, 0.2, 0.82)], [0.08, 0.05, 0], MID, 4)
    for s, name in ((-1, "armL"), (1, "armR")):
        arm = empty(name, root, (s * 0.32, 0, 1.92))
        limb(arm, [(0, 0, 0), (s * 0.36, 0.05, -0.28), (s * 0.55, -0.2, -0.45)], [0.12, 0.07, 0.07], DARK, 5)
        blade(arm, [(s * 0.5, -0.22, -0.4), (s * 0.88, -0.28, -0.62), (s * 1.02, -0.3, -1.1), (s * 0.82, -0.32, -1.62)],
              [0.12, 0.3, 0.22, 0], CLAW)
        blade(arm, [(s * 0.55, -0.24, -0.4), (s * 0.94, -0.3, -0.58), (s * 1.12, -0.32, -1.08), (s * 0.86, -0.34, -1.62)],
              [0.02, 0.06, 0.05, 0], HOT, 0.015)


# ---------------------------------------------------------------- GIANTS (half body out of a shadow pool, about 2.3 x player)
def pool(root, rng, radius=1.9):
    bm = bmesh.new()
    pts = []
    for i in range(22):
        a = i / 22 * math.tau
        r = radius * (rng.uniform(0.8, 1.15) if i % 2 else rng.uniform(1.0, 1.35))
        pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.6, 0.02)))
    bm.faces.new(pts)
    add("pool", bm, POOL, root)
    for i in range(9):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0.85, 1.35) * radius * 0.82
        p = V((math.cos(a) * r, math.sin(a) * r * 0.55, 0))
        limb(root, [p, p + V((rng.uniform(-0.1, 0.1), 0, rng.uniform(0.25, 0.45))), p + V((rng.uniform(-0.3, 0.3), 0, rng.uniform(0.55, 0.9)))],
             [0.13, 0.07, 0], MID if i % 2 else DEEP, 4)


def big_arm(root, name, shoulder, elbow, wrist, thick, claw_len, n, direction):
    arm = empty(name, root, shoulder)
    s = V(shoulder)
    e, w = V(elbow) - s, V(wrist) - s
    limb(arm, [(0, 0, 0), e * 0.5, e, e.lerp(w, 0.55), w], [thick * 0.9, thick * 0.65, thick * 0.55, thick * 0.95, thick * 0.7], DARK, 7)
    blob(arm, w + V(direction).normalized() * thick * 0.55, (thick, thick * 0.85, thick * 0.8), MID, 1, 0.12, 11)
    claws(arm, w + V(direction).normalized() * thick * 1.2, direction, n, claw_len, thick * 0.5, thick * 0.22)
    limb(arm, [e.lerp(w, 0.35) + V((0, -thick * 0.9, 0)), e.lerp(w, 0.6) + V((0, -thick * 1.02, 0)), e.lerp(w, 0.85) + V((0, -thick * 0.85, 0))],
         [0, thick * 0.1, 0], GLOW, 4)
    return arm


def giant_brute(root):
    rng = random.Random(21)
    pool(root, rng)
    body = empty("body", root)
    limb(body, [(0, 0.1, 0.0), (0, 0.05, 0.8), (0, 0, 1.7), (0, -0.1, 2.5), (0, -0.05, 2.85)], [0.8, 0.55, 0.85, 1.12, 0.4], DARK, 8)
    for s in (-1, 1):
        blob(body, (s * 0.98, 0.0, 2.68), (0.55, 0.5, 0.45), MID, 1, 0.14, 5 + s)
        for i in range(3):
            limb(body, [(s * (0.75 + 0.25 * i), 0.05, 2.95), (s * (0.9 + 0.32 * i), 0.1, 3.45 - 0.1 * i)], [0.16, 0], EDGE, 4)
    limb(body, [(0, -1.06, 1.95), (0, -1.16, 2.2), (0, -1.06, 2.45)], [0, 0.16, 0], GLOW, 5)
    head = empty("head", root, (0, -0.75, 2.88))
    blob(head, (0, 0, 0), (0.42, 0.4, 0.34), DEEP, 2, 0.06, 13)
    eyes(head, (0, -0.42, 0.03), 0.17, 0.11, 0.045, 0.5)
    limb(head, [(-0.24, -0.34, -0.2), (0, -0.45, -0.24), (0.24, -0.34, -0.2)], [0, 0.045, 0], GLOW, 4)
    for s, n in ((-1, "armL"), (1, "armR")):
        big_arm(root, n, (s * 1.12, -0.05, 2.55), (s * 1.95, -0.1, 1.55), (s * 1.85, -0.75, 0.55), 0.46, 0.5, 3, (0, -0.5, -0.75))


def giant_horned(root):
    rng = random.Random(33)
    pool(root, rng)
    body = empty("body", root)
    limb(body, [(0, 0.15, 0.0), (0, 0.1, 0.9), (0, 0, 1.8), (0, -0.05, 2.7), (0, 0, 3.15)], [0.7, 0.4, 0.62, 0.92, 0.3], DARK, 7)
    for i, z in enumerate((1.75, 2.08, 2.42)):
        for s in (-1, 1):
            w = 0.6 + 0.14 * i
            limb(body, [(s * w, -0.15, z + 0.18), (s * w * 0.7, -0.72 - 0.05 * i, z + 0.02), (s * 0.12, -0.75 - 0.07 * i, z - 0.04)],
                 [0.09, 0.08, 0], MID, 4)
    blob(body, (0, -0.55, 2.15), (0.26, 0.2, 0.32), HOT, 1, 0.2, 2)
    for s in (-1, 1):
        blade(body, [(s * 0.5, 0.25, 2.7), (s * 1.35, 0.5, 3.5), (s * 2.1, 0.6, 3.3), (s * 2.6, 0.65, 3.75)], [0.5, 0.5, 0.3, 0], DEEP)
    head = empty("head", root, (0, -0.3, 3.45))
    blob(head, (0, 0, 0), (0.36, 0.36, 0.4), DARK, 2, 0.04, 17)
    limb(head, [(0, -0.2, -0.2), (0, -0.4, -0.5), (0, -0.35, -0.72)], [0.2, 0.12, 0], DEEP, 5)
    for s in (-1, 1):
        limb(head, [(s * 0.28, 0, 0.2), (s * 0.8, 0.05, 0.45), (s * 1.1, -0.15, 0.95), (s * 0.85, -0.35, 1.35)],
             [0.18, 0.13, 0.08, 0], EDGE, 5)
        limb(head, [(s * 0.2, 0, -0.1), (s * 0.55, -0.1, -0.2), (s * 0.7, -0.3, 0.05)], [0.08, 0.05, 0], MID, 4)
    eyes(head, (0, -0.37, 0.05), 0.15, 0.1, 0.035, 0.8)
    for s, n in ((-1, "armL"), (1, "armR")):
        big_arm(root, n, (s * 0.92, -0.05, 2.75), (s * 1.85, -0.2, 2.15), (s * 1.8, -0.95, 1.45), 0.33, 0.85, 4, (s * 0.15, -0.7, -0.45))


def giant_abyss(root):
    rng = random.Random(47)
    pool(root, rng, 2.0)
    body = empty("body", root)
    limb(body, [(0, 0.1, 0.0), (0, 0.1, 1.0), (0, 0.05, 2.2), (0, 0, 2.95), (0, 0.05, 3.2)], [1.05, 0.72, 0.62, 0.74, 0.3], DARK, 9)
    for i in range(7):
        x = -0.9 + i * 0.3
        blade(body, [(x * 0.65, -0.55, 2.2), (x * 1.0, -0.8, 1.3), (x * 1.35, -0.95, 0.45), (x * 1.5, -1.0, 0.05)],
              [0.3, 0.3, 0.2, 0], MID if i % 2 else DEEP)
    limb(body, [(0, -0.72, 2.1), (0, -0.8, 2.55), (0, -0.72, 3.0)], [0, 0.07, 0], GLOW, 4)
    head = empty("head", root, (0, -0.12, 3.55))
    blob(head, (0, 0.06, 0.06), (0.52, 0.5, 0.6), MID, 2, 0.04, 23)
    blob(head, (0, -0.28, -0.02), (0.36, 0.26, 0.44), DEEP, 2, 0.02, 24)
    limb(head, [(0, 0.1, 0.55), (0, 0.4, 0.9), (0.05, 0.8, 0.9)], [0.34, 0.16, 0], MID, 5)
    for x, z, w in ((0.0, 0.16, 0.13), (-0.19, -0.02, 0.08), (0.19, -0.02, 0.08), (-0.1, -0.22, 0.055), (0.1, -0.22, 0.055)):
        limb(head, [(x - w, -0.55, z), (x, -0.58, z), (x + w, -0.55, z)], [0, w * 0.42, 0], HOT, 4)
    for s, n in ((-1, "armL"), (1, "armR")):
        big_arm(root, n, (s * 0.78, -0.05, 2.85), (s * 1.8, 0.0, 2.9), (s * 2.15, -0.45, 3.65), 0.27, 0.55, 4, (0, -0.35, 0.9))
        big_arm(root, n + "2", (s * 0.7, -0.15, 2.2), (s * 1.65, -0.35, 1.5), (s * 1.35, -1.15, 0.85), 0.27, 0.55, 4, (-s * 0.2, -0.65, -0.6))


# ---------------------------------------------------------------- stage
def player(root):
    for s in (-1, 1):
        limb(root, [(s * 0.17, 0, 0.0), (s * 0.17, 0, 0.7)], [0.2, 0.2], LEG, 4, math.pi / 4)
        limb(root, [(s * 0.52, 0, 0.72), (s * 0.52, 0, 1.4)], [0.19, 0.19], SHIRT if s else SKIN, 4, math.pi / 4)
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
    "A": {"x": (-3.6, 0.0, 3.6), "z": 0.0, "fns": (hunter_reaper, hunter_stalker, hunter_dancer),
          "names": ("A1  REAPER", "A2  STALKER", "A3  BLADE DANCER"), "player": -6.4, "off": 0.0},
    "B": {"x": (-5.6, 0.2, 6.0), "z": 0.0, "fns": (giant_brute, giant_horned, giant_abyss),
          "names": ("B1  BRUTE", "B2  HORNED", "B3  ABYSS"), "player": -9.6, "off": 100.0},
}
for key, row in ROWS.items():
    off = row["off"]
    for i, (x, fn, name) in enumerate(zip(row["x"], row["fns"], row["names"])):
        root = empty(f"{key}{i + 1}", None, (off + x, 0, 0.12 if key == "A" else 0))
        root.rotation_euler = (0, 0, math.radians(-14))
        fn(root)
        if key == "A":
            motes(root, random.Random(i + 5), (0, 0.1, 0.9), (0.8, 0.4, 0.8), 14, 0.028)
            text(name, (off + x, -1.2, -0.42), 0.34)
        else:
            motes(root, random.Random(i + 15), (0, 0.0, 1.8), (2.2, 0.8, 1.6), 22, 0.045)
            text(name, (off + x, -2.0, -0.72), 0.55)
    p = empty(key + "_player", None, (off + row["player"], 0, 0))
    player(p)
    text("PLAYER", (off + row["player"], -1.2 if key == "A" else -2.0, -0.42 if key == "A" else -0.72), 0.26 if key == "A" else 0.4)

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


sun("key", "FFF1DC", 3.2, 48, -40)
sun("rim", "B07CFF", 5.0, -55, 25)
sun("fill", "8FA8FF", 0.8, 70, 55)

cam = bpy.data.cameras.new("gscam")
cam.type = "ORTHO"
co = bpy.data.objects.new("gscam", cam)
SC.collection.objects.link(co)
SC.camera = co
SC.render.engine = "CYCLES"
SC.cycles.samples = 48
SC.cycles.use_denoising = True
SC.view_settings.view_transform = "Standard"


def shoot(key, cx, cz, width, w, h):
    el = math.radians(12)
    cam.ortho_scale = width
    co.location = (cx, -30 * math.cos(el), cz + 30 * math.sin(el))
    co.rotation_euler = (math.radians(90) - el, 0, 0)
    SC.render.resolution_x, SC.render.resolution_y = w, h
    SC.render.filepath = os.path.join(OUT, f"row_{key}.png")
    bpy.ops.render.render(write_still=True, scene=SC.name)


shoot("A", -1.0, 1.15, 13.6, 1800, 640)
shoot("B", 100 - 0.9, 1.85, 21.5, 1800, 680)
print("done", len(SC.collection.all_objects))
