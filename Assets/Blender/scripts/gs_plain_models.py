"""Four NORMAL greatsword models to hold in the hand (user 2026-12-08: the sword in the hand stays a normal sword, the living jaw
only appears over it during skills, like the spear's dragon). Built from gs_living_models.py helpers.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_plain_models.py", encoding="utf-8").read())
Scene "GS_Plain"; render Assets/Blender/GreatswordRework2/models_plain.png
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

old = bpy.data.scenes.get("GS_Plain")
if old:
    for o in list(old.collection.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    SC = old
else:
    SC = bpy.data.scenes.new("GS_Plain")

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


# ------------------------------------------------------------------ shared parts (no eye, no jaw: these are the weapons in the hand)
STEEL = mat("steel", "aeb4c4", 0.6, 0.32)
STEELD = mat("steeld", "6c7184", 0.6, 0.4)
GOLD = mat("gold", "d9a040", 0.75, 0.35)
RUBY = mat("ruby", "c8101c", 0.1, 0.3, 0.5)
BASE = 0.42
BOT = -0.46


def grip(parts, pommel):
    parts.append(rod(BOT + 0.05, BASE - 0.1, 0.052, 0.06, LEATHER))
    for z in (BOT + 0.08, -0.14, 0.12, BASE - 0.12):
        parts.append(rod(z - 0.022, z + 0.022, 0.074, 0.074, GOLD))
    if pommel == "ring":
        for i in range(10):
            a, b = i / 10 * math.tau, (i + 1) / 10 * math.tau
            q = [(math.cos(a) * r, BOT - 0.1 + math.sin(a) * r) for a, r in ((a, 0.15), (b, 0.15), (b, 0.09), (a, 0.09))]
            parts.append(slab(q, 0.038, 0.0, IRON, IRON))
    else:
        parts.append(octa(0.11, 0.1, 0.075, GOLD, cz=BOT - 0.04))
        parts.append(octa(0.045, 0.045, 0.09, RUBY, cz=BOT - 0.04))


def both(pts):  # mirror a right-hand outline (listed bottom -> top) into a full closed outline
    return pts + [(-x, z) for x, z in reversed(pts) if x > 1e-6]


def knight(awake):  # 1: long knightly greatsword with parry lugs
    p = [slab(both([(0.13, BASE), (0.13, 0.84), (0.24, 0.92), (0.25, 2.30), (0.17, 2.55), (0.0, 2.78)]), 0.045, 0.07, STEEL, EDGE)]
    p.append(slab(both([(0.045, 0.9), (0.04, 2.15), (0.0, 2.32)]), 0.052, 0.0, CRIMSON, CRIMSON))
    for d in (-1, 1):
        p.append(spike((d * 0.12, 0.76), (d * 0.12, 0.96), (d * 0.34, 1.0), 0.035, STEELD))
        p.append(slab([(d * 0.05, BASE - 0.1), (d * 0.58, BASE - 0.04), (d * 0.66, BASE + 0.1), (d * 0.55, BASE + 0.07),
                       (d * 0.05, BASE + 0.07)], 0.06, 0.022, IRON, GOLD))
    p.append(octa(0.11, 0.12, 0.085, GOLD, cz=BASE - 0.02))
    p.append(octa(0.055, 0.065, 0.1, RUBY, cz=BASE - 0.02))
    p.append(rod(BASE + 0.05, 0.82, 0.075, 0.07, LEATHER))
    grip(p, "gem")
    return p


def slabsword(awake):  # 2: a huge thick slab, chisel point
    outline = [(-0.30, BASE + 0.1), (-0.22, BASE), (0.22, BASE), (0.30, BASE + 0.1), (0.33, 2.40), (0.20, 2.62), (-0.33, 2.22)]
    p = [slab(outline, 0.065, 0.075, IRONRAW, EDGE)]
    p.append(slab([(-0.1, BASE + 0.12), (0.1, BASE + 0.12), (0.06, 2.0), (-0.06, 1.9)], 0.071, 0.0, STEELD, STEELD))
    for z in (0.62, 0.88):
        for d in (-1, 1):
            p.append(octa(0.034, 0.034, 0.086, IRON, cx=d * 0.19, cz=z))
    for d in (-1, 1):
        p.append(slab([(d * 0.05, BASE - 0.14), (d * 0.36, BASE - 0.11), (d * 0.36, BASE + 0.01), (d * 0.05, BASE + 0.01)], 0.09, 0.025, IRON, STEELD))
    for k in range(4):
        z = BASE - 0.19 - k * 0.07
        p.append(rod(z - 0.028, z + 0.028, 0.085, 0.08, CLOTH))
    p.append(slab([(-0.08, BASE - 0.3), (-0.02, BASE - 0.32), (-0.26, BASE - 0.78), (-0.31, BASE - 0.66)], 0.012, 0.0, CLOTH, CLOTH))
    grip(p, "ring")
    return p


def cleaver(awake):  # 3: heavy head that widens toward the tip
    outline = [(-0.14, BASE), (0.14, BASE), (0.15, 0.95), (0.24, 1.55), (0.42, 2.12), (0.40, 2.30), (0.02, 2.70), (-0.18, 2.50),
               (-0.30, 2.05), (-0.20, 1.95), (-0.28, 1.80), (-0.19, 1.45), (-0.15, 0.95)]
    p = [slab(outline, 0.058, 0.075, STEEL, EDGE)]
    p.append(slab([(-0.05, 0.6), (0.05, 0.6), (0.2, 2.1), (0.05, 2.3), (-0.1, 2.0)], 0.064, 0.0, STEELD, STEELD))
    for z in (1.2, 1.5, 1.8):
        p.append(octa(0.045, 0.07, 0.072, RUBY, cx=(z - 1.2) * 0.14, cz=z, n=4))
    for d in (-1, 1):
        p.append(slab([(d * 0.05, BASE - 0.13), (d * 0.42, BASE - 0.02), (d * 0.46, BASE + 0.22), (d * 0.34, BASE + 0.08),
                       (d * 0.05, BASE + 0.07)], 0.07, 0.025, IRON, GOLD))
    p.append(octa(0.12, 0.12, 0.09, GOLD, cz=BASE - 0.03))
    p.append(octa(0.06, 0.06, 0.105, RUBY, cz=BASE - 0.03))
    grip(p, "gem")
    return p


def flame(awake):  # 4: the current Ember greatsword identity, much broader
    right = [(0.18, BASE), (0.22, BASE + 0.12), (0.36, BASE + 0.34), (0.22, BASE + 0.48), (0.28, BASE + 0.66), (0.29, 1.95), (0.34, 2.18),
             (0.20, 2.30), (0.14, 2.52), (0.0, 2.76)]
    p = [slab(both(right), 0.055, 0.075, STEEL, EDGE)]
    p.append(slab(both([(0.07, BASE + 0.1), (0.1, 1.0), (0.05, 1.25), (0.085, 1.55), (0.035, 1.8), (0.06, 2.1), (0.0, 2.35)]),
                  0.062, 0.0, CORE, CORE))
    for d in (-1, 1):
        p.append(slab([(d * 0.05, BASE - 0.12), (d * 0.40, BASE - 0.10), (d * 0.58, BASE + 0.05), (d * 0.60, BASE + 0.32),
                       (d * 0.47, BASE + 0.12), (d * 0.30, BASE + 0.04), (d * 0.05, BASE + 0.08)], 0.075, 0.028, IRON, GOLD))
    p.append(octa(0.13, 0.14, 0.095, GOLD, cz=BASE - 0.02))
    p.append(octa(0.07, 0.085, 0.11, RUBY, cz=BASE - 0.02))
    grip(p, "gem")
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
        ("แบบ 1  ดาบอัศวินยาว", "ใบยาวตรง มีเดือยกันดาบ การ์ดกว้าง", knight),
        ("แบบ 2  แผ่นเหล็กยักษ์", "ใบหนากว้างปลายสิ่ว ด้ามพันผ้า", slabsword),
        ("แบบ 3  มีดสับยักษ์", "หัวหนักบานออกตอนปลาย", cleaver),
        ("แบบ 4  เปลวเพลิง (ต่อยอดดาบเดิม)", "ทรงเดิมของเรา แต่กว้างและหนาขึ้นมาก", flame)]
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
        for x, turn in ((1.8, 0), (7.4, 55)):
            for me in build(False):
                me2 = me.copy()
                me2.transform(Matrix.Scale(S_M, 4))
                add(me2, Matrix.Translation((x, 0, z0 + (-BOT + 0.28) * S_M)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))
        text("ด้านหน้า", 0.6, z0 + 0.05, 0.55, "c9c3d6", "lbl2")
        text("มุมเอียง (ความหนา)", 5.4, z0 + 0.05, 0.55, "c9c3d6", "lbl2")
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
SC.render.filepath = os.path.join(OUT, "models_plain.png")
window.scene = SC
bpy.ops.render.render(write_still=True, scene=SC.name)
print("[GS plain] rows", len(ROWS), "objects", len(SC.collection.objects))
