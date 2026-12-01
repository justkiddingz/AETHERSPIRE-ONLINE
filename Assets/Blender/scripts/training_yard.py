"""
Aetherspire Online - Dawnhollow training yard kit (damage-test dummies + decoration), user 2026-12-01.
Same chunky low-poly kit + village palette as inn_v2.py. Own scene "TrainingYard"; every piece is a child
collection of "TYKit" (objects "<Piece>_<colour>", origin = ground centre, front = -Y). Units metres
(2.85 studs/m in Roblox). Pieces:
  StrawDummy    : cross-foot base, post, rope-bound straw body with a painted target, stick arms, sack head
  HayBale       : twine-bound rectangular bale
  HayPile       : loose heap of straw
  Cart          : two-wheel wooden handcart loaded with hay
  ArcheryTarget : straw target disc on a three-leg easel (painted rings)
  FenceLow      : low post-and-rail fence segment (2.4 m)
export() -> Assets/Blender/TrainingYard/TrainingYard.glb + trainingyard_parts.json (like export_groundcover_glb.py).
"""
import bpy, bmesh, math, random, json, os
from mathutils import Vector, Matrix

DH_KIT_ONLY = True
exec(open(r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\scripts\inn_v2.py", encoding="utf-8").read(), globals())

PAL.update({
    "straw": hexc("E8BE5E"), "strawDark": hexc("C2943F"), "burlap": hexc("B48A5A"), "rope": hexc("7E5E3C"),
    "targetRed": hexc("C2553A"), "cream": hexc("F1E2C4"), "iron": hexc("35313B"),
})
SCENE = "TrainingYard"
rng = random.Random(11)

sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for c in list(bpy.data.collections):
    if c.name.split(".")[0] in ("TYKit", "TY_Preview") or c.name.split(".")[0].startswith("TY_"):
        bpy.data.collections.remove(c)
bpy.context.window.scene = sc
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
ROOT = bpy.data.collections.new("TYKit")
sc.collection.children.link(ROOT)

RY = lambda d: Matrix.Rotation(math.radians(d), 4, "Y")
RX = lambda d: Matrix.Rotation(math.radians(d), 4, "X")
RZ = lambda d: Matrix.Rotation(math.radians(d), 4, "Z")
T = lambda x, y, z: Matrix.Translation(Vector((x, y, z)))


def rod(k, col, M, r, h, segs=8):
    """Cylinder along local Z (base at 0), placed by M."""
    t = bmesh.new()
    bmesh.ops.create_cone(t, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(t, verts=t.verts, vec=(0, 0, h / 2))
    k.merge(col, t, M)


def disc_front(k, col, c, r, thick, segs=10, tilt=0.0):
    """Flat disc facing -Y (a painted ring / target face) at centre c, tilted back by tilt degrees."""
    pts = [(r * math.cos(i * 2 * math.pi / segs), r * math.sin(i * 2 * math.pi / segs)) for i in range(segs)]
    M = T(*c) @ RX(-tilt) @ basisM(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)))
    k.prism(col, pts, thick, M)


def tufts(k, col, c, rad, n, h=0.14, down=False):
    """Little straw spikes (pyramids) around c."""
    for i in range(n):
        a = i * 2 * math.pi / n + rng.uniform(-0.3, 0.3)
        x, y = c[0] + math.cos(a) * rad, c[1] + math.sin(a) * rad
        t = bmesh.new()
        b = 0.035
        base = [t.verts.new(p) for p in ((-b, -b, 0), (b, -b, 0), (b, b, 0), (-b, b, 0))]
        top = t.verts.new((0, 0, -h if down else h))
        t.faces.new(list(reversed(base)) if not down else base)
        for j in range(4):
            t.faces.new((base[j], base[(j + 1) % 4], top) if not down else (base[(j + 1) % 4], base[j], top))
        out = Vector((math.cos(a), math.sin(a), 0))
        lean = Matrix.Rotation(math.radians(28 if not down else -18), 4, out.cross(Vector((0, 0, 1))).normalized() * -1)
        k.merge(col, t, T(x, y, c[2]) @ lean)


def wheel(k, c, r, w):
    """Wooden cart wheel, axle along X."""
    M = T(*c) @ RY(90)
    t = bmesh.new()
    segs = 10
    L = lambda rr, z: [t.verts.new((rr * math.cos(i * 2 * math.pi / segs), rr * math.sin(i * 2 * math.pi / segs), z)) for i in range(segs)]
    ob, ot, ib, it = L(r, -w / 2), L(r, w / 2), L(r * 0.78, -w / 2), L(r * 0.78, w / 2)
    for i in range(segs):
        j = (i + 1) % segs
        t.faces.new((ob[i], ob[j], ot[j], ot[i]))
        t.faces.new((ib[j], ib[i], it[i], it[j]))
        t.faces.new((ot[i], ot[j], it[j], it[i]))
        t.faces.new((ob[j], ob[i], ib[i], ib[j]))
    k.merge("wood", t, M)
    for i in range(4):  # spokes
        k.box("woodLight", (0, 0, 0), (r * 1.6, 0.05, w * 0.7), M=M @ RZ(i * 45))
    rod(k, "iron", M @ T(0, 0, -w * 0.7), r * 0.16, w * 1.4, segs=6)  # hub


# ---------- pieces
def P_dummy(k):
    for a in (0, 90):  # cross feet
        k.box("wood", (0, 0, 0.05), (1.0, 0.14, 0.1), M=RZ(a), bevel=0.015)
    rod(k, "wood", T(0, 0, 0), 0.06, 1.9, segs=7)
    # straw body (two blobs) + skirt spikes + rope bands
    k.gem("straw", (0, 0, 1.08), (0.3, 0.24, 0.42), segs=8, rings=6)
    k.gem("strawDark", (0, 0.02, 0.74), (0.26, 0.21, 0.12), segs=8, rings=4)
    tufts(k, "straw", (0, 0, 0.7), 0.2, 10, h=0.16, down=True)
    for z in (0.88, 1.28):
        k.ring("rope", (0, 0, z), 0.285 if z < 1 else 0.27, 0.23, 0.05, segs=10)
    # painted target on the chest (front = -Y)
    for r, col, th in ((0.15, "targetRed", 0.02), (0.105, "cream", 0.03), (0.05, "targetRed", 0.04)):
        disc_front(k, col, (0, -0.215, 1.1), r, th, segs=12, tilt=8)
    # arms: cross stick with straw bundles at the ends
    k.box("wood", (0, 0, 1.36), (1.12, 0.07, 0.07), bevel=0.01)
    for s in (-1, 1):
        k.gem("straw", (s * 0.58, 0, 1.36), (0.13, 0.1, 0.1), segs=6, rings=4)
        k.ring("rope", (s * 0.47, 0, 1.33), 0.06, 0.04, 0.06, segs=6)
        tufts(k, "straw", (s * 0.68, 0, 1.36), 0.04, 4, h=0.1)
    # sack head with a rope tie + stitched X eyes
    k.gem("burlap", (0, 0, 1.7), (0.17, 0.16, 0.19), segs=8, rings=5)
    k.ring("rope", (0, 0, 1.53), 0.09, 0.06, 0.05, segs=8)
    tufts(k, "burlap", (0, 0, 1.86), 0.05, 5, h=0.08)
    for s in (-1, 1):
        for a in (40, -40):
            k.box("iron", (s * 0.065, -0.162, 1.73), (0.06, 0.012, 0.014), M=RY(a))


def P_bale(k):
    k.box("straw", (0, 0, 0.27), (1.0, 0.55, 0.52), bevel=0.05, jitter=0.02)
    for x in (-0.25, 0.25):
        k.box("rope", (x, 0, 0.27), (0.05, 0.57, 0.54), bevel=0.0)
    for i in range(6):
        tufts(k, "strawDark", (rng.uniform(-0.4, 0.4), rng.uniform(-0.2, 0.2), 0.52), 0.03, 3, h=0.09)


def P_pile(k):
    blobs = [((0, 0, 0.22), (0.62, 0.5, 0.34)), ((0.35, 0.15, 0.15), (0.35, 0.3, 0.22)),
             ((-0.4, -0.1, 0.13), (0.32, 0.3, 0.2)), ((0.05, 0.05, 0.45), (0.32, 0.28, 0.2))]
    for i, (c, r) in enumerate(blobs):
        k.gem("straw" if i % 2 == 0 else "strawDark", c, r, segs=7, rings=5)
    for i in range(10):
        a = rng.uniform(0, 2 * math.pi)
        tufts(k, "straw", (math.cos(a) * 0.45, math.sin(a) * 0.38, 0.3 + rng.uniform(-0.1, 0.15)), 0.02, 3, h=0.12)


def P_cart(k):
    z = 0.55
    k.box("woodLight", (0, 0, z), (1.5, 0.95, 0.1), bevel=0.015)  # bed
    for y in (-0.45, 0.45):  # side boards
        k.box("wood", (0, y, z + 0.2), (1.5, 0.07, 0.34), bevel=0.015)
    for x in (-0.72, 0.72):
        k.box("wood", (x, 0, z + 0.2), (0.07, 0.95, 0.34), bevel=0.015)
    for x in (-0.6, 0, 0.6):  # side slats
        for y in (-0.49, 0.49):
            k.box("woodLight", (x, y, z + 0.2), (0.08, 0.03, 0.38))
    wheel(k, (0, -0.56, 0.42), 0.42, 0.1)
    wheel(k, (0, 0.56, 0.42), 0.42, 0.1)
    rod(k, "iron", T(0, -0.62, 0.42) @ RX(-90), 0.03, 1.24, segs=6)  # axle
    for y in (-0.38, 0.38):  # handles (toward -X), resting on a prop leg
        k.box("wood", (-1.25, y, 0.42), (1.1, 0.07, 0.07), M=RY(-8), bevel=0.01)
    k.box("wood", (-0.9, 0, 0.22), (0.07, 0.07, 0.44))
    # hay load
    k.gem("straw", (0.1, 0, z + 0.45), (0.65, 0.42, 0.28), segs=8, rings=5)
    k.gem("strawDark", (-0.25, 0.1, z + 0.62), (0.35, 0.28, 0.18), segs=7, rings=4)
    for i in range(8):
        tufts(k, "straw", (rng.uniform(-0.5, 0.6), rng.uniform(-0.3, 0.3), z + 0.6 + rng.uniform(0, 0.12)), 0.02, 3, h=0.12)


def P_target(k):
    # three-leg easel
    for x, y, ax, ay in ((-0.42, 0.0, 0, 12), (0.42, 0.0, 0, -12), (0, 0.45, -18, 0)):
        k.box("wood", (x, y, 0.62), (0.08, 0.08, 1.3), M=RX(ax) @ RY(ay), bevel=0.01)
    k.box("woodLight", (0, -0.05, 0.62), (0.95, 0.08, 0.08), bevel=0.01)  # shelf
    # straw disc + painted rings, facing -Y, tilted back
    c = (0, -0.12, 1.12)
    disc_front(k, "straw", c, 0.52, 0.18, segs=14, tilt=14)
    for r, col, th in ((0.44, "cream", 0.2), (0.34, "targetRed", 0.22), (0.24, "cream", 0.24), (0.12, "targetRed", 0.26), (0.05, "gold", 0.28)):
        disc_front(k, col, c, r, th, segs=14, tilt=14)
    tufts(k, "strawDark", (0, -0.05, 1.62), 0.25, 7, h=0.1)


def P_fence(k):
    for x in (-1.15, 1.15):
        k.box("wood", (x, 0, 0.45), (0.14, 0.14, 0.9), bevel=0.02, jitter=0.01)
        k.pyramid("wood", (x, 0, 0.9), 0.07, 0.08)
    for z in (0.35, 0.68):
        k.box("woodLight", (0, 0, z), (2.4, 0.08, 0.12), bevel=0.015, jitter=0.01)


PIECES = [("StrawDummy", P_dummy), ("HayBale", P_bale), ("HayPile", P_pile), ("Cart", P_cart),
          ("ArcheryTarget", P_target), ("FenceLow", P_fence)]
built = {}
for i, (name, fn) in enumerate(PIECES):
    coll = bpy.data.collections.new("TY_" + name)
    ROOT.children.link(coll)
    k = Kit(name)
    fn(k)
    objs = k.finish()
    for o in objs:
        o.location.x = i * 3.0  # preview row; export removes it
    built[name] = objs

# preview ground + sun
gm = bpy.data.meshes.new("TY_Ground")
bmg = bmesh.new()
bmesh.ops.create_grid(bmg, x_segments=1, y_segments=1, size=1.0)
for v in bmg.verts:
    v.co = Vector((v.co.x * 10 + 7.5, v.co.y * 4, 0))
bmg.to_mesh(gm)
bmg.free()
gmat = bpy.data.materials.get("TY_GroundMat") or bpy.data.materials.new("TY_GroundMat")
gmat.use_nodes = True
next(n for n in gmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*lin(hexc("6F8A3E")), 1)
gm.materials.append(gmat)
g = bpy.data.objects.new("TY_Ground", gm)
sc.collection.objects.link(g)
ld = bpy.data.lights.new("TY_Sun", "SUN")
ld.energy = 3.5
lo = bpy.data.objects.new("TY_Sun", ld)
lo.rotation_euler = (math.radians(45), 0, math.radians(30))
sc.collection.objects.link(lo)
if sc.world is None:
    sc.world = bpy.data.worlds.new("TY_World")
sc.world.use_nodes = True
next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.55, 0.65, 0.75, 1)
print("[TY]", {n: sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons) for n, objs in built.items()})


def export():
    out_dir = r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\TrainingYard"
    os.makedirs(out_dir, exist_ok=True)
    tmp = bpy.data.collections.new("TY_Export")
    sc.collection.children.link(tmp)
    meta, objs = {}, []
    for name, src in built.items():
        for o in src:
            key = o.name.split("_", 1)[1]
            me = o.data.copy()
            vs = [v.co for v in me.vertices]
            lo_ = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
            hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
            c = (lo_ + hi) / 2
            me.transform(Matrix.Translation(-c))
            nm = f"TY_{name}_{key}"
            me.name = nm
            ob = bpy.data.objects.new(nm, me)
            ob.location = c
            tmp.objects.link(ob)
            objs.append(ob)
            meta.setdefault(name, {})[key] = {"c": [round(x, 4) for x in c],
                                              "tris": sum(len(p.vertices) - 2 for p in me.polygons)}
    for o in list(sc.objects):
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    glb = os.path.join(out_dir, "TrainingYard.glb")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, use_active_scene=True,
                              export_apply=True, export_animations=False, export_yup=True)
    with open(os.path.join(out_dir, "trainingyard_parts.json"), "w") as f:
        json.dump({"pieces": meta, "colors": {k_: "%02X%02X%02X" % tuple(round(v * 255) for v in PAL[k_]) for k_ in
                                              {kk for d in meta.values() for kk in d}}}, f, indent=1)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    bpy.data.collections.remove(tmp)
    print("[TY-EXPORT]", glb)
    return meta
