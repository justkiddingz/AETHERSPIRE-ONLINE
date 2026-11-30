"""
Aetherspire Online - nature kit (low-poly faceted, same style family as village_lowpoly.py).
Run inside Blender -> collection "Nature". One sample of each prop, placed in a row along +X starting at X0;
objects are named "<Prop>_<colour>" with the prop's ground centre at (X0 + i * STEP, 0, 0).
Props: TreeRound, TreeBlossom, TreePine, Bush, RockA, RockB, Flowers, GrassTuft, Reeds, Footbridge.
Units metres (2.85 studs/m in Roblox).
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

random.seed(5)
COLL = "Nature"
X0, STEP = 40.0, 6.0
COL = {
    "trunk": (0.42, 0.28, 0.18), "leaf": (0.36, 0.62, 0.30), "leafLight": (0.50, 0.74, 0.36),
    "blossom": (0.96, 0.66, 0.76), "blossomLight": (0.99, 0.80, 0.86), "pine": (0.20, 0.46, 0.33),
    "rock": (0.58, 0.58, 0.62), "rockDark": (0.44, 0.45, 0.50), "stem": (0.34, 0.58, 0.28),
    "petalPink": (0.96, 0.52, 0.66), "petalYellow": (0.99, 0.84, 0.32), "petalWhite": (0.97, 0.96, 0.92),
    "reed": (0.45, 0.62, 0.30), "cattail": (0.45, 0.30, 0.18), "wood": (0.38, 0.25, 0.16), "woodLight": (0.62, 0.45, 0.28),
}
ORDER = ["TreeRound", "TreeBlossom", "TreePine", "Bush", "RockA", "RockB", "Flowers", "GrassTuft", "Reeds", "Footbridge"]


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get("NAT_" + name) or bpy.data.materials.new("NAT_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(COL[name]), 1)
    bsdf.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = (*lin(COL[name]), 1)
    return m


old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)


def jit(a):
    return Vector(((random.random() - 0.5) * a, (random.random() - 0.5) * a, (random.random() - 0.5) * a))


class Kit:
    def __init__(self, name):
        self.name = name
        self.acc = {}

    def merge(self, col, t, M=None):
        if M is not None:
            bmesh.ops.transform(t, matrix=M, verts=t.verts)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        me = bpy.data.meshes.new("tmp")
        t.to_mesh(me)
        t.free()
        self.acc.setdefault(col, bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    def blob(self, col, c, r, jitter=0.12, subd=1):
        """Faceted icosphere blob (canopies, bushes, rocks)."""
        t = bmesh.new()
        bmesh.ops.create_icosphere(t, subdivisions=subd, radius=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + jit(jitter) * max(r)
        self.merge(col, t, Matrix.Translation(c))

    def cone(self, col, c, r0, r1, h, segs=6, rot=0.0, tilt=None):
        t = bmesh.new()
        a = [t.verts.new((r0 * math.cos(i * 2 * math.pi / segs + rot), r0 * math.sin(i * 2 * math.pi / segs + rot), 0)) for i in range(segs)]
        if r1 > 0:
            b = [t.verts.new((r1 * math.cos(i * 2 * math.pi / segs + rot), r1 * math.sin(i * 2 * math.pi / segs + rot), h)) for i in range(segs)]
            for i in range(segs):
                t.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
            t.faces.new(b)
        else:
            top = t.verts.new((0, 0, h))
            for i in range(segs):
                t.faces.new((a[i], a[(i + 1) % segs], top))
        t.faces.new(list(reversed(a)))
        M = Matrix.Translation(c)
        if tilt:
            M = M @ tilt
        self.merge(col, t, M)

    def box(self, col, c, s, M=None):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
        self.merge(col, t, Matrix.Translation(c) @ (M or Matrix.Identity(4)))

    def blade(self, col, c, h, w, lean, rot):
        t = bmesh.new()
        p = [t.verts.new(q) for q in ((-w, 0, 0), (w, 0, 0), (lean, 0.0, h))]
        q = [t.verts.new(x.co + Vector((0, 0.01, 0))) for x in p]
        t.faces.new(p)
        t.faces.new(list(reversed(q)))
        for i in range(3):
            t.faces.new((p[(i + 1) % 3], p[i], q[i], q[(i + 1) % 3]))
        self.merge(col, t, Matrix.Translation(c) @ Matrix.Rotation(rot, 4, "Z"))

    def finish(self, x):
        for col, bm in self.acc.items():
            name = f"{self.name}_{col}"
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(name, me)
            coll.objects.link(ob)
            ob.data.materials.append(material(col))
            for p in ob.data.polygons:
                p.use_smooth = False
            ob.location = (x, 0, 0)


def tree_round(name, leaf, leaf2):
    k = Kit(name)
    k.cone("trunk", (0, 0, 0), 0.2, 0.13, 2.0, segs=6)
    k.cone("trunk", (0, 0, 1.2), 0.08, 0.04, 0.8, segs=5, tilt=Matrix.Rotation(0.7, 4, "Y"))
    k.blob(leaf, (0, 0, 2.6), (1.15, 1.1, 0.95))
    k.blob(leaf2, (0.55, 0.3, 2.95), (0.75, 0.75, 0.7))
    k.blob(leaf, (-0.5, -0.35, 2.3), (0.8, 0.75, 0.65))
    k.blob(leaf2, (-0.1, 0.5, 3.35), (0.55, 0.55, 0.5))
    return k


def tree_pine():
    k = Kit("TreePine")
    k.cone("trunk", (0, 0, 0), 0.18, 0.12, 1.0, segs=6)
    for z, r, h in ((0.7, 1.15, 1.4), (1.5, 0.9, 1.2), (2.25, 0.62, 1.0), (2.9, 0.34, 0.75)):
        k.cone("pine", (0, 0, z), r, 0.0, h, segs=7, rot=random.random())
    return k


def bush():
    k = Kit("Bush")
    k.blob("leaf", (0, 0, 0.35), (0.55, 0.5, 0.42))
    k.blob("leafLight", (0.4, 0.15, 0.3), (0.38, 0.36, 0.32))
    k.blob("leaf", (-0.35, -0.1, 0.28), (0.36, 0.34, 0.3))
    return k


def rock(name, s):
    k = Kit(name)
    k.blob("rock", (0, 0, 0.25 * s), (0.6 * s, 0.5 * s, 0.38 * s), jitter=0.22, subd=1)
    k.blob("rockDark", (0.4 * s, 0.2 * s, 0.14 * s), (0.28 * s, 0.25 * s, 0.2 * s), jitter=0.25)
    return k


def flowers():
    k = Kit("Flowers")
    cols = ["petalPink", "petalYellow", "petalWhite"]
    for i in range(7):
        a = random.random() * math.tau
        r = 0.15 + random.random() * 0.4
        x, y = math.cos(a) * r, math.sin(a) * r
        h = 0.25 + random.random() * 0.2
        k.box("stem", (x, y, h / 2), (0.03, 0.03, h))
        k.blob(cols[i % 3], (x, y, h + 0.03), (0.09, 0.09, 0.05), jitter=0.05, subd=1)
    for i in range(4):
        k.blade("stem", (random.random() * 0.6 - 0.3, random.random() * 0.6 - 0.3, 0), 0.3, 0.04, 0.05, random.random() * math.tau)
    return k


def grass_tuft():
    k = Kit("GrassTuft")
    for i in range(7):
        a = i * math.tau / 7 + random.random() * 0.4
        k.blade("leaf" if i % 2 else "leafLight", (math.cos(a) * 0.08, math.sin(a) * 0.08, 0), 0.3 + random.random() * 0.2, 0.045, math.cos(a) * 0.12, a + math.pi / 2)
    return k


def reeds():
    k = Kit("Reeds")
    for i in range(6):
        x, y = random.random() * 0.6 - 0.3, random.random() * 0.6 - 0.3
        h = 0.8 + random.random() * 0.5
        k.blade("reed", (x, y, 0), h, 0.035, random.random() * 0.15, random.random() * math.tau)
        if i % 2 == 0:
            k.box("reed", (x, y, h * 0.45), (0.025, 0.025, h * 0.9))
            k.blob("cattail", (x, y, h * 0.9), (0.04, 0.04, 0.12), jitter=0.02)
    return k


def footbridge():
    """Arched plank bridge along X: 5.8 m long, 1.9 m wide, rails both sides."""
    k = Kit("Footbridge")
    L, W, rise = 5.8, 1.9, 0.55
    n = 13
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        z = rise * (1 - (2 * x / L) ** 2) + 0.12
        ang = math.atan(-4 * rise * x / (L * L) * 2)
        k.box("woodLight" if i % 2 else "wood", (x, 0, z), (L / n - 0.03, W, 0.1), Matrix.Rotation(-ang, 4, "Y"))
    for s in (-1, 1):
        for i in range(5):
            x = -L / 2 + 0.25 + i * (L - 0.5) / 4
            z = rise * (1 - (2 * x / L) ** 2) + 0.12
            k.box("wood", (x, s * (W / 2 - 0.05), z + 0.45), (0.1, 0.1, 0.9))
        for i in range(8):
            x0 = -L / 2 + 0.25 + i * (L - 0.5) / 8
            x1 = x0 + (L - 0.5) / 8
            z0 = rise * (1 - (2 * x0 / L) ** 2) + 1.0
            z1 = rise * (1 - (2 * x1 / L) ** 2) + 1.0
            ang = math.atan2(z1 - z0, x1 - x0)
            k.box("wood", ((x0 + x1) / 2, s * (W / 2 - 0.05), (z0 + z1) / 2), ((x1 - x0) + 0.04, 0.08, 0.08), Matrix.Rotation(-ang, 4, "Y"))
    return k


builders = {
    "TreeRound": lambda: tree_round("TreeRound", "leaf", "leafLight"),
    "TreeBlossom": lambda: tree_round("TreeBlossom", "blossom", "blossomLight"),
    "TreePine": tree_pine, "Bush": bush, "RockA": lambda: rock("RockA", 1.0), "RockB": lambda: rock("RockB", 1.7),
    "Flowers": flowers, "GrassTuft": grass_tuft, "Reeds": reeds, "Footbridge": footbridge,
}
for i, name in enumerate(ORDER):
    builders[name]().finish(X0 + i * STEP)

bpy.context.view_layer.update()
tris = 0
for o in coll.objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print("[NATURE] objects", len(coll.objects), "tris", tris)
