"""
Aetherspire Online - TIER 1 GEAR (Lv 1-15) design options (user 2026-12-02).
Every item of the tier looks the same (only the level differs); no weapons. Pieces: Helmet, Armor, Gloves, Boots,
Necklace, Ring (both ring slots use the same ring). THREE themes for the user to pick from:
  A  Ranger's Leather  - brown leather, forest-green cloth, brass studs, leaf emblem (light, agile)
  B  Ironbark Guard    - iron plates over bark wood, moss trim, amber (heavy, sturdy)
  C  Aether Novice     - deep-blue cloth, gold trim, glowing aether crystals (the game's own magic)
Same faceted edge-loop method as the monsters (facet_lib.py). Display layout: one row per theme (A top), one column
per piece, every piece scaled to fit a 0.6 m cell (rings / necklaces are shown big). Own scene "GearT1".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/gear_tier1.py", encoding="utf-8").read())
"""
import os, math, bpy
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCENE = "GearT1"
SIZE = 1.0
VARIANTS = {"Base": {}}
SHARED = {
    # A ranger
    "lth": (0.55, 0.36, 0.22), "lthDk": (0.36, 0.22, 0.13), "grn": (0.26, 0.45, 0.24), "grnDk": (0.17, 0.3, 0.16),
    "brass": (0.82, 0.62, 0.3), "leaf": (0.45, 0.68, 0.3),
    # B ironbark
    "iron": (0.6, 0.63, 0.68), "ironDk": (0.38, 0.4, 0.45), "bark": (0.36, 0.26, 0.18), "moss": (0.36, 0.52, 0.22),
    "amber": (1.0, 0.6, 0.15),
    # C aether
    "blue": (0.16, 0.24, 0.52), "blueDk": (0.1, 0.14, 0.32), "goldT": (0.93, 0.74, 0.32), "cream": (0.9, 0.86, 0.76),
    "aether": (0.45, 0.88, 1.0),
    "silver": (0.82, 0.84, 0.9), "dark": (0.1, 0.09, 0.1),
}
GLOW = {"aether": 3.0, "amber": 1.2}
VERT_HOOK = None
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "facet_lib.py"), encoding="utf-8").read())


# ---------------------------------------------------------------- shape helpers (explicit vertices)
def ring(z, r, n=10, sx=1.0, sy=1.0, rot=0.0, x=0.0, y=0.0, zig=0.0, wob=0.0):
    out = []
    for k in range(n):
        a = math.radians(rot + k * 360 / n)
        rr = r * (1 + RNG.uniform(-wob, wob))
        out.append(Vector((x + math.cos(a) * rr * sx, y + math.sin(a) * rr * sy, z + (zig if k % 2 else -zig))))
    return out


def revolve(dst, prof, col, n=10, sx=1.0, sy=1.0, rot=0.0, cap0="flat", cap1=None, wob=0.02, colf=None):
    rs = [ring(z, r, n, sx, sy, rot, wob=wob) for z, r in prof]
    add(dst, loft(rs, colf or (lambda i, j: col), cap0=cap0, cap1=cap1))


def tube(dst, pts, radii, col, n=6, squash=1.0, closed=False, cap=True):
    """rings perpendicular to a path (pts), radius per point; squash flattens the 'up' axis"""
    pts = [Vector(p) for p in pts]
    rs = []
    m = len(pts)
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % m] - pts[(i - 1) % m]).normalized()
        else:
            t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        w = t.cross(u).normalized()
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        rs.append([p + (u * math.cos(math.radians(k * 360 / n)) + w * math.sin(math.radians(k * 360 / n)) * squash) * r
                   for k in range(n)])
    if closed:
        rs.append(rs[0])
        add(dst, loft(rs, lambda i, j: col))
    else:
        add(dst, loft(rs, lambda i, j: col, cap0="flat" if cap else None, cap1="flat" if cap else None))


def gem(dst, c, r, h, col, n=6, nrm=(0, -1, 0)):
    """bipyramid gem facing nrm"""
    nrm = Vector(nrm).normalized()
    sd = nrm.cross(Vector((0, 0, 1)))
    if sd.length < 1e-3:
        sd = Vector((1, 0, 0))
    sd.normalize()
    up = sd.cross(nrm).normalized()
    c = Vector(c)
    rim = [c + (sd * math.cos(math.radians(k * 360 / n)) + up * math.sin(math.radians(k * 360 / n))) * r for k in range(n)]
    front, back = c + nrm * h, c - nrm * h * 0.5
    v = rim + [front, back]
    f = [((k, (k + 1) % n, n), col) for k in range(n)] + [(((k + 1) % n, k, n + 1), col) for k in range(n)]
    add(dst, (v, f))


def box(dst, c, sx, sy, sz, col, rot=None):
    c = Vector(c)
    R = rot or Matrix.Identity(3)
    v = [c + R @ Vector((x * sx, y * sy, z * sz)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [((0, 1, 3, 2), col), ((4, 6, 7, 5), col), ((0, 4, 5, 1), col), ((2, 3, 7, 6), col), ((0, 2, 6, 4), col),
         ((1, 5, 7, 3), col)]
    add(dst, (v, f))


def leafshape(dst, c, d, w, L, col, nrm=(0, -1, 0)):
    """flat faceted leaf with a midrib crease"""
    add(dst, shard(c, nrm, d, L, w, col, sink=0.004, crease=0.35))


# ================================================================ pieces (built around the origin, ~real size)
def helmet(T):
    g = ([], [])
    if T == "A":   # leather cap with a folded brim, brass studs, a leaf + feather on the side
        revolve(g, [(0.02, 0.17), (0.06, 0.168), (0.12, 0.15), (0.17, 0.115), (0.2, 0.06)], "lth", n=10, sy=1.08,
                cap1=((0, 0, 0.215), "lth"), colf=lambda i, j: "lthDk" if j in (3, 4) else "lth")
        revolve(g, [(0.0, 0.18), (0.035, 0.185)], "grn", n=10, sy=1.08, cap0="flat", cap1="flat")      # cloth band
        for k in range(5):
            a = math.radians(200 + k * 35)
            gem(g, (math.cos(a) * 0.178, math.sin(a) * 0.19, 0.017), 0.012, 0.01, "brass",
                nrm=(math.cos(a), math.sin(a), 0))
        leafshape(g, (0.17, 0.02, 0.06), (0.4, 0.3, 1), 0.035, 0.16, "leaf", nrm=(1, 0, 0))
        leafshape(g, (0.17, 0.04, 0.05), (0.2, 0.8, 0.8), 0.03, 0.13, "grn", nrm=(1, 0, 0))
    elif T == "B":  # iron kettle helm: dome, wide brim, crest ridge, nasal bar, rivets, moss on the brim
        revolve(g, [(0.03, 0.155), (0.08, 0.155), (0.15, 0.13), (0.2, 0.08), (0.225, 0.02)], "iron", n=10,
                cap1=((0, 0, 0.23), "iron"), colf=lambda i, j: "ironDk" if j % 2 else "iron")
        revolve(g, [(0.0, 0.245), (0.03, 0.17)], "ironDk", n=10, cap0="flat")                         # brim
        shard_pts = shard((0, -0.12, 0.18), (0, 0, 1), (0, 1, 0.25), 0.26, 0.015, "ironDk", sink=0.03)
        add(g, shard_pts)                                                                            # crest
        box(g, (0, -0.16, 0.0), 0.016, 0.012, 0.06, "ironDk")                                       # nasal bar
        for k in range(8):
            a = math.radians(k * 45)
            gem(g, (math.cos(a) * 0.157, math.sin(a) * 0.157, 0.06), 0.01, 0.008, "dark", nrm=(math.cos(a), math.sin(a), 0))
        for k in range(6):
            a = math.radians(40 + k * 50)
            leafshape(g, (math.cos(a) * 0.22, math.sin(a) * 0.22, 0.02), (math.cos(a), math.sin(a), -0.6), 0.02, 0.05,
                      "moss", nrm=(0, 0, 1))
    else:           # aether hood: tall cloth hood swept back to a point, gold circlet, crystal on the brow
        revolve(g, [(0.0, 0.17), (0.08, 0.17), (0.16, 0.14), (0.22, 0.1), (0.26, 0.05)], "blue", n=10, sy=1.1,
                colf=lambda i, j: "blueDk" if j in (2, 3, 4) else "blue")
        add(g, horn(Vector((0, 0.04, 0.25)), (0, 0.5, 1), (0, 1, -0.4), 0.18, 0.05, "blue", "blueDk", bend=0.9))
        revolve(g, [(0.05, 0.176), (0.075, 0.178)], "goldT", n=10, sy=1.1, cap0="flat", cap1="flat")   # circlet
        gem(g, (0, -0.2, 0.065), 0.028, 0.03, "aether")
    return g


def armor(T):
    g = ([], [])
    secs = [(0.0, 0.17, 0.11), (0.15, 0.19, 0.12), (0.32, 0.22, 0.14), (0.45, 0.24, 0.13), (0.52, 0.1, 0.075)]
    if T == "C":
        secs = [(-0.16, 0.25, 0.15), (0.0, 0.19, 0.12)] + secs[1:]
    rs = []
    for z, w, d in secs:
        rs.append(ring(z, 1.0, 12, sx=w, sy=d, wob=0.03))
    base = {"A": "lth", "B": "iron", "C": "blue"}[T]
    dark = {"A": "lthDk", "B": "ironDk", "C": "blueDk"}[T]
    add(g, loft(rs, lambda i, j: dark if j in (5, 6, 7) else base, cap0="flat", cap1=((0, 0, 0.5), "dark")))
    if T == "A":   # jerkin: belt + brass buckle, diagonal strap, green collar, leaf badge
        revolve(g, [(0.06, 0.18), (0.11, 0.185)], "lthDk", n=12, sx=1.0, sy=0.66, cap0="flat", cap1="flat")
        box(g, (0, -0.125, 0.085), 0.03, 0.01, 0.028, "brass")
        tube(g, [(-0.2, -0.1, 0.44), (-0.05, -0.15, 0.3), (0.1, -0.135, 0.16), (0.18, -0.1, 0.08)], 0.018, "lthDk", n=4,
             squash=0.5)
        revolve(g, [(0.47, 0.11), (0.53, 0.105)], "grn", n=10, sy=0.75, cap0="flat", cap1="flat")
        leafshape(g, (0.1, -0.15, 0.35), (0.2, 0, 1), 0.03, 0.09, "leaf")
    elif T == "B":  # cuirass: dome pauldrons, centre ridge, bark-wood belt, moss trim
        for s in (-1, 1):
            revolve_pts = [(0.0, 0.1), (0.04, 0.1), (0.08, 0.07), (0.1, 0.02)]
            sub = ([], [])
            revolve(sub, revolve_pts, "iron", n=8, cap1=((0, 0, 0.105), "iron"),
                    colf=lambda i, j: "ironDk" if j % 2 else "iron")
            M = Matrix.Translation((s * 0.22, 0, 0.42)) @ Matrix.Rotation(math.radians(s * 40), 4, "Y")
            add(g, ([M @ v for v in sub[0]], sub[1]))
        tube(g, [(0, -0.12, 0.05), (0, -0.145, 0.2), (0, -0.15, 0.32), (0, -0.13, 0.45)], 0.014, "ironDk", n=4)
        revolve(g, [(0.04, 0.18), (0.1, 0.188)], "bark", n=12, sy=0.66, cap0="flat", cap1="flat")
        gem(g, (0, -0.13, 0.07), 0.022, 0.018, "amber")
        for k in range(8):
            a = math.radians(-160 + k * 20)
            leafshape(g, (math.cos(a) * 0.17, math.sin(a) * 0.11, 0.0), (0, 0, -1), 0.02, 0.05, "moss",
                      nrm=(math.cos(a), math.sin(a), 0))
    else:           # coat: long flared hem, gold trims, high collar, aether crystal on the chest
        revolve(g, [(-0.16, 0.255), (-0.12, 0.25)], "goldT", n=12, sx=1.0, sy=0.62, cap0="flat", cap1="flat")
        revolve(g, [(0.5, 0.11), (0.6, 0.13)], "blueDk", n=10, sy=0.8, cap0="flat", cap1="flat")
        revolve(g, [(0.595, 0.132), (0.615, 0.134)], "goldT", n=10, sy=0.8, cap0="flat", cap1="flat")
        tube(g, [(0, -0.12, -0.14), (0, -0.13, 0.15), (0, -0.15, 0.32)], 0.012, "goldT", n=4)
        gem(g, (0, -0.16, 0.36), 0.04, 0.045, "aether")
        revolve(g, [(0.08, 0.19), (0.12, 0.193)], "cream", n=12, sy=0.64, cap0="flat", cap1="flat")
    return g


def gloves(T):
    """a pair of mitten-gloves, palms facing the viewer: flared cuff, wrist, broad palm, finger block, thumb"""
    g = ([], [])
    base = {"A": "lth", "B": "iron", "C": "blue"}[T]
    cuff = {"A": "lthDk", "B": "ironDk", "C": "goldT"}[T]
    for s in (-1, 1):
        x = s * 0.09
        pts = [(x, 0, 0.28), (x, 0, 0.2), (x, 0, 0.12), (x, -0.01, 0.06), (x, -0.02, 0.0)]
        sub = ([], [])
        tube(sub, [(0, 0, 0.2), (0, 0, 0.14), (0, 0, 0.09), (0, 0, 0.04), (0, 0, 0.0)],
             [0.042, 0.05, 0.06, 0.056, 0.04], base, n=8, squash=0.5)
        cr = {"A": 0.068, "B": 0.078, "C": 0.062}[T]
        tube(sub, [(0, 0, 0.29), (0, 0, 0.2)], [cr, cr * 0.75], cuff, n=8, squash=0.7)
        add(sub, horn(Vector((-0.05, 0, 0.11)), (-1, 0, -0.5), (0, 0, -1), 0.065, 0.022, base, base, bend=0.4))
        for k in range(3):   # finger grooves
            box(sub, (-0.03 + k * 0.03, 0.0, 0.03), 0.004, 0.034, 0.03, cuff if T != "C" else "blueDk")
        M = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z")
        if s > 0:
            M = M @ Matrix.Scale(-1, 4, Vector((0, 1, 0)))   # mirror the right glove (thumb inwards)
        add(g, ([M @ v for v in sub[0]], [(tuple(reversed(ix)) if s > 0 else ix, c) for ix, c in sub[1]]))
        if T == "B":
            for k in range(3):
                box(g, (x, -0.032, 0.06 + k * 0.045), 0.055, 0.01, 0.016, "ironDk")
        elif T == "A":
            gem(g, (x, -0.05, 0.25), 0.012, 0.01, "brass")
        else:
            gem(g, (x, -0.032, 0.13), 0.02, 0.02, "aether")
    return g


def boots(T):
    g = ([], [])
    base = {"A": "lth", "B": "iron", "C": "blue"}[T]
    sole = {"A": "lthDk", "B": "dark", "C": "blueDk"}[T]
    for s in (-1, 1):
        x = s * 0.1
        toe_z = 0.07 if T == "C" else 0.04
        pts = [(x, 0.02, 0.34), (x, 0.02, 0.2), (x, 0.01, 0.08), (x, -0.07, 0.045), (x, -0.17, toe_z)]
        tube(g, pts, [0.075, 0.066, 0.068, 0.058, 0.04], base, n=8, squash=0.85)
        box(g, (x, -0.06, 0.008), 0.065, 0.14, 0.01, sole)
        top = {"A": "grn", "B": "ironDk", "C": "goldT"}[T]
        tube(g, [(x, 0.02, 0.37), (x, 0.02, 0.32)], [0.088, 0.084], top, n=8)
        if T == "B":
            box(g, (x, -0.055, 0.24), 0.05, 0.012, 0.09, "ironDk")
            gem(g, (x, -0.07, 0.31), 0.02, 0.02, "amber")
        elif T == "A":
            tube(g, [(x - 0.07, -0.03, 0.13), (x, -0.075, 0.14), (x + 0.07, -0.03, 0.13)], 0.012, "lthDk", n=4)
        else:
            gem(g, (x, -0.075, 0.3), 0.016, 0.016, "aether")
    return g


def necklace(T):
    g = ([], [])
    chain = {"A": "lthDk", "B": "ironDk", "C": "goldT"}[T]
    pts = [(math.cos(math.radians(a)) * 0.13, 0, 0.12 + math.sin(math.radians(a)) * 0.12) for a in range(200, 341, 20)]
    tube(g, pts, 0.007, chain, n=5)
    c = Vector((0, 0, 0.0))
    if T == "A":
        leafshape(g, (0, -0.01, 0.02), (0, 0, -1), 0.03, 0.09, "leaf")
        gem(g, (0, -0.012, 0.0), 0.012, 0.01, "brass")
    elif T == "B":   # amber in an iron cage
        gem(g, (0, -0.005, -0.02), 0.035, 0.03, "amber", n=6)
        tube(g, [(-0.035, 0, -0.02), (0, -0.04, -0.02), (0.035, 0, -0.02)], 0.005, "ironDk", n=4)
        box(g, (0, 0, 0.025), 0.012, 0.012, 0.012, "ironDk")
    else:            # aether shard
        add(g, horn(Vector((0, 0, 0.02)), (0, 0, -1), (0, -1, 0), 0.11, 0.03, "aether", "aether", bend=0.05, segs=3))
        revolve(g, [(0.02, 0.025), (0.035, 0.022)], "goldT", n=6, cap0="flat", cap1="flat")
    return g


def ring_piece(T):
    g = ([], [])
    band = {"A": "brass", "B": "iron", "C": "goldT"}[T]
    pts = [(math.cos(math.radians(a)) * 0.05, 0, math.sin(math.radians(a)) * 0.05) for a in range(0, 360, 30)]
    tube(g, pts, 0.011, band, n=6, closed=True)
    if T == "A":
        gem(g, (0, 0, 0.066), 0.02, 0.02, "leaf", nrm=(0, 0, 1))
        leafshape(g, (0.02, -0.004, 0.06), (1, 0, -0.3), 0.01, 0.035, "grn", nrm=(0, -1, 0))
    elif T == "B":
        box(g, (0, 0, 0.064), 0.022, 0.018, 0.008, "ironDk")
        gem(g, (0, 0, 0.072), 0.017, 0.016, "amber", n=4, nrm=(0, 0, 1))
    else:
        add(g, horn(Vector((0, 0, 0.055)), (0, 0, 1), (0, 1, 0), 0.06, 0.017, "aether", "aether", bend=0.0, segs=3))
    return g


# ================================================================ build + layout
PIECES = [("Helmet", helmet), ("Armor", armor), ("Gloves", gloves), ("Boots", boots), ("Necklace", necklace),
          ("Ring", ring_piece)]
THEMES = [("A", "Ranger's Leather"), ("B", "Ironbark Guard"), ("C", "Aether Novice")]
CELL = 0.6
for row, (T, title) in enumerate(THEMES):
    for col, (pname, fn) in enumerate(PIECES):
        g = fn(T)
        ob = build(f"{T}_{pname}", g[0], g[1], tint=0.05)
        # fit into the display cell, sit on its row line
        bb = [Vector(c) for c in ob.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        k = CELL / max((hi - lo).x, (hi - lo).y, (hi - lo).z)
        ctr = (lo + hi) / 2
        ob.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-Vector((ctr.x, ctr.y, lo.z))))
        ob.location = (col * 0.85, 0, -row * 0.9)
    tx = bpy.data.curves.new(f"label_{T}", "FONT")
    tx.body = f"{T}  {title}"
    tx.size = 0.14
    to = bpy.data.objects.new(f"label_{T}", tx)
    sc.collection.objects.link(to)
    to.location = (-1.75, 0, -row * 0.9 + 0.22)
    to.rotation_euler = (math.radians(90), 0, 0)
    to.data.materials.append(material("goldT"))
preview_light()
print("[GEAR T1] built", len([o for o in sc.objects if o.type == "MESH"]), "pieces")
