"""
Aetherspire Online - nature props v2 (user 2026-12-01: "more detail, like ref/no_1.png and the village houses").
Upgrades the Floor 1 kit's rocks / trees / bushes / flowers instead of remaking them:
  * rocks   : convex-hull chunks with big flat facets, lighter top faces, moss patches lying ON the top facets,
              pebbles around the foot
  * trees   : flared trunk + roots that splits into 3-4 limbs with twigs; the crown is 20-40 small faceted leaf
              clumps grown around the limb tips, shaded by height and by facing (top faces light = sunlit)
  * bushes  : a dome of leaf clumps, optional flowers (5-petal blue / white) sitting on the surface
  * flowers : daisies and lavender spikes
Same palette / Kit as floor1_kit.py (one object per colour, origin = ground centre).

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/props_v2.py", encoding="utf-8").read())
Builds collection "PropsV2" (prop collections "P2_<Name>") + a showroom with the old props next to the new ones.
"""
import os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
F1_KIT_ONLY = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "floor1_kit.py"), encoding="utf-8").read(), globals())

PAL.update({
    "stoneLight": hexc("BDB8C6"), "stoneMid": hexc("8F8A9B"), "mossLight": hexc("8FC45A"), "leafSun": hexc("A8D660"),
    "flowerCenter": hexc("FFC93C"), "lavender": hexc("9B7FE0"), "lavenderDark": hexc("6F55B8"),
})
R2 = random.Random(77)


# ---------------------------------------------------------------- helpers
def split_merge(k, t, classify, M=None):
    """Merge one bmesh into the kit, giving each face the colour classify(face) returns."""
    if M is not None:
        bmesh.ops.transform(t, matrix=M, verts=t.verts)
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    t.faces.index_update()
    groups = {}
    for f in t.faces:
        groups.setdefault(classify(f), []).append(f.index)
    for col, idx in groups.items():
        c = t.copy()
        c.faces.index_update()
        keep = set(idx)
        bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context="FACES")
        k.merge(col, c)
    t.free()


def hull(pts):
    t = bmesh.new()
    for p in pts:
        t.verts.new(p)
    bmesh.ops.convex_hull(t, input=t.verts)
    loose = [v for v in t.verts if not v.link_faces]
    bmesh.ops.delete(t, geom=loose, context="VERTS")
    return t


def chunk_pts(r, n=13, squash=0.7, flat=0.0):
    """Points for a chunky rock: an icosphere's vertices pushed in/out at random (even-sized facets like the ref);
    n picks the density (<= 16: 12-vertex icosahedron, else 42-vertex)."""
    t = bmesh.new()
    bmesh.ops.create_icosphere(t, subdivisions=0 if n <= 16 else 1, radius=1.0)
    rot = Matrix.Rotation(R2.uniform(0, math.pi), 4, "Z") @ Matrix.Rotation(R2.uniform(-0.4, 0.4), 4, "X")
    pts = []
    for v in t.verts:
        p = rot @ v.co
        rr = R2.uniform(0.82, 1.06)
        pts.append(Vector((p.x * r * rr, p.y * r * 0.85 * rr, max(p.z * squash * r * rr, -flat * r))))
    t.free()
    return pts


def rock2(k, r, c=(0, 0, 0), moss=0.5, pebbles=4, cols=("stoneLight", "stone", "stoneDark"), yaw=None):
    """Faceted boulder. moss = share of the top facets covered with moss."""
    c = Vector(c)
    pts = chunk_pts(r, n=30 if r > 1.0 else (24 if r > 0.6 else 16), squash=0.68, flat=0.3)
    t = hull(pts)
    lift = min(v.co.z for v in t.verts)
    M = Matrix.Translation(c + Vector((0, 0, -lift - 0.05 * r))) @ rz(R2.uniform(0, 360) if yaw is None else yaw)
    bmesh.ops.transform(t, matrix=M, verts=t.verts)
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    # chamfered edges: big flat facets with soft rims (the ref's look)
    bmesh.ops.bevel(t, geom=list(t.edges), offset=0.09 * r, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    # moss: copies of the most upward facets, raised a little and shrunk toward their centre
    if moss > 0:
        # ONE connected moss cap: the rock's own upward faces above a height line (leaning to one side), lifted
        # off the surface along the vertex normals, with a thin skirt so its edge reads from the side
        ztop = max(v.co.z for v in t.verts)
        zbot = c.z
        tilt = Vector((R2.uniform(-1, 1), R2.uniform(-1, 1), 0)).normalized() * 0.55
        line = ztop - (ztop - zbot) * moss * 0.45
        m = t.copy()
        m.faces.index_update()
        drop = [f for f in m.faces if not (f.normal.z > 0.25 and f.calc_center_median().z + tilt.dot(f.calc_center_median() - c) > line)]
        bmesh.ops.delete(m, geom=drop, context="FACES")
        loose = [v for v in m.verts if not v.link_faces]
        bmesh.ops.delete(m, geom=loose, context="VERTS")
        if m.faces:
            for v in m.verts:
                v.co += v.normal * 0.035 * max(r, 0.5)
            edge = [e for e in m.edges if e.is_boundary]
            ext = bmesh.ops.extrude_edge_only(m, edges=edge)
            for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
                v.co.z -= 0.07 * max(r, 0.5)
            mm = m.copy()  # light top, darker skirt
            split_merge(k, m, lambda f: "mossLight" if f.normal.z > 0.75 else "moss")
            mm.free()
        else:
            m.free()
    def classify(f):
        if f.normal.z > 0.6:
            return cols[0]
        if f.normal.z < -0.15:
            return cols[2]
        if f.calc_area() < 0.03 * r * r:  # bevel strips: mid tone rims
            return "stoneMid"
        return cols[1] if R2.random() < 0.7 else "stoneMid"
    split_merge(k, t, classify)
    for i in range(pebbles):
        a = R2.uniform(0, 2 * math.pi)
        d = r * R2.uniform(1.05, 1.5)
        s = r * R2.uniform(0.12, 0.22)
        p = hull(chunk_pts(s, n=7, squash=0.68, flat=0.3))
        lo = min(v.co.z for v in p.verts)
        split_merge(k, p, lambda f: cols[0] if f.normal.z > 0.5 else cols[1],
                    Matrix.Translation(c + Vector((math.cos(a) * d, math.sin(a) * d * 0.85, -lo - 0.02))))


def clump(k, c, r, shades=("leafDark", "leaf", "leafLight"), sun=None):
    """One small faceted leaf clump; faces pointing up get the lighter shade (sunlit)."""
    t = bmesh.new()
    bmesh.ops.create_icosphere(t, subdivisions=1, radius=1.0)
    sq = R2.uniform(0.75, 0.9)
    for v in t.verts:
        v.co = Vector((v.co.x * r, v.co.y * r, v.co.z * r * sq)) * (1 + R2.uniform(-0.12, 0.12))
    sun = sun or shades[-1]

    def classify(f):
        if f.normal.z > 0.55:
            return sun
        if f.normal.z > -0.1:
            return shades[1]
        return shades[0]
    split_merge(k, t, classify, Matrix.Translation(Vector(c)) @ rz(R2.uniform(0, 360)))


def crown(k, centres, spread, n, r, shades, sun):
    """Leaf clumps grown around limb tips, dome shaped; lower clumps darker."""
    for i in range(n):
        base = Vector(centres[i % len(centres)])
        a = R2.uniform(0, 2 * math.pi)
        up = R2.uniform(-0.35, 1.0)
        d = spread * math.sqrt(max(0.0, 1 - up * up * 0.6)) * R2.uniform(0.35, 1.0)
        p = base + Vector((math.cos(a) * d, math.sin(a) * d, up * spread * 0.6))
        sz = r * R2.uniform(0.75, 1.15)
        if up < -0.1:
            clump(k, p, sz, (shades[0], shades[0], shades[1]), sun=shades[1])
        else:
            clump(k, p, sz, shades, sun=sun)


def tree2(k, h=2.2, r0=0.22, limbs=3, spread=1.35, clumps=26, cr=0.62, shades=("leafDark", "leaf", "leafLight"),
          sun="leafSun", bark="bark"):
    lean = Vector((R2.uniform(-0.15, 0.15), R2.uniform(-0.15, 0.15), 0))
    split_z = h * 0.62
    fork = Vector((0, 0, split_z)) + lean * 0.6
    # flared trunk: base wider, two segments
    seg(k, bark, (0, 0, -0.1), (0, 0, 0.35), r0 * 1.35, r0 * 1.05, sides=8)
    seg(k, bark, (0, 0, 0.3), fork, r0 * 1.05, r0 * 0.85, sides=8)
    for i in range(5):  # roots
        a = i * 2 * math.pi / 5 + R2.uniform(-0.3, 0.3)
        seg(k, "barkDark" if i % 2 else bark, (0, 0, 0.4), (math.cos(a) * r0 * 3.0, math.sin(a) * r0 * 3.0, -0.05),
            r0 * 0.6, r0 * 0.15, sides=5)
    tips = []
    for i in range(limbs):
        a = i * 2 * math.pi / limbs + R2.uniform(-0.35, 0.35)
        mid = fork + Vector((math.cos(a) * spread * 0.45, math.sin(a) * spread * 0.45, h * 0.22))
        tip = fork + Vector((math.cos(a) * spread * 0.85, math.sin(a) * spread * 0.85, h * 0.42))
        seg(k, bark, fork - Vector((0, 0, 0.1)), mid, r0 * 0.7, r0 * 0.5, sides=6)
        seg(k, bark, mid, tip, r0 * 0.5, r0 * 0.25, sides=6)
        tw = mid + Vector((math.cos(a + 1.2) * 0.5, math.sin(a + 1.2) * 0.5, 0.35))  # twig
        seg(k, bark, mid, tw, r0 * 0.3, r0 * 0.12, sides=5)
        tips += [tip, tw]
    top = fork + Vector((0, 0, h * 0.5))
    seg(k, bark, fork, top, r0 * 0.6, r0 * 0.3, sides=6)
    tips.append(top + Vector((0, 0, 0.2)))
    dome(k, fork + Vector((0, 0, h * 0.62)), spread * 1.05, spread * 0.82, clumps, cr, shades, sun)


def dome(k, c, rx, rz, n, r, shades, sun):
    """Rounded crown: leaf clumps spread evenly over an ellipsoid shell (golden spiral) + fillers inside;
    the underside is flattened and darker, the top catches the sun."""
    c = Vector(c)
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - (i + 0.5) / n * 1.45  # 1 .. -0.45: skip the bottom cap
        rr = math.sqrt(max(0.0, 1 - z * z))
        a = i * ga + R2.uniform(-0.25, 0.25)
        p = c + Vector((math.cos(a) * rr * rx, math.sin(a) * rr * rx, z * rz)) * R2.uniform(0.86, 1.0)
        sz = r * R2.uniform(0.85, 1.15)
        if z < -0.1:
            clump(k, p, sz, (shades[0], shades[0], shades[1]), sun=shades[1])
        else:
            clump(k, p, sz, shades, sun=sun)
    for i in range(max(3, n // 6)):  # fillers so no hole shows through
        clump(k, c + Vector((R2.uniform(-0.4, 0.4) * rx, R2.uniform(-0.4, 0.4) * rx, R2.uniform(-0.1, 0.4) * rz)),
              r * 1.4, shades, sun)


def flower5(k, c, s, col, centre="flowerCenter", normal=Vector((0, 0, 1))):
    """5 petals + centre, lying on a surface."""
    n = Vector(normal).normalized()
    x = n.cross(Vector((0, 0, 1)))
    if x.length < 1e-3:
        x = Vector((1, 0, 0))
    x.normalize()
    y = n.cross(x)
    c = Vector(c)
    for i in range(5):
        a = i * 2 * math.pi / 5
        d = x * math.cos(a) + y * math.sin(a)
        k.prism(col, [(0, 0), (s * 0.5, s * 0.3), (s * 1.05, 0), (s * 0.5, -s * 0.3)], s * 0.12, basisM(d, n.cross(d), n, c))
    k.gem(centre, c + n * s * 0.08, (s * 0.3, s * 0.3, s * 0.2), segs=5, rings=3)


def _ellipsoid(a, b, cc):
    t = bmesh.new()
    bmesh.ops.create_uvsphere(t, u_segments=5, v_segments=3, radius=1.0)
    for v in t.verts:
        v.co = Vector((v.co.x * a, v.co.y * b, v.co.z * cc))
    return t


def bush2(k, r=0.9, flowers=None, n=12, shades=("leafDark", "leaf", "leafLight"), sun="leafSun"):
    """Rounded bush dome (same clump method as the tree crowns), optional flowers on its surface."""
    c = Vector((0, 0, r * 0.62))
    rx, rz = r, r * 0.72
    dome(k, c, rx, rz, n, r * 0.42, shades, sun)
    if flowers:
        ga = math.pi * (3 - math.sqrt(5))
        nf = int(n * 1.3)
        for i in range(nf):
            z = 1 - (i + 0.5) / nf * 1.2
            rr = math.sqrt(max(0.0, 1 - z * z))
            a = i * ga * 1.7 + R2.uniform(-0.3, 0.3)
            nrm = Vector((math.cos(a) * rr / rx, math.sin(a) * rr / rx, z / rz)).normalized()
            p = c + Vector((math.cos(a) * rr * rx, math.sin(a) * rr * rx, z * rz)) * 1.2
            flower5(k, p, r * R2.uniform(0.13, 0.17), flowers[i % len(flowers)], normal=nrm)


def daisies(k, n=7, rad=0.6):
    for i in range(n):
        a, d = R2.uniform(0, 2 * math.pi), rad * math.sqrt(R2.random())
        x, y = math.cos(a) * d, math.sin(a) * d
        h = R2.uniform(0.3, 0.55)
        seg(k, "leaf", (x, y, 0), (x + R2.uniform(-0.05, 0.05), y, h), 0.025, 0.02, sides=4)
        flower5(k, (x, y, h), 0.11, "flowerWhite", normal=Vector((R2.uniform(-0.3, 0.3), R2.uniform(-0.3, 0.3), 1)))
    grass_blades(k, 10, rad, cols=("leafLight", "leaf"))


def lavender(k, n=6, rad=0.4):
    for i in range(n):
        a, d = R2.uniform(0, 2 * math.pi), rad * math.sqrt(R2.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        tip = base + Vector((R2.uniform(-0.12, 0.12), R2.uniform(-0.12, 0.12), R2.uniform(0.7, 1.0)))
        seg(k, "leaf", base, tip, 0.03, 0.02, sides=4)
        for j in range(6):  # bud spike
            f = 0.5 + j * 0.09
            p = base.lerp(tip, f)
            s = 0.09 * (1 - j * 0.1)
            k.gem("lavender" if j % 2 else "lavenderDark", p, (s, s, s * 1.3), segs=5, rings=3)
    grass_blades(k, 12, rad + 0.1, cols=("leafLight", "leaf"))


# ---------------------------------------------------------------- props
PROPS2 = [
    ("RockS", lambda k: rock2(k, 0.45, moss=0.0, pebbles=2)),
    ("RockM", lambda k: rock2(k, 0.8, moss=0.35, pebbles=3)),
    ("RockL", lambda k: rock2(k, 1.3, moss=0.45, pebbles=5)),
    ("MossRockB", lambda k: rock2(k, 1.0, moss=0.65, pebbles=3)),
    ("TreeMeadowA", lambda k: tree2(k, h=1.9, spread=1.35, clumps=30, cr=0.62)),
    ("TreeMeadowB", lambda k: tree2(k, h=2.4, limbs=4, spread=1.65, clumps=40, cr=0.7)),
    ("TreeMeadowC", lambda k: tree2(k, h=1.6, spread=1.1, clumps=24, cr=0.55)),
    ("BushA", lambda k: bush2(k, 0.75, n=14)),
    ("BushB", lambda k: bush2(k, 1.0, n=20)),
    ("BushBlue", lambda k: bush2(k, 0.95, flowers=("flowerBlue",), n=18)),
    ("BushWhite", lambda k: bush2(k, 0.95, flowers=("flowerWhite", "flowerWhite", "flowerBlue"), n=18)),
    ("Daisies", daisies),
    ("Lavender", lavender),
]
OLD_FOR_COMPARE = {"RockS": "RockS", "RockM": "RockM", "RockL": "RockL", "MossRockB": "MossRockB",
                   "TreeMeadowA": "TreeMeadowA", "TreeMeadowB": "TreeMeadowB", "TreeMeadowC": "TreeMeadowC",
                   "BushA": "BushA", "BushB": "BushB"}


def build_v2():
    global coll
    root = bpy.data.collections.get("PropsV2")
    if root:
        for ch in list(root.children):
            for ob in list(ch.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(ch)
    else:
        root = bpy.data.collections.new("PropsV2")
        bpy.context.scene.collection.children.link(root)
    out, tris = {}, {}
    for name, fn in PROPS2:
        coll = bpy.data.collections.new("P2_" + name)
        root.children.link(coll)
        k = Kit(name)
        fn(k)
        n = 0
        for o in k.finish():
            o.data.calc_loop_triangles()
            n += len(o.data.loop_triangles)
        tris[name] = n
        out[name] = coll
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    print("[PROPS_V2]", tris)
    return out


if not globals().get("PROPS_V2_ONLY"):
    v2 = build_v2()
    old = {c.name[3:]: c for c in bpy.data.collections["F1Kit"].children} if bpy.data.collections.get("F1Kit") else {}
    if not old:
        old = build_kit()
    show = reset_collection("PropsV2_Showroom")
    for i, (name, _) in enumerate(PROPS2):
        x = i * 4.5
        e = bpy.data.objects.new("New_" + name, None)
        e.instance_type, e.instance_collection, e.location = "COLLECTION", v2[name], (x, 0, 0)
        show.objects.link(e)
        if name in OLD_FOR_COMPARE and OLD_FOR_COMPARE[name] in old:
            o = bpy.data.objects.new("Old_" + name, None)
            o.instance_type, o.instance_collection, o.location = "COLLECTION", old[OLD_FOR_COMPARE[name]], (x, 6, 0)
            show.objects.link(o)
    bpy.context.view_layer.layer_collection.children["PropsV2"].exclude = True
    if bpy.context.view_layer.layer_collection.children.get("F1Kit"):
        bpy.context.view_layer.layer_collection.children["F1Kit"].exclude = True
