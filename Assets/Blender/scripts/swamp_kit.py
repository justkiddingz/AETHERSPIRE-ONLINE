"""
Aetherspire Online - SWAMP KIT for Floor 2 "Mistfen Marsh" (plan 2026-12-06, step 3: props first, shown in Blender before any Roblox import).

Built on lush_kit.py (same leaf-card method, same Acc / tube / card / foliage helpers, same units: metres, Roblox x2.85).
Look: misty blue-green marsh, dark water-stained wood, grey hanging moss, mossy teal-grey sunken ruins with faintly glowing runes,
wisp lanterns. Zones: Reedmire Shallows (reeds, lily pads), Drowned Grove (willows, mangroves, moss), Fungal Bog (dead trees +
existing spore / mushroom props), Sunken Shrine (pillars, arches).

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/swamp_kit.py", encoding="utf-8").read())
Builds scene "SwampKit": every prop in a grid, collection "SK_<Name>", one object per colour, origin = ground centre.
Set SWAMP_KIT_ONLY = True before exec() to load only the helpers.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

COLS, PX, PY = 4, 6.0, 6.5  # showroom grid (swamp_kit2.py widens it)
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["LUSH_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "lush_kit.py"), encoding="utf-8").read(), _ns)

# ---------------------------------------------------------------- palette (added to lush_kit's PAL)
PAL.update({
    "marshDeep": hexc("1F4F45"), "marshDark": hexc("2B6355"), "marsh": hexc("3E7D5C"), "marshLight": hexc("6FA06A"),
    "marshSun": hexc("A8C97A"),
    "willowDeep": hexc("3C6B4B"), "willowDark": hexc("55845A"), "willow": hexc("7DA562"), "willowLight": hexc("A6C777"),
    "willowSun": hexc("CFDF8E"),
    "mangBark": hexc("5A4636"), "mangBarkDark": hexc("3B2D24"),
    "deadBark": hexc("6A6158"), "deadBarkDark": hexc("463F39"), "deadBarkLight": hexc("8C8176"), "deadLeaf": hexc("8A6A3E"),
    "mossGrey": hexc("9AAE94"), "mossGreyDark": hexc("6F836E"), "mossGreyLight": hexc("BCCBB4"),
    "pad": hexc("4E9A58"), "padDark": hexc("2F6E45"), "padLight": hexc("79BB6A"), "lotus": hexc("F2A0C0"), "lotusLight": hexc("FBD3E2"),
    "ruinLight": hexc("A5B4AE"), "ruin": hexc("7F8F8C"), "ruinDark": hexc("5C6B69"), "ruinMud": hexc("5E5238"), "ruinMudDark": hexc("463C2A"),
    "runeGlow": hexc("6FFFD8"), "wispGlow": hexc("A8F4FF"),
    "lantern": hexc("3A3F46"), "brass": hexc("B08A3E"), "pole": hexc("4A3A2E"),
})
GLOW.update({"runeGlow", "wispGlow"})
MARSH = ("marshDeep", "marshDark", "marsh", "marshLight", "marshSun")
WILLOW = ("willowDeep", "willowDark", "willow", "willowLight", "willowSun")
MOSSG = ("mossGreyDark", "mossGreyDark", "mossGrey", "mossGreyLight", "mossGreyLight")
RUIN = ("ruinDark", "ruinDark", "ruin", "ruinLight", "ruinLight")


# ---------------------------------------------------------------- helpers
def box(acc, col, centre, size, rotz=0.0, roty=0.0, taper=1.0):
    """tapered box; size = (x, y, z); rotz about Z (yaw), roty about Y (pitch / arch angle); taper scales the top face"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        s = taper if v.co.z > 0 else 1.0
        v.co = Vector((v.co.x * size[0] * s, v.co.y * size[1] * s, v.co.z * size[2]))
    rot = Matrix.Rotation(rotz, 3, "Z") @ Matrix.Rotation(roty, 3, "Y")
    for v in bm.verts:
        v.co = rot @ v.co + Vector(centre)
    acc.add(col, bm)


def glow_orb(acc, col, c, r):
    g = bmesh.new()
    bmesh.ops.create_icosphere(g, subdivisions=1, radius=r)
    bmesh.ops.translate(g, vec=Vector(c), verts=g.verts)
    acc.add(col, g)


def moss_strand(acc, rng, top, L, ramp=MOSSG, size=0.2, sway=0.12):
    """a hanging strand: thin cord + narrow cards drooping along it (swamp moss / willow whips)"""
    top = Vector(top)
    n = max(3, int(L / 0.18))
    pts = [top + Vector((math.sin(t * 3.1 + top.x * 5) * sway * t, math.cos(t * 2.3 + top.y * 5) * sway * t, -L * t))
           for t in [k / n for k in range(n + 1)]]
    tube(acc, ramp[0], pts, [0.014 * (1 - 0.6 * k / n) for k in range(n + 1)], sides=3)
    for k in range(1, n + 1):
        col = ramp[3] if k < n * 0.4 else (ramp[2] if k < n * 0.75 else ramp[1])
        for sgn in (-1, 1):
            p = pts[k] + Vector((sgn * 0.05, rng.uniform(-0.04, 0.04), 0))
            card(acc, col, p, Vector((rng.uniform(-0.3, 0.3), -1, 0.2)), size * rng.uniform(0.8, 1.2),
                 along=(sgn * 0.45, 0, -1), shape="narrow", cup=0.1)


def pad(acc, col, c, r, rng):
    """a lily pad: flat disc with a wedge notch, one face up"""
    bm = bmesh.new()
    a0 = rng.uniform(0, math.tau)
    n = 10
    ctr = bm.verts.new(Vector(c))
    ring = [bm.verts.new(Vector(c) + Vector((math.cos(a0 + 0.3 + (math.tau - 0.6) * k / n) * r,
                                              math.sin(a0 + 0.3 + (math.tau - 0.6) * k / n) * r, 0.015 * math.sin(k))))
            for k in range(n + 1)]
    for k in range(n):
        bm.faces.new((ctr, ring[k], ring[k + 1]))
    acc.add(col, bm)


# ---------------------------------------------------------------- trees
def mangrove(acc, rng, H=2.7, crown=1.7, leaves=190):
    """stilt-rooted marsh tree: arching roots, dark bark, bushy blue-green crown, aerial roots dangling"""
    trunk = curve((0, 0, 1.0), (0.06, 0.03, H), (0.1, 0.02, 0), 4)
    tube(acc, "mangBark", trunk, [0.2, 0.17, 0.15, 0.13, 0.11], sides=7)
    for i in range(8):  # stilt roots arching out and down
        a = i * math.tau / 8 + rng.uniform(-0.25, 0.25)
        d = Vector((math.cos(a), math.sin(a), 0))
        start = d * 0.1 + Vector((0, 0, rng.uniform(0.9, 1.7)))
        end = d * rng.uniform(0.9, 1.45) + Vector((0, 0, -0.06))
        tube(acc, "mangBark" if i % 2 else "mangBarkDark", curve(start, end, d * 0.45 + Vector((0, 0, 0.35)), 5),
             [0.075, 0.062, 0.05, 0.04, 0.03, 0.018], sides=5)
    tips = []
    fork = trunk[-1]
    for i in range(4):
        a = i * math.tau / 4 + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        end = fork + out * crown * 0.8 + Vector((0, 0, crown * 0.45))
        tube(acc, "mangBark", curve(fork - Vector((0, 0, 0.1)), end, out * 0.1 + Vector((0, 0, -0.2)), 4),
             [0.1, 0.085, 0.07, 0.05, 0.03], sides=5)
        tips.append((end, out))
        # aerial roots hanging from the limb
        for j in range(2):
            top = curve(fork, end, (0, 0, -0.2), 4)[2 + j]
            L = top.z - 0.15
            tube(acc, "mangBarkDark", [top, top + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), -L * 0.5)),
                                       top + Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), -L))], [0.02, 0.015, 0.008], sides=3)
    tips.append((fork + Vector((0.05, 0, crown * 0.85)), Vector((0, 0, 1))))
    zhi = max(t[0].z for t in tips) + crown * 0.4
    for tip, d in tips:
        foliage(acc, rng, tip + d * 0.2, crown * 0.58, leaves, 0.4, MARSH, fork.z - 0.1, zhi, twig_col="mangBarkDark")
    foliage(acc, rng, fork + Vector((0, 0, crown * 0.45)), crown * 0.75, leaves, 0.42, MARSH, fork.z - 0.1, zhi, twigs=0)


def dead_tree(acc, rng, H=3.6):
    """bare crooked trunk, forked limbs, a few dead leaves, grey moss draping off the limbs"""
    pts = [Vector((0.22 * math.sin(t * 4.2), 0.2 * math.cos(t * 3.4), t * H)) for t in [k / 7 for k in range(8)]]
    tube(acc, "deadBark", pts, [0.4, 0.34, 0.3, 0.26, 0.22, 0.18, 0.14, 0.1], sides=7)
    for i in range(5):
        a = i * math.tau / 5 + 0.2
        tube(acc, "deadBarkDark", curve((0, 0, 0.35), (math.cos(a) * 0.9, math.sin(a) * 0.9, -0.05), (0, 0, 0.18), 3),
             [0.15, 0.1, 0.06, 0.025], sides=5)
    limb_pts = []
    for i in range(8):
        a = i * math.tau / 8 + rng.uniform(-0.3, 0.3)
        p0 = pts[2 + i % 5]
        end = p0 + Vector((math.cos(a) * rng.uniform(1.0, 1.7), math.sin(a) * rng.uniform(1.0, 1.7), rng.uniform(0.2, 0.9)))
        limb = curve(p0, end, (0, 0, -0.3 + rng.uniform(-0.1, 0.2)), 4)
        tube(acc, "deadBark", limb, [0.1, 0.08, 0.06, 0.04, 0.02], sides=5)
        limb_pts.append(limb)
        for s in range(2):  # twig forks
            q = limb[2 + s]
            sa = a + (1 if s else -1) * rng.uniform(0.5, 0.9)
            e2 = q + Vector((math.cos(sa), math.sin(sa), rng.uniform(0.2, 0.6))) * rng.uniform(0.5, 0.8)
            tube(acc, "deadBarkLight" if s else "deadBark", curve(q, e2, (0, 0, -0.08), 3), [0.04, 0.03, 0.018, 0.008], sides=4)
            for k in range(3):
                card(acc, "deadLeaf", e2 + Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.05))),
                     Vector((0, 0, 1)) + Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 0)), rng.uniform(0.14, 0.2),
                     rng.uniform(0, math.tau), shape="broad")
    for limb in limb_pts[:5]:  # hanging moss
        for j in range(2):
            moss_strand(acc, rng, limb[2 + j % 2], rng.uniform(0.9, 1.7), MOSSG, 0.2)


def willow(acc, rng, H=2.4):
    """weeping willow: arching limbs with long drooping whips, soft yellow-green"""
    trunk = curve((0, 0, -0.1), (0.1, 0.05, H), (0.15, -0.05, 0), 5)
    tube(acc, "mangBark", trunk, [0.3, 0.25, 0.22, 0.2, 0.18, 0.16], sides=8)
    for i in range(5):
        a = i * math.tau / 5 + rng.uniform(-0.3, 0.3)
        tube(acc, "mangBarkDark", curve((0, 0, 0.35), (math.cos(a) * 1.0, math.sin(a) * 1.0, -0.04), (0, 0, 0.15), 3),
             [0.15, 0.1, 0.06, 0.025], sides=5)
    fork = trunk[-1]
    n = 7
    for i in range(n):
        a = i * math.tau / n + rng.uniform(-0.25, 0.25)
        out = Vector((math.cos(a), math.sin(a), 0))
        end = fork + out * rng.uniform(1.3, 1.8) + Vector((0, 0, rng.uniform(0.5, 1.0)))
        limb = curve(fork - Vector((0, 0, 0.1)), end, out * 0.2 + Vector((0, 0, 0.35)), 5)
        tube(acc, "mangBark", limb, [0.11, 0.095, 0.08, 0.06, 0.04, 0.02], sides=5)
        foliage(acc, rng, end + Vector((0, 0, 0.1)), 0.5, 55, 0.32, WILLOW, fork.z - 0.2, fork.z + 1.8, twigs=0)
        for j in (3, 5):  # whips hang from the outer half of the limb
            top = limb[j] + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0))
            for w in range(2):
                moss_strand(acc, rng, top + Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 0)),
                            min(top.z - 0.1, rng.uniform(1.4, 2.5)), WILLOW, 0.24, sway=0.18)
    foliage(acc, rng, fork + Vector((0, 0, 0.4)), 0.85, 110, 0.34, WILLOW, fork.z - 0.2, fork.z + 1.4, twigs=0)


# ---------------------------------------------------------------- water plants
def tall_reeds(acc, rng):
    for k in range(34):
        a, d = rng.uniform(0, math.tau), 0.38 * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = rng.uniform(1.3, 2.4)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.08, 0.4)
        card(acc, rng.choice(("reed", "willow", "marshLight", "willowLight")), p + Vector((0, 0, h * 0.5)) + lean * h * 0.5,
             lean.cross(Vector((0, 0, 1))) + Vector((0.01, 0, 0)), h, shape="blade",
             along=(lean + Vector((0, 0, 1))).normalized(), cup=0)
    for k in range(9):  # cattails, taller than the reeds
        a, d = rng.uniform(0, math.tau), 0.3 * math.sqrt(rng.random())
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = base + Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(1.5, 2.3)))
        tube(acc, "reed", [base, base.lerp(top, 0.5), top], [0.016, 0.013, 0.01], sides=3)
        tube(acc, "cattail", [top - Vector((0, 0, 0.3)), top - Vector((0, 0, 0.16)), top - Vector((0, 0, 0.02))],
             [0.04, 0.05, 0.035], sides=5)


def lily_pads(acc, rng):
    spots = []
    tries = 0
    while len(spots) < 9 and tries < 200:
        tries += 1
        a, d = rng.uniform(0, math.tau), 1.2 * math.sqrt(rng.random())
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0.03))
        r = rng.uniform(0.28, 0.5)
        if all((p - q).length > r + qr + 0.04 for q, qr in spots):
            spots.append((p, r))
    for p, r in spots:
        pad(acc, rng.choice(("pad", "padDark", "padLight")), p, r, rng)
    for f in range(2):  # lotus flowers
        p, r = spots[f * 3]
        c = p + Vector((0.0, 0.0, 0.03))
        for k in range(8):
            a = k * math.tau / 8
            card(acc, "lotus" if k % 2 else "lotusLight", c + Vector((math.cos(a), math.sin(a), 0)) * 0.05,
                 Vector((math.cos(a), math.sin(a), 0.8)), 0.2, along=(math.cos(a), math.sin(a), 1.1), shape="petal", cup=0.3)
        glow_orb(acc, "flowerCenter", c + Vector((0, 0, 0.1)), 0.045)


def moss_hang(acc, rng, span=2.8):
    """a gnarled bough with a fork, curtains of grey moss hanging from it"""
    bough = curve((-span / 2, 0.1, 2.0), (span / 2, -0.1, 2.5), (0.0, 0.25, 0.35), 7)
    tube(acc, "deadBark", bough, [0.13 - 0.012 * k for k in range(len(bough))], sides=6)
    fk = bough[3]
    twig = curve(fk, fk + Vector((0.5, -0.45, 0.55)), (0, 0, -0.05), 3)
    tube(acc, "deadBarkDark", twig, [0.06, 0.045, 0.03, 0.012], sides=4)
    tube(acc, "deadBarkDark", curve(bough[0], bough[0] + Vector((-0.3, 0.1, -0.5)), (0, 0, 0.0), 3), [0.12, 0.08, 0.05, 0.02], sides=5)
    for i in range(14):
        k = 1 + i * (len(bough) - 2) / 13
        p = bough[int(k)]
        moss_strand(acc, rng, p + Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.05, 0.05), 0)), rng.uniform(0.9, 2.0), MOSSG, 0.22)
    foliage(acc, rng, bough[4] + Vector((0, 0, 0.1)), 0.4, 24, 0.2, MOSSG, 1.9, 2.8, shape="narrow", twigs=0)


# ---------------------------------------------------------------- Sunken Shrine ruins
def rune_marks(acc, rng, x, y, z, n=3, face=-1):
    for k in range(n):
        box(acc, "runeGlow", (x, y + face * 0.002, z + k * 0.34), (0.06, 0.012, rng.uniform(0.12, 0.2)), roty=0)


def sunken_pillar(acc, rng, H=2.1, broken=True):
    prof = [(0.44, -0.3), (0.40, 0.0), (0.33, 0.25), (0.30, H * 0.55), (0.29, H * 0.95), (0.31 if not broken else 0.26, H)]
    acc.add("ruin", lathe(acc, "ruin", prof, segs=8))
    mud = lathe(acc, "ruinMud", [(0.46, -0.3), (0.43, 0.0), (0.36, 0.3), (0.355, 0.4)], segs=8)
    acc.add("ruinMud", mud)
    box(acc, "ruinDark", (0, 0, 0.1), (1.0, 1.0, 0.36), rotz=rng.uniform(0, 0.4), taper=0.92)
    if broken:  # jagged top + the fallen piece lying on the ground
        for k in range(3):
            a = k * math.tau / 3 + 0.4
            box(acc, "ruinLight", (math.cos(a) * 0.15, math.sin(a) * 0.15, H + 0.04 + 0.07 * k), (0.18, 0.2, 0.2), rotz=a, taper=0.7)
        box(acc, "ruin", (0.95, 0.35, 0.28), (1.0, 0.5, 0.5), rotz=0.7, roty=0.08, taper=0.95)
        box(acc, "ruinDark", (0.95, 0.35, 0.02), (1.1, 0.6, 0.12), rotz=0.7)
    rune_marks(acc, rng, 0.0, -0.31, 0.7, 3)
    ring = [(Vector((math.cos(a) * 0.32, math.sin(a) * 0.32, z)), Vector((math.cos(a), math.sin(a), 0.2)))
            for a, z in ((rng.uniform(0, math.tau), rng.uniform(0.4, H * 0.9)) for _ in range(34))]
    moss_carpet(acc, rng, [(p, n.normalized()) for p, n in ring], 0.16)
    for k in range(3):
        moss_strand(acc, rng, (math.cos(k * 2.1) * 0.3, math.sin(k * 2.1) * 0.3, H - 0.05), rng.uniform(0.7, 1.4), WILLOW, 0.18)
    reeds_n = 7
    for k in range(reeds_n):
        a = rng.uniform(0, math.tau)
        base = Vector((math.cos(a) * 0.62, math.sin(a) * 0.62, 0.0))
        card(acc, "reed", base + Vector((0, 0, 0.4)), Vector((-math.sin(a), math.cos(a), 0.01)), 0.9, shape="blade",
             along=(math.cos(a) * 0.15, math.sin(a) * 0.15, 1), cup=0)


def sunken_arch(acc, rng, R=1.15, H=2.2):
    for sgn in (-1, 1):  # two pillars
        box(acc, "ruin", (sgn * R, 0, H / 2 - 0.15), (0.62, 0.62, H + 0.3), taper=0.93)
        box(acc, "ruinMud", (sgn * R, 0, 0.1), (0.76, 0.76, 0.5), taper=0.95)
        box(acc, "ruinDark", (sgn * R, 0, H - 0.1), (0.76, 0.76, 0.16))
        rune_marks(acc, rng, sgn * R, -0.32, 0.6, 3)
    n = 9
    for k in range(n):  # voussoirs on a half circle; the right side is broken off after 6
        if k > 6:
            continue
        a = math.pi * (k + 0.5) / n
        c = Vector((-math.cos(a) * R, 0, H + math.sin(a) * R * 0.75))
        th = math.atan2(-0.75 * math.cos(a), math.sin(a))  # x axis of the block follows the arch tangent
        box(acc, "ruinLight" if k % 2 else "ruin", c, (0.55, 0.55, 0.32), roty=th)
    # fallen voussoirs + rubble
    for k in range(3):
        box(acc, "ruinDark", (rng.uniform(0.2, 1.4), rng.uniform(-0.7, -0.2), 0.14), (0.45, 0.5, 0.28), rotz=rng.uniform(0, 3), roty=0.1)
    for k in range(5):
        moss_strand(acc, rng, (rng.uniform(-R, 0.6), 0, H + 0.5 + rng.uniform(0, 0.4)), rng.uniform(0.8, 1.6), WILLOW, 0.2)
    spots = [(Vector((sgn * R + rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0.3, H))), Vector((0, -1, 0.3)).normalized())
             for sgn in (-1, 1) for _ in range(16)]
    moss_carpet(acc, rng, spots, 0.17)
    grass(acc, rng, 18, 1.6)


def wisp_lamp(acc, rng, H=2.6):
    """a bent pole with a hanging lantern holding a glowing wisp (marsh street light)"""
    pole = curve((0, 0, -0.1), (0.55, 0, H), (-0.05, 0, 0), 6)
    tube(acc, "pole", pole, [0.06, 0.055, 0.05, 0.045, 0.04, 0.035, 0.03], sides=6)
    tube(acc, "mangBarkDark", curve((0, 0, 0.2), (0.45, 0, 0.0), (0.15, 0, 0.0), 2), [0.1, 0.06, 0.02], sides=5)
    top = pole[-1]
    tube(acc, "brass", [top, top + Vector((0.12, 0, 0.04)), top + Vector((0.2, 0, -0.1))], [0.02, 0.018, 0.015], sides=4)
    lp = top + Vector((0.2, 0, -0.1))
    tube(acc, "brass", [lp, lp + Vector((0, 0, -0.18))], [0.012, 0.012], sides=3)
    lc = lp + Vector((0, 0, -0.55))
    for k in range(6):  # open cage: six curved ribs so the wisp inside shows
        a = k * math.tau / 6
        d = Vector((math.cos(a), math.sin(a), 0))
        tube(acc, "lantern", [lc + d * 0.07 + Vector((0, 0, 0.34)), lc + d * 0.27, lc + d * 0.09 + Vector((0, 0, -0.34))],
             [0.022, 0.022, 0.02], sides=4)
    cap = lathe(acc, "brass", [(0.0, 0.46), (0.14, 0.4), (0.2, 0.34), (0.0, 0.34)], segs=6)
    bmesh.ops.translate(cap, vec=lc, verts=cap.verts)
    acc.add("brass", cap)
    base = lathe(acc, "brass", [(0.0, -0.36), (0.1, -0.36), (0.12, -0.3), (0.0, -0.3)], segs=6)
    bmesh.ops.translate(base, vec=lc, verts=base.verts)
    acc.add("brass", base)
    glow_orb(acc, "wispGlow", lc, 0.2)
    for k in range(4):  # ghostly motes around the lantern
        a = rng.uniform(0, math.tau)
        glow_orb(acc, "wispGlow", lc + Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, rng.uniform(-0.3, 0.35))), 0.05)
    grass(acc, rng, 10, 0.35)


# ---------------------------------------------------------------- the kit
PROPS = [
    ("TreeMangrove", lambda a, r: mangrove(a, r)),
    ("TreeMangroveB", lambda a, r: mangrove(a, r, H=3.3, crown=2.0, leaves=200)),
    ("TreeDead", lambda a, r: dead_tree(a, r)),
    ("TreeWillow", lambda a, r: willow(a, r)),
    ("ReedsTall", lambda a, r: tall_reeds(a, r)),
    ("LilyPads", lambda a, r: lily_pads(a, r)),
    ("MossHang", lambda a, r: moss_hang(a, r)),
    ("SunkenPillar", lambda a, r: sunken_pillar(a, r)),
    ("SunkenPillarB", lambda a, r: sunken_pillar(a, r, H=1.5, broken=True)),
    ("SunkenArch", lambda a, r: sunken_arch(a, r)),
    ("WispLamp", lambda a, r: wisp_lamp(a, r)),
]


def build(show=True):
    scn = bpy.data.scenes.get("SwampKit") or bpy.data.scenes.new("SwampKit")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    root = bpy.data.collections.get("SwampKit")
    if root:
        for ch in list(root.children):
            for ob in list(ch.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(ch)
    else:
        root = bpy.data.collections.new("SwampKit")
    scn.collection.children.link(root)
    report = {}
    for i, (name, fn) in enumerate(PROPS):
        coll = bpy.data.collections.new("SK_" + name)
        root.children.link(coll)
        rng = random.Random(500 + i)
        random.seed(500 + i)
        acc = Acc(name)
        fn(acc, rng)
        report[name] = acc.finish(coll)
        grp = bpy.data.objects.new("G_" + name, None)  # empty = handle for the whole prop (look / export target)
        grp.empty_display_size = 0.2
        coll.objects.link(grp)
        grp.location = ((i % COLS) * PX, -(i // COLS) * PY, 0)
        for ob in list(coll.objects):
            if ob is not grp:
                ob.parent = grp
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    if show:
        try:
            scn.view_settings.view_transform = "Standard"
        except TypeError:
            pass
        # misty marsh showroom: dark mud floor, cool key light, teal fill, pale world
        gm = bpy.data.materials.get("SK_Mud") or bpy.data.materials.new("SK_Mud")
        gm.use_nodes = True
        b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*lin(hexc("4C4A3A")), 1)
        b.inputs["Roughness"].default_value = 1.0
        me = bpy.data.meshes.new("SK_Ground")
        rows = (len(PROPS) + COLS - 1) // COLS
        x1, y0 = COLS * PX + 4, -rows * PY - 4
        me.from_pydata([(-8, y0, 0), (x1, y0, 0), (x1, 8, 0), (-8, 8, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(gm)
        scn.collection.objects.link(bpy.data.objects.new("SK_Ground", me))
        sun = bpy.data.objects.new("SK_Sun", bpy.data.lights.new("SK_Sun", "SUN"))
        sun.data.energy = 3.2
        sun.data.color = (1.0, 0.96, 0.88)
        sun.rotation_euler = (math.radians(48), 0, math.radians(35))
        scn.collection.objects.link(sun)
        w = bpy.data.worlds.get("SK_World") or bpy.data.worlds.new("SK_World")
        w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (*lin(hexc("BFD6D2")), 1)
        bg.inputs["Strength"].default_value = 0.9
        scn.world = w
    print("[SWAMP KIT] tris:", report)
    return report


if not globals().get("SWAMP_KIT_ONLY"):
    build()
