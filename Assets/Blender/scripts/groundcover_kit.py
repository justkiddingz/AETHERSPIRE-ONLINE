"""
Aetherspire Online - ground cover kit (replaces Roblox Terrain grass decoration, user 2026-12-01).
Small faceted low-poly pieces scattered over the grass in Studio. Same chunky style as floor1_kit.py.
Built in its own scene "GroundCover"; every piece = one object per colour key, origin at the ground centre.
  GrassTuftS / GrassTuftM / GrassTuftL : blade clusters (one mesh "blade")
  GrassPatch                          : wide low patch of short blades (main coverage)
  FlowerDaisy                         : stem+leaves ("stem") + 5 petals ("petal") + centre ("heart")
  FlowerBell                          : stem+leaves ("stem") + 3-petal cup ("petal")
  FlowerTrio                          : three small daisies
  Clover                              : low clover/leaf patch ("leaf")
Colours are only for the preview: in Studio every key is recoloured per instance (blade greens vary, petals
white / yellow / pink / blue / lilac). Units metres, Z up. Layout preview in a row along X.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

SCENE = "GroundCover"
rng = random.Random(77)
PAL = {"blade": (0.42, 0.66, 0.27), "stem": (0.33, 0.55, 0.24), "leaf": (0.37, 0.60, 0.27),
       "petal": (0.98, 0.96, 0.92), "heart": (0.98, 0.80, 0.25)}


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def mat(key):
    m = bpy.data.materials.get("GC_" + key) or bpy.data.materials.new("GC_" + key)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(PAL[key]), 1)
    b.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (*lin(PAL[key]), 1)
    return m


sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
# this kit's collections (incl. nested piece collections and .001 copies from earlier runs)
KIT_NAMES = ("GCKit", "GC_Preview", "GrassTuftS", "GrassTuftM", "GrassTuftL", "GrassPatch",
             "FlowerDaisy", "FlowerBell", "FlowerTrio", "Clover")
for c in list(bpy.data.collections):
    if c.name.split(".")[0] in KIT_NAMES:
        bpy.data.collections.remove(c)
bpy.context.window.scene = sc
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
ROOT = bpy.data.collections.new("GCKit")
sc.collection.children.link(ROOT)


class Piece:
    def __init__(self, name):
        self.name = name
        self.bms = {}

    def bm(self, key):
        if key not in self.bms:
            self.bms[key] = bmesh.new()
        return self.bms[key]

    def merge(self, key, src, M=Matrix.Identity(4)):
        me = bpy.data.meshes.new("tmp")
        src.to_mesh(me)
        src.free()
        me.transform(M)
        self.bm(key).from_mesh(me)
        bpy.data.meshes.remove(me)

    def build(self, x):
        coll = bpy.data.collections.new(self.name)
        ROOT.children.link(coll)
        for key, b in self.bms.items():
            me = bpy.data.meshes.new(f"{self.name}_{key}")
            b.to_mesh(me)
            b.free()
            for p in me.polygons:
                p.use_smooth = False
            me.materials.append(mat(key))
            ob = bpy.data.objects.new(f"{self.name}_{key}", me)
            ob.location.x = x
            ob["col"] = key
            coll.objects.link(ob)
        return coll


def blade(p, key, base, h, w, lean, yaw, bend=0.35):
    """Bent, tapered 3-segment blade, two-sided (a thin wedge so it shows from both sides)."""
    t = bmesh.new()
    pts = []
    for i, f in enumerate((0.0, 0.45, 0.8, 1.0)):
        ww = w * (1 - f) + 0.004
        y = math.sin(math.radians(lean)) * h * f + bend * h * f * f * 0.5
        z = h * f
        pts.append(((-ww, y, z), (ww, y, z), (0, y + ww * 0.3 + 0.002, z)))  # thin wedge
    rows = [[t.verts.new(v) for v in r] for r in pts]
    for a, b in zip(rows, rows[1:]):
        t.faces.new((a[0], a[1], b[1], b[0]))
        t.faces.new((a[1], a[2], b[2], b[1]))
        t.faces.new((a[2], a[0], b[0], b[2]))
    M = Matrix.Translation(Vector(base)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    p.merge(key, t, M)


def tuft(p, n, rad, hmin, hmax, w=0.035, key="blade", center=(0, 0)):
    for i in range(n):
        a, d = rng.uniform(0, 2 * math.pi), rad * math.sqrt(rng.random())
        base = (center[0] + math.cos(a) * d, center[1] + math.sin(a) * d, -0.01)
        out = math.degrees(a) - 90  # local +Y after this yaw points away from the centre -> blades splay outward
        blade(p, key, base, rng.uniform(hmin, hmax), w * rng.uniform(0.8, 1.2), rng.uniform(14, 40), out + rng.uniform(-20, 20))


def gem(p, key, c, r, segs=6, rings=4, M=Matrix.Identity(4)):
    t = bmesh.new()
    bmesh.ops.create_uvsphere(t, u_segments=segs, v_segments=rings, radius=1.0)
    for v in t.verts:
        v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    p.merge(key, t, M @ Matrix.Translation(Vector(c)))


def stem(p, base, h, lean=(0, 0)):
    top = Vector((base[0] + lean[0], base[1] + lean[1], h))
    t = bmesh.new()
    s = 5
    r0, r1 = 0.012, 0.008
    a = [t.verts.new((base[0] + r0 * math.cos(i * 2 * math.pi / s), base[1] + r0 * math.sin(i * 2 * math.pi / s), -0.01)) for i in range(s)]
    b = [t.verts.new((top.x + r1 * math.cos(i * 2 * math.pi / s), top.y + r1 * math.sin(i * 2 * math.pi / s), top.z)) for i in range(s)]
    for i in range(s):
        t.faces.new((a[i], a[(i + 1) % s], b[(i + 1) % s], b[i]))
    p.merge("stem", t)
    for k in range(2):  # two leaves at the base
        yaw = rng.uniform(0, 360) + k * 180
        blade(p, "stem", (base[0], base[1], 0.02), h * 0.45, 0.04, 55, yaw, bend=0.6)
    return top


def daisy(p, base, h, petal_r=0.055):
    top = stem(p, base, h, (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02)))
    tilt = Matrix.Rotation(math.radians(rng.uniform(-15, 15)), 4, "X")
    for i in range(5):
        a = i * 2 * math.pi / 5
        M = Matrix.Translation(top) @ tilt @ Matrix.Rotation(a, 4, "Z")
        gem(p, "petal", (petal_r, 0, 0), (petal_r, petal_r * 0.5, 0.012), segs=5, rings=3, M=M)
    gem(p, "heart", top + Vector((0, 0, 0.012)), (petal_r * 0.55, petal_r * 0.55, 0.022), segs=6, rings=3)


# ---------- pieces
pieces = []

p = Piece("GrassTuftS"); tuft(p, 7, 0.09, 0.12, 0.2, w=0.026); pieces.append(p)
p = Piece("GrassTuftM"); tuft(p, 10, 0.13, 0.18, 0.3, w=0.028); pieces.append(p)
p = Piece("GrassTuftL"); tuft(p, 13, 0.17, 0.26, 0.42, w=0.032); pieces.append(p)
p = Piece("GrassPatch")
for _ in range(7):
    a, d = rng.uniform(0, 2 * math.pi), 0.42 * math.sqrt(rng.random())
    tuft(p, 6, 0.11, 0.08, 0.17, w=0.024, center=(math.cos(a) * d, math.sin(a) * d))
pieces.append(p)
p = Piece("FlowerDaisy"); daisy(p, (0, 0), 0.3); pieces.append(p)
p = Piece("FlowerBell")
top = stem(p, (0, 0), 0.3, (0.03, 0))
for i in range(3):
    a = i * 2 * math.pi / 3
    M = Matrix.Translation(top) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(-28), 4, "Y")
    gem(p, "petal", (0, 0, 0.045), (0.032, 0.022, 0.06), segs=5, rings=4, M=M)
pieces.append(p)
p = Piece("FlowerTrio")
for i, (x, y, h) in enumerate(((0, 0, 0.27), (0.09, 0.05, 0.2), (-0.07, 0.08, 0.17))):
    daisy(p, (x, y), h, petal_r=0.045)
tuft(p, 5, 0.14, 0.08, 0.15, w=0.024, key="stem")
pieces.append(p)
p = Piece("Clover")
for _ in range(9):
    a, d = rng.uniform(0, 2 * math.pi), 0.22 * math.sqrt(rng.random())
    c = Vector((math.cos(a) * d, math.sin(a) * d, rng.uniform(0.03, 0.07)))
    for k in range(3):
        b = k * 2 * math.pi / 3 + rng.uniform(0, 1)
        gem(p, "leaf", c + Vector((math.cos(b) * 0.035, math.sin(b) * 0.035, 0)), (0.035, 0.035, 0.01), segs=5, rings=3)
pieces.append(p)

x = 0.0
for p in pieces:
    p.build(x)
    x += 0.9

# preview ground + light
gm = bpy.data.meshes.new("GC_Ground")
bmg = bmesh.new()
bmesh.ops.create_grid(bmg, x_segments=1, y_segments=1, size=1.0)
for v in bmg.verts:
    v.co = Vector((v.co.x * (x / 2 + 0.6) + (x - 0.9) / 2, v.co.y * 0.8, 0))
bmg.to_mesh(gm)
bmg.free()
gmat = bpy.data.materials.get("GC_GroundMat") or bpy.data.materials.new("GC_GroundMat")
gmat.use_nodes = True
next(n for n in gmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin((0.36, 0.55, 0.25)), 1)
gm.materials.append(gmat)
g = bpy.data.objects.new("GC_Ground", gm)
sc.collection.objects.link(g)
ld = bpy.data.lights.new("GC_Sun", "SUN")
ld.energy = 3.5
lo = bpy.data.objects.new("GC_Sun", ld)
lo.rotation_euler = (math.radians(45), 0, math.radians(35))
sc.collection.objects.link(lo)
if sc.world is None:
    sc.world = bpy.data.worlds.new("GC_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.55, 0.65, 0.75, 1)

tris = {}
for c in ROOT.children:
    tris[c.name] = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in c.objects)
print("[GC] pieces", tris)
