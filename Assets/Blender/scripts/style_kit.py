"""
Aetherspire Online - Style Sample Kit (Blender 5.x, run headless)
  blender --background --factory-startup --python style_kit.py -- <out_dir>

Builds:
  Sword_* meshes  : "Aether Blade" starter sword (low-poly, toy-like, one material per mesh)
  FX_SlashArc     : crescent mesh for the Power Slash skill effect
  FX_Ring         : low-poly ring for dash / impact shockwaves
Outputs: StyleKit.blend, StyleKit.glb, preview PNGs.
Units: metres (Roblox: 1 stud ~ 0.28 m). Z is up in Blender, blade points +Z.
"""
import bpy, bmesh, math, os, sys

argv = sys.argv
out_dir = argv[argv.index("--") + 1] if "--" in argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(out_dir, exist_ok=True)

# ---------- clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------- helpers
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name, rgb255, metallic=0.0, rough=0.5, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    lin = tuple(srgb_to_linear(c / 255) for c in rgb255) + (1.0,)
    bsdf.inputs["Base Color"].default_value = lin
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = lin
        bsdf.inputs["Emission Strength"].default_value = emission
    m.diffuse_color = lin  # used by workbench preview
    return m


def mesh_obj(name, verts, faces, mat, bevel=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    # recalc normals outward
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    if bevel > 0:
        mod = ob.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = "ANGLE"
    return ob


def loft(rings, cap_start=True, cap_end=True, tip=None):
    """rings: list of equal-length vertex loops -> closed tube mesh (verts, faces)."""
    verts, faces = [], []
    n = len(rings[0])
    for r in rings:
        verts.extend(r)
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        for j in range(n):
            k = (j + 1) % n
            faces.append((a + j, a + k, b + k, b + j))
    if cap_start:
        faces.append(tuple(reversed(range(n))))
    last = (len(rings) - 1) * n
    if tip is not None:
        verts.append(tip)
        t = len(verts) - 1
        for j in range(n):
            faces.append((last + j, last + (j + 1) % n, t))
    elif cap_end:
        faces.append(tuple(range(last, last + n)))
    return verts, faces


def box(cx, cy, cz, sx, sy, sz):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    v = [(cx + x * hx, cy + y * hy, cz + z * hz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, f


def cylinder(cx, cy, cz, r, depth, sides=8):
    rings = []
    for z in (cz - depth / 2, cz + depth / 2):
        rings.append([(cx + r * math.cos(2 * math.pi * i / sides + math.pi / sides),
                       cy + r * math.sin(2 * math.pi * i / sides + math.pi / sides), z) for i in range(sides)])
    return loft(rings)


def merge(*parts):
    verts, faces = [], []
    for v, f in parts:
        off = len(verts)
        verts.extend(v)
        faces.extend(tuple(i + off for i in face) for face in f)
    return verts, faces


def rotate_z_about(verts, angle, pivot):
    c, s = math.cos(angle), math.sin(angle)
    px, py = pivot
    return [(px + (x - px) * c - (y - py) * s, py + (x - px) * s + (y - py) * c, z) for x, y, z in verts]


def rotate_y_about(verts, angle, pivot):
    """tilt in the XZ plane around pivot (x,z)"""
    c, s = math.cos(angle), math.sin(angle)
    px, pz = pivot
    return [(px + (x - px) * c + (z - pz) * s, y, pz - (x - px) * s + (z - pz) * c) for x, y, z in verts]


# ---------- materials (sRGB colours as you'd see them in Roblox)
M_STEEL = material("Steel", (205, 212, 225), metallic=0.8, rough=0.3)
M_RUNE = material("AetherRune", (90, 230, 255), emission=4.0)
M_GOLD = material("Gold", (225, 170, 60), metallic=0.9, rough=0.35)
M_LEATHER = material("Leather", (85, 52, 38), rough=0.8)
M_GEM = material("AetherGem", (70, 220, 255), emission=6.0)
M_FX = material("FXGlow", (150, 235, 255), emission=5.0)

# ================= SWORD (origin = centre of grip top / guard bottom) =================
# Blade: flat hexagonal cross-section, slight leaf shape, pointed tip.
def blade_ring(z, hw, ht=0.013, e=0.022):
    return [(-hw, 0, z), (-hw + e, ht, z), (hw - e, ht, z), (hw, 0, z), (hw - e, -ht, z), (-hw + e, -ht, z)]

blade_rings = [blade_ring(0.0, 0.050), blade_ring(0.10, 0.056), blade_ring(0.60, 0.062), blade_ring(0.80, 0.046)]
v, f = loft(blade_rings, cap_start=True, tip=(0, 0, 0.96))
mesh_obj("Sword_Blade", v, f, M_STEEL)

# Glowing aether rune line down the centre of the blade (protrudes slightly on both faces).
v, f = merge(box(0, 0, 0.36, 0.010, 0.029, 0.56), box(0, 0, 0.70, 0.022, 0.029, 0.022))
mesh_obj("Sword_Rune", v, f, M_RUNE)

# Guard: chunky centre block + wings tilted up, with blocky end caps.
parts = [box(0, 0, -0.025, 0.08, 0.055, 0.06)]
for side in (-1, 1):
    wv, wf = box(side * 0.10, 0, -0.015, 0.13, 0.04, 0.032)
    wv = rotate_y_about(wv, side * math.radians(-14), (side * 0.035, -0.015))
    parts.append((wv, wf))
    cv, cf = box(side * 0.165, 0, 0.005, 0.045, 0.05, 0.045)
    parts.append((cv, cf))
v, f = merge(*parts)
mesh_obj("Sword_Guard", v, f, M_GOLD, bevel=0.006)

# Grip with leather wrap
v, f = cylinder(0, 0, -0.16, 0.021, 0.21, sides=8)
mesh_obj("Sword_Grip", v, f, M_LEATHER)
v, f = merge(*[cylinder(0, 0, z, 0.025, 0.016, sides=8) for z in (-0.085, -0.16, -0.235)])
mesh_obj("Sword_Bands", v, f, M_GOLD)

# Pommel: faceted gold block
v, f = box(0, 0, -0.29, 0.055, 0.055, 0.055)
v = rotate_z_about(v, math.radians(45), (0, 0))
mesh_obj("Sword_Pommel", v, f, M_GOLD, bevel=0.01)

# Gems: diamond on the guard (both faces) + one under the pommel
def octa(cx, cy, cz, rx, ry, rz):
    vv = [(cx + rx, cy, cz), (cx - rx, cy, cz), (cx, cy + ry, cz), (cx, cy - ry, cz), (cx, cy, cz + rz), (cx, cy, cz - rz)]
    ff = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    return vv, ff

v, f = merge(octa(0, 0, -0.02, 0.022, 0.04, 0.03), octa(0, 0, -0.335, 0.018, 0.018, 0.025))
mesh_obj("Sword_Gem", v, f, M_GEM)

# ================= FX: Slash arc (horizontal crescent, opens toward +Y) =================
FX_OFF = 3.0
segs = 24
outer, inner, top, bot = [], [], [], []
v = []
for i in range(segs + 1):
    t = i / segs
    a = math.radians(-75 + 150 * t) + math.pi / 2  # centred on +Y
    width = 0.32 * math.sin(math.pi * t) ** 0.8 + 0.005
    ro, ri = 1.0, 1.0 - width
    h = 0.012
    for (r, z) in ((ro, h), (ri, h), (ri, -h), (ro, -h)):
        v.append((FX_OFF + r * math.cos(a), r * math.sin(a), z))
f = []
for i in range(segs):
    a, b = i * 4, (i + 1) * 4
    for j in range(4):
        k = (j + 1) % 4
        f.append((a + j, a + k, b + k, b + j))
f.append((3, 2, 1, 0))
last = segs * 4
f.append((last, last + 1, last + 2, last + 3))
mesh_obj("FX_SlashArc", v, f, M_FX)

# ================= FX: Ring (shockwave) =================
R, r, N, S = 1.0, 0.07, 20, 4
v, f = [], []
for i in range(N):
    a = 2 * math.pi * i / N
    for j in range(S):
        b = 2 * math.pi * j / S + math.pi / 4
        rr = R + r * math.cos(b)
        v.append((-FX_OFF + rr * math.cos(a), rr * math.sin(a), r * math.sin(b)))
for i in range(N):
    for j in range(S):
        a0, a1 = i * S, ((i + 1) % N) * S
        f.append((a0 + j, a0 + (j + 1) % S, a1 + (j + 1) % S, a1 + j))
mesh_obj("FX_Ring", v, f, M_FX)

# ---------- report triangle counts & extents
deps = bpy.context.evaluated_depsgraph_get()
for ob in scene.objects:
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    xs = [ (ob.matrix_world @ vv.co) for vv in me.vertices ]
    ext = [max(p[i] for p in xs) - min(p[i] for p in xs) for i in range(3)]
    print(f"[KIT] {ob.name}: tris={len(me.loop_triangles)} size_m=({ext[0]:.3f},{ext[1]:.3f},{ext[2]:.3f})")
    ev.to_mesh_clear()

# ---------- save + export
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "StyleKit.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "StyleKit.glb"), export_format="GLB",
                          export_apply=True, export_cameras=False, export_lights=False)

# ---------- preview renders (workbench, material colours)
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_cavity = True
scene.display.shading.show_object_outline = True
scene.render.resolution_x, scene.render.resolution_y = 900, 900
scene.render.film_transparent = False
world = bpy.data.worlds.new("W")
scene.world = world

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


def look_at(obj, target):
    from mathutils import Vector
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def render(name, loc, target, ortho_scale):
    cam.location = loc
    look_at(cam, target)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    scene.render.filepath = os.path.join(out_dir, name)
    bpy.ops.render.render(write_still=True)


render("preview_sword_front.png", (0.9, -1.6, 0.6), (0, 0, 0.32), 1.45)
render("preview_sword_side.png", (1.8, 0.0, 0.32), (0, 0, 0.32), 1.45)
render("preview_fx.png", (0, -6, 6), (0, 0.4, 0), 9.0)
print("[KIT] done ->", out_dir)
