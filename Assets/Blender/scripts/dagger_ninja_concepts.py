"""NINJA blade + shuriken concepts for the dagger rework (user 2026-12-09: same black + venom-green theme, sharp ninja blades,
add shuriken). Three blades (A / B / C) and three shuriken (1 / 2 / 3) for the user to pick. Preview only.
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_ninja_concepts.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "DaggerNinja")
os.makedirs(OUT, exist_ok=True)

old = bpy.data.scenes.get("DaggerNinja")
if old:
    for o in list(old.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    SC = old
else:
    SC = bpy.data.scenes.new("DaggerNinja")
bpy.context.window.scene = SC


def lin(h):
    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


def mat(name, hexc, metal=0.0, rough=0.5, emit=0.0):
    m = bpy.data.materials.get("DN_" + name) or bpy.data.materials.new("DN_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(hexc)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = lin(hexc)
    b.inputs["Emission Strength"].default_value = emit
    return m


STEEL = mat("steel", "58626B", 0.35, 0.32)
EDGE = mat("edge", "DDE8EA", 0.15, 0.25, 0.12)
BLACK = mat("black", "101214", 0.5, 0.42)
WRAP = mat("wrap", "17191C", 0.0, 0.85)
GREEN = mat("green", "4DF03A", 0.0, 0.4, 2.2)
GOLD = mat("fit", "6A7062", 0.5, 0.35)


def obj(name, verts, faces, m, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    SC.collection.objects.link(e)
    e.location = loc
    e.rotation_euler = [math.radians(a) for a in rot]
    return e


def prism(parent, outline, th, m, y=0.0):
    """flat slab in the XZ plane (camera looks along +Y)"""
    n = len(outline)
    verts = [(x, y - th / 2, z) for x, z in outline] + [(x, y + th / 2, z) for x, z in outline]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    faces += [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    return obj("slab", verts, faces, m, parent)


def blade(parent, spine, edge, th):
    """two-bevel blade: spine = [(x, z)] back line, edge = [(x, z)] cutting line, same count, meeting at the tip.
    the flat is dark steel; the bevel running to the edge is bright."""
    n = len(spine)
    mid = [((s[0] * 0.38 + e[0] * 0.62), (s[1] * 0.38 + e[1] * 0.62)) for s, e in zip(spine, edge)]
    for side in (-1, 1):
        flat = [(x, side * th / 2, z) for x, z in spine] + [(x, side * th / 2, z) for x, z in mid]
        obj("flat", flat, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], STEEL, parent)
        bev = [(x, side * th / 2, z) for x, z in mid] + [(x, 0.0, z) for x, z in edge]
        obj("bevel", bev, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], EDGE, parent)
    back = [(x, -th / 2, z) for x, z in spine] + [(x, th / 2, z) for x, z in spine]
    obj("spine", back, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], BLACK, parent)


def line(parent, pts, w, m, y):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        d = Vector((x1 - x0, z1 - z0)).normalized()
        px, pz = -d.y * w, d.x * w
        prism(parent, [(x0 + px, z0 + pz), (x1 + px, z1 + pz), (x1 - px, z1 - pz), (x0 - px, z0 - pz)], 0.012, m, y)


def handle(parent, length, w, pommel="ring"):
    """handle from z = 0 down to z = -length with crossed wrap"""
    prism(parent, [(-w, 0), (w, 0), (w * 0.9, -length), (-w * 0.9, -length)], 0.13, WRAP)
    steps = int(length / 0.17)
    for i in range(steps):
        z = -0.07 - i * (length - 0.12) / steps
        for side in (-0.072, 0.072):
            line(parent, [(-w, z), (w, z - 0.13)], 0.017, BLACK if i % 2 else GOLD, side)
            line(parent, [(w, z), (-w, z - 0.13)], 0.017, BLACK, side)
    if pommel == "ring":
        n = 20
        outer = [(math.cos(i / n * math.tau) * 0.17, -length - 0.15 + math.sin(i / n * math.tau) * 0.17) for i in range(n)]
        inner = [(math.cos(i / n * math.tau) * 0.095, -length - 0.15 + math.sin(i / n * math.tau) * 0.095) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            prism(parent, [outer[i], outer[j], inner[j], inner[i]], 0.1, GOLD)
    else:
        prism(parent, [(-w * 1.1, -length), (w * 1.1, -length), (w * 0.5, -length - 0.2), (0, -length - 0.3), (-w * 0.5, -length - 0.2)], 0.15, GOLD)


def blade_a(p):  # KUNAI FANG: long leaf-diamond spike, ring pommel
    handle(p, 0.85, 0.095, "ring")
    prism(p, [(-0.2, -0.02), (0.2, -0.02), (0.14, 0.1), (-0.14, 0.1)], 0.17, GOLD)
    zs = [0.1, 0.42, 0.62, 1.2, 1.75, 2.3]
    left = [-0.1, -0.3, -0.27, -0.17, -0.08, 0.0]
    right = [0.1, 0.3, 0.27, 0.17, 0.08, 0.0]
    blade(p, [(0.0, z) for z in zs], [(x, z) for x, z in zip(left, zs)], 0.11)
    blade(p, [(0.0, z) for z in zs], [(x, z) for x, z in zip(right, zs)], 0.11)
    for y in (-0.062, 0.062):
        line(p, [(0, 0.2), (0, 1.6)], 0.018, GREEN, y)


def blade_b(p):  # SHINOBI TANTO: straight single edge, angled chisel tip, square guard
    handle(p, 0.95, 0.1, "cap")
    prism(p, [(-0.27, 0.0), (0.27, 0.0), (0.27, 0.09), (-0.27, 0.09)], 0.4, GOLD)
    spine = [(-0.13, 0.09), (-0.13, 0.9), (-0.13, 1.7), (-0.13, 2.25), (-0.13, 2.72)]
    edge = [(0.15, 0.09), (0.14, 0.9), (0.14, 1.7), (0.13, 2.25), (-0.13, 2.72)]
    blade(p, spine, edge, 0.1)
    for y in (-0.056, 0.056):
        line(p, [(-0.07, 0.2), (-0.07, 2.15), (-0.11, 2.4)], 0.014, GREEN, y)
        for k in range(5):
            line(p, [(0.0, 0.45 + k * 0.34), (0.05, 0.62 + k * 0.34)], 0.012, GREEN, y)


def blade_c(p):  # VENOM FANG: swept curve, saw teeth on the back, hooked
    handle(p, 0.85, 0.095, "ring")
    prism(p, [(-0.24, -0.04), (0.18, 0.0), (0.3, 0.16), (0.1, 0.11), (-0.2, 0.12)], 0.17, GOLD)
    spine = [(-0.14, 0.1), (-0.2, 0.55), (-0.17, 1.05), (-0.04, 1.55), (0.18, 1.98), (0.52, 2.36)]
    edge = [(0.16, 0.1), (0.2, 0.55), (0.26, 1.05), (0.34, 1.55), (0.43, 1.98), (0.52, 2.36)]
    blade(p, spine, edge, 0.1)
    for k in range(3):
        z = 0.42 + k * 0.28
        prism(p, [(-0.17, z), (-0.38, z + 0.3), (-0.18, z + 0.2)], 0.07, BLACK)
        line(p, [(-0.19, z + 0.03), (-0.37, z + 0.29)], 0.01, GREEN, -0.04)
    for y in (-0.056, 0.056):
        line(p, [(-0.07, 0.2), (-0.09, 0.8), (0.03, 1.4), (0.22, 1.85), (0.42, 2.18)], 0.016, GREEN, y)


def shuriken(p, points, r, inner, sweep, hole):
    n = 24
    for i in range(points):
        a = i / points * math.tau + math.pi / 2
        step = math.tau / points

        def pt(ang, rad):
            return (math.cos(ang) * rad, math.sin(ang) * rad)

        tip = pt(a + sweep, r)
        l, rr, c = pt(a + step / 2, inner), pt(a - step / 2, inner), (0.0, 0.0)
        back = pt(a + step * 0.28 + sweep * 0.45, r * 0.5)
        front = pt(a - step * 0.16 + sweep * 0.7, r * 0.55)
        outline = [c, l, back, tip, front, rr]
        verts = [(x, 0.0, z) for x, z in outline[1:]]
        ridge = (tip[0] * 0.28, -0.07, tip[1] * 0.28)
        for side in (-1, 1):
            v = [(ridge[0], side * 0.07, ridge[2])] + verts
            for k in range(1, len(v) - 1):
                obj("pt", [v[0], v[k], v[k + 1]], [[0, 1, 2]], EDGE if k in (2, 3) else STEEL, p)
        for y in (-0.01, 0.01):
            line(p, [(ridge[0], ridge[2]), (tip[0] * 0.82, tip[1] * 0.82)], 0.011, GREEN, y * 6)
    ring = [(math.cos(i / n * math.tau) * hole * 1.6, math.sin(i / n * math.tau) * hole * 1.6) for i in range(n)]
    core = [(math.cos(i / n * math.tau) * hole, math.sin(i / n * math.tau) * hole) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        prism(p, [ring[i], ring[j], core[j], core[i]], 0.17, BLACK)
        line(p, [core[i], core[j]], 0.012, GREEN, -0.09)


def text(s, x, z, size=0.34):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = s
    cu.size = size
    cu.align_x = "CENTER"
    o = bpy.data.objects.new("t", cu)
    SC.collection.objects.link(o)
    o.location = (x, 0, z)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat("txt", "E8F0E8", 0, 0.6, 1.0))


for i, (fn, label) in enumerate(((blade_a, "A  KUNAI FANG"), (blade_b, "B  SHINOBI TANTO"), (blade_c, "C  VENOM HOOK"))):
    x = -4.2 + i * 4.2
    for side, tilt in ((-0.52, -13), (0.52, 13)):
        e = empty("b", (x + side, 0, 1.5), (0, tilt, 0))
        fn(e)
        if side < 0 and fn is not blade_a:
            e.scale.x = -1
    text(label, x, -0.25)
for i, (args, label) in enumerate(((dict(points=4, r=1.12, inner=0.34, sweep=0.0, hole=0.12), "1  CROSS STAR"),
                                   (dict(points=3, r=1.2, inner=0.4, sweep=0.75, hole=0.16), "2  WIND SCYTHE"),
                                   (dict(points=6, r=1.1, inner=0.46, sweep=0.28, hole=0.14), "3  VENOM WHEEL"))):
    x = -4.2 + i * 4.2
    e = empty("s", (x, 0, -2.0), (0, 8, 0))
    shuriken(e, **args)
    text(label, x, -3.75)

cam = bpy.data.cameras.new("c")
cam.type = "ORTHO"
cam.ortho_scale = 13.2
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
co.location = (2.4, -14, 2.7)
co.rotation_euler = (Vector((0, 0, 0.1)) - co.location).to_track_quat("-Z", "Y").to_euler()
SC.camera = co
for name, loc, energy, col in (("key", (-5, -6, 7), 900, (1, 0.98, 0.95)), ("rim", (6, 3, 3), 900, (0.4, 1.0, 0.45)), ("fill", (4, -8, -2), 260, (0.7, 0.8, 1))):
    l = bpy.data.lights.new(name, "AREA")
    l.energy, l.color, l.size = energy, col, 4
    o = bpy.data.objects.new(name, l)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
w = SC.world or bpy.data.worlds.new("DN_world")
SC.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = lin("39414A")
bg.inputs["Strength"].default_value = 1.0
SC.render.resolution_x, SC.render.resolution_y = 1500, 1000
SC.view_settings.view_transform = "Standard"
SC.render.filepath = os.path.join(OUT, "dagger_ninja_choose.png")
bpy.ops.render.render(write_still=True)
print("[DAGGER NINJA]", SC.render.filepath)
