"""Aetherspire logo: custom 'spire' letterforms (not a font). Every upright stem ends in a pointed spire.
Glyph = (width, adds[list of polygons], subs[list of polygons]); coordinates in a cap-height-100 grid.
build_word(text, ...) returns Blender objects (letters) facing +Z; units: 1 grid unit = 0.1 BU.
Does NOT touch any existing asset; everything goes in the collection you pass."""
import bpy, bmesh
from mathutils import Vector

S = 18  # stem


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def spike(x0, x1, y=100, h=16):
    return [(x0, y), (x1, y), ((x0 + x1) / 2, y + h)]


def stem(x, y0=0, y1=100, w=S, spire=True, foot=False):
    out = [rect(x, y0, x + w, y1)]
    if spire:
        out.append(spike(x, x + w, y1, 16))
    if foot:
        out.append([(x, y0), (x + w, y0), (x + w / 2, y0 - 10)])
    return out


def bar(x0, x1, y0, y1, c=8, left=True, right=True):
    """horizontal bar with chamfered (pointed) ends"""
    a = c if left else 0
    b = c if right else 0
    return [(x0 + a, y1), (x1 - 0, y1), (x1 - b, y0), (x0, y0)] if False else [(x0, y0 + (0 if left else 0)), (x1 - b, y0), (x1, y1 - (0 if right else 0)), (x0 + a, y1)]


GLYPHS = {}

# A : two legs meeting in a tall spire, gem-notch bar low (no crossbar through the middle)
GLYPHS["A"] = (112, [
    [(0, 0), (21, 0), (64, 100), (48, 100)],
    [(112, 0), (91, 0), (48, 100), (64, 100)],
    [(24, 22), (88, 22), (82, 38), (30, 38)],
    spike(46, 66, 98, 34),
], [])
GLYPHS["E"] = (74, [
    *stem(0, spire=True), [(0, 82), (66, 82), (74, 100), (0, 100)],
    [(0, 41), (54, 41), (62, 59), (0, 59)], [(0, 0), (74, 0), (66, 18), (0, 18)],
], [])
GLYPHS["T"] = (92, [
    [(0, 82), (92, 82), (84, 100), (8, 100)], [(37, 0), (55, 0), (55, 84), (37, 84)],
    spike(37, 55, 100, 14), [(37, 0), (55, 0), (46, -12)],
], [])
GLYPHS["H"] = (90, [*stem(0), *stem(72), [(18, 42), (72, 42), (72, 58), (18, 58)]], [])
GLYPHS["I"] = (18, [*stem(0)], [])
GLYPHS["L"] = (74, [*stem(0), [(0, 0), (74, 0), (66, 18), (0, 18)]], [])
GLYPHS["N"] = (98, [*stem(0), *stem(80), [(0, 100), (22, 100), (98, 0), (76, 0)]], [])
GLYPHS["P"] = (80, [
    *stem(0), [(0, 46), (62, 46), (80, 62), (80, 88), (66, 100), (0, 100)],
], [[(18, 62), (56, 62), (62, 68), (62, 80), (56, 84), (18, 84)]])
GLYPHS["R"] = (86, [
    *stem(0), [(0, 46), (62, 46), (80, 62), (80, 88), (66, 100), (0, 100)],
    [(34, 46), (58, 46), (86, 0), (62, 0)],
], [[(18, 62), (56, 62), (62, 68), (62, 80), (56, 84), (18, 84)]])
GLYPHS["S"] = (78, [
    [(6, 82), (72, 82), (78, 100), (14, 100)],            # top
    rect(0, 50, 18, 92),                                   # upper left
    [(0, 41), (66, 41), (72, 59), (6, 59)],               # middle
    rect(58, 8, 76, 50),                                   # lower right
    [(0, 0), (64, 0), (70, 18), (6, 18)],                 # bottom
], [])
GLYPHS["O"] = (100, [
    [(24, 0), (76, 0), (100, 24), (100, 76), (76, 100), (24, 100), (0, 76), (0, 24)],
], [[(30, 18), (70, 18), (82, 30), (82, 70), (70, 82), (30, 82), (18, 70), (18, 30)]])
GLYPHS["C"] = (84, [
    [(24, 0), (84, 0), (76, 18), (30, 18), (18, 30), (18, 70), (30, 82), (76, 82), (84, 100), (24, 100), (0, 76), (0, 24)],
], [])
GLYPHS[" "] = (40, [], [])


def _solid(bm, pts, depth):
    vs = [bm.verts.new((x * 0.1, y * 0.1, 0)) for x, y in pts]
    f = bm.faces.new(vs)
    if f.normal.z < 0:
        f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    ve = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, depth), verts=ve)


def _mesh_obj(polys, depth, name, coll):
    bm = bmesh.new()
    for p in polys:
        _solid(bm, p, depth)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def _bool(a, b, op):
    m = a.modifiers.new("bool", "BOOLEAN")
    m.operation = op
    m.object = b
    m.solver = "EXACT"
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.modifier_apply(modifier=m.name)


def build_glyph(ch, depth, coll, name):
    w, adds, subs = GLYPHS[ch]
    if not adds:
        return None, w
    base = _mesh_obj([adds[0]], depth, name, coll)
    for i, p in enumerate(adds[1:]):
        t = _mesh_obj([p], depth, name + "_t", coll)
        _bool(base, t, "UNION")
        bpy.data.objects.remove(t, do_unlink=True)
    for p in subs:
        t = _mesh_obj([p], depth * 3, name + "_s", coll)
        t.location.z = -depth
        bpy.context.view_layer.update()
        # move cutter down by applying its location
        t.data.transform(t.matrix_world)
        t.location = (0, 0, 0)
        _bool(base, t, "DIFFERENCE")
        bpy.data.objects.remove(t, do_unlink=True)
    return base, w


def finish(o, mats, rim=0.42, inset_depth=-0.55, bevel=0.07):
    """front-face inset: gold rim + recessed navy face (material slot 1), then a tiny bevel for highlights"""
    me = o.data
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.03, verts=bm.verts, edges=bm.edges)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    top = [f for f in bm.faces if f.normal.z > 0.99]
    r = bmesh.ops.inset_region(bm, faces=top, thickness=rim, depth=inset_depth, use_boundary=True, use_even_offset=True)
    for f in top:  # the original top faces become the recessed inner panel (navy); the new rim faces stay gold
        f.material_index = 1
    bm.to_mesh(me)
    bm.free()
    b = o.modifiers.new("bev", "BEVEL")
    b.width = bevel
    b.segments = 2
    b.limit_method = "ANGLE"
    b.angle_limit = 0.9
    for p in me.polygons:
        p.use_smooth = False


def build_word(text, coll, mats, depth=2.0, scale=1.0, gap=14, name="L", glyph_scale=None):
    """lay out text left to right; returns (objects, total_width_in_BU)"""
    x = 0.0
    objs = []
    for i, ch in enumerate(text):
        g, w = build_glyph(ch, depth, coll, f"{name}_{i}_{ch}")
        if g is not None:
            g.location.x = x * 0.1 * scale
            g.scale = (scale, scale, 1)
            bpy.context.view_layer.update()
            finish(g, mats, rim=0.42 * scale, inset_depth=-0.55 * scale, bevel=0.07 * scale)
            objs.append(g)
        x += w + gap
    total = (x - gap) * 0.1 * scale
    return objs, total



def build_custom(adds, subs, depth, coll, name, scale=1.0, mats=None, rim=0.42, bevel=0.07):
    """arbitrary polygon shape (grid units) with the same rim + navy-panel finish"""
    base = _mesh_obj([adds[0]], depth, name, coll)
    for i, p in enumerate(adds[1:]):
        t = _mesh_obj([p], depth, name + "_t", coll)
        _bool(base, t, "UNION")
        bpy.data.objects.remove(t, do_unlink=True)
    for p in subs:
        t = _mesh_obj([p], depth * 3, name + "_s", coll)
        t.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -depth)))
        _bool(base, t, "DIFFERENCE")
        bpy.data.objects.remove(t, do_unlink=True)
    base.scale = (scale, scale, 1)
    bpy.context.view_layer.update()
    if mats:
        finish(base, mats, rim=rim * scale, inset_depth=-0.55 * scale, bevel=bevel * scale)
    return base


def diamond(coll, name, mat, size=1.0, h=1.4):
    bm = bmesh.new()
    s = size
    v = [bm.verts.new(p) for p in [(0, s * 1.5, 0), (s, 0, 0), (0, -s * 1.5, 0), (-s, 0, 0), (0, 0, h), (0, 0, -h * 0.2)]]
    for f in [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o
