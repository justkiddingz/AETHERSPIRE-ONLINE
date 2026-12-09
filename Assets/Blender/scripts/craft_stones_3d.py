"""
Aetherspire - the 11 CRAFT STONES (affix crafting at the blacksmith, user 2026-12-09; design in docs/claude-memory/design-items-plan.md).
Stylized 3D game assets (docs/ASSET_ART_DIRECTION.md): crystal = transparent + inner light + facets + coat, metal = low roughness.
Colour code: AETHER (any affix) = cyan-white, DAWN (prefix) = sunrise gold, DUSK (suffix) = twilight violet.
  Seeds  (add +1 affix)          : faceted seed crystal in a metal husk cup, two crystal sprouts
  Void Shards (remove 1)         : jagged dark void-glass shard, glowing crack core
  Chaos Prisms (remove 1 + add 1): twisted triangular glass prism, metal end caps, swirling inner light
  Aether Tear (reroll numbers)   : liquid-crystal teardrop with a bright sparkle inside
  Corrupt Ember (corrupt)        : charred lump with glowing magenta-red cracks, corruption spikes
Scene "CraftStones3D". MODE = "lineup" (default): all 11 in a grid + preview render -> Assets/Icons/Items/CraftStones/_lineup.png
                       MODE = "icons": one 256 px render per stone -> Assets/Icons/Items/CraftStones/<key>.png
Run in Blender: REPO = r"<repo>"; exec(open(REPO + r"/Assets/Blender/scripts/craft_stones_3d.py", encoding="utf-8").read())
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "CraftStones")
os.makedirs(OUT, exist_ok=True)
MODE = globals().get("MODE", "lineup")
ONLY = globals().get("ONLY")

sc = bpy.data.scenes.get("CraftStones3D") or bpy.data.scenes.new("CraftStones3D")
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.context.window.scene = sc
COLL = sc.collection


def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)


THEME = {  # (crystal tint, glow, metal)
    "aether": (lin((150, 235, 255)), lin((90, 220, 255)), lin((215, 222, 235))),
    "dawn": (lin((255, 196, 90)), lin((255, 150, 40)), lin((240, 180, 70))),
    "dusk": (lin((170, 120, 255)), lin((140, 80, 255)), lin((150, 150, 175))),
}


# ------------------------------------------------------------------ materials
def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat(name, base, metal=0.0, rough=0.4, emit=None, emit_k=0.0, trans=0.0, coat=0.0, ior=1.45, alpha=1.0):
    m = bpy.data.materials.get("CS_" + name) or bpy.data.materials.new("CS_" + name)
    m.use_nodes = True
    b = principled(m)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Transmission Weight", trans), ("Coat Weight", coat), ("IOR", ior), ("Alpha", alpha)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*(emit or base), 1)
    b.inputs["Emission Strength"].default_value = emit_k
    return m


def crack_mat(name, base, glow, scale=6.0, thresh=0.62, strength=6.0, rough=0.35):
    """dark surface with glowing cracks: noise -> ramp -> emission strength"""
    m = mat(name, base, rough=rough, emit=glow, emit_k=0.0, coat=0.3)
    nt = m.node_tree
    b = principled(m)
    tex = nt.nodes.new("ShaderNodeTexVoronoi")
    tex.inputs["Scale"].default_value = scale
    try:
        tex.feature = "DISTANCE_TO_EDGE"
    except Exception:
        pass
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.06
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    mathn = nt.nodes.new("ShaderNodeMath")
    mathn.operation = "MULTIPLY"
    mathn.inputs[1].default_value = strength
    out_key = "Distance" if "Distance" in tex.outputs else 0
    nt.links.new(tex.outputs[out_key], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mathn.inputs[0])
    nt.links.new(mathn.outputs[0], b.inputs["Emission Strength"])
    return m


# ------------------------------------------------------------------ mesh helpers
def to_obj(name, bm, m, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    COLL.objects.link(ob)
    return ob


def jitter(bm, amt, seed):
    rnd = random.Random(seed)
    for v in bm.verts:
        v.co += Vector((rnd.uniform(-amt, amt), rnd.uniform(-amt, amt), rnd.uniform(-amt, amt)))


def ico(r=1.0, sub=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    return bm


def seed_shape(h=0.62, w=0.30, seg=7):
    """faceted seed: wide belly, pointed tip, rounded bottom"""
    bm = bmesh.new()
    rings = [(-0.50, 0.30), (-0.38, 0.80), (-0.15, 1.0), (0.10, 0.92), (0.32, 0.62), (0.47, 0.25)]
    prev = None
    bot = bm.verts.new((0, 0, -0.56 * h))
    tip = bm.verts.new((0, 0, 0.62 * h))
    allr = []
    for i, (z, s) in enumerate(rings):
        ring = []
        off = (i % 2) * math.pi / seg
        for k in range(seg):
            a = 2 * math.pi * k / seg + off
            ring.append(bm.verts.new((math.cos(a) * w * s, math.sin(a) * w * s * 0.82, z * h)))
        allr.append(ring)
    for k in range(seg):
        bm.faces.new((bot, allr[0][(k + 1) % seg], allr[0][k]))
        bm.faces.new((tip, allr[-1][k], allr[-1][(k + 1) % seg]))
    for i in range(len(allr) - 1):
        a, b = allr[i], allr[i + 1]
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def shard_shape(seed, h=0.85, w=0.26):
    rnd = random.Random(seed)
    bm = bmesh.new()
    seg = 5
    zs = [-0.5, -0.2, 0.15, 0.42]
    rings = []
    for i, z in enumerate(zs):
        s = [0.75, 1.0, 0.8, 0.45][i]
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg + rnd.uniform(-0.25, 0.25)
            r = w * s * rnd.uniform(0.75, 1.15)
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.7, z * h + rnd.uniform(-0.04, 0.04))))
        rings.append(ring)
    tip = bm.verts.new((rnd.uniform(-0.05, 0.05), 0, 0.62 * h))
    bot = bm.verts.new((0, 0, -0.56 * h))
    for k in range(seg):
        bm.faces.new((bot, rings[0][(k + 1) % seg], rings[0][k]))
        bm.faces.new((tip, rings[-1][k], rings[-1][(k + 1) % seg]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def twisted_prism(h=0.82, r=0.29, twist=math.radians(28), segs=6):
    bm = bmesh.new()
    rings = []
    for i in range(segs + 1):
        t = i / segs
        z = (t - 0.5) * h
        ang = twist * t
        ring = [bm.verts.new((math.cos(ang + 2 * math.pi * k / 3) * r, math.sin(ang + 2 * math.pi * k / 3) * r, z)) for k in range(3)]
        rings.append(ring)
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for i in range(segs):
        a, b = rings[i], rings[i + 1]
        for k in range(3):
            bm.faces.new((a[k], a[(k + 1) % 3], b[(k + 1) % 3], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tear_shape(h=0.75, w=0.30, seg=16):
    bm = bmesh.new()
    prof = []
    n = 14
    for i in range(n + 1):
        t = i / n  # 0 bottom -> 1 tip
        ang = t * math.pi
        rad = math.sin(ang) * (1 - t) ** 0.55 * 1.25
        z = -math.cos(ang * 0.92) * 0.5 + t * 0.12
        prof.append((max(rad, 0.0) * w, z * h))
    rings = []
    bot = bm.verts.new((0, 0, prof[0][1]))
    tip = bm.verts.new((0, 0, prof[-1][1] + 0.08 * h))
    for r, z in prof[1:-1]:
        rings.append([bm.verts.new((math.cos(2 * math.pi * k / seg) * r, math.sin(2 * math.pi * k / seg) * r, z)) for k in range(seg)])
    for k in range(seg):
        bm.faces.new((bot, rings[0][(k + 1) % seg], rings[0][k]))
        bm.faces.new((tip, rings[-1][k], rings[-1][(k + 1) % seg]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def cup(r=0.2, h=0.16, seg=7, petals=True):
    """metal husk cup under a seed: a short flared ring with pointed petals"""
    bm = bmesh.new()
    lo = [bm.verts.new((math.cos(2 * math.pi * k / seg) * r * 0.55, math.sin(2 * math.pi * k / seg) * r * 0.55 * 0.82, -h * 0.5)) for k in range(seg)]
    hi = []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        hi.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.82, h * 0.2)))
    for k in range(seg):
        bm.faces.new((lo[k], lo[(k + 1) % seg], hi[(k + 1) % seg], hi[k]))
        if petals:
            a = 2 * math.pi * (k + 0.5) / seg
            p = bm.verts.new((math.cos(a) * r * 1.12, math.sin(a) * r * 1.12 * 0.82, h * 0.95))
            bm.faces.new((hi[k], hi[(k + 1) % seg], p))
    bm.faces.new(list(reversed(lo)))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.018)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def band(r, z, h=0.05, seg=3, rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rot, 3, "Z"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, z))
    return bm


def group(name, parts, loc):
    root = bpy.data.objects.new(name, None)
    root.location = loc
    COLL.objects.link(root)
    for p in parts:
        p.parent = root
    return root


# ------------------------------------------------------------------ the stones
def make_seed(key, theme, loc):
    tint, glow, metal = THEME[theme]
    crystal = mat(key + "_cr", tint, rough=0.08, trans=0.55, coat=1.0, ior=1.55, emit=glow, emit_k=0.12)
    core = mat(key + "_core", glow, emit=glow, emit_k=5.0)
    met = mat(key + "_met", metal, metal=1.0, rough=0.25)
    parts = [to_obj(key + "_seed", seed_shape(), crystal, loc=(0, 0, 0.05))]
    cb = ico(0.07, 1)
    bmesh.ops.scale(cb, vec=(1, 1, 1.6), verts=cb.verts)
    parts.append(to_obj(key + "_core", cb, core, smooth=True, loc=(0, 0, 0.0)))
    parts.append(to_obj(key + "_cup", cup(), met, loc=(0, 0, -0.27)))
    for i, (ang, tilt, s) in enumerate(((0.6, 0.55, 1.0), (-2.2, 0.7, 0.75))):  # two crystal sprouts
        sb = bmesh.new()
        bmesh.ops.create_cone(sb, cap_ends=True, segments=4, radius1=0.035 * s, radius2=0.0, depth=0.22 * s)
        bmesh.ops.translate(sb, verts=sb.verts, vec=(0, 0, 0.11 * s))
        bmesh.ops.rotate(sb, verts=sb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(tilt, 3, "Y"))
        bmesh.ops.rotate(sb, verts=sb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
        parts.append(to_obj(key + "_sprout%d" % i, sb, crystal, loc=(0.0, 0.0, 0.40)))
    return group(key, parts, loc)


def make_void(key, theme, loc, seed):
    tint, glow, metal = THEME[theme]
    shell = mat(key + "_shell", lin((24, 20, 34)), rough=0.12, trans=0.35, coat=1.0, ior=1.6, emit=glow, emit_k=0.15)
    cracks = crack_mat(key + "_crack", lin((18, 14, 26)), glow, scale=5.5, strength=9.0, rough=0.15)
    core = mat(key + "_core", glow, emit=glow, emit_k=10.0)
    parts = [to_obj(key + "_shard", shard_shape(seed), cracks, loc=(0, 0, 0))]
    side = shard_shape(seed + 7, h=0.45, w=0.14)
    bmesh.ops.rotate(side, verts=side.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-0.6, 3, "Y"))
    parts.append(to_obj(key + "_side", side, shell, loc=(0.2, 0.02, -0.17)))
    side2 = shard_shape(seed + 11, h=0.35, w=0.11)
    bmesh.ops.rotate(side2, verts=side2.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(0.7, 3, "Y"))
    parts.append(to_obj(key + "_side2", side2, shell, loc=(-0.19, 0.03, -0.22)))
    cb = ico(0.05, 1)
    bmesh.ops.scale(cb, vec=(1, 1, 2.6), verts=cb.verts)
    parts.append(to_obj(key + "_core", cb, core, smooth=True, loc=(0, 0, 0.02)))
    return group(key, parts, loc)


def make_chaos(key, theme, loc):
    tint, glow, metal = THEME[theme]
    glass = mat(key + "_glass", tint, rough=0.06, trans=0.6, coat=1.0, ior=1.5, emit=glow, emit_k=0.08)
    met = mat(key + "_met", metal, metal=1.0, rough=0.22)
    swirl = mat(key + "_swirl", glow, emit=glow, emit_k=7.0)
    parts = [to_obj(key + "_prism", twisted_prism(), glass, loc=(0, 0, 0))]
    parts.append(to_obj(key + "_capT", band(0.27, 0.45, 0.07, 3, math.radians(70)), met, loc=(0, 0, 0)))
    parts.append(to_obj(key + "_capB", band(0.27, -0.45, 0.07, 3, 0.0), met, loc=(0, 0, 0)))
    # spiral of light inside
    sb = bmesh.new()
    prev = None
    n = 40
    for i in range(n):
        t = i / (n - 1)
        a = t * math.pi * 4
        p = Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, (t - 0.5) * 0.7))
        bmesh.ops.create_icosphere(sb, subdivisions=1, radius=0.022 * (0.5 + math.sin(t * math.pi)), matrix=Matrix.Translation(p))
    parts.append(to_obj(key + "_swirl", sb, swirl, smooth=True))
    # small top crystal point
    tb = bmesh.new()
    bmesh.ops.create_cone(tb, cap_ends=True, segments=3, radius1=0.12, radius2=0.0, depth=0.16)
    bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(70), 3, "Z"))
    parts.append(to_obj(key + "_tip", tb, glass, loc=(0, 0, 0.56)))
    root = group(key, parts, loc)
    root.rotation_euler = (0, math.radians(-14), 0)
    return root


def make_tear(key, loc):
    tint, glow, metal = THEME["aether"]
    water = mat(key + "_water", lin((120, 205, 250)), rough=0.02, trans=0.75, coat=1.0, ior=1.33, emit=glow, emit_k=0.1)
    spark = mat(key + "_spark", lin((240, 252, 255)), emit=lin((200, 245, 255)), emit_k=14.0)
    met = mat(key + "_met", metal, metal=1.0, rough=0.2)
    parts = [to_obj(key + "_drop", tear_shape(), water, smooth=True, loc=(0, 0, 0))]
    sb = bmesh.new()
    for ax in ((0.16, 0.025, 0.025), (0.025, 0.025, 0.16), (0.1, 0.02, 0.1)):  # 3-point star sparkle
        bmesh.ops.create_cube(sb, size=1.0, matrix=Matrix.Diagonal((*ax, 1)))
    bmesh.ops.rotate(sb, verts=sb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(45), 3, "Y"))
    parts.append(to_obj(key + "_spark", sb, spark, loc=(0.0, 0.0, -0.12)))
    ring = bmesh.new()
    bmesh.ops.create_circle(ring, cap_ends=False, segments=24, radius=0.36)
    parts.append(to_obj(key + "_ringdummy", ring, met, loc=(0, 0, -10)))  # placeholder, removed below
    bpy.data.objects.remove(parts.pop(), do_unlink=True)
    return group(key, parts, loc)


def make_ember(key, loc):
    rock = crack_mat(key + "_rock", lin((26, 16, 22)), lin((255, 40, 120)), scale=4.5, strength=12.0, rough=0.85)
    spike = mat(key + "_spike", lin((60, 10, 40)), rough=0.2, coat=1.0, emit=lin((255, 30, 110)), emit_k=1.2)
    core = mat(key + "_core", lin((255, 80, 140)), emit=lin((255, 50, 110)), emit_k=9.0)
    bm = ico(0.30, 2)
    jitter(bm, 0.06, 5)
    bmesh.ops.scale(bm, vec=(1.1, 0.95, 0.85), verts=bm.verts)
    parts = [to_obj(key + "_lump", bm, rock, loc=(0, 0, 0))]
    rnd = random.Random(9)
    for i in range(6):  # corruption spikes
        sb = bmesh.new()
        L = rnd.uniform(0.18, 0.32)
        bmesh.ops.create_cone(sb, cap_ends=True, segments=4, radius1=0.045, radius2=0.0, depth=L)
        bmesh.ops.translate(sb, verts=sb.verts, vec=(0, 0, L / 2))
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6), rnd.uniform(0.2, 1))).normalized()
        q = Vector((0, 0, 1)).rotation_difference(d)
        bmesh.ops.rotate(sb, verts=sb.verts, cent=(0, 0, 0), matrix=q.to_matrix())
        parts.append(to_obj(key + "_spike%d" % i, sb, spike, loc=tuple(d * 0.22)))
    cb = ico(0.12, 1)
    parts.append(to_obj(key + "_core", cb, core, smooth=True, loc=(0, 0, 0)))
    return group(key, parts, loc)


STONES = [  # key, display name, builder
    ("aether_seed", "Aether Seed", lambda l: make_seed("aether_seed", "aether", l)),
    ("dawn_seed", "Dawn Seed", lambda l: make_seed("dawn_seed", "dawn", l)),
    ("dusk_seed", "Dusk Seed", lambda l: make_seed("dusk_seed", "dusk", l)),
    ("void_shard", "Void Shard", lambda l: make_void("void_shard", "aether", l, 1)),
    ("dawn_void_shard", "Dawn Void Shard", lambda l: make_void("dawn_void_shard", "dawn", l, 2)),
    ("dusk_void_shard", "Dusk Void Shard", lambda l: make_void("dusk_void_shard", "dusk", l, 3)),
    ("chaos_prism", "Chaos Prism", lambda l: make_chaos("chaos_prism", "aether", l)),
    ("dawn_chaos_prism", "Dawn Chaos Prism", lambda l: make_chaos("dawn_chaos_prism", "dawn", l)),
    ("dusk_chaos_prism", "Dusk Chaos Prism", lambda l: make_chaos("dusk_chaos_prism", "dusk", l)),
    ("aether_tear", "Aether Tear", lambda l: make_tear("aether_tear", l)),
    ("corrupt_ember", "Corrupt Ember", lambda l: make_ember("corrupt_ember", l)),
]


# ------------------------------------------------------------------ light / camera / render
def setup_render(res_x, res_y):
    r = sc.render
    try:
        r.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    r.film_transparent = True
    r.resolution_x, r.resolution_y = res_x, res_y
    r.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.get("CS_World") or bpy.data.worlds.new("CS_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.06, 0.09, 1)
    bg.inputs["Strength"].default_value = 0.6
    sc.world = w


def area(name, loc, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    COLL.objects.link(ob)
    d = Vector((0, 0, 0)) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def lights(center, scale):
    c = Vector(center)
    area("Key", c + Vector((-3, -3, 4)) * scale, 450 * scale * scale, (1.0, 0.96, 0.9), 3 * scale)
    area("Fill", c + Vector((3, -3, 1.5)) * scale, 250 * scale * scale, (0.8, 0.88, 1.0), 4 * scale)
    area("Rim", c + Vector((2, 4, 3)) * scale, 400 * scale * scale, (0.75, 0.85, 1.0), 2 * scale)


def shadow_plane(center, size):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    ob = to_obj("ShadowCatcher", bm, mat("catcher", (0.5, 0.5, 0.5)), loc=(center[0], center[1], -0.36))
    ob.is_shadow_catcher = True
    return ob


def camera(target, ortho):
    cd = bpy.data.cameras.new("CS_Cam")
    cd.type = "ORTHO"
    cd.ortho_scale = ortho
    cam = bpy.data.objects.new("CS_Cam", cd)
    COLL.objects.link(cam)
    t = Vector(target)
    cam.location = t + Vector((-0.55, -1.0, 0.55)).normalized() * 12
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam


def label(text, loc):
    cu = bpy.data.curves.new("lbl_" + text, "FONT")
    cu.body = text
    cu.size = 0.13
    cu.align_x = "CENTER"
    ob = bpy.data.objects.new("lbl_" + text, cu)
    ob.location = loc
    ob.rotation_euler = (math.radians(60), 0, math.radians(-29))
    ob.data.materials.append(mat("label", (0.9, 0.9, 0.95), emit=(0.9, 0.9, 0.95), emit_k=1.5))
    COLL.objects.link(ob)


if MODE == "show":
    # all 11 side by side in the viewport (no render): one row per family, name labels in front
    layout = [["aether_seed", "dawn_seed", "dusk_seed"], ["void_shard", "dawn_void_shard", "dusk_void_shard"],
              ["chaos_prism", "dawn_chaos_prism", "dusk_chaos_prism"], ["aether_tear", "corrupt_ember"]]
    fns = {k: fn for k, n, fn in STONES}
    names = {k: n for k, n, fn in STONES}
    for r, row in enumerate(layout):
        for c, key in enumerate(row):
            x, z = c * 1.4, -r * 1.6
            root = fns[key]((x, 0, z))
            cu = bpy.data.curves.new("lbl_" + key, "FONT")
            cu.body = names[key]
            cu.size = 0.14
            cu.align_x = "CENTER"
            lb = bpy.data.objects.new("lbl_" + key, cu)
            lb.location = (x, 0, z - 0.62)
            lb.rotation_euler = (math.radians(90), 0, 0)
            lb.data.materials.append(mat("label", (0.9, 0.9, 0.95), emit=(0.9, 0.9, 0.95), emit_k=1.5))
            COLL.objects.link(lb)
    lights((1.4, 0, -2.4), 2.2)
    setup_render(1280, 1280)
    print("show: 11 stones laid out in scene", sc.name)
elif MODE == "lineup":
    cols = 3
    rows_pos = {}
    for i, (key, name, fn) in enumerate(STONES):
        r, c = (i // 3, i % 3) if i < 9 else (3, (i - 9) * 2 + 0.5)
        x, y = c * 1.25, -r * 1.25
        fn((x, y, 0))
        label(name, (x + 0.05, y - 0.55, -0.34))
    center = (1.25, -1.9, 0)
    shadow_plane(center, 6)
    lights(center, 1.6)
    camera(center, 6.4)
    setup_render(1400, 1500)
    sc.render.filepath = os.path.join(OUT, "_lineup.png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("lineup ->", sc.render.filepath)
else:
    setup_render(256, 256)
    for key, name, fn in STONES:
        if ONLY and key not in ONLY:
            continue
        for ob in list(sc.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        fn((0, 0, 0))
        shadow_plane((0, 0, 0), 2)
        lights((0, 0, 0), 0.6)
        camera((0, 0, 0.02), 1.35)
        sc.render.filepath = os.path.join(OUT, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", sc.render.filepath)
