"""
Aetherspire Online - Nightfang dual dagger SKILL VFX meshes (user 2026-12-03: "ทำ VFX ได้ อย่าลืมมาตรฐานการทำ").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/dagger_skill_fx_kit.py", encoding="utf-8").read())
Preview scene "DaggerSkillFX"; the GLB (Assets/Blender/DaggerSkillFX/DaggerSkillFX.glb) is only written when EXPORT = True
(only after the user has seen the preview).  Authored in STUDS.  Blender (x, y, z) -> Roblox (-x, z, y).

COLOUR FAMILY (same as the daggers' basic attack, user 2026-12-02): SHADOW = near-black body, a THIN violet rim only on
instants / small areas so the black still reads on dark ground.  Long-lived parts = family colour with transparency.
HIERARCHY: every skill hero shape is ~2-3x the basic attack's claw (radius 4.2), but capped by the training-dummy height
(5.4 studs) for rings and flashes; white-violet only for flashes <= 0.12 s.

DESIGN BRIEFS (one hero shape per skill, each its own identity, none is the basic attack's claw rake):
  S1 Shadow Stab     verb PIERCE twice   hero FX_NeedlePair  two long parallel needles (7 studs) shot along the stab line
  A1 Dancing Blades  verb REAP in a ring hero FX_Pinwheel    3-blade pinwheel ring (r 1), two of them counter-rotating (in/out)
  D1 Fade Step       verb VANISH         hero FX_Veil        a tall wavy shadow panel left behind as the body fades sideways
  B1 Shadow Edge     verb SHARPEN        hero FX_EdgeSliver  a violet blade-length sliver riding each dagger edge + FX_Glint star
  S2 Nerve Strike    verb SEVER          hero FX_NerveTree   a branching nerve map spreading from the neck point (stun mark)
  A2 Venom Cyclone   verb SPLATTER       hero FX_Droplet     thrown vial drops + FX_Puddle: a wobbling poison pool (DoT area)
  B2 Phantom Tempo   verb QUICKEN        hero FX_Trail       a tapered S-curve afterimage ribbon streaming behind the body
  D2 Smoke Veil      verb CONCEAL        hero FX_Smoke       a low-poly smoke cluster, the pommel hits the ground and it blooms
  S3 Hemorrhage      verb RIP in an X    hero FX_XCross      two crossing long crescents (an X), a second X rising
  A3 Umbral Flash    verb BURST          hero FX_FlashStar   a big flat needle star on the ground at the landing + spikes
  B3 Shadow Dance    verb DOUBLE         hero (client-side)  a translucent shadow clone of the character, ringed by FX_Pinwheel
Reused from the basic attack kit where they are only SUPPORT pieces (not hero): FX_FangRing (gather rings), FX_Wisp (debris).

Thin parts get thickness so they render from both sides (Roblox meshes are single-sided).
"""
import bpy, bmesh, math, os, random

EXPORT = False
REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "DaggerSkillFX", "DaggerSkillFX.glb")
COLL = "DaggerSkillFX"

main_scene = bpy.data.scenes.get("Scene")
scn = bpy.data.scenes.get("DaggerSkillFX") or bpy.data.scenes.new("DaggerSkillFX")
bpy.context.window.scene = scn
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)
rnd = random.Random(7)


def mat(name, rgb, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    try:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    except Exception:
        pass
    m.diffuse_color = (*rgb, 1)
    return m


SHADOW = mat("SFX_Shadow", (0.05, 0.03, 0.09))
RIM = mat("SFX_Rim", (0.55, 0.38, 0.95), 1.5)


def make(name, bm, x=0.0, y=0.0, m=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(m or SHADOW)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, y, 0)
    return ob


def thicken(bm, t, axis="z"):
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        setattr(v.co, axis, getattr(v.co, axis) - t)


def rot_z(bm, deg):
    bmesh.ops.rotate(bm, verts=list(bm.verts), cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(deg), 3, "Z"))


def strand(bm, radius, half_deg, belly, skew=0.0, N=24):
    th = math.radians(half_deg)
    outer, inner = [], []
    for i in range(N + 1):
        f = i / N
        a = -th + 2 * th * f
        g = f ** (1.0 - skew) if skew else f
        w = belly * math.sin(math.pi * g) ** 0.85
        outer.append(bm.verts.new((radius * math.sin(a), -radius * math.cos(a), 0)))
        ri = radius - w
        inner.append(bm.verts.new((ri * math.sin(a), -ri * math.cos(a), 0)))
    for i in range(N):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))


# ------------------------------------------------------------------ S1 FX_NeedlePair: two long parallel needles along +Z
def needle(bm, ox, length=7.0):
    st = [(-0.8, 0.05), (0.0, 0.2), (1.2, 0.34), (4.0, 0.15), (length, 0.0)]
    rings = []
    for z, w in st:
        if w == 0.0:
            rings.append([bm.verts.new((ox, 0, z))])
        else:
            rings.append([bm.verts.new((ox + w, 0, z)), bm.verts.new((ox, w * 0.55, z)),
                          bm.verts.new((ox - w, 0, z)), bm.verts.new((ox, -w * 0.55, z))])
    for a, b in zip(rings, rings[1:]):
        if len(b) == 1:
            for i in range(4):
                bm.faces.new((a[i], a[(i + 1) % 4], b[0]))
        else:
            for i in range(4):
                bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(rings[0][::-1])


bm = bmesh.new()
needle(bm, -0.32, 7.0)
needle(bm, 0.32, 6.2)
make("FX_NeedlePair", bm, 0, 0)

# ------------------------------------------------------------------ A1 FX_Pinwheel: 3 curved blades round a ring (radius 1, XY plane, axis +Z)
bm = bmesh.new()
SEG = 16
for k in range(3):
    a0 = k * 2 * math.pi / 3
    span = 2 * math.pi / 3 * 0.78
    outer, inner = [], []
    for i in range(SEG + 1):
        f = i / SEG
        a = a0 + f * span
        w = 0.34 * math.sin(math.pi * f ** 0.8) ** 0.9 + 0.004
        outer.append(bm.verts.new((math.cos(a) * (1.0 + w * 0.55), math.sin(a) * (1.0 + w * 0.55), 0)))
        inner.append(bm.verts.new((math.cos(a) * (1.0 - w * 0.45), math.sin(a) * (1.0 - w * 0.45), 0)))
    for i in range(SEG):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
thicken(bm, 0.04)
make("FX_Pinwheel", bm, 6, 0)

# ------------------------------------------------------------------ D1 FX_Veil: tall wavy shadow panel (XZ plane, 2.4 wide, 5 tall, thickness Y)
bm = bmesh.new()
NX, NZ = 7, 12
grid = []
for j in range(NZ + 1):
    row = []
    z = j / NZ * 5.0
    for i in range(NX + 1):
        fx = i / NX
        edge = 0.16 * math.sin(z * 2.4 + fx * 5.0)               # ragged flowing sides
        x = (fx - 0.5) * 2.4 * (0.55 + 0.45 * math.sin(math.pi * (0.1 + 0.8 * j / NZ)) ** 0.6) + edge * (1 if i in (0, NX) else 0.3)
        row.append(bm.verts.new((x, 0, z)))
    grid.append(row)
for j in range(NZ):
    for i in range(NX):
        bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
thicken(bm, 0.05, "y")
make("FX_Veil", bm, 10, 0)

# ------------------------------------------------------------------ B1 FX_EdgeSliver (violet, lit) + FX_Glint (4-point star)
bm = bmesh.new()
N = 10
left, right = [], []
for i in range(N + 1):
    f = i / N
    z = f * 2.2
    w = 0.1 * math.sin(math.pi * f ** 0.8) ** 0.9 + 0.003
    bend = 0.1 * math.sin(math.pi * f)
    left.append(bm.verts.new((bend - w, 0, z)))
    right.append(bm.verts.new((bend + w, 0, z)))
for i in range(N):
    bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
thicken(bm, 0.03, "y")
make("FX_EdgeSliver", bm, 14, 0, RIM)

bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
pts = []
for i in range(8):
    a = i * math.pi / 4
    r = 1.0 if i % 2 == 0 else 0.16
    pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
for i in range(8):
    bm.faces.new((c, pts[i], pts[(i + 1) % 8]))
thicken(bm, 0.02)
make("FX_Glint", bm, 18, 0, RIM)

# ------------------------------------------------------------------ S2 FX_NerveTree: branching nerve lines spreading from the origin (XY plane, ~2.4 radius)
bm = bmesh.new()


def seg(p0, p1, w0, w1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    a = bm.verts.new((p0[0] + nx * w0, p0[1] + ny * w0, 0))
    b = bm.verts.new((p0[0] - nx * w0, p0[1] - ny * w0, 0))
    c = bm.verts.new((p1[0] - nx * w1, p1[1] - ny * w1, 0))
    d = bm.verts.new((p1[0] + nx * w1, p1[1] + ny * w1, 0))
    bm.faces.new((a, b, c, d))


def branch(p, ang, length, w, depth):
    q = (p[0] + math.cos(ang) * length, p[1] + math.sin(ang) * length)
    seg(p, q, w, w * 0.55)
    if depth > 0:
        branch(q, ang + rnd.uniform(0.35, 0.7), length * 0.62, w * 0.6, depth - 1)
        branch(q, ang - rnd.uniform(0.35, 0.7), length * 0.62, w * 0.6, depth - 1)
        if depth == 2:
            branch(q, ang + rnd.uniform(-0.15, 0.15), length * 0.8, w * 0.6, depth - 1)


for k in range(6):
    branch((0, 0), k * math.pi / 3 + rnd.uniform(-0.2, 0.2), 0.8, 0.07, 2)
thicken(bm, 0.03)
make("FX_NerveTree", bm, 24, 0)

# ------------------------------------------------------------------ A2 FX_Droplet (teardrop along +Z, 1.1 long) + FX_Puddle (flat wobbling pool ring)
bm = bmesh.new()
prof = [(-0.5, 0.0), (-0.45, 0.22), (-0.2, 0.42), (0.1, 0.34), (0.35, 0.16), (0.6, 0.0)]
SIDES = 8
rings = []
for z, r in prof:
    if r == 0.0:
        rings.append([bm.verts.new((0, 0, z))])
    else:
        rings.append([bm.verts.new((math.cos(i * 2 * math.pi / SIDES) * r, math.sin(i * 2 * math.pi / SIDES) * r, z)) for i in range(SIDES)])
for a, b in zip(rings, rings[1:]):
    for i in range(SIDES):
        if len(a) == 1:
            bm.faces.new((a[0], b[(i + 1) % SIDES], b[i]))
        elif len(b) == 1:
            bm.faces.new((a[i], a[(i + 1) % SIDES], b[0]))
        else:
            bm.faces.new((a[i], a[(i + 1) % SIDES], b[(i + 1) % SIDES], b[i]))
make("FX_Droplet", bm, 30, 0)

bm = bmesh.new()
M = 18
outer = [bm.verts.new((math.cos(i * 2 * math.pi / M) * (1.0 + 0.14 * math.sin(i * 3.1) + 0.08 * math.sin(i * 7.3)),
                       math.sin(i * 2 * math.pi / M) * (1.0 + 0.14 * math.sin(i * 3.1) + 0.08 * math.sin(i * 7.3)), 0)) for i in range(M)]
inner = [bm.verts.new((math.cos(i * 2 * math.pi / M) * 0.5, math.sin(i * 2 * math.pi / M) * 0.5, 0)) for i in range(M)]
for i in range(M):
    bm.faces.new((inner[i], inner[(i + 1) % M], outer[(i + 1) % M], outer[i]))
for k in range(5):            # satellite splats
    a = k * 2 * math.pi / 5 + 0.3
    cx, cy, r = math.cos(a) * 1.28, math.sin(a) * 1.28, 0.13 + 0.04 * (k % 2)
    vs = [bm.verts.new((cx + math.cos(j * math.pi / 3) * r, cy + math.sin(j * math.pi / 3) * r, 0)) for j in range(6)]
    bm.faces.new(vs)
thicken(bm, 0.03)
make("FX_Puddle", bm, 34, 0)

# ------------------------------------------------------------------ B2 FX_Trail: tapered S-curve ribbon, wide head at y=0, point at y=-6 (XY plane)
bm = bmesh.new()
N = 16
left, right = [], []
for i in range(N + 1):
    f = i / N
    y = -6.0 * f
    x = 0.55 * math.sin(f * math.pi * 1.6)
    w = 0.9 * (1 - f) ** 1.2 + 0.004
    left.append(bm.verts.new((x - w, y, 0)))
    right.append(bm.verts.new((x + w, y, 0)))
for i in range(N):
    bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
thicken(bm, 0.03)
make("FX_Trail", bm, 40, 8)

# ------------------------------------------------------------------ D2 FX_Smoke: low-poly puff cluster (radius ~1.6)
bm = bmesh.new()
for (cx, cy, cz, r) in ((0, 0, 0.6, 1.0), (0.9, 0.2, 0.4, 0.7), (-0.8, -0.3, 0.35, 0.72), (0.2, -0.85, 0.3, 0.62), (-0.1, 0.8, 0.9, 0.6)):
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    for v in res["verts"]:
        k = 1.0 + rnd.uniform(-0.14, 0.14)
        v.co = (v.co.x * k + cx, v.co.y * k + cy, v.co.z * k * 0.85 + cz)
make("FX_Smoke", bm, 46, 0)

# ------------------------------------------------------------------ S3 FX_XCross: two crossing long crescents (an X in the XY plane, ~6 studs each)
bm = bmesh.new()
for ang in (38, -38):
    sub = bmesh.new()
    strand(sub, 9.0, 21, 0.42, 0.2, N=26)
    for v in sub.verts:
        v.co.y += 9.0
    rot_z(sub, ang)
    mesh_tmp = bpy.data.meshes.new("tmp")
    sub.to_mesh(mesh_tmp)
    sub.free()
    bm.from_mesh(mesh_tmp)
    bpy.data.meshes.remove(mesh_tmp)
thicken(bm, 0.05)
make("FX_XCross", bm, 52, 0)

# ------------------------------------------------------------------ A3 FX_FlashStar: big flat needle star (4 long needles + 8 short), radius 1, XY plane
bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
pts = []
for i in range(24):
    a = i * math.pi / 12
    if i % 6 == 0:
        r = 1.0
    elif i % 3 == 0:
        r = 0.3
    elif i % 2 == 0:
        r = 0.38
    else:
        r = 0.17
    pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
for i in range(24):
    bm.faces.new((c, pts[i], pts[(i + 1) % 24]))
thicken(bm, 0.03)
make("FX_FlashStar", bm, 58, 0)

# =====================================================================================================================
# v2 SHARP SET (user 2026-12-03: "VFX ไม่มีความแหลมคม ... dancing กับ venom ไม่เข้าธีม ... ปั้นที่ blender ... ไม่ดูมลๆ").
# Rule: every hero shape is made of straight edges and needle tips (no blobs, no round discs). Replaces Pinwheel / Droplet / Puddle / Smoke:
#   FX_BladeRing   (A1 Dancing Blades, B3)  6 scimitar hooks round a ring, each ends in a needle tip, root fat -> tip zero (radius 1, XY plane)
#   FX_VenomKnife  (A2 Venom Cyclone)       faceted throwing knife, 1.7 long along +Z, diamond blade + guard + ring pommel
#   FX_VenomSplat  (A2 ground mark)         flat jagged star: long thin spikes + detached shards (radius 1, XY plane)
#   FX_Thorns      (D2 Smoke Veil)          9 tall black crystal thorns erupting from a point, tilted outward (radius ~1.6, height ~2.6)
# =====================================================================================================================
def blade_ring(hooks=6, span_deg=62):
    bm = bmesh.new()
    SEG = 14
    for k in range(hooks):
        a0 = k * 2 * math.pi / hooks
        span = math.radians(span_deg)
        outer, inner = [], []
        for i in range(SEG + 1):
            f = i / SEG
            a = a0 + f * span
            ro = 0.66 + 0.34 * math.sin(math.pi / 2 * f)           # sweeps outward to the full radius at the tip
            w = 0.30 * (1 - f) ** 1.15                               # fat root -> needle tip
            outer.append(bm.verts.new((math.cos(a) * ro, math.sin(a) * ro, 0)))
            inner.append(bm.verts.new((math.cos(a) * (ro - w), math.sin(a) * (ro - w), 0)))
        for i in range(SEG):
            bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
    # hairline inner ring joining the roots (lit rim candidate)
    R0, R1, N = 0.60, 0.64, 36
    ro = [bm.verts.new((math.cos(i * 2 * math.pi / N) * R1, math.sin(i * 2 * math.pi / N) * R1, 0)) for i in range(N)]
    ri = [bm.verts.new((math.cos(i * 2 * math.pi / N) * R0, math.sin(i * 2 * math.pi / N) * R0, 0)) for i in range(N)]
    for i in range(N):
        bm.faces.new((ri[i], ri[(i + 1) % N], ro[(i + 1) % N], ro[i]))
    thicken(bm, 0.04)
    return bm


make("FX_BladeRing", blade_ring(), 64, 0)


def knife_profile(bm, prof):
    rings = []
    for z, wx, wy in prof:
        if wx == 0:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((wx, 0, z)), bm.verts.new((0, wy, z)), bm.verts.new((-wx, 0, z)), bm.verts.new((0, -wy, z))])
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            if len(a) == 1:
                bm.faces.new((a[0], b[(i + 1) % 4], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[(i + 1) % 4], b[0]))
            else:
                bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))


bm = bmesh.new()
knife_profile(bm, [(-0.62, 0.0, 0.0), (-0.58, 0.07, 0.07), (-0.36, 0.05, 0.05), (-0.30, 0.20, 0.06),   # pommel, grip, guard
                   (-0.22, 0.12, 0.05), (0.15, 0.17, 0.045), (0.55, 0.11, 0.03), (1.10, 0.0, 0.0)])     # blade -> needle tip
make("FX_VenomKnife", bm, 70, 0)

bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
spikes = [(1.0, 0.07), (0.34, 0.09), (0.78, 0.07), (0.30, 0.09), (0.92, 0.06), (0.36, 0.1), (0.66, 0.07), (0.32, 0.09),
          (1.0, 0.06), (0.30, 0.1), (0.72, 0.07), (0.34, 0.08), (0.86, 0.06), (0.30, 0.1)]
n = len(spikes)
ring = []
for i, (r, hw) in enumerate(spikes):
    a = i * 2 * math.pi / n
    ring.append((bm.verts.new((math.cos(a - hw) * 0.22, math.sin(a - hw) * 0.22, 0)),
                 bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)),
                 bm.verts.new((math.cos(a + hw) * 0.22, math.sin(a + hw) * 0.22, 0))))
for i in range(n):
    l, t, r_ = ring[i]
    bm.faces.new((c, l, t))
    bm.faces.new((c, t, r_))
    nxt = ring[(i + 1) % n][0]
    bm.faces.new((c, r_, nxt))
for k in range(6):                                    # detached shards flung outward between the spikes
    a = (k + 0.5) * 2 * math.pi / 6 + 0.1
    cx, cy = math.cos(a) * 1.18, math.sin(a) * 1.18
    p0 = bm.verts.new((cx + math.cos(a) * 0.2, cy + math.sin(a) * 0.2, 0))
    p1 = bm.verts.new((cx - math.sin(a) * 0.05, cy + math.cos(a) * 0.05, 0))
    p2 = bm.verts.new((cx + math.sin(a) * 0.05, cy - math.cos(a) * 0.05, 0))
    bm.faces.new((p0, p1, p2)) if False else bm.faces.new((p1, p0, p2))
thicken(bm, 0.03)
make("FX_VenomSplat", bm, 76, 0)

bm = bmesh.new()
thorns = [(0, 0, 2.6, 0.0, 0.34), (0.9, 0.0, 1.9, 22, 0.26), (-0.8, 0.3, 2.1, 24, 0.28), (0.3, -0.9, 1.7, 26, 0.24), (0.1, 0.95, 2.0, 21, 0.26),
          (1.15, 0.7, 1.4, 34, 0.2), (-1.1, -0.6, 1.5, 33, 0.2), (0.7, -1.0, 1.3, 36, 0.19), (-0.6, 1.1, 1.35, 35, 0.19)]
for (x, y, h, tilt, w) in thorns:
    ang = math.atan2(y, x) if (x or y) else 0
    base = [bm.verts.new((x + math.cos(i * math.pi / 2 + math.pi / 4) * w, y + math.sin(i * math.pi / 2 + math.pi / 4) * w, 0)) for i in range(4)]
    tx = x + math.cos(ang) * math.tan(math.radians(tilt)) * h
    ty = y + math.sin(ang) * math.tan(math.radians(tilt)) * h
    tip = bm.verts.new((tx, ty, h))
    for i in range(4):
        bm.faces.new((base[i], base[(i + 1) % 4], tip))
    bm.faces.new(base[::-1])
make("FX_Thorns", bm, 82, 0)

# ---- v2b (user 2026-12-03 "ปรับให้ครบทุกสกิล" + "เพิ่มแสงเพิ่มเอฟเฟค หลายๆชั้น 2.5 เท่า"): three more SHARP pieces
#   FX_Shards     (D1 Fade Step)   7 tall flat blades standing in a fan (a curtain of shadow knives), height 3-4.6, spread ~3.2 along X
#   FX_BladeTrail (B2 Tempo)       tapered S-curve swoosh with a serrated (sawtooth) edge, 6 long along -Y, flat in XY
#   FX_SpikeCrown (all impacts)    flat ring with 20 outward spikes (radius 1 = spike tips): the sharp shockwave, replaces round discs
bm = bmesh.new()
for (x, h, lean, w) in ((0.0, 4.6, 0, 0.30), (0.55, 3.8, 9, 0.26), (-0.55, 3.9, -9, 0.26), (1.1, 3.2, 17, 0.22), (-1.1, 3.3, -17, 0.22),
                        (1.6, 2.7, 25, 0.18), (-1.6, 2.8, -25, 0.18)):
    tx = x + math.tan(math.radians(lean)) * h * 0.55
    v = [bm.verts.new((x - w, 0, 0.0)), bm.verts.new((x + w, 0, 0.0)), bm.verts.new((x + w * 0.5, 0, h * 0.5)), bm.verts.new((x - w * 0.5, 0, h * 0.5))]
    tip = bm.verts.new((tx, 0, h))
    mid_l = bm.verts.new((x - w * 0.5 + (tx - x) * 0.5, 0, h * 0.5))
    mid_r = bm.verts.new((x + w * 0.5 + (tx - x) * 0.5, 0, h * 0.5))
    base_l, base_r = v[0], v[1]
    # lower quad + upper triangle (needle tip)
    bm.faces.new((base_l, base_r, mid_r, mid_l))
    bm.faces.new((mid_l, mid_r, tip))
thicken(bm, 0.08, "y")
make("FX_Shards", bm, 88, 0)

bm = bmesh.new()
N = 22
left, right = [], []
for i in range(N + 1):
    f = i / N
    y = -6.0 * f
    x = 0.55 * math.sin(f * math.pi * 1.6)
    w = 0.95 * (1 - f) ** 1.05 + 0.004
    tooth = 1.0 if i % 2 == 0 else 0.42                    # sawtooth edge
    left.append(bm.verts.new((x - w * tooth, y, 0)))
    right.append(bm.verts.new((x + w * tooth, y, 0)))
for i in range(N):
    bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
thicken(bm, 0.03)
make("FX_BladeTrail", bm, 94, 8)

bm = bmesh.new()
K = 20
inner_r, base_r = 0.74, 0.80
ring_in = [bm.verts.new((math.cos(i * 2 * math.pi / K) * inner_r, math.sin(i * 2 * math.pi / K) * inner_r, 0)) for i in range(K)]
ring_b = [bm.verts.new((math.cos(i * 2 * math.pi / K) * base_r, math.sin(i * 2 * math.pi / K) * base_r, 0)) for i in range(K)]
for i in range(K):
    bm.faces.new((ring_in[i], ring_in[(i + 1) % K], ring_b[(i + 1) % K], ring_b[i]))
    a = (i + 0.5) * 2 * math.pi / K
    tip_r = 1.0 if i % 2 == 0 else 0.9
    tip = bm.verts.new((math.cos(a) * tip_r, math.sin(a) * tip_r, 0))
    bm.faces.new((ring_b[i], ring_b[(i + 1) % K], tip))
thicken(bm, 0.03)
make("FX_SpikeCrown", bm, 100, 0)

# ---- preview camera + sun so the user can look at the whole kit
for o in list(scn.objects):
    if o.name.startswith("KitCam") or o.name.startswith("KitSun") or o.name == "KitGround":
        bpy.data.objects.remove(o, do_unlink=True)
cam = bpy.data.objects.new("KitCam", bpy.data.cameras.new("KitCam"))
scn.collection.objects.link(cam)
cam.location = (31, -26, 14)
cam.rotation_euler = (math.radians(66), 0, math.radians(14))
cam.data.lens = 38
scn.camera = cam
sun = bpy.data.objects.new("KitSun", bpy.data.lights.new("KitSun", "SUN"))
scn.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
sun.data.energy = 3.0
gm = bpy.data.meshes.new("KitGround")
g = bmesh.new()
g.faces.new([g.verts.new(p) for p in ((-10, -12, -0.3), (80, -12, -0.3), (80, 12, -0.3), (-10, 12, -0.3))])
g.to_mesh(gm)
g.free()
gob = bpy.data.objects.new("KitGround", gm)
scn.collection.objects.link(gob)
gob.data.materials.append(mat("SFX_Ground", (0.35, 0.42, 0.35)))
print("[DAGGER SKILL FX]", [o.name for o in coll.objects], "tris:", {o.name: len(o.data.polygons) for o in coll.objects})

if EXPORT:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for o in list(bpy.context.view_layer.objects):
        try:
            o.select_set(False)
        except Exception:
            pass
    saved = {o.name: o.location.copy() for o in coll.objects}
    for o in coll.objects:
        o.select_set(True)
        o.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, use_active_scene=True)
    for o in coll.objects:
        o.location = saved[o.name]
    print("[DAGGER SKILL FX] exported", OUT)
