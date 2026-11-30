"""
Aetherspire Online - Stormcaller Bow (low-poly faceted, same style family as the bear / Ember Greatsword)
Run inside Blender (live MCP or headless). Builds collection "Bow" at X = OFFSET_X.

Design: recurve bow, storm theme (bow skills are blue / lightning).
  Limbs   - deep blue, hexagonal ribbon section, recurve tips curling toward the target
  Inlay   - glowing cyan line along the back (target side) of each limb (Neon in Roblox)
  Riser   - leather-wrapped grip with silver caps, cyan crystal set above the grip
  Tips    - small cyan crystals on the recurve tips
  String  - thin rest string between the nocks (hidden by the game while drawing; the glowing
            drawn string is a Beam from Blade.StringTop / StringBottom to the hand)
Units metres. Bow plane = YZ: limbs along Z, string side +Y (archer), target -Y, thickness X.
Origin of every part = grip centre, so Roblox can weld it to the (left) hand.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

COLL = "Bow"
OFFSET_X = 8.0
COL = {  # sRGB
    "limb": (0.16, 0.22, 0.42),
    "inlay": (0.35, 0.85, 1.00),
    "silver": (0.78, 0.80, 0.86),
    "leather": (0.30, 0.18, 0.12),
    "crystal": (0.45, 0.90, 1.00),
    "string": (0.85, 0.95, 1.00),
}
NOCK = (0.30, 0.76)  # (y, z) of the upper nock; lower nock mirrored


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get("Bow_" + name) or bpy.data.materials.new("Bow_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(COL[name]), 1)
    bsdf.inputs["Roughness"].default_value = 0.35
    if name in ("inlay", "crystal"):
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin(COL[name]), 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 2.5
    m.diffuse_color = (*lin(COL[name]), 1)
    return m


old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)


def make(name, colname, bm):
    name = "Bow_" + name  # unique in the .blend (the greatsword also has a "Blade")
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(material(colname))
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (OFFSET_X, 0, 0)
    return ob


def catmull(pts, n):
    """Sample a Catmull-Rom spline through 2D points (y, z) -> n points."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    segs = len(pts) - 1
    for i in range(n):
        u = i / (n - 1) * segs
        k = min(int(u), segs - 1)
        t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def sweep(bm, center, width, thick, flat=0.6, offset=0.0, t0=0.0, t1=1.0, mirror=False):
    """Hexagonal ribbon along a YZ centreline. width/thick: f(t) half sizes. offset: shift along the
    section normal (negative = toward the target side)."""
    n = len(center)
    i0, i1 = int(t0 * (n - 1)), int(t1 * (n - 1))
    rings = []
    for i in range(i0, i1 + 1):
        t = i / (n - 1)
        a = center[max(0, i - 1)]
        b = center[min(n - 1, i + 1)]
        T = (b - a).normalized()
        N = Vector((-T.y, T.x)) if T.x * 0 == 0 else None  # (y, z) rotate 90 deg: normal in the bow plane
        N = Vector((T.y, -T.x))  # points toward +Y side (archer) for an upward tangent
        c = center[i] + N * offset
        w, h = width(t), thick(t)
        sec = [(-w, 0), (-w * flat, -h), (w * flat, -h), (w, 0), (w * flat, h), (-w * flat, h)]
        ring = []
        for x, s in sec:
            y, z = c.x + N.x * s, c.y + N.y * s
            ring.append(bm.verts.new((x, y, -z if mirror else z)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(6):
            f = (ra[k], ra[(k + 1) % 6], rb[(k + 1) % 6], rb[k])
            bm.faces.new(tuple(reversed(f)) if mirror else f)
    for ring, rev in ((rings[0], not mirror), (rings[-1], mirror)):
        bm.faces.new(tuple(reversed(ring)) if rev else ring)


# limb centreline (y, z) from the riser top to the recurve tip
LIMB = catmull([(0.0, 0.14), (0.035, 0.33), (0.12, 0.52), (0.235, 0.665), (NOCK[0], NOCK[1]),
                (0.285, 0.825), (0.225, 0.87), (0.165, 0.875)], 30)
NT = 0.62  # parameter of the nock along LIMB (approx.)
width = lambda t: 0.05 - 0.024 * t
thick = lambda t: 0.024 - 0.01 * t

bm = bmesh.new()
for mir in (False, True):
    sweep(bm, LIMB, width, thick, mirror=mir)
make("Blade", "limb", bm)  # named Blade: the game looks for Blade.StringTop / StringBottom

bm = bmesh.new()
for mir in (False, True):
    sweep(bm, LIMB, lambda t: width(t) * 0.32, lambda t: 0.005, offset=-(thick(0) - 0.002), t0=0.06, t1=0.86, mirror=mir)
make("Inlay", "inlay", bm)

# riser: leather grip + silver caps
oct_ = lambda rx, ry: [(rx * math.cos(a), ry * math.sin(a)) for a in [i * math.pi / 4 + math.pi / 8 for i in range(8)]]


def loft_z(bm, stations):
    rings = [[bm.verts.new((x, y, z)) for x, y in pts] for z, pts in stations]
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


bm = bmesh.new()
loft_z(bm, [(-0.09, oct_(0.03, 0.032)), (0.0, oct_(0.033, 0.036)), (0.09, oct_(0.03, 0.032))])
make("Handle", "leather", bm)
bm = bmesh.new()
for sgn in (1, -1):
    zs = [0.085, 0.115, 0.16]
    rs = [0.042, 0.05, 0.036]
    st = [(sgn * z, oct_(r, r * 1.15)) for z, r in zip(zs, rs)]
    loft_z(bm, st if sgn > 0 else st[::-1])
make("Caps", "silver", bm)


def gem(c, r, segs=6, rings=4):
    bm = bmesh.new()
    g = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in g["verts"]:
        v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + Vector(c)
    return bm


bm = gem((0, -0.05, 0.125), (0.03, 0.035, 0.05))  # crystal on the target side above the grip
bm2 = None
make("Crystal", "crystal", bm)
bm = bmesh.new()
tip = LIMB[-1]
for sgn in (1, -1):
    g = bmesh.ops.create_uvsphere(bm, u_segments=4, v_segments=4, radius=1.0)
    for v in g["verts"]:
        v.co = Vector((v.co.x * 0.022, v.co.y * 0.045 + tip.x - 0.02, (v.co.z * 0.022 + tip.y) * sgn))
make("TipCrystals", "crystal", bm)

# rest string
bm = bmesh.new()
loft_z(bm, [(-NOCK[1], [(x, y + NOCK[0]) for x, y in oct_(0.005, 0.005)]),
            (NOCK[1], [(x, y + NOCK[0]) for x, y in oct_(0.005, 0.005)])])
make("String", "string", bm)

bpy.context.view_layer.update()
tris = 0
for o in coll.objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print("[BOW] parts", len(coll.objects), "tris", tris, "nock", NOCK)
