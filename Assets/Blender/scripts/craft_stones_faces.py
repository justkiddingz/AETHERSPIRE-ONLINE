"""
Aetherspire - CRAFT STONES v2: round stones with CARVED FACES (user 2026-12-09: "หินกลมมีหน้าคนแกะสลัก", original designs,
not copied from any game). v1 crystal look = craft_stones_3d.py (rejected: "ดูแปลกๆ").
Each family has its own expression that tells what it does; the colour + forehead mark tells WHICH affixes:
  AETHER (any)  = pale stone, cyan glow, no mark
  DAWN (prefix) = warm sandstone, gold glow, gold sun circlet on the forehead
  DUSK (suffix) = dark slate, violet glow, silver crescent on the forehead
  Seed (add 1)            : serene face, closed smiling eyes, soft smile, crystal sprouts growing from the crown
  Void Shard (remove 1)   : hollow face - deep empty sockets + open "O" mouth glowing from inside, a chunk broken off
  Chaos Prism (re-roll 1) : two-minded face - one eye open, one shut, crooked mouth, a spiral groove round the head
  Aether Tear (numbers)   : weeping face, a glowing tear running down the cheek
  Corrupt Ember (corrupt) : screaming corrupted face, glowing cracks, horn spikes
Carving = Boolean DIFFERENCE with chains of small spheres (grooves); glow = emissive chains sunk in the grooves.
Scene "CraftStonesFaces". MODE "show" = all 11 laid out in the viewport; MODE "icons" = 256 px renders -> Assets/Icons/Items/CraftStones/v2/
Run: REPO = r"<repo>"; MODE = "show"; exec(open(REPO + r"/Assets/Blender/scripts/craft_stones_faces.py", encoding="utf-8").read())
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "CraftStones", "v2")
os.makedirs(OUT, exist_ok=True)
MODE = globals().get("MODE", "show")
ONLY = globals().get("ONLY")

sc = bpy.data.scenes.get("CraftStonesFaces") or bpy.data.scenes.new("CraftStonesFaces")
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.context.window.scene = sc
COLL = sc.collection
R = 0.34  # stone radius


def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)


THEME = {  # stone colour, glow, mark metal
    "aether": (lin((196, 204, 214)), lin((80, 225, 255)), None),
    "dawn": (lin((214, 176, 120)), lin((255, 165, 40)), lin((245, 190, 80))),
    "dusk": (lin((92, 88, 118)), lin((165, 95, 255)), lin((205, 210, 225))),
}


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat(name, base, metal=0.0, rough=0.5, emit=None, emit_k=0.0, coat=0.0):
    m = bpy.data.materials.get("CF_" + name) or bpy.data.materials.new("CF_" + name)
    m.use_nodes = True
    b = principled(m)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*(emit or base), 1)
    b.inputs["Emission Strength"].default_value = emit_k
    return m


def stone_mat(name, base, glow=None, cracks=False):
    """carved stone: base colour mottled by noise (darker in the dips) + optional glowing cracks"""
    m = mat(name, base, rough=0.62, coat=0.15)
    nt = m.node_tree
    b = principled(m)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (base[0] * 0.55, base[1] * 0.55, base[2] * 0.55, 1)
    ramp.color_ramp.elements[1].color = (min(1, base[0] * 1.15), min(1, base[1] * 1.15), min(1, base[2] * 1.15), 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if cracks and glow:
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 5.0
        try:
            vor.feature = "DISTANCE_TO_EDGE"
        except Exception:
            pass
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (1, 1, 1, 1)
        cr.color_ramp.elements[1].position = 0.05
        cr.color_ramp.elements[1].color = (0, 0, 0, 1)
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 10.0
        nt.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], mul.inputs[0])
        nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = (*glow, 1)
    return m


def to_obj(name, bm, m, smooth=True, loc=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    COLL.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


FACE = 1.22  # face size on the stone


def surf(u, v, depth=0.0):
    """point on the FRONT (-Y) of the stone: u = right, v = up (both in metres), depth = how far inside"""
    u, v = u * FACE, v * FACE
    y = -math.sqrt(max(0.0, R * R - u * u - v * v))
    p = Vector((u, y, v))
    return p - p.normalized() * depth


def arc(cx, cy, w, h, n=7, a0=math.pi * 1.1, a1=math.pi * 1.9):
    """points along an ellipse arc (default = lower arc = smile)"""
    return [(cx + math.cos(a0 + (a1 - a0) * i / (n - 1)) * w, cy + math.sin(a0 + (a1 - a0) * i / (n - 1)) * h) for i in range(n)]


def chain(points2d, rad, depth, scale=(1, 1, 1)):
    """bmesh of overlapping spheres along points on the face (a carving tool / a glow line / a ridge)"""
    bm = bmesh.new()
    dense = [points2d[0]]
    for (u, v) in points2d[1:]:  # fill gaps so a line is continuous, not beads
        pu, pv = dense[-1]
        d = math.hypot(u - pu, v - pv)
        steps = max(1, int(d / (rad * 0.55)))
        for k in range(1, steps + 1):
            dense.append((pu + (u - pu) * k / steps, pv + (v - pv) * k / steps))
    for (u, v) in dense:
        p = surf(u, v, depth)
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=rad,
                                  matrix=Matrix.Translation(p) @ Matrix.Diagonal((*scale, 1)))
    return bm


class Stone:
    def __init__(self, key, theme, loc, cracks=False):
        self.key = key
        stone_c, self.glow_c, self.metal_c = THEME[theme]
        self.theme = theme
        self.root = bpy.data.objects.new(key, None)
        self.root.location = loc
        COLL.objects.link(self.root)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=R)
        bmesh.ops.scale(bm, vec=(1.0, 0.92, 1.06), verts=bm.verts)
        rnd = random.Random(hash(key) & 0xFFFF)
        for vtx in bm.verts:  # slightly hand-made, not a perfect ball
            vtx.co *= 1 + rnd.uniform(-0.012, 0.012)
        self.body = to_obj(key + "_body", bm, stone_mat(key + "_stone", stone_c, self.glow_c, cracks), parent=self.root)
        self.glow = mat(key + "_glow", self.glow_c, emit=self.glow_c, emit_k=7.0)
        self.stone = self.body.data.materials[0]
        self.n = 0

    def carve(self, bm):
        self.n += 1
        cut = to_obj("%s_cut%d" % (self.key, self.n), bm, self.glow, parent=self.root)
        cut.hide_render = True
        cut.hide_viewport = True
        mod = self.body.modifiers.new("carve%d" % self.n, "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cut
        mod.solver = "EXACT"
        mod.use_self = True  # the tool is many overlapping spheres
        mod.use_hole_tolerant = True

    def line(self, pts, rad, depth=0.0, carve_rad=None, carve_depth=None, glow=True, scale=(1, 1, 1)):
        """carved groove along pts, with a glowing line sunk inside it"""
        self.carve(chain(pts, carve_rad or rad * 1.6, carve_depth if carve_depth is not None else -rad * 0.4, scale))
        if glow:
            to_obj(self.key + "_g%d" % self.n, chain(pts, rad, depth + rad * 0.9, scale), self.glow, parent=self.root)

    def ridge(self, pts, rad, scale=(1, 1, 1)):
        to_obj(self.key + "_r%d" % len(self.root.children), chain(pts, rad, rad * 0.35, scale), self.stone, parent=self.root)

    def nose(self, v=-0.01, size=1.0):
        pts = [(0, v + 0.06 * size - i * 0.02 * size) for i in range(4)]
        self.ridge(pts, 0.03 * size, scale=(0.8, 1, 1))

    def mark(self):
        """forehead mark: Dawn = gold sun circlet, Dusk = silver crescent"""
        if self.theme == "aether":
            return
        met = mat(self.key + "_mark", self.metal_c, metal=1.0, rough=0.22)
        if self.theme == "dawn":
            bm = chain(arc(0, 0.19, 0.2, 0.05, 11, math.pi * 0.12, math.pi * 0.88), 0.016, -0.004)
            to_obj(self.key + "_band", bm, met, parent=self.root)
            p = surf(0, 0.235, -0.01)
            sb = bmesh.new()
            bmesh.ops.create_cone(sb, cap_ends=True, segments=8, radius1=0.045, radius2=0.045, depth=0.02,
                                  matrix=Matrix.Translation(p) @ Matrix.Rotation(math.radians(90), 4, "X"))
            to_obj(self.key + "_sun", sb, met, parent=self.root)
            for k in range(8):  # sun rays
                a = 2 * math.pi * k / 8
                rp = surf(math.cos(a) * 0.065, 0.235 + math.sin(a) * 0.065, -0.008)
                rb = bmesh.new()
                bmesh.ops.create_cone(rb, cap_ends=True, segments=4, radius1=0.012, radius2=0.0, depth=0.03,
                                      matrix=Matrix.Translation(rp) @ Matrix.Rotation(a - math.pi / 2, 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "X"))
                to_obj(self.key + "_ray%d" % k, rb, met, parent=self.root)
        else:
            bm = chain(arc(0, 0.235, 0.06, 0.06, 9, math.pi * 0.25, math.pi * 1.6), 0.014, -0.006)
            to_obj(self.key + "_moon", bm, met, parent=self.root)


# ------------------------------------------------------------------ families
def seed(key, theme, loc):
    s = Stone(key, theme, loc)
    for side in (-1, 1):  # closed, content eyes (upward arcs)
        s.line(arc(side * 0.1, 0.06, 0.05, 0.025, 6, math.pi * 0.15, math.pi * 0.85), 0.011)
    s.nose()
    s.line(arc(0, -0.08, 0.08, 0.04, 7), 0.012)  # soft smile
    for side in (-1, 1):
        s.ridge(arc(side * 0.1, 0.11, 0.05, 0.015, 5, math.pi * 0.2, math.pi * 0.8), 0.014)
    s.mark()
    crystal = mat(key + "_sprout", s.glow_c, rough=0.08, emit=s.glow_c, emit_k=1.5, coat=1.0)
    for i, (ang, tilt, L) in enumerate(((0.3, 0.35, 0.2), (2.4, 0.55, 0.15), (-2.0, 0.6, 0.13))):
        sb = bmesh.new()
        bmesh.ops.create_cone(sb, cap_ends=True, segments=5, radius1=0.03, radius2=0.0, depth=L,
                              matrix=Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Translation((0, 0, L / 2)))
        to_obj(key + "_sprout%d" % i, sb, crystal, smooth=False, loc=(0, 0.04, R * 1.0), parent=s.root)
    return s.root


def void(key, theme, loc):
    s = Stone(key, theme, loc)
    for side in (-1, 1):  # deep hollow sockets
        s.carve(chain([(side * 0.105, 0.05)], 0.065, -0.02, (1, 1, 0.85)))
        to_obj(key + "_eye%d" % side, chain([(side * 0.105, 0.05)], 0.028, 0.025), s.glow, parent=s.root)
    s.nose(size=0.8)
    s.carve(chain([(0, -0.12)], 0.06, -0.02, (0.8, 1, 1.15)))  # open O mouth
    to_obj(key + "_mouth", chain([(0, -0.12)], 0.03, 0.025, (0.8, 1, 1.2)), s.glow, parent=s.root)
    for side in (-1, 1):  # worried brows
        s.ridge([(side * (0.06 + i * 0.025), 0.135 - i * 0.012) for i in range(4)], 0.013)
    # broken-off chunk (top right)
    cb = bmesh.new()
    bmesh.ops.create_cube(cb, size=0.3, matrix=Matrix.Translation((0.27, -0.08, 0.27)) @ Matrix.Rotation(0.5, 4, "Y") @ Matrix.Rotation(0.4, 4, "X"))
    s.carve(cb)
    s.mark()
    return s.root


def chaos(key, theme, loc):
    s = Stone(key, theme, loc)
    s.carve(chain([(-0.105, 0.05)], 0.045, -0.015))  # left eye open + glowing pupil
    to_obj(key + "_eyeL", chain([(-0.105, 0.05)], 0.022, 0.035), s.glow, parent=s.root)
    s.line([(0.06 + i * 0.022, 0.05) for i in range(5)], 0.01)  # right eye shut
    s.ridge([(-0.15 + i * 0.025, 0.12 + i * 0.006) for i in range(4)], 0.013)  # raised left brow
    s.ridge([(0.06 + i * 0.025, 0.1) for i in range(4)], 0.013)  # flat right brow
    s.nose()
    s.line([(-0.09 + i * 0.03, -0.1 + (0.02 if i < 3 else -0.015 * (i - 2))) for i in range(7)], 0.011)  # crooked mouth
    # spiral groove round the head (side and back)
    pts3 = []
    for i in range(46):
        t = i / 45
        a = math.radians(40) + t * math.pi * 2.6
        z = 0.24 - t * 0.48
        rr = math.sqrt(max(0.001, R * R - z * z)) * 0.985
        pts3.append(Vector((math.cos(a) * rr, math.sin(a) * rr * 0.92 + (0.02 if math.sin(a) < 0 else 0), z * 1.06)))
    keep = [p for p in pts3 if not (abs(p.x) < 0.2 and p.y < -0.2 and abs(p.z) < 0.2)]  # leave the face clear
    cut, gl = bmesh.new(), bmesh.new()
    for p in keep:
        bmesh.ops.create_uvsphere(cut, u_segments=10, v_segments=6, radius=0.017, matrix=Matrix.Translation(p * 1.02))
        bmesh.ops.create_uvsphere(gl, u_segments=8, v_segments=5, radius=0.01, matrix=Matrix.Translation(p * 0.985))
    s.carve(cut)
    to_obj(key + "_spiral", gl, s.glow, parent=s.root)
    s.mark()
    return s.root


def tear(key, loc):
    s = Stone(key, "aether", loc)
    for side in (-1, 1):  # sad eyes (downward arcs) + sad brows
        s.line(arc(side * 0.1, 0.07, 0.045, 0.02, 6, math.pi * 1.15, math.pi * 1.85), 0.011)
        s.ridge([(side * (0.05 + i * 0.03), 0.12 - i * 0.012) for i in range(4)], 0.013)
    s.nose()
    s.line(arc(0, -0.13, 0.06, 0.03, 6, math.pi * 0.15, math.pi * 0.85), 0.011)  # frown
    s.line([(-0.115 - i * 0.004, 0.035 - i * 0.03) for i in range(7)], 0.013)  # glowing tear trail
    drop = bmesh.new()
    bmesh.ops.create_uvsphere(drop, u_segments=12, v_segments=8, radius=0.028,
                              matrix=Matrix.Translation(surf(-0.14, -0.18, -0.02)) @ Matrix.Diagonal((1, 1, 1.4, 1)))
    to_obj(key + "_drop", drop, mat(key + "_dropm", lin((200, 245, 255)), emit=lin((150, 235, 255)), emit_k=10.0), parent=s.root)
    return s.root


def ember(key, loc):
    s = Stone(key, "aether", loc, cracks=False)
    red = lin((255, 40, 90))
    s.body.data.materials[0] = stone_mat(key + "_coal", lin((44, 30, 36)), red, cracks=True)
    s.glow = mat(key + "_glow2", red, emit=red, emit_k=9.0)
    for side in (-1, 1):  # angry slanted eyes
        s.line([(side * (0.05 + i * 0.025), 0.06 + i * 0.012) for i in range(5)], 0.016)
        s.ridge([(side * (0.04 + i * 0.03), 0.11 + i * 0.022) for i in range(4)], 0.016)
    s.nose()
    s.carve(chain(arc(0, -0.1, 0.08, 0.05, 7, math.pi * 1.0, math.pi * 2.0), 0.035, -0.01))  # screaming mouth
    to_obj(key + "_mouth", chain(arc(0, -0.1, 0.07, 0.04, 7, math.pi * 1.0, math.pi * 2.0), 0.02, 0.04), s.glow, parent=s.root)
    horn = mat(key + "_horn", lin((50, 12, 30)), rough=0.25, coat=1.0, emit=red, emit_k=0.6)
    for side in (-1, 1):
        hb = bmesh.new()
        bmesh.ops.create_cone(hb, cap_ends=True, segments=6, radius1=0.05, radius2=0.0, depth=0.2,
                              matrix=Matrix.Rotation(side * 0.55, 4, "Y") @ Matrix.Translation((0, 0, 0.1)))
        to_obj(key + "_horn%d" % side, hb, horn, smooth=False, loc=(side * 0.14, 0.02, 0.25), parent=s.root)
    return s.root


STONES = [
    ("aether_seed", "Aether Seed", lambda l: seed("aether_seed", "aether", l)),
    ("dawn_seed", "Dawn Seed", lambda l: seed("dawn_seed", "dawn", l)),
    ("dusk_seed", "Dusk Seed", lambda l: seed("dusk_seed", "dusk", l)),
    ("void_shard", "Void Shard", lambda l: void("void_shard", "aether", l)),
    ("dawn_void_shard", "Dawn Void Shard", lambda l: void("dawn_void_shard", "dawn", l)),
    ("dusk_void_shard", "Dusk Void Shard", lambda l: void("dusk_void_shard", "dusk", l)),
    ("chaos_prism", "Chaos Prism", lambda l: chaos("chaos_prism", "aether", l)),
    ("dawn_chaos_prism", "Dawn Chaos Prism", lambda l: chaos("dawn_chaos_prism", "dawn", l)),
    ("dusk_chaos_prism", "Dusk Chaos Prism", lambda l: chaos("dusk_chaos_prism", "dusk", l)),
    ("aether_tear", "Aether Tear", lambda l: tear("aether_tear", l)),
    ("corrupt_ember", "Corrupt Ember", lambda l: ember("corrupt_ember", l)),
]


def setup_render(x, y):
    r = sc.render
    try:
        r.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    r.film_transparent = True
    r.resolution_x, r.resolution_y = x, y
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.get("CF_World") or bpy.data.worlds.new("CF_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.06, 0.09, 1)
    bg.inputs["Strength"].default_value = 0.7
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
    area_light("Key", c + Vector((-3, -3, 3.5)) * s, c, 380 * s * s, (1.0, 0.95, 0.88), 3 * s)
    area_light("Fill", c + Vector((3, -3, 0.5)) * s, c, 120 * s * s, (0.78, 0.86, 1.0), 4 * s)
    area_light("Rim", c + Vector((2, 4, 3)) * s, c, 380 * s * s, (0.75, 0.85, 1.0), 2 * s)


if MODE == "show":
    layout = [["aether_seed", "dawn_seed", "dusk_seed"], ["void_shard", "dawn_void_shard", "dusk_void_shard"],
              ["chaos_prism", "dawn_chaos_prism", "dusk_chaos_prism"], ["aether_tear", "corrupt_ember"]]
    fns = {k: fn for k, n, fn in STONES}
    names = {k: n for k, n, fn in STONES}
    lab = mat("label", (0.9, 0.9, 0.95), emit=(0.9, 0.9, 0.95), emit_k=1.5)
    for r_, row in enumerate(layout):
        for c_, key in enumerate(row):
            x, z = c_ * 1.2, -r_ * 1.25
            root = fns[key]((x, 0, z))
            root.rotation_euler = (0, 0, math.radians(-18))
            cu = bpy.data.curves.new("lbl_" + key, "FONT")
            cu.body, cu.size, cu.align_x = names[key], 0.12, "CENTER"
            lb = bpy.data.objects.new("lbl_" + key, cu)
            lb.location = (x, 0, z - 0.5)
            lb.rotation_euler = (math.radians(90), 0, 0)
            lb.data.materials.append(lab)
            COLL.objects.link(lb)
    lights((1.2, 0, -1.9), 2.2)
    setup_render(1280, 1280)
    print("show ok")
else:
    setup_render(256, 256)
    for key, name, fn in STONES:
        if ONLY and key not in ONLY:
            continue
        for ob in list(sc.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        root = fn((0, 0, 0))
        root.rotation_euler = (0, 0, math.radians(-18))
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2)
        sh = to_obj("Shadow", bm, mat("catch", (0.5, 0.5, 0.5)), loc=(0, 0, -R * 1.07))
        sh.is_shadow_catcher = True
        lights((0, 0, 0), 0.6)
        cd = bpy.data.cameras.new("CF_Cam")
        cd.type, cd.ortho_scale = "ORTHO", 1.05
        cam = bpy.data.objects.new("CF_Cam", cd)
        COLL.objects.link(cam)
        cam.location = Vector((-0.35, -1.0, 0.45)).normalized() * 10
        cam.rotation_euler = (Vector((0, 0, 0.02)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", key)
