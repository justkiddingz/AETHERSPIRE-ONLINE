"""
Aetherspire - STAT BADGES, test set STR / DEX / INT (user 2026-12-02, refs ref/stats_01.jpg, ref/items_01.jpg,
ref/items_02.jpg - direction only, not copied).
Style read from the refs: hand-painted stylized fantasy RPG icons - chunky 3D forms with painterly surfaces, worn
materials (hammered bronze, scratched steel, leather), saturated colour pairs (gold/bronze vs red / green / violet),
warm top light, bright edge highlights, soft drop shadow. Stat icons = a MEDALLION: spiky riveted bronze frame, a
glowing coloured back plate, a volumetric symbol in the middle.
Pipeline (docs/ASSET_ART_DIRECTION.md): modelled here, Cycles, slight 3/4 camera, key top-left + fill + rim,
procedural wear (noise bump, edge highlights via pointiness), then a Kuwahara "paint" pass in the compositor.
Output: Assets/Icons/Stats/badges/<name>.png
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/stat_badges_3d.py", encoding="utf-8").read())
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "damage_icons_3d.py"), encoding="utf-8").read()
src = src.split("\nICONS = {")[0].replace('"DmgIcons3D"', '"StatBadges3D"')
exec(src)  # mat, lin, mesh_obj, bevel_mod, prism, empty + materials
OUT = os.path.join(REPO, "Assets", "Icons", "Stats", "badges")
os.makedirs(OUT, exist_ok=True)
RES = 512


# ---------------------------------------------------------------- painterly / worn materials (node-based)
def worn_metal(name, base, edge, metal=1.0, rough=0.35, bump=0.35):
    """hammered metal: noise bump + bright worn edges (Geometry.Pointiness) + darker cavities"""
    m = bpy.data.materials.get("BG_" + name) or bpy.data.materials.new("BG_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (*base, 1)
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = (*edge, 1)
    nt.links.new(geo.outputs["Pointiness"], ramp.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 26
    noise.inputs["Detail"].default_value = 6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    nt.links.new(ramp.outputs[0], mix.inputs[6])
    nt.links.new(noise.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(noise.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def glow_plate(name, center, edge, k=1.1):
    """back plate: radial gradient, bright centre -> deep edge, softly emissive"""
    m = bpy.data.materials.get("BG_" + name) or bpy.data.materials.new("BG_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.55, 1.55, 1.55)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], gr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*edge, 1)
    ramp.color_ramp.elements[1].color = (*center, 1)
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[1].position = 0.95
    nt.links.new(gr.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    for k_ in ("Emission Color", "Emission"):
        if k_ in b.inputs:
            nt.links.new(ramp.outputs[0], b.inputs[k_])
            break
    b.inputs["Emission Strength"].default_value = k
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


BRONZE = worn_metal("bronze", lin((110, 70, 36)), lin((235, 190, 120)), rough=0.42, bump=0.7)
IRON = worn_metal("iron", lin((70, 72, 80)), lin((200, 205, 215)), rough=0.32)
GOLDW = worn_metal("goldw", lin((200, 140, 40)), lin((255, 230, 150)), rough=0.25, bump=0.2)
STEELW = worn_metal("steelw", lin((130, 138, 152)), lin((235, 240, 250)), rough=0.22, bump=0.15)
LEATH = worn_metal("leath", lin((80, 45, 25)), lin((150, 95, 55)), metal=0.0, rough=0.7, bump=0.5)
FEATH = mat("bfeather", lin((70, 200, 110)), rough=0.6)
WINDG = mat("bwind", lin((150, 255, 200)), rough=0.2, emit=lin((120, 255, 180)), emit_k=3.0)
ARCANE = mat("barcane", lin((110, 170, 255)), rough=0.05, trans=0.3, emit=lin((120, 180, 255)), emit_k=2.6, coat=1.0)
RUNE = mat("brune", lin((190, 150, 255)), emit=lin((190, 150, 255)), emit_k=4.0)


def medallion(name, plate_mat):
    """spiky riveted bronze frame + glowing back plate (faces -Y)"""
    r = empty(name)
    bm = bmesh.new()
    n = 12
    outer = []
    for k in range(n * 2):
        a = math.radians(k * 180 / n + 90)
        rr = 1.0 if k % 2 == 0 else 0.86
        outer.append((rr * math.cos(a), rr * math.sin(a)))
    inner = [(0.7 * math.cos(math.radians(a)), 0.7 * math.sin(math.radians(a))) for a in range(0, 360, 10)]
    top_o = [bm.verts.new((x, -0.09, y)) for x, y in outer]
    bot_o = [bm.verts.new((x, 0.09, y)) for x, y in outer]
    top_i = [bm.verts.new((x, -0.12, y)) for x, y in inner]
    bot_i = [bm.verts.new((x, 0.09, y)) for x, y in inner]
    # side walls
    for ring in ((top_o, bot_o), (top_i, bot_i)):
        a, b = ring
        for k in range(len(a)):
            bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k]))
    # front + back faces (bridge outer star to inner circle with triangles via nearest-angle walk)
    def bridge(o, i):
        no, ni = len(o), len(i)
        io = 0
        for k in range(no):
            ang_k = math.atan2(o[(k + 1) % no].co.z, o[(k + 1) % no].co.x)
            while True:
                nxt = (io + 1) % ni
                if abs(((math.atan2(i[nxt].co.z, i[nxt].co.x) - ang_k + math.pi) % (2 * math.pi)) - math.pi) < \
                   abs(((math.atan2(i[io].co.z, i[io].co.x) - ang_k + math.pi) % (2 * math.pi)) - math.pi):
                    bm.faces.new((o[k], i[nxt], i[io]))
                    io = nxt
                else:
                    break
            bm.faces.new((o[k], o[(k + 1) % no], i[io]))
    bridge(top_o, top_i)
    bridge(bot_o, bot_i)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fr = mesh_obj("frame", bm, BRONZE, r)
    bv = bevel_mod(fr, 0.03, 3).modifiers["bev"]
    bv.harden_normals = True
    sub = fr.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    # inner rim ring (iron)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.73, radius2=0.73, depth=0.05)
    ob = mesh_obj("rimdisc", bm, IRON, r, smooth=True)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location.y = -0.115
    # glowing back plate
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.69, radius2=0.69, depth=0.04)
    ob = mesh_obj("plate", bm, plate_mat, r, smooth=True)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location.y = -0.14
    # rivets
    for a in (45, 135, 225, 315):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.055)
        ob = mesh_obj("rivet", bm, GOLDW, r, smooth=True)
        ob.location = (0.79 * math.cos(math.radians(a)), -0.12, 0.79 * math.sin(math.radians(a)))
    return r


def box_r(name, size, m, parent, loc, rot=(0, 0, 0), bev=0.05):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    ob = mesh_obj(name, bm, m, parent)
    ob.location = loc
    ob.rotation_euler = rot
    bevel_mod(ob, bev, 3)
    return ob


def sym_str(r):
    """armoured gauntlet FIST seen from the front: 4 curled fingers with rounded knuckles, thumb folded across them,
    a gold-banded leather cuff below"""
    g = empty("fist")
    g.parent = r
    for k in range(4):
        x = -0.27 + k * 0.18
        h = 0.34 - abs(k - 1.5) * 0.04
        box_r(f"finger{k}", (0.17, 0.26, h), STEELW, g, (x, -0.45, 0.12), bev=0.06)
        box_r(f"knuckle{k}", (0.15, 0.1, 0.1), GOLDW, g, (x, -0.6, 0.25), bev=0.04)
    box_r("back", (0.72, 0.3, 0.42), STEELW, g, (0, -0.3, 0.12), bev=0.08)
    box_r("thumb", (0.44, 0.17, 0.15), STEELW, g, (-0.08, -0.62, -0.06), rot=(0, math.radians(-8), 0), bev=0.06)
    box_r("cuff", (0.6, 0.34, 0.24), LEATH, g, (0.02, -0.33, -0.27), bev=0.06)
    box_r("band", (0.64, 0.36, 0.06), GOLDW, g, (0.02, -0.33, -0.17), bev=0.02)
    g.rotation_euler = (math.radians(6), 0, math.radians(-10))
    g.scale = (1.15, 1.15, 1.15)


def sym_dex(r):
    """a feathered arrow flying diagonally through a green wind swirl"""
    a = empty("arrow")
    a.parent = r
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.035, radius2=0.035, depth=1.2)
    mesh_obj("shaft", bm, LEATH, a, smooth=True)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.11, radius2=0.0, depth=0.3)
    ob = mesh_obj("head", bm, STEELW, a)
    ob.location.z = 0.74
    for k, ang in enumerate((0, 120, 240)):
        f = prism(f"fl{k}", [(0, -0.6), (0.16, -0.62), (0.13, -0.3), (0, -0.33)], 0.02, FEATH, a)
        f.rotation_euler = (0, 0, math.radians(ang))
    a.rotation_euler = (0, math.radians(-45), 0)
    a.location = (0, -0.42, 0)
    a.scale = (1.5, 1.5, 1.08)
    cu = bpy.data.curves.new("windswirl", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("NURBS")
    n = 40
    sp.points.add(n - 1)
    for k in range(n):
        t = k / (n - 1)
        ang = t * 2.1 * math.pi
        rr = 0.18 + 0.38 * t
        sp.points[k].co = (rr * math.cos(ang), -0.35 + 0.15 * math.sin(ang), rr * math.sin(ang), 1)
        sp.points[k].radius = 0.3 + 0.9 * math.sin(math.pi * t)
    sp.use_endpoint_u = True
    cu.bevel_depth = 0.05
    cu.bevel_resolution = 3
    ob = bpy.data.objects.new("windswirl", cu)
    ob.data.materials.append(WINDG)
    COLL.objects.link(ob)
    ob.parent = r


def sym_int(r):
    """a floating arcane crystal inside a rune ring"""
    bm = bmesh.new()
    n = 6
    top = bm.verts.new((0, -0.42, 0.6))
    bot = bm.verts.new((0, -0.42, -0.55))
    ring = [bm.verts.new((0.3 * math.cos(2 * math.pi * k / n), -0.42 + 0.3 * math.sin(2 * math.pi * k / n), 0.08)) for k in range(n)]
    for k in range(n):
        bm.faces.new((ring[k], ring[(k + 1) % n], top))
        bm.faces.new((ring[(k + 1) % n], ring[k], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh_obj("crystal", bm, ARCANE, r)
    bm = bmesh.new()
    segs, rs, R, rr = 48, 8, 0.5, 0.025
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new(((R + rr * math.cos(b)) * math.cos(a), rr * math.sin(b), (R + rr * math.cos(b)) * math.sin(a)))
                      for b in [2 * math.pi * j / rs for j in range(rs)]])
    for i in range(segs):
        a1, a2 = rings[i], rings[(i + 1) % segs]
        for j in range(rs):
            bm.faces.new((a1[j], a1[(j + 1) % rs], a2[(j + 1) % rs], a2[j]))
    ob = mesh_obj("runering", bm, RUNE, r, smooth=True)
    ob.location.y = -0.4
    ob.rotation_euler = (math.radians(22), 0, math.radians(18))
    for k in range(3):  # rune shards on the ring
        a = math.radians(30 + k * 120)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=0, radius=0.06)
        ob = mesh_obj("shard", bm, RUNE, r)
        ob.location = (0.5 * math.cos(a), -0.4 + 0.3 * math.sin(a) * 0.3, 0.5 * math.sin(a) * 0.35)


BADGES = {
    "str": (glow_plate("pl_str", lin((235, 70, 30)), lin((25, 4, 4))), sym_str),
    "dex": (glow_plate("pl_dex", lin((70, 220, 110)), lin((3, 22, 10))), sym_dex),
    "int": (glow_plate("pl_int", lin((120, 90, 255)), lin((10, 6, 35))), sym_int),
}
roots = {}
for i, (k, (pm, fn)) in enumerate(BADGES.items()):
    r = medallion("B_" + k, pm)
    fn(r)
    r.location.x = i * 4
    roots[k] = r

# ---------------------------------------------------------------- render
try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 96
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "Standard"
except Exception:
    pass
if not sc.world:
    sc.world = bpy.data.worlds.new("BG_World")
sc.world.use_nodes = True
bgn = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bgn.inputs[0].default_value = (0.35, 0.33, 0.3, 1)
bgn.inputs[1].default_value = 0.5
# painterly pass: Kuwahara filter in the compositor (Blender 5: scene.compositing_node_group)
PAINT = False
try:
    ng = bpy.data.node_groups.get("BG_paint") or bpy.data.node_groups.new("BG_paint", "CompositorNodeTree")
    ng.nodes.clear()
    if hasattr(ng, "interface") and not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree):
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    rl.scene = sc
    kw = ng.nodes.new("CompositorNodeKuwahara")
    for nm, val in (("Size", 5), ("Uniformity", 4), ("Sharpness", 0.6), ("Eccentricity", 1.0)):
        if nm in kw.inputs:
            kw.inputs[nm].default_value = val
    try:
        kw.variation = "ANISOTROPIC"
    except Exception:
        pass
    sa = ng.nodes.new("CompositorNodeSetAlpha")
    go = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Image"], kw.inputs[0])
    ng.links.new(kw.outputs[0], sa.inputs[0])
    ng.links.new(rl.outputs["Alpha"], sa.inputs[1])
    ng.links.new(sa.outputs[0], go.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    PAINT = True
except Exception as e:
    print("no paint pass:", e)

cam_data = bpy.data.cameras.new("BG_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("BG_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key = light("BG_key", 380, (1.0, 0.92, 0.8), 3.0)   # warm key, top-left
fill = light("BG_fill", 70, (0.75, 0.8, 1.0), 4.0)
rim = light("BG_rim", 260, (0.8, 0.9, 1.0), 1.5)


def aim(ob, target):
    ob.rotation_euler = (target - ob.location).normalized().to_track_quat("-Z", "Y").to_euler()


for name, rt in roots.items():
    for other in roots.values():
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = other is not rt
    c = rt.location.copy()
    cam.location = c + Vector((-0.28, -1.0, 0.3)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = 2.35
    key.location = c + Vector((-2.6, -3.0, 3.6))
    aim(key, c)
    fill.location = c + Vector((3.0, -3.0, -0.6))
    aim(fill, c)
    rim.location = c + Vector((2.2, 2.4, 2.0))
    aim(rim, c)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
print("[StatBadges3D] rendered", list(roots), "paint pass:", PAINT)
