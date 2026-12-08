"""
Aetherspire Online - CAPITAL NPC HOUSES (user 2026-12-07): one house of its own for each NPC, different from each other
but one family (stone base, white walls, gold trim, capital roofs):
  smithy   = open work bay + stone house, copper-red roofs, tall furnace chimney, hammer sign, anvil, weapon rack
  shop     = two floors, teal roof, wide striped awning, goods counter, coin sign
  vault    = square stone bank, columns, round vault door, blue dome, key emblem, chests
Plus the first town's own Shrine and Warp Pedestal, built by the original Dawnhollow scripts.

exec() inside capital_concept.py's namespace (needs Kit, window, gable_roof, build, PAL, REPO). Front = local -Y.
"""
PAL.update({"roofAmber": "C8842C", "roofAmber2": "DC9C3E", "roofRose": "B2405F", "roofRose2": "C95876", "roofTeal": "2A7C84", "roofTeal2": "3C9BA0", "stoneWarm": "9C8F8C"})


def merge(k, fn, at=(0, 0, 0), rz=0.0):
    """build fn(sub_kit) and add it to k, moved"""
    sub = Kit()
    fn(sub)
    M = Matrix.Translation(at) @ Matrix.Rotation(rz, 4, "Z")
    for col, bm in sub.acc.items():
        k.add(col, bm, M)


def disc(k, col, c, r, thick, n=20, ri=0.02):
    """flat disc / ring standing upright, facing -Y; c = centre of its back face"""
    k.ring(col, c, r, ri, thick, n, M=Matrix.Rotation(math.pi / 2, 4, "X"))


def dome(k, col, c, r, h, n=16, rings=6):
    t = bmesh.new()
    prev = None
    for j in range(rings):
        a = j / rings * math.pi / 2
        row_ = [t.verts.new((r * math.cos(a) * math.cos(i * math.tau / n), r * math.cos(a) * math.sin(i * math.tau / n),
                             h * math.sin(a))) for i in range(n)]
        if prev:
            for i in range(n):
                t.faces.new((prev[i], prev[(i + 1) % n], row_[(i + 1) % n], row_[i]))
        else:
            t.faces.new(list(reversed(row_)))
        prev = row_
    tip = t.verts.new((0, 0, h))
    for i in range(n):
        t.faces.new((prev[i], prev[(i + 1) % n], tip))
    k.add(col, t, Matrix.Translation(c))


def barrel_(k, x, y, s=1.0):
    k.cyl("woodLight", (x, y, 0), 0.45 * s, 1.0 * s, 10)
    for z in (0.18, 0.78):
        k.cyl("iron", (x, y, z * s), 0.48 * s, 0.09 * s, 10)


def crate_(k, x, y, s=0.8, z=0.0, rz=0.0):
    k.box("woodLight", (x, y, z + s / 2), (s, s, s), rz=rz, bevel=0.06)
    k.box("wood", (x, y, z + s / 2), (s + 0.04, s * 0.14, s * 0.14), rz=rz)


def hang_sign(k, x, y, z, icon):
    k.box("iron", (x, y - 0.55, z + 1.0), (0.12, 1.2, 0.12))
    for dx in (-0.55, 0.55):
        k.box("iron", (x + dx, y - 1.05, z + 0.82), (0.05, 0.05, 0.34))
    k.box("gold", (x, y - 1.05, z), (1.75, 0.16, 1.4), bevel=0.1)
    k.box("wood", (x, y - 1.15, z), (1.5, 0.1, 1.16), bevel=0.06)
    f = y - 1.24
    if icon == "hammer":
        k.box("white2", (x - 0.12, f, z + 0.24), (0.75, 0.12, 0.36), ry=-0.6, bevel=0.05)
        k.box("woodLight", (x + 0.14, f, z - 0.14), (0.13, 0.1, 0.9), ry=-0.6)
    else:  # coin
        disc(k, "gold", (x, f + 0.06, z), 0.46, 0.12)
        disc(k, "lamp", (x, f - 0.07, z), 0.3, 0.03, ri=0.2)
        k.box("lamp", (x, f - 0.1, z), (0.09, 0.04, 0.34))


def smithy(k):
    # raised stone floor
    k.box("stoneDark", (0, 0, 0.2), (13.6, 9.4, 0.4), bevel=0.1)
    k.box("stone", (0, -4.9, 0.1), (7.0, 0.8, 0.2), bevel=0.06)

    # closed stone house (right)
    def house(s):
        s.box("stoneWarm", (0, 0, 2.15), (5.0, 8.0, 3.5), bevel=0.12)
        s.box("white", (0, 0, 5.2), (4.9, 7.9, 2.6))
        s.box("stone", (0, 0, 3.95), (5.35, 8.35, 0.3), bevel=0.07)
        for sx in (-1, 1):
            for sy in (-1, 1):
                s.box("wood", (sx * 2.45, sy * 3.95, 5.2), (0.34, 0.34, 2.6))
        for x in (-1.1, 1.1):
            window(s, x, -3.95, 5.1, 0.8, 1.1)
        window(s, 0.0, -4.0, 1.95, 1.2, 1.2)
        merge(s, lambda r: gable_roof(r, 8.0, 5.0, 0, 2.7, "roofRed", "roofRed"), (0, 0, 6.55), math.pi / 2)

    merge(k, house, (4.1, 0.3, 0))
    # open work bay (left): back wall, side wall, posts, roof
    k.box("stoneWarm", (-2.7, 3.7, 2.4), (8.2, 0.8, 4.0), bevel=0.1)
    k.box("stoneWarm", (-6.4, 1.8, 1.9), (0.8, 4.2, 3.0), bevel=0.1)
    for x in (-6.4, -2.1, 1.4):
        k.box("stoneDark", (x, -0.5, 0.8), (0.85, 0.85, 0.8), bevel=0.1)
        k.box("wood", (x, -0.5, 2.7), (0.45, 0.45, 3.4), bevel=0.07)
        k.box("wood", (x, -0.1, 3.9), (0.25, 1.2, 0.25), rx=0.75)
    k.box("wood", (-2.5, -0.5, 4.45), (8.6, 0.45, 0.4), bevel=0.06)
    merge(k, lambda r: gable_roof(r, 8.2, 4.8, 0, 1.9, "roofRed", "roofRed"), (-2.8, 1.8, 4.55))
    # the furnace and its chimney through the roof
    k.box("stoneDark", (-3.4, 2.6, 1.5), (3.2, 1.8, 2.2), bevel=0.18)
    k.box("lava", (-3.4, 1.66, 1.25), (1.5, 0.1, 1.1))
    k.arch("stone", (-3.4, 1.62, 1.8), 0.92, 0.4, 0.3)
    for x in (-4.32, -2.48):
        k.box("stone", (x, 1.62, 1.1), (0.4, 0.3, 1.4), bevel=0.05)
    k.cyl("stoneDark", (-3.4, 2.9, 2.5), 1.15, 7.6, 8, r2=0.8)
    for z in (5.4, 8.0):
        k.cyl("stone", (-3.4, 2.9, z), 1.12 - (z - 2.5) * 0.045 + 0.08, 0.35, 8)
    k.cyl("iron", (-3.4, 2.9, 10.1), 1.0, 0.5, 8)
    k.cyl("lava", (-3.4, 2.9, 10.55), 0.6, 0.08, 8)
    for i in range(3):
        k.ball("white2", (-3.4 + 0.5 * i, 2.9, 11.5 + i * 1.4), (0.55 + i * 0.3,) * 3, 2, 0.15)
    # anvil on a stump, quench trough, weapon rack, coal, barrels
    k.cyl("wood", (-3.0, -2.6, 0.4), 0.62, 0.75, 9)
    k.box("iron", (-3.0, -2.6, 1.28), (0.7, 0.55, 0.26), bevel=0.05)
    k.box("iron", (-3.0, -2.6, 1.56), (1.7, 0.62, 0.34), bevel=0.08)
    k.cyl("iron", (-2.15, -2.6, 1.56), 0.001, 0.001, 4)
    k.box("iron", (-1.95, -2.6, 1.6), (0.55, 0.3, 0.2), bevel=0.07)
    k.box("white2", (-3.25, -2.6, 1.86), (0.5, 0.24, 0.24), rz=0.5, bevel=0.04)
    k.box("woodLight", (-3.0, -2.4, 1.82), (0.1, 0.85, 0.1), rz=0.5)
    k.box("wood", (-5.2, -2.4, 0.85), (1.1, 2.0, 0.9), bevel=0.08)
    k.box("water", (-5.2, -2.4, 1.31), (0.85, 1.75, 0.06))
    for z in (1.5, 2.9):
        k.box("wood", (-0.2, 3.2, z), (2.6, 0.18, 0.2))
    for i, x in enumerate((-1.2, -0.55, 0.15, 0.8)):
        if i == 1:      # a spear
            k.cyl("woodLight", (x, 3.05, 0.4), 0.07, 3.1, 6)
            k.cyl("white2", (x, 3.05, 3.5), 0.2, 0.7, 4, r2=0.0)
        else:           # swords, point down
            k.box("white2", (x, 3.05, 1.7), (0.22, 0.08, 1.9 + 0.2 * (i % 2)))
            k.box("gold", (x, 3.05, 2.75), (0.7, 0.14, 0.14))
            k.box("wood", (x, 3.05, 3.1), (0.14, 0.1, 0.55))
    for i in range(14):
        k.ball("iron", (-5.5 + R.uniform(-0.5, 0.5), 2.2 + R.uniform(-0.5, 0.5), 0.55 + R.uniform(0, 0.3)), (0.28, 0.28, 0.22), 1, 0.2)
    barrel_(k, 0.8, -2.8)
    barrel_(k, 6.0, -4.5, 0.9)
    crate_(k, 4.9, -4.5, 0.85, rz=0.3)
    hang_sign(k, 3.0, -3.8, 3.1, "hammer")


def shop(k):
    k.box("stoneDark", (0, 0, 0.3), (12.4, 8.4, 0.6), bevel=0.1)
    k.box("stone", (0, -4.5, 0.15), (5.0, 0.9, 0.3), bevel=0.06)
    k.box("white2", (0, 0.2, 2.3), (11.8, 7.6, 3.4))
    k.box("white", (0, 0.0, 5.7), (12.2, 8.2, 3.0))                      # upper floor overhangs a little
    k.box("gold", (0, 0.0, 4.15), (12.6, 8.6, 0.24))
    k.box("stone", (0, 0.0, 7.3), (12.5, 8.5, 0.26), bevel=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("wood", (sx * 6.1, sy * 4.1, 5.7), (0.36, 0.36, 3.0))
            k.box("stone", (sx * 5.9, sy * 3.8 + 0.2, 2.3), (0.5, 0.5, 3.4), bevel=0.08)
    for x in (-4.3, -1.45, 1.45, 4.3):
        window(k, x, -4.1, 5.75, 1.15, 1.35)
        k.box("woodLight", (x, -4.3, 4.72), (1.6, 0.4, 0.34), bevel=0.05)
        for j in range(4):
            k.ball("leafLight", (x - 0.55 + j * 0.37, -4.34, 4.98), (0.2, 0.2, 0.18), 1, 0.15)
            k.ball(("pink", "gold")[j % 2], (x - 0.5 + j * 0.36, -4.5, 5.04), (0.11, 0.11, 0.11))
    # two display windows + open door in the middle
    for x in (-3.7, 3.7):
        k.box("wood", (x, -3.65, 2.05), (3.3, 0.18, 2.5), bevel=0.05)
        k.box("glass", (x, -3.76, 2.05), (2.9, 0.08, 2.1))
        for dx in (-0.5, 0.5):
            k.box("gold", (x + dx, -3.82, 2.05), (0.08, 0.05, 2.1))
        k.box("wood", (x, -4.0, 0.95), (3.4, 0.9, 0.22), bevel=0.05)
        for j in range(6):      # goods: potions
            c = ("red", "teal", "pink", "gold", "leafLight", "roof2")[j]
            px = x - 1.35 + j * 0.54
            k.cyl(c, (px, -4.15, 1.06), 0.17, 0.34, 8)
            k.cyl("cream", (px, -4.15, 1.4), 0.07, 0.16, 6)
    k.box("wood", (0, -3.68, 1.75), (2.1, 0.16, 2.5), bevel=0.05)
    k.box("lamp", (0, -3.78, 1.65), (1.5, 0.06, 2.1))
    k.arch("stone", (0, -3.75, 2.95), 1.12, 0.32, 0.34)
    # wide striped awning
    n = 14
    for i in range(n):
        x = -5.9 + 11.8 * (i + 0.5) / n
        col = "roofTeal2" if i % 2 == 0 else "cream"
        k.box(col, (x, -4.65, 3.65), (11.8 / n + 0.02, 1.9, 0.14), rx=0.36)
        k.poly(col, [(-0.42, 0), (0.42, 0), (0, -0.42)], 0.08,
               Matrix.Translation((x, -5.53, 3.32)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for x in (-5.9, 5.9):
        k.cyl("wood", (x, -5.45, 0), 0.11, 3.35, 8)
    # roof with a front gable dormer carrying the coin
    merge(k, lambda r: gable_roof(r, 12.2, 8.2, 0, 3.4, "roofTeal", "roofTeal2"), (0, 0, 7.45))

    def dormer(s):
        s.box("white", (0, 0, 1.0), (3.4, 2.6, 2.0))
        merge(s, lambda r: gable_roof(r, 2.8, 3.4, 0, 1.7, "roofTeal", "roofTeal2", 0.35), (0, 0, 2.0), math.pi / 2)
        disc(s, "gold", (0, -1.3, 1.25), 0.85, 0.16)
        disc(s, "lamp", (0, -1.47, 1.25), 0.58, 0.04, ri=0.4)
        s.box("lamp", (0, -1.5, 1.25), (0.16, 0.05, 0.62))

    merge(k, dormer, (0, -3.1, 7.6))
    hang_sign(k, -6.0, -4.0, 2.9, "coin")
    for x, y in ((-6.9, -2.6), (-7.0, -1.4)):
        barrel_(k, x, y)
    crate_(k, 6.9, -3.0, 0.95, rz=0.2)
    crate_(k, 6.95, -2.95, 0.65, z=0.95, rz=-0.4)
    crate_(k, 7.0, -1.8, 0.85)
    for i in range(10):
        k.ball(("red", "gold", "leafLight")[i % 3], (6.9 + R.uniform(-0.3, 0.3), -1.8 + R.uniform(-0.3, 0.3), 0.98), (0.17,) * 3)


def vault(k):
    for i, (w, d) in enumerate(((13.0, 10.4), (12.2, 9.6))):
        k.box("stoneDark" if i == 0 else "stone", (0, -0.2, 0.2 + i * 0.4), (w, d, 0.4), bevel=0.08)
    k.box("stone", (0, -5.65, 0.15), (4.6, 0.7, 0.3), bevel=0.05)
    # thick square body with block courses
    k.box("white2", (0, 0.5, 3.4), (10.4, 7.4, 5.2), bevel=0.15)
    for z in (1.5, 2.7, 3.9, 5.1):
        k.box("stone", (0, 0.5, z), (10.55, 7.55, 0.12))
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("white", (sx * 5.1, 0.5 + sy * 3.6, 3.5), (1.15, 1.15, 5.6), bevel=0.14)
            k.cyl("gold", (sx * 5.1, 0.5 + sy * 3.6, 6.3), 0.85, 0.9, 4, r2=0.0)
        for y in (-0.7, 1.9):       # small barred windows on the sides
            k.box("glass", (sx * 5.22, y, 3.3), (0.12, 0.9, 1.2))
            for dy in (-0.25, 0.25):
                k.box("iron", (sx * 5.3, y + dy, 3.3), (0.08, 0.08, 1.2))
    # four columns and a pediment
    for x in (-4.1, -2.35, 2.35, 4.1):
        k.cyl("stone", (x, -4.25, 0.8), 0.52, 0.35, 10)
        k.cyl("white", (x, -4.25, 1.15), 0.36, 3.9, 10)
        k.box("gold", (x, -4.25, 5.2), (0.95, 0.95, 0.3), bevel=0.05)
    k.box("stone", (0, -3.95, 5.7), (10.2, 1.9, 0.7), bevel=0.1)
    k.poly("white", [(-5.2, 0), (5.2, 0), (0, 1.9)], 1.6, Matrix.Translation((0, -3.95, 6.05)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for sx in (-1, 1):
        k.box("roof", (sx * 2.65, -3.95, 7.14), (5.8, 2.0, 0.24), ry=sx * math.atan2(1.9, 5.2))
    # the key emblem
    disc(k, "gold", (-0.35, -4.78, 6.75), 0.42, 0.12, ri=0.2)
    k.box("gold", (0.4, -4.84, 6.75), (1.1, 0.12, 0.16))
    for x in (0.65, 0.92):
        k.box("gold", (x, -4.84, 6.55), (0.15, 0.12, 0.3))
    # round vault door
    disc(k, "stoneDark", (0, -3.2, 2.75), 2.0, 0.32)
    disc(k, "gold", (0, -3.5, 2.75), 1.75, 0.2, ri=1.45)
    disc(k, "iron", (0, -3.5, 2.75), 1.45, 0.14)
    for i in range(10):
        a = i * math.tau / 10
        k.ball("white2", (1.2 * math.cos(a), -3.68, 2.75 + 1.2 * math.sin(a)), (0.11, 0.11, 0.11))
    disc(k, "gold", (0, -3.66, 2.75), 0.62, 0.12, ri=0.46)
    for a in (0.0, math.pi / 3, -math.pi / 3):
        k.box("gold", (0, -3.76, 2.75), (1.2, 0.1, 0.13), ry=a)
    k.ball("aether", (0, -3.85, 2.75), (0.22, 0.18, 0.22))
    # roof drum, dome, lantern
    k.box("stone", (0, 0.5, 6.15), (10.9, 7.9, 0.4), bevel=0.1)
    k.cyl("white", (0, 0.9, 6.35), 3.3, 1.5, 16)
    for i in range(8):
        a = i * math.tau / 8 + math.pi / 8
        k.box("glass", (3.28 * math.cos(a), 0.9 + 3.28 * math.sin(a), 7.1), (0.14, 0.7, 0.9), rz=a)
    k.ring("gold", (0, 0.9, 7.8), 3.55, 3.0, 0.3, 16)
    dome(k, "roof", (0, 0.9, 8.05), 3.3, 3.0)
    for i in range(8):
        a = i * math.tau / 8
        for j in range(5):
            t0, t1 = j / 5 * math.pi / 2, (j + 1) / 5 * math.pi / 2
            p0 = Vector((3.34 * math.cos(t0), 0, 3.04 * math.sin(t0)))
            p1 = Vector((3.34 * math.cos(t1), 0, 3.04 * math.sin(t1)))
            m = (p0 + p1) / 2
            k.box("gold", (m.x * math.cos(a), 0.9 + m.x * math.sin(a), 8.05 + m.z), ((p1 - p0).length + 0.05, 0.16, 0.16),
                  rz=a, ry=-math.atan2(p1.z - p0.z, p1.x - p0.x))
    k.cyl("white", (0, 0.9, 10.95), 0.6, 0.8, 8)
    k.cyl("gold", (0, 0.9, 11.75), 0.75, 0.9, 8, r2=0.0)
    k.ball("aether", (0, 0.9, 12.9), (0.32, 0.32, 0.46))
    # chests by the steps
    for sx in (-1, 1):
        x = sx * 5.6
        k.box("wood", (x, -5.0, 0.85), (1.3, 0.85, 0.7), bevel=0.06)
        k.box("woodLight", (x, -5.0, 1.32), (1.34, 0.89, 0.3), bevel=0.14)
        for dx in (-0.45, 0.45):
            k.box("gold", (x + dx, -5.0, 1.05), (0.12, 0.93, 0.95))
        k.box("gold", (x, -5.48, 1.1), (0.24, 0.08, 0.3))


def frustum(k, col, c, w, d, w2, d2, h):
    t = bmesh.new()
    a = [t.verts.new((sx * w / 2, sy * d / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    b = [t.verts.new((sx * w2 / 2, sy * d2 / 2, h)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t.faces.new(list(reversed(a)))
    t.faces.new(b)
    for i in range(4):
        t.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    k.add(col, t, Matrix.Translation(c))


def mannequin(k, x, y, z, dress, trim, long_=True):
    k.cyl("gold", (x, y, z), 0.32, 0.1, 10)
    k.cyl("gold", (x, y, z), 0.05, 0.7, 6)
    if long_:       # gown
        k.cyl(dress, (x, y, z + 0.35), 0.52, 0.95, 10, r2=0.2)
    else:           # coat and trousers
        for dx in (-0.12, 0.12):
            k.box("iron", (x + dx, y, z + 0.8), (0.18, 0.2, 0.9))
    k.box(dress, (x, y, z + 1.6), (0.52, 0.32, 0.66), bevel=0.1)
    k.box(trim, (x, y, z + 1.3), (0.55, 0.35, 0.1))
    for dx in (-0.36, 0.36):
        k.box(dress, (x + dx, y, z + 1.6), (0.16, 0.18, 0.6), bevel=0.05)
    k.cyl("cream", (x, y, z + 1.92), 0.08, 0.14, 8)
    k.ball("cream", (x, y, z + 2.24), (0.2, 0.2, 0.23), 2)


def boutique(k):
    """the clothing shop = the future Robux (cosmetics) shop: rose mansard roof, much gold, mannequins, red carpet"""
    k.box("stoneDark", (0, 0, 0.3), (11.4, 8.4, 0.6), bevel=0.1)
    k.box("stone", (0, -4.45, 0.15), (4.4, 0.8, 0.3), bevel=0.06)
    k.box("red", (0, -5.1, 0.04), (2.4, 2.2, 0.06))
    k.box("red", (0, -4.4, 0.33), (2.4, 0.85, 0.06))
    for sx in (-1, 1):
        k.box("gold", (sx * 1.25, -5.1, 0.07), (0.12, 2.2, 0.05))
        k.cyl("gold", (sx * 1.55, -5.9, 0), 0.09, 1.1, 8)
        k.ball("gold", (sx * 1.55, -5.9, 1.2), (0.16, 0.16, 0.16))
    k.box("white", (0, 0.35, 3.35), (10.8, 7.3, 5.5))
    for z in (0.75, 4.35, 6.1):
        k.box("gold", (0, 0.35, z), (11.1, 7.6, 0.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("white2", (sx * 5.35, 0.35 + sy * 3.6, 3.4), (0.6, 0.6, 5.5), bevel=0.1)
        # tall display bays with mannequins standing out in front
        x = sx * 3.35
        k.box("gold", (x, -3.36, 2.35), (3.5, 0.14, 3.2))
        k.box("glass", (x, -3.42, 2.3), (3.2, 0.1, 2.95))
        k.arch("gold", (x, -3.45, 3.85), 1.68, 0.2, 0.2, n=10)
        k.box("white2", (x, -4.0, 0.72), (3.5, 1.2, 0.3), bevel=0.06)
        k.box("gold", (x, -4.0, 0.9), (3.54, 1.24, 0.07))
    mannequin(k, -4.1, -4.0, 0.92, "red", "gold")
    mannequin(k, -2.6, -4.05, 0.92, "roofTeal2", "cream", False)
    mannequin(k, 2.6, -4.05, 0.92, "roof", "gold", False)
    mannequin(k, 4.1, -4.0, 0.92, "pink", "gold")
    # door
    k.box("gold", (0, -3.34, 2.0), (2.2, 0.14, 2.9))
    k.box("lamp", (0, -3.44, 1.95), (1.7, 0.08, 2.65))
    k.box("gold", (0, -3.5, 1.95), (0.09, 0.05, 2.65))
    k.arch("gold", (0, -3.45, 3.4), 1.12, 0.28, 0.3, n=10)
    # scalloped awning over the door
    for i in range(6):
        x = -1.5 + i * 0.6
        col = "roofRose" if i % 2 == 0 else "cream"
        k.box(col, (x, -4.05, 4.55), (0.62, 1.5, 0.14), rx=0.4)
        disc(k, col, (x, -4.72, 4.22), 0.3, 0.07, 12)
    for x in (-3.3, 0.0, 3.3):
        window(k, x, -3.3, 5.2, 1.1, 0.9)
    # mansard roof + gold cresting
    frustum(k, "roofRose", (0, 0.35, 6.2), 11.7, 8.2, 8.6, 5.2, 2.4)
    frustum(k, "roofRose2", (0, 0.35, 8.6), 8.9, 5.5, 5.0, 2.0, 1.0)
    for sx in (-1, 1):
        k.box("gold", (sx * 2.5, 0.35, 9.65), (0.16, 2.1, 0.16))
        k.ball("gold", (sx * 2.5, 0.35, 10.05), (0.18, 0.18, 0.34))
    for sy in (-1, 1):
        k.box("gold", (0, 0.35 + sy * 1.0, 9.65), (5.1, 0.16, 0.16))
    # front dormer with a big hanger emblem
    k.box("white", (0, -2.9, 7.35), (3.2, 1.6, 2.1))
    k.poly("roofRose", [(-2.0, 0), (2.0, 0), (0, 1.35)], 2.0,
           Matrix.Translation((0, -2.9, 8.4)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    disc(k, "gold", (0, -3.7, 7.35), 0.92, 0.1, 24)
    disc(k, "iron", (0, -3.8, 7.35), 0.74, 0.04, 24)
    k.box("gold", (0, -3.9, 7.05), (1.05, 0.07, 0.11))
    for sx in (-1, 1):
        k.box("gold", (sx * 0.27, -3.9, 7.27), (0.68, 0.07, 0.11), ry=sx * 0.68)
    k.box("gold", (0, -3.9, 7.62), (0.09, 0.07, 0.28))
    disc(k, "gold", (0, -3.86, 7.85), 0.15, 0.07, 12, ri=0.07)
    # a floating gem on top marks the premium shop
    k.cyl("gold", (0, 0.35, 9.6), 0.35, 0.9, 8, r2=0.1)
    k.cyl("aether", (0, 0.35, 11.3), 0.7, 0.8, 4, r2=0.0)
    k.cyl("aether", (0, 0.35, 10.55), 0.02, 0.75, 4, r2=0.7)
    for sx in (-1, 1):
        k.cyl("stone", (sx * 5.9, -3.9, 0), 0.5, 0.8, 8, r2=0.62)
        k.ball("hedge", (sx * 5.9, -3.9, 1.25), (0.6, 0.6, 0.65), 2, 0.1)
        k.ball("hedge", (sx * 5.9, -3.9, 2.05), (0.38, 0.38, 0.45), 2, 0.1)


def worldmarket(k):
    """World Market: a house-sized trading post - amber roof, globe sign, listing board, counter, a small airship vane"""
    k.box("stoneDark", (0, 0, 0.3), (8.6, 6.4, 0.6), bevel=0.1)
    k.box("white", (0, 0.2, 3.1), (8.0, 5.6, 5.0))
    for z in (0.75, 3.55, 5.6):
        k.box("wood", (0, 0.2, z), (8.3, 5.9, 0.26), bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("wood", (sx * 3.95, 0.2 + sy * 2.75, 3.1), (0.44, 0.44, 5.0), bevel=0.07)
    for x in (-2.5, 2.5):
        window(k, x, -2.6, 4.55, 1.0, 1.0)
    # open counter with goods and a pair of scales
    k.box("iron", (-1.5, -2.62, 2.1), (3.8, 0.1, 2.2))
    k.box("lamp", (-1.5, -2.66, 3.0), (3.4, 0.06, 0.25))
    k.box("woodLight", (-1.5, -3.15, 1.2), (4.2, 0.95, 1.2), bevel=0.08)
    k.box("gold", (-1.5, -3.15, 1.84), (4.3, 1.05, 0.1))
    k.cyl("gold", (-0.4, -3.2, 1.9), 0.06, 0.8, 6)
    k.box("gold", (-0.4, -3.2, 2.7), (1.2, 0.07, 0.07))
    for dx in (-0.55, 0.55):
        k.box("gold", (-0.4 + dx, -3.2, 2.45), (0.04, 0.04, 0.45))
        k.cyl("gold", (-0.4 + dx, -3.2, 2.17), 0.27, 0.07, 10)
    for i, c in enumerate(("red", "roofTeal2", "gold")):
        k.box(c, (-3.0 + i * 0.55, -3.2, 2.1), (0.42, 0.42, 0.42), rz=0.3 * i, bevel=0.07)
    for i in range(10):
        k.box("roofAmber" if i % 2 == 0 else "cream", (-3.42 + i * 0.427, -3.35, 3.35), (0.44, 1.25, 0.1), rx=0.38)
    # listing board with price slips
    k.box("wood", (2.4, -2.68, 2.1), (2.3, 0.16, 2.1), bevel=0.06)
    k.box("woodLight", (2.4, -2.78, 2.1), (2.0, 0.06, 1.8))
    for i, (dx, dz) in enumerate(((-0.6, 0.45), (0.05, 0.5), (0.62, 0.38), (-0.5, -0.3), (0.3, -0.38))):
        k.box("cream", (2.4 + dx, -2.84, 2.1 + dz), (0.46, 0.04, 0.58), ry=0.08 * (i % 3 - 1))
        k.box("red" if i % 2 else "roof", (2.4 + dx, -2.87, 2.35 + dz), (0.1, 0.04, 0.1))
    merge(k, lambda r: gable_roof(r, 8.0, 5.8, 0, 2.6, "roofAmber", "roofAmber2"), (0, 0.2, 5.72))
    # the world: a globe sign over the door side
    k.box("white", (0, -2.35, 6.5), (2.5, 1.1, 1.5))
    k.poly("roofAmber", [(-1.55, 0), (1.55, 0), (0, 1.0)], 1.4,
           Matrix.Translation((0, -2.35, 7.25)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    k.ball("roof2", (0, -2.95, 6.55), (0.62, 0.5, 0.62), 2)
    for dx, dz, w in ((-0.15, 0.2, 0.28), (0.2, -0.12, 0.22), (-0.2, -0.25, 0.16)):
        k.ball("leafLight", (dx, -3.36, 6.55 + dz), (w, 0.12, w * 0.8), 1, 0.25)
    disc(k, "gold", (0, -2.98, 6.55), 0.78, 0.07, 24, ri=0.68)
    # small airship on a mast (the trade ships)
    k.cyl("wood", (2.2, 0.2, 7.2), 0.1, 3.0, 6)
    k.ball("cream", (2.2, 0.2, 11.0), (1.5, 0.75, 0.75), 2)
    for x in (1.55, 2.85):
        k.ring("roofAmber", (x, 0.2, 11.0), 0.75, 0.66, 0.16, 16, M=Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.box("woodLight", (2.2, 0.2, 10.0), (1.4, 0.5, 0.32), bevel=0.14)
    k.poly("roofAmber", [(0, 0.45), (0.65, 0.75), (0.65, -0.75), (0, -0.45)], 0.07,
           Matrix.Translation((3.5, 0.2, 11.0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    # cargo
    crate_(k, 4.7, -2.4, 0.85, rz=0.15)
    crate_(k, 4.75, -2.35, 0.55, z=0.85, rz=-0.35)
    barrel_(k, -4.7, -2.4, 0.85)


def dawnhollow(script, fn_name, name):
    """build one prop with the FIRST TOWN's own script (shrine_v2 / village_v2) and return its meshes"""
    path = os.path.join(REPO, "Assets", "Blender", "scripts", script)
    src = open(path, encoding="utf-8").read().replace(r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE", REPO)
    src = src.split("\ncoll = reset_collection(COLL)")[0]         # definitions only: no scene reset, no preview
    ns = {"__name__": "dawnhollow"}
    exec(src, ns)
    tmp = bpy.data.collections.new("CAP_tmp")
    ns["coll"] = tmp
    made = ns[fn_name]()
    if hasattr(made, "finish"):
        made.finish()
    meshes = [ob.data for ob in tmp.objects]
    for ob in list(tmp.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(tmp)
    return meshes
