"""
Aetherspire Online - Ember GREATSWORD (Berserker) SKILL VFX kit: LAVA + FLAME meshes (user 2026-12-06: "draw the lava floor properly in Blender").
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/greatsword_skill_fx_kit.py", encoding="utf-8").read())
Exports Assets/Blender/GreatswordSkillFX/GreatswordSkillFX.glb (one MeshPart per object, centred). Authored in STUDS.
Axes: flat meshes lie in the XY plane (normal +Z -> Roblox +Y); tall meshes run along +Z (-> Roblox +Y). Blender (x, y, z) -> Roblox (-x, z, y).

Design brief (anim-vfx-standard): the Greatsword is the BERSERKER - molten, heavy, rough; ember red/orange. Verb = CRUSH / BURN.
  FX_GsLavaPool     irregular molten pool r1: slightly domed glowing surface, wobbly edge (Magma Crusher floor, Leap Slam floor)
  FX_GsLavaCrust    ring of 16 chunky dark rock plates hugging the pool edge r0.9-1.15 (cooled crust, tint near black)
  FX_GsLavaCracks   9 branching glowing cracks radiating to r1.4 (flat, zig-zag, tapered)
  FX_GsLavaSpike    jagged lava / rock spire 4 tall, leaning, faceted (erupts from the floor)
  FX_GsLavaCluster  main spire + 5 leaning smaller ones (the big eruption under the target)
  FX_GsFlame        tall flame tongue 3.5 tall, S-curved, two crossed planes (rows of fire, pool fire)
  FX_GsFlameWall    11 flame tongues of varied height across 2 wide, 1 deep (Flame Wave front, scale in code)
  FX_GsChunk        small rough rock chunk r0.5 (debris thrown by every smash)
Thin parts get thickness (Roblox meshes are single-sided).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "GreatswordSkillFX", "GreatswordSkillFX.glb")
COLL = "GreatswordSkillFX"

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


M_LAVA = mat("GS_Lava", (1.0, 0.32, 0.05), 3.0)
M_HOT = mat("GS_Hot", (1.0, 0.7, 0.2), 4.0)
M_ROCK = mat("GS_Rock", (0.16, 0.07, 0.05), 0.15)

random.seed(26)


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
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        if axis == "z":
            v.co.z -= t
        else:
            v.co.y -= t


def loft(bm, rings, ox=0.0, oy=0.0, rot=0.0, scale=1.0):
    """rings = [(z, [(x, y), ...])] same vertex count per ring (one point = apex); closed caps; rot about Z; scale all"""
    c, s = math.cos(rot), math.sin(rot)
    def T(px, py, z):
        return (ox + (px * c - py * s) * scale, oy + (px * s + py * c) * scale, z * scale)
    vs = []
    for z, pts in rings:
        vs.append([bm.verts.new(T(p[0], p[1], z)) for p in pts])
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


def jring(r, n, jit=0.25, off=0.0, sx=1.0, sy=1.0, cx=0.0, cy=0.0):
    """irregular ring of n points, radius r with +-jit random"""
    return [(cx + sx * r * (1 + random.uniform(-jit, jit)) * math.cos(k * 2 * math.pi / n + off),
             cy + sy * r * (1 + random.uniform(-jit, jit)) * math.sin(k * 2 * math.pi / n + off)) for k in range(n)]


def strip(bm, pts, w0, w1, z=0.0):
    """flat tapered ribbon along a 2D polyline (width w0 at start -> w1 at end), in plane z"""
    L, R = [], []
    n = len(pts)
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1], 0))
        if d.length < 1e-6:
            d = Vector((1, 0, 0))
        d.normalize()
        nrm = Vector((-d.y, d.x, 0))
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        L.append(bm.verts.new((p[0] + nrm.x * w, p[1] + nrm.y * w, z)))
        R.append(bm.verts.new((p[0] - nrm.x * w, p[1] - nrm.y * w, z)))
    for i in range(n - 1):
        bm.faces.new((L[i], R[i], R[i + 1], L[i + 1]))


X = 0.0
STEP = 4.0


def place(name, bm, m, w=STEP):
    global X
    o = make(name, bm, X, m)
    X += w
    return o


# ------------------------------------------------------------ FX_GsLavaPool: wobbly molten pool, domed, with a lip
bm = bmesh.new()
N = 44
edge = []
for k in range(N):
    a = k * 2 * math.pi / N
    wob = 1 + 0.16 * math.sin(3 * a + 0.7) + 0.09 * math.sin(7 * a + 1.9) + random.uniform(-0.04, 0.04)
    edge.append((wob * math.cos(a), wob * math.sin(a)))
mid = [(0.62 * x * (1 + random.uniform(-0.05, 0.05)), 0.62 * y * (1 + random.uniform(-0.05, 0.05))) for x, y in edge]
core = [(0.28 * x, 0.28 * y) for x, y in edge]
loft_rings = [(0.0, edge), (0.06, mid), (0.1, core), (0.12, [(0.0, 0.0)])]
# build manually so the bottom cap is flat and the top is the dome
vs = [[bm.verts.new((p[0], p[1], z)) for p in pts] for z, pts in loft_rings]
for i in range(len(vs) - 1):
    a, b = vs[i], vs[i + 1]
    for k in range(N):
        k2 = (k + 1) % N
        if len(b) == 1:
            bm.faces.new((a[k], a[k2], b[0]))
        else:
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
bm.faces.new(list(reversed(vs[0])))
place("FX_GsLavaPool", bm, M_LAVA, 3.2)

# ------------------------------------------------------------ FX_GsLavaCrust: dark cooled rock plates round the edge
bm = bmesh.new()
for i in range(26):
    a = i * 2 * math.pi / 26 + random.uniform(-0.05, 0.05)
    r = 1.12 + random.uniform(-0.04, 0.1)
    h = random.uniform(0.1, 0.3)
    w = random.uniform(0.14, 0.24)
    ring0 = jring(w, 5, 0.22, random.uniform(0, 6), 1.5, 1.0)
    ring1 = [(x * 0.7, y * 0.7) for x, y in ring0]
    ring2 = [(x * 0.38, y * 0.38) for x, y in ring0]
    loft(bm, [(0.0, ring0), (h * 0.55, ring1), (h, ring2)], r * math.cos(a), r * math.sin(a), a + math.pi / 2)
place("FX_GsLavaCrust", bm, M_ROCK, 3.4)

# ------------------------------------------------------------ FX_GsLavaCracks: branching glowing cracks
bm = bmesh.new()


def crack(start, ang, length, w0, depth=0):
    pts = [start]
    x, y = start
    steps = 6
    for _ in range(steps):
        ang += random.uniform(-0.45, 0.45)
        x += math.cos(ang) * length / steps
        y += math.sin(ang) * length / steps
        pts.append((x, y))
    strip(bm, pts, w0, 0.025)
    if depth < 1:
        for t in (2, 4):
            if random.random() < 0.85:
                crack(pts[t], ang + random.choice((-1, 1)) * random.uniform(0.6, 1.1), length * 0.4, w0 * 0.6, depth + 1)


for k in range(9):
    crack((0.0, 0.0), k * 2 * math.pi / 9 + random.uniform(-0.2, 0.2), random.uniform(0.75, 0.98), 0.085)
thicken(bm, 0.02)
place("FX_GsLavaCracks", bm, M_HOT, 3.4)


# ------------------------------------------------------------ spikes
def spire(bm, ox, oy, h, r, lean, rot):
    """jagged faceted spire: wide jagged base, kinks half-way, sharp tip leaning toward +X (rotated by rot)"""
    n = 6
    off = random.uniform(0, 1)
    base = jring(r, n, 0.2, off)
    r1 = [(x * 0.78 + lean * 0.12, y * 0.78) for x, y in base]
    r2 = [(x * 0.52 + lean * 0.4, y * 0.52 + random.uniform(-0.08, 0.08)) for x, y in base]
    r3 = [(x * 0.26 + lean * 0.78, y * 0.26) for x, y in base]
    loft(bm, [(0.0, base), (h * 0.3, r1), (h * 0.62, r2), (h * 0.88, r3), (h, [(lean, 0.0)])], ox, oy, rot)


bm = bmesh.new()
spire(bm, 0, 0, 4.0, 0.55, 0.5, 0.0)
place("FX_GsLavaSpike", bm, M_LAVA, 2.4)

bm = bmesh.new()
spire(bm, 0, 0, 4.6, 0.6, 0.4, 0.3)
for k in range(5):
    a = k * 2 * math.pi / 5 + random.uniform(-0.2, 0.2)
    d = random.uniform(0.7, 1.05)
    spire(bm, d * math.cos(a), d * math.sin(a), random.uniform(1.8, 3.2), random.uniform(0.3, 0.42), 0.6, a)
place("FX_GsLavaCluster", bm, M_LAVA, 3.4)


# ------------------------------------------------------------ flames
def tongue(bm, cx, cy, h, w, sway, rot):
    """flat flame tongue: profile in the (x,z) plane around (cx,cy), width w, S-curved; thickened along y; rot about Z"""
    n = 14
    c, s = math.cos(rot), math.sin(rot)
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        z = h * t
        width = w * (math.sin(math.pi * min(1.0, t ** 0.55)) * (1 - 0.7 * t) + 0.02) * 0.32
        cxs = sway * math.sin(t * math.pi * 1.4) * t + sway * 0.8 * t * t
        for lst, sg in ((left, -1), (right, 1)):
            x = cxs + sg * width
            lst.append(bm.verts.new((cx + x * c, cy + x * s, z)))
    for i in range(n):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))


def two_sided(bm):
    # make the sheet double-sided by adding the reversed faces on offset-free duplicate verts
    geom = list(bm.faces)
    dup = bmesh.ops.duplicate(bm, geom=geom)
    newf = [g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)]
    bmesh.ops.reverse_faces(bm, faces=newf)


bm = bmesh.new()
tongue(bm, 0, 0, 3.5, 1.3, 0.35, 0.0)
tongue(bm, 0, 0, 3.0, 1.1, -0.3, math.pi / 2)
tongue(bm, 0, 0, 2.2, 0.9, 0.25, math.pi / 4)
two_sided(bm)
place("FX_GsFlame", bm, M_HOT, 2.6)

bm = bmesh.new()
for i in range(11):
    t = i / 10
    x = -1.0 + 2.0 * t
    y = -0.35 * math.sin(math.pi * t)           # the front of the wave bows toward -Y
    h = random.uniform(1.8, 3.0) * (0.7 + 0.5 * math.sin(math.pi * t))
    tongue(bm, x, y, h, random.uniform(0.5, 0.75), random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3))
    tongue(bm, x, y, h * 0.8, random.uniform(0.4, 0.6), random.uniform(-0.3, 0.3), math.pi / 2 + random.uniform(-0.3, 0.3))
two_sided(bm)
place("FX_GsFlameWall", bm, M_HOT, 4.6)

# ------------------------------------------------------------ rock chunk
bm = bmesh.new()
a = jring(0.5, 6, 0.28, 0.3)
loft(bm, [(-0.3, [(x * 0.55, y * 0.55) for x, y in a]), (0.0, a), (0.28, [(x * 0.6, y * 0.6) for x, y in a]), (0.45, [(x * 0.2, y * 0.2) for x, y in a])])
place("FX_GsChunk", bm, M_ROCK, 1.6)

print("[GS SKILL FX]", [(o.name, len(o.data.polygons)) for o in coll.objects])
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
print("[GS SKILL FX] exported", OUT)
