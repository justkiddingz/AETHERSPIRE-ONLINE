"""
Aetherspire Online - FLOOR 4 candidate sets v5 (user 2026-12-09: "ลดความน่ารักลงให้เพิ่มรายละเอียดลงไปหน่อย").
Same two sets as v4 (A = ice elders, B = dumplings) but LESS CUTE and MORE DETAILED:
  - fierce faces: narrow glowing slit eyes (no glossy highlights, no blush), heavy angled brows, jagged teeth / fangs, scars
  - detail grown INTO the single fused mass before the voxel remesh: spikes, shoulder crests, knuckle spikes, rim / spine / collar rows,
  - surface detail afterwards: glowing cracks, scars
Output -> Assets/Blender/Floor4Rework/v5.
Run: exec(open(r"<repo>/Assets/Blender/scripts/f4_rework_concepts_v5.py", encoding="utf-8").read())
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_v4 = open(os.path.join(REPO, "Assets", "Blender", "scripts", "f4_rework_concepts_v4.py"), encoding="utf-8").read()
exec(_v4[:_v4.index("for key, roster in SETS.items():")])
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v5")
os.makedirs(OUT, exist_ok=True)

CHEEK = ICE_D                                  # no blush any more (becomes a frost shade mark)
FROST = M("frost", (0.80, 0.93, 1.0), 0.3)
BONE = M("boneIce", (0.93, 0.96, 1.0), 0.5)


# ---- spikes grown into the mass ------------------------------------------------------------------------
def spike(base, d, length, r):
    d = Vector(d).normalized()
    yaw = math.degrees(math.atan2(d.x, -d.y))
    pitch = math.degrees(math.acos(max(-1.0, min(1.0, d.z))))
    c = Vector(base) + d * length * 0.42
    return (tuple(c), (r, r, length * 0.58), yaw, pitch)


def ring(X, y, z, rad, n, length, r, lift=0.5, start=0.0, skip_front=False):
    out = []
    for i in range(n):
        a = start + math.tau * i / n
        dx, dy = math.cos(a), math.sin(a)
        if skip_front and dy < -0.5:
            continue
        out.append(spike((X + dx * rad, y + dy * rad * 0.9, z), (dx, dy * 0.9, lift), length, r))
    return out


def row_back(X, y, zs, length, r, lift=0.8):
    return [spike((X, y, z), (0, 0.55, lift), length, r) for z in zs]


def line_x(X, y, z, xs, length, r, d=(0, 0, 1)):
    return [spike((X + x, y, z), d, length, r) for x in xs]


EXTRA = {
    "A1": lambda X: ring(X, 0.0, 2.2, 0.72, 9, 0.5, 0.075, 0.9, skip_front=True) + ring(X, -0.02, 2.95, 0.5, 7, 0.34, 0.06, 1.3, skip_front=True)
          + [spike((X + s * 0.45, -0.3, 2.35), (s * 0.35, -0.7, -0.5), 0.3, 0.05) for s in (-1, 1)]
          + [spike((X + s * 0.9, 0.0, 1.5 - 0.35 * k), (s * 0.9, 0, -0.3), 0.22, 0.04) for s in (-1, 1) for k in range(3)]
          + row_back(X, 0.5, (2.0, 1.6, 1.2, 0.8), 0.3, 0.06),
    "A2": lambda X: line_x(X, 0.0, 3.62, (-1.7, -1.3, -0.9, -0.45, 0, 0.45, 0.9, 1.3, 1.7), 0.4, 0.07)
          + [sp for s in (-1, 1) for z in (0.9, 1.6, 2.3) for sp in ring(X + s * 0.95, 0.0, z, 0.45, 8, 0.2, 0.05, 0.1)]
          + [spike((X + s * 1.7, 0.0, 3.0), (s, 0, 0.5), 0.5, 0.08) for s in (-1, 1)]
          + [spike((X + s * 0.3, -0.45, 2.6), (s * 0.4, -0.8, 0.2), 0.28, 0.05) for s in (-1, 1)],
    "A3": lambda X: ring(X, 0.0, 2.3, 1.15, 12, 0.5, 0.09, 0.3) + ring(X, 0.0, 2.7, 0.8, 8, 0.4, 0.07, 0.8)
          + ring(X, 0.0, 0.3, 0.8, 8, 0.28, 0.06, 0.1)
          + [spike((X + s * 1.2, -0.45, 1.1), (s, -0.6, 0.2), 0.4, 0.07) for s in (-1, 1) for _ in range(1)]
          + [spike((X + s * 0.45, -0.7, 1.95), (s * 0.3, -0.7, 0.6), 0.3, 0.05) for s in (-1, 1)],
    "A4": lambda X: row_back(X, 0.7, (1.9, 1.55, 1.2, 0.85, 0.5), 0.55, 0.12, 1.0)
          + [spike((X + s * 1.3, -1.2, 0.65), (s * 0.5, -0.8, 0.5), 0.4, 0.07) for s in (-1, 1) for _ in range(1)]
          + [spike((X + s * (0.95 + 0.2 * k), -0.05, 1.45), (s, 0, 0.9), 0.5 - 0.1 * k, 0.09) for s in (-1, 1) for k in range(2)]
          + [spike((X + k * 0.25, -1.5, 0.15), (0, -0.7, 0.4), 0.3, 0.06) for k in (-2, -1, 0, 1, 2)],
    "A5": lambda X: [spike((X + math.cos(t * math.pi * 3.2) * 0.45 * (1 - 0.45 * t), math.sin(t * math.pi * 3.2) * 0.4, 0.25 + t * 2.6),
                           (math.cos(t * math.pi * 3.2), math.sin(t * math.pi * 3.2), 0.5), 0.35, 0.06) for t in [i / 13 for i in range(1, 13)]]
          + ring(X, 0.0, 3.3, 0.38, 6, 0.3, 0.05, 1.2, skip_front=True)
          + [spike((X + s * 1.2, 0.05, 1.3), (s, 0, -0.3), 0.3, 0.05) for s in (-1, 1)],
    "A6": lambda X: [sp for s in (-1, 1) for sp in (spike((X + s * 1.75, 0.0, 3.3), (s * 0.6, 0, 1), 0.9, 0.16), spike((X + s * 1.55, -0.2, 3.35), (s * 0.4, -0.3, 1), 0.6, 0.1),
                                                    spike((X + s * 1.55, 0.2, 3.35), (s * 0.4, 0.4, 1), 0.6, 0.1))]
          + [spike((X + s * 2.2 + dx, -0.7, 1.0 + dz), (s * 0.2, -1, 0.1), 0.45, 0.09) for s in (-1, 1) for dx, dz in ((0, 0.25), (0.2, 0), (-0.2, 0), (0, -0.25))]
          + row_back(X, 0.8, (3.2, 2.8, 2.4, 2.0, 1.6), 0.7, 0.15, 1.0) + ring(X, 0.0, 3.45, 0.95, 8, 0.4, 0.09, 0.9, skip_front=True),
    "B1": lambda X: [sp for s in (-1, 1) for k in range(4) for sp in (spike((X + s * 1.55, -0.5 - 0.1 * k, 0.55 + 0.17 * k), (s * 0.8, -0.8, 0.2), 0.35, 0.07),)]
          + ring(X, 0.0, 1.5, 0.85, 9, 0.5, 0.1, 0.9, skip_front=True) + [spike((X + s * 0.55, 0.15, 1.78), (s * 0.6, 0, 1), 0.5, 0.1) for s in (-1, 1)]
          + [spike((X + s * 1.0, -0.1, 1.1), (s * 0.9, 0, 0.5), 0.3, 0.07) for s in (-1, 1)],
    "B2": lambda X: ring(X, 0.0, 0.85, 0.7, 8, 0.35, 0.07, 0.6, skip_front=True) + [spike((X + 1.05, -0.15, 1.7 + 0.1 * k), (0.7, -0.5, 0.3), 0.3, 0.06) for k in range(3)],
    "B3": lambda X: ring(X, 0.0, 0.55, 0.5, 7, 0.28, 0.06, 0.6, skip_front=True),
    "B4": lambda X: ring(X, 0.0, 1.5, 1.0, 12, 0.5, 0.1, 0.5) + ring(X, 0.0, 0.5, 0.95, 8, 0.28, 0.07, 0.2)
          + [spike((X + s * 1.3, -0.5, 0.8 + 0.15 * k), (s, -0.4, 0.2), 0.3, 0.07) for s in (-1, 1) for k in range(3)],
    "B5": lambda X: [spike((X + dx, 0.1, z), (dx * 0.5, 0.1, 1), 0.55, 0.1) for dx, z in ((-0.5, 2.45), (0.0, 2.8), (0.45, 2.5), (-0.95, 2.0), (0.95, 2.0))]
          + [spike((X + s * 1.35, -0.5, 1.3), (s * 0.9, -0.7, 0.2), 0.35, 0.07) for s in (-1, 1)],
    "B6": lambda X: ring(X, 0.0, 2.95, 0.7, 8, 0.4, 0.09, 0.9, skip_front=True)
          + [sp for s in (-1, 1) for k in range(4) for sp in (spike((X + s * 1.45, -0.55, 1.2 + 0.17 * k), (s * 0.8, -0.8, 0.2), 0.35, 0.07),)]
          + ring(X, 0.0, 1.95, 0.9, 10, 0.35, 0.08, 0.5, skip_front=True),
}

_ell0 = ellipsoids


def ellipsoids(shapes, name):                       # monsters call this: add their EXTRA spikes so everything fuses into ONE surface
    if name in EXTRA:
        X = shapes[0][0][0]
        shapes = list(shapes) + EXTRA[name](X)
    return _ell0(shapes, name)


# ---- fierce face overrides -------------------------------------------------------------------------------
def eye(body, x, z, w, h, tilt=0.0, glow=None, lid=0.0, name="eye"):
    loc, n = surf(body, x, z)
    c = loc + n * (h * 0.1)
    sgn = 1 if x >= 0 else -1
    rot = (0, -24 * sgn, 0)
    ell(c, (w * 1.15, h * 0.3, h * 0.5), INK, rot=rot, name=name)                         # narrow dark slit
    ell(c + Vector((0, -h * 0.18, 0)), (w * 0.85, h * 0.22, h * 0.32), GLOW, rot=rot, name=name + "_iris")   # cold glow, no cute highlights


def brow(body, x, z, length, thick, angle_deg, mat, name="brow"):
    loc, n = surf(body, x, z - thick * 1.2)
    sgn = 1 if x >= 0 else -1
    return ell(loc + n * thick * 0.5, (length * 1.15, thick * 1.5, thick * 1.1), mat, rot=(0, -(abs(angle_deg) + 12) * sgn, 0), name=name)


def open_mouth(body, cx, cz, w, h, glow=GLOW, teeth=True, name="mouth"):
    loc, n = surf(body, cx, cz)
    ell(loc + n * 0.012, (w, 0.05, h), INK, name=name)
    ell(loc + n * 0.02 + Vector((0, 0, -h * 0.25)), (w * 0.7, 0.04, h * 0.5), glow, name=name + "_glow")
    if teeth:
        for i in range(5):                                           # jagged top row
            t = (i - 2) / 2
            ell(loc + n * 0.035 + Vector((t * w * 0.8, 0, h * 0.7 - abs(t) * h * 0.25)), (w * 0.09, 0.03, h * 0.5), TOOTH, rot=(0, t * 12, 0), name="tooth")
        for s in (-1, 1):                                            # two lower fangs
            ell(loc + n * 0.035 + Vector((s * w * 0.55, 0, -h * 0.6)), (w * 0.08, 0.03, h * 0.5), TOOTH, rot=(0, -s * 8, 0), name="fang")


def smile(body, cx, cz, width, depth, mat, n=19, thick=0.034, open_glow=None):     # flat / frowning, a bit lower and heavier
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        x, z = cx + t * width, cz + abs(depth) * 0.6 * (1 - t * t) * -1 * (-1) + 0.0
        loc, nr = surf(body, x, z)
        ell(loc + nr * 0.012, (width / n * 1.6, thick * 0.7, thick * 1.15), mat, name="mouth")


def scar(body, x, z, length, angle, mat=None):
    loc, n = surf(body, x, z)
    ell(loc + n * 0.012, (0.012, 0.012, length), mat or INK, rot=(0, angle, 0), name="scar")
    for k in (-1, 0, 1):
        ell(loc + n * 0.012 + Vector((math.sin(math.radians(angle)) * length * k * 0.5 + 0.03 * math.cos(math.radians(angle)), 0, math.cos(math.radians(angle)) * length * k * 0.5)),
            (0.045, 0.01, 0.012), INK, rot=(0, angle + 90, 0), name="stitch")


def crack(body, x, z, length, angle):
    loc, n = surf(body, x, z)
    ell(loc + n * 0.006, (0.014, 0.012, length), GLOW_S, rot=(0, angle, 0), name="crack")


# ---- post details (surface) ------------------------------------------------------------------------------
POST = {
    "A1": lambda X: [crack(_o("A1"), X + dx, z, ln, a) for dx, z, ln, a in ((-0.25, 2.1, 0.2, 20), (0.3, 1.9, 0.22, -25), (0.1, 1.3, 0.2, 15), (-0.12, 0.9, 0.18, -12))],
    "A2": lambda X: [crack(_o("A2"), X + s * 0.95, z, 0.28, s * 14) for s in (-1, 1) for z in (0.7, 1.3, 1.9)],
    "A3": lambda X: [crack(_o("A3"), X + dx, z, 0.22, a) for dx, z, a in ((-0.7, 1.4, 30), (0.7, 1.35, -30), (-0.5, 2.45, 20), (0.5, 2.5, -20))],
    "A4": lambda X: [scar(_o("A4"), X - 0.2, 1.7, 0.16, 20)] + [crack(_o("A4"), X + dx, z, 0.25, a) for dx, z, a in ((-0.5, 1.2, 15), (0.5, 1.1, -18))],
    "A5": lambda X: [crack(_o("A5"), X + dx, z, 0.2, a) for dx, z, a in ((0.1, 2.2, 20), (-0.12, 1.5, -18), (0.1, 0.9, 14))],
    "A6": lambda X: [crack(_o("A6"), X + dx, z, 0.4, a) for dx, z, a in ((-0.8, 2.4, 20), (0.8, 2.2, -25), (-0.7, 1.1, -12), (0.9, 1.0, 14))],
    "B1": lambda X: [scar(_o("B1"), X - 0.38, 1.4, 0.24, 18)] + [crack(_o("B1"), X + dx, z, 0.22, a) for dx, z, a in ((0.6, 1.5, -20), (-0.7, 0.7, 24))],
    "B2": lambda X: [scar(_o("B2"), X + 0.28, 0.98, 0.16, -20)],
    "B3": lambda X: [],
    "B4": lambda X: [crack(_o("B4"), X + dx, z, 0.25, a) for dx, z, a in ((-0.7, 0.75, 20), (0.7, 0.7, -20), (0.0, 0.45, 8))],
    "B5": lambda X: [scar(_o("B5"), X - 0.4, 1.95, 0.2, 20)],
    "B6": lambda X: [scar(_o("B6"), X + 0.3, 3.0, 0.2, -16)] + [crack(_o("B6"), X + dx, z, 0.3, a) for dx, z, a in ((-0.8, 0.9, 20), (0.8, 0.8, -20), (0.0, 0.4, 6))],
}


def _o(name):
    return bpy.data.objects[name]


_orig = {fn.__name__: fn for fn, _, _ in sum(SETS.values(), [])}
for key, roster in SETS.items():
    clear_scene()
    bgn = lights_world()
    cam = None
    for (fn, nm, sub), x in zip(roster, XS):
        fn(x)
        code = nm.split()[0]
        try:
            POST[code](x)
        except Exception as e:
            print("post failed", code, e)
        label(nm, x, 0.32, -2.9)
        label(sub, x, 0.18, -3.4)
    shoot("set%s_1.png" % key, 2000, 1050, (-7.8, -20, 4.6), (-7.8, 0, 1.7), 42)
    shoot("set%s_2.png" % key, 2000, 1050, (7.8, -20, 4.6), (7.8, 0, 1.7), 42)
    meshes = [o for o in sc.objects if o.type == "MESH" and not o.name.startswith("pad")]
    saved = {o: [s.material for s in o.material_slots] for o in meshes}
    sil = M("sil", (0, 0, 0), 1.0)
    for o in meshes:
        for s in o.material_slots:
            s.material = sil
    for o in sc.objects:
        if o.name.startswith("pad") or o.type == "FONT":
            o.hide_render = True
    old = tuple(bgn.inputs["Color"].default_value)
    bgn.inputs["Color"].default_value = (1, 1, 1, 1)
    shoot("silhouettes_%s.png" % key, 3000, 800, (0, -42, 2.0), (0, 0, 1.9), 50)
    for o, ms in saved.items():
        for s, m in zip(o.material_slots, ms):
            s.material = m
    for o in sc.objects:
        o.hide_render = False
    bgn.inputs["Color"].default_value = old
print("F4V5 built ->", OUT)
