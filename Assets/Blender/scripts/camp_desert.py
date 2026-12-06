"""
Aetherspire Online - Floor 3 "Sunscar Dunes" nomad CARAVAN CAMP (safe zone, 2026-12-06).
Same camp rules as Floor 1/2 (campfire HP/MP regen, warp waystone, quest board, monsters never cross the fence, gates N / S),
but its own shape language (Sun Empire + Canyon Frontier palette, nothing re-coloured from the meadow / marsh camps):
  - packed-sand pad + sandstone flagstone paths to both gates (no deck, no grass)
  - campfire in a sandstone ring with a copper cooking pot, WOVEN RUGS + cushions around it instead of log seats
  - big striped PAVILION (open hip-roof canopy, rugs, low tea table) as the command shelter
  - 2 round BEDOUIN cone tents (striped panels, gold finial, pennant)
  - WAYSTONE: sandstone obelisk with a gold sun disc, floating aether crystal, rune ring
  - stone WELL with pulley, MARKET STALL with sloped awning + amphorae / baskets, weapon rack, quest board
  - fence = sandstone pillars + rope + hanging pennants, gate pillars with sun-disc crest and brass braziers
Origin = camp centre on the ground, gates at +/-Y (like camp_v2). Units metres (x 2.85 -> studs). Fence radius 10.5.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/camp_desert.py", encoding="utf-8").read())
Scene "CampDesert", collection "CampDesert" (+ "CampDesert_Preview" = sand ground + sun, not exported).
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["DH_KIT_ONLY"] = True
_ns["CAMP_KIT_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "inn_v2.py"), encoding="utf-8").read(), _ns)
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "camp_v2.py"), encoding="utf-8").read(), _ns)

random.seed(3103)
PAL.update({
    "dSand": hexc("EBD3A0"), "dSandLight": hexc("F6E7C0"), "dSandDark": hexc("C7A672"), "dSandDeep": hexc("A88650"),
    "dStone": hexc("E4D2AA"), "dStoneDark": hexc("BBA075"),
    "dClay": hexc("C97B45"), "dClayDark": hexc("9E5A32"), "dCopper": hexc("C2693A"),
    "dRed": hexc("C94A3A"), "dRedDark": hexc("9E3328"), "dTeal": hexc("2FA3A0"), "dIndigo": hexc("2F4C93"),
    "dCream": hexc("F4EBD2"), "dReed": hexc("C9A55F"), "dReedDark": hexc("9C7B3E"), "dWater": hexc("4FC3C8"),
    "dInterior": hexc("3A2A20"), "dBrass": hexc("DDA83C"), "rope": hexc("C2AD80"),
})
GLOW.update({"flame", "ember", "lampglow"})
COLL, PREVIEW = "CampDesert", "CampDesert_Preview"
R_FENCE = 10.5
GATE_HALF = 1.6
RUG_COLS = (("dRed", "dCream", "dIndigo"), ("dTeal", "dCream", "dRed"), ("dIndigo", "dBrass", "dCream"))


def M3(M):
    return M.to_3x3().to_4x4()


def yaw_to(x, y):
    """yaw (deg) so local -Y (front / door) faces the camp centre from (x, y)"""
    return math.degrees(math.atan2(-x, y))


def panel(k, col, p0, p1, p2, p3, ref, thick=0.07):
    """quad slab pushed away from ref"""
    p = [Vector(v) for v in (p0, p1, p2, p3)]
    n = (p[1] - p[0]).cross(p[3] - p[0])
    if n.length < 1e-6:
        n = (p[2] - p[0]).cross(p[3] - p[0])
    n.normalize()
    if n.dot(sum(p, Vector()) / 4 - Vector(ref)) < 0:
        n = -n
    k.hexa(col, p, n * thick)


def stripes_roof(k, topL, topR, botL, botR, n, cols, ref, valance=0.34, thick=0.07):
    """striped sloped cloth between a top edge and a bottom edge (+ scalloped hem)"""
    topL, topR, botL, botR = (Vector(v) for v in (topL, topR, botL, botR))
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        t0, t1 = topL.lerp(topR, u0), topL.lerp(topR, u1)
        b0, b1 = botL.lerp(botR, u0), botL.lerp(botR, u1)
        c = cols[i % len(cols)]
        panel(k, c, t0, t1, b1, b0, ref, thick)
        h = valance * (1.0 if i % 2 else 0.72)
        m = (b0 + b1) / 2
        panel(k, c, b0, b1, b1 - Vector((0, 0, h)) + (b0 - b1) * 0.18, b0 - Vector((0, 0, h)) + (b1 - b0) * 0.18, ref, thick)


def pole(k, x, y, h, w=0.14, col="wood"):
    k.box(col, (x, y, h / 2), (w, w, h), bevel=0.015)


def rug_round(k, x, y, r, cols):
    k.cyl(cols[0], (x, y, 0.0), r, 0.03, segs=16)
    k.cyl("dBrass", (x, y, 0.0), r * 0.9, 0.04, segs=16)
    k.cyl(cols[1], (x, y, 0.0), r * 0.84, 0.05, segs=16)
    k.cyl(cols[2], (x, y, 0.0), r * 0.62, 0.06, segs=16)
    k.cyl(cols[0], (x, y, 0.0), r * 0.36, 0.07, segs=12)
    k.cyl("dBrass", (x, y, 0.0), r * 0.14, 0.08, segs=8)
    for i in range(16):  # fringe
        a = i * math.tau / 16
        k.box("dCream", (x + math.cos(a) * (r + 0.07), y + math.sin(a) * (r + 0.07), 0.015), (0.04, 0.12, 0.02), rz(math.degrees(a)))


def rug_rect(k, x, y, w, d, yaw, cols):
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R = M3(M)
    k.box(cols[0], M @ Vector((0, 0, 0.02)), (w, d, 0.04), R)
    k.box("dBrass", M @ Vector((0, 0, 0.032)), (w * 0.93, d * 0.9, 0.04), R)
    k.box(cols[1], M @ Vector((0, 0, 0.04)), (w * 0.88, d * 0.82, 0.05), R)
    k.box(cols[2], M @ Vector((0, 0, 0.05)), (w * 0.66, d * 0.58, 0.05), R)
    k.box(cols[0], M @ Vector((0, 0, 0.06)), (w * 0.3, d * 0.28, 0.05), R)
    for s in (-1, 1):
        for j in range(7):
            k.box("dCream", M @ Vector((s * (w / 2 + 0.06), (j - 3) * d / 7.5, 0.015)), (0.1, 0.05, 0.02), R)


def cushion(k, x, y, col, yaw=0.0, s=1.0):
    k.gem(col, (x, y, 0.13 * s), (0.34 * s, 0.3 * s, 0.12 * s), segs=7, rings=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.gem("dBrass", (x + sx * 0.3 * s * math.cos(math.radians(yaw)), y + sy * 0.26 * s, 0.08 * s), (0.04, 0.04, 0.04), segs=4, rings=3)


# ------------------------------------------------------------------ ground
def pad(k):
    k.cyl("dSandDark", (0, 0, 0), 5.0, 0.05, segs=28)
    k.cyl("dSand", (0, 0, 0), 4.7, 0.07, segs=28)
    for i in range(36):  # rim blocks
        a = i * math.tau / 36
        k.box("dStone" if i % 2 else "dStoneDark", (math.cos(a) * 4.95, math.sin(a) * 4.95, 0.07), (0.5, 0.34, 0.14), rz(math.degrees(a)), bevel=0.03, jitter=0.02)
    for sy in (-1, 1):  # flagstone paths to both gates
        y = 5.2
        i = 0
        while y < R_FENCE - 0.3:
            w = 1.3 + 0.3 * math.sin(i * 1.7)
            k.box("dStone" if i % 2 else "dStoneDark", (0.18 * math.sin(i * 2.3), sy * y, 0.04), (w, 0.78, 0.08), rz(random.uniform(-6, 6)), bevel=0.03, jitter=0.02)
            y += 0.9
            i += 1


# ------------------------------------------------------------------ hearth
def hearth(k):
    for i in range(10):
        a = i * math.tau / 10
        k.box("dStone" if i % 3 else "dStoneDark", (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.16), (0.44, 0.38, 0.34), rz(math.degrees(a) + random.uniform(-10, 10)), bevel=0.06, jitter=0.04)
    k.cyl("dStoneDark", (0, 0, 0.0), 0.7, 0.08, segs=10)
    for i, yaw in enumerate((0, 60, 120)):
        t = Matrix.Translation(Vector((0, 0, 0.32))) @ rz(yaw) @ Matrix.Rotation(math.radians(22 if i % 2 else -22), 4, "Y")
        k.box("woodLight", (0, 0, 0), (1.2, 0.2, 0.2), t, bevel=0.03)
    k.gem("ember", (0, 0, 0.18), (0.45, 0.45, 0.14), segs=8, rings=3)
    k.gem("flame", (0, 0, 0.62), (0.26, 0.26, 0.48), segs=6, rings=4)
    for i in range(3):
        a = i * 2.1 + 0.5
        k.gem("ember", (math.cos(a) * 0.2, math.sin(a) * 0.2, 0.5), (0.15, 0.15, 0.32), segs=5, rings=4)
    # tripod + copper pot
    for i in range(3):
        a = i * math.tau / 3 + 0.4
        seg3d(k, "wood", (math.cos(a) * 0.95, math.sin(a) * 0.95, 0.0), (math.cos(a) * 0.08, math.sin(a) * 0.08, 1.45), 0.08)
    k.cyl("iron", (0, 0, 0.99), 0.03, 0.4, segs=4)
    k.gem("dCopper", (0, 0, 0.72), (0.34, 0.34, 0.28), segs=9, rings=5)
    k.ring("dBrass", (0, 0, 0.88), 0.3, 0.22, 0.06, segs=9)
    k.cyl("dBrass", (0, 0, 0.9), 0.22, 0.03, segs=9)


# ------------------------------------------------------------------ shelters
def pavilion(k, x, y, yaw):
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R = M3(M)
    W, D, E, H, Rg = 2.5, 2.1, 2.45, 3.7, 0.8      # half width, half depth, eave height, apex height, half ridge
    def P(a, b, c):
        return M @ Vector((a, b, c))
    ref = M @ Vector((0, 0, 1.6))
    A, B = (-Rg, 0, H), (Rg, 0, H)
    # front (-Y) and back (+Y) long sides
    stripes_roof(k, P(*A) - Vector((0, 0, 0)), P(*B), P(-W, -D, E), P(W, -D, E), 8, ("dRedDark", "dSandLight"), ref)
    stripes_roof(k, P(Rg, 0, H), P(-Rg, 0, H), P(W, D, E), P(-W, D, E), 8, ("dRedDark", "dSandLight"), ref)
    # hip ends (-X / +X): pseudo triangles
    stripes_roof(k, P(-Rg, 0.05, H), P(-Rg, -0.05, H), P(-W, D, E), P(-W, -D, E), 6, ("dRedDark", "dSandLight"), ref)
    stripes_roof(k, P(Rg, -0.05, H), P(Rg, 0.05, H), P(W, -D, E), P(W, D, E), 6, ("dRedDark", "dSandLight"), ref)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("wood", P(sx * (W - 0.1), sy * (D - 0.1), E / 2), (0.16, 0.16, E), R, bevel=0.02)
            k.box("dBrass", P(sx * (W - 0.1), sy * (D - 0.1), 0.15), (0.24, 0.24, 0.1), R)
    for sx in (-1, 1):
        k.box("wood", P(sx * Rg, 0, (H - 0.2) / 2), (0.14, 0.14, H - 0.2), R, bevel=0.02)
    k.box("wood", P(0, 0, H + 0.04), (2 * Rg + 0.5, 0.12, 0.1), R)
    k.gem("gold", P(-Rg - 0.28, 0, H + 0.1), (0.1, 0.1, 0.1), segs=6, rings=4)
    k.gem("gold", P(Rg + 0.28, 0, H + 0.1), (0.1, 0.1, 0.1), segs=6, rings=4)
    # hanging brass lamp
    k.box("rope", P(0, 0, E + 0.5), (0.03, 0.03, 0.7), R)
    k.cyl("dBrass", P(0, 0, E - 0.1), 0.14, 0.06, segs=6, r_top=0.2)
    k.gem("lampglow", P(0, 0, E - 0.22), (0.12, 0.12, 0.16), segs=6, rings=4)
    # floor: rugs, tea table, cushions
    rug_rect(k, x, y, 4.4, 3.4, yaw, RUG_COLS[0])
    tx, ty = P(0, 0.2, 0).x, P(0, 0.2, 0).y
    k.box("woodLight", P(0, 0.2, 0.32), (1.3, 0.8, 0.07), R, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("wood", P(sx * 0.55, 0.2 + sy * 0.3, 0.15), (0.08, 0.08, 0.3), R)
    k.cyl("dBrass", P(0.1, 0.2, 0.36), 0.26, 0.03, segs=10)
    k.cyl("dBrass", P(0.1, 0.2, 0.37), 0.04, 0.2, segs=6, r_top=0.07)
    for dx in (-0.45, 0.35):
        k.cyl("dCream", P(dx, 0.22, 0.36), 0.05, 0.09, segs=6, r_top=0.06)
    for i, (cx, cy, col) in enumerate(((-1.5, 0.1, "dTeal"), (-0.9, -0.95, "dRed"), (0.7, -1.0, "dIndigo"), (1.5, 0.35, "dTeal"), (0.0, 1.15, "dRed"))):
        q = P(cx, cy, 0)
        cushion(k, q.x, q.y, col, yaw, 1.15)
    return Vector((x, y, 3.0))


def bedouin_tent(k, x, y, rw, hw, htop, cols, trim, n=10):
    """round tent: striped cylinder wall + cone roof, doorway facing the camp centre"""
    door = math.atan2(-y, -x)
    ref = Vector((x, y, hw * 0.8))
    def Pp(a, r, z):
        return Vector((x + math.cos(a) * r, y + math.sin(a) * r, z))
    ro = rw + 0.34
    for i in range(n):
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n
        am = (a0 + a1) / 2
        d = abs(((am - door + math.pi) % math.tau) - math.pi)
        c = cols[i % 2]
        if d > math.pi / n * 1.05:
            panel(k, c, Pp(a0, rw, 0.02), Pp(a1, rw, 0.02), Pp(a1, rw, hw), Pp(a0, rw, hw), ref, 0.07)
        panel(k, c, Pp(a0, ro, hw - 0.02), Pp(a1, ro, hw - 0.02), Pp(a1, 0.14, htop), Pp(a0, 0.14, htop), ref, 0.08)
        # scalloped hem under the roof edge
        panel(k, trim, Pp(a0, ro, hw - 0.02), Pp(a1, ro, hw - 0.02), Pp(a1, ro, hw - (0.2 if i % 2 else 0.12)), Pp(a0, ro, hw - (0.12 if i % 2 else 0.2)), ref, 0.08)
    k.ring(trim, (x, y, 0.0), rw + 0.06, rw - 0.08, 0.1, segs=n, rot=0.0)
    # doorway: dark interior + two rolled flaps
    dd = Vector((math.cos(door), math.sin(door), 0))
    tdir = Vector((-dd.y, dd.x, 0))
    c0 = Vector((x, y, 0)) + dd * (rw - 0.03)
    k.box("dInterior", c0 + Vector((0, 0, 0.62)), (0.06, 1.0, 1.2), rz(math.degrees(door)))
    for s in (-1, 1):
        k.box(cols[1], c0 + tdir * s * 0.62 + dd * 0.12 + Vector((0, 0, 0.62)), (0.07, 0.4, 1.25), rz(math.degrees(door) + s * 22))
    k.box("dClayDark", c0 + dd * 0.5 + Vector((0, 0, 0.02)), (0.7, 0.9, 0.04), rz(math.degrees(door)))   # doormat
    # centre pole + finial + pennant
    k.cyl("wood", (x, y, htop - 0.1), 0.06, 0.55, segs=6, r_top=0.04)
    k.gem("gold", (x, y, htop + 0.5), (0.12, 0.12, 0.12), segs=6, rings=4)
    k.prism(trim, [(0, 0), (0, 0.32), (0.75, 0.16)], 0.02, basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (x + 0.04, y, htop + 0.12)))
    for i in range(n):  # guy ropes + pegs
        a = i * math.tau / n + math.pi / n
        seg3d(k, "rope", Pp(a, ro, hw - 0.02), Pp(a, ro + 1.0, 0.1), 0.03)
        k.box("woodLight", Pp(a, ro + 1.0, 0.12), (0.07, 0.07, 0.24))


# ------------------------------------------------------------------ waystone
def sun_disc(k, M, r, col="gold", rim="dTeal"):
    pts = [(math.cos(i * math.tau / 16) * r, math.sin(i * math.tau / 16) * r) for i in range(16)]
    k.prism(rim, pts, 0.07, M)
    pts2 = [(math.cos(i * math.tau / 16) * r * 0.82, math.sin(i * math.tau / 16) * r * 0.82) for i in range(16)]
    k.prism(col, pts2, 0.1, M)
    pts3 = [(math.cos(i * math.tau / 8) * r * 0.32, math.sin(i * math.tau / 8) * r * 0.32) for i in range(8)]
    k.prism("lampglow", pts3, 0.13, M)
    for i in range(8):
        a = i * math.tau / 8 + math.pi / 8
        k.prism(col, [(math.cos(a - 0.12) * r * 1.0, math.sin(a - 0.12) * r * 1.0), (math.cos(a) * r * 1.3, math.sin(a) * r * 1.3), (math.cos(a + 0.12) * r * 1.0, math.sin(a + 0.12) * r * 1.0)], 0.07, M)


def waystone_desert(k, x, y):
    for r, z0, h, col in ((1.6, 0.0, 0.22, "dStoneDark"), (1.25, 0.22, 0.18, "dStone")):
        k.cyl(col, (x, y, z0), r - 0.08, h, segs=8)
        for i in range(8):
            a = (i + 0.5) * math.pi / 4
            L = 2 * r * math.sin(math.pi / 8) * 0.97
            k.box("dStone" if col == "dStoneDark" else "dSandLight", (x + math.cos(a) * (r - 0.15), y + math.sin(a) * (r - 0.15), z0 + h / 2), (0.32, L, h + 0.03), rz(math.degrees(a)), bevel=0.04, jitter=0.02)
    k.ring("aetherRunes", (x, y, 0.41), 1.08, 0.97, 0.03, segs=16)
    z = 0.4
    for i, (s, h) in enumerate(((0.8, 0.7), (0.68, 0.7), (0.56, 0.7), (0.46, 0.55))):
        k.box("dSandLight" if i % 2 == 0 else "dStone", (x, y, z + h / 2), (s, s, h - 0.03), rz(0), bevel=0.05)
        z += h
        k.box("dBrass", (x, y, z - 0.03), (s * 1.06, s * 1.06, 0.06))
    k.pyramid("gold", (x, y, z), 0.26, 0.4)
    # sun disc on the front face (-Y) + glyph dashes down the side
    # tier 2 spans z 1.1-1.8, face at y-0.34: disc sits proud of the flat face, rays stay inside the tier
    sun_disc(k, basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), (x, y - 0.34 - 0.05, 1.45)), 0.24)
    k.gem("aetherCrystal", (x, y, z + 1.1), (0.3, 0.3, 0.62), segs=6, rings=4)
    for i in range(3):
        a = i * math.tau / 3
        k.gem("aetherShards", (x + math.cos(a) * 0.62, y + math.sin(a) * 0.62, z + 0.95 + 0.12 * i), (0.07, 0.07, 0.16), segs=4, rings=4)
    # blown sand drift against the base
    k.gem("dSand", (x + 1.0, y + 0.6, 0.05), (0.9, 0.55, 0.16), segs=7, rings=3)
    return Vector((x, y, z + 1.1))


# ------------------------------------------------------------------ props
def well(k, x, y):
    for i in range(8):
        a = i * math.tau / 8 + math.pi / 8
        k.box("dStone" if i % 2 else "dStoneDark", (x + math.cos(a) * 0.82, y + math.sin(a) * 0.82, 0.38), (0.5, 0.7, 0.76), rz(math.degrees(a) + 90 * 0 + 0), bevel=0.05, jitter=0.02)
    k.cyl("dWater", (x, y, 0.5), 0.62, 0.04, segs=10)
    for s in (-1, 1):
        k.box("wood", (x + s * 0.95, y, 1.0), (0.14, 0.14, 2.0), bevel=0.02)
    k.box("wood", (x, y, 2.0), (2.2, 0.14, 0.14))
    k.pyramid("dClayDark", (x, y, 2.04), 1.25, 0.3, b=0.55)
    k.gem("iron", (x, y, 1.78), (0.17, 0.05, 0.17), segs=8, rings=4)
    seg3d(k, "rope", (x, y, 1.78), (x, y, 0.85), 0.03)
    k.cyl("woodLight", (x, y, 0.62), 0.13, 0.2, segs=7, r_top=0.16)
    k.ring("iron", (x, y, 0.72), 0.17, 0.13, 0.04, segs=7)
    for i in range(3):  # water jars beside it
        amphora(k, x + 1.5 + i * 0.1, y - 0.5 + i * 0.5, 0.7 + 0.1 * (i % 2))


def amphora(k, x, y, s=1.0, band="dTeal"):
    k.gem("dClay", (x, y, 0.37 * s), (0.27 * s, 0.27 * s, 0.37 * s), segs=8, rings=5)
    k.ring(band, (x, y, 0.36 * s), 0.275 * s, 0.24 * s, 0.07 * s, segs=8)
    k.cyl("dClay", (x, y, 0.68 * s), 0.1 * s, 0.22 * s, segs=8, r_top=0.12 * s)
    k.ring("dClayDark", (x, y, 0.88 * s), 0.14 * s, 0.07 * s, 0.05 * s, segs=8)
    for sx in (-1, 1):
        k.box("dClayDark", (x + sx * 0.14 * s, y, 0.78 * s), (0.05 * s, 0.05 * s, 0.22 * s), rz(0))
    k.cyl("dClayDark", (x, y, 0.0), 0.12 * s, 0.05 * s, segs=8)


def basket(k, x, y, s=1.0, fruit=None):
    k.cyl("dReed", (x, y, 0), 0.26 * s, 0.34 * s, segs=9, r_top=0.32 * s)
    k.ring("dReedDark", (x, y, 0.12 * s), 0.3 * s, 0.26 * s, 0.04 * s, segs=9)
    k.ring("dReedDark", (x, y, 0.26 * s), 0.34 * s, 0.31 * s, 0.04 * s, segs=9)
    if fruit:
        for i in range(5):
            a = i * 1.3
            k.gem(fruit, (x + math.cos(a) * 0.14 * s, y + math.sin(a) * 0.14 * s, 0.38 * s), (0.1 * s, 0.1 * s, 0.1 * s), segs=5, rings=3)


def crate(k, x, y, z, s, yaw):
    k.box("woodLight", (x, y, z + s / 2), (s, s, s), rz(yaw), bevel=0.04)
    for sx in (-1, 1):
        k.box("wood", (x + sx * s * 0.42 * math.cos(math.radians(yaw)), y + sx * s * 0.42 * math.sin(math.radians(yaw)), z + s / 2), (0.08, s * 1.03, s * 1.03), rz(yaw))


def sack(k, x, y, col="dCream"):
    k.gem(col, (x, y, 0.28), (0.3, 0.26, 0.3), segs=7, rings=4)
    k.gem("dRed", (x, y, 0.5), (0.1, 0.09, 0.07), segs=5, rings=3)


def stall(k, x, y, yaw):
    """market stall; front (-Y) faces the camp"""
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R = M3(M)
    P = lambda a, b, c: M @ Vector((a, b, c))
    ref = P(0, 0, 1.4)
    for sx in (-1, 1):
        k.box("wood", P(sx * 1.55, 0.9, 1.4), (0.14, 0.14, 2.8), R, bevel=0.02)
        k.box("wood", P(sx * 1.55, -0.9, 1.05), (0.14, 0.14, 2.1), R, bevel=0.02)
    stripes_roof(k, P(-1.7, 1.0, 2.82), P(1.7, 1.0, 2.82), P(-1.7, -1.1, 2.18), P(1.7, -1.1, 2.18), 8, ("dTeal", "dCream"), ref, valance=0.3)
    k.box("woodLight", P(0, -0.55, 0.45), (2.9, 0.7, 0.9), R, bevel=0.03)
    k.box("wood", P(0, -0.55, 0.92), (3.0, 0.8, 0.07), R)
    k.box("dRedDark", P(0, -0.93, 0.78), (2.9, 0.04, 0.3), R)
    for i, dx in enumerate((-1.1, -0.5, 0.15, 0.85)):
        q = P(dx, -0.5, 0.96)
        if i % 2:
            basket(k, q.x, q.y + (0 if yaw == 0 else 0), 0.8, "dRed" if i == 1 else "flowerYellow")
            ll = q
        else:
            amphora(k, q.x, q.y, 0.55, "dIndigo")
    # back shelf with jars + hanging cloth bolts
    k.box("wood", P(0, 0.92, 1.45), (3.0, 0.12, 0.07), R)
    for i, dx in enumerate((-1.1, -0.4, 0.4, 1.1)):
        q = P(dx, 0.9, 1.48)
        amphora(k, q.x, q.y, 0.38, "dBrass")
    for i, c in enumerate(("dRed", "dTeal", "dIndigo")):
        k.cyl(c, P(-1.4 + i * 0.32, 0.55, 1.0), 0.08, 0.5, segs=6)
    k.box("dBrass", P(0.0, -1.08, 2.0), (0.9, 0.04, 0.3), R)    # shop sign


def weapon_rack(k, x, y):
    for s in (-1, 1):
        k.box("wood", (x + s * 0.0, y + s * 0.6, 0.6), (0.1, 0.1, 1.2))
    k.box("wood", (x, y, 1.1), (0.1, 1.4, 0.1))
    for i in range(3):
        k.box("iron", (x - 0.05, y - 0.4 + i * 0.4, 0.65), (0.05, 0.06, 1.0))
        k.box("gold", (x - 0.05, y - 0.4 + i * 0.4, 1.13), (0.05, 0.22, 0.05))


def lamp_post(k, x, y, h=2.3):
    k.box("wood", (x, y, h / 2), (0.14, 0.14, h), bevel=0.02)
    k.box("wood", (x + 0.24, y, h - 0.04), (0.55, 0.07, 0.07))
    k.box("rope", (x + 0.46, y, h - 0.2), (0.025, 0.025, 0.26))
    k.cyl("dBrass", (x + 0.46, y, h - 0.55), 0.11, 0.06, segs=6)
    k.cyl("dBrass", (x + 0.46, y, h - 0.28), 0.13, 0.02, segs=6, r_top=0.03)
    k.gem("lampglow", (x + 0.46, y, h - 0.4), (0.1, 0.1, 0.14), segs=6, rings=4)
    k.box("dStone", (x, y, 0.12), (0.42, 0.42, 0.24), bevel=0.04, jitter=0.02)


def pennant_pole(k, x, y, cols):
    k.box("wood", (x, y, 1.6), (0.12, 0.12, 3.2))
    k.gem("gold", (x, y, 3.28), (0.1, 0.1, 0.12), segs=6, rings=4)
    for i, c in enumerate(cols):
        k.prism(c, [(0, 0), (0.9, 0.22), (0, 0.44)], 0.03, basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (x + 0.07, y, 3.0 - i * 0.55)))
    k.box("dStone", (x, y, 0.15), (0.5, 0.5, 0.3), bevel=0.04, jitter=0.02)


def brazier(k, x, y):
    k.box("dStone", (x, y, 0.15), (0.6, 0.6, 0.3), bevel=0.04)
    k.cyl("dStoneDark", (x, y, 0.3), 0.18, 0.55, segs=6, r_top=0.14)
    k.cyl("dBrass", (x, y, 0.82), 0.14, 0.12, segs=8, r_top=0.34)
    k.gem("ember", (x, y, 0.98), (0.24, 0.24, 0.1), segs=7, rings=3)
    k.gem("flame", (x, y, 1.15), (0.14, 0.14, 0.28), segs=6, rings=4)


# ------------------------------------------------------------------ fence
def fence(k):
    n = 26
    posts = []
    for i in range(n):
        a = i * math.tau / n + math.pi / n * 0.0
        x, y = math.cos(a) * R_FENCE, math.sin(a) * R_FENCE
        if abs(x) < GATE_HALF + 0.9:
            continue
        h = 1.45 + random.uniform(-0.12, 0.2)
        k.box("dStone" if i % 3 else "dStoneDark", (x, y, h / 2), (0.46, 0.46, h), rz(math.degrees(a)), bevel=0.05, jitter=0.02)
        k.box("dSandLight", (x, y, h + 0.04), (0.56, 0.56, 0.1), rz(math.degrees(a)), bevel=0.02)
        k.pyramid("dClay", (x, y, h + 0.09), 0.2, 0.22)
        k.box("dTeal" if i % 2 else "dRed", (x, y, h * 0.55), (0.5, 0.5, 0.08), rz(math.degrees(a)))
        posts.append((i, a, x, y, h))
    for (i, a, x, y, h), (j, a2, x2, y2, h2) in zip(posts, posts[1:] + posts[:1]):
        if abs(j - i) not in (1, n - 1):
            continue
        for z, col in ((h * 0.85, "rope"), (h * 0.35, "rope")):
            seg3d(k, col, (x, y, z), (x2, y2, z), 0.04)
        mid = Vector(((x + x2) / 2, (y + y2) / 2, h * 0.85))
        dirv = Vector((x2 - x, y2 - y, 0)).normalized()
        c = ("dRed", "dTeal", "dBrass")[i % 3]
        k.prism(c, [(-0.28, 0), (0.28, 0), (0.0, -0.5)], 0.02, basisM(dirv, Vector((0, 0, 1)), dirv.cross(Vector((0, 0, 1))), mid))
    # gate pillars: sandstone shaft, gold band, sun-disc crest, brazier beside each, hanging banner between
    for sy in (-1, 1):
        for sx in (-1, 1):
            px, py = sx * (GATE_HALF + 0.3), sy * R_FENCE
            k.box("dStoneDark", (px, py, 0.18), (0.95, 0.95, 0.36), bevel=0.04)
            k.box("dStone", (px, py, 1.6), (0.7, 0.7, 2.6), bevel=0.04)
            for z in (0.95, 2.75):
                k.box("dBrass", (px, py, z), (0.76, 0.76, 0.1))
            k.box("dTeal", (px, py, 2.55), (0.74, 0.74, 0.1))
            k.box("dStone", (px, py, 3.0), (0.82, 0.82, 0.22), bevel=0.04)
            k.pyramid("gold", (px, py, 3.11), 0.3, 0.42)
            sun_disc(k, basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -sy, 0)), (px, py - sy * 0.37, 1.85)), 0.22)
            brazier(k, sx * (GATE_HALF + 1.3), sy * (R_FENCE - 0.9))
        # banner hanging between the pillars
        bx = 0.0
        k.box("rope", (bx, sy * R_FENCE, 2.95), (2 * GATE_HALF + 0.3, 0.05, 0.05))
        for t in (-1.0, -0.33, 0.33, 1.0):
            k.box("dRed" if int((t + 1) * 1.5) % 2 == 0 else "dTeal", (t, sy * R_FENCE, 2.55), (0.5, 0.04, 0.8))
            k.box("dBrass", (t, sy * R_FENCE, 2.12), (0.5, 0.05, 0.05))
    for sx in (-1, 1):
        pennant_pole(k, sx * (GATE_HALF + 3.0), -R_FENCE - 0.3, ("dRed", "dTeal", "dBrass"))


# ------------------------------------------------------------------ build
def build_camp():
    k = Kit("Camp")
    k.anchors = {}
    pad(k)
    hearth(k)
    seat_pts = []
    for i, ang in enumerate((40, 140, 230, 320)):
        a = math.radians(ang)
        x, y = math.cos(a) * 2.9, math.sin(a) * 2.9
        rug_round(k, x, y, 0.95, RUG_COLS[i % 3])
        cx, cy = x + math.cos(a) * 0.2, y + math.sin(a) * 0.2
        cushion(k, cx, cy, ("dTeal", "dRed", "dIndigo", "dBrass")[i], ang, 1.3)
        seat_pts.append((cx, cy, 0.3))
    # shelters (door side faces the fire)
    pavilion(k, -5.4, 4.6, yaw_to(-5.4, 4.6))
    bedouin_tent(k, 6.1, 3.5, 1.9, 1.5, 3.3, ("dSandLight", "dClay"), "dRedDark")
    bedouin_tent(k, 6.3, -3.4, 1.6, 1.3, 2.8, ("dSandLight", "dIndigo"), "dTeal")
    crystal = waystone_desert(k, -6.2, -3.4)
    quest_board(k, -1.9, -7.2, -10)
    well(k, 2.6, -7.4)
    stall(k, 3.0, 8.0, 0)
    for (x, y, s, band) in ((6.2, 6.3, 0.9, "dTeal"), (6.7, 6.9, 1.1, "dRed"), (5.7, 7.0, 0.7, "dIndigo")):
        amphora(k, x, y, s, band)
    crate(k, -3.2, 8.3, 0, 0.8, 12)
    crate(k, -2.4, 8.5, 0, 0.65, -18)
    crate(k, -2.9, 8.35, 0.8, 0.55, 30)
    sack(k, -4.0, 8.6)
    sack(k, -1.7, 8.2, "dReed")
    basket(k, -5.0, 8.0, 1.0, "dRed")
    weapon_rack(k, 8.7, 0.3)
    for ang in (15, 100, 200, 280):
        a = math.radians(ang)
        lamp_post(k, math.cos(a) * 5.3, math.sin(a) * 5.3, 2.3)
    fence(k)
    k.anchors.update({"Campfire": [0, 0, 0.6], "Waystone": list(crystal)})
    for i, p in enumerate(seat_pts):
        k.anchors["Seat%d" % (i + 1)] = list(p)
    return k


if not globals().get("CAMP_DESERT_KIT_ONLY"):
    scn = bpy.data.scenes.get("CampDesert") or bpy.data.scenes.new("CampDesert")
    bpy.context.window.scene = scn
    coll = reset_collection(COLL)
    k = build_camp()
    objs = k.finish()
    prev = reset_collection(PREVIEW)
    gm = bpy.data.materials.get("CD_sand") or bpy.data.materials.new("CD_sand")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("E9C17A")), 1)
    gm.diffuse_color = (*lin(hexc("E9C17A")), 1)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.02))
    g = bpy.context.active_object
    g.name = "CampDesert_Ground"
    g.data.materials.append(gm)
    for c in g.users_collection:
        c.objects.unlink(g)
    prev.objects.link(g)
    sd = bpy.data.lights.new("CampDesert_Sun", type="SUN")
    sd.energy = 3.8
    sd.color = (1.0, 0.87, 0.68)
    sun = bpy.data.objects.new("CampDesert_Sun", sd)
    sun.rotation_euler = (math.radians(55), math.radians(8), math.radians(-38))
    prev.objects.link(sun)
    w = bpy.data.worlds.get("CD_World") or bpy.data.worlds.new("CD_World")
    w.use_nodes = True
    bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bgn.inputs["Color"].default_value = (*lin(hexc("EFCFA8")), 1)
    bgn.inputs["Strength"].default_value = 0.9
    scn.world = w
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    report("CAMP_DESERT", objs)
    print("anchors", {kk: [round(v, 2) for v in vv] for kk, vv in k.anchors.items()})
