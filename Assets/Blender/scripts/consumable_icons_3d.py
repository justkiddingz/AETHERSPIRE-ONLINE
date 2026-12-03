"""
Aetherspire - CONSUMABLE + LOOT icons as STYLIZED 3D RENDERS (user 2026-12-03: redo the old flat potion / gold / sack icons;
HP, MP and EXP bottles in 4 designs each, kept ready for stronger potions later). Same camera / light / shadow setup as
damage_icons_3d.py (docs/ASSET_ART_DIRECTION.md): 3/4 ortho from the front-left and a little above, key light top-left, cool rim,
contact shadow, transparent background, material-correct (glass shell + liquid inside, metal, cork, leather, burlap).
  potion_<hp|mp|exp>_t1..t4 : t1 small round flask + cork | t2 tall bottle, rope band, label | t3 wide flask, steel collar,
                              bubbles, label | t4 faceted crystal vial, gold frame + gem cap, sparkles
  gold_pouch : drawstring leather pouch, coins spilling out     loot_sack : knotted burlap sack with a star patch
Scene "ConsumIcons3D"; renders -> Assets/Icons/Items/Consumables/<name>.png (256 px).
Crop: python tools/icons/consumable_icons_crop.py
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/consumable_icons_3d.py", encoding="utf-8").read())
Globals before exec: ONLY = ["potion_hp_t1", ...] renders just those.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "Consumables")
os.makedirs(OUT, exist_ok=True)
RES = 256
ONLY = globals().get("ONLY")

sc = bpy.data.scenes.get("ConsumIcons3D") or bpy.data.scenes.new("ConsumIcons3D")
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.context.window.scene = sc
COLL = sc.collection


def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, base, metal=0.0, rough=0.4, emit=None, emit_k=0.0, trans=0.0, coat=0.0, ior=1.45, sss=0.0):
    m = bpy.data.materials.get("CI_" + name) or bpy.data.materials.new("CI_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Transmission Weight", trans), ("Coat Weight", coat), ("IOR", ior), ("Subsurface Weight", sss)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*(emit or base), 1)
    b.inputs["Emission Strength"].default_value = emit_k
    return m


GLASS = mat("glass", (0.95, 0.98, 1.0), rough=0.02, trans=1.0, ior=1.45, coat=0.4)
CORK = mat("cork", lin((196, 152, 100)), rough=0.85)
WOOD = mat("wood", lin((120, 78, 48)), rough=0.7)
STEEL = mat("steel", lin((200, 206, 218)), metal=1.0, rough=0.25)
GOLD = mat("gold", lin((240, 180, 70)), metal=1.0, rough=0.25)
PAPER = mat("paper", lin((238, 224, 190)), rough=0.8)
ROPE = mat("rope", lin((190, 150, 95)), rough=0.9)
LEATHER = mat("leather", lin((118, 70, 42)), rough=0.65, sss=0.1)
LEATHER_DK = mat("leather_dk", lin((78, 46, 30)), rough=0.7)
BURLAP = mat("burlap", lin((196, 158, 104)), rough=1.0)
BURLAP_DK = mat("burlap_dk", lin((150, 114, 70)), rough=1.0)
COIN = mat("coin", lin((255, 196, 60)), metal=1.0, rough=0.2, emit=lin((255, 170, 30)), emit_k=0.25)
LIQ = {
    "hp": (lin((225, 25, 45)), lin((255, 30, 50))),
    "mp": (lin((30, 85, 240)), lin((40, 100, 255))),
    "exp": (lin((255, 185, 25)), lin((255, 175, 30))),
}


def liquid_mat(kind):
    base, em = LIQ[kind]
    return mat("liq_" + kind, base, rough=0.05, trans=0.3, emit=em, emit_k=0.9, coat=1.0, ior=1.33)


def mesh_obj(name, bm, m, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(name):
    e = bpy.data.objects.new(name, None)
    COLL.objects.link(e)
    return e


def lathe(profile, segs=28, cap_top=False):
    """solid of revolution around Z from (r, z) points; r == 0 collapses the ring to one vertex"""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append(bm.verts.new((0, 0, z)))
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)])
    for i in range(len(profile) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(segs):
            k2 = (k + 1) % segs
            if isinstance(a, list) and isinstance(b, list):
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
            elif isinstance(a, list):
                bm.faces.new((a[k], a[k2], b))
            elif isinstance(b, list):
                bm.faces.new((a, b[k2], b[k]))
    if cap_top and isinstance(rings[-1], list):
        bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def cyl(r1, r2, h, z, segs=20):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=h)
    for v in bm.verts:
        v.co.z += z
    return bm


def torus(R, r, z, segs=32, msegs=10):
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ring = []
        for j in range(msegs):
            b = 2 * math.pi * j / msegs
            rr = R + r * math.cos(b)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z + r * math.sin(b))))
        rings.append(ring)
    for i in range(segs):
        for j in range(msegs):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % msegs], rings[(i + 1) % segs][(j + 1) % msegs], rings[(i + 1) % segs][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def prism(outline, depth, x=0.0, y=0.0, z=0.0, scale=1.0):
    """raised emblem: closed slab from a 2D outline in the XZ plane (thickness along Y)"""
    bm = bmesh.new()
    vs = [bm.verts.new((x + px * scale, y - depth / 2, z + py * scale)) for px, py in outline]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


PLUS = [(-0.1, -0.34), (0.1, -0.34), (0.1, -0.1), (0.34, -0.1), (0.34, 0.1), (0.1, 0.1), (0.1, 0.34), (-0.1, 0.34),
        (-0.1, 0.1), (-0.34, 0.1), (-0.34, -0.1), (-0.1, -0.1)]
DIAMOND = [(0, -0.4), (0.3, 0), (0, 0.4), (-0.3, 0)]
STAR = [(math.sin(math.radians(a)) * (0.4 if i % 2 == 0 else 0.17), math.cos(math.radians(a)) * (0.4 if i % 2 == 0 else 0.17))
        for i, a in enumerate(range(0, 360, 36))]
EMBLEM = {"hp": PLUS, "mp": DIAMOND, "exp": STAR}


def interp_r(profile, z):
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / max(1e-6, z1 - z0)
            return r0 + (r1 - r0) * t
    return profile[-1][0]


def curved(outline, profile, zc, depth, off, scale=1.0, cuts=5):
    """a label / emblem that WRAPS the vessel: the outline is subdivided into a fine mesh, extruded, and every vertex is
    projected onto the lathe surface (angle = arc length / radius, radius = profile radius at that height + off + thickness)"""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((px * scale, 0, py * scale)) for px, py in outline])
    bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += depth
    for v in bm.verts:
        z = v.co.z + zc
        r0 = interp_r(profile, z)
        a = v.co.x / max(r0, 1e-3)
        rs = r0 + off + v.co.y
        v.co = Vector((rs * math.sin(a), -rs * math.cos(a), z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def rect(w, h):
    return [(-w, -h), (w, -h), (w, h), (-w, h)]


def bottle(root, profile, kind, fill, segs=28, flat=False, wall=0.045, liquid_inset=0.07):
    bm = lathe(profile, segs)
    g = mesh_obj("glass", bm, GLASS, root, smooth=not flat)
    sol = g.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = wall
    sol.offset = -1
    pl = [(max(0.0, r - liquid_inset) if r > 0 else 0.0, z) for r, z in profile if z <= fill]
    pl.append((max(0.0, interp_r(profile, fill) - liquid_inset), fill))
    pl.append((0.0, fill))
    mesh_obj("liquid", lathe(pl, segs), liquid_mat(kind), root, smooth=not flat)
    return g


def emblem(root, kind, y, z, scale=0.36, m=None, profile=None, off=0.02):
    if profile is not None:   # wrapped onto the curved surface
        mesh_obj("emblem", curved(EMBLEM[kind], profile, z, 0.03, off, scale), m or GOLD, root)
    else:                     # flat facet (crystal vial)
        mesh_obj("emblem", prism(EMBLEM[kind], 0.035, 0, y, z, scale), m or GOLD, root, smooth=False)


def bubbles(root, kind, spots):
    BUB = mat("bubble", lin((255, 255, 255)), rough=0.03, trans=0.8, emit=lin((255, 255, 255)), emit_k=0.8, coat=1.0)
    for x, y, z, s in spots:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in bm.verts:
            v.co += Vector((x, y, z))
        mesh_obj("bub", bm, BUB, root)


def sparkles(root, kind, spots):
    S = mat("spark_" + kind, LIQ[kind][0], emit=LIQ[kind][1], emit_k=6.0)
    for x, y, z, s in spots:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)
        for v in bm.verts:
            v.co = Vector((v.co.x * 0.55, v.co.y * 0.55, v.co.z * 1.5)) + Vector((x, y, z))
        mesh_obj("spark", bm, S, root, smooth=False)


# ---------------------------------------------------------------- the potion tiers
P1 = [(0, -0.7), (0.28, -0.68), (0.46, -0.58), (0.54, -0.38), (0.52, -0.15), (0.4, 0.05), (0.24, 0.2), (0.16, 0.32),
      (0.15, 0.55), (0.19, 0.58), (0.19, 0.65)]
P2 = [(0, -0.95), (0.3, -0.93), (0.44, -0.85), (0.48, -0.7), (0.48, -0.05), (0.44, 0.15), (0.3, 0.35), (0.17, 0.5),
      (0.16, 0.75), (0.2, 0.8), (0.2, 0.87)]
P3 = [(0, -0.95), (0.45, -0.9), (0.72, -0.7), (0.82, -0.4), (0.78, -0.05), (0.58, 0.22), (0.3, 0.42), (0.2, 0.55),
      (0.18, 0.95), (0.24, 1.0), (0.24, 1.07)]
P4 = [(0, -1.0), (0.4, -0.95), (0.62, -0.7), (0.66, -0.3), (0.55, 0.1), (0.32, 0.4), (0.2, 0.55), (0.2, 0.8), (0.26, 0.86),
      (0.26, 0.93)]


def potion(kind, tier):
    r = empty(f"ICON_potion_{kind}_t{tier}")
    em_mat = mat("emb_" + kind, LIQ[kind][0], rough=0.3, emit=LIQ[kind][1], emit_k=0.6)
    if tier == 1:
        bottle(r, P1, kind, 0.02)
        mesh_obj("cork", cyl(0.14, 0.17, 0.34, 0.66), CORK, r)
        r.location.z = -0.1
    elif tier == 2:
        bottle(r, P2, kind, -0.2)
        mesh_obj("cork", cyl(0.15, 0.18, 0.36, 0.95), CORK, r)
        mesh_obj("rope", torus(0.19, 0.03, 0.66), ROPE, r)
        mesh_obj("label", curved(rect(0.24, 0.21), P2, -0.35, 0.022, 0.004), PAPER, r)
        emblem(r, kind, 0, -0.35, 0.3, em_mat, profile=P2, off=0.022)
    elif tier == 3:
        bottle(r, P3, kind, -0.12)
        mesh_obj("cork", cyl(0.2, 0.23, 0.38, 1.18), WOOD, r)
        mesh_obj("collar", torus(0.235, 0.045, 0.99), STEEL, r)
        mesh_obj("label", curved(rect(0.32, 0.25), P3, -0.35, 0.022, 0.004), PAPER, r)
        emblem(r, kind, 0, -0.35, 0.36, em_mat, profile=P3, off=0.022)
        bubbles(r, kind, [(-0.25, -0.35, -0.45, 0.07), (0.12, -0.4, -0.7, 0.05), (0.3, -0.3, -0.25, 0.045)])
    else:
        bottle(r, P4, kind, -0.12, segs=6, flat=True, wall=0.05, liquid_inset=0.08)
        mesh_obj("base", cyl(0.56, 0.5, 0.16, -1.02, segs=6), GOLD, r, smooth=False)
        mesh_obj("neck", torus(0.215, 0.04, 0.55, segs=6), GOLD, r, smooth=False)
        mesh_obj("cap", cyl(0.27, 0.2, 0.26, 0.98, segs=6), GOLD, r, smooth=False)
        gem = bmesh.new()
        bmesh.ops.create_icosphere(gem, subdivisions=1, radius=0.14)
        for v in gem.verts:
            v.co.z += 1.22
        mesh_obj("gem", gem, mat("gem_" + kind, LIQ[kind][0], rough=0.05, emit=LIQ[kind][1], emit_k=3.5, coat=1.0), r, smooth=False)
        emblem(r, kind, -(interp_r(P4, -0.3) * math.cos(math.radians(30))) - 0.012, -0.3, 0.4)
        sparkles(r, kind, [(-0.55, -0.2, 0.75, 0.1), (0.62, -0.1, 0.35, 0.08), (0.35, -0.4, 1.3, 0.07), (-0.3, -0.45, 1.2, 0.06)])
        r.location.z = -0.1
    r.rotation_euler = (0, 0, math.radians(-10))
    return r


# ---------------------------------------------------------------- gold pouch + loot sack
def make_pouch():
    r = empty("ICON_gold_pouch")
    prof = [(0, -0.8), (0.5, -0.76), (0.82, -0.5), (0.92, -0.1), (0.72, 0.32), (0.38, 0.56), (0.24, 0.66), (0.34, 0.82), (0.52, 1.0)]
    g = mesh_obj("pouch", lathe(prof, 28), LEATHER, r)
    sol = g.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.06
    sol.offset = -1
    mesh_obj("string", torus(0.26, 0.04, 0.62), mat("cord_gold", lin((240, 200, 90)), rough=0.5), r)
    for sx in (0.1, 0.34):   # tassels
        mesh_obj(f"tassel{sx}", cyl(0.025, 0.05, 0.3, 0.5, 8), mat("cord_gold", lin((240, 200, 90)), rough=0.5), r).location = (-0.22 + sx * 0.0, -0.3 - sx * 0.4, -0.15 - sx * 0.4)
    mesh_obj("seam", torus(0.9, 0.025, -0.1), LEATHER_DK, r)
    # coins: three standing in the neck, a few on the ground in front
    for i, (x, y, z, rx, rz) in enumerate(((-0.1, 0.0, 0.95, 70, 10), (0.18, 0.05, 0.9, 62, -20), (0.04, -0.12, 0.85, 80, 25))):
        c = mesh_obj(f"coin{i}", cyl(0.27, 0.27, 0.06, 0, 24), COIN, r)
        c.location = (x, y, z)
        c.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    for i, (x, y, rz) in enumerate(((0.75, -0.62, 20), (-0.7, -0.7, -15), (1.02, -0.2, 40), (0.35, -0.95, 5))):
        c = mesh_obj(f"gcoin{i}", cyl(0.25, 0.25, 0.06, 0, 24), COIN, r)
        c.location = (x, y, -0.76 + 0.035)
        c.rotation_euler = (math.radians(4), 0, math.radians(rz))
    for i, (x, y, z) in enumerate(((0.9, -0.55, -0.7), (-0.8, -0.55, -0.7))):   # stacked coins
        c = mesh_obj(f"scoin{i}", cyl(0.25, 0.25, 0.06, 0, 24), COIN, r)
        c.location = (x, y, z + 0.09)
    r.location.z = 0.0
    r.rotation_euler = (0, 0, math.radians(-12))
    return r


def make_sack():
    r = empty("ICON_loot_sack")
    prof = [(0, -0.9), (0.55, -0.86), (0.95, -0.55), (1.0, -0.1), (0.82, 0.35), (0.5, 0.68), (0.3, 0.84)]
    g = mesh_obj("sack", lathe(prof, 28), BURLAP, r)
    sol = g.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.06
    sol.offset = -1
    # flared top frill above the knot
    frill = lathe([(0.3, 0.84), (0.34, 0.95), (0.58, 1.18), (0.66, 1.34)], 28)
    f = mesh_obj("frill", frill, BURLAP_DK, r)
    s2 = f.modifiers.new("sol", "SOLIDIFY")
    s2.thickness = 0.05
    s2.offset = -1
    mesh_obj("rope1", torus(0.31, 0.045, 0.9), ROPE, r)
    mesh_obj("rope2", torus(0.33, 0.04, 0.99), ROPE, r)
    kn = bmesh.new()
    bmesh.ops.create_icosphere(kn, subdivisions=2, radius=0.11)
    for v in kn.verts:
        v.co += Vector((0.0, -0.36, 0.94))
    mesh_obj("knot", kn, ROPE, r)
    for sx, rz in ((-0.1, 20), (0.1, -25)):
        t = mesh_obj("rend", cyl(0.03, 0.05, 0.34, 0, 8), ROPE, r)
        t.location = (sx, -0.46, 0.76)
        t.rotation_euler = (math.radians(15), math.radians(rz), 0)
    # patch + stitched star
    mesh_obj("patch", curved(rect(0.36, 0.32), prof, -0.2, 0.03, 0.03, cuts=6), BURLAP_DK, r)
    mesh_obj("star", curved(STAR, prof, -0.2, 0.03, 0.06, 0.62, cuts=6), GOLD, r)
    r.location.z = -0.1
    r.rotation_euler = (0, 0, math.radians(-8))
    return r


ICONS = {}
for kind in ("hp", "mp", "exp"):
    for t in (1, 2, 3, 4):
        ICONS[f"potion_{kind}_t{t}"] = (lambda k=kind, tt=t: potion(k, tt))
ICONS["gold_pouch"] = make_pouch
ICONS["loot_sack"] = make_sack
if ONLY:
    ICONS = {k: v for k, v in ICONS.items() if k in ONLY}
roots = {k: fn() for k, fn in ICONS.items()}
for i, rt in enumerate(roots.values()):
    rt.location.x += i * 6

# ---------------------------------------------------------------- render setup
try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 128
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
try:
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.max_bounces = 12
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
except Exception:
    pass
if not sc.world:
    sc.world = bpy.data.worlds.new("CI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.7

cam_data = bpy.data.cameras.new("CI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("CI_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, kind, energy, color, size=1.0):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key = light("CI_key", "AREA", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("CI_rim", "AREA", 260, (0.75, 0.85, 1.0), 1.5)
fill = light("CI_fill", "AREA", 60, (0.8, 0.85, 1.0), 3.0)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3)
catcher = mesh_obj("CI_shadow", bm, mat("catch", (1, 1, 1)))
catcher.is_shadow_catcher = True


def aim(ob, target):
    d = (target - ob.location).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


for name, rt in roots.items():
    for other in roots.values():
        hide = other is not rt
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = hide
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in rt.children_recursive if ob.type == "MESH" for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    size = max(hi - lo)
    cam.location = c + Vector((-0.55, -1.0, 0.42)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = size * 1.1
    key.location = c + Vector((-2.4, -2.0, 5.2))
    aim(key, c)
    rim.location = c + Vector((2.6, 2.6, 1.2))
    aim(rim, c)
    fill.location = c + Vector((2.5, -3.0, -0.5))
    aim(fill, c)
    catcher.location = (c.x, c.y, lo.z - 0.02)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name)
for rt in roots.values():
    for ob in [rt] + list(rt.children_recursive):
        ob.hide_render = False
print("[ConsumIcons3D] done ->", OUT)
