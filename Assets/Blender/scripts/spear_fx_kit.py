"""
Aetherspire Online - Galewind Spear VFX meshes (wind / leaf theme, coloured green in Roblox).
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/spear_fx_kit.py", encoding="utf-8").read())
Builds scene "SpearFX" + exports Assets/Blender/SpearFX/SpearFX.glb (one MeshPart per object, centred).

Authored in STUDS, axis = Blender +Z (= Roblox +Y after import: Blender (x, y, z) -> Roblox (-x, z, y)).
  FX_GaleLance  - long piercing wind spike (8 sides, slightly concave flanks, needle tip). Length 8, base r 0.7
  FX_GaleSpiral - 3 helical ribbons winding around the lance (radius 0.95 -> 0.1, 1.5 turns), spun in game
  FX_WindRing   - swirl ring: 3 crescent arcs (thick in the middle, pointed ends), radius 1, in the XY plane
  FX_WindCone   - open burst cone for the impact (r 0.6 -> 1.6 over 1.0), thin walls
  FX_Leaf       - one small low-poly leaf (0.6 long), folded along the midrib
Thin parts get a small thickness so they render from both sides (Roblox meshes are single-sided).
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "SpearFX", "SpearFX.glb")
COLL = "SpearFX"

scn = bpy.data.scenes.get("SpearFX") or bpy.data.scenes.new("SpearFX")
bpy.context.window.scene = scn
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
scn.collection.children.link(coll)


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    m.diffuse_color = (*rgb, 1)
    return m


GREEN = mat("SFX_Green", (0.25, 0.9, 0.5))


def make(name, bm, x=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(GREEN)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (x, 0, 0)
    return ob


def thicken(bm, t):
    """give an open surface a thickness t along its normals (both sides render)"""
    bm.normal_update()
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    vs = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in vs:
        v.co -= v.normal * t


# ---------------- lance: concave 8-sided spike along +Z, centred on its length
L, R0, SIDES = 8.0, 0.7, 8
bm = bmesh.new()
stations = [(0.0, 1.0), (0.12, 0.92), (0.35, 0.62), (0.6, 0.36), (0.82, 0.16), (0.95, 0.05)]
rings = []
for f, k in stations:
    z = f * L - L / 2
    rings.append([bm.verts.new((R0 * k * math.cos(i * 2 * math.pi / SIDES), R0 * k * math.sin(i * 2 * math.pi / SIDES), z))
                  for i in range(SIDES)])
for a, b in zip(rings, rings[1:]):
    for i in range(SIDES):
        bm.faces.new((a[i], a[(i + 1) % SIDES], b[(i + 1) % SIDES], b[i]))
bm.faces.new(list(reversed(rings[0])))
tip = bm.verts.new((0, 0, L / 2))
for i in range(SIDES):
    bm.faces.new((rings[-1][i], rings[-1][(i + 1) % SIDES], tip))
make("FX_GaleLance", bm, 0)

# ---------------- spiral: 3 ribbons, radius shrinking toward the tip (+Z), 1.5 turns
bm = bmesh.new()
N, TURNS, W = 40, 1.5, 0.2
for k in range(3):
    prev = None
    for i in range(N + 1):
        f = i / N
        z = f * L - L / 2
        r = 0.95 * (1 - f) + 0.1 * f
        a = k * 2 * math.pi / 3 + f * TURNS * 2 * math.pi
        c = Vector((r * math.cos(a), r * math.sin(a), z))
        tang = Vector((-math.sin(a), math.cos(a), 0))
        w = W * (1 - 0.7 * f) * (0.4 + 0.6 * math.sin(math.pi * min(1.0, f * 1.4 + 0.15)))
        p1 = bm.verts.new(c + Vector((0, 0, w)) * 0.5 + tang * w * 0.2)
        p2 = bm.verts.new(c - Vector((0, 0, w)) * 0.5 - tang * w * 0.2)
        if prev:
            bm.faces.new((prev[0], prev[1], p2, p1))
        prev = (p1, p2)
thicken(bm, 0.03)
make("FX_GaleSpiral", bm, 3)

# ---------------- wind ring: 3 crescent arcs (pointed ends) in the XY plane
bm = bmesh.new()
SEG = 14
for k in range(3):
    a0 = k * 2 * math.pi / 3
    span = 2 * math.pi / 3 * 0.78
    outer, inner = [], []
    for i in range(SEG + 1):
        f = i / SEG
        a = a0 + f * span
        w = 0.16 * math.sin(math.pi * f) ** 0.7 + 0.005
        r = 1.0 + 0.06 * math.sin(math.pi * f)
        outer.append(bm.verts.new((math.cos(a) * (r + w), math.sin(a) * (r + w), 0)))
        inner.append(bm.verts.new((math.cos(a) * (r - w * 0.4), math.sin(a) * (r - w * 0.4), 0)))
    for i in range(SEG):
        bm.faces.new((inner[i], inner[i + 1], outer[i + 1], outer[i]))
thicken(bm, 0.04)
make("FX_WindRing", bm, 6)

# ---------------- impact cone: open, r 0.6 -> 1.6, length 1 along +Z
bm = bmesh.new()
S2 = 16
r0 = [bm.verts.new((0.6 * math.cos(i * 2 * math.pi / S2), 0.6 * math.sin(i * 2 * math.pi / S2), -0.5)) for i in range(S2)]
r1 = [bm.verts.new((1.6 * math.cos(i * 2 * math.pi / S2), 1.6 * math.sin(i * 2 * math.pi / S2), 0.5)) for i in range(S2)]
for i in range(S2):
    bm.faces.new((r0[i], r0[(i + 1) % S2], r1[(i + 1) % S2], r1[i]))
thicken(bm, 0.04)
make("FX_WindCone", bm, 9)

# ---------------- leaf: diamond, folded along the midrib, 0.6 long along +Z
bm = bmesh.new()
pts = [(0, -0.3), (0.12, -0.12), (0.14, 0.05), (0.07, 0.2), (0, 0.3), (-0.07, 0.2), (-0.14, 0.05), (-0.12, -0.12)]
vs = [bm.verts.new((x, abs(x) * 0.5, z)) for x, z in pts]  # fold: edges lifted
bm.faces.new(vs)
bmesh.ops.triangulate(bm, faces=bm.faces)
thicken(bm, 0.02)
make("FX_Leaf", bm, 11)

print("[SPEAR FX]", [o.name for o in coll.objects])

# ---------------- export (active scene only, centred meshes)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in coll.objects:
    o.select_set(True)
saved = {o.name: o.location.copy() for o in coll.objects}
for o in coll.objects:
    o.location = (0, 0, 0)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in coll.objects:
    o.location = saved[o.name]
print("[SPEAR FX] exported", OUT)
