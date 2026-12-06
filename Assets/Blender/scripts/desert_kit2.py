"""
Aetherspire Online - DESERT KIT v2 for Floor 3 "Sunscar Dunes" (user 2026-12-06: v1 looked like Floor 1/2 re-coloured -> "pick one and
build ALL pieces again").  Chosen direction (Claude picked): CANYON FRONTIER as the base of the floor (giant layered red mesas, huge arch,
strata canyon walls, wagon wrecks, dry riverbed, long warm shadows) + SUN EMPIRE for the last zone, Mirage Ruins (geometric limestone:
ziggurat, sun-disc pylon gate, colossal broken statue, obelisks, columns, amber braziers).  Golden Flats = open sweeping dunes.

Zones -> props
  Golden Flats   : dunes (crescent ridges), dry grass, flowers, sage, yucca, boulders, cairn, small butte, acacia, oasis pond + palm
  Cactus Wastes  : tall saguaro, barrel, paddle, cluster, aloe, ocotillo, cracked clay, red mesas, hoodoos, spires, wagon wreck, signpost, crates
  Bone Canyon    : strata canyon walls (modular), big mesa, natural arch, giant ribcage, spine arc, big skull, bone pile
  Mirage Ruins   : ziggurat, pylon gate, tall obelisk, seated colossus, fallen head, column row, broken columns, frieze wall, buried stairs, sun stele, brazier, amber crystals
  Camp / common  : nomad tent, banner

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/desert_kit2.py", encoding="utf-8").read())
Builds scene "DesertKit2": collection "DK2_<Name>", empty "G_<Name>" = handle (origin = ground centre, front = -Y), units metres (Roblox x2.85).
Set DESERT_KIT2_ONLY = True to load only the helpers.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["DESERT_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "desert_kit.py"), encoding="utf-8").read(), _ns)

PAL.update({
    "limeLight": hexc("F4EAD0"), "lime": hexc("E3D3AA"), "limeShade": hexc("C2AB7E"), "limeDeep": hexc("8F7850"),
    "gold": hexc("EDB93B"), "goldDeep": hexc("B8841F"), "goldGlow": hexc("FFD25A"), "turq": hexc("2FB5B0"), "lapis": hexc("2B4C9C"),
    "red1": hexc("B3452B"), "red2": hexc("C95E37"), "red3": hexc("DD8148"), "red4": hexc("EFA66A"), "red5": hexc("F6C28E"),
    "redDeep": hexc("7E2F20"), "dryBed": hexc("A3714A"), "wagonWood": hexc("6A4429"), "wagonCloth": hexc("E8DCC0"),
    "clay1": hexc("C9835A"), "clay2": hexc("B66F48"), "clay3": hexc("D99A6C"),
    "agaveDeep": hexc("3F6E68"), "agave": hexc("5E9890"), "agaveLight": hexc("8FC4B8"), "bloom": hexc("F4E9C8"),
    "sageDeep": hexc("5E7266"), "sageDark": hexc("7B8F7D"), "sage": hexc("9BAE97"), "sageLight": hexc("B9C9B0"), "sageSun": hexc("D4DEC3"),
    "cane": hexc("8A6F55"), "bloomRed": hexc("E8472E"),
    "pond": hexc("4FC3C8"), "pondDeep": hexc("2E8FA0"), "reed": hexc("8FA85A"),
    "iron2": hexc("3C3A3A"), "clothRed": hexc("C94A3A"), "clothTeal": hexc("3FA7B5"),
})
GLOW.update({"goldGlow", "bloomRed", "flame"})
PAL["flame"] = hexc("FFB43A")
SAGE = ("sageDeep", "sageDark", "sage", "sageLight", "sageSun")
BANDS = ("red1", "red2", "red3", "red4", "red3", "red2", "red5", "red3")
LIME = ("lime", "limeLight", "lime", "limeShade")


def bx(acc, col, c, size, rotz=0.0, roty=0.0, taper=1.0):
    box(acc, col, c, size, rotz, roty, taper)


# ============================================================ Golden Flats
def dune(acc, rng, L=14.0, W=6.0, H=2.2, curl=0.25):
    """crescent dune: gentle windward slope (light) + steep lee face (shadow) + crest"""
    nx, ny = 18, 9
    bm = bmesh.new()
    grid = []
    for i in range(nx + 1):
        u = i / nx * 2 - 1
        env = max(0.0, 1 - u * u) ** 0.7
        row = []
        for j in range(ny + 1):
            v = j / ny * 2 - 1
            t = (v + 1) / 0.8 if v < -0.2 else (1 - v) / 1.2
            h = max(0.0, t) ** (1.6 if v < -0.2 else 0.75)
            z = H * env * h + (0.05 * math.sin(u * 17 + v * 5) if h > 0.05 else 0.0)
            row.append(bm.verts.new((u * L / 2, v * W / 2 + curl * L * u * u * 0.5, z)))
        grid.append(row)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.index_update()
    groups = {}
    for f in bm.faces:
        n = f.normal
        col = "sandLight" if (n.y < -0.12 and n.z > 0.35) else ("sandDeep" if n.y > 0.35 else ("sandDark" if n.y > 0.1 else "sand"))
        groups.setdefault(col, []).append(f.index)
    for col, idx in groups.items():
        c = bm.copy()
        c.faces.index_update()
        keep = set(idx)
        bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context="FACES")
        acc.add(col, c)
    bm.free()
    dry_tuft(acc, rng, 12, L * 0.35, 0.2, 0.5)


def sage_bush(acc, rng, r=0.9):
    foliage(acc, rng, (0, 0, r * 0.5), r, 110, 0.24, SAGE, 0.0, r * 1.2, squash=0.55, twig_col="deadWoodDark", twigs=5)
    dry_tuft(acc, rng, 6, r * 0.9, 0.1, 0.25)


def yucca(acc, rng, H=2.8):
    for k in range(22):
        a = k * math.tau / 22 + rng.uniform(-0.1, 0.1)
        d = Vector((math.cos(a), math.sin(a), 0))
        L = rng.uniform(0.8, 1.15)
        col = ("agaveLight", "agave", "agaveDeep")[k % 3]
        up = 0.9 if k % 2 == 0 else 0.3
        card(acc, col, d * 0.16 + Vector((0, 0, L * 0.5 * up)), d.cross(Vector((0, 0, 1))) + Vector((0.001, 0, 0)), L,
             shape="narrow", along=(d * 0.8 + Vector((0, 0, up))).normalized(), cup=0.0)
    stalk = [Vector((0, 0, 0.2)), Vector((0.05, 0, H * 0.5)), Vector((0.02, 0, H))]
    tube(acc, "cane", stalk, [0.06, 0.05, 0.03], sides=5)
    for k in range(16):
        a = rng.uniform(0, math.tau)
        z = H * rng.uniform(0.62, 1.0)
        glow_orb(acc, "bloom", Vector((0.02 + math.cos(a) * 0.14, math.sin(a) * 0.14, z)), 0.075)


def cairn(acc, rng):
    z = 0.0
    w = 0.9
    for i in range(7):
        h = rng.uniform(0.16, 0.26)
        bx(acc, ("rock", "rockLight", "rockDark", "rockPale")[i % 4], (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), z + h / 2),
           (w * rng.uniform(0.9, 1.1), w * rng.uniform(0.8, 1.0), h), rotz=rng.uniform(0, 3), taper=0.9)
        z += h
        w *= 0.82
    dry_tuft(acc, rng, 6, 0.7, 0.1, 0.22)


def oasis_pond(acc, rng, R=4.2):
    bm = lathe(acc, "pondDeep", [(0.0, 0.0), (R, 0.0), (R, 0.04), (R * 0.92, 0.05), (0.0, 0.05)], segs=22)
    acc.add("pondDeep", bm)
    bm2 = lathe(acc, "pond", [(0.0, 0.07), (R * 0.7, 0.07), (R * 0.7, 0.075), (0.0, 0.075)], segs=18)
    acc.add("pond", bm2)
    for k in range(18):  # rim stones
        a = k * math.tau / 18 + rng.uniform(-0.1, 0.1)
        r = R * rng.uniform(0.98, 1.1)
        c = Vector((math.cos(a) * r, math.sin(a) * r, 0.1))
        bx(acc, ("rock", "rockLight", "rockDark")[k % 3], c, (rng.uniform(0.45, 0.9), rng.uniform(0.4, 0.7), rng.uniform(0.25, 0.5)), rotz=a, taper=0.8)
    for k in range(9):  # reeds + cattails
        a = rng.uniform(0, math.tau)
        r = R * rng.uniform(0.95, 1.25)
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0.05))
        top = base + Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(0.9, 1.5)))
        tube(acc, "reed", [base, top], [0.025, 0.01], sides=3)
        if k % 3 == 0:
            tube(acc, "deadWoodDark", [top - Vector((0, 0, 0.3)), top], [0.05, 0.04], sides=4)
    for k in range(6):  # lily-like pads
        a = rng.uniform(0, math.tau)
        r = R * rng.uniform(0.1, 0.6)
        glow_orb(acc, "palmLight", Vector((math.cos(a) * r, math.sin(a) * r, 0.08)), 0.18)


# ============================================================ Cactus Wastes
def ocotillo(acc, rng, H=4.2):
    for k in range(10):
        a = k * math.tau / 10 + rng.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        top = Vector((0, 0, 0.0)) + d * rng.uniform(0.7, 1.3) + Vector((0, 0, rng.uniform(H * 0.7, H)))
        pts = curve(d * 0.1, top, d * 0.4 + Vector((0, 0, 0.3)), 6)
        tube(acc, "cane", pts, [0.06, 0.055, 0.05, 0.04, 0.032, 0.022, 0.012], sides=4)
        for j in range(2, 7):
            if rng.random() < 0.8:
                p = pts[j]
                card(acc, "cac", p, d, 0.22, rng.uniform(0, math.tau), shape="narrow")
        glow_orb(acc, "bloomRed", top + Vector((0, 0, 0.12)), 0.1)
        glow_orb(acc, "bloomRed", top - Vector((0, 0, 0.1)), 0.08)
    dry_tuft(acc, rng, 8, 0.8, 0.1, 0.25)


def cracked_clay(acc, rng, R=3.2):
    """flat curled plates of dry red clay"""
    pts = []
    n = 5
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            p = Vector((i * R / n + rng.uniform(-0.25, 0.25), j * R / n + rng.uniform(-0.25, 0.25), 0))
            if p.length < R:
                pts.append(p)
    for k, p in enumerate(pts):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=rng.choice((5, 6, 7)), radius1=R / n * 0.5, radius2=R / n * 0.46, depth=0.07)
        tilt = Matrix.Rotation(rng.uniform(-0.1, 0.1), 3, "X") @ Matrix.Rotation(rng.uniform(-0.1, 0.1), 3, "Y") @ Matrix.Rotation(rng.uniform(0, 3), 3, "Z")
        for v in bm.verts:
            v.co = tilt @ v.co + p + Vector((0, 0, 0.04 + rng.uniform(0, 0.03)))
        acc.add(("clay1", "clay2", "clay3")[k % 3], bm)
    dry_tuft(acc, rng, 5, R * 0.9, 0.08, 0.2)


def hoodoo_cluster(acc, rng):
    for i, (x, y, H, r) in enumerate(((0, 0, 5.6, 0.95), (-2.0, 0.8, 3.6, 0.7), (1.9, -0.6, 4.4, 0.8))):
        prof = [(0.0, r * 1.2), (H * 0.14, r * 1.0), (H * 0.3, r * 0.78), (H * 0.46, r * 0.6), (H * 0.6, r * 0.56),
                (H * 0.73, r * 0.7), (H * 0.84, r * 1.0), (H * 0.91, r * 1.1), (H * 0.97, r * 0.92)]
        layered_at(acc, rng, prof, BANDS, (x, y), segs=8, jit=0.1)
    dry_tuft(acc, rng, 8, 2.6, 0.1, 0.25)


def mesa(acc, rng, H=12.0, r=4.5, jit=0.16):
    prof = [(0, r * 1.25)]
    n = 7
    for i in range(1, n + 1):
        t = i / n
        prof.append((H * t, r * (1.2 - 0.25 * math.sin(t * 2.4) - 0.1 * t + rng.uniform(-0.05, 0.08))))
    layered_at(acc, rng, prof, BANDS, (0, 0), segs=9, jit=jit)
    cap = bmesh.new()
    bmesh.ops.create_cone(cap, cap_ends=True, segments=9, radius1=prof[-1][1] * 1.04, radius2=prof[-1][1] * 0.92, depth=0.5)
    bmesh.ops.translate(cap, vec=(0, 0, H + 0.25), verts=cap.verts)
    acc.add("red5", cap)
    for k in range(6):  # talus rocks at the foot
        a = k * math.tau / 6 + rng.uniform(-0.3, 0.3)
        c = Vector((math.cos(a) * r * 1.45, math.sin(a) * r * 1.45, 0))
        sub = bmesh.new()
        bmesh.ops.create_icosphere(sub, subdivisions=1, radius=rng.uniform(0.5, 1.1))
        for v in sub.verts:
            v.co = Vector((v.co.x, v.co.y, abs(v.co.z) * 0.7)) + c
        acc.add(("red3", "red2", "red4")[k % 3], sub)


def wagon(acc, rng):
    rot = 0.0
    bx(acc, "wagonWood", (0, 0, 1.1), (3.8, 1.8, 0.2))
    for sy in (-1, 1):
        bx(acc, "wagonWood", (0, sy * 0.9, 1.55), (3.8, 0.12, 0.9))
    bx(acc, "wagonWood", (1.95, 0, 1.55), (0.12, 1.8, 0.9))
    tube(acc, "wagonWood", [Vector((1.95, 0, 1.0)), Vector((3.6, 0.0, 0.5))], [0.07, 0.06], sides=4)  # drawbar
    for k in range(5):
        if k == 3:
            continue
        pts = [Vector((-1.6 + k * 0.8, -0.85, 1.6)), Vector((-1.6 + k * 0.8, 0, 2.85 - abs(k - 2) * 0.12)), Vector((-1.6 + k * 0.8, 0.85, 1.6))]
        tube(acc, "wagonWood", pts, [0.05, 0.05, 0.05], sides=4)
    for k in range(4):
        bx(acc, "wagonCloth", (-1.2 + k * 0.8, rng.uniform(-0.2, 0.2), 2.7), (0.7, 1.4, 0.05), roty=rng.uniform(-0.4, 0.4))
    for sx, collapsed in ((-1.3, False), (1.3, True)):
        r = 0.95
        if not collapsed:
            ring = [Vector((sx + math.cos(a) * r, 1.0, 0.95 + math.sin(a) * r)) for a in [k * math.tau / 14 for k in range(15)]]
            tube(acc, "wagonWood", ring, [0.1] * 15, sides=4)
            for k in range(6):
                a = k * math.tau / 6
                tube(acc, "wagonWood", [Vector((sx, 1.0, 0.95)), Vector((sx + math.cos(a) * r, 1.0, 0.95 + math.sin(a) * r))], [0.05, 0.04], sides=3)
        else:
            ring = [Vector((sx + 0.9 + math.cos(a) * r * 0.9, 1.6 + math.sin(a) * r * 0.9, 0.12)) for a in [k * math.tau / 14 for k in range(15)]]
            tube(acc, "wagonWood", ring, [0.1] * 15, sides=4)
    boulder(acc, rng, 0.45, ("red4", "red3", "red2"), flat=0.5)
    dry_tuft(acc, rng, 8, 2.0, 0.1, 0.25)


def signpost(acc, rng):
    tube(acc, "wagonWood", [Vector((0, 0, 0)), Vector((0.05, 0, 1.4)), Vector((0.1, 0, 2.6))], [0.1, 0.09, 0.08], sides=5)
    bx(acc, "wagonWood", (0.6, -0.06, 2.1), (1.5, 0.1, 0.45), rotz=0.05)
    bx(acc, "dryBed", (0.5, -0.12, 2.1), (1.2, 0.03, 0.12))
    bx(acc, "wagonWood", (-0.5, -0.06, 1.55), (1.3, 0.1, 0.4), rotz=-0.1)
    bx(acc, "bone", (0.1, -0.1, 2.85), (0.34, 0.3, 0.3))  # tiny skull on top
    for sx in (-1, 1):
        tube(acc, "boneDark", [Vector((sx * 0.14 + 0.1, -0.1, 2.9)), Vector((sx * 0.4 + 0.1, -0.1, 3.15))], [0.04, 0.012], sides=4)
    bx(acc, "sandDark", (0, 0, 0.1), (1.0, 1.0, 0.2), taper=0.7)
    dry_tuft(acc, rng, 6, 0.7, 0.1, 0.22)


def crates_barrels(acc, rng):
    for i, (x, y, s) in enumerate(((0, 0, 1.0), (1.1, 0.3, 0.85), (0.4, -1.0, 0.9))):
        bx(acc, "wagonWood", (x, y, s / 2), (s, s, s), rotz=rng.uniform(-0.3, 0.3))
        bx(acc, "iron2", (x, y, s / 2), (s * 1.04, s * 0.14, s * 1.02), rotz=rng.uniform(-0.3, 0.3))
    bx(acc, "wagonWood", (0.4, 0.2, 1.3), (0.8, 0.8, 0.8), rotz=0.5)
    for i, (x, y) in enumerate(((-1.4, 0.5), (-1.2, -0.8))):
        b = lathe(acc, "wagonWood", [(0.0, 0.0), (0.38, 0.0), (0.46, 0.4), (0.48, 0.55), (0.46, 0.7), (0.38, 1.1), (0.0, 1.1)], segs=9)
        bmesh.ops.translate(b, vec=(x, y, 0), verts=b.verts)
        acc.add("wagonWood", b)
        for z in (0.2, 0.9):
            r = lathe(acc, "iron2", [(0.4 + (0.07 if z < 0.5 else 0.0), z), (0.5, z), (0.5, z + 0.08), (0.4, z + 0.08)], segs=9)
            bmesh.ops.translate(r, vec=(x, y, 0), verts=r.verts)
            acc.add("iron2", r)
    dry_tuft(acc, rng, 7, 1.8, 0.1, 0.22)


def tent(acc, rng):
    for sx in (-1, 1):
        tube(acc, "pole", [Vector((sx * 1.6, 0, 0)), Vector((sx * 1.6, 0, 2.3))], [0.07, 0.06], sides=5)
    bx(acc, "pole", (0, 0, 2.3), (3.3, 0.1, 0.1))
    # slanted roof panels: build as tilted boxes about X by faking with rotated y-size
    for sy in (-1, 1):
        bm = bmesh.new()
        vs = [bm.verts.new((-1.7, 0, 2.3)), bm.verts.new((1.7, 0, 2.3)), bm.verts.new((1.7, sy * 1.7, 0.0)), bm.verts.new((-1.7, sy * 1.7, 0.0))]
        bm.faces.new(vs)
        back = [bm.verts.new(v.co + Vector((0, 0, -0.03))) for v in vs]
        bm.faces.new(list(reversed(back)))
        acc.add("wagonCloth", bm)
        bx(acc, "clothRed", (0, sy * 1.7, 0.1), (3.4, 0.12, 0.2))
    bm = bmesh.new()  # front gable (open flap) triangle
    vs = [bm.verts.new((-1.7, -1.7, 0)), bm.verts.new((1.7, -1.7, 0)), bm.verts.new((0, 0, 2.3))]
    bm.faces.new(vs)
    acc.add("clothRed", bm)
    bx(acc, "clothTeal", (0, -1.2, 0.04), (2.4, 1.6, 0.06))  # rug
    glow_orb(acc, "flame", Vector((0.9, -1.6, 0.35)), 0.12)
    bx(acc, "iron2", (0.9, -1.6, 0.14), (0.3, 0.3, 0.28), taper=0.6)
    dry_tuft(acc, rng, 7, 2.2, 0.1, 0.22)


# ============================================================ Bone Canyon
def canyon_wall(acc, rng, L=18.0, H=16.0, D=5.0, steps=9, fins=4):
    z = 0.0
    for i in range(steps):
        h = H / steps * rng.uniform(0.85, 1.2)
        inset = i * D * 0.035
        lj = rng.uniform(-1.0, 1.0)
        bx(acc, BANDS[i % len(BANDS)], (rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.3) + inset * 0.5, z + h / 2),
           (L * (1 - 0.03 * i) + lj, D * (1 - 0.05 * i) + rng.uniform(-0.3, 0.3), h), taper=0.985)
        z += h
    for k in range(fins):  # erosion fins / buttresses on the front face
        x = -L / 2 * 0.8 + k * (L * 0.8) / max(1, fins - 1) + rng.uniform(-0.8, 0.8)
        hh = H * rng.uniform(0.5, 0.95)
        bx(acc, ("red1", "redDeep", "red2")[k % 3], (x, -D * 0.5 - 0.35, hh / 2), (rng.uniform(1.2, 2.2), 1.6, hh), taper=0.7)
    bx(acc, "red5", (0, 0.4, z + 0.15), (L * 0.7, D * 0.7, 0.3))
    for k in range(6):  # talus at the foot
        sub = bmesh.new()
        bmesh.ops.create_icosphere(sub, subdivisions=1, radius=rng.uniform(0.6, 1.5))
        c = Vector((rng.uniform(-L / 2, L / 2), -D / 2 - rng.uniform(0.6, 1.8), 0))
        for v in sub.verts:
            v.co = Vector((v.co.x, v.co.y, abs(v.co.z) * 0.7)) + c
        acc.add(("red3", "red2", "red4")[k % 3], sub)


def natural_arch(acc, rng, W=11.0, H=9.0):
    for sx in (-1, 1):
        layered_at(acc, rng, [(0, 3.6), (H * 0.35, 3.1), (H * 0.62, 2.8), (H * 0.82, 2.7)], BANDS, (sx * W / 2, 0), segs=9, jit=0.12)
    n = 11
    for k in range(n):
        t = k / (n - 1)
        ang = math.pi * t
        vr = W / 2 * 0.62
        c = Vector((math.cos(ang) * W / 2, 0, H * 0.82 + math.sin(ang) * vr))
        tang = math.atan2(math.cos(ang) * vr, -math.sin(ang) * W / 2)
        bx(acc, ("red2", "red3", "red4", "red3", "red2")[k % 5], c, (2.7, 4.6, 2.3), roty=-tang)
    for sx in (-1, 1):
        for k in range(3):
            boulder(acc, rng, rng.uniform(0.6, 1.2), ("red4", "red3", "red2"), flat=0.6)
    dry_tuft(acc, rng, 8, 4.0, 0.1, 0.25)


def ribcage_big(acc, rng, n=6, R=3.4, L=1.15):
    k = R / 1.9
    for i in range(n):
        y = (i - (n - 1) / 2) * L
        sc = 1.0 - 0.09 * abs(i - (n - 1) / 2)
        for s in (-1, 1):
            pts = []
            for q in range(9):
                t = q / 8
                a = t * math.radians(150)
                pts.append(Vector((s * math.sin(a) * R * sc, y, max(-0.35 + math.cos(a) * R * sc * 0.9, -0.3) + 0.9)))
            tube(acc, "bone" if i % 2 else "boneDark", pts, [x * k for x in (0.17, 0.16, 0.14, 0.12, 0.1, 0.08, 0.06, 0.04, 0.02)], sides=6)
    for i in range(n + 2):
        y = (i - (n + 1) / 2) * L
        bx(acc, "boneDark", (0, y, R * 0.9 + 0.9), (0.55, 0.6, 0.45), rotz=rng.uniform(-0.2, 0.2))
        tube(acc, "bone", [Vector((0, y, R * 0.9 + 1.05)), Vector((0, y, R * 0.9 + 1.7))], [0.1, 0.03], sides=4)
    boulder(acc, rng, 0.9, ("rockPale", "sandLight", "sand"))
    for q in range(6):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(2.4, 4.0)
        bx(acc, "sand", (math.cos(a) * d, math.sin(a) * d * 0.7, 0.07), (1.4, 1.0, 0.18), rotz=a)


def spine_arc(acc, rng, n=12, R=4.2):
    """a giant buried spine arching over the path"""
    prev = None
    for i in range(n):
        t = i / (n - 1)
        a = math.pi * (0.04 + 0.92 * t)
        p = Vector((math.cos(a) * R, 0, math.sin(a) * R * 0.9 - 0.2))
        tang = math.atan2(math.cos(a) * R * 0.9, -math.sin(a) * R)
        bx(acc, "bone" if i % 2 else "boneDark", p, (0.85, 1.0, 0.7), roty=-tang)
        d = Vector((math.cos(a), 0, math.sin(a)))
        tube(acc, "bone", [p + d * 0.2, p + d * 0.95], [0.16, 0.03], sides=5)
        for s in (-1, 1):
            tube(acc, "boneDark", [p + Vector((0, s * 0.45, 0)), p + Vector((0, s * 1.15, -0.2)) + d * 0.1], [0.07, 0.02], sides=4)
    for sx in (-1, 1):
        sub = bmesh.new()
        bmesh.ops.create_icosphere(sub, subdivisions=1, radius=1.2)
        for v in sub.verts:
            v.co = Vector((v.co.x, v.co.y, abs(v.co.z) * 0.6)) + Vector((sx * R, 0, 0))
        acc.add("sandLight", sub)


def skull_big(acc, rng):
    beast_skull(acc, rng, s=2.1)


def bone_pile(acc, rng):
    for k in range(14):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0, 1.3)
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0.12 + rng.uniform(0, 0.5)))
        dirv = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.3))).normalized()
        L = rng.uniform(0.6, 1.3)
        tube(acc, "bone" if k % 2 else "boneDark", [p - dirv * L / 2, p, p + dirv * L / 2], [0.08, 0.06, 0.08], sides=5)
        glow_orb(acc, "bone", p + dirv * L / 2, 0.11)
        glow_orb(acc, "bone", p - dirv * L / 2, 0.11)
    for k in range(3):  # a few small ribs
        a = rng.uniform(0, math.tau)
        c = Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, 0.1))
        pts = [c + Vector((math.cos(a + 1.57) * math.sin(q * 0.4) * 0.8, math.sin(a + 1.57) * math.sin(q * 0.4) * 0.8, 0.25 * q * 0.5)) for q in range(6)]
        tube(acc, "bone", pts, [0.07, 0.065, 0.055, 0.045, 0.03, 0.012], sides=4)
    beast_skull(acc, rng, s=0.55)
    boulder(acc, rng, 0.5, ("rockPale", "sandLight", "sand"), flat=0.5)


# ============================================================ Mirage Ruins (Sun Empire)
def sun_disc(acc, c, r, face=-1.0):
    d = lathe(acc, "gold", [(0.0, 0.0), (r, 0.0), (r, 0.3), (r * 0.78, 0.4), (0.0, 0.4)], segs=24)
    bmesh.ops.rotate(d, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=d.verts)
    bmesh.ops.translate(d, vec=c, verts=d.verts)
    acc.add("gold", d)
    glow_orb(acc, "goldGlow", Vector(c) + Vector((0, face * 0.35, 0)), r * 0.28)
    for k in range(8):
        a = k * math.tau / 8
        tube(acc, "goldDeep", [Vector(c) + Vector((math.cos(a) * r * 0.8, face * 0.3, math.sin(a) * r * 0.8)),
                               Vector(c) + Vector((math.cos(a) * r * 1.22, face * 0.3, math.sin(a) * r * 1.22))], [r * 0.07, r * 0.02], sides=3)


def ziggurat(acc, rng):
    z = 0.0
    tiers = ((22, 2.6), (17.5, 2.6), (13, 2.6), (8.8, 2.6))
    for i, (w, h) in enumerate(tiers):
        bx(acc, ("limeShade", "lime", "limeLight", "lime")[i % 4], (0, 0, z + h / 2), (w, w, h), taper=0.95)
        bx(acc, "limeDeep", (0, -w / 2 + 0.02, z + 0.45), (w * 0.88, 0.06, 0.16))
        bx(acc, "turq", (0, -w / 2 + 0.01, z + h - 0.35), (w * 0.82, 0.05, 0.14))
        z += h
    for k in range(22):
        bx(acc, "limeLight", (0, -11 + k * 0.5, 0.25 + k * 0.5), (3.6 - k * 0.03, 0.5, 0.5))
    bx(acc, "lime", (0, 0, z + 1.4), (5.0, 5.0, 2.8), taper=0.92)
    bx(acc, "turq", (0, -2.55, z + 1.25), (1.3, 0.1, 2.1))
    bx(acc, "lapis", (0, -2.56, z + 2.4), (3.4, 0.08, 0.3))
    sun_disc(acc, (0, -3.2, z + 5.6), 2.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(acc, "limeDeep", (sx * 2.6, sy * 2.6, z + 0.2), (0.9, 0.9, 0.5))
            glow_orb(acc, "flame", Vector((sx * 2.6, sy * 2.6, z + 0.75)), 0.3)
    for k in range(5):
        bx(acc, "lime", (rng.uniform(-14, 14), rng.uniform(-14, -9), 0.2), (1.0, 0.8, 0.4), rotz=rng.uniform(0, 3))


def pylon_gate(acc, rng):
    for sx in (-1, 1):
        x = sx * 7.2
        bx(acc, "lime", (x, 0, 4.6), (4.4, 3.4, 9.2), taper=0.86)
        bx(acc, "limeLight", (x - sx * 2.0, 0, 4.6), (0.5, 3.6, 9.2), taper=0.86)
        bx(acc, "limeDeep", (x, -1.72, 9.3), (4.8, 0.1, 0.5))
        bx(acc, "turq", (x, -1.74, 8.9), (3.6, 0.08, 0.16))
        for k in range(5):
            glyph_band(acc, x, -1.78, 1.4 + k * 1.4, 2.6, -1)
        bx(acc, "gold", (x, 0, 9.55), (4.7, 3.6, 0.35))
        bx(acc, "limeDeep", (x, 0, 0.18), (5.0, 3.8, 0.36))
    bx(acc, "limeLight", (0, 0, 8.2), (10.6, 3.0, 1.6))
    bx(acc, "lapis", (0, -1.52, 8.2), (9.8, 0.08, 0.4))
    sun_disc(acc, (0, -1.6, 10.9), 2.0)
    dry_tuft(acc, rng, 8, 6, 0.1, 0.25)


def sun_obelisk(acc, rng, H=7.5, w=0.95):
    bx(acc, "limeDeep", (0, 0, 0.2), (w * 2.4, w * 2.4, 0.4))
    bx(acc, "limeShade", (0, 0, 0.6), (w * 1.9, w * 1.9, 0.4))
    layered_at(acc, rng, [(0.8, w * 0.82), (H * 0.4, w * 0.7), (H * 0.75, w * 0.55), (H, w * 0.4)], ("lime", "limeLight", "lime"), (0, 0), segs=4, jit=0.0)
    tip = bmesh.new()
    bmesh.ops.create_cone(tip, cap_ends=True, segments=4, radius1=w * 0.42, radius2=0.02, depth=0.8)
    bmesh.ops.translate(tip, vec=(0, 0, H + 0.4), verts=tip.verts)
    acc.add("gold", tip)
    glow_orb(acc, "goldGlow", Vector((0, 0, H + 1.0)), 0.18)
    for k in range(7):
        glyph_band(acc, 0, -w * 0.66, 1.2 + k * 0.85, 0.55 - k * 0.04, -1)
    bx(acc, "turq", (0, -w * 0.62, 0.9), (w * 0.9, 0.04, 0.12))
    for k in range(3):
        bx(acc, "lime", (rng.uniform(1.2, 2.0), rng.uniform(-1, 1), 0.17), (0.7, 0.5, 0.34), rotz=rng.uniform(0, 3))


def colossus_seated(acc, rng):
    s = 1.0
    bx(acc, "limeShade", (0, 0, 0.9), (8.0, 7.4, 1.8))
    bx(acc, "lime", (0, 0, 3.3), (6.0, 5.8, 3.0), taper=0.92)
    for sx in (-1, 1):  # legs forward
        bx(acc, "limeLight", (sx * 1.5, -2.6, 3.0), (1.9, 3.8, 2.2))
        bx(acc, "lime", (sx * 1.5, -4.2, 2.4), (1.8, 1.4, 1.2))
    bx(acc, "limeLight", (0, -0.2, 6.9), (4.2, 3.0, 4.2), taper=0.84)  # torso
    bx(acc, "lime", (-3.1, -1.4, 5.6), (1.2, 3.8, 1.3))  # right forearm resting
    bx(acc, "limeShade", (3.1, -0.4, 6.2), (1.3, 1.6, 3.0), taper=0.7)  # left arm broken at the elbow
    bx(acc, "gold", (0, -1.7, 8.3), (3.5, 0.2, 0.8), taper=0.9)
    bx(acc, "lapis", (0, -1.8, 7.9), (2.8, 0.12, 0.28))
    bx(acc, "turq", (0, -1.75, 7.4), (2.2, 0.1, 0.18))
    bx(acc, "lime", (0, -0.2, 9.0), (1.6, 1.6, 0.8))  # neck stump
    for sx in (-1, 1):
        bx(acc, "limeDeep", (sx * 4.4, 1.6, 0.2), (1.2, 1.2, 0.4))
    for k in range(6):
        bx(acc, "lime", (rng.uniform(-5, 5), rng.uniform(-6, -4), 0.2), (1.0, 0.8, 0.4), rotz=rng.uniform(0, 3))


def colossus_head(acc, rng):
    rz = 0.5
    bx(acc, "limeLight", (0, 0, 1.7), (3.4, 3.6, 3.4), rotz=rz, taper=0.86)
    for sx in (-1, 1):  # nemes cloth wings
        bx(acc, "lapis", (sx * 1.9, 0.1, 1.5), (0.7, 2.6, 2.8), rotz=rz, taper=0.9)
        bx(acc, "gold", (sx * 1.9, 0.1, 2.95), (0.8, 2.7, 0.2), rotz=rz)
    bx(acc, "gold", (0, 0, 3.55), (3.6, 3.8, 0.5), rotz=rz)
    bx(acc, "turq", (0, -1.85, 1.9), (1.9, 0.3, 2.0), rotz=rz, taper=0.9)
    for sx in (-1, 1):
        bx(acc, "socket", (sx * 0.62, -2.0, 2.3), (0.65, 0.12, 0.35), rotz=rz)
    bx(acc, "limeShade", (0, -2.1, 1.3), (0.6, 0.5, 0.8), rotz=rz, taper=0.7)  # nose
    bx(acc, "lime", (0, -1.9, 0.6), (1.4, 0.4, 0.3), rotz=rz)  # mouth
    bx(acc, "limeShade", (2.8, 1.4, 0.4), (2.4, 1.4, 0.8), rotz=1.0)
    bx(acc, "lime", (-2.6, -0.4, 0.3), (1.6, 1.0, 0.6), rotz=0.3)
    sub = bmesh.new()
    bmesh.ops.create_icosphere(sub, subdivisions=1, radius=2.4)
    for v in sub.verts:
        v.co = Vector((v.co.x * 1.3, v.co.y, abs(v.co.z) * 0.35)) + Vector((0, 0.4, 0))
    acc.add("sandLight", sub)


def column_papyrus(acc, rng, x, y, H):
    bx(acc, "limeDeep", (x, y, 0.15), (1.9, 1.9, 0.3))
    layered_at(acc, rng, [(0.3, 0.62), (H * 0.3, 0.55), (H * 0.62, 0.5), (H * 0.88, 0.5)], ("lime", "limeLight"), (x, y), segs=10, jit=0.02)
    cap = lathe(acc, "limeLight", [(0.5, H * 0.88), (0.62, H * 0.9), (0.9, H * 0.96), (1.0, H * 1.04), (0.8, H * 1.1), (0.0, H * 1.1)], segs=10)
    bmesh.ops.translate(cap, vec=(x, y, 0), verts=cap.verts)
    acc.add("limeLight", cap)
    bx(acc, "turq", (x, y - 0.56, H * 0.82), (0.7, 0.03, 0.12))
    bx(acc, "gold", (x, y - 0.56, H * 0.72), (0.7, 0.03, 0.1))


def column_row(acc, rng):
    H = 6.0
    xs = (-6.6, -2.2, 2.2, 6.6)
    for i, x in enumerate(xs):
        column_papyrus(acc, rng, x, 0, H if i != 3 else H * 0.6)
    bx(acc, "limeLight", (-4.4, 0, H * 1.1 + 0.4), (4.6, 1.5, 0.8))  # architrave beams (one span fallen)
    bx(acc, "lime", (0.0, 0, H * 1.1 + 0.4), (4.6, 1.5, 0.8))
    bx(acc, "lapis", (-4.4, -0.76, H * 1.1 + 0.4), (4.2, 0.05, 0.25))
    bx(acc, "limeShade", (5.6, -2.5, 0.4), (4.4, 1.5, 0.8), rotz=0.5)
    glyph_band(acc, -4.4, -0.8, H * 1.1 + 0.55, 2.0, -1)
    dry_tuft(acc, rng, 8, 7, 0.1, 0.22)


def columns_broken(acc, rng):
    for i, (x, y, h) in enumerate(((-3, 0, 3.2), (0, 1.2, 1.6), (3.0, -0.5, 4.4))):
        layered_at(acc, rng, [(0.1, 0.62), (h * 0.5, 0.56), (h, 0.5 if i != 1 else 0.38)], ("lime", "limeLight"), (x, y), segs=9, jit=0.05)
        bx(acc, "limeDeep", (x, y, 0.1), (1.7, 1.7, 0.24))
        glyph_band(acc, x, y - 0.56, h * 0.5, 0.4, -1)
    for k in range(3):  # fallen drums
        bm = lathe(acc, "limeShade", [(0.0, 0.0), (0.55, 0.0), (0.55, 1.0), (0.0, 1.0)], segs=9)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=bm.verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(rng.uniform(-3, 3), rng.uniform(-3.5, -1.5), 0.55), verts=bm.verts)
        acc.add("limeShade", bm)
    dry_tuft(acc, rng, 7, 4.5, 0.1, 0.22)


def frieze_wall(acc, rng, L=7.0, H=3.2):
    n = int(L / 0.8)
    for k in range(n):
        h = H * (0.55 + 0.45 * abs(math.sin(k * 1.9 + 0.5)))
        rows = max(2, int(h / 0.55))
        for j in range(rows):
            bx(acc, ("lime", "limeLight", "limeShade")[(k + j) % 3], (-L / 2 + 0.4 + k * 0.8, 0, 0.28 + j * 0.55), (0.78, 0.9, 0.52), rotz=rng.uniform(-0.03, 0.03))
    bx(acc, "lapis", (0, -0.47, 1.5), (L * 0.8, 0.04, 0.2))
    bx(acc, "turq", (0, -0.47, 1.0), (L * 0.8, 0.04, 0.14))
    for k in range(5):
        glyph_band(acc, -2.4 + k * 1.2, -0.47, 2.0, 0.7, -1)
    sub = bmesh.new()
    bmesh.ops.create_icosphere(sub, subdivisions=1, radius=1.6)
    for v in sub.verts:
        v.co = Vector((v.co.x * 1.5, v.co.y * 0.9, abs(v.co.z) * 0.4)) + Vector((L * 0.35, -0.5, 0))
    acc.add("sandLight", sub)


def buried_stairs(acc, rng):
    for k in range(9):
        bx(acc, "limeLight" if k % 2 else "lime", (0, 0.7 * k, -0.2 - k * 0.0 + 1.6 - k * 0.38), (5.0, 0.72, 0.4))
    for sx in (-1, 1):
        bx(acc, "limeShade", (sx * 2.8, 2.6, 1.6), (0.8, 6.2, 1.0))
        bx(acc, "limeDeep", (sx * 2.8, 5.8, 0.55), (0.9, 1.0, 1.1))
    bx(acc, "limeLight", (-2.2, 6.6, 2.2), (0.9, 0.9, 3.2))
    bx(acc, "limeLight", (2.2, 6.6, 2.2), (0.9, 0.9, 3.2))
    bx(acc, "lime", (0, 6.6, 3.95), (5.4, 1.0, 0.7))
    glyph_band(acc, 0, 6.05, 3.95, 1.4, -1)
    for dx, dy, r in ((-3.4, 0.4, 1.6), (3.2, 6.8, 1.9)):
        sub = bmesh.new()
        bmesh.ops.create_icosphere(sub, subdivisions=1, radius=r)
        for v in sub.verts:
            v.co = Vector((v.co.x * 1.3, v.co.y, abs(v.co.z) * 0.45)) + Vector((dx, dy, 0))
        acc.add("sandLight", sub)


def sun_stele(acc, rng):
    bx(acc, "limeDeep", (0, 0, 0.18), (2.0, 1.2, 0.36))
    bx(acc, "lime", (0, 0, 1.7), (1.5, 0.7, 2.6), taper=0.84)
    bx(acc, "limeLight", (0, 0, 3.15), (1.7, 0.85, 0.3), taper=0.8)
    sun_disc(acc, (0, -0.52, 2.2), 0.55)
    bx(acc, "turq", (0, -0.4, 0.8), (1.0, 0.04, 0.12))
    dry_tuft(acc, rng, 5, 0.9, 0.1, 0.2)


def brazier(acc, rng):
    bx(acc, "limeDeep", (0, 0, 0.15), (1.4, 1.4, 0.3))
    layered_at(acc, rng, [(0.3, 0.38), (0.9, 0.3), (1.2, 0.38)], ("lime", "limeLight"), (0, 0), segs=6, jit=0.0)
    bowl = lathe(acc, "gold", [(0.0, 1.1), (0.5, 1.2), (0.7, 1.45), (0.62, 1.5), (0.0, 1.3)], segs=10)
    acc.add("gold", bowl)
    for k in range(5):
        a = k * math.tau / 5
        tube(acc, "flame", [Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 1.4)), Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, 1.9 + (k % 2) * 0.35))], [0.15, 0.02], sides=4)
    glow_orb(acc, "goldGlow", Vector((0, 0, 1.55)), 0.28)


# ============================================================ the kit
ZONES = [
    ("Golden Flats", [
        ("DuneRidgeA", lambda a, r: dune(a, r, 16, 6.5, 3.2, 0.25)),
        ("DuneRidgeB", lambda a, r: dune(a, r, 11, 5.0, 2.4, -0.3)),
        ("DuneSmall", lambda a, r: dune(a, r, 6, 3.2, 1.0, 0.2)),
        ("DryGrass", lambda a, r: dry_grass(a, r)),
        ("DesertFlowers", lambda a, r: desert_flowers(a, r)),
        ("Tumbleweed", lambda a, r: tumbleweed(a, r, 0.7)),
        ("SageBush", lambda a, r: sage_bush(a, r)),
        ("Yucca", lambda a, r: yucca(a, r)),
        ("RockBoulderL", lambda a, r: desert_rock(a, r, 1.8)),
        ("RockBoulderM", lambda a, r: desert_rock(a, r, 1.0)),
        ("RockBoulderS", lambda a, r: desert_rock(a, r, 0.5)),
        ("Cairn", lambda a, r: cairn(a, r)),
        ("ButteSmall", lambda a, r: mesa(a, r, 7.0, 2.8)),
        ("Acacia", lambda a, r: acacia(a, r, 3.8, 3.2)),
        ("DeadTree", lambda a, r: dead_tree(a, r, 4.0)),
        ("PalmOasis", lambda a, r: palm(a, r, 5.4)),
        ("OasisPond", lambda a, r: oasis_pond(a, r)),
    ]),
    ("Cactus Wastes", [
        ("SaguaroTall", lambda a, r: saguaro(a, r, H=5.6, arms=3, r=0.42)),
        ("SaguaroArms", lambda a, r: saguaro(a, r, H=4.4, arms=2, r=0.36)),
        ("BarrelCactus", lambda a, r: barrel_cactus(a, r, r=0.9, h=1.1)),
        ("PaddleCactus", lambda a, r: paddle_cactus(a, r)),
        ("CactusCluster", lambda a, r: cactus_cluster(a, r)),
        ("Aloe", lambda a, r: aloe(a, r)),
        ("Ocotillo", lambda a, r: ocotillo(a, r)),
        ("CrackedClay", lambda a, r: cracked_clay(a, r)),
        ("MesaM", lambda a, r: mesa(a, r, 13.0, 4.8)),
        ("HoodooCluster", lambda a, r: hoodoo_cluster(a, r)),
        ("RockSpires", lambda a, r: rock_spires(a, r)),
        ("WagonWreck", lambda a, r: wagon(a, r)),
        ("SignPost", lambda a, r: signpost(a, r)),
        ("CratesBarrels", lambda a, r: crates_barrels(a, r)),
        ("NomadTent", lambda a, r: tent(a, r)),
        ("NomadBanner", lambda a, r: nomad_banner(a, r)),
    ]),
    ("Bone Canyon", [
        ("CanyonWallA", lambda a, r: canyon_wall(a, r, 18, 16, 5.0)),
        ("CanyonWallB", lambda a, r: canyon_wall(a, r, 22, 21, 6.0, steps=11)),
        ("CanyonWallC", lambda a, r: canyon_wall(a, r, 14, 12, 4.5, steps=8, fins=3)),
        ("CanyonWallLow", lambda a, r: canyon_wall(a, r, 10, 6.5, 3.6, steps=6, fins=2)),
        ("MesaL", lambda a, r: mesa(a, r, 22.0, 7.0)),
        ("NaturalArch", lambda a, r: natural_arch(a, r)),
        ("RibcageGiant", lambda a, r: ribcage_big(a, r)),
        ("SpineArc", lambda a, r: spine_arc(a, r)),
        ("SkullBig", lambda a, r: skull_big(a, r)),
        ("BonePile", lambda a, r: bone_pile(a, r)),
    ]),
    ("Mirage Ruins", [
        ("Ziggurat", lambda a, r: ziggurat(a, r)),
        ("PylonGate", lambda a, r: pylon_gate(a, r)),
        ("ObeliskTall", lambda a, r: sun_obelisk(a, r)),
        ("ColossusSeated", lambda a, r: colossus_seated(a, r)),
        ("ColossusHead", lambda a, r: colossus_head(a, r)),
        ("ColumnRow", lambda a, r: column_row(a, r)),
        ("ColumnsBroken", lambda a, r: columns_broken(a, r)),
        ("FriezeWall", lambda a, r: frieze_wall(a, r)),
        ("BuriedStairs", lambda a, r: buried_stairs(a, r)),
        ("SunStele", lambda a, r: sun_stele(a, r)),
        ("Brazier", lambda a, r: brazier(a, r)),
        ("AmberCrystals", lambda a, r: amber_crystals(a, r)),
    ]),
]
PROPS = [(z, n, f) for z, items in ZONES for n, f in items]


def _bbox(coll):
    pts = []
    for o in coll.objects:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(b) for b in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def build(show=True):
    scn = bpy.data.scenes.get("DesertKit2") or bpy.data.scenes.new("DesertKit2")
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    root = bpy.data.collections.get("DesertKit2")
    if root:
        for ch in list(root.children):
            for ob in list(ch.objects):
                bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.collections.remove(ch)
    else:
        root = bpy.data.collections.new("DesertKit2")
    scn.collection.children.link(root)
    report = {}
    cursor = {}
    for i, (zone, name, fn) in enumerate(PROPS):
        coll = bpy.data.collections.new("DK2_" + name)
        root.children.link(coll)
        rng = random.Random(1300 + i)
        random.seed(1300 + i)
        acc = Acc(name)
        fn(acc, rng)
        report[name] = acc.finish(coll)
        grp = bpy.data.objects.new("G_" + name, None)
        grp.empty_display_size = 0.3
        coll.objects.link(grp)
        grp["zone"] = zone
        for ob in list(coll.objects):
            if ob is not grp:
                ob.parent = grp
        bpy.context.view_layer.update()
        lo, hi = _bbox(coll)
        zi = [z for z, _ in ZONES].index(zone)
        x0 = cursor.get(zone, 0.0)
        grp.location = (x0 - lo.x, -zi * 48.0 - (lo.y + hi.y) / 2, 0)
        cursor[zone] = x0 + (hi.x - lo.x) + 4.0
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    if show:
        try:
            scn.view_settings.view_transform = "Standard"
        except TypeError:
            pass
        gm = bpy.data.materials.get("DK2_Sand") or bpy.data.materials.new("DK2_Sand")
        gm.use_nodes = True
        b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*lin(hexc("DDB873")), 1)
        b.inputs["Roughness"].default_value = 1.0
        me = bpy.data.meshes.new("DK2_Ground")
        xm = max(cursor.values()) + 10
        me.from_pydata([(-10, -4 * 48 - 20, 0), (xm, -4 * 48 - 20, 0), (xm, 30, 0), (-10, 30, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(gm)
        scn.collection.objects.link(bpy.data.objects.new("DK2_Ground", me))
        sun = bpy.data.objects.new("DK2_Sun", bpy.data.lights.new("DK2_Sun", "SUN"))
        sun.data.energy = 3.6
        sun.data.color = (1.0, 0.86, 0.68)
        sun.rotation_euler = (math.radians(58), 0, math.radians(32))
        scn.collection.objects.link(sun)
        w = bpy.data.worlds.get("DK2_World") or bpy.data.worlds.new("DK2_World")
        w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (*lin(hexc("EFCFA8")), 1)
        bg.inputs["Strength"].default_value = 0.9
        scn.world = w
    print("[DESERT KIT 2] props:", len(PROPS), "tris:", report)
    return report


if not globals().get("DESERT_KIT2_ONLY"):
    build()
