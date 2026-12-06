"""
Aetherspire Online - Berserker GREATSWORD BUFF EMBLEMS (symbol over the head while a buff is up; same standard as the sword & shield / spear
emblems: light only where the buff acts, no wings). EMBER RED family.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/greatsword_buff_emblems.py", encoding="utf-8").read())
Exports Assets/Blender/GreatswordFX/GreatswordBuffEmblems.glb. Authored in STUDS in the Blender XZ plane (thin in Y), emblem ~2.2 tall + 3 frame layers.

Brief:
  Blade_Core / _Detail / _Aura   upright greatsword flanked by two flames        (Blazing Blade: normal hits set the target ablaze)
  Rage_Core / _Detail / _Detail2 big flame with a blood drop + two rising arrows (Bloodfire Rage: damage up, more as HP drops)
  Heart_Core / _Detail / _Detail2 heart with a flame and three embers            (Ember Heart: lifesteal, party buff)
  Frame_Outer / Frame_HalfA / Frame_HalfB  same turning frame layers as the other classes
"""
import bpy, bmesh, math, os

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordFX", "GreatswordBuffEmblems.glb")
COLL = "GsBuffEmblems"

scn = bpy.data.scenes.get(COLL) or bpy.data.scenes.new(COLL)
bpy.context.window.scene = scn
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
            break
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = 1.4
    m.diffuse_color = (*rgb, 1)
    return m


M = mat("EM_Ember", (1.0, 0.32, 0.08))


def finish(name, bm, x):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(M)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def P(x, z, y=0.0):
    return (x, y, z)


def _area(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2


def _inside(p, a, b, c):
    def sg(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1, d2, d3 = sg(p, a, b), sg(p, b, c), sg(p, c, a)
    neg = d1 < 0 or d2 < 0 or d3 < 0
    pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (neg and pos)


def ear_clip(pts):
    """own ear clipping (simple polygons, any winding) -> list of index triples, counter-clockwise"""
    idx = list(range(len(pts)))
    if _area(pts) < 0:
        idx.reverse()
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        n = len(idx)
        for i in range(n):
            i0, i1, i2 = idx[i - 1], idx[i], idx[(i + 1) % n]
            a, b, c = pts[i0], pts[i1], pts[i2]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-9:
                continue
            if any(_inside(pts[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(i)
            break
        else:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def poly(bm, pts, y=0.0):
    """filled polygon in the XZ plane (concave ok)"""
    vs = [bm.verts.new(P(x, z, y)) for x, z in pts]
    for a, b, c in ear_clip(pts):
        try:
            bm.faces.new((vs[a], vs[b], vs[c]))
        except ValueError:
            pass


def thicken(bm, t):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.y -= t


def solid(bm, pts, y0, t):
    """polygon prism from y=y0 to y0 - t (kept as its own closed solid)"""
    n0 = len(bm.faces)
    poly(bm, pts, y0)
    new = [f for f in bm.faces][n0:]
    ext = bmesh.ops.extrude_face_region(bm, geom=new)
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.y -= t


def heater(cx, cz, h):
    W = 0.5 * h / 1.3
    H = 0.65 * h / 1.3
    right = []
    for k in range(0, 11):
        t = k / 10
        x = W if t < 0.35 else W * (1 - ((t - 0.35) / 0.65) ** 2)
        right.append((x, H - t * 2 * H))
    pts = [(-W, H)] + right[:-1] + [(0.0, -H)] + [(-x, z) for x, z in reversed(right[1:-1])]
    # clockwise from the top-left, as seen from -Y
    return [(cx + x, cz + z) for x, z in pts]


def disc(cx, cz, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def heart(cx, cz, h):
    pts = []
    N = 56
    for k in range(N):
        t = 2 * math.pi * k / N
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x, z))
    zs = [p[1] for p in pts]
    xs = [p[0] for p in pts]
    s = h / (max(zs) - min(zs))
    mz = (max(zs) + min(zs)) / 2
    return [(cx + x * s, cz + (z - mz) * s) for x, z in pts]


def chevron(cx, cz, w, th, up=True):
    d = 1 if up else -1
    return [(cx - w, cz - d * w * 0.55), (cx, cz + d * w * 0.1), (cx + w, cz - d * w * 0.55), (cx + w, cz - d * w * 0.55 - th), (cx, cz + d * w * 0.1 - th * 1.2),
            (cx - w, cz - d * w * 0.55 - th)]


def cross(cx, cz, arm, th):
    a, b = arm, th / 2
    return [(cx - b, cz + a), (cx + b, cz + a), (cx + b, cz + b), (cx + a, cz + b), (cx + a, cz - b), (cx + b, cz - b), (cx + b, cz - a), (cx - b, cz - a),
            (cx - b, cz - b), (cx - a, cz - b), (cx - a, cz + b), (cx - b, cz + b)]


def rect(cx, cz, w, h):
    return [(cx - w / 2, cz + h / 2), (cx + w / 2, cz + h / 2), (cx + w / 2, cz - h / 2), (cx - w / 2, cz - h / 2)]


def ring_pts(r0, r1, a0, a1, n=48):
    return [(r1 * math.cos(a0 + (a1 - a0) * k / n), r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)] + \
           [(r0 * math.cos(a1 - (a1 - a0) * k / n), r0 * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]


X = 0.0


def add(name, bm, w=4.5):
    global X
    finish(name, bm, X)
    X += w


def band(bm, r0, r1, a0, a1, y0, t, n=48):
    """true annulus sector made of quads, thickness t"""
    n0 = len(bm.faces)
    prev = None
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        o = bm.verts.new((r1 * math.cos(a), y0, r1 * math.sin(a)))
        i = bm.verts.new((r0 * math.cos(a), y0, r0 * math.sin(a)))
        if prev:
            bm.faces.new((prev[0], o, i, prev[1]))
        prev = (o, i)
    new = list(bm.faces)[n0:]
    ext = bmesh.ops.extrude_face_region(bm, geom=new)
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.y -= t


def arrow_up(cx, cz, w, h, stem=0.28):
    """fat upward arrow: head triangle on a stem"""
    hh = h * 0.5
    return [(cx, cz + h / 2), (cx + w / 2, cz + h / 2 - hh), (cx + stem / 2, cz + h / 2 - hh), (cx + stem / 2, cz - h / 2), (cx - stem / 2, cz - h / 2),
            (cx - stem / 2, cz + h / 2 - hh), (cx - w / 2, cz + h / 2 - hh)]


def star5(cx, cz, ro, ri):
    pts = []
    for k in range(10):
        r = ro if k % 2 == 0 else ri
        a = math.pi / 2 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def bar(cx, cz, length, width, ang):
    c, s_ = math.cos(ang), math.sin(ang)
    hl, hw = length / 2, width / 2
    return [(cx + c * x - s_ * z, cz + s_ * x + c * z) for x, z in ((-hl, hw), (hl, hw), (hl, -hw), (-hl, -hw))]


def flame(cx, cz, h):
    base = [(0, -1.0), (0.5, -0.85), (0.78, -0.4), (0.72, 0.05), (0.45, 0.45), (0.30, 0.25), (0.28, 0.62), (0.0, 1.0), (-0.12, 0.55),
            (-0.30, 0.30), (-0.45, 0.05), (-0.78, -0.25), (-0.6, -0.7), (-0.28, -0.93)]
    s = h / 2.0
    return [(cx + x * s, cz + z * s) for x, z in base]


def drop(cx, cz, h):
    r = h * 0.27
    cy = cz - h / 2 + r
    pts = [(cx, cz + h / 2)]
    n = 24
    for k in range(n + 1):
        th = math.radians(60 - 300 * k / n)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return pts


def sword_up(cx, cz, h):
    s = h / 2.4
    blade = [(0, 1.2), (0.24, 0.85), (0.24, -0.35), (-0.24, -0.35), (-0.24, 0.85)]
    return [(cx + x * s, cz + z * s) for x, z in blade]


def make_core(kind):
    base, det, det2 = bmesh.new(), bmesh.new(), bmesh.new()
    if kind == "Blade":
        # BLAZING BLADE: an upright greatsword (blade + crossguard + grip + pommel) flanked by two flames
        solid(base, sword_up(0, 0.1, 2.3), 0.0, 0.05)
        solid(base, rect(0, -0.43, 1.05, 0.17), 0.0, 0.05)
        solid(base, rect(0, -0.82, 0.15, 0.5), 0.0, 0.05)
        solid(base, disc(0, -1.12, 0.12, 16), 0.0, 0.05)
        solid(det, flame(-1.18, 0.30, 1.05), 0.0, 0.05)
        solid(det, flame(1.18, 0.30, 1.05), 0.0, 0.05)
    elif kind == "Rage":
        # BLOODFIRE RAGE: a big flame, a blood drop in it, two arrows rising beside (damage up, more when hurt)
        solid(base, flame(0, 0, 2.3), 0.0, 0.05)
        solid(det, drop(0, -0.2, 1.15), 0.0, 0.05)
        solid(det2, arrow_up(-1.3, 0.1, 0.42, 0.6, 0.14), 0.0, 0.05)
        solid(det2, arrow_up(1.3, 0.1, 0.42, 0.6, 0.14), 0.0, 0.05)
    else:
        # EMBER HEART: a heart with a flame in it, three embers rising from it (lifesteal)
        solid(base, heart(0, 0, 2.1), 0.0, 0.05)
        solid(det, flame(0, -0.05, 1.05), 0.0, 0.05)
        for ex, ez in ((-1.2, 0.75), (1.2, 0.75), (0.0, 1.45)):
            solid(det2, flame(ex, ez, 0.42), 0.0, 0.05)
    return base, det, det2


for k in ("Blade", "Rage", "Heart"):
    base, det, det2 = make_core(k)
    add(k + "_Core", base)
    add(k + "_Detail", det)
    if len(det2.faces) > 0:
        add(k + "_Detail2", det2)
    else:
        det2.free()
    b2, d2, d3 = make_core(k)
    d2.free()
    d3.free()
    add(k + "_Aura", b2)

# ---------------------------------------------------------------- frame layers
bm = bmesh.new()
band(bm, 1.62, 1.75, 0, 2 * math.pi, 0.0, 0.05, 72)
for k in range(24):
    a = k * 2 * math.pi / 24
    ca, sa = math.cos(a), math.sin(a)
    L = 0.3 if k % 2 == 0 else 0.16
    w = 0.05
    solid(bm, [(ca * 1.78 - sa * w, sa * 1.78 + ca * w), (ca * 1.78 + sa * w, sa * 1.78 - ca * w), (ca * (1.78 + L), sa * (1.78 + L))], 0.0, 0.05)
add("Frame_Outer", bm)

bm = bmesh.new()
band(bm, 1.43, 1.53, math.radians(-90), math.radians(90), 0.0, 0.05, 40)
for a in (math.radians(-90), math.radians(90)):  # arrow ends
    ca, sa = math.cos(a), math.sin(a)
    solid(bm, [(ca * 1.58, sa * 1.58), (ca * 1.38 - 0.12, sa * 1.38), (ca * 1.68 + 0.05, sa * 1.68)], 0.0, 0.05)
add("Frame_HalfA", bm)

bm = bmesh.new()
for i in range(5):
    a0 = math.radians(-75 + i * 30)
    band(bm, 1.24, 1.34, a0, a0 + math.radians(22), 0.0, 0.05, 10)
add("Frame_HalfB", bm)

print("[GS EMBLEMS]", [(o.name, len(o.data.polygons)) for o in coll.objects])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for o in list(bpy.context.view_layer.objects):
    try:
        o.select_set(False)
    except Exception:
        pass
bpy.context.view_layer.update()
for o in coll.objects:
    try:
        o.select_set(True)
    except Exception as e:
        print("select failed", o.name, e)
saved = {o.name: o.location.copy() for o in coll.objects}
for o in coll.objects:
    o.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[GS EMBLEMS] exported", OUT)
