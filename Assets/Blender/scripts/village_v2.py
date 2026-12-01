"""
Aetherspire Online - Dawnhollow Village v2: every remaining structure in the chunky style of inn_v2.py
(same kit + shared palette). Run inside Blender -> collection "VillageV2".

Pieces (origin = ground centre, front = local -Y, metres; 2.85 studs/m in Roblox):
  Shop (potions, blue front-gable roof, teal awning + counter)   Tailor (red roof, blue awning, mannequin, fabric rack)
  Blacksmith (stone walls, slate roof, open forge shed)          HouseA / HouseB (2 storeys) / HouseC (front gable)
  Gate  WarpPedestal  Fountain  NoticeBoard  Stall1  Lamp  Bench  Props1  Props2
Each object is "<Piece>_<colour>". Every piece is laid out in a preview row; its building origin is stored on the
objects as the custom property "dh_origin" (export_building_glb.py subtracts it).
Also writes village_v2_meta.json: per piece colliders [(centre, size)] and FX anchors (metres, Blender local coords).
"""
import bpy, math, random, json, os
from mathutils import Vector, Matrix

DH_KIT_ONLY = True
exec(open(r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\scripts\inn_v2.py", encoding="utf-8").read(), globals())

random.seed(31)
PAL.update({
    "roofBlue": hexc("4F63A8"), "roofBlueDark": hexc("3F4F8E"), "roofSlate": hexc("5C6175"), "roofSlateDark": hexc("4A4E60"),
    "clothTeal": hexc("3FA7B5"), "clothCream": hexc("F4ECD8"), "clothRed": hexc("D9463E"), "paper": hexc("F5ECD0"),
    "water": hexc("5BB8F0"), "ember": hexc("FF7A2E"),
    "aetherTop": hexc("73E5FF"), "aetherCrystal": hexc("73E5FF"), "aetherShards": hexc("9BEEFF"), "aetherRunes": hexc("73E5FF"),
})
GLOW.update({"ember", "aetherTop", "aetherCrystal", "aetherShards", "aetherRunes"})
RED, BLUE, SLATE = ("roofRed", "roofRedDark"), ("roofBlue", "roofBlueDark"), ("roofSlate", "roofSlateDark")
COLL = "VillageV2"
META = {}


def new_kit(name):
    k = Kit(name)
    k.colliders, k.anchors = [], {}
    return k


def collider(k, c, s):
    k.colliders.append(([round(v, 3) for v in c], [round(v, 3) for v in s]))


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


# ---------------- shared building parts ----------------
def foundation(k, W, D, h, door_gap=None):
    k.box("stoneDark", (0, 0, h / 2), (W + 0.3, D + 0.3, h))
    for sy in (-1, 1):
        n = max(3, round((W + 0.4) / 0.95))
        for i in range(n):
            x = -(W + 0.4) / 2 + (i + 0.5) * (W + 0.4) / n
            if sy < 0 and door_gap and abs(x - door_gap[0]) < door_gap[1]:
                continue
            k.box("stone", (x, sy * (D / 2 + 0.18), h / 2 + random.uniform(-0.02, 0.03)),
                  ((W + 0.4) / n - 0.06, 0.45, h + random.uniform(0, 0.07)), rz(random.uniform(-3, 3)), bevel=0.05, jitter=0.03)
    for sx in (-1, 1):
        n = max(3, round((D + 0.4) / 0.95))
        for i in range(n):
            y = -(D + 0.4) / 2 + (i + 0.5) * (D + 0.4) / n
            k.box("stone", (sx * (W / 2 + 0.18), y, h / 2 + random.uniform(-0.02, 0.03)),
                  (0.45, (D + 0.4) / n - 0.06, h + random.uniform(0, 0.07)), rz(random.uniform(-3, 3)), bevel=0.05, jitter=0.03)


def quoins(k, W, D, z0, z1, blk=0.48):
    n = max(2, int((z1 - z0) / blk))
    hh = (z1 - z0) / n
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(n):
                a, b = (0.78, 0.55) if i % 2 == 0 else (0.55, 0.78)
                col = "stoneDark" if random.random() < 0.2 else "stone"
                k.box(col, (sx * (W / 2 + 0.07 - a / 2), sy * (D / 2 + 0.07 - b / 2), z0 + hh * (i + 0.5)), (a, b, hh - 0.04), bevel=0.05, jitter=0.03)


def faces(W, D):
    return {"F": Face((0, -D / 2, 0), (1, 0, 0), (0, -1, 0)), "B": Face((0, D / 2, 0), (-1, 0, 0), (0, 1, 0)),
            "L": Face((-W / 2, 0, 0), (0, -1, 0), (-1, 0, 0)), "R": Face((W / 2, 0, 0), (0, 1, 0), (1, 0, 0))}


def roof_and_gables(k, W, D, z, rise, axis, cols, eave=0.6, side=0.45, round_win=True, wall="plaster"):
    span, length = (D, W) if axis == "X" else (W, D)
    for e in (-1, 1):
        gable_wall(k, (0, 0), axis, span, length, z, rise, e, col=wall)
        if axis == "X":
            G = Face((e * (W / 2 - 0.08), 0, 0), (0, e, 0), (e, 0, 0))
        else:
            G = Face((0, e * (D / 2 - 0.08), 0), (-e, 0, 0), (0, e, 0))
        G.box(k, "wood", 0, z + 0.2, 0.1, span - 0.3, 0.12, 0.17)
        if round_win and rise > 1.3:
            round_window(k, G, 0, z + rise * 0.42, min(0.36, rise * 0.17))
    gable_roof(k, (0, 0), axis, span, length, z, rise, eave=eave, side=side, cols=cols)


def chimney(k, x, y, z0, z1, size=0.85):
    z = z0
    i = 0
    while z < z1 - 0.1:
        h = min(0.65 + random.uniform(-0.05, 0.05), z1 - z)
        s = size + random.uniform(-0.05, 0.07)
        k.box("stone" if i % 2 == 0 else "stoneDark", (x + random.uniform(-0.03, 0.03), y, z + h / 2), (s, s, h), rz(random.uniform(-5, 5)), bevel=0.05, jitter=0.03)
        z += h
        i += 1
    k.box("woodLight", (x, y, z - 0.35), (size + 0.14, size + 0.14, 0.14), bevel=0.02)
    k.box("stoneDark", (x, y, z + 0.09), (size + 0.26, size + 0.26, 0.2), bevel=0.04)
    k.box("iron", (x, y, z + 0.2), (size * 0.6, size * 0.6, 0.04))
    return z + 0.25


def sign(k, F, u, z, icon):
    """Hanging sign sticking out of the wall (board perpendicular to the wall) with a chunky icon on both faces."""
    F.box(k, "wood", u, z, 0.55, 0.13, 1.15, 0.15, bevel=0.02)
    F.box(k, "wood", u, z - 0.28, 0.1, 0.11, 0.11, 0.52)
    for o in (0.28, 0.9):
        F.box(k, "iron", u, z - 0.15, o, 0.04, 0.04, 0.2)
    zc = z - 0.6
    F.box(k, "wood", u, zc, 0.6, 0.1, 1.04, 0.76, bevel=0.03)
    F.box(k, "woodLight", u, zc, 0.6, 0.15, 0.9, 0.62, bevel=0.03)

    def ib(col, o, dz, s_n, s_z):
        F.box(k, col, u, zc + dz, 0.6 + o, 0.21, s_n, s_z, bevel=0.015)
    if icon == "potion":
        ib("clothRed", 0, -0.06, 0.3, 0.28)
        ib("glass", 0, 0.14, 0.1, 0.14)
        ib("woodLight", 0, 0.24, 0.13, 0.06)
    elif icon == "anvil":
        ib("iron", 0, 0.08, 0.5, 0.1)
        ib("iron", 0, -0.03, 0.16, 0.14)
        ib("iron", 0, -0.14, 0.36, 0.08)
    elif icon == "shirt":
        ib("accentBlue", 0, -0.04, 0.28, 0.32)
        for s in (-1, 1):
            ib("accentBlue", s * 0.2, 0.08, 0.12, 0.12)
    elif icon == "board":
        ib("paper", 0, 0, 0.5, 0.36)


def awning(k, F, u, z_top, width, depth, drop, cols, stripes=6):
    """Striped cloth awning off a wall face, with scalloped front flaps."""
    for i in range(stripes):
        u0 = u - width / 2 + i * width / stripes
        u1 = u0 + width / stripes
        P0, P1 = F.p(u0, z_top, 0.0), F.p(u1, z_top, 0.0)
        P2, P3 = F.p(u1, z_top - drop, depth), F.p(u0, z_top - drop, depth)
        k.hexa(cols[i % 2], [P0, P1, P2, P3], Vector((0, 0, 0.07)))
        F.box(k, cols[i % 2], (u0 + u1) / 2, z_top - drop - 0.14, depth + 0.02, u1 - u0 - 0.02, 0.05, 0.3)
    F.box(k, "wood", u, z_top + 0.04, 0.08, width + 0.1, 0.16, 0.14)
    for s in (-1, 1):
        F.box(k, "iron", u + s * (width / 2 - 0.1), z_top - drop / 2, depth / 2, 0.05, depth, 0.05)


def bottle(k, c, col, r=0.08):
    k.gem(col, c, (r, r, r * 1.15), segs=6, rings=4)
    k.box("glass", (c[0], c[1], c[2] + r * 1.25), (r * 0.6, r * 0.6, r * 0.7))
    k.box("woodLight", (c[0], c[1], c[2] + r * 1.75), (r * 0.7, r * 0.7, r * 0.35))


def barrel(k, x, y, s=1.0):
    k.cyl("woodLight", (x, y, 0), 0.32 * s, 0.82 * s)
    for z in (0.14, 0.62):
        k.ring("iron", (x, y, z * s), 0.34 * s, 0.3 * s, 0.07)
    k.cyl("wood", (x, y, 0.82 * s), 0.28 * s, 0.03)


def crate(k, x, y, s=0.62, rot=0.0, z=0.0):
    k.box("woodLight", (x, y, z + s / 2), (s, s, s), rz(rot), bevel=0.04)
    for a in (-1, 1):
        k.box("wood", (x, y, z + s / 2), (s + 0.02, s + 0.02, 0.08), rz(rot) @ Matrix.Rotation(a * math.radians(45), 4, "Y"))


def flower_tub(k, x, y, r=0.34):
    k.cyl("woodLight", (x, y, 0), r, 0.42, segs=8)
    k.ring("iron", (x, y, 0.28), r + 0.02, r - 0.02, 0.06)
    k.gem("leaf", (x, y, 0.62), (r + 0.06, r + 0.06, 0.34), segs=7, rings=4)
    for j in range(4):
        a = j * math.pi / 2 + 0.4
        k.gem("flowerPink" if j % 2 else "flowerYellow", (x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, 0.84), (0.09, 0.09, 0.07), segs=5, rings=3)


# ---------------- buildings ----------------
def build_shop():
    k = new_kit("Shop")
    W, D, H, fl, rise = 5.6, 4.6, 3.0, 0.4, 2.3
    foundation(k, W, D, fl, door_gap=(-1.7, 0.7))
    k.box("plaster", (0, 0, fl + H / 2), (W, D, H), bevel=0.03)
    quoins(k, W, D, fl, fl + H)
    k.box("wood", (0, 0, fl + H - 0.06), (W + 0.1, D + 0.1, 0.18), bevel=0.02)
    roof_and_gables(k, W, D, fl + H, rise, "Y", BLUE, eave=0.6, side=0.5)
    f = faces(W, D)
    door(k, f["F"], -1.7, fl, w=1.2, h=1.75)
    k.box("stone", f["F"].p(-1.7, 0.2, 0.45), (1.7, 0.6, 0.4), bevel=0.04, jitter=0.02)
    window(k, f["F"], 0.95, fl + 0.9, 1.8, 1.15)
    awning(k, f["F"], 0.95, fl + 2.75, 2.6, 1.25, 0.5, ("clothTeal", "clothCream"))
    # counter with potions under the awning
    cy = -D / 2 - 0.72
    k.box("woodLight", (0.95, cy, 0.48), (2.3, 0.6, 0.96), bevel=0.04)
    k.box("wood", (0.95, cy, 0.99), (2.42, 0.7, 0.08))
    for i, col in enumerate(("clothRed", "accentBlue", "leaf", "clothRed", "accentBlue", "flowerYellow")):
        bottle(k, (0.05 + i * 0.36, cy + random.uniform(-0.1, 0.1), 1.12), col, 0.075 + 0.02 * (i % 2))
    sign(k, f["L"], 1.0, fl + 2.55, "potion")
    for e in ("L", "R"):
        window(k, f[e], -0.4 if e == "L" else 0.4, fl + 1.0, 0.9, 0.85, shutters="clothTeal", flowerbox=True)
    for u in (-1.2, 1.2):
        window(k, f["B"], u, fl + 1.0, 0.8, 0.8)
    crate(k, W / 2 + 0.75, -1.2, 0.62, 12)
    crate(k, W / 2 + 0.7, -1.2, 0.45, -8, z=0.62)
    barrel(k, W / 2 + 0.8, -0.3)
    flower_tub(k, -0.65, -D / 2 - 0.65)
    collider(k, (0, 0, (fl + H + rise) / 2), (W + 0.5, D + 0.5, fl + H + rise))
    collider(k, (0.95, cy, 0.5), (2.4, 0.7, 1.0))
    collider(k, (W / 2 + 0.75, -0.75, 0.6), (0.9, 1.8, 1.2))
    return k


def build_tailor():
    k = new_kit("Tailor")
    W, D, H, fl, rise = 5.2, 4.4, 2.9, 0.4, 2.0
    foundation(k, W, D, fl, door_gap=(0, 0.7))
    k.box("plaster", (0, 0, fl + H / 2), (W, D, H), bevel=0.03)
    quoins(k, W, D, fl, fl + H)
    k.box("wood", (0, 0, fl + H - 0.06), (W + 0.1, D + 0.1, 0.18), bevel=0.02)
    f = faces(W, D)
    for u in (-W / 2 + 0.1, W / 2 - 0.1):
        pass
    roof_and_gables(k, W, D, fl + H, rise, "X", RED, eave=0.65, side=0.45)
    door(k, f["F"], 0, fl, w=1.2, h=1.75)
    k.box("stone", f["F"].p(0, 0.2, 0.45), (1.7, 0.6, 0.4), bevel=0.04, jitter=0.02)
    for u in (-1.6, 1.6):
        window(k, f["F"], u, fl + 0.95, 1.0, 0.95, flowerbox=True)
    awning(k, f["F"], 0, fl + 2.8, 4.6, 0.95, 0.42, ("accentBlue", "clothCream"), stripes=8)
    sign(k, f["R"], -1.0, fl + 2.5, "shirt")
    for e in ("L", "R"):
        window(k, f[e], 0.5 if e == "L" else -0.3, fl + 1.0, 0.85, 0.8, shutters="accentBlue")
    for u in (-1.2, 1.2):
        window(k, f["B"], u, fl + 1.0, 0.8, 0.8)
    # mannequin in front
    mx, my = -1.75, -D / 2 - 1.05
    k.cyl("stoneDark", (mx, my, 0), 0.3, 0.1, segs=8)
    k.box("iron", (mx, my, 0.5), (0.07, 0.07, 0.9))
    k.cyl("accentBlue", (mx, my, 0.9), 0.24, 0.66, r_top=0.32, segs=8)
    k.cyl("gold", (mx, my, 1.55), 0.33, 0.07, segs=8)
    k.gem("woodLight", (mx, my, 1.8), (0.17, 0.17, 0.19), segs=6, rings=4)
    k.box("clothRed", (mx + 0.34, my, 1.15), (0.12, 0.32, 0.6), bevel=0.02)
    # fabric bolt rack
    rx, ry = 1.75, -D / 2 - 1.0
    for s in (-1, 1):
        k.box("wood", (rx + s * 0.55, ry, 0.5), (0.1, 0.4, 1.0))
    k.box("woodLight", (rx, ry, 0.42), (1.2, 0.45, 0.08))
    for i, col in enumerate(("clothRed", "clothTeal", "flowerYellow", "accentBlue")):
        k.cyl(col, (rx - 0.42 + i * 0.28, ry, 0.46), 0.12, 0.42, segs=8)
    for i, col in enumerate(("clothCream", "flowerPink", "leaf")):
        k.cyl(col, (rx - 0.3 + i * 0.3, ry, 0.96), 0.12, 0.4, segs=8)
    k.box("wood", (rx, ry, 0.94), (1.2, 0.4, 0.06))
    collider(k, (0, 0, (fl + H + rise) / 2), (W + 0.5, D + 0.5, fl + H + rise))
    collider(k, (mx, my, 1.0), (0.7, 0.7, 2.0))
    collider(k, (rx, ry, 0.65), (1.3, 0.5, 1.3))
    return k


def build_blacksmith():
    k = new_kit("Blacksmith")
    W, D, H, fl, rise = 5.0, 4.4, 2.9, 0.4, 2.0
    foundation(k, W, D, fl, door_gap=(-1.2, 0.75))
    # rough stone walls: stacked courses of chunky blocks over a dark core
    k.box("stoneDark", (0, 0, fl + H / 2), (W - 0.1, D - 0.1, H))
    rows = 5
    for r in range(rows):
        z = fl + (r + 0.5) * H / rows
        off = 0.35 if r % 2 else 0.0
        for side, (L, fixed, ax) in {"F": (W, -D / 2, "x"), "B": (W, D / 2, "x"), "L": (D, -W / 2, "y"), "R": (D, W / 2, "y")}.items():
            n = int(L / 0.85)
            for i in range(n + 1):
                a = -L / 2 + off + i * L / n
                b = min(a + L / n, L / 2)
                a = max(a, -L / 2)
                if b - a < 0.2:
                    continue
                m = (a + b) / 2
                c = (m, fixed, z) if ax == "x" else (fixed, m, z)
                s = (b - a - 0.05, 0.2, H / rows - 0.05) if ax == "x" else (0.2, b - a - 0.05, H / rows - 0.05)
                k.box("stone" if random.random() < 0.8 else "stoneDark", c, s, bevel=0.04, jitter=0.03)
    k.box("wood", (0, 0, fl + H - 0.06), (W + 0.15, D + 0.15, 0.2), bevel=0.02)
    roof_and_gables(k, W, D, fl + H, rise, "X", SLATE, eave=0.6, side=0.4, wall="plaster")
    f = faces(W + 0.2, D + 0.2)
    door(k, f["F"], -1.2, fl, w=1.2, h=1.75)
    k.box("stone", f["F"].p(-1.2, 0.2, 0.45), (1.7, 0.6, 0.4), bevel=0.04, jitter=0.02)
    window(k, f["F"], 1.1, fl + 1.0, 1.0, 0.9, keystone=True)
    window(k, f["L"], 0, fl + 1.0, 0.9, 0.85, keystone=True)
    window(k, f["B"], 0, fl + 1.0, 0.9, 0.85, keystone=True)
    sign(k, f["F"], -2.35, fl + 2.55, "anvil")
    # open forge shed on +X
    x0, x1 = W / 2 + 0.1, W / 2 + 3.0
    for y in (-1.9, 1.9):
        k.box("wood", (x1 - 0.12, y, 1.4), (0.26, 0.26, 2.8), bevel=0.03)
        k.box("stone", (x1 - 0.12, y, 0.2), (0.45, 0.45, 0.4), bevel=0.04)
    k.box("wood", (x1 - 0.12, 0, 2.75), (0.26, 4.1, 0.24), bevel=0.03)
    P = Vector((x0, 0, fl + H + 0.1))
    a = math.atan2((fl + H + 0.1) - 2.75, x1 + 0.35 - x0)
    Ls = (x1 + 0.4 - x0) / math.cos(a)
    tile_plane(k, P, Vector((0, 1, 0)), Vector((math.cos(a), 0, -math.sin(a))), Vector((math.sin(a), 0, math.cos(a))), 2.35, Ls,
               deck_t=0.2, tw=0.8, row=0.55, cols=SLATE)
    k.box("stoneDark", (x0 + 1.45, 0, 0.05), (2.9, 4.0, 0.1), jitter=0.02)
    # forge (glowing), chimney, anvil, quench barrel, weapon rack
    fx, fy = x0 + 0.85, 1.05
    k.box("stone", (fx, fy, 0.5), (1.5, 1.4, 1.0), bevel=0.06, jitter=0.03)
    k.box("stoneDark", (fx, fy, 1.03), (1.6, 1.5, 0.08), bevel=0.02)
    k.box("ember", (fx, fy, 1.1), (1.05, 0.95, 0.08))
    for i in range(5):
        k.gem("ember", (fx + random.uniform(-0.35, 0.35), fy + random.uniform(-0.3, 0.3), 1.16), (0.12, 0.12, 0.08), segs=5, rings=3)
    top = chimney(k, fx, fy + 0.45, 1.1, 5.6, size=0.8)
    k.anchors["Forge_Fire"] = [fx, fy, 1.2]
    k.anchors["ChimneySmoke1"] = [fx, fy + 0.45, top + 0.2]
    ax, ay = x0 + 1.85, -0.55
    k.box("wood", (ax, ay, 0.3), (0.55, 0.55, 0.6), bevel=0.04)
    k.box("iron", (ax, ay, 0.7), (0.26, 0.32, 0.2))
    k.box("iron", (ax, ay, 0.88), (0.4, 0.8, 0.17), bevel=0.02)
    k.gem("iron", (ax, ay - 0.52, 0.88), (0.09, 0.2, 0.07), segs=4, rings=4)
    k.box("iron", (ax + 0.05, ay + 0.15, 1.0), (0.06, 0.5, 0.06), rz(25))
    barrel(k, x1 - 0.55, -1.45)
    k.cyl("water", (x1 - 0.55, -1.45, 0.74), 0.28, 0.06)
    k.box("wood", (x0 + 0.2, -1.2, 1.45), (0.12, 1.7, 0.12))
    for i in range(3):
        k.box("iron", (x0 + 0.25, -1.75 + i * 0.55, 1.15), (0.06, 0.1, 1.05))
        k.box("gold", (x0 + 0.25, -1.75 + i * 0.55, 1.62), (0.08, 0.26, 0.06))
    collider(k, (0, 0, (fl + H + rise) / 2), (W + 0.5, D + 0.5, fl + H + rise))
    collider(k, (fx, fy, 0.9), (1.6, 1.5, 1.8))
    collider(k, (ax, ay, 0.5), (0.6, 0.9, 1.0))
    collider(k, (x1 - 0.12, 0, 1.4), (0.4, 4.2, 2.8))
    return k


def build_house(name, W, D, H, cols, rise, axis="X", H2=0.0, chim=None, smoke=None, extras=None):
    k = new_kit(name)
    fl = 0.4
    foundation(k, W, D, fl, door_gap=(0, 0.6))
    k.box("plaster", (0, 0, fl + H / 2), (W, D, H), bevel=0.03)
    quoins(k, W, D, fl, fl + H)
    top = fl + H
    W2, D2 = W, D
    if H2:
        k.box("wood", (0, 0, top + 0.11), (W + 0.12, D + 0.5, 0.22), bevel=0.03)
        W2, D2 = W, D + 0.4
        k.box("plaster", (0, 0, top + 0.22 + H2 / 2), (W2, D2, H2), bevel=0.03)
        for sy in (-1, 1):
            for x in (-W / 2 + 0.5, W / 2 - 0.5):
                k.box("wood", (x, sy * (D / 2 + 0.1), top - 0.1), (0.2, 0.38, 0.38), Matrix.Rotation(math.radians(45), 4, "X"), bevel=0.02)
        top = top + 0.22 + H2
    k.box("wood", (0, 0, top - 0.06), (W2 + 0.1, D2 + 0.1, 0.18), bevel=0.02)
    roof_and_gables(k, W2, D2, top, rise, axis, cols, eave=0.55, side=0.4)
    f = faces(W, D)
    door(k, f["F"], 0, fl, w=1.1, h=1.65)
    k.box("stone", f["F"].p(0, 0.2, 0.45), (1.6, 0.6, 0.4), bevel=0.04, jitter=0.02)
    for u in (-W * 0.31, W * 0.31):
        window(k, f["F"], u, fl + 0.95, 0.78, 0.8, flowerbox=True)
    shut = cols[0] if cols != RED else "accentBlue"
    for e in ("L", "R"):
        window(k, f[e], 0, fl + 1.0, 0.75, 0.75, shutters=shut)
    window(k, f["B"], 0, fl + 1.0, 0.75, 0.75)
    lantern(k, f["F"], 0.85, fl + 1.75)
    if H2:
        fu = faces(W2, D2)
        z2 = fl + H + 0.22
        for u in (-W * 0.3, W * 0.3):
            window(k, fu["F"], u, z2 + 0.45, 0.72, 0.68, flowerbox=True)
        for u in (-W2 / 2 + 0.12, 0, W2 / 2 - 0.12):
            fu["F"].box(k, "wood", u, z2 + H2 / 2, 0.04, 0.22, 0.15, H2)
        for s in (-1, 1):
            brace(k, fu["F"], s * 0.15, z2 + 0.1, s * (W2 / 2 - 0.3), top - 0.2)
        banner(k, fu["F"], 0, top - 0.25, 1.0)
    if chim is not None:
        ztop = chimney(k, chim[0], chim[1], top - 0.6, top + rise + 0.8, size=0.75)
        if smoke:
            k.anchors[smoke] = [chim[0], chim[1], ztop + 0.2]
    if extras:
        extras(k, W, D)
    hgt = top + rise
    collider(k, (0, 0, hgt / 2), (W2 + 0.5, D2 + 0.5, hgt))
    return k


def house_a_extras(k, W, D):
    # little fenced flower bed + bench
    for x in (-W / 2 - 0.3, -W / 2 + 1.0):
        k.box("wood", (x, -D / 2 - 1.15, 0.35), (0.12, 0.12, 0.7))
    for z in (0.3, 0.55):
        k.box("woodLight", (-W / 2 + 0.35, -D / 2 - 1.15, z), (1.45, 0.06, 0.1))
    for i in range(4):
        x = -W / 2 - 0.1 + i * 0.35
        k.gem("leaf", (x, -D / 2 - 0.75, 0.18), (0.2, 0.2, 0.18), segs=6, rings=3)
        k.gem("flowerPink" if i % 2 else "flowerYellow", (x, -D / 2 - 0.75, 0.36), (0.09, 0.09, 0.07), segs=5, rings=3)
    flower_tub(k, W / 2 - 0.2, -D / 2 - 0.7, 0.3)


def house_b_extras(k, W, D):
    barrel(k, W / 2 + 0.55, -0.6)
    crate(k, W / 2 + 0.6, 0.25, 0.55, 15)
    flower_tub(k, -0.95, -D / 2 - 0.7, 0.3)


def house_c_extras(k, W, D):
    # woodpile on the side
    for i in range(3):
        for j in range(4 - i):
            k.cyl("woodLight", (W / 2 + 0.45, -0.9 + j * 0.42 + i * 0.21, 0.2 + i * 0.36), 0.18, 0.05, segs=6)
    for j in range(4):
        for i in range(3 - (j % 2)):
            pass
    k.box("wood", (W / 2 + 0.45, -0.25, 0.6), (0.5, 1.9, 0.08))
    for i in range(6):
        k.box("woodLight", (W / 2 + 0.45, -1.0 + i * 0.3, 0.3), (0.36, 0.26, 0.5), rz(random.uniform(-6, 6)), bevel=0.03)
    flower_tub(k, 0.95, -D / 2 - 0.7, 0.3)


def build_gate():
    k = new_kit("Gate")
    for s in (-1, 1):
        x = s * 2.7
        z = 0
        for i in range(6):
            h = 0.66
            sz = 0.95 - i * 0.02 + random.uniform(-0.03, 0.03)
            k.box("stone" if i % 2 == 0 else "stoneDark", (x, 0, z + h / 2), (sz, sz, h - 0.03), rz(random.uniform(-4, 4)), bevel=0.06, jitter=0.03)
            z += h
        k.box("stoneDark", (x, 0, z + 0.1), (1.15, 1.15, 0.22), bevel=0.04)
        k.box("stone", (x, -0.6, 0.25), (1.2, 0.5, 0.5), bevel=0.05, jitter=0.02)
        F = Face((x, -0.48, 0), (1, 0, 0), (0, -1, 0))
        lantern(k, F, 0, 2.45)
    k.box("woodLight", (0, 0, 4.15), (6.9, 0.62, 0.52), bevel=0.05)
    for x in (-2.0, -0.7, 0.7, 2.0):
        k.box("iron", (x, -0.33, 4.15), (0.13, 0.06, 0.13))
    for s in (-1, 1):
        k.box("wood", (s * 1.95, 0, 3.6), (0.18, 0.4, 0.9), Matrix.Rotation(math.radians(s * -40), 4, "Y"), bevel=0.02)
    gable_roof(k, (0, 0), "X", 1.3, 6.6, 4.42, 0.85, eave=0.3, side=0.3, cols=RED, tw=0.75, row=0.5)
    pts = [(-0.85, 0), (-0.85, -1.05), (0, -0.78), (0.85, -1.05), (0.85, 0)]
    k.prism("accentBlue", pts, 0.06, basisM(Vector((1, 0, 0)), UP, Vector((0, -1, 0)), (0, -0.35, 3.9)))
    k.box("gold", (0, -0.39, 3.86), (1.72, 0.04, 0.1))
    k.box("gold", (0, -0.39, 3.42), (0.3, 0.04, 0.3), Matrix.Rotation(math.pi / 4, 4, "Y"))
    k.box("aether", (0, -0.42, 3.42), (0.16, 0.04, 0.16), Matrix.Rotation(math.pi / 4, 4, "Y"))
    k.anchors["Gate_Light"] = [0, -0.6, 2.6]
    return k


def build_warp():
    k = new_kit("WarpPedestal")
    for r, z0, h, col in ((2.05, 0.0, 0.3, "stone"), (1.65, 0.3, 0.22, "stoneDark")):
        k.cyl("stoneDark" if col == "stone" else "stone", (0, 0, z0), r - 0.1, h, segs=8)
        n = 12
        for i in range(n):
            a = (i + 0.5) * 2 * math.pi / n
            L = 2 * r * math.sin(math.pi / n) * 0.97
            k.box(col, (math.cos(a) * (r - 0.18), math.sin(a) * (r - 0.18), z0 + h / 2), (0.38, L, h + random.uniform(0, 0.04)), rz(math.degrees(a)), bevel=0.04, jitter=0.02)
    k.ring("aetherRunes", (0, 0, 0.52), 1.42, 1.28, 0.03, segs=16)
    k.ring("aetherRunes", (0, 0, 0.52), 0.72, 0.62, 0.03, segs=12)
    for i in range(6):
        a = i * math.pi / 3
        k.box("aetherRunes", (math.cos(a) * 1.0, math.sin(a) * 1.0, 0.535), (0.26, 0.07, 0.03), rz(math.degrees(a)))
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        px, py = math.cos(a) * 1.75, math.sin(a) * 1.75
        z = 0.3
        for j in range(3):
            h = 0.44
            k.box("stone" if j % 2 == 0 else "stoneDark", (px, py, z + h / 2), (0.46 - j * 0.03, 0.46 - j * 0.03, h - 0.03), rz(math.degrees(a) + random.uniform(-6, 6)), bevel=0.05, jitter=0.02)
            z += h
        k.box("stoneDark", (px, py, z + 0.07), (0.56, 0.56, 0.14), rz(math.degrees(a)), bevel=0.03)
        k.box("gold", (px, py, z - 0.5), (0.5, 0.5, 0.06), rz(math.degrees(a)))
        k.gem("aether", (px, py, z + 0.36), (0.12, 0.12, 0.22), segs=4, rings=4)
    k.gem("aetherCrystal", (0, 0, 2.3), (0.4, 0.4, 0.8), segs=6, rings=4)
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        k.gem("aetherShards", (math.cos(a) * 0.78, math.sin(a) * 0.78, 2.05 + 0.15 * (i % 2)), (0.08, 0.08, 0.17), segs=4, rings=4)
    return k


def build_fountain():
    k = new_kit("Fountain")
    n = 12
    for i in range(n):
        a = (i + 0.5) * 2 * math.pi / n
        L = 2 * 2.4 * math.sin(math.pi / n) * 0.98
        k.box("stone", (math.cos(a) * 2.2, math.sin(a) * 2.2, 0.33), (0.42, L, 0.66 + random.uniform(0, 0.04)), rz(math.degrees(a)), bevel=0.05, jitter=0.02)
        k.box("stoneDark", (math.cos(a) * 2.2, math.sin(a) * 2.2, 0.72), (0.52, L + 0.02, 0.12), rz(math.degrees(a)), bevel=0.03)
    k.cyl("stoneDark", (0, 0, 0), 2.05, 0.15, segs=12)
    k.cyl("water", (0, 0, 0.15), 2.02, 0.36, segs=12)
    k.cyl("stone", (0, 0, 0.5), 0.42, 0.75, segs=8, r_top=0.34)
    k.ring("gold", (0, 0, 0.92), 0.4, 0.33, 0.08, segs=8)
    k.cyl("stoneDark", (0, 0, 1.25), 0.3, 0.32, segs=8, r_top=0.42)
    for i in range(8):
        a = (i + 0.5) * math.pi / 4
        k.box("stone", (math.cos(a) * 0.86, math.sin(a) * 0.86, 1.72), (0.26, 0.72, 0.28), rz(math.degrees(a)), bevel=0.04)
    k.cyl("stoneDark", (0, 0, 1.55), 0.84, 0.1, segs=8)
    k.cyl("water", (0, 0, 1.64), 0.78, 0.2, segs=8)
    k.cyl("stone", (0, 0, 1.8), 0.16, 0.5, segs=6)
    k.ring("gold", (0, 0, 2.25), 0.26, 0.16, 0.08, segs=6)
    k.gem("aetherTop", (0, 0, 2.75), (0.26, 0.26, 0.45), segs=6, rings=4)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        k.box("water", (math.cos(a) * 1.02, math.sin(a) * 1.02, 1.15), (0.34, 0.07, 0.95), rz(math.degrees(a) + 90))
    return k


def build_notice():
    k = new_kit("NoticeBoard")
    for s in (-1, 1):
        k.box("wood", (s * 0.95, 0, 1.15), (0.2, 0.2, 2.3), bevel=0.03)
        k.box("stone", (s * 0.95, 0, 0.15), (0.4, 0.4, 0.3), bevel=0.04)
    k.box("wood", (0, 0, 1.5), (2.05, 0.14, 1.2), bevel=0.03)
    k.box("woodLight", (0, -0.04, 1.5), (1.85, 0.1, 1.02), bevel=0.02)
    gable_roof(k, (0, 0), "X", 0.6, 2.2, 2.2, 0.38, eave=0.18, side=0.12, cols=BLUE, tw=0.6, row=0.4, deck_t=0.12)
    for x, z, r, c in ((-0.55, 1.68, 5, "paper"), (0.05, 1.75, -6, "paper"), (0.58, 1.55, 3, "flowerYellow"), (-0.3, 1.22, -3, "paper"), (0.38, 1.18, 7, "clothCream")):
        k.box(c, (x, -0.11, z), (0.4, 0.03, 0.34), Matrix.Rotation(math.radians(r), 4, "Y"))
        k.box("clothRed", (x, -0.13, z + 0.13), (0.05, 0.03, 0.05))
    collider(k, (0, 0, 1.1), (2.2, 0.45, 2.2))
    return k


def build_stall():
    k = new_kit("Stall1")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("wood", (sx * 1.05, sy * 0.62, 1.15), (0.14, 0.14, 2.3), bevel=0.02)
    k.box("woodLight", (0, -0.2, 0.46), (2.1, 0.85, 0.92), bevel=0.04)
    k.box("wood", (0, -0.2, 0.95), (2.24, 0.98, 0.08))
    for i in range(6):
        x0 = -1.25 + i * 2.5 / 6
        q = [Vector((x0, 0.8, 2.35)), Vector((x0 + 2.5 / 6, 0.8, 2.35)), Vector((x0 + 2.5 / 6, -0.95, 1.98)), Vector((x0, -0.95, 1.98))]
        col = "clothTeal" if i % 2 == 0 else "clothCream"
        k.hexa(col, q, Vector((0, 0, 0.06)))
        k.box(col, (x0 + 2.5 / 12, -0.96, 1.86), (2.5 / 6 - 0.02, 0.05, 0.26))
    for j, (col, x) in enumerate((("clothRed", -0.65), ("flowerYellow", -0.05), ("leaf", 0.55))):
        crate(k, x, -0.25, 0.5, random.uniform(-6, 6), z=0.99)
        for m in range(4):
            k.gem(col, (x - 0.12 + (m % 2) * 0.24, -0.25 - 0.1 + (m // 2) * 0.2, 1.55), (0.11, 0.11, 0.1), segs=6, rings=4)
    crate(k, 1.45, 0.2, 0.55, 20)
    barrel(k, -1.5, 0.3, 0.9)
    collider(k, (0, -0.1, 0.5), (2.3, 1.1, 1.0))
    return k


def build_lamp():
    k = new_kit("Lamp")
    k.box("stone", (0, 0, 0.14), (0.55, 0.55, 0.28), bevel=0.05, jitter=0.02)
    k.box("stoneDark", (0, 0, 0.32), (0.4, 0.4, 0.1), bevel=0.02)
    k.cyl("iron", (0, 0, 0.36), 0.08, 2.1, segs=6)
    k.ring("gold", (0, 0, 1.2), 0.11, 0.07, 0.06, segs=6)
    k.box("iron", (0, -0.24, 2.42), (0.07, 0.55, 0.07))
    k.box("iron", (0, -0.12, 2.25), (0.05, 0.3, 0.05), Matrix.Rotation(math.radians(40), 4, "X"))
    c = Vector((0, -0.45, 2.04))
    k.box("iron", c + UP * 0.22, (0.38, 0.38, 0.07))
    k.box("iron", c - UP * 0.2, (0.32, 0.32, 0.07))
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("iron", c + Vector((sx * 0.14, sy * 0.14, 0)), (0.04, 0.04, 0.4))
    k.box("lampglow", c, (0.24, 0.24, 0.32))
    k.pyramid("iron", c + UP * 0.25, 0.22, 0.2)
    k.gem("iron", c + UP * 0.5, (0.05, 0.05, 0.06), segs=4, rings=3)
    return k


def build_bench():
    k = new_kit("Bench")
    k.box("woodLight", (0, 0, 0.45), (1.7, 0.5, 0.09), bevel=0.02)
    k.box("woodLight", (0, 0.24, 0.78), (1.7, 0.07, 0.3), Matrix.Rotation(math.radians(-10), 4, "X"), bevel=0.02)
    for s in (-1, 1):
        k.box("stone", (s * 0.68, 0, 0.22), (0.2, 0.46, 0.44), bevel=0.04)
        k.box("wood", (s * 0.68, 0.24, 0.62), (0.1, 0.08, 0.4))
    return k


def build_props(name, items):
    k = new_kit(name)
    for kind, x, y, extra in items:
        if kind == "barrel":
            barrel(k, x, y)
        elif kind == "crate":
            crate(k, x, y, 0.6, extra)
        elif kind == "sack":
            k.gem("clothCream", (x, y, 0.3), (0.3, 0.26, 0.32), segs=7, rings=4)
            k.box("woodLight", (x, y, 0.62), (0.1, 0.1, 0.1))
    collider(k, (0, 0, 0.45), (1.8, 1.8, 0.9))
    return k


# ---------------- build all, laid out in a preview row ----------------
coll = reset_collection(COLL)
BUILDERS = [
    ("Shop", build_shop), ("Tailor", build_tailor), ("Blacksmith", build_blacksmith),
    ("HouseA", lambda: build_house("HouseA", 3.9, 3.3, 2.7, RED, 1.9, "X", extras=house_a_extras)),
    ("HouseB", lambda: build_house("HouseB", 4.4, 3.5, 2.6, BLUE, 2.0, "X", H2=2.2, chim=(1.3, 0.9), smoke="ChimneySmoke4", extras=house_b_extras)),
    ("HouseC", lambda: build_house("HouseC", 3.6, 3.4, 2.7, RED, 2.0, "Y", chim=(-1.0, 0.8), extras=house_c_extras)),
    ("Gate", build_gate), ("WarpPedestal", build_warp), ("Fountain", build_fountain), ("NoticeBoard", build_notice),
    ("Stall1", build_stall), ("Lamp", build_lamp), ("Bench", build_bench),
    ("Props1", lambda: build_props("Props1", [("barrel", -0.4, 0.3, 0), ("barrel", 0.3, 0.45, 0), ("crate", 0.1, -0.45, 12)])),
    ("Props2", lambda: build_props("Props2", [("crate", -0.3, 0.1, -8), ("crate", 0.35, 0.3, 20), ("sack", 0.1, -0.55, 0), ("sack", -0.55, -0.45, 0)])),
]
all_objs = []
for i, (name, fn) in enumerate(BUILDERS):
    k = fn()
    off = Vector(((i % 5) * 13.0, -(i // 5) * 13.0, 0))
    objs = k.finish()
    for ob in objs:
        ob.location = off
        ob["dh_origin"] = list(off)
    META[name] = {"colliders": k.colliders, "anchors": k.anchors}
    all_objs += objs
    print(f"[V2] {name}: {len(objs)} objects")
out = r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\VillageV2"
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "village_v2_meta.json"), "w") as f:
    json.dump(META, f, indent=1)
report("VILLAGE_V2", all_objs)
