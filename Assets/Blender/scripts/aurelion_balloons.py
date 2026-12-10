"""Aurelion sky props: two hot-air balloons (user 2026-12-10). Chunky faceted low-poly, same flat-shaded look as the town buildings.
    Balloon A "Aurelion": navy + gold gores, cream band, gold crest diamond, wicker basket.
    Balloon B "Skyward": cream + teal gores, gold band, bunting under the crown.
Run through the Blender MCP:  exec(open(r"<this file>").read())
Builds a NEW scene "AurelionBalloons" (never touches the open scene), renders a preview to Assets/Blender/AurelionProps/.
Units: 1 Blender unit = 1 m = 2.85 studs in Roblox (see asset-pipeline-split.md); envelope is ~7.4 m tall.
"""
import math
import os
import bmesh
import bpy
from mathutils import Vector

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AurelionProps"
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ scene
for sc in list(bpy.data.scenes):
    if sc.name == "AurelionBalloons":
        bpy.data.scenes.remove(sc)
scene = bpy.data.scenes.new("AurelionBalloons")
bpy.context.window.scene = scene


def rgb(r, g, b):
    return (r / 255.0, g / 255.0, b / 255.0, 1.0)


_mats = {}


def mat(name, color, rough=0.55, emit=0.0, metal=0.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new("AB_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0:
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = color
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit
    _mats[name] = m
    return m


NAVY = mat("navy", rgb(18, 30, 92))
NAVY2 = mat("navy2", rgb(40, 62, 130))
GOLD = mat("gold", rgb(255, 190, 60), 0.4)
CREAM = mat("cream", rgb(250, 240, 214))
TEAL = mat("teal", rgb(22, 150, 170))
TEAL2 = mat("teal2", rgb(84, 196, 196))
WICKER = mat("wicker", rgb(160, 108, 58), 0.85)
WICKER_D = mat("wicker_d", rgb(104, 66, 36), 0.85)
ROPE = mat("rope", rgb(86, 62, 40), 0.9)
METAL = mat("metal", rgb(70, 74, 88), 0.35, metal=0.8)
FLAME = mat("flame", rgb(255, 150, 40), 0.3, emit=6.0)
SAND = mat("sand", rgb(205, 190, 150), 0.9)
CLOUD = mat("cloud", rgb(255, 255, 255), 1.0)
RED = mat("red", rgb(214, 70, 70))


def new_obj(name, bm, mats_list, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats_list:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


# ------------------------------------------------------------------ parts
def envelope(name, parent, col_a, col_b, col_band, seg=12, band_row=4):
    """Revolved faceted envelope. Gores alternate col_a / col_b, one row is the band."""
    prof = [(1.05, 0.0), (1.5, 0.55), (2.35, 1.6), (3.2, 2.8), (3.65, 3.9), (3.45, 5.0), (2.7, 6.0), (1.5, 6.8)]
    apex = 7.35
    bm = bmesh.new()
    rings = []
    for (r, z) in prof:
        ring = []
        for j in range(seg):
            a = j / seg * math.tau
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(ring)
    top = bm.verts.new((0, 0, apex))
    for i in range(len(rings) - 1):
        for j in range(seg):
            f = bm.faces.new((rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]))
            f.material_index = 2 if i == band_row else (j % 2)
    for j in range(seg):
        f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % seg], top))
        f.material_index = j % 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, [col_a, col_b, col_band], parent)


def box(name, parent, size, loc, m, taper=1.0, rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
        if v.co.z > 0:
            v.co.x *= taper
            v.co.y *= taper
    ob = new_obj(name, bm, [m], parent, loc)
    ob.rotation_euler[2] = rot
    return ob


def cyl(name, parent, a, b, radius, m, verts=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=radius, radius2=radius, depth=d.length)
    ob = new_obj(name, bm, [m], parent, (a + b) / 2)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    return ob


def cone(name, parent, loc, r1, r2, depth, m, verts=8):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r1, radius2=r2, depth=depth)
    return new_obj(name, bm, [m], parent, loc)


def sphere(name, parent, loc, r, m, scale=(1, 1, 1), sub=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    return new_obj(name, bm, [m], parent, loc)


def ring_band(name, parent, z, r, h, m, seg=12):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=seg, radius1=r, radius2=r, depth=h)
    ob = new_obj(name, bm, [m], parent, (0, 0, z))
    ob.rotation_euler[2] = math.pi / seg
    return ob


def diamond(name, parent, loc, w, h, m):
    bm = bmesh.new()
    t = 0.12
    pts = [(0, h), (w, 0), (0, -h), (-w, 0)]
    front = [bm.verts.new((x, -t, z)) for x, z in pts]
    back = [bm.verts.new((x, t, z)) for x, z in pts]
    bm.faces.new(front[::-1])
    bm.faces.new(back)
    for i in range(4):
        bm.faces.new((front[i], front[(i + 1) % 4], back[(i + 1) % 4], back[i]))
    return new_obj(name, bm, [m], parent, loc)


def surface_decal(name, parent, env_ob, half_w, half_h, z_mid, phi_deg, m, offset, cuts=5):
    """A diamond sticker that follows the balloon's skin: a gridded diamond whose every vertex is ray-cast horizontally onto the
    envelope (local space) and pushed `offset` m off the surface along the face normal, so it lies flush on the faceted gores."""
    phi = math.radians(phi_deg)
    d = Vector((math.cos(phi), math.sin(phi), 0.0))
    t = Vector((-math.sin(phi), math.cos(phi), 0.0))
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in ((0, half_h), (half_w, 0), (0, -half_h), (-half_w, 0))]
    bm.faces.new(vs)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        x, z = v.co.x, v.co.z + z_mid
        origin = d * 12.0 + t * x + Vector((0, 0, z))
        ok, loc, nrm, _i = env_ob.ray_cast(origin, -d)
        v.co = (loc + nrm * offset) if ok else (d * 3.6 + t * x + Vector((0, 0, z)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, [m], parent)


def pennant(name, parent, loc, m, length=1.5, h=0.6):
    bm = bmesh.new()
    a = bm.verts.new((0, 0, 0))
    b = bm.verts.new((length, 0, h * 0.5))
    c = bm.verts.new((0, 0, h))
    bm.faces.new((a, b, c))
    # back side on its own vertices (a second face on the same verts is refused), so the flag shows from both sides
    a2 = bm.verts.new((0, 0.01, 0))
    b2 = bm.verts.new((length, 0.01, h * 0.5))
    c2 = bm.verts.new((0, 0.01, h))
    bm.faces.new((c2, b2, a2))
    return new_obj(name, bm, [m], parent, loc)


BS = 1.3  # basket scale


def basket(parent, wicker, rim):
    # tapered wicker box (wider at the top), dark ridges, thick rim, sandbags on two sides
    h = 1.2 * BS
    box("Basket", parent, (1.7 * BS, 1.7 * BS, h), (0, 0, -2.73 - h / 2), wicker, taper=1.12)
    for k, z in enumerate((-3.1, -3.5)):
        box("Ridge%d" % k, parent, (1.78 * BS, 1.78 * BS, 0.07), (0, 0, z), rim, taper=1.06)
    box("BasketRim", parent, (2.0 * BS, 2.0 * BS, 0.18), (0, 0, -2.73), rim)
    box("BasketBase", parent, (1.5 * BS, 1.5 * BS, 0.14), (0, 0, -2.73 - h - 0.05), rim)
    for k, (x, y) in enumerate([(1.15 * BS, 0.0), (-1.15 * BS, 0.0)]):
        sphere("Sandbag%d" % k, parent, (x, y, -3.1), 0.3, SAND, (1, 1, 1.25))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("Post", parent, (sx * 0.98 * BS, sy * 0.98 * BS, -2.7), (sx * 0.98 * BS, sy * 0.98 * BS, -2.4), 0.07, METAL)


def ropes(parent, rim_r=1.05):
    for sx in (-1, 1):
        for sy in (-1, 1):
            ang = math.atan2(sy, sx)
            cyl("Rope", parent, (sx * 0.98 * BS, sy * 0.98 * BS, -2.4), (math.cos(ang) * rim_r, math.sin(ang) * rim_r, 0.05), 0.045, ROPE, 4)


def burner(parent):
    cyl("BurnerRod", parent, (0, 0, -2.45), (0, 0, -0.95), 0.05, METAL, 6)
    cone("BurnerCup", parent, (0, 0, -0.95), 0.34, 0.2, 0.28, METAL, 8)
    cone("Flame", parent, (0, 0, -0.5), 0.2, 0.0, 0.8, FLAME, 6)
    ring_band("BurnerRing", parent, -0.9, 0.5, 0.06, GOLD, 8)


def skirt(parent, m):
    ring_band("Skirt", parent, -0.28, 1.08, 0.56, m, 12)
    ring_band("SkirtTrim", parent, -0.02, 1.12, 0.12, GOLD, 12)


def balloon_a():
    root = bpy.data.objects.new("Balloon_A_Aurelion", None)
    scene.collection.objects.link(root)
    envelope("Envelope", root, CREAM, NAVY, GOLD)
    skirt(root, NAVY)
    ring_band("CrownTrim", root, 7.1, 1.1, 0.14, GOLD, 12)
    cone("CrownCap", root, (0, 0, 7.55), 0.18, 0.0, 0.5, GOLD, 8)
    cyl("Pole", root, (0, 0, 7.5), (0, 0, 8.6), 0.05, METAL, 4)
    pennant("Pennant", root, (0.0, 0, 8.05), GOLD, 1.5, 0.62)
    # crest: gold diamond with a cream core, projected flush onto two navy gores (gore centres 105 and 285 degrees)
    env = next(c for c in root.children if c.name.startswith("Envelope"))
    for k, phi in enumerate((285, 105)):
        surface_decal("Crest%d" % k, root, env, 0.72, 1.22, 3.1, phi, GOLD, 0.03)
        surface_decal("CrestCore%d" % k, root, env, 0.34, 0.58, 3.1, phi, CREAM, 0.06)
    basket(root, WICKER, WICKER_D)
    ropes(root)
    burner(root)
    return root


def balloon_b():
    root = bpy.data.objects.new("Balloon_B_Skyward", None)
    scene.collection.objects.link(root)
    envelope("Envelope", root, CREAM, TEAL, GOLD, band_row=2)
    skirt(root, TEAL)
    ring_band("CrownTrim", root, 7.1, 1.1, 0.14, GOLD, 12)
    cone("CrownCap", root, (0, 0, 7.55), 0.18, 0.0, 0.5, TEAL2, 8)
    cyl("Pole", root, (0, 0, 7.5), (0, 0, 8.6), 0.05, METAL, 4)
    pennant("Pennant", root, (0.0, 0, 8.05), TEAL2, 1.5, 0.62)
    # bunting: small flags hung round the lower envelope (row between rings 1 and 2)
    n = 12
    for k in range(n):
        a = k / n * math.tau
        r = 1.95
        p = pennant("Flag%d" % k, root, (math.cos(a) * r, math.sin(a) * r, 1.5), RED if k % 3 == 0 else (GOLD if k % 3 == 1 else NAVY), 0.85, 0.85)
        p.rotation_euler = (0, math.radians(90), a + math.pi / 2)
    basket(root, WICKER, WICKER_D)
    ropes(root)
    burner(root)
    return root


def cloud(name, loc, s=1.0):
    root = bpy.data.objects.new(name, None)
    root.location = loc
    scene.collection.objects.link(root)
    for dx, dz, r in [(0, 0, 2.2), (2.4, -0.3, 1.8), (-2.4, -0.4, 1.7), (1.0, 1.1, 1.6), (-1.0, 0.9, 1.4)]:
        sphere("c", root, (dx * s, 0, dz * s), r * s, CLOUD, (1.2, 1.0, 0.7), 2)
    return root


# ------------------------------------------------------------------ build
A = balloon_a()
A.location = (-9, 0, 0)
A.rotation_euler[2] = math.radians(18)
B = balloon_b()
B.location = (8, 5, 2.4)
B.rotation_euler[2] = math.radians(-22)

# (no clouds: user 2026-12-10)
# flat shading everywhere (faceted look); the cloud gets smooth to look soft
for ob in scene.objects:
    if ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = ob.name == "c"

# ------------------------------------------------------------------ world, light, camera
world = bpy.data.worlds.new("AB_World")
world.use_nodes = True
nt = world.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputWorld")
mix = nt.nodes.new("ShaderNodeMixShader")
lp = nt.nodes.new("ShaderNodeLightPath")
sky = nt.nodes.new("ShaderNodeBackground")
fill = nt.nodes.new("ShaderNodeBackground")
sky.inputs["Color"].default_value = rgb(120, 186, 245)   # what the camera sees
sky.inputs["Strength"].default_value = 1.0
fill.inputs["Color"].default_value = (1.0, 0.98, 0.94, 1.0)  # neutral warm light that falls on the props (no blue cast)
fill.inputs["Strength"].default_value = 0.55
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
nt.links.new(fill.outputs["Background"], mix.inputs[1])
nt.links.new(sky.outputs["Background"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
scene.world = world
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass

sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 2.0
sun_ob = bpy.data.objects.new("Sun", sun)
sun_ob.rotation_euler = (math.radians(50), math.radians(8), math.radians(-35))
scene.collection.objects.link(sun_ob)
rim = bpy.data.lights.new("Rim", "SUN")
rim.energy = 0.8
rim.color = (0.7, 0.8, 1.0)
rim_ob = bpy.data.objects.new("Rim", rim)
rim_ob.rotation_euler = (math.radians(70), 0, math.radians(150))
scene.collection.objects.link(rim_ob)

cam = bpy.data.cameras.new("Cam")
cam.lens = 42
cam_ob = bpy.data.objects.new("Cam", cam)
cam_ob.location = (2, -42, 7.5)
scene.collection.objects.link(cam_ob)
aim = Vector((0, 0, 4.5))
cam_ob.rotation_euler = (aim - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_ob

r = scene.render
r.resolution_x, r.resolution_y = 1600, 900
r.film_transparent = False
try:
    r.engine = "BLENDER_EEVEE"
except TypeError:
    try:
        r.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        r.engine = "CYCLES"
r.image_settings.file_format = "PNG"
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass
r.filepath = os.path.join(OUT, "balloons_preview.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "aurelion_balloons.blend"), copy=True)
print("rendered", r.engine, r.filepath)
