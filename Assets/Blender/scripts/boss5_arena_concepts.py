"""
Aetherspire Online - Floor 5 boss arena CONCEPTS for the Cinder Sovereign (user picked boss concept B, 2026-12-07,
"arena first, the boss is sculpted later"). Standard (boss 2 / 3 / 4 arenas): 210 x 210 studs (73.7 m), open fight
square half-side 25.5 m with nothing to bump into, every prop in the border band, gates 7.7 m in the middle of the
S (in) and N (out) sides, Boss-1 ranges unchanged (wake 60 studs, arena 69 studs). Units metres (x 2.85 = studs).
  A  Ashen Throne Court : the king's court - colossal knight statues, pillars of fire, banners, a throne arch
  B  Lava Caldera Dais  : an obsidian platform in a lake of lava, chained spires, a giant crown over the far side
  C  Field of Blades    : colossal swords stuck all round, torn banners, the sovereign's blade ring rising in the north
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/boss5_arena_concepts.py", encoding="utf-8").read(), {})
Scene "Boss5Arena", renders Assets/Blender/Boss5Arena/Concept_<A|B|C>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss5_concepts.py"), encoding="utf-8").read()
exec(_src.replace("\r\n", "\n").split("# ---------------------------------------------------------------- scene + renders")[0], _ns)
OUT5A = os.path.join(REPO, "Assets", "Blender", "Boss5Arena")
os.makedirs(OUT5A, exist_ok=True)

H, INNER, GHW = 36.85, 25.5, 3.85
OFFS = {"A": -92.0, "B": 0.0, "C": 92.0, "D": 184.0}
YAW = {"N": 0.0, "S": math.pi, "E": -math.pi / 2, "W": math.pi / 2}
PAL.update({"pv_red": hexc("FF5A5A"), "pv_blue": hexc("4FA8FF"), "pv_green": hexc("57E070"), "pv_gold": hexc("FFC247"),
            "flr": hexc("4B3B40"), "flrD": hexc("362A31"), "flrL": hexc("6A5558")})
GLOW.update({"pv_red", "pv_blue", "pv_green", "pv_gold"})
STATUE = {"plate": "stoneFDark", "ob": "basalt", "obD": "basaltDark", "obL": "basaltLight", "gold": "bronze",
          "cloth": "basaltDark", "clothD": "basaltDark", "leather": "basaltDark", "magH": "ember", "mag": "ember",
          "magW": "magH"}


def pos(side, u, d, z=0.0):
    """u = along the side, d = metres outward from the invisible wall"""
    return Matrix.Rotation(YAW[side], 3, "Z") @ Vector((u, INNER + d, 0)) + Vector((0, 0, z))


def sbox(acc, col, side, u, d, z, size, **kw):
    kw["rotz"] = kw.get("rotz", 0.0) + YAW[side]
    box(acc, col, tuple(pos(side, u, d, z)), size, **kw)


def ring_flat(acc, col, r0, r1, z, n=64, gap=0, x=0.0, y=0.0):
    for i in range(n):
        if gap and i % gap == 0:
            continue
        a, b = i * math.tau / n, (i + 1) * math.tau / n
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x + math.cos(t) * r, y + math.sin(t) * r, z)) for t, r in ((a, r0), (a, r1), (b, r1), (b, r0))])
        acc.add(col, bm)


def banner(acc, side, u, d, h):
    p = pos(side, u, d)
    box(acc, "ob", (p.x, p.y, h / 2), (0.35, 0.35, h), rotz=YAW[side])
    sbox(acc, "bronze", side, u, d - 0.25, h - 0.3, (2.8, 0.2, 0.2))
    sbox(acc, "cloth", side, u, d - 0.3, h - 3.0, (2.4, 0.1, 5.0))
    sbox(acc, "clothD", side, u, d - 0.34, h - 5.9, (1.2, 0.08, 0.9), taper=0.2)
    sbox(acc, "goldL", side, u, d - 0.4, h - 2.4, (0.9, 0.1, 0.9), roty=math.pi / 4)


def great_sword(acc, x, y, h, yaw=0.0, lean=(0.0, 0.0), glow="magH"):
    """a colossal sword standing point-down in the ground"""
    side = Vector((math.cos(yaw), math.sin(yaw), 0))
    up = Vector((lean[0], lean[1], 1)).normalized()
    tip = Vector((x, y, -0.6))
    guard = tip + up * h
    blade(acc, "obD", glow, guard, tip, h * 0.16, h * 0.035, side)
    for s in (-1, 1):
        limb(acc, "bronze", [guard, guard + side * s * h * 0.15, guard + side * s * h * 0.2 - up * h * 0.06],
             [h * 0.03, h * 0.022, 0.01], 6)
    limb(acc, "leather", [guard, guard + up * h * 0.24], [h * 0.022, h * 0.022], 7)
    rock(acc, "bronze", guard + up * h * 0.27, h * 0.042, seed=3)
    rock(acc, glow, guard - side.cross(up) * h * 0.03, h * 0.03, seed=2)


def statue(acc, rng, x, y, s, yaw):
    t = Acc("kn")
    sovereign(t, random.Random(5))
    place(acc, t, x, y, s, yaw, STATUE, thick=False)


def floor_lines(acc, rng, ring_col="mag", inlay=True):
    for r0, r1, col in ((3.0, 3.35, ring_col), (12.0, 12.25, "flrL"), (18.6, 19.0, ring_col)):
        ring_flat(acc, col, r0, r1, 0.03 + r0 * 0.0003, 72)
    if inlay:                         # the crown / sun the king stands on
        for k in range(12):
            a = k * math.tau / 12
            d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            tip = 11.6 if k % 3 == 0 else 8.2
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(p + Vector((0, 0, 0.045))) for p in (d * 3.6 + n * 0.7, d * tip, d * 3.6 - n * 0.7)])
            acc.add("mag" if k % 3 == 0 else "flrL", bm)
    for k in range(46):               # flagstones
        a, r = rng.uniform(0, math.tau), rng.uniform(5, 24)
        x, y = math.cos(a) * r, math.sin(a) * r
        if max(abs(x), abs(y)) < INNER - 1.5:
            box(acc, rng.choice(("flrD", "flrD", "flrL")), (x, y, 0.005 + k * 0.0001), (rng.uniform(1.2, 2.6), rng.uniform(1.0, 2.0), 0.02),
                rotz=rng.uniform(0, 3.1))


# ---------------------------------------------------------------- A  ASHEN THRONE COURT
def arena_A(acc, rng):
    floor_lines(acc, rng)
    # two colossal knights guard the way out, a throne arch spans it
    for sx in (-1, 1):
        box(acc, "stoneFDark", (sx * 10.5, 31.5, 1.2), (8, 8, 2.4), taper=0.85)
        statue(acc, rng, sx * 10.5, 31.5, 2.0, 0.0)
        box(acc, "stoneF", (sx * 5.6, 34.0, 9.0), (2.6, 3.2, 18.0), taper=0.82)
        crystal(acc, sx * 5.6, 34.0, 18.0, 3.4, 0.9, "ob")
        flame(acc, rng, sx * 5.6, 32.6, 17.0, 2.0)
    box(acc, "stoneFDark", (0, 34.2, 17.0), (9.4, 2.6, 2.2))
    for k, hh in enumerate((3.0, 4.2, 6.0, 4.2, 3.0)):
        crystal(acc, -3.6 + k * 1.8, 34.2, 18.0, hh, 0.6, "obL")
    rock(acc, "magH", (0, 32.7, 17.0), 1.0, (1, 0.4, 1.2), seed=2)
    # pillars of fire and banners along the sides
    for side in "EW":
        for u in (-24, -12, 0, 12, 24):
            p = pos(side, u, 6.0)
            box(acc, "stoneF", (p.x, p.y, 4.5), (2.6, 2.6, 9.0), rotz=YAW[side], taper=0.86)
            box(acc, "bronze", (p.x, p.y, 9.2), (3.0, 3.0, 0.5), rotz=YAW[side])
            flame(acc, rng, p.x, p.y, 9.4, 2.3)
        for u in (-18, -6, 6, 18):
            banner(acc, side, u, 7.5, 11.0)
    # ruined court walls behind
    for side in "EWNS":
        for k in range(18):
            u = -H + 2 + k * 4.3
            if side in "NS" and abs(u) < (16 if side == "N" else GHW + 3):
                continue
            hh = rng.uniform(3.0, 8.0) if side != "S" else rng.uniform(2.0, 3.4)
            sbox(acc, rng.choice(("stoneFDark", "stoneF", "stoneFDark")), side, u, 10.2, hh / 2, (4.1, 1.7, hh))
            if k % 3 == 0:
                sbox(acc, "lava", side, u, 9.3, hh * 0.55, (0.5, 0.1, 1.4))
    for sx in (-1, 1):
        brazier(acc, rng, sx * 6.0, -30.0, 1.6)
        for sy in (-1, 1):
            spire(acc, rng, sx * 33.5, sy * 33.5, 15 if sy > 0 else 8, 3.4, seam=True)


# ---------------------------------------------------------------- B  LAVA CALDERA DAIS
def arena_B(acc, rng):
    floor_lines(acc, rng, "magH")
    for side in "NSEW":              # the lake all round the platform, with a stone causeway at each gate
        gate = side in "NS"
        for a, b in (((-H, -GHW - 1.2), (GHW + 1.2, H)) if gate else ((-H, H),)):
            sbox(acc, "lava", side, (a + b) / 2, (H - INNER) / 2 + 0.6, 0.06, (b - a, H - INNER - 1.2, 0.1))
        for k in range(int(2 * H / 2.6)):
            u = -H + 1.3 + k * 2.6
            if gate and abs(u) < GHW + 1.5:
                continue
            sbox(acc, "basaltDark" if k % 2 else "basalt", side, u, 0.4, 0.45, (2.5, 1.0, 0.9))
        for i in range(13):
            u, d = rng.uniform(-H + 3, H - 3), rng.uniform(3.0, 10.5)
            if gate and abs(u) < GHW + 3:
                continue
            p = pos(side, u, d)
            if i % 3 == 0:
                spun_at(acc, "lavaHot", p.x, p.y, [(rng.uniform(1.0, 2.2), 0.14), (0.0, 0.15)], segs=9)
            else:
                basalt_cluster(acc, rng, p.x, p.y, rng.randint(2, 6), rng.uniform(0.7, 1.1), 0.6, 3.6 if side == "S" else 6.5)
        if gate:
            for u in (-GHW - 0.7, GHW + 0.7):
                sbox(acc, "stoneFDark", side, u, 6.0, 0.7, (0.9, 11.0, 1.4))
                for d in (1.0, 11.0):
                    p = pos(side, u, d)
                    brazier(acc, rng, p.x, p.y, 1.0)
    # four chained spires
    tops = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            hh = 20 if sy > 0 else 12
            spire(acc, rng, sx * 32, sy * 32, hh, 4.0, "ob", "obD", seam=True)
            flame(acc, rng, sx * 32, sy * 32, hh - 0.6, 2.2)
            tops.append(Vector((sx * 32, sy * 32, hh * 0.7)))
    chain(acc, Vector((-32, 32, 14)), Vector((-6, 36, 20)), 3.0)
    chain(acc, Vector((32, 32, 14)), Vector((6, 36, 20)), 3.0)
    # the crown that hangs over the far side
    c = Vector((0, 36.0, 21.0))
    ring_flat(acc, "bronze", 7.4, 8.8, c.z, 40, 0, c.x, c.y)
    spun_at(acc, "bronze", c.x, c.y, [(8.6, c.z - 1.6), (8.8, c.z), (7.6, c.z), (7.4, c.z - 1.6)], segs=24)
    for k in range(12):
        a = k * math.tau / 12
        crystal(acc, c.x + math.cos(a) * 8.1, c.y + math.sin(a) * 8.1, c.z - 0.2, 6.5 if k % 2 == 0 else 3.4, 1.0, "bronze",
                (math.cos(a) * 1.0, math.sin(a) * 1.0))
        rock(acc, "magH", (c.x + math.cos(a) * 8.9, c.y + math.sin(a) * 8.9, c.z - 0.8), 0.5, seed=k)
    flame(acc, rng, 0, 36.0, 19.5, 3.0)


# ---------------------------------------------------------------- C  FIELD OF BLADES
def arena_C(acc, rng):
    floor_lines(acc, rng, "mag", inlay=False)
    for k in range(9):               # glowing cracks, flush with the floor
        a = k * math.tau / 9 + 0.2
        pts = [Vector((math.cos(a) * r + rng.uniform(-1, 1), math.sin(a) * r + rng.uniform(-1, 1), 0.04)) for r in (3.5, 8, 12.5, 18.5)]
        limb(acc, "mag", pts, [0.14, 0.1, 0.07, 0.01], 4)
    for side in "NSEW":
        gate = side in "NS"
        n = 15 if side != "S" else 9
        for i in range(n):
            u = -H + 5 + i * (2 * H - 10) / (n - 1) + rng.uniform(-1.2, 1.2)
            if gate and abs(u) < (GHW + 3.5 if side == "S" else 13):
                continue
            d = rng.uniform(2.5, 9.5)
            p = pos(side, u, d)
            hh = rng.uniform(4.5, 11.0) if side != "S" else rng.uniform(3.0, 5.0)
            out = pos(side, 0, 1) - pos(side, 0, 0)
            lean = (out.x * rng.uniform(-0.1, 0.3) + rng.uniform(-0.15, 0.15), out.y * rng.uniform(-0.1, 0.3) + rng.uniform(-0.15, 0.15))
            great_sword(acc, p.x, p.y, hh, YAW[side] + rng.uniform(-0.6, 0.6), lean, rng.choice(("magH", "mag", "mag")))
        for u in (-22, 22):
            banner(acc, side, u, 9.0, 8.0 if side != "S" else 5.0)
        for i in range(7):
            u, d = rng.uniform(-H + 3, H - 3), rng.uniform(2.0, 10.0)
            if gate and abs(u) < GHW + 4:
                continue
            p = pos(side, u, d)
            basalt_cluster(acc, rng, p.x, p.y, rng.randint(2, 4), 0.7, 0.4, 2.2)
            if i % 2 and side != "S":
                q = pos(side, u + 3, 9.0)
                ember_tree(acc, rng, q.x, q.y, 2.0, rng.choice((EMBER, PLUM, FLAME)), leaves=60)
    # the sovereign's blade ring, rising behind the way out
    c = Vector((0, 35.5, 13.0))
    ring(acc, "magH", c, 9.5, 0.42, 48)
    ring(acc, "bronze", c, 8.0, 0.3, 40)
    for a in (-2.4, -1.65, -0.9, 0.0, 0.9, 1.65, 2.4):
        out = Vector((math.sin(a), 0, math.cos(a)))
        blade(acc, "obD", "magH", c + out * 10.2, c + out * (18.5 if a == 0 else 16.0), 2.2, 0.5, Vector((out.z, 0, -out.x)))
    for sx in (-1, 1):
        great_sword(acc, sx * 9.0, 31.0, 15.0, 0.0, (sx * 0.06, 0.0))
        brazier(acc, rng, sx * 6.0, -30.0, 1.6)
        for sy in (-1, 1):
            spire(acc, rng, sx * 34, sy * 34, 14 if sy > 0 else 6, 3.2, seam=True)


# ---------------------------------------------------------------- D  HALL OF THE CINDER SOVEREIGN
# user 2026-12-07: "A mixed with C, take the trees out, make it feel more like a boss hall"
def window(acc, side, u, d, z, w, h):
    """tall pointed window with lava light behind the tracery"""
    sbox(acc, "obD", side, u, d, z + h / 2, (w + 0.7, 0.2, h + 0.5))
    sbox(acc, "mag", side, u, d - 0.14, z + h / 2, (w, 0.1, h))
    sbox(acc, "magH", side, u, d - 0.2, z + h * 0.36, (w * 0.55, 0.06, h * 0.6))
    for s in (-1, 1):
        p = [pos(side, u + s * w / 2, d - 0.24, z + h), pos(side, u, d - 0.24, z + h + w * 0.8), pos(side, u + s * 0.02, d - 0.24, z + h)]
        plate(acc, "mag", p, 0.1)
        limb(acc, "stoneFLight", [pos(side, u + s * (w / 2 + 0.3), d - 0.28, z + h - 0.1), pos(side, u, d - 0.28, z + h + w * 0.95)],
             [0.24, 0.24], 5)
    sbox(acc, "obD", side, u, d - 0.3, z + h / 2, (0.18, 0.1, h))
    sbox(acc, "obD", side, u, d - 0.3, z + h * 0.62, (w, 0.1, 0.18))


def column_(acc, rng, side, u, d, h):
    p = pos(side, u, d)
    box(acc, "stoneFDark", (p.x, p.y, 0.6), (3.0, 3.0, 1.2), rotz=YAW[side], taper=0.85)
    box(acc, "stoneF", (p.x, p.y, h / 2), (2.0, 2.0, h), rotz=YAW[side], taper=0.88)
    for z in (h * 0.34, h * 0.72):
        box(acc, "bronze", (p.x, p.y, z), (2.15, 2.15, 0.28), rotz=YAW[side])
    box(acc, "stoneFLight", (p.x, p.y, h + 0.35), (2.7, 2.7, 0.7), rotz=YAW[side])
    spun_at(acc, "bronze", p.x, p.y, [(0.5, h + 0.7), (1.15, h + 1.5), (1.15, h + 1.75), (0.0, h + 1.6)], segs=8)
    flame(acc, rng, p.x, p.y, h + 1.6, 2.1)


def lava_fall(acc, rng, x):
    """a forge spout high on the north wall pouring lava into a stone basin (replaces the two statues, user 2026-12-07)"""
    # spout: stone housing with a bronze mouth
    box(acc, "stoneF", (x, 34.2, 12.6), (7.0, 2.4, 4.4), taper=0.88)
    box(acc, "stoneFLight", (x, 34.0, 15.0), (7.4, 2.9, 0.6))
    for sx in (-1, 1):
        crystal(acc, x + sx * 2.9, 34.0, 15.2, 3.2, 0.7, "ob")
        box(acc, "stoneF", (x + sx * 3.6, 34.4, 5.4), (1.2, 1.6, 10.8))
        flame(acc, rng, x + sx * 3.6, 33.6, 10.8, 1.1)
    box(acc, "obD", (x, 32.9, 12.0), (4.2, 0.4, 2.0))
    box(acc, "bronze", (x, 32.3, 11.0), (4.6, 1.8, 0.45))
    for sx in (-1, 1):
        box(acc, "bronze", (x + sx * 2.2, 32.3, 11.5), (0.4, 1.8, 0.8))
    rock(acc, "bronze", (x, 32.7, 13.5), 0.8, (1.2, 0.4, 1.0), seed=3)
    rock(acc, "magH", (x, 32.35, 13.5), 0.42, (1.1, 0.4, 1.0), seed=2)
    # the falling sheet
    box(acc, "magH", (x, 31.9, 11.3), (3.8, 1.2, 0.3))
    box(acc, "mag", (x, 31.2, 6.4), (3.8, 0.45, 9.6), taper=0.84)
    for dx, w, h in ((-1.05, 0.55, 8.4), (0.25, 0.8, 9.4), (1.25, 0.35, 6.0)):
        box(acc, "magH", (x + dx, 30.9, 11.1 - h / 2), (w, 0.12, h))
    box(acc, "magW", (x + 0.2, 30.8, 8.8), (0.22, 0.1, 4.4))
    # basin
    spun_at(acc, "stoneFDark", x, 30.65, [(4.6, 0.0), (4.9, 1.5), (4.4, 1.7), (4.0, 1.7), (3.9, 1.1), (0.0, 1.1)], segs=8)
    spun_at(acc, "bronze", x, 30.65, [(4.98, 1.2), (4.98, 1.5), (4.8, 1.55)], segs=8)
    spun_at(acc, "mag", x, 30.65, [(3.95, 1.62), (0.0, 1.63)], segs=8)
    spun_at(acc, "magH", x, 31.0, [(1.9, 1.66), (0.0, 1.68)], segs=9)
    for k in range(9):
        a = rng.uniform(0, math.tau)
        rock(acc, "magH", (x + math.cos(a) * rng.uniform(0.6, 2.4), 31.0 + math.sin(a) * 0.8, rng.uniform(1.8, 2.7)), rng.uniform(0.14, 0.34), seed=k, jit=0.2)


WALL = 19.0   # hall walls: 54 studs, nothing can be seen over them (user 2026-12-07)
ST = 1 / 2.85  # one stud


def standard_floor(acc, rng):
    """boss-floor standard (Floor 1 / 4 FloorGlow): bright ring at r60 studs, theme pattern inside it"""
    if not globals().get("B5_EXPORT"):
        ring_flat(acc, "magH", 59.4 * ST, 60.4 * ST, 0.09, 120)           # the standard range ring
        ring_flat(acc, "mag", 51.7 * ST, 52.3 * ST, 0.085, 72, 3)         # dashed ring
        ring_flat(acc, "mag", 25.4 * ST, 26.4 * ST, 0.08, 64)             # boss seat
        ring_flat(acc, "flrL", 41.0 * ST, 41.5 * ST, 0.075, 72)
        for k in range(8):                                                # the sovereign's ring of blades, on the floor
            a = k * math.tau / 8 + math.tau / 16
            d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            pts = (d * 28 * ST, d * 34 * ST + n * 2.6 * ST, d * 50 * ST, d * 34 * ST - n * 2.6 * ST)
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(q + Vector((0, 0, 0.07))) for q in pts])
            acc.add("mag", bm)
    for k in range(46):
        a, r = rng.uniform(0, math.tau), rng.uniform(5, 24)
        x, y = math.cos(a) * r, math.sin(a) * r
        if max(abs(x), abs(y)) < INNER - 1.5:
            box(acc, rng.choice(("flrD", "flrD", "flrL")), (x, y, 0.005 + k * 0.0001),
                (rng.uniform(1.2, 2.6), rng.uniform(1.0, 2.0), 0.02), rotz=rng.uniform(0, 3.1))


def merlons(acc, side, d, u0, u1):
    n = max(1, int((u1 - u0) / 2.65))
    for k in range(n):
        sbox(acc, "stoneF", side, u0 + (k + 0.5) * (u1 - u0) / n, d, WALL + 1.2, (1.4, 1.8, 1.3))


def hall_end(acc, rng):
    """one end of the hall (built as the north end, then copied turned round for the entrance)"""
    for sx in (-1, 1):
        box(acc, "stoneFDark", (sx * 20.7, 35.8, WALL / 2), (32.3, 1.8, WALL))
        box(acc, "stoneFLight", (sx * 20.7, 35.5, WALL + 0.2), (32.3, 2.4, 0.6))
        merlons(acc, "N", 10.2, sx * 20.7 - 16.1, sx * 20.7 + 16.1)
        for u in (17.5, 27.0):
            window(acc, "N", sx * u, 9.2, 4.5, 3.4, 8.5)
        box(acc, "stoneF", (sx * 5.8, 33.6, 10.5), (3.2, 4.0, 21.0), taper=0.86)
        crystal(acc, sx * 5.8, 33.6, 21.0, 4.2, 1.1, "ob")
        flame(acc, rng, sx * 5.8, 31.3, 16.5, 1.9)
        lava_fall(acc, rng, sx * 12.4)
        great_sword(acc, sx * 22.0, 31.5, 13.0, 0.0, (0, 0))
    # the gate: raised portcullis closes the top of the opening so the hall cannot be seen from outside
    box(acc, "stoneFDark", (0, 35.25, 16.6), (9.0, 3.1, 5.4))
    box(acc, "obD", (0, 34.4, 10.2), (8.6, 0.5, 7.6))
    for k in range(7):
        x = -3.6 + k * 1.2
        box(acc, "obL", (x, 34.0, 10.2), (0.32, 0.3, 7.6))
        crystal(acc, x, 34.0, 6.5, -1.1, 0.26, "obL")
    for z in (7.4, 10.2, 12.8):
        box(acc, "bronze", (0, 33.9, z), (8.6, 0.25, 0.3))
    box(acc, "stoneFDark", (0, 33.4, 15.6), (9.0, 3.0, 2.8))
    box(acc, "bronze", (0, 31.8, 15.6), (9.2, 0.3, 0.5))
    rock(acc, "magH", (0, 31.5, 15.6), 1.0, (1, 0.35, 1.2), seed=2)
    # throne above the gate
    box(acc, "ob", (0, 33.4, 17.7), (7.4, 3.4, 1.4))
    box(acc, "cloth", (0, 33.2, 18.55), (4.4, 2.6, 0.4))
    box(acc, "ob", (0, 34.7, 22.4), (5.4, 1.0, 8.0), taper=0.7)
    box(acc, "cloth", (0, 34.1, 22.0), (3.2, 0.2, 6.2), taper=0.7)
    for sx in (-1, 1):
        box(acc, "obL", (sx * 3.2, 33.3, 19.2), (1.1, 3.2, 1.8))
        rock(acc, "bronze", (sx * 3.2, 31.7, 20.3), 0.62, seed=4)
        crystal(acc, sx * 2.3, 34.7, 24.5, 4.4, 0.55, "obL", (sx * 0.7, 0))
    crystal(acc, 0, 34.7, 26.2, 4.6, 0.7, "bronze")
    c = Vector((0, 36.2, 24.0))
    ring(acc, "magH", c, 8.6, 0.38, 48)
    ring(acc, "bronze", c, 7.2, 0.26, 40)
    for a in (-2.2, -1.5, -0.75, 0.0, 0.75, 1.5, 2.2):
        out = Vector((math.sin(a), 0, math.cos(a)))
        blade(acc, "obD", "magH", c + out * 9.3, c + out * (16.5 if a == 0 else 14.2), 2.0, 0.5, Vector((out.z, 0, -out.x)))
    # outer face (what you see from the bridge)
    for sx in (-1, 1):
        box(acc, "stoneF", (sx * 5.8, 36.3, 10.5), (3.4, 1.1, 21.0))
        flame(acc, rng, sx * 5.8, 36.6, 21.2, 1.8)
        for u in (13.0, 24.0):
            box(acc, "stoneF", (sx * (u + 5.0), 36.7, WALL / 2), (1.8, 0.5, WALL))
            box(acc, "cloth", (sx * u, 36.75, 11.0), (2.6, 0.12, 9.0))
            box(acc, "goldL", (sx * u, 36.86, 12.5), (1.0, 0.1, 1.0), roty=math.pi / 4)
    rock(acc, "magH", (0, 36.9, 16.8), 1.1, (1, 0.35, 1.2), seed=2)


def arena_D(acc, rng):
    standard_floor(acc, rng)
    r60 = 60.4 * ST
    for y0, y1 in ((-H, -r60), (r60, H)):           # royal runner from each gate up to the range ring
        mid, ln = (y0 + y1) / 2, y1 - y0
        box(acc, "cloth", (0, mid, 0.05), (5.6, ln, 0.04))
        for sx in (-1, 1):
            box(acc, "gold", (sx * 3.0, mid, 0.08), (0.35, ln, 0.04))
    for side in "NSEW":
        for k in range(20):
            u = -INNER + 1.4 + k * 2.6
            if side in "NS" and abs(u) < GHW + 0.6:
                continue
            sbox(acc, "flrL" if k % 2 else "flrD", side, u, 1.3, 0.03, (2.4, 2.2, 0.05))
    for side in "EW":
        sbox(acc, "stoneFDark", side, 0, 10.5, WALL / 2, (2 * H, 1.6, WALL))
        sbox(acc, "stoneFLight", side, 0, 10.2, WALL + 0.2, (2 * H, 2.2, 0.6))
        merlons(acc, side, 10.2, -H, H)
        for u in (-27, -9, 9, 27):
            window(acc, side, u, 9.6, 4.0, 3.2, 8.0)
        for u in (-4.6, 4.6):
            banner(acc, side, u, 9.2, 16.0)
        for u in (-18, 0, 18):
            column_(acc, rng, side, u, 7.4, 15.0)
        for u in (-23.0, 23.0):
            sbox(acc, "stoneFDark", side, u, 4.4, 0.5, (2.6, 2.6, 1.0))
            p = pos(side, u, 4.4)
            great_sword(acc, p.x, p.y, 8.5, YAW[side], (0, 0), "magH")
    tmp = Acc("end")
    hall_end(tmp, rng)
    for turn in (Matrix.Identity(3), Matrix.Rotation(math.pi, 3, "Z")):
        for col, (verts, faces) in tmp.acc.items():
            dst = acc.acc.setdefault(col, ([], []))
            base = len(dst[0])
            dst[0].extend(turn @ Vector(v) for v in verts)
            dst[1].extend([base + i for i in f] for f in faces)
    for sx in (-1, 1):
        for sy in (-1, 1):
            hh = 25.0
            box(acc, "stoneFDark", (sx * 34.4, sy * 34.4, hh / 2), (4.8, 4.8, hh), taper=0.88)
            box(acc, "stoneFLight", (sx * 34.4, sy * 34.4, hh + 0.3), (5.0, 5.0, 0.7))
            for k in range(4):
                a = k * math.pi / 2 + math.pi / 4
                crystal(acc, sx * 34.4 + math.cos(a) * 2.6, sy * 34.4 + math.sin(a) * 2.6, hh + 0.6, 2.6, 0.55, "ob")
            flame(acc, rng, sx * 34.4, sy * 34.4, hh + 0.6, 2.8)


# ---------------------------------------------------------------- preview, build, shoot
def preview(acc, lines=True):
    """range rings, fight square, scale figures and the boss stand-in - never exported"""
    if not lines:
        hero(acc, 0.0, -H + 4.0)
        hero(acc, 0.0, -9.0)
        sovereign(acc, random.Random(9))
        return
    for r, col in ((60 / 2.85, "pv_green"), (69 / 2.85, "pv_blue")):
        ring_flat(acc, col, r - 0.12, r + 0.12, 0.09, 96)
    for side in "NSEW":
        gate = side in "NS"
        for a, b in (((-INNER, -GHW), (GHW, INNER)) if gate else ((-INNER, INNER),)):
            sbox(acc, "pv_red", side, (a + b) / 2, 0, 0.1, (b - a, 0.16, 0.12))
    hero(acc, 0.0, -H + 4.0)
    hero(acc, 0.0, -9.0)
    sovereign(acc, random.Random(9))


def build(scn, tag, fn):
    for name in ("Boss5_" + tag, "Boss5_Preview_" + tag):
        old = bpy.data.collections.get(name)
        if old:
            for ob in list(old.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(old)
    for name, builder in (("Boss5_" + tag, lambda a: fn(a, random.Random(500 + ord(tag)))), ("Boss5_Preview_" + tag, lambda a: preview(a, tag != "D"))):
        coll = bpy.data.collections.new(name)
        scn.collection.children.link(coll)
        random.seed(500 + ord(tag))
        acc = Acc(name)
        builder(acc)
        if name == "Boss5_" + tag:
            box(acc, "flr", (0, 0, -0.55), (2 * H, 2 * H, 1.0))
            box(acc, "obD", (0, 0, -3.6), (2 * H - 1.2, 2 * H - 1.2, 5.0))
        for col, (verts, faces) in acc.acc.items():
            me = bpy.data.meshes.new(f"{name}_{col}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.materials.append(material(col))
            ob = bpy.data.objects.new(f"{name}_{col}", me)
            ob.location.x = OFFS[tag]
            coll.objects.link(ob)


if globals().get("B5_EXPORT"):
    scn = bpy.data.scenes.get("Boss5Arena") or bpy.data.scenes.new("Boss5Arena")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    build(scn, "D", arena_D)
    raise SystemExit
scn = bpy.data.scenes.get("Boss5Arena") or bpy.data.scenes.new("Boss5Arena")
bpy.context.window.scene = scn
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass
TAGS = globals().get("B5_TAGS", "D")
for _tag, _fn in (("A", arena_A), ("B", arena_B), ("C", arena_C), ("D", arena_D)):
    if _tag in TAGS:
        build(scn, _tag, _fn)
world = bpy.data.worlds.get("B5A_World") or bpy.data.worlds.new("B5A_World")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.30, 0.12, 0.10, 1)
bg.inputs["Strength"].default_value = 0.9
scn.world = world
for name, energy, colour, rot in (("key", 3.2, (1.0, 0.9, 0.8), (50, 0, -30)), ("fill", 1.2, (0.65, 0.7, 1.0), (60, 0, 70))):
    sun = bpy.data.objects.new("B5A_" + name, bpy.data.lights.new("B5A_" + name, "SUN"))
    sun.data.energy, sun.data.color = energy, colour
    sun.rotation_euler = tuple(math.radians(a) for a in rot)
    scn.collection.objects.link(sun)
cam = bpy.data.objects.new("B5A_Cam", bpy.data.cameras.new("B5A_Cam"))
scn.collection.objects.link(cam)
scn.camera = cam
cam.data.lens = 43
cam.data.clip_end = 2000
scn.render.resolution_x, scn.render.resolution_y = 1500, 1100
SUF = globals().get("B5_SUF", "")
for tag in TAGS:
    for c in scn.collection.children:
        c.hide_render = not c.name.endswith("_" + tag)
    off = Vector((OFFS[tag], 0, 0))
    views = (("", (10.0, -78.0, 150.0), (0, -1.0, 4.0), 48), ("_out", (26.0, -112.0, 16.0), (0, -30.0, 15.0), 42))
    for name, at, look_at, lens in views:
        cam.data.lens = lens
        cam.location = off + Vector(at)
        cam.rotation_euler = (off + Vector(look_at) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(OUT5A, f"Concept_{tag}{SUF}{name}.png")
        bpy.ops.render.render(write_still=True)
for c in scn.collection.children:
    c.hide_render = False
print("boss5 arenas rendered")
