"""
Baby low-poly dragon pet (user 2026-12-10, ref/pets/simple_2.jpg): mint-teal body, cream belly / wing membranes, gold horns / spikes / claws / collar, cyan crystal pendant.
Every main part is its OWN closed mesh object (head, body, 4 legs, 2 wings (+ membranes), tail (+ tip), 2 horns, 2 ear fins, collar + crystal, belly plates, spikes, claws, eyes),
faceted (convex-hull) low-poly with small bevels, flat shaded, origin on its joint, parented for assembly / rigging.
Scene Poling_Anim, collection "SimpleDragon", centred at X = DR_CX (default 31). Front = -Y, up = +Z, floor z = 0. Reference scale: 1 px of the ref side view = 0.003 m.
Run: exec(open(r"<repo>/Assets/Blender/scripts/pet_dragon_build.py", encoding="utf-8").read())
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

CX = globals().get("DR_CX", 31.0)
# colour VARIANTS (user 2026-12-10: "add a red and a gold dragon beside it"): DR_VARIANT = "teal" (default) | "red" | "green"; each variant builds into its own collection (SimpleDragon, SimpleDragon_Red, SimpleDragon_Green)
# with its own materials and object-name suffix, so all three can stand side by side (run the script once per variant with a different DR_CX).
VARIANT = globals().get("DR_VARIANT", "teal")
SUF = {"teal": "", "red": "_Red", "green": "_Green"}[VARIANT]
COLNAME = "SimpleDragon" + SUF
BASE_COL = {                    # flat base colours = the MIDDLE stop of each ramp (teal = the original colours)
    "teal": {"teal": (74, 170, 178), "cream": (236, 208, 124), "gold": (226, 188, 102), "collar": (214, 160, 58)},
    "red":  {"teal": (192, 54, 58),  "cream": (240, 206, 128), "gold": (232, 192, 104), "collar": (214, 160, 58)},
    "green": {"teal": (96, 180, 74), "cream": (236, 208, 124), "gold": (226, 188, 102), "collar": (214, 160, 58)},      # leaf green, clearly different from the blue-teal original
}[VARIANT]
CLAWS = globals().get("DR_CLAWS", True)   # sharp gold claws back (user 2026-12-10), bases sunk ~2 cm into the toe so they grow out of the foot
sc = bpy.data.scenes["Poling_Anim"]
bpy.context.window.scene = sc

old = bpy.data.collections.get(COLNAME)
if old:
    for o in list(old.objects):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            (bpy.data.meshes if isinstance(me, bpy.types.Mesh) else bpy.data.armatures).remove(me)
    bpy.data.collections.remove(old)
col = bpy.data.collections.new(COLNAME)
sc.collection.children.link(col)

def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def mat(name, rgb, emit=None, strength=0.0, rough=0.85):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lc = tuple(lin(x) for x in rgb)
    b.inputs["Base Color"].default_value = (*lc, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*(lin(x) for x in emit), 1)
        b.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*lc, 1)
    return m
M = {
    # ONE flat shade per material (user 2026-12-10: "paint a single shade for now, I will start a new gradient based on the CAT, not on the ref"): back to the original flat colours.
    # The per-facet ramp (RAMPS, sampled from the ref) is kept but OFF; DR_GRADIENT=True turns it back on.
    "teal":  mat("DR_Teal" + SUF, BASE_COL["teal"]),
    "cream": mat("DR_Cream" + SUF, BASE_COL["cream"]),
    "gold":  mat("DR_Gold" + SUF, BASE_COL["gold"]),
    "collar": mat("DR_Collar" + SUF, BASE_COL["collar"], rough=0.45),
    # soft self-lit gold for the horns and spikes (user 2026-12-10: "make the spikes and horns light-emitting objects but keep the colour, not too much"): the emission uses the SAME colour as the part
    # (vertex colour in gradient mode), strength DR_GLOW (default 0.35); DR_GLOW=0 turns it off
    # glowing "energy veins" on the wing membranes (user 2026-12-10): bright thin lines that follow the wing bones; colour per variant, flat emission (no vertex colour)
    "wingglow": mat("DR_WingGlow" + SUF, {"teal": (70, 225, 240), "red": (255, 120, 40), "green": (130, 255, 70)}[VARIANT],
                    {"teal": (50, 220, 245), "red": (255, 90, 20), "green": (110, 255, 50)}[VARIANT], globals().get("DR_WINGGLOW_STRENGTH", 1.3), rough=0.4),
    # tail FLAME (user 2026-12-10): a burning tuft instead of the gold tail spike; outer tongues = saturated colour per variant, core = a lighter, hotter tint (red = fire, teal = cold blue flame, green = spirit flame)
    "flame": mat("DR_Flame" + SUF, {"teal": (40, 190, 250), "red": (255, 84, 24), "green": (84, 232, 56)}[VARIANT],
                 {"teal": (30, 170, 255), "red": (255, 70, 10), "green": (70, 235, 40)}[VARIANT], globals().get("DR_FLAME_STRENGTH", 1.6), rough=0.5),
    "flamecore": mat("DR_FlameCore" + SUF, {"teal": (200, 255, 255), "red": (255, 222, 110), "green": (220, 255, 150)}[VARIANT],
                     {"teal": (190, 255, 255), "red": (255, 210, 90), "green": (210, 255, 140)}[VARIANT], globals().get("DR_FLAME_STRENGTH", 1.6) * 1.2, rough=0.5),
    "glow":  mat("DR_Glow" + SUF, BASE_COL["gold"], BASE_COL["gold"], globals().get("DR_GLOW", 0.35)),
    "crystal": mat("DR_Crystal", (124, 226, 244), (124, 226, 244), 1.2, rough=0.2),
    "sclera": mat("DR_Sclera", (250, 250, 253), rough=0.35),
    "ring":  mat("DR_EyeRing", (18, 38, 92)),         # dark navy eye outline like the ref
    "iris2": mat("DR_Iris2", (118, 206, 240)),        # lighter cyan lower part of the iris (the ref iris fades navy -> blue -> cyan)
    "iris":  mat("DR_Iris", (56, 160, 232)),         # ref blue (red tried 2026-12-10: (222, 44, 48), user: not nice)
    "pupil": mat("DR_Pupil", (14, 34, 92)),
    "shine": mat("DR_Shine", (255, 255, 255), (255, 255, 255), 1.5),
    "earin": mat("DR_EarIn", (160, 176, 182)),
    "dark":  mat("DR_Dark", (30, 70, 80)),
}

# ---------------------------------------------------------------- facet gradient (user 2026-12-10: "grade the colours to match the ref")
# The ref's low-poly facets change HUE as well as brightness (shadow facets bluer, lit facets greener / lighter). Each shaded material gets a dark -> mid -> light colour ramp driven by a per-FACE
# attribute "shade" (0..1) written at the end of the script from the facet's normal (light from top-left-front), its height on the body and a little random facet-to-facet variation.
RAMPS = {
    "DR_Glow":   [(0.0, (196, 164, 94)), (1.0, (242, 226, 174))],      # placeholder: the real colours come from CAT_RAMPS by part name
    "DR_Teal":   [(0.0, (40, 110, 128)), (0.5, (84, 160, 166)), (1.0, (140, 210, 204))],
    "DR_Cream":  [(0.0, (148, 114, 50)), (0.5, (210, 184, 114)), (1.0, (238, 218, 150))],
    "DR_Gold":   [(0.0, (188, 150, 76)), (0.5, (228, 200, 134)), (1.0, (242, 224, 164))],
    "DR_Collar": [(0.0, (100, 72, 30)), (0.5, (160, 120, 54)), (1.0, (204, 158, 76))],
}
def add_ramp(m, stops):
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for n in [n for n in nt.nodes if n.name.startswith("DRramp")]: nt.nodes.remove(n)
    at = nt.nodes.new("ShaderNodeAttribute"); at.name = "DRramp_attr"; at.attribute_type = "GEOMETRY"; at.attribute_name = "shade"
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.name = "DRramp_ramp"
    els = cr.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*(lin(x) for x in stops[0][1]), 1)
    els[1].position, els[1].color = stops[-1][0], (*(lin(x) for x in stops[-1][1]), 1)
    for pos, c in stops[1:-1]:
        e = els.new(pos); e.color = (*(lin(x) for x in c), 1)
    nt.links.new(at.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
# DR_GRADIENT: False = one flat shade;  "cat" = smooth vertical (world z) vertex-colour ramps per part, the way the cat is coloured (pet_simple_cat_colour.py; user 2026-12-10: "grade it like the cat, you pick the colours,
# start from the current base colours");  "ref" = per-facet ramps sampled from the ref picture (tried earlier, not wanted).
GRADIENT = globals().get("DR_GRADIENT", "cat")
for _m in M.values():
    if _m.name[:len(_m.name) - len(SUF)] in RAMPS:
        if GRADIENT == "ref": add_ramp(_m, RAMPS[_m.name])
        elif GRADIENT == "cat":
            _nt = _m.node_tree
            for _n in [n for n in _nt.nodes if n.name.startswith("DRramp")]: _nt.nodes.remove(_n)
            _b = next(n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED")
            _vc = _nt.nodes.new("ShaderNodeVertexColor"); _vc.name = "DRramp_vc"; _vc.layer_name = "Col"
            _nt.links.new(_vc.outputs["Color"], _b.inputs["Base Color"])
            if _m.name.startswith("DR_Glow"): _nt.links.new(_vc.outputs["Color"], _b.inputs["Emission Color"])
        else:                                                    # flat: drop any ramp nodes left from an earlier run and link nothing to Base Color
            _nt = _m.node_tree
            for _n in [n for n in _nt.nodes if n.name.startswith("DRramp")]: _nt.nodes.remove(_n)

# ---------------------------------------------------------------- geometry helpers
def new_bm(): return bmesh.new()
def hull(pts, bevel=0.004):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(Vector(p))
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    dead = list({g for g in (r["geom_interior"] + r["geom_unused"]) if isinstance(g, bmesh.types.BMVert)})
    if dead:
        bmesh.ops.delete(bm, geom=dead, context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        # safety net (user 2026-12-10: thin spikes at the ears came from a bevel on a sharp vertex shooting out 5 cm): pull any vertex that escaped the input's bounding box back inside it
        lo = Vector((min(p[0] for p in pts), min(p[1] for p in pts), min(p[2] for p in pts))) - Vector((bevel,) * 3)
        hi = Vector((max(p[0] for p in pts), max(p[1] for p in pts), max(p[2] for p in pts))) + Vector((bevel,) * 3)
        for v in bm.verts:
            v.co = Vector((min(max(v.co.x, lo.x), hi.x), min(max(v.co.y, lo.y), hi.y), min(max(v.co.z, lo.z), hi.z)))
    return bm

def merge(bms):
    out = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new("tmp")
        b.to_mesh(me); b.free()
        out.from_mesh(me)
        bpy.data.meshes.remove(me)
    return out

def ring(c, t, r, sides=6, squash=(1.0, 1.0), up=Vector((0, 0, 1))):
    t = Vector(t).normalized()
    u = t.cross(up)
    if u.length < 1e-3:
        u = t.cross(Vector((1, 0, 0)))
    u.normalize(); v = t.cross(u).normalized()
    return [Vector(c) + u * (math.cos(2 * math.pi * k / sides + math.pi / sides) * r * squash[0]) + v * (math.sin(2 * math.pi * k / sides + math.pi / sides) * r * squash[1]) for k in range(sides)]

def loft(rings, apex=None):
    bm = bmesh.new()
    rv = [[bm.verts.new(p) for p in rg] for rg in rings]
    n = len(rv[0])
    bm.faces.new(rv[0][::-1])
    if apex is None:
        bm.faces.new(rv[-1])
    for i in range(len(rv) - 1):
        for k in range(n):
            bm.faces.new((rv[i][k], rv[i][(k + 1) % n], rv[i + 1][(k + 1) % n], rv[i + 1][k]))
    if apex is not None:
        a = bm.verts.new(Vector(apex))
        for k in range(n):
            bm.faces.new((rv[-1][k], rv[-1][(k + 1) % n], a))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def tube(path, radii, sides=6, squash=(1.0, 1.0), tip=None, up=Vector((0, 0, 1))):
    rings = []
    for i, p in enumerate(path):
        a = Vector(path[max(i - 1, 0)]); b = Vector(path[min(i + 1, len(path) - 1)])
        rings.append(ring(p, b - a, radii[i], sides, squash, up))
    return loft(rings, apex=tip)

def cone(base, d, h, r, sides=4, squash=(1.0, 1.0)):
    d = Vector(d).normalized()
    return loft([ring(base, d, r, sides, squash)], apex=Vector(base) + d * h)

def rect_ring(c, ho, hi, h):
    bm = bmesh.new()
    def loop(hx, hy, z): return [bm.verts.new((c[0] + sx_ * hx, c[1] + sy_ * hy, c[2] + z)) for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ob_, ot_ = loop(ho[0], ho[1], -h / 2), loop(ho[0], ho[1], h / 2)
    ib_, it_ = loop(hi[0], hi[1], -h / 2), loop(hi[0], hi[1], h / 2)
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((ob_[k], ob_[k2], ot_[k2], ot_[k]))        # outer wall
        bm.faces.new((it_[k], it_[k2], ib_[k2], ib_[k]))        # inner wall
        bm.faces.new((ot_[k], ot_[k2], it_[k2], it_[k]))        # top
        bm.faces.new((ib_[k], ib_[k2], ob_[k2], ob_[k]))        # bottom
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def slab(poly, thick):
    """flat polygon (3D points, fan from poly[1]) extruded by thick along its normal (centred)."""
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(p)) for p in poly]
    w = 1
    faces = []
    for i in range(len(vs)):
        a, b_ = vs[i], vs[(i + 1) % len(vs)]
        if w in (i, (i + 1) % len(vs)):
            continue
        faces.append(bm.faces.new((vs[w], a, b_)))
    bmesh.ops.solidify(bm, geom=faces, thickness=thick)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def finish(name, bm, origin, mkey):
    name = name + SUF
    me = bpy.data.meshes.new(name)
    bmesh.ops.translate(bm, vec=-Vector(origin), verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(M[mkey])
    ob = bpy.data.objects.new(name, me)
    ob.location = (CX + origin[0], origin[1], origin[2])
    col.objects.link(ob)
    return ob

P = {}
def X(sx, x): return sx * x

# ---------------------------------------------------------------- body
body_pts = []
for sx in (1, -1):
    body_pts += [(sx * 0.185, -0.28, 0.42), (sx * 0.205, -0.10, 0.45), (sx * 0.205, 0.12, 0.44), (sx * 0.165, 0.27, 0.37),
                 (sx * 0.14, -0.27, 0.19), (sx * 0.175, -0.10, 0.12), (sx * 0.185, 0.12, 0.12), (sx * 0.14, 0.26, 0.19), (sx * 0.215, 0.0, 0.29)]
P["Body"] = finish("DR_Body", hull(body_pts, 0.006), (0, 0, 0.30), "teal")

# belly plates (cream) as V-shaped chevrons: chest panel (5 slabs) + underside (4 slabs). Each slab is a SKINNED shell: its grid is ray-cast onto the real body surface (so it follows the
# body's curve and never floats), outer layer 8 mm proud of the surface, inner layer 5 mm inside it.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
_bvh = BVHTree.FromObject(P["Body"], bpy.context.evaluated_depsgraph_get())
_BO = Vector((0, 0, 0.30))                       # body object origin in model space (ray casts run in the body's local space)
def _hit(origin, d):
    h = _bvh.ray_cast(Vector(origin) - _BO, Vector(d))
    return (h[0] + _BO, h[1]) if h[0] is not None else (None, None)
def skinned_slab(samples, out=0.008, inn=0.005):
    """samples[r][c] = (surface point, normal) grid -> closed shell."""
    bm = bmesh.new()
    R, C = len(samples), len(samples[0])
    O = [[bm.verts.new(samples[r][c][0] + samples[r][c][1] * out) for c in range(C)] for r in range(R)]
    I = [[bm.verts.new(samples[r][c][0] - samples[r][c][1] * inn) for c in range(C)] for r in range(R)]
    for r in range(R - 1):
        for c in range(C - 1):
            bm.faces.new((O[r][c], O[r][c + 1], O[r + 1][c + 1], O[r + 1][c]))
            bm.faces.new((I[r][c], I[r + 1][c], I[r + 1][c + 1], I[r][c + 1]))
    for c in range(C - 1):
        bm.faces.new((O[0][c], I[0][c], I[0][c + 1], O[0][c + 1]))
        bm.faces.new((O[R - 1][c], O[R - 1][c + 1], I[R - 1][c + 1], I[R - 1][c]))
    for r in range(R - 1):
        bm.faces.new((O[r][0], O[r + 1][0], I[r + 1][0], I[r][0]))
        bm.faces.new((O[r][C - 1], I[r][C - 1], I[r + 1][C - 1], O[r + 1][C - 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm
bl = []
V_DEPTH = 0.030                                  # user 2026-12-10: belly scales are V / chevron shaped (centre dips 30 mm), not rectangles
GAP = 0.006
zs = [0.410, 0.367, 0.324, 0.281, 0.238, 0.195]
for i in range(5):                               # chest: rays go -Y from y = 0 at (x, z)
    w = 0.100 - 0.005 * i
    rows = []
    for z in (zs[i] - GAP / 2, (zs[i] + zs[i + 1]) / 2, zs[i + 1] + GAP / 2):
        row = []
        for k in range(5):
            x = -w + 2 * w * k / 4
            row.append(_hit((x, 0.0, z - V_DEPTH * (1 - abs(x) / w)), (0, -1, 0)))     # V: the middle of each band sits lower
        rows.append(row)
    if all(h[0] is not None for r_ in rows for h in r_):
        bl.append(skinned_slab(rows))
ys = [-0.255, -0.180, -0.105, -0.030, 0.045]
for i in range(4):                               # underside: rays go -Z from z = 0.30 at (x, y)
    w = 0.075
    rows = []
    for y in (ys[i] + GAP / 2, (ys[i] + ys[i + 1]) / 2, ys[i + 1] - GAP / 2):
        row = []
        for k in range(5):
            x = -w + 2 * w * k / 4
            row.append(_hit((x, y + V_DEPTH * (1 - abs(x) / w), 0.30), (0, 0, -1)))   # V pointing toward the tail
        rows.append(row)
    if all(h[0] is not None for r_ in rows for h in r_):
        bl.append(skinned_slab(rows))
P["Belly"] = finish("DR_Belly", merge(bl), (0, -0.15, 0.30), "cream")

# back spikes (gold diamonds along the spine)
bs = []
for (y, z, h, r) in ((-0.10, 0.448, 0.075, 0.040), (0.00, 0.452, 0.075, 0.040), (0.10, 0.448, 0.065, 0.036), (0.19, 0.43, 0.055, 0.032), (0.255, 0.385, 0.045, 0.028)):
    bs.append(cone((0, y, z), (0, -0.2, 1.0), h, r, 4))
P["BackSpikes"] = finish("DR_BackSpikes", merge(bs), (0, 0.05, 0.45), "glow")

# ---------------------------------------------------------------- head
cran = []
for sx in (1, -1):
    # thicker, rounder face (user 2026-12-10: "face too flat"): brow ridge, cheeks that swell out, face front pushed forward to y -0.29, chin
    # V-shaped head in plan view (user 2026-12-10: "from above the head has no V like the ref, the face looks flat / dented in"): widest at the cheeks (y -0.14, x +-0.225),
    # then the face tapers forward to a rounded centre ridge at y -0.31 (x +-0.04), so the outline from above is a V that ends in the muzzle.
    cran += [(sx * 0.15, -0.20, 0.79), (sx * 0.07, -0.28, 0.775),
             (sx * 0.20, -0.19, 0.71), (sx * 0.115, -0.275, 0.70), (sx * 0.04, -0.305, 0.69),
             (sx * 0.225, -0.14, 0.60), (sx * 0.18, -0.235, 0.585), (sx * 0.10, -0.295, 0.60), (sx * 0.04, -0.31, 0.575),
             (sx * 0.19, -0.20, 0.50), (sx * 0.10, -0.29, 0.47), (sx * 0.03, -0.30, 0.465)]
    # back of the head = a true HALF-ROUND (user 2026-12-10: "the back of the head is still flat, it should be a half circle"): seen from above the rear outline is a half ellipse
    # (centre y -0.14 = cheek line, rx 0.225, ry 0.18), seen from the side it is round too: rings of that half ellipse at several heights, narrowing toward the crown and the nape.
    for _z, _k in ((0.80, 0.55), (0.72, 0.92), (0.62, 1.0), (0.52, 0.88), (0.46, 0.66)):    # few big facets = chunky low-poly like the ref
        for _a in (0, 45, 90):
            _t = math.radians(_a)
            cran.append((sx * 0.225 * _k * math.cos(_t), -0.14 + 0.18 * _k * math.sin(_t), _z))
cran += [(0, -0.15, 0.805), (0, -0.01, 0.785)]
# muzzle (user 2026-12-10: "add angles at the mouth like a nose, not flat"): a faceted nose pad (octagon-ish front, wider mid section, merging into the face) + a raised
# nose-bridge ridge that rises from the pad up between the eyes. Two separate hulls so the shape stays angular, not one smooth lump.
NOSE_BRIDGE = globals().get("DR_NOSE_BRIDGE", False)    # the raised nose-bridge ridge between the eyes was rejected by the user (2026-12-10)
snout, bridge = [], []
for sx in (1, -1):
    snout += [(sx * 0.040, -0.370, 0.575), (sx * 0.066, -0.370, 0.553), (sx * 0.074, -0.370, 0.503), (sx * 0.063, -0.370, 0.470), (sx * 0.042, -0.370, 0.456),   # front face of the pad
              (sx * 0.060, -0.322, 0.607), (sx * 0.098, -0.322, 0.585), (sx * 0.108, -0.322, 0.505), (sx * 0.092, -0.322, 0.462), (sx * 0.050, -0.322, 0.452),  # mid section
              (sx * 0.125, -0.220, 0.585), (sx * 0.125, -0.220, 0.455)]                                                                                        # merges into the face
    bridge += [(sx * 0.030, -0.365, 0.572), (sx * 0.026, -0.335, 0.630), (sx * 0.030, -0.290, 0.680), (sx * 0.044, -0.300, 0.605), (sx * 0.046, -0.262, 0.668)]
P["Head"] = finish("DR_Head", merge([hull(cran, 0.018), hull(snout, 0.007)] + ([hull(bridge, 0.005)] if NOSE_BRIDGE else [])), (0, -0.08, 0.46), "teal")

# eyes: dark-blue ring, light-blue iris, pupil, two highlights (flat cylinders on the face front, axis = Y)
def cyl(c, r, d, sides=10):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r, depth=d)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return bm
# ---- eyes: the CAT's eyes (white sclera, iris, pupil, 2 shines, dark lid line; shapes cached in cat_eye_shapes.json) fitted onto the dragon face (user 2026-12-10:
# "cat eyes, but with the white of the eye like the ref"). Each eye is ray-cast onto the real head surface and tilted to its normal.
import json, os
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
_hd = P["Head"]; _hb = BVHTree.FromObject(_hd, bpy.context.evaluated_depsgraph_get()); _ho = _hd.location - Vector((CX, 0, 0))   # model space = object location minus CX
def on_head(x, z):
    loc, nrm, _i, _d = _hb.ray_cast(Vector((x, -0.8, z)) - _ho, Vector((0, 1, 0)))
    return (loc + _ho, nrm) if loc is not None else (None, None)
_EYES = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Pet", "SimpleDragon", "cat_eye_shapes.json"))) if "__file__" in globals() else json.load(open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet\SimpleDragon\cat_eye_shapes.json"))
EYE_X, EYE_Z, EYE_S = 0.090, 0.646, 0.74       # eye centre x (each side), height, scale of the cat eye
ROUND_PUPIL = globals().get("DR_ROUND_PUPIL", False)
# fierce, slanted eye shape (user 2026-12-10: "sharp, fierce eyes"): applied to every eye part in the cat's own coordinates (cat "L" eye: inner end = +x).
# 1) squash the height, 2) widen a little, 3) tilt so the INNER end sits lower (angry slant), 4) flatten the upper half so the top lid is a low straight edge.
EYE_H, EYE_W, EYE_TILT, EYE_LID = 0.76, 1.28, 0.36, 0.50
def fierce(x_, z_):
    x_, z_ = x_ * EYE_W, z_ * EYE_H
    ca, sa = math.cos(EYE_TILT), math.sin(EYE_TILT)
    x_, z_ = x_ * ca + z_ * sa, z_ * ca - x_ * sa
    return x_, (z_ * EYE_LID if z_ > 0 else z_)
INNER_SHIFT, IRIS_K = 0.010, 0.90            # irises a little smaller and pushed toward the nose so the white of the eye shows on the OUTER side, like the ref
SKIN, DOME_K, REF_Y = 0.004, 0.45, 0.034      # the cat's eye parts are domes: REF_Y = the sclera's equator (depth 0.034). Equator rim is laid flush on the skin (+4 mm), the front half
                                              # then stands out as a dome (height x 0.45), the back half hides under the skin. Layers keep the cat's order (sclera < iris < pupil < shine).; the cat's layer gaps (sclera < iris < pupil < shine) are squeezed to 55 %
def eye_part(kinds, mkey, name):
    """every vertex of the cat's eye is ray-cast onto the head surface (user 2026-12-10: "stick to the skin, follow its contour, don't sink"): position = skin point +
    normal * (SKIN + layer height). The cat mesh's depth (y) only gives the layer height; the back of the thick sclera is simply pushed under the skin."""
    bms = []
    for sx in (-1, 1):                         # cat "L" eye sits at -x; the +x eye is its mirror
        for kd in kinds:
            bm = bmesh.new(); data = _EYES[kd]
            vs = []
            for v in data["v"]:
                x_, z_ = v[0], v[2]
                if kd in ("Iris", "Pupil", "Shine", "Shine2"):
                    x_, z_ = x_ * IRIS_K + INNER_SHIFT, z_ * IRIS_K
                x_, z_ = fierce(x_, z_)
                px = sx * EYE_X + x_ * (1 if sx < 0 else -1) * EYE_S
                pz = EYE_Z + z_ * EYE_S
                h, n = on_head(px, pz)
                if h is None:
                    h, n = Vector((px, -0.285, pz)), Vector((0, -1, 0))
                ref = max(w[1] for w in data["v"]) if kd == "Brow" else REF_Y        # the brow is a single flat blob: flush at its own back
                lift = SKIN + ((ref - v[1]) * DOME_K if v[1] <= ref else -(v[1] - ref))
                if ROUND_PUPIL and kd in ("Shine", "Shine2"): lift += 0.008   # highlights sit on top of the round pupil
                vs.append(bm.verts.new(h + n * lift))
            for f in data["f"]:
                try: bm.faces.new([vs[i] for i in f[::(1 if sx < 0 else -1)]])
                except ValueError: pass
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            bms.append(bm)
    return finish("DR_" + name, merge(bms), (0, -0.285, EYE_Z), mkey)
CAT_EYES = globals().get("DR_CAT_EYES", False)      # the blocky cat's eye shapes (used until 2026-12-10); default is now the ref's eyes, drawn below
if CAT_EYES:
    P["EyeWhite"] = eye_part(("Sclera",), "sclera", "EyeWhite")
    P["EyeIris"] = eye_part(("Iris",), "iris", "EyeIris")
def round_pupil(name, r=0.027, seg=16):
    """round dark pupil (user 2026-12-10: "round pupil inside the eye"): a flat disc centred on the iris, laid on the iris dome (1.5 mm over it), every vertex ray-cast onto the skin."""
    iv = _EYES["Iris"]["v"]
    cx, cz = sum(v[0] for v in iv) / len(iv) * IRIS_K + INNER_SHIFT, sum(v[2] for v in iv) / len(iv) * IRIS_K
    bms = []
    for sx in (-1, 1):
        bm = bmesh.new()
        def pt(dx, dz, lift):
            x_, z_ = cx + dx, cz + dz
            px = sx * EYE_X + x_ * (1 if sx < 0 else -1) * EYE_S; pz = EYE_Z + z_ * EYE_S
            h, n = on_head(px, pz)
            if h is None: h, n = Vector((px, -0.285, pz)), Vector((0, -1, 0))
            return bm.verts.new(h + n * lift)
        top_l, bot_l = SKIN + (REF_Y + 0.0066) * DOME_K + 0.0015, SKIN + (REF_Y + 0.0066) * DOME_K - 0.0035
        ft = [pt(r * math.cos(2 * math.pi * i / seg) * (1 if sx < 0 else -1), r * 1.12 * math.sin(2 * math.pi * i / seg), top_l) for i in range(seg)]
        bk = [pt(r * math.cos(2 * math.pi * i / seg) * (1 if sx < 0 else -1), r * 1.12 * math.sin(2 * math.pi * i / seg), bot_l) for i in range(seg)]
        bm.faces.new(ft); bm.faces.new(bk[::-1])
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((ft[i], bk[i], bk[j], ft[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bms.append(bm)
    return finish("DR_" + name, merge(bms), (0, -0.285, EYE_Z), "pupil")
if CAT_EYES:
    P["EyePupil"] = round_pupil("EyePupil") if ROUND_PUPIL else eye_part(("Pupil",), "pupil", "EyePupil")
    P["EyeShine"] = eye_part(("Shine", "Shine2"), "shine", "EyeShine")
else:
    EYE_STYLE = globals().get("DR_EYE_STYLE", "round")    # "round" = the ref's round eyes (back to them, smaller); "tsurime" = narrow upturned almond eyes (tried 2026-12-10)
    if EYE_STYLE == "tsurime":
        # ---- TSURIME eyes (user 2026-12-10: "make the eyes smaller, Tsurime style"): narrow almond eyes whose OUTER corner is long, sharp and raised; thick dark upper lid line; the iris is
        # cropped by the lids. Same layered look as before (navy outline, white, blue iris fading to cyan, navy pupil, 2 highlights), every vertex ray-cast onto the skin.
        EYE_Z, TS_TILT = 0.645, 0.30                         # eye height, upward tilt of the outer corner (radians, ~17 deg)
        PEAK = 0.38                                          # the lid peaks 38 % from the inner corner -> long tapering outer corner
        def lid(x, h, w):
            t = (x + w) / (2 * w)
            if t <= 0 or t >= 1: return 0.0
            u = t / PEAK if t <= PEAK else 1 - (t - PEAK) / (1 - PEAK)
            return h * math.sin(math.pi / 2 * u) ** 0.9
        def almond(w, hu, hl, n=14):
            up = [(-w + 2 * w * i / n, lid(-w + 2 * w * i / n, hu, w)) for i in range(n + 1)]
            lo = [(-w + 2 * w * i / n, -lid(-w + 2 * w * i / n, hl, w)) for i in range(n, -1, -1)]
            return up + lo[1:-1]
        def ellipse(cx, cz, rx, ry, n=20):
            return [(cx + rx * math.cos(2 * math.pi * i / n), cz + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
        SW, SHU, SHL = 0.041, 0.0215, 0.0155               # the white (sclera) almond; everything else is clipped to it
        def clip_to_lids(pts, m=0.0012):
            return [(x, max(-lid(x, SHL, SW) + m, min(lid(x, SHU, SW) - m, z))) if abs(x) < SW else (x, 0.0) for (x, z) in pts]
        def disc(name, shapes, mkey):
            """shapes: list of (points in the unrotated eye frame [x measured toward the OUTSIDE of the face, z up], lift above the skin, tilt?)"""
            bms = []
            ca, sa = math.cos(TS_TILT), math.sin(TS_TILT)
            for sx in (-1, 1):
                bm = bmesh.new()
                for (pts, lift) in shapes:
                    ft, bk = [], []
                    for (x_, z_) in pts:
                        xo, zo = x_ * ca - z_ * sa, x_ * sa + z_ * ca          # tilt: outer corner (x > 0) goes UP
                        px, pz = sx * EYE_X + xo * sx, EYE_Z + zo
                        h, n = on_head(px, pz)
                        if h is None: h, n = Vector((px, -0.285, pz)), Vector((0, -1, 0))
                        ft.append(bm.verts.new(h + n * lift)); bk.append(bm.verts.new(h + n * (lift - 0.0035)))
                    bm.faces.new(ft); bm.faces.new(bk[::-1])
                    for i in range(len(ft)):
                        j = (i + 1) % len(ft)
                        bm.faces.new((ft[i], bk[i], bk[j], ft[j]))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                bms.append(bm)
            return finish("DR_" + name, merge(bms), (0, -0.285, EYE_Z), mkey)
        S0 = SKIN
        P["EyeRing"] = disc("EyeRing", [(almond(0.047, 0.029, 0.019), S0 + 0.0005)], "ring")
        P["EyeWhite"] = disc("EyeWhite", [([(x, z - 0.0015) for (x, z) in almond(SW, SHU, SHL)], S0 + 0.0030)], "sclera")
        P["EyeIris"] = disc("EyeIris", [(clip_to_lids(ellipse(-0.006, -0.001, 0.0165, 0.0235)), S0 + 0.0055)], "iris")
        P["EyeIris2"] = disc("EyeIris2", [(clip_to_lids(ellipse(-0.006, -0.011, 0.0125, 0.0085)), S0 + 0.0075)], "iris2")
        P["EyePupil"] = disc("EyePupil", [(clip_to_lids(ellipse(-0.006, 0.002, 0.0075, 0.0135)), S0 + 0.0095)], "pupil")
        P["EyeShine"] = disc("EyeShine", [(ellipse(-0.012, 0.0085, 0.0055, 0.0055, 10), S0 + 0.0120), (ellipse(0.002, 0.000, 0.003, 0.003, 8), S0 + 0.0120)], "shine")
    else:
        # ---- the REF's round eyes, SMALLER (user 2026-12-10: "back to the previous eyes, but smaller"): big tall oval eyes, dark navy outline (thicker on top), white showing on the OUTER side,
        # blue iris fading to cyan, navy pupil, 2 highlights up-left. K scales the whole eye (it was 1.0 before). Each layer is a thin disc ray-cast onto the skin.
        K = globals().get("DR_EYE_K", 0.72)
        FIERCE_TILT = globals().get("DR_EYE_TILT", 0.24)     # radians (~14 deg): the OUTER end of each eye sits higher than the inner end (user 2026-12-10: "slanted up a bit more from the middle, for fierceness")
        EYE_Z = 0.648
        def disc(layers_name, specs, mkey, seg=22):
            """specs: list of (cx, cz, rx, ry, lift, outward) in eye-local coords (x measured toward the OUTSIDE of the face when outward=True, screen x otherwise)."""
            bms = []
            for sx in (-1, 1):
                bm = bmesh.new()
                for (cx, cz, rx, ry, lift, outward, ztop) in specs:
                    cx, cz, rx, ry = cx * K, cz * K, rx * K, ry * K
                    ztop = ztop * K if ztop is not None else None
                    ft, bk = [], []
                    for i in range(seg):
                        a_ = 2 * math.pi * i / seg
                        lx = cx + rx * math.cos(a_)
                        xo = lx if outward else lx * sx                       # x measured toward the OUTSIDE of the face
                        zl = cz + ry * math.sin(a_)
                        if ztop is not None: zl = min(zl, ztop)             # anime flat upper lid: everything above the lid line is cut off straight
                        xo, zl = xo * math.cos(FIERCE_TILT) - zl * math.sin(FIERCE_TILT), xo * math.sin(FIERCE_TILT) + zl * math.cos(FIERCE_TILT)   # tilt the whole eye: outer end UP (fierce)
                        px = sx * EYE_X + xo * sx
                        pz = EYE_Z + zl
                        h, n = on_head(px, pz)
                        if h is None: h, n = Vector((px, -0.285, pz)), Vector((0, -1, 0))
                        ft.append(bm.verts.new(h + n * lift)); bk.append(bm.verts.new(h + n * (lift - 0.0035)))
                    bm.faces.new(ft); bm.faces.new(bk[::-1])
                    for i in range(seg):
                        j = (i + 1) % seg
                        bm.faces.new((ft[i], bk[i], bk[j], ft[j]))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                bms.append(bm)
            return finish("DR_" + layers_name, merge(bms), (0, -0.285, EYE_Z), mkey)
        S0 = SKIN
        # anime upper lid (user 2026-12-10: "top of the eyes straight like anime, and only half of the iris visible"): a flat top edge. The ring (dark lid line) is cut at z +0.026,
        # the white 0.014 lower so a thick dark lid line shows; the iris + pupil are cut at the white's top, so only ~60 % of the iris is visible, like an anime half-lidded eye.
        LID_R, LID_W = 0.026, 0.012
        P["EyeRing"] = disc("EyeRing", [(0.0, -0.006, 0.050, 0.060, S0 + 0.0005, True, LID_R)], "ring")
        P["EyeWhite"] = disc("EyeWhite", [(0.0, -0.010, 0.045, 0.054, S0 + 0.0030, True, LID_W)], "sclera")
        P["EyeIris"] = disc("EyeIris", [(-0.007, -0.004, 0.034, 0.046, S0 + 0.0055, True, LID_W)], "iris")
        P["EyeIris2"] = disc("EyeIris2", [(-0.007, -0.027, 0.026, 0.020, S0 + 0.0075, True, LID_W)], "iris2")
        P["EyePupil"] = disc("EyePupil", [(-0.007, 0.002, 0.016, 0.025, S0 + 0.0095, True, LID_W)], "pupil")
        P["EyeShine"] = disc("EyeShine", [(-0.006, -0.002, 0.0095, 0.0095, S0 + 0.0120, False, None), (0.012, -0.015, 0.005, 0.005, S0 + 0.0120, False, None)], "shine", seg=10)

# ---- angry brows (user 2026-12-10: "fierce brows shaped like a water drop"): a black teardrop over each eye, round head on the OUTSIDE, the tip pointing down toward the nose,
# tilted so the inner ends are lower (the "angry" slant). Laid on the skin with ray casts like the nostrils.
BROW = [(-0.036, 0.0), (-0.022, 0.006), (-0.006, 0.011), (0.008, 0.0135), (0.021, 0.012), (0.030, 0.006), (0.032, -0.001), (0.029, -0.008), (0.020, -0.0125), (0.008, -0.0125), (-0.006, -0.009), (-0.022, -0.004)]
BROW_X, BROW_Z, BROW_TILT = 0.092, 0.700, 0.42      # centre of each brow, height, tilt in radians (24 degrees)
bms_ = []
for sx in (1, -1):
    bm = bmesh.new(); fr, bk = [], []
    for (u, v) in BROW:
        ca, sa = math.cos(BROW_TILT), math.sin(BROW_TILT)      # rotate in the face plane so the tip (u < 0, the inner end) sits lower; the other side mirrors in x
        px, pz = sx * BROW_X + (u * ca - v * sa) * sx, BROW_Z + (u * sa + v * ca)
        h, n = on_head(px, pz)
        if h is None: h, n = Vector((px, -0.27, pz)), Vector((0, -1, 0))
        fr.append(bm.verts.new(h + n * 0.0035)); bk.append(bm.verts.new(h - n * 0.003))
    k_ = len(fr)
    bm.faces.new(fr); bm.faces.new(bk[::-1])
    for i in range(k_):
        j = (i + 1) % k_
        bm.faces.new((fr[i], bk[i], bk[j], fr[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bms_.append(bm)
if globals().get("DR_BROWS", True):                 # user 2026-12-10: brows back in (DR_BROWS=False removes them)
    P["EyeBrow"] = finish("DR_EyeBrow", merge(bms_), (0, -0.27, BROW_Z), "pupil")
else:
    for b_ in bms_: b_.free()

# ---- nostrils (user 2026-12-10): two black curved teardrops stuck on the front of the snout, tips pointing down and in. No mouth line.
TEAR = [(-0.016, -0.010), (-0.004, -0.008), (0.006, -0.002), (0.011, 0.006), (0.010, 0.013), (0.003, 0.017), (-0.004, 0.015), (-0.010, 0.009)]
nm_ = []
for sx in (1, -1):
    hit, nrm = on_head(sx * 0.034, 0.540)
    U = (Vector((1, 0, 0)) - nrm * nrm.x).normalized(); V = nrm.cross(U)
    if V.z < 0: V = -V
    bm = bmesh.new()
    fr, bk = [], []
    for (u, v) in TEAR:
        uu = u * sx
        pt = hit + U * uu + V * v
        fr.append(bm.verts.new(pt + nrm * 0.0012)); bk.append(bm.verts.new(pt - nrm * 0.0030))
    n = len(fr)
    bm.faces.new(fr); bm.faces.new(bk[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((fr[i], bk[i], bk[j], fr[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    nm_.append(bm)
P["Nose"] = finish("DR_Nose", merge(nm_), (0, -0.385, 0.54), "dark")

MOUTH_STYLE = globals().get("DR_MOUTH", "none")     # "none" = no mouth line (user 2026-12-10: "remove the mouth"), "zigzag" = the jagged smile line of the ref, "omega" = cartoon-cat w mouth, "cat" = the stem copied from the blocky cat (rejected)
if MOUTH_STYLE == "none":
    pass
elif MOUTH_STYLE == "zigzag":
    # ---- mouth (user 2026-12-10): a thin dark ZIGZAG line along the lower edge of the snout front, like the ref's jagged mouth, long enough to reach the rounded side edges (4 dips). Ribbon ray-cast onto the skin.
    ZIG = []                                           # smile (user 2026-12-10): the CENTRE starts with a point DOWN, the two ENDS finish with points UP; 7 points, up-down-up-DOWN-up-down-up
    for i in range(7):
        x = -0.083 + 0.166 * i / 6
        base = 0.010 * (x / 0.083) ** 2                # the whole line curves up toward the ends like a smile
        ZIG.append((round(x, 4), base - (0.0095 if i % 2 else 0.0)))
    MOUTH_Z, MW = 0.488, 0.0030                      # line height on the snout, half width of the stroke
    pl = []
    for i in range(len(ZIG) - 1):
        (x0, z0), (x1, z1) = ZIG[i], ZIG[i + 1]
        for t in (0.0, 1 / 3, 2 / 3):                 # 3 samples per segment so the stroke hugs the snout curve
            pl.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
    pl.append(ZIG[-1])
    mb = bmesh.new()
    top, bot, back_t, back_b = [], [], [], []
    for (x, dz) in pl:
        for sgn, lst, blst in ((1, top, back_t), (-1, bot, back_b)):
            h, n = on_head(x, MOUTH_Z + dz + sgn * MW)
            if h is None: h, n = Vector((x, -0.385, MOUTH_Z + dz)), Vector((0, -1, 0))
            lst.append(mb.verts.new(h + n * 0.0035)); blst.append(mb.verts.new(h - n * 0.003))   # 3.5 mm proud: the stroke bridges facet edges without dipping under the skin
    for i in range(len(pl) - 1):
        mb.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))                 # front
        mb.faces.new((back_t[i], back_b[i], back_b[i + 1], back_t[i + 1]))     # back
        mb.faces.new((top[i], back_t[i], back_t[i + 1], top[i + 1]))           # top edge
        mb.faces.new((bot[i], bot[i + 1], back_b[i + 1], back_b[i]))           # bottom edge
    for a_, b_, c_, d_ in ((top[0], bot[0], back_b[0], back_t[0]), (top[-1], back_t[-1], back_b[-1], bot[-1])):
        mb.faces.new((a_, b_, c_, d_))                                         # end caps
    bmesh.ops.recalc_face_normals(mb, faces=mb.faces[:])
    P["Mouth"] = finish("DR_Mouth", mb, (0, -0.385, MOUTH_Z), "dark")
elif MOUTH_STYLE == "cat":
    # the cat's mouth (the stem under the nose + small lip), cached in cat_mouth_shape.json, fitted onto the snout front like the eyes: every vertex is ray-cast onto the skin
    _MS = json.load(open(r"C:\\Users\\taego\\Desktop\\AETHERSPIRE ONLINE\\Assets\\Blender\\Pet\\SimpleDragon\\cat_mouth_shape.json"))
    M_Z, M_S, M_K = 0.497, 0.8, 0.35                # mouth centre height on the snout, scale, depth squeeze
    mb = bmesh.new(); mv = []
    for v in _MS["v"]:
        px, pz = v[0] * M_S, M_Z + v[2] * M_S
        h, n = on_head(px, pz)
        if h is None: h, n = Vector((px, -0.385, pz)), Vector((0, -1, 0))
        mv.append(mb.verts.new(h + n * (SKIN - v[1] * M_K)))        # v[1] <= 0: depth in front of the cat mouth's back plane
    for f in _MS["f"]:
        try: mb.faces.new([mv[i] for i in f])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(mb, faces=mb.faces[:])
    P["Mouth"] = finish("DR_Mouth", mb, (0, -0.385, M_Z), "dark")
else:
    # cartoon-cat "w" mouth: a short stem from under the nose that splits into two small bowls. Two thin ribbons ray-cast onto the snout skin (like the zigzag).
    OZ, OK_, OW = 0.497, 1.3, 0.0032
    left = [(0.0, 0.016), (0.0, 0.002), (-0.005, -0.005), (-0.011, -0.009), (-0.018, -0.010), (-0.024, -0.006), (-0.028, 0.001)]
    def _ribbon(pts, mb):
        dense = []
        for i in range(len(pts) - 1):
            for t in (0.0, 0.5):
                dense.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t))
        dense.append(pts[-1])
        tp, bt, bkt, bkb = [], [], [], []
        for k, (x, dz) in enumerate(dense):
            ox = OW if abs(x) < 1e-6 else 0.0                 # the vertical stem gets its width sideways, the bowls get it vertically
            for sgn, lst, blst in ((1, tp, bkt), (-1, bt, bkb)):
                px, pz = x * OK_ + (sgn * ox if ox else 0.0), OZ + dz * OK_ + (0.0 if ox else sgn * OW)
                h, n = on_head(px, pz)
                if h is None: h, n = Vector((px, -0.385, pz)), Vector((0, -1, 0))
                lst.append(mb.verts.new(h + n * 0.0035)); blst.append(mb.verts.new(h - n * 0.003))
        for i in range(len(dense) - 1):
            mb.faces.new((tp[i], tp[i + 1], bt[i + 1], bt[i])); mb.faces.new((bkt[i], bkb[i], bkb[i + 1], bkt[i + 1]))
            mb.faces.new((tp[i], bkt[i], bkt[i + 1], tp[i + 1])); mb.faces.new((bt[i], bt[i + 1], bkb[i + 1], bkb[i]))
        for q in ((tp[0], bt[0], bkb[0], bkt[0]), (tp[-1], bkt[-1], bkb[-1], bt[-1])):
            mb.faces.new(q)
    mbs = []
    for sg in (1, -1):
        mb = bmesh.new(); _ribbon([(sg * x, z) for (x, z) in (left if sg == 1 else left[1:])], mb)     # the stem is only built once
        bmesh.ops.recalc_face_normals(mb, faces=mb.faces[:]); mbs.append(mb)
    P["Mouth"] = finish("DR_Mouth", merge(mbs), (0, -0.385, OZ), "dark")

# horns (gold, curved back), ear fins (teal) + grey inner triangles, head spikes
for sx, side in ((1, "L"), (-1, "R")):
    path = [(sx * 0.115, -0.125, 0.765), (sx * 0.135, -0.112, 0.830), (sx * 0.152, -0.075, 0.895), (sx * 0.150, -0.015, 0.945)]
    P["Horn" + side] = finish("DR_Horn" + side, tube(path, [0.062, 0.050, 0.034, 0.018], 6, tip=(sx * 0.140, 0.045, 0.960)), (sx * 0.115, -0.125, 0.765), "glow")
    p1, p2, p3 = (sx * 0.20, -0.15, 0.58), (sx * 0.20, -0.15, 0.69), (sx * 0.325, -0.065, 0.735)
    back = [(sx * 0.19, -0.10, 0.58), (sx * 0.19, -0.10, 0.68)]
    P["Ear" + side] = finish("DR_Ear" + side, hull([p1, p2, p3, back[0], back[1], (sx * 0.31, -0.05, 0.73)], 0.004), (sx * 0.19, -0.12, 0.62), "teal")
    cen = (Vector(p1) + Vector(p2) + Vector(p3)) / 3
    n = (Vector(p2) - Vector(p1)).cross(Vector(p3) - Vector(p1)).normalized()
    if n.y > 0:
        n = -n
    ins = [cen + (Vector(p) - cen) * 0.58 for p in (p1, p2, p3)]
    P["EarIn" + side] = finish("DR_EarIn" + side, hull([v for v in ins] + [v + n * 0.007 for v in ins], 0), (sx * 0.19, -0.12, 0.62), "earin")
# centre ridge (user 2026-12-10: "add more scales down the middle of the head" + "down the forehead to about the brows"): 9 gold spikes: 3 on the forehead (the lowest at brow height, between the brows), then crown and the back of the head to the nape;
# each is placed by a ray onto the real head surface and points along its normal
hs = []
for (o, d, h, r) in (((0, -0.14, 1.0), (0, 0, -1), 0.065, 0.032), ((0, -0.07, 1.0), (0, 0, -1), 0.060, 0.030), ((0, 0.0, 1.0), (0, 0, -1), 0.056, 0.028),
                     ((0, -0.21, 1.0), (0, 0, -1), 0.062, 0.031), ((0, -0.8, 0.745), (0, 1, 0), 0.056, 0.028), ((0, -0.8, 0.705), (0, 1, 0), 0.050, 0.025),
                     ((0, 0.30, 0.70), (0, -1, 0), 0.052, 0.026), ((0, 0.30, 0.615), (0, -1, 0), 0.048, 0.024), ((0, 0.30, 0.535), (0, -1, 0), 0.044, 0.022)):
    loc, nrm, _i, _d = _hb.ray_cast(Vector(o) - _ho, Vector(d))
    if loc is not None:
        base = loc + _ho - nrm * 0.012
        hs.append(cone(tuple(base), tuple(nrm), h, r, 4))
for sx in (1, -1):
    hs.append(cone((sx * 0.205, -0.10, 0.62), (sx * 1, 0.4, 0.15), 0.055, 0.024, 4))
    hs.append(cone((sx * 0.20, -0.15, 0.545), (sx * 1, 0.1, -0.1), 0.050, 0.022, 4))
    hs.append(cone((sx * 0.165, -0.04, 0.76), (sx * 0.6, 0.7, 0.8), 0.050, 0.022, 4))
P["HeadSpikes"] = finish("DR_HeadSpikes", merge(hs), (0, -0.10, 0.70), "glow")

# collar + crystal pendant
def round_ring(c, rx, ry, h, t, sides=16):
    """elliptical band (radii rx, ry at its middle, height h, thickness t) with chamfered edges: round in plan, softly rounded in profile."""
    bm = bmesh.new()
    ch = 0.35 * t
    prof = [(t / 2 - ch, -h / 2), (t / 2, -h / 2 + ch), (t / 2, h / 2 - ch), (t / 2 - ch, h / 2),
            (-t / 2 + ch, h / 2), (-t / 2, h / 2 - ch), (-t / 2, -h / 2 + ch), (-t / 2 + ch, -h / 2)]
    rings = []
    for k in range(sides):
        th = 2 * math.pi * k / sides
        rings.append([bm.verts.new((c[0] + (rx + dr) * math.cos(th), c[1] + (ry + dr) * math.sin(th), c[2] + dz)) for dr, dz in prof])
    n = len(prof)
    for k in range(sides):
        k2 = (k + 1) % sides
        for j in range(n):
            j2 = (j + 1) % n
            bm.faces.new((rings[k][j], rings[k2][j], rings[k2][j2], rings[k][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm
# smaller collar (user 2026-12-10): radii 0.165/0.155 -> 0.145/0.135, band 0.065 -> 0.052 high, 0.034 -> 0.028 thick; centre moved back so it still hugs the neck
# slanted collar (user 2026-12-10: "make the collar slanted"): the ring is tilted about the X axis so the FRONT dips down toward the chest and the back rides up the nape, like the ref side view
COLLAR_TILT = globals().get("DR_COLLAR_TILT", 0.07)           # radians (~4 deg); 0.32 and 0.16 were both "too slanted" (user 2026-12-10)
COLLAR_UP = globals().get("DR_COLLAR_UP", 0.014)             # raised 1.4 cm (user 2026-12-10: "move it up a little"); the pendant follows
_cc = Vector((0, -0.155, 0.432 + COLLAR_UP))
_cbm = round_ring(tuple(_cc), 0.145, 0.135, 0.052, 0.028)
bmesh.ops.rotate(_cbm, cent=_cc, matrix=Matrix.Rotation(COLLAR_TILT, 3, "X"), verts=_cbm.verts)    # +angle about X: the -Y (front) side goes DOWN
P["Collar"] = finish("DR_Collar", _cbm, tuple(_cc), "collar")
PEND_Z = 0.40 + COLLAR_UP - (0.135 + 0.014) * math.sin(COLLAR_TILT)       # the pendant hangs from the lowest (front) point of the tilted collar
PEND_S, PEND_Y = 0.70, -0.292                                 # pendant: 30 % smaller and pulled back against the chest (front of the collar is now y ~ -0.29)
def pend(bm_):
    """shrink a pendant bmesh about its hanging point (z 0.40) and move it back; same mapping for the part origin"""
    for v in bm_.verts:
        v.co = Vector((v.co.x * PEND_S, PEND_Y + (v.co.y + 0.345) * PEND_S, PEND_Z + (v.co.z - 0.40) * PEND_S))
def pend_o(o): return (o[0] * PEND_S, PEND_Y + (o[1] + 0.345) * PEND_S, PEND_Z + (o[2] - 0.40) * PEND_S)
cr = bmesh.new()
cvs = {k: cr.verts.new(v) for k, v in {"t": (0, -0.345, 0.375), "b": (0, -0.345, 0.255), "l": (-0.030, -0.345, 0.325), "r": (0.030, -0.345, 0.325),
                                       "f": (0, -0.362, 0.325), "k": (0, -0.328, 0.325)}.items()}
for a, b_ in (("l", "f"), ("f", "r"), ("r", "k"), ("k", "l")):
    cr.faces.new((cvs["t"], cvs[a], cvs[b_]))
    cr.faces.new((cvs["b"], cvs[b_], cvs[a]))
bmesh.ops.recalc_face_normals(cr, faces=cr.faces[:])
pend(cr)
P["Crystal"] = finish("DR_Crystal", cr, pend_o((0, -0.345, 0.375)), "crystal")
# gold bezel round the crystal (like the cat's gem bezel): a diamond frame, slightly thicker than the stone, with a small bail up to the collar
bz = bmesh.new()
def _dia(hw, hh, y):
    return [bz.verts.new(v) for v in ((0, y, 0.315 + hh), (hw, y, 0.315), (0, y, 0.315 - hh), (-hw, y, 0.315))]
oF, iF = _dia(0.037, 0.066, -0.357), _dia(0.030, 0.058, -0.357)
oB, iB = _dia(0.037, 0.066, -0.333), _dia(0.030, 0.058, -0.333)
for i in range(4):
    j = (i + 1) % 4
    bz.faces.new((oF[i], oF[j], iF[j], iF[i]))          # front rim
    bz.faces.new((oB[i], iB[i], iB[j], oB[j]))          # back rim
    bz.faces.new((oF[i], oB[i], oB[j], oF[j]))          # outer wall
    bz.faces.new((iF[i], iF[j], iB[j], iB[i]))          # inner wall
bmesh.ops.recalc_face_normals(bz, faces=bz.faces[:])
bail = hull([(-0.008, -0.355, 0.400), (0.008, -0.355, 0.400), (-0.008, -0.335, 0.400), (0.008, -0.335, 0.400),
             (-0.008, -0.355, 0.378), (0.008, -0.355, 0.378), (-0.008, -0.335, 0.378), (0.008, -0.335, 0.378)], 0.002)
_bzm = merge([bz, bail]); pend(_bzm)
P["Bezel"] = finish("DR_Bezel", _bzm, pend_o((0, -0.345, 0.375)), "gold")

# ---------------------------------------------------------------- legs (+ gold claws)
def claws(bases, d, h, r):
    return merge([cone(b, d, h, r, 3) for b in bases])
for sx, side in ((1, "L"), (-1, "R")):
    # front leg: shoulder block tapering to the ankle, flat foot with toes
    top = [(sx * 0.05, -0.26, 0.31), (sx * 0.19, -0.26, 0.31), (sx * 0.05, -0.09, 0.31), (sx * 0.19, -0.09, 0.31),
           (sx * 0.075, -0.23, 0.07), (sx * 0.165, -0.23, 0.07), (sx * 0.075, -0.12, 0.07), (sx * 0.165, -0.12, 0.07)]
    foot = [(sx * 0.07, -0.28, 0.0), (sx * 0.17, -0.28, 0.0), (sx * 0.065, -0.10, 0.0), (sx * 0.175, -0.10, 0.0),
            (sx * 0.075, -0.27, 0.06), (sx * 0.165, -0.27, 0.06), (sx * 0.08, -0.11, 0.075), (sx * 0.16, -0.11, 0.075)]
    P["LegF" + side] = finish("DR_LegF" + side, merge([hull(top, 0.008), hull(foot, 0.006)]), (sx * 0.12, -0.175, 0.31), "teal")
    P["ClawsF" + side] = finish("DR_ClawsF" + side, claws([(sx * 0.095, -0.256, 0.024), (sx * 0.12, -0.259, 0.024), (sx * 0.145, -0.256, 0.024)], (sx * 0.0, -1.0, -0.25), 0.062, 0.013),
                                (sx * 0.12, -0.28, 0.02), "gold")
    # hind leg: big haunch, short shin, long flat foot
    haunch = [(sx * 0.11, 0.05, 0.28), (sx * 0.23, 0.05, 0.28), (sx * 0.11, 0.29, 0.28), (sx * 0.23, 0.29, 0.28),
              (sx * 0.10, 0.08, 0.41), (sx * 0.20, 0.08, 0.41), (sx * 0.10, 0.27, 0.40), (sx * 0.20, 0.27, 0.40),
              (sx * 0.12, 0.10, 0.12), (sx * 0.20, 0.10, 0.12), (sx * 0.12, 0.26, 0.14), (sx * 0.20, 0.26, 0.14)]
    shin = [(sx * 0.11, 0.12, 0.17), (sx * 0.19, 0.12, 0.17), (sx * 0.11, 0.25, 0.17), (sx * 0.19, 0.25, 0.17),
            (sx * 0.11, 0.14, 0.06), (sx * 0.17, 0.14, 0.06), (sx * 0.11, 0.24, 0.06), (sx * 0.17, 0.24, 0.06)]
    hfoot = [(sx * 0.10, 0.01, 0.0), (sx * 0.20, 0.01, 0.0), (sx * 0.10, 0.26, 0.0), (sx * 0.20, 0.26, 0.0),
             (sx * 0.105, 0.02, 0.055), (sx * 0.195, 0.02, 0.055), (sx * 0.105, 0.26, 0.07), (sx * 0.195, 0.26, 0.07)]
    P["LegH" + side] = finish("DR_LegH" + side, merge([hull(haunch, 0.008), hull(shin, 0.006), hull(hfoot, 0.006)]), (sx * 0.16, 0.17, 0.34), "teal")
    P["ClawsH" + side] = finish("DR_ClawsH" + side, claws([(sx * 0.125, 0.027, 0.024), (sx * 0.15, 0.025, 0.024), (sx * 0.175, 0.027, 0.024)], (0.0, -1.0, -0.25), 0.062, 0.013),
                                (sx * 0.15, 0.0, 0.02), "gold")

# ---------------------------------------------------------------- tail (+ spikes + gold spade tip)
tpath = [(0, 0.22, 0.27), (0, 0.34, 0.20), (0, 0.47, 0.19), (0, 0.58, 0.245), (0, 0.65, 0.325)]
trad = [0.098, 0.076, 0.056, 0.040, 0.026]
P["Tail"] = finish("DR_Tail", tube(tpath, trad, 6, tip=None), (0, 0.22, 0.27), "teal")
ts = [cone((0, 0.30, 0.300), (0, -0.2, 1), 0.052, 0.028, 4), cone((0, 0.40, 0.250), (0, 0.0, 1), 0.050, 0.026, 4), cone((0, 0.51, 0.245), (0, 0.3, 1), 0.046, 0.024, 4)]
P["TailSpikes"] = finish("DR_TailSpikes", merge(ts), (0, 0.38, 0.27), "glow")
tip = cone((0, 0.65, 0.325), (0, 0.6, 0.8), 0.13, 0.055, 4, squash=(0.8, 1.0))
TAILFLAME = globals().get("DR_TAILFLAME", True)
if not TAILFLAME:
    P["TailTip"] = finish("DR_TailTip", tip, (0, 0.65, 0.325), "glow")
else:
    tip.free()
    # flame tongues = low-poly curved cones (5 sides) rising from the tail end (0, 0.65, 0.325): a tall rear tongue + two side tongues (outer colour), and a shorter lighter core tongue in FRONT of them
    FL_H, FL_W = globals().get("DR_FLAME_H", 1.45), globals().get("DR_FLAME_W", 1.2)       # flame scale about the tail end: taller (user: a flame that burns) and a bit fatter
    def _fs(q): return (q[0] * FL_W, 0.65 + (q[1] - 0.65) * FL_H, 0.325 + (q[2] - 0.325) * FL_H)
    def tongue(pts, radii, tipp, sides=5): return tube([_fs(q) for q in pts], [r * FL_W for r in radii], sides, tip=_fs(tipp))
    outer = [tongue([(0, 0.668, 0.330), (0, 0.690, 0.420), (0, 0.718, 0.505)], [0.050, 0.040, 0.022], (0, 0.752, 0.598)),            # tall rear tongue
             tongue([(0.030, 0.652, 0.332), (0.050, 0.660, 0.395), (0.066, 0.668, 0.450)], [0.030, 0.024, 0.012], (0.082, 0.676, 0.515)),     # side tongues
             tongue([(-0.030, 0.652, 0.332), (-0.050, 0.660, 0.395), (-0.066, 0.668, 0.450)], [0.030, 0.024, 0.012], (-0.082, 0.676, 0.515)),
             tongue([(0, 0.640, 0.328), (0, 0.632, 0.382), (0, 0.628, 0.430)], [0.026, 0.020, 0.009], (0, 0.630, 0.478))]                 # little front lick
    P["TailFlame"] = finish("DR_TailFlame", merge(outer), (0, 0.65, 0.325), "flame")
    core = tongue([(0, 0.642, 0.332), (0, 0.652, 0.400), (0, 0.668, 0.468)], [0.036, 0.030, 0.016], (0, 0.690, 0.545))
    P["TailFlameCore"] = finish("DR_TailFlameCore", core, (0, 0.65, 0.325), "flamecore")

# ---------------------------------------------------------------- wings: teal bones + cream membrane
WING_S = globals().get("DR_WING_S", 1.4)
for sx, side in ((1, "L"), (-1, "R")):
    R_ = Vector((sx * 0.12, 0.08, 0.45)); W_ = Vector((sx * 0.37, 0.19, 0.67))
    F1 = Vector((sx * 0.52, 0.29, 0.64)); F2 = Vector((sx * 0.47, 0.35, 0.45)); F3 = Vector((sx * 0.29, 0.31, 0.37))
    W_, F1, F2, F3 = [R_ + (q - R_) * WING_S for q in (W_, F1, F2, F3)]       # bigger wings (user 2026-12-10), scaled about the shoulder root so the root stays put
    m12 = (F1 + F2) / 2 + (W_ - (F1 + F2) / 2) * 0.22
    m23 = (F2 + F3) / 2 + (W_ - (F2 + F3) / 2) * 0.22
    bones = [tube([R_, W_], [0.038, 0.031], 4), tube([W_, F1], [0.025, 0.011], 4), tube([W_, F2], [0.025, 0.011], 4), tube([W_, F3], [0.023, 0.011], 4)]
    P["Wing" + side] = finish("DR_Wing" + side, merge(bones), R_, "teal")
    mem = slab([R_ + Vector((0, 0.004, -0.002)), W_ + Vector((0, 0.008, -0.004)), F1 + Vector((0, 0.008, -0.004)), m12 + Vector((0, 0.008, -0.004)),
                F2 + Vector((0, 0.008, -0.004)), m23 + Vector((0, 0.008, -0.004)), F3 + Vector((0, 0.008, -0.004))], 0.009)
    P["Membrane" + side] = finish("DR_Membrane" + side, mem, R_, "cream")
    if globals().get("DR_WINGGLOW", True):
        # one thin glowing line beside each wing bone, lying ON BOTH faces of the membrane (front AND back, user 2026-12-10: "do both the front and the back of the wing so it is clearly seen"): the line is
        # offset toward the membrane's middle and +- 5.5 mm along the membrane normal so it sits proud of each face; tapers toward the tip. 8 lines per wing merged into ONE part.
        cen_ = (R_ + W_ + F1 + F2 + F3) / 5
        lift_ = Vector((0, 0.008, -0.004))
        nrm_ = (W_ - R_).cross(F3 - R_).normalized()                    # membrane plane normal (roughly along Y)
        lines_ = []
        for face_ in (1, -1):
            for (A_, B_, t0, t1, off, r0, r1) in ((R_, W_, 0.10, 0.88, 0.030, 0.0070, 0.0058), (W_, F1, 0.10, 0.94, 0.034, 0.0066, 0.0026),
                                                  (W_, F2, 0.10, 0.94, 0.034, 0.0066, 0.0026), (W_, F3, 0.10, 0.94, 0.030, 0.0066, 0.0026)):
                d_ = (B_ - A_).normalized(); c_ = cen_ - A_
                perp_ = (c_ - d_ * c_.dot(d_)).normalized() * off + lift_ + nrm_ * (0.0055 * face_)
                pts_ = [A_ + (B_ - A_) * (t0 + (t1 - t0) * k / 4) + perp_ for k in range(5)]
                lines_.append(tube(pts_, [r0 + (r1 - r0) * k / 4 for k in range(5)], 4))
        P["WingGlow" + side] = finish("DR_WingGlow" + side, merge(lines_), R_, "wingglow")

# ---------------------------------------------------------------- parenting (assembly / rigging)
bpy.context.view_layer.update()
def par(child, parent):
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
for nm in ("Head", "LegFL", "LegFR", "LegHL", "LegHR", "Tail", "WingL", "WingR", "Collar", "Belly", "BackSpikes"):
    par(P[nm], P["Body"])
for nm in ("HornL", "HornR", "EarL", "EarR", "EyeRing", "EyeWhite", "EyeIris", "EyeIris2", "EyePupil", "EyeShine", "EyeBrow", "Nose", "Mouth", "HeadSpikes"):
    if nm in P:
        par(P[nm], P["Head"])
par(P["EarInL"], P["EarL"]); par(P["EarInR"], P["EarR"])
par(P["Crystal"], P["Collar"])
par(P["Bezel"], P["Collar"])
for s in ("FL", "FR", "HL", "HR"):
    if not CLAWS:
        bpy.data.objects.remove(P.pop("Claws" + s), do_unlink=True)
    else:
        par(P["Claws" + s], P["Leg" + s])
par(P["TailSpikes"], P["Tail"])
for _fn in ("TailTip", "TailFlame", "TailFlameCore"):
    if _fn in P: par(P[_fn], P["Tail"])
par(P["MembraneL"], P["WingL"]); par(P["MembraneR"], P["WingR"])
for _sd in ("L", "R"):
    if "WingGlow" + _sd in P: par(P["WingGlow" + _sd], P["Wing" + _sd])
bpy.context.view_layer.update()
# ---- vertex-colour ramps over world z, one ramp per part (cat style). Base colours stay the MIDDLE stop: teal (74,170,178), cream (236,208,124), gold (226,188,102), collar (214,160,58).
# Teal: deeper blue-teal low / near the ground, minty light on top. Gold: deeper amber at the root, pale gold at the tip. Same idea as the cat's body (dark low, light high).
def _lin(c): return lin(c[0]), lin(c[1]), lin(c[2])
CAT_RAMPS = {
    "DR_Body":   [(0.12, (40, 110, 134)), (0.30, (74, 170, 178)), (0.46, (122, 210, 198))],
    "DR_Head":   [(0.45, (60, 148, 166)), (0.62, (82, 180, 186)), (0.82, (132, 216, 206))],
    "DR_Ear":    [(0.58, (56, 140, 160)), (0.74, (112, 200, 196))],
    "DR_Leg":    [(0.00, (28, 88, 110)), (0.12, (50, 130, 150)), (0.30, (74, 170, 178))],
    "DR_Tail":   [(0.19, (74, 170, 178)), (0.33, (46, 124, 144))],
    "DR_Wing":   [(0.37, (46, 122, 142)), (0.70, (88, 184, 188)), (1.05, (128, 212, 204))],
    "DR_Membrane": [(0.37, (212, 160, 70)), (0.70, (236, 208, 124)), (1.05, (250, 232, 168))],
    "DR_Belly":  [(0.12, (214, 160, 70)), (0.30, (236, 208, 124)), (0.42, (250, 232, 168))],
    "DR_Horn":   [(0.76, (196, 142, 56)), (0.86, (226, 188, 102)), (0.97, (250, 228, 164))],
    "DR_HeadSpikes": [(0.45, (200, 150, 62)), (0.75, (226, 188, 102)), (0.97, (250, 228, 164))],
    "DR_BackSpikes": [(0.45, (200, 150, 62)), (0.70, (226, 188, 102)), (0.80, (250, 228, 164))],
    "DR_TailSpikes": [(0.28, (200, 150, 62)), (0.36, (226, 188, 102)), (0.44, (250, 228, 164))],
    "DR_TailTip": [(0.28, (196, 142, 56)), (0.42, (226, 188, 102)), (0.52, (250, 228, 164))],
    "DR_Bezel":  [(0.24, (196, 142, 56)), (0.36, (226, 188, 102))],
    "DR_Claws":  [(0.00, (214, 164, 76)), (0.06, (250, 228, 164))],
    "DR_Collar": [(0.36, (176, 122, 38)), (0.50, (240, 196, 96))],
}
# variant ramps replace the teal ones (same z ranges; middle stop = the variant's base colour)
CAT_RAMPS.update({
    "red": {
        "DR_Body": [(0.12, (104, 26, 40)), (0.30, (192, 54, 58)), (0.46, (244, 112, 92))],
        "DR_Head": [(0.45, (140, 36, 50)), (0.62, (206, 66, 62)), (0.82, (252, 126, 100))],
        "DR_Ear":  [(0.58, (128, 32, 46)), (0.74, (236, 102, 84))],
        "DR_Leg":  [(0.00, (70, 18, 32)), (0.12, (132, 34, 46)), (0.30, (192, 54, 58))],
        "DR_Tail": [(0.19, (192, 54, 58)), (0.33, (116, 28, 42))],
        "DR_Wing": [(0.37, (112, 28, 42)), (0.70, (184, 50, 56)), (1.05, (240, 106, 88))],
        "DR_Belly": [(0.12, (216, 160, 72)), (0.30, (240, 206, 128)), (0.42, (252, 234, 170))],
        "DR_Membrane": [(0.37, (222, 120, 60)), (0.70, (240, 168, 96)), (1.05, (252, 214, 150))],
    },
    "green": {
        "DR_Body": [(0.12, (40, 104, 52)), (0.30, (96, 180, 74)), (0.46, (164, 228, 118))],
        "DR_Head": [(0.45, (58, 128, 60)), (0.62, (110, 192, 82)), (0.82, (176, 234, 128))],
        "DR_Ear":  [(0.58, (52, 120, 56)), (0.74, (150, 218, 108))],
        "DR_Leg":  [(0.00, (32, 84, 44)), (0.12, (62, 136, 62)), (0.30, (96, 180, 74))],
        "DR_Tail": [(0.19, (96, 180, 74)), (0.33, (48, 112, 56))],
        "DR_Wing": [(0.37, (44, 108, 54)), (0.70, (88, 170, 70)), (1.05, (158, 222, 112))],
    },
}.get(VARIANT, {}))
def _ramp_color(stops, z):
    if z <= stops[0][0]: c = stops[0][1]
    elif z >= stops[-1][0]: c = stops[-1][1]
    else:
        for (z0, c0), (z1, c1) in zip(stops, stops[1:]):
            if z0 <= z <= z1:
                f = (z - z0) / (z1 - z0); c = tuple(c0[i] + (c1[i] - c0[i]) * f for i in range(3)); break
    return (*_lin(c), 1.0)
if GRADIENT == "cat":
    for _o in col.objects:
        _me = _o.data
        if not _me.materials or _me.materials[0].name[:len(_me.materials[0].name) - len(SUF)] not in RAMPS: continue
        _stops = next((v for k, v in sorted(CAT_RAMPS.items(), key=lambda kv: -len(kv[0])) if _o.name.startswith(k)), None)
        if not _stops: continue
        for _a in [a for a in _me.color_attributes if a.name == "Col"]: _me.color_attributes.remove(_a)
        _ca = _me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        _zs = [(_o.matrix_world @ v.co).z for v in _me.vertices]
        for _li, _lp in enumerate(_me.loops):
            _ca.data[_li].color = _ramp_color(_stops, _zs[_lp.vertex_index])
# ---- write the per-facet shade attribute (see RAMPS)
import random
_L = Vector((-0.40, -0.45, 0.80)).normalized()                 # key light: top-left-front, like the ref
_rng = random.Random(11)
for _o in col.objects:
    _me = _o.data
    if GRADIENT != "ref" or not _me.materials or _me.materials[0].name not in RAMPS: continue
    _mw = _o.matrix_world; _m3 = _mw.to_3x3()
    _at = _me.attributes.get("shade") or _me.attributes.new("shade", "FLOAT", "FACE")
    _vals = []
    for _f in _me.polygons:
        _n = (_m3 @ _f.normal).normalized(); _c = _mw @ _f.center
        _h = max(0.0, min(1.0, (_c.z - 0.10) / 0.75))             # 0 at the feet, 1 at the horn tips
        _t = 0.50 + 0.30 * _n.dot(_L) + 0.20 * (_h - 0.5) + _rng.uniform(-0.12, 0.12)
        if _o.name == "DR_Belly":                                  # belly plates: light in the middle, darker toward the flanks (ref)
            _t = 0.66 - 0.40 * min(1.0, abs(_c.x - CX) / 0.17) + 0.12 * (_n.dot(_L)) + _rng.uniform(-0.07, 0.07)
        _vals.append(max(0.0, min(1.0, _t)))
    _at.data.foreach_set("value", _vals)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects)
print("[" + COLNAME + "]", len(P), "parts,", tris, "tris, CX =", CX)
