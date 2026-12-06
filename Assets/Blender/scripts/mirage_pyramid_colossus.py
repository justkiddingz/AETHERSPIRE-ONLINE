"""
Mirage Ruins v3 (user 2026-12-06): the old ziggurat was 4 plain slabs with detail on one side only, and the seated statue was a few boxes.
  1) STEP PYRAMID built of real BRICKS (two courses per step, running bond, small mortar gaps, random colour + size jitter), a stair on ALL FOUR
     sides with side walls, a turquoise / gold inlay frieze + glowing glyph bars on every face, corner braziers, a temple on top with a doorway,
     lintel and sun disc on all four sides and a gold pyramidion with a glowing core.
  2) SEATED SUN KING on a carved throne: nemes headdress with stripes and cobra, face (brow, eyes inlaid with lapis, nose, lips, beard),
     broad collar (usekh), pleated kilt, bracelets, crook + flail, sandals, a sun-disc halo behind the head, glyph-carved throne and base.
Scene "MirageRuins3", collections DK3_Ziggurat / DK3_ColossusSeated, origin = ground centre, front = -Y, metres (Roblox x2.85).
Run in Blender:  exec(open(r"<repo>/Assets/Blender/scripts/mirage_pyramid_colossus.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

DESERT_KIT2_ONLY = True
exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\desert_kit2.py", encoding="utf-8").read(), globals())


def glyph_band(acc, x, y, z, w, face):
    """performance: ONE glowing bar instead of the kit's 4-box band (12 triangles instead of 48; the glow reads the same from a distance)"""
    box(acc, "glyph", (x, y + face * 0.02, z), (w * 0.62, 0.04, 0.07))


def rot_copy(tmp, acc, ang):
    """add the geometry of `tmp` (built facing -Y) to `acc` rotated about Z by ang"""
    for col, bm in tmp.acc.items():
        bm2 = bm.copy()
        bmesh.ops.rotate(bm2, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"), verts=bm2.verts)
        acc.add(col, bm2)
    for bm in tmp.acc.values():
        bm.free()
    tmp.acc = {}


def lean_box(acc, col, c, size, rotz=0.0):
    """performance (user 2026-12-06): a brick WITHOUT its bottom face and without its inner face (both are always hidden against the core / the course
    below) = 8 triangles instead of 12. Built facing -Y (outer face), then rotated about Z."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kill = [f for f in bm.faces if f.normal.z < -0.5 or f.normal.y > 0.5]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rotz, 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    acc.acc.setdefault(col, bmesh.new()).from_mesh(me)
    bpy.data.meshes.remove(me)


def brick(acc, rng, col, c, size, rotz=0.0, gap=0.045, jit=0.012):
    s = (max(size[0] - gap, 0.05) + rng.uniform(-jit, jit), max(size[1] - gap, 0.05) + rng.uniform(-jit, jit), max(size[2] - gap * 0.6, 0.05))
    lean_box(acc, col, (c[0] + rng.uniform(-jit, jit), c[1] + rng.uniform(-jit, jit), c[2]), s, rotz=rotz)


def seg(acc, col, a, b, r0, r1=None, sides=6):
    """limb as a clean tapered prism between two points (the old 4-sided tubes twisted into flat blades)"""
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r0, radius2=(r0 if r1 is None else r1), depth=d.length)
    q = d.normalized().to_track_quat("Z", "Y")
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=q.to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(a + b) / 2, verts=bm.verts)
    acc.add(col, bm)


BR = ("lime", "limeLight", "lime", "limeShade", "limeLight", "lime")


def course(acc, rng, W, z, h, shell, bricks_cols, skip_front=2.0, offset=0.0, stairs=True):
    """one ring of bricks (outer half-width W, shell thickness) on 4 sides; the central strip of each side (|u| < skip_front) is left for the stairs"""
    for side in range(4):
        ang = side * math.pi / 2
        # build facing -Y then rotate: row along x at y = -(W - shell/2)
        u = -W + shell  # corners are owned by the -Y / +Y sides (full width), the X sides stop at the inner edge
        L0, L1 = (-W, W) if side in (0, 2) else (-W + shell, W - shell)
        n = max(int((L1 - L0) / 1.85), 2)
        bl = (L1 - L0) / n
        for k in range(n):
            cu = L0 + (k + 0.5) * bl + offset * bl * (1 if k % 2 == 0 else 0) * 0.0
            if abs(cu) < skip_front and stairs:
                continue
            col = rng.choice(bricks_cols)
            y = -(W - shell / 2)
            c = (cu, y, z + h / 2)
            # rotate the centre and the brick about Z by the side angle
            p = Matrix.Rotation(ang, 3, "Z") @ Vector(c)
            brick(acc, rng, col, (p.x, p.y, p.z), (bl, shell, h), rotz=ang)


def zig(acc, rng):
    steps = 9
    W0, dW = 12.0, 1.2
    Hs = 1.2
    shell = 0.95
    z = 0.0
    # foundation plinth: a wider low course of large blocks
    for side in range(4):
        ang = side * math.pi / 2
        for k in range(14):
            cu = -13.5 + (k + 0.5) * (27.0 / 14)
            p = Matrix.Rotation(ang, 3, "Z") @ Vector((cu, -(13.2 - 0.5), 0.3))
            brick(acc, rng, rng.choice(("limeDeep", "limeShade", "limeDeep")), (p.x, p.y, p.z), (27.0 / 14, 1.0, 0.6), rotz=ang)
    bx(acc, "limeDeep", (0, 0, 0.3), (24.5, 24.5, 0.6))
    z = 0.6
    for i in range(steps):
        W = W0 - dW * i
        # core so there is a solid top / no see-through gaps between the bricks
        bx(acc, "limeShade", (0, 0, z + Hs / 2), (2 * (W - shell) + 0.1, 2 * (W - shell) + 0.1, Hs))
        cols = BR if i > 0 else ("limeShade", "lime", "limeShade", "limeDeep")
        for c in range(2):
            course(acc, rng, W, z + c * Hs / 2, Hs / 2, shell, cols, skip_front=2.1)
        # inlay frieze on every side of steps 2 and 5: turquoise / gold bricks + glyph bars (every face, 4 sides)
        if i in (2, 5):
            for side in range(4):
                tmp = Acc("tmp")
                y = -(W - shell) - 0.015
                for k in range(-5, 6):
                    if abs(k * 1.0) < 2.2 or abs(k) * 1.0 > W - 1.2:
                        continue
                    bx(tmp, "turq" if k % 2 == 0 else "lapis", (k * 1.0, y, z + Hs * 0.5), (0.72, 0.09, 0.3))
                bx(tmp, "gold", (0, y - 0.01, z + Hs * 0.86), (2 * W - 6.4, 0.08, 0.1))
                bx(tmp, "gold", (0, y - 0.01, z + Hs * 0.14), (2 * W - 6.4, 0.08, 0.1))
                rot_copy(tmp, acc, side * math.pi / 2)
        else:
            for side in range(4):
                tmp = Acc("tmp")
                y = -(W - shell) - 0.015
                for sx in (-1, 1):
                    gx = sx * (3.4 + min(W * 0.28, 2.2))
                    if abs(gx) < W - 1.2:
                        glyph_band(tmp, gx, y, z + Hs * 0.5, 1.6, -1)
                rot_copy(tmp, acc, side * math.pi / 2)
        # stairs on all four sides (45 deg, risers 0.6): two treads per step, flanked by low walls
        for side in range(4):
            tmp = Acc("tmp")
            Wn = W - dW
            bx(tmp, "limeLight", (0, -(W - 0.3), z + 0.3), (4.1, 0.6 + 0.2, 0.6), taper=1.0)
            bx(tmp, "lime", (0, -(W - 0.9), z + 0.9), (4.1, 0.6 + 0.2, 0.6))
            bx(tmp, "limeLight", (0, -(Wn + 0.3), z + Hs * 0.5 + 0.6 - 0.05), (4.1, 0.6, 0.12))
            for sx in (-1, 1):  # low balustrade, sloped by stacking two steps of the wall
                bx(tmp, "limeShade", (sx * 2.35, -(W - 0.6), z + 0.55), (0.55, 1.2, 1.1))
                bx(tmp, "limeLight", (sx * 2.35, -(W - 0.6), z + 1.15), (0.7, 1.35, 0.14))
            rot_copy(tmp, acc, side * math.pi / 2)
        # corner braziers on steps 3 and 6 (flame), 4 corners
        if i in (3, 6):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    bx(acc, "limeDeep", (sx * (W - 0.55), sy * (W - 0.55), z + Hs + 0.25), (0.9, 0.9, 0.5))
                    bx(acc, "gold", (sx * (W - 0.55), sy * (W - 0.55), z + Hs + 0.58), (1.0, 1.0, 0.16))
                    glow_orb(acc, "flame", Vector((sx * (W - 0.55), sy * (W - 0.55), z + Hs + 0.95)), 0.34)
        z += Hs
    # top platform + temple
    Wt = W0 - dW * steps
    bx(acc, "limeDeep", (0, 0, z + 0.15), (2 * Wt - 0.2, 2 * Wt - 0.2, 0.3))
    z += 0.3
    T = 2.5
    bx(acc, "limeLight", (0, 0, z + 1.7), (2 * T, 2 * T, 3.4), taper=0.94)
    for k in range(6):
        for side in range(4):
            tmp = Acc("tmp")
            y = -T - 0.02
            bx(tmp, "limeShade" if k % 2 else "lime", (-T + 0.42 + k * (2 * T - 0.84) / 5, y - 0.03, z + 0.2), (0.5, 0.12, 0.4))
            rot_copy(tmp, acc, side * math.pi / 2)
    for side in range(4):
        tmp = Acc("tmp")
        y = -T - 0.03
        bx(tmp, "socket", (0, y, z + 1.0), (1.6, 0.12, 2.0))                      # doorway
        bx(tmp, "gold", (-0.95, y - 0.03, z + 1.0), (0.18, 0.1, 2.1))
        bx(tmp, "gold", (0.95, y - 0.03, z + 1.0), (0.18, 0.1, 2.1))
        bx(tmp, "lapis", (0, y - 0.04, z + 2.12), (2.2, 0.12, 0.28))             # lintel
        bx(tmp, "turq", (0, y - 0.05, z + 2.38), (2.2, 0.1, 0.14))
        for sx in (-1, 1):
            glyph_band(tmp, sx * 1.75, y - 0.02, z + 1.5, 0.9, -1)
            glyph_band(tmp, sx * 1.75, y - 0.02, z + 0.7, 0.9, -1)
        sun_disc(tmp, (0, y - 0.1, z + 2.85), 0.5)
        rot_copy(tmp, acc, side * math.pi / 2)
    bx(acc, "gold", (0, 0, z + 3.5), (2 * T + 0.5, 2 * T + 0.5, 0.3), taper=1.0)
    bx(acc, "goldDeep", (0, 0, z + 3.72), (2 * T - 0.4, 2 * T - 0.4, 0.14))
    tip = bmesh.new()
    bmesh.ops.create_cone(tip, cap_ends=True, segments=4, radius1=T * 0.98, radius2=0.05, depth=2.6)
    bmesh.ops.rotate(tip, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 4, 3, "Z"), verts=tip.verts)
    bmesh.ops.translate(tip, vec=(0, 0, z + 3.79 + 1.3), verts=tip.verts)
    acc.add("gold", tip)
    glow_orb(acc, "goldGlow", Vector((0, 0, z + 3.79 + 2.9)), 0.4)
    # fallen bricks around the base
    for k in range(10):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(14.5, 17.5)
        bx(acc, rng.choice(("lime", "limeShade", "limeLight")), (math.cos(a) * d, math.sin(a) * d, 0.22), (rng.uniform(0.8, 1.5), rng.uniform(0.5, 0.8), 0.44), rotz=rng.uniform(0, 3))


def limb(acc, col, a, b, w, sides=6):
    seg(acc, col, a, b, w, w * 0.9, sides=sides)


def colossus(acc, rng):
    # ---------- base + throne (front = -Y)
    for k, (w, d, h, col) in enumerate(((11.0, 10.0, 0.5, "limeDeep"), (10.2, 9.2, 0.5, "limeShade"), (9.4, 8.4, 0.5, "lime"))):
        bx(acc, col, (0, 0.2, 0.25 + k * 0.5), (w, d, h))
        for sx in range(5):
            bx(acc, "limeLight" if sx % 2 else "lime", (-w / 2 + 0.35 + sx * (w - 0.7) / 4, -d / 2 + 0.2 + 0.2, 0.25 + k * 0.5 + 0.0), (0.6, 0.1, h * 0.55))
    z0 = 1.5
    bx(acc, "lime", (0, 0.8, z0 + 1.0), (6.4, 5.6, 2.0))                              # seat block
    bx(acc, "limeLight", (0, 0.8, z0 + 2.04), (6.6, 5.8, 0.14))
    for sx in (-1, 1):                                                                 # armrests
        bx(acc, "limeShade", (sx * 3.35, 0.4, z0 + 2.0), (0.95, 5.0, 3.9), taper=0.9)
        bx(acc, "gold", (sx * 3.35, 0.4, z0 + 4.0), (1.05, 5.1, 0.14))
        for k in range(3):
            glyph_band(acc, sx * 3.35 - sx * 0.0, -2.12 - 0.0, z0 + 1.0 + k * 0.7, 0.5, -1)
        bx(acc, "turq", (sx * 3.36, -2.12, z0 + 3.6), (0.6, 0.1, 0.22))
        bx(acc, "lapis", (sx * 3.36, -2.12, z0 + 3.2), (0.6, 0.1, 0.18))
    bx(acc, "limeShade", (0, 3.1, z0 + 5.2), (6.0, 1.0, 10.4), taper=0.9)             # throne back
    bx(acc, "lime", (0, 2.58, z0 + 5.2), (5.2, 0.12, 9.4))
    bx(acc, "gold", (0, 3.1, z0 + 10.5), (6.2, 1.15, 0.22))
    for k in range(6):
        bx(acc, "turq" if k % 2 else "lapis", (-2.3 + k * 0.92, 2.5, z0 + 9.6), (0.62, 0.1, 0.26))
    for k in range(3):
        glyph_band(acc, 0, 2.5, z0 + 3.2 + k * 1.6, 3.0, -1)
    # ---------- halo (sun disc) behind the head
    sun_disc(acc, (0, 2.0, z0 + 8.9), 2.5)
    # ---------- legs, kilt, feet
    for sx in (-1, 1):
        limb(acc, "limeLight", (sx * 1.35, 0.3, z0 + 2.6), (sx * 1.35, -2.9, z0 + 2.6), 0.98)                    # thigh
        limb(acc, "limeLight", (sx * 1.35, -2.9, z0 + 2.3), (sx * 1.35, -3.0, z0 + 0.55), 0.82)                  # shin
        bx(acc, "lime", (sx * 1.35, -3.55, z0 + 0.3), (1.7, 2.1, 0.6))                                           # foot
        for t in range(5):
            bx(acc, "limeLight", (sx * 1.35 + (t - 2) * 0.32, -4.7, z0 + 0.22), (0.27, 0.34, 0.34))              # toes
        bx(acc, "gold", (sx * 1.35, -3.3, z0 + 0.64), (1.75, 0.16, 0.1))                                         # sandal straps
        bx(acc, "gold", (sx * 1.35, -3.9, z0 + 0.64), (1.75, 0.16, 0.1))
        bx(acc, "lapis", (sx * 1.35, -3.0, z0 + 1.55), (0.85, 0.12, 0.2))                                        # anklet
        bx(acc, "gold", (sx * 1.35, -2.98, z0 + 1.75), (1.0, 0.1, 0.1))
    bx(acc, "lapis", (0, -0.85, z0 + 3.35), (3.4, 2.4, 0.5), taper=0.95)                                           # kilt top
    for k in range(9):                                                                                            # kilt pleats
        bx(acc, "gold" if k % 2 == 0 else "lapis", (-1.6 + k * 0.4, -2.1, z0 + 2.95), (0.34, 0.5, 0.9), taper=0.9)
    bx(acc, "gold", (0, -0.3, z0 + 3.85), (3.2, 2.2, 0.18))                                                       # belt
    bx(acc, "turq", (0, -1.42, z0 + 3.86), (0.8, 0.1, 0.2))
    # ---------- torso
    bx(acc, "limeLight", (0, 0.3, z0 + 4.5), (3.3, 2.1, 1.3), taper=0.95)                                          # waist
    bx(acc, "limeLight", (0, 0.25, z0 + 6.0), (3.9, 2.3, 2.3), taper=0.9)                                          # chest
    bx(acc, "lime", (0, 0.2, z0 + 7.2), (4.6, 2.3, 0.7))                                                           # shoulders
    for sx in (-1, 1):
        bx(acc, "limeLight", (sx * 2.45, 0.2, z0 + 7.05), (1.0, 1.2, 1.0))                                        # shoulder caps
        limb(acc, "limeLight", (sx * 2.5, 0.1, z0 + 6.9), (sx * 2.65, -0.7, z0 + 5.3), 0.56)                      # upper arm
        limb(acc, "limeLight", (sx * 2.65, -0.7, z0 + 5.3), (sx * 1.7, -2.6, z0 + 4.25), 0.5)                     # forearm to the knee
        bx(acc, "limeShade", (sx * 1.6, -2.95, z0 + 4.15), (0.85, 0.95, 0.85))                                     # fist
        bx(acc, "gold", (sx * 2.65, -0.78, z0 + 5.15), (0.75, 0.75, 0.16))                                         # bracelets
        bx(acc, "gold", (sx * 1.78, -2.45, z0 + 4.32), (0.7, 0.2, 0.14), rotz=sx * 0.3)
        bx(acc, "lapis", (sx * 2.5, -0.1, z0 + 6.4), (0.8, 0.8, 0.15))
    # broad collar (usekh): three arcs of beads
    for row, (R, col) in enumerate(((1.35, "gold"), (1.75, "lapis"), (2.15, "turq"))):
        for k in range(9):
            a = math.radians(-78 + k * 19.5)
            p = Vector((math.sin(a) * R, -1.05 - (1 - math.cos(a)) * 0.15 * R - row * 0.06 + (-0.15 if row else 0), z0 + 7.15 - (1 - math.cos(a)) * 0.2 - row * 0.25 - 0.2 * (1 - math.cos(a)) * R))
            bx(acc, col if (k + row) % 2 else "goldDeep" if col == "gold" else col, (p.x, p.y, p.z), (0.52, 0.34, 0.26), rotz=-a)
    bx(acc, "gold", (0, -1.2, z0 + 5.55), (0.55, 0.2, 0.7))                                                        # pectoral medallion
    glow_orb(acc, "goldGlow", Vector((0, -1.38, z0 + 5.6)), 0.2)
    bx(acc, "limeShade", (0, 0.1, z0 + 7.85), (1.1, 1.1, 0.7))                                                     # neck
    # ---------- head
    hz = z0 + 9.3
    bx(acc, "limeLight", (0, -0.1, hz), (2.1, 2.2, 2.3), taper=0.93)
    bx(acc, "limeShade", (0, -1.2, hz + 0.45), (1.9, 0.3, 0.26))                                                   # brow
    for sx in (-1, 1):
        bx(acc, "socket", (sx * 0.58, -1.17, hz + 0.18), (0.62, 0.12, 0.28))
        bx(acc, "lapis", (sx * 0.58, -1.2, hz + 0.18), (0.4, 0.1, 0.16))
        bx(acc, "iron2", (sx * 0.98, -1.2, hz + 0.18), (0.34, 0.08, 0.07))                                          # kohl line
        bx(acc, "limeLight", (sx * 1.2, -0.1, hz - 0.1), (0.3, 0.55, 0.85))                                         # ears
    bx(acc, "limeShade", (0, -1.32, hz - 0.15), (0.55, 0.5, 0.95), taper=0.7)                                      # nose
    bx(acc, "limeShade", (0, -1.2, hz - 0.78), (0.95, 0.22, 0.2))                                                  # lips
    bx(acc, "lime", (0, -1.12, hz - 1.0), (0.7, 0.3, 0.3))
    tube(acc, "gold", [Vector((0, -1.15, hz - 1.15)), Vector((0, -1.45, hz - 1.7)), Vector((0, -1.35, hz - 2.2))], [0.28, 0.24, 0.18], sides=4)   # ceremonial beard
    for k in range(3):
        bx(acc, "lapis", (0, -1.42 + k * 0.05, hz - 1.45 - k * 0.3), (0.5, 0.1, 0.1))
    # nemes headdress: top cap, forehead band, striped lappets, cobra
    bx(acc, "gold", (0, -0.05, hz + 1.35), (2.7, 2.7, 0.7), taper=0.96)
    for k in range(7):
        bx(acc, "lapis" if k % 2 else "goldDeep", (-1.15 + k * 0.38, -1.12, hz + 1.3), (0.2, 0.08, 0.68))
    bx(acc, "gold", (0, -1.2, hz + 0.88), (2.5, 0.12, 0.14))
    for sx in (-1, 1):
        for k in range(8):
            bx(acc, "lapis" if k % 2 else "gold", (sx * 1.38, -0.15, hz + 0.8 - k * 0.36), (0.55, 2.0, 0.3), taper=1.0)
        bx(acc, "goldDeep", (sx * 1.38, -1.17, hz - 2.1), (0.55, 0.1, 0.12))
    bx(acc, "gold", (0, 1.15, hz + 0.3), (2.5, 0.5, 2.5))                                                          # back pillar of the nemes
    tube(acc, "gold", [Vector((0, -1.25, hz + 1.0)), Vector((0, -1.38, hz + 1.5)), Vector((0, -1.3, hz + 1.9))], [0.14, 0.15, 0.1], sides=4)          # uraeus
    glow_orb(acc, "goldGlow", Vector((0, -1.3, hz + 1.98)), 0.12)
    # ---------- crook and flail
    pr = Vector((2.35, -2.95, z0 + 4.45))
    tube(acc, "gold", [pr, pr + Vector((0.1, 0.0, 2.2)), pr + Vector((0.1, 0.0, 4.4))], [0.1, 0.1, 0.09], sides=4)
    tube(acc, "gold", [pr + Vector((0.1, 0.0, 4.4)), pr + Vector((0.1, -0.5, 4.8)), pr + Vector((0.1, -0.9, 4.35))], [0.09, 0.09, 0.07], sides=4)
    for k in range(5):
        bx(acc, "lapis", (pr.x + 0.1, pr.y, pr.z + 0.5 + k * 0.85), (0.24, 0.24, 0.2))
    pl = Vector((-2.35, -2.95, z0 + 4.45))
    tube(acc, "gold", [pl, pl + Vector((-0.1, 0.0, 1.5)), pl + Vector((-0.1, 0.0, 3.0))], [0.1, 0.1, 0.09], sides=4)
    for k in range(3):
        tube(acc, "goldDeep", [pl + Vector((-0.1, 0.0, 3.0)), pl + Vector((-0.5 - k * 0.2, -0.3, 3.4)), pl + Vector((-0.7 - k * 0.3, -0.5, 2.7))], [0.07, 0.07, 0.06], sides=4)
        glow_orb(acc, "gold", pl + Vector((-0.7 - k * 0.3, -0.5, 2.7)), 0.14)
    # ---------- ruin: fallen blocks and sand drift around the base
    for k in range(9):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(6.2, 8.4)
        bx(acc, rng.choice(("lime", "limeShade", "limeLight")), (math.cos(a) * d, math.sin(a) * d, 0.22), (rng.uniform(0.7, 1.4), rng.uniform(0.5, 0.9), 0.44), rotz=rng.uniform(0, 3))


PROPS3 = [("Ziggurat", zig), ("ColossusSeated", colossus)]


def build3():
    scn = bpy.data.scenes.get("MirageRuins3") or bpy.data.scenes.new("MirageRuins3")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name.startswith("DK3_"):
            for ob in list(c.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(c)
    report = {}
    xoff = 0.0
    for i, (name, fn) in enumerate(PROPS3):
        coll = bpy.data.collections.new("DK3_" + name)
        scn.collection.children.link(coll)
        rng = random.Random(5100 + i)
        acc = Acc(name)
        fn(acc, rng)
        report[name] = acc.finish(coll)
        grp = bpy.data.objects.new("G_" + name, None)
        coll.objects.link(grp)
        for ob in list(coll.objects):
            if ob is not grp:
                ob.parent = grp
        bpy.context.view_layer.update()
        grp.location = (xoff, 0, 0)
        xoff += 40.0 if name == "Ziggurat" else 0
    # preview ground / light / world
    gm = bpy.data.materials.get("DK2_Sand") or bpy.data.materials.new("DK2_Sand")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("DDB873")), 1)
    me = bpy.data.meshes.new("DK3_Ground")
    me.from_pydata([(-30, -40, 0), (80, -40, 0), (80, 40, 0), (-30, 40, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(gm)
    scn.collection.objects.link(bpy.data.objects.new("DK3_Ground", me))
    sun = bpy.data.objects.new("DK3_Sun", bpy.data.lights.new("DK3_Sun", "SUN"))
    sun.data.energy = 3.6
    sun.data.color = (1.0, 0.86, 0.68)
    sun.rotation_euler = (math.radians(58), 0, math.radians(32))
    scn.collection.objects.link(sun)
    w = bpy.data.worlds.get("DK2_World") or bpy.data.worlds.new("DK2_World")
    w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (*lin(hexc("EFCFA8")), 1)
    scn.world = w
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    print("[MIRAGE v3] triangles:", report)
    return report


build3()
