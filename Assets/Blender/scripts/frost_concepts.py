"""
Aetherspire Online - Floor 4 "Frostveil Peaks" (Lv 46-60): THREE concept directions (user 2026-12-07: "build the next floor").
As for Floor 3, each direction has its own SHAPE LANGUAGE, SCALE, LANDMARKS and SKY - not one scene recoloured.
  A  FROZEN KINGDOM  - an ancient mountain citadel taken by the ice: gatehouse, frozen king statue, banners, icicles
  B  ALPINE VILLAGE  - snowy pine mountains, log lodge with warm windows, rope bridge over a ravine, frozen lake
  C  AURORA GLACIER  - night: giant ice crystals, a frozen titan beast's ribcage, ice arch, aurora ribbons
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/frost_concepts.py", encoding="utf-8").read())
Scenes FrostConceptA / B / C, renders go to Assets/Blender/Floor4Frost/Concept_<A|B|C>.png
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["DESERT_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "desert_kit.py"), encoding="utf-8").read(), _ns)  # box, lathe, tube
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Frost")


# lush_kit's Acc grows one bmesh per colour, which gets quadratically slower with this many leaf cards (Blender froze for
# many minutes). Same interface, but plain vertex / face lists: linear.
def _add(self, col, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    verts, faces = self.acc.setdefault(col, ([], []))
    n = len(verts)
    verts.extend(v.co.copy() for v in bm.verts)
    faces.extend([n + v.index for v in f.verts] for f in bm.faces)
    bm.free()


def _finish(self, coll):
    tris = 0
    for col, (verts, faces) in self.acc.items():
        me = bpy.data.meshes.new(f"{self.name}_{col}")
        me.from_pydata(verts, [], faces)
        me.materials.append(material(col))
        coll.objects.link(bpy.data.objects.new(f"{self.name}_{col}", me))
        tris += sum(len(f) - 2 for f in faces)
    self.acc = {}
    return tris


Acc.add, Acc.finish = _add, _finish
os.makedirs(OUT, exist_ok=True)

PAL.update({
    "snow": hexc("EEF5FF"), "snowShade": hexc("C3D6F2"), "snowDeep": hexc("9DB6DE"),
    "ice": hexc("9FD8F5"), "iceDeep": hexc("5A9FD6"), "icePale": hexc("D8F4FF"), "lake": hexc("7FB9E0"),
    "cliff": hexc("5F6B85"), "cliffDark": hexc("424C66"), "cliffLight": hexc("8591AC"),
    "castle": hexc("7C879F"), "castleDark": hexc("535D77"), "castleLight": hexc("A6B1C6"), "roofBlue": hexc("2E4374"),
    "banner": hexc("27458F"), "bannerRed": hexc("A8323C"), "goldOld": hexc("C9A24B"),
    "logDark": hexc("4E331F"), "logMid": hexc("7A5233"), "logEnd": hexc("C79A66"), "winWarm": hexc("FFB84D"),
    "fire": hexc("FF8A2A"), "rope": hexc("B69A6A"), "flagR": hexc("E04B4B"), "flagY": hexc("F5C33B"), "flagG": hexc("4FBF7A"),
    "pineSnowDeep": hexc("1F4747"), "pineSnow": hexc("2F6360"),
    "boneIce": hexc("DCE6EE"), "boneIceDark": hexc("9FB0C2"),
    "crysCyan": hexc("6FEBFF"), "crysViolet": hexc("9C8CFF"), "crysWhite": hexc("E6FBFF"),
    "aurGreen": hexc("63F7B0"), "aurCyan": hexc("4FD4FF"), "aurViolet": hexc("A070FF"), "star": hexc("FFFFFF"),
    "nightRock": hexc("2E3A62"), "nightSnow": hexc("8FA6D8"),
    "cloak": hexc("D9822B"),
    "frostDeep": hexc("3E6E86"), "frostLeaf": hexc("6FA8BE"), "frostLight": hexc("A9D6E4"),
    "lilacDeep": hexc("4B3A7A"), "lilacDark": hexc("6D55A8"), "lilac": hexc("9A7FD4"), "lilacLight": hexc("C9B4F2"),
})
GLOW.update({"winWarm", "fire", "crysCyan", "crysViolet", "crysWhite", "aurGreen", "aurCyan", "aurViolet", "star"})


def person(acc, x, y, z=0.0):
    """about 5 studs tall: scale figure"""
    box(acc, "cloak", (x, y, z + 0.55), (0.45, 0.3, 1.1))
    box(acc, "logEnd", (x, y, z + 1.38), (0.3, 0.26, 0.3))
    box(acc, "logDark", (x, y, z + 1.62), (0.36, 0.32, 0.12))


def peak(acc, rng, x, y, H, R, body="cliff", dark="cliffDark", cap="snow", segs=7, capf=0.42):
    """faceted mountain with a jagged snow cap (the cap shares the slope so it hugs the rock)"""
    rot = rng.uniform(0, math.tau)
    off = [rng.uniform(0.75, 1.2) for _ in range(segs)]
    tip = Vector((x + rng.uniform(-0.1, 0.1) * R, y + rng.uniform(-0.1, 0.1) * R, H))
    base = [Vector((x + math.cos(rot + k * math.tau / segs) * R * off[k], y + math.sin(rot + k * math.tau / segs) * R * off[k], -0.3))
            for k in range(segs)]
    cut = [b.lerp(tip, 1 - capf * rng.uniform(0.65, 1.3)) for b in base]
    for k in range(segs):
        j = (k + 1) % segs
        mid = cut[k].lerp(cut[j], 0.5).lerp(base[k].lerp(base[j], 0.5), 0.22)  # snow tongue running down
        # the rock stops where the tongue begins: two faces on one plane flicker in game (user 2026-12-07)
        for tri in ((base[k], base[j], mid), (base[j], cut[j], mid), (cut[k], base[k], mid)):
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(p) for p in tri])
            acc.add(body if k % 2 else dark, bm)
        for tri in ((cut[k], mid, tip), (mid, cut[j], tip)):
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(p) for p in tri])
            acc.add(cap if k % 2 else "snowShade", bm)


def drift(acc, x, y, r, h, col="snow"):
    bm = lathe(acc, col, [(r * 1.35, 0), (r, h * 0.55), (r * 0.5, h * 0.9), (0.0, h)], segs=12)
    bmesh.ops.translate(bm, vec=(x, y, 0), verts=bm.verts)
    acc.add(col, bm)


def icicles(acc, rng, x0, x1, y, z, n, lmin=0.25, lmax=1.1):
    for k in range(n):
        x = x0 + (x1 - x0) * (k + rng.uniform(0.2, 0.8)) / n
        tube(acc, rng.choice(("ice", "icePale")), [Vector((x, y, z)), Vector((x, y, z - rng.uniform(lmin, lmax)))],
             [rng.uniform(0.07, 0.15), 0.005], sides=5)


def crystal(acc, x, y, z, H, w, col, tilt=(0.0, 0.0)):
    base = Vector((x, y, z))
    d = Vector((tilt[0], tilt[1], 1.0)).normalized()
    tube(acc, col, [base - d * 0.3, base + d * H * 0.78, base + d * H], [w, w * 0.82, 0.01], sides=6)


# ---------------------------------------------------------------- plants: ALWAYS the Lush Stylized kit (lush_kit.py leaf cards),
# the user's chosen tree style - snow is only a recolour of the lit leaf cards. Floor scenery standard: x1 and x2 mixed,
# scaled trees get rotated leaf copies so they stay thick, lilac trees, snowy bushes / rocks, dry grass.
FROST = ("frostDeep", "frostDeep", "frostLeaf", "frostLight", "snow")
LILAC = ("lilacDeep", "lilacDeep", "lilacDark", "lilac", "lilacLight")
SNOWY_PINE = {"pineLight": "snow", "pine": "snowShade"}
SNOWY_LEAF = {"leafSun": "snow", "leafLight": "snowShade", "leaf": "frostLeaf", "leafDark": "frostDeep", "leafDeep": "frostDeep",
              "mossLight": "snow", "moss": "snowShade", "mossDark": "snowDeep"}
LEAF_KEYS = ("pine", "leaf", "frost", "lilac", "snow")


def place(acc, temp, x, y, s=1.0, rot=0.0, remap=None, thick=False):
    """move a prop built at the origin into the scene accumulator"""
    for col, (verts, faces) in temp.acc.items():
        out = (remap or {}).get(col, col)
        copies = [(0.0, 1.0)]
        if thick and col.startswith(LEAF_KEYS):
            copies += [(math.radians(50), 0.94), (math.radians(100), 0.88)]
        for a, k in copies:
            m = Matrix.Rotation(rot + a, 3, "Z")
            V, F = acc.acc.setdefault(out, ([], []))
            n = len(V)
            V.extend(m @ (v * s * k) + Vector((x, y, 0)) for v in verts)
            F.extend([n + idx for idx in f] for f in faces)
    temp.acc = {}


def keep(temp, prefixes):
    """drop the summer extras (grass blades, red mushrooms, ferns) that lush_kit adds to rocks / stumps"""
    temp.acc = {k: v for k, v in temp.acc.items() if k.startswith(prefixes)}


def snow_pine(acc, rng, x, y, scale=1.0):
    t = Acc("tp")
    pine(t, rng, H=rng.uniform(4.2, 4.8))
    place(acc, t, x, y, scale, rng.uniform(0, math.tau), SNOWY_PINE, thick=scale >= 1.5)
    drift(acc, x, y, 0.9 * scale, 0.3)


def frost_tree(acc, rng, x, y, scale=1.0, ramp=FROST):
    t = Acc("tf")
    broadleaf(t, rng, H=2.0, crown=1.5, ramp=ramp, leaves=80)
    place(acc, t, x, y, scale, rng.uniform(0, math.tau), thick=scale >= 1.5)
    drift(acc, x, y, 0.8 * scale, 0.28)


def undergrowth(acc, rng, spots):
    """snowy bushes, snow-capped rocks in many sizes and dry grass around the given points"""
    for x, y in spots:
        kind = rng.randrange(3)
        t = Acc("tu")
        if kind == 0:
            bush(t, rng, r=0.9, leaves=110)
            place(acc, t, x, y, rng.uniform(1.2, 1.8), rng.uniform(0, 6), SNOWY_LEAF, thick=True)
        elif kind == 1:
            lush_rock(t, rng, 0.8, moss=0.6)
            keep(t, ("stone", "moss"))
            place(acc, t, x, y, rng.uniform(0.6, 2.0), rng.uniform(0, 6), SNOWY_LEAF)
        dry_tuft(acc, rng, 14, 0.8, 0.3, 0.8)
        for k in range(2):
            t = Acc("tg")
            dry_tuft(t, rng, 8, 0.4, 0.25, 0.6)
            place(acc, t, x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8))


# ======================================================================= A  FROZEN KINGDOM
def tower(acc, rng, x, y, H, r, roof=True):
    for col, prof in (("castle", [(r * 1.18, 0), (r, 1.2), (r * 0.92, H)]),
                      ("castleDark", [(r * 1.08, H), (r * 1.12, H + 0.7), (r * 0.9, H + 0.7)])):
        bm = lathe(acc, col, prof, segs=8)
        bmesh.ops.translate(bm, vec=(x, y, 0), verts=bm.verts)
        acc.add(col, bm)
    for k in range(8):
        a = k * math.tau / 8
        box(acc, "castleLight", (x + math.cos(a) * r, y + math.sin(a) * r, H + 1.0), (0.5, 0.5, 0.6), rotz=a)
    if roof:
        for col, prof in (("roofBlue", [(r * 0.92, H + 0.7), (r * 0.5, H + 2.6), (0.0, H + 5.0)]),
                          ("snow", [(r * 0.55, H + 2.52), (r * 0.3, H + 3.6), (0.0, H + 5.08)])):
            bm = lathe(acc, col, prof, segs=8)
            bmesh.ops.translate(bm, vec=(x, y, 0), verts=bm.verts)
            acc.add(col, bm)
    else:  # broken top
        for k in range(6):
            a = rng.uniform(0, math.tau)
            box(acc, "castle", (x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7, H + 0.9 + rng.uniform(0, 1.0)), (0.7, 0.7, rng.uniform(0.8, 2.2)), rotz=a)
    for k in range(3):
        box(acc, "cliffDark", (x, y - r * 0.97, 2.4 + k * 2.2), (0.3, 0.16, 0.9))


def banner(acc, x, y, z, col="banner"):
    box(acc, "goldOld", (x, y, z), (1.6, 0.14, 0.14))
    box(acc, col, (x, y - 0.03, z - 1.5), (1.3, 0.07, 2.9))
    for sx in (-1, 1):
        box(acc, col, (x + sx * 0.38, y - 0.03, z - 3.25), (0.5, 0.07, 0.7), taper=0.2, roty=math.pi)
    box(acc, "goldOld", (x, y - 0.09, z - 1.3), (0.55, 0.06, 0.55), roty=math.pi / 4)


def scene_A(acc, rng):
    for x, y, H, R in ((-34, 78, 34, 22), (4, 96, 46, 30), (38, 74, 30, 20), (-58, 60, 24, 18), (60, 90, 36, 24)):
        peak(acc, rng, x, y, H, R)
    # stone road with snow banks
    for i in range(16):
        for sx in (-1, 0, 1):
            box(acc, rng.choice(("castle", "castleLight", "castleDark")), (sx * 1.7 + rng.uniform(-0.1, 0.1), -10 + i * 1.7, 0.05), (1.55, 1.55, 0.1), rotz=rng.uniform(-0.05, 0.05))
        for sx in (-1, 1):
            drift(acc, sx * rng.uniform(3.6, 4.6), -10 + i * 1.7, rng.uniform(0.7, 1.3), rng.uniform(0.35, 0.8))
    # gatehouse
    for sx in (-1, 1):
        tower(acc, rng, sx * 7.0, 20, 10.5, 2.6, roof=True)
        box(acc, "castle", (sx * 4.0, 20, 4.2), (2.4, 2.6, 8.4))
        banner(acc, sx * 7.0, 17.1, 8.6)
        # curtain wall, partly fallen
        for k in range(5):
            h = 6.0 - k * 0.5 - (2.2 if k == 3 and sx > 0 else 0)
            box(acc, "castleDark" if k % 2 else "castle", (sx * (10.4 + k * 2.4), 20.6, h / 2), (2.4, 1.8, h))
            box(acc, "snow", (sx * (10.4 + k * 2.4), 20.6, h + 0.15), (2.45, 1.9, 0.3))
            icicles(acc, rng, sx * (10.4 + k * 2.4) - 1.1, sx * (10.4 + k * 2.4) + 1.1, 19.65, h, 4)
    for i in range(24):  # solid wall above the arch opening
        x = -2.9 + (i + 0.5) * 5.8 / 24
        zb = 5.2 + 2.4 * math.sqrt(max(0.0, 1 - (x / 3.1) ** 2))
        box(acc, "castle", (x, 20, (zb + 8.3) / 2), (5.8 / 24 + 0.01, 2.4, 8.3 - zb))
    for k in range(15):  # arch stones
        t = math.pi * k / 14
        box(acc, "castleLight" if k % 2 else "snowDeep", (math.cos(t) * 3.0, 18.75, 5.2 + math.sin(t) * 2.4), (0.72, 0.4, 0.62), roty=-(math.pi / 2 - t))
    box(acc, "castle", (0, 20, 8.9), (10.8, 2.4, 1.6))
    box(acc, "snow", (0, 20, 9.85), (10.9, 2.5, 0.32))
    icicles(acc, rng, -5.2, 5.2, 18.75, 8.1, 20, 0.3, 1.5)
    crystal(acc, 0, 18.7, 9.3, 1.3, 0.4, "crysCyan")
    # inner keep beyond the gate
    box(acc, "castle", (0, 42, 7), (13, 9, 14), taper=0.92)
    for sx in (-1, 1):
        tower(acc, rng, sx * 7.4, 40, 15, 2.1, roof=sx < 0)
    for k in range(4):
        box(acc, "winWarm" if k == 1 else "cliffDark", (-3.9 + k * 2.6, 37.4, 9.0), (0.7, 0.3, 1.8))
    # frozen king statue holding a planted greatsword (left)
    x, y = -11.5, 7.0
    box(acc, "castleDark", (x, y, 0.7), (4.2, 4.2, 1.4))
    for sx in (-1, 1):
        box(acc, "castle", (x + sx * 0.75, y, 2.9), (1.0, 1.1, 3.0), taper=0.9)
    box(acc, "castleLight", (x, y, 5.7), (2.8, 1.6, 2.6), taper=1.25)
    box(acc, "banner", (x, y + 0.9, 4.4), (2.6, 0.2, 4.6), taper=0.7)
    for sx in (-1, 1):
        box(acc, "castle", (x + sx * 1.9, y - 0.4, 6.1), (0.9, 1.0, 2.0), roty=sx * 0.35)
        box(acc, "snow", (x + sx * 1.85, y, 7.2), (1.5, 1.7, 0.5))
    box(acc, "castleLight", (x, y, 7.75), (1.35, 1.2, 1.4))
    for k in range(5):
        box(acc, "goldOld", (x - 0.56 + k * 0.28, y - 0.55, 8.72 + (0.2 if k % 2 == 0 else 0)), (0.2, 0.16, 0.55 + (0.35 if k % 2 == 0 else 0)))
    box(acc, "icePale", (x, y - 1.5, 3.7), (0.55, 0.22, 4.4), taper=1.15)
    box(acc, "goldOld", (x, y - 1.5, 6.05), (1.9, 0.34, 0.34))
    box(acc, "castle", (x, y - 1.3, 6.6), (1.0, 0.8, 0.8))
    for k in range(7):
        a = rng.uniform(0, math.tau)
        crystal(acc, x + math.cos(a) * 2.3, y + math.sin(a) * 2.0, 0.2, rng.uniform(1.0, 3.2), rng.uniform(0.25, 0.55), rng.choice(("ice", "iceDeep", "icePale")), (math.cos(a) * 0.3, math.sin(a) * 0.3))
    # fallen column + lamp posts with blue flame + banner poles (right)
    for k in range(5):
        box(acc, "castleLight" if k % 2 else "castle", (9.5 + k * 1.15, 5.0 + k * 0.55, 0.75), (1.0, 1.5, 1.5), rotz=0.45 + rng.uniform(-0.08, 0.08))
    for i in range(3):
        for sx in (-1, 1):
            px, py = sx * 3.5, -3 + i * 7
            box(acc, "castleDark", (px, py, 1.1), (0.35, 0.35, 2.2))
            box(acc, "goldOld", (px, py, 2.3), (0.7, 0.7, 0.15))
            crystal(acc, px, py, 2.4, 0.6, 0.2, "crysCyan")
    for x2, y2 in ((10, -1), (14, 12)):
        box(acc, "logDark", (x2, y2, 2.4), (0.2, 0.2, 4.8))
        banner(acc, x2, y2 - 0.15, 4.6, "bannerRed")
    for _ in range(26):
        sx = rng.choice((-1, 1))
        drift(acc, sx * rng.uniform(6, 24), rng.uniform(-10, 17), rng.uniform(0.5, 2.0), rng.uniform(0.2, 0.9), rng.choice(("snow", "snow", "snowShade")))
    for x3, y3, k in ((-17, 2, 1), (-20, 12, 2), (-15, 16, 1), (-16, -7, 1), (18, 2, 2), (19, 15, 1), (16, -7, 1),
                      (-27, 6, 2), (26, 9, 2), (24, -3, 1), (-24, 17, 1), (23, 17, 2), (-30, 16, 1), (31, 17, 1)):
        snow_pine(acc, rng, x3, y3, k)
    for x3, y3, k, r in ((-8.5, -6, 1, LILAC), (14.5, -3, 1, FROST), (-18, 8, 1, LILAC), (19, 9, 2, LILAC)):
        frost_tree(acc, rng, x3, y3, k, r)
    undergrowth(acc, rng, [(-7, -9), (-12, -3), (-7, 14), (7, 13), (6.5, -8), (12, -8), (-20, -2), (21, 6), (15, 17), (-13, 13), (-14, -11), (17, -11)])
    person(acc, 1.0, -5.0)


# ======================================================================= B  ALPINE VILLAGE
def lodge(acc, rng, x, y, w, d, h):
    nlog = int(h / 0.42)
    for i in range(nlog):
        z = 0.22 + i * 0.42
        for sy in (-1, 1):
            tube(acc, "logMid" if i % 2 else "logDark", [Vector((x - w / 2 - 0.35, y + sy * d / 2, z)), Vector((x + w / 2 + 0.35, y + sy * d / 2, z))], [0.23, 0.23], sides=7)
        for sx in (-1, 1):
            tube(acc, "logDark" if i % 2 else "logMid", [Vector((x + sx * w / 2, y - d / 2 - 0.35, z)), Vector((x + sx * w / 2, y + d / 2 + 0.35, z))], [0.23, 0.23], sides=7)
    rise = d * 0.55
    for sx in (-1, 1):  # gables
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in ((x + sx * w / 2, y - d / 2, h), (x + sx * w / 2, y + d / 2, h), (x + sx * w / 2, y, h + rise))])
        acc.add("logMid", bm)
    for sy in (-1, 1):  # roof + thick snow
        for col, lift, over in (("logDark", 0.0, 0.8), ("snow", 0.42, 0.7)):
            bm = bmesh.new()
            a = Vector((x - w / 2 - over, y + sy * (d / 2 + 0.9), h - 0.35 + lift))
            b = Vector((x + w / 2 + over, y + sy * (d / 2 + 0.9), h - 0.35 + lift))
            c = Vector((x + w / 2 + over, y, h + rise + 0.15 + lift))
            e = Vector((x - w / 2 - over, y, h + rise + 0.15 + lift))
            f = bm.faces.new([bm.verts.new(p) for p in (a, b, c, e)])
            ext = bmesh.ops.extrude_face_region(bm, geom=[f])
            bmesh.ops.translate(bm, vec=(0, 0, 0.32), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            acc.add(col, bm)
    box(acc, "logDark", (x - w * 0.18, y - d / 2 - 0.26, 0.95), (1.0, 0.14, 1.9))
    for wx in (x + w * 0.2, x - w * 0.38):
        box(acc, "logEnd", (wx, y - d / 2 - 0.24, 1.35), (1.1, 0.12, 0.95))
        box(acc, "winWarm", (wx, y - d / 2 - 0.3, 1.35), (0.85, 0.08, 0.72))
        box(acc, "logDark", (wx, y - d / 2 - 0.35, 1.35), (0.09, 0.05, 0.75))
    box(acc, "cliff", (x + w * 0.3, y + d * 0.2, h + rise), (0.9, 0.9, 2.2))
    box(acc, "snow", (x + w * 0.3, y + d * 0.2, h + rise + 1.2), (1.05, 1.05, 0.25))
    # no modelled smoke: in game it read as floating rocks (Floor4Build adds particle smoke)
    icicles(acc, rng, x - w / 2 - 0.5, x + w / 2 + 0.5, y - d / 2 - 0.92, h - 0.3, 14, 0.15, 0.55)


def scene_B(acc, rng):
    for x, y, H, R in ((-30, 82, 40, 26), (14, 100, 50, 34), (46, 70, 32, 22), (-60, 56, 26, 20), (-2, 74, 24, 18)):
        peak(acc, rng, x, y, H, R)
    # ravine across the path: rock walls dropping to a frozen river, rope bridge over it
    box(acc, "lake", (0, 9, -5.4), (120, 6.2, 0.1))
    for sy, face in ((5.8, 1), (12.2, -1)):
        x = -44.0
        while x < 44:
            w = rng.uniform(1.4, 2.8)
            box(acc, rng.choice(("cliff", "cliffLight", "cliffDark")), (x + w / 2, sy - face * 0.25 + rng.uniform(-0.2, 0.2), -2.75),
                (w + 0.05, 0.9, 5.5), taper=1.0)
            if abs(x + w / 2) > 3.4:
                drift(acc, x + w / 2, sy - face * 0.5, rng.uniform(0.6, 1.0), rng.uniform(0.25, 0.6))
                icicles(acc, rng, x, x + w, sy + face * 0.25, -0.1, 3, 0.3, 1.2)
            x += w
    for i in range(13):
        y = 5.6 + i * 0.55
        z = 0.35 - math.sin(i / 12 * math.pi) * 0.35
        box(acc, "logMid" if i % 2 else "logEnd", (0, y, z), (3.2, 0.45, 0.14), rotz=rng.uniform(-0.05, 0.05))
    for sx in (-1, 1):
        pts = [Vector((sx * 1.7, 5.4 + i * 0.84, 1.5 - math.sin(i / 8 * math.pi) * 0.55)) for i in range(9)]
        tube(acc, "rope", pts, [0.06] * 9, sides=5)
        for p in pts[1:-1]:
            tube(acc, "rope", [p, Vector((p.x, p.y, p.z - 1.0))], [0.03, 0.03], sides=4)
        for py in (5.4, 12.1):
            box(acc, "logDark", (sx * 1.75, py, 0.9), (0.35, 0.35, 1.9))
    # lodges beyond the bridge
    lodge(acc, rng, -9.0, 22, 7.0, 4.6, 2.9)
    lodge(acc, rng, 10.5, 27, 5.8, 4.2, 2.5)
    # frozen lake + ice cracks (right front)
    bm = lathe(acc, "lake", [(0.0, 0.03), (7.5, 0.03), (7.5, 0.0), (0.0, 0.0)], segs=18)
    bmesh.ops.translate(bm, vec=(11.5, -1.0, 0.0), verts=bm.verts)
    acc.add("lake", bm)
    for _ in range(16):
        box(acc, "icePale", (11.5 + rng.uniform(-5, 5), -1 + rng.uniform(-4.5, 4.5), 0.05), (rng.uniform(0.8, 2.6), 0.06, 0.02), rotz=rng.uniform(0, 3.1))
    for k in range(20):
        a = k * math.tau / 20
        drift(acc, 11.5 + math.cos(a) * 7.8, -1 + math.sin(a) * 7.8, rng.uniform(0.6, 1.2), rng.uniform(0.2, 0.6))
    # campfire + log seats (left front)
    for k in range(8):
        a = k * math.tau / 8
        box(acc, "cliff", (-6 + math.cos(a) * 0.9, -0.5 + math.sin(a) * 0.9, 0.18), (0.45, 0.35, 0.36), rotz=a)
    for k in range(5):
        crystal(acc, -6 + rng.uniform(-0.3, 0.3), -0.5 + rng.uniform(-0.3, 0.3), 0.15, rng.uniform(0.6, 1.4), rng.uniform(0.15, 0.3), "fire" if k % 2 else "winWarm")
    for a in (0.3, 2.4, 4.4):
        c = Vector((-6 + math.cos(a) * 2.2, -0.5 + math.sin(a) * 2.2, 0.35))
        d = Vector((-math.sin(a), math.cos(a), 0))
        tube(acc, "logMid", [c - d * 0.9, c + d * 0.9], [0.35, 0.35], sides=8)
    # path, prayer-flag lines, cairns
    for i in range(14):
        box(acc, "snowDeep", (rng.uniform(-0.3, 0.3), -9 + i * 1.05, 0.02), (2.6, 1.15, 0.04), rotz=rng.uniform(-0.15, 0.15))
    for y0 in (2.5, 15.0):
        for sx in (-1, 1):
            box(acc, "logDark", (sx * 3.6, y0, 2.2), (0.25, 0.25, 4.4))
        for i in range(15):
            t = i / 14
            x = -3.6 + 7.2 * t
            z = 4.3 - math.sin(t * math.pi) * 0.8
            box(acc, ("flagR", "snow", "flagY", "flagG", "banner")[i % 5], (x, y0, z - 0.3), (0.36, 0.04, 0.5), roty=rng.uniform(-0.15, 0.15))
        tube(acc, "rope", [Vector((-3.6 + 7.2 * i / 8, y0, 4.3 - math.sin(i / 8 * math.pi) * 0.8)) for i in range(9)], [0.03] * 9, sides=4)
    for x, y, n in ((-3.8, -4, 4), (4.2, 16, 5)):
        z = 0.0
        for i in range(n):
            s = 1.0 - i * 0.16
            box(acc, "cliffLight" if i % 2 else "cliff", (x, y, z + s * 0.2), (s, s * 0.85, s * 0.4), rotz=rng.uniform(0, 1.5))
            z += s * 0.4
        drift(acc, x, y, 0.25, 0.1)
    # forest: lush pines x1 / x2 + frosted and lilac trees + undergrowth
    spots = [(-17, -3, 2), (-14, 8, 1), (-20, 15, 2), (-16, 28, 1), (-4, 32, 2), (3, 38, 1), (19, 16, 2), (17, 30, 1), (23, 4, 1),
             (-25, 3, 1), (-22, 36, 2), (25, 24, 2), (9, 40, 2), (-11, 40, 1), (-15, 18, 1), (16, 40, 1), (-28, 20, 2), (29, 36, 2),
             (-21, -10, 1), (22, -9, 2)]
    for x, y, k in spots:
        snow_pine(acc, rng, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), k)
    for x, y, k, r in ((-12.5, -7, 1, LILAC), (-17, 24, 2, FROST), (19, 31, 2, LILAC), (2.5, 29, 1, FROST), (-3, 20, 1, LILAC), (18, 14, 1, FROST)):
        frost_tree(acc, rng, x, y, k, r)
    undergrowth(acc, rng, [(-9, -8), (-11, 2), (-4, -10), (5, -10), (-9, 15), (4, 18), (14, 19), (-15, 21), (7, 33), (-8, 33), (17, 22), (-19, 3), (5, 14.5), (-4.5, 15)])
    for _ in range(18):
        drift(acc, rng.choice((-1, 1)) * rng.uniform(4, 20), rng.uniform(-10, 3), rng.uniform(0.4, 1.3), rng.uniform(0.15, 0.45), rng.choice(("snow", "snowShade")))
    person(acc, 0.9, -4.5)


# ======================================================================= C  AURORA GLACIER
def aurora(coll, name, colour, y, z, amp, phase, h):
    n = 120
    verts, faces, uvs = [], [], []
    for i in range(n + 1):
        t = i / n
        x = -95 + 190 * t
        zz = z + math.sin(t * 7 + phase) * amp + math.sin(t * 17 + phase) * amp * 0.25
        yy = y + math.cos(t * 9 + phase) * 7
        verts += [(x, yy, zz), (x + 4, yy, zz + h * (0.7 + 0.3 * math.sin(t * 31 + phase) ** 2))]
        if i:
            faces.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
            u0, u1 = (i - 1) / n, t
            uvs.append(((u0, 0), (u1, 0), (u1, 1), (u0, 1)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new(name="UVMap")
    for poly, quad in zip(me.polygons, uvs):
        for li, uv in zip(poly.loop_indices, quad):
            layer.data[li].uv = uv
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new = nt.nodes.new
    out, mix, tr, em = new("ShaderNodeOutputMaterial"), new("ShaderNodeMixShader"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeEmission")
    tc, sep, ramp = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeValToRGB")
    mapping, noise, mul = new("ShaderNodeMapping"), new("ShaderNodeTexNoise"), new("ShaderNodeMath")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0, 0, 0, 1)
    el[1].position, el[1].color = 1.0, (0, 0, 0, 1)
    e = ramp.color_ramp.elements.new(0.12)
    e.color = (1, 1, 1, 1)
    e = ramp.color_ramp.elements.new(0.45)
    e.color = (0.35, 0.35, 0.35, 1)
    mapping.inputs["Scale"].default_value = (60.0, 0.6, 1.0)
    noise.inputs["Scale"].default_value = 1.0
    mul.operation = "MULTIPLY"
    em.inputs["Color"].default_value = (*lin(hexc(colour)), 1)
    em.inputs["Strength"].default_value = 1.1
    L = nt.links.new
    L(tc.outputs["UV"], sep.inputs["Vector"])
    L(sep.outputs["Y"], ramp.inputs["Fac"])
    L(tc.outputs["UV"], mapping.inputs["Vector"])
    L(mapping.outputs["Vector"], noise.inputs["Vector"])
    L(ramp.outputs["Color"], mul.inputs[0])
    L(noise.outputs["Fac"], mul.inputs[1])
    L(mul.outputs["Value"], mix.inputs["Fac"])
    L(tr.outputs["BSDF"], mix.inputs[1])
    L(em.outputs["Emission"], mix.inputs[2])
    L(mix.outputs["Shader"], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    me.materials.append(m)
    coll.objects.link(bpy.data.objects.new(name, me))


def scene_C(acc, rng):
    for x, y, H, R in ((-44, 90, 28, 24), (6, 104, 22, 30), (50, 86, 32, 24), (-72, 64, 20, 18), (76, 66, 22, 18)):
        peak(acc, rng, x, y, H, R, body="nightRock", dark="cliffDark", cap="nightSnow")
    for _ in range(150):
        glow_orb(acc, "star", Vector((rng.uniform(-110, 110), 125, rng.uniform(18, 80))), rng.uniform(0.08, 0.22))
    # glacier path: cracked ice plates with glowing seams
    box(acc, "crysCyan", (0, 8, -0.02), (6.6, 38, 0.04))
    for i in range(20):
        for sx in (-1, 0, 1):
            box(acc, rng.choice(("ice", "iceDeep", "ice", "snowDeep")), (sx * 2.15 + rng.uniform(-0.05, 0.05), -10 + i * 1.9, 0.05),
                (rng.uniform(1.85, 2.05), rng.uniform(1.65, 1.8), 0.12), rotz=rng.uniform(-0.07, 0.07))
    # giant frozen beast: ribcage over the path + skull
    for i in range(5):
        y = 10 + i * 3.6
        R = 7.6 - abs(i - 1.5) * 0.7
        for sx in (-1, 1):
            pts = [Vector((sx * R * math.cos(t) * 1.0, y + t * 0.9, R * 1.25 * math.sin(t))) for t in [k / 8 * (math.pi * 0.46) for k in range(9)]]
            pts = [Vector((sx * 7.4 - sx * (R - abs(p.x)) * 1.0, p.y, p.z)) for p in pts]
            tube(acc, "boneIce", pts, [0.8 * (1 - k / 11) for k in range(9)], sides=6)
            crystal(acc, pts[0].x, pts[0].y, 0, rng.uniform(0.9, 1.8), 0.55, "iceDeep", (sx * 0.2, 0))
        tube(acc, "boneIceDark", [Vector((-1.0, y + 1.4, R * 1.2)), Vector((0, y + 1.9, R * 1.25 + 0.5)), Vector((1.0, y + 1.4, R * 1.2))], [0.4, 0.7, 0.4], sides=6)
    sx0, sy0 = -12.0, 6.0
    box(acc, "boneIce", (sx0, sy0, 2.4), (4.2, 5.0, 3.4), taper=0.7, rotz=0.5)
    box(acc, "boneIce", (sx0 + 1.6, sy0 - 3.1, 1.3), (2.4, 3.0, 1.6), taper=0.8, rotz=0.5)
    for sx in (-1, 1):
        eye = Vector((sx0 + 1.2 + sx * 1.0, sy0 - 2.2 - sx * 0.55, 2.8))
        glow_orb(acc, "cliffDark", eye, 0.55)
        glow_orb(acc, "crysCyan", eye + Vector((0.18, -0.4, 0)), 0.22)
        base = Vector((sx0 + 1.4 + sx * 1.5, sy0 - 3.0 - sx * 0.8, 1.2))
        out = Vector((sx * 0.88, -sx * 0.48, 0))
        tube(acc, "boneIceDark", [base, base + out * 1.6 + Vector((0.8, -1.6, -0.6)), base + out * 2.6 + Vector((1.5, -3.0, 0.8)), base + out * 2.2 + Vector((1.9, -3.4, 2.6))],
             [0.55, 0.48, 0.32, 0.04], sides=6)
    # giant crystal clusters
    for cx, cy, s in ((13, 9, 1.0), (-15, 24, 1.25), (16, 30, 1.5), (-4, 46, 1.7), (8.5, -3, 0.5), (-8, -4, 0.4)):
        for k in range(8):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(0.2, 2.6) * s if k else 0.0
            H = rng.uniform(2.5, 6.0) * s if k else 8.5 * s
            crystal(acc, cx + math.cos(a) * d, cy + math.sin(a) * d, 0, H, rng.uniform(0.35, 0.7) * s if k else 1.0 * s,
                    ("crysCyan", "ice", "crysViolet", "icePale", "iceDeep")[k % 5], (math.cos(a) * d * 0.12 / max(s, 0.3), math.sin(a) * d * 0.12 / max(s, 0.3)))
        drift(acc, cx, cy, 2.4 * s, 0.8 * s, "nightSnow")
    # floating ice shards
    for x, y, z, s in ((-9, 18, 9, 1.0), (10, 20, 11.5, 1.4), (4, 40, 15, 1.8), (-18, 40, 13, 1.6)):
        crystal(acc, x, y, z, 2.4 * s, 0.7 * s, "ice")
        crystal(acc, x, y, z, -1.6 * s, 0.7 * s, "iceDeep")
        for k in range(4):
            a = k * 1.6 + x
            crystal(acc, x + math.cos(a) * 1.6 * s, y + math.sin(a) * 1.0 * s, z + math.sin(a * 2) * 0.6, 0.7 * s, 0.18 * s, "crysCyan")
    for _ in range(34):
        drift(acc, rng.choice((-1, 1)) * rng.uniform(4.6, 26), rng.uniform(-10, 40), rng.uniform(0.5, 2.0), rng.uniform(0.2, 0.9), rng.choice(("nightSnow", "nightSnow", "snowDeep")))
    for x, y, k in ((-19, -2, 2), (-22, 12, 1), (-23, 30, 2), (19, 0, 1), (23, 18, 2), (24, 38, 1), (-14, 42, 2), (12, 44, 1), (-28, 6, 1), (27, 6, 2)):
        snow_pine(acc, rng, x, y, k)
    for x, y, k, r in ((-13, -8, 1, LILAC), (13, -7, 1, FROST), (-20, 21, 2, LILAC), (20, 28, 1, LILAC)):
        frost_tree(acc, rng, x, y, k, r)
    undergrowth(acc, rng, [(-7, -9), (7, -9), (-7, 12), (9, 15), (-10, 30), (10, 38), (-17, 5), (18, 9), (-6, 24), (12, 1)])
    person(acc, 0.8, -5.0)


# ======================================================================= render
def vignette(tag, builder, sky, ground, sun_rot, sun_col, sun_e, cam_loc, cam_tgt, lens=24, world=1.0):
    scn = bpy.data.scenes.get("FrostConcept" + tag) or bpy.data.scenes.new("FrostConcept" + tag)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(scn.collection.children):
        scn.collection.children.unlink(c)
    old = bpy.data.collections.get("FC_" + tag)
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new("FC_" + tag)
    scn.collection.children.link(coll)
    rng = random.Random(41 + ord(tag))
    random.seed(41 + ord(tag))
    acc = Acc("f" + tag)
    builder(acc, rng)
    tris = acc.finish(coll)
    if tag == "C":
        aurora(coll, "FC_AuroraGreen", "63F7B0", 92, 34, 5.0, 0.0, 22)
        aurora(coll, "FC_AuroraCyan", "4FD4FF", 100, 44, 6.0, 2.0, 20)
        aurora(coll, "FC_AuroraViolet", "A070FF", 108, 52, 5.0, 4.1, 20)
    for ob in list(coll.objects):
        if ob.type == "MESH":
            for p in ob.data.polygons:
                p.use_smooth = False
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    gm = bpy.data.materials.get("FC_Ground" + tag) or bpy.data.materials.new("FC_Ground" + tag)
    gm.use_nodes = True
    b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(hexc(ground)), 1)
    b.inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new("FC_Ground")
    me.from_pydata([(-130, -30, -1.0), (130, -30, -1.0), (130, 140, -1.0), (-130, 140, -1.0)], [], [(0, 1, 2, 3)])
    if tag != "B":  # B keeps a low floor under the ravine; the others stand on level snow
        me.transform(Matrix.Translation((0, 0, 0.99)))
    else:  # two snow shelves either side of the ravine
        me.transform(Matrix.Translation((0, 0, -5.0)))
        for y0, y1 in ((-30, 5.6), (12.4, 140)):
            sh = bpy.data.meshes.new("FC_Shelf")
            sh.from_pydata([(-130, y0, 0), (130, y0, 0), (130, y1, 0), (-130, y1, 0)], [], [(0, 1, 2, 3)])
            sh.materials.append(gm)
            scn.collection.objects.link(bpy.data.objects.new("FC_Shelf", sh))
    me.materials.append(gm)
    scn.collection.objects.link(bpy.data.objects.new("FC_Ground", me))
    sun = bpy.data.objects.new("FC_Sun", bpy.data.lights.new("FC_Sun", "SUN"))
    sun.data.energy = sun_e
    sun.data.color = sun_col
    sun.rotation_euler = sun_rot
    scn.collection.objects.link(sun)
    w = bpy.data.worlds.get("FC_World" + tag) or bpy.data.worlds.new("FC_World" + tag)
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin(hexc(sky)), 1)
    bg.inputs["Strength"].default_value = world
    scn.world = w
    cam = bpy.data.objects.new("FC_Cam", bpy.data.cameras.new("FC_Cam"))
    scn.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = cam_loc
    cam.rotation_euler = (Vector(cam_tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    scn.camera = cam
    scn.render.resolution_x, scn.render.resolution_y = 1500, 760
    scn.render.filepath = os.path.join(OUT, f"Concept_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[CONCEPT {tag}] tris {tris} -> {scn.render.filepath}")


for _tag in globals().get("FROST_TAGS", "ABC"):
    if _tag == "A":
        vignette("A", scene_A, "AEC6E4", "DCE8F8", (math.radians(58), 0, math.radians(35)), (1.0, 0.95, 0.9), 2.6,
                 (0, -23, 6.5), (0, 20, 7.0), world=0.75)
    elif _tag == "B":
        vignette("B", scene_B, "7FB4EA", "E4EEFC", (math.radians(66), 0, math.radians(-48)), (1.0, 0.85, 0.66), 2.9,
                 (0, -21, 12.5), (0, 17, 2.5), world=0.7)
    else:
        vignette("C", scene_C, "0E1436", "5F76B4", (math.radians(55), 0, math.radians(20)), (0.62, 0.74, 1.0), 1.7,
                 (0, -23, 5.0), (0, 26, 11.0), world=0.8)
