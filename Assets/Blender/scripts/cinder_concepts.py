"""
Aetherspire Online - Floor 5 "Cinder Depths" (Lv 61-75, lava): THREE concept directions (user 2026-12-07).
Like Floors 3 and 4, each direction has its own SHAPE LANGUAGE, SCALE, LANDMARKS and SKY - not one scene recoloured.
  A  ANCIENT FORGE    - a lost smith-kingdom in basalt: colossal furnace gate, giant anvil and hammer, lava channels, chains
  B  EMBER CALDERA    - open sky inside a living volcano: smoking cone, lava river, basalt-column crossing, ember forest, miners' camp
  C  MAGMA HOLLOW     - a deep cavern: giant glowing crystals and mushrooms, the ribs of an ancient worm, hanging rock
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/cinder_concepts.py", encoding="utf-8").read())
Scenes CinderConceptA / B / C, renders go to Assets/Blender/Floor5Cinder/Concept_<A|B|C|M>.png (M = A+B mix)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["FROST_TAGS"] = ""  # load the shared helpers (box / lathe / tube, lush plants, place, crystal) without rendering Floor 4
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "frost_concepts.py"), encoding="utf-8").read(), _ns)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor5Cinder")
os.makedirs(OUT, exist_ok=True)

PAL.update({
    "basalt": hexc("3A3440"), "basaltDark": hexc("26212C"), "basaltLight": hexc("57505F"), "basaltTop": hexc("6B6272"),
    "ash": hexc("5A5254"), "ashLight": hexc("7C7072"), "scorch": hexc("2A1D1C"),
    "rockRed": hexc("6E2E2A"), "rockRedDark": hexc("4A1E22"), "rockRedLight": hexc("93443A"),
    "obsid": hexc("1C1830"), "obsidShine": hexc("3D3370"),
    "lava": hexc("FF5A14"), "lavaHot": hexc("FFB52E"), "lavaDeep": hexc("C22A12"), "ember": hexc("FF8226"),
    "iron": hexc("3F3F4A"), "ironLight": hexc("696977"), "bronze": hexc("A8702E"), "bronzeLight": hexc("D29A48"),
    "stoneF": hexc("6C5F62"), "stoneFDark": hexc("483E44"), "stoneFLight": hexc("90817F"),
    "emberDeep": hexc("5C1410"), "emberDark": hexc("98240F"), "emberMid": hexc("D8481A"), "emberLeaf": hexc("F57A22"), "emberLight": hexc("FFB23A"),
    "plumDeep": hexc("33164A"), "plumDark": hexc("57227A"), "plum": hexc("8636A8"), "plumLight": hexc("C25CCB"),
    "ashLeafDeep": hexc("3F3A40"), "ashLeaf": hexc("77707A"), "ashLeafLight": hexc("ABA3AA"),
    "boneC": hexc("D9CBB4"), "boneCDark": hexc("94826E"),
    "crysOr": hexc("FF9A2E"), "crysRed": hexc("FF3B3B"), "crysPink": hexc("FF58B8"), "crysGold": hexc("FFD95A"),
    "capRed": hexc("C0342C"), "capPlum": hexc("7B2E96"), "stem": hexc("D8BFA0"),
    "tentA": hexc("B4532E"), "tentB": hexc("D9A25A"), "wood": hexc("6B452C"), "woodDark": hexc("45291A"),
    "smoke": hexc("4A3E46"), "smokeLight": hexc("75646A"), "spark": hexc("FFD27A"),
})
GLOW.update({"lava", "lavaHot", "lavaDeep", "ember", "crysOr", "crysRed", "crysPink", "crysGold", "spark"})

EMBER = ("emberDeep", "emberDeep", "emberDark", "emberMid", "emberLeaf")
FLAME = ("emberDark", "emberDark", "emberMid", "emberLeaf", "emberLight")
PLUM = ("plumDeep", "plumDeep", "plumDark", "plum", "plumLight")
ASH = ("ashLeafDeep", "ashLeafDeep", "ashLeaf", "ashLeafLight", "ashLeafLight")
ASH_LEAF = {"leafSun": "emberLeaf", "leafLight": "emberMid", "leaf": "emberDark", "leafDark": "emberDeep", "leafDeep": "emberDeep",
            "mossLight": "emberLight", "moss": "emberMid", "mossDark": "emberDeep",
            "stone": "basalt", "stoneDark": "basaltDark", "stoneLight": "basaltLight"}
ROCKS = {"stone": "basalt", "stoneDark": "basaltDark", "stoneLight": "basaltLight", "moss": "ash", "mossLight": "ashLight", "mossDark": "scorch"}


def mv(acc, col, bm, x, y, z=0.0):
    bmesh.ops.translate(bm, vec=(x, y, z), verts=bm.verts)
    acc.add(col, bm)


def spun_at(acc, col, x, y, prof, segs=10, z=0.0):
    mv(acc, col, lathe(acc, col, prof, segs=segs), x, y, z)


def column(acc, rng, x, y, H, r, z=0.0, cols=("basalt", "basaltDark", "basaltLight")):
    col = rng.choice(cols)
    spun_at(acc, col, x, y, [(r, -0.4), (r, H), (0.0, H)], segs=6, z=z)
    spun_at(acc, "basaltTop" if col != "basaltDark" else "basalt", x, y, [(r * 0.96, H), (r * 0.96, H + 0.04), (0.0, H + 0.04)], segs=6, z=z)


def basalt_cluster(acc, rng, x, y, n, r, hmin, hmax, cols=("basalt", "basaltDark", "basaltLight")):
    """hexagonal basalt columns packed together (the boundary shape of the caldera)"""
    for i in range(n):
        a = i * 2.4
        d = r * 1.55 * math.sqrt(i)
        h = rng.uniform(hmin, hmax) * max(0.35, 1 - d / (r * 14))
        column(acc, rng, x + math.cos(a) * d, y + math.sin(a) * d, h, r, cols=cols)


def spire(acc, rng, x, y, H, R, body="rockRed", dark="rockRedDark", seam=True):
    segs = 6
    rot = rng.uniform(0, math.tau)
    prof = [(R, -0.3), (R * 0.72, H * 0.35), (R * 0.5, H * 0.68), (0.0, H)]
    bm = lathe(acc, body, prof, segs=segs)
    bmesh.ops.rotate(bm, matrix=Matrix.Rotation(rot, 3, "Z"), verts=bm.verts)
    mv(acc, body, bm, x, y)
    for k in range(3):
        a = rot + k * 2.1
        column(acc, rng, x + math.cos(a) * R * 0.75, y + math.sin(a) * R * 0.75, H * rng.uniform(0.2, 0.45), R * 0.3,
               cols=(dark, body))
    if seam:
        a = rot + 4.2
        pts = [Vector((x + math.cos(a) * R * f * 1.02, y + math.sin(a) * R * f * 1.02, H * t)) for f, t in ((0.98, 0.0), (0.78, 0.28), (0.6, 0.52), (0.45, 0.7))]
        tube(acc, "lava", pts, [R * 0.05, R * 0.04, R * 0.03, 0.01], sides=4)


def flame(acc, rng, x, y, z, s=1.0):
    for k in range(5):
        crystal(acc, x + rng.uniform(-0.3, 0.3) * s, y + rng.uniform(-0.3, 0.3) * s, z, rng.uniform(0.7, 1.5) * s, rng.uniform(0.14, 0.3) * s,
                ("lava", "lavaHot", "ember")[k % 3])


def sparks(acc, rng, x0, x1, y0, y1, z0, z1, n):
    for _ in range(n):
        glow_orb(acc, rng.choice(("spark", "ember")), Vector((rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1))), rng.uniform(0.04, 0.11))


def pool(acc, rng, x, y, r, rim=True):
    spun_at(acc, "lava", x, y, [(r, 0.0), (r, 0.06), (0.0, 0.06)], segs=14)
    spun_at(acc, "lavaHot", x + r * 0.15, y - r * 0.1, [(r * 0.45, 0.07), (r * 0.45, 0.09), (0.0, 0.09)], segs=9)
    if rim:
        n = int(r * 5) + 6
        for k in range(n):
            a = k * math.tau / n
            s = rng.uniform(0.45, 0.95)
            box(acc, rng.choice(("basalt", "basaltDark", "scorch")), (x + math.cos(a) * r * 1.04, y + math.sin(a) * r * 1.04, s * 0.18),
                (s, s * 0.8, s * 0.5), rotz=a + rng.uniform(-0.4, 0.4), taper=0.75)


def ember_tree(acc, rng, x, y, scale=1.0, ramp=EMBER, leaves=80):
    t = Acc("te")
    broadleaf(t, rng, H=2.0, crown=1.5, ramp=ramp, leaves=leaves)
    place(acc, t, x, y, scale, rng.uniform(0, math.tau), {"trunk": "scorch", "bark": "woodDark"}, thick=False)
    if scale >= 1.5:  # thick foliage on the big ones (scenery standard)
        t = Acc("te2")
        broadleaf(t, rng, H=2.0, crown=1.45, ramp=ramp, leaves=leaves)
        t.acc = {k: v for k, v in t.acc.items() if k in ramp}
        place(acc, t, x, y, scale * 0.94, rng.uniform(0, math.tau))


def dead_tree(acc, rng, x, y, H=4.5):
    base = Vector((x, y, -0.2))
    mid = base + Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), H * 0.6))
    top = mid + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.5, 0.5), H * 0.4))
    tube(acc, "scorch", [base, mid, top], [0.38, 0.24, 0.05], sides=6)
    for k in range(4):
        p = base.lerp(mid, rng.uniform(0.55, 1.0))
        a = rng.uniform(0, math.tau)
        q = p + Vector((math.cos(a) * rng.uniform(0.8, 1.7), math.sin(a) * rng.uniform(0.8, 1.7), rng.uniform(0.4, 1.4)))
        tube(acc, "scorch", [p, q], [0.14, 0.02], sides=5)
        glow_orb(acc, "ember", q, 0.07)


def undergrowth_hot(acc, rng, spots):
    for x, y in spots:
        t = Acc("tu")
        kind = rng.randrange(3)
        if kind == 0:
            bush(t, rng, r=0.9, leaves=100)
            place(acc, t, x, y, rng.uniform(1.2, 1.7), rng.uniform(0, 6), ASH_LEAF, thick=False)
        else:
            lush_rock(t, rng, 0.8, moss=0.4)
            keep(t, ("stone", "moss"))
            place(acc, t, x, y, rng.uniform(0.6, 2.2), rng.uniform(0, 6), ROCKS)
        for _ in range(2):
            t = Acc("tg")
            dry_tuft(t, rng, 8, 0.4, 0.25, 0.65)
            place(acc, t, x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8))


def shroom(acc, rng, x, y, s=1.0, cap="capRed"):
    tube(acc, "stem", [Vector((x, y, -0.1)), Vector((x + 0.15 * s, y, 1.4 * s)), Vector((x, y, 2.5 * s))], [0.45 * s, 0.3 * s, 0.34 * s], sides=7)
    spun_at(acc, cap, x, y, [(1.65 * s, 2.35 * s), (1.5 * s, 2.8 * s), (0.9 * s, 3.3 * s), (0.0, 3.5 * s)], segs=11)
    spun_at(acc, "crysOr", x, y, [(0.0, 2.34 * s), (1.5 * s, 2.34 * s), (0.4 * s, 2.5 * s)], segs=11)
    for k in range(7):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.25, 1.15)
        glow_orb(acc, "crysGold", Vector((x + math.cos(a) * d * s, y + math.sin(a) * d * s, (3.45 - d * 0.55) * s)), 0.12 * s)


# ======================================================================= A  ANCIENT FORGE
def brazier(acc, rng, x, y, s=1.0):
    spun_at(acc, "stoneFDark", x, y, [(0.8 * s, 0), (0.45 * s, 0.4 * s), (0.4 * s, 1.5 * s), (0.9 * s, 2.0 * s), (0.9 * s, 2.25 * s), (0.0, 2.1 * s)], segs=8)
    spun_at(acc, "bronze", x, y, [(0.96 * s, 2.02 * s), (0.96 * s, 2.2 * s), (0.82 * s, 2.2 * s)], segs=8)
    flame(acc, rng, x, y, 2.15 * s, s)


def chain(acc, a, b, sag, n=22):
    n = int(((b - a).length + sag) / 0.4) + 1
    for i in range(n):
        t = (i + 0.5) / n
        p = a.lerp(b, t) + Vector((0, 0, -math.sin(t * math.pi) * sag))
        box(acc, "ironLight" if i % 2 else "iron", p, (0.55, 0.16 if i % 2 else 0.4, 0.4 if i % 2 else 0.16))


def forge_gate(acc, rng, gy, passable=False):
    # colossal furnace gate
    for sx in (-1, 1):
        box(acc, "stoneF", (sx * 9.5, gy, 8.5), (6.5, 6, 17), taper=0.86)
        box(acc, "stoneFLight", (sx * 9.5, gy, 17.4), (6.8, 6.3, 1.0))
        box(acc, "bronze", (sx * 9.5, gy - 3.0, 11), (3.2, 0.3, 7.0), taper=0.85)
        for k in range(3):
            box(acc, "lavaHot", (sx * 9.5, gy - 3.2, 8.8 + k * 2.0), (1.7 - k * 0.35, 0.12, 0.35))
        flame(acc, rng, sx * 9.5, gy, 17.9, 3.2)
    for i in range(13):  # round arch of heavy blocks
        t = math.pi * i / 12
        box(acc, "stoneFLight" if i % 2 else "stoneF", (math.cos(t) * 6.4, gy, 10 + math.sin(t) * 6.4), (2.2, 4.4, 1.9), roty=-(math.pi / 2 - t))
    if passable:  # portcullis drawn up into the arch: only its teeth hang over the way through
        for k in range(7):
            x = -4.8 + k * 1.6
            top = 9.7 + math.sqrt(6.4 ** 2 - x * x)
            box(acc, "iron", (x, gy + 1.0, (top + 12.4) / 2), (0.35, 0.35, max(0.2, top - 12.4)))
            crystal(acc, x, gy + 1.0, 12.45, -0.8, 0.22, "ironLight")
        box(acc, "iron", (0, gy + 1.0, 13.1), (9.8, 0.45, 0.45))
    else:
        box(acc, "lava", (0, gy + 2.4, 6.5), (11.5, 0.2, 13))
        box(acc, "lavaHot", (0, gy + 2.2, 4.0), (7.0, 0.2, 8))
        for k in range(7):  # portcullis bars against the fire
            box(acc, "iron", (-4.8 + k * 1.6, gy + 1.0, 9.5), (0.35, 0.35, 12))
        for z in (6.5, 11.5):
            box(acc, "iron", (0, gy + 1.0, z), (11.0, 0.35, 0.35))
    spun_at(acc, "bronzeLight", 0, gy - 2.3, [(0.0, 0.0), (1.7, 0.0), (1.7, 0.3), (0.0, 0.3)], segs=8, z=17.6)
    glow_orb(acc, "crysOr", Vector((0, gy - 2.4, 17.8)), 0.8)


def forge_anvil(acc, rng, ax, ay):
    # giant anvil on a dais (right) with a leaning hammer
    box(acc, "stoneFDark", (ax, ay, 0.5), (9, 7, 1.0))
    box(acc, "stoneF", (ax, ay, 1.25), (7.6, 5.6, 0.6))
    box(acc, "iron", (ax, ay, 2.4), (4.2, 2.8, 1.8), taper=0.62)
    box(acc, "iron", (ax, ay, 3.9), (2.5, 2.0, 1.3), taper=1.35)
    box(acc, "ironLight", (ax + 0.4, ay, 5.15), (6.0, 2.7, 1.25))
    tube(acc, "ironLight", [Vector((ax - 2.4, ay, 5.2)), Vector((ax - 5.4, ay, 5.55))], [0.95, 0.05], sides=7)
    box(acc, "lavaHot", (ax + 0.4, ay, 5.8), (3.2, 1.2, 0.08))
    tube(acc, "woodDark", [Vector((ax + 4.9, ay - 2.4, 0.4)), Vector((ax + 2.9, ay - 0.9, 7.9))], [0.38, 0.38], sides=7)
    box(acc, "iron", (ax + 2.75, ay - 0.8, 8.5), (3.2, 1.9, 1.9), roty=0.36, rotz=-0.6)
    box(acc, "bronze", (ax + 2.75, ay - 0.8, 8.5), (0.55, 2.0, 2.0), roty=0.36, rotz=-0.6)


def forge_crucible(acc, rng, cx, cy):
    # crucible pouring into the left channel + chains from the walls
    for sx in (-1, 1):
        box(acc, "iron", (cx + sx * 3.4, cy, 3.6), (0.8, 1.0, 7.2))
    spun_at(acc, "iron", cx, cy, [(0.0, 3.2), (2.0, 3.4), (2.75, 6.4), (2.4, 6.5)], segs=12)
    spun_at(acc, "lavaHot", cx, cy, [(0.0, 6.2), (2.35, 6.2), (0.0, 6.25)], segs=12)
    spun_at(acc, "bronze", cx, cy, [(2.85, 5.7), (2.9, 6.1), (2.7, 6.1)], segs=12)
    tube(acc, "lavaHot", [Vector((cx + 2.6, cy, 6.3)), Vector((cx + 4.4, cy - 0.3, 4.6)), Vector((cx + 5.2, cy - 0.4, 0.0))], [0.35, 0.28, 0.42], sides=7)
    pool(acc, rng, cx, cy - 5.0, 2.4)


def scene_A(acc, rng):
    # cavern walls: tall stepped basalt on both sides and behind
    for sx in (-1, 1):
        for i in range(9):
            basalt_cluster(acc, rng, sx * rng.uniform(31, 37), -4 + i * 8.5, 13, rng.uniform(1.4, 2.0), 12, 26)
    for i in range(10):
        basalt_cluster(acc, rng, -42 + i * 9.5, 66 + rng.uniform(-3, 3), 14, 2.2, 22, 40)
    for x, y, top, w in ((-24, 61, 22, 1.5), (23, 60, 27, 1.9), (-30, 26, 15, 0.9), (30, 34, 17, 1.0)):
        tube(acc, "lava", [Vector((x, y, top)), Vector((x + rng.uniform(-0.6, 0.6), y - 1.2, top * 0.5)), Vector((x, y - 2.0, 0.0))], [w * 0.5, w * 0.8, w], sides=6)
        pool(acc, rng, x, y - 3.5, w * 1.7)
    # paved forge road with lava channels on both sides
    for i in range(26):
        for sx in (-1.5, -0.5, 0.5, 1.5):
            box(acc, rng.choice(("stoneF", "stoneFDark", "stoneF", "stoneFLight")), (sx * 2.0 + rng.uniform(-0.05, 0.05), -11 + i * 1.9, 0.05), (1.9, 1.8, 0.1))
    for sx in (-1, 1):
        box(acc, "lava", (sx * 5.6, 12, 0.02), (1.7, 50, 0.05))
        for i in range(38):
            box(acc, "stoneFLight" if i % 4 == 0 else "stoneFDark", (sx * 4.55, -12 + i * 1.3, 0.25), (0.5, 1.2, 0.5))
            box(acc, "stoneFDark", (sx * 6.65, -12 + i * 1.3, 0.25), (0.5, 1.2, 0.5))
        for i in range(26):
            r = rng.uniform(0.18, 0.55)
            spun_at(acc, "lavaHot" if i % 3 else "lavaDeep", sx * 5.6 + rng.uniform(-0.35, 0.35), -11 + i * 1.9 + rng.uniform(-0.6, 0.6),
                    [(r, 0.07), (0.0, 0.08)], segs=rng.randint(5, 7))
    gy = 30
    forge_gate(acc, rng, gy)
    forge_anvil(acc, rng, 15.5, 8)
    cx, cy = -15.0, 11.0
    forge_crucible(acc, rng, cx, cy)
    chain(acc, Vector((-9.5, gy - 3, 15)), Vector((-31, 12, 20)), 4.0)
    chain(acc, Vector((9.5, gy - 3, 15)), Vector((31, 16, 22)), 4.0)
    chain(acc, Vector((cx - 3.4, cy, 7.4)), Vector((-31, -2, 17)), 3.0, 16)
    for i in range(4):
        for sx in (-1, 1):
            brazier(acc, rng, sx * 7.8, -6 + i * 8.5, 0.95)
    # ore carts / ingots / broken columns
    for k in range(5):
        column(acc, rng, 10.5 + k * 0.9, -4 + (k % 2) * 1.5, 0.8 + (k % 3) * 0.7, 0.8, cols=("stoneF", "stoneFDark"))
    for x, y in ((-10, -5), (-11.5, -3.5), (-9.5, -2.8)):
        for k in range(4):
            box(acc, "bronzeLight" if k % 2 else "bronze", (x + (k % 2) * 0.35, y + (k // 2) * 0.1, 0.2 + (k // 2) * 0.35), (1.0, 0.45, 0.32), rotz=0.3)
    for x, y, k, r in ((-21, -3, 2, EMBER), (22, -2, 1, PLUM), (-24, 20, 1, PLUM), (23, 22, 2, EMBER), (-19, 33, 1, FLAME), (19, 38, 2, PLUM),
                       (25, 8, 1, FLAME), (-26, 6, 2, EMBER)):
        ember_tree(acc, rng, x, y, k, r)
    for x, y, s, c in ((-17, 25, 1.0, "capRed"), (-13.5, 27, 0.6, "capRed"), (20, 31, 1.4, "capPlum"), (-22, -9, 0.7, "capPlum"), (18, -8, 0.8, "capRed")):
        shroom(acc, rng, x, y, s, c)
    undergrowth_hot(acc, rng, [(-13, -9), (-18, 3), (-22, 14), (-12, 20), (12, -9), (22, 2), (20, 15), (13, 22), (-27, -7), (26, -8), (14, 32), (-14, 36)])
    sparks(acc, rng, -20, 20, -6, 30, 1, 14, 110)
    person(acc, 1.0, -5.0)


# ======================================================================= B  EMBER CALDERA
def volcano(acc, rng, x, y, H, R):
    segs = 11
    top = R * 0.2
    spun_at(acc, "rockRedDark", x, y, [(R, -0.3), (R * 0.62, H * 0.36), (R * 0.36, H * 0.7), (top, H), (top * 0.7, H * 0.94), (0.0, H * 0.93)], segs=segs)
    spun_at(acc, "lavaHot", x, y, [(top * 0.78, H * 0.965), (top * 0.78, H * 0.97), (0.0, H * 0.97)], segs=segs)
    for a, w in ((-1.9, 1.5), (-1.25, 0.8), (-2.55, 0.6)):  # streams on the side facing the camera
        pts = [Vector((x + math.cos(a + j) * rr, y + math.sin(a + j) * rr, hh))
               for rr, hh, j in ((top * 1.02, H, 0), (R * 0.36 * 1.02, H * 0.7, 0.07), (R * 0.62 * 1.02, H * 0.36, -0.05), (R * 1.0, 0.0, 0.06))]
        tube(acc, "lava", pts, [w * 0.7, w, w * 1.3, w * 1.8], sides=5)
    # no modelled smoke: it reads as floating rocks (particle smoke in game, as on Floor 4)


def tent(acc, x, y, w, d, h, rot, col):
    m = Matrix.Rotation(rot, 3, "Z")
    def P(px, py, pz):
        return m @ Vector((px, py, pz)) + Vector((x, y, 0))
    for sx in (-1, 1):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in (P(sx * w / 2, -d / 2, 0), P(sx * w / 2, d / 2, 0), P(0, d / 2, h), P(0, -d / 2, h))])
        acc.add(col, bm)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in (P(-w / 2, d / 2, 0), P(w / 2, d / 2, 0), P(0, d / 2, h))])
    acc.add("tentB", bm)
    tube(acc, "woodDark", [P(0, -d / 2 - 0.35, h), P(0, d / 2 + 0.35, h)], [0.1, 0.1], sides=6)


def ore_cart(acc, rng, x, y):
    box(acc, "wood", (x, y, 1.0), (1.7, 2.1, 0.95), taper=1.18)
    box(acc, "iron", (x, y, 1.5), (2.08, 2.55, 0.12))
    for sx in (-0.85, 0.85):
        for sy in (-0.65, 0.65):
            c = Vector((x + sx * 0.82, y + sy, 0.42))
            tube(acc, "iron", [c - Vector((0.12, 0, 0)), c + Vector((0.12, 0, 0))], [0.34, 0.34], sides=9)
    for k in range(7):
        crystal(acc, x + rng.uniform(-0.55, 0.55), y + rng.uniform(-0.75, 0.75), 1.45, rng.uniform(0.4, 0.9), rng.uniform(0.18, 0.3),
                ("crysOr", "obsidShine", "crysRed")[k % 3])


def mine_hoist(acc, rng, x, y):
    """abandoned ore hoist: timber headframe with wheel and bucket, a loaded cart on short rails, obsidian around it"""
    top = Vector((x, y, 7.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(acc, "wood", [Vector((x + sx * 2.4, y + sy * 1.6, -0.2)), Vector((x + sx * 0.8, y + sy * 0.5, 7.2))], [0.28, 0.22], sides=6)
    for z, w, d in ((2.6, 3.6, 2.4), (5.0, 2.6, 1.7)):
        for sy in (-1, 1):
            box(acc, "woodDark", (x, y + sy * d / 2, z), (w, 0.22, 0.26))
        for sx in (-1, 1):
            box(acc, "woodDark", (x + sx * w / 2, y, z), (0.22, d, 0.26))
    box(acc, "woodDark", (x, y, 7.35), (2.3, 1.5, 0.35))
    ring = [top + Vector((math.cos(k * math.tau / 12) * 1.05, -0.95, 0.9 + math.sin(k * math.tau / 12) * 1.05)) for k in range(13)]
    tube(acc, "ironLight", ring, [0.14] * 13, sides=5)
    for k in range(3):
        a = k * math.pi / 3
        d = Vector((math.cos(a), 0, math.sin(a)))
        c = top + Vector((0, -0.95, 0.9))
        tube(acc, "iron", [c - d, c + d], [0.07, 0.07], sides=4)
    tube(acc, "rope", [top + Vector((1.05, -0.95, 0.9)), Vector((x + 1.05, y - 0.95, 3.2))], [0.06, 0.06], sides=4)
    spun_at(acc, "iron", x + 1.05, y - 0.95, [(0.0, 0.0), (0.55, 0.0), (0.75, 1.0), (0.6, 1.0)], segs=8, z=2.2)
    for sx in (-0.65, 0.65):
        box(acc, "iron", (x + 1.0 + sx, y - 4.0, 0.1), (0.14, 6.0, 0.14))
    for k in range(6):
        box(acc, "woodDark", (x + 1.0, y - 6.6 + k * 1.1, 0.04), (1.9, 0.35, 0.08))
    ore_cart(acc, rng, x + 1.0, y - 4.4)
    for cx, cy, n in ((x - 2.8, y - 1.0, 5), (x + 0.5, y + 3.0, 4)):
        for k in range(n):
            crystal(acc, cx + rng.uniform(-0.8, 0.8), cy + rng.uniform(-0.6, 0.6), 0, rng.uniform(0.9, 2.6), rng.uniform(0.25, 0.5),
                    ("obsid", "obsidShine")[k % 2], (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))


def scene_B(acc, rng):
    volcano(acc, rng, -10, 112, 30, 40)
    for x, y, H, R in ((44, 84, 30, 17), (-60, 70, 28, 16), (66, 60, 20, 12), (24, 96, 22, 13)):
        spire(acc, rng, x, y, H, R * 0.8)
    for sx in (-1, 1):  # caldera rim: red spires and basalt along the sides
        for i in range(7):
            spire(acc, rng, sx * rng.uniform(31, 38), -2 + i * 9, rng.uniform(9, 19), rng.uniform(3.2, 5.0), seam=i % 2 == 0)
            basalt_cluster(acc, rng, sx * rng.uniform(27, 31), 2 + i * 9, 7, 1.0, 2.5, 7)
    # winding lava river across the floor
    pts = [Vector((x, 12 + math.sin(x / 8.0) * 3.0, 0.0)) for x in range(-44, 45, 4)]
    for a, b in zip(pts, pts[1:]):
        d = b - a
        ang = math.atan2(d.y, d.x)
        c = (a + b) / 2
        box(acc, "lava", (c.x, c.y, 0.03), (d.length + 0.8, 6.0, 0.06), rotz=ang)
        for _ in range(2):
            r = rng.uniform(0.35, 1.1)
            spun_at(acc, "lavaHot", c.x + rng.uniform(-2, 2), c.y + rng.uniform(-1.8, 1.8), [(r, 0.07), (0.0, 0.08)], segs=rng.randint(5, 7))
        if rng.random() < 0.55:
            box(acc, "scorch", (c.x + rng.uniform(-1.5, 1.5), c.y + rng.uniform(-1.8, 1.8), 0.1), (rng.uniform(0.6, 1.5), rng.uniform(0.5, 1.1), 0.12), rotz=rng.uniform(0, 3))
        for side in (-1, 1):
            for _ in range(3):
                s = rng.uniform(0.7, 1.6)
                px, py = c.x + rng.uniform(-2, 2), c.y + side * rng.uniform(3.0, 3.8)
                if abs(px) > 3.2:
                    box(acc, rng.choice(("basalt", "basaltDark", "scorch")), (px, py, s * 0.2), (s * 1.2, s, s * 0.6), rotz=rng.uniform(0, 3), taper=0.7)
    for ix in range(-2, 3):  # basalt-column crossing
        for iy in range(9):
            x = ix * 1.15 + (0.55 if iy % 2 else 0)
            y = 8.0 + iy * 1.0 + math.sin(0) * 3
            column(acc, rng, x, y, 0.45 + rng.uniform(-0.05, 0.12), 0.68)
    # ash path
    for i in range(14):
        box(acc, "ashLight", (rng.uniform(-0.3, 0.3), -11 + i * 1.3, 0.02), (3.4, 1.45, 0.04), rotz=rng.uniform(-0.15, 0.15))
    for i in range(18):
        box(acc, "ashLight", (math.sin(i / 4) * 2.2, 18 + i * 1.7, 0.02), (3.2, 1.9, 0.04), rotz=rng.uniform(-0.2, 0.2))
    # miners' camp (right front)
    tent(acc, 11.5, 3.0, 5.0, 4.6, 3.2, -0.5, "tentA")
    tent(acc, 17.0, 0.0, 4.2, 3.8, 2.7, 0.7, "tentA")
    for k in range(8):
        a = k * math.tau / 8
        box(acc, "basaltLight", (8 + math.cos(a) * 0.9, -1.5 + math.sin(a) * 0.9, 0.18), (0.45, 0.35, 0.36), rotz=a)
    flame(acc, rng, 8, -1.5, 0.15, 1.0)
    for a in (0.4, 2.5, 4.5):
        c = Vector((8 + math.cos(a) * 2.2, -1.5 + math.sin(a) * 2.2, 0.35))
        d = Vector((-math.sin(a), math.cos(a), 0))
        tube(acc, "wood", [c - d * 0.9, c + d * 0.9], [0.35, 0.35], sides=8)
    for x, y, s in ((14.5, -0.8, 1.0), (15.6, -0.4, 0.8), (14.9, -0.6, 0.7)):
        box(acc, "wood", (x, y, s * 0.5 + (0.9 if s == 0.7 else 0)), (s, s, s), rotz=0.3)
        box(acc, "woodDark", (x, y - s * 0.51, s * 0.5 + (0.9 if s == 0.7 else 0)), (s * 0.9, 0.05, s * 0.18))
    # path markers: fire bowls and glowing rune stones, alternating (no skulls: user 2026-12-07)
    brazier(acc, rng, -4.2, -2, 1.05)
    brazier(acc, rng, -4.5, 21, 1.05)
    for x, y in ((4.2, 4.5), (4.5, 26)):
        box(acc, "basaltDark", (x, y, 0.25), (1.7, 1.4, 0.5))
        box(acc, "basaltLight", (x, y, 2.0), (1.15, 0.8, 3.2), taper=0.6, roty=0.06)
        for k, w in enumerate((0.55, 0.3, 0.45)):
            box(acc, "ember", (x, y - 0.42 + k * 0.05, 1.3 + k * 0.7), (w, 0.1, 0.14), roty=(k - 1) * 0.5)
    mine_hoist(acc, rng, -13.0, 4.0)
    pool(acc, rng, -15, 28, 3.6)
    pool(acc, rng, 17, 30, 2.8)
    pool(acc, rng, -20, -8, 2.0)
    # ember forest: x1 / x2 flame, ember, plum and ash crowns + charred trunks
    for x, y, k, r in ((-20, 4, 2, EMBER), (-23, -2, 1, FLAME), (-16, 21, 1, PLUM), (-24, 33, 2, EMBER), (-12, 39, 1, FLAME), (22, 6, 2, PLUM),
                       (24, -6, 1, EMBER), (14, 23, 1, FLAME), (23, 25, 2, EMBER), (10, 40, 2, FLAME), (-9, 27, 1, ASH), (19, 42, 1, PLUM),
                       (-25, 17, 1, ASH), (26, 15, 1, FLAME), (-22, 45, 2, PLUM), (24, 48, 2, EMBER), (-23, -12, 2, FLAME)):
        ember_tree(acc, rng, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), k, r)
    for x, y in ((-8, 3), (21, 17), (-19, 12), (8, 31), (-6, 38), (16, 5), (-17, -4), (4, 45)):
        dead_tree(acc, rng, x, y, rng.uniform(3.5, 6.5))
    undergrowth_hot(acc, rng, [(-9, -8), (-11, 5), (-6, -11), (5, -10), (-9, 19), (7, 20), (12, 33), (-15, 34), (6, 38), (19, 13), (-18, 15), (23, -1), (-20, 24), (11, 7)])
    sparks(acc, rng, -26, 26, -8, 40, 0.5, 10, 130)
    person(acc, 0.9, -4.5)


# ======================================================================= C  MAGMA HOLLOW
def stalactite(acc, rng, x, y, z, L, r, col="basaltDark"):
    tube(acc, col, [Vector((x, y, z + 1.0)), Vector((x + rng.uniform(-0.2, 0.2), y, z - L * 0.55)), Vector((x, y, z - L))], [r, r * 0.55, 0.02], sides=6)


def crystal_cluster(acc, rng, x, y, s, cols):
    for k in range(8):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.3, 2.4) * s if k else 0.0
        H = rng.uniform(2.2, 5.5) * s if k else 8.0 * s
        crystal(acc, x + math.cos(a) * d, y + math.sin(a) * d, 0, H, rng.uniform(0.3, 0.65) * s if k else 0.95 * s,
                cols[k % len(cols)], (math.cos(a) * d * 0.14 / max(s, 0.3), math.sin(a) * d * 0.14 / max(s, 0.3)))
    for k in range(6):
        a = k * 1.05
        s2 = rng.uniform(0.8, 1.5) * s
        box(acc, "obsid", (x + math.cos(a) * 2.4 * s, y + math.sin(a) * 2.2 * s, s2 * 0.3), (s2 * 1.3, s2, s2 * 0.9), rotz=a, taper=0.55)


def scene_C(acc, rng):
    # cavern shell: obsidian walls, a rock ceiling edge with hanging spikes
    for sx in (-1, 1):
        for i in range(9):
            spire(acc, rng, sx * rng.uniform(28, 34), -2 + i * 8, rng.uniform(18, 34), rng.uniform(4.5, 7.0), body="obsid", dark="obsidShine", seam=i % 3 == 1)
    for i in range(11):
        spire(acc, rng, -42 + i * 8.5, 66 + rng.uniform(-3, 3), rng.uniform(26, 44), 7.5, body="basaltDark", dark="obsid", seam=i % 3 == 0)
    for _ in range(90):
        x, y = rng.uniform(-34, 34), rng.uniform(8, 60)
        stalactite(acc, rng, x, y, rng.uniform(22, 28), rng.uniform(2.0, 9.0), rng.uniform(0.5, 1.6), rng.choice(("basaltDark", "obsid", "basalt")))
    # lava lake with obsidian stepping slabs and the road
    box(acc, "lavaDeep", (0, 17, 0.0), (52, 20, 0.04))
    for i in range(75):
        r = rng.uniform(0.4, 1.7)
        spun_at(acc, ("lava", "lavaHot", "lava", "scorch")[i % 4], rng.uniform(-24, 24), rng.uniform(8.5, 25.5),
                [(r, 0.05 + (i % 5) * 0.004), (0.0, 0.07 + (i % 5) * 0.004)], segs=rng.randint(5, 8))
    for edge, inward in ((7.0, 1), (27.0, -1)):
        x = -27.0
        while x < 27:
            w = rng.uniform(1.0, 2.6)
            if abs(x + w / 2) > 3.4:
                box(acc, rng.choice(("basalt", "basaltDark", "obsid")), (x + w / 2, edge + inward * rng.uniform(-0.5, 0.9), w * 0.18),
                    (w * 1.15, rng.uniform(1.2, 2.4), w * 0.5), rotz=rng.uniform(-0.5, 0.5), taper=0.65)
            x += w * 0.85
    for i in range(12):
        for sx in (-1, 0, 1):
            box(acc, rng.choice(("obsid", "basalt", "basaltLight")), (sx * 1.75 + rng.uniform(-0.15, 0.15), 6.8 + i * 1.8, 0.22), (1.65, 1.65, 0.4), rotz=rng.uniform(-0.12, 0.12))
    for i in range(14):
        box(acc, "basaltLight", (rng.uniform(-0.3, 0.3), -11 + i * 1.3, 0.03), (3.6, 1.5, 0.06), rotz=rng.uniform(-0.12, 0.12))
    # ribs of the ancient magma worm arching over the road
    for i in range(6):
        y = 9 + i * 3.6
        R = 8.2 - abs(i - 2) * 0.6
        for sx in (-1, 1):
            pts = [Vector((sx * (R * math.cos(k / 9 * 1.45) + 0.4), y + k * 0.1, R * 1.05 * math.sin(k / 9 * 1.45))) for k in range(10)]
            tube(acc, "boneC", pts, [0.85 * (1 - k / 12) for k in range(10)], sides=6)
            tube(acc, "boneCDark", [pts[0], pts[0] + Vector((sx * 0.6, 0, -0.1))], [1.0, 0.7], sides=6)
        box(acc, "boneCDark", (0, y + 1.0, R * 1.07 + 0.4), (2.2, 2.4, 1.2), taper=0.7)
    # giant crystals, tall fire mushrooms, hanging chains of embers
    for cx, cy, s, cols in ((14, 5, 1.0, ("crysOr", "crysGold", "crysRed")), (-15, 27, 1.35, ("crysRed", "crysPink", "crysOr")),
                            (18, 31, 1.6, ("crysPink", "crysOr", "crysGold")), (-4, 48, 1.8, ("crysOr", "crysGold", "crysRed")),
                            (-9, -4, 0.4, ("crysPink", "crysRed")), (9, -5, 0.45, ("crysGold", "crysOr"))):
        crystal_cluster(acc, rng, cx, cy, s, cols)
    for x, y, s, c in ((-12, 3, 1.9, "capPlum"), (-17, 0, 1.2, "capRed"), (-9.5, 4.5, 0.7, "capRed"), (20, 17, 2.4, "capRed"), (16, 20, 1.1, "capPlum"),
                       (-21, 15, 2.8, "capRed"), (11, 34, 1.5, "capPlum"), (-10, 37, 2.0, "capPlum"), (22, -4, 1.0, "capRed"), (-23, -8, 1.3, "capPlum")):
        shroom(acc, rng, x, y, s, c)
    pool(acc, rng, -17, -9, 2.6)
    pool(acc, rng, 18, 2.5, 2.2)
    for x, y, k, r in ((-23, 4, 2, PLUM), (23, 9, 1, EMBER), (-14, 32, 1, FLAME), (24, 26, 2, PLUM), (14, 40, 1, EMBER), (-22, 38, 2, FLAME),
                       (21, -11, 2, EMBER), (-14, -12, 1, PLUM)):
        ember_tree(acc, rng, x, y, k, r)
    undergrowth_hot(acc, rng, [(-7, -9), (7, -9), (-8, 1), (9, 0), (-14, 7), (13, 14), (-18, 23), (-9, 30), (9, 29), (17, 11), (-19, -3), (13, -10)])
    sparks(acc, rng, -26, 26, -8, 40, 0.5, 16, 190)
    person(acc, 0.8, -5.0)


# ======================================================================= A + B  (user 2026-12-07: "can A be mixed with B?")
def scene_M(acc, rng):
    """open caldera sky, volcano, red spires and ember forest of B with the ancient forge of A standing in it"""
    volcano(acc, rng, -34, 128, 37, 40)
    for x, y, H, R in ((38, 86, 30, 15), (-62, 72, 28, 16), (66, 60, 20, 12), (16, 98, 26, 13)):
        spire(acc, rng, x, y, H, R * 0.8)
    for sx in (-1, 1):
        for i in range(7):
            spire(acc, rng, sx * rng.uniform(31, 38), -2 + i * 9, rng.uniform(9, 19), rng.uniform(3.2, 5.0), seam=i % 2 == 0)
            basalt_cluster(acc, rng, sx * rng.uniform(27, 31), 2 + i * 9, 7, 1.0, 2.5, 7)
    gy = 36
    forge_gate(acc, rng, gy)
    for sx in (-1, 1):  # old forge wall stubs either side of the gate, stepping down into the basalt
        for k, h in enumerate((10.0, 7.5, 5.0)):
            box(acc, "stoneFDark" if k % 2 else "stoneF", (sx * (15.2 + k * 3.4), gy + 0.4, h / 2), (3.5, 3.4, h))
            box(acc, "stoneFLight", (sx * (15.2 + k * 3.4), gy + 0.4, h + 0.25), (3.7, 3.6, 0.5))
    forge_anvil(acc, rng, 15.5, 25)
    forge_crucible(acc, rng, -16.0, 27)
    # lava river (B) fed by the two forge channels (A)
    pts = [Vector((x, 12 + math.sin(x / 8.0) * 1.6, 0.0)) for x in range(-44, 45, 4)]
    for a, b in zip(pts, pts[1:]):
        d = b - a
        ang = math.atan2(d.y, d.x)
        c = (a + b) / 2
        box(acc, "lava", (c.x, c.y, 0.03), (d.length + 0.8, 6.0, 0.06), rotz=ang)
        for _ in range(2):
            r = rng.uniform(0.35, 1.1)
            spun_at(acc, "lavaHot", c.x + rng.uniform(-2, 2), c.y + rng.uniform(-1.8, 1.8), [(r, 0.07), (0.0, 0.08)], segs=rng.randint(5, 7))
        for side in (-1, 1):
            for _ in range(3):
                q = rng.uniform(0.7, 1.6)
                px, py = c.x + rng.uniform(-2, 2), c.y + side * rng.uniform(3.0, 3.8)
                if abs(px) > 7.2:
                    box(acc, rng.choice(("basalt", "basaltDark", "scorch")), (px, py, q * 0.2), (q * 1.2, q, q * 0.6), rotz=rng.uniform(0, 3), taper=0.7)
    for sx in (-1, 1):
        box(acc, "lava", (sx * 5.6, 23.5, 0.025), (1.7, 18.0, 0.05))
        for i in range(18):
            box(acc, "stoneFLight" if i % 4 == 0 else "stoneFDark", (sx * 4.55, 15.8 + i * 1.12, 0.25), (0.5, 1.05, 0.5))
            box(acc, "stoneFDark", (sx * 6.65, 15.8 + i * 1.12, 0.25), (0.5, 1.05, 0.5))
        for i in range(10):
            r = rng.uniform(0.18, 0.55)
            spun_at(acc, "lavaHot", sx * 5.6 + rng.uniform(-0.35, 0.35), 15.5 + i * 1.8, [(r, 0.07), (0.0, 0.08)], segs=rng.randint(5, 7))
    # forge road, carried over the river on a stone bridge
    for i in range(25):
        y = -11 + i * 1.9
        for sx in (-1.5, -0.5, 0.5, 1.5):
            box(acc, rng.choice(("stoneF", "stoneFDark", "stoneF", "stoneFLight")), (sx * 2.0 + rng.uniform(-0.05, 0.05), y, 0.42 if 8 <= y <= 16 else 0.08),
                (1.9, 1.8, 0.16))
    for sx in (-1, 1):
        box(acc, "stoneFDark", (sx * 4.3, 12, 0.7), (0.6, 8.4, 0.7))
        for y in (8.0, 16.0):
            brazier(acc, rng, sx * 4.7, y, 0.95)
        brazier(acc, rng, sx * 6.9, -3, 0.95)
        brazier(acc, rng, sx * 7.8, 31, 0.95)
    # miners' camp (right) and abandoned hoist (left)
    tent(acc, 13.0, 1.0, 5.0, 4.6, 3.2, -0.5, "tentA")
    tent(acc, 19.0, -2.0, 4.2, 3.8, 2.7, 0.7, "tentA")
    for k in range(8):
        a = k * math.tau / 8
        box(acc, "basaltLight", (10 + math.cos(a) * 0.9, -4 + math.sin(a) * 0.9, 0.18), (0.45, 0.35, 0.36), rotz=a)
    flame(acc, rng, 10, -4, 0.15, 1.0)
    mine_hoist(acc, rng, -13.5, 2.5)
    pool(acc, rng, -21, 19, 2.8)
    pool(acc, rng, 23, 20, 2.4)
    for x, y, k, r in ((-20, 5, 2, EMBER), (-23, -3, 1, FLAME), (-24, 31, 1, PLUM), (-24, 44, 2, EMBER), (22, 5, 2, PLUM), (24, -7, 1, EMBER),
                       (23, 31, 2, EMBER), (10, 50, 2, FLAME), (-12, 48, 1, FLAME), (-9, 24, 1, ASH), (9, 21, 1, FLAME), (-25, 16, 1, ASH),
                       (26, 14, 1, FLAME), (-23, -12, 2, FLAME), (24, 46, 2, PLUM)):
        ember_tree(acc, rng, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), k, r)
    for x, y in ((-8, 4), (21, 15), (-19, 12), (9, 29), (-17, -4)):
        dead_tree(acc, rng, x, y, rng.uniform(3.5, 6.0))
    for x, y, q, c in ((-10, 33, 0.9, "capRed"), (10, 33.5, 0.6, "capPlum"), (21, 25, 1.1, "capPlum")):
        shroom(acc, rng, x, y, q, c)
    undergrowth_hot(acc, rng, [(-9, -8), (-11, 5), (-7, -11), (7, -10), (-9, 18), (9, 17), (-18, 36), (18, 38), (19, 11), (-18, 16), (23, -1), (-10, 31), (8, 3)])
    sparks(acc, rng, -26, 26, -8, 40, 0.5, 12, 140)
    person(acc, 0.9, -4.5)


# ======================================================================= render
def point(scn, loc, color, energy, radius=1.0):
    light = bpy.data.lights.new("CC_P", "POINT")
    light.energy, light.color, light.shadow_soft_size = energy, color, radius
    ob = bpy.data.objects.new("CC_P", light)
    ob.location = loc
    scn.collection.objects.link(ob)


def vignette(tag, builder, sky, ground, sun_rot, sun_col, sun_e, cam_loc, cam_tgt, lens=24, world=1.0, lamps=()):
    scn = bpy.data.scenes.get("CinderConcept" + tag) or bpy.data.scenes.new("CinderConcept" + tag)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    old = bpy.data.collections.get("CC_" + tag)
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new("CC_" + tag)
    scn.collection.children.link(coll)
    rng = random.Random(51 + ord(tag))
    random.seed(51 + ord(tag))
    acc = Acc("c" + tag)
    builder(acc, rng)
    tris = acc.finish(coll)
    for ob in list(coll.objects):
        if ob.type == "MESH":
            for p in ob.data.polygons:
                p.use_smooth = False
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    gm = bpy.data.materials.get("CC_Ground" + tag) or bpy.data.materials.new("CC_Ground" + tag)
    gm.use_nodes = True
    b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(hexc(ground)), 1)
    b.inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new("CC_Ground")
    me.from_pydata([(-140, -34, -0.01), (140, -34, -0.01), (140, 170, -0.01), (-140, 170, -0.01)], [], [(0, 1, 2, 3)])
    me.materials.append(gm)
    scn.collection.objects.link(bpy.data.objects.new("CC_Ground", me))
    sun = bpy.data.objects.new("CC_Sun", bpy.data.lights.new("CC_Sun", "SUN"))
    sun.data.energy, sun.data.color = sun_e, sun_col
    sun.rotation_euler = sun_rot
    scn.collection.objects.link(sun)
    for loc, color, energy in lamps:
        point(scn, loc, color, energy, 2.0)
    w = bpy.data.worlds.get("CC_World" + tag) or bpy.data.worlds.new("CC_World" + tag)
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin(hexc(sky)), 1)
    bg.inputs["Strength"].default_value = world
    scn.world = w
    cam = bpy.data.objects.new("CC_Cam", bpy.data.cameras.new("CC_Cam"))
    scn.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = cam_loc
    cam.rotation_euler = (Vector(cam_tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1500, 760
    scn.render.filepath = os.path.join(OUT, f"Concept_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[CONCEPT {tag}] tris {tris} -> {scn.render.filepath}")


ORANGE = (1.0, 0.42, 0.12)
for _tag in globals().get("CINDER_TAGS", "ABCM"):
    if _tag == "M":
        vignette("M", scene_M, "B4573A", "564446", (math.radians(60), 0, math.radians(-40)), (1.0, 0.79, 0.6), 2.8,
                 (0, -26, 14.5), (0, 20, 5.2), world=0.8,
                 lamps=(((0, 33, 7), ORANGE, 8000), ((-10, 12, 3), ORANGE, 1500), ((12, 12, 3), ORANGE, 1500), ((10, -4, 2.5), ORANGE, 700),
                        ((-16, 27, 9), ORANGE, 1500), ((-34, 108, 40), ORANGE, 60000)))
    elif _tag == "A":
        vignette("A", scene_A, "3A2226", "4A3C40", (math.radians(52), 0, math.radians(32)), (1.0, 0.83, 0.72), 2.4,
                 (0, -24, 12.0), (0, 17, 5.5), world=0.9,
                 lamps=(((0, 27, 7), ORANGE, 9000), ((-6, 2, 2.5), ORANGE, 900), ((6, 10, 2.5), ORANGE, 900), ((-14, 10, 9), ORANGE, 1800)))
    elif _tag == "B":
        vignette("B", scene_B, "C2603C", "5B4A4C", (math.radians(64), 0, math.radians(-44)), (1.0, 0.78, 0.56), 3.0,
                 (0, -25, 14.0), (0, 20, 5.0), world=0.8,
                 lamps=(((-10, 12, 3), ORANGE, 1800), ((12, 13, 3), ORANGE, 1800), ((8, -1.5, 2.5), ORANGE, 700), ((-8, 85, 60), ORANGE, 90000)))
    else:
        vignette("C", scene_C, "140A1E", "3C2E42", (math.radians(48), 0, math.radians(18)), (0.72, 0.6, 1.0), 1.5,
                 (0, -23, 8.0), (0, 22, 7.5), world=0.7,
                 lamps=(((0, 17, 4), ORANGE, 5000), ((-18, 15, 6), (1.0, 0.35, 0.4), 3000), ((18, 28, 8), (1.0, 0.4, 0.75), 3500),
                        ((14, 3, 5), ORANGE, 1800), ((0, -6, 8), (0.8, 0.65, 1.0), 1200)))
