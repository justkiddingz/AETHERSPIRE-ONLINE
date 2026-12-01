"""
Aetherspire Online - tree STYLE STUDY (user 2026-12-01): 4 foliage approaches on the same branch skeleton, side by side,
so the user can pick one before the whole tree kit is rebuilt.

  1 Lush Stylized      - dense foliage made of hundreds of small leaf CARDS clustered on twigs, branches visible inside
  2 Detailed Low Poly  - low polygon count, but angular leaf PLATES stacked and tilted along the branches
                         (lit top / mid side / dark underside per facet)
  3 Hand-Painted       - soft merged crown with a hand-painted leaf TEXTURE (Pillow-generated, gradient + strokes)
  4 Layered Foliage    - several drooping leaf SKIRTS (scalloped, thick) in tiers, each tier with depth and shadow

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/tree_styles.py", encoding="utf-8").read())
Builds scene "TreeStyles" (camera + light + labels). Units metres (Roblox x2.85), trees ~4.5 m tall.
"""
import math, os, random
try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, noise
except ImportError:  # system Python: paint the foliage texture only
    bpy = None

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
TEX_DIR = os.path.join(REPO, "Assets", "Blender", "TreeStyles")
os.makedirs(TEX_DIR, exist_ok=True)

if bpy is None:
    raise SystemExit  # (texture painted at the end of the file instead)
scn = bpy.data.scenes.get("TreeStyles") or bpy.data.scenes.new("TreeStyles")
bpy.context.window.scene = scn
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass


def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


PAL = {
    "bark": hexc("6B4A33"), "barkDark": hexc("4A3426"),
    "leafDeep": hexc("2F6B33"), "leafDark": hexc("3F7A3A"), "leaf": hexc("5E9E45"), "leafLight": hexc("8CC152"),
    "leafSun": hexc("B5DE6A"),
}


def material(name, image=None, smooth=False):
    key = "TS_" + name
    m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.85
    if image:
        tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
        tex.image = image
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*lin(PAL[name]), 1)
        m.diffuse_color = (*lin(PAL[name]), 1)
    return m


class Acc:
    def __init__(self, prefix, x):
        self.prefix, self.x, self.acc = prefix, x, {}

    def add(self, col, bm):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.acc.setdefault(col, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def finish(self, image_cols=None, smooth_cols=()):
        tris = 0
        for col, bm in self.acc.items():
            me = bpy.data.meshes.new(f"{self.prefix}_{col}")
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(f"{self.prefix}_{col}", me)
            scn.collection.objects.link(ob)
            img = (image_cols or {}).get(col)
            ob.data.materials.append(material(col, img))
            for p in ob.data.polygons:
                p.use_smooth = col in smooth_cols
            ob.location = (self.x, 0, 0)
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
        print(f"[TREE] {self.prefix}: {tris} tris")
        return tris


# ---------------------------------------------------------------- shared skeleton
def tube(bm_acc, col, pts, radii, sides=7):
    """chained tapered tube through pts (list of Vectors) with radii"""
    bm = bmesh.new()
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        x = d.cross(Vector((0, 0, 1)))
        if x.length < 1e-3:
            x = Vector((1, 0, 0))
        x.normalize()
        y = d.cross(x)
        rings.append([bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * r)
                      for a in [k * 2 * math.pi / sides for k in range(sides)]])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1])
    for k in range(sides):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], tip))
    bm_acc.add(col, bm)


def curve(a, b, bend, n=4):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2 + Vector(bend)
    return [((1 - t) ** 2) * a + 2 * (1 - t) * t * mid + (t ** 2) * b for t in [i / n for i in range(n + 1)]]


def skeleton(acc, rng, H=2.0, crown=1.5):
    """trunk + roots + 3 limbs + sub-branches. Returns list of (tip point, branch dir) for foliage."""
    base_r = 0.2
    trunk = curve((0, 0, -0.1), (0.08, 0.05, H), (0.12, -0.05, 0), 5)
    tube(acc, "bark", trunk, [base_r * 1.35, base_r * 1.05, base_r * 0.95, base_r * 0.85, base_r * 0.8, base_r * 0.72])
    for i in range(5):
        a = i * 2 * math.pi / 5 + rng.uniform(-0.3, 0.3)
        tube(acc, "barkDark" if i % 2 else "bark",
             curve((0, 0, 0.35), (math.cos(a) * 0.75, math.sin(a) * 0.75, -0.04), (0, 0, 0.15), 3),
             [base_r * 0.55, base_r * 0.4, base_r * 0.25, base_r * 0.12], sides=5)
    fork = trunk[-1]
    tips = []
    for i in range(3):
        a = i * 2 * math.pi / 3 + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        end = fork + out * crown * 0.85 + Vector((0, 0, crown * 0.75))
        limb = curve(fork - Vector((0, 0, 0.15)), end, out * 0.1 + Vector((0, 0, -0.25)), 4)
        tube(acc, "bark", limb, [base_r * 0.72, base_r * 0.6, base_r * 0.48, base_r * 0.36, base_r * 0.24], sides=6)
        tips.append((end, (end - fork).normalized()))
        for j in range(2):
            t = 0.45 + 0.25 * j
            p0 = limb[int(t * 4)]
            sa = a + (1 if j else -1) * rng.uniform(0.7, 1.1)
            sd = Vector((math.cos(sa), math.sin(sa), rng.uniform(0.5, 0.9))).normalized()
            p1 = p0 + sd * crown * rng.uniform(0.5, 0.7)
            tube(acc, "bark", curve(p0, p1, (0, 0, -0.08), 3), [base_r * 0.3, base_r * 0.22, base_r * 0.15, base_r * 0.09], sides=5)
            tips.append((p1, sd))
    top = fork + Vector((0.1, -0.05, crown * 1.05))
    tube(acc, "bark", curve(fork, top, (0.05, 0, 0), 3), [base_r * 0.6, base_r * 0.45, base_r * 0.3, base_r * 0.15], sides=6)
    tips.append((top, Vector((0, 0, 1))))
    return tips, fork


def shade_of(h, out, lo, hi):
    """leaf colour from height in the crown (0..1) + how much it faces up/out"""
    k = 0.55 * h + 0.45 * out + random.uniform(-0.12, 0.12)
    if k > 0.78:
        return "leafSun"
    if k > 0.55:
        return "leafLight"
    if k > 0.3:
        return "leaf"
    return "leafDark"


# ---------------------------------------------------------------- 1) lush stylized: leaf cards
def leaf_card(c, normal, size, twist):
    """double-sided leaf: 6-vertex pointed blade lying across `normal`"""
    n = normal.normalized()
    x = n.cross(Vector((0, 0, 1)))
    if x.length < 1e-3:
        x = Vector((1, 0, 0))
    x = (Matrix.Rotation(twist, 3, n) @ x.normalized())
    y = n.cross(x)
    pts = [(0, -0.5), (0.22, -0.2), (0.25, 0.15), (0, 0.55), (-0.25, 0.15), (-0.22, -0.2)]
    bm = bmesh.new()
    vs = [bm.verts.new(c + (x * px + y * py) * size + n * (abs(px) * size * 0.25)) for px, py in pts]  # cupped
    bm.faces.new(vs)
    back = [bm.verts.new(v.co - n * 0.004) for v in vs]
    bm.faces.new(list(reversed(back)))
    return bm


def style_lush(x):
    """dense: an inner core of dark cards hides the gaps, outer shell of bigger lighter cards breaks the silhouette"""
    rng = random.Random(11)
    random.seed(11)
    acc = Acc("T1_Lush", x)
    tips, fork = skeleton(acc, rng)
    ctop = max(t[0].z for t in tips) + 0.6
    cbot = fork.z
    for tip, d in tips:
        for k in range(5):  # twigs fanning out of every branch tip
            td = (d + Vector((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(-0.2, 0.7)))).normalized()
            tube(acc, "barkDark", [tip, tip + td * 0.35, tip + td * 0.6], [0.035, 0.022, 0.01], sides=4)
        centre = tip + d * 0.25
        for k in range(150):
            u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.85)).normalized()
            depth = rng.uniform(0.0, 1.0) ** 0.6  # more leaves near the surface
            r = 0.78 * (0.35 + 0.65 * depth)
            c = centre + u * r
            if c.z < cbot - 0.15:
                continue
            nrm = (u * 0.8 + Vector((0, 0, 0.7))).normalized()
            h = (c.z - cbot) / max(0.1, ctop - cbot)
            out = max(0.0, u.z * 0.5 + 0.5) * depth
            col = shade_of(h, out, 0, 1) if depth > 0.45 else "leafDeep"
            acc.add(col, leaf_card(c, nrm, rng.uniform(0.26, 0.38) * (0.8 + 0.3 * depth), rng.uniform(0, math.tau)))
    return acc.finish()


# ---------------------------------------------------------------- 2) detailed low poly: faceted leaf plates
def hull_plate(c, rx, rz, rng, tilt):
    bm = bmesh.new()
    for i in range(14):
        a = rng.uniform(0, math.tau)
        rr = rx * rng.uniform(0.55, 1.0)
        z = rng.uniform(-1, 1) * rz
        bm.verts.new(Vector((math.cos(a) * rr * (1 - abs(z / rz) * 0.4), math.sin(a) * rr * (1 - abs(z / rz) * 0.4), z)))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ tilt, verts=bm.verts)
    return bm


def split_by_normal(acc, bm, top, mid, bot):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.index_update()
    groups = {}
    for f in bm.faces:
        col = top if f.normal.z > 0.55 else (mid if f.normal.z > -0.2 else bot)
        groups.setdefault(col, []).append(f.index)
    for col, idx in groups.items():
        c = bm.copy()
        c.faces.index_update()
        keep = set(idx)
        bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context="FACES")
        acc.add(col, c)
    bm.free()


def style_lowpoly(x):
    rng = random.Random(22)
    acc = Acc("T2_LowPoly", x)
    tips, fork = skeleton(acc, rng)
    for i, (tip, d) in enumerate(tips):
        # 3 overlapping plates per tip, stepping down and out like layered leaf masses
        for k in range(3):
            off = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), -0.18 * k)) + d * 0.15
            tilt = Matrix.Rotation(rng.uniform(-0.35, 0.35), 4, "X") @ Matrix.Rotation(rng.uniform(-0.35, 0.35), 4, "Y")
            top = "leafSun" if (k == 0 and tip.z > fork.z + 1.2) else "leafLight"
            split_by_normal(acc, hull_plate(tip + off, rng.uniform(0.5, 0.72), 0.2, rng, tilt), top, "leaf", "leafDark")
    return acc.finish()


# ---------------------------------------------------------------- 3) hand-painted: soft crown + painted texture
def paint_texture():
    path = os.path.join(TEX_DIR, "foliage_painted.png")
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError:  # Blender's Python has no Pillow: run this file with the system Python once to paint it
        return bpy.data.images.load(path, check_existing=True) if os.path.exists(path) else None
    W = 512
    rnd = random.Random(5)
    img = Image.new("RGB", (W, W))
    px = img.load()
    for yy in range(W):  # vertical gradient: v=0 (bottom) dark -> v=1 (top) sunlit
        t = 1 - yy / (W - 1)
        c0, c1, c2 = hexc("2C5E2E"), hexc("5E9E45"), hexc("BFE27A")
        c = [c0[i] + (c1[i] - c0[i]) * min(1, t * 1.6) if t < 0.62 else c1[i] + (c2[i] - c1[i]) * (t - 0.62) / 0.38 for i in range(3)]
        for xx in range(W):
            px[xx, yy] = tuple(int(v * 255) for v in c)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(1400):  # leaf strokes: dark under-leaves first, light on top
        cx, cy = rnd.uniform(0, W), rnd.uniform(0, W)
        t = 1 - cy / W
        L = rnd.uniform(10, 22)
        a = rnd.uniform(-0.9, 0.9) - math.pi / 2
        shade = rnd.random()
        if shade < 0.35:
            col = (30, 75, 35, 130)
        elif shade < 0.75:
            col = (95, 160, 70, 150)
        else:
            col = (190, 230, 120, int(90 + 120 * t))
        pts = []
        for k, (u, v) in enumerate([(0, -1), (0.45, -0.2), (0, 1), (-0.45, -0.2)]):
            pts.append((cx + (u * math.cos(a + math.pi / 2) + v * math.cos(a)) * L * 0.5,
                        cy + (u * math.sin(a + math.pi / 2) + v * math.sin(a)) * L * 0.5))
        d.polygon(pts, fill=col)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(path)
    return bpy.data.images.load(path, check_existing=False)


def style_painted(x):
    """ONE merged crown: many small irregular lumps fused into a single cloud silhouette (not separate balls),
    painted texture with a dark-bottom -> sunlit-top gradient, ragged leaf cards along the rim"""
    rng = random.Random(33)
    acc = Acc("T3_Painted", x)
    tips, fork = skeleton(acc, rng)
    img = paint_texture()
    ctop = max(t[0].z for t in tips) + 0.75
    cbot = fork.z - 0.25
    centre = fork + Vector((0, 0, 1.15))
    # union of lumps evaluated as a field -> one shell (marching over a sphere: radial max of all lumps)
    lumps = [(t + d * 0.25, rng.uniform(0.62, 0.8)) for t, d in tips]
    for i in range(10):
        a, e = rng.uniform(0, math.tau), rng.uniform(-0.2, 0.9)
        lumps.append((centre + Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, e)), rng.uniform(0.5, 0.65)))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    for v in bm.verts:
        dvec = v.co.normalized()
        best = 0.3
        for c, r in lumps:  # ray from the centre: farthest exit point over all lumps
            oc = centre - c
            b = oc.dot(dvec)
            disc = b * b - (oc.dot(oc) - r * r)
            if disc > 0:
                best = max(best, -b + math.sqrt(disc))
        best *= 1 + 0.06 * noise.noise(dvec * 4.0)
        p = centre + dvec * best
        if p.z < cbot + 0.2:  # flat-ish underside
            p.z = cbot + 0.2 + (p.z - cbot - 0.2) * 0.35
        v.co = p
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            q = l.vert.co
            l[uv].uv = ((math.atan2(q.y - centre.y, q.x - centre.x) / math.tau + 0.5) * 4, (q.z - cbot) / (ctop - cbot))
    acc.add("foliage", bm)
    # ragged rim: leaf cards poking out of the silhouette
    for i in range(140):
        dvec = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.7)).normalized()
        best = 0.3
        for c, r in lumps:
            oc = centre - c
            b = oc.dot(dvec)
            disc = b * b - (oc.dot(oc) - r * r)
            if disc > 0:
                best = max(best, -b + math.sqrt(disc))
        p = centre + dvec * (best * 0.98)
        if p.z < cbot + 0.25:
            continue
        h = (p.z - cbot) / (ctop - cbot)
        acc.add("leafSun" if h > 0.75 else ("leafLight" if h > 0.45 else "leaf"),
                leaf_card(p, (dvec + Vector((0, 0, 0.5))).normalized(), rng.uniform(0.22, 0.32), rng.uniform(0, math.tau)))
    return acc.finish(image_cols={"foliage": img}, smooth_cols=("foliage",))


# ---------------------------------------------------------------- 4) layered foliage: drooping scalloped skirts
def skirt(c, r, droop, lobes, thick, rng):
    """leaf skirt: scalloped disc, centre raised, edge drooping; top + underside as separate colours"""
    seg = lobes * 6
    top = bmesh.new()
    rings_r = [0.0, 0.45, 0.8, 1.0]
    rings = []
    for ri, rr in enumerate(rings_r):
        ring = []
        for i in range(seg if rr > 0 else 1):
            a = i * math.tau / seg
            lobe = 1 + 0.16 * math.cos(lobes * a) if rr > 0.9 else 1
            rad = r * rr * lobe * rng.uniform(0.97, 1.03)
            z = droop * (1 - rr ** 2) - droop * 0.9 * rr ** 3 + (0.06 * math.sin(lobes * a) * rr)
            ring.append(top.verts.new(c + Vector((math.cos(a) * rad, math.sin(a) * rad, z))))
        rings.append(ring)
    for i in range(seg):
        top.faces.new((rings[0][0], rings[1][i], rings[1][(i + 1) % seg]))
    for a, b in zip(rings[1:], rings[2:]):
        for i in range(seg):
            top.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
    under = top.copy()
    for v in under.verts:
        v.co.z -= thick
    bmesh.ops.reverse_faces(under, faces=under.faces)
    # rim wall joining top + underside
    rim = bmesh.new()
    a_top = [v.co.copy() for v in rings[-1]]
    vt = [rim.verts.new(p) for p in a_top]
    vb = [rim.verts.new(p - Vector((0, 0, thick))) for p in a_top]
    for i in range(seg):
        rim.faces.new((vt[i], vt[(i + 1) % seg], vb[(i + 1) % seg], vb[i]))
    return top, under, rim


def style_layered(x):
    """broadleaf (NOT a pine): every branch tip carries a CLUMP of 3 stacked drooping leaf skirts - lit top layer,
    darker layers below, shadowed undersides - so the crown is built from layered leaf masses with real depth"""
    rng = random.Random(44)
    acc = Acc("T4_Layered", x)
    tips, fork = skeleton(acc, rng)
    ctop = max(t[0].z for t in tips)
    layers = [(0.0, 0.78, 0.22), (-0.2, 0.68, 0.2), (-0.38, 0.5, 0.16)]  # (z offset, radius, droop)
    for tip, d in tips:
        h = (tip.z - fork.z) / max(0.1, ctop - fork.z)
        for k, (dz, r, droop) in enumerate(layers):
            off = Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), dz)) + d * 0.2
            top_col = ("leafSun" if h > 0.6 else "leafLight") if k == 0 else ("leaf" if k == 1 else "leafDark")
            t, u, rim = skirt(tip + off, r * rng.uniform(0.9, 1.1), droop, 6 + k, 0.07, rng)
            acc.add(top_col, t)
            acc.add("leafDeep", u)
            acc.add("leafDark", rim)
    # inner fill so the trunk/limbs only peek through, not empty sky
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        c = fork + Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.75))
        t, u, rim = skirt(c, 0.7, 0.2, 6, 0.07, rng)
        acc.add("leafDark", t)
        acc.add("leafDeep", u)
        acc.add("leafDeep", rim)
    return acc.finish()


# ---------------------------------------------------------------- scene
SPACING = 6.0
names = [("1 Lush Stylized", style_lush), ("2 Detailed Low Poly", style_lowpoly), ("3 Hand-Painted", style_painted),
         ("4 Layered Foliage", style_layered)]
for i, (label, fn) in enumerate(names):
    fn(i * SPACING)
    cu = bpy.data.curves.new("Label" + str(i), "FONT")
    cu.body = label
    cu.size = 0.45
    cu.align_x = "CENTER"
    t = bpy.data.objects.new("Label" + str(i), cu)
    t.location = (i * SPACING, -2.6, 0.02)
    t.data.materials.append(material("leafDeep"))
    scn.collection.objects.link(t)

me = bpy.data.meshes.new("TS_Ground")
me.from_pydata([(-6, -8, 0), (26, -8, 0), (26, 8, 0), (-6, 8, 0)], [], [(0, 1, 2, 3)])
gm = bpy.data.materials.get("TS_Grass") or bpy.data.materials.new("TS_Grass")
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("6FA34A")), 1)
me.materials.append(gm)
scn.collection.objects.link(bpy.data.objects.new("TS_Ground", me))
sun = bpy.data.objects.new("TS_Sun", bpy.data.lights.new("TS_Sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(48), 0, math.radians(35))
scn.collection.objects.link(sun)
if not scn.world:
    scn.world = bpy.data.worlds.get("PV2_World") or bpy.data.worlds.new("TS_World")
cam = bpy.data.objects.new("TS_Camera", bpy.data.cameras.new("TS_Camera"))
scn.collection.objects.link(cam)
cam.location = (9.0, -22.0, 6.0)
cam.rotation_euler = (Vector((9.0, 0, 2.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 30
scn.camera = cam
scn.render.resolution_x, scn.render.resolution_y = 1600, 700
print("[TREE STYLES] done")
