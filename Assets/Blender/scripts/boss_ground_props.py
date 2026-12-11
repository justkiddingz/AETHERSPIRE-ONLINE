"""Boss ground props (user 2026-12-11): "why do the floor spikes of every boss look the same, only recoloured?
make them really different". One erupting prop per boss, each in its own shape language, authored in STUDS
(Z up, base on z = 0, about 6 studs tall; the game scales it per spawn):

  GP4_*  Floor 4 MOON QUEEN  - FROST CRYSTAL CLUSTER: one tall hex prism with a slanted tip + 3 smaller leaning
         prisms, moon-white neon tips, navy rubble at the foot (ice / moon).
  GP3_*  Floor 3 SPHINX      - SUN OBELISK: square tapered obelisk, gold pyramidion cap, gold glyph bands,
         broken sandstone slabs at the foot (desert temple / sun).
  GP2_*  Floor 2 MIST QUEEN  - GLASS LOTUS BUD: five curved pointed petals wrapping into a spire round a pink
         glowing heart, three open petals + dark sepals at the foot (mist / lotus).
  Debris: GP3_Brick (sandstone block) for the sphinx; moon uses ice shards, the queen glass petals (kits).

One object per colour so the game can tint (Roblox gets each as a MeshPart):
  GP4_Ice GP4_Tip GP4_Rubble | GP3_Stone GP3_Gold GP3_Slab | GP2_Petal GP2_Heart GP2_Sepal | GP3_Brick
Run: exec(open(path).read(), g); g["build"](); g["export"]()
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in globals()
                    else r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender", "BossGroundProps")
COLL = "BossGroundProps"


def coll():
    c = bpy.data.collections.get(COLL)
    if not c:
        c = bpy.data.collections.new(COLL)
        bpy.context.scene.collection.children.link(c)
    return c


def mat(name, rgb, emit=0.0, alpha=1.0, rough=0.4, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m


def new_obj(name, bm, m, x_off):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(m)
    ob.location = (x_off, 0, 0)
    coll().objects.link(ob)
    return ob


def prism(bm, n, r, h, tip, mtx, slant=0.0, r_top=None):
    """n-gon prism (radius r, height h) with a pointed tip of height `tip`; slant tilts the tip point sideways."""
    r_top = r if r_top is None else r_top
    bot, top = [], []
    for i in range(n):
        a = math.tau * i / n
        bot.append(bm.verts.new(mtx @ Vector((math.cos(a) * r, math.sin(a) * r, 0))))
        top.append(bm.verts.new(mtx @ Vector((math.cos(a) * r_top, math.sin(a) * r_top, h))))
    apex = bm.verts.new(mtx @ Vector((slant * r_top, 0, h + tip)))
    bm.faces.new(list(reversed(bot)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
        bm.faces.new((top[i], top[j], apex))
    return apex


def box(bm, sx, sy, sz, mtx):
    v = [bm.verts.new(mtx @ Vector((x * sx / 2, y * sy / 2, z * sz))) for z in (0, 1) for y in (-1, 1) for x in (-1, 1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f])


def rot(x=0, y=0, z=0):
    return Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")


def T(x, y, z):
    return Matrix.Translation((x, y, z))


# ---------- Floor 4: frost crystal cluster
def build_moon(x0):
    ice = mat("GP_Ice", (0.62, 0.82, 1.0), rough=0.15)
    tipm = mat("GP_MoonTip", (0.9, 0.96, 1.0), emit=4)
    rub = mat("GP_MoonRubble", (0.10, 0.14, 0.30), rough=0.8)
    b, bt = bmesh.new(), bmesh.new()
    # (radius, height, tip, lean x, lean y, yaw, offset)
    spec = [(1.0, 4.4, 1.6, 0, 0, 0, (0, 0)), (0.62, 2.6, 1.0, 22, 0, 40, (0.9, 0.3)),
            (0.55, 2.0, 0.9, -18, 10, 100, (-0.8, 0.5)), (0.48, 1.5, 0.8, 8, -24, 200, (0.1, -0.95))]
    for r, h, tp, lx, ly, yaw, (ox, oy) in spec:
        m = T(ox, oy, -0.3) @ rot(lx, ly, yaw)
        prism(b, 6, r, h, tp, m, slant=0.45, r_top=r * 0.92)
        # the neon tip = a thin hex cap following the slanted point
        prism(bt, 6, r * 0.93 * 0.55, 0.01, tp * 0.45, m @ T(0.45 * r * 0.92 * 0.45, 0, h + tp * 0.55), slant=0.6)
    new_obj("GP4_Ice", b, ice, x0)
    new_obj("GP4_Tip", bt, tipm, x0)
    br = bmesh.new()
    for i in range(7):
        a = math.tau * i / 7 + 0.3
        box(br, 0.7, 0.5, 0.35, T(math.cos(a) * 1.5, math.sin(a) * 1.5, -0.05) @ rot(0, 0, i * 37) @ rot(12, -8, 0))
    new_obj("GP4_Rubble", br, rub, x0)


# ---------- Floor 3: sun obelisk
def build_sun(x0):
    stone = mat("GP_Sandstone", (0.78, 0.62, 0.40), rough=0.75)
    gold = mat("GP_SunGold", (1.0, 0.62, 0.08), emit=1.5, metal=0.3, rough=0.3)
    slab = mat("GP_Slab", (0.45, 0.32, 0.20), rough=0.9)
    b, bg = bmesh.new(), bmesh.new()
    m = rot(6, -4, 18)
    H, w0, w1 = 4.8, 1.4, 0.85
    prism(b, 4, w0 * 0.707, H, 0.0, m @ rot(0, 0, 45), r_top=w1 * 0.707)
    # pyramidion cap (gold)
    prism(bg, 4, w1 * 0.72, 0.05, 1.1, m @ T(0, 0, H) @ rot(0, 0, 45))
    # glyph bands: thin gold strips sitting proud on all four faces at two heights
    for hz in (1.3, 3.0):
        wz = w0 + (w1 - w0) * hz / H
        for f in range(4):
            fm = m @ rot(0, 0, 90 * f) @ T(0, wz / 2 + 0.02, hz)
            box(bg, wz * 0.82, 0.06, 0.16, fm)
            # three small sun glyph ticks under the band
            for k in (-1, 0, 1):
                box(bg, 0.1, 0.06, 0.32, fm @ T(k * wz * 0.25, 0, -0.42))
    new_obj("GP3_Stone", b, stone, x0)
    new_obj("GP3_Gold", bg, gold, x0)
    bs = bmesh.new()
    for i in range(5):
        a = math.tau * i / 5 + 0.5
        box(bs, 1.3, 0.9, 0.3, T(math.cos(a) * 1.35, math.sin(a) * 1.35, -0.08) @ rot(0, 0, math.degrees(a) + 10) @ rot(-14, 6, 0))
    new_obj("GP3_Slab", bs, slab, x0)
    bk = bmesh.new()
    box(bk, 1.0, 0.7, 0.55, T(0, 0, -0.275))
    new_obj("GP3_Brick", bk, stone, x0 + 3.2)


# ---------- Floor 2: glass lotus bud
def petal_mesh(bm, length, width, curl, mtx, thick=0.12, n=7):
    """a pointed curved petal: cross-section a shallow V, bending inward (curl) toward the top."""
    rows = []
    for i in range(n + 1):
        t = i / n
        w = width * math.sin(math.pi * min(1, t * 1.15)) ** 0.8 * (1 - t) ** 0.25 if t < 1 else 0
        z = length * t
        y = -curl * t * t * length          # bends toward the centre (-Y)
        cup = w * 0.35
        row = [mtx @ Vector((-w / 2, y + cup, z)), mtx @ Vector((0, y, z)), mtx @ Vector((w / 2, y + cup, z))]
        back = [p + (mtx.to_3x3() @ Vector((0, thick, 0))) for p in row]
        rows.append([bm.verts.new(p) for p in row] + [bm.verts.new(p) for p in back])
    for i in range(n):
        a, c = rows[i], rows[i + 1]
        for k in range(2):
            bm.faces.new((a[k], a[k + 1], c[k + 1], c[k]))
            bm.faces.new((a[3 + k + 1], a[3 + k], c[3 + k], c[3 + k + 1]))
        bm.faces.new((a[0], c[0], c[3], a[3]))
        bm.faces.new((a[2], a[5], c[5], c[2]))


def build_lotus(x0):
    pet = mat("GP_LotusGlass", (0.62, 0.92, 0.85), rough=0.12)
    heart = mat("GP_LotusHeart", (1.0, 0.45, 0.70), emit=4)
    sep = mat("GP_Sepal", (0.12, 0.32, 0.30), rough=0.6)
    b, bh, bs = bmesh.new(), bmesh.new(), bmesh.new()
    for i in range(5):  # the wrapping spire
        a = 360 * i / 5
        petal_mesh(b, 5.2, 2.4, 0.16, rot(0, 0, a) @ T(0, 0.75, 0) @ rot(-6, 0, 0))
    for i in range(3):  # open petals at the foot
        a = 360 * i / 3 + 30
        petal_mesh(b, 2.0, 1.3, -0.2, rot(0, 0, a) @ T(0, 0.9, 0) @ rot(-62, 0, 0), n=5)
    prism(bh, 6, 0.42, 2.8, 1.2, T(0, 0, 0.2))  # glowing heart inside the bud
    for i in range(5):  # dark sepals between the open petals
        a = 360 * i / 5 + 36
        petal_mesh(bs, 1.4, 0.7, -0.3, rot(0, 0, a) @ T(0, 0.6, 0) @ rot(-72, 0, 0), thick=0.1, n=4)
    new_obj("GP2_Petal", b, pet, x0)
    new_obj("GP2_Heart", bh, heart, x0)
    new_obj("GP2_Sepal", bs, sep, x0)


def build():
    c = bpy.data.collections.get(COLL)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    build_lotus(-7)
    build_sun(0)
    build_moon(7)
    print("built", [o.name for o in coll().objects])


def export():
    os.makedirs(os.path.join(ROOT, "Export"), exist_ok=True)
    path = os.path.join(ROOT, "Export", "BossGroundProps.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in coll().objects:
        o.select_set(True)
    saved = {o.name: o.location.copy() for o in coll().objects}
    for o in coll().objects:  # export every prop at the origin (its pivot = ground centre)
        o.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_yup=True)
    for o in coll().objects:
        o.location = saved[o.name]
    print("exported", path)
