"""
Aetherspire Online - Floor 1 adventurers' camp (safe zone in Sunlit Meadow). Same chunky kit + palette as inn_v2.py.
  - Campfire (stone ring, crossed logs, glowing embers) with 3 log seats  -> in game: HP/MP regen aura
  - Command tent (blue, banner) + 2 small tents (cream / teal)
  - Waystone: warp obelisk with floating aether crystal + rune ring (spinning pieces = separate colour keys)
  - Quest board, supply crates / barrels / sacks, weapon rack
  - Low wooden palisade ring (marks the safe zone; monsters never cross it) with gates N and S, torches + banners
Origin = camp centre on the ground; path runs along Y (south gate at -Y toward the village bridge).
Run inside Blender -> collection "CampV2" (+ "CampV2_Preview").
"""
import bpy, math, random
from mathutils import Vector, Matrix

DH_KIT_ONLY = True
exec(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\inn_v2.py", encoding="utf-8").read(), globals())

random.seed(17)
PAL.update({
    "roofBlue": hexc("4F63A8"), "roofBlueDark": hexc("3F4F8E"),
    "clothTeal": hexc("3FA7B5"), "clothCream": hexc("F4ECD8"), "clothRed": hexc("D9463E"), "paper": hexc("F5ECD0"),
    "ember": hexc("FF7A2E"), "flame": hexc("FFC24A"),
    "aetherCrystal": hexc("73E5FF"), "aetherShards": hexc("9BEEFF"), "aetherRunes": hexc("73E5FF"),
})
GLOW.update({"ember", "flame", "aetherCrystal", "aetherShards", "aetherRunes"})
COLL, PREVIEW = "CampV2", "CampV2_Preview"
R_FENCE = 10.5      # palisade radius (m) = 29.9 studs (was 9.0, user 2026-12-05: a bit bigger)
WALL_K = 1.5        # palisade height factor (user 2026-12-05: taller wall)
GATE_HALF = 1.6     # half width of the N / S openings (m)


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def log(k, c, length, r, yaw_deg, col="woodLight"):
    """Horizontal log along local X rotated by yaw, with darker end caps."""
    t = bmesh.new()
    segs = 7
    rings = []
    for x in (-length / 2, length / 2):
        rings.append([t.verts.new((x, r * math.cos(i * 2 * math.pi / segs), r * math.sin(i * 2 * math.pi / segs))) for i in range(segs)])
    a, b = rings
    for i in range(segs):
        t.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    t.faces.new(list(reversed(a)))
    t.faces.new(b)
    k.merge(col, t, Matrix.Translation(Vector(c)) @ rz(yaw_deg))
    for s in (-1, 1):
        d = Vector((math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg)), 0)) * (length / 2 + 0.01) * s
        k.box("wood", Vector(c) + d, (0.04, r * 1.6, r * 1.6), rz(yaw_deg), bevel=0.0)


def campfire(k):
    for i in range(10):
        a = i * 2 * math.pi / 10
        k.box("stone" if i % 3 else "stoneDark", (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.16), (0.42, 0.36, 0.32), rz(math.degrees(a) + random.uniform(-10, 10)), bevel=0.06, jitter=0.04)
    k.cyl("stoneDark", (0, 0, 0), 0.7, 0.06, segs=10)
    for i, yaw in enumerate((0, 60, 120)):
        t = Matrix.Translation(Vector((0, 0, 0.32))) @ rz(yaw) @ Matrix.Rotation(math.radians(22 if i % 2 else -22), 4, "Y")
        k.box("woodLight", (0, 0, 0), (1.25, 0.2, 0.2), t, bevel=0.03)
    k.gem("ember", (0, 0, 0.18), (0.45, 0.45, 0.14), segs=8, rings=3)
    k.gem("flame", (0, 0, 0.62), (0.26, 0.26, 0.48), segs=6, rings=4)
    for i in range(3):
        a = i * 2.1 + 0.5
        k.gem("ember", (math.cos(a) * 0.2, math.sin(a) * 0.2, 0.5), (0.15, 0.15, 0.32), segs=5, rings=4)
    # cooking spit
    for s in (-1, 1):
        k.box("wood", (s * 1.05, 0, 0.55), (0.08, 0.08, 1.1))
        k.box("wood", (s * 1.05, 0, 1.08), (0.22, 0.06, 0.06), rz(45))
    k.box("iron", (0, 0, 1.08), (2.2, 0.05, 0.05))
    k.box("iron", (0, 0, 0.88), (0.05, 0.05, 0.4))
    k.cyl("iron", (0, 0, 0.5), 0.22, 0.3, segs=8, r_top=0.26)


def seg3d(k, col, p0, p1, t):
    """Thin square beam between two 3D points (ropes, poles)."""
    p0, p1 = Vector(p0), Vector(p1)
    z = (p1 - p0).normalized()
    x = z.cross(Vector((0, 0, 1)))
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    k.box(col, (p0 + p1) / 2, (t, t, (p1 - p0).length), basisM(x, y, z))


def tent(k, x, y, yaw, w, d, h, col, door_col):
    """A-frame tent: overhanging roof with hems, closed back, front gable with a triangular doorway and the door
    flaps rolled up beside it, ridge pole, guy ropes to pegs. Door faces local -Y; rotated by yaw around (x, y)."""
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    R = M.to_3x3()
    ang = math.atan2(h, w / 2)
    ov = 0.25                                   # roof overhang past the gables
    for s in (-1, 1):
        q = [Vector((0, -d / 2 - ov, h)), Vector((0, d / 2 + ov, h)),
             Vector((s * (w / 2 + 0.12), d / 2 + ov, -0.02)), Vector((s * (w / 2 + 0.12), -d / 2 - ov, -0.02))]
        k.hexa(col, [M @ p for p in q], (R @ Vector((s * math.sin(ang), 0, math.cos(ang)))) * 0.09)
        # hem along the bottom edge
        k.box(door_col, M @ Vector((s * (w / 2 + 0.1), 0, 0.06)), (0.14, d + 2 * ov, 0.12), M.to_3x3().to_4x4() @ Matrix.Identity(4), bevel=0.02)
    # gable walls (slightly inset so the roof overhang shades them)
    Fb = Face(M @ Vector((0, d / 2, 0)), R @ Vector((-1, 0, 0)), R @ Vector((0, 1, 0)))
    Fb.prism(k, col, [(-w / 2, 0), (w / 2, 0), (0, h)], 0, 0, 0, 0.07)
    Ff = Face(M @ Vector((0, -d / 2, 0)), R @ Vector((1, 0, 0)), R @ Vector((0, -1, 0)))
    dw, dh = 0.2 * w, 0.78 * h                  # doorway half-width at the ground, doorway height
    for s in (-1, 1):
        Ff.prism(k, col, [(s * w / 2, 0), (s * dw, 0), (0, dh), (0, h)] if s < 0 else [(s * dw, 0), (s * w / 2, 0), (0, h), (0, dh)], 0, 0, 0, 0.07)
        brace(k, Ff, s * dw, 0.0, 0.0, dh, o=0.08, col=door_col, w=0.16)   # rolled-up flap along the doorway edge
        k.box("wood", Ff.p(s * (dw + 0.1), 0.55, 0.12), (0.06, 0.06, 0.06))   # toggle tie
    k.prism("wood", [(-dw, 0), (dw, 0), (0, dh)], 0.04, basisM(R @ Vector((1, 0, 0)), Vector((0, 0, 1)), R @ Vector((0, 1, 0)), M @ Vector((0, d / 2 - 0.2, 0))))  # dark interior
    # poles + ridge
    for yy in (-d / 2 - 0.05, d / 2 + 0.05):
        k.box("wood", M @ Vector((0, yy, (h + 0.25) / 2)), (0.11, 0.11, h + 0.25), M.to_3x3().to_4x4())
        k.gem("woodLight", M @ Vector((0, yy, h + 0.28)), (0.08, 0.08, 0.08), segs=6, rings=3)
    k.box("wood", M @ Vector((0, 0, h + 0.07)), (0.09, d + 2 * ov + 0.1, 0.09), M.to_3x3().to_4x4())
    # guy ropes from both ridge ends to pegs in front of / behind the tent, plus corner ropes
    for sy in (-1, 1):
        top = M @ Vector((0, sy * (d / 2 + ov), h))
        peg = M @ Vector((0, sy * (d / 2 + ov + 1.1), 0.12))
        seg3d(k, "clothCream", top, peg, 0.035)
        k.box("woodLight", peg, (0.08, 0.08, 0.24))
        for sx in (-1, 1):
            corner = M @ Vector((sx * (w / 2 + 0.12), sy * (d / 2 + ov), 0.05))
            cpeg = M @ Vector((sx * (w / 2 + 0.45), sy * (d / 2 + ov + 0.35), 0.1))
            seg3d(k, "clothCream", corner, cpeg, 0.03)
            k.box("woodLight", cpeg, (0.07, 0.07, 0.2))
    k.cyl("woodLight", M @ Vector((0, -d / 2 - 0.55, 0)), 0.32, 0.04, segs=8)   # door mat


def waystone(k, x, y):
    """Warp obelisk: octagon base, rune ring, tapered stone with gold bands, floating crystal + orbit shards."""
    for r, z0, h, col in ((1.55, 0.0, 0.22, "stone"), (1.2, 0.22, 0.18, "stoneDark")):
        k.cyl("stoneDark" if col == "stone" else "stone", (x, y, z0), r - 0.08, h, segs=8)
        for i in range(8):
            a = (i + 0.5) * math.pi / 4
            L = 2 * r * math.sin(math.pi / 8) * 0.97
            k.box(col, (x + math.cos(a) * (r - 0.15), y + math.sin(a) * (r - 0.15), z0 + h / 2), (0.32, L, h + 0.03), rz(math.degrees(a)), bevel=0.04, jitter=0.02)
    k.ring("aetherRunes", (x, y, 0.41), 1.05, 0.95, 0.03, segs=16)
    z = 0.4
    for i, (s, h) in enumerate(((0.62, 0.6), (0.52, 0.6), (0.44, 0.55))):
        k.box("stone" if i % 2 == 0 else "stoneDark", (x, y, z + h / 2), (s, s, h - 0.03), rz(45 + random.uniform(-5, 5)), bevel=0.05, jitter=0.02)
        z += h
    k.box("gold", (x, y, 1.0), (0.66, 0.66, 0.06), rz(45))
    k.box("gold", (x, y, 1.58), (0.56, 0.56, 0.06), rz(45))
    k.pyramid("stoneDark", (x, y, z), 0.3, 0.35)
    k.gem("aetherCrystal", (x, y, z + 1.05), (0.3, 0.3, 0.6), segs=6, rings=4)
    for i in range(3):
        a = i * 2 * math.pi / 3
        k.gem("aetherShards", (x + math.cos(a) * 0.6, y + math.sin(a) * 0.6, z + 0.9 + 0.12 * i), (0.07, 0.07, 0.15), segs=4, rings=4)
    return Vector((x, y, z + 1.05))


def quest_board(k, x, y, yaw):
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    for s in (-1, 1):
        k.box("wood", M @ Vector((s * 0.75, 0, 1.0)), (0.16, 0.16, 2.0), M.to_3x3().to_4x4(), bevel=0.02)
    k.box("woodLight", M @ Vector((0, 0, 1.3)), (1.6, 0.1, 0.95), M.to_3x3().to_4x4(), bevel=0.02)
    k.box("wood", M @ Vector((0, 0, 1.86)), (1.8, 0.25, 0.12), M.to_3x3().to_4x4(), bevel=0.02)
    for px, pz, c in ((-0.45, 1.45, "paper"), (0.1, 1.5, "paper"), (0.5, 1.25, "flame"), (-0.2, 1.1, "paper")):
        k.box(c, M @ Vector((px, -0.07, pz)), (0.36, 0.03, 0.3), M.to_3x3().to_4x4() @ Matrix.Rotation(math.radians(random.uniform(-7, 7)), 4, "Y"))
        # back side too (user 2026-12-05: papers on BOTH faces of the board; mirrored x so the back reads differently)
        k.box(c, M @ Vector((-px * 0.9, 0.07, pz - 0.04)), (0.36, 0.03, 0.3), M.to_3x3().to_4x4() @ Matrix.Rotation(math.radians(random.uniform(-7, 7)), 4, "Y"))


def torch(k, x, y):
    k.box("stone", (x, y, 0.15), (0.38, 0.38, 0.3), bevel=0.04, jitter=0.02)
    k.box("wood", (x, y, 1.0), (0.13, 0.13, 1.6))
    k.cyl("iron", (x, y, 1.75), 0.15, 0.2, segs=6, r_top=0.2)
    k.gem("flame", (x, y, 2.08), (0.13, 0.13, 0.26), segs=6, rings=4)
    k.gem("ember", (x, y, 1.97), (0.15, 0.15, 0.1), segs=6, rings=3)


def banner_pole(k, x, y, yaw):
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    k.box("wood", M @ Vector((0, 0, 1.6)), (0.12, 0.12, 3.2))
    k.box("wood", M @ Vector((0.35, 0, 3.05)), (0.8, 0.08, 0.08), M.to_3x3().to_4x4())
    pts = [(-0.32, 0), (-0.32, -1.25), (0, -1.0), (0.32, -1.25), (0.32, 0)]
    k.prism("accentBlue", pts, 0.05, M @ basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), (0.4, 0, 3.0)))
    k.box("gold", M @ Vector((0.4, -0.03, 2.5)), (0.2, 0.04, 0.2), M.to_3x3().to_4x4() @ Matrix.Rotation(math.pi / 4, 4, "Y"))
    k.gem("gold", M @ Vector((0, 0, 3.28)), (0.1, 0.1, 0.12), segs=6, rings=4)


def palisade(k):
    """Ring of pointed stakes with N / S openings."""
    circ = 2 * math.pi * R_FENCE
    n = int(circ / 0.42)
    for i in range(n):
        a = i * 2 * math.pi / n
        x, y = math.cos(a) * R_FENCE, math.sin(a) * R_FENCE
        if abs(x) < GATE_HALF:
            continue
        h = (1.15 + random.uniform(-0.12, 0.12)) * WALL_K
        k.cyl("woodLight" if i % 4 else "wood", (x, y, 0), 0.19, h, segs=6)
        k.pyramid("wood", (x, y, h), 0.15, 0.3)
    # two horizontal bands
    for z in (0.35 * WALL_K, 0.85 * WALL_K):
        for i in range(36):
            a0, a1 = i * 2 * math.pi / 36, (i + 1) * 2 * math.pi / 36
            am = (a0 + a1) / 2
            if abs(math.cos(am) * R_FENCE) < GATE_HALF + 0.2:
                continue
            L = 2 * R_FENCE * math.sin(math.pi / 36)
            k.box("wood", (math.cos(am) * (R_FENCE + 0.2), math.sin(am) * (R_FENCE + 0.2), z), (0.08, L + 0.05, 0.09), rz(math.degrees(am)))
    # gate posts
    for sy in (-1, 1):
        for sx in (-1, 1):
            k.box("wood", (sx * (GATE_HALF + 0.1), sy * R_FENCE, 1.3), (0.3, 0.3, 2.6), bevel=0.03)
            k.pyramid("woodLight", (sx * (GATE_HALF + 0.1), sy * R_FENCE, 2.6), 0.2, 0.3)


def build_camp():
    k = Kit("Camp")
    k.colliders, k.anchors = [], {}
    # trodden dirt + stone hearth area
    campfire(k)
    for i, yaw in enumerate((20, 140, 260)):
        a = math.radians(yaw)
        log(k, (math.cos(a) * 2.3, math.sin(a) * 2.3, 0.24), 1.6, 0.24, yaw + 90)
    # tents: command tent (north-west), two small tents
    tent(k, -4.6, 3.2, -35, 3.4, 3.6, 2.6, "roofBlue", "clothCream")
    tent(k, 4.9, 2.6, 40, 2.4, 2.8, 1.9, "clothCream", "clothTeal")
    tent(k, 5.4, -2.6, 110, 2.4, 2.8, 1.9, "clothTeal", "clothCream")
    banner_pole(k, -2.7, 5.2, -35)
    # waystone (warp) west of the fire, quest board east
    crystal = waystone(k, -5.6, -2.6)
    quest_board(k, -2.6, -6.9, -15)   # moved off the teal tent (user 2026-12-05: things overlapped)
    # supplies
    for (x, y) in ((-2.0, 6.3), (-1.3, 6.6)):
        k.cyl("woodLight", (x, y, 0), 0.3, 0.78)
        for z in (0.12, 0.6):
            k.ring("iron", (x, y, z), 0.32, 0.28, 0.06)
    for (x, y, r) in ((7.9, 0.3, 15), (7.9, 0.3, -10)):
        k.box("woodLight", (x, y, 0.3 if r > 0 else 0.86), (0.6, 0.6, 0.6) if r > 0 else (0.45, 0.45, 0.45), rz(r), bevel=0.04)
    for (x, y) in ((8.3, -1.0), (8.1, 1.5)):
        k.gem("clothCream", (x, y, 0.28), (0.3, 0.26, 0.3), segs=7, rings=4)
    # weapon rack near the command tent
    for s in (-1, 1):
        k.box("wood", (-8.6 + s * 0.6, 0.6, 0.6), (0.1, 0.1, 1.2))
    k.box("wood", (-8.6, 0.6, 1.1), (1.4, 0.1, 0.1))
    for i in range(3):
        k.box("iron", (-9.0 + i * 0.4, 0.66, 0.65), (0.06, 0.05, 1.0))
        k.box("gold", (-9.0 + i * 0.4, 0.66, 1.13), (0.22, 0.06, 0.05))
    # palisade, torches at both gates, banners at the south gate
    palisade(k)
    for sy in (-1, 1):
        for sx in (-1, 1):
            torch(k, sx * (GATE_HALF + 0.75), sy * (R_FENCE - 0.7))
    for sx in (-1, 1):
        banner_pole(k, sx * (GATE_HALF + 1.6), -R_FENCE - 0.6, 0 if sx > 0 else 180)
    k.anchors.update({"Campfire": [0, 0, 0.6], "Waystone": list(crystal)})
    return k


if not globals().get("CAMP_KIT_ONLY"):
    coll = reset_collection(COLL)
    k = build_camp()
    objs = k.finish()
    preview_ground(PREVIEW, size=26, center=(0, 0))
    report("CAMP_V2", objs)
