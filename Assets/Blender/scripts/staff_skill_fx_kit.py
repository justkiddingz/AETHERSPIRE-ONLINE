"""
Aetherspire Online - Aether STAFF (Mage) SKILL VFX kit (user 2026-12-05: "simple VFX not pretty, draw cool meshes"). Arcane / frost crystal language
(facets, shards, runes), never the sword's holy blades or the dagger's shards.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/staff_skill_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/StaffSkillFX/StaffSkillFX.glb (one MeshPart per object, centred). Authored in STUDS.
Axes: flat meshes lie in the XY plane (normal +Z -> Roblox +Y); long meshes run along +Z (-> Roblox +Y); Blender (x,y,z) -> Roblox (-x,z,y).
  FX_StfRune        flat sigil: outer ring + hexagram + 12 ticks r1 (ground circle of every cast, tint cyan)
  FX_StfRuneInner   flat inner glyph ring r1: 6 diamonds + triangle (counter-rotating layer)
  FX_StfCrystal     faceted hex crystal 3.8 tall (ice spikes, ground eruptions)
  FX_StfCluster     main crystal + 4 leaning ones (Glacial Slam / Comet impact growth)
  FX_StfOrb         faceted core ball r1 (Aether Orb heart)
  FX_StfOrbShell    spiked star ball r1.7 (Aether Orb halo, comet halo)
  FX_StfNeedle      long hex needle 6 with tail fins, tip +Z (Rime Needle)
  FX_StfComet       rocky crystal head r1.4 at z=0, ribbed tail to z=-14, back crystals, head toward +Z
  FX_StfDome        faceted half dome r1, double-sided panels with gaps (Frost Barrier skin)
  FX_StfDomeFrame   the rib lattice of the same dome
  FX_StfCrown       ring r1 with 14 outward-leaning spikes (shock crown)
  FX_StfShackle     ring r1 with 9 inward-leaning tall spikes (Ice Shackle cage)
  FX_StfFlake       flat 6-arm snowflake r1 (Blizzard sigil, falling flakes)
  FX_StfPortal      flat warp portal r1: ring + 3 curved blades (stand it up in code)
  FX_StfPillar      12-point star light column 7 tall (warp / release pillar)
"""
import os
_t = open(os.path.join(os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"), "Assets", "Blender", "scripts", "sws_skill_fx_kit.py"), encoding="utf-8").read()
_pre = _t[:_t.index("X = 0.0\nSTEP")]
_pre = _pre.replace('"SwsSkillFX", "SwsSkillFX.glb"', '"StaffSkillFX", "StaffSkillFX.glb"').replace('COLL = "SwsSkillFX"', 'COLL = "StaffSkillFX"')
exec(_pre)
import random
from mathutils import Matrix

M_ARC = mat("SF_Arc", (0.55, 0.9, 1.0))
X = 0.0
STEP = 5.0


def place(name, bm, m=None, w=STEP):
    global X
    o = make(name, bm, X, m or M_ARC)
    X += w
    return o


def rz(p, a):
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def loftM(bm, rings, M=None):
    """like loft but every point goes through matrix M"""
    M = M or Matrix.Identity(4)
    vs = []
    for z, pts in rings:
        if len(pts) == 1:
            vs.append([bm.verts.new(M @ Vector((pts[0][0], pts[0][1], z)))])
        else:
            vs.append([bm.verts.new(M @ Vector((p[0], p[1], z))) for p in pts])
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


def crystal(bm, r=0.5, h=3.8, lean=(0, 0), at=(0, 0, 0), twist=0.3, sides=6):
    """faceted hex crystal: wide base, a shoulder, a long tapering body, pointed tip"""
    M = Matrix.Translation(at) @ Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Y")
    rings = [(0.0, circ(r * 0.85, sides, off=0.0)), (h * 0.12, circ(r, sides, off=twist * 0.3)), (h * 0.62, circ(r * 0.72, sides, off=twist)),
             (h * 0.9, circ(r * 0.36, sides, off=twist * 1.2)), (h, [(0, 0)])]
    loftM(bm, rings, M)


def band(bm, r0, r1, a0, a1, n=48):
    """flat annular strip in XY (z = 0)"""
    outer, inner = [], []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        outer.append(bm.verts.new((r1 * math.cos(a), r1 * math.sin(a), 0)))
        inner.append(bm.verts.new((r0 * math.cos(a), r0 * math.sin(a), 0)))
    for k in range(n):
        bm.faces.new((inner[k], inner[k + 1], outer[k + 1], outer[k]))


def poly(bm, pts):
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])


def flatbeam(bm, p0, p1, w):
    d = Vector((p1[0] - p0[0], p1[1] - p0[1]))
    L = d.length
    if L < 1e-6:
        return
    n = Vector((-d.y, d.x)) / L * (w / 2)
    poly(bm, [(p0[0] + n.x, p0[1] + n.y), (p1[0] + n.x, p1[1] + n.y), (p1[0] - n.x, p1[1] - n.y), (p0[0] - n.x, p0[1] - n.y)])


# ---------------------------------------------------------------- FX_StfRune
bm = bmesh.new()
band(bm, 0.93, 1.0, 0, 2 * math.pi, 72)
band(bm, 0.74, 0.78, 0, 2 * math.pi, 72)
hexpts = [(0.78 * math.cos(k * math.pi / 3 + math.pi / 2), 0.78 * math.sin(k * math.pi / 3 + math.pi / 2)) for k in range(6)]
for k in range(6):  # hexagram = two triangles
    flatbeam(bm, hexpts[k], hexpts[(k + 2) % 6], 0.035)
for k in range(12):  # outer ticks
    a = k * math.pi / 6
    poly(bm, [(0.80 * math.cos(a - 0.04), 0.80 * math.sin(a - 0.04)), (0.93 * math.cos(a - 0.025), 0.93 * math.sin(a - 0.025)),
              (0.93 * math.cos(a + 0.025), 0.93 * math.sin(a + 0.025)), (0.80 * math.cos(a + 0.04), 0.80 * math.sin(a + 0.04))])
thicken(bm, 0.03)
place("FX_StfRune", bm, w=2.6)

# ---------------------------------------------------------------- FX_StfRuneInner
bm = bmesh.new()
band(bm, 0.9, 0.96, 0, 2 * math.pi, 72)
for k in range(6):
    a = k * math.pi / 3
    c = (0.7 * math.cos(a), 0.7 * math.sin(a))
    poly(bm, [(c[0] + 0.14 * math.cos(a), c[1] + 0.14 * math.sin(a)), (c[0] - 0.08 * math.sin(a), c[1] + 0.08 * math.cos(a)),
              (c[0] - 0.14 * math.cos(a), c[1] - 0.14 * math.sin(a)), (c[0] + 0.08 * math.sin(a), c[1] - 0.08 * math.cos(a))])
tri = [(0.5 * math.cos(k * 2 * math.pi / 3 + math.pi / 2), 0.5 * math.sin(k * 2 * math.pi / 3 + math.pi / 2)) for k in range(3)]
for k in range(3):
    flatbeam(bm, tri[k], tri[(k + 1) % 3], 0.04)
thicken(bm, 0.03)
place("FX_StfRuneInner", bm, w=2.6)

# ---------------------------------------------------------------- FX_StfCrystal / FX_StfCluster
bm = bmesh.new()
crystal(bm, 0.5, 3.8)
place("FX_StfCrystal", bm, w=2.0)
bm = bmesh.new()
crystal(bm, 0.55, 4.2)
for ang, lean, h, r in ((0.3, 0.42, 2.8, 0.34), (2.1, 0.5, 2.4, 0.3), (3.6, 0.38, 3.0, 0.32), (5.0, 0.55, 2.0, 0.26)):
    crystal(bm, r, h, lean=(-lean * math.sin(ang), lean * math.cos(ang)), at=(0.55 * math.cos(ang), 0.55 * math.sin(ang), 0), twist=ang)
place("FX_StfCluster", bm, w=3.0)

# ---------------------------------------------------------------- FX_StfOrb / FX_StfOrbShell
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
place("FX_StfOrb", bm, w=3.5)
bm = bmesh.new()
ico = bmesh.new()
bmesh.ops.create_icosphere(ico, subdivisions=1, radius=1.0)
for f in ico.faces:
    c = f.calc_center_median()
    n = f.normal
    base = [bm.verts.new(v.co * 0.95) for v in f.verts]
    ap = bm.verts.new(c + n * (0.75 if f.index % 3 else 0.45))
    for k in range(3):
        bm.faces.new((base[k], base[(k + 1) % 3], ap))
    bm.faces.new(list(reversed(base)))
ico.free()
place("FX_StfOrbShell", bm, w=4.5)

# ---------------------------------------------------------------- FX_StfNeedle
bm = bmesh.new()
hexr = lambda r, off=0.0: circ(r, 6, off=off)
loftM(bm, [(-3.0, [(0, 0)]), (-2.6, hexr(0.2)), (-0.5, hexr(0.3, 0.2)), (2.0, hexr(0.2, 0.4)), (3.0, [(0, 0)])])
for k in range(3):
    a = k * 2 * math.pi / 3
    p0, p1, p2 = rz((0.15, 0, -1.0), a), rz((0.72, 0, -2.9), a), rz((0.15, 0, -2.6), a)
    q = [bm.verts.new(p) for p in (p0, p1, p2)]
    bm.faces.new(q)
    bm.faces.new(list(reversed([bm.verts.new(v.co + Vector((0, 0, 0.0001))) for v in q])))
place("FX_StfNeedle", bm, w=2.2)

# ---------------------------------------------------------------- FX_StfComet
bm = bmesh.new()
random.seed(7)
h = bmesh.new()
bmesh.ops.create_icosphere(h, subdivisions=1, radius=1.4)
for v in h.verts:
    v.co *= 0.82 + random.random() * 0.36
    v.co.z += 0.0
mh = bpy.data.meshes.new("tmp")
h.to_mesh(mh)
h.free()
vm = {}
for p in mh.polygons:
    vv = [bm.verts.new(mh.vertices[i].co) for i in p.vertices]
    bm.faces.new(vv)
bpy.data.meshes.remove(mh)
rings = [(-0.4, circ(1.2, 8)), (-3.0, circ(1.6, 8, off=0.2)), (-6.0, circ(1.0, 8, off=0.4)), (-9.5, circ(0.8, 8, off=0.6)), (-14.0, [(0, 0)])]
tmp = bmesh.new()
loftM(tmp, rings)
for f in list(tmp.faces):
    if len(f.verts) == 8:
        continue
    bm.faces.new([bm.verts.new(v.co) for v in f.verts])
tmp.free()
for k in range(6):
    a = k * math.pi / 3 + 0.3
    crystal(bm, 0.28, 2.6, lean=(math.pi - 0.5 * math.sin(a), 0.5 * math.cos(a)), at=(1.0 * math.cos(a), 1.0 * math.sin(a), -0.2), twist=a)
place("FX_StfComet", bm, w=4.0)

# ---------------------------------------------------------------- FX_StfDome / FX_StfDomeFrame
ico = bmesh.new()
bmesh.ops.create_icosphere(ico, subdivisions=2, radius=1.0)
bm = bmesh.new()
fr = bmesh.new()
for f in ico.faces:
    c = f.calc_center_median()
    if c.z < 0.05:
        continue
    o = [bm.verts.new(c + (v.co - c) * 0.88) for v in f.verts]
    i2 = [bm.verts.new((c + (v.co - c) * 0.88) * 0.965) for v in f.verts]
    bm.faces.new(o)
    bm.faces.new(list(reversed(i2)))
for e in ico.edges:
    a, b = e.verts[0].co, e.verts[1].co
    if (a.z + b.z) / 2 < 0.02:
        continue
    beam(fr, a, b, 0.03)
ico.free()
place("FX_StfDome", bm, w=3.0)
place("FX_StfDomeFrame", fr, w=3.0)

# ---------------------------------------------------------------- FX_StfCrown / FX_StfShackle
bm = bmesh.new()
band(bm, 0.9, 1.0, 0, 2 * math.pi, 60)
thicken(bm, 0.06)
for k in range(14):
    a = k * 2 * math.pi / 14
    hh = 0.6 + 0.6 * ((k * 7) % 5) / 4
    crystal(bm, 0.11, hh, lean=(-0.35 * math.sin(a), 0.35 * math.cos(a)), at=(0.95 * math.cos(a), 0.95 * math.sin(a), 0), twist=a)
place("FX_StfCrown", bm, w=3.0)
bm = bmesh.new()
band(bm, 0.9, 1.0, 0, 2 * math.pi, 60)
thicken(bm, 0.06)
for k in range(9):
    a = k * 2 * math.pi / 9
    crystal(bm, 0.14, 1.3 + 0.35 * ((k * 5) % 3) / 2, lean=(0.5 * math.sin(a), -0.5 * math.cos(a)), at=(1.0 * math.cos(a), 1.0 * math.sin(a), 0), twist=a)
place("FX_StfShackle", bm, w=3.0)

# ---------------------------------------------------------------- FX_StfFlake
bm = bmesh.new()
for k in range(6):
    a = k * math.pi / 3
    tip = (math.cos(a), math.sin(a))
    flatbeam(bm, (0, 0), tip, 0.07)
    for f, (s, ln) in enumerate(((0.45, 0.32), (0.72, 0.22))):
        for sg in (-1, 1):
            b = (tip[0] * s, tip[1] * s)
            e = (b[0] + ln * math.cos(a + sg * 0.9), b[1] + ln * math.sin(a + sg * 0.9))
            flatbeam(bm, b, e, 0.055)
    poly(bm, [(0.1 * math.cos(a), 0.1 * math.sin(a)), (0.1 * math.cos(a + math.pi / 6) * 1.4, 0.1 * math.sin(a + math.pi / 6) * 1.4),
              (0.1 * math.cos(a + math.pi / 3), 0.1 * math.sin(a + math.pi / 3))])
thicken(bm, 0.03)
place("FX_StfFlake", bm, w=2.6)

# ---------------------------------------------------------------- FX_StfPortal
bm = bmesh.new()
band(bm, 0.88, 1.0, 0, 2 * math.pi, 72)
for k in range(3):
    a0 = k * 2 * math.pi / 3
    n = 18
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        r = 0.2 + 0.66 * t
        a = a0 + t * 1.6
        w = 0.17 * math.sin(math.pi * t) + 0.02
        outer.append(bm.verts.new(((r + w) * math.cos(a), (r + w) * math.sin(a), 0)))
        inner.append(bm.verts.new(((r - w) * math.cos(a), (r - w) * math.sin(a), 0)))
    for i in range(n):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
thicken(bm, 0.03)
place("FX_StfPortal", bm, w=2.6)

# ---------------------------------------------------------------- FX_StfPillar
bm = bmesh.new()
def starring(r_out, r_in, n=12):
    return [((r_out if k % 2 == 0 else r_in) * math.cos(k * math.pi / n * 1.0), (r_out if k % 2 == 0 else r_in) * math.sin(k * math.pi / n * 1.0)) for k in range(2 * n)]
loftM(bm, [(0.0, starring(0.9, 0.35)), (1.5, starring(0.75, 0.3)), (5.0, starring(0.45, 0.18)), (7.0, [(0, 0)])])
place("FX_StfPillar", bm, w=2.6)

print("[STAFF SKILL FX]", [(o.name, len(o.data.polygons)) for o in coll.objects])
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
print("[STAFF SKILL FX] exported", OUT)
