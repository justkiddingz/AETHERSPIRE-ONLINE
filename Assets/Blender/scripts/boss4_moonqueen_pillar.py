"""Floor 4 boss (Moon Queen Idol) - LUNAR ECLIPSE ice pillar (user 2026-12-11: "the rock you hide behind - why not sculpt it properly in Blender?").
Four of these rise 30 studs out from the arena centre; players hide in the shadow behind one while moonlight falls on the arena.
Design: a moon-ice obelisk = a navy rock plinth with a snow cap, one big faceted hexagonal ice crystal with a slanted tip, a glowing
cyan core seen through the ice, a carved crescent moon on both faces, 5 smaller crystals leaning out round the base, frost shards.
Authored in STUDS (1 Blender unit = 1 stud, +Z up), footprint ~7 studs (the shadow lane is 7 wide), height 18 studs.
One object per colour (Roblox import: colours arrive grey, set in Studio from the object name).
Exports Assets/Blender/Boss4Rework/Export/MoonQueenPillar.glb
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

random.seed(4)
ROOT = os.path.join(os.path.dirname(bpy.data.filepath) if bpy.data.filepath else "", "")
OUT = r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE\Assets\Blender\Boss4Rework\Export\MoonQueenPillar.glb"
SCENE = "Boss4MoonQueenPillar"

COLS = {
    "Stone": (0.10, 0.14, 0.30, 1),
    "Snow": (0.93, 0.96, 1.0, 1),
    "Ice": (0.62, 0.82, 1.0, 1),
    "IceDeep": (0.30, 0.52, 0.90, 1),
    "Core": (0.30, 0.88, 1.0, 1),
    "Moon": (0.90, 0.96, 1.0, 1),
}

if SCENE in bpy.data.scenes:
    sc = bpy.data.scenes[SCENE]
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCENE)
bpy.context.window.scene = sc

mats = {}
for k, c in COLS.items():
    m = bpy.data.materials.get("MQP_" + k) or bpy.data.materials.new("MQP_" + k)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = c
    if k in ("Core", "Moon"):
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = 4.0
    if k in ("Ice", "IceDeep"):
        b.inputs["Roughness"].default_value = 0.15
    m.diffuse_color = c
    mats[k] = m

parts = {k: bmesh.new() for k in COLS}


def add_crystal(bm, base, r0, r1, h, tip, sides=6, lean=(0, 0), rot=0.0, jit=0.12, slant=0.0):
    """faceted crystal: ring at z=0 (r0), ring at z=h (r1), pointed tip at h+tip (tip can be offset by slant)."""
    M = Matrix.Translation(base) @ Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Y") @ Matrix.Rotation(rot, 4, "Z")
    lo, hi = [], []
    for i in range(sides):
        a = i * math.tau / sides
        j0 = 1 + (random.random() - 0.5) * jit
        j1 = 1 + (random.random() - 0.5) * jit
        lo.append(bm.verts.new(M @ Vector((math.cos(a) * r0 * j0, math.sin(a) * r0 * j0, 0))))
        # slanted top ring: one side higher than the other
        zt = h + math.cos(a) * slant
        hi.append(bm.verts.new(M @ Vector((math.cos(a) * r1 * j1, math.sin(a) * r1 * j1, zt))))
    top = bm.verts.new(M @ Vector((r1 * 0.25 * (1 if slant else 0), 0, h + tip)))
    bm.faces.new(list(reversed(lo)))
    for i in range(sides):
        k = (i + 1) % sides
        bm.faces.new((lo[i], lo[k], hi[k], hi[i]))
        bm.faces.new((hi[i], hi[k], top))


def add_prism(bm, base, r, h, sides, rot=0.0, jit=0.1, taper=1.0):
    lo, hi = [], []
    for i in range(sides):
        a = i * math.tau / sides + rot
        j = 1 + (random.random() - 0.5) * jit
        lo.append(bm.verts.new(base + Vector((math.cos(a) * r * j, math.sin(a) * r * j, 0))))
        hi.append(bm.verts.new(base + Vector((math.cos(a) * r * j * taper, math.sin(a) * r * j * taper, h + (random.random() - 0.5) * 0.25))))
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    for i in range(sides):
        k = (i + 1) % sides
        bm.faces.new((lo[i], lo[k], hi[k], hi[i]))


def add_crescent(bm, center, normal_yaw, R, th, depth, z_tilt=0.0):
    """a flat thick crescent (outer arc R, inner arc offset) facing along yaw, standing upright."""
    n = 14
    pts_o, pts_i = [], []
    for i in range(n + 1):
        a = -math.pi * 0.75 + i * math.pi * 1.5 / n
        pts_o.append((math.cos(a) * R, math.sin(a) * R))
        pts_i.append((math.cos(a) * R * 0.78 + R * 0.32, math.sin(a) * R * 0.78))
    M = Matrix.Translation(center) @ Matrix.Rotation(normal_yaw, 4, "Z") @ Matrix.Rotation(z_tilt, 4, "Z")
    def v(p, d):
        # crescent plane = local YZ (x = depth)
        return bm.verts.new(M @ Vector((d, p[1], p[0] + 0.0)))
    fo = [v(p, depth / 2) for p in pts_o]
    fi = [v(p, depth / 2) for p in pts_i]
    bo = [v(p, -depth / 2) for p in pts_o]
    bi = [v(p, -depth / 2) for p in pts_i]
    for i in range(n):
        bm.faces.new((fo[i], fo[i + 1], fi[i + 1], fi[i]))
        bm.faces.new((bi[i], bi[i + 1], bo[i + 1], bo[i]))
        bm.faces.new((bo[i], bo[i + 1], fo[i + 1], fo[i]))
        bm.faces.new((fi[i], fi[i + 1], bi[i + 1], bi[i]))
    bm.faces.new((fo[0], fi[0], bi[0], bo[0]))
    bm.faces.new((bo[n], bi[n], fi[n], fo[n]))


O = Vector((0, 0, 0))
# --- plinth: chunky navy rock (2 stacked irregular octagons) + snow cap
add_prism(parts["Stone"], O, 3.6, 1.0, 8, rot=0.2, jit=0.18, taper=0.95)
add_prism(parts["Stone"], O + Vector((0, 0, 0.9)), 3.2, 0.7, 7, rot=0.6, jit=0.2, taper=0.9)
add_prism(parts["Snow"], O + Vector((0, 0, 1.5)), 3.0, 0.25, 9, rot=0.1, jit=0.25, taper=0.92)
for i in range(6):  # rock chunks round the foot
    a = i * math.tau / 6 + 0.3
    add_prism(parts["Stone"], Vector((math.cos(a) * 3.5, math.sin(a) * 3.5, 0)), 0.7 + random.random() * 0.4, 0.6 + random.random() * 0.5, 5,
              rot=random.random(), jit=0.3, taper=0.6)

# --- the big crystal: hexagonal, slanted crown, rising from the plinth to ~18 studs
add_crystal(parts["Ice"], O + Vector((0, 0, 1.5)), 2.5, 2.15, 13.0, 3.2, sides=6, rot=0.15, jit=0.08, slant=0.9)
# glowing core seen through the ice (Roblox: the Ice mesh gets Transparency ~0.3)
add_crystal(parts["Core"], O + Vector((0, 0, 1.8)), 0.75, 0.6, 12.0, 1.6, sides=6, rot=0.15, jit=0.05)
# a second, deeper-blue crystal grown into the back of the big one
add_crystal(parts["IceDeep"], O + Vector((-0.9, 0.6, 1.4)), 1.4, 1.15, 8.5, 2.0, sides=5, lean=(0.12, -0.16), rot=0.9, jit=0.1)

# --- side crystals leaning out
for i, (a, h, r) in enumerate([(0.4, 6.0, 0.9), (1.7, 4.2, 0.75), (2.8, 7.2, 1.0), (4.1, 3.6, 0.7), (5.2, 5.0, 0.85)]):
    p = Vector((math.cos(a) * 2.4, math.sin(a) * 2.4, 1.3))
    lean = (-math.sin(a) * 0.45, math.cos(a) * 0.45)
    add_crystal(parts["Ice" if i % 2 == 0 else "IceDeep"], p, r, r * 0.8, h, r * 1.4, sides=5, lean=lean, rot=a, jit=0.12)

# --- frost shards on the snow cap
for i in range(10):
    a = random.random() * math.tau
    rr = 2.6 + random.random() * 0.8
    add_crystal(parts["Ice"], Vector((math.cos(a) * rr, math.sin(a) * rr, 1.55)), 0.25, 0.18, 0.6 + random.random() * 0.8, 0.35, sides=4,
                lean=(-math.sin(a) * 0.6, math.cos(a) * 0.6), rot=a, jit=0.2)

# --- navy stone bands wrapping the crystal (a carved moon shrine, not a bare crystal) with a cyan inlay line
def apo(z):  # big crystal's face distance (apothem) at height z
    r = 2.5 + (2.15 - 2.5) * (z - 1.5) / 13.0
    return r * math.cos(math.pi / 6)


for zb, hb in ((5.2, 0.9), (12.2, 0.7)):
    rr = (2.5 + (2.15 - 2.5) * (zb - 1.5) / 13.0) * 1.12
    add_prism(parts["Stone"], O + Vector((0, 0, zb)), rr, hb, 6, rot=0.15, jit=0.0, taper=0.97)
    add_prism(parts["Core"], O + Vector((0, 0, zb + hb * 0.42)), rr * 1.025, 0.14, 6, rot=0.15, jit=0.0)

# --- carved crescent moon flat on two opposite FACES (the pillar is turned so these face the boss and the shadow side)
FACE = 0.15 + math.pi / 6  # hexagon face normal
for yaw in (FACE, FACE + math.pi):
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    add_crescent(parts["Moon"], O + d * (apo(9.0) + 0.06) + Vector((0, 0, 9.0)), yaw, 1.2, 0.25, 0.16)
    # three rune lines down the face under the moon, between the bands
    side = Vector((-d.y, d.x, 0))
    for k in range(3):
        L = 2.4 - abs(k - 1) * 0.9
        add_prism(parts["Core"], O + d * (apo(6.5) + 0.04) + side * ((k - 1) * 0.45) + Vector((0, 0, 6.3 + (2.4 - L) / 2)), 0.07, L, 4, jit=0.0)

# --- a small crescent floating just over the tip (the Queen's crown motif)
add_crescent(parts["Moon"], O + Vector((0.2, 0, 19.0)), FACE, 0.9, 0.2, 0.18)

for k, bm in parts.items():
    me = bpy.data.meshes.new("MQP_" + k)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = False
    ob = bpy.data.objects.new("MQP_" + k, me)
    ob.data.materials.append(mats[k])
    sc.collection.objects.link(ob)

# preview: snow floor + a 5.4-stud player dummy for scale
fl = bpy.data.meshes.new("MQP_PreviewFloor")
bmf = bmesh.new()
bmesh.ops.create_grid(bmf, x_segments=1, y_segments=1, size=14)
bmf.to_mesh(fl)
bmf.free()
fo = bpy.data.objects.new("MQP_PreviewFloor", fl)
fm = bpy.data.materials.get("MQP_PFloor") or bpy.data.materials.new("MQP_PFloor")
fm.use_nodes = True
next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.8, 0.86, 0.95, 1)
fo.data.materials.append(fm)
sc.collection.objects.link(fo)
bpy.ops.mesh.primitive_cube_add(size=1, location=(5.5, -2, 2.7))
dm = bpy.context.active_object
dm.name = "MQP_PreviewDummy"
dm.scale = (1.6, 1.0, 5.4)

if sc.world is None:
    sc.world = bpy.data.worlds.new("MQP_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.05, 0.08, 0.18, 1)
bg.inputs["Strength"].default_value = 0.6
if not any(o.type == "LIGHT" for o in sc.objects):
    ld = bpy.data.lights.new("MQP_Sun", "SUN")
    ld.energy = 3.0
    lo = bpy.data.objects.new("MQP_Sun", ld)
    lo.rotation_euler = (math.radians(50), 0, math.radians(-40))
    sc.collection.objects.link(lo)


def export():
    for o in bpy.context.view_layer.objects:
        o.select_set(o.name.startswith("MQP_") and o.type == "MESH" and "Preview" not in o.name)
    bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format="GLB", use_active_scene=True, export_apply=True)
    print("exported", OUT)


tris = sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and "Preview" not in o.name)
print("pillar built, faces", tris)
