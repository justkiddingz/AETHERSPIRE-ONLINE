"""
Aetherspire Online - Floor 5 "Cinder Depths" PROP KIT + CAMP, direction A + B mixed (user 2026-12-07: "A mixed with B", "go").
Open caldera sky + volcano + red peaks + ember forest (B) with the ancient forge (A). Zones: Ashen Tunnels 61-65,
Lava Rivers 66-70, Obsidian Forge 71-75. No skulls, no modelled smoke, nothing floating. Nothing goes into Studio
before the user approves. Every prop: origin = ground centre, metres (x 2.85 = studs), collection "CK_<Name>".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/cinder_kit.py", encoding="utf-8").read(), {})
Scene "CinderKit"; sheets rendered to Assets/Blender/Floor5Cinder/Kit_<group>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["CINDER_TAGS"] = ""  # helpers only
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "cinder_concepts.py"), encoding="utf-8").read(), _ns)
PAL.update({"patch": hexc("2E2426"), "melee": hexc("D9D2C4"), "ranged": hexc("6FD7E8"), "tentCream": hexc("E6D9BC"),
            "bannerF": hexc("8E2B22"), "flowerF": hexc("FFB23A"),
            "tentF": hexc("8E2E24"), "tentFd": hexc("52201E"), "lake": hexc("4F7E96")})


# ---------------------------------------------------------------- boundary: red peaks that overlap into one wall
def p_peaks(acc, rng, H, R):
    spire(acc, rng, 0, 0, H, R)
    for sx in (-1, 1):
        spire(acc, rng, sx * R * 0.85, rng.uniform(-0.1, 0.3) * R, H * rng.uniform(0.5, 0.7), R * 0.65, seam=sx > 0)
    spire(acc, rng, rng.uniform(-0.3, 0.3) * R, -R * 0.6, H * 0.3, R * 0.5, seam=False)
    for sx in (-1, 1):
        basalt_cluster(acc, rng, sx * R * 0.55, -R * 0.75, 9, 0.9, 1.5, 4.5)


def p_basalt_wall(acc, rng):
    for i in range(6):
        basalt_cluster(acc, rng, -7.5 + i * 3.0, rng.uniform(-0.6, 0.6), 9, 0.95, 4.0, 8.0)


def p_volcano(acc, rng):
    volcano(acc, rng, 0, 0, 30, 33)


# ---------------------------------------------------------------- nature
def p_tree(acc, rng, k, ramp):
    ember_tree(acc, rng, 0, 0, k, ramp)


def p_charred(acc, rng):
    dead_tree(acc, rng, 0, 0, 4.6)
    for k in range(5):
        a = k * 1.3
        box(acc, "scorch", (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.12), (0.5, 0.4, 0.24), rotz=a)


def p_bush(acc, rng, s):
    t = Acc("b")
    bush(t, rng, r=0.9, leaves=150)
    place(acc, t, 0, 0, s, 0.0, ASH_LEAF, thick=False)


def p_rock(acc, rng, s):
    t = Acc("r")
    lush_rock(t, rng, 0.8, moss=0.4)
    keep(t, ("stone", "moss"))
    place(acc, t, 0, 0, s, 0.0, ROCKS)


def p_grass(acc, rng):
    dry_tuft(acc, rng, 30, 0.7, 0.3, 0.85)


def p_flowers(acc, rng):
    small_flowers(acc, rng, ("flowerF", "crysRed", "crysGold"), 16, 0.75)


def p_shrooms(acc, rng):
    for x, y, h, r in ((0, 0, 0.95, 0.44), (0.55, 0.25, 0.55, 0.28), (-0.45, -0.2, 0.4, 0.22)):
        mushroom(acc, rng, h, r, "crysOr", "capRed", at=(x, y, 0), spots=5)


def p_giant_shroom(acc, rng, s, cap):
    shroom(acc, rng, 0, 0, s, cap)
    shroom(acc, rng, 1.5 * s, -0.9 * s, s * 0.45, cap)


def p_columns(acc, rng):
    basalt_cluster(acc, rng, 0, 0, 11, 0.62, 0.8, 3.2)


def p_obsidian(acc, rng):
    for k in range(8):
        a = k * 0.9
        d = 0.0 if k == 0 else rng.uniform(0.35, 0.9)
        crystal(acc, math.cos(a) * d, math.sin(a) * d, 0, 2.4 if k == 0 else rng.uniform(0.7, 1.7), 0.42 if k == 0 else 0.24,
                ("obsid", "obsidShine")[k % 2], (math.cos(a) * d * 0.4, math.sin(a) * d * 0.4))
    glow_orb(acc, "crysOr", Vector((0.55, -0.55, 0.2)), 0.18)


def p_log(acc, rng):
    t = Acc("l")
    log_prop(t, rng, L=2.6, r=0.32, moss=0.2, extras=False)
    place(acc, t, 0, 0, 1.0, 0.0, {k: "scorch" for k in ("bark", "moss", "mossDark", "mossLight")})
    for x in (-0.7, 0.2, 0.9):
        box(acc, "ember", (x, -0.3, 0.42), (0.22, 0.08, 0.07), rotz=rng.uniform(-0.3, 0.3))


# ---------------------------------------------------------------- Ashen Tunnels
def p_hoist(acc, rng):
    mine_hoist(acc, rng, 0, 1.5)


def p_cart(acc, rng):
    for sx in (-0.65, 0.65):
        box(acc, "iron", (sx, 0, 0.1), (0.14, 4.0, 0.14))
    for k in range(4):
        box(acc, "woodDark", (0, -1.6 + k * 1.1, 0.04), (1.9, 0.35, 0.08))
    ore_cart(acc, rng, 0, 0)


def p_tunnel(acc, rng):
    """mine mouth: a mound of dark rock with a timber frame, a lantern each side and rails running out"""
    for x, y, z, q in ((-4.2, 1.2, 1.8, 3.8), (4.2, 1.2, 1.8, 3.8), (-3.0, 1.8, 4.6, 3.2), (3.0, 1.8, 4.6, 3.2), (0.0, 2.0, 5.9, 3.6),
                       (-5.8, 0.4, 0.8, 2.2), (5.8, 0.4, 0.8, 2.2), (0.0, 3.4, 3.0, 4.6)):
        box(acc, rng.choice(("basalt", "basaltDark", "basaltLight")), (x, y, z), (q, q * 0.9, q), rotz=rng.uniform(-0.5, 0.5), taper=0.72)
    box(acc, "scorch", (0, -0.05, 1.9), (4.0, 0.6, 3.8))
    for sx in (-1, 1):
        box(acc, "wood", (sx * 2.1, -0.7, 2.0), (0.55, 0.55, 4.0))
        tube(acc, "woodDark", [Vector((sx * 2.1, -0.75, 2.9)), Vector((sx * 1.0, -0.75, 4.0))], [0.16, 0.16], sides=6)
        box(acc, "iron", (sx * 2.75, -0.85, 2.9), (0.7, 0.14, 0.14))
        crystal(acc, sx * 3.0, -0.85, 2.15, 0.65, 0.2, "crysOr")
        box(acc, "iron", (sx * 0.65, -2.6, 0.1), (0.14, 4.4, 0.14))
    box(acc, "woodDark", (0, -0.75, 4.25), (5.4, 0.7, 0.6))
    for k in range(4):
        box(acc, "woodDark", (0, -4.2 + k * 1.1, 0.04), (1.9, 0.35, 0.08))


def p_crates(acc, rng):
    for x, y, q, z in ((0, 0, 1.1, 0), (1.15, 0.25, 0.85, 0), (0.15, 0.1, 0.7, 1.1)):
        box(acc, "wood", (x, y, z + q / 2), (q, q, q), rotz=0.2)
        for zz in (z + 0.07, z + q - 0.07):
            box(acc, "woodDark", (x, y, zz), (q + 0.06, q + 0.06, 0.11), rotz=0.2)
    spun_at(acc, "wood", -1.15, 0.0, [(0.38, 0.0), (0.5, 0.55), (0.38, 1.1), (0.0, 1.1)], segs=10)
    for z in (0.2, 0.85):
        spun_at(acc, "iron", -1.15, 0.0, [(0.46, z), (0.47, z + 0.1), (0.42, z + 0.1)], segs=10)


def p_rune(acc, rng):
    box(acc, "basaltDark", (0, 0, 0.25), (1.7, 1.4, 0.5))
    box(acc, "basaltLight", (0, 0, 2.0), (1.15, 0.8, 3.2), taper=0.6, roty=0.06)
    for k, w in enumerate((0.55, 0.3, 0.45)):
        box(acc, "ember", (0, -0.42 + k * 0.05, 1.3 + k * 0.7), (w, 0.1, 0.14), roty=(k - 1) * 0.5)


def p_lantern(acc, rng):
    box(acc, "woodDark", (0, 0, 1.5), (0.24, 0.24, 3.0))
    box(acc, "woodDark", (0.45, 0, 2.85), (1.0, 0.16, 0.16))
    box(acc, "iron", (0.85, 0, 2.55), (0.06, 0.06, 0.45))
    box(acc, "iron", (0.85, 0, 2.3), (0.5, 0.5, 0.1))
    box(acc, "crysOr", (0.85, 0, 1.98), (0.34, 0.34, 0.54))
    box(acc, "iron", (0.85, 0, 1.66), (0.44, 0.44, 0.1))


# ---------------------------------------------------------------- Lava Rivers
def p_bridge(acc, rng):
    """stone forge bridge, deck level with the ground at both ends (bridge / junction standard)"""
    for i in range(7):
        for sx in (-1.5, -0.5, 0.5, 1.5):
            box(acc, rng.choice(("stoneF", "stoneFDark", "stoneF", "stoneFLight")), (sx * 2.0, -5.4 + i * 1.8, 0.1), (1.9, 1.72, 0.2))
    for sx in (-1, 1):
        box(acc, "stoneFDark", (sx * 4.3, 0, 0.55), (0.6, 10.6, 1.1))
        box(acc, "stoneFLight", (sx * 4.3, 0, 1.18), (0.75, 10.8, 0.16))
        for y in (-5.8, 5.8):
            box(acc, "stoneF", (sx * 4.3, y, 0.95), (1.0, 1.0, 1.9))
            flame(acc, rng, sx * 4.3, y, 1.9, 0.5)


def p_stepping(acc, rng):
    for ix in range(-2, 3):
        for iy in range(7):
            column(acc, rng, ix * 1.15 + (0.55 if iy % 2 else 0), -3.0 + iy, 0.3 + rng.uniform(-0.05, 0.1), 0.68)


def p_pool(acc, rng, r):
    pool(acc, rng, 0, 0, r)


def p_lavafall(acc, rng):
    spire(acc, rng, 0, 1.5, 12, 4.2, seam=False)
    for sx in (-1, 1):
        basalt_cluster(acc, rng, sx * 3.2, 0.6, 9, 0.9, 2.0, 7.0)
    tube(acc, "lava", [Vector((0, 0.2, 8.4)), Vector((0.15, -2.2, 6.2)), Vector((-0.1, -3.6, 2.6)), Vector((0, -4.4, 0.0))], [0.45, 0.7, 0.85, 1.25], sides=7)
    pool(acc, rng, 0, -5.4, 2.6)


def p_vent(acc, rng):
    spun_at(acc, "basaltDark", 0, 0, [(1.7, 0.0), (1.1, 0.55), (0.65, 1.05), (0.45, 0.9), (0.0, 0.85)], segs=9)
    flame(acc, rng, 0, 0, 0.9, 0.8)
    for k in range(6):
        a = k * 1.05
        box(acc, "scorch", (math.cos(a) * 1.8, math.sin(a) * 1.8, 0.12), (0.6, 0.45, 0.3), rotz=a, taper=0.7)


def p_channel(acc, rng):
    box(acc, "lava", (0, 0, 0.025), (1.7, 7.8, 0.05))
    for sx in (-1, 1):
        for i in range(7):
            box(acc, "stoneFLight" if i % 4 == 0 else "stoneFDark", (sx * 1.1, -3.36 + i * 1.12, 0.25), (0.5, 1.05, 0.5))
    for i in range(6):
        r = rng.uniform(0.2, 0.5)
        spun_at(acc, "lavaHot", rng.uniform(-0.35, 0.35), -3.2 + i * 1.28, [(r, 0.07), (0.0, 0.08)], segs=rng.randint(5, 7))


# ---------------------------------------------------------------- Obsidian Forge
def p_gate(acc, rng):
    forge_gate(acc, rng, 0, passable=True)


def p_wall(acc, rng, broken):
    for k in range(4):
        h = 6.0 - (rng.uniform(1.2, 3.6) if broken and k > 0 else 0.0)
        x = -4.8 + k * 3.2
        box(acc, "stoneFDark" if k % 2 else "stoneF", (x, 0, h / 2), (3.22, 2.4, h))
        box(acc, "stoneFLight", (x, 0, h + 0.2), (3.35, 2.65, 0.4))
        if h > 4:
            box(acc, "bronze", (x, -1.24, h * 0.55), (0.9, 0.12, 1.9), taper=0.8)
            box(acc, "lavaHot", (x, -1.33, h * 0.55), (0.4, 0.06, 0.9))
    if broken:
        for _ in range(7):
            box(acc, "stoneF", (rng.uniform(-4, 5), rng.uniform(-3.0, -1.8), 0.35), (rng.uniform(0.7, 1.3), 0.9, 0.7), rotz=rng.uniform(0, 3), taper=0.85)


def p_anvil(acc, rng):
    forge_anvil(acc, rng, 0, 0)


def p_crucible(acc, rng):
    forge_crucible(acc, rng, 0, 2.5)


def p_brazier(acc, rng):
    brazier(acc, rng, 0, 0, 1.0)


def p_furnace(acc, rng):
    box(acc, "stoneFDark", (0, 0, 0.35), (4.6, 3.8, 0.7))
    box(acc, "stoneF", (0, 0, 2.2), (3.8, 3.0, 3.0), taper=0.88)
    box(acc, "bronze", (0, 0, 3.85), (3.6, 2.9, 0.35))
    box(acc, "stoneF", (0, 0.3, 5.3), (1.6, 1.5, 2.6), taper=0.8)
    box(acc, "iron", (0, 0.3, 6.75), (1.5, 1.4, 0.3))
    flame(acc, rng, 0, 0.3, 6.9, 0.7)
    box(acc, "scorch", (0, -1.46, 1.75), (1.8, 0.2, 1.6))
    box(acc, "lava", (0, -1.6, 1.55), (1.45, 0.1, 1.05))
    box(acc, "lavaHot", (0, -1.68, 1.4), (0.85, 0.08, 0.6))
    for k in range(5):
        box(acc, "iron", (-0.72 + k * 0.36, -1.76, 1.75), (0.1, 0.1, 1.6))


def p_ingots(acc, rng):
    for k, (x, y, z) in enumerate([(i * 0.55 - 0.82, j * 0.5 - 0.25, 0.18) for i in range(4) for j in range(2)]
                                  + [(i * 0.55 - 0.55, 0.0, 0.52) for i in range(3)] + [(0.0, 0.0, 0.86)]):
        box(acc, "bronzeLight" if k % 3 == 0 else "bronze", (x, y, z), (0.48, 0.95 if z > 0.2 else 0.45, 0.32), taper=0.82)


def p_columnf(acc, rng):
    box(acc, "stoneFDark", (-2.4, 0, 0.35), (2.1, 2.1, 0.7))
    box(acc, "stoneF", (-2.4, 0, 2.2), (1.45, 1.45, 3.0))
    box(acc, "bronze", (-2.4, 0, 3.3), (1.6, 1.6, 0.3))
    for k in range(3):
        box(acc, "stoneFLight" if k % 2 else "stoneF", (0.0 + k * 1.45, k * 0.3 - 0.4, 0.68), (1.3, 1.35, 1.35), rotz=0.2 + rng.uniform(-0.1, 0.1))


def p_banner(acc, rng):
    box(acc, "iron", (0, 0, 2.4), (0.2, 0.2, 4.8))
    box(acc, "bronze", (0, -0.15, 4.6), (1.6, 0.14, 0.14))
    box(acc, "bannerF", (0, -0.18, 3.1), (1.3, 0.07, 2.9))
    for sx in (-1, 1):
        box(acc, "bannerF", (sx * 0.38, -0.18, 1.35), (0.5, 0.07, 0.7), taper=0.2, roty=math.pi)
    box(acc, "bronzeLight", (0, -0.25, 3.3), (0.55, 0.06, 0.55), roty=math.pi / 4)


def p_chainposts(acc, rng):
    for sx in (-1, 1):
        box(acc, "stoneFDark", (sx * 4.0, 0, 0.3), (1.1, 1.1, 0.6))
        box(acc, "iron", (sx * 4.0, 0, 2.2), (0.5, 0.5, 3.6))
        box(acc, "bronze", (sx * 4.0, 0, 4.1), (0.75, 0.75, 0.28))
    chain(acc, Vector((-4.0, 0, 3.7)), Vector((4.0, 0, 3.7)), 1.2)


# ---------------------------------------------------------------- camp (safe spot: bonfire regen, warp, quests)
def _quad(acc, c, pts):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    acc.add(c, bm)


def camp_tent(acc, x, y, yaw):
    """forge-theme ridge tent: scorched crimson cloth, bronze edging, ember emblems, iron poles and a hanging lantern"""
    rot = Matrix.Rotation(yaw, 3, "Z")
    w, d, h = 1.7, 3.2, 2.4

    def P(u, v, z):
        return rot @ Vector((u, v, 0)) + Vector((x, y, z))

    for sx in (-1, 1):
        n = Vector((sx * h, 0, w)).normalized()

        def on(t, v, lift=0.05):  # point on the roof slope: t = 0 ground .. 1 ridge
            return P(sx * w * (1 - t) + n.x * lift, v, h * t + n.z * lift)

        _quad(acc, "tentF", [on(0, -d / 2, 0), on(0, d / 2, 0), on(0.62, d / 2, 0), on(0.62, -d / 2, 0)])
        _quad(acc, "tentFd", [on(0.62, -d / 2, 0), on(0.62, d / 2, 0), on(1, d / 2, 0), on(1, -d / 2, 0)])
        for t in (0.06, 0.62):
            tube(acc, "bronze", [on(t, -d / 2), on(t, d / 2)], [0.07, 0.07], sides=5)
        for k in range(5):  # scalloped bronze teeth hanging from the middle band
            v = -d / 2 + (k + 0.5) * d / 5
            _quad(acc, "bronze", [on(0.6, v - d / 11), on(0.6, v + d / 11), on(0.46, v)])
        _quad(acc, "bronzeLight", [on(0.24, -0.34, 0.07), on(0.36, 0.0, 0.07), on(0.24, 0.34, 0.07), on(0.1, 0.0, 0.07)])
        _quad(acc, "ember", [on(0.24, -0.15, 0.11), on(0.295, 0.0, 0.11), on(0.24, 0.15, 0.11), on(0.18, 0.0, 0.11)])
    _quad(acc, "tentFd", [P(-w, d / 2, 0), P(w, d / 2, 0), P(0, d / 2, h)])
    _quad(acc, "scorch", [P(-w * 0.5, -d / 2 + 0.08, 0), P(w * 0.5, -d / 2 + 0.08, 0), P(0, -d / 2 + 0.08, h * 0.76)])
    _quad(acc, "emberDark", [P(-w * 0.3, -d / 2 + 0.06, 0.04), P(w * 0.3, -d / 2 + 0.06, 0.04), P(0, -d / 2 + 0.06, h * 0.3)])
    for sx in (-1, 1):
        _quad(acc, "tentB", [P(sx * w, -d / 2, 0), P(sx * w * 0.5, -d / 2, 0), P(0, -d / 2, h * 0.76), P(0, -d / 2, h)])
        tube(acc, "iron", [P(sx * (w + 0.12), -d / 2 - 0.12, 0), P(-sx * 0.28, -d / 2 - 0.12, h + 0.55)], [0.09, 0.07], sides=6)
        crystal(acc, *P(-sx * 0.28, -d / 2 - 0.12, h + 0.55), 0.42, 0.11, "bronzeLight")
        for v in (-d / 2 + 0.4, d / 2 - 0.4):
            peg = P(sx * (w + 0.75), v, 0.06)
            tube(acc, "rope", [P(sx * w * 0.5, v, h * 0.5), peg], [0.025, 0.025], sides=4)
            box(acc, "iron", (peg.x, peg.y, 0.16), (0.12, 0.12, 0.36))
    tube(acc, "iron", [P(0, -d / 2 - 0.2, h), P(0, d / 2 + 0.2, h)], [0.1, 0.1], sides=6)
    lan = P(w * 0.62, -d / 2 - 0.3, 0)
    box(acc, "iron", (lan.x, lan.y, 1.5), (0.04, 0.04, 0.3))
    box(acc, "iron", (lan.x, lan.y, 1.36), (0.34, 0.34, 0.07))
    box(acc, "crysOr", (lan.x, lan.y, 1.14), (0.22, 0.22, 0.36))
    box(acc, "iron", (lan.x, lan.y, 0.93), (0.3, 0.3, 0.07))


def camp_pavilion(acc, x, y):
    """the smith-captain's round tent: banded wall, cone roof with a bronze rim and a flame finial"""
    spun_at(acc, "tentFd", x, y, [(1.72, 0.0), (1.66, 1.55), (0.0, 1.55)], segs=10)
    for z in (0.18, 1.36):
        spun_at(acc, "bronze", x, y, [(1.76, z), (1.76, z + 0.13), (1.6, z + 0.13)], segs=10)
    spun_at(acc, "tentF", x, y, [(2.05, 1.55), (1.05, 2.55), (0.3, 3.15), (0.0, 3.45)], segs=10)
    spun_at(acc, "bronze", x, y, [(2.1, 1.5), (2.08, 1.66), (1.9, 1.74)], segs=10)
    for k in range(10):
        a = (k + 0.5) * math.tau / 10
        out = Vector((math.cos(a), math.sin(a), 0))
        tan = Vector((-math.sin(a), math.cos(a), 0))
        c = Vector((x, y, 0)) + out * 1.99
        _quad(acc, "tentB" if k % 2 else "bronzeLight", [c + tan * 0.5 + Vector((0, 0, 1.52)), c - tan * 0.5 + Vector((0, 0, 1.52)), c + Vector((0, 0, 1.12))])
    box(acc, "scorch", (x, y - 1.67, 0.72), (1.05, 0.12, 1.42), taper=0.7)
    box(acc, "emberDark", (x, y - 1.74, 0.34), (0.55, 0.05, 0.55), taper=0.3)
    for sx in (-1, 1):
        box(acc, "iron", (x + sx * 0.72, y - 1.76, 0.9), (0.12, 0.12, 1.8))
        flame(acc, random.Random(3 + sx), x + sx * 0.72, y - 1.76, 1.8, 0.28)
    box(acc, "iron", (x, y, 3.6), (0.1, 0.1, 0.5))
    spun_at(acc, "bronze", x, y, [(0.1, 3.75), (0.28, 3.95), (0.2, 4.0), (0.0, 3.95)], segs=8)
    flame(acc, random.Random(9), x, y, 3.95, 0.4)


def camp_anvil(acc, x, y):
    spun_at(acc, "woodDark", x, y, [(0.46, 0.0), (0.42, 0.5), (0.0, 0.5)], segs=9)
    box(acc, "iron", (x, y, 0.6), (0.5, 0.36, 0.2), taper=0.7)
    box(acc, "ironLight", (x + 0.05, y, 0.82), (0.9, 0.42, 0.24))
    tube(acc, "ironLight", [Vector((x - 0.38, y, 0.83)), Vector((x - 0.85, y, 0.9))], [0.16, 0.02], sides=6)
    box(acc, "lavaHot", (x + 0.15, y, 0.97), (0.5, 0.1, 0.07))
    tube(acc, "wood", [Vector((x + 0.62, y - 0.25, 0.05)), Vector((x + 0.45, y - 0.1, 0.9))], [0.06, 0.06], sides=5)
    box(acc, "iron", (x + 0.44, y - 0.09, 0.98), (0.4, 0.22, 0.22), roty=0.25)


def camp_props(acc, rng):
    # smithing corner (east): anvil, quench barrel, bellows hearth, ingots
    camp_anvil(acc, 6.4, -2.0)
    spun_at(acc, "wood", 7.7, -1.2, [(0.4, 0.0), (0.52, 0.5), (0.42, 1.0), (0.0, 0.9)], segs=10)
    spun_at(acc, "lake" if "lake" in PAL else "iron", 7.7, -1.2, [(0.4, 0.96), (0.0, 0.97)], segs=10)
    box(acc, "stoneFDark", (8.1, -3.4, 0.45), (1.2, 1.4, 0.9), taper=0.88)
    box(acc, "lava", (8.1, -3.4, 0.93), (0.75, 0.9, 0.08))
    flame(acc, rng, 8.1, -3.4, 0.95, 0.45)
    box(acc, "woodDark", (8.1, -2.35, 0.55), (0.7, 0.75, 0.28), taper=0.8)
    for k, (ix, iy, iz) in enumerate(((5.3, -3.6, 0.1), (5.75, -3.55, 0.1), (5.5, -3.58, 0.3), (6.2, -3.5, 0.1))):
        box(acc, "bronzeLight" if k % 2 else "bronze", (ix, iy, iz), (0.4, 0.62, 0.2), taper=0.82)
    # weapon rack (west)
    for sy in (-1, 1):
        box(acc, "woodDark", (-8.2, -0.6 + sy * 1.0, 0.75), (0.16, 0.16, 1.5))
    for z in (0.45, 1.3):
        box(acc, "wood", (-8.2, -0.6, z), (0.14, 2.2, 0.14))
    for k, v in enumerate((-1.35, -0.75, -0.15, 0.2)):
        tube(acc, "wood" if k % 2 else "woodDark", [Vector((-7.85, v, 0.02)), Vector((-8.1, v, 2.0 + (k % 2) * 0.3))], [0.05, 0.05], sides=5)
        if k % 2:
            crystal(acc, -8.1, v, 2.28, 0.55, 0.14, "ironLight")
        else:
            box(acc, "iron", (-8.1, v, 2.0), (0.14, 0.5, 0.34), taper=0.6)
    # grindstone
    for sx in (-1, 1):
        box(acc, "woodDark", (-8.0 + sx * 0.28, 3.7, 0.42), (0.1, 0.7, 0.84), taper=0.6)
    tube(acc, "stoneFLight", [Vector((-8.15, 3.7, 0.84)), Vector((-7.85, 3.7, 0.84))], [0.52, 0.52], sides=12)
    tube(acc, "iron", [Vector((-8.35, 3.7, 0.84)), Vector((-7.65, 3.7, 0.84))], [0.07, 0.07], sides=5)
    # cooking pot over the fire
    for k in range(3):
        a = k * math.tau / 3 + 0.5
        tube(acc, "iron", [Vector((math.cos(a) * 1.15, math.sin(a) * 1.15, 0.05)), Vector((0, 0, 2.55))], [0.06, 0.06], sides=5)
    box(acc, "iron", (0, 0, 2.15), (0.04, 0.04, 0.75))
    spun_at(acc, "iron", 0, 0, [(0.0, 1.42), (0.42, 1.52), (0.5, 1.85), (0.38, 1.98), (0.0, 1.9)], segs=10)
    # work table with tools and a rolled map
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "woodDark", (2.9 + sx * 0.75, 3.0 + sy * 0.35, 0.4), (0.13, 0.13, 0.8))
    box(acc, "wood", (2.9, 3.0, 0.86), (1.9, 1.0, 0.12))
    box(acc, "tentB", (2.6, 3.0, 0.94), (0.85, 0.6, 0.03), rotz=0.2)
    tube(acc, "tentCream", [Vector((3.2, 2.7, 0.99)), Vector((3.7, 3.2, 0.99))], [0.08, 0.08], sides=7)
    crystal(acc, 2.25, 3.25, 0.92, 0.34, 0.1, "crysOr")
    box(acc, "bronze", (3.45, 3.3, 1.0), (0.3, 0.24, 0.16))
    # sacks of ore, bedrolls, firewood
    for sx, sy, q in ((-2.6, -4.4, 0.55), (-1.9, -4.7, 0.46), (-2.3, -5.1, 0.42)):
        spun_at(acc, "tentB", sx, sy, [(q * 0.85, 0.0), (q, q * 0.7), (q * 0.4, q * 1.35), (q * 0.5, q * 1.6), (0.0, q * 1.55)], segs=8)
        crystal(acc, sx, sy, q * 1.45, 0.3, 0.12, "obsidShine")
    for bx, by, col in ((-3.9, 2.7, "tentF"), (3.9, 1.6, "tentFd")):
        tube(acc, col, [Vector((bx - 0.5, by, 0.24)), Vector((bx + 0.5, by, 0.24))], [0.24, 0.24], sides=9)
        for k in (-0.3, 0.3):
            tube(acc, "bronze", [Vector((bx + k - 0.04, by, 0.24)), Vector((bx + k + 0.04, by, 0.24))], [0.26, 0.26], sides=9)
    for r in range(3):
        for i in range(4 - r):
            cx = -3.0 - (3 - r) * 0.2 + i * 0.4
            tube(acc, "wood" if (i + r) % 2 else "woodDark", [Vector((cx, 5.0, 0.2 + r * 0.34)), Vector((cx, 6.3, 0.2 + r * 0.34))], [0.2, 0.2], sides=8)
    # lantern posts and forge banners
    for lx, ly, face in ((-3.6, -7.4, 1), (-4.4, 6.4, 1), (4.6, 6.2, -1)):
        box(acc, "iron", (lx, ly, 1.25), (0.16, 0.16, 2.5))
        box(acc, "iron", (lx + face * 0.3, ly, 2.42), (0.65, 0.1, 0.1))
        box(acc, "iron", (lx + face * 0.58, ly, 2.2), (0.04, 0.04, 0.34))
        box(acc, "crysOr", (lx + face * 0.58, ly, 1.85), (0.24, 0.24, 0.4))
        box(acc, "bronze", (lx + face * 0.58, ly, 2.09), (0.36, 0.36, 0.07))
        box(acc, "bronze", (lx + face * 0.58, ly, 1.62), (0.32, 0.32, 0.07))
    for bx, by in ((-2.2, 8.4), (3.0, 8.3)):
        box(acc, "iron", (bx, by, 1.8), (0.14, 0.14, 3.6))
        box(acc, "bronze", (bx, by - 0.1, 3.45), (1.1, 0.1, 0.1))
        box(acc, "bannerF", (bx, by - 0.13, 2.5), (0.9, 0.05, 1.8))
        box(acc, "bronzeLight", (bx, by - 0.19, 2.65), (0.36, 0.05, 0.36), roty=math.pi / 4)


def p_camp(acc, rng):
    acc.add("ash", lathe(acc, "ash", [(0.0, 0.03), (11.0, 0.03), (11.4, 0.0), (0.0, 0.0)], segs=28))
    for k in range(18):  # forge-stone ring round the fire
        a = k * math.tau / 18
        box(acc, "stoneFDark" if k % 2 else "stoneF", (math.cos(a) * 1.75, math.sin(a) * 1.75, 0.07), (0.56, 0.5, 0.14), rotz=a)
    for k in range(10):
        a = k * math.tau / 10
        box(acc, "basaltLight", (math.cos(a) * 1.25, math.sin(a) * 1.25, 0.2), (0.55, 0.42, 0.42), rotz=a)
    for k in range(5):
        a = k * math.tau / 5
        tube(acc, "woodDark", [Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.1)), Vector((0, 0, 1.25))], [0.16, 0.12], sides=6)
    flame(acc, rng, 0, 0, 0.2, 1.1)
    for a in (-0.5, 0.75, 2.4, 3.65):
        c = Vector((math.cos(a) * 2.7, math.sin(a) * 2.7, 0.32))
        d = Vector((-math.sin(a), math.cos(a), 0))
        tube(acc, "wood", [c - d * 0.9, c + d * 0.9], [0.32, 0.32], sides=8)
        for k in (-0.55, 0.55):
            tube(acc, "iron", [c + d * (k - 0.05), c + d * (k + 0.05)], [0.34, 0.34], sides=8)
    camp_tent(acc, -6.2, 1.6, math.radians(65))
    camp_pavilion(acc, 0.4, 6.6)
    camp_tent(acc, 6.4, 1.8, math.radians(-65))
    for x, y, q, z in ((4.4, 5.0, 0.9, 0), (5.4, 4.6, 0.7, 0), (4.4, 5.0, 0.6, 0.9)):
        box(acc, "wood", (x, y, z + q / 2), (q, q, q))
        box(acc, "woodDark", (x, y, z + q - 0.06), (q + 0.05, q + 0.05, 0.1))
    camp_props(acc, rng)


def add_floor_camp_pieces():
    """the SAME warp waystone, quest board, palisade, torches and banners as the other floor camps (camp_v2.py)"""
    g = {"CAMP_KIT_ONLY": True, "__name__": "cindercamp"}
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), g)
    random.seed(17)
    coll = bpy.data.collections["CK_Camp"]
    at = next(o for o in coll.objects if o.type == "MESH").location.copy()
    g["coll"] = coll
    k = g["Kit"]("CCamp")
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
    """sample monster camp: dark ground patch (r 14 studs) + 2 melee (pale) in front, 1 ranged (blue) behind"""
    acc.add("patch", lathe(acc, "patch", [(0.0, 0.04), (4.9, 0.04), (5.1, 0.0), (0.0, 0.0)], segs=24))
    for x, y, col in ((-1.8, -1.2, "melee"), (1.8, -1.2, "melee"), (0.0, 2.2, "ranged")):
        box(acc, col, (x, y, 0.8), (1.0, 0.8, 1.2))
        box(acc, col, (x, y, 1.7), (0.7, 0.7, 0.6))
    for k in range(5):
        a = k * 1.3
        t = Acc("pr")
        lush_rock(t, rng, 0.5, moss=0.4)
        keep(t, ("stone", "moss"))
        place(acc, t, math.cos(a) * 5.0, math.sin(a) * 5.0, rng.uniform(0.5, 0.9), a, ROCKS)


# ---------------------------------------------------------------- catalogue: (name, builder, width, depth)
GROUPS = {
    "1_Boundary": [("PeaksS", lambda a, r: p_peaks(a, r, 12, 4.5), 16, 11), ("PeaksM", lambda a, r: p_peaks(a, r, 18, 6), 21, 14),
                   ("PeaksL", lambda a, r: p_peaks(a, r, 26, 8), 28, 18), ("BasaltWall", p_basalt_wall, 22, 8), ("Volcano", p_volcano, 68, 66)],
    "2_Trees": [("EmberTreeX1", lambda a, r: p_tree(a, r, 1, EMBER), 6, 5), ("EmberTreeX2", lambda a, r: p_tree(a, r, 2, EMBER), 11, 8),
                ("FlameTreeX1", lambda a, r: p_tree(a, r, 1, FLAME), 6, 5), ("PlumTreeX1", lambda a, r: p_tree(a, r, 1, PLUM), 6, 5),
                ("PlumTreeX2", lambda a, r: p_tree(a, r, 2, PLUM), 11, 8), ("AshTreeX1", lambda a, r: p_tree(a, r, 1, ASH), 6, 5),
                ("CharredTree", p_charred, 5, 5)],
    "3_Ground": [("BushS", lambda a, r: p_bush(a, r, 1.2), 3, 3), ("BushL", lambda a, r: p_bush(a, r, 1.8), 4, 4),
                 ("RockS", lambda a, r: p_rock(a, r, 0.7), 2.5, 3), ("RockL", lambda a, r: p_rock(a, r, 2.0), 4.5, 4),
                 ("DryGrass", p_grass, 2.5, 3), ("FireFlowers", p_flowers, 2.5, 3), ("FireMushrooms", p_shrooms, 2.5, 3),
                 ("GiantMushroomRed", lambda a, r: p_giant_shroom(a, r, 1.3, "capRed"), 7, 5),
                 ("GiantMushroomPlum", lambda a, r: p_giant_shroom(a, r, 0.9, "capPlum"), 5, 4),
                 ("BasaltColumns", p_columns, 6, 5), ("ObsidianShards", p_obsidian, 3, 3), ("CharredLog", p_log, 4, 3)],
    "4_Tunnels": [("MineEntrance", p_tunnel, 15, 11), ("MineHoist", p_hoist, 9, 10), ("OreCart", p_cart, 4, 5),
                  ("CratesBarrel", p_crates, 4, 3), ("RuneStone", p_rune, 3, 3), ("LanternPost", p_lantern, 3, 3)],
    "5_Rivers": [("StoneBridge", p_bridge, 11, 13), ("BasaltCrossing", p_stepping, 8, 8), ("LavaFall", p_lavafall, 13, 15),
                 ("LavaPoolS", lambda a, r: p_pool(a, r, 2.0), 5.5, 5), ("LavaPoolL", lambda a, r: p_pool(a, r, 3.8), 9.5, 9),
                 ("LavaVent", p_vent, 5, 5), ("LavaChannel", p_channel, 4, 9)],
    "6_Forge": [("ForgeWall", lambda a, r: p_wall(a, r, False), 14, 4), ("ForgeWallBroken", lambda a, r: p_wall(a, r, True), 14, 6),
                ("GiantAnvil", p_anvil, 15, 8), ("Crucible", p_crucible, 10, 10), ("Furnace", p_furnace, 6, 5), ("Brazier", p_brazier, 3, 3),
                ("IngotStack", p_ingots, 5, 3), ("BrokenPillar", p_columnf, 9, 4), ("ForgeBanner", p_banner, 5, 3),
                ("ChainPosts", p_chainposts, 12, 3), ("ForgeGate", p_gate, 29, 8)],
    "7_Camp": [("Camp", p_camp, 25, 24), ("MonsterPack", p_packspot, 12, 12)],
}
ROWS = {"1_Boundary": 5, "2_Trees": 7, "3_Ground": 6, "4_Tunnels": 6, "5_Rivers": 7, "6_Forge": 6, "7_Camp": 2}
COLUMNS = [("7_Camp", "3_Ground", "2_Trees", "1_Boundary"), ("4_Tunnels", "5_Rivers", "6_Forge")]


def hash_name(name):
    return sum((i + 1) * ord(c) for i, c in enumerate(name))


def build_all():
    scn = bpy.data.scenes.get("CinderKit") or bpy.data.scenes.new("CinderKit")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
        if c.name.startswith("CK_"):
            bpy.data.collections.remove(c)
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass

    def flat(name, color):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*lin(hexc(color)), 1)
        b.inputs["Roughness"].default_value = 1.0
        return m

    me = bpy.data.meshes.new("CK_Ground")
    me.from_pydata([(-60, -60, -0.02), (280, -60, -0.02), (280, 320, -0.02), (-60, 320, -0.02)], [], [(0, 1, 2, 3)])
    me.materials.append(flat("CK_Ground", "6A5658"))
    scn.collection.objects.link(bpy.data.objects.new("CK_Ground", me))
    sun = bpy.data.objects.new("CK_Sun", bpy.data.lights.new("CK_Sun", "SUN"))
    sun.data.energy, sun.data.color = 3.0, (1.0, 0.86, 0.72)
    sun.rotation_euler = (math.radians(52), 0, math.radians(32))
    scn.collection.objects.link(sun)
    w = bpy.data.worlds.get("CK_World") or bpy.data.worlds.new("CK_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin(hexc("D08266")), 1)
    bg.inputs["Strength"].default_value = 0.8
    scn.world = w
    cam = bpy.data.objects.new("CK_Cam", bpy.data.cameras.new("CK_Cam"))
    scn.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    scn.camera = cam
    textmat = flat("CK_Text", "FFF1DC")

    layout = {}
    col_y = [0.0, 0.0]
    for ci, column_groups in enumerate(COLUMNS):
        for group in column_groups:
            items = GROUPS[group]
            gx = ci * 130.0
            per = ROWS[group]
            y = col_y[ci]
            colls, stats = [], []
            for row in [items[i:i + per] for i in range(0, len(items), per)]:
                x = gx
                depth = max(it[3] for it in row)
                for name, fn, width, d in row:
                    coll = bpy.data.collections.new("CK_" + name)
                    scn.collection.children.link(coll)
                    rng = random.Random(hash_name(name))
                    random.seed(hash_name(name))
                    acc = Acc(name)
                    fn(acc, rng)
                    tris = acc.finish(coll)
                    cx = x + width / 2
                    for ob in coll.objects:
                        ob.location = (cx, y, 0)
                        for p in ob.data.polygons:
                            p.use_smooth = False
                    cu = bpy.data.curves.new("CK_T_" + name, "FONT")
                    cu.body = name
                    cu.align_x = "CENTER"
                    cu.size = max(0.45, min(1.6, width * 0.1))
                    t = bpy.data.objects.new("CK_T_" + name, cu)
                    t.location = (cx, y - d / 2 - cu.size * 1.2, 0.05)
                    cu.materials.append(textmat)
                    coll.objects.link(t)
                    colls.append(coll)
                    stats.append(f"{name} {tris}")
                    x += width + 1.0
                y += depth + 9.0
            layout[group] = colls
            col_y[ci] = y + 8.0
            print(group, "|", ", ".join(stats))
    return scn, cam, layout


def render_group(scn, cam, layout, group, res=(1600, 900), elev=30):
    colls = layout[group]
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
    cam.location = mid - fwd * 320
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
