"""
Aetherspire - CRAFT STONES v3: clear glossy GLASS ORBS with a glowing GLYPH floating in the middle of the glass
(user 2026-12-09: "ลูกแก้ว เงาๆใส่ๆที่มีอักขระต่างกัน อยู่ในเนื้อของลูกแก้วตรงกลาง"). Original glyphs, not from any other game.
v1 crystals (craft_stones_3d.py) and v2 carved faces (craft_stones_faces.py) were dropped.
Colour = which affixes: AETHER (any) cyan · DAWN (prefix) gold + a ring of sun dots · DUSK (suffix) violet + a crescent.
Glyph = what it does:
  Seed (add 1)            : sprouting rune - a stem with two rising branches and a seed dot
  Void Shard (remove 1)   : broken ring crossed by one bar
  Chaos Prism (re-roll 1) : two arrows chasing each other round a circle
  Aether Tear (numbers)   : teardrop outline holding three number ticks       (Legendary)
  Corrupt Ember (corrupt) : jagged flame-eye sigil in smoked red glass           (Legendary)
Glass: transmission 1, coat, tiny tint; inside a faint glowing haze (volume) so the glyph reads as "in the glass".
Scene "CraftOrbs". MODE "show" = all 11 laid out in the viewport · MODE "icons" = 256 px -> Assets/Icons/Items/CraftStones/v3/
Run: REPO = r"<repo>"; MODE = "show"; exec(open(REPO + r"/Assets/Blender/scripts/craft_stones_orbs.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "CraftStones", "v3")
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


THEME = {  # glass tint, glyph glow
    "aether": (lin((225, 246, 255)), lin((70, 225, 255))),
    "dawn": (lin((255, 240, 215)), lin((255, 170, 40))),
    "dusk": (lin((236, 226, 255)), lin((170, 100, 255))),
    "tear": (lin((215, 240, 255)), lin((140, 230, 255))),
    "ember": (lin((120, 40, 55)), lin((255, 50, 80))),
}


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat(name, base, rough=0.4, emit=None, emit_k=0.0, trans=0.0, coat=0.0, ior=1.45, metal=0.0):
    m = bpy.data.materials.get("CO_" + name) or bpy.data.materials.new("CO_" + name)
    m.use_nodes = True
    b = principled(m)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in (("Transmission Weight", trans), ("Coat Weight", coat), ("IOR", ior)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*(emit or base), 1)
    b.inputs["Emission Strength"].default_value = emit_k
    return m


def haze_mat(name, glow, density=0.6, emit=0.9):
    """faint glowing fog inside the orb"""
    m = bpy.data.materials.get("CO_" + name) or bpy.data.materials.new("CO_" + name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*glow, 1)
    vol.inputs["Density"].default_value = density
    vol.inputs["Emission Color"].default_value = (*glow, 1)
    vol.inputs["Emission Strength"].default_value = emit
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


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


# ------------------------------------------------------------------ glyph strokes (2D in the XZ plane, facing -Y)
def dense(pts, step):
    out = [pts[0]]
    for p in pts[1:]:
        q = out[-1]
        d = math.hypot(p[0] - q[0], p[1] - q[1])
        n = max(1, int(d / step))
        for k in range(1, n + 1):
            out.append((q[0] + (p[0] - q[0]) * k / n, q[1] + (p[1] - q[1]) * k / n))
    return out


def stroke(bm, pts, r):
    for (x, z) in dense(pts, r * 0.5):
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r, matrix=Matrix.Translation((x, 0, z)) @ Matrix.Diagonal((1, 0.55, 1, 1)))


def arcp(cx, cz, rx, rz, a0, a1, n=24):
    return [(cx + math.cos(a0 + (a1 - a0) * i / (n - 1)) * rx, cz + math.sin(a0 + (a1 - a0) * i / (n - 1)) * rz) for i in range(n)]


def dot(bm, x, z, r):
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r, matrix=Matrix.Translation((x, 0, z)))


W = 0.017  # stroke radius


def glyph_seed(bm):
    stroke(bm, [(0, -0.15), (0, 0.06)], W)
    stroke(bm, arcp(-0.09, 0.0, 0.09, 0.12, 0.0, math.pi * 0.42), W)  # right-rising branch (curved)
    stroke(bm, arcp(0.09, 0.0, 0.09, 0.12, math.pi, math.pi * 0.58), W)
    stroke(bm, [(-0.07, -0.15), (0.07, -0.15)], W)
    dot(bm, 0, 0.12, W * 1.7)


def glyph_void(bm):
    stroke(bm, arcp(0, 0, 0.12, 0.12, math.radians(70), math.radians(20) + 2 * math.pi), W)  # broken ring
    stroke(bm, [(-0.15, -0.0), (0.15, 0.0)], W)


def glyph_chaos(bm):
    for half in (0, 1):
        a0 = math.radians(20) + half * math.pi
        a1 = a0 + math.radians(140)
        pts = arcp(0, 0, 0.12, 0.12, a0, a1)
        stroke(bm, pts, W)
        tip = Vector((pts[-1][0], 0, pts[-1][1]))
        tang = Vector((-math.sin(a1), 0, math.cos(a1)))
        nrm = Vector((math.cos(a1), 0, math.sin(a1)))
        for s in (1, -1):  # arrow head
            e = tip - tang * 0.05 + nrm * s * 0.04
            stroke(bm, [(tip.x, tip.z), (e.x, e.z)], W)
    dot(bm, 0, 0, W * 1.5)


def glyph_tear(bm):
    pts = arcp(0, -0.04, 0.1, 0.1, math.radians(-200), math.radians(20), 26)
    stroke(bm, [(pts[-1][0], pts[-1][1]), (0, 0.16), (pts[0][0], pts[0][1])], W)
    stroke(bm, pts, W)
    for i, z in enumerate((-0.09, -0.04, 0.01)):  # three number ticks
        w = 0.03 + 0.012 * (i % 2)
        stroke(bm, [(-w, z), (w, z)], W * 0.8)


def glyph_ember(bm):
    stroke(bm, arcp(0, 0, 0.14, 0.07, math.pi * 0.05, math.pi * 0.95), W)  # eye lids
    stroke(bm, arcp(0, 0, 0.14, 0.07, math.pi * 1.05, math.pi * 1.95), W)
    dot(bm, 0, 0, W * 2.2)
    stroke(bm, [(-0.07, 0.05), (-0.04, 0.12), (-0.01, 0.07), (0.02, 0.15), (0.05, 0.08), (0.08, 0.12)], W * 0.85)  # flame crown


def mark(bm, theme):
    if theme == "dawn":
        for k in range(7):
            a = math.pi * (0.15 + 0.7 * k / 6)
            dot(bm, math.cos(a) * 0.2, math.sin(a) * 0.2 + 0.0, W * 0.75)
    elif theme == "dusk":
        stroke(bm, arcp(0, 0.2, 0.05, 0.05, math.pi * 0.3, math.pi * 1.7, 16), W * 0.7)


GLYPHS = {"seed": glyph_seed, "void": glyph_void, "chaos": glyph_chaos, "tear": glyph_tear, "ember": glyph_ember}


def orb(key, family, theme, loc):
    tint, glow = THEME[theme]
    root = bpy.data.objects.new(key, None)
    root.location = loc
    COLL.objects.link(root)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=R)
    rough = 0.03 if family != "ember" else 0.08
    glass = mat(key + "_glass", tint, rough=rough, trans=1.0, coat=1.0, ior=1.45)
    to_obj(key + "_glass", bm, glass, root)
    hb = bmesh.new()
    bmesh.ops.create_uvsphere(hb, u_segments=24, v_segments=16, radius=R * 0.8)
    to_obj(key + "_haze", hb, haze_mat(key + "_haze", glow, density=0.9 if family == "ember" else 0.35,
                                         emit=0.5 if family == "ember" else 0.6), root)
    gb = bmesh.new()
    GLYPHS[family](gb)
    mark(gb, theme)
    g = to_obj(key + "_glyph", gb, mat(key + "_glyph", glow, emit=glow, emit_k=9.0), root)
    g.scale = (1.15, 1.15, 1.15)
    return root


STONES = [
    ("aether_seed", "Aether Seed", "seed", "aether"), ("dawn_seed", "Dawn Seed", "seed", "dawn"), ("dusk_seed", "Dusk Seed", "seed", "dusk"),
    ("void_shard", "Void Shard", "void", "aether"), ("dawn_void_shard", "Dawn Void Shard", "void", "dawn"), ("dusk_void_shard", "Dusk Void Shard", "void", "dusk"),
    ("chaos_prism", "Chaos Prism", "chaos", "aether"), ("dawn_chaos_prism", "Dawn Chaos Prism", "chaos", "dawn"), ("dusk_chaos_prism", "Dusk Chaos Prism", "chaos", "dusk"),
    ("aether_tear", "Aether Tear", "tear", "tear"), ("corrupt_ember", "Corrupt Ember", "ember", "ember"),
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


if MODE == "show":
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
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2)
        holder = bpy.data.objects.new("holder", None)
        COLL.objects.link(holder)
        sh = to_obj("Shadow", bm, mat("catch", (0.5, 0.5, 0.5)), holder, loc=(0, 0, -R))
        sh.is_shadow_catcher = True
        lights((0, 0, 0), 0.6)
        cd = bpy.data.cameras.new("CO_Cam")
        cd.type, cd.ortho_scale = "ORTHO", 0.86
        cam = bpy.data.objects.new("CO_Cam", cd)
        COLL.objects.link(cam)
        cam.location = Vector((-0.25, -1.0, 0.3)).normalized() * 10
        cam.rotation_euler = (Vector((0, 0, 0.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", key)
