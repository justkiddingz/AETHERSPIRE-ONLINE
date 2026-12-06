"""
Aetherspire Online - Floor 3 "Sunscar Dunes": THREE concept directions (user 2026-12-06: the first kit was Floor 1/2 with a sand
palette - "same tone, only the colour changes"). Each direction has its own SHAPE LANGUAGE, SCALE, LANDMARKS and ATMOSPHERE.
  A  SUN EMPIRE      - geometric ancient desert civilisation: stepped ziggurat, colossal broken statue, sun-disc pylon gate, obelisks
  B  CANYON FRONTIER - deep red canyon: giant layered mesas, huge natural arch, wagon wrecks, dry riverbed, long shadows
  C  AETHER MIRAGE   - fantasy: glass-fused shards, floating stone rings + rock islands, mirage pool, violet-amber glow
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/desert_concepts.py", encoding="utf-8").read())
Scenes DesertConceptA / B / C, renders go to Assets/Blender/Floor3Desert/Concept_<A|B|C>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["DESERT_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "desert_kit.py"), encoding="utf-8").read(), _ns)
OUT = os.path.join(REPO, "Assets", "Blender", "Floor3Desert")
os.makedirs(OUT, exist_ok=True)

PAL.update({
    "limeLight": hexc("F4EAD0"), "lime": hexc("E3D3AA"), "limeShade": hexc("C2AB7E"), "limeDeep": hexc("8F7850"),
    "gold": hexc("EDB93B"), "goldDeep": hexc("B8841F"), "turq": hexc("2FB5B0"), "lapis": hexc("2B4C9C"),
    "red1": hexc("B3452B"), "red2": hexc("C95E37"), "red3": hexc("DD8148"), "red4": hexc("EFA66A"), "red5": hexc("F6C28E"),
    "redDeep": hexc("7E2F20"), "dryBed": hexc("A3714A"), "wagonWood": hexc("6A4429"), "wagonCloth": hexc("E8DCC0"),
    "iron2": hexc("3C3A3A"),
    "shardCyan": hexc("7CF2E8"), "shardAmber": hexc("FFC247"), "shardViolet": hexc("A98BFF"), "glassPale": hexc("D5F6F0"),
    "duneViolet": hexc("C7A5D6"), "stonePale": hexc("E9D3B6"), "stoneRose": hexc("CFA48E"), "pool": hexc("8EF6FF"),
})
GLOW.update({"shardCyan", "shardAmber", "shardViolet", "pool", "goldGlow"})
PAL["goldGlow"] = hexc("FFD25A")


def person(acc, x, y):
    """1.75 m scale figure (about 5 studs) - a teal-cloaked stand-in"""
    box(acc, "clothTeal", (x, y, 0.55), (0.45, 0.28, 1.1))
    box(acc, "sandLight", (x, y, 1.38), (0.3, 0.26, 0.3))
    box(acc, "iron2", (x, y, 1.62), (0.34, 0.3, 0.1))


def prism_wall(acc, col, c, size, lean=0.0, rotz=0.0):
    """tapered slab leaning back (pylon / cliff face)"""
    box(acc, col, c, size, rotz=rotz, taper=1.0 - lean)


# ======================================================================= A  SUN EMPIRE
def scene_A(acc, rng):
    # --- ziggurat (stepped pyramid) far back, with a central stair and a sun shrine on top
    tiers = [(17, 2.2), (13.5, 2.2), (10, 2.2), (6.8, 2.2)]
    z = 0.0
    for i, (w, h) in enumerate(tiers):
        box(acc, ("limeShade", "lime", "limeLight", "lime")[i % 4], (0, 34, z + h / 2), (w, w, h), taper=0.94)
        box(acc, "limeDeep", (0, 34 - w / 2 - 0.02, z + 0.55), (w * 0.9, 0.05, 0.14))  # shadow band
        z += h
    for k in range(18):  # stair up the front
        box(acc, "limeLight", (0, 34 - 8.4 + k * 0.42 + 0.0, 0.25 + k * 0.49), (3.2 - k * 0.04, 0.46, 0.5))
    box(acc, "lime", (0, 34, z + 1.2), (4.2, 4.2, 2.4), taper=0.92)
    box(acc, "turq", (0, 34 - 2.12, z + 1.2), (1.1, 0.1, 1.8))
    disc = lathe(acc, "gold", [(0.0, 0.0), (1.6, 0.0), (1.6, 0.35), (1.25, 0.45), (0.0, 0.45)], segs=20)
    bmesh.ops.rotate(disc, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=disc.verts)
    bmesh.ops.translate(disc, vec=(0, 34 - 2.4, z + 4.6), verts=disc.verts)
    acc.add("gold", disc)
    glow_orb(acc, "goldGlow", Vector((0, 34 - 2.7, z + 4.6)), 0.55)
    for sx in (-1, 1):  # corner braziers
        box(acc, "limeDeep", (sx * 2.5, 34 - 2.2, z + 0.15), (0.8, 0.8, 0.5))
        glow_orb(acc, "goldGlow", Vector((sx * 2.5, 34 - 2.2, z + 0.7)), 0.28)
    # --- sun-disc pylon gate: two sloped towers + lintel, gold disc between
    for sx in (-1, 1):
        x = sx * 7.2
        box(acc, "lime", (x, 14, 4.4), (4.2, 3.2, 8.8), taper=0.86)
        box(acc, "limeLight", (x - sx * 1.9, 14, 4.4), (0.5, 3.4, 8.8), taper=0.86)
        box(acc, "limeDeep", (x, 14 - 1.62, 8.9), (4.6, 0.1, 0.5))
        box(acc, "turq", (x, 14 - 1.62, 8.6), (3.4, 0.08, 0.16))
        for k in range(5):  # carved frieze
            glyph_band(acc, x + (k - 2) * 0.0, 14 - 1.66, 1.4 + k * 1.3, 2.4, -1)
        box(acc, "gold", (x, 14, 9.15), (4.5, 3.4, 0.35))
    box(acc, "limeLight", (0, 14, 8.0), (10.4, 2.8, 1.5))
    box(acc, "lapis", (0, 14 - 1.42, 8.0), (9.6, 0.08, 0.4))
    disc2 = lathe(acc, "gold", [(0.0, 0.0), (1.9, 0.0), (1.9, 0.3), (1.4, 0.4), (0.0, 0.4)], segs=22)
    bmesh.ops.rotate(disc2, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=disc2.verts)
    bmesh.ops.translate(disc2, vec=(0, 14 - 1.5, 10.3), verts=disc2.verts)
    acc.add("gold", disc2)
    glow_orb(acc, "goldGlow", Vector((0, 14 - 1.85, 10.3)), 0.45)
    # --- colossal broken seated statue (left)
    sx0, sy0 = -13.5, 22.0
    box(acc, "limeShade", (sx0, sy0, 0.9), (7.0, 6.4, 1.8))
    box(acc, "lime", (sx0, sy0, 3.0), (5.2, 5.0, 2.4), taper=0.92)  # throne
    box(acc, "limeLight", (sx0, sy0 - 0.2, 5.8), (3.6, 2.6, 3.4), taper=0.84)  # torso
    box(acc, "lime", (sx0 - 2.3, sy0 - 1.2, 3.9), (1.2, 3.4, 1.3))  # forearm resting
    box(acc, "lime", (sx0 + 2.3, sy0 - 1.2, 3.9), (1.2, 3.4, 1.3))
    box(acc, "gold", (sx0, sy0 - 1.55, 6.9), (3.0, 0.2, 0.7), taper=0.9)  # broad collar
    box(acc, "lapis", (sx0, sy0 - 1.62, 6.5), (2.4, 0.12, 0.25))
    # head lies fallen in the sand
    hx, hy = sx0 + 6.4, sy0 - 5.5
    box(acc, "limeLight", (hx, hy, 1.1), (2.4, 2.6, 2.4), rotz=0.5, taper=0.86)
    box(acc, "turq", (hx - 0.55, hy - 1.28, 1.35), (1.4, 0.3, 1.8), rotz=0.5, taper=0.9)
    box(acc, "lapis", (hx, hy, 2.6), (2.8, 3.0, 0.6), rotz=0.5)
    box(acc, "socket", (hx - 0.55, hy - 1.34, 1.9), (0.5, 0.08, 0.3), rotz=0.5)
    box(acc, "limeShade", (hx + 1.8, hy + 0.6, 0.35), (2.2, 1.2, 0.7), rotz=1.0)  # broken nose / chunk
    # --- obelisk avenue on both sides of the road, getting taller toward the gate
    for i in range(4):
        for sx in (-1, 1):
            H = 4.0 + i * 0.9
            x, y = sx * 4.8, -2.0 + i * 3.4
            box(acc, "limeDeep", (x, y, 0.2), (1.4, 1.4, 0.4))
            layered_at(acc, rng, [(0.4, 0.5), (H * 0.5, 0.42), (H, 0.3)], ("lime", "limeLight"), (x, y), segs=4, jit=0.0)
            box(acc, "gold", (x, y, H + 0.18), (0.34, 0.34, 0.36), taper=0.1)
            glyph_band(acc, x, y - 0.4, H * 0.5, 0.4, -1)
    # --- road of pale flagstones + sand drifts burying the walls
    for i in range(22):
        box(acc, "limeLight" if i % 2 else "lime", (rng.uniform(-0.25, 0.25), -6 + i * 1.5, 0.03), (3.6, 1.3, 0.08), rotz=rng.uniform(-0.04, 0.04))
    for dx, dy, r in ((-9, 3, 2.4), (9, 12, 2.0), (-4, 28, 3.2), (12, 26, 2.6)):
        sand_mound(acc, rng, r)
    for k in range(7):
        a = rng.uniform(0, math.tau)
        box(acc, "lime", (rng.uniform(-15, 15), rng.uniform(4, 30), 0.2), (0.9, 0.7, 0.4), rotz=a)
    person(acc, 1.3, -5.0)


# ======================================================================= B  CANYON FRONTIER
def mesa(acc, rng, x, y, H, r, jit=0.18):
    prof = [(0, r * 1.25)]
    n = 7
    for i in range(1, n + 1):
        t = i / n
        prof.append((H * t, r * (1.2 - 0.25 * math.sin(t * 2.4) - 0.1 * t + rng.uniform(-0.05, 0.08))))
    layered_at(acc, rng, prof, ("red1", "red2", "red3", "red4", "red3", "red2", "red5", "red3"), (x, y), segs=9, jit=jit)
    cap = bmesh.new()
    bmesh.ops.create_cone(cap, cap_ends=True, segments=9, radius1=prof[-1][1] * 1.04, radius2=prof[-1][1] * 0.92, depth=0.5)
    bmesh.ops.translate(cap, vec=(x, y, H + 0.25), verts=cap.verts)
    acc.add("red5", cap)


def wagon(acc, rng, x, y, rot=0.4):
    c, s = math.cos(rot), math.sin(rot)

    def P(lx, ly, lz):
        return Vector((x + lx * c - ly * s, y + lx * s + ly * c, lz))
    box(acc, "wagonWood", P(0, 0, 1.1).to_tuple(), (3.6, 1.7, 0.2), rotz=rot)
    for sy in (-1, 1):
        box(acc, "wagonWood", P(0, sy * 0.85, 1.55).to_tuple(), (3.6, 0.12, 0.9), rotz=rot)
    for k in range(5):  # canvas bow ribs, broken
        if k == 3:
            continue
        pts = [P(-1.5 + k * 0.75, -0.8, 1.6), P(-1.5 + k * 0.75, 0, 2.7 - abs(k - 2) * 0.12), P(-1.5 + k * 0.75, 0.8, 1.6)]
        tube(acc, "wagonWood", pts, [0.05, 0.05, 0.05], sides=4)
    for k in range(4):
        box(acc, "wagonCloth", P(-1.1 + k * 0.7, rng.uniform(-0.2, 0.2), 2.55).to_tuple(), (0.65, 1.3, 0.05), rotz=rot, roty=rng.uniform(-0.4, 0.4))
    for sx, tilt in ((-1.2, 0.0), (1.3, 0.55)):  # wheels (one collapsed)
        r = 0.95
        ring = [P(sx + math.cos(a) * r * (1 if tilt == 0 else 0.5), 0.95 if tilt == 0 else 1.6, 0.95 + math.sin(a) * r * (1 if tilt == 0 else 0.5) * (1 if tilt == 0 else 0.3))
                for a in [k * math.tau / 14 for k in range(15)]]
        tube(acc, "wagonWood", ring, [0.1] * 15, sides=4)
        if tilt == 0:
            for k in range(6):
                a = k * math.tau / 6
                tube(acc, "wagonWood", [P(sx, 0.95, 0.95), P(sx + math.cos(a) * r, 0.95, 0.95 + math.sin(a) * r)], [0.05, 0.04], sides=3)
    boulder(acc, rng, 0.35, ("red4", "red3", "red2"), flat=0.5)


def scene_B(acc, rng):
    # --- canyon walls: giant layered mesas flanking, getting taller toward the back
    for i in range(6):
        y = -4 + i * 9
        mesa(acc, rng, -16 - rng.uniform(0, 4), y, 14 + i * 2.2 + rng.uniform(0, 3), 5.2 + rng.uniform(0, 1.4))
        mesa(acc, rng, 16 + rng.uniform(0, 4), y + 4, 12 + i * 2.5 + rng.uniform(0, 3), 5.0 + rng.uniform(0, 1.6))
    mesa(acc, rng, -2, 62, 36, 9.0)
    # --- huge natural arch over the path at the middle
    W, H = 11.0, 9.0
    for sx in (-1, 1):
        layered_at(acc, rng, [(0, 3.6), (H * 0.35, 3.1), (H * 0.62, 2.8), (H * 0.82, 2.7)], ("red1", "red2", "red3", "red4", "red3"), (sx * W / 2, 22), segs=9, jit=0.12)
    n = 11
    for k in range(n):
        t = k / (n - 1)
        ang = math.pi * t
        vr = W / 2 * 0.62
        c = Vector((math.cos(ang) * W / 2, 22, H * 0.82 + math.sin(ang) * vr))
        tang = math.atan2(math.cos(ang) * vr, -math.sin(ang) * W / 2)
        box(acc, ("red2", "red3", "red4", "red3", "red2")[k % 5], c, (2.7, 4.6, 2.3), roty=-tang)
    # --- dry riverbed winding down the middle, cracked, with stones
    for i in range(14):
        box(acc, "dryBed", (math.sin(i * 0.55) * 1.8, -8 + i * 2.6, 0.02), (6.4, 2.8, 0.06), rotz=math.sin(i * 0.55 + 0.6) * 0.25)
    for i in range(18):
        a = rng.uniform(0, math.tau)
        boulder(acc, rng, rng.uniform(0.25, 0.8), ("red4", "red3", "red2"), flat=0.6)
    wagon(acc, rng, 5.5, 8.5, 0.45)
    # --- cacti + dead trees + bones dotted along the canyon floor
    for k in range(5):
        x = rng.choice((-1, 1)) * rng.uniform(5.5, 10.5)
        y = rng.uniform(-2, 30)
        sub = Acc("tmp")
    person(acc, -1.0, -6.0)


def scene_B_post(coll):
    """add the plants as real kit props (cacti, trees, skull) instead of re-coding them here"""
    rng = random.Random(7)
    spots = [(7.5, 3, "saguaro"), (-6.5, 12, "saguaro"), (-8.5, 26, "barrel"), (9, 20, "paddle"), (3.5, 30, "dead"), (-4.0, 4, "skull"),
             (10.5, 34, "saguaro"), (-10, 38, "dead")]
    for x, y, kind in spots:
        a = Acc("p_" + kind)
        r = random.Random(int(x * 10 + y))
        if kind == "saguaro":
            saguaro(a, r, H=r.uniform(4.0, 5.0), arms=r.choice((2, 3)), r=0.4)
        elif kind == "barrel":
            barrel_cactus(a, r, r=0.9, h=1.1)
        elif kind == "paddle":
            paddle_cactus(a, r)
        elif kind == "dead":
            dead_tree(a, r, H=3.8)
        else:
            beast_skull(a, r, s=0.9)
        a.finish(coll)
        for ob in list(coll.objects):
            if ob.name.startswith("p_" + kind) and ob.parent is None and "_placed" not in ob:
                ob.location = (x, y, 0)
                ob["_placed"] = 1


# ======================================================================= C  AETHER MIRAGE
def shard(acc, rng, x, y, H, w, col, tilt=(0.0, 0.0)):
    base = Vector((x, y, 0.0))
    tip = base + Vector((tilt[0] * H, tilt[1] * H, H))
    mid = base.lerp(tip, 0.45)
    pts = [base + Vector((0, 0, -0.2)), mid, tip]
    tube(acc, col, pts, [w, w * 0.8, 0.02], sides=5)
    tube(acc, "glassPale", [base + Vector((0.0, 0, 0.1)), mid * 0.5 + base * 0.5], [w * 0.5, w * 0.35], sides=5)


def ring_float(acc, rng, c, R, tilt, col="stonePale", thick=0.42):
    n = 28
    pts = []
    for k in range(n + 1):
        a = k * math.tau / n
        p = Vector((math.cos(a) * R, 0, math.sin(a) * R))
        p = Matrix.Rotation(tilt[0], 3, "X") @ Matrix.Rotation(tilt[1], 3, "Y") @ p
        pts.append(Vector(c) + p)
    tube(acc, col, pts, [thick * (1 + 0.25 * math.sin(k * 0.9)) for k in range(n + 1)], sides=5)
    for k in range(0, n, 4):  # amber glyph studs
        glow_orb(acc, "shardAmber", pts[k], 0.16)


def rock_island(acc, rng, c, r):
    c = Vector(c)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        v.co = Vector((v.co.x * r * rng.uniform(0.85, 1.1), v.co.y * r * rng.uniform(0.85, 1.1), z * r * (0.35 if z > 0 else 1.15))) + c
    acc.add("stoneRose", bm)
    glow_orb(acc, "shardCyan", c - Vector((0, 0, r * 0.85)), r * 0.18)
    for k in range(5):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0, r * 0.7)
        shard(acc, rng, c.x + math.cos(a) * d, c.y + math.sin(a) * d, 0.0, 0.0, "shardViolet") if False else None
        tube(acc, "shardViolet", [Vector((c.x + math.cos(a) * d, c.y + math.sin(a) * d, c.z + r * 0.3)),
                                  Vector((c.x + math.cos(a) * d, c.y + math.sin(a) * d, c.z + r * 0.3 + rng.uniform(0.7, 1.6)))], [0.14, 0.02], sides=5)


def scene_C(acc, rng):
    # --- glass-fused sand shards (huge, cyan / amber / violet) in clusters
    for cx, cy, s in ((-11, 12, 1.0), (12, 18, 1.15), (-3, 34, 1.6), (6, 4, 0.55)):
        for k in range(7):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(0, 2.4 * s)
            H = rng.uniform(3.0, 9.0) * s
            shard(acc, rng, cx + math.cos(a) * d, cy + math.sin(a) * d, H, rng.uniform(0.35, 0.8) * s,
                  ("shardCyan", "shardAmber", "shardViolet", "shardCyan")[k % 4], (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2)))
        boulder(acc, rng, 1.4 * s, ("stonePale", "stoneRose", "duneViolet"), flat=0.5)
    # --- floating stone rings (halo ruin), tilted, over the road
    ring_float(acc, rng, (0, 26, 9.5), 6.0, (0.25, 0.1))
    ring_float(acc, rng, (0, 26, 9.5), 4.2, (-0.35, 0.3), col="stoneRose", thick=0.3)
    ring_float(acc, rng, (-14, 36, 14), 3.2, (0.9, 0.2))
    glow_orb(acc, "shardAmber", Vector((0, 26, 9.5)), 0.9)
    # --- floating rock islands
    rock_island(acc, rng, (13, 28, 11), 2.6)
    rock_island(acc, rng, (-9, 18, 7.5), 1.6)
    rock_island(acc, rng, (7, 44, 16), 3.4)
    # --- ancient arch with glowing seam + mirage pool
    for sx in (-1, 1):
        for k in range(5):
            box(acc, "stonePale" if k % 2 else "stoneRose", (sx * 3.4, 12, 0.5 + k * 1.0), (1.6, 1.5, 0.96), rotz=rng.uniform(-0.1, 0.1))
        box(acc, "shardAmber", (sx * 3.4, 12 - 0.78, 2.5), (0.14, 0.05, 3.0))
    n = 9
    for k in range(n):
        t = k / (n - 1)
        ang = math.pi * t
        vr = 2.4
        c = Vector((math.cos(ang) * 3.4, 12, 5.2 + math.sin(ang) * vr))
        tang = math.atan2(math.cos(ang) * vr, -math.sin(ang) * 3.4)
        box(acc, "stonePale" if k % 2 else "stoneRose", c, (1.0, 1.5, 0.95), roty=-tang)
    pool = lathe(acc, "pool", [(0.0, 0.04), (5.0, 0.04), (5.0, 0.0), (0.0, 0.0)], segs=26)
    bmesh.ops.translate(pool, vec=(-1.0, 4.0, 0.0), verts=pool.verts)
    bmesh.ops.scale(pool, vec=(1.0, 0.55, 1.0), verts=pool.verts, space=Matrix.Translation((-1.0, 4.0, 0.0)).inverted())
    acc.add("pool", pool)
    # --- violet dune shadows
    for dx, dy, r in ((-12, 2, 3.0), (11, 8, 2.6), (3, 30, 4.0), (-7, 42, 3.6)):
        bm = lathe(acc, "duneViolet", [(r * 1.4, 0), (r, 0.5), (r * 0.5, 0.9), (0.0, 1.0)], segs=14)
        bmesh.ops.translate(bm, vec=(dx, dy, 0), verts=bm.verts)
        acc.add("duneViolet", bm)
    for k in range(10):
        boulder(acc, rng, rng.uniform(0.3, 0.8), ("stonePale", "stoneRose", "duneViolet"), flat=0.6)
    person(acc, 1.3, -5.0)


# ======================================================================= render
def vignette(tag, builder, sky, ground, sun_rot, sun_col, sun_e, cam_loc, cam_tgt, lens=26, post=None, haze=None):
    scn = bpy.data.scenes.get("DesertConcept" + tag) or bpy.data.scenes.new("DesertConcept" + tag)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    old = bpy.data.collections.get("DC_" + tag)
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new("DC_" + tag)
    scn.collection.children.link(coll)
    rng = random.Random(77 + ord(tag))
    random.seed(77 + ord(tag))
    acc = Acc("c" + tag)
    builder(acc, rng)
    tris = acc.finish(coll)
    if post:
        post(coll)
    for ob in list(coll.objects):
        if ob.type == "MESH":
            for p in ob.data.polygons:
                p.use_smooth = False
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    gm = bpy.data.materials.get("DC_Ground" + tag) or bpy.data.materials.new("DC_Ground" + tag)
    gm.use_nodes = True
    b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(hexc(ground)), 1)
    b.inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new("DC_Ground")
    me.from_pydata([(-90, -30, 0), (90, -30, 0), (90, 130, 0), (-90, 130, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(gm)
    scn.collection.objects.link(bpy.data.objects.new("DC_Ground", me))
    sun = bpy.data.objects.new("DC_Sun", bpy.data.lights.new("DC_Sun", "SUN"))
    sun.data.energy = sun_e
    sun.data.color = sun_col
    sun.rotation_euler = sun_rot
    scn.collection.objects.link(sun)
    w = bpy.data.worlds.get("DC_World" + tag) or bpy.data.worlds.new("DC_World" + tag)
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin(hexc(sky)), 1)
    bg.inputs["Strength"].default_value = 1.0
    scn.world = w
    if haze:
        scn.render.film_transparent = False
    cam = bpy.data.objects.new("DC_Cam", bpy.data.cameras.new("DC_Cam"))
    scn.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = cam_loc
    cam.rotation_euler = (Vector(cam_tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1500, 760
    scn.render.filepath = os.path.join(OUT, f"Concept_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[CONCEPT {tag}] tris {tris} -> {scn.render.filepath}")


vignette("A", scene_A, "BFD9E8", "E4CE98", (math.radians(58), 0, math.radians(30)), (1.0, 0.92, 0.78), 4.2,
         (0, -20, 5.0), (0, 20, 7.5), lens=24)
vignette("B", scene_B, "F0C79A", "C98B5C", (math.radians(66), 0, math.radians(-50)), (1.0, 0.78, 0.55), 4.6,
         (0, -22, 6.0), (0, 24, 9.0), lens=22, post=scene_B_post)
vignette("C", scene_C, "E7B8D8", "E8CFA6", (math.radians(60), 0, math.radians(20)), (1.0, 0.82, 0.75), 3.4,
         (0, -20, 4.5), (0, 26, 10), lens=24)
