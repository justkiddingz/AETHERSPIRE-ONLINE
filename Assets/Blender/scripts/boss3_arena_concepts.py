"""
Aetherspire Online - Floor 3 boss arena CONCEPTS (user 2026-12-07: "colosseum mixed with desert, follow boss 2's proportions, 3 options side by side").
Same ratios as the Boss 2 arena (x1.5 version): 210 x 210 studs = 73.7 m square, open fight square half-side 25.5 m (invisible wall; every prop
lives in the 11.35 m border band outside it), gates 7.7 m (22 studs) in the middle of the S and N sides (S = in from the bridge, N = out to the Town),
Boss-1 ranges unchanged (wake 60 studs = 21.05 m, arena 69 studs = 24.2 m, drawn as rings). Units metres (x 2.85 -> studs).
  A  Grand Colosseum        : 3-storey arcade stadium, stepped seating, 4 round corner towers, triumphal gates, one ruined side
  B  Sun Temple Colosseum   : hypostyle colonnade halls, pylon gates, obelisks, 4 colossal seated kings in the corners
  C  Ruined Canyon Amphitheatre : striped sandstone canyon walls with carved seats, natural rock-arch gates, broken arcade on the rim, giant skull / ribs
Run inside Blender (any number of times; set ONLY = "A" / "B" / "C" before exec to build one):
  exec(open(r"<repo>/Assets/Blender/scripts/boss3_arena_concepts.py", encoding="utf-8").read())
Scene "Boss3Arena": collections Boss3_A / Boss3_B / Boss3_C (the props), Boss3_Preview (ground, rings, labels - not exported).
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
if not _ns.get("_B3_LIB"):
    _ns["DH_KIT_ONLY"] = True
    _ns["CAMP_KIT_ONLY"] = True
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), _ns)
    exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), _ns)
    _ns["_B3_LIB"] = True

PAL.update({
    "lime": hexc("E3D3AA"), "limeLight": hexc("F4EAD0"), "limeShade": hexc("C2AB7E"), "limeDeep": hexc("8F7850"),
    "gold": hexc("EDB93B"), "goldDeep": hexc("B8841F"), "turq": hexc("2FB5B0"), "lapis": hexc("2B4C9C"),
    "flame": hexc("FFB43A"), "glyph": hexc("FFB43A"), "socket": hexc("3A2E22"),
    "sand": hexc("DDB873"), "sandLight": hexc("EBCB8E"), "sandDark": hexc("C49A55"),
    "rockRed": hexc("B5603C"), "rockOrange": hexc("D68A4E"), "rockCream": hexc("E8CFA0"), "rockDark": hexc("8A4A30"),
    "bone": hexc("D9D2BC"), "boneDark": hexc("A8A08A"), "cloth": hexc("C2553A"), "clothDark": hexc("8E3A2A"),
    "dead": hexc("6F6757"), "pv_gold": hexc("FFD070"), "pv_red": hexc("FF5A5A"), "pv_blue": hexc("70C0FF"), "pv_green": hexc("7CFF8A"),
    "pv_player": hexc("E8E8E8"), "pv_text": hexc("FFFFFF"),
})
GLOW.update({"flame", "glyph", "pv_gold", "pv_red", "pv_blue", "pv_green"})

H = 36.85      # half side of the arena (73.7 m = 210 studs)
INNER = 25.5   # half side of the open fight square (invisible wall); props only outside
BAND = H - INNER  # 11.35 m border band
GHW = 3.85     # half width of the gates (7.7 m = 22 studs)
OFFS = {"A": -92.0, "B": 0.0, "C": 92.0}
NAMES = {"A": "A  Grand Colosseum", "B": "B  Sun Temple Colosseum", "C": "C  Ruined Canyon Amphitheatre"}
SIDE_YAW = {"N": 0, "S": 180, "E": -90, "W": 90}


# ------------------------------------------------------------------ helpers
def b3R(side):
    return rz(SIDE_YAW[side])


def b3pos(side, u, d):
    return b3R(side) @ Vector((u, INNER + d, 0))


def b3put(k, col, side, u, d, z, size, rotz=0.0, roty=0.0, bevel=0.0, jitter=0.0):
    """box on a side: u along the side, d = depth outward from the invisible wall, z = centre height; size = (along u, depth, height)"""
    p = b3pos(side, u, d)
    M = b3R(side) @ rz(rotz) @ Matrix.Rotation(math.radians(roty), 4, "Y")
    k.box(col, (p.x, p.y, z), size, M, bevel, jitter)


def b3pris(k, col, side, pts, u0, d, thick):
    """polygon in the (u, z) plane of a side, extruded `thick` along the depth, centred at depth d"""
    p = b3pos(side, u0, d)
    M = Matrix.Translation(Vector((p.x, p.y, 0))) @ b3R(side) @ basisM((1, 0, 0), (0, 0, 1), (0, 1, 0))
    k.prism(col, pts, thick, M)


def b3arc(hw, zs, n=8):
    return [(hw * math.cos(math.pi - math.pi * i / n), zs + hw * math.sin(math.pi - math.pi * i / n)) for i in range(1, n)]


def b3win_poly(hw, zb, hr):
    return [(-hw, zb), (-hw, zb + hr)] + b3arc(hw, zb + hr) + [(hw, zb + hr), (hw, zb)]


def b3win(k, side, u, d, zb, w, hr, frame="limeLight", fw=0.4, sock="socket", sgn=1):
    hw = w / 2
    b3pris(k, frame, side, b3win_poly(hw + fw, zb - 0.05, hr + 0.05), u, d, 0.2)
    b3pris(k, sock, side, b3win_poly(hw, zb, hr), u, d - 0.08 * sgn, 0.1)


def b3gate_wall(k, col, side, W, hw, zs, ztop, d, thick, z0=0.0):
    pts = [(-W, z0), (-hw, z0), (-hw, zs)] + b3arc(hw, zs) + [(hw, zs), (hw, z0), (W, z0), (W, ztop), (-W, ztop)]
    b3pris(k, col, side, pts, 0.0, d, thick)


def b3voussoirs(k, col, side, u, d, zs, r, depth, thick=0.65, n=9, bevel=0.03):
    for i in range(n):
        th = math.pi * (i + 0.5) / n
        rr = r + thick / 2
        tang = math.pi * rr / n * 1.03
        b3put(k, col, side, u + rr * math.cos(th), d, zs + rr * math.sin(th), (thick, depth, tang), roty=-math.degrees(th), bevel=bevel)


def b3column(k, side, u, d, h, r=0.9, broken=0.0, rng=None, lotus=False):
    p = b3pos(side, u, d)
    k.cyl("limeShade", (p.x, p.y, 0), r * 1.5, 0.45, segs=10, rot=0)
    top = h * (1 - broken)
    k.cyl("lime", (p.x, p.y, 0.45), r, top - 0.45, segs=10, r_top=r * 0.88, rot=0)
    for z in (top * 0.28, top * 0.62):
        if z < top - 0.3:
            k.cyl("limeShade", (p.x, p.y, z), r * 1.08, 0.2, segs=10, rot=0)
    if broken == 0:
        if lotus:  # papyrus bud capital
            k.cyl("limeLight", (p.x, p.y, h - 1.6), r * 0.85, 0.8, segs=10, r_top=r * 1.25, rot=0)
            k.gem("limeLight", (p.x, p.y, h - 0.6), (r * 1.55, r * 1.55, 1.1), segs=10, rings=4)
            k.ring("turq", (p.x, p.y, h * 0.8), r * 0.98, r * 0.86, 0.22, segs=10, rot=0)
        else:
            k.cyl("limeLight", (p.x, p.y, h - 1.1), r * 0.9, 0.8, segs=10, r_top=r * 1.55, rot=0)
            k.cyl("limeShade", (p.x, p.y, h - 0.32), r * 1.6, 0.32, segs=10, rot=0)
    else:
        rr = rng or random
        for j in range(4):
            a = j * math.tau / 4 + rr.uniform(0, 1)
            k.box("limeLight", (p.x + math.cos(a) * r * 0.45, p.y + math.sin(a) * r * 0.45, top + 0.3 + 0.25 * (j % 2)), (0.55, 0.5, 0.7 + 0.4 * (j % 3)), rz(math.degrees(a)), bevel=0.05, jitter=0.06)


def b3tower(k, x, y, r, h, rows, cols=("lime", "limeLight")):
    rh = h / rows
    for i in range(rows):
        rr = r * (1 - 0.08 * i / rows)
        k.cyl(cols[i % 2], (x, y, i * rh), rr, rh, segs=14, r_top=rr * 0.99, rot=0)
        k.ring("limeShade", (x, y, (i + 1) * rh - 0.3), rr * 1.05, rr * 0.55, 0.3, segs=14, rot=0)
    for i in range(1, rows):
        rr = r * (1 - 0.08 * (i + 0.5) / rows)
        for j in range(7):
            a = j * math.tau / 7 + i * 0.4
            k.box("socket", (x + math.cos(a) * rr, y + math.sin(a) * rr, i * rh + rh * 0.45), (0.2, 0.95, 1.9), rz(math.degrees(a)))
    rt = r * 0.92
    k.ring("limeShade", (x, y, h), rt * 1.12, rt * 0.78, 1.1, segs=14, rot=0)
    for j in range(14):
        a = j * math.tau / 14
        k.box("limeLight", (x + math.cos(a) * rt * 1.0, y + math.sin(a) * rt * 1.0, h + 1.55), (0.7, 0.8, 0.9), rz(math.degrees(a)), bevel=0.04)
    b3brazier(k, x, y, h, 1.6)


def b3brazier(k, x, y, z, s=1.0):
    k.cyl("limeDeep", (x, y, z), 0.28 * s, 0.9 * s, segs=6)
    k.cyl("goldDeep", (x, y, z + 0.9 * s), 0.5 * s, 0.45 * s, segs=8, r_top=0.85 * s)
    k.gem("flame", (x, y, z + 1.55 * s), (0.5 * s, 0.5 * s, 0.75 * s), segs=6, rings=4)


def b3banner(k, side, u, d, ztop, L, col="turq", w=1.7):
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, -L), (0, -L + 1.0), (-w / 2, -L)]
    b3pris(k, col, side, [(a, ztop + b) for a, b in pts], u, d, 0.08)
    b3put(k, "gold", side, u, d, ztop, (w + 0.4, 0.14, 0.14))
    b3put(k, "gold", side, u, d - 0.02, ztop - L * 0.45, (0.12, 0.1, L * 0.5))


def b3drift(k, x, y, rx, ry, hz, col="sand"):
    k.gem(col, (x, y, 0), (rx, ry, hz), segs=8, rings=4)


def b3disc(k, col, side, u, d, z, r, thick=0.4, n=18):
    pts = [(r * math.cos(i * math.tau / n), z + r * math.sin(i * math.tau / n)) for i in range(n)]
    b3pris(k, col, side, pts, u, d, thick)


def b3sections(a, b, maxw, gap=0.9):
    n = max(1, int(math.ceil((b - a) / maxw)))
    w = (b - a - gap * (n - 1)) / n
    return [(a + i * (w + gap), a + i * (w + gap) + w) for i in range(n)]


def b3seat_wedges(k, side, a, b, tiers, d0, td, th, cols, rng, skip=0.0, maxw=12.5):
    for (u0, u1) in b3sections(a, b, maxw):
        for i in range(tiers):
            if skip and rng.random() < skip * (i / tiers):
                continue
            h = th * (i + 1)
            b3put(k, cols[(i + int(u0)) % len(cols)], side, (u0 + u1) / 2, d0 + i * td + td / 2, h / 2, (u1 - u0, td, h), bevel=0.05, jitter=0.02)


def b3floor(k, style):
    """flat floor decals inside the open fight square (walkable, nothing to bump into)"""
    if style == "A":
        k.cyl("goldDeep", (0, 0, 0), 6.4, 0.05, segs=28)
        k.cyl("gold", (0, 0, 0.05), 5.7, 0.04, segs=28)
        k.cyl("lime", (0, 0, 0.09), 4.2, 0.03, segs=28)
        k.ring("turq", (0, 0, 0.05), 3.9, 3.6, 0.05, segs=28)
        for i in range(8):
            a = i * math.tau / 8
            k.box("glyph", (math.cos(a) * 9.2, math.sin(a) * 9.2, 0.04), (5.0, 0.35, 0.05), rz(math.degrees(a)))
        for i in range(32):
            a = i * math.tau / 32
            k.box("limeShade", (math.cos(a) * 19.5, math.sin(a) * 19.5, 0.03), (1.6, 0.5, 0.05), rz(math.degrees(a) + 90))
    elif style == "B":
        k.cyl("lapis", (0, 0, 0), 7.6, 0.05, segs=28)
        k.cyl("gold", (0, 0, 0.05), 6.2, 0.04, segs=28)
        k.cyl("limeLight", (0, 0, 0.09), 3.6, 0.03, segs=28)
        k.gem("glyph", (0, 0, 0.1), (1.6, 1.6, 0.05), segs=10, rings=3)
        for i in range(16):
            a = i * math.tau / 16
            k.box("gold" if i % 2 else "turq", (math.cos(a) * 11.4, math.sin(a) * 11.4, 0.04), (7.0 if i % 2 else 5.0, 0.4, 0.05), rz(math.degrees(a)))
        k.ring("limeShade", (0, 0, 0.0), 21.2, 20.7, 0.04, segs=48)
    else:
        rng = random.Random(5)
        for i in range(16):
            a = i * math.tau / 16 + rng.uniform(-0.1, 0.1)
            if rng.random() < 0.35:
                continue
            k.box("limeShade", (math.cos(a) * 15, math.sin(a) * 15, 0.03), (rng.uniform(2.5, 4.5), 0.6, 0.05), rz(math.degrees(a) + 90))
        for i in range(10):
            k.box("sandLight", (rng.uniform(-18, 18), rng.uniform(-18, 18), 0.02), (rng.uniform(3, 6), rng.uniform(2, 4), 0.04), rz(rng.uniform(0, 180)), bevel=0.02)
        k.cyl("limeShade", (0, 0, 0), 5.0, 0.05, segs=7)
        k.cyl("sandLight", (0, 0, 0.05), 3.8, 0.03, segs=7)
        k.gem("glyph", (0, 0, 0.08), (0.9, 0.9, 0.04), segs=8, rings=3)


# ------------------------------------------------------------------ A: Grand Colosseum
def build_A(k):
    rng = random.Random(101)
    WL = H - BAND                # wall half length between the corner towers
    for sx in (-1, 1):
        for sy in (-1, 1):
            b3tower(k, sx * (H - 5.7), sy * (H - 5.7), 5.5, 27.0, 6)
            for j in range(3):   # banner on each tower
                pass
    for side in "NSEW":
        gate = side in "NS"
        ruin = side == "E"
        lim = H - 11.4
        # ---- seating
        spans = [(-lim, -10.2), (10.2, lim)] if gate else [(-lim, lim)]
        for (a, b) in spans:
            b3seat_wedges(k, side, a + (0 if not gate else 0), b, 6, 0.4, 1.25, 0.85, ("lime", "limeLight", "lime", "limeShade"), rng, skip=0.45 if ruin else 0.0)
        # ---- arcade wall (3 storeys + attic), depth 8.2 -> 11.3
        bays = 11
        bw = 2 * lim / bays
        for i in range(bays):
            u = -lim + (i + 0.5) * bw
            if gate and abs(u) < 9.9:
                continue
            ht = 20.0
            if ruin and 3 <= i <= 8:
                ht = rng.uniform(10.5, 19.0)
            b3put(k, "lime", side, u, 9.75, ht / 2, (bw + 0.02, 3.1, ht), bevel=0.04, jitter=0.01)
            for zb in (6.5, 12.3):
                if zb + 3.9 < ht - 0.5:
                    b3win(k, side, u, 8.2, zb, 2.5, 2.4)
            if ht > 19.5:  # attic: cornice + parapet
                b3put(k, "limeShade", side, u, 8.7, 20.35, (bw + 0.1, 1.3, 0.7), bevel=0.05)
                b3put(k, "limeLight", side, u, 9.6, 21.1, (bw * 0.55, 0.9, 0.9), bevel=0.05)
            else:
                for j in range(2):
                    b3put(k, "limeLight", side, u + rng.uniform(-1, 1), 9.8, ht + 0.3, (rng.uniform(0.8, 1.6), 1.0, 0.7 + 0.5 * rng.random()), rotz=rng.uniform(-20, 20), bevel=0.05, jitter=0.05)
            if ht > 19.5 and i % 2 == 0:
                b3banner(k, side, u, 8.05, 19.4, 5.2, ("turq", "cloth", "lapis")[(i // 2) % 3])
        for i in range(bays + 1):  # pilasters + string courses
            u = -lim + i * bw
            if gate and abs(u) < 9.9:
                continue
            if ruin and 3 < i < 9:
                continue
            b3put(k, "limeLight", side, u, 8.0, 10.0, (0.7, 0.5, 20.0), bevel=0.05)
        for zc in (5.9, 11.7, 17.0):
            for (a, b) in spans:
                if not ruin:
                    b3put(k, "limeShade", side, (a + b) / 2, 8.05, zc, (b - a, 0.4, 0.32), bevel=0.03)
        # ---- gates (S = in from the bridge, N = out) with a deep arched passage
        if gate:
            b3gate_wall(k, "lime", side, 9.9, GHW, 9.0, 21.0, 8.0, 6.6)
            b3voussoirs(k, "limeLight", side, 0.0, 4.55, 9.0, GHW, 0.9, 0.7, 11)
            for s in (-1, 1):
                b3column(k, side, s * (GHW + 1.7), 4.2, 14.0, 0.95)
                b3put(k, "limeShade", side, s * (GHW + 1.7), 4.2, 14.4, (2.6, 2.6, 0.8), bevel=0.05)
                b3brazier(k, *(b3pos(side, s * 8.6, 6.0).xy), 21.0, 1.3)
            b3put(k, "turq", side, 0.0, 4.5, 16.2, (19.0, 0.12, 0.5))
            b3put(k, "gold", side, 0.0, 4.5, 17.2, (19.0, 0.12, 0.2))
            b3put(k, "glyph", side, 0.0, 4.46, 18.0, (7.0, 0.06, 0.12))
            b3disc(k, "gold", side, 0.0, 4.6, 19.3, 1.6)
            b3put(k, "limeShade", side, 0.0, 4.4, 21.2, (20.2, 1.4, 0.7), bevel=0.05)
        elif side == "W":
            b3disc(k, "gold", side, 0.0, 8.0, 15.0, 2.6)
            b3disc(k, "turq", side, 0.0, 7.9, 15.0, 1.7)
    # rubble + drifts on the ruined east side and the corners
    for i in range(12):
        b3put(k, "limeShade", "E", rng.uniform(-18, 18), rng.uniform(5, 11), 0.5, (rng.uniform(1.0, 2.4), rng.uniform(1.0, 2.0), rng.uniform(0.7, 1.4)), rotz=rng.uniform(0, 90), bevel=0.1, jitter=0.1)
    for (x, y, rx, ry, hz) in ((31, 12, 6, 4, 2.4), (-31, -14, 5, 5, 2.0), (22, 31, 6, 3.5, 2.2), (-6, -33.5, 5, 3, 1.4), (33, -3, 3, 7, 1.8)):
        b3drift(k, x, y, rx, ry, hz)
    b3floor(k, "A")


# ------------------------------------------------------------------ B: Sun Temple Colosseum
def b3king(k, cx, cy, yaw, s, sz=None, z0=0.0):
    """s = footprint scale, sz = vertical scale (default s), z0 = lift (pedestal height)"""
    sz = s if sz is None else sz
    R = rz(yaw)

    def kb(col, lc, size, rotz=0.0, bevel=0.06):
        p = Vector((cx, cy, 0)) + R @ Vector((lc[0] * s, lc[1] * s, 0))
        k.box(col, (p.x, p.y, z0 + lc[2] * sz), (size[0] * s, size[1] * s, size[2] * sz), R @ rz(rotz), bevel * s)

    kb("limeDeep", (0, 0, 0.5), (8.4, 8.4, 1.0))
    kb("limeShade", (0, 0, 1.3), (7.6, 7.6, 0.6))
    kb("limeShade", (0, 0.3, 3.2), (6.0, 6.2, 3.2))
    kb("limeLight", (0, 3.2, 8.2), (6.0, 1.6, 12.0))                    # throne back
    kb("lapis", (0, 2.38, 10.0), (4.4, 0.1, 0.5)); kb("gold", (0, 2.38, 11.0), (4.4, 0.1, 0.2)); kb("glyph", (0, 2.36, 12.4), (2.4, 0.06, 0.2))
    for sx in (-1, 1):
        kb("limeShade", (sx * 3.05, 0.0, 4.2), (0.8, 5.4, 2.6))         # throne arms
        kb("lime", (sx * 1.35, -1.5, 5.3), (2.2, 4.6, 1.8))             # thighs
        kb("lime", (sx * 1.35, -3.7, 3.7), (2.0, 1.8, 3.0))             # shins
        kb("limeLight", (sx * 1.35, -4.2, 2.35), (2.1, 2.8, 0.7))       # feet
        kb("gold", (sx * 1.35, -4.2, 2.8), (2.0, 2.0, 0.1))             # sandal strap
        kb("lime", (sx * 2.9, 0.6, 8.4), (1.3, 1.5, 4.4))               # upper arms
        kb("lime", (sx * 2.6, -1.0, 6.7), (1.3, 3.2, 1.3))              # forearms on knees
        kb("gold", (sx * 2.6, -1.2, 6.55), (1.4, 0.5, 0.3))             # bracelets
    kb("limeLight", (0, 0.4, 9.0), (4.6, 2.6, 5.6))                     # torso
    kb("gold", (0, -0.95, 10.5), (4.2, 0.5, 1.5)); kb("turq", (0, -1.0, 10.0), (3.6, 0.5, 0.4)); kb("lapis", (0, -1.0, 9.4), (3.0, 0.5, 0.3))  # collar
    kb("goldDeep", (0, -1.0, 7.0), (4.7, 3.2, 0.5))                     # belt
    kb("limeLight", (0, 0.3, 12.7), (2.4, 2.4, 2.6))                    # head
    kb("lapis", (0, 1.0, 13.3), (4.4, 2.0, 3.9))                        # nemes back
    for sx in (-1, 1):
        kb("lapis", (sx * 1.7, -0.7, 11.7), (1.0, 1.4, 3.3)); kb("gold", (sx * 1.7, -0.75, 12.0), (1.04, 1.45, 0.25))
        kb("lapis", (sx * 0.55, -1.0, 13.0), (0.55, 0.12, 0.28), bevel=0.02)  # eyes
    kb("gold", (0, -1.6, 10.9), (0.7, 0.5, 1.5))                        # beard
    kb("gold", (0, -1.0, 14.15), (4.5, 1.3, 0.4))                       # brow band
    kb("limeLight", (0, 0.5, 15.4), (1.6, 1.6, 2.2)); kb("gold", (0, 0.5, 16.8), (0.9, 0.9, 0.7))   # crown
    p = Vector((cx, cy, 0)) + R @ Vector((0, 2.2 * s, 0))
    pts = [(3.4 * s * math.cos(i * math.tau / 20), z0 + (15.2 * sz) + 3.4 * s * math.sin(i * math.tau / 20)) for i in range(20)]
    M = Matrix.Translation(Vector((p.x, p.y, 0))) @ R @ basisM((1, 0, 0), (0, 0, 1), (0, 1, 0))
    k.prism("gold", pts, 0.4 * s, M)                                    # sun halo behind the head


def build_B(k):
    rng = random.Random(202)
    for side in "NSEW":
        gate = side in "NS"
        lim = H - 11.6
        spans = [(-lim, -11.6), (11.6, lim)] if gate else [(-lim, lim)]
        for (a, b) in spans:
            L, uc = b - a, (a + b) / 2
            # (v2: the back temple wall is gone - the columns stand open so you see them from outside)
            # hypostyle hall: front colonnade (row A) + big back row (row B) + two roof slabs
            nA = max(1, int(L / 9.0))
            for i in range(nA + 1):
                u = a + i * L / nA
                b3column(k, side, u, 2.2, 15.6, 1.2, lotus=True)
            nB = max(1, int(L / 10.5))
            for i in range(nB + 1):
                u = a + i * L / nB
                b3column(k, side, u, 5.8, 19.0, 1.7, lotus=True)
            b3put(k, "limeShade", side, uc, 2.2, 16.3, (L + 1.2, 1.7, 1.4), bevel=0.05)
            b3put(k, "gold", side, uc, 1.3, 16.3, (L + 1.2, 0.08, 0.35))
            b3put(k, "lime", side, uc, 2.7, 17.5, (L + 1.4, 3.6, 0.85), bevel=0.05)
            b3put(k, "limeShade", side, uc, 5.8, 19.8, (L + 1.4, 1.9, 1.5), bevel=0.05)
            b3put(k, "lime", side, uc, 6.6, 20.8, (L + 1.4, 4.2, 0.85), bevel=0.05)
            b3put(k, "socket", side, uc, 5.0, 0.04, (L, 6.0, 0.06))   # dark floor of the hall
            for i in range(0, nA, 2):
                b3put(k, "turq", side, a + (i + 0.5) * L / nA, 1.25, 17.0, (L / nA * 0.6, 0.06, 0.3))
        # sun disc standing on the roof of the E / W halls
        if not gate:
            b3put(k, "limeShade", side, 0.0, 6.6, 21.7, (6.0, 1.4, 1.2), bevel=0.05)
            b3disc(k, "gold", side, 0.0, 6.6, 27.0, 4.7, 0.5)
            b3disc(k, "turq", side, 0.0, 6.45, 27.0, 3.4, 0.4)
            b3disc(k, "glyph", side, 0.0, 6.4, 27.0, 1.7, 0.3)
        else:
            # pylon gate: two tapered towers + lintel + sun disc + flagpoles
            for s in (-1, 1):
                PH = 37.0
                pts = [(3.85, 0), (10.85, 0), (10.2, PH), (4.5, PH)]
                pts = [(s * a_, z_) for a_, z_ in pts]
                b3pris(k, "lime", side, pts, 0.0, 7.2, 7.6)
                for zr in (8.5, 14.2, 19.9, 25.6, 31.3):
                    for dd, sg in ((3.35, 1), (11.05, -1)):   # arena face + outside (bridge) face
                        b3put(k, "glyph", side, s * 7.3, dd, zr, (3.6, 0.05, 0.14))
                        b3put(k, "turq", side, s * 7.3, dd + 0.02 * sg, zr + 0.45, (4.4, 0.05, 0.3))
                    eg_in = 3.85 + 0.65 * zr / PH - 0.03      # passage-facing side
                    eg_out = 10.85 - 0.65 * zr / PH + 0.03    # outer side
                    for eg in (eg_in, eg_out):
                        b3put(k, "glyph", side, s * eg, 7.2, zr, (0.05, 5.0, 0.14))
                        b3put(k, "turq", side, s * eg, 7.2, zr + 0.45, (0.05, 6.2, 0.3))
                for zr in (4.2, 31.2):                         # gold bands round the whole shaft
                    for dd in (3.37, 11.03):
                        b3put(k, "gold", side, s * 7.4, dd, zr, (6.9, 0.1, 0.22))
                    for eg in (3.85 + 0.65 * zr / PH - 0.02, 10.85 - 0.65 * zr / PH + 0.02):
                        b3put(k, "gold", side, s * eg, 7.2, zr, (0.1, 7.5, 0.22))
                for dd, sg in ((3.35, 1), (11.05, -1)):        # big sun disc low on each shaft, both faces
                    b3disc(k, "gold", side, s * 7.3, dd + 0.05 * sg, 17.5, 2.1, 0.12)
                    b3disc(k, "turq", side, s * 7.3, dd + 0.1 * sg, 17.5, 1.3, 0.1)
                b3put(k, "gold", side, s * 7.45, 7.2, PH + 0.3, (7.0, 8.2, 0.8), bevel=0.05)
                b3put(k, "limeShade", side, s * 7.45, 7.2, PH + 1.1, (6.0, 7.0, 0.9), bevel=0.05)
                p = b3pos(side, s * 7.45, 5.0)
                k.gem("flame", (p.x, p.y, PH + 3.0), (1.2, 1.2, 2.0), segs=6, rings=4)
                # flag pole
                pp = b3pos(side, s * 12.8, 3.0)
                k.cyl("limeDeep", (pp.x, pp.y, 0), 0.3, 24.0, segs=6)
                b3banner(k, side, s * 12.8, 3.0, 23.5, 9.5, "cloth" if s > 0 else "lapis", w=2.8)
                # obelisk
                op = b3pos(side, s * 16.3, 4.2)
                k.cyl("limeShade", (op.x, op.y, 0), 2.8, 1.1, segs=4, rot=math.pi / 4)
                k.cyl("lime", (op.x, op.y, 1.1), 1.9, 34.0, segs=4, r_top=1.1, rot=math.pi / 4)
                k.pyramid("gold", (op.x, op.y, 35.1), 1.0, 2.4)
                for f in range(4):
                    ang = f * math.pi / 2
                    for zr in (5.5, 11.0, 16.5, 22.0, 27.5, 32.0):
                        rr = 0.707 * (1.9 - 0.8 * (zr - 1.1) / 34.0) + 0.2
                        k.box("glyph", (op.x + math.cos(ang) * rr, op.y + math.sin(ang) * rr, zr), (0.06, 0.55, 0.9), rz(math.degrees(ang)))
            b3put(k, "lime", side, 0.0, 7.2, 30.0, (9.0, 7.6, 4.6), bevel=0.05)
            for dd, sg in ((3.38, 1), (11.02, -1)):   # both faces of the lintel
                b3put(k, "gold", side, 0.0, dd, 31.8, (9.0, 0.12, 0.4))
                b3put(k, "lapis", side, 0.0, dd, 28.7, (9.0, 0.12, 0.6))
                b3disc(k, "gold", side, 0.0, dd - 0.18 * sg, 30.0, 1.9)
            b3put(k, "glyph", side, 0.0, 7.2, 32.4, (9.2, 7.8, 0.12))
    # four colossal seated kings in the corners, facing the fight
    for sx in (-1, 1):
        for sy in (-1, 1):
            kx, ky = sx * (H - 5.7), sy * (H - 5.7)
            for (w_, z_, c_) in ((11.2, 1.5, "limeDeep"), (10.8, 4.5, "limeShade"), (10.4, 7.5, "lime")):   # stepped pedestal (fills the 11.35 m band)
                k.box(c_, (kx, ky, z_), (w_, w_, 3.0), None, 0.06)
            for z_ in (3.0, 6.0):
                k.box("gold", (kx, ky, z_), (11.3 if z_ < 4 else 10.9, 11.3 if z_ < 4 else 10.9, 0.2), None, 0.02)
            k.box("glyph", (kx, ky - 5.45, 4.5), (6.0, 0.06, 0.25), None, 0.01)   # glowing strip on the south face
            b3king(k, kx, ky, 0, 1.28, 1.28 * 1.2, 9.0)  # all kings face the S entrance (local -Y = south)
    for (x, y, rx, ry, hz) in ((0, 26.8, 5, 1.2, 0.6), (18, -27.5, 4, 1.1, 0.5)):
        b3drift(k, x, y, rx, ry, hz)
    b3floor(k, "B")


# ------------------------------------------------------------------ C: Ruined Canyon Amphitheatre
def build_C(k):
    rng = random.Random(303)
    bands = ["rockCream", "rockOrange", "rockRed", "rockOrange", "rockCream", "rockDark", "rockOrange", "rockCream", "rockRed", "rockOrange"]
    LH = 3.1
    for side in "NSEW":
        gate = side in "NS"
        lim = H if gate else INNER
        u = -lim
        while u < lim - 0.5:
            w = min(rng.uniform(4.0, 7.5), lim - u)
            uc = u + w / 2
            u += w
            if gate and abs(uc) < 9.4:
                continue
            nl = rng.randint(6, 10)
            if gate and abs(uc) < 14:
                nl = max(nl, 8)
            for j in range(nl):
                d_in = 0.9 + 0.5 * j + rng.uniform(0, 0.6)
                dep = (BAND - 0.05) - d_in
                hz = LH + rng.uniform(-0.15, 0.3)
                b3put(k, bands[j % len(bands)], side, uc, d_in + dep / 2, j * LH + hz / 2, (w + 0.15, dep, hz), rotz=rng.uniform(-1.5, 1.5), bevel=0.18, jitter=0.16)
        # carved seats at the foot (E / W) + blind arches (vomitoria) in the lower rock
        if not gate:
            for (a, b) in b3sections(-INNER + 3, INNER - 3, 11.0, 1.2):
                for i in range(5):
                    if rng.random() < 0.18 * (i + 1) / 2:
                        continue
                    h = 0.8 * (i + 1)
                    b3put(k, ("lime", "limeShade")[(i + int(a)) % 2], side, (a + b) / 2, 0.45 + i * 1.0 + 0.5, h / 2, (b - a, 1.0, h), bevel=0.05, jitter=0.04)
            for i in range(-2, 3):
                b3win(k, side, i * 9.5, 1.55, 2.0, 3.0, 2.2, frame="rockDark", fw=0.5)
        else:
            # natural rock arch gate: heavy spandrel + irregular voussoirs
            b3gate_wall(k, "rockOrange", side, 9.4, GHW, 8.8, 15.0, 7.4, 7.6)
            b3voussoirs(k, "rockCream", side, 0.0, 3.9, 8.8, GHW, 1.4, 1.1, 9, bevel=0.2)
            for s in (-1, 1):
                for j in range(3):
                    b3put(k, "rockRed", side, s * (GHW + 0.7 + rng.uniform(0, 0.4)), 4.2 + j * 1.8, 1.4 + j * 1.3, (1.5, 1.9, 2.6), rotz=rng.uniform(-8, 8), bevel=0.2, jitter=0.2)
                b3brazier(k, *(b3pos(side, s * 6.5, 4.5).xy), 0.0, 1.6)
            b3put(k, "bone", side, 0.0, 3.6, 12.6, (3.6, 0.6, 1.6), bevel=0.3)       # a bleached skull over the gate
            for e in (-1, 1):
                b3put(k, "socket", side, e * 0.9, 3.26, 12.7, (0.9, 0.15, 0.8), bevel=0.2)
                b3put(k, "bone", side, e * 2.4, 3.6, 13.2, (0.7, 0.7, 2.4), roty=e * 30, bevel=0.2)
    # broken colonnade standing in front of the cliffs + fallen drums
    for side in "NSEW":
        gate = side in "NS"
        us = [-21, -14, -7, 7, 14, 21] if gate else [-22, -15, -8, 0, 8, 15, 22]
        for u0 in us:
            if rng.random() < 0.2:
                continue
            h = rng.choice((6.0, 9.5, 13.0, 16.0, 11.0))
            b3column(k, side, u0 + rng.uniform(-0.6, 0.6), 3.6 + rng.uniform(-0.3, 0.8), h, 0.95, broken=0.0 if h > 12 and rng.random() < 0.4 else rng.uniform(0.0, 0.0) or 0.001, rng=rng)
        for i in range(3):
            p = b3pos(side, rng.uniform(-18, 18), rng.uniform(4.2, 8.5))
            a0 = rng.uniform(0, math.tau)
            seg3d(k, "lime", (p.x, p.y, 0.8), (p.x + math.cos(a0) * 2.4, p.y + math.sin(a0) * 2.4, 0.8), 1.7)
    # broken arcade crowning the canyon rim (north + south)
    for side in "NS":
        for (u0, d0) in ((-23, 7.0), (-9.5, 6.5), (11.0, 7.2), (24, 6.8)):
            zt = 29.0 if abs(u0) > 20 else 25.5
            for s in (0, 1):
                b3put(k, "limeLight", side, u0 + s * 4.2, d0, zt + 3.0, (1.2, 1.2, 6.0), bevel=0.06)
            b3voussoirs(k, "lime", side, u0 + 2.1, d0, zt + 4.6, 2.1 - 0.6, 1.2, 0.75, 7)
    # giant fallen colossus head (NW), giant skull (SE) and rib arches (west)
    hx, hy = -31.0, 30.5
    k.box("lime", (hx, hy, 3.4), (7.0, 8.6, 6.6), rz(35) @ Matrix.Rotation(math.radians(18), 4, "X"), 0.35, 0.12)
    k.box("lapis", (hx + 1.6, hy - 3.7, 5.0), (5.2, 2.0, 2.6), rz(35), 0.2)
    k.box("gold", (hx - 0.5, hy - 4.4, 3.4), (3.6, 0.6, 0.4), rz(35), 0.05)
    for e in (-1, 1):
        k.box("socket", (hx + e * 1.5 + 1.0, hy - 4.0, 4.1), (1.2, 0.5, 0.8), rz(35), 0.1)
    b3drift(k, hx, hy + 2.5, 8.5, 6.5, 3.2)
    sx0, sy0 = 29.5, -29.5
    k.box("bone", (sx0, sy0, 3.0), (7.8, 8.8, 5.6), rz(-25), 0.5, 0.15)
    k.box("boneDark", (sx0 + 1.2, sy0 + 5.3, 1.9), (5.2, 3.4, 3.0), rz(-25), 0.3)
    for e in (-1, 1):
        k.box("socket", (sx0 + e * 1.7 - 1.0, sy0 - 4.2, 3.8), (2.1, 0.6, 2.2), rz(-25), 0.2)
        seg3d(k, "bone", (sx0 + e * 3.4, sy0 - 0.8, 4.8), (sx0 + e * 5.0, sy0 - 1.5, 9.8), 1.1)
    b3drift(k, sx0, sy0 - 1.0, 9.0, 7.0, 3.4)
    for i in range(5):
        u0 = -13 + i * 6.5
        pts = []
        for j in range(9):
            t = j / 8.0
            dd = 10.6 - 9.2 * math.sin(t * math.pi * 0.5) * 0.9
            zz = 1.0 + 22.0 * math.sin(t * math.pi * 0.62)
            pts.append(b3pos("W", u0, dd) + Vector((0, 0, zz)))
        for j in range(8):
            seg3d(k, "bone" if (i + j) % 3 else "boneDark", pts[j], pts[j + 1], 1.3 - 0.11 * j)
        k.gem("bone", pts[-1], (0.5, 0.5, 0.7), segs=5, rings=3)
    for i in range(14):
        sp = b3pos("W", -16 + i * 2.4, 10.6)
        k.gem("boneDark" if i % 2 else "bone", (sp.x, sp.y, 0.7), (1.1, 1.0, 1.0), segs=6, rings=3)
    # sand-fall spilling over the east rim, drifts, tattered banners on poles, dead acacia
    for (x, y, rx, ry, hz) in ((33, 10, 7, 10, 7.5), (31.5, 24, 6, 7, 5.5), (-33, -10, 6, 8, 5.0), (0, -32.5, 8, 3.5, 3.5), (3, 33, 9, 3.2, 3.8)):
        b3drift(k, x, y, rx, ry, hz, "sand")
        b3drift(k, x - 1.2, y + 0.8, rx * 0.6, ry * 0.6, hz * 1.25, "sandLight")
    for (side, u0) in (("E", -16), ("E", 17), ("W", -22), ("N", -17), ("S", 18), ("S", -26)):
        pp = b3pos(side, u0, 4.5)
        k.cyl("dead", (pp.x, pp.y, 0), 0.22, 14.0, segs=6)
        b3banner(k, side, u0, 4.3, 13.6, 6.5, ("cloth", "clothDark")[int(abs(u0)) % 2], w=1.9)
    for (x, y, s) in ((-30.5, -17.0, 1.0), (31.5, -17.5, 1.2)):
        k.cyl("dead", (x, y, 0), 0.55 * s, 6.5 * s, segs=6, r_top=0.35 * s)
        for j in range(4):
            a = j * 1.6 + 0.3
            seg3d(k, "dead", (x, y, 5.2 * s), (x + math.cos(a) * 3.0 * s, y + math.sin(a) * 3.0 * s, 7.8 * s), 0.22 * s)
    b3floor(k, "C")


# ------------------------------------------------------------------ finish + preview
def b3finish(kk, collection, offx, limit=8000):
    out = []
    for col, bm in list(kk.acc.items()):
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        n = 1 if tris <= limit else int(math.ceil(tris / limit))
        parts = []
        if n == 1:
            parts = [bm]
        else:
            cells = max(2, n)
            for ci in range(cells):
                lo, hi = -H - 8 + ci * (2 * H + 16) / cells, -H - 8 + (ci + 1) * (2 * H + 16) / cells
                c = bm.copy()
                dead = [f for f in c.faces if not (lo <= f.calc_center_median().x < hi)]
                bmesh.ops.delete(c, geom=dead, context="FACES")
                if len(c.faces):
                    parts.append(c)
                else:
                    c.free()
            bm.free()
        for i, pbm in enumerate(parts):
            name = f"{kk.name}_{col}" + (f"_{i}" if len(parts) > 1 else "")
            me = bpy.data.meshes.new(name)
            pbm.to_mesh(me)
            pbm.free()
            ob = bpy.data.objects.new(name, me)
            collection.objects.link(ob)
            ob.data.materials.append(material(col))
            for pl in ob.data.polygons:
                pl.use_smooth = False
            ob.location.x = offx
            out.append(ob)
    kk.acc = {}
    return out


def b3line(kk, name, pts, col, t=0.06, z=0.03):
    for a, b in zip(pts, pts[1:]):
        seg3d(kk, col, (a[0], a[1], z), (b[0], b[1], z), t)


def b3preview(key):
    scn = bpy.data.scenes["Boss3Arena"]
    prev = bpy.data.collections.get("Boss3_Preview") or bpy.data.collections.new("Boss3_Preview")
    if prev.name not in scn.collection.children:
        scn.collection.children.link(prev)
    for ob in list(prev.objects):
        if ob.name.startswith("B3pv_" + key):
            bpy.data.objects.remove(ob, do_unlink=True)
    off = OFFS[key]
    gm = bpy.data.materials.get("B3_sand") or bpy.data.materials.new("B3_sand")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("D9B572")), 1)
    gm.diffuse_color = (*lin(hexc("D9B572")), 1)
    bpy.ops.mesh.primitive_plane_add(size=2 * H + 8, location=(off, 0, -0.03))
    g = bpy.context.active_object
    g.name = f"B3pv_{key}_Ground"
    g.data.materials.append(gm)
    for c in g.users_collection:
        c.objects.unlink(g)
    prev.objects.link(g)
    kk = Kit(f"B3pv_{key}_Lines")
    sq = lambda h_: [(-h_, -h_), (h_, -h_), (h_, h_), (-h_, h_), (-h_, -h_)]
    b3line(kk, "edge", sq(H), "pv_gold", 0.07)
    b3line(kk, "wall", sq(INNER), "pv_red", 0.1)
    b3line(kk, "arena", [(24.2 * math.cos(i * math.tau / 64), 24.2 * math.sin(i * math.tau / 64)) for i in range(65)], "pv_blue", 0.07)
    b3line(kk, "wake", [(21.05 * math.cos(i * math.tau / 64), 21.05 * math.sin(i * math.tau / 64)) for i in range(65)], "pv_green", 0.07)
    kk.box("pv_player", (0, -H + 4.0, 0.97), (0.5, 0.35, 1.93), None, 0.05)
    kk.box("pv_player", (0, -H - 4.0, 0.97), (0.5, 0.35, 1.93), None, 0.05)
    b3finish(kk, prev, off)
    # label
    bpy.ops.object.text_add(location=(off, -H - 10.5, 0.1), rotation=(math.radians(60), 0, 0))
    t = bpy.context.active_object
    t.name = f"B3pv_{key}_Label"
    t.data.body = NAMES[key]
    t.data.size = 5.0
    t.data.align_x = "CENTER"
    t.data.materials.append(material("pv_text"))
    for c in t.users_collection:
        c.objects.unlink(t)
    prev.objects.link(t)


scn = bpy.data.scenes.get("Boss3Arena") or bpy.data.scenes.new("Boss3Arena")
bpy.context.window.scene = scn
only = _ns.get("ONLY")
for key, fn in (("A", build_A), ("B", build_B), ("C", build_C)):
    if only and key != only:
        continue
    coll = reset_collection("Boss3_" + key)
    kit = Kit("B3" + key)
    random.seed(7)
    fn(kit)
    objs = b3finish(kit, coll, OFFS[key])
    b3preview(key)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    print(f"[BOSS3 {key}] {len(objs)} objects, {tris} tris")
if "Boss3_Sun" not in bpy.data.objects:
    sd = bpy.data.lights.new("Boss3_Sun", type="SUN")
    sd.energy = 3.2
    sd.color = (1.0, 0.93, 0.8)
    sun = bpy.data.objects.new("Boss3_Sun", sd)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    scn.collection.objects.link(sun)
w = bpy.data.worlds.get("B3_World") or bpy.data.worlds.new("B3_World")
scn.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*lin(hexc("EFCFA8")), 1)
