"""Four "living blade" greatsword models to choose from (user 2026-12-08: pick the model BEFORE any move is made).
Each is built as two halves that open into a jaw around an eye. Real character (scene Idle_GsAll, idle frame) holds each one
for scale. Metres, blade +Z, flat faces +-Y, origin = grip centre (same convention as greatsword_lowpoly.py), final size.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_living_models.py", encoding="utf-8").read())
Scene "GS_Models"; render Assets/Blender/GreatswordRework2/models_all.png
"""
import bpy, bmesh, math, os, io, contextlib
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordRework2")
S_M = 2.85

# ------------------------------------------------------------------ the real character holding the current sword (idle)
src = bpy.data.scenes.get("Idle_GsAll")
if not src or not any("_Greatsword_" in o.name for o in src.objects):
    with contextlib.redirect_stdout(io.StringIO()):
        exec(open(os.path.join(SCR, "gs_all_onehand.py"), encoding="utf-8").read(), {"__name__": "__gsm__", "bpy": bpy})
    src = bpy.data.scenes["Idle_GsAll"]
window = bpy.context.window_manager.windows[0]
window.scene = src
src.frame_set(0)
bpy.context.view_layer.update()
CHAR, OLD_SWORD = [], []
for o in src.objects:
    if o.type != "MESH" or not o.name.startswith("GsAl_") or "Ground" in o.name or "Dummy" in o.name or o.hide_render:
        continue
    (OLD_SWORD if "_Greatsword_" in o.name else CHAR).append((o.data, o.matrix_world.copy()))
SWORD_M = OLD_SWORD[0][1]

old = bpy.data.scenes.get("GS_Models")
if old:
    for o in list(old.collection.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    SC = old
else:
    SC = bpy.data.scenes.new("GS_Models")

# ------------------------------------------------------------------ materials
_m = {}


def mat(name, hexc, metal=0.0, rough=0.5, glow=0.0):
    if name in _m:
        return _m[name]
    m = bpy.data.materials.get("GSM_" + name) or bpy.data.materials.new("GSM_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]
    b.inputs["Base Color"].default_value = c
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = glow
    m.diffuse_color = c
    _m[name] = m
    return m


BLACKSTEEL = mat("black", "3a2a38", 0.45, 0.38)
IRONRAW = mat("raw", "565a68", 0.55, 0.45)
EDGE = mat("edge", "d3d7e4", 0.55, 0.28)
IRON = mat("iron", "221c26", 0.5, 0.45)
CRIMSON = mat("crimson", "b01228", 0.2, 0.4)
CORE = mat("core", "b80c22", 0.0, 0.6, 1.1)
EYE = mat("eye", "ff8a3c", 0.0, 0.4, 1.8)
PUPIL = mat("pupil", "120608", 0.0, 0.3)
BONE = mat("bone", "efe3cc", 0.0, 0.55)
LEATHER = mat("leather", "4a2020", 0.0, 0.8)
CLOTH = mat("cloth", "8e1528", 0.0, 0.85)


# ------------------------------------------------------------------ mesh helpers
def mesh(name, verts, faces, mats, face_mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for i, p in enumerate(me.polygons):
        p.use_smooth = False
        if face_mat:
            p.material_index = face_mat[i]
    return me


def inset(pts, d):
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    out = []
    for i in range(n):
        a, p, b = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        d1, d2 = (p - a).normalized(), (b - p).normalized()
        n1, n2 = Vector((-d1.y, d1.x)) * s, Vector((-d2.y, d2.x)) * s
        v = n1 + n2
        v = v.normalized() if v.length > 1e-5 else n1
        k = d / max(0.45, v.dot(n1))
        out.append((p.x + v.x * k, p.y + v.y * k))
    return out


def slab(pts, t, bevel, face, rim, y=0.0, name="slab"):
    """pts = outline in (x, z). Sharp rim at y, flat faces inset by `bevel` at y -+ t."""
    n = len(pts)
    inn = inset(pts, bevel) if bevel else pts
    verts = [(x, y, z) for x, z in pts] + [(x, y - t, z) for x, z in inn] + [(x, y + t, z) for x, z in inn]
    faces, fm = [], []
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
        faces.append([j, i, 2 * n + i, 2 * n + j])
        fm += [1, 1]
    for base in (n, 2 * n):
        tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in inn]])
        for tri in tris:
            faces.append([base + k for k in tri])
            fm.append(0)
    return mesh(name, verts, faces, [face, rim], fm)


def octa(rx, rz, t, material, cx=0.0, cz=0.0, y=0.0, n=8):
    pts = [(cx + math.cos(i / n * math.tau) * rx, cz + math.sin(i / n * math.tau) * rz) for i in range(n)]
    return slab(pts, t, min(rx, rz) * 0.18, material, material, y)


def rod(z0, z1, r0, r1, material, n=8, x=0.0):
    verts, faces = [], []
    for z, r in ((z0, r0), (z1, r1)):
        verts += [(x + math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r, z) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    faces.append(list(range(n))[::-1])
    faces.append([n + i for i in range(n)])
    return mesh("rod", verts, faces, [material])


def spike(base_a, base_b, tip, t, material, y=0.0):
    verts = [(base_a[0], y, base_a[1]), (base_b[0], y, base_b[1]), (tip[0], y, tip[1]),
             ((base_a[0] + base_b[0]) / 2, y - t, (base_a[1] + base_b[1]) / 2), ((base_a[0] + base_b[0]) / 2, y + t, (base_a[1] + base_b[1]) / 2)]
    return mesh("spike", verts, [[0, 3, 2], [3, 1, 2], [0, 2, 4], [4, 2, 1], [0, 4, 3], [3, 4, 1]], [material])


# ------------------------------------------------------------------ shared parts
BASE = 0.42  # blade starts here (grip centre = 0)
BOT = -0.46


def hilt(parts, pommel="claw"):
    parts.append(rod(BOT + 0.05, BASE - 0.1, 0.052, 0.06, LEATHER))
    for z in (BOT + 0.08, -0.14, 0.12, BASE - 0.12):
        parts.append(rod(z - 0.022, z + 0.022, 0.074, 0.074, IRON))
    if pommel == "claw":
        parts.append(octa(0.095, 0.095, 0.07, IRON, cz=BOT - 0.04))
        parts.append(octa(0.045, 0.045, 0.085, CORE, cz=BOT - 0.04))
        for d in (-1, 1):
            parts.append(spike((d * 0.06, BOT - 0.01), (d * 0.03, BOT - 0.11), (d * 0.19, BOT - 0.16), 0.035, BONE))
    else:  # ring
        for i in range(10):
            a, b = i / 10 * math.tau, (i + 1) / 10 * math.tau
            q = [(math.cos(a) * 0.14, BOT - 0.1 + math.sin(a) * 0.14), (math.cos(b) * 0.14, BOT - 0.1 + math.sin(b) * 0.14),
                 (math.cos(b) * 0.085, BOT - 0.1 + math.sin(b) * 0.085), (math.cos(a) * 0.085, BOT - 0.1 + math.sin(a) * 0.085)]
            parts.append(slab(q, 0.035, 0.0, IRON, IRON))


def eye(parts, z, r, awake):
    h = r * (0.95 if awake else 0.36)
    parts.append(octa(r * 1.45, r * 1.25, 0.085, IRON, cz=z))
    parts.append(octa(r, h, 0.105, EYE, cz=z, n=12))
    parts.append(octa(r * (0.2 if awake else 0.14), h * 0.92, 0.118, PUPIL, cz=z, n=10))
    parts.append(spike((-r * 1.4, z + r * 0.75), (r * 1.4, z + r * 0.75), (0, z + h + r * 0.04), 0.11, IRON))


def halves(spec, awake):
    """spec: outer = [(x>0, z)] right edge from base to tip, seam = [(x, z)] from base to tip, teeth = seam indices."""
    out = []
    ang = math.radians(spec["open"]) if awake else 0.0
    for side in (1, -1):
        outer = spec["outer"] if side > 0 else spec.get("outer_l", spec["outer"])
        seam = spec["seam"]
        pts = [(side * x, z) for x, z in outer]
        pts += [(side * 0.008 + x, z) for x, z in reversed(seam)]
        rot = Matrix.Rotation(side * ang, 4, "Y")
        piv = Matrix.Translation((side * 0.05, 0, BASE))
        xf = piv @ rot @ piv.inverted()
        group = [slab(pts, spec["t"], spec["bevel"], spec["face"], EDGE)]
        # blood-red vein along each half
        mid = [((side * max(px for px, pz in outer) * 0.5 + sx) * 0.9, sz) for (sx, sz) in seam[1:-2]
               for px, pz in [(0, 0)]]
        for (x0, z0), (x1, z1) in zip(mid, mid[1:]):
            w = 0.014
            group.append(slab([(x0 - w, z0), (x0 + w, z0), (x1 + w * 0.4, z1), (x1 - w * 0.4, z1)], spec["t"] + 0.006, 0.0, CRIMSON, CRIMSON))
        # fangs: thinner than the blade, so a closed jaw hides them inside the other half
        for k, i in enumerate(spec["teeth"]):
            x, z = seam[i]
            size = spec["fang"] * (1.0 if (k + (side > 0)) % 2 else 0.62)
            zz = z + (0.05 if side > 0 else -0.05)
            group.append(spike((x + side * 0.05, zz - size * 0.42), (x + side * 0.05, zz + size * 0.42),
                               (x - side * size, zz + size * 0.12), spec["t"] * 0.62, BONE))
        for extra in spec.get("extra", lambda s: [])(side):
            group.append(extra)
        for me in group:
            me.transform(xf)
        out += group
    if awake:  # the throat
        top = spec["seam"][-3][1]
        out.append(slab([(-0.045, BASE), (0.045, BASE), (0.13, BASE + (top - BASE) * 0.55), (0.0, top), (-0.13, BASE + (top - BASE) * 0.55)],
                        0.012, 0.0, CORE, CORE))
        for k in range(4):
            z = BASE + (top - BASE) * (0.2 + 0.17 * k)
            span = 0.06 + 0.05 * k
            out.append(slab([(-span - 0.08, z + 0.07), (-0.02, z - 0.01), (span + 0.08, z + 0.09), (0.0, z + 0.03)], 0.016, 0.0, CRIMSON, CRIMSON))
    else:  # a thin red line between the clenched halves
        out.append(slab([(-0.02, BASE + 0.12), (0.02, BASE + 0.12), (0.02, spec["seam"][-3][1]), (-0.02, spec["seam"][-3][1])],
                        spec["t"] * 0.55, 0.0, CORE, CORE))
    return out


def zigzag(z0, z1, n, amp, tip):
    pts = [(0.0, z0)]
    for i in range(1, n):
        pts.append((amp * (1 if i % 2 else -1), z0 + (z1 - z0) * i / n))
    pts += [(0.0, z1), tip]
    return pts


# ================================================================== the four designs
def fang(awake):  # 1: wide fang blade, curved horns
    top = 2.30
    spec = {"t": 0.055, "bevel": 0.065, "face": BLACKSTEEL, "open": 15, "fang": 0.15,
            "outer": [(0.13, BASE), (0.31, BASE + 0.14), (0.27, BASE + 0.34), (0.33, 1.25), (0.32, 1.85), (0.24, 2.22), (0.07, 2.52)],
            "seam": zigzag(BASE, top, 13, 0.05, (0.012, 2.50)), "teeth": list(range(2, 12))}
    p = halves(spec, awake)
    for d in (-1, 1):
        p.append(slab([(d * 0.06, BASE - 0.13), (d * 0.34, BASE - 0.11), (d * 0.52, BASE + 0.08), (d * 0.55, BASE + 0.34), (d * 0.43, BASE + 0.13),
                       (d * 0.28, BASE + 0.05), (d * 0.06, BASE + 0.07)], 0.075, 0.03, IRON, CRIMSON))
    eye(p, BASE - 0.01, 0.12, awake)
    hilt(p)
    return p


def jaw(awake):  # 2: heavy head that gets wider, hooked pincer points
    top = 2.12
    spec = {"t": 0.065, "bevel": 0.06, "face": BLACKSTEEL, "open": 21, "fang": 0.21,
            "outer": [(0.13, BASE), (0.2, BASE + 0.1), (0.23, 1.0), (0.38, 1.55), (0.47, 1.95), (0.45, 2.24), (0.30, 2.47), (0.13, 2.50),
                      (0.12, 2.33)],
            "seam": zigzag(BASE, top, 9, 0.065, (0.02, 2.22)), "teeth": list(range(2, 9))}
    def ridge(side):
        return [spike((side * x, z - 0.1), (side * x, z + 0.07), (side * (x + 0.17), z - 0.17), 0.04, IRON)
                for x, z in ((0.29, 1.3), (0.40, 1.68), (0.45, 2.05))]
    spec["extra"] = ridge
    p = halves(spec, awake)
    for d in (-1, 1):
        p.append(slab([(d * 0.05, BASE - 0.16), (d * 0.40, BASE - 0.14), (d * 0.46, BASE + 0.04), (d * 0.30, BASE + 0.02),
                       (d * 0.05, BASE + 0.08)], 0.09, 0.03, IRON, CRIMSON))
        p.append(spike((d * 0.30, BASE + 0.0), (d * 0.45, BASE + 0.0), (d * 0.38, BASE + 0.25), 0.05, BONE))
    eye(p, BASE - 0.02, 0.15, awake)
    hilt(p)
    return p


def thorn(awake):  # 3: hooked thorns outside, twin points, wing guard
    top = 2.02
    spec = {"t": 0.05, "bevel": 0.055, "face": BLACKSTEEL, "open": 17, "fang": 0.14,
            "outer": [(0.12, BASE), (0.24, BASE + 0.16), (0.22, 0.9), (0.36, 0.98), (0.45, 0.84), (0.43, 1.12), (0.27, 1.24), (0.25, 1.45),
                      (0.40, 1.52), (0.50, 1.38), (0.48, 1.68), (0.30, 1.80), (0.30, 2.12), (0.22, 2.66)],
            "seam": zigzag(BASE, top, 11, 0.045, (0.055, 2.24)), "teeth": list(range(2, 10))}
    p = halves(spec, awake)
    for d in (-1, 1):
        p.append(slab([(d * 0.07, BASE - 0.12), (d * 0.50, BASE + 0.13), (d * 0.62, BASE - 0.06), (d * 0.46, BASE - 0.05),
                       (d * 0.45, BASE - 0.24), (d * 0.31, BASE - 0.11), (d * 0.24, BASE - 0.27), (d * 0.07, BASE - 0.15)],
                      0.045, 0.02, IRON, CRIMSON))
    eye(p, BASE - 0.02, 0.115, awake)
    hilt(p)
    return p


def titan(awake):  # 4: a huge raw slab that wakes up
    top = 2.18
    spec = {"t": 0.065, "bevel": 0.05, "face": IRONRAW, "open": 13, "fang": 0.17,
            "outer": [(0.30, BASE + 0.22), (0.38, BASE + 0.30), (0.38, 2.30), (0.34, 2.44)],
            "outer_l": [(0.30, BASE + 0.22), (0.38, BASE + 0.30), (0.38, 1.98), (0.30, 2.16)],
            "seam": zigzag(BASE + 0.22, top, 9, 0.055, (0.03, 2.50)), "teeth": list(range(2, 9))}
    def rivets(side):
        return [octa(0.032, 0.032, 0.085, IRON, cx=side * 0.27, cz=z) for z in (0.82, 1.12, 1.42, 1.72, 2.02)]
    spec["extra"] = rivets
    p = halves(spec, awake)
    p.append(slab([(-0.13, BASE - 0.06), (0.13, BASE - 0.06), (0.17, BASE + 0.24), (-0.17, BASE + 0.24)], 0.06, 0.02, IRONRAW, EDGE))
    for d in (-1, 1):
        p.append(slab([(d * 0.07, BASE - 0.15), (d * 0.34, BASE - 0.13), (d * 0.36, BASE - 0.03), (d * 0.07, BASE - 0.01)], 0.085, 0.025, IRON, IRON))
    eye(p, BASE + 0.1, 0.13, awake)
    for k in range(4):  # cloth wraps under the eye
        z = BASE - 0.2 - k * 0.07
        p.append(rod(z - 0.028, z + 0.028, 0.085, 0.08, CLOTH))
    p.append(slab([(-0.08, BASE - 0.3), (-0.02, BASE - 0.32), (-0.26, BASE - 0.78), (-0.31, BASE - 0.66)], 0.012, 0.0, CLOTH, CLOTH))
    hilt(p, "ring")
    return p


# ================================================================== layout
def add(me, matrix):
    o = bpy.data.objects.new("gsm", me)
    o.matrix_world = matrix
    SC.collection.objects.link(o)
    return o


def text(body, x, z, size, hexc, name):
    cu = bpy.data.curves.new("gsm_t", "FONT")
    cu.body = body
    cu.size = size
    f = r"C:\Windows\Fonts\tahomabd.ttf"
    if os.path.exists(f):
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    cu.materials.append(mat(name, hexc, 0, 1, 1.0))
    o = bpy.data.objects.new("gsm_t", cu)
    o.location = (x, -2.5, z)
    o.rotation_euler = (math.pi / 2, 0, 0)
    SC.collection.objects.link(o)


ROW = 11.5
ROWS = [("ดาบเดิมในพรีวิว (ไว้เทียบขนาด)", "", None),
        ("แบบ 1  เขี้ยวอสูร", "ใบกว้างปลายแหลม การ์ดเขาโค้ง", fang),
        ("แบบ 2  กรามอสูร", "หัวดาบหนักบานออก ปลายงุ้มเหมือนคีม ฟันใหญ่", jaw),
        ("แบบ 3  หนามคลั่ง", "ขอบมีตะขอหนาม ปลายคู่ การ์ดปีก", thorn),
        ("แบบ 4  แผ่นเหล็กยักษ์", "แท่งเหล็กดิบหนาใหญ่ หลับอยู่จนกว่าจะตื่น", titan)]
for row, (name, sub, build) in enumerate(ROWS):
    z0 = (len(ROWS) - 1 - row) * ROW
    # character in the idle carry, turned a little toward the camera's right
    base = Matrix.Translation((-6.2, 0, z0))
    for me, M in CHAR:
        add(me, base @ M)
    if build:
        held = build(False)
        for me in held:
            me2 = me.copy()
            me2.transform(Matrix.Scale(S_M, 4))
            add(me2, base @ SWORD_M)
        for x, awake in ((1.6, False), (7.6, True)):
            for me in build(awake):
                me2 = me.copy()
                me2.transform(Matrix.Scale(S_M, 4))
                add(me2, Matrix.Translation((x, 0, z0 + (-BOT + 0.28) * S_M)))
        text("ตอนปกติ", 0.4, z0 + 0.05, 0.55, "c9c3d6", "lbl2")
        text("ตอนตื่น (ใช้สกิล)", 5.8, z0 + 0.05, 0.55, "ff8a8a", "lbl3")
    else:
        for me, M in OLD_SWORD:
            add(me, base @ M)
            local = me.copy()
            add(local, Matrix.Translation((1.6, 0, z0 + 1.9 * S_M * 0.72)))
    text(name, -10.6, z0 + 10.1, 0.85, "ffffff", "lbl1")
    if sub:
        text(sub, -10.6, z0 + 9.2, 0.55, "c9c3d6", "lbl2")
    if row:
        bar = slab([(-11.2, -0.03), (11.2, -0.03), (11.2, 0.03), (-11.2, 0.03)], 0.02, 0.0, mat("line", "8e1528", 0, 1, 1.0), mat("line", "8e1528"))
        add(bar, Matrix.Translation((0, 0, z0 + ROW - 0.55)))

HEIGHT = ROW * len(ROWS)


def backdrop():  # flat colour that takes no shadows
    m = bpy.data.materials.get("GSM_flatbg") or bpy.data.materials.new("GSM_flatbg")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.135, 0.12, 0.19, 1)
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


back = mesh("bg", [(-14, 4, -3), (14, 4, -3), (14, 4, HEIGHT + 3), (-14, 4, HEIGHT + 3)], [[0, 1, 2, 3]], [backdrop()])
add(back, Matrix())
cam = bpy.data.cameras.new("gsm_cam")
cam.type = "ORTHO"
cam.ortho_scale = HEIGHT
co = bpy.data.objects.new("gsm_cam", cam)
co.location = (0, -120, HEIGHT / 2 - 0.5)
co.rotation_euler = (math.pi / 2, 0, 0)
SC.collection.objects.link(co)
SC.camera = co
for name, rx, rz, energy in (("key", 50, -35, 3.2), ("fill", 65, 45, 1.2), ("rim", -50, 25, 2.2)):
    li = bpy.data.objects.new("gsm_" + name, bpy.data.lights.new("gsm_" + name, "SUN"))
    li.data.energy = energy
    li.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    SC.collection.objects.link(li)
if not SC.world:
    SC.world = bpy.data.worlds.new("GSM_World")
SC.world.use_nodes = True
bg = next(n for n in SC.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.12, 0.11, 0.16, 1)
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        SC.render.engine = engine
        break
    except TypeError:
        pass
SC.view_settings.view_transform = "Standard"
SC.render.resolution_x = int(1500)
SC.render.resolution_y = int(1500 * HEIGHT / 23.0)
cam.ortho_scale = HEIGHT if SC.render.resolution_y >= SC.render.resolution_x else 23.0
SC.render.resolution_percentage = 100
SC.render.filepath = os.path.join(OUT, "models_all.png")
window.scene = SC
bpy.ops.render.render(write_still=True, scene=SC.name)
print("[GS models] rows", len(ROWS), "objects", len(SC.collection.objects))
