"""
Aetherspire Online - Dawnguard Sword & Shield SKILL VFX kit (user 2026-12-05: "VFX too little vs dagger; defense = a dome round the body,
not spinning plates; draw more in Blender").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sws_skill_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/SwsSkillFX/SwsSkillFX.glb (one MeshPart per object, centred). Authored in STUDS.
Axes: flat meshes lie in the XY plane (normal +Z -> Roblox +Y), pointing / convex toward Blender -Y (= Roblox -Z = LookVector);
long meshes run along +Z (-> Roblox +Y). Blender (x, y, z) -> Roblox (-x, z, y).

Design brief (anim-vfx-standard; sword & shield = holy WARDEN: light blades, guard domes, crowns, wings - never the dagger's shards):
  FX_SwsDome       radius 1 geodesic dome: 320 faceted panels with gaps (the barrier skin, play translucent)
  FX_SwsDomeFrame  radius 1 rib frame of the same dome (the bright lattice, play brighter)
  FX_SwsHeater     heater shield, raised rim + cross emblem, 1.3 tall, plane XY facing +Z (charge / bash hero)
  FX_SwsSpinSlash  300 deg tapered light band r1, wide at the leading edge (Sanctified Cleave: the sword's spin)
  FX_SwsSword      sword of light 7 long, tip +Z, crossguard + grip (Radiant Smite falling blade, Consecration planted blade)
  FX_SwsBeam       8-point star light column 8 tall, tapered top (pillars of light)
  FX_SwsCrown      ring r1 with 18 upward spikes 0.35-0.6 (Bastion Slam crown, dome base, ground shock)
  FX_SwsFan        45 deg fan, apex at origin, 7 radial blades + rim, r1, toward -Y (Consecration ground)
  FX_SwsFanGlow    the filled 45 deg sector (faint under-glow of the fan)
  FX_SwsWings      pair of feathered wings in the XZ plane, normal along Y (Second Wind / Hold the Line back wings)
  FX_SwsChevron    3 stacked chevrons >>> pointing -Y (Shield Charge speed trail)
  FX_SwsRuneRing   flat ring r1 with 12 inner diamonds + 12 outer ticks (buff ground circle)
Thin parts get thickness so they render from both sides (Roblox meshes are single-sided).
"""
import bpy, bmesh, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "SwsSkillFX", "SwsSkillFX.glb")
COLL = "SwsSkillFX"

scn = bpy.data.scenes.get(COLL) or bpy.data.scenes.new(COLL)
bpy.context.window.scene = scn
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)


def mat(name, rgb, emit=1.4):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
            break
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


M_GOLD = mat("SK_Gold", (1.0, 0.76, 0.28))
M_ICE = mat("SK_Ice", (0.75, 0.88, 1.0))
M_SILVER = mat("SK_Silver", (0.85, 0.9, 0.98))
M_AMBER = mat("SK_Amber", (1.0, 0.6, 0.15))
M_WHITE = mat("SK_White", (1.0, 0.98, 0.9))


def make(name, bm, x, m):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def thicken(bm, t, axis="z"):
    """give a flat sheet thickness (single-sided meshes): extrude the whole sheet along -axis"""
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        if axis == "z":
            v.co.z -= t
        elif axis == "y":
            v.co.y -= t
        else:
            v.co.x -= t


def loft(bm, rings, ox=0.0, oy=0.0, rot=0.0):
    """rings = [(z, [(x, y), ...])] each ring the same vertex count (a one-point list = apex); closed caps"""
    vs = []
    for z, pts in rings:
        if len(pts) == 1:
            vs.append([bm.verts.new((ox + pts[0][0], oy + pts[0][1], z))])
        else:
            vs.append([bm.verts.new((ox + p[0], oy + p[1], z)) for p in pts])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        n = max(len(a), len(b))
        for k in range(n):
            k2 = (k + 1) % n
            if len(a) == 1:
                bm.faces.new((a[0], b[k2], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k2], b[0]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
    if len(vs[0]) > 1:
        bm.faces.new(list(reversed(vs[0])))
    if len(vs[-1]) > 1:
        bm.faces.new(vs[-1])


def circ(r, n=4, rx=1.0, ry=1.0, off=None):
    off = math.pi / n if off is None else off
    return [(r * rx * math.cos(k * 2 * math.pi / n + off), r * ry * math.sin(k * 2 * math.pi / n + off)) for k in range(n)]


def box(bm, c, s):
    """axis box centre c, size s"""
    x, y, z = c
    sx, sy, sz = s[0] / 2, s[1] / 2, s[2] / 2
    v = [bm.verts.new((x + a * sx, y + b * sy, z + d * sz)) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f])


def beam(bm, p0, p1, w):
    """square prism from p0 to p1, side w"""
    d = (Vector(p1) - Vector(p0))
    L = d.length
    if L < 1e-6:
        return
    z = d / L
    a = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    x = z.cross(a).normalized()
    y = z.cross(x).normalized()
    vs = []
    for p in (p0, p1):
        vs.append([bm.verts.new(Vector(p) + x * (sx * w / 2) + y * (sy * w / 2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((vs[0][k], vs[0][k2], vs[1][k2], vs[1][k]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[1])


X = 0.0
STEP = 4.5
objs = []


def place(name, bm, m, w=STEP):
    global X
    o = make(name, bm, X, m)
    objs.append(o)
    X += w


# ---------------------------------------------------------------- FX_SwsDome / FX_SwsDomeFrame
ico = bmesh.new()
bmesh.ops.create_icosphere(ico, subdivisions=2, radius=1.0)
dome = bmesh.new()
frame = bmesh.new()
for f in ico.faces:
    c = f.calc_center_median()
    outer, inner = [], []
    for v in f.verts:
        p = c + (v.co - c) * 0.84
        outer.append(dome.verts.new(p.normalized() * 1.0))
        inner.append(dome.verts.new(p.normalized() * 0.965))
    dome.faces.new(outer)
    dome.faces.new(list(reversed(inner)))
    for k in range(3):
        k2 = (k + 1) % 3
        dome.faces.new((outer[k], inner[k], inner[k2], outer[k2]))
seen = set()
for e in ico.edges:
    key = tuple(sorted((e.verts[0].index, e.verts[1].index)))
    if key in seen:
        continue
    seen.add(key)
    beam(frame, e.verts[0].co * 1.004, e.verts[1].co * 1.004, 0.02)
ico.free()
place("FX_SwsDome", dome, M_ICE, 3.2)
place("FX_SwsDomeFrame", frame, M_GOLD, 3.2)

# ---------------------------------------------------------------- FX_SwsHeater
W, H = 0.5, 0.65
right = []
for k in range(0, 11):
    t = k / 10
    x = W if t < 0.35 else W * (1 - ((t - 0.35) / 0.65) ** 2)
    right.append((x, H - t * 2 * H))
outline = [(-W, H)] + right[:-1] + [(0.0, -H)] + [(-x, y) for x, y in reversed(right[1:-1])]
clean = [outline[0]]
for p in outline[1:]:
    if (p[0] - clean[-1][0]) ** 2 + (p[1] - clean[-1][1]) ** 2 > 1e-5:
        clean.append(p)
outline = clean
bm = bmesh.new()
cx, cy = 0.0, 0.02
inner = [(cx + (x - cx) * 0.78, cy + (y - cy) * 0.78) for x, y in outline]
ov = [bm.verts.new((x, y, 0.0)) for x, y in outline]
iv = [bm.verts.new((x, y, 0.0)) for x, y in inner]
n = len(outline)
for k in range(n):
    k2 = (k + 1) % n
    bm.faces.new((ov[k], ov[k2], iv[k2], iv[k]))
rim = list(bm.faces)
ext = bmesh.ops.extrude_face_region(bm, geom=rim)
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.z += 0.1
fv = [bm.verts.new((x, y, 0.0)) for x, y in inner]
c = bm.verts.new((cx, cy, 0.0))
for k in range(n):
    bm.faces.new((c, fv[(k + 1) % n], fv[k]))
bm.normal_update()
fld = [f for f in bm.faces if all(abs(v.co.z) < 1e-6 for v in f.verts) and any(v == c for v in f.verts)]
ext2 = bmesh.ops.extrude_face_region(bm, geom=fld)
for v in [g for g in ext2["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.z += 0.04
box(bm, (0, 0.06, 0.07), (0.1, 0.62, 0.07))
box(bm, (0, 0.2, 0.07), (0.46, 0.1, 0.07))
place("FX_SwsHeater", bm, M_GOLD, 2.2)

# ---------------------------------------------------------------- FX_SwsSpinSlash : 300 deg band, convex outward, wide at the leading end
bm = bmesh.new()
N = 60
span = math.radians(300)
a0 = math.radians(-60)
top, bot = [], []
for i in range(N + 1):
    f = i / N
    a = a0 + span * f
    w = 0.34 * (math.sin(math.pi * min(1.0, f ** 0.75)) ** 0.8) * (0.35 + 0.65 * f) + 0.004
    top.append(bm.verts.new((math.cos(a), math.sin(a), 0)))
    bot.append(bm.verts.new((math.cos(a) * (1 - w), math.sin(a) * (1 - w), 0)))
for i in range(N):
    bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
thicken(bm, 0.04)
place("FX_SwsSpinSlash", bm, M_GOLD, 2.8)

# ---------------------------------------------------------------- FX_SwsSword (tip +Z)
bm = bmesh.new()
rings = []
for z, rx, ry in ((0.0, 0.2, 0.05), (0.15, 0.34, 0.07), (4.9, 0.31, 0.06), (5.9, 0.16, 0.035), (6.3, 0.0, 0.0)):
    rings.append((z, circ(1.0, 4, rx, ry, off=0.0) if rx > 0 else [(0, 0)]))
loft(bm, rings)
box(bm, (0, 0, -0.1), (1.9, 0.16, 0.15))   # crossguard
for sgn in (-1, 1):
    box(bm, (sgn * 0.98, 0, -0.1), (0.2, 0.22, 0.26))
loft(bm, [(-1.15, circ(0.075, 4)), (-0.15, circ(0.075, 4))])  # grip
bm2 = bm
place("FX_SwsSword", bm2, M_WHITE, 3.0)

# ---------------------------------------------------------------- FX_SwsBeam (8-point star column, height 8)
bm = bmesh.new()


def star(r_out, r_in, n=8):
    pts = []
    for k in range(n * 2):
        r = r_out if k % 2 == 0 else r_in
        a = k * math.pi / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


loft(bm, [(0.0, star(0.75, 0.3)), (0.4, star(0.6, 0.26)), (3.5, star(0.42, 0.2)), (7.2, star(0.22, 0.12)), (8.0, [(0, 0)])])
place("FX_SwsBeam", bm, M_WHITE, 2.4)

# ---------------------------------------------------------------- FX_SwsCrown (ring + 18 spikes up)
bm = bmesh.new()
SEG = 72
band = []
for k in range(SEG):
    a = k * 2 * math.pi / SEG
    band.append((math.cos(a), math.sin(a)))
lo = [bm.verts.new((x * 0.94, y * 0.94, 0)) for x, y in band]
hi = [bm.verts.new((x * 1.0, y * 1.0, 0)) for x, y in band]
for k in range(SEG):
    k2 = (k + 1) % SEG
    bm.faces.new((lo[k], lo[k2], hi[k2], hi[k]))
thicken(bm, 0.12)
SP = 18
for k in range(SP):
    a = (k + 0.5) * 2 * math.pi / SP
    h = 0.6 if k % 2 == 0 else 0.34
    ca, sa = math.cos(a), math.sin(a)
    # leaning-out triangular spike: base square r .06 at the band, apex slightly outward
    base = [(ca * 0.97 + (-sa) * s1 * 0.07 + ca * s2 * 0.03, sa * 0.97 + ca * s1 * 0.07 + sa * s2 * 0.03) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    loft(bm, [(0.0, base), (h, [(ca * 1.0 + ca * 0.1 * h, sa * 1.0 + sa * 0.1 * h)])])
place("FX_SwsCrown", bm, M_GOLD, 2.6)

# ---------------------------------------------------------------- FX_SwsFan / FX_SwsFanGlow (apex origin, toward -Y, 45 deg)
HALF = math.radians(22.5)
bm = bmesh.new()
steps = 14
for i in range(steps):
    t0 = -HALF + 2 * HALF * i / steps
    t1 = -HALF + 2 * HALF * (i + 1) / steps
    P = lambda t, r: (math.sin(t) * r, -math.cos(t) * r, 0)
    bm.faces.new((bm.verts.new(P(t0, 0.93)), bm.verts.new(P(t1, 0.93)), bm.verts.new(P(t1, 1.0)), bm.verts.new(P(t0, 1.0))))
for k in range(7):
    t = -HALF + 2 * HALF * k / 6
    t *= 0.96
    w = 0.026 if k % 2 == 0 else 0.016
    r1 = 0.97 if k % 2 == 0 else 0.7
    tip = (math.sin(t) * r1, -math.cos(t) * r1, 0)
    b1 = (math.sin(t) * 0.12 + math.cos(t) * w, -math.cos(t) * 0.12 + math.sin(t) * w, 0)
    b2 = (math.sin(t) * 0.12 - math.cos(t) * w, -math.cos(t) * 0.12 - math.sin(t) * w, 0)
    bm.faces.new((bm.verts.new(b1), bm.verts.new(b2), bm.verts.new(tip)))
thicken(bm, 0.03)
place("FX_SwsFan", bm, M_AMBER, 2.0)
bm = bmesh.new()
c = bm.verts.new((0, 0, 0))
prev = None
for i in range(steps + 1):
    t = -HALF + 2 * HALF * i / steps
    v = bm.verts.new((math.sin(t), -math.cos(t), 0))
    if prev:
        bm.faces.new((c, v, prev))
    prev = v
thicken(bm, 0.02)
place("FX_SwsFanGlow", bm, M_AMBER, 2.0)

# ---------------------------------------------------------------- FX_SwsWings (XZ plane, normal Y)


def feather(bm, length, width, bend, rot, ox=0.0, oz=0.0):
    N = 12
    left, right, spine = [], [], []
    for i in range(N + 1):
        f = i / N
        z = length * f
        x = bend * f * f * length * 0.3
        w = width * math.sin(math.pi * min(1.0, f * 1.1) ** 0.8) ** 0.9
        bite = 0.3 * max(0.0, math.sin(f * 14)) ** 2 if 0.3 < f < 0.96 else 0.0
        left.append((x - max(0.004, w * (1 - bite)), z))
        right.append((x + max(0.004, w * (1 - 0.8 * bite)), z))
        spine.append((x, z))

    def T(p):
        x, z = p
        c, s = math.cos(rot), math.sin(rot)
        return (ox + x * c - z * s, 0.0, oz + x * s + z * c)

    L = [bm.verts.new(T(p)) for p in left]
    R = [bm.verts.new(T(p)) for p in right]
    S = [bm.verts.new(T(p)) for p in spine]
    for i in range(N):
        bm.faces.new((L[i], L[i + 1], S[i + 1], S[i]))
        bm.faces.new((S[i], S[i + 1], R[i + 1], R[i]))


bm = bmesh.new()
for side in (1, -1):
    for k in range(8):
        ang = math.radians(18 + k * 11.5)       # from near-vertical (top feather) sweeping outward and down
        ln = 4.0 - 0.28 * k if k < 5 else 3.0 - 0.1 * (k - 4)
        feather(bm, ln, 0.26 - 0.01 * k, -side * 0.6, -side * ang, ox=side * 0.1)
# root tuft
thicken(bm, 0.03, "y")
place("FX_SwsWings", bm, M_GOLD, 9.5)

# ---------------------------------------------------------------- FX_SwsChevron (3 chevrons pointing -Y)
bm = bmesh.new()
for i in range(3):
    y = -0.55 * i
    s = 1.0 - 0.18 * i
    pts = [(-0.9 * s, y + 0.65 * s), (0.0, y - 0.15 * s), (0.9 * s, y + 0.65 * s), (0.9 * s, y + 0.42 * s), (0.0, y - 0.45 * s), (-0.9 * s, y + 0.42 * s)]
    # the chevron points -Y (toward the look direction)
    v = [bm.verts.new((px, py, 0)) for px, py in pts]
    bm.faces.new((v[0], v[1], v[4], v[5]))
    bm.faces.new((v[1], v[2], v[3], v[4]))
thicken(bm, 0.03)
place("FX_SwsChevron", bm, M_GOLD, 3.0)

# ---------------------------------------------------------------- FX_SwsRuneRing
bm = bmesh.new()
SEG = 72
for k in range(SEG):
    a0_, a1_ = k * 2 * math.pi / SEG, (k + 1) * 2 * math.pi / SEG
    bm.faces.new((bm.verts.new((math.cos(a0_) * 0.9, math.sin(a0_) * 0.9, 0)), bm.verts.new((math.cos(a1_) * 0.9, math.sin(a1_) * 0.9, 0)),
                  bm.verts.new((math.cos(a1_), math.sin(a1_), 0)), bm.verts.new((math.cos(a0_), math.sin(a0_), 0))))
for k in range(12):
    a = k * math.pi / 6
    ca, sa = math.cos(a), math.sin(a)
    # inner diamond
    c_ = 0.74
    dpts = [(ca * (c_ + 0.07), sa * (c_ + 0.07)), (ca * c_ - sa * 0.04, sa * c_ + ca * 0.04), (ca * (c_ - 0.07), sa * (c_ - 0.07)), (ca * c_ + sa * 0.04, sa * c_ - ca * 0.04)]
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in dpts])
    # outer tick
    ta = a + math.pi / 12
    cb, sb = math.cos(ta), math.sin(ta)
    tp = [(cb * 1.03 - sb * 0.025, sb * 1.03 + cb * 0.025), (cb * 1.03 + sb * 0.025, sb * 1.03 - cb * 0.025), (cb * 1.16, sb * 1.16)]
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in tp])
thicken(bm, 0.03)
place("FX_SwsRuneRing", bm, M_SILVER, 3.4)

# ----------------------------------------------------------------
print("[SWS SKILL FX]", [(o.name, len(o.data.polygons)) for o in coll.objects])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for o in list(bpy.context.view_layer.objects):
    try:
        o.select_set(False)
    except Exception:
        pass
bpy.context.view_layer.update()
for o in coll.objects:
    try:
        o.select_set(True)
    except Exception as e:
        print("select failed", o.name, e)
saved = {o.name: o.location.copy() for o in coll.objects}
for o in coll.objects:
    o.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[SWS SKILL FX] exported", OUT)
