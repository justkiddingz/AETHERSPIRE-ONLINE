"""
Aetherspire - CRAFT STONES v4: clear glossy glass orbs with a cartoon (anime-style) SUN / STAR / MOON inside
(user 2026-12-09: "ข้างในให้เอาเป็นแบบ ดวงอาทิตย์ ดวงดาว พระจันทร์ ... แยกสีเหมือนการ์ตูนแบบเดิม เหมือน anime").
v3 glyphs (craft_stones_orbs.py) were dropped ("อันนี้มันต้นไม้จริงแล้ว").
Colour group = what is inside:  AETHER (any affix) = emerald-green STAR · DAWN (prefix) = gold SUN · DUSK (suffix) = violet MOON
Family = what happens around it:
  Seed  (add 1)          : the body whole + 3 little sparkles round it
  Void  (remove 1)       : a dark eclipse disc bites into the body
  Chaos (remove 1 + add) : a tilted ring orbits the body with 2 beads
  Aether Tear (numbers)  : sun + moon + star together, small, circling      (Legendary)
  Corrupt Ember          : blood-red sun, red glass (Legendary)
Names are placeholders: rename later to fit the orb theme (user 2026-12-09).
Magic-orb look (user: "ให้มันดูเหมือนเป็นลูกแก้วเวทย์มน" in our game style): rim glow, swirling mist, light motes,
gold claw cradle on a navy foot (the UI kit navy + gold).
Scene "CraftOrbs". MODE "show" = all 11 in the viewport · MODE "icons" = 256 px -> Assets/Icons/Items/CraftStones/v4/
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "CraftStones", "v4")
os.makedirs(OUT, exist_ok=True)
MODE = globals().get("MODE", "show")
ONLY = globals().get("ONLY")

sc = bpy.data.scenes.get("CraftOrbs") or bpy.data.scenes.new("CraftOrbs")
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.context.window.scene = sc
COLL = sc.collection
R = 0.34


def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)


THEME = {  # glass tint, body colour, glow
    "aether": (lin((225, 255, 235)), lin((120, 255, 170)), lin((40, 210, 120))),  # emerald (user 2026-12-09: not cyan)
    "dawn": (lin((255, 242, 220)), lin((255, 200, 60)), lin((255, 150, 30))),
    "dusk": (lin((238, 228, 255)), lin((200, 160, 255)), lin((150, 90, 255))),
    "tear": (lin((230, 240, 255)), lin((255, 255, 255)), lin((180, 220, 255))),
    "ember": (lin((140, 40, 55)), lin((255, 60, 70)), lin((255, 30, 60))),
}


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat(name, base, rough=0.4, emit=None, emit_k=0.0, trans=0.0, coat=0.0, ior=1.45):
    m = bpy.data.materials.get("CC_" + name) or bpy.data.materials.new("CC_" + name)
    m.use_nodes = True
    b = principled(m)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Transmission Weight", trans), ("Coat Weight", coat), ("IOR", ior)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*(emit or base), 1)
    b.inputs["Emission Strength"].default_value = emit_k
    return m


def toon(name, col, glow, k=2.2):
    """bright cartoon body: flat-ish colour that glows a little"""
    return mat(name, col, rough=0.35, emit=glow, emit_k=k, coat=0.6)


def to_obj(name, bm, m, parent, smooth=True, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    COLL.objects.link(ob)
    ob.parent = parent
    return ob


# ------------------------------------------------------------------ celestial bodies (centred at 0, facing -Y)
def star_bm(r=0.15, inner=0.45, puff=0.07, pts=5):
    """chunky cartoon star: 5 points, puffed front and back"""
    bm = bmesh.new()
    rim = []
    for i in range(pts * 2):
        a = math.pi / 2 + math.pi * i / pts
        rr = r if i % 2 == 0 else r * inner
        rim.append(bm.verts.new((math.cos(a) * rr, 0, math.sin(a) * rr)))
    f = bm.verts.new((0, -puff, 0))
    b = bm.verts.new((0, puff, 0))
    n = len(rim)
    for i in range(n):
        bm.faces.new((f, rim[i], rim[(i + 1) % n]))
        bm.faces.new((b, rim[(i + 1) % n], rim[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def sun_bm(r=0.095, rays=8, ray_len=0.07):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    for i in range(rays):
        a = 2 * math.pi * i / rays + math.pi / rays
        L = ray_len * (1.0 if i % 2 == 0 else 0.7)
        m = (Matrix.Translation((math.cos(a) * (r + L * 0.45), 0, math.sin(a) * (r + L * 0.45)))
             @ Matrix.Rotation(-(a - math.pi / 2), 4, "Y") @ Matrix.Diagonal((1, 0.6, 1, 1)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.032, radius2=0.0, depth=L, matrix=m)
    return bm


MOON_CUT = {1: 0.22, 2: 0.75, 3: 1.45}  # cut offset (x r): thin crescent -> half -> nearly full
SUN_RISE = {1: -0.045, 2: 0.0, 3: 0.055}  # sunrise: sun centre height above the horizon band


def moon_obj(key, m, parent, r=0.13, stage=1):
    """moon phase = sphere minus an offset sphere (boolean kept live); bigger offset = fuller moon"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=r)
    bmesh.ops.scale(bm, vec=(1, 0.55, 1), verts=bm.verts)
    ob = to_obj(key + "_moon", bm, m, parent)
    cb = bmesh.new()
    bmesh.ops.create_uvsphere(cb, u_segments=32, v_segments=20, radius=r * 0.95)
    bmesh.ops.scale(cb, vec=(1, 1.5, 1), verts=cb.verts)
    d = MOON_CUT[stage]
    cut = to_obj(key + "_moonCut", cb, m, ob, loc=(r * d, 0, r * d * 0.35))
    cut.hide_render = cut.hide_viewport = True
    mod = ob.modifiers.new("crescent", "BOOLEAN")
    mod.operation, mod.object, mod.solver = "DIFFERENCE", cut, "EXACT"
    ob.rotation_euler = (0, math.radians(-15), 0)
    return ob


def sunrise(key, m, parent, stage):
    """DAWN picture: a sun rising over a cloud horizon; stage 1 just peeking, 3 fully up"""
    z = SUN_RISE[stage]
    rays = 0 if stage == 1 else (5 if stage == 2 else 8)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.1)
    r = 0.1
    for i in range(rays):  # rays only on the upper half
        a = math.pi * (0.1 + 0.8 * i / max(1, rays - 1)) if rays > 1 else math.pi / 2
        L = 0.06 if i % 2 == 0 else 0.045
        mtx = (Matrix.Translation((math.cos(a) * (r + L * 0.45), 0, math.sin(a) * (r + L * 0.45)))
               @ Matrix.Rotation(-(a - math.pi / 2), 4, "Y") @ Matrix.Diagonal((1, 0.6, 1, 1)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.028, radius2=0.0, depth=L, matrix=mtx)
    sun = to_obj(key + "_sun", bm, m, parent, loc=(0, 0.02, z))
    cloud = toon(key + "_cloud", lin((255, 150, 120)), lin((255, 120, 90)))
    cb = bmesh.new()  # puffy cloud horizon: a row of overlapping squashed balls in front of the sun
    for (x, zz, rr) in ((-0.15, -0.11, 0.05), (-0.08, -0.095, 0.065), (0.0, -0.1, 0.06), (0.08, -0.095, 0.065), (0.15, -0.11, 0.05),
                        (-0.04, -0.135, 0.06), (0.05, -0.135, 0.06)):
        bmesh.ops.create_uvsphere(cb, u_segments=16, v_segments=10, radius=rr,
                                  matrix=Matrix.Translation((x, 0, zz)) @ Matrix.Diagonal((1.2, 0.6, 0.85, 1)))
    to_obj(key + "_cloud", cb, cloud, parent, loc=(0, -0.08, -0.02))
    return sun


def body(key, theme, parent, scale=1.0, loc=(0, 0, 0), stage=3, plain=False):
    """stage 1/2/3 = the three families (add / remove / re-roll): star 3/4/5 points, moon thin->full, sunrise low->high"""
    tint, col, glow = THEME[theme]
    m = toon(key + "_body", col, glow)
    if theme == "ember" or (theme == "dawn" and plain):
        ob = to_obj(key + "_sun", sun_bm(), m, parent, loc=loc)
    elif theme == "dawn":
        ob = sunrise(key, m, parent, stage)
        return ob
    elif theme == "dusk":
        ob = moon_obj(key, m, parent, stage=1 if plain else stage)
        ob.location = loc
    else:
        ob = to_obj(key + "_star", star_bm(pts=stage + 2, inner=0.5 if stage > 1 else 0.42), m, parent, smooth=False, loc=loc)
    ob.scale = (scale, scale, scale)
    return ob


def sparkle_bm(s):
    bm = bmesh.new()
    for ax in ((s, s * 0.18, s * 0.18), (s * 0.18, s * 0.18, s)):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5, matrix=Matrix.Diagonal((*ax, 1)))
    return bm


# ------------------------------------------------------------------ families (user 2026-12-09: no dark discs / rings;
# the family is told by the picture's stage: star 3 -> 4 -> 5 points, moon thin -> half -> nearly full, sun rising)
def fam_seed(key, theme, root):
    body(key, theme, root, stage=1)


def fam_void(key, theme, root):
    body(key, theme, root, stage=2)


def fam_chaos(key, theme, root):
    body(key, theme, root, stage=3)


def fam_tear(key, theme, root):
    for i, th in enumerate(("dawn", "dusk", "aether")):
        a = math.radians(90 + 120 * i)
        body("%s_%s" % (key, th), th, root, scale=0.62, loc=(math.cos(a) * 0.12, -0.02, math.sin(a) * 0.12), plain=True)
    m = mat(key + "_trail", (1, 1, 1), emit=THEME["tear"][2], emit_k=4.0)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.2, radius2=0.2, depth=0.008)
    to_obj(key + "_trail", bm, m, root).rotation_euler = (math.radians(90), 0, 0)


def fam_ember(key, theme, root):
    body(key, "ember", root, scale=1.1)  # black core removed (user 2026-12-09)


FAM = {"seed": fam_seed, "void": fam_void, "chaos": fam_chaos, "tear": fam_tear, "ember": fam_ember}


def orb(key, family, theme, loc):
    tint, col, glow = THEME[theme]
    root = bpy.data.objects.new(key, None)
    root.location = loc
    COLL.objects.link(root)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=R)
    to_obj(key + "_glass", bm, glass_mat(key, tint, glow), root)
    hb = bmesh.new()
    bmesh.ops.create_uvsphere(hb, u_segments=24, v_segments=16, radius=R * 0.9)
    to_obj(key + "_nebula", hb, nebula_mat(key, glow, dense=family == "ember"), root)
    motes(key, glow, root)
    if globals().get("WITH_CRADLE", False):  # stand removed (user 2026-12-09: too busy)
        cradle(key, root)
    FAM[family](key, theme, root)
    return root


def glass_mat(key, tint, glow):
    """clear glass + magic rim glow on the edges (fresnel)"""
    m = mat(key + "_glass", tint, rough=0.03, trans=1.0, coat=1.0, ior=1.4, emit=glow)
    nt = m.node_tree
    b = principled(m)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "POWER"
    mul.inputs[1].default_value = 2.5
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = 3.5
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    nt.links.new(mul.outputs[0], k.inputs[0])
    nt.links.new(k.outputs[0], b.inputs["Emission Strength"])
    return m


def nebula_mat(key, glow, dense=False):
    """swirling magic mist inside: noise-shaped glowing volume"""
    m = bpy.data.materials.get("CC_" + key + "_neb") or bpy.data.materials.new("CC_" + key + "_neb")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*glow, 1)
    vol.inputs["Emission Color"].default_value = (*glow, 1)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 4.0
    if "Distortion" in noise.inputs:
        noise.inputs["Distortion"].default_value = 1.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    dm = nt.nodes.new("ShaderNodeMath")
    dm.operation = "MULTIPLY"
    dm.inputs[1].default_value = 6.0 if dense else 2.5
    em = nt.nodes.new("ShaderNodeMath")
    em.operation = "MULTIPLY"
    em.inputs[1].default_value = 3.0
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], dm.inputs[0])
    nt.links.new(ramp.outputs["Color"], em.inputs[0])
    nt.links.new(dm.outputs[0], vol.inputs["Density"])
    nt.links.new(em.outputs[0], vol.inputs["Emission Strength"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def motes(key, glow, root):
    """tiny floating light specks inside the orb"""
    import random
    rnd = random.Random(hash(key) & 0xFFFF)
    bm = bmesh.new()
    for i in range(14):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if d.length < 0.05:
            continue
        p = d.normalized() * rnd.uniform(0.17, 0.28)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.006, 0.012), matrix=Matrix.Translation(p))
    to_obj(key + "_motes", bm, mat(key + "_mote", (1, 1, 1), emit=glow, emit_k=12.0), root)


GOLD = lin((236, 186, 92))
NAVY = lin((26, 36, 74))


def cradle(key, root):
    """gold filigree cradle (the game's navy + gold UI): band under the orb, 4 curled claws, navy base"""
    gold = mat("gold", GOLD, rough=0.22, coat=0.3)
    principled(gold).inputs["Metallic"].default_value = 1.0
    navy = mat("navy", NAVY, rough=0.35, coat=0.8)
    zb = -R * 0.72
    rb = math.sqrt(R * R - zb * zb) + 0.012
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=48, radius=rb)
    band = to_obj(key + "_band", bm, gold, root, loc=(0, 0, zb))
    band.modifiers.new("skin", "SKIN")
    for v in band.data.skin_vertices[0].data:
        v.radius = (0.014, 0.014)
    band.modifiers.new("sub", "SUBSURF").levels = 1
    for i in range(4):  # claws curling up the side
        a = math.pi / 4 + i * math.pi / 2
        pts = []
        for t in [k / 9 for k in range(10)]:
            el = math.radians(-50 + 48 * t)
            rr = R + 0.018
            pts.append(Vector((math.cos(a) * math.cos(el) * rr, math.sin(a) * math.cos(el) * rr, math.sin(el) * rr)))
        tip = pts[-1] + Vector((math.cos(a), math.sin(a), 0)) * 0.035 + Vector((0, 0, -0.02))  # curl outwards
        pts.append(tip)
        cb = bmesh.new()
        vs = [cb.verts.new(p) for p in pts]
        for j in range(len(vs) - 1):
            cb.edges.new((vs[j], vs[j + 1]))
        cl = to_obj(key + "_claw%d" % i, cb, gold, root)
        cl.modifiers.new("skin", "SKIN")
        sk = cl.data.skin_vertices[0].data
        n = len(sk)
        for j, v in enumerate(sk):
            w = 0.016 * (1 - 0.75 * j / (n - 1))
            v.radius = (w, w)
        cl.modifiers.new("sub", "SUBSURF").levels = 1
        gb = bmesh.new()  # little gem bead on each claw
        bmesh.ops.create_icosphere(gb, subdivisions=2, radius=0.014, matrix=Matrix.Translation(pts[4] * 1.03))
        to_obj(key + "_bead%d" % i, gb, mat("bead", lin((255, 240, 200)), emit=GOLD, emit_k=3.0), root)
    bb = bmesh.new()  # navy foot with a gold lip
    bmesh.ops.create_cone(bb, cap_ends=True, segments=32, radius1=0.17, radius2=0.12, depth=0.06,
                          matrix=Matrix.Translation((0, 0, -R - 0.02)))
    to_obj(key + "_foot", bb, navy, root)
    lb = bmesh.new()
    bmesh.ops.create_circle(lb, cap_ends=False, segments=48, radius=0.17)
    lip = to_obj(key + "_lip", lb, gold, root, loc=(0, 0, -R - 0.05))
    lip.modifiers.new("skin", "SKIN")
    for v in lip.data.skin_vertices[0].data:
        v.radius = (0.012, 0.012)


STONES = [  # names approved by the user 2026-12-09: [picture] + birth (add) / fall (remove) / shift (re-roll) + Orb
    ("starbirth_orb", "Starbirth Orb", "seed", "aether"), ("dawnbirth_orb", "Dawnbirth Orb", "seed", "dawn"), ("moonbirth_orb", "Moonbirth Orb", "seed", "dusk"),
    ("starfall_orb", "Starfall Orb", "void", "aether"), ("dawnfall_orb", "Dawnfall Orb", "void", "dawn"), ("moonfall_orb", "Moonfall Orb", "void", "dusk"),
    ("starshift_orb", "Starshift Orb", "chaos", "aether"), ("dawnshift_orb", "Dawnshift Orb", "chaos", "dawn"), ("moonshift_orb", "Moonshift Orb", "chaos", "dusk"),
    ("astral_orb", "Astral Orb", "tear", "tear"), ("bloodsun_orb", "Bloodsun Orb", "ember", "ember"),
]


def setup_render(x, y):
    r = sc.render
    try:
        r.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 128
    sc.cycles.use_denoising = True
    r.film_transparent = True
    r.resolution_x, r.resolution_y = x, y
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.get("CO_World") or bpy.data.worlds.new("CO_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.06, 0.09, 1)
    bg.inputs["Strength"].default_value = 0.8
    sc.world = w


def area_light(name, loc, target, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    COLL.objects.link(ob)


def lights(c, s):
    c = Vector(c)
    area_light("Key", c + Vector((-3, -3, 3.5)) * s, c, 420 * s * s, (1.0, 0.96, 0.9), 2.0 * s)
    area_light("Fill", c + Vector((3, -3, 0.5)) * s, c, 120 * s * s, (0.78, 0.86, 1.0), 4 * s)
    area_light("Rim", c + Vector((2, 4, 3)) * s, c, 450 * s * s, (0.75, 0.85, 1.0), 1.5 * s)


if MODE == "lib":
    pass  # craft_stones_anime.py reuses the shapes
elif MODE == "show":
    layout = [STONES[0:3], STONES[3:6], STONES[6:9], STONES[9:11]]
    lab = mat("label", (0.9, 0.9, 0.95), emit=(0.9, 0.9, 0.95), emit_k=1.5)
    for r_, row in enumerate(layout):
        for c_, (key, name, fam, th) in enumerate(row):
            x, z = c_ * 1.0, -r_ * 1.05
            orb(key, fam, th, (x, 0, z))
            cu = bpy.data.curves.new("lbl_" + key, "FONT")
            cu.body, cu.size, cu.align_x = name, 0.1, "CENTER"
            lb = bpy.data.objects.new("lbl_" + key, cu)
            lb.location = (x, 0, z - 0.47)
            lb.rotation_euler = (math.radians(90), 0, 0)
            lb.data.materials.append(lab)
            COLL.objects.link(lb)
    lights((1.0, 0, -1.6), 2.0)
    setup_render(1280, 1280)
    print("show ok")
else:
    setup_render(256, 256)
    for key, name, fam, th in STONES:
        if ONLY and key not in ONLY:
            continue
        for ob in list(sc.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        orb(key, fam, th, (0, 0, 0))
        holder = bpy.data.objects.new("holder", None)
        COLL.objects.link(holder)
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2)
        sh = to_obj("Shadow", bm, mat("catch", (0.5, 0.5, 0.5)), holder, loc=(0, 0, -R - 0.05))
        sh.is_shadow_catcher = True
        lights((0, 0, 0), 0.6)
        cd = bpy.data.cameras.new("CC_Cam")
        cd.type, cd.ortho_scale = "ORTHO", 0.95
        cam = bpy.data.objects.new("CC_Cam", cd)
        COLL.objects.link(cam)
        cam.location = Vector((-0.25, -1.0, 0.3)).normalized() * 10
        cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", key)
