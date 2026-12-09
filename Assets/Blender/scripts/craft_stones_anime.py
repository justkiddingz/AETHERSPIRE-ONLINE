"""
Aetherspire - CRAFT STONES v5: ANIME FANTASY illustration look (user 2026-12-09: "ลูกแก้วที่เป็นแบบ ภาพ anime fantasy
ไม่ใช้ลูกแก้วเงาวาวสมจริง"). Same shapes as v4 (craft_stones_celestial.py: star / sun / moon inside, gold claw cradle),
but drawn like a cel-shaded illustration:
  - every material is unlit cel shading: 3 flat colour bands from a fixed top-left light, no reflections
  - dark navy ink outline round every part (inverted hull)
  - the glass = see-through tinted fill, a solid rim band, painted white highlight shapes (big curved stroke + dot)
  - 4-point sparkle stars instead of the volume mist
Scene "CraftOrbs". MODE "show" = all 11 in the viewport · MODE "icons" = 256 px -> Assets/Icons/Items/CraftStones/v5/
Run: REPO = r"<repo>"; MODE = "show"; exec(open(REPO + r"/Assets/Blender/scripts/craft_stones_anime.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = globals().get("REPO") or r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE"
_want = globals().get("MODE", "show")
MODE = "lib"
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "craft_stones_celestial.py"), encoding="utf-8").read())
MODE = _want
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "CraftStones", "v5")
os.makedirs(OUT, exist_ok=True)

INK = lin((22, 26, 58))
LIGHT = Vector((-0.55, -0.45, 0.7)).normalized()
CAM_DIR = Vector((-0.25, -1.0, 0.3)).normalized()


def _new(name):
    m = bpy.data.materials.get("AN_" + name) or bpy.data.materials.new("AN_" + name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, nt


def _bands(nt, shadow, base, hi, cut1=0.35, cut2=0.82):
    """fixed-light cel bands: dot(normal, light) -> constant colour ramp"""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = LIGHT
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    remap = nt.nodes.new("ShaderNodeMapRange")
    remap.inputs["From Min"].default_value = -1
    nt.links.new(dot.outputs["Value"], remap.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*shadow, 1)
    e[1].position, e[1].color = cut1, (*base, 1)
    e3 = e.new(cut2)
    e3.color = (*hi, 1)
    nt.links.new(remap.outputs["Result"], ramp.inputs["Fac"])
    return ramp


def _shade(c, k):
    return tuple(min(1.0, x * k) for x in c)


def cel(name, col, alpha=1.0):
    m, nt = _new(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    ramp = _bands(nt, _shade(col, 0.55), col, _shade(col, 1.0) if max(col) > 0.85 else tuple(min(1, x * 1.5 + 0.12) for x in col))
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    if alpha < 1:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def flat(name, col):
    m, nt = _new(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def ink_mat():
    """outline shell: dark where we see its inside (far side), clear on the near side"""
    m, nt = _new("ink")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*INK, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def glass_anime(key, tint, glow):
    """see-through tinted fill, a bold coloured rim band, lighter lower-right bounce"""
    m, nt = _new(key + "_glass")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")  # facing -> colour (centre pale, rim saturated)
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*tuple(min(1, x * 0.6 + 0.35) for x in glow), 1)
    e[1].position, e[1].color = 0.66, (*glow, 1)
    e.new(0.8).color = (*_shade(glow, 0.55), 1)
    aramp = nt.nodes.new("ShaderNodeValToRGB")  # facing -> opacity
    aramp.color_ramp.interpolation = "CONSTANT"
    a = aramp.color_ramp.elements
    a[0].position, a[0].color = 0.0, (0.04, 0.04, 0.04, 1)
    a[1].position, a[1].color = 0.66, (0.45, 0.45, 0.45, 1)
    a.new(0.8).color = (0.95, 0.95, 0.95, 1)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(lw.outputs["Facing"], aramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(aramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    # inside of the far half = solid milky fill in the orb's tone (user 2026-12-09: "สีขุ่นๆ ตามโทน"),
    # so nothing behind shows through as dark specks; the inner body sits in front of it, clear
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -R
    mr.inputs["From Max"].default_value = R
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    milk = nt.nodes.new("ShaderNodeValToRGB")  # two soft bands: lighter top, deeper bottom
    milk.color_ramp.interpolation = "CONSTANT"
    me_ = milk.color_ramp.elements
    me_[0].position, me_[0].color = 0.0, (*tuple(x * 0.35 + 0.42 for x in glow), 1)
    me_[1].position, me_[1].color = 0.5, (*tuple(x * 0.25 + 0.62 for x in glow), 1)
    nt.links.new(mr.outputs["Result"], milk.inputs["Fac"])
    em2 = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(milk.outputs["Color"], em2.inputs["Color"])
    side = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], side.inputs["Fac"])
    nt.links.new(mix.outputs[0], side.inputs[1])
    nt.links.new(em2.outputs[0], side.inputs[2])
    nt.links.new(side.outputs[0], out.inputs["Surface"])
    return m


def outline(ob, w=0.008):
    ob.data.materials.append(ink_mat())
    sol = ob.modifiers.new("ink", "SOLIDIFY")
    sol.thickness = w
    sol.offset = 1.0
    sol.use_flip_normals = True
    sol.use_rim = False
    sol.material_offset = len(ob.data.materials) - 1


def highlight(key, root):
    """painted highlights on the glass, facing the camera: big curved stroke top-left + a dot + a small stroke"""
    white = flat("hl", (1, 1, 1))
    q = Vector((0, 0, 1)).rotation_difference(CAM_DIR)  # local z -> towards camera

    def on_sphere(u, v):  # u right, v up on the camera-facing disc
        right = q @ Vector((1, 0, 0))
        up = q @ Vector((0, 1, 0))
        p2 = right * u + up * v
        d = math.sqrt(max(0.0, R * R - p2.length_squared))
        return p2 + CAM_DIR * (d + 0.004)

    def stroke(name, pts, w):
        bm = bmesh.new()
        n = len(pts)
        ring = []
        for i, (u, v) in enumerate(pts):
            ww = w * math.sin(math.pi * (i + 0.5) / n) + 0.002
            if i < n - 1:
                du, dv = pts[i + 1][0] - u, pts[i + 1][1] - v
            else:
                du, dv = u - pts[i - 1][0], v - pts[i - 1][1]
            L = math.hypot(du, dv) or 1
            nu, nv = -dv / L * ww, du / L * ww
            ring.append((bm.verts.new(on_sphere(u + nu, v + nv)), bm.verts.new(on_sphere(u - nu, v - nv))))
        for i in range(n - 1):
            a0, a1 = ring[i]
            b0, b1 = ring[i + 1]
            bm.faces.new((a0, b0, b1, a1))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        to_obj(key + name, bm, white, root)

    arcpts = [(math.cos(a) * 0.255, math.sin(a) * 0.255) for a in [math.radians(100 + 6 * i) for i in range(12)]]
    stroke("_hl1", arcpts, 0.03)
    stroke("_hl2", [(math.cos(a) * 0.255, math.sin(a) * 0.255) for a in [math.radians(-30 + 5 * i) for i in range(6)]], 0.014)
    dbm = bmesh.new()
    bmesh.ops.create_circle(dbm, cap_ends=True, segments=16, radius=0.022,
                            matrix=Matrix.Translation(on_sphere(-0.1, 0.22)) @ q.to_matrix().to_4x4())
    to_obj(key + "_hl3", dbm, white, root)


def sparkle4(s):
    """flat 4-point anime sparkle (faces the camera)"""
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0))
    rim = []
    for i in range(8):
        a = math.pi / 2 + math.pi * i / 4
        r = s if i % 2 == 0 else s * 0.22
        rim.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)))
    for i in range(8):
        bm.faces.new((c, rim[i], rim[(i + 1) % 8]))
    q = Vector((0, 0, 1)).rotation_difference(CAM_DIR)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=q.to_matrix())
    return bm


# ---- override the v4 look (shapes stay) ----
def toon(name, col, glow, k=2.2):
    return cel(name, col)


def glass_mat(key, tint, glow):
    return glass_anime(key, tint, glow)


def motes(key, glow, root):
    import random
    rnd = random.Random(hash(key) & 0xFFFF)
    white = flat("spark_w", (1, 1, 1))
    for i in range(3):
        a = rnd.uniform(0, 2 * math.pi)
        p = Vector((math.cos(a) * 0.2, -0.12, math.sin(a) * 0.2))
        to_obj(key + "_twk%d" % i, sparkle4(rnd.uniform(0.022, 0.035)), white, root, loc=tuple(p))


def nebula_mat(key, glow, dense=False):
    return None


_orb_v4 = orb


# inner picture size (user 2026-12-09: "the symbol is too small to read as an in-game icon"). Scales the star / moon /
# sunrise / astral trio about the orb centre; the glass, highlights and sparkles keep their size.
INNER_SCALE = {"aether": 1.5, "dusk": 1.5, "dawn": 1.3, "tear": 1.4, "ember": 1.45}
INNER_KEEP = ("_glass", "_nebula", "_hl", "_twk", "_sp", "_mote")


def orb(key, family, theme, loc):
    root = _orb_v4(key, family, theme, loc)
    s = INNER_SCALE.get(theme, 1.4)
    for ob in list(root.children):
        if any(t in ob.name for t in INNER_KEEP):
            continue
        ob.location = ob.location * s
        ob.scale = ob.scale * s
    for ob in list(root.children_recursive):
        if ob.name.endswith("_nebula"):
            bpy.data.objects.remove(ob, do_unlink=True)
            continue
        if ob.type != "MESH" or ob.hide_render:
            continue
        mats = [m for m in ob.data.materials if m]
        nm = mats[0].name if mats else ""
        # metal parts -> cel gold / navy, small dark parts -> cel too
        if nm.startswith("CC_gold"):
            ob.data.materials[0] = cel("gold", GOLD)
        elif nm.startswith("CC_navy"):
            ob.data.materials[0] = cel("navy", NAVY)
        elif nm.startswith("CC_") and not nm.endswith("_glass"):
            col = tuple(principled(mats[0]).inputs["Base Color"].default_value)[:3]
            if "_spark" in nm or "_ring" in nm or "_trail" in nm or "_eclrim" in nm:
                ob.data.materials[0] = flat(nm[3:], tuple(principled(mats[0]).inputs["Emission Color"].default_value)[:3])
            else:
                ob.data.materials[0] = cel(nm[3:], col)
        skip = any(t in ob.name for t in ("_hl", "_twk", "_sp", "_trail", "_moonCut"))
        if not skip:
            outline(ob, 0.006 if not ob.name.endswith("_glass") else 0.01)
    highlight(key, root)
    return root


def setup_render(x, y):
    r = sc.render
    try:
        r.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 48
    sc.cycles.use_denoising = False
    sc.cycles.transparent_max_bounces = 32
    r.film_transparent = True
    r.filter_size = 1.2
    r.resolution_x, r.resolution_y = x, y
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.get("AN_World") or bpy.data.worlds.new("AN_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.06, 0.09, 1)
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w


for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

if MODE == "lib":
    pass  # craft_stones_emblem.py reuses this look (v6)
elif MODE == "show":
    layout = [STONES[0:3], STONES[3:6], STONES[6:9], STONES[9:11]]
    lab = flat("label", (0.9, 0.9, 0.95))
    for r_, row in enumerate(layout):
        for c_, (key, name, fam, th) in enumerate(row):
            x, z = c_ * 1.0, -r_ * 1.05
            orb(key, fam, th, (x, 0, z))
            cu = bpy.data.curves.new("lbl_" + key, "FONT")
            cu.body, cu.size, cu.align_x = name, 0.1, "CENTER"
            lb = bpy.data.objects.new("lbl_" + key, cu)
            lb.location = (x, 0, z - 0.5)
            lb.rotation_euler = (math.radians(90), 0, 0)
            lb.data.materials.append(lab)
            COLL.objects.link(lb)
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
        cd = bpy.data.cameras.new("AN_Cam")
        cd.type, cd.ortho_scale = "ORTHO", 0.95
        cam = bpy.data.objects.new("AN_Cam", cd)
        COLL.objects.link(cam)
        cam.location = CAM_DIR * 10
        cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, key + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("icon ->", key)
