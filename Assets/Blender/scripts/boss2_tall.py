"""
Aetherspire Online - Floor 2 boss arena: 4 TALL border-prop proposals (user 2026-12-06), previewed on top of boss2_arena.py.
They all stand in the border band BEHIND the invisible wall (the fight square stays open):
  1. giant drowned MANGROVE x2 (north corners): twisted trunk, arching prop roots, flat canopy, hanging vine curtains  (~17 m = 48 studs)
  2. colossal RIB ARCHES x2 (east / west middle): five curved ribs per side leaning over the wall, spine bar at the foot (~9.5 m = 27 studs)
  3. giant glowing MUSHROOM clusters x2 (south corners): teal caps, glowing spots, light ring under the cap          (~7 m = 20 studs)
  4. RUNE OBELISKS x4 flanking the entrance and the exit: tapered monolith with glowing rune glyphs, floating crystal  (~12 m = 34 studs)
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/boss2_tall.py", encoding="utf-8").read())
Collection "Boss2Tall" (+ the arena from boss2_arena.py). Units metres (x 2.85 -> studs).
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["TALL_PREVIEW"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_arena.py"), encoding="utf-8").read(), _ns)

random.seed(2301)
PAL.update({"vine": hexc("5C8A52"), "vineLight": hexc("86B36A"), "bark": hexc("5B4F3E"), "barkDark": hexc("3C342A"),
            "canopy": hexc("3F6B4C"), "canopyLight": hexc("5E9A66"), "canopyTeal": hexc("2F7F7A"),
            "capBig": hexc("1F8F86"), "capSpot": hexc("7DFFE6"), "obelisk": hexc("8C8A99"), "obeliskDark": hexc("5E5C6B")})
GLOW.update({"capSpot"})


def chain(k, col, pts, t0, t1):
    """tapered beam along a polyline"""
    n = len(pts) - 1
    for i in range(n):
        t = t0 + (t1 - t0) * (i + 0.5) / n
        seg3d(k, col, pts[i], pts[i + 1], t)
    for i in range(1, n):  # round the joints
        k.gem(col, pts[i], (t0 + (t1 - t0) * i / n) * 0.62 * Vector((1, 1, 1)), segs=6, rings=3)


def mangrove(k, x, y, s=1.0, seed=0):
    rnd = random.Random(seed)
    base = Vector((x, y, 0))
    inward = Vector((-x, -y, 0)).normalized()
    lean = (Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() + inward * 0.3) * 1.6 * s
    pts = [base + Vector((0, 0, 0.0)),
           base + Vector((lean.x * 0.15, lean.y * 0.15, 3.6 * s)),
           base + Vector((lean.x * 0.5 + 0.4 * s, lean.y * 0.5, 7.4 * s)),
           base + Vector((lean.x * 0.9, lean.y * 0.9 - 0.3 * s, 11.2 * s)),
           base + Vector((lean.x * 1.0, lean.y * 1.0, 13.6 * s))]
    chain(k, "bark", pts, 2.6 * s, 1.1 * s)
    chain(k, "barkDark", [p + Vector((0.5 * s, 0.2 * s, 0.4)) for p in pts[:4]], 0.9 * s, 0.4 * s)
    # arching prop roots
    for i in range(11):
        a = i * math.tau / 11 + rnd.uniform(-0.2, 0.2)
        r_out = rnd.uniform(3.6, 5.8) * s
        if Vector((math.cos(a), math.sin(a), 0)).dot(inward) > 0.25:
            r_out = min(r_out, 2.0 * s)  # nothing reaches into the open fight square
        h0 = rnd.uniform(2.6, 5.0) * s
        d = Vector((math.cos(a), math.sin(a), 0))
        p0 = base + d * 0.9 * s + Vector((0, 0, h0))
        p1 = base + d * (r_out * 0.55) + Vector((0, 0, h0 + 0.9 * s))
        p2 = base + d * (r_out * 0.95) + Vector((0, 0, h0 * 0.35))
        p3 = base + d * r_out + Vector((0, 0, -0.2))
        chain(k, "bark" if i % 2 else "barkDark", [p0, p1, p2, p3], 0.62 * s, 0.34 * s)
        if i % 3 == 0:
            k.gem("mossG", p2 + Vector((0, 0, 0.3)), (0.5 * s, 0.4 * s, 0.14 * s), segs=6, rings=3)
    # flat layered canopy (moss green + teal underlight)
    top = pts[-1] + Vector((0, 0, 0.2))
    for i, (dx, dy, dz, rr) in enumerate(((0, 0, 0.8, 6.8), (3.6, 1.8, 0.2, 5.0), (-3.4, -1.9, 0.0, 5.2), (1.4, -3.9, -0.5, 4.4), (-2.2, 3.6, -0.3, 4.6))):
        c = top + Vector((dx * s, dy * s, dz * s))
        k.gem("canopy" if i % 2 == 0 else "canopyLight", c, (rr * s, rr * s * 0.92, 1.35 * s), segs=9, rings=4)
        k.gem("canopyTeal", c - Vector((0, 0, 1.0 * s)), (rr * s * 0.8, rr * s * 0.75, 0.55 * s), segs=8, rings=3)
    # hanging vine curtains + glowing beads
    for i in range(46):
        a = rnd.uniform(0, math.tau)
        rr = rnd.uniform(1.8, 6.0) * s
        sx, sy = top.x + math.cos(a) * rr, top.y + math.sin(a) * rr
        top_z = top.z - rnd.uniform(0.6, 1.4) * s
        L = rnd.uniform(4.5, 11.5) * s
        sway = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0))
        mid = Vector((sx, sy, top_z - L * 0.5)) + sway
        end = Vector((sx, sy, top_z - L)) + sway * 1.8
        chain(k, "vine" if i % 2 else "vineLight", [Vector((sx, sy, top_z)), mid, end], 0.1 * s, 0.05 * s)
        if i % 5 == 0:
            k.gem("capTeal", end + Vector((0, 0, 0.1)), (0.16 * s, 0.16 * s, 0.2 * s), segs=5, rings=3)
    for i in range(7):  # bracket fungus shelves on the trunk
        t = rnd.uniform(0.15, 0.85)
        j = min(int(t * 4), 3)
        c = pts[j].lerp(pts[j + 1], t * 4 - j)
        a = rnd.uniform(0, math.tau)
        k.gem("capTeal" if i % 2 else "capTealDark", c + Vector((math.cos(a) * 1.2 * s, math.sin(a) * 1.2 * s, 0)), (0.7 * s, 0.7 * s, 0.22 * s), segs=6, rings=3)
    for i in range(3):  # floating wisps under the canopy
        k.gem("wisp", top + Vector((rnd.uniform(-4, 4) * s, rnd.uniform(-4, 4) * s, -rnd.uniform(2.5, 6.0) * s)), (0.22, 0.22, 0.28), segs=5, rings=3)
    # mossy root mound + mushrooms at the foot
    k.gem("mossG", base + Vector((0, 0, 0.3)), (3.2 * s, 3.0 * s, 0.5 * s), segs=8, rings=3)
    mushrooms(k, x + 2.2 * s, y - 1.5 * s, n=6, big=1.4)


def rib_arch(k, x, y, yaw, n=5, spacing=2.5, H=9.5, reach=3.9, sc=1.0):
    spacing, H, reach = spacing * sc, H * sc, reach * sc
    """row of giant ribs growing out of a spine bar and leaning toward local +X (the arena centre)"""
    M = Matrix.Translation(Vector((x, y, 0))) @ rz(yaw)
    mid = (n - 1) / 2
    for i in range(n):
        ly = (i - mid) * spacing
        hh = H * (1.0 - 0.1 * abs(i - mid) / max(mid, 1))
        pts = []
        for j in range(7):
            t = j / 6.0
            lx = reach * (1 - math.cos(t * math.pi / 2)) * (1.0 - 0.1 * abs(i - mid))
            lz = hh * math.sin(t * math.pi / 2 * 1.04)
            pts.append(M @ Vector((lx, ly + math.sin(t * 2.4 + i) * 0.12, lz - 0.3)))
        pts[0].z = -0.2
        chain(k, "bone" if i % 2 else "boneDark", pts, 0.78 * sc, 0.2 * sc)
        k.gem("bone", pts[-1], (0.2 * sc, 0.2 * sc, 0.32 * sc), segs=5, rings=3)
        # rib knuckle at the spine
        k.gem("boneDark", pts[0] + Vector((0, 0, 0.35)), (0.7 * sc, 0.8 * sc, 0.55 * sc), segs=6, rings=3)
    # spine bar: vertebrae along the foot
    for i in range(n * 2 + 3):
        ly = (i - (n * 2 + 2) / 2) * (spacing / 2)
        c = M @ Vector((-0.6, ly, 0.35))
        k.gem("bone" if i % 2 else "boneDark", c, (0.62 * sc, 0.6 * sc, 0.5 * sc), segs=6, rings=3)
    for i in range(3):
        k.gem("mossG", M @ Vector((-0.6, (i - 1) * 3.1, 0.7)), (0.9, 0.5, 0.14), segs=6, rings=3)
    # glowing mushrooms sprouting between the ribs
    for i in range(3):
        mushrooms(k, *(M @ Vector((1.2 * sc, (i - 1) * spacing * 1.6, 0))).xy, n=4, big=1.2 * sc)


def giant_mushroom(k, x, y, h, r, tilt=(0.0, 0.0)):
    top = Vector((x + tilt[0], y + tilt[1], h))
    mid = Vector((x + tilt[0] * 0.4, y + tilt[1] * 0.4, h * 0.5))
    chain(k, "stem", [Vector((x, y, 0)), mid, top - Vector((0, 0, 0.5))], r * 0.34, r * 0.18)
    k.gem("stem", Vector((x, y, 0.15)), (r * 0.42, r * 0.42, 0.35), segs=7, rings=3)
    # cap + rim + gills
    k.gem("capBig", top + Vector((0, 0, r * 0.12)), (r, r, r * 0.52), segs=10, rings=5)
    k.ring("capTealDark", top + Vector((0, 0, -0.1)), r * 0.98, r * 0.72, 0.28, segs=12)
    k.cyl("stem", top + Vector((0, 0, -0.32)), r * 0.7, 0.14, segs=12, r_top=r * 0.34)
    k.ring("wisp", top + Vector((0, 0, -0.5)), r * 0.78, r * 0.7, 0.05, segs=12)  # glowing ring under the cap (light source)
    for i in range(10):
        a = random.uniform(0, math.tau)
        d = random.uniform(0.2, 0.8) * r
        k.gem("capSpot", top + Vector((math.cos(a) * d, math.sin(a) * d, r * 0.5 * (1 - (d / r) ** 2) + r * 0.1)), (r * 0.09, r * 0.09, r * 0.04), segs=5, rings=3)


def mushroom_cluster(k, x, y, s=1.0):
    giant_mushroom(k, x, y, 7.2 * s, 3.9 * s, (0.7, -0.4))
    giant_mushroom(k, x + 4.3 * s, y + 1.6 * s, 4.6 * s, 2.5 * s, (-0.6, 0.3))
    giant_mushroom(k, x - 3.3 * s, y + 2.9 * s, 3.4 * s, 1.9 * s, (0.4, 0.2))
    giant_mushroom(k, x + 1.0 * s, y - 3.6 * s, 2.4 * s, 1.4 * s)
    mushrooms(k, x, y, n=9, big=2.6)
    k.gem("mossG", Vector((x, y, 0.3)), (3.8 * s, 3.4 * s, 0.4 * s), segs=8, rings=3)


def obelisk(k, x, y, h=12.0, yaw=0.0, w=1.0):
    """tapered rune monolith: stepped plinth, 4 faces of glowing glyphs, broken-top shards, floating crystal"""
    yr = math.radians(yaw)
    for i, (pw, hh) in enumerate(((3.6, 0.35), (2.8, 0.45))):
        k.box("obeliskDark", (x, y, hh / 2 + (0.35 if i else 0)), (pw * w, pw * w, hh), rz(yaw), bevel=0.06)
    k.cyl("obelisk", (x, y, 0.8), 1.15 * w, h * 0.88, segs=4, r_top=0.72 * w, rot=math.radians(45) + yr)
    k.box("obeliskDark", (x, y, 0.8 + h * 0.88 / 2), (0.16, 2.4, 0.18), rz(yaw + 45))
    # glyph rows on the four faces
    for face in range(4):
        a = yr + face * math.pi / 2 + math.pi / 4
        nx, ny = math.cos(a), math.sin(a)
        for row in range(5):
            z = 2.0 + row * (h * 0.15)
            gw = (1.15 - row * 0.1) * w
            rr = (1.15 - (1.15 - 0.72) * ((z - 0.8) / (h * 0.88))) * 0.72 * w + 0.02
            tx, ty = -ny, nx
            k.box("rune", (x + nx * rr, y + ny * rr, z), (0.07, gw * 0.7, 0.1 * w), rz(math.degrees(a)))
            k.box("rune", (x + nx * rr, y + ny * rr, z + 0.34), (0.07, 0.1 * w, 0.44 * w), rz(math.degrees(a)))
            k.box("rune", (x + nx * rr + tx * 0.18, y + ny * rr + ty * 0.18, z - 0.3), (0.07, 0.1 * w, 0.3 * w), rz(math.degrees(a)))
    topz = 0.8 + h * 0.88
    for i in range(4):  # broken shards
        a = i * math.tau / 4 + yr + 0.4
        k.box("obelisk", (x + math.cos(a) * 0.38, y + math.sin(a) * 0.38, topz + 0.3 + 0.2 * i), (0.4, 0.34, 0.85 + 0.3 * i), rz(math.degrees(a)), bevel=0.05, jitter=0.05)
    k.gem("rune", (x, y, topz + 2.3), (0.34, 0.34, 0.55), segs=6, rings=4)
    k.gem("wisp", (x, y, topz + 2.3), (0.18, 0.18, 0.3), segs=5, rings=3)
    k.ring("rune", (x, y, topz + 1.2), 0.62, 0.56, 0.05, segs=10)
    for i in range(6):  # moss + vines
        a = i * math.tau / 6
        k.gem("mossG", (x + math.cos(a) * 1.1, y + math.sin(a) * 1.1, 0.55 + 0.6 * (i % 3)), (0.34, 0.3, 0.2), segs=6, rings=3)
        seg3d(k, "mossDark", (x + math.cos(a) * 0.9, y + math.sin(a) * 0.9, 5.5 + (i % 2) * 3), (x + math.cos(a) * 0.95, y + math.sin(a) * 0.95, 2.4 + (i % 3)), 0.05)


def cage_rib(k, base, inward, H, reach, thick, bend=0.0, col="bone"):
    """one huge rib: stands outside the arena edge, rises, and curves inward over the fight square (tip stays high above it)"""
    pts = []
    for j in range(9):
        t = j / 8.0
        d = reach * (1 - math.cos(t * math.pi / 2)) ** 1.05
        z = H * math.sin(t * math.pi / 2 * 1.02)
        side = Vector((-inward.y, inward.x, 0)) * (math.sin(t * math.pi) * bend)
        pts.append(base + inward * d + Vector((0, 0, z)) + side)
    pts[0].z = -0.3
    chain(k, col, pts, thick, thick * 0.2)
    k.gem("bone", pts[-1], (thick * 0.3, thick * 0.3, thick * 0.55), segs=5, rings=3)
    k.gem("boneDark", base + Vector((0, 0, 0.5)), (thick * 1.25, thick * 1.25, thick * 0.85), segs=7, rings=3)  # joint knob at the spine
    rnd = random.Random(int(base.x * 7 + base.y * 13) & 0xFFFF)
    for j in range(1, 8):  # green moss patches hugging the bone (denser near the foot, small and flat so they read as moss)
        if rnd.random() < (0.9 if j < 4 else 0.35):
            t = j / 8.0
            w = thick * (1.0 - 0.7 * t) * rnd.uniform(0.55, 0.95)
            tang = (pts[j + 1] - pts[j - 1]).normalized()
            for q in range(rnd.choice((1, 2, 3))):
                c = pts[j] + tang * rnd.uniform(-0.9, 0.9) * w * 2 + Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), w * 0.62))
                k.gem("mossG" if rnd.random() < 0.65 else "mossDark", c, (w * rnd.uniform(0.9, 1.3), w * rnd.uniform(0.7, 1.0), w * 0.22), segs=6, rings=2)
    for j in range(3, 9):  # hanging vines (thin tapered strands + the odd glowing bead)
        for _ in range(rnd.choice((1, 2, 2, 3))):
            sp = pts[j] + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), -thick * 0.4))
            L = rnd.uniform(4.0, 11.0) * (1.0 if j < 7 else 0.8)
            sway = Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))
            mid = sp + Vector((0, 0, -L * 0.5)) + sway * 0.5
            end = sp + Vector((0, 0, -L)) + sway
            chain(k, "vine" if rnd.random() < 0.55 else "vineLight", [sp, mid, end], 0.2, 0.07)
            if rnd.random() < 0.3:
                k.gem("capTeal", end + Vector((0, 0, 0.1)), (0.22, 0.22, 0.28), segs=5, rings=3)


def cage_side(k, centre, inward, along, half, gap, H, reach, spacing=6.4, thick=1.9, seed=0):
    """a row of ribs + a spine bar of vertebrae along one side; `gap` = half-width of the gate left open in the middle (0 = none)"""
    rnd = random.Random(seed)
    n = int(2 * half / spacing) + 1
    for i in range(n):
        u = -half + i * (2 * half / (n - 1))
        if abs(u) < gap:
            continue
        base = centre + along * u
        hh = H * rnd.uniform(0.93, 1.07) * (1 - 0.12 * (abs(u) / half))
        cage_rib(k, base, inward, hh, reach * rnd.uniform(0.94, 1.06), thick, bend=rnd.uniform(-0.8, 0.8), col="bone" if i % 2 else "boneDark")
    m = int(2 * half / 2.8)
    for i in range(m + 1):  # spine bar
        u = -half + i * (2 * half / m)
        if abs(u) < gap - 0.4:
            continue
        c = centre + along * u + Vector((0, 0, 0.35))
        k.gem("bone" if i % 2 else "boneDark", c + inward * -0.5, (1.0, 1.0, 0.8) if False else (1.3, 1.3, 1.0), segs=6, rings=3)
    for i in range(5):
        u = rnd.uniform(-half, half)
        if abs(u) > gap:
            k.gem("mossG", centre + along * u + Vector((0, 0, 0.9)), (1.6, 1.0, 0.25), segs=6, rings=3)


def gate_tusks(k, y, m):
    """two curved fangs leaning toward each other over a gate (the Sunken Maw), open underneath"""
    for sx in (-1, 1):
        pts = [Vector((sx * 5.2, y, -0.2)), Vector((sx * 5.0, y, 4.0)), Vector((sx * 4.0, y + m * 0.4, 9.0)), Vector((sx * 2.4, y + m * 0.7, 13.0)), Vector((sx * 0.9, y + m * 0.9, 15.2))]
        chain(k, "bone", pts, 1.8, 0.3)
        k.gem("boneDark", pts[0] + Vector((0, 0, 0.6)), (2.3, 2.3, 1.5), segs=7, rings=3)
        k.gem("mossG", pts[0] + Vector((sx * 0.2, 0, 0.3)), (1.9, 1.5, 0.3), segs=6, rings=3)


# ---------------------------------------------------------------- BONE CAGE (user 2026-12-06: "too much - drop the big trees, a big bone cage instead")
# Ribs stand just outside the fight square, arch inward over it (tips ~26 m = 74 studs up, open sky in the middle), spine bars at
# the foot, gates stay open in the middle of the south / north sides (a pair of fangs frames each gate).
coll_tall = reset_collection("Boss2Tall")
kt = Kit("Tall")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=45.0)
me = bpy.data.meshes.new("Apron")
bm.to_mesh(me); bm.free()
ap = bpy.data.objects.new("Boss2_Apron", me)
ap.location = (0, 0, -0.06)
ap.data.materials.append(material("mud"))
coll_tall.objects.link(ap)
RB = 26.5
cage_side(kt, Vector((-RB, 0, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), 24.0, 0.0, 27.0, 17.5, seed=1)   # west
cage_side(kt, Vector((RB, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), 24.0, 0.0, 27.0, 17.5, seed=2)  # east
cage_side(kt, Vector((0, -RB, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), 24.0, 5.6, 22.0, 17.0, seed=3)  # south (gate)
cage_side(kt, Vector((0, RB, 0)), Vector((0, -1, 0)), Vector((1, 0, 0)), 24.0, 5.6, 22.0, 17.0, seed=4)  # north (gate = EXIT)
gate_tusks(kt, -RB + 0.5, 1)
gate_tusks(kt, RB - 0.5, -1)
for sx in (-1, 1):  # gate obelisks
    for sy in (-1, 1):
        obelisk(kt, sx * 8.6, sy * 21.8, 13.0, yaw=random.uniform(0, 40), w=1.15)
for sx in (-1, 1):  # a little glowing mushroom colour at the south corners
    mushroom_cluster(kt, sx * 21.0, -21.2, 0.9)
coll = coll_tall
objs_t = finish_chunked(kt)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs_t)
print("[TALL]", len(objs_t), "objects", tris, "tris; biggest", max(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs_t))
