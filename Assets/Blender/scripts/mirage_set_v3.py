"""
Mirage Ruins v3 - the REST of the set (user 2026-12-06: "good, do the other sets too, keep performance in mind, line them up so I can look, not in the game yet").
Same style as the new Ziggurat / seated Sun King (mirage_pyramid_colossus.py): brick-built, lean bricks (no hidden faces), one glow bar instead of glyph bands.
Props: PylonGate, ColumnRow, ColumnsBroken, ObeliskTall, SunStele, FriezeWall, ColossusHead (fallen), Brazier.
Adds them to scene "MirageRuins3" (collections DK3_<Name>, handle G3_<Name>) in a row to the right of the pyramid + the seated king; prints triangle counts.
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/mirage_set_v3.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

_src = open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\mirage_pyramid_colossus.py", encoding="utf-8").read()
exec(_src.rsplit("\nbuild3()", 1)[0], globals())


def wall_brick(acc, rng, col, c, size, rotz=0.0, gap=0.04, jit=0.01):
    """brick with all four sides + top (only the bottom is dropped): for free-standing walls that are seen from both sides"""
    s = (max(size[0] - gap, 0.05) + rng.uniform(-jit, jit), max(size[1], 0.05), max(size[2] - gap * 0.6, 0.05))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= s[0]
        v.co.y *= s[1]
        v.co.z *= s[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rotz, 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    acc.acc.setdefault(col, bmesh.new()).from_mesh(me)
    bpy.data.meshes.remove(me)


def brick_ring(acc, rng, cx, cy, hw, hd, z, h, shell, cols, bw=1.6):
    """one course of bricks round a rectangle (outer half sizes hw x hd); inner faces are left out (they sit against the core)"""
    for side in range(4):
        ang = side * math.pi / 2
        if side in (0, 2):
            half, depth = hw, hd
        else:
            half, depth = hd - shell, hw
        n = max(int(2 * half / bw), 1)
        bl = 2 * half / n
        for k in range(n):
            cu = -half + (k + 0.5) * bl
            p = Matrix.Rotation(ang, 3, "Z") @ Vector((cu, -(depth - shell / 2), z + h / 2))
            brick(acc, rng, rng.choice(cols), (cx + p.x, cy + p.y, p.z), (bl, shell, h), rotz=ang)


def tower(acc, rng, cx, cy, hw, hd, H, taper, row_h=0.9, shell=0.8, cols=("lime", "limeLight", "lime", "limeShade")):
    rows = max(int(H / row_h), 1)
    rh = H / rows
    for i in range(rows):
        t = i / rows
        f = 1 - (1 - taper) * t
        brick_ring(acc, rng, cx, cy, hw * f, hd * f, i * rh, rh, shell, cols)
    f1 = 1 - (1 - taper)
    bx(acc, "limeShade", (cx, cy, H / 2), (2 * (hw - shell) + 0.1, 2 * (hd - shell) + 0.1, H), taper=max((hw * f1 - shell) / (hw - shell), 0.3))


def pylon_gate3(acc, rng):
    for sx in (-1, 1):
        x = sx * 7.4
        bx(acc, "limeDeep", (x, 0, 0.2), (5.6, 4.4, 0.4))
        tower(acc, rng, x, 0, 2.3, 1.8, 9.6, 0.86)
        for side in (-1, 1):                         # glyph columns + turquoise band on both faces
            for k in range(4):
                glyph_band(acc, x, side * 1.66, 2.0 + k * 1.7, 2.2, side)
            bx(acc, "turq", (x, side * 1.62, 8.5), (3.4, 0.07, 0.18))
        bx(acc, "gold", (x, 0, 9.8), (5.0, 4.0, 0.4), taper=1.0)
        bx(acc, "limeDeep", (x, 0, 10.1), (3.6, 2.8, 0.3))
        bx(acc, "gold", (x, 0, 10.5), (1.0, 1.0, 0.5))
        glow_orb(acc, "flame", Vector((x, 0, 11.0)), 0.42)
    # lintel over the passage: 2 brick courses, front + back, with inlay and a sun disc on each face
    for side in (-1, 1):
        for c in range(2):
            n = 6
            for k in range(n):
                brick(acc, rng, rng.choice(("lime", "limeLight")), (-5.0 + (k + 0.5) * 10.0 / n, side * 1.2, 7.6 + c * 0.8 + 0.4), (10.0 / n, 0.7, 0.8), rotz=(0 if side < 0 else math.pi))
        bx(acc, "lapis", (0, side * 1.58, 8.0), (9.0, 0.07, 0.3))
        bx(acc, "gold", (0, side * 1.6, 8.6), (9.0, 0.06, 0.1))
        tmp = Acc("tmp")
        sun_disc(tmp, (0, -1.7, 10.3), 1.7)
        if side > 0:
            rot_copy(tmp, acc, math.pi)
        else:
            rot_copy(tmp, acc, 0)
    bx(acc, "limeShade", (0, 0, 8.4), (10.0, 1.9, 1.6))       # lintel core
    for k in range(5):
        bx(acc, rng.choice(("lime", "limeShade")), (rng.uniform(-3, 3), rng.uniform(-4.2, -3), 0.2), (rng.uniform(0.7, 1.3), rng.uniform(0.5, 0.8), 0.4), rotz=rng.uniform(0, 3))


def papyrus_column(acc, rng, x, y, H, broken=False):
    bx(acc, "limeDeep", (x, y, 0.2), (2.0, 2.0, 0.4))
    bx(acc, "limeShade", (x, y, 0.55), (1.6, 1.6, 0.3))
    top = H * (0.62 if broken else 1.0)
    layered_at(acc, rng, [(0.7, 0.58), (top * 0.35, 0.54), (top * 0.7, 0.5), (top * 0.9, 0.5)], ("lime", "limeLight"), (x, y), segs=8, jit=0.0)
    for zz in (top * 0.3, top * 0.62):                         # drum rings
        bx(acc, "limeShade", (x, y, zz), (1.28, 1.28, 0.12), rotz=0.4)
    if not broken:
        cap = lathe(acc, "limeLight", [(0.48, top * 0.9), (0.62, top * 0.93), (0.95, top * 0.98), (1.05, top * 1.05), (0.85, top * 1.1), (0.0, top * 1.1)], segs=8)
        bmesh.ops.translate(cap, vec=(x, y, 0), verts=cap.verts)
        acc.add("limeLight", cap)
        bx(acc, "turq", (x, y - 0.52, top * 0.82), (0.7, 0.04, 0.14))
        bx(acc, "gold", (x, y - 0.52, top * 0.72), (0.7, 0.04, 0.1))
    else:
        for k in range(4):   # jagged top
            bx(acc, "limeLight", (x + (k - 1.5) * 0.28, y + (k % 2) * 0.2 - 0.1, top + 0.15 + (k % 3) * 0.12), (0.3, 0.4, 0.3 + (k % 3) * 0.2), rotz=k)


def column_row3(acc, rng):
    H = 6.0
    xs = (-6.6, -2.2, 2.2, 6.6)
    for i, x in enumerate(xs):
        papyrus_column(acc, rng, x, 0, H, broken=(i == 3))
    # architrave: brick beams over two spans, one span fallen
    for span, x0 in ((0, -4.4), (1, 0.0)):
        for c in range(2):
            for k in range(3):
                brick(acc, rng, rng.choice(("lime", "limeLight")), (x0 - 1.5 + (k + 0.5) * 1.0 * 3 / 3 * 1.0, 0, H * 1.12 + 0.2 + c * 0.45), (1.5, 1.5, 0.45), rotz=0)
        bx(acc, "lapis", (x0, -0.77, H * 1.12 + 0.25), (4.0, 0.05, 0.22))
        glyph_band(acc, x0, -0.78, H * 1.12 + 0.62, 2.0, -1)
    for k in range(5):  # fallen beam blocks
        wall_brick(acc, rng, rng.choice(("limeShade", "lime")), (5.4 + rng.uniform(-1.2, 1.2), -2.4 + rng.uniform(-0.8, 0.8), 0.3), (rng.uniform(1.2, 2.0), 0.9, 0.6), rotz=rng.uniform(0, 3))
    for k in range(3):
        bm = lathe(acc, "limeShade", [(0.0, 0.0), (0.5, 0.0), (0.5, 0.9), (0.0, 0.9)], segs=8)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=bm.verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(7.6 + rng.uniform(-0.8, 1.2), rng.uniform(-3.2, -1.6), 0.5), verts=bm.verts)
        acc.add("limeShade", bm)


def columns_broken3(acc, rng):
    for i, (x, y, h) in enumerate(((-3, 0, 3.4), (0, 1.3, 1.7), (3.0, -0.5, 4.6))):
        papyrus_column(acc, rng, x, y, h / 0.62 if h > 3 else h, broken=True)
    for k in range(3):  # fallen drums
        bm = lathe(acc, "limeShade", [(0.0, 0.0), (0.52, 0.0), (0.52, 1.0), (0.0, 1.0)], segs=8)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=bm.verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(rng.uniform(-3, 3), rng.uniform(-3.8, -1.8), 0.52), verts=bm.verts)
        acc.add("limeShade", bm)
    for k in range(5):
        wall_brick(acc, rng, rng.choice(("lime", "limeLight", "limeShade")), (rng.uniform(-4, 4), rng.uniform(-4, 3), 0.18), (rng.uniform(0.6, 1.1), rng.uniform(0.4, 0.7), 0.36), rotz=rng.uniform(0, 3))


def obelisk3(acc, rng):
    H, w = 8.0, 1.0
    for k, (s, h, col) in enumerate(((3.0, 0.4, "limeDeep"), (2.5, 0.4, "limeShade"), (2.1, 0.4, "lime"))):
        bx(acc, col, (0, 0, 0.2 + k * 0.4), (s, s, h))
    z = 1.2
    sections = ((1.0, 0.36), (1.0, 0.3), (1.0, 0.24), (1.0, 0.22))
    sec_h = (H - 0.4) / len(sections)
    w0 = 0.95
    for i in range(len(sections)):
        wb = w0 * (1 - 0.14 * i / len(sections))
        wt = w0 * (1 - 0.14 * (i + 1) / len(sections))
        bx(acc, ("lime", "limeLight")[i % 2], (0, 0, z + sec_h / 2), (wb * 2, wb * 2, sec_h), taper=wt / wb)
        bx(acc, "limeShade", (0, 0, z + 0.04), (wb * 2.12, wb * 2.12, 0.1))   # joint rings
        z += sec_h
    tip = bmesh.new()
    bmesh.ops.create_cone(tip, cap_ends=True, segments=4, radius1=w0 * 0.78, radius2=0.04, depth=1.1)
    bmesh.ops.rotate(tip, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 4, 3, "Z"), verts=tip.verts)
    bmesh.ops.translate(tip, vec=(0, 0, z + 0.55), verts=tip.verts)
    acc.add("gold", tip)
    glow_orb(acc, "goldGlow", Vector((0, 0, z + 1.35)), 0.2)
    for side in range(4):  # glyph bars + inlay on all four faces
        tmp = Acc("tmp")
        for k in range(6):
            glyph_band(tmp, 0, -0.9 + 0.1 * k * 0.15, 1.9 + k * 0.95, 0.7 - k * 0.04, -1)
        bx(tmp, "turq", (0, -0.9, 1.5), (1.2, 0.05, 0.14))
        bx(tmp, "gold", (0, -0.86, 1.28), (1.4, 0.05, 0.08))
        rot_copy(tmp, acc, side * math.pi / 2)
    for k in range(4):
        wall_brick(acc, rng, rng.choice(("lime", "limeShade")), (rng.uniform(1.8, 2.6) * rng.choice((-1, 1)), rng.uniform(-1.6, 1.6), 0.17), (0.7, 0.5, 0.34), rotz=rng.uniform(0, 3))


def sun_stele3(acc, rng):
    for k, (w, d, col) in enumerate(((2.4, 1.5, "limeDeep"), (2.0, 1.2, "limeShade"))):
        bx(acc, col, (0, 0, 0.18 + k * 0.36), (w, d, 0.36))
    for c in range(5):   # slab as bricks, top row rounded off by smaller bricks
        n = 3 if c < 4 else 2
        for k in range(n):
            wall_brick(acc, rng, ("lime", "limeLight")[(c + k) % 2], (-0.55 + (k + 0.5) * 1.1 / n + (0 if n == 3 else 0.0), 0, 0.72 + c * 0.55 + 0.27), (1.1 / n, 0.7, 0.55))
    bx(acc, "limeLight", (0, 0, 3.55), (1.0, 0.75, 0.3), taper=0.8)
    for side in (-1, 1):
        tmp = Acc("tmp")
        sun_disc(tmp, (0, -0.42, 2.5), 0.5)
        bx(tmp, "turq", (0, -0.36, 1.2), (1.0, 0.05, 0.12))
        bx(tmp, "gold", (0, -0.36, 1.0), (1.0, 0.05, 0.08))
        glyph_band(tmp, 0, -0.37, 1.6, 0.8, -1)
        rot_copy(tmp, acc, 0 if side < 0 else math.pi)
    for k in range(3):
        wall_brick(acc, rng, "lime", (rng.uniform(-1.5, 1.5), rng.uniform(-1.2, -0.8), 0.15), (0.6, 0.4, 0.3), rotz=rng.uniform(0, 3))


def frieze_wall3(acc, rng, L=8.0, H=3.4):
    n = int(L / 0.9)
    for k in range(n):
        h = H * (0.5 + 0.5 * abs(math.sin(k * 1.9 + 0.5)))
        rows = max(2, int(h / 0.6))
        for j in range(rows):
            wall_brick(acc, rng, ("lime", "limeLight", "limeShade")[(k + j) % 3], (-L / 2 + 0.45 + k * 0.9 + (0.0 if j % 2 else 0.12), 0, 0.3 + j * 0.6), (0.9, 0.9, 0.6), rotz=rng.uniform(-0.02, 0.02))
    for side in (-1, 1):
        bx(acc, "lapis", (0, side * 0.47, 1.45), (L * 0.78, 0.05, 0.22))
        bx(acc, "turq", (0, side * 0.47, 1.05), (L * 0.78, 0.05, 0.14))
        for k in range(4):
            glyph_band(acc, -2.6 + k * 1.75, side * 0.47, 2.0, 0.8, side)
    for k in range(5):
        wall_brick(acc, rng, rng.choice(("lime", "limeShade")), (rng.uniform(-L / 2, L / 2), rng.uniform(-1.5, -0.9) if k % 2 else rng.uniform(0.9, 1.5), 0.17), (0.7, 0.5, 0.34), rotz=rng.uniform(0, 3))


def king_head(acc, hz, rz=0.0):
    """the Sun King's head (same design as the seated statue), built about the origin and turned about Z by rz"""
    tmp = Acc("tmp")
    bx(tmp, "limeLight", (0, -0.1, hz), (2.1, 2.2, 2.3), taper=0.93)
    bx(tmp, "limeShade", (0, -1.2, hz + 0.45), (1.9, 0.3, 0.26))
    for sx in (-1, 1):
        bx(tmp, "socket", (sx * 0.58, -1.17, hz + 0.18), (0.62, 0.12, 0.28))
        bx(tmp, "lapis", (sx * 0.58, -1.2, hz + 0.18), (0.4, 0.1, 0.16))
        bx(tmp, "limeLight", (sx * 1.2, -0.1, hz - 0.1), (0.3, 0.55, 0.85))
    bx(tmp, "limeShade", (0, -1.32, hz - 0.15), (0.55, 0.5, 0.95), taper=0.7)
    bx(tmp, "limeShade", (0, -1.2, hz - 0.78), (0.95, 0.22, 0.2))
    bx(tmp, "gold", (0, -1.4, hz - 1.5), (0.5, 0.35, 1.0), taper=0.7)
    bx(tmp, "gold", (0, -0.05, hz + 1.35), (2.7, 2.7, 0.7), taper=0.96)
    for k in range(7):
        bx(tmp, "lapis" if k % 2 else "goldDeep", (-1.15 + k * 0.38, -1.12, hz + 1.3), (0.2, 0.08, 0.68))
    bx(tmp, "gold", (0, -1.2, hz + 0.88), (2.5, 0.12, 0.14))
    for sx in (-1, 1):
        for k in range(5):
            bx(tmp, "lapis" if k % 2 else "gold", (sx * 1.38, -0.15, hz + 0.8 - k * 0.5), (0.55, 2.0, 0.42))
    bx(tmp, "gold", (0, 1.15, hz + 0.3), (2.5, 0.5, 2.5))
    seg(tmp, "gold", (0, -1.25, hz + 1.0), (0, -1.3, hz + 1.9), 0.14, 0.1, sides=4)
    glow_orb(tmp, "goldGlow", Vector((0, -1.3, hz + 1.98)), 0.12)
    rot_copy(tmp, acc, rz)


def colossus_head3(acc, rng):
    bm = bmesh.new()
    # fallen head: lies on its side (rolled 80 degrees about X), half buried
    tmp = Acc("tmp")
    king_head(tmp, 0.0)
    for col, b in tmp.acc.items():
        bmesh.ops.rotate(b, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-62), 3, "X"), verts=b.verts)
        bmesh.ops.rotate(b, cent=(0, 0, 0), matrix=Matrix.Rotation(0.5, 3, "Z"), verts=b.verts)
        bmesh.ops.translate(b, vec=(0, 0, 1.0), verts=b.verts)
        me = bpy.data.meshes.new("tmp")
        b.to_mesh(me)
        b.free()
        acc.acc.setdefault(col, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)
    tmp.acc = {}
    bm.free()
    for k in range(7):
        wall_brick(acc, rng, rng.choice(("lime", "limeShade", "limeLight")), (rng.uniform(-3.5, 3.5), rng.uniform(-3, 3), 0.2), (rng.uniform(0.7, 1.4), rng.uniform(0.5, 0.9), 0.4), rotz=rng.uniform(0, 3))
    sub = bmesh.new()   # sand drift against the head
    bmesh.ops.create_icosphere(sub, subdivisions=1, radius=2.4)
    for v in sub.verts:
        v.co = Vector((v.co.x * 1.3, v.co.y, abs(v.co.z) * 0.35)) + Vector((0, 0.9, 0))
    acc.add("sandLight", sub)


def brazier3(acc, rng):
    bx(acc, "limeDeep", (0, 0, 0.15), (1.5, 1.5, 0.3))
    bx(acc, "limeShade", (0, 0, 0.42), (1.1, 1.1, 0.24))
    layered_at(acc, rng, [(0.5, 0.36), (1.0, 0.3), (1.3, 0.4)], ("lime", "limeLight"), (0, 0), segs=6, jit=0.0)
    bowl = lathe(acc, "gold", [(0.0, 1.2), (0.5, 1.3), (0.72, 1.55), (0.64, 1.6), (0.0, 1.4)], segs=8)
    acc.add("gold", bowl)
    for k in range(4):
        a = k * math.tau / 4 + 0.4
        seg(acc, "flame", (math.cos(a) * 0.25, math.sin(a) * 0.25, 1.45), (math.cos(a) * 0.1, math.sin(a) * 0.1, 2.0 + (k % 2) * 0.35), 0.15, 0.02, sides=4)
    glow_orb(acc, "goldGlow", Vector((0, 0, 1.62)), 0.28)


SET3 = [("PylonGate", pylon_gate3), ("ColumnRow", column_row3), ("ColumnsBroken", columns_broken3), ("ObeliskTall", obelisk3),
        ("SunStele", sun_stele3), ("FriezeWall", frieze_wall3), ("ColossusHead", colossus_head3), ("Brazier", brazier3)]


def build_set3(x_start=75.0):
    scn = bpy.data.scenes["MirageRuins3"]
    bpy.context.window.scene = scn
    for name, _ in SET3:
        c = bpy.data.collections.get("DK3_" + name)
        if c:
            for ob in list(c.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(c)
        old = bpy.data.objects.get("G3_" + name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
    report = {}
    x = x_start
    for i, (name, fn) in enumerate(SET3):
        coll = bpy.data.collections.new("DK3_" + name)
        scn.collection.children.link(coll)
        rng = random.Random(7300 + i)
        acc = Acc(name)
        fn(acc, rng)
        report[name] = acc.finish(coll)
        grp = bpy.data.objects.new("G3_" + name, None)
        coll.objects.link(grp)
        for ob in list(coll.objects):
            if ob is not grp:
                ob.parent = grp
        bpy.context.view_layer.update()
        xs = [(ob.matrix_world @ Vector(c)).x for ob in coll.objects if ob.type == "MESH" for c in ob.bound_box]
        lo, hi = min(xs), max(xs)
        grp.location = (x - lo + 2.0 if i == 0 else x - lo, 0, 0)
        x += (hi - lo) + 5.0
        for ob in coll.objects:
            for p in ob.data.polygons if ob.type == "MESH" else []:
                p.use_smooth = False
    # widen the preview ground
    g = bpy.data.objects.get("DK3_Ground")
    if g:
        for v in g.data.vertices:
            if v.co.x > 0:
                v.co.x = x + 20
    print("[MIRAGE SET v3] triangles:", report, "total", sum(report.values()))
    return report


build_set3()
