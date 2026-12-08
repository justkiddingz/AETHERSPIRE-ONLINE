"""
Aetherspire Online - Floor 4 "Frostveil Peaks" PROP KIT + CAMP (user 2026-12-07: "finish all props and the camp, show me first;
the pointed mountains become the wall around the square floor"). Nothing goes into Studio before the user approves.
Plants = Lush Stylized (lush_kit.py) only. Every prop: origin = ground centre, metres (x 2.85 = studs), collection "FK_<Name>".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/frost_kit.py", encoding="utf-8").read(), {})
Scene "FrostKit"; sheets rendered to Assets/Blender/Floor4Frost/Kit_<group>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["FROST_TAGS"] = ""  # helpers only
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "frost_concepts.py"), encoding="utf-8").read(), _ns)
PAL.update({"patch": hexc("6C7F9E"), "tentBlue": hexc("3E6FA8"), "tentRed": hexc("B4504A"), "tentCream": hexc("E6D9BC"),
            "melee": hexc("C9503C"), "ranged": hexc("7A4FB8"), "paper": hexc("F1E6C8")})


# ---------------------------------------------------------------- boundary mountains
def mountain(acc, rng, H, R):
    peak(acc, rng, 0, 0, H, R)
    for sx in (-1, 1):  # shoulders: pieces overlap into one unbroken wall
        peak(acc, rng, sx * R * 0.8, rng.uniform(-0.1, 0.25) * R, H * rng.uniform(0.45, 0.65), R * 0.62)
    peak(acc, rng, rng.uniform(-0.3, 0.3) * R, -R * 0.55, H * 0.28, R * 0.45)


# ---------------------------------------------------------------- nature
def p_pine(acc, rng, k):
    snow_pine(acc, rng, 0, 0, k)


def p_dead(acc, rng):
    t = Acc("d")
    dead_tree(t, rng, H=3.8)
    place(acc, t, 0, 0)
    drift(acc, 0, 0, 0.9, 0.3)


def p_bush(acc, rng, s):
    t = Acc("b")
    bush(t, rng, r=0.9, leaves=150)
    place(acc, t, 0, 0, s, 0.0, SNOWY_LEAF, thick=True)


def p_rock(acc, rng, s):
    t = Acc("r")
    lush_rock(t, rng, 0.8, moss=0.6)
    keep(t, ("stone", "moss"))
    place(acc, t, 0, 0, s, 0.0, SNOWY_LEAF)


def p_grass(acc, rng):
    dry_tuft(acc, rng, 30, 0.7, 0.3, 0.85)
    drift(acc, 0, 0, 0.45, 0.12)


def p_flowers(acc, rng):
    small_flowers(acc, rng, ("crysViolet", "snow", "crysCyan"), 14, 0.7)
    drift(acc, 0, 0, 0.5, 0.08)


def p_mushrooms(acc, rng):
    for x, y, h, r in ((0, 0, 0.9, 0.42), (0.55, 0.25, 0.55, 0.28), (-0.45, -0.2, 0.4, 0.22)):
        mushroom(acc, rng, h, r, "crysCyan", "iceDeep", at=(x, y, 0), spots=5)


def p_log(acc, rng):
    t = Acc("l")
    log_prop(t, rng, L=2.6, r=0.32, moss=0.7, extras=False)
    place(acc, t, 0, 0, 1.0, 0.0, SNOWY_LEAF)


def p_stump(acc, rng):
    t = Acc("s")
    stump(t, rng)
    keep(t, ("bark", "woodRing", "moss"))
    place(acc, t, 0, 0, 1.0, 0.0, SNOWY_LEAF)


def p_ice_small(acc, rng):
    for k in range(6):
        a = k * 1.1
        d = 0.0 if k == 0 else rng.uniform(0.3, 0.7)
        crystal(acc, math.cos(a) * d, math.sin(a) * d, 0, 1.5 if k == 0 else rng.uniform(0.5, 1.0), 0.28 if k == 0 else 0.17,
                ("ice", "icePale", "iceDeep")[k % 3], (math.cos(a) * d * 0.4, math.sin(a) * d * 0.4))
    drift(acc, 0, 0, 0.7, 0.18)


def p_drift(acc, rng):
    drift(acc, 0, 0, 1.4, 0.6)
    drift(acc, 1.2, 0.3, 0.8, 0.35, "snowShade")


# ---------------------------------------------------------------- village zone
def p_lodge(acc, rng, w, d, h):
    lodge(acc, rng, 0, 0, w, d, h)


def p_bridge(acc, rng):
    for i in range(13):
        y = -3.3 + i * 0.55
        box(acc, "logMid" if i % 2 else "logEnd", (0, y, 0.45 - math.sin(i / 12 * math.pi) * 0.35), (3.2, 0.45, 0.14), rotz=rng.uniform(-0.05, 0.05))
    for sx in (-1, 1):
        pts = [Vector((sx * 1.7, -3.5 + i * 0.875, 1.6 - math.sin(i / 8 * math.pi) * 0.55)) for i in range(9)]
        tube(acc, "rope", pts, [0.06] * 9, sides=5)
        for p in pts[1:-1]:
            tube(acc, "rope", [p, Vector((p.x, p.y, p.z - 1.0))], [0.03, 0.03], sides=4)
        for py in (-3.5, 3.5):
            box(acc, "logDark", (sx * 1.75, py, 0.95), (0.35, 0.35, 1.9))
            drift(acc, sx * 1.75, py, 0.2, 0.1)


def p_flags(acc, rng):
    for sx in (-1, 1):
        box(acc, "logDark", (sx * 3.6, 0, 2.2), (0.25, 0.25, 4.4))
        drift(acc, sx * 3.6, 0, 0.4, 0.2)
    for i in range(15):
        t = i / 14
        box(acc, ("flagR", "snow", "flagY", "flagG", "banner")[i % 5], (-3.6 + 7.2 * t, 0, 4.0 - math.sin(t * math.pi) * 0.8), (0.36, 0.04, 0.5), roty=rng.uniform(-0.15, 0.15))
    tube(acc, "rope", [Vector((-3.6 + 7.2 * i / 8, 0, 4.3 - math.sin(i / 8 * math.pi) * 0.8)) for i in range(9)], [0.03] * 9, sides=4)


def p_cairn(acc, rng):
    z = 0.0
    for i in range(5):
        s = 1.1 - i * 0.17
        box(acc, "cliffLight" if i % 2 else "cliff", (0, 0, z + s * 0.2), (s, s * 0.85, s * 0.4), rotz=rng.uniform(0, 1.5))
        z += s * 0.4
    drift(acc, 0, 0, 0.22, 0.1)
    box(acc, "flagR", (0.28, 0, z - 0.1), (0.55, 0.05, 0.3))


def logs(acc, cx, cy, n, length, rows=3):
    for r in range(rows):
        for i in range(n - r):
            x = cx - (n - r - 1) * 0.2 + i * 0.4
            tube(acc, "logMid" if (i + r) % 2 else "logDark", [Vector((x, cy - length / 2, 0.2 + r * 0.34)), Vector((x, cy + length / 2, 0.2 + r * 0.34))], [0.2, 0.2], sides=8)
            tube(acc, "logEnd", [Vector((x, cy - length / 2 - 0.01, 0.2 + r * 0.34)), Vector((x, cy - length / 2, 0.2 + r * 0.34))], [0.16, 0.16], sides=8)


def p_woodpile(acc, rng):
    logs(acc, 0, 0, 5, 1.6)
    box(acc, "snow", (0, 0, 1.12), (1.2, 1.65, 0.16))


def p_sled(acc, rng):
    for sx in (-1, 1):
        tube(acc, "logDark", [Vector((sx * 0.55, -1.2, 0.12)), Vector((sx * 0.55, 0.9, 0.12)), Vector((sx * 0.55, 1.35, 0.45))], [0.09, 0.09, 0.06], sides=6)
        for y in (-0.8, 0.5):
            box(acc, "logDark", (sx * 0.55, y, 0.35), (0.12, 0.12, 0.45))
    for i in range(7):
        box(acc, "logMid" if i % 2 else "logEnd", (0, -1.0 + i * 0.32, 0.62), (1.3, 0.28, 0.09))
    box(acc, "tentRed", (0, -0.35, 0.95), (0.9, 0.9, 0.55), taper=0.85)
    box(acc, "rope", (0, -0.35, 0.95), (0.95, 0.1, 0.6), taper=0.85)


# ---------------------------------------------------------------- ruins zone
def p_gate(acc, rng):
    for sx in (-1, 1):
        tower(acc, rng, sx * 6.2, 0, 9.0, 2.2, roof=True)
        box(acc, "castle", (sx * 3.7, 0, 3.8), (2.0, 2.4, 7.6))
        banner(acc, sx * 6.2, -2.5, 7.6)
    for i in range(24):
        x = -2.7 + (i + 0.5) * 5.4 / 24
        zb = 4.8 + 2.2 * math.sqrt(max(0.0, 1 - (x / 2.8) ** 2))
        box(acc, "castle", (x, 0, (zb + 7.6) / 2), (5.4 / 24 + 0.01, 2.2, max(0.05, 7.6 - zb)))
    for k in range(15):
        t = math.pi * k / 14
        box(acc, "castleLight" if k % 2 else "snowDeep", (math.cos(t) * 2.75, -1.2, 4.8 + math.sin(t) * 2.2), (0.66, 0.4, 0.56), roty=-(math.pi / 2 - t))
    box(acc, "castle", (0, 0, 8.2), (10.0, 2.2, 1.3))
    box(acc, "snow", (0, 0, 9.0), (10.1, 2.3, 0.3))
    icicles(acc, rng, -4.8, 4.8, -1.15, 7.55, 18, 0.3, 1.3)
    crystal(acc, 0, -1.2, 8.5, 1.2, 0.36, "crysCyan")


def p_wall(acc, rng, broken):
    for k in range(4):
        h = 4.2 - (rng.uniform(0.8, 2.6) if broken and k > 0 else 0.0)
        box(acc, "castleDark" if k % 2 else "castle", (-3.6 + k * 2.4, 0, h / 2), (2.4, 1.5, h))
        box(acc, "snow", (-3.6 + k * 2.4, 0, h + 0.14), (2.45, 1.6, 0.28))
        icicles(acc, rng, -4.7 + k * 2.4, -2.5 + k * 2.4, -0.82, h, 4)
    if broken:
        for k in range(6):
            box(acc, "castle", (rng.uniform(-3, 4), rng.uniform(-2.2, -1.2), 0.35), (rng.uniform(0.6, 1.1), 0.8, 0.7), rotz=rng.uniform(0, 3))


def p_tower(acc, rng):
    tower(acc, rng, 0, 0, 7.5, 2.1, roof=False)
    for k in range(5):
        boulder(acc, rng, 0.1, ("castle", "castle", "castleDark"))
        box(acc, "castle", (rng.uniform(-3.4, 3.4), rng.uniform(-3.0, -2.2), 0.35), (0.9, 0.8, 0.7), rotz=rng.uniform(0, 3))


def p_king(acc, rng):
    """FrozenKing v2 "Throne of Ice" (user picked 2026-12-07) - built by frost_statues.py"""
    g = {"__name__": "king"}
    src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "frost_statues.py"), encoding="utf-8").read()
    exec(src.replace("
", "
").rstrip().rsplit("
build()", 1)[0], g)
    PAL.update(g["PAL"])
    GLOW.update(g["GLOW"])
    g["statue_throne"](acc, rng)


def p_column(acc, rng):
    box(acc, "castle", (-2.6, 0, 1.4), (1.5, 1.5, 2.8))
    box(acc, "snow", (-2.6, 0, 2.95), (1.6, 1.6, 0.25))
    for k in range(4):
        box(acc, "castleLight" if k % 2 else "castle", (-0.9 + k * 1.15, k * 0.25 - 0.4, 0.7), (1.0, 1.4, 1.4), rotz=0.2 + rng.uniform(-0.1, 0.1))
        drift(acc, -0.9 + k * 1.15, k * 0.25 - 1.2, 0.35, 0.2)


def p_lamp(acc, rng):
    box(acc, "castleDark", (0, 0, 1.1), (0.35, 0.35, 2.2))
    box(acc, "goldOld", (0, 0, 2.3), (0.7, 0.7, 0.15))
    crystal(acc, 0, 0, 2.4, 0.7, 0.22, "crysCyan")
    drift(acc, 0, 0, 0.4, 0.2)


def p_banner(acc, rng):
    box(acc, "logDark", (0, 0, 2.4), (0.2, 0.2, 4.8))
    banner(acc, 0, -0.15, 4.6, "bannerRed")
    drift(acc, 0, 0, 0.4, 0.2)


# ---------------------------------------------------------------- glacier zone
def p_ribs(acc, rng):
    for i in range(4):
        y = -5 + i * 3.4
        R = 6.4 - abs(i - 1.5) * 0.6
        for sx in (-1, 1):
            pts = [Vector((sx * (6.0 - R + R * math.cos(t)), y + t * 0.8, R * 1.2 * math.sin(t))) for t in [k / 8 * (math.pi * 0.46) for k in range(9)]]
            tube(acc, "boneIce", pts, [0.68 * (1 - k / 11) for k in range(9)], sides=6)
            crystal(acc, pts[0].x, pts[0].y, 0, rng.uniform(0.8, 1.6), 0.5, "iceDeep", (sx * 0.2, 0))
        tube(acc, "boneIceDark", [Vector((-0.9, y + 1.2, R * 1.17)), Vector((0, y + 1.7, R * 1.2 + 0.45)), Vector((0.9, y + 1.2, R * 1.17))], [0.34, 0.6, 0.34], sides=6)


def p_skull(acc, rng):
    box(acc, "boneIce", (0, 0.8, 2.0), (3.8, 4.2, 3.0), taper=0.7)
    box(acc, "boneIce", (0, -2.0, 1.1), (2.2, 2.4, 1.5), taper=0.8)
    for sx in (-1, 1):
        glow_orb(acc, "cliffDark", Vector((sx * 0.95, -1.15, 2.4)), 0.55)
        glow_orb(acc, "crysCyan", Vector((sx * 0.95, -1.55, 2.4)), 0.22)
        base = Vector((sx * 1.5, -1.8, 1.0))
        tube(acc, "boneIceDark", [base, base + Vector((sx * 1.7, -1.2, -0.5)), base + Vector((sx * 2.6, -2.4, 0.7)), base + Vector((sx * 2.1, -2.8, 2.4))], [0.5, 0.42, 0.28, 0.04], sides=6)
    for k in range(5):
        box(acc, "boneIceDark", (-0.8 + k * 0.4, -3.15, 0.5), (0.22, 0.2, 0.55), taper=0.2, roty=math.pi)
    drift(acc, 0, 1.6, 2.0, 0.9)


def p_crystals(acc, rng):
    for k in range(9):
        a = rng.uniform(0, math.tau)
        d = 0.0 if k == 0 else rng.uniform(0.6, 2.4)
        crystal(acc, math.cos(a) * d, math.sin(a) * d, 0, 7.5 if k == 0 else rng.uniform(2.2, 5.0), 0.9 if k == 0 else rng.uniform(0.3, 0.6),
                ("crysCyan", "ice", "crysViolet", "icePale", "iceDeep")[k % 5], (math.cos(a) * d * 0.12, math.sin(a) * d * 0.12))
    drift(acc, 0, 0, 2.4, 0.8)


def p_floating(acc, rng):
    crystal(acc, 0, 0, 4.0, 2.4, 0.7, "ice")
    crystal(acc, 0, 0, 4.0, -1.6, 0.7, "iceDeep")
    for k in range(4):
        a = k * 1.6
        crystal(acc, math.cos(a) * 1.6, math.sin(a) * 1.0, 4.0 + math.sin(a * 2) * 0.6, 0.75, 0.19, "crysCyan")


def p_arch(acc, rng):
    pts = [Vector((math.cos(math.pi * k / 10) * 4.2, math.sin(k * 1.7) * 0.25, math.sin(math.pi * k / 10) * 5.0)) for k in range(11)]
    tube(acc, "ice", pts, [1.1 - 0.4 * math.sin(math.pi * k / 10) for k in range(11)], sides=6)
    icicles(acc, rng, -2.6, 2.6, 0, 4.1, 12, 0.4, 1.5)
    for sx in (-1, 1):
        for k in range(3):
            crystal(acc, sx * (4.2 + rng.uniform(-0.7, 0.9)), rng.uniform(-0.9, 0.9), 0, rng.uniform(1.2, 3.0), 0.4, ("iceDeep", "icePale", "crysCyan")[k], (sx * 0.2, 0))
        drift(acc, sx * 4.2, 0, 1.4, 0.6)


# ---------------------------------------------------------------- camp (safe spot: bonfire regen, warp, quests)
def tent(acc, rng, x, y, yaw, col):
    rot = Matrix.Rotation(yaw, 3, "Z")
    w, d, h = 1.7, 3.2, 2.3

    def P(u, v, z):
        return rot @ Vector((u, v, 0)) + Vector((x, y, z))

    def quad(c, pts):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in pts])
        acc.add(c, bm)

    for sx in (-1, 1):
        quad(col, [P(sx * w, -d / 2, 0), P(sx * w, d / 2, 0), P(0, d / 2, h), P(0, -d / 2, h)])
        quad("snow", [P(sx * w * 0.5, -d / 2 - 0.05, h * 0.5 + 0.12), P(sx * w * 0.5, d / 2 + 0.05, h * 0.5 + 0.12), P(0, d / 2 + 0.05, h + 0.14), P(0, -d / 2 - 0.05, h + 0.14)])
    quad(col, [P(-w, d / 2, 0), P(w, d / 2, 0), P(0, d / 2, h)])
    quad("logDark", [P(-w * 0.45, -d / 2 + 0.05, 0), P(w * 0.45, -d / 2 + 0.05, 0), P(0, -d / 2 + 0.05, h * 0.72)])
    for sx in (-1, 1):
        quad("tentCream", [P(sx * w, -d / 2, 0), P(sx * w * 0.45, -d / 2, 0), P(0, -d / 2, h * 0.72), P(0, -d / 2, h)])
        tube(acc, "logDark", [P(sx * 0.45, -d / 2 - 0.1, h - 0.45), P(-sx * 0.12, -d / 2 - 0.1, h + 0.5)], [0.07, 0.07], sides=5)


def bonfire(acc, rng, x, y):
    for k in range(10):
        a = k * math.tau / 10
        box(acc, "cliff", (x + math.cos(a) * 1.25, y + math.sin(a) * 1.25, 0.2), (0.55, 0.42, 0.42), rotz=a)
    for k in range(5):
        a = k * math.tau / 5
        tube(acc, "logDark", [Vector((x + math.cos(a) * 0.9, y + math.sin(a) * 0.9, 0.1)), Vector((x, y, 1.25))], [0.16, 0.12], sides=6)
    for k in range(8):
        crystal(acc, x + rng.uniform(-0.45, 0.45), y + rng.uniform(-0.45, 0.45), 0.2, rng.uniform(0.7, 1.9), rng.uniform(0.16, 0.34), "fire" if k % 2 else "winWarm")


def crate(acc, x, y, s, z=0.0):
    box(acc, "logMid", (x, y, z + s / 2), (s, s, s))
    for zz in (z + 0.06, z + s - 0.06):
        box(acc, "logDark", (x, y, zz), (s + 0.05, s + 0.05, 0.1))
    box(acc, "snow", (x, y, z + s + 0.05), (s * 0.9, s * 0.9, 0.1))


def p_camp(acc, rng):
    bm = lathe(acc, "snowDeep", [(0.0, 0.03), (11.0, 0.03), (11.4, 0.0), (0.0, 0.0)], segs=28)
    acc.add("snowDeep", bm)
    bonfire(acc, rng, 0, 0)
    for a in (-0.5, 0.75, 2.4, 3.65):  # log seats
        c = Vector((math.cos(a) * 2.7, math.sin(a) * 2.7, 0.32))
        d = Vector((-math.sin(a), math.cos(a), 0))
        tube(acc, "logMid", [c - d * 0.9, c + d * 0.9], [0.32, 0.32], sides=8)
        tube(acc, "logEnd", [c + d * 0.9, c + d * 0.93], [0.27, 0.27], sides=8)
    tent(acc, rng, -6.2, 1.6, math.radians(65), "tentBlue")
    tent(acc, rng, 0.4, 6.6, 0.0, "tentRed")
    tent(acc, rng, 6.4, 1.8, math.radians(-65), "tentBlue")
    # supplies, wood, sled-side clutter
    for x, y, s in ((3.9, 4.7, 0.9), (4.9, 4.5, 0.7), (-3.9, 4.9, 0.8)):
        crate(acc, x, y, s)
    crate(acc, 3.9, 4.7, 0.6, 0.9)
    logs(acc, -3.0, 5.6, 4, 1.3)


def add_floor_camp_pieces():
    """the SAME warp waystone, quest board, palisade (gates N + S, tall wall), torches and banners as the Floor 1-3 camps
    (user 2026-12-07: use the ones that already exist) - built by camp_v2.py itself, not re-modelled here"""
    g = {"CAMP_KIT_ONLY": True, "__name__": "frostcamp"}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), g)
    random.seed(17)
    coll = bpy.data.collections["FK_Camp"]
    at = next(o for o in coll.objects if o.type == "MESH").location.copy()
    g["coll"] = coll
    k = g["Kit"]("FCamp")
    k.colliders, k.anchors = [], {}
    g["waystone"](k, -5.6, -3.4)
    g["quest_board"](k, 3.4, -6.4, -15)
    g["palisade"](k)
    half, r = g["GATE_HALF"], g["R_FENCE"]
    for sy in (-1, 1):
        for sx in (-1, 1):
            g["torch"](k, sx * (half + 0.75), sy * (r - 0.7))
    for sx in (-1, 1):
        g["banner_pole"](k, sx * (half + 1.6), -r - 0.6, 0 if sx > 0 else 180)
    for ob in k.finish():
        ob.location = at


def p_packspot(acc, rng):
    """sample monster camp: dark snow patch (r 14 studs) + 2 melee (red) in front, 1 ranged (purple) behind"""
    bm = lathe(acc, "patch", [(0.0, 0.04), (4.9, 0.04), (5.1, 0.0), (0.0, 0.0)], segs=24)
    acc.add("patch", bm)
    for x, y, col in ((-1.8, -1.2, "melee"), (1.8, -1.2, "melee"), (0.0, 2.2, "ranged")):
        box(acc, col, (x, y, 0.8), (1.0, 0.8, 1.2))
        box(acc, col, (x, y, 1.7), (0.7, 0.7, 0.6))
        if col == "ranged":
            box(acc, "logDark", (x + 0.75, y, 1.2), (0.12, 0.12, 2.4))
            glow_orb(acc, "crysViolet", Vector((x + 0.75, y, 2.5)), 0.24)
        else:
            box(acc, "icePale", (x + 0.7, y - 0.2, 1.0), (0.16, 0.16, 1.3), roty=0.5)
    for k in range(5):
        a = k * 1.3
        t = Acc("pr")
        lush_rock(t, rng, 0.5, moss=0.5)
        keep(t, ("stone", "moss"))
        place(acc, t, math.cos(a) * 5.0, math.sin(a) * 5.0, rng.uniform(0.5, 0.9), a, SNOWY_LEAF)


# ---------------------------------------------------------------- catalogue: (name, builder, width, depth)
GROUPS = {
    "1_Boundary": [("MountainS", lambda a, r: mountain(a, r, 13, 8), 20, 14), ("MountainM", lambda a, r: mountain(a, r, 19, 10), 25, 17),
                   ("MountainL", lambda a, r: mountain(a, r, 26, 12), 30, 20)],
    "2_Trees": [("PineX1", lambda a, r: p_pine(a, r, 1), 5, 5), ("PineX2", lambda a, r: p_pine(a, r, 2), 9, 8),
                ("FrostTreeX1", lambda a, r: frost_tree(a, r, 0, 0, 1), 6, 5), ("LilacTreeX1", lambda a, r: frost_tree(a, r, 0, 0, 1, LILAC), 6, 5),
                ("LilacTreeX2", lambda a, r: frost_tree(a, r, 0, 0, 2, LILAC), 11, 8), ("DeadTree", p_dead, 5, 5)],
    "3_Ground": [("BushS", lambda a, r: p_bush(a, r, 1.2), 3, 3), ("BushL", lambda a, r: p_bush(a, r, 1.8), 4, 4),
                 ("RockS", lambda a, r: p_rock(a, r, 0.7), 2.5, 3), ("RockL", lambda a, r: p_rock(a, r, 2.0), 4.5, 4),
                 ("DryGrass", p_grass, 2.5, 3), ("FrostFlowers", p_flowers, 2.5, 3), ("IceMushrooms", p_mushrooms, 2.5, 3),
                 ("IceShards", p_ice_small, 2.5, 3), ("SnowDrift", p_drift, 5, 4), ("SnowLog", p_log, 4, 3), ("SnowStump", p_stump, 3, 3)],
    "4_Village": [("LodgeBig", lambda a, r: p_lodge(a, r, 7.0, 4.6, 2.9), 10, 8), ("LodgeSmall", lambda a, r: p_lodge(a, r, 5.2, 4.0, 2.5), 8, 8),
                  ("RopeBridge", p_bridge, 6, 8), ("PrayerFlags", p_flags, 9, 3), ("Cairn", p_cairn, 3, 3), ("Woodpile", p_woodpile, 3.5, 3),
                  ("Sled", p_sled, 3, 4)],
    "5_Ruins": [("RuinGate", p_gate, 18, 8), ("RuinWall", lambda a, r: p_wall(a, r, False), 11, 4), ("RuinWallBroken", lambda a, r: p_wall(a, r, True), 11, 5),
                ("BrokenTower", p_tower, 8, 7), ("FrozenKing", p_king, 8, 6), ("FallenColumn", p_column, 8, 4), ("AetherLamp", p_lamp, 3, 3),
                ("Banner", p_banner, 3, 3)],
    "6_Glacier": [("BeastRibs", p_ribs, 15, 14), ("BeastSkull", p_skull, 9, 10), ("CrystalCluster", p_crystals, 8, 7),
                  ("FloatingShard", p_floating, 6, 5), ("IceArch", p_arch, 12, 5)],
    "7_Camp": [("Camp", p_camp, 25, 24), ("MonsterPack", p_packspot, 12, 12)],
}
ROWS = {"1_Boundary": 3, "2_Trees": 6, "3_Ground": 6, "4_Village": 7, "5_Ruins": 8, "6_Glacier": 5, "7_Camp": 2}
# viewport layout: columns of groups, front to back (camp nearest, mountain wall pieces farthest)
COLUMNS = [("7_Camp", "3_Ground", "2_Trees", "1_Boundary"), ("4_Village", "5_Ruins", "6_Glacier")]


def build_all():
    scn = bpy.data.scenes.get("FrostKit") or bpy.data.scenes.new("FrostKit")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
        if c.name.startswith("FK_"):
            bpy.data.collections.remove(c)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    gm = bpy.data.materials.get("FK_Ground") or bpy.data.materials.new("FK_Ground")
    gm.use_nodes = True
    b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(hexc("C9D8EE")), 1)
    b.inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new("FK_Ground")
    me.from_pydata([(-40, -40, -0.01), (230, -40, -0.01), (230, 200, -0.01), (-40, 200, -0.01)], [], [(0, 1, 2, 3)])
    me.materials.append(gm)
    scn.collection.objects.link(bpy.data.objects.new("FK_Ground", me))
    sun = bpy.data.objects.new("FK_Sun", bpy.data.lights.new("FK_Sun", "SUN"))
    sun.data.energy, sun.data.color = 2.7, (1.0, 0.93, 0.85)
    sun.rotation_euler = (math.radians(52), 0, math.radians(32))
    scn.collection.objects.link(sun)
    w = bpy.data.worlds.get("FK_World") or bpy.data.worlds.new("FK_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin(hexc("9FBBE0")), 1)
    bg.inputs["Strength"].default_value = 0.75
    scn.world = w
    cam = bpy.data.objects.new("FK_Cam", bpy.data.cameras.new("FK_Cam"))
    scn.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    scn.camera = cam
    textmat = bpy.data.materials.get("FK_Text") or bpy.data.materials.new("FK_Text")
    textmat.use_nodes = True
    tb = next(n for n in textmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tb.inputs["Base Color"].default_value = (0.01, 0.015, 0.03, 1)

    layout = {}
    order = []
    for ci, column in enumerate(COLUMNS):
        order += [(ci, g) for g in column]
    col_y = [0.0, 0.0]
    for ci, group in order:
        items = GROUPS[group]
        gx = ci * 100.0
        per = ROWS[group]
        rows = [items[i:i + per] for i in range(0, len(items), per)]
        y = col_y[ci]
        total_w = 0.0
        colls, stats = [], []
        for row in rows:
            x = gx
            depth = max(it[3] for it in row)
            for name, fn, width, d in row:
                coll = bpy.data.collections.new("FK_" + name)
                scn.collection.children.link(coll)
                rng = random.Random(hash_name(name))
                random.seed(hash_name(name))
                acc = Acc(name)
                fn(acc, rng)
                tris = acc.finish(coll)
                cx = x + width / 2
                for ob in coll.objects:
                    ob.location = (cx, y, 0)
                cu = bpy.data.curves.new("FK_T_" + name, "FONT")
                cu.body = name
                cu.align_x = "CENTER"
                cu.size = max(0.45, min(1.6, width * 0.11))
                t = bpy.data.objects.new("FK_T_" + name, cu)
                t.location = (cx, y - d / 2 - cu.size * 1.2, 0.05)
                cu.materials.append(textmat)
                coll.objects.link(t)
                colls.append(coll)
                stats.append(f"{name} {tris}")
                x += width + 1.0
            total_w = max(total_w, x - gx)
            y += depth + 9.0
        layout[group] = (colls, gx, total_w, y)
        col_y[ci] = y + 8.0
        print(group, "|", ", ".join(stats))
    return scn, cam, layout


def hash_name(name):
    return sum((i + 1) * ord(c) for i, c in enumerate(name))


def render_group(scn, cam, layout, group, res=(1600, 900), elev=32):
    colls = layout[group][0]
    for c in scn.collection.children:
        c.hide_render = c not in colls
    bpy.context.view_layer.update()
    pts = []
    for c in colls:
        for ob in c.objects:
            pts += [ob.matrix_world @ Vector(co) for co in ob.bound_box]
    e = math.radians(elev)
    fwd = Vector((0, math.cos(e), -math.sin(e)))
    up = Vector((0, math.sin(e), math.cos(e)))
    xs = [p.x for p in pts]
    vs = [p.dot(up) for p in pts]
    mid = Vector(((min(xs) + max(xs)) / 2, 0, 0)) + up * ((min(vs) + max(vs)) / 2)
    cam.location = mid - fwd * 260
    cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = max((max(xs) - min(xs)), (max(vs) - min(vs)) * res[0] / res[1]) * 1.06
    cam.data.clip_end = 2000
    scn.render.resolution_x, scn.render.resolution_y = res
    scn.render.filepath = os.path.join(OUT, f"Kit_{group}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", scn.render.filepath)


KIT_SCENE, KIT_CAM, KIT_LAYOUT = build_all()
add_floor_camp_pieces()
for _g in globals().get("KIT_RENDER", list(GROUPS)):
    render_group(KIT_SCENE, KIT_CAM, KIT_LAYOUT, _g, elev=42 if _g == "7_Camp" else 30)
for _c in KIT_SCENE.collection.children:
    _c.hide_render = False
