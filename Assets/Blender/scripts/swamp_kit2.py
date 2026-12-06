"""
Aetherspire Online - SWAMP KIT part 2: the REST of the Floor 2 "Mistfen Marsh" props (user 2026-12-06: "ทำให้ครบทุก props").
Loads swamp_kit.py (helpers + the first 11 props) and appends ~40 more, then builds scene "SwampKit" with all of them.

Groups (collections SK_<Name>, handle empty G_<Name>):
  Shallows : ReedsShort CattailCluster BogCotton MarshMarigold SwampIris MudMound StepStones Driftwood SunkenLog
             BoardwalkStraight BoardwalkPlatform MarshSign WreckedBoat
  Grove    : MangroveRoots BogStump SnagBroken
  Fungal   : GlowShroomsTeal GlowShroomsPurple BonePile
  Shrine   : ShrineGate SunkenWall SunkenStairs FrogStatue RuneStone Brazier RuinBlocks
  Camp     : StiltPlatform StiltHut StiltLadder Dock CratesBarrels LanternString
  Water/ground cover : WaterBlobS/M/L ReedTuftS/M MossPatch MudPatch
Units metres (Roblox x2.85). Origin = ground centre of the prop (boardwalk / dock run along X).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/swamp_kit2.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["SWAMP_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "swamp_kit.py"), encoding="utf-8").read(), _ns)

PAL.update({
    "plank": hexc("8B6B4A"), "plankDark": hexc("6A4F36"), "plankLight": hexc("A98A63"), "rope": hexc("B59F78"),
    "thatch": hexc("C7B26A"), "thatchDark": hexc("9C8848"), "thatchLight": hexc("E0CD84"), "lampWarm": hexc("FFC66B"),
    "mud": hexc("5E5238"), "mudDark": hexc("463C2A"), "mudWet": hexc("3A3426"),
    "bone": hexc("D9D2BE"), "boneDark": hexc("B5AC94"),
    "cottonWhite": hexc("F7F7F2"), "marigold": hexc("FFD84A"), "irisPurple": hexc("7D5BC8"), "irisBlue": hexc("5C7EE0"),
    "driftwood": hexc("B8AC98"), "driftwoodDark": hexc("8F8473"),
    "waterDeep": hexc("2F6F7A"), "waterEdge": hexc("5FA6A8"), "flameTeal": hexc("7FFFE0"),
})
GLOW.update({"flameTeal", "lampWarm", "sporeGlow"})


# ---------------------------------------------------------------- helpers
def beam(acc, col, p0, p1, w=0.2, t=0.2, taper=1.0):
    """box from p0 to p1 (Y axis follows p1-p0, Z stays up); use box() for vertical posts"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        s = taper if v.co.y > 0 else 1.0
        v.co = Vector((v.co.x * w * s, v.co.y * d.length, v.co.z * t * s))
    m = d.to_track_quat("Y", "Z").to_matrix()
    c = (p0 + p1) / 2
    for v in bm.verts:
        v.co = m @ v.co + c
    acc.add(col, bm)


def ellip(acc, col, c, rx, ry, rz, sub=1, rotz=0.0):
    g = bmesh.new()
    bmesh.ops.create_icosphere(g, subdivisions=sub, radius=1.0)
    rot = Matrix.Rotation(rotz, 3, "Z")
    for v in g.verts:
        v.co = rot @ Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz)) + Vector(c)
    acc.add(col, g)


def split_add(acc, bm, colour_of):
    """add a bmesh to acc splitting its faces by colour_of(face)"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.index_update()
    groups = {}
    for f in bm.faces:
        groups.setdefault(colour_of(f), []).append(f.index)
    for col, idx in groups.items():
        c = bm.copy()
        c.faces.index_update()
        keep = set(idx)
        bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context="FACES")
        acc.add(col, c)
    bm.free()


def blade_tuft(acc, rng, n, rad, hmin, hmax, cols=("reed", "willow", "marshLight")):
    for k in range(n):
        a, d = rng.uniform(0, math.tau), rad * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = rng.uniform(hmin, hmax)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.04, 0.22)
        card(acc, rng.choice(cols), p + Vector((0, 0, h * 0.5)) + lean * h * 0.5, lean.cross(Vector((0, 0, 1))) + Vector((0.01, 0, 0)),
             h, shape="blade", along=(lean + Vector((0, 0, 1))).normalized(), cup=0)


def rope(acc, a, b, sag=0.15, r=0.018):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in [k / 6 for k in range(7)]]
    tube(acc, "rope", pts, [r] * 7, sides=3)


# ---------------------------------------------------------------- Shallows
def reeds_short(acc, rng):
    blade_tuft(acc, rng, 24, 0.35, 0.5, 0.95)


def cattail_cluster(acc, rng):
    blade_tuft(acc, rng, 9, 0.3, 0.9, 1.4)
    for k in range(10):
        a, d = rng.uniform(0, math.tau), 0.28 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), rng.uniform(1.0, 1.7)))
        tube(acc, "reed", [base, base.lerp(top, 0.5), top], [0.014, 0.012, 0.009], sides=3)
        tube(acc, "cattail", [top - Vector((0, 0, 0.26)), top - Vector((0, 0, 0.14)), top - Vector((0, 0, 0.02))], [0.035, 0.045, 0.03], sides=5)


def bog_cotton(acc, rng):
    blade_tuft(acc, rng, 12, 0.3, 0.35, 0.6, ("willow", "marshLight"))
    for k in range(9):
        a, d = rng.uniform(0, math.tau), 0.35 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(0.4, 0.75)))
        tube(acc, "willowDark", [base, top], [0.01, 0.008], sides=3)
        ellip(acc, "cottonWhite", top, 0.065, 0.065, 0.075)


def marsh_marigold(acc, rng):
    for k in range(7):
        a = k * math.tau / 7 + rng.uniform(-0.3, 0.3)
        card(acc, "padDark", (math.cos(a) * 0.22, math.sin(a) * 0.22, 0.1), (0, 0, 1), rng.uniform(0.3, 0.42), rng.uniform(0, 6), shape="broad", cup=0.1)
    for k in range(7):
        a, d = rng.uniform(0, math.tau), 0.3 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0.1))
        top = base + Vector((0, 0, rng.uniform(0.25, 0.5)))
        tube(acc, "padDark", [base, top], [0.01, 0.008], sides=3)
        for j in range(5):
            b = j * math.tau / 5
            card(acc, "marigold", top, Vector((math.cos(b), math.sin(b), 0.9)), 0.12, along=(math.cos(b), math.sin(b), 0.7), shape="petal", cup=0.3)


def swamp_iris(acc, rng):
    blade_tuft(acc, rng, 9, 0.28, 0.8, 1.15, ("padDark", "pad", "marshLight"))
    for k in range(4):
        a, d = rng.uniform(0, math.tau), 0.25 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(0.9, 1.3)))
        tube(acc, "padDark", [base, base.lerp(top, 0.5), top], [0.014, 0.012, 0.01], sides=3)
        col = "irisPurple" if k % 2 else "irisBlue"
        for j in range(3):  # upright standards + drooping falls
            b = j * math.tau / 3 + k
            card(acc, col, top, Vector((math.cos(b), math.sin(b), 0.3)), 0.2, along=(math.cos(b) * 0.4, math.sin(b) * 0.4, 1), shape="petal", cup=0.3)
            card(acc, "lavender", top, Vector((math.cos(b + 0.6), math.sin(b + 0.6), 0.5)), 0.17, along=(math.cos(b + 0.6), math.sin(b + 0.6), -0.4), shape="petal", cup=0.2)


def mud_mound(acc, rng, R=1.1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        k = rng.uniform(0.9, 1.08)
        v.co = Vector((v.co.x * R * k, v.co.y * R * 0.9 * k, v.co.z * R * 0.5 * k))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < 0.0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    split_add(acc, bm, lambda f: "mud" if f.normal.z > 0.6 else ("mudDark" if f.normal.z > 0.25 else "mudWet"))
    blade_tuft(acc, rng, 10, R * 0.5, 0.35, 0.8)
    for k in range(3):
        a = rng.uniform(0, math.tau)
        card(acc, "mudWet", (math.cos(a) * R * 0.55, math.sin(a) * R * 0.5, R * 0.3), (0, 0, 1), 0.12, rng.uniform(0, 6), shape="petal")


def step_stones(acc, rng):
    for k in range(5):
        x = -2.0 + k * 1.0
        y = 0.35 * math.sin(k * 1.3)
        r = rng.uniform(0.42, 0.62)
        sb = lathe(acc, "stone", [(r * 1.05, -0.05), (r, 0.12), (r * 0.9, 0.2), (0.0, 0.21)], segs=7)
        bmesh.ops.translate(sb, vec=(x, y, 0), verts=sb.verts)
        acc.add("stone", sb)
        for b in range(10):
            a = rng.uniform(0, math.tau)
            card(acc, rng.choice(MOSS[1:4]), (x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, 0.22), (0, 0, 1), 0.12, rng.uniform(0, 6), shape="petal", cup=0.15)


def driftwood(acc, rng):
    main = curve((-1.6, 0, 0.15), (1.5, 0.3, 0.35), (0.0, 0.5, 0.55), 8)
    tube(acc, "driftwood", main, [0.17 - 0.012 * k for k in range(9)], sides=6)
    for k in range(5):
        p = main[2 + k]
        d = Vector((rng.uniform(-0.3, 0.3), rng.choice((-1, 1)), rng.uniform(0.3, 0.9))).normalized()
        tube(acc, "driftwoodDark" if k % 2 else "driftwood", curve(p, p + d * rng.uniform(0.5, 0.9), (0, 0, 0.1), 3), [0.06, 0.045, 0.03, 0.012], sides=4)
    blade_tuft(acc, rng, 8, 0.4, 0.3, 0.6)


def sunken_log(acc, rng):
    log_prop(acc, rng, 3.4, 0.45, 0.9, False)
    for k in range(3):
        mushroom(acc, rng, 0.35, 0.2, "capTeal", "capTealDark", at=(rng.uniform(-1.3, 1.3), 0.34, 0.1), bend=rng.uniform(-0.3, 0.3), spots=4, base=False, light="capTealLight")
    blade_tuft(acc, rng, 12, 0.7, 0.3, 0.6)


def boardwalk_straight(acc, rng, L=3.0, W=1.5):
    n = 8
    pw = L / n
    for i in range(n):
        box(acc, rng.choice(("plank", "plankLight", "plank")), (-L / 2 + pw * (i + 0.5), 0, 0.46), (pw * 0.92, W, 0.08), rotz=rng.uniform(-0.012, 0.012))
    for sy in (-1, 1):
        box(acc, "plankDark", (0, sy * W * 0.38, 0.37), (L, 0.12, 0.12))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "plankDark", (sx * (L / 2 - 0.12), sy * W * 0.43, 0.1), (0.16, 0.16, 0.95), taper=0.9)


def boardwalk_platform(acc, rng, S=3.2):
    n = 9
    pw = S / n
    for i in range(n):
        box(acc, rng.choice(("plank", "plankLight", "plank")), (0, -S / 2 + pw * (i + 0.5), 0.46), (S, pw * 0.92, 0.08))
    for sx in (-1, 1):
        box(acc, "plankDark", (sx * S * 0.36, 0, 0.37), (0.12, S, 0.12))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "plankDark", (sx * (S / 2 - 0.12), sy * (S / 2 - 0.12), 0.35), (0.18, 0.18, 1.7), taper=0.9)
    for sy in (-1, 1):  # rope rails on the two long sides
        rope(acc, (-S / 2 + 0.12, sy * (S / 2 - 0.12), 1.05), (S / 2 - 0.12, sy * (S / 2 - 0.12), 1.05), 0.1)
        rope(acc, (-S / 2 + 0.12, sy * (S / 2 - 0.12), 0.7), (S / 2 - 0.12, sy * (S / 2 - 0.12), 0.7), 0.1)


def marsh_sign(acc, rng):
    box(acc, "plankDark", (0, 0, 0.95), (0.14, 0.14, 1.95), taper=0.85)
    for k, (z, yaw) in enumerate(((1.55, 0.25), (1.2, -0.3))):
        box(acc, "plank", (0.45 * (1 if k == 0 else -1), 0.0, z), (0.95, 0.06, 0.26), rotz=yaw)
        box(acc, "plankLight", (0.95 * (1 if k == 0 else -1) * math.cos(yaw), 0.95 * (1 if k == 0 else -1) * math.sin(yaw) * 0.5, z), (0.2, 0.06, 0.2), rotz=yaw + 0.8, taper=0.6)
    glow_orb(acc, "wispGlow", (0.0, -0.12, 1.85), 0.07)
    blade_tuft(acc, rng, 8, 0.3, 0.3, 0.6)


def wrecked_boat(acc, rng, L=3.2):
    tilt = 0.12
    box(acc, "plankDark", (0, 0, 0.18), (L, 0.9, 0.08), roty=tilt)
    for sy in (-1, 1):
        box(acc, "plank", (0, sy * 0.5, 0.42), (L * 0.95, 0.07, 0.5), roty=tilt)
        beam(acc, "plank", (L / 2 - 0.1, sy * 0.46, 0.4), (L / 2 + 0.55, 0.0, 0.5), 0.07, 0.45)
    for k in range(5):
        box(acc, "plankDark", (-L / 2 + 0.4 + k * 0.65, 0, 0.3), (0.08, 1.05, 0.08), roty=tilt)
    box(acc, "plankLight", (-L / 2 - 0.02, 0, 0.45), (0.08, 0.95, 0.55), roty=tilt)
    for k in range(10):
        a = rng.uniform(0, 1)
        card(acc, rng.choice(MOSS[1:4]), (-L / 2 + a * L, rng.uniform(-0.3, 0.3), 0.23), (0, 0, 1), 0.14, rng.uniform(0, 6), shape="petal", cup=0.15)
    blade_tuft(acc, rng, 12, 0.9, 0.4, 0.9)


# ---------------------------------------------------------------- Grove
def mangrove_roots(acc, rng):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 1.5, v.co.y * 1.4, v.co.z * 0.2))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < 0.0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    split_add(acc, bm, lambda f: "mud" if f.normal.z > 0.5 else "mudDark")
    for i in range(13):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.15, 1.1)
        p0 = Vector((math.cos(a) * d, math.sin(a) * d, -0.02))
        out = Vector((math.cos(a + rng.uniform(-0.6, 0.6)), math.sin(a + rng.uniform(-0.6, 0.6)), 0))
        p1 = p0 + out * rng.uniform(0.35, 0.65)
        tube(acc, "mangBark" if i % 2 else "mangBarkDark", curve(p0, p1, Vector((0, 0, rng.uniform(0.25, 0.6))), 3), [0.07, 0.055, 0.04, 0.02], sides=5)
    for k in range(5):  # pencil roots poking up
        a, d = rng.uniform(0, math.tau), rng.uniform(0.3, 1.2)
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        tube(acc, "mangBarkDark", [base, base + Vector((0, 0, rng.uniform(0.2, 0.45)))], [0.025, 0.012], sides=4)
    blade_tuft(acc, rng, 10, 1.1, 0.3, 0.6)


def bog_stump(acc, rng):
    acc.add("deadBark", lathe(acc, "deadBark", [(0.9, -0.1), (0.78, 0.4), (0.72, 0.9), (0.65, 1.05)], segs=9))
    inner = lathe(acc, "deadBarkDark", [(0.5, 1.04), (0.46, 0.55), (0.0, 0.5)], segs=9)
    acc.add("deadBarkDark", inner)
    ring = lathe(acc, "deadBarkLight", [(0.66, 1.05), (0.5, 1.07), (0.5, 1.04), (0.66, 1.03)], segs=9)
    acc.add("deadBarkLight", ring)
    for i in range(6):
        a = i * math.tau / 6 + 0.2
        tube(acc, "deadBarkDark", curve((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.45), (math.cos(a) * 1.4, math.sin(a) * 1.4, -0.04), (0, 0, 0.15), 3), [0.18, 0.12, 0.07, 0.03], sides=5)
    for k in range(3):
        a = rng.uniform(0, math.tau)
        mushroom(acc, rng, 0.3, 0.22, "capTeal", "capTealDark", at=(math.cos(a) * 0.78, math.sin(a) * 0.78, rng.uniform(0.3, 0.7)), bend=0.5, spots=4, base=False, light="capTealLight")
    glow_orb(acc, "wispGlow", (0.0, 0.0, 0.62), 0.09)
    moss_carpet(acc, rng, [(Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, rng.uniform(0.2, 0.9))), Vector((math.cos(a), math.sin(a), 0.3)).normalized())
                           for a in [rng.uniform(0, math.tau) for _ in range(26)]], 0.17)


def snag_broken(acc, rng):
    acc.add("deadBark", lathe(acc, "deadBark", [(0.62, -0.1), (0.46, 1.0), (0.4, 2.4), (0.34, 3.1)], segs=7))
    for i in range(5):
        a = i * math.tau / 5
        tube(acc, "deadBarkDark", curve((0, 0, 0.35), (math.cos(a) * 1.1, math.sin(a) * 1.1, -0.04), (0, 0, 0.18), 3), [0.2, 0.13, 0.07, 0.03], sides=5)
    for i in range(4):  # jagged broken top
        a = i * math.tau / 4 + 0.5
        hh = 0.35 + 0.25 * i
        box(acc, "deadBarkLight", (math.cos(a) * 0.2, math.sin(a) * 0.2, 3.0 + hh / 2), (0.22, 0.2, hh), rotz=a, taper=0.45)
    box(acc, "deadBarkDark", (0, -0.4, 1.7), (0.3, 0.12, 0.8), taper=0.8)  # hollow slit
    glow_orb(acc, "wispGlow", (0.0, -0.36, 1.7), 0.07)
    for k in range(3):
        a = rng.uniform(1, 5)
        mushroom(acc, rng, 0.28, 0.2, "capTeal", "capTealDark", at=(math.cos(a) * 0.43, math.sin(a) * 0.43, rng.uniform(0.5, 1.6)), bend=0.6, spots=4, base=False, light="capTealLight")
    moss_strand(acc, rng, (0.3, 0.2, 2.2), 1.2, MOSSG, 0.2)
    moss_strand(acc, rng, (-0.25, 0.3, 1.9), 0.9, MOSSG, 0.2)


# ---------------------------------------------------------------- Fungal Bog
def glow_shrooms(acc, rng, cap="capTeal", dark="capTealDark", light="capTealLight"):
    """one detailed glowing mushroom + a ring of cheap small ones (kept under ~3k tris)"""
    mushroom(acc, rng, 1.0, 0.5, cap, dark, at=(0, 0, 0), bend=rng.uniform(-0.2, 0.2), spots=4, light=light)
    for k in range(6):
        a = k * math.tau / 6 + rng.uniform(-0.3, 0.3)
        d = rng.uniform(0.45, 0.8)
        h = rng.uniform(0.18, 0.4)
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        tube(acc, "stem", [base, base + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), h))], [0.03, 0.025], sides=4)
        capb = lathe(acc, cap, [(0.0, h + 0.1), (0.1, h + 0.08), (0.17, h), (0.0, h - 0.02)], segs=7)
        bmesh.ops.translate(capb, vec=base, verts=capb.verts)
        acc.add(cap if k % 2 else light, capb)
    for k in range(7):
        a = rng.uniform(0, math.tau)
        glow_orb(acc, "sporeGlow", (math.cos(a) * 0.6, math.sin(a) * 0.6, rng.uniform(0.3, 1.4)), 0.03)
    blade_tuft(acc, rng, 7, 0.6, 0.2, 0.4)


def bone_pile(acc, rng):
    ellip(acc, "mudDark", (0, 0, 0.0), 1.6, 0.9, 0.12, sub=1)
    spine = curve((-1.2, 0, 0.55), (1.0, 0.1, 0.4), (0, 0.15, 0.1), 6)
    tube(acc, "bone", spine, [0.06] * 7, sides=5)
    for i in range(7):
        x = -0.95 + i * 0.3
        sp = spine[min(6, int((x + 1.2) / 2.2 * 6))]
        r = 0.55 * math.sin(math.pi * (i + 0.8) / 8.5) + 0.2
        for sgn in (-1, 1):
            tube(acc, "bone" if i % 2 else "boneDark",
                 curve(Vector((x, sp.y, sp.z)), Vector((x + 0.05, sp.y + sgn * r * 0.95, 0.08)), Vector((0, sgn * r * 0.2, r * 1.15)), 4),
                 [0.04, 0.034, 0.028, 0.02, 0.012], sides=4)
    ellip(acc, "bone", (1.7, 0.15, 0.3), 0.36, 0.28, 0.25)
    ellip(acc, "boneDark", (2.0, 0.15, 0.2), 0.2, 0.17, 0.12)
    for sy in (-1, 1):
        ellip(acc, "mudWet", (1.78, 0.15 + sy * 0.13, 0.4), 0.07, 0.05, 0.07)
    blade_tuft(acc, rng, 10, 1.2, 0.3, 0.7)
    for k in range(3):
        mushroom(acc, rng, 0.3, 0.18, "capTeal", "capTealDark", at=(rng.uniform(-0.8, 0.5), rng.uniform(-0.4, 0.4), 0.0), bend=0.2, spots=3, base=False, light="capTealLight")


# ---------------------------------------------------------------- Sunken Shrine
def shrine_gate(acc, rng):
    for sx in (-1, 1):
        box(acc, "ruin", (sx * 1.9, 0, 2.1), (0.85, 0.85, 4.3), taper=0.9)
        box(acc, "ruinMud", (sx * 1.9, 0, 0.2), (1.05, 1.05, 0.7), taper=0.95)
        box(acc, "ruinDark", (sx * 1.9, 0, 4.0), (1.0, 1.0, 0.2))
        for k in range(3):
            box(acc, "runeGlow", (sx * 1.9, -0.435, 1.0 + k * 0.7), (0.07, 0.014, rng.uniform(0.2, 0.34)))
    box(acc, "ruin", (0, 0, 3.4), (4.8, 0.55, 0.45))               # lower tie beam
    box(acc, "ruinLight", (0, 0, 4.3), (6.0, 0.8, 0.5))             # top beam
    for sx in (-1, 1):
        box(acc, "ruinLight", (sx * 3.15, 0, 4.5), (0.9, 0.8, 0.4), roty=sx * 0.4, taper=0.85)
    box(acc, "ruinLight", (0, -0.25, 3.85), (0.85, 0.22, 0.85))      # frog plaque
    ellip(acc, "runeGlow", (0, -0.4, 3.85), 0.22, 0.05, 0.16)
    for sx in (-0.18, 0.18):
        ellip(acc, "ruinDark", (sx, -0.42, 3.98), 0.07, 0.04, 0.07)
    for k in range(4):
        moss_strand(acc, rng, (rng.uniform(-2.2, 2.2), -0.2, 3.2), rng.uniform(0.9, 1.7), WILLOW, 0.2)
    for k in range(8):
        card(acc, rng.choice(MOSS[1:4]), (rng.uniform(-3.0, 3.0), rng.uniform(-0.3, 0.3), 4.57), (0, 0, 1), 0.2, rng.uniform(0, 6), shape="petal", cup=0.15)
    for k in range(6):
        box(acc, "ruinDark", (rng.uniform(-2.8, 2.8), rng.uniform(-1.2, -0.6), 0.14), (rng.uniform(0.3, 0.6), rng.uniform(0.3, 0.5), 0.26), rotz=rng.uniform(0, 3))
    blade_tuft(acc, rng, 18, 2.4, 0.4, 0.9)


def sunken_wall(acc, rng, W=3.4):
    n = 6
    for i in range(n):
        h = rng.uniform(0.8, 1.9)
        w = W / n
        box(acc, "ruinLight" if i % 3 == 0 else "ruin", (-W / 2 + w * (i + 0.5), 0, h / 2 - 0.1), (w * 0.98, 0.5, h + 0.2), taper=0.93)
        box(acc, "ruinMud", (-W / 2 + w * (i + 0.5), 0, 0.12), (w * 1.0, 0.6, 0.4))
    for k in range(3):
        box(acc, "runeGlow", (-1.0 + k * 1.0, -0.26, 0.65), (rng.uniform(0.25, 0.4), 0.014, 0.05))
    for k in range(4):
        moss_strand(acc, rng, (rng.uniform(-1.5, 1.5), 0.0, 1.3), rng.uniform(0.6, 1.2), WILLOW, 0.18)
    moss_carpet(acc, rng, [(Vector((rng.uniform(-1.6, 1.6), rng.uniform(-0.2, 0.2), rng.uniform(0.9, 1.7))), Vector((0, -0.3, 1)).normalized()) for _ in range(24)], 0.15)
    blade_tuft(acc, rng, 10, 1.6, 0.3, 0.7)


def sunken_stairs(acc, rng):
    for i in range(6):
        w = 2.6 - 0.05 * i
        box(acc, "ruinLight" if i % 2 else "ruin", (0, -i * 0.62, 1.0 - i * 0.2), (w, 0.66, 0.4 + 0.2 * (5 - i)), taper=0.97)
    box(acc, "ruinMud", (0, -3.4, 0.0), (3.0, 1.6, 0.25))
    box(acc, "ruinDark", (1.5, -0.4, 0.5), (0.5, 0.5, 0.9), rotz=0.4)
    box(acc, "runeGlow", (0.0, 0.34, 1.05), (0.8, 0.014, 0.04))
    moss_carpet(acc, rng, [(Vector((rng.uniform(-1.1, 1.1), -i * 0.62 - rng.uniform(-0.2, 0.2), 1.22 - i * 0.2)), Vector((0, 0, 1))) for i in range(6) for _ in range(5)], 0.14)
    blade_tuft(acc, rng, 9, 1.4, 0.3, 0.6)


def frog_statue(acc, rng):
    box(acc, "ruin", (0, 0, 0.22), (1.5, 1.3, 0.5), taper=0.92)
    box(acc, "ruinMud", (0, 0, 0.1), (1.7, 1.5, 0.3))
    ellip(acc, "ruinLight", (0, 0.05, 0.85), 0.62, 0.55, 0.48, sub=1)          # body
    ellip(acc, "ruinLight", (0, -0.42, 1.0), 0.42, 0.36, 0.3)                    # head
    ellip(acc, "ruin", (0, -0.62, 0.85), 0.34, 0.2, 0.1)                         # jaw
    for sx in (-1, 1):
        ellip(acc, "ruinLight", (sx * 0.2, -0.42, 1.3), 0.12, 0.12, 0.12)        # eye bulges
        ellip(acc, "runeGlow", (sx * 0.2, -0.52, 1.33), 0.06, 0.04, 0.06)
        beam(acc, "ruin", (sx * 0.5, -0.1, 0.5), (sx * 0.62, -0.62, 0.35), 0.2, 0.2)  # front legs
        beam(acc, "ruin", (sx * 0.5, 0.35, 0.5), (sx * 0.78, 0.15, 0.3), 0.26, 0.24)  # back legs
        box(acc, "ruinDark", (sx * 0.65, -0.78, 0.3), (0.3, 0.2, 0.1))
    box(acc, "ruinDark", (0, -0.72, 0.9), (0.5, 0.05, 0.05))                     # mouth line
    for k in range(5):
        box(acc, "runeGlow", (-0.35 + k * 0.18, 0.55, 1.05), (0.05, 0.014, 0.14), rotz=0.2)
    moss_carpet(acc, rng, [(Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.4), 1.2 + rng.uniform(-0.1, 0.2))), Vector((0, 0, 1))) for _ in range(20)], 0.14)
    blade_tuft(acc, rng, 8, 0.9, 0.3, 0.6)


def rune_stone(acc, rng):
    acc.add("ruin", lathe(acc, "ruin", [(0.46, -0.2), (0.4, 0.3), (0.32, 1.7), (0.22, 2.05)], segs=6))
    ring = lathe(acc, "ruinMud", [(0.52, -0.2), (0.48, 0.1), (0.42, 0.3), (0.41, 0.34)], segs=6)
    acc.add("ruinMud", ring)
    for k in range(4):
        box(acc, "runeGlow", (0.0, -0.42 + k * 0.012, 0.6 + k * 0.38), (0.22 if k % 2 else 0.14, 0.014, 0.05))
    box(acc, "runeGlow", (0.0, -0.36, 1.5), (0.05, 0.014, 0.3))
    moss_carpet(acc, rng, [(Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, rng.uniform(0.2, 1.7))), Vector((math.cos(a), math.sin(a), 0.4)).normalized())
                           for a in [rng.uniform(0, math.tau) for _ in range(22)]], 0.15)
    blade_tuft(acc, rng, 8, 0.7, 0.3, 0.6)


def brazier(acc, rng):
    for k in range(3):
        a = k * math.tau / 3
        beam(acc, "ruinDark", (math.cos(a) * 0.38, math.sin(a) * 0.38, 0.0), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.78), 0.12, 0.12, taper=0.8)
    bowl = lathe(acc, "ruin", [(0.0, 0.7), (0.26, 0.74), (0.42, 1.0), (0.46, 1.1), (0.4, 1.1), (0.0, 0.92)], segs=8)
    acc.add("ruin", bowl)
    for k in range(6):  # teal flame tongues
        a = k * math.tau / 6
        tube(acc, "flameTeal", [Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 1.0)), Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, 1.28 + 0.06 * k % 3)),
                                Vector((math.cos(a) * 0.04, math.sin(a) * 0.04, 1.55 + 0.1 * (k % 3)))], [0.09, 0.06, 0.012], sides=4)
    glow_orb(acc, "flameTeal", (0, 0, 1.15), 0.12)
    box(acc, "runeGlow", (0.0, -0.44, 0.95), (0.18, 0.014, 0.05))


def ruin_blocks(acc, rng):
    for k in range(9):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.0, 0.9)
        s = rng.uniform(0.3, 0.75)
        box(acc, rng.choice(("ruin", "ruinLight", "ruinDark")), (math.cos(a) * d, math.sin(a) * d, s * 0.35 + 0.1 * (k % 3)),
            (s, s * rng.uniform(0.7, 1.1), s * 0.7), rotz=rng.uniform(0, 3), roty=rng.uniform(-0.2, 0.2), taper=0.9)
    moss_carpet(acc, rng, [(Vector((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(0.3, 0.8))), Vector((0, 0, 1))) for _ in range(22)], 0.15)
    box(acc, "runeGlow", (0.2, -0.5, 0.45), (0.22, 0.014, 0.05), rotz=0.4)
    blade_tuft(acc, rng, 9, 1.0, 0.3, 0.7)


# ---------------------------------------------------------------- Camp (stilt camp on the marsh)
def stilt_platform(acc, rng, S=5.0):
    z = 1.2
    n = 12
    pw = S / n
    for i in range(n):
        box(acc, rng.choice(("plank", "plankLight", "plank")), (0, -S / 2 + pw * (i + 0.5), z), (S, pw * 0.92, 0.1))
    for k in range(3):
        box(acc, "plankDark", (-S * 0.4 + k * S * 0.4, 0, z - 0.14), (0.16, S, 0.18))
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            box(acc, "plankDark", (sx * (S / 2 - 0.2), sy * (S / 2 - 0.2), z / 2 - 0.1), (0.24, 0.24, z + 0.3), taper=0.88)
    for sx in (-1, 1):
        beam(acc, "plank", (sx * (S / 2 - 0.2), -S / 2 + 0.2, 0.15), (sx * (S / 2 - 0.2), 0.0, z - 0.1), 0.1, 0.1)
        beam(acc, "plank", (sx * (S / 2 - 0.2), S / 2 - 0.2, 0.15), (sx * (S / 2 - 0.2), 0.0, z - 0.1), 0.1, 0.1)
    for sx in (-1, 1):  # rail posts + ropes on three sides (south side stays open for the ladder)
        for k in range(5):
            box(acc, "plankDark", (sx * (S / 2 - 0.1), -S / 2 + 0.1 + k * (S - 0.2) / 4, z + 0.55), (0.1, 0.1, 1.0), taper=0.85)
        for zz in (z + 0.55, z + 0.95):
            rope(acc, (sx * (S / 2 - 0.1), -S / 2 + 0.1, zz), (sx * (S / 2 - 0.1), S / 2 - 0.1, zz), 0.06)
    for k in range(5):
        box(acc, "plankDark", (-S / 2 + 0.1 + k * (S - 0.2) / 4, S / 2 - 0.1, z + 0.55), (0.1, 0.1, 1.0), taper=0.85)
    for zz in (z + 0.55, z + 0.95):
        rope(acc, (-S / 2 + 0.1, S / 2 - 0.1, zz), (S / 2 - 0.1, S / 2 - 0.1, zz), 0.06)
    blade_tuft(acc, rng, 20, 2.8, 0.3, 0.8)


def stilt_hut(acc, rng, S=3.4):
    z = 1.3
    n = 9
    for i in range(n):
        box(acc, "plank" if i % 2 else "plankLight", (0, -S / 2 + S / n * (i + 0.5), z), (S, S / n * 0.92, 0.1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(acc, "plankDark", (sx * (S / 2 - 0.15), sy * (S / 2 - 0.15), z / 2), (0.22, 0.22, z + 0.1), taper=0.88)
    wh = 2.0
    box(acc, "plank", (0, S / 2 - 0.06, z + wh / 2), (S, 0.12, wh))                       # back wall
    for sx in (-1, 1):
        box(acc, "plankLight", (sx * (S / 2 - 0.06), 0, z + wh / 2), (0.12, S, wh))       # side walls
    box(acc, "plank", (-S / 4 - 0.2, -S / 2 + 0.06, z + wh / 2), (S / 2 - 0.4, 0.12, wh))  # front wall left
    box(acc, "plank", (S / 4 + 0.2, -S / 2 + 0.06, z + wh / 2), (S / 2 - 0.4, 0.12, wh))   # front wall right (door gap between)
    box(acc, "plankDark", (0, -S / 2 + 0.06, z + wh - 0.1), (0.9, 0.14, 0.2))              # door lintel
    box(acc, "lampWarm", (S / 2 - 0.05, 0.4, z + 1.2), (0.03, 0.55, 0.45))                  # window glow
    box(acc, "lampWarm", (-S / 2 + 0.05, -0.2, z + 1.2), (0.03, 0.55, 0.45))
    # gable roof: two slanted slabs rotated about the X axis
    for sy in (-1, 1):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        rot = Matrix.Rotation(-sy * 0.75, 3, "X")
        for v in bm.verts:
            v.co = rot @ Vector((v.co.x * (S + 1.1), v.co.y * (S * 0.72), v.co.z * 0.16)) + Vector((0, sy * S * 0.24, z + wh + 0.78))
        acc.add("thatch" if sy > 0 else "thatchDark", bm)
    box(acc, "plankDark", (0, 0, z + wh + 1.28), (S + 1.15, 0.16, 0.16))                     # ridge
    for k in range(30):  # thatch tufts along the eaves
        x = rng.uniform(-S / 2 - 0.5, S / 2 + 0.5)
        sy = rng.choice((-1, 1))
        card(acc, rng.choice(("thatchLight", "thatch", "thatchDark")), (x, sy * (S * 0.45 + 0.2), z + wh + 0.25), (0, sy * 0.3, -1), 0.28,
             along=(0, sy * 0.4, -1), shape="narrow", cup=0.1)
    glow_orb(acc, "lampWarm", (0.0, -S / 2 - 0.15, z + wh - 0.45), 0.09)


def stilt_ladder(acc, rng, H=1.9):
    for sx in (-1, 1):
        beam(acc, "plankDark", (sx * 0.28, 0.0, 0.0), (sx * 0.28, -0.55, H), 0.09, 0.09)
    for k in range(7):
        t = (k + 0.5) / 7
        box(acc, "plank", (0, -0.55 * t, H * t), (0.6, 0.08, 0.07))


def dock(acc, rng, L=6.0, W=1.6):
    n = 16
    pw = L / n
    for i in range(n):
        box(acc, rng.choice(("plank", "plankLight", "plank")), (-L / 2 + pw * (i + 0.5), 0, 0.5), (pw * 0.92, W, 0.09), rotz=rng.uniform(-0.01, 0.01))
    for sy in (-1, 1):
        box(acc, "plankDark", (0, sy * W * 0.38, 0.4), (L, 0.14, 0.14))
    for i in range(4):
        for sy in (-1, 1):
            box(acc, "plankDark", (-L / 2 + 0.3 + i * (L - 0.6) / 3, sy * (W / 2 - 0.1), 0.0), (0.2, 0.2, 1.3 if i % 2 else 1.1), taper=0.9)
    box(acc, "plankDark", (L / 2 - 0.2, W / 2 + 0.1, 0.8), (0.24, 0.24, 1.2), taper=0.85)   # mooring post
    for k in range(3):
        acc.add("rope", lathe(acc, "rope", [(0.17, 1.12 + k * 0.05), (0.2, 1.14 + k * 0.05), (0.17, 1.16 + k * 0.05)], segs=8))
    for sy in (-1, 1):
        box(acc, "plankDark", (-L / 2 + 0.08, sy * (W / 2 - 0.08), 0.95), (0.1, 0.1, 0.9))
    rope(acc, (-L / 2 + 0.08, -(W / 2 - 0.08), 1.2), (-L / 2 + 0.08, W / 2 - 0.08, 1.2), 0.08)
    blade_tuft(acc, rng, 12, 1.2, 0.3, 0.6)


def crates_barrels(acc, rng):
    for k, (x, y, s, r) in enumerate(((0, 0, 0.8, 0.1), (0.9, 0.15, 0.65, 0.5), (0.2, 0.05, 0.6, 0.3))):
        z = 0.4 if k < 2 else 0.8 + 0.05
        box(acc, "plank", (x, y, z + (0.0 if k < 2 else 0.0)), (s, s, s), rotz=r)
        for sx in (-1, 1):
            box(acc, "plankDark", (x + sx * s * 0.45 * math.cos(r), y + sx * s * 0.45 * math.sin(r), z), (0.08, s * 1.02, s * 1.02), rotz=r)
    for k, (x, y) in enumerate(((-0.9, 0.3), (-1.5, -0.2))):
        prof = [(0.28, 0.0), (0.34, 0.25), (0.37, 0.55), (0.34, 0.85), (0.28, 0.9)]
        b = lathe(acc, "plankDark", prof, segs=9)
        bmesh.ops.translate(b, vec=(x, y, 0), verts=b.verts)
        acc.add("plankDark", b)
        for hz in (0.18, 0.7):
            h = lathe(acc, "brass", [(0.3 + hz * 0.08, hz), (0.36 + hz * 0.08, hz + 0.02), (0.3 + hz * 0.08, hz + 0.04)], segs=9)
            bmesh.ops.translate(h, vec=(x, y, 0), verts=h.verts)
            acc.add("brass", h)
    ellip(acc, "thatchLight", (0.5, -0.8, 0.28), 0.38, 0.3, 0.3)
    ellip(acc, "thatchDark", (0.5, -0.8, 0.55), 0.14, 0.12, 0.1)


def lantern_string(acc, rng, L=4.2):
    pts = [Vector((-L / 2 + L * t, 0, 2.4 - 0.5 * 4 * t * (1 - t))) for t in [k / 10 for k in range(11)]]
    tube(acc, "rope", pts, [0.016] * 11, sides=3)
    for k in range(5):
        p = pts[1 + k * 2 if k < 5 else 9]
        tube(acc, "rope", [p, p - Vector((0, 0, 0.18))], [0.01, 0.01], sides=3)
        c = p - Vector((0, 0, 0.34))
        body = lathe(acc, "lantern", [(0.02, 0.14), (0.1, 0.07), (0.11, -0.04), (0.07, -0.13), (0.02, -0.14)], segs=6)
        bmesh.ops.translate(body, vec=c, verts=body.verts)
        acc.add("lantern", body)
        glow_orb(acc, "lampWarm", c, 0.07)
    for sx in (-1, 1):
        box(acc, "plankDark", (sx * (L / 2 + 0.05), 0, 1.3), (0.14, 0.14, 2.7), taper=0.85)


# ---------------------------------------------------------------- water + ground cover
def water_blob(acc, rng, R):
    n = 20
    ph = rng.uniform(0, 6)
    outer = [R * (1 + 0.14 * math.sin(3 * k * math.tau / n + ph) + 0.09 * math.sin(5 * k * math.tau / n + ph * 2)) for k in range(n)]
    bm_in, bm_ring = bmesh.new(), bmesh.new()
    ctr = bm_in.verts.new((0, 0, 0.02))
    vin = [bm_in.verts.new((math.cos(k * math.tau / n) * outer[k] * 0.78, math.sin(k * math.tau / n) * outer[k] * 0.78, 0.02)) for k in range(n)]
    for k in range(n):
        bm_in.faces.new((ctr, vin[k], vin[(k + 1) % n]))
    a_in = [bm_ring.verts.new((math.cos(k * math.tau / n) * outer[k] * 0.78, math.sin(k * math.tau / n) * outer[k] * 0.78, 0.02)) for k in range(n)]
    a_out = [bm_ring.verts.new((math.cos(k * math.tau / n) * outer[k], math.sin(k * math.tau / n) * outer[k], 0.012)) for k in range(n)]
    for k in range(n):
        bm_ring.faces.new((a_in[k], a_in[(k + 1) % n], a_out[(k + 1) % n], a_out[k]))
    acc.add("waterDeep", bm_in)
    acc.add("waterEdge", bm_ring)


def reed_tuft_s(acc, rng):
    blade_tuft(acc, rng, 6, 0.14, 0.3, 0.6)


def reed_tuft_m(acc, rng):
    blade_tuft(acc, rng, 11, 0.22, 0.5, 1.0)


def moss_patch(acc, rng):
    for k in range(26):
        a, d = rng.uniform(0, math.tau), 0.8 * math.sqrt(rng.random())
        card(acc, rng.choice(MOSS[1:4]), (math.cos(a) * d, math.sin(a) * d, 0.03), (0, 0, 1), rng.uniform(0.14, 0.24), rng.uniform(0, 6), shape="petal", cup=0.12)


def mud_patch(acc, rng):
    n = 12
    ph = rng.uniform(0, 6)
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0.012))
    ring = [bm.verts.new((math.cos(k * math.tau / n) * 0.9 * (1 + 0.2 * math.sin(3 * k + ph)), math.sin(k * math.tau / n) * 0.9 * (1 + 0.2 * math.sin(3 * k + ph)), 0.01)) for k in range(n)]
    for k in range(n):
        bm.faces.new((c, ring[k], ring[(k + 1) % n]))
    acc.add("mudWet", bm)
    for k in range(5):
        a = rng.uniform(0, math.tau)
        card(acc, "mudDark", (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.02), (0, 0, 1), 0.1, rng.uniform(0, 6), shape="petal")


PROPS += [
    ("ReedsShort", reeds_short), ("CattailCluster", cattail_cluster), ("BogCotton", bog_cotton), ("MarshMarigold", marsh_marigold),
    ("SwampIris", swamp_iris), ("MudMound", lambda a, r: mud_mound(a, r)), ("StepStones", step_stones), ("Driftwood", driftwood),
    ("SunkenLog", sunken_log), ("BoardwalkStraight", lambda a, r: boardwalk_straight(a, r)),
    ("BoardwalkPlatform", lambda a, r: boardwalk_platform(a, r)), ("MarshSign", marsh_sign), ("WreckedBoat", lambda a, r: wrecked_boat(a, r)),
    ("MangroveRoots", mangrove_roots), ("BogStump", bog_stump), ("SnagBroken", snag_broken),
    ("GlowShroomsTeal", lambda a, r: glow_shrooms(a, r)),
    ("GlowShroomsPurple", lambda a, r: glow_shrooms(a, r, "capPurple", "capPurpleDark", "capPurpleLight")), ("BonePile", bone_pile),
    ("ShrineGate", shrine_gate), ("SunkenWall", lambda a, r: sunken_wall(a, r)), ("SunkenStairs", sunken_stairs),
    ("FrogStatue", frog_statue), ("RuneStone", rune_stone), ("Brazier", brazier), ("RuinBlocks", ruin_blocks),
    ("StiltPlatform", lambda a, r: stilt_platform(a, r)), ("StiltHut", lambda a, r: stilt_hut(a, r)), ("StiltLadder", lambda a, r: stilt_ladder(a, r)),
    ("Dock", lambda a, r: dock(a, r)), ("CratesBarrels", crates_barrels), ("LanternString", lambda a, r: lantern_string(a, r)),
    ("WaterBlobS", lambda a, r: water_blob(a, r, 2.0)), ("WaterBlobM", lambda a, r: water_blob(a, r, 4.0)), ("WaterBlobL", lambda a, r: water_blob(a, r, 7.0)),
    ("ReedTuftS", reed_tuft_s), ("ReedTuftM", reed_tuft_m), ("MossPatch", moss_patch), ("MudPatch", mud_patch),
]

COLS, PX, PY = 8, 11.0, 11.0
if not globals().get("SWAMP_KIT2_ONLY"):
    build()
